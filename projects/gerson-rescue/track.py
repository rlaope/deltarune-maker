# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Composite Frisk's original face over the Knight on the supplied meme.

Track coordinates use the 360 × 264 active image at y=188 in a 360 × 640
reference. Angular values are clockwise degrees. A track starts and ends
on explicit source frame numbers, including single-frame cuts.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
from dataclasses import dataclass
import functools
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PICTURE_TOP = 188

# frame, center x/y (relative to picture), sprite width, height, angle, view
# View is a held cel. The six geometry columns interpolate within each cut.
TRACKS = {
    "opening": [
        (0, 226, 124, 154, 123, 0, "front"),
        (25, 226, 124, 154, 123, 0, "front"),
        (26, 224, 129, 167, 131, 0, "front"),
        (81, 225, 129, 167, 131, 0, "front"),
        (149, 234, 130, 168, 131, 0, "front"),
    ],
    "hall": [
        (151, 309, 73, 29, 25, 0, "front"),
        (154, 309, 73, 29, 25, 0, "front"),
        (155, 306, 72, 30, 26, 0, "front"),
        (156, 303, 71, 30, 26, 0, "front"),
        (157, 303, 71, 30, 26, 0, "front"),
        (158, 301, 70, 35, 28, 0, "front"),
        (159, 290, 66, 36, 29, 0, "front"),
        (160, 290, 66, 36, 29, 0, "front"),
        (161, 285, 66, 40, 33, -3, "front"),
        (162, 285, 66, 40, 33, -3, "front"),
        (163, 272, 69, 43, 35, -4, "front"),
        (164, 272, 69, 43, 35, -4, "front"),
        (165, 254, 58, 46, 39, -4, "front"),
        (166, 240, 60, 48, 40, -4, "front"),
        (168, 240, 60, 48, 40, -4, "front"),
        (169, 229, 58, 50, 42, -4, "front"),
        (172, 229, 58, 50, 42, -4, "front"),
        (173, 221, 64, 53, 43, 1, "front"),
        (174, 216, 64, 54, 44, 1, "front"),
        (175, 216, 65, 54, 45, 1, "front"),
        (176, 216, 71, 54, 46, 0, "front"),
        (177, 216, 71, 54, 46, 0, "front"),
        (178, 223, 77, 55, 49, 4, "front"),
        (179, 223, 77, 55, 49, 4, "front"),
        (180, 237, 85, 45, 53, 10, "front"),
        (181, 264, 82, 28, 53, 0, "right"),
        (183, 264, 82, 28, 53, 0, "right"),
        (184, 276, 77, 21, 49, 2, "right"),
        (186, 276, 77, 21, 49, 2, "right"),
        (187, 276, 76, 17, 47, 4, "right"),
        (188, 276, 76, 17, 47, 4, "right"),
        (189, 270, 75, 17, 43, 8, "right"),
        (190, 254, 76, 18, 42, 15, "right"),
        (191, 245, 89, 22, 40, 19, "right"),
        (194, 245, 89, 22, 40, 19, "right"),
        (195, 239, 114, 23, 37, 22, "right"),
        (196, 233, 148, 24, 33, 23, "right"),
        (198, 233, 148, 24, 33, 23, "right"),
        (199, 248, 163, 20, 29, 26, "right"),
        (200, 248, 163, 20, 29, 26, "right"),
        (201, 251, 203, 17, 27, 30, "right"),
        (202, 252, 231, 13, 22, 30, "right"),
    ],
    "ring": [
        (206, 78, 141, 19, 16, -7, "front"),
        (210, 76, 144, 18, 16, -7, "front"),
        (213, 78, 149, 20, 17, -7, "front"),
        (217, 77, 156, 22, 19, -6, "front"),
        (219, 79, 147, 23, 20, 0, "front"),
        (221, 80, 148, 24, 22, 0, "front"),
        (223, 83, 124, 25, 22, 0, "front"),
        (225, 91, 101, 24, 22, 0, "front"),
        (227, 82, 92, 28, 23, -4, "front"),
        (229, 87, 94, 27, 24, -4, "front"),
        (231, 91, 102, 28, 24, -5, "front"),
        (233, 104, 102, 32, 27, -8, "front"),
        (235, 114, 75, 34, 28, -5, "front"),
        (237, 117, 64, 36, 31, -1, "front"),
        (239, 124, 63, 35, 31, -2, "front"),
        (240, 110, 82, 34, 31, 1, "front"),
        (241, 118, 69, 37, 33, 6, "front"),
        (242, 113, 71, 36, 33, 3, "front"),
        (243, 124, 74, 39, 34, 4, "front"),
        (244, 132, 85, 41, 34, 3, "front"),
        (245, 132, 85, 41, 34, 3, "front"),
    ],
    "flip-wide": [
        (249, 191, 155, 19, 12, -68, "right"),
        (250, 191, 155, 19, 12, -68, "right"),
        (251, 178, 153, 20, 13, -73, "right"),
        (252, 178, 153, 20, 13, -73, "right"),
        (253, 161, 169, 19, 14, -82, "right"),
        (254, 161, 169, 19, 14, -82, "right"),
        (255, 174, 187, 18, 13, -99, "right"),
        (256, 160, 194, 17, 12, -128, "right"),
        (258, 160, 194, 17, 12, -128, "right"),
        (259, 169, 199, 19, 12, -125, "right"),
        (261, 159, 199, 18, 12, -129, "right"),
        (264, 154, 200, 18, 10, -130, "right"),
        (266, 149, 198, 18, 10, -130, "right"),
        (269, 149, 198, 18, 10, -130, "right"),
        (272, 137, 201, 17, 10, -136, "right"),
        (275, 138, 202, 17, 10, -136, "right"),
    ],
    "flip-cut": [
        (344, 30, 158, 53, 45, -154, "front"),
        (345, 32, 152, 55, 46, -155, "front"),
        (346, 32, 152, 55, 46, -155, "front"),
        (347, 74, 155, 58, 47, -167, "front"),
        (348, 86, 169, 57, 46, -166, "front"),
        (349, 86, 169, 57, 46, -166, "front"),
        (350, 152, 176, 58, 48, -155, "front"),
        (351, 177, 186, 65, 49, -156, "front"),
        (352, 227, 165, 64, 49, -140, "front"),
        (353, 227, 165, 64, 49, -140, "front"),
        (354, 246, 145, 62, 53, -134, "front"),
        (356, 246, 145, 62, 53, -134, "front"),
        (357, 284, 137, 69, 55, -122, "front"),
        (358, 284, 137, 69, 55, -122, "front"),
        (359, 287, 147, 73, 59, -118, "front"),
        (360, 286, 153, 73, 59, -116, "front"),
        (361, 286, 153, 73, 59, -116, "front"),
        (362, 289, 167, 71, 58, -110, "front"),
        (363, 288, 174, 72, 35, -102, "left"),
        (364, 288, 174, 72, 35, -102, "left"),
        (365, 290, 185, 59, 31, -102, "left"),
        (366, 297, 183, 59, 32, -98, "left"),
        (367, 295, 159, 39, 26, -98, "left"),
        (368, 295, 159, 39, 26, -98, "left"),
        (369, 291, 164, 36, 24, -96, "left"),
        (371, 291, 164, 36, 24, -96, "left"),
        (372, 282, 136, 43, 27, -83, "left"),
        (373, 282, 136, 43, 27, -83, "left"),
    ],
    "street-left-offscreen": [
        (380, -22, 148, 37, 27, -134, "front"),
        (381, 61, 258, 43, 37, -120, "front"),
    ],
    "street-swing": [
        (384, 234, 257, 33, 28, -71, "front"),
        (385, 241, 252, 37, 29, -59, "front"),
        (386, 308, 252, 42, 35, -32, "front"),
        (387, 372, 118, 43, 36, 24, "front"),
        (388, 372, 118, 43, 36, 24, "front"),
        (389, 307, 44, 35, 30, 44, "front"),
        (390, 315, 9, 27, 22, 26, "front"),
        (391, 283, 4, 22, 18, 20, "front"),
        (392, 258, 3, 14, 12, -3, "front"),
        (393, 248, 9, 11, 9, 1, "front"),
        (394, 250, 9, 9, 7, 6, "front"),
    ],
    "dungeon": [
        (541, 210, 90, 72, 62, -6, "front"),
        (542, 210, 90, 72, 62, -6, "front"),
        (548, 210, 90, 72, 62, -6, "front"),
        (554, 213, 90, 72, 62, -6, "front"),
        (563, 213, 90, 72, 62, -6, "front"),
        (568, 208, 89, 71, 60, -8, "front"),
        (569, 270, 71, 70, 58, 21, "front"),
        (570, 271, 71, 70, 58, 21, "front"),
        (571, 349, 79, 64, 56, 35, "front"),
        (572, 356, 77, 61, 53, 57, "front"),
        (573, 365, 108, 60, 49, 82, "front"),
        (574, 363, 143, 58, 50, 106, "front"),
        (575, 346, 169, 55, 49, 132, "front"),
        (576, 313, 141, 57, 48, 136, "front"),
    ],
}


