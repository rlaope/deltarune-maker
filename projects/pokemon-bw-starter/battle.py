"""BW single wild battle. Global timestamps sync to audio.py."""

from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi
from PIL import Image, ImageDraw
import bwfont as font

ROOT = Path(__file__).parent / "assets/battle"
N = Image.Resampling.NEAREST
WHITE = Image.new("RGB", (256, 192), "white")


@lru_cache(None)
def art(key):
    return Image.open(ROOT / (key + ".png")).convert("RGBA")


def sprite(key, i=0):
    return art(f"{key}-{i:02}")


def berdly(t):
    return sprite("berdlyb_idle", int(t * 6) % 5)


def u(t, a, b):
    return min(1, max(0, (t - a) / (b - a)))


def smooth(t, a, b):
    x = u(t, a, b)
    return x * x * (3 - 2 * x)


def mix(a, b, w):
    return tuple(x + (y - x) * w for x, y in zip(a, b))


def paste(im, p, x, y):
    im.paste(p, (round(x), round(y)), p)


def place(im, p, x, y, scale=1, anchor=0.5):
    size = (max(1, round(p.width * scale)), max(1, round(p.height * scale)))
    p = p.resize(size, N)
    paste(im, p, x - p.width / 2, y - p.height * anchor)


def tone(p, color, f):
    out = Image.blend(p, Image.new("RGBA", p.size, color), min(1, max(0, f)))
    out.putalpha(p.getchannel("A"))
    return out


def transition(t, world):
    # Two subdued pulses then radial extrusion out of the grass into white.
    p = world.resize((256, 192), N).convert("RGB")
    flash = 0.31 * max(0, 1 - abs(t - 25.18) / 0.18) + 0.27 * max(
        0, 1 - abs(t - 25.59) / 0.19
    )
    strength = smooth(t, 25.69, 26.26)
    if strength:
        base = p.copy()
        for i in range(1, 13):
            q = 1 / (1 + strength * i * 0.12)
            tile = base.transform(
                base.size,
                Image.Transform.AFFINE,
                (q, 0, 128 * (1 - q), 0, q, 94 * (1 - q)),
                N,
            )
            p = Image.blend(p, tile, 0.14)
    return Image.blend(p, WHITE, max(flash, smooth(t, 25.91, 26.30)))


# Coordinates are far platform and near platform centers/width, then horizon.
FAR = (130, 118, 193, -84, 290, 310, 62)
REVEAL = (187, 93, 140, 59, 183, 264, 53)
THROW = (211, 90, 89, 127, 133, 140, 64)
STANDARD = (190, 80, 132, 64, 167, 246, 43)
ACT = (183, 81, 116, 79, 143, 192, 54)
CATCH = (129, 120, 194, -66, 292, 301, 54)
CAMERAS = [
    (26.44, (188, 131, 261, -110, 311, 330, 61)),
    (27.3, FAR),
    (28.35, REVEAL),
    (29.8, REVEAL),
    (30.95, THROW),
    (32.21, THROW),
    (34.15, STANDARD),
    (38.3, STANDARD),
    (39.05, ACT),
    (40.18, ACT),
    (41.25, REVEAL),
    (43.05, REVEAL),
    (44.08, (163, 105, 167, 21, 212, 275, 51)),
    (45.1, (163, 105, 167, 21, 212, 275, 51)),
    (45.84, STANDARD),
    (46.48, CATCH),
    (52, CATCH),
]


def camera(t):
    for (start, p), (end, q) in zip(CAMERAS, CAMERAS[1:]):
        if t <= end:
            return mix(p, q, smooth(t, start, end))
    return CATCH


def platform(im, x, y, w):
    h = w * (0.205 + 0.15 * u(w, 125, 245))
    p = art("platform").resize((round(w), round(h)), N)
    paste(im, p, x - w / 2, y - h / 2)


def stage(t):
    fx, fy, fw, nx, ny, nw, h = camera(t)
    src = art("horizon")
    im = Image.new("RGB", (256, 192))
    h = round(h)
    im.paste(src.crop((0, 0, 256, 42)).resize((256, h), N), (0, 0))
    im.paste(src.crop((0, 42, 256, 142)).resize((256, 192 - h), N), (0, h))
    platform(im, fx, fy, fw)
    if ny < 250:
        platform(im, nx, ny, nw)
    return im


def hud(im, ally, dx=0):
    x = round(136 + dx if ally else dx)
    y = 117 if ally else 37
    paste(im, art("HPBAR_Ally" if ally else "HPBAR_Foe"), x, y)
    font.draw(
        im, "Kris" if ally else "Berdly", x + 18, y - 9 if ally else y - 8, font="name"
    )
    font.draw(
        im, "L5" if ally else "♂L4", x + 76, y - 8 if ally else y - 7, font="level"
    )
    if ally:
        font.draw(im, "20", x + 65, y + 8, font="hp")
        font.draw(im, "20", x + 89, y + 8, font="hp")


