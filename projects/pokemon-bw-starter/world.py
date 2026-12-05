"""The school return, Juniper's gift and the first walk on Route 1."""

from functools import lru_cache
from pathlib import Path
import json
import math

from PIL import Image, ImageDraw
from bisect import bisect_right
from PIL import ImageChops
import bwfont
import dialogue

ASSETS = Path(__file__).parent / "assets/world"
ACTORS = json.loads((ASSETS / "actors.json").read_text())
SIZE = (256, 192)
NEAREST = Image.Resampling.NEAREST


@lru_cache(None)
def art(name):
    return Image.open(ASSETS / (name + ".png")).convert("RGBA")


def progress(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def ease(p):
    return p * p * (3 - 2 * p)


def interpolate(t, keys):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            return x + (y - x) * progress(t, a, b)
    return keys[-1][-1]


def put(scene, im, x, y):
    scene.paste(im, (round(x), round(y)), im)


@lru_cache(None)
def body(who, direction, cel, light):
    item = ACTORS[("lw" if light else "dw") + "_" + who + "_" + direction]
    x, y, w, h = item["frames"][cel % 4]
    return art("actors").crop((x, y, x + w, y + h)), item["foot"]


def character(im, who, x, y, direction, cel=0, light=False, shadow=False):
    frame, foot = body(who, direction, cel, light)
    if shadow:
        ImageDraw.Draw(im, "RGBA").ellipse(
            (x - 9, y - 4, x + 9, y + 2), fill=(28, 18, 45, 75)
        )
    put(im, frame, x - foot[0], y - foot[1])


@lru_cache(None)
def logo():
    return art("logo").resize((84, 51), Image.Resampling.LANCZOS)


SCHOOLSPEECH = [
    (2.13, 4.32, ("Kris. Has that", "always said Pokémon?"), "neutral"),
    (4.32, 6.25, ("Heh. Dibs on the", "tough one."), "grin"),
]
# Each page uses the local clock of its scene for both picture and voice.
ROOM_SPEECH = [
    (15.38, 17.50, ("Kris. Whose room", "is this?"), "surprised"),
    (24.18, 25.85, ("Any one I want,", "huh?"), "neutral"),
    (26.80, 28.53, ("Heh. Found the", "tough one."), "grin"),
]
OUTRO_SPEECH = [
    (59.30, 62.50, ("Kris. How do we", "release it?"), "neutral"),
]
ENTRY_START = 8.40
SCHOOL_END = ENTRY_START + 170 / 30


def school_poses(t):
    poses = {}
    for who, x0, y0, xend, yend, delay in [
        ("susie", 165, 142, 326, 134, 0),
        ("kris", 134, 149, 298, 131, 0.08),
    ]:
        p = progress(t, 0, 1.84 + delay)
        across = progress(t, 6.35 + delay, 7.04 + delay)
        toward = progress(t, 7.04 + delay, 7.56 + delay)
        dx = (xend - x0 - 136) * across
        dy = (y0 - yend) * toward
        x = x0 + 136 * p + dx
        y = y0 - dy
        cel = 0
        if p < 1:
            facing = "right"
            cel = int((136 * p + (4 if who == "susie" else 0)) / 9.5) % 4
        elif 2.08 <= t < 6.21:
            facing = "left" if who == "susie" else "right"
        elif 0 < across < 1:
            facing = "right"
            cel = int(dx / 7) % 4
        else:
            facing = "up"
            if 0 < toward < 1:
                cel = int(dy / 5) % 4
        poses[who] = (x, y, facing, cel)
    return poses


def school(t):
    poses = school_poses(t)
    left = round((poses["susie"][0] + poses["kris"][0]) / 2 - 161)
    opened = t >= 7.86
    plate = art("hallway-open" if opened else "hallway")
    im = plate.crop((left, 0, left + 320, 240)).convert("RGB")
    if opened:
        ImageDraw.Draw(im).rectangle((288 - left, 62, 331 - left, 118), fill="black")
    # One continuous track through the doorway. The actors back up to the
    # precise starting marks in the captured rush before both sprint forward.
    for who, (x, y, facing, cel) in poses.items():
        if t >= 7.70:
            p = progress(t, 7.70, 8.36)
            x += (295 - x) * p if who == "kris" else 0
            y += (174 - y) * p
            cel = int(4 * p) % 4
        character(im, who, x - left, y, facing, cel, light=True)
    zoom = ease(progress(t, 6.25, 8.30))
    dx, dy = 32 * (1 - zoom), 28 * (1 - zoom)
    field = (dx, dy, dx + 256 + 64 * zoom, dy + 192 + 48 * zoom)
    for start, stop, lines, pose in SCHOOLSPEECH:
        if start <= t < stop:
            crop = im.crop(field)
            dialogue.draw(crop, t, start, lines, pose=pose, dark=False)
            im.paste(crop, (32, 28))
    im = im.resize((640, 480), NEAREST)
    if not opened:
        put(im, logo(), (289 - left) * 2, 132)
    return im.transform(
        (640, 480),
        Image.Transform.EXTENT,
        tuple(v * 2 for v in field),
        resample=NEAREST,
    )


@lru_cache(None)
def return_clip():
    starts = []
    frames = []
    elapsed_ticks = 0
    with Image.open(ASSETS / "return.gif") as source:
        for index in range(source.n_frames):
            source.seek(index)
            starts.append(elapsed_ticks)
            frames.append(source.convert("RGB"))
            elapsed_ticks += round(source.info["duration"] * 30 / 1000)
    return starts, frames


def entry(t):
    starts, frames = return_clip()
    elapsed = (t - ENTRY_START) * 30 + 1e-6
    index = max(0, bisect_right(starts, elapsed) - 1)
    source = frames[index]
    if index < 126:
        # From first rush to the original impact and shake, source pixels
        # are delivered as captured, including full frame and GIF hold times.
        return source.copy()

    # In the game, the landing floor fades up through a sequence of flat
    # indigo shades. Key that flat colour in the two actor boxes and apply
    # its exact brightness ramp to the destination bedroom.
    floor = source.getpixel((318, 240))
    fade = floor[2] / 133
    scene = Image.new("RGB", (640, 548))
    new_room = dim(room(), fade).resize((512, 384), NEAREST)
    scene.paste(new_room, (58, 154))
    for bx in (94, 185):
        rect = (2 * bx, 240, 2 * (bx + 45), 374)
        crop = source.crop(rect)
        delta = ImageChops.difference(crop, Image.new("RGB", crop.size, floor))
        red, green, blue = delta.split()
        mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(
            lambda v: 255 if v > 4 else 0
        )
        scene.paste(crop, rect, mask)

    # The push starts only after the original landing and tremor. Floor and
    # characters share one camera transform, settling at the DS room scale.
    p = ease(progress(t, ENTRY_START + 4.50, SCHOOL_END - 0.12))
    x, y = 58 * p, 154 * p
    return scene.transform(
        (640, 480),
        Image.Transform.EXTENT,
        (x, y, x + 640 - 128 * p, y + 480 - 96 * p),
        resample=NEAREST,
    )


def school_frame(t):
    return school(t) if t < ENTRY_START else entry(t)


def room():
    im = Image.new("RGB", SIZE)
    im.paste(art("room"), (0, 15))
    return im


def dim(im, gain):
    if gain >= 1:
        return im
    return Image.blend(Image.new("RGB", im.size), im, gain)


def panel(im, t, start, lines, rate=44):
    im.paste(art("panel"), (0, 144))
    n = max(0, int((t - start) * rate) + 1)
    for i, line in enumerate(lines):
        if n > 0:
            bwfont.draw(im, line[:n], 16, 149 + i * 16, light=True)
        n -= len(line)


def select(t):
    im = art("box").convert("RGB")
    pos = interpolate(t, [(13.1, 0), (13.89, 0), (14.02, 1), (14.64, 1), (14.79, 2)])
    x = 68 + 60 * pos
    y = 1 + 21 * abs(pos - 1) + 2 * math.sin((t - 13.1) * 6)
    put(im, art("pointer"), x - 14, y)
    return dim(im, min(progress(t, 13.1, 13.22), 1 - progress(t, 15.39, 15.5)))


def draw_dark_speech(im, t, pages):
    for start, stop, rows, pose in pages:
        if start <= t < stop:
            dialogue.draw(im, t, start, rows, pose=pose, dark=True)
            break


def starter(t):
    im = room()
    if t >= 30.55:
        import recall

        recall.draw(im, t - 30.55)
        # Follow the ball as Susie lifts it, then hold through the laugh.
        q = ease(progress(t, 30.55, 31.19))
        shot = im.transform(
            (768, 576),
            Image.Transform.EXTENT,
            (48 * q, 18 * q, 256 - 16 * q, 192 - 30 * q),
            resample=NEAREST,
        )
        return dim(shot, 1 - progress(t, 33.84, 34.05))
    # Approach the gift from the rug. When she changes her mind, Susie pivots
    # back toward Kris and the hand follows her gaze rather than the gift.
    walk = progress(t, 17.62, 18.68)
    inspect = progress(t, 18.68, 19.07)
    turn = progress(t, 25.90, 26.59)
    sx = 88 + 39 * walk + 23 * turn
    sy = 108 + 10 * inspect - 10 * turn
    direction = "right" if t < 18.68 or t >= 25.85 else "down"
    if t < 15.20:
        direction = "down"
    cel = 0
    if 0 < walk < 1 or 0 < inspect < 1 or 0 < turn < 1:
        cel = int((39 * walk + 10 * inspect + 25 * turn) / 7) % 4
    character(im, "susie", sx, sy, direction, cel, shadow=True)
    facing_susie = ROOM_SPEECH and ROOM_SPEECH[0][0] <= t < 29.32
    character(im, "kris", 176, 108, "left" if facing_susie else "down", 0, shadow=True)
    if 19.30 <= t < 21.60:
        panel(
            im,
            t,
            19.30,
            ["A gift from Professor Juniper!", "Choose your first Pokémon."],
        )
    elif 28.60 <= t < 29.15:
        hand = art("pointer").resize((21, 21), NEAREST)
        put(im, hand, 166, 40 + 3 * ease(progress(t, 28.60, 28.83)))
    elif t >= 29.15:
        panel(im, t, 29.15, ["Susie chose", "Kris!"], 36)
    draw_dark_speech(im, t, ROOM_SPEECH)
    if 21.48 <= t < 21.60:
        return dim(im, 1 - progress(t, 21.48, 21.60))
    if 24 <= t < 24.13:
        return dim(im, progress(t, 24, 24.13))
    return im


def route(t, after=False):
    # 192x144 viewport reads the source map at one source pixel per DR pixel.
    # Travel diagonally over the trail first, then push into the grass.
    p = progress(t, 22.15, 24.37)
    q = progress(t, 24.37, 24.93)
    x = 125 + 24 * q
    y = 156 - 85 * p
    left = round(29 + 10 * q)
    top = round(48 * (1 - p))
    im = art("route").crop((left, top, left + 192, top + 144)).convert("RGB")
    cel = int((85 * p + 24 * q) / 7) % 4 if t < 24.94 else 0
    facing = "up" if p < 1 else "right"
    if after and t >= 59.17:
        facing = "left"
    if after:
        character(im, "kris", x - left - 28, y - top, "right", shadow=True)
    character(im, "susie", x - left, y - top, facing, cel, shadow=True)
    # The front edge of the grass hides the character's feet as on the DS.
    if y < 94:
        gx = round(x - left)
        gy = round(y - top)
        offset = (cel % 2) * 2
        grass = art("route").crop((90, 73, 110, 80))
        mask = Image.new("L", (20, 7))
        d = ImageDraw.Draw(mask)
        d.polygon(
            [
                (0, 7),
                (2, 1),
                (6, 4),
                (8, 0),
                (10, 4),
                (15, 1),
                (17, 4),
                (19, 2),
                (20, 7),
            ],
            fill=255,
        )
        im.paste(grass, (gx - 10, gy - 4 + offset), mask)
    im = im.resize(SIZE, NEAREST)
    return dim(im, progress(t, 22.15, 22.36))


def outro(t):
    im = route(t, after=True)
    draw_dark_speech(im, t, OUTRO_SPEECH)
    return im


def frame(t):
    if t < SCHOOL_END:
        return school_frame(t)
    t -= SCHOOL_END - 15
    if 21.60 <= t < 24:
        return select(t - 8.50)
    if t < 34.05:
        return starter(t)
    return route(t - 11.90)
