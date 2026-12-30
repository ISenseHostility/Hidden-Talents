"""Nine of the 28 performers: from rabbit hide to pitcher plant. Each one shows off a talent in a short loop.

A performer is built from flat parts. Puppet bends, squashes and turns a part without mixing colors, and ink() puts
the outline around it afterwards, so the outline stays one pixel wide in every pose. The poses are written out frame by
frame, the way an animator would do it: a wind-up, the trick, and a moment to settle.
"""
import math

import numpy as np

from items_a import paced
from kit import Canvas, ramp, save_gif, shift, sparkle, sprite

SIZE = 32
SCALE = 3


# --------------------------------------------------------------------------------------------------------------- tools
def ink(c, color='ink'):
    """An outline around everything on the canvas, drawn in place."""
    s = c.solid
    return c.paint((shift(s, 1, 0) | shift(s, -1, 0) | shift(s, 0, 1) | shift(s, 0, -1)) & ~s, color)


def stack(*layers):
    """Draws canvases of the same size on top of each other."""
    c = Canvas(SIZE, SIZE)
    for layer in layers:
        c.blit(layer, 0, 0)
    return c


def _double(p):
    """Twice the size with the corners cut the pixel-art way (EPX), so turned shapes keep clean edges."""
    pad = np.pad(p, 1, mode='edge')
    up, down, left, right = pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]
    out = np.repeat(np.repeat(p, 2, 0), 2, 1)
    out[::2, ::2] = np.where((left == up) & (left != down) & (up != right), up, p)
    out[::2, 1::2] = np.where((up == right) & (up != left) & (right != down), right, p)
    out[1::2, ::2] = np.where((down == left) & (down != right) & (left != up), left, p)
    out[1::2, 1::2] = np.where((right == down) & (right != up) & (down != left), down, p)
    return out


class Puppet:
    """A flat part without an outline that can be posed. foot is the point it stands on, shrinks to and turns around."""

    def __init__(self, c, foot=None):
        self.w, self.h = c.w, c.h
        self.foot = foot or (c.w / 2, c.h)
        a = np.pad(c.a, ((1, 1), (1, 1), (0, 0))).astype(np.int64)
        p = np.where(a[..., 3] > 0, a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2], -1)
        for _ in range(3):
            p = _double(p)
        self.p = p

    def draw(self, c, x, y, sx=1.0, sy=1.0, turn=0.0, lean=0.0, droop=0.0, whip=0.0, drag=0.0):
        """Puts the foot at x, y. turn: degrees clockwise. lean: how far the top hangs over to the right. droop: how far
        the outer sides hang down. whip: a bend to the right in the middle, with both ends in place.
        drag: how far the lowest third trails behind to the right."""
        gx, gy, _ = c.grid()
        dx, dy = gx + 0.5 - x, gy + 0.5 - y
        a = math.radians(turn)
        dx, dy = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
        up = np.clip(-dy / max(1, self.foot[1] * sy), 0, 1.2)
        dx = dx - lean * up ** 1.6 - whip * np.sin(np.pi * np.clip(up, 0, 1)) - drag * np.clip(1 - up * 3, 0, 1) ** 1.5
        dy = dy - droop * (dx / max(1, self.w / 2 * sx)) ** 2
        u = np.floor((dx / sx + self.foot[0] + 1) * 8).astype(int)
        v = np.floor((dy / sy + self.foot[1] + 1) * 8).astype(int)
        ok = (u >= 0) & (v >= 0) & (u < self.p.shape[1]) & (v < self.p.shape[0])
        got = np.where(ok, self.p[np.clip(v, 0, self.p.shape[0] - 1), np.clip(u, 0, self.p.shape[1] - 1)], -1)
        show = got >= 0
        c.a[show] = np.stack([got >> 16 & 255, got >> 8 & 255, got & 255, np.full_like(got, 255)], -1)[show]
        return c


def petal(c, x0, y0, x1, y1, wide, tones, curl=0.0, fat=0.7, lit=0.0):
    """A leaf from one point to another, brightest along the middle. curl bends it, fat below 1 puts the belly low."""
    x, y, _ = c.grid()
    dx, dy = x1 - x0, y1 - y0
    long = max(math.hypot(dx, dy), 0.01)
    px, py = x + 0.5 - x0, y + 0.5 - y0
    k = (px * dx + py * dy) / long ** 2
    inside = np.clip(k, 0, 1)
    side = (py * dx - px * dy) / long - curl * 4 * inside * (1 - inside)
    room = wide * np.sin(np.pi * inside ** fat) + 0.35
    mask = (k > -0.02) & (k < 1.02) & (np.abs(side) < room)
    value = 1 - np.abs(side) / np.maximum(room, 0.5) + lit * np.sign(-side) * 0.25
    return c.field(np.clip(value, 0, 1), tones, mask, soft=0)


def new():
    return Canvas(SIZE, SIZE)


# --------------------------------------------------------------------------------------------------------- rabbit hide
HIDE = '''
........abbbbc........
.......aabbbbbc.......
.aab...abbbbbbc...bbc.
aabbb..abbbbbbc..abbcd
aabbbbaabbbbbbbbabbbcd
.abbbbbbbaaabbbbbbbcd.
..abbbbbaawaabbbbbcd..
...abbbaawwaaabbbcd...
....abbaawwwaabbbc....
....abbaawwwaabbcc....
....abbaawwwaabbcc....
....abbaawwaaabbcc....
...abbbbaawaabbbbcc...
..aabbbbbaaabbbbbbcc..
.aabbbbbbbbbbbbbbbbcd.
aabbbccbbbbbbbbcccbbcd
aabbc..cbbbbbbcd.cbbcd
.bcc....ceeffcd...ccd.
........deeffd........
.........effd.........
'''


