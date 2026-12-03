#!/usr/bin/env python3
"""Synthesise a soft, warm fingerpicked acoustic-guitar bed (royalty-free: generated here).

Karplus-Strong plucked strings play a Cmaj7 - Am7 - Fmaj7 - G arpeggio at a
relaxed tempo, with a gentle low-pass for warmth, slight timing/velocity
humanisation, stereo spread and a small reverb tail. Output is a 44.1kHz
stereo WAV peaking at -1 dBFS, with a fade in and out. Deterministic (fixed seed).

Styles: "bright" (default) is the original Cmaj7-Am7-Fmaj7-G at 84 bpm; "autumn"
is a slower, minor-leaning Am7-Fmaj7-Cmaj7-G at 72 bpm with a darker tone and a
slightly longer room tail; "lofi" is Fmaj7-Em7-Dm7-Cmaj7 at 70 bpm with a lazy
swing, a soft muffled kick, brushed snare, faint hats and light vinyl crackle.

Usage:
    python3 scripts/make_acoustic_bed.py --seconds 24 [--style autumn] -o bed.wav
"""
import argparse
import wave

import numpy as np
from scipy.signal import fftconvolve, lfilter

SR = 44100
# (bass note, four upper notes) as MIDI numbers
CMAJ7, AM7, FMAJ7, G = ((48, [55, 60, 64, 71]), (45, [57, 60, 64, 67]),
                        (41, [57, 60, 64, 65]), (43, [55, 59, 62, 67]))
EM7, DM7, CMAJ7_LOW = (40, [55, 59, 62, 64]), (38, [53, 57, 60, 64]), (36, [55, 59, 60, 64])
# bpm, chords, low-pass pole (higher = darker), reverb length (s), reverb mix
STYLES = {
    "bright": (84, [CMAJ7, AM7, FMAJ7, G], 0.82, 1.6, 0.6),
    "autumn": (72, [AM7, FMAJ7, CMAJ7, G], 0.86, 2.0, 0.7),
    "lofi": (70, [FMAJ7, EM7, DM7, CMAJ7_LOW], 0.88, 1.4, 0.5),
}
# styles with a lo-fi beat: swing (fraction of an eighth the off-beats lag) and levels
LOFI = {"lofi": dict(swing=0.16, kick=0.55, snare=0.16, hat=0.035, crackle=0.02, hiss=0.003)}


def lofi_layer(n, bpm, cfg, seed):
    """Soft kick, brushed snare, faint hats and vinyl crackle/hiss, stereo (2, n)."""
    rng = np.random.default_rng(seed + 1000)  # separate stream: other styles unchanged
    eighth = 60 / bpm / 2
    out = np.zeros(n)
    t_k = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * t_k + 30 * (1 - np.exp(-t_k * 25)) / 25)) * np.exp(-t_k * 9)
    t_s = np.arange(int(0.25 * SR)) / SR
    brush = lfilter([0.3], [1, -0.7], rng.normal(0, 1, len(t_s))) * np.exp(-t_s * 18)
    t_h = np.arange(int(0.05 * SR)) / SR
    step = 0
    while step * eighth < n / SR:
        when = step * eighth + (cfg["swing"] * eighth if step % 2 else 0) + rng.normal(0, 0.004)
        i = int(max(0, when) * SR)
        beat = step % 8
        hits = []
        if beat in (0, 3):                       # kick on 1 and the "and" of 2
            hits.append(kick * cfg["kick"] * (1 if beat == 0 else 0.7))
        if beat in (2, 6):                       # brushed snare on 2 and 4
            hits.append(brush * cfg["snare"])
        hat = np.diff(rng.normal(0, 1, len(t_h) + 1)) * np.exp(-t_h * 90)  # bright tick
        hits.append(hat * cfg["hat"] * (1.0 if step % 2 == 0 else 0.6))
        for h in hits:
            j = min(n, i + len(h))
            out[i:j] += h[:j - i]
        step += 1
    crackle = np.zeros(n)
    pops = rng.random(n) < 5 / SR                 # ~5 pops a second
    crackle[pops] = rng.choice([-1, 1], pops.sum()) * rng.uniform(0.3, 1, pops.sum())
    crackle = lfilter([1, -1], [1, -0.6], crackle) * cfg["crackle"]
    hiss = lfilter([0.4], [1, -0.6], rng.normal(0, 1, n)) * cfg["hiss"]
    return np.stack([out + crackle + hiss, out + np.roll(crackle, 7) + hiss])
