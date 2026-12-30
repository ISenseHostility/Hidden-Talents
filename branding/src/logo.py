"""The project icon: the poisonous potato in the spotlight, in a top hat. It has to work at 48 pixels, so everything is
big, there is one bright shape behind it, and the only small details are the ones you can miss.
"""
import math

import numpy as np

from banner import Pose, potato_body, rail, top_hat
from kit import Canvas, keys, loop, motes, pulse, save_gif, save_png, span, sparkle, sprite
from stage import curtain, valance

SIZE = 64
FRAMES, MS = 36, 90
CX, FLOOR_Y = 32, 51

BIG_GLOVE = sprite('''
..aaa..
.aaaab.
aaaaabb
aaaaabb
.aabbb.
..bbb..
''', {'a': 'white', 'b': 'cream1'}, 'ink')
BIG_SHOE = sprite('''
..aaab..
.aabbbb.
abbbbbbc
''', {'a': 'velvet5', 'b': 'velvet4', 'c': 'velvet2'}, 'ink')


def scenery(t):
    """The dark cloth, the round spot on it, and the boards."""
    c = Canvas(SIZE, SIZE, 'night1')
    x, y, _ = c.grid()
    c.field((y + 0.5) / FLOOR_Y, ('night0', 'night1', 'night2', 'night3'), soft=0.8)
    boards(c)
    away = np.hypot(x + 0.5 - CX, y + 0.5 - 32)
    r = 22.5
    spot = (away < r) & (y < FLOOR_Y)
    c.field(away / r, ('cream3', 'cream3', 'cream3', 'gold4', 'gold4', 'gold3'), spot, soft=0.8)
    c.paint(spot & (away > r - 1), 'gold3')
    c.light(1.2 - (away - r) / 3, (away >= r) & (y < FLOOR_Y))
    motes(c, t, 9, (12, 8, 40, 42), 4, tones=('gold3', 'gold3', 'gold2'), mask=spot)
    return c


def boards(c):
    """A few wide planks and the front edge of the stage."""
    x, y, _ = c.grid()
    here = (y >= FLOOR_Y) & (y < 60)
    lean = (x + 0.5 - CX) * (1 - (y - FLOOR_Y) * 0.035)  # the seams spread a little towards the front
    plank = np.floor(lean / 9 + 0.5).astype(int)
    c.paint(here, 'wood4').paint(here & (plank % 2 == 1), 'wood3')
    c.paint(here & (plank != np.roll(plank, 1, 1)), 'wood2')
    c.light(-1, here & (y < FLOOR_Y + 2)).paint(here & (y == FLOOR_Y), 'wood1')
    c.rect(0, 60, SIZE, 1, 'wood5').rect(0, 61, SIZE, 1, 'wood3').rect(0, 62, SIZE, 1, 'wood1')
    return c


def star(c, t):
    """Breathes, blinks, and tips its hat once per loop."""
    tip = keys(t, (0.0, 0.0), (0.40, 0.0), (0.52, 1.0), (0.66, 1.0), (0.78, 0.0))
    breath = pulse(t, 2)
    pose = Pose(CX, 55, 3 + 5 * tip, 1.02 - 0.03 * breath, 0.98 + 0.035 * breath)
    c.paint(((c.grid()[0] + 0.5 - CX) / 17) ** 2 + ((c.grid()[1] + 0.5 - 58.5) / 2.6) ** 2 < 1, 'wood2')
    for side in (-1, 1):
        fx = CX + side * 7
        c.rect(fx - 2, 52, 4, 6, 'ink').rect(fx - 1, 52, 2, 6, 'wood3')
        c.blit(BIG_SHOE, fx - 5, 56)
    # The free hand presents the audience to itself.
    sx, sy = pose.at(12, 13)
    hx, hy = CX + 20, 38 - 2 * breath
    thick_limb(c, [(sx, sy), (sx + 4, sy + 2), (hx, hy)])
    c.blit(BIG_GLOVE, hx - 4, hy - 4)
    potato_body(c, pose, 28, 33, ((8, 8.5, 4.4), (-8.6, 5.5, 3.1)), ((-9, 18), (9.6, 17.5), (-1, 5), (1, 8)), 2.6)
    face(c, pose, closed=0.17 < t < 0.23 or 0.48 < t < 0.70)
    # The hat, and the hand at its brim.
    bx, by = pose.at(0.6, 30)
    hat = Pose(bx - 2 * tip, by - 4.5 * tip, -7 - 9 * tip)
    top_hat(c, hat, 21, 15)
    gx, gy = hat.at(-10, 0)
    ax, ay = pose.at(-12, 14)
    thick_limb(c, [(ax, ay), (ax - 5, ay - 4), (gx - 1, gy + 3)])
    c.blit(BIG_GLOVE, gx - 5, gy - 2)
    gleam = span(t, 0.66, 0.92)
    sparkle(c, *hat.at(3.5, 11), math.sin(math.pi * gleam))
    return c


def thick_limb(c, points):
    p = Canvas(c.w, c.h)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        p.line(x0, y0, x1, y1, 'wood3', 2)
    return c.blit(p.outlined(), -1, -1)


def face(c, pose, closed):
    for u in (-4.5, 5.5):
        ex, ey = pose.at(u, 21)
        ex, ey = math.floor(ex + 0.5), math.floor(ey)
        if closed:
            c.rect(ex - 2, ey, 4, 2, 'ink').rect(ex - 3, ey + 1, 2, 2, 'ink').rect(ex + 1, ey + 1, 2, 2, 'ink')
        else:
            c.rect(ex - 2, ey - 3, 4, 6, 'ink').rect(ex - 2, ey - 3, 2, 2, 'white')
        cx, cy = pose.at(u + (-3.6 if u < 0 else 3.4), 16)
        c.rect(cx - 1.5, cy, 4, 2, 'velvet5')
    mx, my = pose.at(0.5, 16)
    mx, my = math.floor(mx + 0.5), math.floor(my)
    c.rect(mx - 4, my, 2, 2, 'ink').rect(mx + 2, my, 2, 2, 'ink').rect(mx - 3, my + 1, 6, 2, 'ink')


def frame(t):
    c = scenery(t)
    curtain(c, 0, 0, 17, 59, t, 'left', 3, 0.8, 0.62, 0.42, trim=False, seed=4)
    curtain(c, SIZE - 17, 0, 17, 59, t + 0.5, 'right', 3, 0.8, 0.62, 0.42, trim=False, seed=5)
    valance(c, 0, 0, SIZE, 12, t, 3, sway=0.6, seed=4)
    star(c, t)
    c.frame(0, 0, SIZE, SIZE, 'ink')
    rail(c)
    return c.round_corners(4)


def render(out):
    frames = [frame(t) for t in loop(FRAMES)]
    save_gif(out / 'logo.gif', frames, scale=8, ms=MS)
    save_png(out / 'logo.png', frames[0], scale=8)
