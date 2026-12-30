"""The first ten items, each showing off one of its talents in a small loop.

Every performer is drawn on 32x32 art pixels and saved three times as large, on a transparent background. They appear on
white and on nearly black pages, so everything gets an ink outline, and dark items get a bright rim inside it.
"""
import math

import numpy as np

from kit import Canvas, Random, ease_out, save_gif, shift, sprite, wave

SIZE, SCALE = 32, 3
FLOOR = 31  # the lowest row an outline may touch


# --------------------------------------------------------------------------------------------------------- the workshop
def scene():
    return Canvas(SIZE, SIZE)


def paced(name, frames, ms):
    """The times of an act, with a rest on its first frame. Every item waits a different while (1.2 to 2.6 seconds), so
    a page full of them stays calm and readable, and never jumps all at once. The brush keeps scrubbing."""
    times = list(ms) if isinstance(ms, (list, tuple)) else [ms] * len(frames)
    times[0] += 0 if name == 'brush' else 1200 + sum(ord(ch) * (i + 7) for i, ch in enumerate(name)) % 140 * 10
    return times


def inked(c, color='ink'):
    """The same picture with an outline around it, without growing."""
    return c.outlined(color).crop(1, 1, c.w, c.h)


def stretch(s, w, h):
    """Nearest-neighbor resize of a bare sprite. A squash should add width when it takes height, and back."""
    w, h = max(1, round(w)), max(1, round(h))
    ys = np.minimum(((np.arange(h) + 0.5) * s.h / h).astype(int), s.h - 1)
    xs = np.minimum(((np.arange(w) + 0.5) * s.w / w).astype(int), s.w - 1)
    return Canvas.of(s.a[ys][:, xs])


def leaning(s, by):
    """Slants a sprite around its feet: the top row moves `by` pixels, the bottom row stays."""
    reach = math.ceil(abs(by))
    out = Canvas(s.w + 2 * reach, s.h)
    for y in range(s.h):
        dx = math.floor(by * (s.h - 1 - y) / max(s.h - 1, 1) + 0.5)
        out.a[y, reach + dx:reach + dx + s.w] = s.a[y]
    return out


def stand(c, s, x=16, wide=0, tall=0, lift=0, lean=0, floor=FLOOR):
    """Puts a bare sprite on the floor in a pose and outlines it. wide and tall are pixels added to its size."""
    body = leaning(stretch(s, s.w + wide, s.h + tall), lean).outlined()
    return c.center(body, x, floor + 1 - lift)


ROUND = (2.1, 2.95, 3.85, 4.75)  # the sizes at which a disc this small looks round instead of square or pimpled


def clouds(c, balls, tones):
    """Smoke or gas: round puffs melted into one cloud, lit from the top left. tones: shade, middle, light.

    balls: (x, y, r), the middle of each puff. Puffs that got too small to read as a puff are left out, and none leaves
    the picture.
    """
    layer = Canvas(c.w, c.h)
    puffs = []
    for x, y, r in balls:
        if r >= 1.6:
            r = min(ROUND, key=lambda size: abs(size - r))
            half = math.floor(r + 0.5)
            x, y = (min(max(round(v), half + 1), side - 1 - half) for v, side in ((x, c.w), (y, c.h)))
            puffs.append((x, y, r))
    if not puffs:
        return c
    whole = np.zeros((c.h, c.w), dtype=bool)
    for x, y, r in puffs:
        whole |= layer.ellipse_mask(x, y, r)
    shade, middle, bright = tones
    layer.paint(whole, middle)
    layer.paint(whole & ~shift(whole, -1, -1) & ~shift(whole, 0, -1) | whole & ~shift(whole, 0, -2), shade)
    for x, y, r in puffs:
        if r > 2:
            layer.paint(layer.ellipse_mask(x - r * 0.3, y - r * 0.35, r * 0.55), bright)
    return c.blit(inked(layer), 0, 0)


def smoke_behind(c, balls, tones):
    """clouds, but behind what is already drawn. Puffs that would only peek out as a sliver wait until they are out."""
    seen = []
    for x, y, r in balls:
        puff = c.ellipse_mask(round(x), round(y), max(r, 1.6))
        if (puff & ~c.solid).sum() > 0.55 * puff.sum():
            seen.append((x, y, r))
    front = c.copy()
    return clouds(c, seen, tones).blit(front, 0, 0)


def star(c, x, y, k, color='cream3', dim='gold3'):
    """A glint with an outline, so that it also shows on white. k from 0 to 1."""
    r = round(k * 2)
    if r <= 0:
        return c
    layer = Canvas(c.w, c.h)
    for i in range(1, r + 1):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            layer.px(x + dx, y + dy, dim if i == r and r > 1 else color)
    layer.px(x, y, color)
    return c.blit(inked(layer), 0, 0)


# ----------------------------------------------------------------------------------------------------- poisonous potato
POTATO = sprite('''
.............aabbb....
...........aawbbbbcc..
..........awwbbbbbbcc.
.........awwbbbxbbbccd
.........awbbbbvbbbccd
........abbbbbbbbbbccd
.......abbbbggggbbccdd
......abbbbghhhhgbccdd
....aaabbbbghkkhgcccd.
..aawwbbbbbghkkhgcccd.
.awwwbbbbbbbghhhgcccd.
.awwbbbbbbbbbgggbccdd.
abwbbbxbbbbbbbbbccdd..
abbbbbvbbbbbbbbcccdl..
abbbbbbbbbbxbbccccdl..
bbbbgggbbbbvbccccdl...
bbbghhhgbbbbccccdl....
bbghhkhgbbbccccddl....
.bghhhggcccccddll.....
.ccgggcccccddll.......
..ddcccdddddll........
....ddddlll...........
''', {'w': 'cream3', 'a': 'cream2', 'b': 'wood5', 'c': 'wood4', 'd': 'wood3', 'l': 'leaf2', 'g': 'leaf4', 'h': 'leaf3',
      'k': 'leaf1', 'x': 'wood2', 'v': 'cream2'})
GAS = ('leaf2', 'leaf3', 'leaf4')


