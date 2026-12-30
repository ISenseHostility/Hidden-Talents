"""Nine performers of Hidden Talents, from the echo shard to the spyglass, one small loop each.

Drawn from scratch, in the colors that players know the items by. Each act has a wind-up, a big moment and a settle, and
ends where it began. 32x32 art pixels, scaled up three times.
"""
import math

import numpy as np

from kit import (Canvas, Random, ease_in, ease_out, keys, loop, save_gif, shift, span, sparkle,
                 sprite, wave)
from items_a import paced

SIZE, SCALE = 32, 3


# ------------------------------------------------------------------------------------------------------------- helpers
def new():
    return Canvas(SIZE, SIZE)


def ink(c):
    """The same canvas with an ink outline around what is on it."""
    return c.outlined().crop(1, 1, c.w, c.h)


def axes(c, x, y, angle):
    """Two fields for drawing at an angle: how far along (0 is up, clockwise in degrees) and how far to the right."""
    gx, gy, _ = c.grid()
    a = math.radians(angle)
    dx, dy = gx + 0.5 - x, gy + 0.5 - y
    return dx * math.sin(a) - dy * math.cos(a), dx * math.cos(a) + dy * math.sin(a)


def along(x, y, angle, far, side=0.0):
    """The point that lies far along and to the side of x, y."""
    a = math.radians(angle)
    return x + far * math.sin(a) + side * math.cos(a), y - far * math.cos(a) + side * math.sin(a)


def prism(c, x, y, angle, length, width, tones, tip=5.0, tail=0.0):
    """A cut crystal standing on x, y. tones: dark side, middle, lit side, edge. The tip leans to the lit side."""
    u, v = axes(c, x, y, angle)
    half = np.full(u.shape, width / 2)
    half = np.where(u > length - tip, width / 2 * (length - u) / tip, half)
    if tail:
        half = np.where(u < tail, np.minimum(half, width / 2 * u / tail), half)
    body = (u > 0) & (u < length) & (np.abs(v) < half)
    c.paint(body, tones[1])
    c.paint(body & (v > width * 0.16), tones[0])
    c.paint(body & (v < -width * 0.14), tones[2])
    cap = body & (u > length - tip)
    c.paint(cap & (v > width * 0.02), tones[1])
    c.paint(cap & (v <= width * 0.02), tones[3])
    return body


def puff(c, x, y, r, tones=('stone3', 'cream2', 'cream3')):
    """A ball of dust or smoke, lit from the top left."""
    if r < 0.7:
        return c
    c.disc(x, y, r, tones[0])
    c.paint(c.ellipse_mask(x, y, r) & c.ellipse_mask(x - r * 0.3, y - r * 0.3, r * 0.85), tones[1])
    if r > 1.6:
        c.paint(c.ellipse_mask(x - r * 0.35, y - r * 0.4, r * 0.45), tones[2])
    return c


def glint(c, x, y, k, color='gold4', dim='gold3'):
    """A sparkle with an ink outline, so that it also shows on a white page."""
    return c.blit(ink(sparkle(new(), x, y, k, color, dim)), 0, 0)


