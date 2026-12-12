"""Measure the approved portrait revision directly from a pair of local exports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

MASTER = "2000b6f5c49bc3e75a4f89e1da919cf38320697279f6c38af3b0e6631deec6ec"
PCM = "cc162241b9f78a200c8d58960be408460a00fa5e827cd7c86f9a083eb72da236"
# Use bright shots exposing both edges of the gameplay band.
SAMPLES = (1.2, 45.53, 47.3, 54.3, 67.7, 70.5, 80.1)
GATE = 45.53


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-v", "error", *args, "-"])


def inspect(path, size):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", path
    ]))
    v, a = data["streams"]
    require((v["width"], v["height"]) == size, f"{path} dimensions changed")
    require(v["avg_frame_rate"] == "30/1" and int(v["nb_frames"]) == 2760
            and float(v["duration"]) == 92, f"{path} timeline changed")
    require(a["channels"] == 2 and a["sample_rate"] == "48000", f"{path} audio format changed")
    audio = hashlib.sha256(ff("-i", path, "-map", "0:a", "-f", "s16le")).hexdigest()
    require(audio == PCM, f"{path} audio differs from the approved mix")
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "pcm_sha256": audio, "size": size, "frames": 2760, "fps": 30, "seconds": 92}


def gray(path, sec, width):
    raw = ff("-ss", str(sec), "-i", path, "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo")
    return np.frombuffer(raw, np.uint8).reshape(-1, width)


def register(short, game, sec):
    # Find visible image edges below the title and above the lower matte.
    rows = np.flatnonzero(short.mean(axis=1) > 4)
    band = rows[(rows >= 584) & (rows < 1340)]
    require(len(band), f"{sec}s missing picture")
    top, end = int(band[0]), int(band[-1]) + 1
    require((top, end) == (596, 1326), f"{sec}s game band y={top} height={end-top}")
    scene = Image.fromarray(short[top:end])
    base = np.array(Image.fromarray(game).resize((640, 360), Image.Resampling.BOX), np.int16)
    # Compare a central strip, clear of the ACT writer. Fit the pan independently.
    errors = []
    for width in (500, 520, 530, 532, 533, 534, 536, 538, 550, 580, 640):
        patch = np.array(scene.resize((width, 360), Image.Resampling.BOX), np.int16)[100:275:4, ::3]
        for x in range(641 - width):
            delta = base[100:275:4, x:x + width:3] - patch
            errors.append((float(np.abs(delta).mean()), width, x))
    score, width, offset = min(errors)
    require(abs(width - 533) <= 1 and score < 8,
            f"{sec}s source width {width}, mean error {score:.3f}")
    if sec == GATE:
        # The gate reticle extends to source column 578. Leave room at the right.
        require(offset + width >= 588, "first gate reticle loses its right margin")
    return {"time": sec, "top": top, "height": end - top, "estimated_source_width": width,
            "estimated_source_left": offset, "mean_luma_error": round(score, 3)}


def check(game, short):
    files = {"general": inspect(game, (1280, 720)), "shorts": inspect(short, (1080, 1920))}
    require(files["general"]["sha256"] == MASTER, "approved landscape master changed")
    samples = [register(gray(short, t, 1080), gray(game, t, 1280), t) for t in SAMPLES]
    return {"files": files, "height_gain_pct": round((730 / 608 - 1) * 100, 2), "samples": samples}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("general", type=Path)
    parser.add_argument("shorts", type=Path)
    args = parser.parse_args()
    try:
        report = check(args.general, args.shorts)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
