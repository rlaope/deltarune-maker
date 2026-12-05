"""Chapter 2 dialogue using native fnt_main, border cels and Susie portraits."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parent / "assets/dialogue"
METRICS = json.loads((ART / "glyphs.json").read_text())
NEAREST = Image.Resampling.NEAREST
MUTED = set(" &^!.,?:/\\|*\n")


@lru_cache(None)
def art(name):
    with Image.open(ART / (name + ".png")) as im:
        return im.convert("RGBA")


@lru_cache(None)
def schedule(text, first=0):
    """60 Hz reveal frames, shared with voice events."""
    ticks = []
    for char in text:
        ticks.append(first)
        first += (1 if char == " " else 2) + (
            4 if char == "," else 6 if char in ".?!" else 0
        )
    return tuple(ticks)


@lru_cache(None)
def panel(w, h, dark, gem):
    if not dark:
        im = Image.new("RGBA", (w, h), "white")
        ImageDraw.Draw(im).rectangle((3, 3, w - 4, h - 4), fill="black")
        return im
    im = Image.new("RGBA", (w, h))
    ImageDraw.Draw(im).rectangle((7, 7, w - 8, h - 8), fill="black")
    top = art("box-top").resize((w - 32, 16), NEAREST)
    left = art("box-left").resize((16, h - 32), NEAREST)
    im.alpha_composite(top, (16, 0))
    im.alpha_composite(top.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (16, h - 16))
    im.alpha_composite(left, (0, 16))
    im.alpha_composite(left.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (w - 16, 16))
    tile = art(f"corner-{gem}").resize((16, 16), NEAREST)
    im.alpha_composite(tile)
    im.alpha_composite(tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (w - 16, 0))
    im.alpha_composite(tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, h - 16))
    im.alpha_composite(tile.transpose(Image.Transpose.ROTATE_180), (w - 16, h - 16))
    return im


@lru_cache(None)
def glyph(char):
    indexed = {"é": "e", "’": "'"}.get(char, char)
    x, y, w, h, advance, dx = METRICS.get(str(ord(indexed)), METRICS["63"])
    sprite = art("main").crop((x, y, x + w, y + h))
    if char == "é":
        # fnt_main doesn't include the accent used in the Pokémon wordmark.
        ImageDraw.Draw(sprite).line((2, 3, 4, 1), fill="white")
    return sprite, dx


def write(im, row, x, y):
    for i, c in enumerate(row):
        if c != " ":
            sprite, dx = glyph(c)
            im.alpha_composite(sprite, (x + i * 8 + dx, y))


@lru_cache(None)
def lip_ticks(text):
    begins = []
    for char, tick in zip(text, schedule(text)):
        if char not in MUTED and (not begins or tick - begins[-1] >= 16):
            begins.append(tick)
    return tuple(begins)


def draw(im, t, start, lines, pose="neutral", dark=False):
    """Draw directly on a 256x192 or 320x240 game canvas and return it."""
    if t < start:
        return im
    if isinstance(lines, str):
        lines = lines.splitlines()
    tick = int((t - start) * 60 + 1e-6)
    if im.width >= 320:
        w, h = (297, 84) if dark else (289, 76)
        face_x, face_y = (22, 19) if dark else (16, 15)
        star_x, top = (75, 14) if dark else (71, 10)
    else:
        w, h = im.width - 8, 70
        face_x, face_y = 12, 11
        star_x, top = 62, 13
    box = panel(w, h, dark, tick // 20 % 8 if dark else 0).copy()
    x = star_x + 16
    rows = [row for line in lines for row in textwrap.wrap(line, (w - x - 9) // 8)]
    text = " ".join(rows)
    visible = bisect_right(schedule(text), tick)
    mouths = lip_ticks(text)
    lip = bisect_right(mouths, tick) - 1
    talking = visible < len(text) and lip >= 0 and tick - mouths[lip] < 8
    expression = {"surprised": "surprise"}.get(pose, pose)
    portrait = art(expression + ("-talk" if talking else "-rest"))
    box.alpha_composite(portrait, (face_x, face_y))
    write(box, "*", star_x, top)
    for n, row in enumerate(rows):
        write(box, row[: max(0, visible)], x, top + 18 * n)
        visible -= len(row) + 1
    factor = max(1, im.width / 320)
    if factor > 1:
        box = box.resize((round(w * factor), round(h * factor)), NEAREST)
    margin = 1 if dark else 6
    im.paste(
        box,
        ((im.width - box.width) // 2, im.height - box.height - round(margin * factor)),
        box,
    )
    return im