# --------------------------------------------------------------------------------------------------------- the performers
def echo_shard():
    """One slanted shard, dark, with the glow of sculk in it. It is struck, hums, and the ping goes out to either side."""
    tones = ('sculk0', '#0f3d49', '#1b6f76', 'sculk4')
    frames = []
    for i, t in enumerate(loop(16)):
        lean = 24 + keys(t, (0, 0), (0.17, -12), (0.27, 9), (0.4, -3), (0.52, 1), (0.68, 0), (0.99, 0))
        hum = (0, 0, 0, 0, 1, -1, 1, -1, 0.8, -0.8, 0.6, -0.6, 0, 0, 0, 0)[i]
        c = new()
        x, y = along(16 + hum, 16, lean, -14.2)
        prism(c, x, y, lean, 28.4, 10.5, tones, tip=9, tail=7)
        # A chip out of the lit side and a crack across the front: a piece of something bigger
        u, v = axes(c, x, y, lean)
        c.paint((np.abs(u - 11) < 1.7 + (v + 5.3)) & (v < -3.6), None)
        c.paint((np.abs(u - 14.5 - v * 0.8) < 0.6) & (v > -1.6) & (v < 5), 'sculk3')
        # A thin bright edge all the way round keeps it visible on a black page
        rim = c.solid & ~(shift(c.solid, 1, 0) & shift(c.solid, 0, 1) & shift(c.solid, 0, -1) & shift(c.solid, -1, 0))
        c.paint(rim & (v < 0) & (u < 20), 'sculk3').paint(rim & (v >= 0) & (u < 20), 'sculk2')
        for far, side in ((5, 1), (9, -2), (12, 3), (18, -1.5), (20, 2), (23, 0)):
            c.px(*along(x, y, lean, far, side), 'sculk4' if far % 2 else 'sculk3')
        c = ink(c)
        waves = new()
        gx, gy, _ = waves.grid()
        dx, dy = gx + 0.5 - 16, gy + 0.5 - 16
        d, a = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))
        side = np.abs((a - 24 + 90) % 180 - 90)
        for start in (0.25, 0.5):
            k = span(t, start, start + 0.44)
            if 0 < k < 1:
                r = 9.5 + 6 * k
                tone = ('sculk4', 'sculk3', 'sculk2')[int(k * 3)]
                waves.paint((side < 26 + 8 * k) & (d < r) & (d >= r - (2 if k < 0.6 else 1.2)), tone)
        frames.append(waves.blit(c, 0, 0))
    return frames, 80


def disc_fragment_5():
    """One piece of a smashed record, dark with a teal shine. An unseen hand scratches it back and forth."""
    noise = sprite('''
..a..
.aa..
aaaaa
..aa.
..a..
''', {'a': 'gold3'}, outline='ink')
    frames = []
    turns = (0, -5, -10, 6, 15, 13, -8, -16, -12, 8, 16, 13, 5, 1)
    for i, turn in enumerate(turns):
        c = new()
        gx, gy, _ = c.grid()
        # The middle of the record is the corner down on the left, where the label broke
        hx, hy = along(16, 17, 225 + turn, 11.5)
        x, y = gx + 0.5 - hx, hy - gy - 0.5
        d, a = np.hypot(x, y), np.degrees(np.arctan2(y, x))
        mid = 45 - turn
        off = (a - mid + 180) % 360 - 180
        left = np.interp(d, (0, 9, 14, 22), (62, 62, 44, 56))
        right = np.interp(d, (0, 8, 15, 22), (66, 48, 58, 36))
        body = (d < 21.5) & (d > 1.6) & (off < left) & (off > -right)
        groove = (np.floor(d) % 4 == 3) & (d < 20)
        c.paint(body, '#3b4452').paint(body & groove, '#20262f')
        # The streak of light stays where it is while the record turns under it
        far = np.abs(a - 52)
        c.paint(body & (far < 11), 'sculk1').paint(body & (far < 5), 'sculk2')
        c.paint(body & (far < 11) & groove, '#20262f').paint(body & (far < 5) & groove, 'sculk1')
        c.paint(body & (d >= 20.2), 'stone3')
        label = body & (d < 9)
        c.paint(label, 'sculk3').paint(label & (off < -8), 'sculk2').paint(label & (d >= 7.8), 'sculk4')
        c = ink(c)
        if i in (3, 4, 9, 10):
            c.blit(noise, 25, 0 if i in (3, 9) else 1)
        if i in (6, 7, 9, 10):
            c.blit(noise, 0, 1 if i in (6, 9) else 0, flip=True)
        frames.append(c)
    return frames, [110, 70, 110, 50, 70, 60, 50, 90, 60, 50, 90, 70, 70, 110]


