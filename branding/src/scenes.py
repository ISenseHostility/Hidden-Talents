"""Talents at work: the three-panel strip that explains the mod, and five short scenes from the world outside.

The cast is built from a small puppet rig. A body is a head and a torso drawn as sprites, with arms and legs that swing
by an angle, so one drawing walks, crouches, falls and cowers. The scenery is drawn once per picture and copied for
every frame.
"""
import functools
import math

import numpy as np

from kit import (Canvas, Random, burst, ease_back, ease_in, ease_in_out, ease_out, loop, rgb, save_gif, shift, span,
                 sparkle, sprite, text, text_size, wave, wordmark)
from items_c import bloom
from kit import _grow as grow
from stage import Stage, shadow

W, H = 240, 100  # the size of a scene in art pixels
SCALE = 4


# ------------------------------------------------------------------------------------------------------------ the cast
# Everybody faces right. A puppet is a canvas of BOX x BOX with the feet on FEET.
BOX, FEET = 64, (30, 54)

SKINS = {
    # q light, s middle, t dark: skin. h hair, i its shine, j its shadow.
    'player': {'q': 'wood5', 's': 'wood4', 't': 'wood3', 'h': 'wood1', 'i': 'wood2', 'j': 'wood0', 'n': 'cream2'},
    'zombie': {'q': 'leaf3', 's': 'leaf2', 't': 'leaf1', 'h': 'leaf0', 'i': 'leaf1', 'j': 'ink', 'n': 'leaf4'},
    'raider': {'q': 'stone4', 's': 'stone3', 't': 'stone2', 'h': 'stone0', 'i': 'stone1', 'j': 'ink', 'n': 'stone4'},
}

HEADS = {
    'player': '''
..hhhhhhhh..
.hihhhhhhhh.
hihhhhhhhhhh
hihhhhjnqqqs
hhhhhjnqqqqs
hhhjsqqqqqqs
hhjtsqqqqqqs
hhjssqqqqqqs
.hjssqqqqqss
..tsssssssst
...ttsssstt.
''',
    'zombie': '''
..hhh.hhhhh.
.hihhhhhhhhh
hihhhhhhnnqq
hhhhhtsnqqqs
hhhtsqqqqqqs
htssqqqqqqqs
httsqqqqqqqs
.ttsqqqqqqss
.tssqqqqqqst
..tssssssstt
...tttstttt.
''',
    'skeleton': '''
..aaaaaaaa..
.aaaaaaaabb.
aaabbbbbbbbb
aabbbbbbbbbb
abbb###bb##b
abbb###bb##b
bbbb###bb##b
cbbbbbbb#bbb
.ccbbbbbbbc.
..ccb#b#b#c.
...cbbbbbb..
''',
    'raider': '''
..uuuuuuuu..
.uUuuuuuuuu.
uUuuuuuuuuuv
uvvvvvvvvvvv
hhtnqqqqqqqs
httsqqqqqqqs
httsqqqqqqqs
.ttsqqqqqqss
.tssqqqqqqst
..tssssssstt
...tttstttt.
''',
}
TORSOS = {
    'player': '''
GgrRrrvg
grrrGrvo
Rrrrrrrv
RrrrGrvv
Rrrrrrrv
RrrrGrvv
lllGgllL
Rrrrrrvv
RrrvVrvv
''',
    'zombie': '''
.aaccaab
aaabccab
aaabcaab
aabbcabb
aaabccbb
aabccabb
abbbcbab
bddddddb
.a.bb.b.
''',
    'skeleton': '''
.bbbbbb.
aabbbbbc
#b##b##.
abbbbbbc
#b##b##.
.abbbbc.
.#.b#...
..abbc..
.abbbbc.
''',
    'raider': '''
.abGGba.
aabbGbbc
abbbGbbc
abbbGbbc
abbbGbbc
lllGgllL
abbbGbbc
abbbGbcc
abbb#bcc
''',
}
CLOTH = {
    'player': {'r': 'velvet3', 'R': 'velvet4', 'v': 'velvet2', 'V': 'velvet1', 'g': 'gold3', 'G': 'gold4', 'o': 'gold2',
               'l': 'wood1', 'L': 'wood0'},
    'zombie': {'a': 'gold1', 'b': 'gold0', 'c': 'cream0', 'd': 'wood0'},
    'skeleton': {'a': 'cream3', 'b': 'cream2', 'c': 'cream1'},
    'raider': {'a': 'sea2', 'b': 'sea1', 'c': 'sea0', 'G': 'gold3', 'g': 'gold2', 'l': 'wood1', 'L': 'wood0',
               'u': 'sea1', 'U': 'sea2', 'v': 'sea0'},
}
# Sleeve and hand, trouser and boot: each a light, a middle and a dark tone.
LIMBS = {
    'player': (('velvet4', 'velvet3', 'velvet2'), ('cream2', 'wood5', 'wood4'),
               ('night4', 'night3', 'night2'), ('wood2', 'wood1', 'wood0')),
    'zombie': (('gold1', 'gold0', 'wood1'), ('leaf3', 'leaf2', 'leaf1'),
               ('stone2', 'stone1', 'stone0'), ('leaf2', 'leaf1', 'leaf0')),
    'skeleton': (('cream3', 'cream2', 'cream1'), ('cream3', 'cream2', 'cream1'),
                 ('cream3', 'cream2', 'cream1'), ('cream3', 'cream2', 'cream1')),
    'raider': (('sea2', 'sea1', 'sea0'), ('stone4', 'stone3', 'stone2'),
               ('wood3', 'wood2', 'wood1'), ('stone1', 'stone0', 'ink')),
}
CAP = sprite('''
..RRrrrr..
.RRrrrrrv.
.Rrrrrrvv.
.GGGgggoo.
''', {'R': 'velvet4', 'r': 'velvet3', 'v': 'velvet2', 'G': 'gold4', 'g': 'gold3', 'o': 'gold2'})


def face(who, look='calm'):
    """A head with an expression: calm, shut, wide, sick, brave, sniff, shout."""
    legend = {**SKINS.get(who, {}), **CLOTH[who]}
    c = Canvas(18, 16).blit(sprite(HEADS[who], legend), 2, 2)
    dark = 'ink'

    def eye(x, y, kind, right=False):
        if kind == 'tight':
            c.px(x + 1 if right else x - 1, y - 1, dark).px(x, y, dark).px(x + 1 if right else x - 1, y + 1, dark)
        elif kind == 'wide':
            c.rect(x - 1, y - 1, 3, 3, 'white').px(x, y, dark)
        elif kind == 'dizzy':
            c.rect(x - 1, y - 1, 3, 3, 'white').px(x + 1 if right else x - 1, y + 1 if right else y - 1, dark)
        else:
            c.rect(x, y, 1, 2, dark)

    if who == 'player':
        if look == 'shut':
            c.rect(7, 8, 2, 1, dark).rect(11, 8, 2, 1, dark)
        else:
            kind = {'sniff': 'tight', 'wide': 'wide', 'shout': 'wide'}.get(look, 'dot')
            eye(8, 7, kind)
            eye(12, 7, kind, True)
        if look in ('wide', 'shout'):
            c.rect(9, 11, 3, 2 if look == 'wide' else 1, 'velvet1')
        elif look == 'sniff':
            c.px(9, 11, 'wood2').px(10, 10, 'wood2').px(11, 11, 'wood2')
        else:
            c.px(8, 10, 'velvet5').px(9, 11, 'wood2').px(10, 11, 'wood2').px(11, 10, 'wood2')
    elif who == 'zombie':
        if look == 'wide':
            eye(7, 7, 'wide')
            eye(11, 7, 'wide')
            c.rect(7, 10, 5, 2, 'ink').px(8, 10, 'cream2').px(10, 11, 'cream2')
        else:
            c.rect(6, 6, 3, 3, 'leaf0').rect(11, 6, 2, 3, 'leaf0').px(7, 7, 'gold4').px(11, 7, 'velvet4')
            c.rect(7, 10, 5, 2, 'ink').px(8, 10, 'cream2').px(11, 11, 'cream2')
    elif who == 'skeleton':
        if look == 'wide':
            c.px(7, 7, 'cream3').px(12, 7, 'cream3').rect(7, 11, 4, 1, 'ink')
        else:
            c.px(8, 7, 'velvet4').px(13, 7, 'velvet4')
    elif who == 'raider':
        if look in ('sick', 'wide'):
            kind = 'wide' if look == 'wide' else 'dizzy'
            eye(6, 8, kind)
            eye(10, 8, kind, True)
            if look == 'wide':
                c.rect(6, 11, 3, 2, 'stone0')
            else:
                c.px(5, 12, 'stone0').px(6, 11, 'stone0').px(7, 12, 'stone0').px(8, 11, 'stone0')
        else:
            c.rect(5, 7, 8, 1, 'stone0').px(4, 6, 'stone0').px(13, 6, 'stone0').rect(6, 8, 1, 2, dark)
            c.rect(10, 8, 1, 2, dark).rect(5, 12, 4, 1, 'stone1').px(4, 11, 'stone1')
        c.rect(12, 8, 2, 1, 'cream1').rect(12, 9, 3, 3, 'cream1').rect(13, 10, 2, 2, 'cream0')  # quite a nose
        c.rect(11, 9, 1, 3, 'stone2').rect(12, 12, 3, 1, 'haze1').px(14, 11, 'haze1')
    return c


def limb(c, x, y, length, angle, tones, w=4, end=None, end_len=2):
    """A straight arm or leg from x, y. angle: 0 hangs down, 90 points forward, -90 back, 180 up. Returns its end.

    It is slanted row by row (or column by column) instead of turned, which keeps the pixels blocky.
    """
    a = math.radians(angle)
    dx, dy = math.sin(a), math.cos(a)
    steep = abs(dy) >= abs(dx)
    n = max(1, round(length * max(abs(dx), abs(dy))))
    for i in range(n):
        k = i / max(abs(dx), abs(dy))
        px, py = x + dx * k, y + dy * k
        light, mid, dark = end if end and i >= n - end_len else tones
        for j in range(w):
            tone = light if j == 0 else dark if j == w - 1 else mid
            if steep:
                c.px(math.floor(px - w / 2 + 0.5) + j, y + i * (1 if dy > 0 else -1), tone)
            else:
                c.px(x + i * (1 if dx > 0 else -1), math.floor(py - w / 2 + 0.5) + j, tone)
    k = (n - 1) / max(abs(dx), abs(dy))
    return x + dx * k, y + dy * k


def layer(c, part, edge=None):
    """Lays a part over a puppet. edge: color of the thin dark line it leaves on whatever is behind it."""
    if edge:
        c.paint(grow(part.solid) & ~part.solid & c.solid, edge)
    return c.blit(part, 0, 0)


def lean(src, amount):
    """Slants a sprite: the top row moves by amount pixels, the bottom row stays."""
    out = Canvas(src.w + 12, src.h)
    for y in range(src.h):
        out.blit(src.crop(0, y, src.w, 1), 6 + round(amount * (1 - y / max(src.h - 1, 1))), y)
    return out


def puppet(who, arms=(0, 0), legs=(0, 0), look='calm', squat=0, tilt=0, nod=(0, 0), hold=None, cap=(0, 0), tall=9,
           outline='ink', rise=0, front_hold=False, back=None):
    """Builds one figure. Angles in degrees; the first of each pair is the near limb.

    squat: pixels the hips go down. tilt: pixels the shoulders lean forward. nod: moves the head. hold: (canvas, dx, dy)
    puts something in the near hand, back something behind the shoulder. cap: moves the player's cap, None takes it off. rise: feet off the ground.
    """
    sleeve, hand, trouser, boot = LIMBS[who]
    bone = who == 'skeleton'
    leg_w, arm_w = (2, 2) if bone else (4, 3)
    fx, fy = FEET
    fy -= rise
    reach = max(math.cos(math.radians(a)) for a in legs)
    tall = tall - squat
    hip = fy - max(1, round(tall * max(reach, 0.3)))
    c = Canvas(BOX, BOX)

    body = lean(sprite(TORSOS[who], CLOTH[who]), tilt)
    top = hip - body.h + 1
    sx, sy = fx + tilt, top + 2

    def draw_limb(x, y, length, angle, tones, w, end, end_len):
        p = Canvas(BOX, BOX)
        tip = limb(p, x, y, length, angle, tones, w, end, end_len)
        return p, tip

    def dim(tones):
        return tuple(tuple(Canvas(1, 1, t).light(-1).a[0, 0, :3].tolist()) for t in tones)

    if back:
        c.blit(back[0], sx + back[1], sy + back[2])
    far, _ = draw_limb(sx + 2, sy, 9, arms[1], dim(sleeve), arm_w, dim(hand), 5 if who == 'zombie' else 2)
    c.blit(far, 0, 0)
    far, _ = draw_limb(fx + 2, hip, tall, legs[1], dim(trouser), leg_w, dim(boot), 2)
    c.blit(far, 0, 0)
    near, _ = draw_limb(fx - 1, hip, tall, legs[0], trouser, leg_w, boot, 2)
    layer(c, near, dim(dim(trouser))[2])
    c.blit(body, fx - 4 - 6, top)
    head = face(who, look)
    p = Canvas(BOX, BOX).blit(head, fx - 8 + tilt + nod[0], top - 13 + nod[1])
    if who == 'player' and cap is not None:
        p.blit(CAP, fx - 6 + tilt + nod[0] + cap[0], top - 14 + nod[1] + cap[1])
    layer(c, p, dim(dim(sleeve))[2] if not bone else 'cream0')
    near, tip = draw_limb(sx - 2, sy, 9, arms[0], sleeve, arm_w, hand, 5 if who == 'zombie' else 2)
    if hold and not front_hold:
        c.blit(hold[0], tip[0] + hold[1], tip[1] + hold[2])
    layer(c, near, dim(dim(sleeve))[2] if not bone else 'cream0')
    if hold and front_hold:
        c.blit(hold[0], tip[0] + hold[1], tip[1] + hold[2])
    return framed(c, outline) if outline else c


def framed(c, color='ink'):
    """An outline that stays on the same canvas."""
    return c.paint(grow(c.solid) & ~c.solid, color)


def put(c, figure, x, y, flip=False, **how):
    """Stands a puppet with its feet on x, y."""
    fx = BOX - 1 - FEET[0] if flip else FEET[0]
    return c.blit(figure, round(x) - fx, round(y) - FEET[1], flip=flip, **how)


STRIDE = 23.0  # pixels a figure walks in one full cycle of two steps


