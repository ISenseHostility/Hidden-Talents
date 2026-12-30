"""The banner: a full stage with five forgotten items in the middle of their act, and the name of the mod above them.

The performers are drawn by small functions that take the place in the loop, so every one can keep its own beat. The
potato is also the star of the logo, which imports it from here.
"""
import math

import numpy as np

from kit import (Canvas, Random, ease_in_out, keys, loop, motes, pulse, ramp, rgb, save_gif, save_png, shift, span,
                 sparkle, sprite, text, text_size, wave, wordmark)
from stage import backdrop, curtain, floor, footlights, spotlight, valance

W, H = 400, 128
FRAMES, MS = 48, 90
STILL = 24  # the frame that becomes banner.png: the bow

FLOOR_Y, FRONT_Y = 88, 109  # the back of the boards and the front edge of the stage
MARK = 104  # where the feet go
CAST = {'bush': 60, 'egg': 131, 'potato': 200, 'clock': 271, 'shell': 340}


# --------------------------------------------------------------------------------------------------------------- limbs
SHADE = {'cream3': 'wood4', 'gold4': 'wood4', 'gold3': 'wood3', 'cream2': 'wood4', 'wood5': 'wood3', 'wood4': 'wood3',
         'wood3': 'wood2', 'wood2': 'wood1', 'wood1': 'wood0', 'gold2': 'wood3'}


def drop_shadow(c, x, y, r, lift=0.0):
    """A shadow on the boards that stays the color of wood, also inside a pool of light."""
    r *= max(0.4, 1 - lift / 24)
    here = c.ellipse_mask(x, y, r, max(1.6, r * 0.24))
    was = [(here & (c.a[..., :3] == rgb(tone)).all(-1), to) for tone, to in SHADE.items()]
    for mask, to in was:
        c.paint(mask, to)
    return c


def limb(c, points, tone):
    """An arm or a leg: a thin line through the points with an ink outline."""
    p = Canvas(c.w, c.h)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        p.line(x0, y0, x1, y1, tone)
    q = p.outlined()
    return c.blit(q, -1, -1)


GLOVE = sprite('''
.aa.
aaab
aabb
.bb.
''', {'a': 'white', 'b': 'cream1'}, 'ink')
SHOE = sprite('''
.aab.
aabbb
''', {'a': 'velvet4', 'b': 'velvet2'}, 'ink')


def glove(c, x, y):
    return c.blit(GLOVE, math.floor(x) - 3, math.floor(y) - 3)


# -------------------------------------------------------------------------------------------------------------- potato
class Pose:
    """A frame of reference that leans and stretches around a point on the floor. u runs across, v up."""

    def __init__(self, x, y, lean=0.0, wide=1.0, tall=1.0):
        self.x, self.y, self.wide, self.tall = x, y, wide, tall
        self.cos, self.sin = math.cos(math.radians(lean)), math.sin(math.radians(lean))

    def local(self, c):
        """u and v for every pixel of a canvas."""
        gx, gy, _ = c.grid()
        x, y = gx + 0.5 - self.x, self.y - gy - 0.5
        return (x * self.cos - y * self.sin) / self.wide, (x * self.sin + y * self.cos) / self.tall

    def at(self, u, v):
        """The place on the canvas of a point u, v."""
        u, v = u * self.wide, v * self.tall
        return self.x + u * self.cos + v * self.sin, self.y - (v * self.cos - u * self.sin)


def potato_body(c, pose, w=20, h=25, spots=((5.5, 7, 3.1), (-6.5, 4.5, 2.2)),
                dimples=((-6.5, 14), (7, 13.5), (-1, 5), (5.5, 20)), bend=2.2):
    """The potato itself: a lumpy, lit shape with green spots at (u, v, radius) and small brown dimples at (u, v)."""
    u, v = pose.local(c)
    rx, ry = w / 2, h / 2
    k = (v - ry) / ry
    across = (u - bend * (0.5 - k * k)) / (rx * (1 - 0.13 * k))
    turn = np.arctan2(k, across)
    lumps = 1 + 0.035 * np.sin(3 * turn + 0.6) + 0.03 * np.sin(5 * turn + 2.2)
    round_ = (np.abs(across) ** 2.3 + np.abs(k) ** 2.3) / lumps ** 2.3
    body = round_ < 1
    p = Canvas(c.w, c.h)
    # Which way the skin faces, turned back to the screen, against a lamp at the top left.
    nx, ny = across * pose.cos + k * pose.sin, k * pose.cos - across * pose.sin
    lit = -0.52 * nx + 0.6 * ny + 0.62 * np.sqrt(np.clip(1 - np.clip(round_, 0, 1), 0, 1))
    tones = ('wood3', 'wood4', 'wood5', 'cream2', 'cream3')
    level = np.digitize(lit, (-0.36, 0.34, 1.0, 1.12))
    for i, tone in enumerate(tones):
        p.paint(body & (level == i), tone)
    p.paint(body & (lit < -0.5) & (k < 0.2), 'leaf2')
    for su, sv, r in spots:
        away = np.hypot(u - su, (v - sv) * 1.05)
        p.paint(body & (away < r), 'leaf4').paint(body & (away < r * 0.68), 'leaf3')
        p.paint(body & (away < r * 0.33), 'leaf1')
    for su, sv in dimples:
        p.px(*pose.at(su, sv), 'wood3')
    return c.blit(p.outlined(), -1, -1)


