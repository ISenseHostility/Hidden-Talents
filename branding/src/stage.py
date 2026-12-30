"""The theatre: set pieces that every scene shares. They draw on a kit.Canvas at any size.

t is the place in the loop, 0 up to 1. Every movement here comes back to where it started, so any number of frames
loops without a jump. Most scenes only need Stage at the bottom of this file, which puts all the pieces together.
"""
import math

import numpy as np

from kit import Canvas, Random, flicker, motes, ramp, shift, sprite, wave

TAU = 2 * math.pi


# ------------------------------------------------------------------------------------------------------------ backdrop
def backdrop(c, x, y, w, h, t=0.0, tones=('night0', 'night1', 'night2', 'night3'), glow=None, rays=0, turn=1, stars=0,
             center=None, seed=3):
    """The painted cloth at the back: a dithered gradient, dark at the top.

    glow: steps of warm light behind the performer, for example 1.5. rays: number of sunburst rays, which turn by
    `turn` whole rays per loop. stars: twinkling dots. center: middle of the glow and the rays, (x, y) on the canvas.
    """
    gx, gy, _ = c.grid()
    here = (gx >= x) & (gx < x + w) & (gy >= y) & (gy < y + h)
    cx, cy = center or (x + w / 2, y + h * 0.75)
    dx, dy = gx + 0.5 - cx, gy + 0.5 - cy
    away = np.hypot(dx, dy) / max(w / 2, h)
    value = np.clip((gy + 0.5 - y) / max(h, 1), 0, 1)
    if rays:
        beam = (np.arctan2(dy, dx) / TAU * rays + t * turn) % 1 < 0.5
        value = value + beam * np.clip(1.5 - away, 0.35, 1) / max(len(tones) - 1, 1)
        tones = [*tones, tones[-1]] if len(tones) > 5 else [*tones, f'night{min(5, len(tones))}']
        value = value * (len(tones) - 2) / (len(tones) - 1)
    c.field(value, tones, here, soft=0.8)
    if glow:
        c.light(np.clip(1 - away * 1.5, 0, 1) * glow, here)
    r = Random(seed)
    for _ in range(stars):
        sx, sy, k = x + r() * w, y + r() ** 1.4 * h * 0.8, r()
        shine = 0.5 + 0.5 * wave(t, r.whole(1, 2), k)
        c.px(sx, sy, 'cream3' if shine > 0.86 and k > 0.4 else 'night5' if shine > 0.4 else 'night4')
    return c


# --------------------------------------------------------------------------------------------------------------- floor
def floor(c, x, y, w, h, lip=5, plank=11, center=None, tones='wood', seed=5):
    """Wooden boards running away from the audience, ending in the front edge of the stage (lip rows tall).

    y is the back of the stage, y + h - lip its front edge. plank: width of a board at the front.
    """
    gx, gy, dither = c.grid()
    tones = ramp(tones)
    cx = x + w / 2 if center is None else center
    deep = h - lip
    here = (gx >= x) & (gx < x + w) & (gy >= y) & (gy < y + deep)
    eye = deep * 1.1 + 6  # how far above the back edge the boards would meet
    size = np.maximum(gy - y + eye, 1) / (deep + eye)
    across = (gx + 0.5 - cx) / size / plank + 0.5
    board = np.floor(across).astype(int)
    r = Random(seed)
    table = [(r(), r(0.1, 0.9), r(0.1, 0.9)) for _ in range(256)]
    pick = np.array(table)[board % 256]
    near = np.clip((size - eye / (deep + eye)) / (1 - eye / (deep + eye)), 0, 1)  # 0 at the back, 1 at the front
    c.field(np.where(pick[..., 0] < 0.5, 0.0, 1.0), (tones[2], tones[3]), here, soft=0)
    # Grain: a few long dashes that run with the boards.
    lane = np.floor(across * 5 + 0.01).astype(int)
    grain = (np.sin(lane * 12.9 + near * 9) > 0.86) & (lane % 5 != 0)
    c.light(-1, here & grain & (near > 0.25))
    seam = here & (board != shift(board, 1, 0)) & (gx > x)
    c.light(1, here & shift(seam, 1, 0) & (near > 0.3))
    c.paint(seam, tones[1])
    for column in (1, 2):
        joint = np.abs(near - pick[..., column]) < 0.5 / max(deep, 1)
        c.paint(here & joint, tones[1])
    dim = np.clip(1.7 - (gy - y) / max(deep * 0.35, 2), 0, 1.7)
    side = np.clip(np.abs(gx - cx) / max(w / 2, 1) * 1.6 - 0.8, 0, 0.8)
    c.light(-np.maximum(dim, side), here, soft=0.5)
    # The front edge: a worn bright nose, then panels in the shade.
    fy = y + deep
    if lip:
        c.rect(x, fy, w, lip, tones[1])
        face = (gx >= x) & (gx < x + w) & (gy > fy) & (gy < fy + lip)
        c.light(-1, face & (gy >= fy + 2) & (dither < 0.5))
        c.paint(face & ((gx - int(cx)) % (plank * 2) == 0) & (gy > fy + 1), tones[0])
        c.rect(x, fy, w, 1, tones[5])
        c.paint((gy == fy) & (gx >= x) & (gx < x + w) & (dither < 0.3), tones[4])
        if lip > 2:
            c.rect(x, fy + 1, w, 1, tones[3])
        c.rect(x, fy + lip - 1, w, 1, 'ink')
    return c


