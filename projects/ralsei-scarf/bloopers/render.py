"""Cut the original portrait scene into two takes with title, dialogue, and native audio."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

from timeline import DIALOGUE, FPS, SHOTS, SLATES, TITLE, TOTAL_FRAMES, first_at

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "out"
RATE = 48_000
SAMPLES_PER_FRAME = RATE // FPS
MIX = OUT / "native-mix.wav"
FORMATS = {
    "shorts": ((240, 426), (2160, 3840)),
}

sys.path.insert(0, str(ROOT / "original"))
import visual

# Draw the cut from its original game assets so its labels can be typeset independently.
visual.dialogue = lambda *_: None


def multiplier(img, t, _x, _y):
    if t >= visual.S.T['bike_bell']:
        return
    amount = 1
    for beat, value in visual.S.DOUBLES:
        if t >= beat:
            amount = value
    x, y, w = 193, 259, 36
    ImageDraw.Draw(img).rectangle((x, y, x + w, y + 18), fill=(5, 9, 19), outline=(84, 126, 137))
    label = f'{amount}x'
    visual.writer(img, label, x + (w - 8 * len(label)) // 2, y + 1, visual.MINT)


visual.scale_label = multiplier


@lru_cache(maxsize=None)
def game_audio(name, channels=1):
    args = [
        "ffmpeg", "-nostdin", "-v", "error",
        "-i", str(ASSETS / "native-audio" / name),
    ]
    if name == "castletown.ogg":
        args += ["-t", str(TOTAL_FRAMES / FPS)]
    args += ["-ac", str(channels), "-ar", str(RATE), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(args), dtype="<f4").reshape(-1, channels)


def effect(mix, name, frame, volume, pan=0.0, max_seconds=None):
    mono = game_audio(name)[:, 0]
    start = frame * SAMPLES_PER_FRAME
    end = min(len(mix) - start, len(mono))
    if max_seconds is not None:
        end = min(end, round(max_seconds * RATE))
    if end <= 0:
        return
    clip = mono[:end].copy()
    fade = min(len(clip), 96)
    clip[-fade:] *= np.linspace(1, 0, fade)
    mix[start:start + end] += clip[:, None] * volume * np.sqrt([1 - pan, 1 + pan])


def music(mix, first, last, level):
    start, stop = first * SAMPLES_PER_FRAME, last * SAMPLES_PER_FRAME
    bed = game_audio("castletown.ogg", 2)[:stop - start].copy()
    fade_in, fade_out = round(0.10 * RATE), round(0.045 * RATE)
    bed[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    bed[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    mix[start:stop] += bed * level


def build_audio():
    mix = np.zeros((TOTAL_FRAMES * SAMPLES_PER_FRAME, 2), dtype=np.float32)
    drag = first_at(662)
    music(mix, 0, drag, 0.44)
    music(mix, SLATES[1][0], SHOTS[-1].first, 0.41)
    for line in DIALOGUE:
        start, stop = line.first * SAMPLES_PER_FRAME, line.last * SAMPLES_PER_FRAME
        mix[start:stop] *= 0.56
    for start, _, _ in SLATES:
        effect(mix, "snd_select.wav", start, 0.52)

    effect(mix, "snd_bump.wav", first_at(108), 0.42, -0.2)
    for step in (138, 171, 211, 259):
        frame = first_at(step)
        effect(mix, "snd_bump.wav", frame, 0.27, 0.1)
        effect(mix, "snd_power.wav", frame, 0.34, 0.1, 0.45)
    effect(mix, "snd_magicsprinkle.wav", first_at(259) + 3, 0.20, 0.2, 0.50)
    effect(mix, "snd_lancerhonk.wav", first_at(366) + 4, 0.71, 0.42)
    effect(mix, "snd_bump.wav", first_at(445), 0.61, 0.12)
    effect(mix, "snd_bump.wav", first_at(513), 0.55, -0.12)
    effect(mix, "snd_bump.wav", first_at(636), 0.34, -0.12)
    effect(mix, "snd_bump.wav", drag, 0.75, 0.12)
    effect(mix, "snd_bump.wav", drag + 11, 0.47, -0.18)
    effect(mix, "snd_lancerhonk.wav", SHOTS[7].first + 4, 0.81, 0.38)
    effect(mix, "snd_bump.wav", SHOTS[-1].first, 0.76, -0.1)
    effect(mix, "snd_lancerlaugh.wav", SHOTS[-1].first + 8, 0.37, -0.46, 0.41)

    voices = {
        "ralsei": ("snd_txtral.wav", 0.53, 0.08),
        "susie": ("snd_txtsus.wav", 0.52, -0.16),
        "lancer": ("snd_txtlan.wav", 0.54, 0.21),
    }
    for line in DIALOGUE:
        name, volume, pan = voices[line.speaker]
        for offset, glyph in enumerate(line.writing()):
            if glyph.isalnum():
                effect(mix, name, line.first + offset, volume, pan, 1 / FPS)

    peak = float(np.max(np.abs(mix)))
    mix *= min(1.52, 0.84 / peak)
    pcm = np.rint(mix * 32767).astype("<i2")
    with wave.open(str(MIX), "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())


@lru_cache(maxsize=3)
def portrait(speaker):
    art = Image.open(ASSETS / "faces" / f"{speaker}.png").convert("RGBA")
    return art.crop(art.getbbox())


def centered(img, words, y, color=(255, 255, 255)):
    visual.writer(img, words, (img.width - len(words) * 8) // 2, y, color)


def overlay(img, frame):
    for first, last, slate in SLATES:
        if first <= frame < last:
            if first == 0:
                img.paste(visual.box(230, 83), (5, 62))
                centered(img, "What if Ralsei's scarf", 75)
                centered(img, "doubled with every step?", 93)
                centered(img, slate, 117, visual.MINT)
            else:
                img.paste(visual.box(106, 42), (67, 83))
                centered(img, slate, 94)
    for line in DIALOGUE:
        if not line.first <= frame < line.last:
            continue
        x, y, w, h = 5, 83, 230, 77
        img.paste(visual.box(w, h), (x, y))
        face = portrait(line.speaker)
        visual.paste(img, face, x + 8 + (52 - face.width) // 2, y + (h - face.height) // 2)
        left = frame - line.first + 1
        visual.writer(img, "*", x + 62, y + 14)
        for row, message in enumerate(line.rows):
            visual.writer(img, message[:max(0, left)], x + 75, y + 14 + row * 18)
            left -= len(message) + 1
    return img


def frames(edition):
    for shot in SHOTS:
        for frame in range(shot.first, shot.last):
            img = visual.portrait_frame(shot.source_frame(frame) / FPS).convert("RGB")
            yield overlay(img, frame)


def make_preview(edition, destination):
    checks = {0, 155, 206, 234, 309, 368, 422, 442, 552, 600, 660, 738, 768, 809}
    size, _ = FORMATS[edition]
    thumb_w = 136 if edition == "shorts" else 160
    thumb_h = round(size[1] * thumb_w / size[0])
    sheet = Image.new("RGB", (7 * (thumb_w + 4), 2 * (thumb_h + 19)), (37, 35, 41))
    index = 0
    draw = ImageDraw.Draw(sheet)
    for frame, img in enumerate(frames(edition)):
        if frame not in checks:
            continue
        x, y = (index % 7) * (thumb_w + 4), (index // 7) * (thumb_h + 19)
        sheet.paste(img.resize((thumb_w, thumb_h), Image.Resampling.NEAREST), (x, y))
        draw.text((x + 3, y + thumb_h + 2), f"{frame / FPS:.2f}s", fill="white")
        index += 1
    sheet.save(destination)


def encode(edition):
    (width, height), (w, h) = FORMATS[edition]
    destination = OUT / f"{edition}-ng-v2.mp4"
    partial = destination.with_suffix(".partial.mp4")
    args = [
        "ffmpeg", "-nostdin", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
        "-framerate", str(FPS), "-i", "pipe:0", "-i", str(MIX),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", f"scale={w}:{h}:flags=neighbor:out_color_matrix=bt709,setsar=1,fps=60",
        "-c:v", "libx264", "-threads", "6", "-crf", "14", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709",
        "-color_primaries", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-ar", str(RATE),
        "-movflags", "+faststart", "-metadata", f"title={TITLE}", str(partial),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for img in frames(edition):
            encoder.stdin.write(img.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"{edition} encoder failed")
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(partial),
    ]))
    video, audio = probe["streams"]
    if (
        (video["width"], video["height"]) != (w, h)
        or int(video["nb_frames"]) != TOTAL_FRAMES * 2
        or video["avg_frame_rate"] != "60/1"
        or audio["codec_name"] != "aac"
        or audio["channels"] != 2
        or float(probe["format"]["duration"]) != TOTAL_FRAMES / FPS
    ):
        raise ValueError(f"Unexpected {edition} delivery stream")
    partial.replace(destination)
    print(destination, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    options = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    build_audio()
    if options.preview:
        for name in FORMATS:
            make_preview(name, OUT / f"edit-{name}.png")
    else:
        encode("shorts")