def poisonous_potato():
    """Stink trap: it squeezes, hops and leaves a cloud that creeps away over the ground."""
    #        wide tall lift lean
    poses = [(0, 0, 0, 0), (0, 0, 0, 0), (1, -1, 0, 0), (2, -3, 0, -1), (3, -4, 0, -1), (-2, 2, 2, 1), (-1, 1, 5, 2),
             (0, 0, 6, 1), (0, 0, 4, 0), (-1, 1, 1, 0), (2, -3, 0, 0), (1, -1, 0, 0), (-1, 1, 0, 0), (0, 0, 0, 0),
             (0, 0, 0, 0), (0, 0, 0, 0)]
    ms = [100, 90, 70, 70, 130, 50, 60, 80, 60, 50, 80, 70, 80, 90, 90, 90]
    # Each puff: frame it is born, where from, where to, size, in front of the potato or behind it
    puffs = [(5, (19, 28), (28, 27), 4.4, True), (5, (13, 28), (4, 27), 4.4, True), (5, (16, 29), (22, 30), 3.8, True),
             (6, (14, 29), (10, 30), 3.6, True), (6, (22, 27), (28, 20), 3.6, False),
             (6, (10, 26), (4, 19), 3.8, False), (7, (24, 24), (28, 13), 2.8, False), (7, (6, 22), (5, 11), 2.8, False)]
    frames = []
    for i, (wide, tall, lift, lean) in enumerate(poses):
        now = {True: [], False: []}
        for born, (x0, y0), (x1, y1), r, front in puffs:
            k = (i - born) / 9.5
            if 0 <= k < 1:
                go = ease_out(k)
                size = r * min(1, 0.65 + k * 2.5) * (1 if k < 0.4 else 1 - (k - 0.4) * 1.3)
                now[front].append((x0 + (x1 - x0) * go, y0 + (y1 - y0) * go - 4 * k * k, size))
        c = stand(scene(), POTATO, 16, wide, tall, lift, lean)
        smoke_behind(c, now[False], GAS)
        frames.append(clouds(c, now[True], GAS))
    return frames, ms


# ------------------------------------------------------------------------------------------------------ fletching table
def _table():
    """A cube seen from its corner: a target on the left, a feathered arrow on the right, pale planks on top."""
    c = Canvas(22, 22)
    x, y, _ = c.grid()
    left, right = x < 11, x >= 11
    u = np.where(left, x + 0.5, 21.5 - x)  # across a side, from its outer edge to the middle corner: 0 to 11
    v = y - 5 - np.floor(u / 2)  # down a side: 0 to 10
    side = (v >= 0) & (v <= 10)
    edge = (u < 1) | (v <= 0) | (v >= 10) | (u > 10)
    c.paint(side & left, 'cream1').paint(side & left & (u > 1) & (v > 0) & (v < 10), 'cream2')
    c.paint(side & left & edge, 'wood4').paint(side & left & ((v >= 10) | (u > 10)), 'wood3')
    away = np.hypot(u - 5.5, y - 10 - u / 2)
    for r, tone in ((3.9, 'velvet3'), (2.8, 'cream3'), (1.4, 'velvet3')):
        c.paint(side & left & (away < r), tone)
    c.paint(side & right, 'wood4').paint(side & right & (v == 5), 'wood3').paint(side & right & edge, 'wood2')
    for px, py, tone in ((13, 16, 'cream3'), (13, 17, 'cream3'), (14, 16, 'cream3'), (14, 15, 'cream2'),
                         (15, 14, 'wood0'), (16, 12, 'wood0'), (15, 13, 'wood0'), (17, 11, 'wood0'),
                         (18, 9, 'stone4'), (18, 10, 'stone3'), (17, 10, 'stone4'), (19, 9, 'stone3')):
        c.px(px, py, tone)
    for row in range(11):
        half = min(2 * min(row, 10 - row) + 2, 11)
        for px in range(11 - half, 11 + half):
            rim = px < 13 - half or px >= 9 + half
            c.px(px, row, 'wood5' if rim and row < 5 else 'cream1' if rim else
                 'cream1' if (px - 2 * row) % 8 < 2 else 'cream2')
    return c


TABLE = _table()


def arrow(c, x, y, angle, gold=0.0, ground=None):
    """An arrow around the middle x, y. angle in degrees, 0 points up. gold 0..1 turns it into a spectral arrow.

    ground: the row where the arrow disappears into the wood.
    """
    a = math.radians(angle)
    dx, dy = math.sin(a), -math.cos(a)
    layer = Canvas(c.w, c.h)
    shaft, tip, wing, vane = ('wood3', 'stone3', 'cream3', 'velvet4') if gold < 0.4 else \
        ('gold2', 'gold4', 'gold4', 'gold3') if gold < 0.8 else ('gold3', 'cream3', 'cream3', 'gold4')

    def at(along, across=0.0):
        return math.floor(x + dx * along - dy * across + 1e-6), math.floor(y + dy * along + dx * across + 1e-6)

    for k in range(-10, 9):
        layer.px(*at(k / 2), shaft)
    for k in range(-13, -4):  # two feathers with a notch between them for the string
        for side in (-1, 1):
            layer.px(*at(k / 2, side), vane)
            if k < -6:
                layer.px(*at(k / 2, side * 2), wing)
    for k, wide in ((3.5, 1.2), (4.5, 1.0), (5.5, 0.0), (4.5, 0.0)):
        for side in (-wide, wide):
            layer.px(*at(k, side), tip)
    if ground is not None:
        layer.rect(0, ground, c.w, c.h, None)
    return c.blit(inked(layer), 0, 0)


def fletching_table():
    """Spectral arrows: it throws an arrow up, which turns to gold in the air and lands with a twang."""
    #        wide tall arrow: height, angle, gold, stuck in the wood
    acts = [(0, 0, 9, 180, 0, 1), (0, 0, 9, 180, 0, 1), (1, -1, 10, 180, 0, 1), (2, -3, 13, 180, 0, 1),
            (-1, 1, 8, 180, 0, 0), (0, 0, 7, 225, 0, 0), (0, 0, 7, 292, 0, 0), (0, 0, 7, 0, 0.5, 0),
            (0, 0, 7, 68, 1, 0), (0, 0, 7, 135, 1, 0), (0, 0, 8, 180, 1, 0), (2, -3, 13, 180, 1, 1),
            (0, 0, 9, 190, 1, 1), (0, 0, 9, 170, 0.5, 1), (0, 0, 9, 186, 0.5, 1), (0, 0, 9, 180, 0.5, 1)]
    ms = [160, 90, 80, 120, 50, 60, 60, 60, 60, 60, 50, 90, 70, 80, 90, 120]
    glints = {7: (21, 3, 1), 8: (23, 6, 0.5), 11: (24, 8, 0.6), 12: (25, 6, 1), 13: (7, 7, 1), 14: (6, 6, 0.6),
              15: (22, 4, 1)}
    frames = []
    for i, (wide, tall, y, angle, gold, stuck) in enumerate(acts):
        c = stand(scene(), TABLE, 16, wide, tall)
        arrow(c, 16.5, y + 0.5, angle, gold, 12 - tall if stuck else None)
        frames.append(star(c, *glints[i]) if i in glints else c)
    return frames, ms


