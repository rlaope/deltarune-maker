"""Checks for the two scene boundaries that were lost in earlier edits."""

import json
from pathlib import Path
import wave

from PIL import Image

import world

ROOT = Path(__file__).resolve().parent


def verify_picture():
    import check_eyes

    check_eyes.verify()
    # Compare every output frame through impact. The indigo floor starts
    # appearing in cel 126 and is replaced by the destination room there.
    tick = 0
    with Image.open(ROOT / "assets/world/return.gif") as source:
        for index in range(126):
            source.seek(index)
            expected = source.convert("RGB")
            hold = round(source.info["duration"] * 30 / 1000)
            for _ in range(hold * 2):
                time = world.ENTRY_START + tick / 60
                frame = world.frame(time)
                if frame.size != expected.size or frame.tobytes() != expected.tobytes():
                    raise ValueError(
                        f"Closet return differs at {time:.3f}s, source cel {index}"
                    )
                tick += 1
    if tick != 270:
        raise ValueError(f"Expected 270 frames through impact, got {tick}")


def verify_mix(duration):
    with wave.open(str(ROOT / "mix.wav")) as mix:
        if mix.getnframes() != round(duration * mix.getframerate()):
            raise ValueError(
                "Mix length differs from timeline. Run audio.py after editing."
            )
    cues = json.loads((ROOT / "out/audio-cues.json").read_text())
    start = world.SCHOOL_END + 15.55
    # The opening and closing effects recur during the wild encounter.
    # Restrict the check to the starter recall.
    beats = [("BOWA2", 0.70), ("GETTING", 1.33), ("snd_suslaugh", 1.90)]
    for name, offset in beats:
        matches = [
            (at, length)
            for cue, at, length in cues
            if cue == name and start <= at < start + 3.5
        ]
        if len(matches) != 1 or abs(matches[0][0] - start - offset) > 1 / 60:
            raise ValueError(
                f"Expected one {name} at {start + offset:.3f}s, found {matches}"
            )
        if name == "snd_suslaugh" and abs(matches[0][1] - 1.5) > 1 / 60:
            raise ValueError("Starter recall cuts off the end of Susie’s laugh")


if __name__ == "__main__":
    from render import SECONDS

    verify_picture()
    verify_mix(SECONDS)
    print("Verified Susie, the closet return and the recall sound schedule.")