def rabbit_hide():
    """Jump Boost: it crouches, leaps like a hare and lands on its paws."""
    hide = Puppet(sprite(HIDE, {'w': 'cream2', 'a': 'wood5', 'b': 'wood4', 'c': 'wood3', 'd': 'wood2',
                                'e': 'cream3', 'f': 'cream2'}))
    # height, width, tallness, how far the paws hang, how far the ears lie down, milliseconds
    poses = [
        (0, 1.00, 1.00, 0.0, 0.10, 240), (0, 1.05, 0.93, 0.5, 0.25, 70), (0, 1.14, 0.78, 1.0, 0.70, 130),
        (0, 1.13, 0.76, 1.0, 0.80, 70), (1, 0.88, 1.16, 3.0, 0.90, 50), (6, 0.90, 1.08, 4.0, 0.90, 60),
        (9, 0.98, 1.00, 1.5, 0.80, 80), (8, 1.02, 0.96, -2.0, 0.45, 90), (5, 0.98, 1.00, -4.0, 0.00, 60),
        (1, 0.92, 1.06, -3.0, -0.12, 60), (0, 1.16, 0.74, 1.5, 0.85, 80), (0, 1.08, 0.88, 0.0, 0.50, 70),
        (0, 0.96, 1.05, 0.0, -0.05, 80), (0, 1.02, 0.98, 0.0, 0.15, 80),
    ]
    frames = []
    for i, (lift, sx, sy, droop, ears, _) in enumerate(poses):
        c, air = new(), new()
        foot, top = 31 - lift, 31 - lift - 20 * sy
        for side in (-1, 1):
            angle = math.radians(12 + 80 * max(-0.1, ears))
            x0, y0 = 16 + side * 2.2 * sx, top + 2.5
            petal(c, x0, y0, x0 + side * math.sin(angle) * 7.5, y0 - math.cos(angle) * 7.5, 1.9,
                  ('wood3', 'wood4', 'velvet5') if side > 0 else ('wood4', 'wood5', 'velvet5'))
            if 5 <= i <= 8:  # the dust it leaves on the floor
                k = i - 5
                air.disc(16 + side * (4 + 3 * k), 29.5 - k * 0.5, (1.6, 2, 1.5, 1)[k], 'cream1')
        hide.draw(c, 16, foot, sx, sy, droop=droop)
        frames.append(stack(ink(air), ink(c)))
    return frames, [p[-1] for p in poses]


# --------------------------------------------------------------------------------------------------------------- clock
RADIUS = 11.2


def dial(c, cx, cy, angle, sx=1.0, sy=1.0, tilt=0.0):
    """The clock with its dial turned: by day the sun is up, half a turn later the moon."""
    x, y, _ = c.grid()
    dx, dy = (x + 0.5 - cx) / sx * 12 / RADIUS, (y + 0.5 - cy) / sy * 12 / RADIUS
    far = np.hypot(dx, dy)
    lit = (-dx - dy) / 31 + 0.5
    c.field(lit, ramp('gold')[1:], far < 12, soft=0)
    c.paint((far < 12) & (far > 10.6) & (lit > 0.8), 'cream3')
    a = math.radians(tilt)
    tx, ty = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
    c.paint((far > 10) & (far < 11.6) & ((np.abs(tx) < 1) | (np.abs(ty) < 1)), 'gold0')
    c.field(1 - lit, ('gold0', 'gold0', 'gold1', 'gold2'), far < 9.3, soft=0)
    face = far < 8.2
    a = math.radians(angle)
    rx, ry = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
    c.field((ry + 8) / 8, ('sea3', 'sea2'), face & (ry < 0), soft=0.5)
    c.field(ry / 9, ('night3', 'night1'), face & (ry >= 0), soft=0.5)
    c.paint(face & (np.abs(ry) < 0.8), 'gold4')
    for px, py in ((-5.5, 3), (4.5, 2.6), (-3, 6.2), (3.4, 6)):
        c.paint(face & (np.hypot(rx - px, ry - py) < 0.72), 'night5')
    sun = np.hypot(rx, ry + 4.8)
    c.paint(face & (sun < 2.9), 'gold3').paint(face & (sun < 2.2), 'gold4').paint(face & (sun < 1), 'cream3')
    mx, my = dx + 4.8 * math.sin(a), dy - 4.8 * math.cos(a)
    c.paint(face & (np.hypot(mx, my) < 2.7) & (np.hypot(mx - 1.4, my + 0.8) >= 2), 'cream2')
    x0, y0 = math.floor(cx), math.floor(cy)
    return c.rect(x0 - 1, y0 - 1, 2, 2, 'velvet4').px(x0 - 1, y0 - 1, 'velvet5').px(x0, y0, 'velvet2')