def prismarine_crystals():
    """A fan of sea crystals flashes and brings the grey coral next to it back to life."""
    dead, live = ('stone2', 'stone3', 'stone4'), ('velvet3', 'velvet4', 'velvet5')
    far, near = ('#3f8f86', '#6dbfae', '#a5e0cf', 'white'), ('#5aaa9c', '#94d8c6', '#d3f5ea', 'white')
    frames = []
    for t in loop(16):
        c = new()
        kick = keys(t, (0, 0), (0.14, -1.2), (0.24, 2), (0.36, 0), (0.99, 0))
        for angle, length, width, tones in ((38, 15, 6, far), (-40, 14.5, 6, far), (14, 25, 7.5, near), (-17, 21, 7.5, near)):
            part = new()
            prism(part, 14.5 + angle * 0.06, 30, angle, length + kick, width, tones, tip=5.5, tail=4)
            c.blit(ink(part), 0, 0)
        c.light(round(keys(t, (0, 0), (0.12, 0), (0.25, 2), (0.45, 0), (0.99, 0))), c.a[..., 2] > 60)
        alive = 0.24 <= t < 0.86
        grow = keys(t, (0, 0.62), (0.2, 0.5), (0.34, 1.2), (0.44, 0.9), (0.54, 1), (0.8, 1), (0.95, 0.62))
        sway = 6 * wave(t, 2) if alive else 12
        part = new()
        dark, mid, bright = live if alive else dead
        # Four fingers side by side on a foot, so that it looks like coral and not like an arrow
        part.rect(20.5, 28, 9, 2, dark)
        for foot, angle, length in ((21.5, -12, 6), (23.8, -3, 10), (26.3, 5, 7.5), (28.6, 14, 4.5)):
            bend = angle + sway * 0.6 * (0.4 + length / 20)
            u, v = axes(part, foot, 29.5, bend)
            branch = (u > 0) & (u < length * grow) & (np.abs(v) < 1.1)
            tx, ty = along(foot, 29.5, bend, length * grow)
            knob = part.ellipse_mask(tx, ty, 1.5)
            part.paint(branch | knob, mid).paint(branch & (v > 0.3), dark)
            part.paint(knob & part.ellipse_mask(tx - 0.8, ty - 0.9, 1.3), bright)
        c.blit(ink(part), 0, 0)
        k = span(t, 0.2, 0.52)
        if 0 < k < 1:
            glint(c, 4, 7, math.sin(math.pi * k), 'white', 'sea3')
        frames.append(c)
    return frames, 90


def block(c, x, ground, half, tall, rock=0.0):
    """The three faces of a box seen from its corner, for drawing on: (left, right, top, u, v, w).

    u runs over a side from its outer edge (0) to the corner in the middle (half), v up a side from its foot. w is the
    distance to the middle of the top, 0 to 1 at its edge.
    """
    up, px = axes(c, x, ground, rock)
    u = half - np.abs(px)
    v = up - np.abs(px) / 2
    side = (u > 0) & (v > 0) & (v < tall)
    w = np.abs(px) / half + np.abs(up - tall - half / 2) / (half / 2)
    return side & (px < 0), side & (px >= 0), (w <= 1) & (v >= tall), u, v, w


IRON = ('#1b1f27', '#2f3642', '#4a5464', '#6d798c', '#98a5b7', '#c5cfdb')  # the heavy core is a bluish grey


def core(c, x, ground, half=11.0, tall=10.5, hot=False):
    """The heavy core, standing on ground with its corner towards us. hot: it glows from the blow."""
    left, right, top, u, v, w = block(c, x, ground, half, tall)
    for side, tones in ((left, IRON[1:5]), (right, IRON[0:4])):
        c.paint(side, tones[1])
        # A frame around each face, and a hollow with a stud inside it
        c.paint(side & ((v > tall - 1.6) | (u < 1.5)), tones[2])
        c.paint(side & (v < 1.6) | side & (u > half - 1), tones[0])
        c.paint(side & (u > 3) & (u < half - 2) & (v > 2.7) & (v < tall - 2.6), IRON[0])
        c.paint(side & (np.abs(u - half / 2 - 0.5) < 1.6) & (np.abs(v - tall / 2) < 1.3), 'white' if hot else tones[3])
    c.paint(top, IRON[3]).paint(top & (w < 0.68), IRON[1]).paint(top & (w < 0.36), 'white' if hot else IRON[4])
    return c.paint(top & (w > 0.84) & ~shift(top, 0, 1), IRON[5])  # the light falls on the far edges