def top_hat(c, pose, w=13, h=10, band='velvet3'):
    """A top hat whose brim rests on the origin of the pose."""
    u, v = pose.local(c)
    p = Canvas(c.w, c.h)
    tall = (v >= 1) & (v < h) & (np.abs(u) < w * 0.3 + 0.12 * np.maximum(v - h * 0.6, 0))
    brim = (v >= -0.6) & (v < 1.4) & (np.abs(u) < w / 2)
    p.paint(tall, 'stone0').paint(tall & (u < -w * 0.3 + 2.4), 'stone1').paint(tall & (v < 3.6), band)
    p.paint(tall & (v < 3.6) & (u < -w * 0.3 + 2.4), 'velvet4')
    p.paint(brim, 'stone1').paint(brim & (v < 0.4), 'stone0')
    return c.blit(p.outlined(), -1, -1)


def potato(t):
    """The star: takes its hat off, bows deeply, comes up again and hops. Returns a canvas and the lift."""
    c = Canvas(84, 64)
    x, y = 42, 60
    lean = keys(t, (0, 0), (0.12, -7), (0.27, 46), (0.31, 42), (0.5, 44), (0.64, -6), (0.7, 0))
    hop = 3 * math.sin(math.pi * span(t, 0.80, 0.92)) if 0.8 < t < 0.92 else 0
    squash = keys(t, (0, 1), (0.10, 0.95), (0.2, 1.04), (0.3, 1), (0.6, 1.0), (0.68, 1.05), (0.74, 1.0), (0.79, 0.9),
                  (0.85, 1.03), (0.925, 0.92), (0.97, 1.0))
    y -= hop
    pose = Pose(x - lean * 0.06, y - 4 - max(0, lean) * 0.05, lean, 2 - squash, squash)
    for side in (-1, 1):
        fx = x + side * 5
        limb(c, [(fx, y - 7), (fx, y - 2)], 'wood3')
        c.blit(SHOE, fx - 3, y - 3)
    off = span(t, 0.1, 0.2, ease_in_out) - span(t, 0.62, 0.72, ease_in_out)  # how far the hat is off the head
    crown = pose.at(0.5, 23.5)
    out = (x - 19, y - 22 + 1.5 * wave(t, 3))
    lift = keys(t, (0.0, 0.0), (0.72, 0.0), (0.86, 1.0), (0.93, 0.0))
    hat = (between(crown[0], out[0], off), between(crown[1], out[1], off) - 2 * math.sin(math.pi * off))
    # The hand on the left holds the hat by its brim, the other lies on the belly in the bow and waves on the hop.
    grab = span(t, 0.03, 0.1, ease_in_out) - span(t, 0.72, 0.8, ease_in_out)
    hx, hy = pose.at(-8, 13)
    brim = (hat[0] - 6 + 5 * off, hat[1] + 1)
    left = (between(hx - 5, brim[0], grab), between(hy + 7, brim[1], grab))
    bent = (min(hx - 4, (hx + brim[0]) / 2 - 1), (hy + brim[1]) / 2 + 3)
    left_arm = [(hx, hy), (between(hx - 4, bent[0], grab), between(hy + 3, bent[1], grab)), left]
    up = span(t, 0.74, 0.82, ease_in_out) - span(t, 0.93, 0.99, ease_in_out)
    fold = min(1.0, off * 1.6)
    sx, sy = pose.at(9, 11)
    belly = pose.at(1, 6)
    right = (between(sx + 5 + 3 * up + 2 * up * wave(t, 8), belly[0], fold), between(sy + 6 - 16 * up, belly[1], fold))
    limb(c, [(sx, sy), (sx + 4 - 3 * fold, (sy + right[1]) / 2 + 2), right], 'wood3')
    if grab < 0.4:
        limb(c, left_arm, 'wood3')
        glove(c, *left)
    potato_body(c, pose)
    face(c, pose, closed=0.2 < t < 0.6 or 0.84 < t < 0.9)
    top_hat(c, Pose(hat[0], hat[1] - lift, between(lean + 7, -28, off)))
    if grab >= 0.4:
        limb(c, left_arm, 'wood3')
        glove(c, *left)
    glove(c, *right)
    return c, hop


def between(a, b, k):
    return a + (b - a) * k