def clock():
    """Time flies: the dial winds back, races through a day and stops with a jolt."""
    # dial angle, sideways, height, width, tallness, tilt, milliseconds
    poses = [
        (0, 0, 0, 1, 1, 0, 300), (-8, 0, 0, 1, 1, -2, 80), (-22, 0, 0, 1.04, 0.96, -6, 80),
        (-30, 0, 0, 1.08, 0.92, -9, 130), (-5, 0, 1, 0.96, 1.04, 0, 50), (50, 0, 3, 1, 1, 5, 50),
        (115, 0, 3, 1, 1, 8, 50), (190, 0, 3, 1, 1, 8, 50), (265, 0, 3, 1, 1, 8, 50),
        (330, 0, 3, 1, 1, 8, 50), (380, 0, 0, 1.08, 0.92, 12, 90), (370, 0, 0, 0.96, 1.04, 8, 70),
        (354, 0, 0, 1, 1, -4, 70), (362, 0, 0, 1, 1, 2, 70), (360, 0, 0, 1, 1, 0, 90),
    ]
    frames = []
    for i, (angle, side, lift, sx, sy, tilt, _) in enumerate(poses):
        body, air = new(), new()
        dial(body, 16 + side, 30 - lift - 11 * sy, angle, sx, sy, tilt)
        if 5 <= i <= 9:  # two streaks that chase each other around the rim
            x, y, _ = air.grid()
            dx, dy = x + 0.5 - 16, y + 0.5 - 16
            for half in (0, 180):
                turn = (np.degrees(np.arctan2(dy, dx)) - angle - half) % 360
                far = np.hypot(dx, dy)
                air.paint((turn > 290) & (far < 13 + 1.6 * (turn - 290) / 70), 'gold4')
        if i in (10, 11):  # the jolt
            r = 14.6 + 2.2 * (i - 10)
            for way in (-135, -45):
                dx, dy = math.cos(math.radians(way)), math.sin(math.radians(way))
                air.line(16 + dx * r - 0.5, 18 + dy * r, 16 + dx * (r + 2.4) - 0.5, 18 + dy * (r + 2.4), 'gold3')
        frames.append(stack(ink(air), ink(body)))
    return frames, [p[-1] for p in poses]


# ------------------------------------------------------------------------------------------------- popped chorus fruit
def popcorn():
    """A puffed-up fruit: round lobes, each lit from the top left, with a dark seam where they meet."""
    c = Canvas(20, 19)
    x, y, _ = c.grid()
    for cx, cy, r in ((14.6, 5.4, 4.2), (4.8, 7.6, 4.6), (15.2, 12.2, 4.6), (5.4, 14.2, 4.6), (11, 15.2, 3.7),
                      (9.4, 4.4, 4.4), (10.6, 9.8, 4.6)):
        c.paint(c.ellipse_mask(cx, cy, r + 0.9) & c.solid, 'chorus1')
        near = np.hypot(x + 0.5 - cx + r * 0.42, y + 0.5 - cy + r * 0.42) / r
        c.field(1.08 - near * 0.78, ('chorus1', 'chorus2', 'chorus3', 'chorus4', 'cream3'), c.ellipse_mask(cx, cy, r),
                soft=0.2)
    return c


def popped_chorus_fruit():
    """Blink: it squeezes itself thin, is gone in a puff and pops up on the other side. Then back again."""
    fruit = Puppet(popcorn())
    # width, tallness, milliseconds; None: gone
    trip = [(1, 1, 220), (1.08, 0.86, 90), (0.72, 1.2, 50), (0.3, 1.36, 50), None, (0.35, 1.3, 50), (1.12, 0.8, 70),
            (0.94, 1.06, 70)]
    # where the motes leave from and arrive, and how late they are
    motes = [(-5, 14, 0.0), (4, 10, 0.15), (-2, 20, 0.05), (6, 24, 0.2), (0, 6, 0.1), (-6, 26, 0.15), (3, 17, 0.0),
             (7, 14, 0.1)]
    frames, times = [], []
    for way in (0, 1):
        x0, x1 = (12, 20) if way == 0 else (20, 12)
        for i, pose in enumerate(trip):
            c, air = new(), new()
            if pose:
                fruit.draw(c, x0 if i < 4 else x1, 31, pose[0], pose[1]).rect(0, 31, SIZE, 1, None)
            for n, (dx, y, late) in enumerate(motes):
                k = (i - 2.6) / 3.4 - late
                if 0 < k < 0.85:
                    q = k * k * (3 - 2 * k)
                    x = x0 + (x1 - x0) * q + dx * (1 + math.sin(math.pi * k))
                    air.rect(min(29, max(1, x)), y - 3 * k, 2, 2, ('chorus3', 'chorus4', 'chorus3')[n % 3])
            frames.append(stack(ink(air), ink(c)))
            times.append(pose[2] if pose else 60)
    return frames, times


# --------------------------------------------------------------------------------------------------- phantom membrane
def canopy(c, cx, rim, wide, tall, tilt=0.0, slack=0.0):
    """The membrane as a parachute: a skin over bony ribs, with a scalloped edge. slack lets the edge flutter up."""
    x, y, _ = c.grid()
    a = math.radians(tilt)
    dx, dy = x + 0.5 - cx, y + 0.5 - rim
    dx, dy = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
    up = np.clip(-dy / tall, 0, 1)
    half = wide / 2 * np.sqrt(np.maximum(0, 1 - up ** 2.2))
    across = dx / np.maximum(half, 0.5)
    fold = np.abs(((across + 1) * 2) % 1 - 0.5) * 2  # 1 on a bone, 0 between two
    edge = 4.2 - 5.6 * (1 - fold ** 1.5) - slack * (1 - np.abs(across))
    skin = (np.abs(across) <= 1) & (dy > -tall) & (dy < edge)
    lit = 0.80 - across * 0.36 - np.clip(dy / tall + 0.55, 0, 1) * 0.42 + (0.5 - fold) * 0.10
    c.paint((np.abs(across) < 0.9) & (dy > -tall / 2) & (dy < 0.4 - slack), 'night2')
    c.field(lit, ('stone2', 'stone3', 'cream0', 'cream1', 'cream2', 'cream3'), skin, soft=0.35)
    vein = np.abs((up * 3.1 + fold * 0.55) % 1 - 0.5) < 0.5 / np.maximum(tall, 1) * 1.6
    c.light(-1, vein & skin & (up > 0.12) & (up < 0.8) & (fold < 0.75))
    bone = skin & (fold > 1 - 1.3 / np.maximum(half, 1)) & (np.abs(across) < 0.9)
    c.light(1, shift(bone, -1, 0) & skin & ~bone, limit='cream3')
    return c.paint(bone, 'stone2').paint(bone & (across > 0.2), 'stone1')