# ----------------------------------------------------------------------------------------------------------- dragon egg
def _egg():
    c = Canvas(20, 24)
    x, y, _ = c.grid()
    m = c.ellipse_mask(10, 15, 10, 15) & (y < 15) | c.ellipse_mask(10, 15, 10, 9) & (y >= 15)
    lx, ly = (x + 0.5 - 10) / 10, (y + 0.5 - 13) / 12
    lit = 1 - np.hypot(lx + 0.42, ly + 0.42) / 1.6
    c.field(lit * 1.12, ('night0', 'chorus0', 'chorus1', 'chorus2'), m, soft=0)
    # Overlapping scales: a dark V under each one and a light fleck on its upper left.
    dark, fleck = np.zeros_like(m), np.zeros_like(m)
    for row in range(8):
        for k in range(-1, 5):
            sx, sy = k * 5 + (2 if row % 2 else -1), row * 3
            for spots, mask in ((((0, 1), (1, 2), (2, 3), (3, 2), (4, 1)), dark), (((2, 1), (1, 1)), fleck)):
                for px, py in spots:
                    if 0 <= sx + px < 20 and 0 <= sy + py < 24:
                        mask[sy + py, sx + px] = True
    c.light(-1, m & dark & (lit > 0.12))
    c.light(1, m & fleck & ~dark & (lit > 0.38))
    c.rect(5, 6, 2, 3, 'chorus4').px(7, 6, 'chorus4')
    for px, py in ((4, 8), (5, 9), (7, 5), (8, 5)):
        c.px(px, py, 'chorus3')
    # A rim of light at the lower right, so that the egg stands out from a dark page.
    rim = m & ~shift(m, -1, -1)
    c.paint(rim & (lx + ly > 0.3), 'chorus1').paint(rim & (lx + ly > 0.7), 'chorus2')
    return c.paint(rim & (lx + ly > 1.1), 'chorus3')


EGG = _egg()
# Half open and wide open, each in its own dark socket.
EYES = [
    sprite('''
aa....aa
.aa..aa.
''', {'a': 'chorus3'}, outline='night0'),
    sprite('''
aa....aa
abb..bba
.wb..bw.
''', {'a': 'chorus3', 'b': 'chorus4', 'w': 'white'}, outline='night0'),
]
BREATH = ('chorus2', 'chorus3', 'chorus4')