# ------------------------------------------------------------------------------------------------------------- curtains
def _breaks(n, seed):
    """Uneven fold borders from 0 to 1."""
    r = Random(seed)
    widths = np.array([r(0.7, 1.3) for _ in range(n)])
    return np.concatenate([[0], np.cumsum(widths)]) / widths.sum(), [r(0.78, 1) for _ in range(n)]


def curtain(c, x, y, w, h, t=0.0, side='left', folds=None, sway=1.0, tie=None, waist=0.45, tones='velvet', lit=0.0,
            fringe=3, trim=True, seed=1):
    """One hanging curtain. x, y is its top left corner; it hangs from the side it is on.

    folds: how many; keep the number fixed while you change w and the curtain gathers and opens believably.
    sway: how far the hem swings. tie: height of a gold rope that gathers it, 0..1, or None for a straight curtain.
    waist: how wide it is at the rope. lit: extra steps of light on the whole curtain. fringe: gold rows at the hem.
    trim: gold piping down the open edge.
    """
    w, h = int(round(w)), int(round(h))
    if w < 2 or h < 2:
        return c
    tones = ramp(tones)
    n = folds or max(2, round(w / 8))
    borders, gain = _breaks(n, seed)
    p = Canvas(w + 6, h + 1)
    gx, gy, dither = p.grid()
    v = np.clip(gy / max(h - 1, 1), 0, 1)
    swing = sway * v ** 1.6
    edge = np.full(p.a.shape[:2], float(w)) + swing * (1.1 * wave(t) + 0.4 * wave(t, 2, 0.3)) * min(1, w / 24)
    if tie:
        above = np.clip(v / tie, 0, 1)
        below = np.clip((v - tie) / (1 - tie), 0, 1)
        shape = np.where(v < tie, 1 - (1 - waist) * above ** 2.2, waist + (1 - waist) * 0.42 * np.sqrt(below))
        edge = edge * shape
    u = np.clip((gx + 0.5) / np.maximum(edge, 1), 0, 1)
    ripple = np.sin(TAU * (t + v * 0.55)) * swing * 0.018 * np.sin(u * math.pi)
    where = np.interp(np.clip(u + ripple, 0, 0.9999), borders, np.arange(n + 1))
    fold = np.clip(where.astype(int), 0, n - 1)
    s = where - fold
    # A fold: a dark crease, a quick rise to the bright ridge, then a slow fall. The ridge is what catches the light.
    ridge = np.where(s < 0.42, np.sin(np.clip(s / 0.42, 0, 1) * math.pi / 2), np.cos((s - 0.42) / 0.58 * math.pi / 2))
    ridge = np.clip(ridge, 0, 1) ** 0.85 * np.array(gain)[fold]
    cloth = (gx + 0.5 < edge) & (gy < h - 1.6 + ridge * 1.5)
    level = 0.25 + ridge * (2.7 + 0.5 * u) + 0.55 * v * ridge - np.clip(1 - gy / 9, 0, 1) * 0.8 + lit
    if tie:
        level -= np.clip(1 - np.abs(v - tie) * h / 5, 0, 1) * 0.9
    p.field(np.clip(level / (len(tones) - 1), 0, 1), tones, cloth, soft=0.55)
    if fringe:
        low = cloth & ~shift(cloth, 0, -(fringe + 1)) & (gy > h - fringe - 4)
        band = low & shift(cloth & ~low, 0, 1)
        gold = ramp('gold')
        p.field(np.clip((ridge * 2.4 + 0.7) / 4, 0, 1), gold, low, soft=0.4)
        p.light(-1, low & ~band & (gx % 2 == 0))
        p.light(1, band & (ridge > 0.35))
        p.paint(shift(band, 0, -1) & cloth & ~low, tones[0])
    if trim:
        pipe = cloth & (gx + 0.5 > edge - 1.6) & (gy < h - 2 - fringe)
        p.paint(pipe, 'gold2').paint(pipe & (gy % 3 == 0), 'gold3')
        p.paint(shift(pipe, -1, 0) & cloth & ~pipe, tones[1])
    if tie:
        ty = tie * (h - 1)
        size = max(2, round(h / 32))
        reach = waist * w
        cord = np.abs(gy - (ty - 2 + 4 * np.clip(gx / max(reach, 1), 0, 1) ** 0.7)) <= size / 2
        cord &= gx + 0.5 < edge + 1
        p.paint(cord, 'gold2')
        p.paint(cord & ~shift(cord, 0, 1), 'gold4')
        p.paint(cord & ~shift(cord, 0, -1), 'gold1')
        p.light(-1, cord & ((gx + gy) % 4 == 0))
        p.paint(shift(cord, 0, 1) & ~cord & cloth, tones[0])
        tassel(p, reach * 0.8 + 1.2 * wave(t, 1, 0.1) * min(1, sway), ty + 2 + size / 2, max(5, round(h / 9)))
    p.paint(shift(p.solid, 1, 0) & ~p.solid, 'ink')
    left = x if side == 'left' else x + w - p.w
    shade(c, p, left, y, 2 if side == 'left' else -2, 0, flip=side != 'left')
    c.blit(p, left, y, flip=side != 'left')
    return c