CRATE = '''
bbbbbbc
baaabcd
baabcad
babcaad
bbcaaad
bcaaabd
cdddddd
'''


def wing():
    """The membrane as you pick it up: a scrap of wing, with bones that fan out from one knuckle and a ragged edge."""
    c = Canvas(26, 24)
    x, y, _ = c.grid()
    bones = ((-7, 23), (17, 25), (43, 26), (70, 23), (96, 17))  # angle (0 left, 90 down) and length
    kx, ky = 22, 5
    dx, dy = kx - x - 0.5, y + 0.5 - ky
    far, way = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))
    skin, lit = np.zeros((c.h, c.w), dtype=bool), np.zeros((c.h, c.w))
    for (a0, r0), (a1, r1) in zip(bones, bones[1:]):
        k = (way - a0) / (a1 - a0)
        here = (k >= 0) & (k <= 1) & (far < r0 + (r1 - r0) * k - 6.5 * np.sin(np.pi * np.clip(k, 0, 1)) ** 0.8)
        skin |= here
        lit = np.where(here, 0.92 - k * 0.42 - (way + 7) / 260 + (far < 7) * 0.12, lit)
    c.field(lit, ('stone2', 'stone3', 'cream1', 'cream2', 'cream3'), skin, soft=0.3)
    c.paint(skin & (np.abs(far - 13) < 0.6) & (np.sin(way * 0.35) > 0.2), 'cream1')
    for angle, long in bones:
        a = math.radians(angle)
        tip = kx - math.cos(a) * (long - 1), ky + math.sin(a) * (long - 1)
        c.line(kx - 0.5, ky - 0.5, tip[0] - 0.5, tip[1] - 0.5, 'stone2')
    return c.disc(kx, ky, 2.3, 'stone2').rect(kx - 2, ky - 2, 2, 2, 'stone4')


def phantom_membrane():
    """A crate falls from the sky. The membrane jumps after it, snaps open like a parachute, and they sway down."""
    crate = sprite(CRATE, {'a': 'wood3', 'b': 'wood5', 'c': 'wood4', 'd': 'wood2'}, outline='ink')
    scrap = Puppet(wing(), foot=(13, 24))
    # As a scrap: x, foot, width, height, turn, height of the crate, milliseconds
    lying = {0: (16, 29, 1, 1, 0, None, 200), 1: (16, 30, 1.08, 0.84, 0, None, 90), 2: (16, 26, 0.8, 1.0, -10, 0, 60),
             14: (16, 25, 0.84, 0.96, 10, None, 70), 15: (16, 30, 1.06, 0.9, 2, None, 80)}
    # As a parachute: middle, rim, width, height, slack, crate sideways, crate height, tilt, milliseconds
    flying = {3: (16, 16, 13, 14, 0, 16, 17, 0, 50), 4: (16, 14, 18, 12, 1, 16, 23, 0, 50),
              5: (16, 12, 27, 9, 3, 16, 24, 0, 60), 6: (16, 11, 28, 8, 2, 16, 21, 0, 90),
              7: (15.5, 13, 26, 11, 0, 13.5, 21, 6, 100), 8: (15, 13, 26, 11, 0, 11.5, 21, 9, 130),
              9: (15.8, 13, 26, 11, 0, 15, 22, 2, 100), 10: (16.6, 13, 26, 11, 0, 19, 22, -6, 100),
              11: (17, 13, 26, 11, 0, 20.5, 21, -9, 130), 12: (16.3, 13, 25, 11, 0, 17, 22, -2, 90),
              13: (16, 13, 19, 13, 1, 16, 27, 0, 60)}
    frames, times = [], []
    for i in range(16):
        skin, load = new(), new()
        if i in lying:
            x, foot, sx, sy, turn, drop, ms = lying[i]
            scrap.draw(skin, x, foot, sx, sy, turn)
            if drop is not None:
                load.blit(crate, x - 4.5, drop)
            frames.append(stack(ink(skin), load))
        else:
            cx, rim, wide, tall, slack, bx, by, tilt, ms = flying[i]
            lines, a = new(), math.radians(tilt)
            for side in (-0.94, 0, 0.94):
                far = side * wide / 2
                if i < 13:  # after that it lets the crate go
                    lines.line(cx + far * math.cos(a) - 0.5, rim + far * math.sin(a), bx - 0.5 + side * 3, by, 'cream0')
            canopy(skin, cx, rim, wide, tall, tilt, slack)
            load.blit(crate, bx - 4.5, by - 1)
            frames.append(stack(lines, ink(skin), load))
        times.append(ms)
    return frames, times


# ------------------------------------------------------------------------------------------------------- glow ink sac
SAC = '''
.....dc...cbb.....
....dcbb.cbbba....
....dccbbcbbac....
.....ddcbbbcc.....
.......dcbc.......
......eedddd......
.......dccb.......
.....ddccbbbb.....
...ddccccbbbbaa...
..ddcccccbbbbbaa..
.ddccccscbbbbbbaa.
.dccccsyscbbaabba.
ddcccccsccbbayaabb
ddccccccccbbbaabbb
ddcccscccccbbbbbbb
dddcsyscccccbbbbbb
.ddccsccccsccbbbb.
.dddcccccsysccbbc.
..dddcccccsccccc..
...ddddcccccccd...
.....ddddddddd....
'''


