"""Native Castle Town pixel staging for both editions of the scarf story."""

from functools import lru_cache
from math import ceil, dist, hypot, pi, sin
from pathlib import Path
import json
import re
import textwrap

from PIL import Image, ImageDraw, ImageFilter

import story as S


ROOT = Path(__file__).resolve().parent
ART = ROOT / 'assets' / 'visual'
BIKE = ROOT / 'assets' / 'bike'
FLOOR = 475
START = 242
STEP_X = (248, 280, 245, 212, 192, 206, 232, 265, 298, 328, 362)
STEP_Y = (475, 475, 475, 475, 475, 470, 465, 460, 454, 451, 442)
STEP_TRAVEL = (0.42, 0.60, 0.56, 0.65, 0.62, 0.48, 0.64, 0.70, 0.73, 0.64, 0.71)
STALL_X = 324
PARK_X = 273
SCARF_LENGTH = 38.0
PINK = (246, 14, 151, 255)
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
def bike_cel(index, wave=False, rolling=True, parked=False):
    variant = '-wave' if wave else ''
    out = Image.open(BIKE / f'lancer-bike{variant}-left-{index}.png').convert('RGBA')
    draw = ImageDraw.Draw(out)
    if not rolling:
        # Preserve the bike and tailpipe while clearing the original animated exhaust plume.
        draw.rectangle((36, 0, out.width - 1, out.height - 1), fill=(0, 0, 0, 0))
    if parked:
        # The native sheet joins rider and bike. Keep its wheels, frame, and handlebar pixels.
        draw.rectangle((0, 0, out.width - 1, 24), fill=(0, 0, 0, 0))
        draw.polygon(((11, 25), (30, 25), (30, 33), (16, 33), (11, 30)), fill=(0, 0, 0, 0))
    return out


def paste(dst, art, x, y):
    x, y = round(x), round(y)
    if x + art.width > 0 and y + art.height > 0 and x < dst.width and y < dst.height:
        dst.paste(art, (x, y), art)


