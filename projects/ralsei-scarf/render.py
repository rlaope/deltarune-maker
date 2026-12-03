"""Render each camera at game resolution, then enlarge the pixel grid for delivery."""
from pathlib import Path
import argparse
import os
import subprocess

from story import DURATION, FPS, TOTAL_FRAMES

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
FORMATS = {"shorts": (2160, 3840)}
TITLE = "What If Ralsei’s Scarf Doubled With Every Step?"


def pixels(edition):
    import visual
    draw = visual.frame if edition == "gameplay" else visual.portrait_frame
    first = draw(0).convert("RGB")
    width, height = first.size
    target_w, target_h = FORMATS[edition]
    if abs((width / height) / (target_w / target_h) - 1) > .015:
        raise ValueError(f"{edition} camera yields {first.size} for {target_w}x{target_h}")
    destination = OUT / f"{edition}-scene.mkv"
    temp = destination.with_suffix(".partial.mkv")
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{width}x{height}", "-r", str(FPS), "-i", "pipe:0",
            "-an", "-c:v", "ffv1", "-level", "3", "-threads", "2", str(temp)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as pipe:
        try:
            for tick in range(TOTAL_FRAMES):
                frame = first if tick == 0 else draw(tick / FPS).convert("RGB")
                if frame.size != first.size:
                    raise ValueError(f"Camera size changed at tick {tick}: {frame.size}")
                pipe.stdin.write(frame.tobytes())
        finally:
            pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError(f"Could not render {edition}")
    temp.replace(destination)


def encode(edition):
    w, h = FORMATS[edition]
    target = OUT / f"{edition}-v5.mp4"
    temp = target.with_suffix(".partial.mp4")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-y",
            "-i", str(OUT / f"{edition}-scene.mkv"), "-i", str(OUT / "mix.wav"),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", f"scale={w}:{h}:flags=neighbor:out_color_matrix=bt709,setsar=1,fps=60",
            "-c:v", "libx264", "-threads", "6", "-preset", "veryfast", "-crf", "14",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709",
            "-color_primaries", "bt709", "-color_range", "tv",
            "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-ar", "48000",
            "-t", str(DURATION), "-movflags", "+faststart", "-metadata", f"title={TITLE}", str(temp)]
    subprocess.run(args, check=True)
    actual = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v",
                  "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(temp)]))
    if actual != TOTAL_FRAMES * 2:
        raise ValueError(f"{edition} has {actual} frames")
    os.replace(temp, target)
    print(target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["pixels", "encode", "both"], default="both", nargs="?")
    phase = parser.parse_args().phase
    OUT.mkdir(exist_ok=True)
    for action in ([pixels, encode] if phase == "both" else [pixels if phase == "pixels" else encode]):
        action("shorts")
