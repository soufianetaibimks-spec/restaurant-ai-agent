#!/usr/bin/env python3
"""Build the 24-second vertical Lasagna Soup short from three narrated clips.

Same edit as make_egg_bites_video.py (24s exactly, voice-over laid end to end,
0.3s dissolves centred on the joins, cooking sound slightly lower under the
voice and handed over smoothly at the joins, per-channel levels grade, voice
level matched across clips, site address small at the top throughout), with
these differences: one short caption per clip at the bottom (in the safe area
above TikTok/Reels' caption bar, colour emoji included), each held for its
whole clip, and the "lofi" style of make_acoustic_bed.py.

Usage:
    python3 scripts/make_acoustic_bed.py --seconds 24 --style lofi -o lofi_bed.wav
    python3 scripts/make_lasagna_soup_video.py brown.mp4 simmer.mp4 serve.mp4 \
        --words scripts/lasagna_soup_words.json --font Poppins-Bold.ttf \
        --spleeter DIR --music lofi_bed.wav -o lasagna_soup_final.mp4
"""
import make_pancakes_video as pancakes

BOTTOM = 0.70  # caption top as a fraction of the height, clear of the bottom UI

# (lines, start, end, size, top as a fraction of the height, fade in, fade out)
CARDS = [
    (["thespoonandhearth.com"], 0.0, 24.0, 36, 0.035, 0.0, 0.0),  # small, whole video
    (["LASAGNA SOUP \U0001F372"], 0.0, 7.85, 76, BOTTOM, 0.0, 0.3),
    (["One pot · 40 minutes"], 8.15, 15.85, 64, BOTTOM, 0.3, 0.3),
    (["29g protein per bowl \U0001F4AA"], 16.15, 24.0, 64, BOTTOM, 0.3, 0.0),
]

if __name__ == "__main__":
    pancakes.edit.VOICE_MATCH = True
    # Clip 1's falling onions (3.2-4.0s) read as a run of one-frame "cuts", which would
    # grade each frame separately and flicker; grade its three real shots instead.
    pancakes.edit.PICTURE_REMAP = {0: [(0.0, 1.458, 1.0), (1.458, 5.917, 1.0), (5.917, 8.0, 1.0)]}
    pancakes.run(CARDS, "lasagna_soup_final.mp4")