def cloth(d, points, dx=0, dy=0, radius=2.7, banner=None):
    """Draw one flat cloth silhouette using the native scarf pink and outline."""
    length = arc_length(points)
    if length < 0.85:
        return
    spacing = 2.8
    centers = sampled_path(points, ceil(length / spacing) + 1, spacing)
    normals, widths = [], []
    for i, (x, y) in enumerate(centers):
        a, b = centers[max(0, i - 1)], centers[min(i + 1, len(centers) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        norm = hypot(tx, ty)
        normals.append((-ty / norm, tx / norm) if norm > .01 else (0., 1.))
        width = radius
        if banner is not None and i * spacing >= banner:
            width += (5.2 * ease((i * spacing - banner) / 15)
                      * ease((x - 239) / 41) * ease((502 - x) / 42) * ease((168 - y) / 27))
        # The raw sprite has a narrow root and a tapered, untrimmed end.
        width *= min(.58 + .42 * clamp(i * spacing / 8),
                     .36 + .64 * clamp((length - i * spacing) / 7))
        widths.append(width)

    def vertex(i, width):
        x, y = centers[i]
        nx, ny = normals[i]
        if i == len(centers) - 1:
            # The native end is cut on a short diagonal rather than squared off.
            slant = .6 * width
            x, y = x + ny * slant, y - nx * slant
        return round(x - dx + nx * width), round(y - dy + ny * width)

    folds = []
    last_fold = -18.
    for i in range(2, len(centers) - 2):
        ax, ay = normals[i - 2]
        bx, by = normals[i + 2]
        turn = ax * by - ay * bx
        at = i * spacing
        if abs(turn) >= .63 and widths[i] > 1.7 and at - last_fold >= 18.:
            folds.append((i, 1 if turn > 0 else -1))
            last_fold = at

    # Paint whole folds in order, so the outline survives only where a fold
    # passes over another layer. The joined sections share the same pink face.
    breaks = [0, *(i for i, _ in folds), len(centers) - 1]
    for start, end in zip(breaks, breaks[1:]):
        for pad, color in ((.82, (0, 0, 0)), (0., PINK)):
            left = [vertex(i, widths[i] + pad) for i in range(start, end + 1)]
            right = [vertex(i, -widths[i] - pad) for i in range(start, end + 1)]
            for a, b, c, e in zip(left, left[1:], right, right[1:]):
                d.polygon((a, b, e, c), fill=color)
    for i, side in folds:
        d.polygon((vertex(i - 2, side * widths[i - 2]),
                   vertex(i, side * (widths[i] - min(1.7, widths[i] * .35))),
                   vertex(i + 2, side * widths[i + 2])), fill=(0, 0, 0))
    if banner is not None:
        face = [i for i, width in enumerate(widths) if i * spacing >= banner and width > 5.0]
        for x in (436, 324):
            i = min(face, key=lambda j: abs(centers[j][0] - x), default=None)
            if i is None or abs(centers[i][0] - x) > 4.:
                continue
            side = 1 if normals[i][1] > 0 else -1
            start, end = max(i - 4, 0), min(i + 3, len(centers) - 1)
            # A small turn of the underside at each end of the broad swag.
            d.polygon((vertex(start, side * widths[start]),
                       vertex(i, side * widths[i] * .67),
                       vertex(end, side * widths[end])), fill=(0, 0, 0))


def smooth_folds(points):
    """Round each bend on the floor to keep the cloth from forming sharp corners."""
    if len(points) < 3:
        return points
    curved = [points[0]]
    for left, middle, right in zip(points, points[1:], points[2:]):
        a = [lerp(m, l, 0.27) for m, l in zip(middle, left)]
        b = [lerp(m, r, 0.27) for m, r in zip(middle, right)]
        curved.extend(tuple((1 - u) ** 2 * x + 2 * u * (1 - u) * y + u * u * z
                            for x, y, z in zip(a, middle, b)) for u in (0, .25, .5, .75, 1))
    return [*curved, points[-1]]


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


def active(t):
    return next((c for c in S.CUES if c['start'] <= t < c['end']), None)


def speaking(t, character):
    cue = active(t)
    return cue is not None and cue['speaker'] == character


def gait(progress):
    return (1, 2, 3)[min(2, int(3 * progress))]


def actor(name, i, x, y, flip=False):
    """Use the visible image center and the foot-contact row as the pivot."""
    cel = native(name, i, flip)
    left, top, right, bottom = cel.getbbox()
    return cel, round(x - (left + right) / 2), round(y - bottom + 1)


def ralsei(t):
    x, y = START, FLOOR
    pose, frame_i = 'spr_ralseid', 0
    for (land, _), target, target_y, travel in zip(S.DOUBLES, STEP_X, STEP_Y, STEP_TRAVEL):
        if t < land - travel:
            break
        pose = 'spr_ralseir' if target > x else 'spr_ralseil'
        if t < land:
            stride = section(t, land - travel, land)
            return actor(pose, gait(stride), lerp(x, target, stride), lerp(y, target_y, stride))
        x, y = target, target_y
    if 4.05 < t < 6.8 or 11.35 < t < 15.68:
        pose = 'spr_ralseil' if t < 6.8 else 'spr_ralseir'
    if S.T['cast'] - .34 <= t < S.T['cast'] + .28:
        return actor('spr_ralseir_kneel', 0, x, FLOOR)
    if S.T['brace'] + .1 <= t < S.DOUBLES[2][0] - STEP_TRAVEL[2]:
        pose = 'spr_ralseil'
    if S.DOUBLES[3][0] + .6 < t < S.DOUBLES[4][0] - .62:
        pose = 'spr_ralseir'
    if S.DOUBLES[-1][0] + .6 < t:
        pose = 'spr_ralseid'
    return actor(pose, frame_i, x, y)


def ralsei_collar(t, character):
    cel, x, y = character
    if S.T['cast'] - .34 <= t < S.T['cast'] + .28:
        tail = ((13, 36), (16, 39), (20, 41))
    elif any(cel is native('spr_ralseil', i, False) for i in range(4)):
        tail = ((6, 29), (2, 32), (1, 39))
    elif any(cel is native('spr_ralseir', i, False) for i in range(4)):
        tail = ((16, 29), (21, 32), (22, 39))
    else:
        tail = ((5, 31), (1, 33), (0, 39))
    return tuple((x + tx, y + ty) for tx, ty in tail)


def pull_activity(t):
    """Five visible shifts of weight transfer the same motion to the bike."""
    travel = 0.
    exert = 0.
    for index, start in enumerate(S.TOW_PULLS):
        end = min(start + 1.06, S.T['tow_end'])
        progress = section(t, start, end)
        if 0 < progress < 1:
            exert = sin(progress * pi)
        travel += ease(progress) * (8, 10, 12, 9, 12)[index]
    return travel, exert


def susie(t):
    if 27.08 <= t < S.T['brace']:
        u = section(t, 27.08, S.T['brace'])
        return actor('spr_susier_dark_eyes', gait(u), lerp(196, 215, u), lerp(FLOOR, 492, u))
    if S.T['brace'] <= t < S.T['tow_end'] + .41:
        travel, force = pull_activity(t)
        footing = lerp(215, 241, ease(section(t, 31.9, 33.04)))
        dodge = sin(pi * section(t, S.DOUBLES[2][0], S.DOUBLES[2][0] + .57))
        return actor('spr_susie_attackready_unarmed', 0, footing - .26 * travel - 3 * force - 5 * dodge, 492 - 4 * dodge)
    if S.T['tow_end'] + .41 <= t:
        u = ease(section(t, 54.3, 75.0))
        hop = sin(pi * section(t, 56.1, 56.65))
        sidestep = 0.
        moving_aside = False
        # Susie gives the incoming stride room before crossing back behind it.
        for tick, clearance in ((1578, 39), (1767, 24), (1941, 31), (2124, 40)):
            age = t * S.FPS - tick
            if -36 < age < 38:
                sidestep = clearance * ease(section(age, -36, -14)) * (1 - ease(section(age, 10, 38)))
                moving_aside = age < -14 or age > 10
                break
        stride = int(t * 7) % 4 if moving_aside or 54.3 < t < 75 else 0
        return actor('spr_susier_dark_eyes', stride, lerp(228, 333, u) - sidestep, lerp(492, 474, u) - 5 * hop)
    if S.DOUBLES[0][0] <= t < S.DOUBLES[0][0] + 1.48:
        return actor('spr_susie_shock_r', 0, 196, FLOOR)
    return actor('spr_susier_dark_eyes', 0, 196, FLOOR)


def bike(t):
    """World pivot and visible native pose. Coast only while entering or towing."""
    if t < S.T['bike_start']:
        return None
    if t < S.T['brake']:
        u = section(t, S.T['bike_start'], S.T['brake'])
        wave = S.T['bike_bell'] - .12 <= t < S.T['bike_bell'] + .58
        return lerp(449, STALL_X, 1 - (1 - u) ** 1.46), 493, int(t * 12) % 6, wave, True, False
    if t < S.T['stall']:
        u = section(t, S.T['brake'], S.T['stall'])
        return STALL_X + 3 * sin(u * pi), 493, int(t * 12) % 6, False, u < .58, False
    # The powerless pedal tries rock the frame but do not translate the tire.
    stumble = 0.
    wave = False
    for start in (11.1, 14.92):
        u = section(t, start, start + .34)
        if 0 < u < 1:
            stumble = 2 * sin(u * pi)
    if 22.63 <= t < 23.12:
        wave = True
        stumble = 3 * sin(pi * section(t, 22.63, 23.12))
    if 23.63 <= t < 24.03 or 25.25 <= t < 25.76:
        wave = True
    travel, force = pull_activity(t)
    if 44.8 <= t < 45.66 or 48.88 <= t < 49.24:
        wave = True
    return STALL_X - travel, 493 - stumble + force, int(t * 8) % 6, wave, False, t >= S.T['dismount']


def lancer(t):
    if t < S.T['dismount']:
        return None
    if t < S.T['dismount'] + .52:
        u = section(t, S.T['dismount'], S.T['dismount'] + .52)
        return actor('spr_lancer_lt', 0, lerp(PARK_X - 10, 279, u), lerp(482, 471, u) - 11 * sin(pi * u))
    if S.T['unhook'] - .16 <= t < S.T['unhook'] + .23:
        u = section(t, S.T['unhook'] - .16, S.T['unhook'] + .23)
        return actor('spr_lancer_lt', 0, 278 - 6 * sin(pi * u), 471)
    u = ease(section(t, 54.4, 75.4))
    idling = 0 < u < 1
    x, y = lerp(279, 366, u), lerp(471, 476, u)
    if speaking(t, 'lancer'):
        return actor('spr_lancer_lt_laugh', int(t * 5) % 2, x, y - int(t * 5) % 2, flip=True)
    bob = int(t * 10) % 2 if idling else 0
    return actor('spr_lancer_lt', 0, x, y - bob, flip=True)



# Rocking the arm changes the visible bounding box on Queen's side sprites.
# These fixed sheet-space stance pivots retain the same torso and floor anchor.
QUEEN_PIVOTS = {'left': (19, 62), 'right': (14, 62), 'up': (16, 62), 'down': (17.5, 63)}
QUEEN_ROUTE = (
    (S.T['queen_arrive'], (371, 461), 'left'),
    (S.T['queen_near'], (308, 461), 'left'),
    (S.T['queen_look'], (308, 461), 'left'),
    (S.T['queen_sip'], (308, 475), 'down'),
    (40.77, (308, 475), 'down'),
    (42.94, (373, 475), 'down'),
    (44.65, (373, 475), 'down'),
    (45.85, (373, 439), 'down'),
    (48.63, (373, 439), 'down'),
    (52.00, (373, 338), 'up'),
    (54.47, (447, 338), 'right'),
    (54.84, (447, 327), 'down'),
    (61.20, (447, 327), 'down'),
    (63.47, (379, 327), 'left'),
    (67.17, (379, 216), 'down'),
    (69.40, (379, 216), 'down'),
    (70.60, (379, 180), 'up'),
    (71.20, (397, 180), 'down'),
    (S.DOUBLES[-1][0], (397, 180), 'down'),
)


def queen_cel(facing, frame_index, position):
    art = native(f'spr_queen_walk_{facing}', frame_index)
    pivot_x, pivot_y = QUEEN_PIVOTS[facing]
    return art, round(position[0] - pivot_x), round(position[1] - pivot_y)


def queen_walk(t):
    for (start, origin, idle), (end, target, _) in zip(QUEEN_ROUTE, QUEEN_ROUTE[1:]):
        if t >= end:
            continue
        dx, dy = target[0] - origin[0], target[1] - origin[1]
        distance = abs(dx) + abs(dy)
        if not distance:
            return queen_cel(idle, 0, origin)
        if dx:
            facing = 'right' if dx > 0 else 'left'
        else:
            facing = 'down' if dy > 0 else 'up'
        u = section(t, start, end)
        return queen_cel(facing, int(distance * u / 6.5) % 4, blend(origin, target, u))
    return queen_cel('down', 0, QUEEN_ROUTE[-1][1])


def queen(t):
    if t < S.T['queen_arrive']:
        return None
    if S.DOUBLES[-1][0] <= t < S.T['queen_wrap']:
        return actor('spr_cutscene_city01_queen_shocked', 0, *QUEEN_ROUTE[-1][1])
    return queen_walk(t)


def handle(b):
    return (b[0] - 23, b[1] - 18)


def figure_hand(character):
    art, x, y = character
    left, top, right, bottom = art.getbbox()
    return (x + right - 3, y + round(top + (bottom - top) * .56))


def arc_length(path):
    return sum(dist(a, b) for a, b in zip(path, path[1:]))


def blend(a, b, u):
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u)


def sampled_path(points, count, spacing=None):
    segments = [(a, b, dist(a, b)) for a, b in zip(points, points[1:]) if dist(a, b) > .001]
    if not segments:
        return [points[0]] * count
    length = sum(segment[2] for segment in segments)
    index, walked = 0, 0.
    result = []
    for i in range(count):
        target = min(length, i * spacing) if spacing is not None else length * i / (count - 1)
        a, b, span = segments[index]
        while target > walked + span and index + 1 < len(segments):
            index += 1
            walked += span
            a, b, span = segments[index]
        result.append(blend(a, b, (target - walked) / span))
    return result


def unfurl(old, new, progress):
    if progress <= 0:
        return old
    if progress >= 1:
        return new
    count = max(48, round(max(arc_length(old), arc_length(new)) / 4) + 1)
    first, last = sampled_path(old, count), sampled_path(new, count)
    return tuple(blend(a, b, ease(1.26 * progress - .26 * i / (count - 1)))
                 for i, (a, b) in enumerate(zip(first, last)))


def stage(t):
    return sum(t >= beat for beat, _ in S.DOUBLES)


@lru_cache(maxsize=1024)
def folded_path(start, end, length, key):
    """Unfold a candidate until the visible centerline equals the supplied length."""
    if length <= dist(start, end):
        return (start, end)
    count = (1, 2, 3, 4, 5)[key]
    width = max(abs(start[0] - end[0]) + 12, length * 1.42 / count)
    mid = (start[0] + end[0]) / 2
    apex = []
    spacing = (10., 8., 7., 6., 5.6)[key]
    for i in range(count):
        offset = (width / 2 - i % 3 * 2.3) * (1 if i % 2 == 0 else -1)
        y = FLOOR + 5 + (i - count / 2) * spacing
        apex.extend(((mid + offset, y - 2.2), (mid + offset * .95, y + 1.1)))
    if start[0] < end[0]:
        apex.reverse()
    linear = [blend(start, end, (i + 1) / (len(apex) + 1)) for i in range(len(apex))]
    lo, hi = 0., 1.
    for _ in range(17):
        amount = (lo + hi) / 2
        path = smooth_folds([start, *(blend(a, b, amount) for a, b in zip(linear, apex)), end])
        if arc_length(path) < length:
            lo = amount
        else:
            hi = amount
    return tuple(path)


def local_scarf(t, collar, hand, b, k):
    if k == 0:
        return (collar[0],)
    fold_start = collar[-1]
    length = SCARF_LENGTH * 2 ** k - arc_length(collar)
    tip = (220, FLOOR - 1)
    if S.T['cast'] <= t < S.T['handle_catch']:
        u = section(t, S.T['cast'], S.T['handle_catch'])
        tx, ty = blend(tip, handle(b), ease(u))
        tip = (tx, ty - 21 * sin(pi * u))
    elif S.T['handle_catch'] <= t:
        tip = handle(b)
    if S.T['brace'] <= t:
        span = [hand, (lerp(hand[0], tip[0], .46), lerp(hand[1], tip[1], .46) + 1.5), tip]
        return (*smooth_folds(collar), *folded_path(fold_start, hand, length - arc_length(span), k)[1:], *span[1:])
    return (*smooth_folds(collar), *folded_path(fold_start, tip, length, k)[1:])


def scarf_path(t, neck, hand, b):
    k = min(stage(t), 4)
    newest = local_scarf(t, neck, hand, b, k)
    if not k:
        return newest
    beat = S.DOUBLES[k - 1][0]
    progress = section(t, beat, beat + .65)
    if progress >= 1:
        return newest
    if k == 1:
        return partial(newest, ease(progress))
    return unfurl(local_scarf(t, neck, hand, b, k - 1), newest, progress)


def dropped_chain(d, x0, y0, t):
    if t < S.T['brake'] + .10:
        return
    x, y = STALL_X - 8 - x0, 496 - y0
    dart = 1 - ease(section(t, S.T['brake'] + .10, S.T['stall'] + .10))
    x, y = round(x + dart * 8), round(y - dart * 8)
    # Three fallen links carry the sprocket gray from the bike sprite.
    d.ellipse((x, y, x + 3, y + 2), outline=(155, 160, 174))
    d.ellipse((x + 3, y + 1, x + 6, y + 3), outline=(105, 112, 132))
    d.line(((x + 6, y + 2), (x + 8, y + 1)), fill=(153, 158, 178), width=1)


def rewind_marker(d, x, y, t):
    u = section(t, S.T['handle_catch'], S.T['handle_tie'])
    d.arc((x - 3, y - 4, x + 4, y + 4), 20, 40 + round(310 * u), PINK_LIGHT, width=1)
    if t >= S.T['handle_tie']:
        d.line(((x - 2, y + 1), (x + 2, y - 2)), PINK, width=2)


@lru_cache(None)
def portrait(face, index=0):
    art = native(face, index)
    return art.crop(art.getbbox())


FACE = {'ralsei': 'spr_face_r_dark', 'lancer': 'spr_face_l0',
        'susie': 'spr_face_s0', 'queen': 'spr_face_queen'}


def writer_rows(cue, columns):
    if all(len(r) <= columns for r in cue['rows']):
        return cue['rows']
    return textwrap.wrap(cue['text'], width=columns, break_long_words=False, break_on_hyphens=False)


def dialogue(dst, t, vertical):
    cue = active(t)
    if cue is None:
        return
    left, y, w, h = (5, 270, 230, 77) if vertical else (12, 150, 296, 83)
    dst.paste(box(w, h), (left, y))
    n = round(cue['rate'] * (t - cue['start'])) + 1
    intro = cue['speaker'] == 'intro'
    inset = 76 if vertical else 91
    lines = writer_rows(cue, (w - inset - 10) // 8) if not intro else cue['rows']
    if not intro:
        face = portrait(FACE[cue['speaker']])
        face_center = left + (33 if vertical else 45)
        paste(dst, face, face_center - face.width // 2, y + (h - face.height) // 2)
        writer(dst, '*', left + inset - 16, y + 14)
    for i, row in enumerate(lines):
        x = (dst.width - 8 * len(row)) // 2 if intro else left + inset
        ty = y + 14 + 18 * i
        writer(dst, row[:max(0, n)], x, ty)
        n -= len(row) + 1


@lru_cache(None)
def hud_font():
    metadata = re.sub(r',(\s*[}\]])', r'\1', (ART / 'fnt_small.yy').read_text(encoding='utf-8-sig'))
    return Image.open(ART / 'fnt_small.png').getchannel('A'), json.loads(metadata)['glyphs']


@lru_cache(maxsize=16)
def multiplier_art(value):
    digits = str(value)
    atlas, metrics = hud_font()
    mask = Image.new('L', (6 + 5 * len(digits), 7))
    draw = ImageDraw.Draw(mask)
    draw.line((1, 2, 3, 4), fill=255)
    draw.line((1, 4, 3, 2), fill=255)
    for i, char in enumerate(digits):
        g = metrics[str(ord(char))]
        cell = atlas.crop((g['x'], g['y'], g['x'] + g['w'], g['y'] + g['h']))
        mask.paste(cell, (5 + i * 5, 1))
    mask = mask.resize((mask.width * 2, mask.height * 2), Image.Resampling.NEAREST)
    stamp = Image.new('RGBA', mask.size, (0, 0, 0, 0))
    stamp.paste((0, 0, 0, 255), mask=mask.filter(ImageFilter.MaxFilter(3)))
    stamp.paste((255, 255, 255, 255), mask=mask)
    return stamp.crop(stamp.getbbox())


def scale_label(dst, t, vertical):
    current = stage(t)
    if current:
        paste(dst, multiplier_art(2 ** current), 12, 44 if vertical else 16)


def camera(t, vertical):
    """Camera stops correspond to who is acting, in both landscape and portrait."""
    stops = (
        (0, 8.5, 222),
        (8.5, 10.2, 294),
        (15.20, 16.45, 233),
        (20.35, 21.36, 268),
        (22.28, 23.4, 293),
        (26.45, 27.25, 261),
        (28.9, 29.8, 253),
        (32.83, 33.7, 244),
        (S.T['queen_arrive'], S.T['queen_near'], 271),
        (39.57, 40.44, 230),
    )
    center = 222 if vertical else 230
    for start, end, target in stops[1:]:
        if t < start:
            break
        center = lerp(center, target, ease(section(t, start, end)))
    return center


# The centreline advances through the existing named landmarks. Each section
# starts at the preceding tip, so the new fabric remains joined to the collar.
ROUTE_START = (227, 478)
ROUTE_SECTIONS = (
    ((207, 477), (192, 466), (173, 464), (155, 477), (131, 480), (112, 468)),
    ((110, 481), (144, 493), (207, 491), (290, 486), (350, 478), (371, 505),
     (369, 542), (378, 570), (397, 555), (395, 513), (412, 482)),
    ((457, 473), (492, 453), (528, 453), (548, 441), (548, 419), (505, 408),
     (482, 425), (487, 444), (452, 458), (421, 463), (393, 475)),
    ((371, 451), (378, 407), (376, 364), (384, 333), (417, 314), (444, 313),
     (464, 301), (472, 288), (481, 301), (459, 317), (425, 324), (404, 306)),
    ((390, 276), (370, 257), (370, 220), (365, 200), (345, 192), (316, 188), (287, 176),
     (290, 158), (323, 157), (348, 169), (365, 185)),
    ((388, 188), (405, 174), (410, 155), (438, 151), (480, 160), (515, 139),
     (530, 118), (521, 108), (502, 111)),
    ((516, 103), (521, 89), (508, 77), (495, 76), (490, 87), (496, 101), (511, 108),
     (530, 103), (530, 92), (517, 99), (496, 112), (467, 128), (436, 141), (407, 145),
     (373, 152), (338, 145), (306, 135), (273, 124), (243, 112), (229, 104), (223, 87),
     (234, 77), (247, 77), (254, 90), (244, 104), (229, 109), (216, 103), (212, 115),
     (220, 134), (214, 146)),
)
REACH = (1.54, 1.76, 1.44, 1.81, 1.68, 1.88, 2.24)
VIEWS = (
    (176, 453, 1.37), (369, 511, 1.48), (498, 433, 1.42),
    (432, 305, 1.43), (354, 208, 1.54), (426, 156, 1.75), (378, 289, 3.18),
)


def partial(path, portion):
    if portion >= 1:
        return list(path)
    if portion <= 0:
        return [path[0]]
    left = arc_length(path) * portion
    strip = [path[0]]
    for start, end in zip(path, path[1:]):
        width = dist(start, end)
        if width > left:
            strip.append(blend(start, end, left / width))
            break
        strip.append(end)
        left -= width
    return strip


@lru_cache(maxsize=8)
def route_section(index):
    start = ROUTE_START if index == 0 else ROUTE_SECTIONS[index - 1][-1]
    return tuple(smooth_folds((start, *ROUTE_SECTIONS[index])))


@lru_cache(maxsize=256)
def town_route(t):
    """An expanding continuous folded width of fabric, sampled through town."""
    outward = [ROUTE_START]
    for index, ((beat, _), reach) in enumerate(zip(S.DOUBLES[4:], REACH)):
        if t < beat:
            break
        strip = partial(route_section(index), ease(section(t, beat, beat + reach)))
        outward.extend(strip[1:])
    return outward


def town_scarf(t, collar, hand, b):
    x, y = collar[-1]
    heading = clamp((ROUTE_START[0] - x) / 20 + .5) * 2 - 1
    spine = (*collar, (x + heading * 8, y + 2), ROUTE_START)
    outward = town_route(t)
    path = [*smooth_folds(spine), *outward[1:]]
    if t < S.T['unhook'] + 1.16:
        back = []
        for i, (x, y) in enumerate(outward[:-1]):
            a, e = outward[max(0, i - 1)], outward[i + 1]
            tx, ty = e[0] - a[0], e[1] - a[1]
            speed = max(hypot(tx, ty), .01)
            back.append((x + ty / speed * 7.1, y - tx / speed * 7.1))
        back = smooth_folds([path[-1], *reversed(back), hand, handle(b)])
        retract = 1 - ease(section(t, S.T['unhook'], S.T['unhook'] + 1.16))
        path.extend(partial(back, retract)[1:])
    return path


def draw_scarf(d, t, neck, hand, bike, x0, y0):
    first_town = S.DOUBLES[4][0]
    if t < first_town:
        cloth(d, scarf_path(t, neck, hand, bike), x0, y0, radius=2.05)
        return
    path = town_scarf(t, neck, hand, bike)
    progress = section(t, first_town, first_town + .98)
    if progress < 1.:
        path = unfurl(local_scarf(t, neck, hand, bike, 4), path, progress)
    banner = None
    if t >= S.DOUBLES[-1][0]:
        previous_tip = town_scarf(S.DOUBLES[-1][0], neck, hand, bike)
        banner = arc_length(previous_tip)
    cloth(d, path, x0, y0, radius=lerp(2.05, 3.10, ease(progress)), banner=banner)


def camera_view(t, dr, vertical):
    # Each lens stays on a single pixel grid. Reframe on the action or pan along
    # the street rather than continuously resampling the whole town to zoom.
    if t < 40.0:
        return camera(t, vertical), FLOOR - (16.5 if vertical else 26), 1.
    if t < 47.18:
        handoff = ease(section(t, 40.0, 40.82))
        cx = lerp(camera(40.0, vertical), 216, handoff)
        west = ease(section(t, 40.95, 42.52))
        back = ease(section(t, 43.45, 46.28))
        return cx - 36 * west + 37 * back, 458.5 if vertical else 449, 1.
    if t < 57.55:
        pan = ease(section(t, 52.80, 55.40))
        return lerp(285, 463, pan), lerp(468, 449, pan), 2.
    if t < 78.42:
        # In the wide shot Ralsei and the northern landmarks share the frame.
        # Leave the camera here while the next foot comes down.
        east = ease(section(t, 58.95, 61.15))
        north = ease(section(t, 64.84, 67.48))
        gate = ease(section(t, 70.95, 73.18))
        return 335 + 38 * east + 17 * gate, 434 - 44 * east - 50 * north - 27 * gate, 2.
    return 378, 289, 3.18


def queen_wrap(d, t, q, x0, y0):
    if q is None or t < S.T['queen_wrap']:
        return
    art, x, y = q
    visible = art.getbbox()
    left, right = x + visible[0] - 1, x + visible[2] + 1
    u = ease(section(t, S.T['queen_wrap'], S.T['queen_peek']))
    y_base = y + visible[3] - 12
    lifts = round(lerp(1, 22, u))
    folds = [(405, 146), (right + 4, y_base - 4), (right, y_base - 2), (left - 2, y_base)]
    for yy in range(8, lifts + 1, 6):
        row = [(right + 1, y_base - yy), (left - 2, y_base - yy - 1)]
        if yy % 12 == 8:
            row.reverse()
        folds.extend(row)
    cloth(d, smooth_folds(folds), x0, y0, radius=3.15)


def layout(t, vertical):
    base_w, base_h = (120, 213) if vertical else (160, 120)
    dr, ds, dl, dq = ralsei(t), susie(t), lancer(t), queen(t)
    b = bike(t)
    center, cy, zoom_out = camera_view(t, dr, vertical)
    w, h = round(base_w * zoom_out), round(base_h * zoom_out)
    x0, y0 = round(center - w / 2), round(cy - h / 2)
    im = room().crop((x0, y0, x0 + w, y0 + h))
    d = ImageDraw.Draw(im)
    dropped_chain(d, x0, y0, t)
    if b is not None:
        bx, by, cel, wave, rolling, parked = b
        paste(im, bike_cel(cel, wave, rolling, parked), bx - 28 - x0, by - 44 - y0)
    neck, hand = ralsei_collar(t, dr), figure_hand(ds)
    draw_scarf(d, t, neck, hand, b, x0, y0)
    for current in sorted((person for person in (dr, ds, dl, dq) if person is not None),
                          key=lambda p: p[2] + p[0].getbbox()[3]):
        art, x, y = current
        paste(im, art, x - x0, y - y0)
    queen_wrap(d, t, dq, x0, y0)
    if S.T['handle_catch'] <= t < S.T['unhook']:
        hx, hy = handle(b)
        rewind_marker(d, round(hx - x0), round(hy - y0), t)
    im = im.resize((2 * base_w, 2 * base_h), Image.Resampling.NEAREST)
    scale_label(im, t, vertical)
    dialogue(im, t, vertical)
    return im


def frame(t):
    return layout(t, False)


def portrait_frame(t):
    return layout(t, True)