def dragon_egg():
    """Roar: it rocks, holds its breath, opens its eyes and roars out purple dragon's breath."""
    #        wide tall lift lean x eyes
    poses = [(0, 0, 0, 0, 0, 0), (0, 0, 0, -2, 0, 0), (0, 0, 0, -3, 0, 0), (0, 0, 0, 3, 0, 0), (0, 0, 0, -2, 0, 0),
             (0, 0, 0, 2, 0, 0), (1, -2, 0, 0, 0, 0), (3, -4, 0, 0, 0, 1), (3, -4, 0, 0, 0, 1), (-2, 3, 2, 0, 0, 2),
             (-1, 2, 1, 0, 1, 2), (0, 1, 0, 0, -1, 2), (0, 0, 0, 0, 1, 2), (1, -1, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0),
             (0, 0, 0, 0, 0, 0)]
    ms = [140, 80, 110, 60, 70, 80, 70, 110, 90, 50, 60, 60, 70, 80, 90, 90]
    puffs = [(9, (8, 27), (4, 27), 4.2, True), (9, (24, 27), (28, 27), 4.2, True), (9, (11, 29), (9, 30), 3.0, True),
             (9, (21, 29), (23, 30), 3.0, True), (10, (7, 22), (4, 17), 3.6, False),
             (10, (25, 22), (28, 17), 3.6, False), (10, (8, 14), (5, 8), 3.0, False),
             (10, (24, 14), (27, 8), 3.0, False)]
    frames = []
    for i, (wide, tall, lift, lean, dx, eyes) in enumerate(poses):
        now = {True: [], False: []}
        for born, (x0, y0), (x1, y1), r, front in puffs:
            k = (i - born) / 6
            if 0 <= k < 1:
                go = ease_out(k)
                size = r * min(1, 0.7 + k * 3) * (1 if k < 0.45 else 1 - (k - 0.45) * 1.1)
                now[front].append((x0 + (x1 - x0) * go, y0 + (y1 - y0) * go - 4 * k * k, size))
        body = stretch(EGG, EGG.w + wide, EGG.h + tall)
        if eyes:
            look = EYES[eyes - 1]
            body.blit(look, (body.w - look.w) // 2, body.h // 2 + 1 - look.h // 2)
        c = stand(scene(), body, 16 + dx, 0, 0, lift, lean)
        smoke_behind(c, now[False], BREATH)
        frames.append(clouds(c, now[True], BREATH))
    return frames, ms


# ------------------------------------------------------------------------------------------------------------ dead bush
# Branches as (thickness, points) on a 28x23 plot, the ones at the back first.
TWIGS = [
    (1, (7, 16), (4, 17), (1, 16)), (1, (20, 16), (23, 17), (26, 16)), (1, (5, 12), (5, 9), (3, 7)),
    (1, (13, 10), (14, 7), (15, 4)), (1, (10, 9), (11, 6), (10, 3)),
    (2, (13, 20), (8, 16), (4, 12), (3, 9)), (2, (14, 20), (19, 16), (23, 12), (24, 9)),
    (2, (13, 19), (10, 13), (8, 6), (6, 2)), (2, (14, 18), (17, 12), (19, 6), (21, 1)),
    (2, (13, 22), (13, 16), (13, 10), (13, 7)),
]
TIPS = [(3, 9), (6, 2), (13, 7), (21, 1), (24, 9)]
SMOKE = ('stone2', 'stone3', 'stone4')


def _sway(x, y, by, squeeze):
    """Where a point of the bush goes when it bends: the higher up, the further."""
    up = (22 - y) / 22
    return x + by * up ** 1.4 + (x - 13) * squeeze * 0.02, y + squeeze * up


def _bush(by, squeeze, ember=0.0):
    c = Canvas(34, 23)
    for thick, *points in TWIGS:
        points = [_sway(x, y, by, squeeze) for x, y in points]
        for n, ((x0, y0), (x1, y1)) in enumerate(zip(points, points[1:])):
            last = n == len(points) - 2
            fat = thick == 2 and not last
            if fat:
                c.line(x0 + 4, y0, x1 + 4, y1, 'wood2')
            c.line(x0 + 3, y0, x1 + 3, y1, 'wood3' if fat or not last else 'wood4')
    for x, y in TIPS:
        x, y = _sway(x, y, by, squeeze)
        c.px(x + 3, y, 'velvet5' if ember > 0.6 else 'velvet4' if ember > 0.2 else 'wood5')
    return c


def flame(layer, x, y, size, t, lean=0.0):
    """A tongue of fire standing on x, y. size: height in pixels, lean: how far its point is blown aside."""
    tall = max(1, round(size))
    for row in range(tall):
        k = (row + 0.5) / tall
        half = size * 0.36 * min(1, 0.62 + k * 1.6) * min(1, (1 - k) * 1.55)
        mid = x + lean * k * k + math.sin((t + k * 0.6) * math.tau) * k * 1.1
        for dx in range(math.floor(mid - half + 0.5), math.floor(mid + half + 0.5) + 1):
            heat = 1.15 - abs(dx - mid) / (half + 0.8) * 0.8 - k * 0.8
            tone = 'gold4' if heat > 0.6 else 'gold3' if heat > 0.3 else 'gold2' if heat > 0.05 else 'velvet4'
            layer.px(dx, y - row, tone)
    return layer


def dead_bush():
    """Kindling: one whip of the twigs and it is alight, then it blows itself out."""
    #        bend squeeze
    poses = [(0, 0), (-1.5, 1), (-3, 2), (3.4, -1), (2, 0), (-1.6, 0), (-1, 0), (1.4, 0), (1, 0), (-1, 1), (-2, 2),
             (-3, 3), (3.6, -1), (-1.6, 0), (0.8, 0), (0, 0)]
    ms = [130, 80, 120, 60, 80, 80, 80, 80, 80, 80, 70, 110, 60, 80, 90, 110]
    lit = [5, 4, 4, 3, 3]  # the frame in which each tip catches fire
    frames = []
    for i, (bend, squeeze) in enumerate(poses):
        ember = 0 if i < 12 else (15.5 - i) / 3.5
        c = scene()
        bush = _bush(bend, squeeze, ember).outlined()
        c.blit(bush, 16 - 13 - 4, FLOOR + 1 - bush.h)
        fire, smoke = Canvas(SIZE, SIZE), []
        for n, (tx, ty) in enumerate(TIPS):
            x, y = _sway(tx, ty, bend, squeeze)
            x, y = math.floor(x) + 3, math.floor(y) + FLOOR - 23
            if lit[n] <= i < 12:
                size = min(1, 0.45 + (i - lit[n]) * 0.3) * (9 if n in (1, 2, 3) else 7) + 0.7 * math.sin(i * 2.4 + n)
                flame(fire, x, y + 1, size, i / 4 + n * 0.37, -bend * 0.7)
            elif i >= 12 and n in (1, 3, 4):
                k = (i - 12) / 3  # a wisp of two puffs, the upper one further along
                smoke += [(x + 2 * k, y - 1 - 4 * k, 2.1 - 0.9 * k), (x + 2 + k, y - 4 - 4 * k, 2.1 - 0.6 * k)]
        c.blit(inked(fire.rect(0, 0, SIZE, 1, None).rect(0, 0, 1, SIZE, None)), 0, 0)
        frames.append(clouds(c, smoke, SMOKE))
    return frames, ms


# ----------------------------------------------------------------------------------------------------------- sculk vein
# Tendrils as (angle, length, curl, thickness, place of the side shoot, its turn), starting in the middle.
TENDRILS = [
    (14, 15, 0.9, 1.7, 0.45, 1), (47, 18, -0.8, 1.9, 0.5, -1), (92, 14, 0.9, 1.7, 0.5, 1), (133, 18, 0.8, 1.9, 0.45, 1),
    (176, 15, -0.9, 1.7, 0.5, -1), (222, 18, 0.8, 1.9, 0.5, -1), (268, 14, -0.9, 1.7, 0.45, 1),
    (316, 18, 0.8, 1.9, 0.45, -1),
]


def sculk_vein():
    """Snare: it draws its tendrils in, lashes out and clenches, and a pulse of light runs to the tips."""
    #        reach, twist in degrees, how far the pulse has run (0 to 1.4)
    acts = [(0.94, 0, 0), (0.92, 1, 0), (0.84, 6, 0), (0.66, 16, 0), (0.56, 22, 0.1), (0.98, -6, 0.25),
            (1.03, -12, 0.45), (1.0, -9, 0.65), (0.98, -3, 0.85), (0.94, 2, 1.05), (0.97, 3, 1.25), (0.95, 1, 0),
            (0.94, 0, 0), (0.94, 0, 0)]
    ms = [130, 80, 80, 90, 150, 50, 60, 70, 70, 80, 80, 90, 90, 100]
    frames = []
    for i, (reach, twist, pulse) in enumerate(acts):
        c = scene()
        x, y, _ = c.grid()
        far = np.full((SIZE, SIZE), 9.0)  # place along the tendril: 0 in the middle, 1 at the tip

        def grow(px, py, heading, length, curl, wide, q0, q1, phase=0.0):
            steps = math.ceil(length * 2.5)
            for k in range(steps):
                q = k / steps
                a = heading + curl * math.sin((q * 1.15 + phase) * math.tau) + (1 - reach) * curl * q * 4
                px += math.cos(a) * length / steps
                py += math.sin(a) * length / steps
                hit = np.hypot(x + 0.5 - px, y + 0.5 - py) < wide * (1 - q) + 0.72
                far[hit] = np.minimum(far[hit], q0 + (q1 - q0) * q)
                yield q, px, py, a

        core = c.ellipse_mask(16, 16, 4.6, 4.2)
        for angle, length, curl, wide, place, turn in TENDRILS:
            shoot = None
            for q, px, py, a in grow(16, 16, math.radians(angle + twist), length * reach, curl, wide, 0, 1):
                if shoot is None and q >= place:
                    shoot = px, py, a + turn * 1.1
            for _ in grow(*shoot, length * reach * 0.36, curl * 0.3, 0.5, place, 1):
                pass
        far[core] = 0
        body = (far < 9) & (x > 0) & (y > 0) & (x < SIZE - 1) & (y < SIZE - 1)
        lit = body & ~shift(body, 1, 1)
        c.paint(body, 'sculk1').paint(body & (far > 0.3), '#11616a').paint(lit, 'sculk2').paint(lit & (far > 0.4), 'sculk3')
        r = Random(9)
        for _ in range(60):  # the glowing specks sculk is known for
            sx, sy, wink = r.whole(2, 29), r.whole(2, 29), r()
            if body[sy, sx]:
                c.px(sx, sy, 'sculk4' if wave(i / len(acts), 1, wink) > 0.3 else 'sculk3')
        if pulse:
            near = np.abs(far - pulse)
            c.paint(body & (near < 0.22), 'sculk3').paint(body & (near < 0.1), 'sculk4')
        frames.append(inked(c))
    return frames, ms


# --------------------------------------------------------------------------------------------------- chiseled soulshale
SOUL = ('0d2730', '174a50', '27695f', '3f8c7b', '74bda4')  # soulshale is a duller green than sculk
NOTE = sprite('''
..bb..
..aab.
..a.ab
..a..a
baa...
aaa...
.a....
''', {'a': 'gold3', 'b': 'gold4'})
HEART = sprite('''
.a.b.
wabbb
bbbbb
.bbb.
..b..
''', {'a': 'velvet5', 'b': 'velvet4', 'w': 'cream3'})


def singer(w, h, mouth, brow=0):
    """The carved face, w by h pixels in front plus the top and the right side. mouth: 0 shut to 4 wide open."""
    ink, dark, mid, light, bright = SOUL
    c = Canvas(w + 3, h + 3)
    c.poly([(3, 0), (w + 3, 0), (w, 3), (0, 3)], light).rect(3, 0, w, 1, bright)
    for k in range(3):  # the right side, in the shade
        c.rect(w + k, 3 - k, 1, h, dark)
    c.rect(0, 3, w, h, mid).rect(0, 3, w, 1, light).rect(0, 3, 1, h, light).rect(w - 1, 4, 1, h - 1, dark)
    c.rect(1, h + 2, w - 1, 1, dark)
    m = w // 2  # the face is symmetrical around the seam between m - 1 and m
    top = 5 + brow

    def both(x, y, wide, tall, tone):
        c.rect(m + x, y, wide, tall, tone).rect(m - x - wide, y, wide, tall, tone)

    both(0, top, 7, 2, ink)  # the heavy brow
    both(0, top - 1, 7, 1, bright)
    both(6, top + 2, 1, 5, ink)  # the edge of the mask
    both(0, top + 2, 6, 5, light)
    both(2, top + 4, 3, 1, ink)  # eyes, shut in concentration
    if mouth:
        both(4, top + 3, 1, 1, ink)
    both(0, top + 2, 1, 4, bright)  # nose
    both(0, top + 6, 1, 1, dark)
    both(5, top + 7, 1, 2, ink)
    both(0, top + 7, 5, h - top - 5, light)
    y = top + 8
    if mouth == 0:
        both(0, y + 1, 3, 1, ink)
    else:
        wide, tall = ((2, 2), (3, 3), (3, 4), (4, 5))[mouth - 1]
        tall = min(tall, h + 2 - y)
        both(0, y, wide, tall, ink)
        if tall > 2:
            both(0, y + tall - 1, wide - 1, 1, 'velvet3')
            both(wide - 1, y, 1, 1, light)
            both(wide - 1, y + tall - 1, 1, 1, light)
    return c


def chiseled_soulshale():
    """Hymn: the singer takes a breath and sings, and the song heals."""
    #        width, height, mouth, brow, lift, lean
    acts = [(18, 18, 0, 0, 0, 0), (18, 18, 0, 0, 0, 0), (19, 17, 0, 0, 0, 0), (20, 16, 1, 0, 0, 0),
            (20, 16, 1, 0, 0, 0), (17, 20, 4, 0, 1, -1), (17, 20, 4, 0, 0, -2), (18, 19, 3, 0, 0, -1),
            (18, 18, 2, 0, 0, 0), (17, 20, 4, 0, 1, 1), (17, 20, 4, 0, 0, 2), (18, 19, 3, 0, 0, 1),
            (18, 18, 2, 0, 0, 0), (19, 17, 0, 0, 0, 0), (18, 18, 0, 0, 0, 0), (18, 18, 0, 0, 0, 0)]
    ms = [150, 80, 80, 80, 120, 60, 90, 80, 80, 60, 90, 80, 80, 80, 90, 90]
    flying = [(5, NOTE, (8, 12), (4, 4)), (7, HEART, (16, 9), (15, 3)), (9, NOTE, (24, 12), (27, 4))]
    frames = []
    for i, (w, h, mouth, brow, lift, lean) in enumerate(acts):
        c = stand(scene(), singer(w, h, mouth, brow), 16, 0, 0, lift, lean)
        for born, what, (x0, y0), (x1, y1) in flying:
            k = (i - born) / 6
            if 0 <= k < 1:
                x, y = x0 + (x1 - x0) * k + wave(k, 1) * 1.2, y0 + (y1 - y0) * ease_out(k)
                c.blit(what.outlined(), x - 3, y - 3)
        frames.append(c)
    return frames, ms


# ---------------------------------------------------------------------------------------------------------- ice crystal
# Spikes as (middle of the foot, half its width, height, how far the point hangs over), the ones at the back first.
SPIKES = [(6, 3, 14, -2), (15.5, 3, 15, 2), (10.5, 4, 21, 0), (3, 2.6, 8, -2), (18, 2.6, 9, 2), (7.5, 2.6, 8, -1),
          (13.5, 2.6, 7, 1)]


def _crystal(shine=None):
    c = Canvas(22, 22)
    x, y, _ = c.grid()
    for foot, half, tall, over in SPIKES:
        shape = [(foot - half, 22), (foot - half + over * 0.35, 22 - tall * 0.45), (foot + over + 0.5, 22 - tall),
                 (foot + half + over * 0.35, 22 - tall * 0.5), (foot + half, 22)]
        m = c.poly_mask(shape)
        ridge = foot + over * (22 - y) / tall + 0.3
        c.paint(m, 'ice1').paint(m & (x + 0.5 > ridge + half * 0.15), 'ice0')
        c.paint(m & (x + 0.5 < ridge - half * 0.35), 'ice2')
        c.paint(m & ~shift(m, -1, 0) & (y > 22 - tall + 3), 'sea2')
        tip = m & (y < 22 - tall + max(2, tall * 0.2))
        c.paint(tip, 'white').paint(tip & ~shift(m, -1, 0) & shift(m, 1, 0), 'ice1')
        c.paint(m & ~shift(m, 1, 0) & (y > 22 - tall * 0.6), 'white')
    if shine is not None:
        along = x + y * 0.7 - shine
        c.light(1, c.solid & ((along > 0) & (along < 3) | (along > 4.5) & (along < 5.6)))
    return c


def _pool(t, ice, spikes):
    """A strip of water. ice: how many pixels it is frozen to both sides. spikes: 0..1, how far they stick out."""
    c = scene()
    x, y, _ = c.grid()
    out = np.abs(x + 0.5 - 16)
    crest = 27.5 + 0.9 * np.sin((x / 10 + t * 2) * math.tau)
    frozen = out < ice
    here = (out < 15) & (y < 31) & (out + (y - 27) * 0.5 < 16)
    water = here & ~frozen & (y + 0.5 > crest)
    c.paint(water, 'sea2').paint(water & (y - 1 + 0.5 <= crest), 'sea4').paint(water & (y >= 30), 'sea1')
    solid = here & frozen & (y >= 27)
    c.paint(solid, 'ice1').paint(solid & (y == 27), 'white').paint(solid & (y >= 30), 'ice0')
    c.paint(solid & (y > 27) & ((x + y * 2) % 9 == 0), 'ice2').paint(solid & (y > 28) & ((x - y) % 11 == 0), 'ice0')
    for px, tall in ((2, 5), (4, 3), (27, 3), (29, 6)):
        for row in range(round(tall * spikes)):
            if abs(px + 0.5 - 16) < ice:
                c.px(px, 26 - row, 'white' if row > tall * spikes - 2.5 else 'ice2')
                if row < tall * spikes - 2:
                    c.px(px + 1, 26 - row, 'ice0')
    return inked(c)


def ice_crystal():
    """Freeze: it hops, stamps on the water, and the water turns to ice from under its feet."""
    #        wide tall lift, ice, spikes, glint
    acts = [(0, 0, 0, 0, 0, None), (0, 0, 0, 0, 0, None), (1, -2, 0, 0, 0, None), (3, -4, 0, 0, 0, None),
            (-2, 2, 2, 0, 0, None), (-1, 1, 6, 0, 0, None), (0, 0, 6, 0, 0, None), (3, -4, 0, 8, 0, None),
            (1, -2, 0, 16, 0.6, None), (-1, 1, 0, 16, 1.2, None), (0, 0, 0, 16, 1, 0), (0, 0, 0, 16, 1, 8),
            (0, 0, 0, 16, 1, 16), (0, 0, 0, 14, 0.6, 24), (0, 0, 0, 11, 0, None), (0, 0, 0, 7, 0, None)]
    ms = [120, 90, 70, 130, 50, 70, 70, 80, 60, 70, 70, 70, 80, 80, 80, 80]
    frames = []
    for i, (wide, tall, lift, ice, spikes, shine) in enumerate(acts):
        c = scene()
        bob = 1 if not ice and not lift and i % 2 else 0
        stand(c, _crystal(shine), 16, wide, tall, lift - bob, floor=28)
        c.blit(_pool(i / len(acts), ice, spikes), 0, 0)
        if i in (8, 9, 10):
            star(c, 4, 14, (0.5, 1, 0.5)[i - 8], 'white', 'ice1')
            star(c, 28, 11, (1, 0.5, 0)[i - 8], 'white', 'ice1')
        frames.append(c)
    return frames, ms


# ----------------------------------------------------------------------------------------------------- furnace minecart
def _cart(fire, roll, sink=0, low=0):
    """The cart from the side with the furnace looking out of it.

    fire: 0..1, roll: turn of the wheels in eighths, sink: how far the furnace sits down, low: how far the rim does.
    """
    c = Canvas(26, 24)
    top, rim = 1 + sink, 11 + low
    # The furnace: cobbled stone with a smooth lid and an arched mouth.
    c.rect(5, top, 16, 16, 'stone2').rect(5, top, 16, 2, 'stone4').rect(5, top + 2, 16, 1, 'stone3')
    c.rect(5, top + 3, 1, 12, 'stone3').rect(20, top + 1, 1, 14, 'stone1').rect(19, top + 3, 1, 12, 'stone1')
    for x, y, w in ((6, 4, 2), (17, 3, 2), (7, 7, 1), (18, 7, 1)):
        c.rect(x, top + y, w, 1, 'stone3').rect(x, top + y + 1, w, 1, 'stone1')
    c.rect(8, top + 5, 10, 9, 'ink').rect(9, top + 4, 8, 1, 'ink').rect(9, top + 3, 8, 1, 'stone4')
    c.px(8, top + 4, 'stone4')
    mouth = Canvas(26, 24).rect(8, top + 5, 10, 9, 'ink').rect(9, top + 4, 8, 1, 'ink').solid
    glow = Canvas(26, 24)
    for n, (x, tall) in enumerate(((9, 6), (13, 9), (16, 6))):
        flame(glow, x, rim + 2, (0.3 + 0.75 * fire) * tall, roll * 0.21 + fire * 1.7 + n * 0.4)
    c.blit(glow, 0, 0, mask=mouth)
    # The tub in front of it: a rolled rim, riveted steel, narrower at the bottom.
    c.poly([(1, rim + 1), (25, rim + 1), (23, 21), (3, 21)], 'stone2')
    c.rect(0, rim, 26, 1, 'white').rect(0, rim + 1, 26, 1, 'stone4').rect(0, rim + 2, 26, 1, 'stone1')
    c.rect(2, rim + 3, 2, 18 - rim, 'stone3').rect(21, rim + 3, 3, 15 - rim, 'stone1').rect(21, 18, 2, 3, 'stone1')
    c.rect(3, 20, 20, 1, 'stone1')
    for x in (6, 12, 18):
        c.px(x, rim + 4, 'stone4').px(x + 1, rim + 4, 'stone3').px(x + 1, rim + 5, 'stone1')
    # Wheels with a spoke, so that you can see them turn.
    for x in (7, 19):
        c.disc(x, 21, 3, 'stone1').ring(x, 21, 3, 'stone3').disc(x, 21, 1, 'stone4')
        a = roll * math.pi / 4
        for r in (1.5, -1.5):
            c.px(x + math.cos(a) * r, 21 + math.sin(a) * r, 'stone4')
    return c


STEAM = ('stone3', 'cream2', 'white')


def furnace_minecart():
    """Whistle: it backs up, takes a run-up, jumps and lets off steam on both sides."""
    #        x, wide, tall, lift, lean, fire, roll, sink, low
    acts = [(0, 0, 0, 0, 0, 0.8, 0, 0, 0), (0, 0, 0, 0, 0, 0.7, 0, 1, 0), (-1, 0, 0, 0, 0, 0.8, -1, 0, 0),
            (-1, 0, 0, 0, 1, 0.7, -2, 1, 0), (-1, 2, 0, 0, 1, 0.8, -2, 3, 2), (-1, 2, 0, 0, 1, 1, -2, 3, 2),
            (1, -2, 2, 2, -1, 1.1, 0, -1, 0), (1, -1, 1, 3, -1, 1.3, 1, -1, 0), (1, 0, 0, 2, 0, 1.2, 2, 0, 0),
            (1, 1, 0, 0, 0, 1.3, 3, 2, 1), (1, 0, 0, 0, 0, 1.1, 3, 0, 0), (1, 0, 0, 0, 0, 1, 3, 1, 0),
            (0, 0, 0, 0, 0, 0.9, 2, 0, 0), (0, 0, 0, 0, 0, 0.8, 1, 1, 0), (0, 0, 0, 0, 0, 0.75, 0, 0, 0),
            (0, 0, 0, 0, 0, 0.9, 0, 0, 0)]
    ms = [100, 80, 80, 80, 80, 100, 50, 60, 60, 80, 80, 80, 80, 80, 80, 80]
    puffs = [(6, (9, 5), (3, 6), 3.6), (6, (23, 5), (29, 6), 3.6), (7, (8, 4), (5, 2), 3.2), (7, (24, 4), (27, 2), 3.2),
             (8, (11, 4), (10, 3), 2.8), (8, (21, 4), (22, 3), 2.8)]
    frames = []
    for i, (x, wide, tall, lift, lean, fire, roll, sink, low) in enumerate(acts):
        now = []
        for born, (x0, y0), (x1, y1), r in puffs:
            k = (i - born) / 6
            if 0 <= k < 1:
                go = ease_out(k)
                size = r * min(1, 0.65 + k * 3) * (1 if k < 0.35 else 1 - (k - 0.35) * 0.9)
                now.append((x0 + (x1 - x0) * go, y0 + (y1 - y0) * go, size))
        c = stand(scene(), _cart(fire, roll, sink, low), 16 + x, wide, tall, lift, lean)
        frames.append(smoke_behind(c, now, STEAM))
    return frames, ms


# ------------------------------------------------------------------------------------------------------- nautilus shell
RUST = ('7a2f28', 'a94a35', 'd3764f')


def _shell():
    """A coiled shell, built from a growing spiral. It starts in the middle, runs over the top and to the left, and
    opens at the upper right."""
    c = Canvas(25, 20)
    x, y, _ = c.grid()
    cx, cy, grow, mouth = 9.5, 8, 2.75, 0.955
    dx, dy = x + 0.5 - cx, y + 0.5 - cy
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx) / math.tau % 1  # a: 0 right, 0.25 down, 0.5 left, 0.75 up
    turn = (a - mouth) % 1  # 0 at the opening, 1 a whole round further inwards
    outer = 15.2 * grow ** -turn
    whole = r < outer
    across = np.clip((r / outer - 1 / grow) / (1 - 1 / grow), 0, 1)  # 0 at the inner seam of the coil, 1 at the edge
    c.field(0.98 - across * 0.55 - (dy + dx * 0.4) / 34, ('cream0', 'cream1', 'cream2', 'cream3'), whole, soft=0.3)
    flames = whole & (np.sin((turn * 7 - r * 0.045) * math.tau) > 0) & (turn > 0.37) & (across > 0.02)
    c.paint(flames, RUST[1]).paint(flames & (dx + dy < -9), RUST[2]).paint(flames & (dy > 1), RUST[0])
    # The inner coils: a dark spiral on a pale ground.
    hub = whole & (r < outer / grow)
    c.paint(hub, 'cream1').paint(hub & (dx + dy < 0), 'cream2')
    for k in range(60):
        q = 1 + k / 60 * 1.3
        far = 15.2 * grow ** -q
        c.px(cx + math.cos((q + mouth) * math.tau) * far, cy + math.sin((q + mouth) * math.tau) * far, 'wood2')
    c.rect(cx - 0.5, cy - 0.5, 2, 2, 'wood1')
    # The opening: a dark hollow with a bright lip.
    ax, ay = math.cos(mouth * math.tau), math.sin(mouth * math.tau)
    along, off = dx * ax + dy * ay - 10.3, -dx * ay + dy * ax
    lip = (along / 5.2) ** 2 + (off / 2.6) ** 2 < 1
    c.paint(lip, 'cream3').paint((along / 4.1) ** 2 + (off / 1.6) ** 2 < 1, 'velvet1')
    return c