def heavy_core():
    """A small, dense cube of dark metal. It heaves itself up, hangs there and comes down hard."""
    frames = []
    for i in range(16):
        high = (0, 0, 0, 1.5, 4, 6, 7, 7, 7, 4, 0, 0, 1.4, 0, 0, 0)[i]
        squash = (0, 0.8, 1.6, -0.8, -1, -0.4, 0, 0, -0.6, -1.4, 3, 2, -0.8, 0.8, 0, 0)[i]
        shake = (0, 0, 0, 0, 0, 0, 1, -1, 0, 0, 0, 0, 0, 0, 0, 0)[i]
        c = ink(core(new(), 16 + shake, 30 - high, 11 + squash * 0.5, 10.5 - squash, 10 <= i <= 12))
        if i >= 10:
            k = (i - 10) / 6
            out, dust = ease_out(k), new()
            for side in (-1, 1):
                puff(dust, 16 + side * (11 + 3 * out), 27 - 5 * out, 3 * (1 - k * 0.9))
                puff(dust, 16 + side * (9 + 4 * out), 28 - out, 2.4 * (1 - k * 0.8))
            c.blit(ink(dust), 0, 0)
        frames.append(c)
    return frames, [110, 90, 120, 70, 70, 80, 80, 80, 90, 40, 80, 80, 80, 80, 90, 100]


def nether_star():
    """A pale star with four long points. It winds up, spins round and lets out a flash."""
    frames = []
    for i, t in enumerate(loop(16)):
        size = (14, 13.4, 12, 10.6, 10, 14.4, 15.4, 14.4, 13.2, 14.2, 14, 14, 14, 14, 14, 14)[i]
        angle = (0, -6, -14, -22, -24, 28, 82, 101, 95, 87, 90, 91, 90, 90, 90, 90)[i]
        flash = (0, 0, 0, 0, 0, 1, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0)[i]
        x, y = 16, 16
        back = new()
        if 5 <= i <= 10:
            k = (i - 5) / 6
            for n in range(4):
                u, v = axes(back, x, y, n * 90 + 45)
                start, stop = 7.5 + 7 * k, 9 + 5.4 * ease_out(min(1, k * 2.4))
                spike = 0.6 + 1.9 * (stop - u) / 7
                back.paint((u > start) & (u < stop) & (np.abs(v) < spike), 'gold4' if i < 8 else 'gold3')
            back = ink(back)
        c = new()
        gx, gy, _ = c.grid()
        d = np.hypot(gx + 0.5 - x, gy + 0.5 - y)
        warm = np.clip(1.25 - d / size + 0.06 * wave(t, 2), 0, 1)
        # The short points first, so that the long ones lie on top
        for n in (1, 3, 5, 7, 0, 2, 4, 6):
            a, reach = angle + n * 45, size * (0.56 if n % 2 else 1)
            for side in (-45, 45):
                facet = c.poly_mask([(x, y), along(x, y, a, reach), along(x, y, a + side, size * 0.33)])
                # One side of every fold catches the light, the other lies in the shade
                bright = math.cos(math.radians(a + side * 1.6 + 45)) * 0.12 + (0.16 if side < 0 else -0.2)
                c.field(warm * 0.75 + bright, ('#6f6a86', '#a8a3bd', '#d6d0dc', 'cream2', 'gold4', 'cream3', 'white'),
                        facet, soft=0)
        c.light(flash)
        frames.append(back.blit(ink(c), 0, 0))
    return frames, [90, 80, 80, 80, 110, 50, 70, 70, 80, 80, 80, 90, 90, 90, 90, 90]


SHELL = ('#432a4c', '#66446d', '#8a628f', '#ad83b0', '#cba6cc', '#ead0e8')