PAGES = [
    (28.36, 30.12, "A wild Berdly appeared!"),
    (31, 32.16, "Go! Kris!"),
    (34.0, 35.05, "What will Kris do?"),
    (37.67, 39.08, "Kris used Compliment!"),
    (40.45, 43.15, "Berdly: Ah! You recognize my genius!"),
    (43.15, 45.35, "Allow me to explain.\nChapter one of forty-seven..."),
    (45.35, 47.45, "Susie: Cool. Get in the ball."),
    (47.45, 50.75, "Susie used the\nPoké Ball."),
    (50.75, 52.1, "Gotcha!\nBerdly was caught!"),
]


def box(im, t):
    for a, b, msg in PAGES:
        if a <= t < b:
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((0, 148, 255, 188), fill=(16, 16, 16, 167))
            for y in (147, 188):
                d.line((0, y, 255, y), fill=(140, 65, 51, 240))
            speed = 34 if 40.45 <= t < 45.35 else 54
            font.draw(im, msg[: 1 + int((t - a) * speed)], 7, 153)
            return


def ball(im, x, y, angle=0, sz=1, dark=0):
    p = tone(art("ball"), "black", dark)
    place(im, p.rotate(angle, N, expand=True), x, y, sz)


def burst(im, x, y, t):
    if not 0 <= t <= 1:
        return
    d = ImageDraw.Draw(im, "RGBA")
    rad = t * 44
    for j in range(11):
        ang = j * 2 * pi / 11 + 0.13
        c, s = cos(ang), sin(ang)
        a = round(210 * (1 - t))
        d.line(
            (x + c * rad * 0.38, y + s * rad * 0.38, x + c * rad, y + s * rad),
            fill=(255, 234, 133, a),
            width=3,
        )
        d.ellipse(
            (x + c * rad - 2, y + s * rad - 2, x + c * rad + 2, y + s * rad + 2),
            fill=(255, 255, 251, a),
        )
    r = 3 + 12 * sin(pi * t)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 253, 227, round(245 * (1 - t))))


def star(im, x, y, r, color):
    pts = [
        (
            x + sin(i * pi / 5) * r * (0.49 if i % 2 else 1),
            y - cos(i * pi / 5) * r * (0.49 if i % 2 else 1),
        )
        for i in range(10)
    ]
    ImageDraw.Draw(im).polygon(pts, fill=color)


