"""Render the two editions from one 60 Hz timeline, using nearest pixel sampling."""

from functools import lru_cache
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os
import subprocess
import sys
from PIL import Image, ImageEnhance
import bwfont
import dex
import check_scene
import world

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
FPS = 60
BATTLE_START = world.SCHOOL_END + 21.90
BATTLE_SHIFT = BATTLE_START - 25
SECONDS = BATTLE_SHIFT + 62.5
SIZE = (768, 576)
TITLE = "Susie Chose Kris as Her Starter Pokémon"
SHORT_HEADER = "DELTARUNE × Pokémon Black & White"
NEAREST = Image.Resampling.NEAREST


@lru_cache(maxsize=1)
def encounter():
    import world

    return (
        world.frame(BATTLE_START - 1 / FPS).convert("RGB").resize((256, 192), NEAREST)
    )


def frame(elapsed):
    # Map the original battle clock to its new position after the prologue.
    t = elapsed - BATTLE_SHIFT
    if elapsed < BATTLE_START:
        import world

        im = world.frame(elapsed)
    elif t < 52:
        import battle

        im = battle.frame(t, encounter())
    elif t < 58.8:
        import battle

        im = dex.frame(t, battle.berdly(t))
    else:
        import world

        im = world.outro(t)
        gain = min(dex.ramp((t - 58.8) / 0.22), dex.ramp((62.5 - t) / 0.35))
        if gain < 1:
            im = ImageEnhance.Brightness(im).enhance(gain)
    assert im.width * 3 == im.height * 4, im.size
    return im.convert("RGB").resize(SIZE, NEAREST)


def make_header():
    im = Image.new("RGB", (216, 20))
    bwfont.draw(im, SHORT_HEADER, (216 - bwfont.width(SHORT_HEADER)) // 2, 4)
    im.resize((1080, 100), NEAREST).save(OUT / "header.png")


def source():
    check_scene.verify_picture()
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "768x576",
            "-pix_fmt",
            "rgb24",
            "-framerate",
            str(FPS),
            "-i",
            "pipe:0",
            "-c:v",
            "libx264rgb",
            "-crf",
            "0",
            "-threads",
            "3",
            "-preset",
            "ultrafast",
            str(OUT / "native.mkv"),
        ],
        stdin=subprocess.PIPE,
    )
    try:
        for i in range(round(SECONDS * FPS)):
            proc.stdin.write(frame(i / FPS).tobytes())
    finally:
        proc.stdin.close()
        result = proc.wait()
    if result:
        raise RuntimeError("Failed native capture")


def encode(name):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(OUT / "native.mkv")]
    if name == "shorts":
        # Four output pixels per DS pixel with the whole playfield above the app caption.
        cmd += [
            "-i",
            str(OUT / "header.png"),
            "-filter_complex_threads",
            "2",
            "-filter_complex",
            "[0:v]scale=1024:768:flags=neighbor:out_color_matrix=bt709,format=yuv420p,"
            "pad=1080:1920:28:540[base];[base][1:v]overlay=0:422,setsar=1",
        ]
    else:
        cmd += [
            "-filter_threads",
            "2",
            "-vf",
            "scale=1536:1152:flags=neighbor:out_color_matrix=bt709,setsar=1",
        ]
    subprocess.run(
        cmd
        + [
            "-an",
            "-r",
            str(FPS),
            "-t",
            str(SECONDS),
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "ultrafast",
            "-crf",
            "13",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            str(OUT / (name + "-video.mp4")),
        ],
        check=True,
    )


def mux(name):
    path = OUT / (name + ".mp4")
    tmp = path.with_suffix(".tmp.mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(OUT / (name + "-video.mp4")),
            "-i",
            str(ROOT / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-t",
            str(SECONDS),
            "-movflags",
            "+faststart",
            "-metadata",
            "title=" + TITLE,
            str(tmp),
        ],
        check=True,
    )
    os.replace(tmp, path)


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        if "--mux-only" not in sys.argv:
            source()
            make_header()
            list(pool.map(encode, ["shorts", "gameplay"]))
        if "--video-only" not in sys.argv:
            check_scene.verify_mix(SECONDS)
            list(pool.map(mux, ["shorts", "gameplay"]))