def glow_ink_sac():
    """It fills its cheeks, squeezes and squirts glowing ink all over the place."""
    # Drawn with the light side on the right, then turned round.
    sac = Puppet(sprite(SAC, {'a': 'sculk4', 'b': 'sculk3', 'c': 'sculk2', 'd': 'sculk1', 's': 'sculk4', 'y': 'cream3',
                              'e': 'sculk0'}).flipped())
    # width, tallness, whip, glow, milliseconds
    poses = [
        (1, 1, 0, 0, 200), (1.06, 1.02, 0, 0, 90), (1.14, 1.0, 0, 0.5, 90), (1.2, 0.96, 0, 1, 130),
        (0.78, 1.02, 0, 1, 50), (0.84, 0.96, 0, 0.6, 50), (0.98, 0.84, 0.6, 0.3, 60), (1.1, 0.8, 0.8, 0, 70),
        (1.06, 0.9, -0.6, 0, 70), (0.95, 1.04, -0.8, 0, 70), (0.98, 1.02, 0.5, 0, 70), (1.03, 0.97, 0.3, 0, 80),
        (1, 1, 0, 0, 80), (1, 1, 0, 0, 80), (1, 1, 0, 0, 80),
    ]
    # the drops: sideways speed, upward speed, size, how many frames late
    drops = [(-1.75, 2.9, 4, 0), (1.8, 2.6, 3, 0), (-0.5, 3.3, 2, 1), (0.9, 3.3, 4, 1), (-1.35, 2.3, 2, 0),
             (1.45, 2.4, 2, 1), (-1.0, 3.1, 3, 2)]
    frames = []
    for i, (sx, sy, whip, glow, _) in enumerate(poses):
        c, air = new(), new()
        sac.draw(c, 16, 31, sx, sy, whip=whip).rect(0, 31, SIZE, 1, None)
        if glow:
            c.glow(16, 23, 11, glow * 1.4)
        mouth = 31 - 21 * sy
        if i in (4, 5):  # the jet itself
            reach = 5 + 2 * (i - 4)
            petal(air, 16, mouth + 3, 16, mouth - reach, 2.2, ('sculk4', 'sculk4', 'cream3'), fat=1.6)
        for vx, vy, size, late in drops:
            k = i - 4 - late
            x = 16 + vx * (k + 0.6)
            y = 9 - vy * (k + 0.6) + 0.8 * (k + 0.6) ** 2
            if k < 0 or not 2 <= x < 29:
                continue
            if y < 28:
                air.disc(math.floor(x) + size % 2 / 2, math.floor(max(3, y)) + size % 2 / 2, size / 2 + 0.1, 'sculk4')
                air.px(x - 1, max(2, y - 1), 'cream3')
            elif y < 46:
                wide = 5 if y < 37 else 3
                x = min(28.5, max(3.5, x))
                air.rect(x - wide / 2, 30, wide, 1, 'sculk4').rect(x - wide / 2 + 1, 29, wide - 2, 1, 'sculk4')
        frames.append(stack(ink(air), ink(c)))
    return frames, [p[-1] for p in poses]


# ---------------------------------------------------------------------------------------------------- armadillo scute
SCUTE = ('4a2433', '7a4048', 'a6625a', 'cc917c', 'ecc4a8')


def plate():
    """A piece of armadillo armour: one big scale with a rosette of small ones grown together around it."""
    c = Canvas(21, 21)
    x, y, _ = c.grid()
    dx, dy = x + 0.5 - 10.5, y + 0.5 - 9.5

    def shape(size, drop=0):
        py = (dy - drop) / size + 9.5
        half = np.interp(py, (0, 1.2, 6.5, 12, 17, 19.2), (5, 7.4, 10.5, 9.8, 6.2, 3.4))
        return (np.abs(dx) / size < half) & (py > 0) & (py < 19.2)

    slope = -(dx + dy) / 28
    c.paint(shape(1, 1.6), SCUTE[0]).field(0.60 + slope * 0.9, SCUTE, shape(1), soft=0.25)
    ring, middle = shape(0.68), shape(0.58)
    for angle in (0, 48, 90, 132, 180, 222, 270, 318):  # the gaps between the small scales
        a = math.radians(angle)
        ax, ay = math.cos(a), math.sin(a)
        gap = (np.abs(dx * ay - dy * ax) < 0.55) & (dx * ax + dy * ay > 0) & shape(1) & ~ring
        c.paint(shift(gap, 1, 0) & shape(1) & ~ring & (slope > -0.2), SCUTE[4 if slope[gap].mean() > 0 else 3])
        c.paint(gap, SCUTE[1 if slope[gap].mean() > 0.1 else 0])
    c.paint(ring, SCUTE[0]).field(0.70 + slope * 1.4, SCUTE, middle, soft=0.25)
    c.paint(middle & ~shift(middle, 1, 1), SCUTE[4])
    return c.paint(middle & ~shift(middle, -1, -1) & (slope < 0), SCUTE[1])


ARROW = '''
.s.....f.f
tsababaffg
.t.....g.g
'''