def face(c, pose, closed=False):
    """Two eyes, rosy cheeks and a smile, a little to the side it leans to."""
    for u in (-2.8, 4.0):
        ex, ey = pose.at(u, 16.5)
        if closed:
            a, b, m = pose.at(u - 1.6, 16), pose.at(u + 1.6, 16), pose.at(u, 17)
            c.line(*a, *m, 'ink').line(*m, *b, 'ink')
        else:
            ex, ey = math.floor(ex - 1), math.floor(ey - 2)
            c.rect(ex, ey, 2, 4, 'ink').px(ex, ey, 'white')
        cx, cy = pose.at(u + (-1.8 if u < 0 else 1.6), 12.8)
        c.rect(cx - 0.5, cy, 2, 1, 'velvet5')
    pts = [pose.at(u, v) for u, v in ((-1.4, 13), (-0.2, 11.8), (1.6, 11.8), (2.8, 13))]
    for a, b in zip(pts, pts[1:]):
        c.line(*a, *b, 'ink')


# ----------------------------------------------------------------------------------------------------------------- egg
def dragon_egg(w, h, eyes='open', mouth=0):
    """The egg at any size, with overlapping scales, two glowing eyes and a mouth."""
    c = Canvas(w, h)
    x, y, _ = c.grid()
    rx, waist = w / 2, h * 0.61
    m = c.ellipse_mask(rx, waist, rx, waist) & (y < waist)
    m |= c.ellipse_mask(rx, waist, rx, h - waist) & (y >= waist - 1)
    lx, ly = (x + 0.5 - rx) / rx, (y + 0.5 - h * 0.54) / (h / 2)
    lit = 1 - np.hypot(lx + 0.42, ly + 0.42) / 1.6
    c.field(lit * 1.15 + 0.06, ('chorus0', 'chorus0', 'chorus1', 'chorus2'), m, soft=0)
    row = (y + (h % 3)) // 3
    sx, sy = (x + (row % 2) * 2) % 5, (y + (h % 3)) % 3
    c.light(-1, m & (((sx == 2) & (sy == 2)) | ((sx % 4 == 0) & (sy == 1))) & (lit > 0.05))
    c.light(1, m & (sx == 1) & (sy == 1) & (lit > 0.35))
    rim = m & ~shift(m, -1, -1)
    c.paint(rim & (lx + ly > 0.2), 'chorus1').paint(rim & (lx + ly > 0.8), 'chorus2')
    gx, gy = w * 0.26, h * 0.24
    c.rect(gx, gy, 2, 2, 'chorus4').px(gx + 2, gy - 1, 'chorus3').px(gx - 1, gy + 2, 'chorus3')
    ey = math.floor(h * 0.5)
    for ex in (math.floor(rx - 8), math.floor(rx - 1)):
        if eyes == 'open':
            c.rect(ex, ey - 1, 3, 5, 'chorus0').rect(ex, ey, 2, 4, 'chorus4').px(ex, ey, 'white')
        else:
            c.rect(ex - 0.5, ey + 1, 3, 1, 'chorus4')
    mx, my = math.floor(rx) - 4, ey + 5
    if mouth:
        c.rect(mx - 1, my, 4, 1 + mouth, 'ink').rect(mx, my + 1, 2, mouth, 'chorus3')
    else:
        c.rect(mx - 1, my, 4, 1, 'ink')
    return c.outlined()


def drum(w=30, h=12):
    """A circus drum: a skin on top, gold hoops and zigzag cord."""
    c = Canvas(w, h)
    x, y, _ = c.grid()
    mid, bulge = w / 2, 3.2
    curve = bulge * np.sqrt(np.clip(1 - ((x + 0.5 - mid) / mid) ** 2, 0, 1))  # how far a hoop dips at this column
    wall = (y + 0.5 > bulge) & (y + 0.5 < h - bulge + curve)
    c.field(1.05 - np.abs((x + 0.5) / w - 0.32) * 1.25, ('velvet1', 'velvet2', 'velvet3', 'velvet4'), wall, soft=0)
    down = y - bulge - curve
    tall = h - 2 * bulge
    zig = np.abs(((x + 1) % 8) - 4) / 4 * (tall - 1) + 0.6
    c.paint(wall & (np.abs(down - zig) < 0.8), 'cream2')
    low = wall & (y + 0.5 > h - bulge + curve - 1.6)
    c.paint(low, 'gold2').paint(low & (x < w * 0.45) & (x > w * 0.15), 'gold3').paint(low & (x > w * 0.8), 'gold1')
    c.ellipse(mid, bulge + 0.8, mid, bulge, 'gold2').ellipse(mid, bulge, mid, bulge, 'gold4')
    c.ellipse(mid, bulge, mid - 1.5, bulge - 1, 'cream2').ellipse(mid + 1, bulge + 0.4, mid - 4, bulge - 1.6, 'cream1')
    return c.outlined()


