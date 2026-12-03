#!/usr/bin/env python3
"""Build the 24-second vertical Protein Brownies short from three narrated clips.

Same edit as make_lasagna_soup_video.py (24s exactly, voice-over laid end to
end, 0.3s dissolves centred on the joins, cooking sound slightly lower under
the voice and handed over smoothly at the joins, per-channel levels grade,
voice level matched across clips, site address small at the top throughout,
one short caption per clip at the bottom with colour emoji, "lofi" bed).

Clip 1's voice-over says "No added sugar" twice. The repeat (3.40-5.40s) is
removed from the separated voice only, keeping a natural ~0.5s pause before
"Just bananas and dates"; the picture and the blender sound are untouched.

Usage:
    python3 scripts/make_acoustic_bed.py --seconds 24 --style lofi -o lofi_bed.wav
    python3 scripts/make_protein_brownies_video.py blend.mp4 bake.mp4 slice.mp4 \
        --words scripts/protein_brownies_words.json --font Poppins-Bold.ttf \
        --spleeter DIR --music lofi_bed.wav -o protein_brownies_final.mp4
"""
import make_pancakes_video as pancakes

BOTTOM = 0.70  # caption top as a fraction of the height, clear of the bottom UI

# (lines, start, end, size, top as a fraction of the height, fade in, fade out)
CARDS = [
    (["thespoonandhearth.com"], 0.0, 24.0, 36, 0.035, 0.0, 0.0),  # small, whole video
    (["NO ADDED SUGAR \U0001F34C"], 0.0, 7.85, 76, BOTTOM, 0.0, 0.3),
    (["One bowl · 30 minutes"], 8.15, 15.85, 64, BOTTOM, 0.3, 0.3),
    (["9g protein per brownie \U0001F36B"], 16.15, 24.0, 64, BOTTOM, 0.3, 0.0),
    # While the flakes are sprinkled (clip 3, 2.8-5.6s = 18.7-21.5s in the video), say
    # what they are, so viewers of a "no added sugar" video don't read them as sugar.
    (["Topped with flaky sea salt \U0001F9C2"], 18.75, 21.5, 52, 0.585, 0.25, 0.25),
]

if __name__ == "__main__":
    pancakes.edit.VOICE_MATCH = True
    pancakes.edit.VOICE_CUTS = {0: [(3.40, 5.40)]}
    pancakes.run(CARDS, "protein_brownies_final.mp4")