def armadillo_scute():
    """An arrow bounces off it. It wobbles, and shines as if nothing happened."""
    shield = Puppet(plate(), (10.5, 21))
    arrow = Puppet(sprite(ARROW, {'s': 'stone3', 't': 'stone2', 'a': 'wood5', 'b': 'wood3', 'f': 'white',
                                  'g': 'velvet4'}), (5, 1.5))
    # shield tilt, width, tallness; arrow x, y, turn; milliseconds
    poses = [
        (0, 1, 1, None, 240), (2, 1.03, 0.95, None, 70), (6, 1.06, 0.90, None, 130),
        (6, 1.05, 0.92, (26, 6.5, -42), 40), (-5, 0.92, 1.02, (23.5, 9.5, -38), 60),
        (-10, 0.92, 1.0, (24.5, 7, 40), 60), (-7, 0.96, 1, (25, 6, 130), 60), (3, 1, 1, (25, 9, 220), 60),
        (8, 1, 1, (25, 15, 300), 60), (3, 1, 1, (25, 23, 350), 60), (-3, 1, 1, (24, 28.5, 360), 60),
        (0, 1, 1, (24.5, 26, 350), 60), (1, 1, 1, (24, 28.5, 360), 80), (0, 1, 1, (24, 28.5, 360), 70),
        (0, 1, 1, (24, 28.5, 360), 90), (0, 1, 1, None, 80),
    ]
    frames = []
    for i, (tilt, sx, sy, flight, _) in enumerate(poses):
        c, air = new(), new()
        shield.draw(c, 12.5, 31, sx, sy, turn=tilt).rect(0, 31, SIZE, 1, None)
        if 11 <= i <= 14:  # a gleam runs over it
            x, y, _ = c.grid()
            along = x + (y - 9) * 0.7 - (i - 11) * 8 + 1
            c.light(2, (along > 0) & (along < 3) | (along > 5) & (along < 6), limit='cream3')
        ink(c)
        if flight:
            arrow.draw(air, *flight[:2], turn=flight[2])
            ink(air)
        if i == 15:
            ink(air.disc(21, 28, 1.6, 'cream1').disc(26, 27, 2, 'cream2').disc(29, 29, 1, 'cream1'))
        if i in (4, 5):
            hit = new()
            sparkle(hit, 20, 12, 1 if i == 4 else 0.7, 'cream3', 'gold4')
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                hit.px(20 + dx * (i - 3), 12 + dy * (i - 3), 'gold3')
            c = stack(c, air, ink(hit))
        else:
            c.blit(air, 0, 0)
        frames.append(c)
    return frames, [p[-1] for p in poses]


# --------------------------------------------------------------------------------------------------------------- brush
BRUSH = '''
...bcd...
..abcde..
..b..de..
..abcde..
...bcd...
...bcd...
...bcd...
...bcd...
...bcd...
..abcde..
..kkllm..
..jkklm..
..kkllm..
.jkkkllm.
.jkkkllm.
.tuvvuwx.
.tuuvuwx.
.tuvuuwx.
tuuvuuwwx
tuvuuvuwx
tuvuuvuwx
.uvu.vuw.
.u.u.v.w.
'''

BRICKS = '''
aaaaaaamaaaaaaam
abbbbbcmabbbbbcm
bccccccmbccccccm
mmmmmmmmmmmmmmmm
aaamaaaaaaamaaaa
bbcmabbbbbcmabbb
cccmbccccccmbccc
'''

MOSS = '''
..hh.....hhh....
hhhhhh.hhhghhhhh
ghhgghhghgghgghh
gggfgggggfgggggg
fgg.fggf..ggf.fg
.gf..gf...gf...f
.f....f........f
................
'''


def brush():
    """It scrubs the moss off an endless row of stone bricks."""
    tool = Puppet(sprite(BRUSH, {'a': 'wood5', 'b': 'wood4', 'c': 'wood4', 'd': 'wood3', 'e': 'wood2', 'j': 'velvet5',
                                 'k': 'haze2', 'l': 'gold1', 'm': 'gold0', 't': 'cream3', 'u': 'cream2', 'v': 'cream1',
                                 'w': 'cream1', 'x': 'cream0'}))
    bricks = sprite(BRICKS, {'a': 'stone4', 'b': 'stone3', 'c': 'stone2', 'm': 'stone1'})
    moss = sprite(MOSS, {'h': 'leaf4', 'g': 'leaf3', 'f': 'leaf2'})
    # sideways, lift, turn, how far the hairs drag behind: one wide sweep and a hop back, twice per loop
    sweep = [(-4, 1, 52, 0), (-4, 0, 46, 1), (-1, 0, 38, -3.5), (3, 0, 32, -4.5), (5, 0, 30, -3), (5, 3, 36, 2),
             (1, 4, 46, 2.5), (-3, 3, 54, 1)]
    # clumps of moss: sweep frame they come off, start, speed sideways and up
    clumps = [(3, 17, 2.6, 4.0), (4, 18, 1.3, 5.2), (5, 13, -2.2, 4.4)]
    n = 16
    frames, bare = [], 18
    for i in range(-n, n):  # the first round only finds out where the moss ends
        side, lift, turn, drag = sweep[i % 8]
        tip = 11 + side
        bare = max(bare - 1, tip + 5 if not lift else 0)
        if i < 0:
            continue
        wall, air, hand = new(), new(), new()
        for k in range(3):
            wall.blit(bricks, k * 16 - i, 24)
        for k in range(3):
            green = new().blit(moss, k * 16 - i, 22)
            x, _, _ = green.grid()
            wall.blit(green, 0, 0, mask=x + 0.5 > bare)
        wall.rect(0, 0, 1, SIZE, None).rect(31, 0, 1, SIZE, None).rect(0, 31, SIZE, 1, None)
        for start, x0, vx, vy in clumps:
            q = (i - start) % 8 + 0.7
            x, y = x0 + vx * q, 22 - vy * q + 0.75 * q * q
            if 1 <= x < 29 and y < 20.5:
                air.rect(x, y, 2, 2, 'leaf3').px(x, y, 'leaf4')
        tool.draw(hand, tip, 24.6 - lift, turn=turn, drag=drag)
        frames.append(stack(ink(wall), ink(hand), ink(air)))
    return frames, [90, 60, 50, 50, 60, 60, 60, 60] * 2