def egg_act(c, t, x, y):
    """Sits on a drum, breathes in, and lets out a cloud of purple."""
    puff = keys(t, (0.0, 0.0), (0.16, 1.0), (0.22, 1.0), (0.32, -1.0), (0.5, -0.7), (0.62, 0.0), (0.8, 0.25))
    w, h = 22 + 2 * round(1.2 * puff), 25 + round(1.6 * puff)
    blowing = 0.22 < t < 0.56
    drop_shadow(c, x, y + 1, 18)
    c.center(drum(), x, y + 3)
    e = dragon_egg(w, h, 'shut' if 0.1 < t < 0.3 or 0.8 < t < 0.83 else 'open', 2 if blowing else 0)
    c.center(e, x, y - 5)
    return x - 6, y - 5 - e.h + 1 + math.floor(h * 0.5) + 6


def egg_breath(c, t, x, y):
    """The cloud: puffs that leave the mouth, slow down, swell, sink and shrink away."""
    r = Random(21)
    cloud, core = np.zeros((c.h, c.w), dtype=bool), np.zeros((c.h, c.w), dtype=bool)
    sparks = []
    for i in range(24):
        start = 0.2 + 0.36 * i / 24
        life, side, far, size = r(0.3, 0.42), r(-1, 1), r(12, 34), r(3.4, 5.6)
        k = ((t - start) % 1) / life
        if k >= 1:
            continue
        q = 1 - (1 - k) ** 2.2
        px, py = x - 1 - far * q, y + (1 + 8 * side) * q - 6 * k * k
        rad = size * min(1, 0.32 + k * 1.9) * (1 - max(0, k - 0.45) ** 1.3 / 0.46)
        if i % 4 == 0:
            sparks.append((px - 4 * q, py - 5 * k, k))
        if rad > 0.7:
            cloud |= c.ellipse_mask(px, py, rad, rad * 0.88)
        if k < 0.6 and rad > 2:
            core |= c.ellipse_mask(px - 0.5, py - 0.8, rad * 0.55, rad * 0.45)
    c.paint(shift(cloud, 0, 1) | cloud, 'chorus1').paint(cloud, 'chorus2')
    c.paint(cloud & ~shift(cloud, 1, 1), 'chorus3').paint(core & cloud, 'chorus3')
    c.paint(core & ~shift(core, 1, 1) & cloud, 'chorus4')
    for px, py, k in sparks:
        c.px(px, py, 'chorus4' if k < 0.6 else 'chorus3')
    return c


# ---------------------------------------------------------------------------------------------------------------- bush
PROPS = [sprite('''
.aabb.
aabbbc
abbbcc
bbbccd
bbccdd
.cddd.
''', {'a': 'sea4', 'b': 'sea3', 'c': 'sea2', 'd': 'sea1'}, 'ink'), sprite('''
..aa..
.aabb.
aabbbc
bbabcc
.bbcc.
..cc..
''', {'a': 'chorus4', 'b': 'chorus3', 'c': 'chorus2'}, 'ink'), sprite('''
...a...
...a...
..aab..
aaaabbb
..abb..
...b...
...b...
''', {'a': 'cream3', 'b': 'gold4'}, 'ink')]


def bush_act(c, t, x, y):
    """A dead bush that keeps three treasures in the air."""
    beats = 6  # throws per loop; three props, so every one is thrown twice
    sway = 1.2 * wave(t, 3)
    drop_shadow(c, x, y - 1, 12)
    hands = []
    for side in (-1, 1):
        beat = wave(t, 3, 0.0 if side < 0 else 0.5)
        hands.append((x + side * 15 + sway * 0.5, y - 17 + 2.6 * beat))
    p = Canvas(c.w, c.h)

    def twig(points, tone='wood4', light='wood5'):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            p.line(x0, y0, x1, y1, tone, 2)
            p.line(x0, y0, x1, y1, light, 1)

    top = (x + sway, y - 12)
    twig([(x - 7, y - 1), (x - 2, y - 4)], 'wood3', 'wood4')
    twig([(x + 6, y - 1), (x + 1, y - 4)], 'wood3', 'wood4')
    twig([(x, y - 1), top])
    twig([(top[0], top[1] + 2), (x - 7 + sway, y - 24)])
    twig([(top[0], top[1] + 2), (x + 6 + sway, y - 25)])
    twig([(x - 4 + sway, y - 17), (x - 1 + sway, y - 25)], 'wood3', 'wood4')
    twig([(x + 4 + sway, y - 18), (x + 11 + sway, y - 21)], 'wood3', 'wood4')
    for side, hand in zip((-1, 1), hands):
        elbow = (x + side * 8 + sway * 0.6, y - 9 + 1.2 * (hand[1] - y + 17) * 0.4)
        twig([(x, y - 6), elbow, hand])
        twig([(hand[0], hand[1]), (hand[0] + side * 3, hand[1] - 3)])
        twig([(hand[0], hand[1]), (hand[0] - side * 2, hand[1] - 3)])
    p.ellipse(top[0] + 0.5, top[1] + 0.5, 5.6, 4.8, 'wood4')
    p.ellipse(top[0], top[1], 4.6, 3.8, 'wood5')
    c.blit(p.outlined(), -1, -1)
    # The eyes follow the prop at the top of its throw.
    look = wave(t, 3, 0.25)
    for ex in (-3, 1):
        ex = math.floor(top[0] + ex)
        ey = math.floor(top[1]) - 2
        c.rect(ex, ey, 3, 4, 'white').rect(ex + (1 if look > 0 else 0), ey, 2, 2, 'ink')
    # Cascade: a prop flies from one hand to the other, then rests there for a moment.
    for i, prop in enumerate(PROPS):
        k = (t * 2 + i / 3) * 1.0 % 1  # one round trip takes half a loop: two throws
        half, k = divmod(k * 2, 1)
        a, b = hands[int(half)], hands[1 - int(half)]
        air = 0.78
        if k < air:
            q = k / air
            px = a[0] + (b[0] - a[0]) * q
            py = a[1] + (b[1] - a[1]) * q - 4 * 20 * q * (1 - q) - 6
        else:
            px, py = b[0], b[1] - 6
        c.blit(prop, px - prop.w / 2, py - prop.h / 2)
    return c