@dataclass(frozen=True)
class Key:
    frame: int
    x: float
    y: float
    w: float
    h: float
    angle: float
    view: str


def frame_key(track: list[Key], frame: int) -> Key | None:
    if not track[0].frame <= frame <= track[-1].frame:
        return None
    i = bisect_right([p.frame for p in track], frame) - 1
    left = track[i]
    if left.frame == frame or i == len(track) - 1:
        return left
    right = track[i + 1]
    t = (frame - left.frame) / (right.frame - left.frame)
    geometry = [
        getattr(left, name) * (1.0 - t) + getattr(right, name) * t
        for name in ("x", "y", "w", "h", "angle")
    ]
    return Key(frame, *geometry, left.view)


@functools.cache
def face(view: str) -> np.ndarray:
    return np.array(Image.open(HERE / "assets" / "frisk" / f"{view}-0.png").convert("RGBA").crop((0, 1, 19, 16)))


def preserve_foreground(part: np.ndarray, shot: str, frame: int, scale: float) -> np.ndarray:
    """Protect source red ring ropes and contrasting Gerson foreground cels."""
    b, g, r = [layer.astype(np.int16) for layer in cv2.split(part)]
    red_rope = (r > 64) & (r - g > 24) & (r - b > 20)
    green = (g > 49) & (g - r > 15) & (g - b > 7)
    plume = (r > 110) & (r - g > 37) & (b - g > 32)
    mask = np.zeros(part.shape[:2], dtype=np.uint8)
    if shot == "ring":
        mask = red_rope.astype(np.uint8)
        # In the drop-kick shot the foreground reaches the Knight's chin.
        if frame >= 240:
            mask |= (green | plume).astype(np.uint8)
    elif shot in {"hall", "flip-wide", "dungeon"}:
        mask = (green | plume).astype(np.uint8)
    return cv2.dilate(mask, np.ones((max(1, round(scale)),) * 2, np.uint8)).astype(bool)


