"""Mix the native Castle Town track, writer sounds, and scarf-growth cues."""
from functools import lru_cache
from math import log2
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import subprocess
import wave

import numpy as np

from story import CUES, DOUBLES, DURATION, T

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets" / "audio"
OUT = ROOT / "out" / "mix.wav"
RATE = 48_000
TARGET_LUFS = -14.0

# The series' original writer samples and per-letter cadence.
VOICES = {
    "intro": ("snd_text.wav", 1.045, 1),
    "ralsei": ("snd_txtral.wav", 0.42, 1),
    "susie": ("snd_txtsus.wav", 0.29, 2),
    "lancer": ("snd_txtlan.wav", 0.45, 2),
    "queen": ("snd_txtq_2.wav", 0.36, 3),
}


def frames(seconds):
    return round(seconds * RATE)


@lru_cache(maxsize=None)
def decode(name, channels=1, duration=None):
    args = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(ASSETS / name)]
    if duration is not None:
        args += ["-t", str(duration)]
    args += ["-ar", str(RATE), "-ac", str(channels), "-f", "f32le", "-"]
    raw = subprocess.check_output(args)
    return np.frombuffer(raw, "<f4").reshape(-1, channels).astype(np.float64)


def place(stem, sample, start, gain):
    start = frames(start)
    sample = sample[:len(stem) - start]
    stem[start:start + len(sample)] += sample * gain


def cosine(progress):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(progress, 0, 1))


def pitch_sample(sample, pitch):
    positions = np.arange(int(len(sample) / pitch)) * pitch
    return np.interp(positions, np.arange(len(sample)), sample[:, 0])[:, None]


def music():
    t = np.arange(frames(DURATION)) / RATE
    track = decode("castletown.ogg", channels=2, duration=DURATION)
    if len(track) < len(t):
        raise ValueError("Castle Town source is shorter than the story")
    gain = 0.57 * cosine(t / 0.22) * cosine((DURATION - t) / 1.38)
    for cue in CUES:
        start = cosine((t - cue["start"] + 0.095) / 0.095)
        end = cosine((cue["end"] + 0.10 - t) / 0.16)
        gain *= 1 - 0.18 * start * end
    # A brief musical breath separates the stall and the first pull from the talk.
    for key, depth, width in (("stall", 0.14, 0.38), ("tow", 0.18, 0.44)):
        gain *= 1 - depth * np.exp(-((t - T[key]) / width) ** 2)
    return track[:len(t)] * gain[:, None]


def writer_events(cue):
    _, _, spacing = VOICES[cue["speaker"]]
    last = -spacing
    for index, char in enumerate(cue["text"]):
        when = cue["start"] + index / cue["rate"]
        if char.isalnum() and index - last >= spacing and when < cue["end"]:
            yield when
            last = index


def dialogue():
    stem = np.zeros((frames(DURATION), 2))
    queen_pitch = np.random.default_rng(308)
    for cue in CUES:
        speaker = cue["speaker"]
        name, gain, _ = VOICES[speaker]
        sample = decode(name)
        onsets = tuple(writer_events(cue))
        ends = onsets[1:] + (cue["end"],) if speaker == "queen" else (cue["end"],) * len(onsets)
        for when, end in zip(onsets, ends):
            voice = sample
            if speaker == "queen":
                # Native scr_textsound restarts this particular sound with a small pitch variation.
                pitch = queen_pitch.uniform(0.9, 1.05)
                voice = pitch_sample(sample, pitch)
            clip = voice[:frames(end - when)]
            if len(clip) < len(voice):
                clip = clip.copy()
                fade = min(frames(0.004), len(clip))
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            place(stem, clip, when, gain)
    return stem


def effects():
    stem = np.zeros((frames(DURATION), 2))
    growth = decode("snd_power.wav")
    for start, length in DOUBLES:
        extra_steps = max(0, log2(length / 16))
        # Keep the small steps consistent. Give the later beats a little more weight
        # using the same game sound and the series' descending pitch treatment.
        voice = pitch_sample(growth, 1 - 0.016 * extra_steps) if extra_steps else growth
        place(stem, voice, start, 0.245 + 0.008 * extra_steps)
    place(stem, decode("snd_bump.wav"), T["stall"], 0.18)
    banner_start = T["queen_wrap"]
    remaining = DURATION - banner_start
    wind = decode("snd_strongwind_loop.wav", duration=remaining)
    t = np.arange(len(wind)) / RATE
    envelope = cosine(t / 0.72) * cosine((remaining - t) / 0.94)
    place(stem, wind * envelope[:, None], banner_start, 0.040)
    return stem


def write(path, signal):
    pcm = np.rint(np.clip(signal, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())


def measure(path):
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    ).stderr.rsplit("Summary:", 1)[-1]
    return tuple(float(re.search(pattern, result)[1]) for pattern in
                 (r"\bI:\s+(-?[\d.]+) LUFS", r"\bPeak:\s+(-?[\d.]+) dBFS"))


def master(signal):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as folder:
        base = Path(folder) / "premix.wav"
        result = Path(folder) / "mix.wav"
        write(base, signal * min(1, 0.75 / np.max(np.abs(signal))))
        gain = TARGET_LUFS - measure(base)[0]
        for _ in range(3):
            subprocess.run(
                ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(base),
                 "-af", f"volume={gain:.4f}dB,alimiter=limit=0.819:attack=3:"
                 "release=32:level=false:latency=true",
                 "-c:a", "pcm_s16le", str(result)],
                check=True,
            )
            loudness, peak = measure(result)
            if abs(loudness - TARGET_LUFS) <= 0.2:
                break
            gain += TARGET_LUFS - loudness
        with wave.open(str(result), "rb") as wav:
            if wav.getnframes() != frames(DURATION):
                raise ValueError("Master duration diverged from the story")
        if not (abs(loudness - TARGET_LUFS) <= 0.3 and peak <= -1.0):
            raise ValueError(f"Master out of range: {loudness} LUFS, {peak} dBTP")
        result.replace(OUT)
    return loudness, peak


def main():
    loudness, peak = master(music() + dialogue() + effects())
    print(f"{OUT}: {DURATION:g}s, {RATE} Hz stereo, {loudness:.1f} LUFS, {peak:.1f} dBTP")
    for speaker in VOICES:
        count = sum(sum(1 for _ in writer_events(cue))
                    for cue in CUES if cue["speaker"] == speaker)
        print(f"{speaker}: {count} letter sounds")
    print("Native power cues:", [round(t, 5) for t, _ in DOUBLES])
    print(f"Native stall cue: {T['stall']:.5f}s")
    print(f"Banner wind fades in from {T['queen_wrap']:.5f}s")


if __name__ == "__main__":
    main()