# --------------------------------------------------------------------------------------------------------------- clock
def clock_body(turn):
    """The gold case with its dial of day and night. turn: how far the dial has turned, 0 to 1."""
    c = Canvas(24, 24)
    x, y, _ = c.grid()
    m = c.ellipse_mask(12, 12, 12)
    lit = ((12 - x - 0.5) + (12 - y - 0.5)) / 32 + 0.5
    c.field(lit, ramp('gold')[1:], m, soft=0)
    c.paint(m & ~c.ellipse_mask(12, 12, 10.6) & (lit > 0.8), 'cream3')
    c.field(1 - lit, ('gold0', 'gold0', 'gold1', 'gold2'), c.ellipse_mask(12, 12, 9.4), soft=0)
    dial = c.ellipse_mask(12, 12, 8.3)
    a = 2 * math.pi * turn
    ux, uy = math.sin(a), -math.cos(a)  # towards the sun
    dx, dy = x + 0.5 - 12, y + 0.5 - 12
    along = dx * ux + dy * uy
    c.field((8 - along) / 8, ('sea2', 'sea3', 'sea4'), dial & (along > 0), soft=0.4)
    c.field(-along / 8, ('night3', 'night1'), dial & (along <= 0), soft=0.5)
    c.paint(dial & (np.abs(along) < 0.7), 'gold3')
    sx, sy = 12 + 5 * ux, 12 + 5 * uy
    c.paint(dial & c.ellipse_mask(sx, sy, 2.7), 'gold3').paint(dial & c.ellipse_mask(sx, sy, 2), 'gold4')
    mx, my = 12 - 5 * ux, 12 - 5 * uy
    c.paint(dial & c.ellipse_mask(mx, my, 2.5) & ~c.ellipse_mask(mx + 1.3, my - 0.9, 2), 'cream2')
    for i, (px, py) in enumerate(((3, 5), (-5, 3), (5, 1), (-2, 7))):
        qx, qy = 12 - py * ux + px * uy, 12 - py * uy - px * ux
        c.paint(dial & (x == math.floor(qx)) & (y == math.floor(qy)), 'night5')
    for a, b in ((12, 1), (12, 22), (1, 12), (22, 12)):
        c.rect(a - (b in (1, 22)), b - (a in (1, 22)), 2 if b in (1, 22) else 1, 2 if a in (1, 22) else 1, 'gold0')
    return c.outlined()


def clock_act(c, t, x, y):
    """Its hands wear gloves, and they go round."""
    hop = 3 * abs(wave(t, 2))
    drop_shadow(c, x, y, 11, hop)
    top = y - 5 - hop
    kick = wave(t, 2)
    for side in (-1, 1):
        fx = x + side * 5
        up = 2 if side * kick > 0.3 else 0
        limb(c, [(x + side * 4, top - 1), (fx, y - 2 - hop * 0.6 - up)], 'gold1')
        c.blit(SHOE, fx - 3, y - 3 - hop * 0.6 - up)
    c.center(clock_body(t), x, top + 1)
    cx, cy = math.floor(x), math.floor(top) - 12
    for turns, reach, offset in ((1, 14, 0.35), (3, 17, 0.1)):
        a = 2 * math.pi * (t * turns + offset)
        gx, gy = cx + reach * math.sin(a), cy - reach * math.cos(a)
        limb(c, [(cx, cy), (gx, gy)], 'cream3')
        glove(c, gx + 0.5, gy + 0.5)
    c.rect(cx - 1, cy - 1, 3, 3, 'ink').rect(cx - 1, cy - 1, 2, 2, 'velvet4').px(cx - 1, cy - 1, 'velvet5')
    return c