def erase_opening_face(frame: np.ndarray, scale: float) -> None:
    x0, x1 = round(128 * scale), round(358 * scale)
    y0, y1 = round((PICTURE_TOP + 53) * scale), round((PICTURE_TOP + 201) * scale)
    sample = frame[y0:y1, x0:x1]
    bright = (np.min(sample, axis=2) > 168) & (np.ptp(sample, axis=2) < 37)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(bright.astype(np.uint8), 8)
    if count < 2:
        return
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[largest, cv2.CC_STAT_AREA] < 200 * scale * scale:
        return
    old = (labels == largest).astype(np.uint8)
    diameter = max(3, round(scale * 2))
    old = cv2.dilate(old, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (diameter, diameter)))
    sample[old != 0] = (2, 2, 2)


def erase_local_face(
    patch: np.ndarray,
    foreground: np.ndarray,
    center_x: float,
    center_y: float,
    full_w: int,
    full_h: int,
    angle: float,
    shot: str,
    frame: int,
    scale: float,
) -> None:
    """Clear the old mask highlights that would peek out around the new face."""
    if shot in {"opening", "flip-wide"}:
        return
    # Threshold mode avoids bleaching white background adjoining the head.
    bright = (np.min(patch, axis=2) > 139) & (np.ptp(patch, axis=2) < 68)
    # A narrow side-profile opening often reaches one edge of the new cel.
    yy, xx = np.ogrid[:patch.shape[0], :patch.shape[1]]
    yr = max(full_h * .53, 1)
    xr = max(full_w * .51, 1)
    theta = np.deg2rad(angle)
    dx, dy = xx - center_x, yy - center_y
    along = np.cos(theta) * dx + np.sin(theta) * dy
    across = -np.sin(theta) * dx + np.cos(theta) * dy
    inside = (along / xr) ** 2 + (across / yr) ** 2 <= 1
    if shot == "dungeon":
        yr = max(full_h * .71, 1)
        xr = max(full_w * .60, 1)
        inside = ((xx - center_x) / xr) ** 2 + ((yy - center_y - full_h * .12) / yr) ** 2 <= 1
    strong_backs = np.min(patch, axis=2) < 52
    nearby_black = cv2.dilate(strong_backs.astype(np.uint8), np.ones((max(3, round(scale * 4)),) * 2, np.uint8)).astype(bool)
    if shot == "hall":
        nearby_black = np.ones_like(nearby_black)
    old = (bright & inside & nearby_black & ~foreground).astype(np.uint8)
    if shot == "flip-cut":
        count, labels, stats, centers = cv2.connectedComponentsWithStats(bright.astype(np.uint8), 8)
        eligible = []
        for i in range(1, count):
            lx, ly, ww, hh, area = stats[i]
            if area < 20 * scale ** 2 or area > 4700 * scale ** 2:
                continue
            if abs(centers[i][0] - center_x) > 17 * scale or abs(centers[i][1] - center_y) > 15 * scale:
                continue
            if ly == 0 or ly + hh == patch.shape[0]:
                continue
            if lx + ww == patch.shape[1] and frame != 344:
                continue
            eligible.append(i)
        if eligible:
            best = min(eligible, key=lambda i: np.linalg.norm(centers[i] - (center_x, center_y)))
            old = (labels == best).astype(np.uint8)
    diameter = max(1, round(scale))
    old = cv2.dilate(old, np.ones((diameter, diameter), np.uint8)).astype(bool)
    if shot == "ring" and frame >= 241:
        # Render below the light glove actually in front of the mask.
        below_chin = yy > center_y + full_h * .30
        old &= ~below_chin
    patch[old & ~foreground] = (2, 2, 2)