def lid(c, x, ground, half=11.5, tall=12.5, rock=0.0):
    """The lid of a shulker seen from its corner. Its lower edge is notched, to fit the other half."""
    left, right, top, u, v, w = block(c, x, ground, half, tall, rock)
    k = u / half
    foot = tall * 0.24
    notch = (v < foot) & (k > 0.3) & (k < 0.74)
    for side, tones in ((left, SHELL[1:5]), (right, SHELL[0:4])):
        side = side & ~notch
        c.paint(side, tones[1]).paint(side & (v < foot + 2), tones[0])
        c.paint(side & (np.abs(v - foot - 2.5) < 0.6), SHELL[0])
        c.paint(side & (v > tall - 1.6), tones[3]).paint(side & (v > foot + 3) & (k < 0.18), tones[2])
    c.paint(top, SHELL[4]).paint(top & (w < 0.74), SHELL[2]).paint(top & (w < 0.56), SHELL[3])
    c.paint(top & (w > 0.82) & ~shift(top, 0, 1), SHELL[5])
    return c


def shulker_shell():
    """The lid of a shulker, a chunky purple cap. It crouches, takes off, hangs in the air and rocks its way down again."""
    frames = []
    for t in loop(16):
        high = keys(t, (0, 0), (0.12, 0), (0.36, 5), (0.52, 4.4), (0.88, 0), (0.99, 0))
        squash = keys(t, (0, 0), (0.12, 2.4), (0.24, -2), (0.4, 0), (0.84, 0), (0.92, 1), (0.99, 0))
        rock = keys(t, (0, 0), (0.36, 0), (0.48, -9), (0.62, 9), (0.76, -5), (0.88, 0), (0.99, 0))
        x, y = 16, 30 - high
        c = ink(lid(new(), x, y, 11.5 + squash * 0.4, 12.5 - squash, rock))
        # What carries it: rings of air that sink and fade under the shell
        if 0.18 < t < 0.86:
            for n in range(2):
                k = (t * 4 + n / 2) % 1
                w = 7 - 4 * k
                yy = y + 1 + k * 5
                if yy < 31:
                    c.rect(x - w, yy, 2 * w, 1, 'ice1' if k < 0.5 else 'ice0')
        frames.append(c)
    return frames, 90


def dragon_breath():
    """A round flask with a purple swirl in its belly. It holds its breath, pops its cork and blows out a cloud."""
    cork = sprite('''
abbbc
abbbc
.bbc.
.bbc.
''', {'a': 'wood5', 'b': 'wood4', 'c': 'wood3'}, outline='ink')
    frames = []
    for i, t in enumerate(loop(16)):
        swell = (0, 0.3, 0.8, 1.3, 1.7, 1.5, -0.8, -0.8, -0.6, -0.5, -0.4, -0.2, 0, 0, 0, 0)[i]
        shake = (0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)[i]
        level = (0, -0.6, -1.6, -2.6, -3.2, -3, 1, 2.6, 3.4, 3.6, 3, 2.2, 1.4, 0.8, 0.4, 0)[i]
        x, my, r = 16 + shake, 21.5, 8 + swell
        c = new()
        gx, gy, _ = c.grid()
        belly, inner = c.ellipse_mask(x, my, r, 8 + swell * 0.3), c.ellipse_mask(x, my, r - 1.4, 6.6 + swell * 0.3)
        neck = (np.abs(gx + 0.5 - x) < 3) & (gy >= 9) & (gy < 16)
        lip = (np.abs(gx + 0.5 - x) < 4) & (gy >= 9) & (gy < 11)
        c.paint(neck | belly, 'ice1').paint(belly & (gx > x + 1) & (gy > my - 2), 'ice0')
        c.paint(inner | neck & (gx < x), 'ice2').paint(neck & (gx > x + 1), 'ice0')
        slosh = wave(t, 2) * (gx + 0.5 - x) / 7
        deep = (gy + slosh - (my - 2 + level)) / 8
        c.field(deep + 0.16 * np.sin(gx * 1.3 + t * 4 * math.pi), ('chorus4', 'chorus3', '#a03fae', 'chorus2'),
                inner & (deep > 0), soft=0)
        c.paint(lip, 'ice2').paint(lip & (gx > x + 1), 'ice0')
        c.rect(x - 5, my - 4, 2, 3, 'white').px(x - 3, my - 5, 'white')
        c = ink(c)
        # The cork: pushed up, blown off to the left, and back in place at the end
        if i < 6:
            c.blit(cork, x - 3.5, (5, 5, 5, 4, 4, 3)[i])
        elif i >= 13:
            c.blit(cork, x - 3.5, (1, 6, 5)[i - 13])
        elif i < 10:
            c.blit(cork.turned(i - 5), (6, 2, 0, 0)[i - 6], (1, 1, 5, 12)[i - 6])
        if 6 <= i < 14:
            cloud, rnd = new(), Random(4)
            for n, (tx, ty) in enumerate(((16, 8), (20.5, 7.5), (24, 8.5), (18, 6.3), (22.5, 6.2), (25, 7), (13.5, 7))):
                k = (i - 6 - n * 0.25) / (6 + rnd(0, 1.4))
                if not 0 <= k < 1:
                    continue
                e = ease_out(min(1, k * 1.6 + 0.2))
                hot = ('chorus3', 'chorus4', 'white') if k < 0.26 else ('chorus2', 'chorus3', 'chorus4') if k < 0.6 else \
                    ('chorus1', 'chorus2', 'chorus3')
                size = 4 * min(1, 0.55 + k * 2) * (1 - max(0, k - 0.55) * 1.7)
                puff(cloud, 16 + (tx - 16) * e, 9 + (ty - 9) * e - k * 0.5, size, hot)
            c.blit(ink(cloud), 0, 0)
        frames.append(c)
    return frames, [90, 80, 80, 80, 100, 110, 50, 70, 80, 80, 80, 80, 80, 80, 80, 90]