# ------------------------------------------------------------------------------------------------------------ nautilus
def nautilus(shut=False, puff=0):
    """A striped spiral with its opening at the front, held up like a horn."""
    c = Canvas(36, 32)
    x, y, _ = c.grid()
    cx, cy = 20, 17.5
    dx, dy = x + 0.5 - cx, y + 0.5 - cy
    away = np.hypot(dx, dy)
    # The angle grows from the opening at the left, down the front, under and round to the top.
    a = (np.arctan2(dy, -dx) + math.radians(24)) % (2 * math.pi) / (2 * math.pi)
    reach = 14 * np.exp(-0.36 * a)
    tones = ('cream0', 'cream1', 'cream2', 'cream3')
    lit = (-dx - dy * 1.3) / 32 + 0.46
    c.field(lit, tones, c.poly_mask([(1.6, 9), (14.5, 5.5), (16, 14), (6.5, 18)]), soft=0)
    m = away < reach
    c.field(lit, tones, m, soft=0)
    stripe = ((a * 12 - away * 0.03) % 1 < 0.48) & (away > reach * 0.44) & (a > 0.27)
    c.paint(m & stripe, 'wood3').paint(m & stripe & (lit > 0.6), 'wood4').paint(m & stripe & (lit < 0.28), 'wood2')
    c.paint(m & (np.abs(away - reach * 0.42) < 0.65), 'wood1').paint(m & (away < 1.6), 'wood2')
    # The opening, with water inside.
    along = (x + 0.5 - 8) * 0.96 - (y + 0.5 - 7) * 0.28
    across = (x + 0.5 - 8) * 0.28 + (y + 0.5 - 7) * 0.96
    c.paint((along / (7.6 + puff)) ** 2 + (across / 3.7) ** 2 < 1, 'cream3')
    c.paint(((along / (7.6 + puff)) ** 2 + (across / 3.7) ** 2 < 1) & (across > 1.8), 'cream1')
    hole = (along / (5.6 + puff)) ** 2 + (across / 2.1) ** 2 < 1
    c.paint(hole, 'sea0').paint(hole & (across > 0.2), 'sea2').paint(hole & (across > 1.2), 'sea3')
    for ex in (8, 13):
        if shut:
            c.rect(ex - 1, 18, 3, 1, 'ink')
        else:
            c.rect(ex, 16, 2, 4, 'ink').px(ex, 16, 'white')
    c.rect(7, 21, 2, 1, 'velvet5').rect(15, 21, 2, 1, 'velvet5').rect(10, 21, 3, 1, 'wood1')
    return c.outlined()


def shell_act(c, t, x, y):
    """Blows bubbles in three long breaths."""
    breath = pulse(t, 3)
    s = nautilus(0.02 < t < 0.05 or breath > 0.75, 0.8 if breath > 0.6 else 0)
    lift = 1 if breath > 0.5 else 0
    drop_shadow(c, x + 2, y - 1, 15)
    c.center(s, x, y - lift)
    r = Random(33)
    ox, oy = x - s.w / 2 + 9, y - lift - s.h + 5
    for i, size in enumerate((2.6, 3.5, 1.6, 4.5, 2.6, 3.5)):
        k = ((t - i / 6) % 1) / 0.8
        drift, swing = r(30, 40), r(0.5, 1.5)
        if k >= 1:
            continue
        bx = ox - drift * k ** 0.8 + swing * wave(k, 2)
        by = oy - 14 * math.sin(k * math.pi * 0.6) - 1
        rad = size if k > 0.1 else size * 0.6
        if k > 0.94:  # pop
            for ax, ay in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                c.px(bx + ax * (rad + 0.5), by + ay * (rad + 0.5), 'sea4')
            continue
        bubble(c, bx, by, rad)
    return c


def bubble(c, x, y, r):
    # Whole and half steps keep the ring round while it moves.
    half = 0.5 if round(r * 2) % 2 else 0
    x, y = math.floor(x) + half, math.floor(y) + half
    c.ring(x, y, r, 'sea3')
    gx, gy, _ = c.grid()
    c.paint(c.ellipse_mask(x, y, r) & ~c.ellipse_mask(x + 0.8, y + 0.8, r) & (gx + gy < x + y), 'sea4')
    if r > 2.4:
        c.px(x - r * 0.45, y - r * 0.45, 'white')
    return c


# --------------------------------------------------------------------------------------------------------------- scene
def spyglass():
    """Three copper tubes and an amethyst lens, looking to the left."""
    c = Canvas(30, 13)
    x, y, _ = c.grid()
    for left, right, half, tones in ((15, 30, 2.5, COPPER), (6, 19, 3.6, COPPER), (2, 8, 5.4, COPPER)):
        part = Canvas(30, 13)
        k = (y + 0.5 - 6.5) / half
        tube = (x >= left) & (x < right) & (np.abs(k) < 1)
        for low, tone in zip((-1, -0.62, -0.1, 0.5), (tones[2], tones[3], tones[2], tones[1])):
            part.paint(tube & (k >= low), tone)
        part.paint(tube & (x >= right - 1), tones[0]).paint(tube & (x < left + 1), tones[3])
        c.blit(part.outlined(), -1, -1)
    lens = c.ellipse_mask(2.2, 6.5, 1.8, 4.6) & (x < 2)
    return c.paint(lens, 'chorus3').paint(lens & (y < 6), 'chorus4').outlined()