def composite(frame: np.ndarray, key: Key, shot: str, scale: float) -> None:
    if shot == "opening":
        erase_opening_face(frame, scale)
    art = face(key.view)
    w = max(1, round(key.w * scale))
    h = max(1, round(key.h * scale))
    # Only nearest-neighbor resampling is used for Frisk's original cel.
    art = cv2.resize(art, (w, h), interpolation=cv2.INTER_NEAREST)
    mid = (w / 2, h / 2)
    side = max(1, int(np.ceil(np.hypot(w, h))) + 2)
    transform = cv2.getRotationMatrix2D(mid, -key.angle, 1.0)
    transform[:, 2] += np.array((side / 2 - mid[0], side / 2 - mid[1]))
    art = cv2.warpAffine(art, transform, (side, side), flags=cv2.INTER_NEAREST)
    x = round(key.x * scale - side / 2)
    y = round((key.y + PICTURE_TOP) * scale - side / 2)
    left, right = max(round(11 * scale) if key.frame < 411 else 0, x), min(frame.shape[1], x + side)
    top, bottom = max(round(PICTURE_TOP * scale), y), min(round((PICTURE_TOP + 264) * scale), y + side)
    if left >= right or top >= bottom:
        return
    clipped = art[top - y:bottom - y, left - x:right - x]
    alpha = clipped[:, :, 3] != 0
    patch = frame[top:bottom, left:right]
    protect = preserve_foreground(patch, shot, key.frame, scale)
    center_x = key.x * scale - left
    center_y = (key.y + PICTURE_TOP) * scale - top
    if shot == "dungeon" and key.frame == 541:
        yy, xx = np.ogrid[:patch.shape[0], :patch.shape[1]]
        protect |= yy < center_y + h * .08 - .44 * (xx - center_x)
    erase_local_face(patch, protect, center_x, center_y, w, h, key.angle, shot, key.frame, scale)
    if shot == "ring" and key.frame >= 241:
        yy, xx = np.ogrid[:patch.shape[0], :patch.shape[1]]
        gerson_glove = (
            (np.min(patch, axis=2) > 134)
            & (yy > center_y + h * .24)
            & (xx > center_x - w * .16)
        )
        protect |= gerson_glove
    visible = alpha & ~protect
    patch[visible] = clipped[visible, :3][:, ::-1]


