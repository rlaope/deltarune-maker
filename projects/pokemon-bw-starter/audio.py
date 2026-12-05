"""Stereo timeline synced to the final picture. BW tracks and SFX come from the DS sound bank."""

from functools import lru_cache
from pathlib import Path
import json
import subprocess
import wave
import numpy as np

import dialogue
import world
from render import BATTLE_SHIFT, SECONDS

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets/audio"
RATE = 48000
ROOM_SHIFT = world.SCHOOL_END - 15.0
SIZE = round(RATE * SECONDS)
mix = np.zeros((SIZE, 2), dtype=np.float32)
cues = []


@lru_cache(maxsize=None)
def samples(name):
    path = ASSETS / (name if "." in name else name + ".wav")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-t",
            "30",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2)


def place(name, start, gain, duration=None, fade_in=0, fade_out=0, offset=0, pitch=1):
    position = round(start * RATE)
    recording = samples(name)[round(offset * RATE) :]
    if pitch != 1:
        positions = np.arange(0, len(recording), pitch)
        original = np.arange(len(recording))
        recording = np.column_stack(
            [np.interp(positions, original, c) for c in recording.T]
        )
    length = min(SIZE - position, len(recording))
    if duration is not None:
        length = min(length, round(duration * RATE))
    if length <= 0:
        raise ValueError((name, start, duration, offset))
    clip = recording[:length] * gain
    for seconds, reverse in ((fade_in, False), (fade_out, True)):
        count = min(length, round(seconds * RATE))
        if count:
            view = clip[::-1] if reverse else clip
            view[:count] *= np.linspace(0, 1, count)[:, None]
    mix[position : position + length] += clip
    cues.append((name, round(start, 4), round(length / RATE, 4)))


def fx(name, start, peak=0.22, duration=None):
    gain = peak / np.max(np.abs(samples(name)))
    place(name, start, gain, duration, fade_out=0.008)


def speak(who, start, text, speed, peak=0.175):
    # BW text reveals quickly. Keep the native 2-tick speech spacing,
    # leaving glyphs between triggers so the samples finish naturally.
    last = -1
    for i, glyph in enumerate(text):
        t = start + i / speed
        if glyph.isalpha() and t - last >= 2 / 30 - 0.001:
            fx("snd_txt" + who, t, peak)
            last = t


def cry(start):
    # The registration repeats the exact voice phrase from the encounter.
    for dt in (0.0, 0.08, 0.16, 0.34):
        fx("snd_txtber", start + dt, 0.23)


def susie_pages(pages, offset, gain):
    # The 60 fps portrait writer and sound instances share one glyph clock.
    # Punctuation consumes its visual delay but makes no sound in scr_textsound.
    for start, stop, rows, _ in pages:
        text = " ".join(rows)
        ticks = dialogue.schedule(text, 0)
        if not ticks or ticks[-1] / 60 >= stop - start:
            raise ValueError(f"Susie's line at {start + offset:.2f}s needs more time")
        for letter, frame in zip(text, ticks):
            if letter not in dialogue.MUTED:
                place("snd_txtsus", offset + start + frame / 60, gain)


def footfalls():
    previous = world.school_poses(0)
    for frame in range(1, round(world.ENTRY_START * 60)):
        t = frame / 60
        current = world.school_poses(t)
        for actor, (_, _, _, cel) in current.items():
            if cel in (1, 3) and cel != previous[actor][3]:
                sound = "snd_step1" if cel == 1 else "snd_step2"
                fx(sound, t, 0.095 if actor == "susie" else 0.079)
        previous = current


def school():
    place("mus_birdnoise.ogg", 0, 0.45, 7.88, 0.08, 0.13, pitch=0.7)
    footfalls()
    susie_pages(world.SCHOOLSPEECH, 0, 0.43)
    # Cross-correlating the original cue identifies locker 0.110s,
    # second square 0.985s, flip 4.639s and landing chime 5.045s.
    # The GIF begins 0.65s into the cue. Play the clip at native speed.
    place("closet-return.m4a", world.ENTRY_START - 0.65, 0.84, fade_out=0.08)