COPPER = ('#74391f', '#a2522f', '#c9764a', '#eda678')
SPYGLASS = spyglass()


def lurker(c, t):
    """A spyglass that takes a look from behind the curtain, and pulls back. Its own act comes later."""
    out = keys(t, (0.0, 0.0), (0.28, 0.0), (0.35, 0.8), (0.40, 0.7), (0.45, 1.0), (0.72, 1.0), (0.80, 0.0))
    if out > 0.02:
        x, y = 377 - 25 * out, 62
        c.blit(SPYGLASS, x, y)
        sparkle(c, x + 2, y + 4, max(0.0, math.sin(math.pi * span(t, 0.46, 0.58))))
    return c


def confetti(c, t, start=0.26, end=0.92, n=34):
    """Paper falls on the bow. It is all gone before the loop starts again."""
    r = Random(77)
    tones = (('velvet4', 'velvet3'), ('gold4', 'gold3'), ('sea3', 'sea2'), ('leaf4', 'leaf3'), ('chorus4', 'chorus3'))
    for _ in range(n):
        x, at, far = r(150, 250), start + r() ** 1.3 * 0.36, r(0.26, 0.34)
        swing, phase, pair = r(2, 5), r(), r.pick(tones)
        k = (t - at) / far
        if not 0 <= k < 1 or at + far > end + 0.02:
            continue
        px, py = x + swing * math.sin(6.3 * (k * 1.5 + phase)), 50 + 57 * k
        if py < 66 and 112 < px < 288:  # nothing colored between the letters of the tagline
            continue
        wide, tall, tone = ((3, 1, 1), (2, 2, 0), (1, 3, 0), (2, 2, 1))[int(k * 9 + phase * 4) % 4]
        c.rect(px, py, wide, tall, pair[tone])
    return c


SMALL_X = sprite("""
##.##
.###.
.###.
##.##
""", {'#': 'cream3'})


def stamp(c, x, y, words, color='cream3'):
    """Bold small capitals, but with the dots on the line and a small x, as version numbers have them."""
    start = x
    for ch in words:
        if ch == ' ':
            x += 3
        elif ch == '.':
            c.rect(x, y + 3, 2, 2, color)
            x += 3
        elif ch == 'x':
            c.blit(SMALL_X, x, y + 1)
            x += 6
        else:
            x += text(c, x, y, ch, color, font='label') + 1
    return x - start - 1


def plate(c, x, y, words, lead=None):
    """A brass-framed plate screwed to the front of the stage. A | in words is a divider. lead: a word on brass before
    the rest. Returns its width."""
    pad = 5
    parts = words.split('|')
    wide = [stamp(Canvas(1, 1), 0, 0, part) for part in parts]
    tab = stamp(Canvas(1, 1), 0, 0, lead) + 8 if lead else 0
    w = sum(wide) + (len(parts) - 1) * (2 * pad + 1) + 2 * pad + tab + (1 if lead else 0)
    c.rect(x + 1, y + 1, w, 13, 'ink').rect(x, y, w, 13, 'ink').rect(x + 1, y + 1, w - 2, 11, 'gold2')
    c.rect(x + 1, y + 1, w - 2, 1, 'gold4').rect(x + 1, y + 11, w - 2, 1, 'gold1')
    c.rect(x + 2, y + 2, w - 4, 9, 'velvet1').rect(x + 2, y + 2, w - 4, 1, 'velvet0')
    if lead:
        c.rect(x + 2, y + 2, tab, 9, 'gold3').rect(x + 2, y + 10, tab, 1, 'gold2')
        c.rect(x + 2 + tab, y + 2, 1, 9, 'gold1')
        stamp(c, x + 6, y + 4, lead, 'wood0')
    at = x + tab + pad + (1 if lead else 0)
    for i, part in enumerate(parts):
        if i:
            c.rect(at + pad, y + 2, 1, 9, 'gold1')
            at += 2 * pad + 1
        stamp(c, at, y + 4, part)
        at += wide[i]
    return w