def probe(source: Path) -> tuple[int, int]:
    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(source)],
        text=True,
    )
    width, height = (int(value) for value in info.strip().split(","))
    if width * 16 != height * 9:
        raise ValueError("expected the original portrait plate at 9:16")
    return width, height


def render(source: Path, output: Path, width: int, height: int) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    frame_bytes = width * height * 3
    scale = width / 360
    tracks = {name: [Key(*row) for row in rows] for name, rows in TRACKS.items()}
    decoder = subprocess.Popen([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(source), "-map", "0:v:0",
        "-pix_fmt", "bgr24", "-f", "rawvideo", "-",
    ], stdout=subprocess.PIPE)
    staging = output.with_name(output.stem + ".tmp" + output.suffix)
    encoder = subprocess.Popen([
        "ffmpeg", "-nostdin", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s:v", f"{width}x{height}", "-r", "30", "-i", "-",
        "-i", str(source), "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(staging),
    ], stdin=subprocess.PIPE)
    assert decoder.stdout is not None and encoder.stdin is not None
    n = 0
    changed = 0
    try:
        while raw := decoder.stdout.read(frame_bytes):
            if len(raw) != frame_bytes:
                raise ValueError(f"partial video frame at index {n}")
            for name, track in tracks.items():
                key = frame_key(track, n)
                if key is not None:
                    frame = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3).copy()
                    composite(frame, key, name, scale)
                    raw = frame.tobytes()
                    changed += 1
                    break
            encoder.stdin.write(raw)
            n += 1
    finally:
        decoder.stdout.close()
        encoder.stdin.close()
    decode_status = decoder.wait()
    encode_status = encoder.wait()
    if decode_status or encode_status:
        raise RuntimeError(f"decode status {decode_status}, encode status {encode_status}")
    if n != 703:
        raise ValueError(f"expected 703 source frames, read {n}")
    staging.replace(output)
    print(f"Rendered {n} frames, including {changed} tracked frames, to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Locally supplied 703-frame reference plate")
    parser.add_argument("output", nargs="?", type=Path, default=HERE / "out" / "edited.mp4")
    arguments = parser.parse_args()
    render(arguments.source, arguments.output, *probe(arguments.source))