def recovery_compass():
    """A compass as dark as the deep. Its cyan needle whirls, locks on, and lost things come flying in."""
    gem = sprite('.aa.\nabbc\n.bc.', {'a': 'leaf4', 'b': 'leaf3', 'c': 'leaf2'}, outline='ink')
    coin = sprite('.ab.\nabbc\nbbbc\n.cc.', {'a': 'gold4', 'b': 'gold3', 'c': 'gold2'}, outline='ink')
    frames = []
    for t in loop(16):
        turn = keys(t, (0, 40), (0.12, 10), (0.5, 795), (0.58, 745), (0.66, 768), (0.74, 760), (0.99, 760))
        pop = keys(t, (0, 0), (0.12, 0.6), (0.5, 0), (0.88, 0), (0.93, 0.8), (0.99, 0))
        x, y, r = 16, 16.5, 12 + pop * 0.7
        c = new()
        gx, gy, _ = c.grid()
        case = new()
        body = case.ellipse_mask(x, y, r)
        lit = 0.5 - ((gx + 0.5 - x) + (gy + 0.5 - y)) / r * 0.42
        case.field(lit, ('sculk0', 'sculk1', '#11616a', 'sculk2', 'sculk3'), body, soft=0.3)
        case.paint(body & ~shift(body, 1, 1) & (lit > 0.45), 'sculk4').paint(body & ~shift(body, -1, -1) & (lit < 0.5), 'sculk2')
        face = case.ellipse_mask(x, y, 8)
        case.paint(case.ellipse_mask(x, y, 8.9), 'ink')
        case.paint(face, '#0e3540').paint(face & ~case.ellipse_mask(x + 1, y + 1, 7.6), 'sculk0')
        for sx, sy in ((-9.6, -4), (-3, -10), (8, -6.5), (9.8, 3), (3.5, 9.8), (-7, 7.4)):
            case.px(x + sx, y + sy, 'sculk4')
        for n in range(8):
            case.px(*along(x, y, n * 45, 7), 'sculk4' if n == 0 else 'sculk1' if n % 2 else 'sculk2')
        u, v = axes(case, x, y, turn)
        half = 3.1 * (1 - np.abs(u) / 7.8)
        case.paint((np.abs(v) < half) & (u > 0), 'sculk4').paint((np.abs(v) < half) & (u > 0) & (v > 0.2), 'sculk3')
        case.paint((np.abs(v) < half) & (u <= 0), 'stone3').paint((np.abs(v) < half) & (u <= 0) & (v > 0.2), 'stone2')
        case.rect(x - 1, y - 0.5, 2, 2, 'white')
        c.blit(ink(case), 0, 0)
        for thing, sx, sy, start in ((gem, 27, 5, 0.56), (coin, 4, 6, 0.62), (coin, 27, 27, 0.68)):
            k = span(t, start, start + 0.24)
            if 0 < k < 1:
                q = ease_in(k)
                bend = math.sin(math.pi * k) * 3
                c.blit(thing, sx + (x - sx) * q - thing.w / 2 + bend, sy + (y - sy) * q - thing.h / 2 - bend)
        frames.append(c)
    return frames, 80