# --------------------------------------------------------------------------------------------------------- torchflower
# Its petals from back to front: angle, length, width, tones
PETALS = [(-66, 7.6, 2.1, ('velvet2', 'velvet3', 'velvet4')), (66, 7.6, 2.1, ('velvet2', 'velvet3', 'velvet3')),
          (-24, 10.8, 2.5, ('velvet3', 'velvet4', 'gold2')), (24, 10.8, 2.5, ('velvet3', 'velvet4', 'velvet4')),
          (-42, 9.6, 2.5, ('velvet4', 'gold2', 'gold3')), (42, 9.6, 2.5, ('velvet3', 'velvet4', 'gold2')),
          (0, 12, 3.2, ('gold2', 'gold3', 'gold4', 'cream3'))]


def bloom(c, x, y, tilt=0.0, size=1.0, spread=1.0, beat=0.0):
    """The flower itself, a flame of petals that stands on x, y. beat: a whole number per flicker of its petals.

    Every picture with a torchflower in it takes the flower from here.
    """
    for n, (angle, long, wide, tones) in enumerate(PETALS):
        a = math.radians(tilt + angle * spread)
        long = long * size * (1 + 0.10 * math.sin(2 * math.pi * (beat * 1.5 + n * 0.37)))
        petal(c, x, y, x + math.sin(a) * long, y - math.cos(a) * long,
              wide * min(1, 0.25 + 0.75 * size) * min(1.1, 0.5 + 0.5 * spread), tones,
              curl=0.9 * math.sin(2 * math.pi * (beat + n * 0.21)), fat=0.62)
    c.rect(x - 2, y, 4, 1, 'chorus1').rect(x - 1, y + 1, 2, 1, 'chorus1')
    return c.rect(x - 1, y - 2, 2, 2, 'cream3')


def torchflower():
    """It bows, takes a deep breath and flares up like a torch."""
    # head sideways, stem height, head tilt, flame, how far the petals open, milliseconds
    poses = [
        (0, 14, 0, 0.92, 1.0, 110), (0.4, 14, 2, 1.0, 1.0, 100), (0, 14, 0, 0.9, 0.98, 100),
        (-1.5, 13, -8, 0.8, 0.8, 80), (-4.5, 12, -30, 0.66, 0.5, 90), (-6, 10.5, -44, 0.6, 0.4, 140),
        (-1, 13, -6, 0.9, 0.3, 50), (1, 16, 5, 1.12, 0.5, 50), (1, 15, 6, 1.14, 1.2, 70), (0.5, 14, 4, 1.2, 1.35, 70),
        (0, 14, -2, 1.06, 1.25, 70), (-0.5, 14, -3, 1.18, 1.2, 70), (0, 14, 1, 1.04, 1.12, 80),
        (0.3, 14, 2, 1.1, 1.05, 80), (0, 14, 0, 0.98, 1.0, 90), (0, 14, 0, 1.03, 1.0, 90),
    ]
    embers = [(-5, 8, -0.5), (5, 9, 0.6), (-1, 9, -0.9), (7, 11, 0.3), (-7, 11, 0.4)]
    frames = []
    for i, (hx, stem, tilt, flame, spread, _) in enumerate(poses):
        green, head, air = new(), new(), new()
        x0, y0, x1, y1 = 16, 31, 16 + hx, 30 - stem
        for side, tone in ((-1, ('leaf1', 'leaf2', 'leaf3')), (1, ('leaf0', 'leaf1', 'leaf2'))):
            dip = 1.5 if 4 <= i <= 6 else -1 if 7 <= i <= 9 else 0
            petal(green, 16, 30.5, 16 + side * 10, 26 + dip, 1.9, tone, curl=-side * 1.6)
            if side < 0 or stem > 11:
                petal(green, 16 + hx * 0.2, 26.5, 16 + hx * 0.3 + side * 5, 22.5 - side + dip, 1.0, tone,
                      curl=-side * 0.8)
        for k in range(49):
            q = k / 48
            x = x0 + (x1 - x0) * q ** 2
            y = y0 - 0.5 + (y1 - y0) * q - abs(hx) * 2.4 * q * (1 - q)
            green.px(x - 1, y, 'leaf2').px(x, y, 'leaf1')
        bloom(head, x1, y1 + 1, tilt, flame, spread, i * 0.25)
        for n, (ex, start, sway) in enumerate(embers):
            k = i - start
            if 0 <= k < 4:
                air.rect(16 + ex + sway * k, 11 - 2.6 * k, 2, 2, ('gold4', 'gold3', 'gold2', 'velvet4')[k])
        frames.append(stack(ink(green), ink(air), ink(head)))
    return frames, [p[-1] for p in poses]


# ------------------------------------------------------------------------------------------------------- pitcher plant
SPIDER = '''
.a.a.a.a.
a.abbba.a
.abbbbca.
a.bebec.a
a.abcca.a
'''