def stride(x, swing=34, pace=STRIDE):
    """Leg angles for a figure that has walked x pixels: tied to the distance, so feet never slide."""
    a = swing * math.sin(2 * math.pi * x / pace)
    return a, -a


def walker(who, x, swing=34, arms=None, pace=STRIDE, **how):
    """A puppet in mid-walk after x pixels."""
    legs = stride(x, swing, pace)
    if arms is None:
        arms = (legs[1] * 0.8, legs[0] * 0.8)
    return puppet(who, arms=arms, legs=legs, **how)


# --------------------------------------------------------------------------------------------------------- the scenery
def noise(w, h, seed, cell=2):
    """Blocky noise from 0 to 1 in squares of cell pixels."""
    r = Random(seed)
    small = np.array([[r() for _ in range(w // cell + 1)] for _ in range(h // cell + 1)])
    return np.repeat(np.repeat(small, cell, 0), cell, 1)[:h, :w]


def ground(c, y, grass=('leaf0', 'leaf1', 'leaf2', 'leaf3'), soil=('wood0', 'wood1', 'wood2'), seed=1, tufts=14, turf=4):
    """Turf with a ragged lower edge on speckled soil. y is the row that feet stand on."""
    gx, gy, dither = c.grid()
    n = noise(c.w, c.h, seed)
    deep = np.clip((gy - y) / max(c.h - y, 1), 0, 1)
    c.field(np.clip(0.95 - deep * 0.75 + (n - 0.5) * 0.55, 0, 1), soil, gy >= y, soft=0.15)
    r = Random(seed + 1)
    drop = np.repeat([r.whole(0, 3) for _ in range(c.w // 2 + 1)], 2)[:c.w]
    sod = (gy >= y) & (gy < y + turf + drop[None, :])
    c.field(np.clip(0.8 - (gy - y) / (turf + 3) * 0.75 + (n - 0.5) * 0.35, 0, 1), grass, sod, soft=0.2)
    c.paint(shift(sod, 0, 1) & ~sod & (gy > y), soil[0])
    c.rect(0, y, c.w, 1, grass[-1])
    c.paint((gy == y) & (n < 0.3), grass[-2])
    for _ in range(tufts):
        x, tall = r.whole(0, c.w), r.whole(1, 3)
        c.rect(x, y - tall, 1, tall, grass[-2]).px(x, y - tall, grass[-1])
        c.rect(x + 2, y - max(1, tall - 1), 1, tall, grass[-2])
        c.px(x + 1, y - 1, grass[-3])
    return c


def ridge(c, base, height, tone, seed, step=4, rim=None, lumps=3):
    """A stepped silhouette of hills. rim: color of the light on its top edge."""
    r = Random(seed)
    waves = [(r(0.5, 2.5) * (i + 1), r(), 1 / (i + 1)) for i in range(lumps)]
    gx, gy, _ = c.grid()
    x = np.arange(c.w) // step * step / c.w
    up = sum(a * np.sin(2 * np.pi * (x * f + p)) for f, p, a in waves) / sum(a for _, _, a in waves)
    top = np.floor((base - height * (0.5 + 0.5 * up)) / 2) * 2
    here = gy >= top[None, :]
    c.paint(here, tone)
    if rim:
        c.paint(here & ~shift(here, 0, 1), rim)
    return c


def crown(blobs, tones, seed=1, holes=0.0):
    """Clumpy foliage: every (x, y, r) is a lit ball of leaves, drawn from back to front."""
    size_x = math.ceil(max(x + r for x, y, r in blobs)) + 2
    size_y = math.ceil(max(y + r for x, y, r in blobs)) + 2
    c = Canvas(size_x, size_y)
    n = noise(size_x, size_y, seed, 2)
    gx, gy, dither = c.grid()
    for x, y, r in blobs:
        rough = r + (n - 0.5) * 2.4
        d = np.hypot(gx + 0.5 - x, gy + 0.5 - y)
        ball = d < rough
        lit = 0.62 - ((gx + 0.5 - x) * 0.45 + (gy + 0.5 - y) * 0.9) / r * 0.42 + (n - 0.5) * 0.3
        c.paint(grow(ball) & ~ball & c.solid, tones[0])
        c.field(np.clip(lit, 0, 1), tones, ball, soft=0.25)
    if holes:
        c.paint(noise(size_x, size_y, seed + 9, 2) < holes, None)
    return c


def trunk(c, x, y, tall, w=6, tones=('wood0', 'wood1', 'wood2', 'wood3'), seed=1, roots=True):
    """A tree trunk standing on y."""
    p = Canvas(c.w, c.h)
    r = Random(seed)
    for j in range(w):
        p.rect(x - w // 2 + j, y - tall, 1, tall, tones[max(0, 3 - j * 4 // w)])
    for _ in range(tall // 3):
        yy, j = y - r.whole(1, tall), r.whole(1, w - 2)
        p.rect(x - w // 2 + j, yy, 1, r.whole(2, 4), tones[max(0, 2 - j * 4 // w)])
    if roots:
        p.rect(x - w // 2 - 1, y - 2, 1, 2, tones[2]).rect(x - w // 2 - 2, y - 1, 1, 1, tones[2])
        p.rect(x + w - w // 2, y - 2, 1, 2, tones[0]).rect(x + w - w // 2 + 1, y - 1, 1, 1, tones[0])
    c.paint(grow(p.solid) & ~p.solid, 'ink')
    return c.blit(p, 0, 0)


def cloud(w, h, tones, seed=1):
    """A flat-bottomed heap of round puffs with lit tops. tones: shade, middle, light."""
    r = Random(seed)
    c = Canvas(w, h)
    gx, gy, _ = c.grid()
    heap = []
    for row, share in ((0, 1.0), (1, 0.55)):
        count = max(2, round(w * share / (h * 0.62)))
        for i in range(count):
            k = (i + 0.5) / count
            size = h * (0.24 + 0.24 * math.sin(math.pi * k)) * r(0.85, 1.2) * (1.1 if row else 1)
            y = max(size, h - 1 - size * (1.25 if row else 0.45))
            heap.append((w / 2 + (k - 0.5) * w * share * 0.86, y, size))
    for x, y, size in sorted(heap, key=lambda puff_: puff_[1]):
        d = np.hypot(gx + 0.5 - x, gy + 0.5 - y)
        c.paint((d < size) & (d >= size - 1) & c.solid & (gx < x), tones[1])
        c.paint(d < size, tones[1])
        c.paint((np.hypot(gx + 0.5 - x + size * 0.22, gy + 0.5 - y + size * 0.3) < size * 0.8) & (d < size), tones[2])
    c.paint(gy >= h - 1, None)
    low = c.solid & (gy >= h - 1 - max(2, h // 5))
    return c.paint(low, tones[0]).paint(low & (gy == h - 1 - max(2, h // 5)) & (gx % 2 == 0), tones[1])


def gray_of(c, tones=('ink', 'stone0', 'stone1', 'stone2', 'stone3', 'stone4'), mask=None, gain=1.0):
    """Takes the color out of a picture, or a part of it, by brightness."""
    luma = (c.a[..., :3] * (0.3, 0.59, 0.11)).sum(-1) / 255 * gain
    levels = np.array([sum(v * k for v, k in zip(rgb(t), (0.3, 0.59, 0.11))) / 255 for t in tones])
    step = np.abs(luma[..., None] - levels).argmin(-1)
    here = c.solid if mask is None else c.solid & mask
    for i, tone in enumerate(tones):
        c.paint(here & (step == i), tone)
    return c


# ---------------------------------------------------------------------------------------------------- things to hold
METAL = {'a': 'gold4', 'b': 'gold3', 'c': 'gold2', 'd': 'gold1', 'e': 'gold0'}
CLOCK = sprite('''
..aaabb..
.abbbbbc.
abSSSSSbc
abSsYssbc
bbyyrrybc
bbNNrNNcd
bcNnnnNcd
.ccccccd.
..cccdd..
''', {**METAL, 'S': 'sea3', 's': 'sea3', 'Y': 'cream3', 'y': 'gold4', 'r': 'velvet4', 'N': 'night2', 'n': 'night4'}, 'ink')
BOW = sprite('''
abb..
..cb.
..l.b
..l.c
..l.c
..l.c
..l.c
..l.c
..l.b
..cb.
bbc..
''', {'a': 'wood4', 'b': 'wood3', 'c': 'wood2', 'l': 'cream1'}, 'ink')
POTATO = sprite('''
.....aabb.
...aabbbbc
..abbgbbbc
.abbgkgbcc
abbbbgbbcl
abbbbbbccl
abgbbbccl.
.bbbccll..
''', {'a': 'cream2', 'b': 'wood5', 'c': 'wood4', 'g': 'leaf3', 'k': 'leaf1', 'l': 'leaf2'}, 'ink')
AXE = sprite('''
..aab.h.
.aabbbh.
aaabbbhd
aabbbbhd
.abbbbh.
..bb.bh.
......h.
......h.
......w.
......h.
......h.
......w.
......h.
......h.
''', {'a': 'stone4', 'b': 'stone3', 'h': 'wood3', 'w': 'wood4', 'd': 'stone2'}, 'ink')
NOTE = sprite('''
..aa.
..a.a
..a..
aaa..
aa...
''', {'a': 'gold4'}, 'ink')


# ---------------------------------------------------------------------------------------------------------- stop time
@functools.lru_cache(maxsize=None)
def dusk():
    """A meadow at sunset, with the sun going down on the right."""
    c = Canvas(W, H)
    c.gradient(0, -4, 0, 74, ('night1', 'night2', 'velvet1', 'velvet2', 'velvet3', 'velvet4', 'velvet5', 'gold4'))
    c.radial(196, 66, 40, ('gold4', 'velvet5', None), soft=1)
    c.disc(196, 62, 13, 'gold4').disc(196, 62, 11, 'cream3')
    r = Random(8)
    for _ in range(16):
        c.px(r() * W, r() ** 1.6 * 30, r.pick(('night5', 'cream2', 'velvet4')))
    for x, y, w in ((14, 22, 46), (120, 15, 62), (196, 30, 40), (62, 38, 36)):  # streaks of cloud, lit from below
        c.rect(x + 4, y, w - 12, 1, 'velvet3').rect(x, y + 1, w, 1, 'velvet4').rect(x + 7, y + 2, w - 18, 1, 'velvet5')
    ridge(c, 72, 22, 'velvet1', 5, rim='velvet3')
    ridge(c, 80, 17, 'velvet0', 11, rim='velvet2')
    for x, tall in ((222, 22), (232, 30), (150, 15), (158, 20), (165, 13), (6, 19), (30, 24), (38, 15)):  # firs
        for i in range(tall):
            half = (i % 7 + i * 0.32) * 0.62 + 0.6
            c.rect(x - half, 80 - tall + i, 2 * half + 1, 1, 'night0')
    ground(c, 82, seed=4, tufts=26)
    return c


@functools.lru_cache(maxsize=None)
def dusk_gray():
    return gray_of(dusk().copy(), ('ink', 'stone0', 'stone1', 'stone2', 'stone3'), gain=0.86)


def stop_time():
    """The clock: a zombie and a skeleton freeze in mid-step while the player strolls past them."""
    n, long = 84, 5.04
    gx, gy, dither = Canvas(W, H).grid()
    cx, cy, full = 78, 58, 73
    angle = (np.arctan2(gx + 0.5 - cx, -(gy + 0.5 - cy)) / (2 * np.pi)) % 1  # 0 at twelve o'clock, clockwise
    away = np.hypot(gx + 0.5 - cx, gy + 0.5 - cy)
    frames = []

    def mob_x(sec, stop):
        """Comes in from the right, stands still, then hurries on to make up for the lost time."""
        if sec > 4:
            return stop + 65 * (1.4 + long - sec)
        if sec < 1.4:
            return stop + 65 * (1.4 - sec)
        return stop - 12 * span(sec, 3.0, 3.25, ease_in) - 100 * max(0, sec - 3.25)

    for t in loop(n):
        sec = t * long
        size = full * span(sec, 1.3, 1.62, ease_back) * (1 - span(sec, 2.86, 3.06, ease_in))
        inside = away < size
        c = dusk().copy()
        c.blit(dusk_gray(), 0, 0, mask=inside)

        cast, cold = Canvas(W, H), Canvas(W, H)
        for who, stop in (('skeleton', 137), ('zombie', 108)):
            for x in (mob_x(sec, stop), mob_x(sec, stop) if sec <= 4 else stop - 12 - 100 * (sec - 3.25)):
                if not -20 < x < W + 24:
                    continue
                still = 1.4 <= sec < 3.0
                fast = 3.0 <= sec
                pace = 30 if fast and x < stop else STRIDE
                step = x - stop + 5
                arms = (92, 80) if who == 'zombie' else (84, 48)
                if not still:
                    arms = (arms[0] + 6 * math.sin(x / 4), arms[1] - 6 * math.sin(x / 4))
                spr = walker(who, step, 38, arms=arms, pace=pace, nod=(1 if fast and x < stop else 0, 0),
                             hold=(BOW, -2, -6) if who == 'skeleton' else None, front_hold=False)
                shadow(c, x, 83, 8)
                put(cast, spr, x, 82, flip=True)
                if size > 2:
                    one = put(Canvas(W, H), spr, x, 82, flip=True)
                    halo = grow(one.solid) & ~one.solid
                    gray_of(one, ('ink', 'stone1', 'stone2', 'stone3', 'stone4'), gain=1.75 if who == 'zombie' else 0.92)
                    cold.blit(one.paint(halo, 'stone4'), 0, 0)
        hour = np.abs((angle * 12 + 0.5) % 1 - 0.5) * 2 * np.pi * size / 12
        c.paint(inside & (away < size - 4) & (away >= size - 10) & (hour < 1.1), 'stone4')
        c.blit(cast, 0, 0)
        c.blit(cold, 0, 0, mask=inside & cold.solid)

        if size > 2:  # the rim is a dial: twelve marks, and a bead that runs out of time
            rim = inside & (away >= size - 2)
            done = span(sec, 1.62, 2.86)
            c.paint(rim, 'stone4').paint(rim & (angle >= done), 'gold4')
            c.paint((away >= size) & (away < size + 1), 'ink').paint(inside & (away >= size - 3) & ~rim, 'stone1')
            bx, by = cx + (size - 1) * math.sin(done * 2 * math.pi), cy - (size - 1) * math.cos(done * 2 * math.pi)
            if by < 100 and 0 < done < 1:
                c.disc(bx, by, 3.4, 'ink').disc(bx, by, 2.4, 'cream3')

        # The player
        if sec < 1.1:
            x = -16 + 94 * span(sec, 0, 1.1)
            a, b = stride(x, 44, 30)
            p = walker('player', x, 44, pace=30, tilt=1, look='wide' if sec > 0.75 else 'brave',
                       arms=(36 + b * 0.4, a * 0.8), hold=(CLOCK, -3, -7), front_hold=True)
        elif sec < 1.62:
            x = 78
            up = span(sec, 1.1, 1.3, ease_out)
            p = puppet('player', arms=(36 + 106 * up, -35 * up), legs=(-16, 14), look='brave',
                       hold=(CLOCK, -3 + 1 * up, -7 - 2 * up), front_hold=True)
        else:
            x = 78 + 72 * (sec - 1.62)
            down = span(sec, 1.62, 1.85)
            a, b = stride(x - 78, 34, 26)
            p = walker('player', x - 78, 34, pace=26, look='shut', arms=(142 + (36 + b * 0.4 - 142) * down, a * 0.8),
                       hold=(CLOCK, -2 - down, -9 + 2 * down), front_hold=True)
        if -20 < x < W + 20:
            shadow(c, x, 86, 9)
            put(c, p, x, 85)
        if 1.95 < sec < 3.6:
            for i, start in enumerate((1.95, 2.35, 2.75)):
                k = (sec - start) / 0.75
                if 0 <= k < 1:
                    c.blit(NOTE, 78 + 72 * (start - 1.62) + 10 + 9 * k, 46 - 13 * k + 2 * math.sin(k * 7))
        if 1.2 < sec < 1.75:  # a flash off the clock
            k = (sec - 1.2) / 0.55
            for a in range(8):
                w = a * math.pi / 4 + 0.2
                r0, r1 = 8 + 8 * k, 8 + 14 * k + 3 * (1 - k)
                c.line(89 + math.cos(w) * r0, 50 + math.sin(w) * r0, 89 + math.cos(w) * r1, 50 + math.sin(w) * r1, 'cream3')
        frames.append(c)
    return begin(frames, 28), 60


# -------------------------------------------------------------------------------------------------------- dragon roar
@functools.lru_cache(maxsize=None)
def egg_shape():
    """The egg without its outline, 20 x 22: a pointed top, scales in rows, light from the top left."""
    c = Canvas(20, 22)
    x, y, _ = c.grid()
    m = (c.ellipse_mask(10, 13.5, 10, 13.5) & (y < 14)) | (c.ellipse_mask(10, 13.5, 10, 8.5) & (y >= 13))
    lx, ly = (x + 0.5 - 10) / 10, (y + 0.5 - 12) / 11
    lit = 1 - np.hypot(lx + 0.42, ly + 0.42) / 1.6
    c.field(lit * 1.12, ('night0', 'chorus0', 'chorus1', 'chorus2'), m, soft=0)
    dark, fleck = np.zeros_like(m), np.zeros_like(m)
    for row in range(8):
        for k in range(-1, 5):
            sx, sy = k * 5 + (row % 2) * 2 - (row % 2 == 0), row * 3
            for part, spots in ((dark, ((0, 1), (1, 2), (2, 3), (3, 2), (4, 1))), (fleck, ((2, 1), (1, 1)))):
                for px, py in spots:
                    if 0 <= sx + px < 20 and 0 <= sy + py < 22:
                        part[sy + py, sx + px] = True
    c.light(-1, m & dark & (lit > 0.12)).light(1, m & fleck & ~dark & (lit > 0.38))
    c.rect(5, 6, 2, 3, 'chorus4').px(7, 6, 'chorus4').px(4, 8, 'chorus3').px(5, 9, 'chorus3').px(7, 5, 'chorus3')
    c.px(8, 5, 'chorus3')
    rim = m & ~shift(m, -1, -1)
    return c.paint(rim & (lx + ly > 0.4), 'chorus1').paint(rim & (lx + ly > 0.95), 'chorus2')


def egg(jaw=0, eyes=0, squash=0):
    """The dragon egg on a 32 x 40 canvas, standing on its bottom edge. jaw: pixels that it opens its mouth, on a jagged
    crack. eyes: 0 none, 1 narrow, 2 open. squash: pixels it is pressed down."""
    src = egg_shape()
    if squash:
        rows = [min(21, int((i + 0.5) * 22 / (22 - squash))) for i in range(22 - squash)]
        src = Canvas.of(src.a[rows])
    c = Canvas(32, 40)
    x, y, _ = src.grid()
    bite = np.array([0, 1, 2, 3, 2, 1])[(np.arange(20) + 1) % 6][None, :]
    upper = y < 12 + bite - squash
    low = c.h - 1 - src.h
    if jaw:
        c.blit(src, 6, low, mask=~upper)
        throat = Canvas(c.w, c.h).rect(8, low + 11 - jaw, 16, jaw + 5, 'white').solid
        c.paint(throat, 'velvet1')
        c.radial(16, low + 13 - jaw / 2, 9, ('cream3', 'chorus4', 'chorus3', 'velvet2'), 0.7, throat, soft=0.6)
        c.blit(src, 6, low, mask=~upper)
        c.blit(src, 6, low - jaw, mask=upper)
        for i in range(20):  # the edges of the shell are teeth
            b = 12 + int(bite[0, i]) - squash
            if src.solid[min(b, src.h - 1), i]:
                c.px(6 + i, low + b, 'cream2')
                c.px(6 + i, low - jaw + b - 1, 'cream3')
    else:
        c.blit(src, 6, low)
    if eyes:
        top = low - jaw + 5 - squash // 2
        if eyes == 1:
            c.rect(14, top + 2, 4, 1, 'gold4').rect(21, top + 2, 3, 1, 'gold4')
        else:
            for rows, ex in ((('a....', 'baa..', 'bcaa.', '.bba.'), 13), (('...a', '.aab', 'aacb', '.bb.'), 20)):
                glare = sprite(rows, {'a': 'cream3', 'b': 'gold4', 'c': 'velvet3'})
                c.paint(grow(Canvas(c.w, c.h).blit(glare, ex, top).solid) & c.solid, 'night0').blit(glare, ex, top)
    return framed(c)


def spider(x=0.0, cower=0.0):
    """A cave spider the size of a pony. x: pixels it has walked. cower: 0 to 1, flat on the floor, eyes covered."""
    c = Canvas(BOX, BOX)
    fx, fy = FEET
    y = fy - 9 + round(4 * cower)

    def leg(at, reach, high, phase, tones, w=2):
        step = math.sin(2 * math.pi * (x / 16 + phase)) * (1 - cower)
        lift = max(0.0, math.cos(2 * math.pi * (x / 16 + phase))) * 2 * (1 - cower)
        knee = (fx + at + reach * 0.55 + step, y - high)
        foot = (fx + at + reach + 3 * step, fy - 1 - lift)
        p = Canvas(BOX, BOX).line(fx + at, y, *knee, tones[0], w).line(*knee, *foot, tones[1], w)
        return p.px(foot[0], foot[1], tones[1]).rect(knee[0], knee[1], 2, 1, tones[2])

    for at, reach, high, phase in ((2, -15, 9, 0.5), (4, -4, 11, 0.0), (6, 9, 11, 0.6), (7, 14, 8, 0.2)):
        layer(c, framed(leg(at, reach, high, phase, ('stone0', 'stone0', 'stone1'), 1)))
    gx, gy, _ = c.grid()

    def ball(cx, cy, rx, ry):
        shape = c.ellipse_mask(cx, cy, rx, ry)
        lit = 0.62 - (gx - cx) / rx * 0.2 - (gy - cy) / ry * 0.45
        c.paint(grow(shape) & ~shape, 'ink')
        c.field(np.clip(lit, 0, 1), ('stone0', 'stone1', 'stone2', 'stone3'), shape, soft=0.2)

    ball(fx - 8, y - 2, 10.5, 7.5)
    c.rect(fx - 12, y - 6, 5, 1, 'velvet4').rect(fx - 11, y - 5, 3, 1, 'velvet3').rect(fx - 10, y - 4, 1, 1, 'velvet3')
    c.rect(fx - 11, y - 3, 3, 1, 'velvet3').rect(fx - 12, y - 2, 5, 1, 'velvet3')
    for at, reach, high, phase in ((-2, -13, 7, 0.0), (0, -5, 9, 0.5), (2, 5, 10, 0.1), (4, 14, 8, 0.7)):
        if not (cower and reach > 0):
            layer(c, leg(at, reach, high, phase, ('stone2', 'stone1', 'stone3')), 'ink')
    ball(fx + 7, y + 1, 7, 6)
    if cower > 0.5:
        for ex in (fx + 5, fx + 10):
            c.rect(ex, y - 2, 3, 3, 'white').rect(ex + 1, y - 1, 1, 1, 'ink')
        for ex in (fx + 1, fx + 13):  # the front legs go over the head
            p = Canvas(BOX, BOX).line(ex, y + 3, ex, y - 6, 'stone2', 2).line(ex, y - 6, fx + 8, y - 4, 'stone1', 2)
            layer(c, p, 'ink')
    else:
        c.rect(fx + 6, y - 1, 2, 2, 'velvet4').rect(fx + 11, y - 1, 2, 2, 'velvet4').px(fx + 6, y - 1, 'gold4')
        c.px(fx + 11, y - 1, 'gold4').px(fx + 9, y - 3, 'velvet4').px(fx + 5, y - 3, 'velvet4')
    c.rect(fx + 9, y + 5, 1, 2, 'cream2').rect(fx + 12, y + 5, 1, 2, 'cream2')
    return framed(c)


def puff(c, x, y, r, tones=('stone2', 'stone3', 'stone4')):
    """One round puff of smoke."""
    if r < 0.8:
        return c
    c.disc(x, y, r + 1, 'ink').disc(x, y, r, tones[0]).disc(x - r * 0.15, y - r * 0.2, r * 0.8, tones[1])
    return c.disc(x - r * 0.3, y - r * 0.35, r * 0.42, tones[2])


DRAGON = [  # the shadow that a small egg can throw: neck, crest, horn, snout, teeth, jaw, throat
    (86, 70), (68, 60), (57, 47), (55, 36), (48, 33), (57, 29), (52, 22), (63, 22), (61, 13), (72, 17),
    (76, 13), (66, 9), (54, 9), (68, 3), (84, 4), (96, 9), (103, 8), (112, 10), (119, 15), (134, 17), (145, 15),
    (153, 18), (157, 24), (154, 27), (150, 26), (148, 33), (143, 26), (138, 26), (135, 32), (131, 26), (126, 26),
    (123, 31), (119, 26), (108, 28), (106, 32), (113, 38), (118, 39), (120, 34), (124, 41), (129, 42), (132, 37),
    (135, 44), (143, 46), (145, 51), (139, 55), (124, 53), (109, 48), (98, 43), (90, 45), (89, 52), (96, 62),
    (101, 70)]


@functools.lru_cache(maxsize=None)
def rocks(w, h, count, seed):
    """A wall of rough boulders: for every pixel which boulder it is, how near its edge, and which way that faces."""
    r = Random(seed)
    spots = np.array([(r() * w, r() * h) for _ in range(count)])
    gx, gy = np.mgrid[0:h, 0:w][::-1]
    d = np.stack([np.hypot((gx - x), (gy - y) * 1.35) for x, y in spots])
    order = np.argsort(d, 0)[:2]
    near = np.take_along_axis(d, order, 0)
    return order[0], near[1] - near[0], spots


TORCHES = ((54, 40), (178, 40))


def torch(c, x, y, t, blow=0.0):
    """A torch on the wall, its flame at x, y. t: seconds. blow: how far the flame leans to the right."""
    c.rect(x - 2, y + 2, 5, 11, 'ink').rect(x - 1, y + 3, 3, 9, 'wood3').rect(x - 1, y + 3, 1, 9, 'wood4')
    p = Canvas(24, 20)
    for row in range(11):
        k = row / 10
        wide = 3.3 * math.sin(math.pi * min(1, 0.22 + k * 0.78)) ** 0.8
        mid = 9 + blow * k * k + 1.1 * k * math.sin(t * 2 * math.pi / 0.56 + k * 3)
        for tone, part in (('velvet4', 1.0), ('gold2', 0.82), ('gold4', 0.5)):
            if k < 0.35 + part * 0.65:
                p.rect(mid - wide * part, 15 - row, max(1, round(2 * wide * part)), 1, tone)
    return c.blit(framed(p), x - 9, y - 12)


@functools.lru_cache(maxsize=None)
def cave(lit=False):
    """A cave with teal crystals. lit: in the purple light of the egg, with the shadow of a dragon."""
    c = Canvas(W, H)
    gx, gy, dither = c.grid()
    which, edge, spots = rocks(W, H, 85, 21)
    mid = spots[which]
    r = Random(3)
    own = np.array([r() for _ in range(len(spots))])[which]
    slope = np.clip(((mid[..., 0] - gx) * 0.5 + (mid[..., 1] - gy)) / 13, -1, 1)  # lit from above
    far = np.hypot((mid[..., 0] - 112) / 165, (mid[..., 1] - 62) / 74)
    level = 1.0 - far * 0.85 + (own - 0.5) * 0.3 + slope * 0.16
    c.field(np.clip(level + 0.08, 0, 1), ('ink', 'night0', 'stone0', 'stone1'), soft=0.35)
    if not lit:  # two torches keep it warm, until the egg takes over
        far = np.min([np.hypot(mid[..., 0] - x, (mid[..., 1] - y) * 1.1) for x, y in TORCHES], 0) / 58
        glow = np.clip(1.12 - far + (own - 0.5) * 0.2 + slope * 0.16, 0, 1)
        c.field(glow, (None, 'wood0', 'wood1', 'haze1', 'haze2', 'haze3'), gy < 84, soft=0.3)
    if lit:
        far = np.hypot(mid[..., 0] - 90, (mid[..., 1] - 52) * 1.1) / 144
        glow = np.clip(1.12 - far + (own - 0.5) * 0.16 + slope * 0.13, 0, 1)
        c.field(glow, (None, 'chorus0', 'chorus1', 'chorus2', 'chorus3', 'chorus4'), gy < 84, soft=0.3)
    c.light(-1, edge < 1.5)
    if lit:
        shape = c.poly_mask([(x - 11, y) for x, y in DRAGON])
        c.paint(shape, 'night0').paint(shape & (edge < 1.5), 'ink')
        c.poly([(92, 14), (105, 19), (103, 23), (96, 21)], 'gold4').rect(99, 18, 2, 4, 'velvet3')
        c.rect(138, 20, 2, 1, 'chorus1')
    r = Random(12)
    for x in range(-4, W + 6, 7):  # stalactites
        long, wide = r.whole(3, 9) + (12 if x < 36 or x > 196 else 0) * (r() < 0.6), r.whole(3, 5)
        for i in range(long):
            half = wide * (1 - i / long)
            c.rect(x + 3 - half, i, 2 * half + 1, 1, 'ink')
            if half > 1 and i % 3:
                c.px(x + 4 - half, i, 'night2')
    c.rect(0, 0, W, 2, 'ink')
    ground(c, 82, ('stone0', 'stone1', 'stone1', 'stone2'), ('ink', 'stone0', 'stone0'), seed=9, tufts=0, turf=3)
    for x, k, tall in ((16, 0, 13), (24, 1, 8), (10, 2, 7), (222, 3, 15), (231, 4, 9), (214, 5, 6)):  # crystals
        shape = Canvas(W, H).poly([(x - 3, 83), (x - 3, 83 - tall * 0.65), (x, 83 - tall), (x + 3, 83 - tall * 0.6),
                                   (x + 3, 83)], 'white').solid
        c.paint(grow(shape) & ~shape, 'ink').paint(shape, 'sculk3').paint(shape & (gx < x), 'sculk4')
        c.paint(shape & (gx > x + 1), 'sculk2').paint(shape & (gy > 80), 'sculk1')
    c.glow(17, 76, 26, 1.3, mask=gx < 60).glow(222, 74, 26, 1.3, mask=gx > 180)
    if lit:
        c.light(np.clip(1.4 - np.abs(gx - 82) / 60, 0, 1.2) * (gy >= 82), soft=0.6)
    return c


def dragon_roar():
    """The dragon egg: one careful touch, one roar, and the monsters glow, cower and run."""
    n, long = 72, 5.04
    gx, gy, dither = Canvas(W, H).grid()
    ex, ey = 82, 83
    away = np.hypot(gx + 0.5 - ex - 4, (gy + 0.5 - ey + 12))
    frames = []
    for i, t in enumerate(loop(n)):
        sec = t * long
        roar = 1.5 <= sec < 2.95
        c = cave(roar).copy()
        for tx, ty in TORCHES:
            torch(c, tx, ty, sec, (6 if tx > ex else -6) * roar)

        # Sound you can see: rings that run over the wall
        if roar:
            for k in range(4):
                q = (sec - 1.55 - k * 0.3) / 0.95
                if 0 < q < 1:
                    r = 18 + 175 * q
                    band = (away < r) & (away >= r - 3.2 + 2 * q) & (gy < 82)
                    c.paint(band, 'cream3' if q < 0.25 else 'chorus4' if q < 0.7 else 'chorus3')

        # The monsters
        for who, stop in (('spider', 200), ('skeleton', 163), ('zombie', 134)):
            if sec > 4.1:
                x = stop + 56 * (1.6 + long - sec)
            elif sec < 1.6:
                x = stop + 56 * (1.6 - sec)
            else:
                x = stop + 6 * span(sec, 1.6, 1.8, ease_out) + 135 * max(0, sec - 3.05)
            if x > W + 26:
                continue
            fear = 1.6 <= sec <= 4.1
            run = sec > 3.05 and fear
            shake = (1 if i % 2 else 0) if fear and not run else 0
            if who == 'spider':
                spr = spider(-x, span(sec, 1.6, 1.8) if fear and not run else 0)
            elif fear and not run:
                bob = (0, -2 * (i % 2)) if who == 'skeleton' and roar else (1, 1)
                spr = puppet(who, arms=(192, 150), legs=(18, -14), squat=4, tilt=1, look='wide', nod=bob)
            elif run:
                spr = walker(who, x, 44, arms=(186 + 6 * (i % 2), 150), pace=30, look='wide', tilt=2)
            else:
                spr = walker(who, -x, 32, arms=(94, 82) if who == 'zombie' else (84, 50),
                             hold=(BOW, -2, -6) if who == 'skeleton' else None)
            shadow(c, x, 83, 9 if who != 'spider' else 14)
            if fear:
                halo = framed(spr.copy(), 'cream3')
                put(c, framed(halo, 'chorus3') if i % 2 and not run else halo, x + shake, 82, flip=not run)
            else:
                put(c, spr, x, 82, flip=True)

        # The egg
        shadow(c, ex, 84, 13)
        jaw = round(9 * span(sec, 1.5, 1.64, ease_back) * (1 - span(sec, 2.86, 3.0)))
        if roar and jaw > 6:
            jaw += (0, 1, 0, -1)[i % 4]
        squash = round(5 * math.sin(math.pi * span(sec, 1.26, 1.52)) + 3 * math.sin(math.pi * span(sec, 2.95, 3.2)))
        squash += (1 if 3.5 < sec < 4.3 and math.sin((sec - 3.5) * 4 * math.pi / 0.8) > 0.4 else 0)
        eyes = 0 if sec < 1.36 or sec > 3.35 else 2 if roar else 1
        c.center(egg(jaw, eyes, squash), ex + (i % 2 if roar else 0), ey + 2)
        if 2.95 < sec < 4.2:  # a satisfied puff of smoke
            smoke = Canvas(W, H)
            for start, size in ((2.95, 4.2), (3.15, 3.4), (3.4, 2.6)):
                k = (sec - start) / 0.8
                if 0 < k < 1:
                    puff(smoke, ex + 9 + 5 * k + 2 * math.sin(k * 6), ey - 18 - 20 * k, size * math.sin(math.pi * k ** 0.6))
            c.blit(smoke, 0, 0)

        # The player
        if sec < 1.0:
            k = span(sec, 0.25, 1.0)
            p = walker('player', 11.5 * k, 20, squat=round(3 * span(sec, 0, 0.25)), tilt=2,
                       look='wide' if sec < 0.5 else 'brave', arms=(20 + 45 * k, 10))
            px = 42 + 11.5 * k
        elif sec < 1.5:
            p = puppet('player', arms=(86, 20), legs=(-10, 12), squat=3, tilt=3, nod=(1, 0))
            px = 53.5
        elif sec < 3.1:
            p = puppet('player', arms=(188, 165), legs=(24, -24), squat=2, tilt=-2, look='shut' if i % 4 else 'wide',
                       cap=(-1, -2 - i % 2))
            px = 50 - i % 2
        else:
            pat = 78 + 16 * math.sin(max(0, sec - 3.5) * 4 * math.pi / 0.8) * (3.5 < sec < 4.3)
            back = span(sec, 4.45, 5.04, ease_in_out)
            p = walker('player', 67.5 - 11.5 * back, 24 * (back > 0) * (back < 1), look='calm' if sec > 4.4 else 'shut',
                       arms=(pat + (20 - pat) * back, 10), squat=0, tilt=round(2 * (1 - back)))
            px = 53.5 - 11.5 * back
        shadow(c, px, 84, 9)
        put(c, p, px, 83)
        if 1.55 < sec < 1.7 and i % 2:  # the first blast shakes the picture
            c = Canvas(W, H, 'ink').blit(c, 0, 1)
        frames.append(c)
    return begin(frames, 26), 70


# --------------------------------------------------------------------------------------------------------- stink trap
@functools.lru_cache(maxsize=None)
def autumn():
    """A clearing in an autumn wood on a bright afternoon."""
    c = Canvas(W, H)
    gx, gy, dither = c.grid()
    c.gradient(0, 0, 0, 74, ('sea2', 'sea3', 'sea4', 'cream2'))
    c.blit(cloud(58, 15, ('sea4', 'cream3', 'white'), 3), 60, 6).blit(cloud(40, 11, ('sea4', 'cream3', 'white'), 5), 150, 16)
    r = Random(4)
    woods = (('haze3', 'cream1', 'haze2', 56, 8), ('gold2', 'gold3', 'haze1', 66, 7))
    for tone, light, dark, base, size in woods:  # two rows of trees in the haze, their trunks in the shade below
        c.rect(0, base, W, 30, dark)
        for x in range(2, W, 7):
            c.rect(x + r.whole(-2, 2), base, 2, 30, 'haze0' if dark == 'haze1' else 'haze1')
        for x in range(-3, W + 8, 8):
            rad, y = size * r(0.7, 1.15), base - r(0, 5)
            c.disc(x, y, rad + 1, dark).disc(x, y, rad, tone).disc(x - 1.5, y - 2, rad * 0.55, light)
    c.gradient(0, 66, 0, 82, (None, 'haze0'), soft=1)
    gold, red = ('gold0', 'gold1', 'gold2', 'gold3', 'gold4'), ('velvet1', 'velvet2', 'velvet3', 'velvet4', 'velvet5')
    for x, tall, tones, seed in ((46, 33, gold, 5), (186, 36, red, 7), (152, 25, gold, 9), (74, 23, red, 12)):
        trunk(c, x, 83, tall, 5 if tall > 30 else 4, ('stone1', 'stone3', 'cream2', 'cream3'), seed, False)
        for _ in range(tall // 5):  # birches
            c.rect(x - 2 + r.whole(0, 2), 83 - r.whole(3, tall), r.whole(1, 2), 1, 'stone0')
        k = tall / 33
        leaves = crown([(8 * k, 21 * k, 8 * k), (28 * k, 21 * k, 8 * k), (18 * k, 25 * k, 8.5 * k), (11 * k, 12 * k, 8 * k),
                        (24 * k, 11 * k, 8.5 * k), (17 * k, 7 * k, 7 * k)], tones, seed).outlined()
        c.blit(leaves, x - 19 * k, 83 - tall - 26 * k)
    ground(c, 82, ('gold0', 'gold1', 'gold2', 'gold3'), ('wood0', 'wood1', 'wood2'), seed=14, tufts=22)
    for _ in range(26):
        c.rect(r() * W, 81 + r() * 4, 2, 1, r.pick(('velvet3', 'velvet4', 'gold4', 'velvet2')))
    for x, flip in ((4, 1), (237, -1)):  # two big trunks frame the picture
        trunk(c, x, 88, 90, 13, seed=6 + x)
        big = crown([(10, 8, 13), (27, 4, 11), (18, 15, 10), (40, 2, 8)], ('velvet1', 'velvet2', 'velvet3', 'velvet4', 'velvet5'), 3 + x)
        big = big.outlined()
        c.blit(big, 0 if flip > 0 else W - big.w, -6, flip=flip < 0)
    return c


def swap(c, table):
    """Replaces palette colors by other ones."""
    was = c.a.copy()
    for a, b in table.items():
        c.paint((was[..., :3] == rgb(a)).all(-1) & c.solid, b)
    return c


SICKLY = {'stone4': 'leaf3', 'stone3': 'leaf2', 'stone2': 'leaf1', 'stone1': 'leaf1', 'stone0': 'leaf0',
          'cream1': 'leaf4', 'cream0': 'leaf3', 'haze1': 'leaf2'}


SKULL = sprite('''
.aaaaa.
aaaaaaa
a##a##a
a##a##a
aaa#aaa
.aaaaa.
.a#a#a.
''', {'a': 'leaf4'}, 'leaf0')


def fumes(c, blobs, curls=()):
    """A bank of lime-green gas made of (x, y, radius) puffs, each lit from the top left, with ragged edges that let the
    wood behind it through. The puffs whose numbers are in curls carry a curl, the way a comic draws a bad smell."""
    gx, gy, dither = c.grid()
    depth, lit = np.full((H, W), -1.0), np.zeros((H, W))
    for x, y, r in blobs:
        if r > 1.5:
            dx, dy = gx + 0.5 - x, gy + 0.5 - y
            deep = r - np.hypot(dx, dy)
            lit = np.where(deep > depth, 0.5 - (0.42 * dx + 0.66 * dy) / r * 0.62, lit)
            depth = np.maximum(depth, deep)
    c.field(np.clip(lit, 0, 1), ('leaf2', 'leaf3', 'leaf4', 'leaf4', 'cream3'), depth / 3 + 0.1 > dither, soft=0.35)
    for k in curls:
        x, y, r = blobs[k]
        side = -1 if k % 2 else 1
        if r > 4:
            for step in range(64):
                a = math.radians(215 - 6.5 * step)
                far = r * (0.8 - 0.6 * step / 63)
                c.rect(x + side * far * math.cos(a), y - far * 0.85 * math.sin(a), 1, 1, 'leaf2')
    return c


def stink_trap():
    """The poisonous potato: mashed into the ground, it leaves a cloud, and a proud raider marches into it."""
    n, long = 72, 5.04
    trap = 116
    frames = []
    r = Random(31)
    back = [(dx + r(-2, 2), up + r(-2, 2), rad * r(0.85, 1.15), r(), r.whole(2, 3)) for dx, up, rad in (
        (-6, 38, 8), (-18, 34, 8), (9, 36, 9), (-28, 25, 9), (-11, 27, 11), (7, 26, 11), (25, 27, 9), (-37, 12, 9),
        (-22, 13, 11), (-5, 13, 12), (13, 13, 12), (29, 13, 10), (40, 9, 8))]
    front = [(-40 + 9 * k + r(-2, 2), r(0, 3), r(5.5, 7.5), r(), r.whole(2, 3)) for k in range(10)]
    falling = [(r() * W, r(), r.whole(1, 2), r.pick(('velvet4', 'gold3', 'velvet3', 'gold4'))) for _ in range(9)]
    for i, t in enumerate(loop(n)):
        sec = t * long
        c = autumn().copy()
        size = span(sec, 0.38, 1.1, ease_back) * (1 - span(sec, 3.75, 4.5, ease_in))

        def puffs(group):
            out = []
            for dx, up, rad, phase, beats in group:
                sway, swell = wave(t, beats, phase), 1 + 0.1 * wave(t, beats, phase + 0.3)
                spread = 0.35 + 0.65 * size
                out.append((trap + dx * spread + 1.5 * sway, 84 - up * size * (1 - abs(dx) / 80), rad * size * swell))
            return out

        # What is left of the potato
        if 0.35 <= sec < 4.3:
            c.rect(trap - 7, 82, 14, 2, 'wood4').rect(trap - 5, 81, 9, 1, 'wood5').rect(trap - 3, 82, 3, 1, 'cream2')
            c.px(trap + 3, 82, 'leaf3').px(trap - 6, 83, 'leaf2').rect(trap - 6, 84, 12, 1, 'wood1')
        if size > 0.05:
            fumes(c, puffs(back), (2, 4, 6, 8, 11))
            for k, dx in enumerate((-20, 4, 24)):  # a warning for those who can read it
                q = (t * 3 + k / 3) % 1
                if size > 0.9 and q < 0.8:
                    c.blit(SKULL, trap + dx + 3 * math.sin(q * 7 + k) - 4, 42 - 28 * q - (10 if k == 1 else 0))

        # The raider
        enter = sec - long if sec > 4.5 else sec
        green = span(sec, 2.35, 2.9)
        if sec > 4.5 or sec < 2.05:
            x = trap + 2 + 61 * (2.05 - enter)
            spr = walker('raider', -x, 38, back=(AXE, -13, -17), arms=(48, 40 * math.sin(x / 4)))
        elif sec < 2.95:
            x = trap + 2
            wob = round(math.sin(sec * 22)) if sec > 2.4 else 0
            spr = puppet('raider', arms=(62 - 40 * green, 0), legs=(-8, 8), look='wide' if sec < 2.6 else 'sick',
                         back=(AXE, -13, -17), nod=(wob, -1 if sec < 2.35 else 0),
                         squat=round(2 * green))
        else:
            x = trap + 2 + 98 * (sec - 2.95)
            spr = walker('raider', x, 42, back=(AXE, -13, -17), arms=(128, 60 * math.sin(x / 5)), pace=30, look='sick', tilt=2,
                         nod=(0, round(math.sin(x / 5))))
        if sec > 4.5 or sec < 2.95:
            flip = True
        else:
            flip = False
        if green and sec <= 4.5:
            sick = swap(spr.copy(), SICKLY)
            line = FEET[1] - round(36 * green)
            spr.blit(sick, 0, 0, mask=np.arange(BOX)[:, None] * np.ones(BOX) >= line)
        shadow(c, x, 83, 9)
        put(c, spr, x, 82, flip=flip)
        if 2.4 < sec < 4.4:  # bubbles over his head
            for k in range(4):
                q = (sec * 1.6 + k / 4) % 1
                bx, by = x + (-9, 6, -2, 11)[k] + 2 * math.sin(q * 6 + k), 46 - 15 * q
                c.disc(bx, by, 2.6 - 1.2 * q, 'leaf0').disc(bx, by, 1.8 - 1.0 * q, 'leaf4')
        if size > 0.05:
            fumes(c, puffs(front), (2, 7))

        # The player
        if sec < 0.55:
            k = span(sec, 0, 0.32, ease_in)
            p = puppet('player', arms=(100 - 62 * k, -20), legs=(-14, 16), squat=1 + round(3 * k), tilt=1 + round(4 * k),
                       nod=(1, round(k)), look='brave', hold=(POTATO, -4, -3) if sec < 0.35 else None, front_hold=True)
            px = 98
        elif sec < 1.25:
            px = 98 - 52 * span(sec, 0.55, 1.25)
            p = walker('player', px, 38, arms=(136, 30), look='sniff', tilt=-1)
        elif sec < 3.85:
            laugh = 2.6 < sec < 3.75
            fan = 70 + 34 * math.sin(sec * 14)
            p = puppet('player', arms=(136, 60 if laugh else fan), legs=(8, -6), look='sniff', tilt=-1,
                       nod=(0, -(i // 2 % 2) if laugh else 0))
            px = 46
        else:
            px = 46 + 52 * span(sec, 3.85, 4.9)
            p = walker('player', px, 34, look='calm', arms=(66, -20 * math.sin(px / 4)), hold=(POTATO, -4, -3),
                       front_hold=True)
            if sec >= 4.9:
                p = puppet('player', arms=(90, -20), legs=(-14, 16), squat=1, tilt=1, look='brave', hold=(POTATO, -4, -3),
                           front_hold=True)
        shadow(c, px, 86, 9)
        put(c, p, px, 85)
        burst(c, sec, trap, 82, ('wood3', 'wood4', 'wood5', 'cream3', 'leaf3'), 18, 22, 0.35, 0.85, 10, 4, (15, 165), 2)
        for x0, phase, beats, tone in falling:
            q = (t * beats + phase) % 1
            x, y = x0 + 9 * math.sin(q * 9 + phase * 6) - 14 * q, -4 + 88 * q
            c.rect(x, y, 2, 1, tone).px(x + (0 if math.sin(q * 25) > 0 else 1), y + 1, tone)
        frames.append(c)
    return begin(frames, 20), 70


# -------------------------------------------------------------------------------------------------- phantom parachute
MEMBRANE = sprite('''
..aa...
.abba..
abbcba.
.bcbbba
.abbcbb
..bbbb.
...cc..
''', {'a': 'cream3', 'b': 'cream2', 'c': 'cream0'}, 'ink')


def canopy(open_, tilt=0.0):
    """A phantom membrane as a parachute, 64 x 40, its cords meeting at the middle of the lower edge: skin between
    crooked ribs, with a ragged hem."""
    c = Canvas(64, 40)
    gx, gy, dither = c.grid()
    half, high = 3 + 23 * open_, 6 + 14 * open_
    cx, base = 32 + tilt * 5, 27 - 3 * open_
    slope = (gx + 0.5 - cx) / half * tilt * 4  # the whole sail leans
    v = np.clip((base + slope - gy - 0.5) / high, -1, 0.999)
    wide = np.where(v > 0, np.sqrt(np.clip(1 - v * v, 0, 1)), 1 + v * 0.35)
    m = (gx + 0.5 - cx) / np.maximum(half * wide, 0.5)  # -1 to 1 from one side to the other, following the ribs
    spot = (m + 1) * 2.5
    along = spot % 1
    hem = 4.5 * open_ * np.abs(2 * along - 1) ** 1.6
    skin = (np.abs(m) < 1) & (gy + 0.5 > base + slope - high) & (gy <= base + slope + hem - 1)
    for side in (-0.98, -0.6, -0.2, 0.2, 0.6, 0.98):  # cords
        c.line(cx + side * half * 0.97, base + side * tilt * 4 + 3 * open_, 32 + side * 2, 39, 'cream0')
    lit = 0.62 + 0.42 * v - 0.2 * m - 0.3 * (along - 0.4)
    c.field(np.clip(lit, 0, 1), ('stone2', 'cream0', 'cream1', 'cream2', 'cream3'), skin, soft=0.35)
    if open_ > 0.5:
        rib = skin & (np.floor(spot) != np.floor(shift(np.pad(spot, 0), 1, 0))) & (spot > 1) & (np.abs(m) < 0.9)
        c.paint(shift(rib, -1, 0) & skin, 'cream3').paint(rib, 'stone2')
        for x, y in ((-15, 5), (-14, 6), (-14, 7), (3, 9), (4, 10), (15, 6), (16, 5), (-4, 4), (-3, 3)):  # old scars
            if skin[int(base - y), int(cx + x)]:
                c.px(cx + x, base - y, 'cream0')
    return framed(c)


@functools.lru_cache(maxsize=None)
def moonlight():
    """The night sky: a big moon and stars, which stay where they are however far you fall."""
    c = Canvas(W, H)
    c.gradient(0, 0, 0, H, ('night0', 'night1', 'sea0', 'sea0', 'sea1'), soft=0.55)
    c.radial(62, 34, 40, ('sea2', 'sea1', None), soft=0.8)
    c.disc(62, 34, 18, 'cream2').disc(60, 32, 15, 'cream3')
    for x, y, r in ((55, 28, 3), (68, 38, 4), (57, 42, 2.2), (69, 25, 2), (49, 36, 1.6)):
        c.disc(x, y, r, 'cream1' if r > 2.5 else 'cream2').disc(x + 0.6, y + 0.6, r - 1, 'cream2')
    r = Random(77)
    for _ in range(46):
        x, y, k = r() * W, r() * 86, r()
        if math.hypot(x - 62, y - 34) > 24:
            c.px(x, y, 'cream3' if k > 0.8 else 'night5' if k > 0.4 else 'sea2')
            if k > 0.95:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c.px(x + dx, y + dy, 'sea2')
    return c


@functools.lru_cache(maxsize=None)
def islet():
    """A floating island with a tree and a diving board. Its grass is at row 44."""
    c = Canvas(150, 100)
    gx, gy, dither = c.grid()
    n = noise(150, 100, 40)
    g = 44
    under = np.array([0.0] * 150)
    r = Random(8)
    for k in range(9):
        at, wide, deep = 12 + k * 14.5 + r(-3, 3), r(9, 16), (22 + 22 * math.sin(math.pi * (k + 0.5) / 9)) * r(0.7, 1.1)
        under = np.maximum(under, deep * np.clip(1 - np.abs(np.arange(150) - at) / wide, 0, 1) ** 0.7)
    under = np.floor(under / 2) * 2
    rock = (gy >= g) & (gy < g + 5 + under[None, :]) & (gx >= 4) & (gx < 134)
    level = 0.75 - (gy - g) / 46 + (n - 0.5) * 0.45 - (gx - 60) / 420
    c.field(np.clip(level, 0, 1), ('stone0', 'stone1', 'stone2'), rock, soft=0.15)
    c.field(np.clip(level, 0, 1), ('wood0', 'wood1', 'wood2'), rock & (gy < g + 12 + 4 * (n > 0.5)), soft=0.15)
    r = Random(9)
    drop = np.repeat([r.whole(0, 4) for _ in range(76)], 2)[:150]
    sod = rock & (gy < g + 4 + drop[None, :])
    c.field(np.clip(0.9 - (gy - g) / 8 + (n - 0.5) * 0.3, 0, 1), ('sculk0', 'leaf0', 'leaf1', 'leaf2'), sod, soft=0.2)
    c.paint(sod & (gy == g), 'leaf3').paint(sod & (gy == g) & (n < 0.25), 'leaf2')
    for x in range(8, 130, 5):
        tall = r.whole(1, 3)
        c.rect(x, g - tall, 1, tall, 'leaf2').px(x + 1, g - 1, 'leaf1')
    for x, long in ((30, 12), (58, 16), (88, 11), (104, 14)):  # roots
        y0 = g + 5 + under[x] - 1
        for i in range(long):
            c.px(x + math.sin(i * 0.7), y0 + i, 'wood2' if i % 3 else 'wood1')
    c.paint(grow(c.solid) & ~c.solid, 'ink')
    tree = Canvas(60, 60)
    trunk(tree, 26, 59, 28, 6, seed=3)
    leaves = crown([(9, 20, 8), (34, 20, 8), (22, 24, 9), (13, 11, 9), (31, 11, 9), (22, 7, 7)],
                   ('leaf0', 'sculk1', 'leaf1', 'leaf2', 'leaf3'), 6).outlined()
    c.blit(tree.crop(0, 31, 60, 29), -4, g - 27).blit(leaves, 0, g - 43)
    c.rect(124, g - 2, 26, 3, 'wood3').rect(124, g - 2, 26, 1, 'wood4').rect(124, g, 26, 1, 'wood2')  # the board
    c.frame(123, g - 3, 28, 5, 'ink').rect(130, g + 2, 3, 4, 'wood2')
    return c


@functools.lru_cache(maxsize=None)
def drop_path():
    """How far the player has fallen after every 10 ms, and how far it is to the next island."""
    y, v, path = 0.0, 0.0, []
    for i in range(505):
        sec = i / 100
        if sec < 1.12:
            v = 0.0
        elif sec < 2.3:
            v = -70.0 if v == 0 else min(265.0, v + 5.2)
        elif sec < 4.55:
            v = max(50.0, v - 11.0)
        else:
            v = 0.0
        y += v / 100
        path.append(y)
    return path, y


def phantom(flap):
    """A phantom far away: two crooked wings and a tail."""
    c = Canvas(34, 18)
    up = round(3 * flap)
    c.poly([(17, 8), (9, 6 - up), (2, 9 + up), (9, 10 - up // 2), (17, 11)], 'night3')
    c.poly([(17, 8), (25, 6 - up), (32, 9 + up), (25, 10 - up // 2), (17, 11)], 'night3')
    c.rect(14, 7, 7, 4, 'night4').rect(17, 11, 1, 4, 'night3')
    c.px(15, 9, 'leaf4').px(19, 9, 'leaf4')
    return framed(c, 'night0')


def phantom_parachute():
    """The phantom membrane: off the board, down through the clouds, and it opens like a parachute."""
    n, long = 72, 5.04
    path, deep = drop_path()
    r = Random(5)
    far = [(r(-20, W), r() * deep / 2, cloud(r.whole(40, 60), r.whole(12, 16), ('night1', 'night2', 'night3'), 20 + k))
           for k in range(3)]
    near = [(x, y * deep, cloud(w, h, ('sea1', 'sea2', 'ice0'), 40 + k)) for k, (x, y, w, h) in enumerate((
        (140, 0.36, 88, 26), (-26, 0.47, 84, 24), (84, 0.60, 66, 20), (196, 0.72, 74, 23), (-34, 0.80, 70, 21)))]
    streaks = [(r() * W, r() * 180, r(0.7, 1.3)) for _ in range(13)]
    frames = []
    for i, t in enumerate(loop(n)):
        sec = t * long
        y = path[min(504, int(sec * 100))]
        speed = (path[min(504, int(sec * 100) + 2)] - path[max(0, int(sec * 100) - 2)]) / 0.04
        if sec > 4.5:
            speed = 0
        feet = 82 - 20 * span(sec, 1.2, 1.7, ease_in_out) + 16 * span(sec, 2.2, 2.6, ease_in_out) \
            - 3 * math.sin(math.pi * span(sec, 2.45, 2.95)) + 4 * span(sec, 3.2, 4.4, ease_in_out)
        cam = y + 82 - feet
        c = moonlight().copy()
        c.blit(phantom(wave(t, 5)), 250 - 300 * ((t + 0.35) % 1), 20 + 5 * wave(t, 1))
        for x, at, puffs in far:
            c.blit(puffs, x, (at - cam / 2 + 30) % (deep / 2) - 30)
        for x, at, puffs in near:
            c.blit(puffs, x, (at - cam + 60) % deep - 60)
        for k in (0, 1):
            c.blit(islet(), 14, 82 - 44 + k * deep - cam)
        if speed > 110:
            for x, at, quick in streaks:
                size = speed / 265 * 16 * quick
                c.rect(x, (at - cam * 1.5 * quick) % 180 - 40, 1, size, 'ice0' if quick > 1 else 'sea2')

        # Where he is, sideways
        if sec < 1.12:
            x = 98 + 62 * span(sec, 0, 1.12)
        elif sec < 2.6:
            x = 160 + 20 * span(sec, 1.12, 1.9, ease_out)
        else:
            x = 180 - 82 * span(sec, 2.6, 4.55, ease_in_out)
        swing = math.sin((sec - 2.5) * 2 * math.pi / 1.3) * span(sec, 2.45, 2.8) * (1 - span(sec, 4.2, 4.55))
        x += 5 * swing

        if sec < 1.12:
            p = walker('player', x - 98, 36, pace=25, look='calm', hold=(MEMBRANE, -4, -1), front_hold=True)
            shadow(c, x, 83, 8)
        elif sec < 2.32:
            kick = math.sin(sec * 20)
            float_ = min(11, max(0, (sec - 1.25) * 22))
            p = puppet('player', arms=(212 + 24 * kick, 138 - 24 * kick), legs=(26 * kick, -30 * kick),
                       look='wide' if sec > 1.35 else 'shut', cap=(-1, -float_ - (i % 2) * (float_ > 5)),
                       hold=(MEMBRANE, -4, -7), front_hold=True)
        elif sec < 4.55:
            back = 11 * (1 - span(sec, 2.42, 2.62, ease_in))
            p = puppet('player', arms=(193, 164), legs=(-22 * swing + 6, -22 * swing - 8), look='wide' if sec < 2.65 else 'shut',
                       cap=(0, -back), tilt=0)
        else:
            k = span(sec, 4.55, 4.75)
            p = puppet('player', arms=(193 - 180 * k, 164 - 155 * k), legs=(-12 + 8 * k, 14 - 10 * k), look='shut',
                       squat=round(4 * math.sin(math.pi * span(sec, 4.52, 4.85))),
                       hold=(MEMBRANE, -4, -1) if k == 1 else None, front_hold=True)
            shadow(c, x, 83, 8)
        if 2.32 <= sec < 4.75:
            size = span(sec, 2.32, 2.55, ease_back) * (1 - span(sec, 4.55, 4.75))
            if size > 0.05:
                sail = canopy(size, 0.9 * swing)
                c.blit(sail, x - 31, feet - 38 - 33)
        put(c, p, x, feet)
        if 4.55 <= sec < 4.9:
            k = (sec - 4.55) / 0.35
            for side in (-1, 1):
                puff(c, x + side * (6 + 9 * k), 81 - 2 * k, 3.2 * (1 - k) + 0.6, ('stone1', 'stone2', 'stone3'))
        frames.append(c)
    return begin(frames, 48), 70


# ---------------------------------------------------------------------------------------------------------- fletching
def turned(src, angle, size=None):
    """A sprite without an outline, turned clockwise around its middle by any angle, then outlined."""
    size = size or math.ceil(math.hypot(src.w, src.h)) + 3
    c = Canvas(size, size)
    gx, gy, _ = c.grid()
    a = math.radians(angle)
    dx, dy = gx + 0.5 - size / 2, gy + 0.5 - size / 2
    x = np.floor(dx * math.cos(a) + dy * math.sin(a) + src.w / 2).astype(int)
    y = np.floor(-dx * math.sin(a) + dy * math.cos(a) + src.h / 2).astype(int)
    inside = (x >= 0) & (x < src.w) & (y >= 0) & (y < src.h)
    c.a[inside] = src.a[y[inside], x[inside]]
    return framed(c)


def middle(c, src, x, y, **how):
    """Draws a canvas with its middle at x, y."""
    return c.blit(src, round(x - src.w / 2), round(y - src.h / 2), **how)


FLINT = sprite('''
.....aa...
...aabbc..
..abbccc..
.aabccbcd.
.abbcbccd.
aabccccdd.
abccbccdd.
.bccccddd.
.cbccddd..
..ccddd...
...ddd....
''', {'a': 'stone4', 'b': 'stone2', 'c': 'stone1', 'd': 'stone0'})
STICK = sprite('''
abbbbabbbbbbabbbbbbc
bccbcccccbccccccbccd
.dddddddddddddddddd.
''', {'a': 'wood5', 'b': 'wood4', 'c': 'wood3', 'd': 'wood2'})
FEATHER = sprite('''
.....aaaaaa.........
..aaaaaaaabaaaa.....
.aabaabaabaabaaaa...
qqqqqqqqqqqqqqqaaa..
.ddcbccbccbccqqqqqqq
..ddccdccdccb.......
....dddddcc.........
''', {'a': 'white', 'b': 'stone4', 'c': 'stone4', 'd': 'stone3', 'q': 'cream1'})


def arrow(tip=0):
    """An arrow that points up. tip: 0 flint, 1 dipped in a potion."""
    head = ('chorus4', 'chorus3', 'chorus2') if tip else ('stone4', 'stone3', 'stone1')
    return sprite('''
...a...
..aab..
..abb..
.aabbc.
.abbbc.
aabbbcc
.c.s.c.
...st..
...st..
...st..
...st..
...st..
...st..
...st..
...st..
...st..
...st..
...st..
.f.st.g
ff.stgg
ffrstgg
ffrstgg
ffrstgg
ffrstgg
f..st.g
...st..
''', {'a': head[0], 'b': head[1], 'c': head[2], 's': 'wood4', 't': 'wood2', 'f': 'white', 'g': 'stone4', 'r': 'velvet3'})


def potion(full=1.0):
    """A round bottle with a cork, 13 x 18, and as much pink in it as full says."""
    c = Canvas(13, 18)
    gx, gy, _ = c.grid()
    body = c.ellipse_mask(6.5, 11.5, 6.5, 6.5)
    c.paint(body, 'ice2').paint(body & (gx + gy > 21), 'ice1').rect(4, 2, 5, 4, 'ice1').rect(8, 2, 1, 4, 'ice0')
    c.rect(3, 1, 7, 2, 'stone4').paint(c.ellipse_mask(6.5, 11.5, 5.3, 5.3), 'ice0')
    wet = c.ellipse_mask(6.5, 11.5, 5.3, 5.3) & (gy >= 17 - 11 * full)
    c.paint(wet, 'chorus3').paint(wet & (gx + gy > 21), 'chorus2').paint(wet & ~shift(wet, 0, 1), 'chorus4')
    c.rect(3, 9, 1, 4, 'white').px(4, 8, 'white')
    return c.rect(5, 0, 3, 2, 'wood3').px(5, 0, 'wood4') if full == 1 else c


FIST = sprite('''
...aaaaaaaa......
.aaabbbbbbbaaa...
aabbbbbbbbbbbbaa.
abbbbbbbbbbbbbbbc
abbbbbbbcbbbbbbbc
bbbbbbbbbccccccc.
bbbbbbdaaabaabbc.
bbbbbbdbbbbbbbbc.
bbbbbbbdddddddd..
bbbbbbdaabbaabbc.
bbbbbbdbbbbbbbbc.
bbbbbbbddddddd...
bbbbbbdaabbabbc..
cbbbbbdbbbbbbbc..
ccccccccccccc....
.ccccccccc.......
''', {'a': 'cream2', 'b': 'wood5', 'c': 'wood4', 'd': 'wood3'})


def hand(item=None, dx=0, dy=0, long=90):
    """The player's arm up close, reaching in from the left: 130 x 60, the fist around (100, 30)."""
    c = Canvas(130, 60)
    if item:
        middle(c, item, 104 + dx, 30 + dy)
    p = Canvas(130, 60)
    gx, gy, dither = p.grid()
    wide = 7.5 + 3.5 * np.clip((82 - gx) / 60, 0, 1)  # the sleeve gets wider towards the shoulder
    v = (gy + 0.5 - 30) / wide
    sleeve = (np.abs(v) < 1) & (gx < 84) & (gx >= 94 - long)
    fold = np.sin((gx + 5 * v) / 5.2 + 1.2 * np.sin(gx / 17)) * np.clip((gx - 10) / 50, 0.35, 1)
    level = 0.62 - 0.42 * v - 0.2 * (fold > 0.55) + 0.1 * (fold < -0.75)
    p.field(np.clip(level, 0, 1), ('velvet1', 'velvet2', 'velvet3', 'velvet4', 'velvet5'), sleeve, soft=0.25)
    p.rect(82, 21, 7, 18, 'gold2').rect(82, 21, 7, 13, 'gold3').rect(82, 21, 7, 4, 'gold4').rect(82, 37, 7, 2, 'gold1')
    p.rect(88, 21, 1, 18, 'gold1').rect(82, 21, 1, 18, 'gold2').rect(76, 27, 3, 3, 'gold3').px(76, 27, 'cream3')
    p.blit(FIST, 89, 22)
    return c.blit(framed(p), 0, 0)


@functools.lru_cache(maxsize=None)
def yard():
    """Behind the houses of a village, on a fine morning."""
    c = Canvas(W, H)
    gx, gy, dither = c.grid()
    c.gradient(0, 0, 0, 70, ('sea3', 'sea3', 'sea4', 'ice2', 'cream3'), soft=0.8)
    c.blit(cloud(54, 17, ('sea4', 'ice2', 'white'), 14), 66, 5).blit(cloud(40, 13, ('sea4', 'ice2', 'white'), 3), 158, 14)
    ridge(c, 70, 18, 'leaf3', 21, rim='leaf4')
    ridge(c, 78, 15, 'leaf2', 33, rim='leaf3')
    for x, k in ((66, 1), (77, 2), (150, 3), (161, 4), (232, 5)):  # bushes far off
        c.blit(crown([(6, 6, 5), (12, 7, 5), (9, 4, 4)], ('leaf0', 'leaf1', 'leaf2'), k), x - 8, 62)
    # A cottage
    c.rect(-2, 44, 46, 40, 'cream2').rect(-2, 44, 46, 3, 'cream0').rect(34, 44, 10, 40, 'cream1')
    n = noise(W, H, 60)
    c.paint((gx < 44) & (gy > 47) & (gy < 84) & (n < 0.12), 'cream1')
    for x in (0, 20, 40):
        c.rect(x, 44, 4, 40, 'wood2').rect(x, 44, 1, 40, 'wood3')
    c.rect(-2, 62, 46, 4, 'wood2').rect(-2, 62, 46, 1, 'wood3')
    c.rect(7, 50, 10, 9, 'wood1').rect(8, 51, 8, 7, 'sea3').rect(8, 51, 4, 3, 'ice2').rect(11, 51, 1, 7, 'wood1')
    c.rect(26, 50, 12, 9, 'wood1').rect(27, 51, 10, 7, 'sea3').rect(27, 51, 4, 3, 'ice2').rect(31, 51, 1, 7, 'wood1')
    roof = c.poly_mask([(-4, 16), (28, 16), (52, 47), (-4, 47)])
    c.field(np.clip(0.9 - (gy - 16) / 44 + (n - 0.5) * 0.4, 0, 1), ('gold0', 'gold1', 'gold2', 'gold3'), roof, soft=0.2)
    c.paint(roof & (gy % 7 == 3) & (n < 0.7), 'gold0').paint(roof & ~shift(roof, 0, 1), 'gold4')
    c.paint(roof & ~shift(roof, 0, -2), 'gold0')
    c.paint(grow(roof) & ~roof & (gy > 14), 'ink').rect(44, 48, 1, 36, 'ink')
    for x in range(48, W + 6, 15):  # a fence
        c.rect(x, 66, 4, 18, 'wood3').rect(x, 66, 1, 18, 'wood4').rect(x + 3, 66, 1, 18, 'wood2').rect(x, 65, 4, 1, 'wood5')
        c.rect(x + 4, 70, 11, 3, 'wood3').rect(x + 4, 70, 11, 1, 'wood4').rect(x + 4, 77, 11, 3, 'wood3').rect(x + 4, 77, 11, 1, 'wood4')
        c.rect(x + 4, 72, 11, 1, 'wood1').rect(x + 4, 79, 11, 1, 'wood1')
    ground(c, 84, ('leaf1', 'leaf2', 'leaf3', 'leaf4'), ('wood1', 'wood2', 'wood3'), seed=22, tufts=30)
    r = Random(3)
    for _ in range(12):
        x = r() * W
        c.rect(x, 80, 1, 4, 'leaf2').rect(x - 1, 79, 3, 1, r.pick(('velvet4', 'gold4', 'white', 'chorus4'))).px(x, 78, 'white').px(x, 79, 'gold3')
    return c


@functools.lru_cache(maxsize=None)
def bench():
    """The fletching table, 62 x 52: a work top seen from above, and a front with an arrow inlaid in the wood."""
    c = Canvas(62, 52)
    gx, gy, dither = c.grid()
    n = noise(62, 52, 7, 1)
    top = c.poly_mask([(9, 12), (53, 12), (60, 25), (2, 25)])
    c.paint(top, 'wood4').paint(top & ((gx * 7 + gy * 3) % 23 < 2), 'wood3').paint(top & (gy == 12), 'wood5')
    mat = c.poly_mask([(15, 14), (47, 14), (51, 23), (11, 23)])  # a leather mat with a ruler's edge
    c.paint(mat, 'sculk2').paint(mat & (gy < 16), 'sculk3').paint(mat & ~shift(mat, 1, 0), 'sculk1')
    c.paint(mat & (gy == 22) & (gx % 3 == 0), 'sculk4')
    c.rect(2, 25, 58, 3, 'wood5').rect(2, 27, 58, 1, 'wood3')
    c.rect(4, 28, 54, 22, 'wood2')
    for x in range(4, 58, 9):
        c.rect(x, 28, 1, 22, 'wood1').rect(x + 1, 28, 1, 22, 'wood3')
    c.paint((gy >= 28) & (gy < 50) & (gx > 4) & (gx < 58) & (n < 0.08), 'wood1')
    c.rect(4, 28, 54, 2, 'wood0')
    for x in (4, 53):  # corner posts
        c.rect(x, 28, 5, 22, 'wood4').rect(x, 28, 1, 22, 'wood5').rect(x + 4, 28, 1, 22, 'wood2').rect(x, 28, 5, 1, 'wood1')
    c.rect(9, 46, 44, 4, 'wood3').rect(9, 46, 44, 1, 'wood4').rect(4, 49, 54, 1, 'wood1')
    c.rect(13, 32, 36, 12, 'wood1').rect(14, 33, 34, 10, 'cream1').rect(14, 33, 34, 1, 'cream2').rect(14, 42, 34, 1, 'cream0')
    c.rect(18, 37, 24, 2, 'wood2').poly([(40, 34), (47, 38), (40, 42)], 'stone1')  # the inlay
    c.poly([(16, 34), (22, 34), (25, 37), (18, 37)], 'velvet3').poly([(16, 42), (22, 42), (25, 39), (18, 39)], 'velvet2')
    c.rect(48, 9, 8, 9, 'stone1').rect(48, 9, 8, 2, 'stone3').rect(50, 6, 2, 4, 'stone2').rect(48, 5, 6, 1, 'stone3')  # a vice
    c.rect(48, 13, 8, 1, 'stone0').rect(55, 11, 4, 2, 'stone2').rect(58, 9, 1, 6, 'stone4')
    return c


@functools.lru_cache(maxsize=None)
def target():
    """A straw target on legs, 36 x 48."""
    c = Canvas(36, 48)
    c.line(9, 28, 4, 46, 'wood2', 3).line(26, 28, 31, 46, 'wood2', 3).line(9, 28, 4, 46, 'wood3').line(26, 28, 31, 46, 'wood3')
    for r, tone in ((16, 'gold2'), (14.5, 'gold3'), (13, 'cream3'), (10, 'velvet3'), (7, 'cream3'), (4, 'velvet3')):
        c.disc(18, 18, r, tone)
    gx, gy, _ = c.grid()
    c.light(-1, c.ellipse_mask(18, 18, 16) & ~c.ellipse_mask(16, 16, 16))
    c.light(-1, c.ellipse_mask(18, 18, 16) & ~c.ellipse_mask(18, 18, 13) & ((gx + 2 * gy) % 5 == 0))
    return framed(c)


def fletching():
    """The fletching table: flint, a stick and a feather make six arrows, and a potion dips them all at once."""
    n, long = 84, 5.04
    tx, ty = 98, 91  # the middle of the table's feet
    aim = [(203 + dx, 61 + dy) for dx, dy in ((-5, -7), (4, -3), (-3, 5), (6, 7), (-9, 1), (1, 0))]
    frames = []
    for i, t in enumerate(loop(n)):
        sec = t * long
        c = yard().copy()

        # The target drops when it is full, and a new one comes up
        sink = 60 * span(sec, 4.62, 4.8, ease_in) * (sec < 4.8) + 60 * (1 - span(sec, 4.82, 5.04, ease_back)) * (sec >= 4.8)
        hits = [3.62 + 0.13 * k + 0.12 for k in range(6)]
        knock = any(0 <= sec - h < 0.08 for h in hits)
        behind = Canvas(W, H)
        if sink < 58:
            behind.center(target(), 204 + knock, 90 + sink)
        for k, h in enumerate(hits):
            if h <= sec < 4.8:
                stuck = turned(arrow(1).crop(0, 9, 7, 17), 100, 22)
                middle(behind, stuck, aim[k][0] - 8 + knock, aim[k][1] - 1 + sink)
        shadow(c, 204, 88, 15)
        c.blit(behind, 0, 0, mask=c.grid()[1] < 90)

        # The table
        shake = (1 if i % 2 else -1) if 1.3 < sec < 1.55 else 0
        squash = round(4 * math.sin(math.pi * span(sec, 1.32, 1.56))) - round(3 * math.sin(math.pi * span(sec, 1.56, 1.72)))
        table = bench()
        if squash > 0:
            table = Canvas.of(table.a[[min(51, int((j + 0.5) * 52 / (52 - squash))) for j in range(52 - squash)]])
        elif squash < 0:
            table = Canvas.of(table.a[[int(j * 52 / (52 - squash)) for j in range(52 - squash)]])
        wet = span(sec, 2.75, 3.0) * (1 - span(sec, 3.45, 3.75))
        if wet:
            table = table.copy()
            gx, gy, _ = table.grid()
            mat = table.poly_mask([(15, 14), (47, 14), (51, 23), (11, 23)])
            pool = mat & (np.hypot(gx - 18, (gy - 19) * 2) < 44 * wet)
            table.paint(pool, 'chorus3').paint(pool & ~shift(pool, -1, 0), 'chorus4').paint(pool & (gy < 16), 'chorus4')
        table = framed(Canvas(table.w + 2, table.h + 2).blit(table, 1, 1))
        shadow(c, tx, 91, 34)
        c.center(table, tx + shake, ty + 1)

        # What goes in
        for item, start, end, at, spin, x0 in ((STICK, 0.12, 0.6, -5, 380, 20), (FEATHER, 0.36, 0.95, 7, -330, 30)):
            if start < sec < 1.56:
                k = span(sec, start, end)
                x = x0 - 50 + (tx + at - x0 + 50) * k
                y = 60 + (-2) * k - 52 * math.sin(math.pi * k) * (1 - 0.15 * k)
                angle = -20 + spin * (1 - ease_out(k)) if k < 1 else (-12 if item is STICK else 14)
                bump = -2 if any(0 <= sec - b < 0.1 for b in (1.0, 1.28)) else 0
                middle(c, turned(item, angle), x + shake, y + 1 + bump)
        if 0.62 < sec < 1.75:
            reach = 0
            if sec < 0.95:
                reach = -96 * (1 - span(sec, 0.62, 0.95, ease_out))
            elif sec > 1.42:
                reach = -110 * span(sec, 1.42, 1.75, ease_in)
            down = -9 + 9 * max(math.sin(math.pi * span(sec, 0.88, 1.1)), math.sin(math.pi * span(sec, 1.14, 1.4))) ** 0.7
            c.blit(hand(turned(FLINT, 60 + 3 * down), 6, 0), -18 + reach, 25 + down)
        for b in (1.0, 1.28):
            burst(c, sec, tx - 4, 58, ('gold2', 'gold3', 'gold4', 'cream3'), 12, 20, b, b + 0.3, 6, int(b * 10), (10, 170), 1)
        burst(c, sec, tx, 58, ('wood3', 'wood4', 'wood5', 'cream2'), 26, 40, 1.5, 2.05, 22, 8, (15, 165), 2)

        # Six arrows
        order = (2, 3, 1, 4, 0, 5)
        for k in (0, 5, 1, 4, 2, 3):
            go = 3.62 + 0.13 * order.index(k)
            fan = -44 + 21.5 * k
            if not 1.54 <= sec < go + 0.12:
                continue
            grown = span(sec, 1.54, 1.86, ease_back)
            hover = 1.2 * math.sin(sec * 5 + k)
            a = math.radians(fan * (0.3 + 0.7 * grown))
            far = 8 + 27 * grown + hover * (grown >= 1)
            x, y, angle = tx + math.sin(a) * far * 1.22, 55 - math.cos(a) * far, fan * grown
            dipped = 3.0 + 0.09 * k
            tone = 1 if sec >= dipped else 0
            if sec >= go - 0.16:  # turn towards the target, then off
                q = span(sec, go - 0.16, go, ease_in_out)
                angle += (98 - angle) * q
                x, y = x + (tx + 26 - x) * q * 0.4, y + (40 - y) * q * 0.4
                if sec >= go:
                    q = (sec - go) / 0.12
                    hx, hy = aim[order.index(k)]
                    nx, ny = x + (hx - 14 - x) * q, y + (hy - 2 - y) * q
                    c.line(x - 14, y - 2, nx - 14, ny - 2, 'chorus4').line(x - 4, y + 1, nx - 16, ny, 'chorus3')
                    x, y = nx, ny
            middle(c, turned(arrow(tone), angle, 32), x, y)
            tipx, tipy = x + math.sin(math.radians(angle)) * 11, y - math.cos(math.radians(angle)) * 11
            if 0 <= sec - dipped < 0.35:
                sparkle(c, tipx, tipy, math.sin(math.pi * (sec - dipped) / 0.35) * 1.3, 'white', 'chorus4')
            if tone and sec < go - 0.16:
                fall = (sec * 1.7 + k * 0.37) % 1
                if fall < 0.5:
                    c.rect(tipx, tipy + 4 + 16 * fall, 1, 2, 'chorus4')
        if 1.56 < sec < 1.8:  # the flash as they jump out
            k = (sec - 1.56) / 0.24
            for j in range(9):
                a = math.pi * (j + 0.5) / 9
                c.line(tx + math.cos(a) * (18 + 26 * k), 56 - math.sin(a) * (14 + 26 * k), tx + math.cos(a) * (24 + 32 * k),
                       56 - math.sin(a) * (18 + 32 * k), 'cream3')

        # The potion
        if 2.2 < sec < 3.6:
            reach = -92 * (1 - span(sec, 2.2, 2.55, ease_out)) - 100 * span(sec, 3.2, 3.6, ease_in)
            tilt = 118 * span(sec, 2.5, 2.72, ease_in_out) * (1 - span(sec, 3.12, 3.3))
            left = 1 - span(sec, 2.68, 3.08)
            flask = turned(potion(1.0 if sec < 2.5 else max(0.12, 0.98 * left)), tilt, 26)
            c.blit(hand(flask, 9, -5), -36 + reach, 13 + (i % 2 if 2.7 < sec < 3.1 else 0))
            if 2.68 < sec < 3.12:
                for j in range(7):  # the pour
                    y = 40 + j * 3
                    c.rect(83 + (1 if (j + i) % 3 == 0 else 0), y, 3 if j < 5 else 5, 3, 'chorus3').rect(83, y, 1, 3, 'chorus4')
                c.rect(79, 57 + i % 2, 2, 1, 'chorus4').rect(91, 56 - i % 2, 2, 1, 'chorus4')
        frames.append(c)
    return begin(frames, 34), 60


# ------------------------------------------------------------------------------------------------------- how it works
@functools.lru_cache(maxsize=None)
def blossom(beat):
    """The flame of the torchflower without its stem, the same one as in the list of items. beat: 0 to 14."""
    return bloom(Canvas(22, 16), 11, 14, size=1.04, spread=1.1, beat=beat * 0.4)


SPUD = sprite('''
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
''', {'w': 'cream3', 'a': 'cream2', 'b': 'wood5', 'c': 'wood4', 'd': 'wood3', 'l': 'leaf2', 'g': 'leaf4',
        'h': 'leaf3', 'k': 'leaf1', 'x': 'wood2', 'v': 'cream2'}, 'ink')


@functools.lru_cache(maxsize=None)
def big_clock():
    """The clock at the size of an inventory slot, 24 x 24."""
    c = Canvas(22, 22)
    x, y, _ = c.grid()
    case, face_ = c.ellipse_mask(11, 11, 11), c.ellipse_mask(11, 11, 7.3)
    lit = (21 - x - y) / 29 + 0.5
    c.field(lit, ('gold1', 'gold2', 'gold3', 'gold4'), case, soft=0)
    c.paint(case & ~c.ellipse_mask(11, 11, 9.6) & (lit > 0.8), 'cream3')
    c.field(1 - lit, ('gold0', 'gold0', 'gold1', 'gold2'), c.ellipse_mask(11, 11, 8.4), soft=0)
    c.field((y - 4) / 8, ('sea3', 'sea2'), face_ & (y < 11), soft=0.6)
    c.field((y - 10) / 8, ('night3', 'night1'), face_ & (y >= 11), soft=0.6)
    d = np.hypot(x + 0.5 - 9.5, y + 0.5 - 7.5)
    c.paint(face_ & (d < 2.6), 'gold3').paint(face_ & (d < 2), 'gold4').rect(8, 6, 2, 1, 'cream3').px(8, 7, 'cream3')
    moon = (np.hypot(x + 0.5 - 13.5, y + 0.5 - 14.5) < 2.3) & ~(np.hypot(x + 0.5 - 14.7, y + 0.5 - 13.9) < 1.8)
    c.paint(moon, 'cream2').px(8, 13, 'cream3').px(10, 16, 'night5').px(6, 12, 'night5').px(9, 14, 'night5')
    c.paint(face_ & (y == 10), 'gold4').paint(face_ & (y == 10) & (x > 12), 'gold3').paint(face_ & (y == 11), 'gold1')
    c.rect(10, 10, 2, 2, 'velvet4').px(10, 10, 'velvet5').px(11, 11, 'velvet2')
    return framed(Canvas(24, 24).blit(c, 1, 1))


CURSOR = sprite('''
a......
aa.....
aaa....
aaaa...
aaaaa..
aaaaaa.
aaaaaaa
aaaab..
aa.aa..
a...ab.
....aa.
''', {'a': 'white', 'b': 'stone4'}, 'ink')


def torchflower(bow=0.0, wave_=0.0, long=13, leaves=True, sec=0.0):
    """The torchflower on a 60 x 48 canvas, rooted at (30, 47). bow: degrees that it bends over, spread along the stem.
    sec: the time, for its flicker, which comes round every 3.6 seconds."""
    c = Canvas(60, 48)
    x, y, a = 30.0, 46.0, 0.0
    stem = []
    for i in range(long * 2):
        a = bow * ((i + 1) / (long * 2)) ** 1.3
        stem.append((x, y))
        x += 0.5 * math.sin(math.radians(a))
        y -= 0.5 * math.cos(math.radians(a))
    for px, py in stem:
        c.rect(px - 1, py, 3, 1, 'leaf2')
    for px, py in stem:
        c.px(px - 1, py, 'leaf3').px(px + 1, py, 'leaf1')
    if leaves:
        lift = round(2 * wave_)
        for side, tones in ((-1, ('leaf3', 'leaf2')), (1, ('leaf2', 'leaf1'))):
            for j in range(9):
                up = round(4 * math.sin(math.pi * min(1, j / 9 + 0.12))) + (lift if j > 4 else 0)
                c.rect(30 + side * (j + 1), 45 - up, 1, 3 if 1 < j < 7 else 2, tones[0]).px(30 + side * (j + 1), 46 - up, tones[1])
    head = turned(blossom(int(sec / 0.24 + 1e-6) % 15), a, 28)
    solid = Canvas(c.w, c.h)
    middle(solid, head, x + 5.5 * math.sin(math.radians(a)), y - 5.5 * math.cos(math.radians(a)))
    framed(c)
    return c.blit(solid, 0, 0)


def flames(c, box, t, seed=2, power=1.0):
    """Tongues of fire along the bottom and up the middle of box = (x, y, w, h). t in seconds."""
    x, y, w, h = box
    gx, gy, dither = c.grid()
    u = (gx + 0.5 - x) / w
    lick = 0.5 + 0.27 * np.sin(gx * 0.75 + t * 17 + seed) + 0.23 * np.sin(gx * 1.7 - t * 23 + seed * 2)
    tall = h * power * np.clip(np.sin(np.clip(u, 0, 1) * np.pi), 0, 1) ** 0.5 * (0.45 + 0.65 * lick)
    up = (y + h - gy - 0.5) / np.maximum(tall, 1)
    fire = (u > 0) & (u < 1) & (up > 0) & (up < 1)
    c.paint(fire, 'velvet4').paint(fire & (up < 0.78), 'gold2').paint(fire & (up < 0.55), 'gold3')
    return c.paint(fire & (up < 0.3), 'gold4')


def tooltip(c, x, y, w, h):
    """A dark box with a purple edge, the way the game shows an item's name."""
    c.rect(x + 1, y, w - 2, h, 'ink').rect(x, y + 1, w, h - 2, 'ink')
    c.rect(x + 1, y + 1, w - 2, h - 2, 'night0')
    if h > 5:
        c.frame(x + 2, y + 2, w - 4, h - 4, 'night3').rect(x + 2, y + 2, w - 4, 1, 'night5')
        c.rect(x + 2, y + 3, 1, (h - 5) // 2, 'night4').rect(x + w - 3, y + 3, 1, (h - 5) // 2, 'night4')
    return c


ROWS = (('Off hand', 'Night Vision'), ('Right-click', 'Mob: sets it on fire'), ('Craft', '+ stick: 8 torches'))


def panel_tooltip(sec, w, h):
    """Hold Shift: the pointer rests on an item, the key goes down and the tooltip opens."""
    c = Canvas(w, h)
    c.gradient(0, 0, 0, h, ('night1', 'night2', 'night3'), soft=0.8)
    held = 0.55 <= sec < 6.55
    for i in range(4):  # four slots of an inventory
        x, y = 8 + 27 * i, h - 31
        c.rect(x - 1, y - 1, 28, 29, 'ink').rect(x, y, 26, 27, 'stone2').rect(x, y, 26, 1, 'stone0').rect(x, y, 1, 27, 'stone0')
        c.rect(x, y + 26, 26, 1, 'stone4').rect(x + 25, y, 1, 27, 'stone4').rect(x + 1, y + 1, 24, 25, 'stone1' if i else 'stone3')
    flower = torchflower(6 * wave(sec / 3.6), 0, 9, sec=sec)
    c.blit(flower.crop(18, 12, 24, 35), 9, h - 43)
    c.blit(SPUD, 36, h - 30).blit(egg().crop(5, 15, 22, 25), 64, h - 30)
    middle(c, big_clock(), 102, h - 17)
    # The key
    down = 3 if held else 0
    kx, ky = 119, h - 29
    c.rect(kx, ky + 3, 50, 22, 'ink').rect(kx + 1, ky + 2 + down, 48, 22 - down, 'ink')
    c.rect(kx + 1, ky + 4, 48, 20, 'gold0' if held else 'cream0')
    c.rect(kx + 1, ky + 1 + down, 48, 18, 'gold3' if held else 'cream2').rect(kx + 1, ky + 1 + down, 48, 1, 'gold4' if held else 'cream3')
    c.rect(kx + 1, ky + 18 + down, 48, 1, 'gold2' if held else 'cream1').rect(kx + 2, ky + down, 46, 1, 'ink')
    for j in range(5):
        c.rect(kx + 8 - j, ky + 5 + j + down, 1 + 2 * j, 1, 'wood1')
    c.rect(kx + 7, ky + 10 + down, 3, 4, 'wood1')
    text(c, kx + 16, ky + 5 + down, 'Shift', 'wood1', 'title')
    # The tooltip
    grow_ = span(sec, 0.62, 0.86, ease_out) * (1 - span(sec, 6.55, 6.7))
    if grow_ < 0.05:
        tooltip(c, 5, 32, 140, 27)
        text(c, 11, 37, 'Torchflower', 'white')
        text(c, 11, 47, 'Hidden talents: hold Shift', 'gold3')
    else:
        tall = round(27 + 30 * grow_)
        wide = round(140 + 25 * grow_)
        tooltip(c, 5, 2 + round(30 * (1 - grow_)), wide, tall)
        top = 7 + round(30 * (1 - grow_))
        text(c, 11, top, 'Torchflower', 'white')
        text(c, 11, top + 10, 'Hidden talents:', 'gold3')
        for i, (how, what) in enumerate(ROWS):
            seen = sec - 0.86 - 0.28 * i
            if seen > 0 and grow_ == 1:
                slide = round(5 * (1 - span(seen, 0, 0.2, ease_out)))
                step = text(c, 11 + slide, top + 20 + 10 * i, how, 'gold4')
                text(c, 11 + slide + step + 4, top + 20 + 10 * i, what, 'cream1' if seen > 0.25 else 'white')
    nudge = 1 if 0.5 < sec < 0.65 else 0
    return c.blit(CURSOR, 25 + nudge, h - 17 + nudge)


@functools.lru_cache(maxsize=None)
def night_meadow(w, h):
    c = Canvas(w, h)
    c.gradient(0, 0, 0, h - 18, ('night0', 'night1', 'sea0', 'sea1'), soft=0.8)
    r = Random(15)
    for _ in range(26):
        c.px(r() * w, r() * h * 0.6, r.pick(('cream3', 'night5', 'sea3')))
    c.disc(w - 17, 16, 8, 'cream2').disc(w - 18, 15, 6.6, 'cream3').px(w - 20, 17, 'cream2').rect(w - 17, 12, 2, 2, 'cream2')
    ridge(c, h - 20, 16, 'sea0', 6, rim='sea1')
    ridge(c, h - 14, 9, 'night0', 9)
    return ground(c, h - 16, ('sculk0', 'leaf0', 'leaf1', 'leaf2'), ('ink', 'wood0', 'wood1'), seed=5, tufts=10)


def mouse(c, x, y, press):
    """A computer mouse with its right button lit."""
    c.rect(x + 7, 0, 2, y - 5, 'ink').rect(x + 8, 0, 1, y - 5, 'cream0')
    c.rect(x + 2, y - 5, 12, 26, 'ink').rect(x, y + 1 - 4, 16, 22, 'ink').rect(x + 1, y - 4, 14, 24, 'ink')
    c.rect(x + 2, y - 3, 12, 22, 'cream2').rect(x + 1, y - 1, 14, 18, 'cream2').rect(x + 13, y + 7, 2, 10, 'cream1')
    c.rect(x + 3, y + 17, 10, 2, 'cream1').rect(x + 2, y - 3, 6, 1, 'cream3').rect(x + 1, y - 1, 1, 14, 'cream3')
    c.rect(x + 8, y - 3 + press, 6, 9 - press, 'velvet4' if press else 'velvet3').rect(x + 8, y - 1 + press, 7, 7 - press, 'velvet4' if press else 'velvet3')
    c.rect(x + 1, y + 6, 14, 1, 'ink').rect(x + 7, y - 3, 1, 9, 'ink').rect(x + 6, y, 3, 4, 'ink').rect(x + 7, y + 1, 1, 2, 'stone3')
    if press:
        for dx, dy in ((18, -7), (20, -2), (18, 3)):
            c.rect(x + dx, y + dy, 3, 1, 'gold4')
    return c


def panel_use(sec, w, h):
    """Right-click: the flower touches a zombie, and the zombie regrets everything."""
    c = night_meadow(w, h).copy()
    base = h - 16
    sec %= 3.6
    hit = 1.35
    if sec < hit:
        x = 81 + 33 * (hit - sec)
        spr, flip = walker('zombie', -x, 30, arms=(92, 80)), True
    elif sec < 2.35:
        x = 81 + 2 * math.sin(sec * 40)
        hop = 7 * abs(math.sin((sec - hit) * math.pi / 0.25))
        a = 30 * math.sin(sec * 25)
        spr, flip = puppet('zombie', arms=(168 + a, 150 - a), legs=(a, -a), look='wide', rise=0), True
        base -= hop
    else:
        x = 81 + 72 * (sec - 2.35)
        spr, flip = walker('zombie', x, 44, arms=(170 + 14 * math.sin(sec * 30), 150), pace=30, look='wide', tilt=2), False
    if x < w + 20:
        shadow(c, x, h - 15, 8)
        burning = sec >= hit
        if burning:
            flames(c, (x - 13, base - 44, 26, 44), sec, 2, 0.85 * span(sec, hit, hit + 0.15))
        put(c, spr, x, base, flip=flip)
        if burning:
            flames(c, (x - 10, base - 10, 20, 11), sec + 0.4, 5, span(sec, hit, hit + 0.15))
            for k in range(3):
                q = (sec * 1.7 + k / 3) % 1
                c.rect(x - 6 + 6 * k + 2 * math.sin(q * 6), base - 40 - 20 * q, 1 if q > 0.5 else 2, 1 if q > 0.5 else 2, 'gold4' if q < 0.5 else 'gold2')
    # The hand with the flower
    poke = math.sin(math.pi * span(sec, hit - 0.2, hit + 0.25)) ** 0.8 if hit - 0.2 < sec < hit + 0.25 else 0
    bob = round(0.8 * wave(sec / 1.8))
    flower = torchflower(14 + 44 * poke, 0, 15, False, sec)
    arm = hand(None, long=94)
    hx, hy = -64 + 25 * poke, h - 58 + bob - 4 * poke
    c.blit(flower, hx + 101 - 30, hy + 28 - 43)
    c.blit(arm, hx, hy)
    press = 1 if hit - 0.1 <= sec < hit + 0.2 else 0
    if press:
        sparkle(c, 73, h - 44, 1, 'white', 'gold4')
    return mouse(c, 7, 11, press)


CONFETTI = ('velvet4', 'gold4', 'sculk3', 'chorus3', 'sea3', 'leaf3', 'cream3')


def panel_bow(sec, w, h, stage):
    """Take a bow: spotlight, confetti, and a flower that knows it was good."""
    sec %= 3.6
    t = sec / 3.6
    c = stage.back(t)
    bow = 88 * (span(sec, 0.95, 1.4, ease_in_out) - span(sec, 1.95, 2.4, ease_in_out)) - 7 * math.sin(math.pi * span(sec, 0.6, 0.95))
    bow += 5 * math.sin(math.pi * span(sec, 2.4, 2.7)) * -1 + 3 * wave(t, 3) * (sec > 2.7 or sec < 0.6)
    shadow(c, stage.cx, stage.mark, 11)
    c.blit(torchflower(bow, wave(t, 2), sec=sec), stage.cx - 30 - round(0.05 * bow), stage.mark - 47)
    stage.front(c, t)
    r = Random(41)
    for k in range(44):
        x0, start, fall, sway, tone, spin = r(8, w - 8), r(0.5, 1.5), r(26, 46), r(2, 6), r.pick(CONFETTI), r.whole(2, 4)
        q = (sec - start) % 3.6  # the last pieces come down in the next round
        y = -4 + fall * q + 6 * q * q
        if y > h:
            continue
        side = math.sin(q * spin * 2 + k)
        c.rect(x0 + sway * math.sin(q * 3 + k), y, 1 if abs(side) < 0.4 else 2, 1 if abs(side) > 0.8 else 2, tone)
    for k, (land, start) in enumerate(((-24, 1.1), (21, 1.35), (-13, 1.6))):  # roses from the front row
        q = span(sec, start, start + 0.55)
        if q > 0 and (sec < 3.0 or (sec < 3.4 and round(sec / 0.08) % 2)):
            x = stage.cx + land * q + (1 - q) * (30 if land < 0 else -26)
            y = stage.mark + 4 - 30 * math.sin(math.pi * q) + 16 * (1 - q)
            c.rect(x + 2, y, 6, 2, 'ink').rect(x + 2, y, 5, 1, 'leaf3').px(x + 5, y - 1, 'leaf2')
            c.disc(x, y, 3.3, 'ink').disc(x, y, 2.3, 'velvet3').rect(x - 1, y - 2, 2, 1, 'velvet5').px(x - 1, y, 'velvet5').px(x, y, 'velvet1')
    return c


def card(art, number, caption):
    """A panel with a gold edge, and its number and caption on velvet underneath."""
    w, h = art.w + 6, art.h + 28
    c = Canvas(w, h, 'ink')
    gx, gy, dither = c.grid()
    c.rect(1, 1, w - 2, h - 2, 'gold2').rect(1, 1, w - 2, 1, 'gold4').rect(1, 1, 1, h - 2, 'gold3').rect(1, h - 2, w - 2, 1, 'gold1')
    c.rect(2, 2, w - 4, h - 4, 'ink').blit(art, 3, 3)
    y = 3 + art.h
    c.rect(2, y, w - 4, 1, 'ink').rect(2, y + 1, w - 4, 1, 'gold2').rect(2, y + 2, w - 4, h - y - 4, 'velvet2')
    fold = 0.5 + 0.32 * np.sin(gx / 4.1) + 0.18 * np.sin(gx / 2.3 + 1)
    c.field(fold * 0.8, ('velvet1', 'velvet2', 'velvet3'), (gy > y + 1) & (gy < h - 2) & (gx > 1) & (gx < w - 2), soft=0.4)
    label = wordmark(caption, 'cream', depth=1, drop=1, gap=0)
    x = (w - label.w - 18) // 2
    c.disc(x + 7.5, y + 12, 8.5, 'ink').disc(x + 7.5, y + 12, 7.5, 'gold1').disc(x + 7.5, y + 11.5, 7, 'gold3')
    c.paint(c.ellipse_mask(x + 7.5, y + 11.5, 7) & ~c.ellipse_mask(x + 8.3, y + 12.5, 7), 'gold4')
    digit = text_size(number, 'title')[0]
    text(c, x + 8 - digit // 2 - (digit % 2 == 0), y + 7, number, 'wood0', 'title')
    c.blit(label, x + 19, y + 4)
    return c.round_corners(2)


def how_it_works():
    """Three panels: hold Shift, right-click, take a bow."""
    n, long = 90, 7.2
    tall = 92
    stage = Stage(98, tall, seats=13, curtains=20, top=17, swags=3, floor=18, lights=3, spot=24, dust=6)
    frames = []
    for t in loop(n):
        sec = t * long
        c = Canvas(400, 120)
        c.blit(card(panel_tooltip(sec, 174, tall), '1', 'Hold Shift'), 0, 0)
        c.blit(card(panel_use(sec + 2.6, 102, tall), '2', 'Right-click'), 184, 0)
        c.blit(card(panel_bow(sec + 2.0, 98, tall, stage), '3', 'Take a bow'), 296, 0)
        frames.append(c)
    return begin(frames, 40), 80  # the still picture: list open, zombie on fire, flower bowing


# ------------------------------------------------------------------------------------------------------------- export
SCENES = {'stop-time': stop_time, 'dragon-roar': dragon_roar, 'stink-trap': stink_trap, 'phantom-parachute': phantom_parachute,
          'fletching': fletching}


def begin(frames, first):
    """Starts the same loop at its best moment: that first frame is all that some pages and previews show."""
    return frames[first:] + frames[:first]


def render(out):
    frames, ms = how_it_works()
    save_gif(out / 'how-it-works.gif', frames, SCALE, ms)
    for name, scene in SCENES.items():
        frames, ms = scene()
        save_gif(out / 'scenes' / f'{name}.gif', frames, SCALE, ms)