# eighth-note picking pattern per bar: "B" = bass, numbers index the upper notes
PATTERN = ["B", 1, 2, 3, "b", 2, 3, 1]


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq, seconds, rng, brightness=0.35, decay=0.996):
    """One plucked string (Karplus-Strong) as a mono float array."""
    n = int(SR / freq)
    excite = rng.uniform(-1, 1, n)
    excite = lfilter([brightness], [1, brightness - 1], excite)  # soften the attack
    x = np.zeros(int(seconds * SR))
    x[:n] = excite
    a = np.zeros(n + 2)
    a[0], a[n], a[n + 1] = 1.0, -0.5 * decay, -0.5 * decay
    y = lfilter([1.0], a, x)
    return y / (np.abs(y).max() + 1e-9)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seconds", type=float, default=24.0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--style", choices=sorted(STYLES), default="bright")
    ap.add_argument("-o", "--output", default="acoustic_bed.wav")
    args = ap.parse_args()

    bpm, chords, pole, ir_seconds, wet_mix = STYLES[args.style]
    rng = np.random.default_rng(args.seed)
    eighth = 60 / bpm / 2
    total = int((args.seconds + 3) * SR)
    out = np.zeros((2, total))
    t, bar = 0.0, 0
    while t < args.seconds + 1:
        bass, upper = chords[bar % len(chords)]
        swing = LOFI.get(args.style, {}).get("swing", 0.0)
        for step, what in enumerate(PATTERN):
            when = t + step * eighth + (swing * eighth if step % 2 else 0) + rng.normal(0, 0.006)
            if what in ("B", "b"):
                note, vel, pan = bass, (0.9 if what == "B" else 0.55), 0.0
            else:
                note, vel, pan = upper[what], 0.5 + rng.uniform(-0.08, 0.08), (what - 1.5) * 0.25
            s = pluck(midi_hz(note), 3.0, rng) * vel
            i = int(max(0, when) * SR)
            if i >= total:  # a late (swung) note past the end of the buffer
                continue
            j = min(total, i + len(s))
            out[0, i:j] += s[:j - i] * np.sqrt(0.5 - pan / 2)
            out[1, i:j] += s[:j - i] * np.sqrt(0.5 + pan / 2)
        t += 8 * eighth
        bar += 1

    out = lfilter([1 - pole], [1, -pole], out, axis=1)  # warm one-pole low-pass
    ir_len = int(ir_seconds * SR)
    decay = np.exp(-np.linspace(0, 6, ir_len))
    ir = np.stack([rng.normal(0, 1, ir_len) * decay for _ in range(2)]) * 0.012
    wet = np.stack([fftconvolve(out[c], ir[c])[:total] for c in range(2)])
    mix = out + wet * wet_mix
    if args.style in LOFI:
        mix = mix * 0.75 + lofi_layer(total, bpm, LOFI[args.style], args.seed)

    n = int(args.seconds * SR)
    mix = mix[:, :n]
    fade_in, fade_out = int(1.0 * SR), int(2.0 * SR)
    mix[:, :fade_in] *= np.linspace(0, 1, fade_in)
    mix[:, -fade_out:] *= np.linspace(1, 0, fade_out)
    mix *= 10 ** (-1 / 20) / np.abs(mix).max()

    pcm = (mix.T * 32767).astype("<i2")
    with wave.open(args.output, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"wrote {args.output} ({args.seconds:.1f}s, {args.style}, {bpm} bpm)")


if __name__ == "__main__":
    main()