def menu(t):
    if t < 35.60:
        im = art("fight").convert("RGB")
        # Four empty party slots, a single starter.
        d = ImageDraw.Draw(im)
        d.rectangle((95, 128, 175, 146), fill=(214, 214, 222))
        for x in range(101, 175, 17):
            d.ellipse((x, 134, x + 3, 137), fill="#61616a")
        if t >= 35.48:
            im = Image.blend(im, WHITE, 0.23)
        return im
    im = Image.new("RGB", (256, 192), "#26242f")
    d = ImageDraw.Draw(im)
    for y in range(6, 192, 6):
        d.line((0, y, 256, y), fill="#35323c")
    for j, (name, typ, pp) in enumerate(
        [
            ("Slash", "NORMAL", "20"),
            ("Defend", "NORMAL", "10"),
            ("Compliment", "ACT", "15"),
            ("Spare", "ACT", "10"),
        ]
    ):
        x = 2 + 128 * (j % 2)
        y = 20 + 58 * (j // 2)
        selected = j == (0 if t < 36.40 else 2)
        d.rounded_rectangle(
            (x, y, x + 122, y + 50), 5, fill="#45404b", outline="#eee8dd", width=2
        )
        d.rounded_rectangle(
            (x + 4, y + 4, x + 118, y + 45), 3, fill="#a29885" if j < 2 else "#769496"
        )
        font.draw(im, name, x + 62 - font.width(name) / 2, y + 4)
        d.rounded_rectangle((x + 8, y + 26, x + 47, y + 40), 3, fill="#555461")
        font.draw(im, typ, x + 10, y + 25)
        font.draw(im, f"PP {pp}/{pp}", x + 59, y + 25)
        if selected:
            d.rounded_rectangle((x, y, x + 122, y + 50), 5, outline="#fa552b", width=3)
    d.rounded_rectangle(
        (40, 148, 216, 185), 5, fill="#494452", outline="#dadade", width=2
    )
    font.draw(im, "CANCEL", 111, 159)
    return im


def frame(t, last_world):
    if t < 26.44:
        return transition(t, last_world)
    if 35.05 <= t < 37.67:
        return menu(t)
    fx, fy, fw, nx, ny, nw, h = camera(t)
    im = stage(t)
    swallow = smooth(t, 46.49, 46.89)
    if t < 46.90:
        p = berdly(t)
        if 46.38 <= t:
            p = sprite("berdlyb_shocked_battle")
        scale = min(fw / 91, 2.5)
        if t < 27.6:
            p = tone(p, "black", 0.78 * (1 - smooth(t, 26.7, 27.6)))
        if swallow:
            p = tone(p, "white", smooth(t, 46.48, 46.6))
        bob = 0
        for a in [27.94, 40.45, 43.15]:
            bob += sin(pi * u(t, a, a + 0.35)) * 6
        place(im, p, fx, fy - 54 * swallow - bob, scale * (1 - swallow), 1)
    if 30.24 <= t < 32.3:
        x = -37 + 80 * smooth(t, 30.24, 30.9) - 99 * smooth(t, 31.66, 32.23)
        from world import body

        if t < 31.50:
            actor, foot = body("susie", "right", 0, False)
            place(im, actor, x, 197, 2.45, 1)
            if 31.26 <= t:
                ball(im, x + 2, 160 - 4 * smooth(t, 31.26, 31.5), 0, 0.85)
        else:
            place(im, sprite("susie_point_right"), x + 12, 197, 2.45, 1)
            if t < 31.55:
                ball(im, 94, 139, 0, 0.85)
    if 31.55 <= t < 32.15:
        v = u(t, 31.55, 32.15)
        ball(im, 94 + (nx - 94) * v, 139 - 59 * v - 46 * sin(pi * v), -360 * v, 0.85)
    if 32.15 <= t < 46.49:
        grow = smooth(t, 32.15, 32.57)
        drop = u(t, 32.57, 33.0)
        scale = nw / 103
        p = sprite("krisu_dark")
        anchor_x = nx
        if 38.83 <= t < 40.02:
            p = sprite("krisb_act", min(10, int((t - 38.83) * 10)))
            anchor_x += 11 * scale
        elif 38.61 <= t < 38.83 or 40.02 <= t < 40.15:
            p = sprite("krisr_dark")
        if t < 32.61:
            p = tone(p, "white", 1 - smooth(t, 32.27, 32.61))
        place(
            im, p, anchor_x, ny - (1 - drop * drop) * (55 - 22 * grow), scale * grow, 1
        )
        if t < 32.8:
            burst(im, nx, ny - 52, (t - 32.15) / 0.55)
    for j in range(3):
        v = (t - 39.22 - 0.13 * j) / 0.61
        if 0 <= v < 1:
            star(im, fx + (j - 1) * 14, fy - 21 - 30 * v, 4 * sin(pi * v), "#ffed71")
    if 45.8 <= t < 46.48:
        v = u(t, 45.8, 46.48)
        ball(
            im,
            -9 + (fx + 9) * v,
            125 + (fy - 48 - 125) * v - 70 * sin(pi * v),
            -360 * v,
        )
    if 46.48 <= t:
        y = fy - 54
        if t >= 47:
            y += 53 * u(t, 47, 47.45) ** 2
            for a, b, r in [(47.45, 47.78, 14), (47.78, 47.95, 5)]:
                q = u(t, a, b)
                y -= 4 * r * q * (1 - q)
        angle = sum(27 * sin(2 * pi * u(t, a, a + 0.41)) for a in (48.30, 49.08, 49.86))
        ball(im, fx - angle * 0.08, y, angle, 1, 0.52 * smooth(t, 50.55, 50.7))
        burst(im, fx, fy - 45, (t - 46.48) / 0.41)
        q = u(t, 50.55, 51.15)
        if 0 < q < 1:
            for dx, dy in [(-29, -24), (3, -35), (29, -23)]:
                star(im, fx + dx * q, y + dy * q, 5 * sin(pi * q), "#ffda54")
    if 29.22 <= t and not 38.9 <= t < 40.41:
        hud(im, False, -128 * (1 - smooth(t, 29.22, 29.56)))
    if 33.93 <= t < 46.32 and not 38.9 <= t < 40.41:
        hud(im, True, 120 * (1 - smooth(t, 33.93, 34.25) + smooth(t, 46.0, 46.32)))
    box(im, t)
    if t >= 51.85:
        return Image.blend(im, Image.new("RGB", im.size), smooth(t, 51.85, 52))
    if t < 26.94:
        return Image.blend(WHITE, im, smooth(t, 26.44, 26.94))
    return im
