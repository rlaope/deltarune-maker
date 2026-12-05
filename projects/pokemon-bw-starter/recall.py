"""Starter recall after the name confirmation, timed in local seconds."""

from functools import lru_cache
import math
from pathlib import Path
from PIL import Image, ImageDraw

from world import body, character

ART = Path(__file__).parent / "assets"
NEAREST = Image.Resampling.NEAREST


@lru_cache(None)
def art(key):
    with Image.open(ART / (key + ".png")) as src:
        return src.convert("RGBA")


def ease(t, start, end):
    q = max(0.0, min(1.0, (t - start) / (end - start)))
    return q * q * (3 - 2 * q)


def paste(im, p, x, y):
    im.paste(p, (round(x), round(y)), p)


def shadow(im, x, y, scale=1):
    if scale > 0:
        ImageDraw.Draw(im, "RGBA").ellipse(
            (x - 9 * scale, y - 4 * scale, x + 9 * scale, y + 2 * scale),
            fill=(28, 18, 45, round(75 * scale)),
        )


def ball(im, x, y, open_by):
    p = art("battle/ball").resize((11, 11), NEAREST)
    if open_by <= 0.06:
        paste(im, p, x - 5, y - 5)
        return
    gap = round(5 * open_by)
    paste(im, p.crop((0, 0, 11, 5)), x - 5, y - 5 - gap)
    paste(im, p.crop((0, 5, 11, 11)), x - 5, y)
    ImageDraw.Draw(im).line((x - 4, y - 1 - gap, x - 4, y), fill=(53, 46, 46))


def draw(im, t):
    """Draw all actors on the clean room, from local 0.00 to 3.50 seconds."""
    x = round(150 - 19 * ease(t, 0, 0.38))
    if t < 0.38:
        character(im, "susie", x, 108, "right", int(t * 9) % 4, shadow=True)
    elif t < 1.77:
        shadow(im, x, 108)
        p = art("battle/susie_point_right-00")
        paste(im, p, x - 13, 67)
    elif t < 1.90 or t >= 3.27:
        character(im, "susie", x, 108, "right", shadow=True)
    else:
        shadow(im, x, 108)
        # Three open-jaw peaks align with the three syllables of snd_suslaugh.
        elapsed = t - 1.90
        open_jaw = any(a <= elapsed < a + 0.30 for a in (0, 0.43, 0.86))
        p = art("recall/susie-laugh-0" if open_jaw else "recall/susie-laugh-1")
        paste(im, p, x - 16, 63)

    bx, by = x + 20, 85
    if 0.38 <= t < 1.83:
        retract = ease(t, 1.68, 1.83)
        opened = ease(t, 0.64, 0.74) * (1 - ease(t, 1.23, 1.33))
        ball(im, round(bx - 15 * retract), round(by + 10 * retract), opened)

    if t < 0.70:
        character(im, "kris", 176, 108, "down", shadow=True)
    elif t < 1.25:
        p = ease(t, 0.88, 1.25)
        kx, ky = 176 + (bx - 176) * p, 89 + (by - 3 - 89) * p
        shadow(im, 176, 108, 1 - p)
        beam = ease(t, 0.70, 0.77)
        ray = (bx, by - 3, bx + (kx - bx) * beam, by - 3 + (ky - by + 3) * beam)
        d = ImageDraw.Draw(im, "RGBA")
        d.line(ray, fill=(254, 47, 59, 120), width=5)
        d.line(ray, fill=(255, 96, 102, 250), width=3)
        d.line(ray, fill=(255, 237, 210, 255))
        native, _ = body("kris", "down", 0, False)
        coloring = Image.new("RGBA", native.size, (255, 102, 120))
        coloring.putalpha(native.getchannel("A"))
        q = Image.blend(native, coloring, ease(t, 0.75, 0.91))
        q = q.resize(
            (max(1, round(q.width * (1 - p))), max(1, round(q.height * (1 - p)))),
            NEAREST,
        )
        paste(im, q, kx - q.width // 2, ky - q.height // 2)
    if 1.33 <= t < 1.62:
        q = ease(t, 1.33, 1.62)
        d = ImageDraw.Draw(im, "RGBA")
        for ang in (-1.8, -1.1, -0.35, 0.25):
            dx, dy = math.cos(ang), math.sin(ang)
            r = 6 + 6 * q
            d.line(
                (bx + dx * r, by + dy * r, bx + dx * (r + 2), by + dy * (r + 2)),
                fill=(255, 249, 175, round(255 * (1 - q))),
                width=2,
            )
    return im