def apron(c, y):
    """The front of the stage: dark panels with the plates on them."""
    gx, gy, dither = c.grid()
    c.rect(0, y, W, H - y, 'wood2')
    c.paint((gy >= y) & ((gx - 200) % 25 == 0), 'wood0').paint((gy >= y) & ((gx - 201) % 25 == 0), 'wood3')
    c.light(-np.clip(1.6 - (gy - y) / 4, 0, 1.6) - np.clip((gy - H + 5) / 5, 0, 1), gy >= y)
    c.rect(0, H - 1, W, 1, 'ink')
    signs = ('FABRIC', 'FORGE', 'NEOFORGE')
    probe = Canvas(W, 20)
    gap, between = 5, 14
    wide = [plate(probe, 0, 0, s) for s in signs] + [plate(probe, 0, 0, '1.20.1|1.21.1|26.x', 'LTS')]
    x = (W - sum(wide) - gap * 2 - between) // 2
    for i, s in enumerate(signs):
        plate(c, x, y + 2, s)
        x += wide[i] + gap
    plate(c, x - gap + between, y + 2, '1.20.1|1.21.1|26.x', 'LTS')
    return c


def tagline(c, y):
    whole = '28 forgotten items. 90 new uses.'
    left = 200 - text_size(whole, 'text')[0] // 2
    text(c, left, y, whole, 'cream3', outline='ink')
    for word in ('28', '90'):
        before = whole[:whole.index(word)]
        text(c, left + text_size(before + word, 'text')[0] - text_size(word, 'text')[0], y, word, 'gold4')
    return c


def title(k):
    """The name of the mod. k from 0 to 1 sweeps a glint across it, which lights the letters but keeps their shape."""
    mark = wordmark('Hidden Talents', 'cream gold', scale=3, depth=4, drop=3)
    if 0 < k < 1:
        x, y, _ = mark.grid()
        along = x + y * 0.6 - k * (mark.w + 60) + 30
        mark.light(3, (along > 0) & (along < 9) | (along > 12) & (along < 15), limit='white')
    return mark


COOL = {'night0': 'night1', 'night1': 'night2', 'night2': 'night3', 'night3': 'night4'}


def cool_beam(c, top, x, r):
    """A dim violet beam from above for the side acts: one step up the night ramp, so that the star keeps the light."""
    gx, gy, _ = c.grid()
    along = (gy + 30) / (MARK + 30)
    beam = np.abs(gx + 0.5 - top - (x - top) * along) < 6 + (r - 6) * along
    was = {tone: beam & (gy < FLOOR_Y) & (c.a[..., :3] == rgb(tone)).all(-1) for tone in COOL}
    for tone, mask in was.items():
        c.paint(mask, COOL[tone])
    return c


def frame(t):
    c = Canvas(W, H, 'ink')
    gx, gy, _ = c.grid()
    backdrop(c, 0, 0, W, FLOOR_Y, t, ('night0', 'night1', 'night2', 'night3'))
    floor(c, 0, FLOOR_Y, W, FRONT_Y - FLOOR_Y + 5, 5, center=200, seed=9)
    for name in ('bush', 'egg', 'clock', 'shell'):
        x = CAST[name]
        cool_beam(c, x + (200 - x) * 0.12, x, 25)
        c.glow(x, MARK, 34, 1.6, 0.3, (gy >= FLOOR_Y) & (gy < FRONT_Y))
    spotlight(c, 200, -14, 200, MARK - 1, 44, t, source=8, dust=0, mask=gy < FRONT_Y)
    motes(c, t, 14, (165, 66, 70, 38), 7)
    ex, ey = egg_act(c, t, CAST['egg'], MARK)
    egg_breath(c, t, ex, ey)
    bush_act(c, t, CAST['bush'], MARK + 1)
    clock_act(c, t, CAST['clock'], MARK)
    shell_act(c, t, CAST['shell'], MARK + 1)
    star, hop = potato(t)
    drop_shadow(c, 200, MARK + 1, 14, hop)
    confetti(c, t)
    tagline(c, 56)
    c.blit(star, 200 - 42, MARK + 2 - 60)
    lurker(c, t)
    apron(c, FRONT_Y + 2)
    footlights(c, 0, FRONT_Y + 1, W, 16, t, reach=10)
    curtain(c, 0, 0, 46, FRONT_Y, t, 'left', 6, 1, 0.6, seed=1)
    curtain(c, W - 46, 0, 46, FRONT_Y, t + 0.5, 'right', 6, 1, 0.6, seed=2)
    valance(c, 0, 0, W, 17, t, 9, seed=4)
    mark = title(span(t, 0.70, 0.96))
    c.blit(mark, (W - mark.w) // 2 + 1, 11)
    c.frame(0, 0, W, H, 'ink')
    rail(c)
    return c.round_corners(3)


def rail(c):
    """The gilded beam along the top edge, with a row of studs."""
    c.rect(1, 1, c.w - 2, 1, 'gold3').rect(1, 2, c.w - 2, 1, 'gold1')
    for x in range(3, c.w - 2, 4):
        c.px(x, 1, 'gold4')
    return c


def render(out):
    frames = [frame(t) for t in loop(FRAMES)]
    save_gif(out / 'banner.gif', frames, scale=4, ms=MS)
    save_png(out / 'banner.png', frames[STILL], scale=4)