def spyglass():
    """A copper telescope with an amethyst lens. It shuts, shoots out to full length and spots something."""
    frames = []
    for t in loop(16):
        t = (t + 0.5) % 1  # the first frame shows it at full length
        out = keys(t, (0, 0.1), (0.1, -0.05), (0.26, 1.12), (0.36, 0.95), (0.44, 1), (0.76, 1), (0.94, 0.1), (0.99, 0.1))
        lean = keys(t, (0, 50), (0.1, 58), (0.26, 44), (0.4, 50), (0.55, 46), (0.7, 53), (0.86, 50), (0.99, 50))
        reach = 13 + 13 * out
        x, y = 16 - reach / 2 * math.sin(math.radians(lean)) - 2, 17 + reach / 2 * math.cos(math.radians(lean)) + 1.5
        c = new()
        u, v = axes(c, x, y, lean)

        def tube(c, start, stop, half, tones):
            here = (u >= start) & (u < stop) & (np.abs(v) < half)
            for low, tone in zip((-9, -0.62, -0.2, 0.42), (tones[2], tones[3], tones[2], tones[1])):
                c.paint(here & (v >= low * half), tone)
            c.paint(here & (v >= 0.75 * half), tones[0])

        tin, copper = ('#5b2c1a', '#8c4a2d', '#bd6b43', '#eda678'), ('#4a2113', '#74391f', '#a2522f', '#d98658')
        front, middle = reach - 11, max(1.5, (reach - 11) / 2)
        for start, stop, half, tones in ((0, front + 3, 2.6, tin), (middle, front + 3, 3.6, tin),
                                         (front, reach, 4.8, copper)):
            part = new()
            tube(part, start, stop, half, tones)
            if tones is copper:
                tube(part, front, front + 1.8, 5.2, tin)
                tube(part, reach - 2.4, reach, 5.8, tin)
            elif start:
                tube(part, start, start + 1.4, 4.2, tin)
            else:
                tube(part, 0, 1.6, 3.6, tin)
            c.blit(ink(part), 0, 0)
        # The lens bulges out at the front
        lx, ly = along(x, y, lean, reach)
        bulge = (u >= reach) & ((u - reach) ** 2 / 4 + v ** 2 / 23 < 1)
        glass = new().paint(bulge, 'chorus3')
        glass.paint(bulge & (v < 0), 'chorus4')
        lens = ink(glass)
        c.blit(lens, 0, 0, mask=(u >= reach - 0.5))
        k = span(t, 0.36, 0.74)
        if 0 < k < 1:
            glint(c, min(lx + 3, 27), max(ly - 2, 4), min(1, 1.4 * math.sin(math.pi * k)), 'cream3', 'gold3')
        frames.append(c)
    return frames, 80


ACTS = (echo_shard, disc_fragment_5, prismarine_crystals, heavy_core, nether_star, shulker_shell, dragon_breath,
        recovery_compass, spyglass)


def render(out):
    for act in ACTS:
        frames, ms = act()
        save_gif(out / 'items' / f'{act.__name__}.gif', frames, SCALE, paced(act.__name__, frames, ms))