def shade(c, shape, x, y, dx, dy, steps=1, flip=False):
    """Darkens what lies under a canvas that is about to be drawn at x, y: a soft shadow dx, dy further."""
    where = Canvas(c.w, c.h).blit(shape, x + dx, y + dy, flip=flip).solid
    return c.light(-steps, where)


TASSEL = '''
..b..
.abc.
.bcd.
..d..
.abc.
abbcd
abbcd
abbcd
b.c.d
'''


def tassel(c, x, y, h=9):
    """A gold tassel, its cord at x, y (the middle of its top). It is 5 wide, or 3 when h is below 8."""
    x, y, h = math.floor(x), math.floor(y), max(4, int(h))
    rows = TASSEL.strip('\n').split('\n')
    if h < 8:
        rows = ['.b.', 'abc', '.d.'] + ['abc'] * (h - 4) + ['b.d']
    else:
        rows = rows[:5] + ['abbcd'] * (h - 6) + rows[-1:]
    tones = {'a': 'gold4', 'b': 'gold3', 'c': 'gold2', 'd': 'gold1'}
    s = sprite(rows, tones, 'ink')
    c.blit(s, x - s.w // 2, y - 1)
    return c


def valance(c, x, y, w, h, t=0.0, swags=None, tones='velvet', fringe=3, tails=True, rail=2, sway=1.0, lit=0.0, seed=2):
    """The draped cloth along the top, with gold fringe. h is its depth at the lowest point of a swag.

    swags: number of drapes. tails: a gold tassel where two meet. rail: rows of gold moulding above it.
    """
    w, h = int(w), int(h)
    n = swags or max(1, round(w / 44))
    tones = ramp(tones)
    p = Canvas(w, h + 3)
    gx, gy, dither = p.grid()
    pos = (gx + 0.5) / w * n
    k = np.clip(pos.astype(int), 0, n - 1)
    s = (pos - k) * 2 - 1  # -1 to 1 across one drape
    r = Random(seed)
    phase = np.array([r() * 0.5 for _ in range(n)])[k]
    swing = sway * np.sin(TAU * (t + phase))
    s = s + swing * 0.03 * (1 - s * s)
    bow = np.sqrt(np.clip(1 - s * s, 0, 1)) * 0.55 + (1 - s * s) * 0.45
    low = (h - rail) * (0.36 + 0.64 * bow) + swing * 0.45 * bow - fringe * 0.4
    v = np.clip((gy - rail) / np.maximum(low, 1), 0, 1.2)
    cloth = (gy >= rail) & (gy - rail < low)
    count = max(2, (h - rail) / 5.5)
    fold = v ** 1.25 * count
    ridge = np.sin((fold % 1) * math.pi) ** 0.9
    level = 0.55 + ridge * 2.5 * (0.55 + 0.45 * bow) + 0.7 * v - 0.9 * np.clip(np.abs(s) * 1.35 - 0.75, 0, 1)
    level -= np.clip(1 - (gy - rail) / 4, 0, 1) * 1.1
    p.field(np.clip((level + lit) / (len(tones) - 1), 0, 1), tones, cloth, soft=0.55)
    if fringe:
        hang = low + fringe - (gx % 2)
        trim = (gy >= rail) & ~cloth & (gy - rail < hang)
        band = trim & shift(cloth, 0, 1)
        p.field(np.clip((2.6 - np.abs(s) * 1.4 + (gx % 2) * 0.8 - 0.3) / 4, 0, 1), ramp('gold'), trim, soft=0.3)
        p.paint(band, 'gold4').paint(band & (np.abs(s) > 0.55), 'gold3')
        p.paint(shift(band, 0, -1) & cloth, tones[1])
    p.paint(shift(p.solid, 0, 1) & ~p.solid & (gy > rail), 'ink')
    shade(c, p, x, y, 1, 3)
    c.blit(p, x, y)
    if rail:
        c.rect(x, y, w, rail, 'gold2').rect(x, y, w, 1, 'gold3' if rail > 1 else 'gold2')
        for i in range(0, w, 4):
            c.px(x + i, y, 'gold4')
        c.rect(x, y + rail, w, 1, 'ink')
    if tails:
        for i in range(n + 1):
            tx = x + w * i / n + 0.8 * sway * wave(t, 1, 0.13 * i)
            tassel(c, tx, y + rail + 1 + (h - rail) * 0.2, max(5, round(h * 0.55)))
    return c


# --------------------------------------------------------------------------------------------------------------- light
def spotlight(c, sx, sy, tx, ty, r, t=0.0, power=1.0, squash=0.28, source=2.0, dust=10, pool=True, mask=None,
              shimmer=0.05, seed=7):
    """A beam from the lamp at sx, sy to a pool of light on the floor around tx, ty, r pixels wide each way.

    Draw it after the backdrop and floor and before the performer. power 0 is off and may change over time.
    squash: height of the pool against its width. source: half the width of the beam at the lamp. dust: motes in it.
    shimmer: how much the light breathes over the loop; 0 is steady and makes smaller GIFs.
    """
    if power <= 0:
        return c
    gx, gy, dither = c.grid()
    px, py = gx + 0.5, gy + 0.5
    dx, dy = tx - sx, ty - sy
    span = math.hypot(dx, dy) or 1
    along = ((px - sx) * dx + (py - sy) * dy) / span / span
    if abs(dy) >= abs(dx):  # slice the beam in rows, so that it meets the flat pool cleanly
        along = (py - sy) / (dy or 1)
        off = np.abs(px - (sx + dx * along))
        half = source + (r - source) * along
    else:
        off = np.abs((px - sx) * dy - (py - sy) * dx) / span
        half = source + (r * abs(dy) / span + r * squash * abs(dx) / span - source) * along
    core = np.clip(1 - off / np.maximum(half, 1), 0, 1)
    glow = np.clip((half - off) / 1.5 + 0.3, 0, 1) * (3.0 - 1.7 * np.clip(along, 0, 1) ** 0.7 + 0.45 * core)
    power = power * (1 + shimmer * (math.sin(TAU * t) - 1))
    air = (along > 0) & (along <= 1)
    ring = ((px - tx) / r) ** 2 + ((py - ty) / max(r * squash, 1)) ** 2
    disc = (ring <= 1) if pool else np.zeros_like(air)
    beam = np.where(air & ~disc, glow, 0) * power
    allowed = np.ones_like(air) if mask is None else mask
    c.light(beam, allowed, soft=0.8)
    if pool:
        c.light((2.0 + 1.3 * np.clip(1 - ring * 1.6, 0, 1)) * power, disc & allowed, soft=0.4)
    if dust and power > 0.4:
        inside = air & (off < half - 1) & allowed
        left, right = min(sx, tx - r), max(sx, tx + r)
        motes(c, t, dust, (left, min(sy, ty), right - left, abs(ty - sy) + 1), seed, mask=inside)
    return c


def shadow(c, cx, y, r, lift=0.0, steps=2):
    """The shadow of a performer on the floor. y is where the feet are; lift: how many pixels it is off the floor."""
    small = max(0.3, 1 - lift / 30)
    gx, gy, _ = c.grid()
    away = np.hypot((gx + 0.5 - cx) / (r * small), (gy + 0.5 - y) / max(1.2, r * small * 0.24))
    return c.light(-np.clip((1.25 - away) * 3, 0, 1) * steps * (0.5 + 0.5 * small), soft=0.6)


def lamp(c, x, y, tx, ty, size=5, on=True):
    """The theatre lamp itself, hanging at x, y and pointing at tx, ty."""
    a = math.atan2(ty - y, tx - x)
    ux, uy = math.cos(a), math.sin(a)

    def at(f, s):
        return x + ux * f * size - uy * s * size, y + uy * f * size + ux * s * size

    can = c.poly_mask([at(-1.1, -0.45), at(-1.1, 0.45), at(0.5, 0.62), at(1.0, 0.95), at(1.0, -0.95), at(0.5, -0.62)])
    lens = c.poly_mask([at(0.95, -0.85), at(0.95, 0.85), at(1.45, 0.8), at(1.45, -0.8)])
    whole = can | lens
    c.rect(x - 0.5, y - size * 1.8, 1, size * 1.8, 'ink')
    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.paint(shift(whole, ox, oy) & ~whole, 'ink')
    gx, gy, _ = c.grid()
    side = ((gx + 0.5 - x) + (gy + 0.5 - y)) / (size * 2.2) + 0.5
    c.field(np.clip(1 - side, 0, 1), ('stone0', 'stone1', 'stone2', 'stone3'), can, soft=0.3)
    return c.paint(lens, 'cream3' if on else 'stone1')


SHELL = '''
..aaa..
.babcb.
babcbcd
abcbcbd
'''
SMALL_SHELL = '''
.aab.
abcbd
'''


def footlights(c, x, y, w, n=None, t=0.0, power=1.0, reach=9, small=False, seed=11):
    """A row of brass shells along the front of the stage. y is the row they stand on; light spills up behind them.

    reach: how high the spill goes. small: smaller shells, for thin pictures.
    """
    n = n or max(2, round(w / 26))
    shell = sprite(SMALL_SHELL if small else SHELL, {'a': 'gold4', 'b': 'gold3', 'c': 'gold2', 'd': 'gold0'}, 'ink')
    gx, gy, _ = c.grid()
    spots = [x + w * (i + 0.5) / n for i in range(n)]
    amount = np.zeros((c.h, c.w))
    for i, bx in enumerate(spots):
        beat = 0.72 + 0.28 * flicker(t, seed + i)
        up = np.clip((y - 1 - gy) / max(reach, 1), 0, 1)
        wide = 3 + up * reach * 0.7
        side = np.clip(1 - np.abs(gx + 0.5 - bx) / wide, 0, 1)
        amount = np.maximum(amount, np.where(gy < y, side * (1 - up) * 2.6 * beat * power, 0))
    c.light(amount, soft=0.7, limit='gold4')
    for i, bx in enumerate(spots):
        left = math.floor(bx - shell.w / 2)
        c.blit(shell, left, y - shell.h + 1)
        if power > 0.2:
            hot = flicker(t, seed + i) > 0.35
            c.rect(left + 2, y - shell.h + 1, shell.w - 4, 1, 'cream3' if hot else 'gold4')
    return c


# ------------------------------------------------------------------------------------------------------------ audience
HEADS = [
    # Seen from behind, so there is no need for faces: a player, a villager, a cat, a creeper, a gentleman in a top
    # hat, a sheep, a witch, a rabbit, a chicken and an armadillo of a haircut.
    '''
...########...
...########...
...########...
...########...
...########...
...########...
.....####.....
.############.
##############
##############
''', '''
...######...
..########..
..########..
..########..
.##########.
.##########.
..########..
..########..
...######...
.##########.
############
''', '''
.##......##.
.###....###.
.##########.
.##########.
.##########.
.##########.
..########..
...######...
.##########.
############
''', '''
..########..
..########..
..########..
..########..
..########..
..########..
..########..
....####....
...######...
...######...
...######...
''', '''
....######....
....######....
....######....
....######....
..##########..
....######....
...########...
...########...
.....####.....
.############.
##############
''', '''
....###.###....
...#########...
..###########..
..###########..
..###########..
...#########...
.....#####.....
..###########..
.#############.
###############
''', '''
......##.....
.....####....
.....####....
....#####....
....######...
...#######...
#############
...#######...
...#######...
.....###.....
..#########..
#############
''', '''
..##...##..
..##...##..
..##...##..
..##..##...
..#######..
.#########.
.#########.
..#######..
...#####...
.#########.
###########
''', '''
...#####...
...#####...
..#######..
...#####...
...#####...
..#######..
.#########.
###########
###########
''',
]


def audience(c, x, y, w, h, t=0.0, tone='ink', rim='velvet2', gap=2, cheer=0.25, rows=1, seed=9):
    """A row of heads in the dark, seen from behind. y is the top of the tallest head, y + h the bottom.

    tone: color of the silhouettes. rim: thin edge of stage light on top of them, or None. cheer: share of the
    audience that throws its hands up now and then. rows: 2 puts a dimmer row of heads behind the first one.
    They bob along with whole beats, so the row loops.
    """
    if rows > 1:
        audience(c, x, y, w, h, t, 'velvet0', 'velvet1' if rim else None, gap + 3, cheer / 2, rows - 1, seed + 50)
        y, h = y + 6, h - 6
    r = Random(seed)
    p = Canvas(w, h)
    gx, gy, _ = p.grid()
    at, last = -r.whole(0, 6), -1
    while at < w:
        kind = r.whole(0, len(HEADS) - 1)
        if kind == last:
            kind = (kind + 1) % len(HEADS)
        last = kind
        head = sprite(HEADS[kind], {'#': tone})
        beats, phase, arms = r.whole(1, 2), r(), r() < cheer
        hop = 1 if wave(t, beats, phase) > 0.25 else 0
        top = max(0, 12 - head.h) + r.whole(0, 1) + 1 - hop
        lines = head.solid & ~shift(head.solid, 0, 1)
        lines[max(3, head.h - 6):] = False
        p.blit(head, at, top)
        if rim:
            p.blit(Canvas(head.w, head.h).paint(lines, rim), at, top)
        p.rect(at, top + head.h, head.w, h, tone)
        if arms and wave(t, 1, phase * 0.7) > -0.2:
            lift = 3 if wave(t, 2, phase) > 0 else 1
            for hand in (at - 1, at + head.w - 1):
                p.rect(hand, top + 2 - lift, 2, h, tone)
        at += head.w - 1 + r.whole(0, gap)
    p.paint(gy >= 14, tone)  # no bright slits between the shoulders
    c.blit(p, x, y)
    return c


# ---------------------------------------------------------------------------------------------------------------- sign
def marquee(c, x, y, w, h, t=0.0, fill='velvet1', step=6, speed=2):
    """A sign with chasing bulbs around it. The inside, 5 pixels in from every edge, is yours.

    step: rough distance between bulbs. speed: how many times the pattern moves on per loop, a whole number.
    """
    c.rect(x, y, w, h, 'ink').rect(x + 1, y + 1, w - 2, h - 2, 'gold1').rect(x + 1, y + 1, w - 2, 1, 'gold3')
    c.rect(x + 1, y + 1, 1, h - 2, 'gold2').rect(x + 1, y + h - 2, w - 2, 1, 'gold0')
    c.rect(x + 4, y + 4, w - 8, h - 8, 'ink').rect(x + 5, y + 5, w - 10, h - 10, fill)
    nx, ny = max(1, round((w - 5) / step)), max(1, round((h - 5) / step))
    path = [(x + 2 + (w - 5) * i / nx, y + 2) for i in range(nx)]
    path += [(x + w - 3, y + 2 + (h - 5) * i / ny) for i in range(ny)]
    path += [(x + w - 3 - (w - 5) * i / nx, y + h - 3) for i in range(nx)]
    path += [(x + 2, y + h - 3 - (h - 5) * i / ny) for i in range(ny)]
    for i, (bx, by) in enumerate(path):
        on = (i - math.floor(t * speed * 3 + 1e-9)) % 3 != 0
        c.px(bx, by, 'cream3' if on else 'velvet2')
        if on:
            for ox, oy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                c.px(bx + ox, by + oy, 'gold3')
    return c


# ------------------------------------------------------------------------------------------------------- the whole set
class Stage:
    """The full theatre in two halves, with room for the performers in between.

        s = Stage(200, 96)
        c = s.back(t)                                   # backdrop, floor, spotlight
        shadow(c, s.cx, s.mark, 10)
        c.center(potato, s.cx, s.mark)                  # performers stand on the mark
        s.front(c, t)                                   # footlights, curtains, valance, audience

    cx, mark: where a performer's feet go. floor_y: back edge of the floor. front_y: front edge of the stage.
    inner: (left, right) edges of the open part between the curtains.
    """

    def __init__(self, w, h, floor=None, lip=5, seats=None, top=None, curtains=None, swags=None, cx=None, spot=None,
                 tie=0.6, lights=None, tones=('night0', 'night1', 'night2', 'night3'), rays=0, stars=0, glow=0.0,
                 dust=None, seed=1):
        """floor: depth of the boards. seats: rows of pixels for the audience, 0 for none. top: depth of the valance.
        curtains: width of each curtain. spot: radius of the pool of light. lights: number of footlights, 0 for none.
        """
        self.w, self.h, self.lip = w, h, lip
        self.seats = round(h * 0.13) if seats is None else seats
        self.depth = round(h * 0.2) if floor is None else floor
        self.top = round(h * 0.2) if top is None else top
        self.side = round(min(w * 0.2, h * 0.5)) if curtains is None else curtains
        self.cx = w // 2 if cx is None else cx
        self.front_y = h - self.seats - lip
        self.floor_y = self.front_y - self.depth
        self.mark = self.floor_y + round(self.depth * 0.6)
        self.spot = round(min(w * 0.17, h * 0.34)) if spot is None else spot
        self.swags, self.tie, self.lights, self.tones = swags, tie, lights, tones
        self.rays, self.stars, self.glow, self.seed = rays, stars, glow, seed
        self.dust = round(self.spot * 0.5) if dust is None else dust
        self.inner = (self.side, w - self.side)
        self.folds = max(3, round(self.side / 7))

    def back(self, t=0.0, power=1.0, spot_x=None):
        """A new canvas with everything behind the performers. spot_x moves the pool of light."""
        c = Canvas(self.w, self.h, 'ink')
        backdrop(c, 0, 0, self.w, self.floor_y, t, self.tones, self.glow * power, self.rays, stars=self.stars,
                 center=(self.cx, self.floor_y - 4), seed=self.seed + 2)
        floor(c, 0, self.floor_y, self.w, self.depth + self.lip, self.lip, center=self.cx, seed=self.seed + 4)
        x = self.cx if spot_x is None else spot_x
        gx, gy, _ = c.grid()
        spotlight(c, self.cx, -self.h * 0.12, x, self.mark - 1, self.spot, t, power, dust=self.dust,
                  source=max(2.0, self.spot * 0.16), mask=gy < self.front_y, seed=self.seed + 6)
        return c

    def front(self, c, t=0.0, open=1.0, sway=1.0, footlights_on=1.0):
        """Everything in front of the performers. open: 1 is the resting place at the sides, 0 is closed."""
        if self.lights != 0:
            footlights(c, 0, self.front_y + 1, self.w, self.lights, t, footlights_on, small=self.depth < 14,
                       reach=max(5, round(self.depth * 0.7)), seed=self.seed + 8)
        wide = self.side + (self.w / 2 + 1 - self.side) * (1 - open)
        tie = self.tie if open > 0.97 else None
        tall = self.front_y - 1
        if self.side:
            curtain(c, 0, 0, wide, tall, t, 'left', self.folds, sway, tie, seed=self.seed)
            curtain(c, self.w - round(wide), 0, wide, tall, t + 0.5, 'right', self.folds, sway, tie, seed=self.seed + 1)
        if self.top:
            valance(c, 0, 0, self.w, self.top, t, self.swags, seed=self.seed + 3)
        if self.seats:
            pit = self.front_y + self.lip
            row = c.grid()[1]
            c.field(np.clip(1.15 - (row - pit) / 12, 0, 1), ('velvet1', 'velvet2'), row >= pit, soft=0.7)
            two = 2 if self.seats > 13 else 1
            audience(c, 0, pit - 4, self.w, self.seats + 4, t, rows=two, seed=self.seed + 9)
        return c