def music():
    r = ROOM_SHIFT
    b = BATTLE_SHIFT
    place("nuvema.mp3", r + 14.46, 1.25, 14.71, 0.57, 0.07)
    place("pokeget.mp3", r + 29.15, 0.62, 3.83, 0.01, 0.63)
    place("route1.mp3", b + 22.15, 1.05, 2.85, 0.08, 0.024)
    place("wild.mp3", b + 25.0, 0.68, 25.55, 0.005, 0.05)
    place("victory.mp3", b + 50.75, 0.88, 8.06, 0.015, 0.10)
    place("route1.mp3", b + 58.85, 0.94, 3.65, 0.12, 0.4, 2.85)
    # Briefly leave space beneath the added room dialogue.
    for time, _, rows, _ in world.ROOM_SPEECH:
        start = time + r
        end = start + dialogue.schedule(" ".join(rows), 0)[-1] / 60
        left = round((start - 0.10) * RATE)
        right = round((end + 0.32) * RATE)
        env = np.interp(
            np.arange(left, right) / RATE,
            [left / RATE, start, end + 0.10, right / RATE],
            [1, 0.76, 0.76, 1],
        )
        mix[left:right] *= env[:, None]


def events():
    r = ROOM_SHIFT
    b = BATTLE_SHIFT
    susie_pages(world.ROOM_SPEECH, r, 0.53)
    fx("MESSAGE", r + 19.3, 0.17)
    fx("OPEN1", r + 21.60, 0.18)
    fx("SELECT1", r + 22.40, 0.21)
    fx("SELECT1", r + 23.15, 0.21)
    fx("CANCEL1", r + 24.0, 0.20)
    fx("SELECT1", r + 28.60, 0.2)
    recall = r + 30.55
    fx("BOWA2", recall + 0.70, 0.31)
    fx("GETTING", recall + 1.33, 0.25)
    place("snd_suslaugh", recall + 1.90, 0.49 / np.max(np.abs(samples("snd_suslaugh"))))
    cry(b + 27.95)
    fx("MESSAGE", b + 31.0, 0.20)
    fx("NAGERU", b + 31.55, 0.31)
    fx("BOWA2", b + 32.15, 0.35)
    fx("TOUJOU_SMALL", b + 33.0, 0.25)
    fx("DECIDE1", b + 35.55, 0.21)
    fx("DECIDE1", b + 37.55, 0.24)
    fx("W213_01", b + 39.0, 0.27)
    speak("ber", b + 40.45, "Ah! You recognize my genius!", 34)
    speak("ber", b + 43.15, "Allow me to explain.Chapter one of forty-seven...", 34)
    fx("MESSAGE", b + 45.35, 0.2)
    speak(
        "sus", b + 45.35 + len("Susie: ") / 54, "Cool. Get in the ball.", 54, peak=0.16
    )
    fx("NAGERU", b + 45.80, 0.32)
    fx("BOWA2", b + 46.48, 0.37)
    for t, peak in ((47.45, 0.29), (47.78, 0.22), (47.95, 0.16)):
        fx("KON", b + t, peak)
    for t in (48.30, 49.08, 49.86):
        fx("BOWA1", b + t, 0.34)
    fx("GETTING", b + 50.55, 0.39)
    cry(b + 53.1)
    fx("MESSAGE", b + 56.05, 0.18)
    fx("CLOSE1", b + 58.77, 0.33)
    susie_pages(world.OUTRO_SPEECH, b, 0.53)


def main():
    school()
    music()
    events()
    if not np.isfinite(mix).all():
        raise RuntimeError("Invalid PCM")
    peak = np.max(np.abs(mix))
    mix[:] *= min(1.12, 0.88 / peak)
    tmp = ROOT / "mix.partial.wav"
    with wave.open(str(tmp), "wb") as out:
        out.setparams((2, 2, RATE, SIZE, "NONE", "PCM"))
        out.writeframes((mix * 32767).round().astype("<i2").tobytes())
    tmp.replace(ROOT / "mix.wav")
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "audio-cues.json").write_text(
        json.dumps(sorted(cues, key=lambda c: c[1]), indent=1)
    )


if __name__ == "__main__":
    main()
