"""Native BW bitmap glyphs and advances, from Kermalis/PokemonBattleEngine."""

from pathlib import Path
import json
from functools import lru_cache
from PIL import Image

ROOT = Path(__file__).parent / "assets/battle"
ATLAS = Image.open(ROOT / "font.png").convert("RGBA")
BOXES = json.loads((ROOT / "font.json").read_text())


@lru_cache(maxsize=None)
def glyph(ch, font, light):
    boxes = BOXES[font]
    im = ATLAS.crop(boxes.get(ch, boxes.get("?", (0, 0, 3, 12))))
    if font == "msg":
        main, shadow = (
            ((255, 255, 255), (99, 99, 107))
            if light
            else ((66, 66, 74), (198, 198, 206))
        )
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                if a:
                    im.putpixel((x, y), (*(main if r else shadow), 255))
    return im


def draw(im, text, x, y, light=True, font="msg"):
    left = x
    for c in text:
        if c == "\n":
            x = left
            y += 16
            continue
        g = glyph(c, font, light)
        im.paste(g, (round(x), round(y)), g)
        x += g.width
    return x


def width(text, font="msg"):
    return max(
        sum(glyph(c, font, True).width for c in line) for line in text.split("\n")
    )