SHELL = _shell()


def bubble(c, x, y, w, h):
    """A see-through bubble in a box: a blue skin, brighter where the light hits it, and a glint inside."""
    gx, gy, _ = c.grid()
    whole = c.ellipse_mask(x + w / 2, y + h / 2, w / 2, h / 2)
    inner = whole & shift(whole, 1, 0) & shift(whole, -1, 0) & shift(whole, 0, 1) & shift(whole, 0, -1)
    slope = (gx + 0.5 - x) / w + (gy + 0.5 - y) / h  # 0 at the top left, 2 at the bottom right
    c.paint(whole & ~inner, 'sea2').paint(whole & ~inner & (slope < 0.8), 'sea3')
    if w > 5:
        c.paint(inner & ~(shift(inner, 1, 0) & shift(inner, 0, 1)) & (slope < 0.75), 'sea4')
        c.paint(inner & ~shift(inner, -1, 0) & ~shift(inner, 0, -1) & (slope > 1.4), 'sea3')
    return c


def nautilus_shell():
    """Deep breath: it fills up with air, leans back and blows one big bubble, which pops."""
    #        wide tall lean, bubble: x, y, w, h
    acts = [(0, 0, 0, None), (1, 1, -1, None), (2, 2, -2, None), (3, 3, -2, None), (3, 3, -2, None),
            (-1, -2, 2, (24, 13, 3, 3)), (-1, -2, 2, (23, 11, 5, 5)), (0, -1, 1, (22, 8, 7, 7)),
            (0, -1, 1, (20, 4, 9, 10)), (0, 0, -1, (19, 2, 11, 9)), (0, 0, 0, (20, 1, 9, 10)),
            (0, 0, 0, (19, 1, 10, 9)), (0, 0, 0, (19, 1, 10, 10)), (0, 0, 1, 'pop'), (0, 0, 0, None),
            (0, 0, 0, None)]
    ms = [110, 80, 80, 80, 130, 60, 60, 70, 70, 70, 80, 80, 90, 80, 60, 90]
    frames = []
    for i, (wide, tall, lean, air) in enumerate(acts):
        c = stand(scene(), SHELL, 15.5, wide, tall, 0, lean)
        if air == 'pop':
            for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)):
                near, far = (4, 5) if dx and dy else (5, 6)
                tone = 'sea2' if dx + dy > 0 else 'sea3'
                c.line(23.5 + dx * near, 7 + dy * near, 23.5 + dx * far, 7 + dy * far, tone)
        elif air:
            bubble(c, *air)
        frames.append(c)
    return frames, ms