def pitcher(c, cx, sx, sy, bulge, mouth):
    """The jug. bulge: where the swallowed bug is, 1 at the lip and 0 at the bottom, or None. mouth: 0 shut, 1 open."""
    x, y, dither = c.grid()
    tall = 18 * sy
    top = 30.5 - tall

    def half(k):
        wide = np.interp(k, (0, 0.12, 0.36, 0.6, 0.82, 1), (3, 5.4, 7.8, 7.0, 4.4 + mouth, 3.8 + 2.8 * mouth)) * sx
        return wide if bulge is None else wide + 3.2 * np.exp(-((k - bulge) / 0.17) ** 2)

    k = np.clip((30.5 - y - 0.5) / tall, 0, 1)
    across = (x + 0.5 - cx) / half(k)
    body = (np.abs(across) < 1) & (y + 0.5 > top) & (y + 0.5 < 30.5)
    lit = 0.70 - across * 0.36 - np.abs(across + 0.35) * 0.18
    warm = new().field(lit - 0.05, ('night2', 'night3', 'night4', 'night5', 'chorus4'), body, soft=0.4)
    c.field(lit, ('sea0', 'sea1', 'sea2', 'sea3', 'sea4'), body, soft=0.4)
    c.blit(warm, 0, 0, mask=(0.55 - k) * 3 > dither)
    for fx, fk in ((-0.35, 0.74), (0.2, 0.64), (0.55, 0.78), (-0.6, 0.55), (0.05, 0.46), (0.6, 0.5)):  # freckles
        c.px(cx + fx * float(half(fk)), 30.5 - fk * tall, 'chorus4')
    rx, ry = (4.9 + 2.8 * mouth) * sx, 1.7 + 1.7 * mouth
    lip = c.ellipse_mask(cx, top + 0.5, rx, ry)
    c.field(0.75 - (x + 0.5 - cx) / rx * 0.35 + (top - y) / ry * 0.2, ('chorus2', 'chorus3', 'chorus4'), lip, soft=0.3)
    if mouth > 0.3:
        c.ellipse(cx, top + 0.6, rx - 1.6, ry - 1.1, 'chorus0')
    else:
        c.rect(cx - rx + 1, math.floor(top + 0.5), 2 * rx - 2, 1, 'chorus0')
    return top


def pitcher_plant():
    """A cave spider comes down for a look. Gulp. All that is left is a slimeball."""
    spider = sprite(SPIDER, {'a': 'sea1', 'b': 'sea2', 'c': 'sea1', 'e': 'velvet5'})
    # width, tallness, bulge, mouth; spider height; slime x, y, width, height; milliseconds
    poses = [
        (1, 1, None, 0.75, None, None, 200), (1, 1, None, 0.8, -2, None, 70), (1.02, 0.96, None, 0.9, 2, None, 80),
        (1.05, 0.90, None, 1, 1, None, 80), (1.1, 0.80, None, 1.1, 2, None, 160), (0.88, 1.2, None, 1.1, 3, None, 50),
        (0.92, 1.1, 0.8, 0, None, None, 70), (1.0, 0.94, 0.62, 0, None, None, 90), (0.96, 0.98, 0.5, 0, None, None, 90),
        (1.06, 0.9, 0.44, 0, None, None, 130), (0.92, 1.1, None, 1.1, None, (18, 6, 4, 5), 60),
        (0.98, 1.02, None, 0.9, None, (22, 3.5, 5, 4), 70), (1.03, 0.97, None, 0.7, None, (25.5, 8, 4, 4), 60),
        (1, 1, None, 0.7, None, (27.5, 18, 4, 5), 60), (1, 1, None, 0.75, None, (27, 28.5, 7, 3), 80),
        (1, 1, None, 0.75, None, (27.5, 28, 4, 4), 100),
    ]
    frames = []
    for i, (sx, sy, bulge, mouth, bug, slime, _) in enumerate(poses):
        jug, leaves, guest, ball = new(), new(), new(), new()
        flap = 1.5 if sy < 0.93 else -1.5 if sy > 1.08 else 0
        for side, tone in ((-1, ('leaf1', 'leaf2', 'leaf3')), (1, ('leaf0', 'leaf1', 'leaf2'))):
            petal(leaves, 16 + side * 2, 30.5, 16 + side * 12.6, 24 + flap, 2.4, tone, curl=-side * 2)
        ink(leaves.rect(0, 0, 1, SIZE, None).rect(31, 0, 1, SIZE, None))
        top = pitcher(jug, 16, sx, sy, bulge, mouth)
        ink(jug)
        for side, tone in ((-1, ('leaf2', 'leaf3', 'leaf4')), (1, ('leaf1', 'leaf2', 'leaf3'))):
            front = new()
            petal(front, 16, 30.5, 16 + side * 9, 28 + flap / 2, 1.7, tone, curl=-side * 0.8)
            jug.blit(ink(front), 0, 0)
        if bug is not None:
            guest.blit(spider, 11.5 if i != 3 else 12.5, bug)
            ink(guest)
            wire = new().line(16, 0, 16, bug, 'stone3')
            guest = stack(wire, guest)
            if i == 5:  # going, going...
                _, y, _ = guest.grid()
                guest.paint(y > top, None)
        if slime:
            x, y, w, h = slime
            ball.ellipse(x, y, w / 2, h / 2, 'leaf3')
            ball.px(x - 1, y - 1, 'leaf4').px(x, y - 1, 'leaf4').px(x - 1, y, 'leaf4')
            ink(ball)
        frames.append(stack(leaves, jug, guest, ball))
    return frames, [p[-1] for p in poses]


ACTS = {
    'rabbit_hide': rabbit_hide,
    'phantom_membrane': phantom_membrane,
    'glow_ink_sac': glow_ink_sac,
    'armadillo_scute': armadillo_scute,
    'clock': clock,
    'brush': brush,
    'popped_chorus_fruit': popped_chorus_fruit,
    'torchflower': torchflower,
    'pitcher_plant': pitcher_plant,
}


def render(out):
    for name, act in ACTS.items():
        frames, times = act()
        save_gif(out / 'items' / f'{name}.gif', frames, SCALE, paced(name, frames, times))
