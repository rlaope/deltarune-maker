"""Two pixel cameras on one continuous Castle Town scarf experiment."""

from functools import lru_cache
from math import dist, pi, sin
from pathlib import Path
import json
import re

from PIL import Image, ImageDraw

import story as S


ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'original-source'
ART = ROOT / 'assets' / 'visual'
BIKE = ROOT / 'assets' / 'bike'
FLOOR = 475
PIN = (217, FLOOR)
START = 242
STEP_X = (248, 276, 316, 385)
STEP_TRAVEL = (0.32, 0.37, 0.49, 0.69)
SCARF_LENGTH = 38.0
PINK = (246, 14, 151, 255)
PINK_DARK = (136, 10, 101, 255)
PINK_LIGHT = (255, 144, 205, 255)
MINT = (139, 231, 170)


def clamp(u):
    return min(1.0, max(0.0, u))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * clamp(u)


def section(t, start, end):
    return clamp((t - start) / (end - start))


@lru_cache(None)
def room():
    plate = Image.open(ART / 'castle-town.png').convert('RGB')
    return plate.resize((plate.width // 2, plate.height // 2), Image.Resampling.NEAREST)


@lru_cache(None)
def native(name, index=0, flip=False):
    art = Image.open(ART / f'{name}-{index}.png').convert('RGBA')
    return art.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else art


@lru_cache(None)
def bike_cel(index):
    return Image.open(BIKE / f'lancer-bike-left-{index}.png').convert('RGBA')


def paste(dst, art, x, y):
    x, y = round(x), round(y)
    if x + art.width > 0 and y + art.height > 0 and x < dst.width and y < dst.height:
        dst.paste(art, (x, y), art)


def ralsei(t):
    """Logical position, pose and actual attachment pixel in the native scarf."""
    if t >= S.T['drag']:
        u = section(t, S.T['drag'], S.T['drag_end'])
        travel = sin(pi * u / 2) if u else 0
        x = lerp(STEP_X[-1], 114, travel)
        if u < 0.08:
            return x, FLOOR + 2, 'spr_ralseir_kneel', 0, True, 20, 35
        y = FLOOR + 6 + 4 * sin(u * pi) - 2 * abs(sin(6 * pi * u))
        return x, y, 'spr_ralsei_fell', 0, True, 11, 35
    x = START
    pose = 'spr_ralseid'
    for i, ((land, _scale), target, travel) in enumerate(zip(S.DOUBLES, STEP_X, STEP_TRAVEL)):
        if t < land - travel:
            break
        if t < land:
            stride = section(t, land - travel, land)
            index = (1, 2, 3)[min(2, int(stride * 3))]
            return lerp(x, target, stride), FLOOR, 'spr_ralseir', index, False, 7, 26
        x = target
        pose = 'spr_ralseir'
        if t - land < 0.17:
            return x, FLOOR, pose, 0, False, 7, 26
    if 8.85 <= t < S.T['tug']:
        pose = 'spr_ralseil'
    if S.T['tug'] <= t < S.T['tug'] + 0.45:
        pose = 'spr_ralseir_kneel'
        return x - 3 * sin(pi * section(t, S.T['tug'], S.T['tug'] + 0.45)), FLOOR, pose, 0, True, 20, 35
    if S.T['tug'] <= t:
        pose = 'spr_ralseil'
    return x, FLOOR, pose, 0, False, 7 if pose != 'spr_ralseil' else 15, 26


def susie(t):
    if 3.15 <= t < S.T['pin']:
        u = section(t, 3.15, S.T['pin'])
        return lerp(191, 212, u), FLOOR, 'spr_susier_dark_eyes', (1, 2, 3)[min(2, int(3 * u))], False
    if t < S.T['pin']:
        return 191, FLOOR, 'spr_susier_dark_eyes', 0, False
    if t < S.T['release']:
        pose = 'spr_susier_dark_eyes'
        return 212, FLOOR, pose, 0, False
    if t < S.T['release'] + 0.20:
        u = section(t, S.T['release'], S.T['release'] + 0.20)
        return lerp(212, 197, u), FLOOR, 'spr_susier_dark_eyes', 1, True
    if t < S.T['drag'] + 0.4:
        return 197, FLOOR, 'spr_susier_dark_eyes', 0, False
    if t < S.T['drag_end'] + 0.45:
        return 197, FLOOR, 'spr_susie_shock_r', 0, True
    return 197, FLOOR, 'spr_susier_dark_eyes', 0, True


def bike(t):
    if t < S.T['bike_bell']:
        return None
    if t < S.T['catch']:
        u = section(t, S.T['bike_bell'], S.T['catch'])
        return lerp(477, 338, u), lerp(508, 489, ease(section(u, 0.52, 1)))
    if t < S.T['tug']:
        u = section(t, S.T['catch'], S.T['tug'])
        return lerp(338, 252, u ** 1.8), lerp(489, 495, ease(u))
    if t < S.T['release']:
        u = section(t, S.T['tug'], S.T['release'])
        return lerp(252, 247, (1 - (1 - u) ** 4)), 495 + sin(u * 6 * pi) * (1 - u)
    u = section(t, S.T['release'], S.T['drag_end'])
    return lerp(247, 66, u ** 1.09), 495


def actor_geometry(record):
    x, feet, pose, i, flip, scarf_x, scarf_y = record
    art = native(pose, i, flip)
    x0 = round(x - art.width / 2)
    y0 = round(feet - art.getbbox()[3] + 1)
    return art, x0, y0, (x0 + scarf_x, y0 + scarf_y)


def cloth(d, points, dx=0, dy=0, raised=False, folded=False):
    """Pixel-width layered folds. Only these scarf-extension pixels are authored."""
    points = [(round(x - dx), round(y - dy)) for x, y in points]
    if folded:
        # Paint each layer over its own rim so overlapping passes retain a seam.
        for a, b in zip(points, points[1:]):
            forward = b[0] >= a[0]
            face = PINK if forward else (208, 23, 125, 255)
            rim = (255, 153, 209, 255) if forward else (243, 93, 177, 255)
            d.line((a, b), PINK_DARK, width=5)
            d.line((a, b), face, width=3)
            d.line([(x, y - 1) for x, y in (a, b)], rim, width=1)
        return
    d.line([(x, y + 2) for x, y in points], PINK_DARK, width=4)
    d.line(points, PINK, width=4, joint='curve')
    d.line([(x, y - 1) for x, y in points], PINK_LIGHT if raised else PINK, width=1)


def smooth_folds(points):
    """Round each bend on the floor to keep the cloth from forming sharp corners."""
    if len(points) < 3:
        return points
    curved = [points[0]]
    for left, middle, right in zip(points, points[1:], points[2:]):
        a = [lerp(m, l, 0.19) for m, l in zip(middle, left)]
        b = [lerp(m, r, 0.19) for m, r in zip(middle, right)]
        curved.extend(tuple((1 - u) ** 2 * x + 2 * u * (1 - u) * y + u * u * z
                            for x, y, z in zip(a, middle, b)) for u in (0, .25, .5, .75, 1))
    return [*curved, points[-1]]


FOLDS = (
    ((.28, 7), (.22, 23), (.54, 23), (.96, 14)),
    ((.74, 1), (.94, 9), (.18, 17), (.12, 25), (.87, 25), (.97, 13)),
    ((.90, -10), (.97, -2), (.10, 4), (.05, 11), (.89, 12), (.92, 19), (.12, 24), (.90, 26)),
    ((.89, -15), (.94, -8), (.08, -6), (.05, 2), (.94, 4), (.96, 13),
     (.10, 17), (.12, 24), (.92, 26)),
    ((.78, -19), (.94, -15), (.92, -11), (.12, -8), (.06, -3), (.94, 0),
     (.97, 7), (.12, 10), (.09, 16), (.93, 19), (.94, 25), (.14, 25), (.16, 31), (.91, 30)),
)


def path_length(points):
    return sum(dist(a, b) for a, b in zip(points, points[1:]))


def blend_point(a, b, u):
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u)


@lru_cache(maxsize=768)
def free_scarf(t, neck):
    pinned = t >= S.T['pin']
    anchor = PIN if pinned else (224, FLOOR - 1)
    tip = (anchor[0] - 4, anchor[1])
    stage = sum(t >= beat for beat, _ in S.DOUBLES)
    full = [(anchor[0] + u * (neck[0] - anchor[0] - 4), FLOOR + v)
            for u, v in FOLDS[stage]]
    # Start with the shortest line. Unfold the candidate gradually until its
    # centreline has the same measured length at every frame of this stage.
    flat = [blend_point(anchor, neck, (i + 1) / (len(full) + 1)) for i in range(len(full))]
    target = SCARF_LENGTH * 2 ** stage - dist(tip, anchor)
    lo, hi = 0., 1.
    for _ in range(17):
        amount = (lo + hi) / 2
        path = smooth_folds([anchor, *(blend_point(a, b, amount) for a, b in zip(flat, full)), neck])
        if path_length(path) < target:
            lo = amount
        else:
            hi = amount
    return (tip, *path)


@lru_cache(None)
def catch_folds():
    t = S.T['catch']
    _, _, _, neck = actor_geometry(ralsei(t))
    path = free_scarf(t, neck)
    bx, by = bike(t)
    i = min(range(1, len(path) - 1), key=lambda i: dist(path[i], (bx - 1, by - 6)))
    return path[:i + 1], path[i:]


def gather_folds(points, target, wheel_on_right, u):
    """Roll up the loose shape progressively from its actual contact point."""
    a, b = target
    count = len(points) - 1
    gathered = []
    for i, point in enumerate(points):
        where = i / count
        from_axle = 1 - where if wheel_on_right else where
        fade = ease(u * 1.7 - from_axle * 0.7)
        gathered.append(blend_point(point, blend_point(a, b, where), fade))
    return gathered


def hooked_scarf(d, neck, wheel, t, dx, dy):
    sx, sy = PIN
    wx, wy = wheel
    reel = section(t, S.T['catch'], S.T['wind'] + 1.20)
    if reel < 1:
        left, right = catch_folds()
        left_draw = gather_folds(left, ((sx - 4, sy), wheel), True, reel)
        right_draw = gather_folds(right, (wheel, neck), False, reel)
        cloth(d, [*left_draw[:-1], *right_draw], dx, dy, folded=True)
        return
    tight = ease(section(t, S.T['wind'], S.T['tug']))
    pair = [(wx, wy), (lerp(wx, neck[0], 0.32), wy + 7 * (1 - tight)),
            (neck[0] - 6, neck[1] + 4), neck]
    cloth(d, smooth_folds(pair), dx, dy, raised=True)
    if t < S.T['release']:
        cloth(d, [(sx - 5, sy), (sx, sy), (lerp(sx, wx, 0.5),
              lerp(sy, wy, 0.5) + 6 * (1 - tight)), wheel], dx, dy)
    else:
        u = ease(section(t, S.T['release'], S.T['drag'] + 0.12))
        tailx = lerp(sx - 5, wx + 13, u)
        taily = lerp(sy, wy + 4, u) - 8 * sin(pi * u)
        cloth(d, [(tailx, taily), (wx + 5, wy + 2), wheel], dx, dy, raised=True)


@lru_cache(None)
def font():
    data = re.sub(r',(\s*[}\]])', r'\1', (ART / 'fnt_main.yy').read_text(encoding='utf-8-sig'))
    return Image.open(ART / 'fnt_main.png').convert('RGBA'), json.loads(data)['glyphs']


@lru_cache(None)
def glyph(ch, color):
    image, metrics = font()
    g = metrics.get(str(ord(ch)))
    if not g or not g['w']:
        return None, 0
    cel = image.crop((g['x'], g['y'], g['x'] + g['w'], g['y'] + g['h']))
    if color != (255, 255, 255):
        alpha = cel.getchannel('A')
        cel = Image.new('RGBA', cel.size, (*color, 255))
        cel.putalpha(alpha)
    return cel, g['offset']


def writer(dst, s, x, y, color=(255, 255, 255)):
    for i, ch in enumerate(s):
        im, offset = glyph(ch, color)
        if im is not None:
            paste(dst, im, x + 8 * i + offset, y)


@lru_cache(None)
def box(w, h):
    dst = Image.new('RGB', (w, h))
    corner = native('spr_textbox_topleft')
    top, left = native('spr_textbox_top'), native('spr_textbox_left')
    edge = top.resize((w - 32, top.height), Image.Resampling.NEAREST)
    side = left.resize((left.width, h - 32), Image.Resampling.NEAREST)
    paste(dst, edge, 16, 0)
    paste(dst, edge.transpose(Image.Transpose.FLIP_TOP_BOTTOM), 16, h - 16)
    paste(dst, side, 0, 16)
    paste(dst, side.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 16, 16)
    paste(dst, corner, 0, 0)
    paste(dst, corner.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 16, 0)
    paste(dst, corner.transpose(Image.Transpose.FLIP_TOP_BOTTOM), 0, h - 16)
    paste(dst, corner.transpose(Image.Transpose.ROTATE_180), w - 16, h - 16)
    return dst


def dialogue(dst, t, portrait):
    cue = next((c for c in S.CUES if c['start'] <= t < c['end']), None)
    if cue is None:
        return
    left, y = (5, 291) if portrait else (10, 180)
    w = dst.width - left * 2
    h = 56 if portrait else 53
    dst.paste(box(w, h), (left, y))
    remaining = round(S.FPS * (t - cue['start'])) + 1
    if cue['speaker'] == 'intro':
        for i, row in enumerate(cue['rows']):
            writer(dst, row[:max(0, remaining)], (dst.width - 8 * len(row)) // 2, y + 12 + 17 * i)
            remaining -= len(row) + 1
        return
    face = native('spr_face_r_dark', 3).crop(native('spr_face_r_dark', 3).getbbox())
    face = face.resize((round(face.width * 0.62), round(face.height * 0.62)), Image.Resampling.NEAREST)
    paste(dst, face, left + 13, y + (h - face.height) // 2)
    writer(dst, '* ' + cue['text'][:remaining], left + 58, y + 18)


def scale_label(dst, t, x, y):
    if t >= S.T['bike_bell'] or t < 2.85 or S.CUES[1]['start'] <= t < S.CUES[1]['end']:
        return
    label, hit = '1x', -2.0
    for beat, k in S.DOUBLES:
        if t >= beat:
            label, hit = f'{k}x', beat
    w = len(label) * 8 + 9
    x = min(dst.width - w - 4, max(4, x - w // 2))
    y = min(y + 9, dst.height - 28)
    d = ImageDraw.Draw(dst)
    color = (255, 232, 142) if t < hit + 0.18 else MINT
    d.rectangle((x, y, x + w, y + 18), fill=(5, 9, 19), outline=(84, 126, 137))
    writer(dst, label, x + 5, y + 1, color)


def camera(t, portrait):
    # Track traversed world pixels. The next angle resets only to the pin end.
    begin = 222 if portrait else 230
    if t >= S.T['return_shot']:
        return begin
    if t < 11.0:
        x = begin
        for (beat, _), target in zip(S.DOUBLES, (235, 248, 275, 354)):
            if t >= beat - 0.35:
                x = lerp(x, target, ease(section(t, beat - 0.35, beat + 0.45)))
        return x
    if t < 12.2:
        return lerp(354, 411, ease(section(t, 11.0, 12.2)))
    if t < 14.60:
        return lerp(411, 361, ease(section(t, 12.80, 14.60)))
    if t < 16.55:
        return lerp(361, 332, ease(section(t, 15.3, 16.55)))
    return lerp(332, 373, ease(section(t, 16.55, 17.50)))


def layout(t, portrait):
    w, h = (120, 213) if portrait else (160, 120)
    center = camera(t, portrait)
    r, rx, ry, neck = actor_geometry(ralsei(t))
    first_step = S.DOUBLES[0][0] - STEP_TRAVEL[0]
    if portrait and first_step <= t < S.T['return_shot']:
        center = max(center, rx + r.getbbox()[2] + 7 - w / 2)
    x0 = round(center - w / 2)
    y0 = FLOOR - (123 if portrait else 82)
    im = room().crop((x0, y0, x0 + w, y0 + h))
    d = ImageDraw.Draw(im)
    coord = bike(t)
    wheel = None if coord is None else (coord[0] - 1, coord[1] - 6)
    if t < S.T['catch'] or wheel is None:
        cloth(d, free_scarf(t, neck), x0, y0, folded=t >= S.DOUBLES[-1][0])
    else:
        hooked_scarf(d, neck, wheel, t, x0, y0)
    paste(im, r, rx - x0, ry - y0)
    sx, sy, s_pose, s_frame, flip = susie(t)
    s = native(s_pose, s_frame, flip)
    paste(im, s, sx - s.width / 2 - x0, sy - s.getbbox()[3] + 1 - y0)
    if coord is not None:
        bx, by = coord
        paste(im, bike_cel(int(t * 12) % 6), bx - 28 - x0, by - 44 - y0)
    if wheel is not None and t >= S.T['catch']:
        wx, wy = (round(wheel[0] - x0), round(wheel[1] - y0))
        wphase = ease(section(t, S.T['catch'], S.T['wind'] + 0.28))
        d.arc((wx - 5, wy - 5, wx + 5, wy + 6), 24, 36 + int(312 * wphase), PINK, width=2)
        if wphase > 0.45:
            spin = int((t - S.T['catch']) * 630) % 360
            d.arc((wx - 3, wy - 4, wx + 4, wy + 4), spin, spin + 90, PINK_LIGHT, width=1)
    im = im.resize((2 * w, 2 * h), Image.Resampling.NEAREST)
    scale_label(im, t, 2 * (rx + r.width // 2 - x0), 2 * (FLOOR - y0))
    dialogue(im, t, portrait)
    return im


def frame(t):
    """A 320×240 RGB frame for the widescreen master."""
    return layout(t, False)


def portrait_frame(t):
    """A full-bleed 240×426 RGB frame, with a separate portrait camera."""
    return layout(t, True)