# ----------------------------------------------------------------------------------------------------- heart of the sea
def _orb(beat):
    """The orb with a wave curled up inside. beat 0..1 makes the light in it swell."""
    c = Canvas(20, 20)
    x, y, _ = c.grid()
    dx, dy = x + 0.5 - 10, y + 0.5 - 10
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    whole = r < 9.8
    lit = 0.55 - (dx + dy) / 26
    c.field(lit, ('sea0', 'sea1', 'sea2', 'sea3'), whole, soft=0.3)
    deep = r < 7.4
    c.field(lit * 0.8, ('night0', 'sea0', 'sea1'), deep, soft=0.3)
    arms = np.sin(a * 2 - r * (0.95 - 0.15 * beat) + 0.6)
    wide = 0.15 - 0.45 * beat
    c.paint(deep & (arms > wide), 'sea2').paint(deep & (arms > wide + 0.35), 'sea3')
    c.paint(r < 3.6 + beat, 'sea3').paint(r < 2.6 + beat, 'sea4').paint(r < 1.5 + beat, 'white')
    c.rect(5, 2, 3, 1, 'sea4').rect(3, 4, 1, 2, 'sea4').px(4, 3, 'white').px(5, 3, 'sea4').px(4, 4, 'sea4')
    c.paint(whole & ~shift(whole, -1, -1) & (dx + dy > 6), 'sea2')
    return c


CLOUD = ('stone2', 'stone3', 'stone4')


def heart_of_the_sea():
    """Call the rain: its heart beats twice, a cloud gathers above it and it rains."""
    #        wide tall, beat, size of the cloud
    acts = [(0, 0, 0, 0), (1, -1, 0.3, 0), (-1, 1, 1, 0), (1, -2, 0.4, 0), (-1, 1, 1, 0.45), (0, 0, 0.5, 0.8),
            (0, 0, 0, 1.1), (0, 0, 0, 1), (0, 0, 0, 1), (0, 0, 0, 1), (0, 0, 0.5, 1), (0, 0, 0, 1), (0, 0, 0, 1),
            (0, 0, 0, 0.85), (0, 0, 0, 0.6), (0, 0, 0, 0)]
    ms = [120, 80, 70, 80, 70, 80, 80, 70, 70, 70, 70, 70, 70, 70, 70, 80]
    # Raindrops: column and the frame in which they leave the cloud.
    drops = [(4, 6), (28, 7), (11, 7), (22, 7), (2, 8), (26, 8), (15, 8), (6, 9), (29, 9), (19, 9), (3, 10), (9, 10),
             (27, 10), (13, 11), (24, 11), (5, 11), (28, 11)]
    frames = []
    for i, (wide, tall, beat, size) in enumerate(acts):
        c = stand(scene(), _orb(beat), 16, wide, tall)
        for px, born in drops:
            across = px - 15.5
            land = 30 if abs(across) > 10 else 21 - math.sqrt(110 - across ** 2)
            y = 9 + (i - born) * 6
            if i < born:
                continue
            if y + 2 < land:
                c.rect(px, y, 1, 2, 'sea3').px(px, y + 2, 'sea2')
            elif y - 4 < land:
                c.px(px - 1, land - 1, 'sea3').px(px + 1, land - 1, 'sea3').px(px, land, 'sea4')
        balls = [(13, 4, 3.9), (19, 5, 3), (8, 5, 3), (23, 5, 3), (16, 5, 3), (4, 6, 2.1), (27, 6, 2.1)]
        clouds(c, [(16 + (x - 16) * min(1, size + 0.15), y, r * size) for x, y, r in balls], CLOUD)
        frames.append(c)
    return frames, ms


# --------------------------------------------------------------------------------------------------------------- render
ITEMS = [poisonous_potato, fletching_table, dragon_egg, dead_bush, sculk_vein, chiseled_soulshale, ice_crystal,
         furnace_minecart, nautilus_shell, heart_of_the_sea]


def render(out):
    for item in ITEMS:
        frames, ms = item()
        save_gif(out / 'items' / f'{item.__name__}.gif', frames, SCALE, paced(item.__name__, frames, ms))
