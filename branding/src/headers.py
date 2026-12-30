"""The strips above the sections of the README. The title is on dark velvet, and every section has its own act on the
stage beside it. All acts are talents that the mod really has.

One art pixel is four pixels in the GIF: 400x40 becomes 1600x160.
"""
import functools
import math

import numpy as np

from badges import bold, bold_size
from items_b import IRON, core, lid
from items_c import bloom
from kit import (Canvas, burst, ease_back, ease_bounce, ease_in, ease_in_out, ease_out, pulse, rgb, save_gif, shift,
                 span, sparkle, sprite, text, wave, wordmark)
from stage import backdrop, curtain, floor, footlights, shadow, spotlight

W, H = 400, 40
FLOOR, FRONT, MARK = 25, 35, 32  # back edge of the boards, front edge, and where the performers' feet go

NIGHT = ('night0', 'night1', 'night2', 'night3')
PLUM = ('night0', 'chorus0', 'chorus0', 'chorus1')
TEAL = ('night0', 'sculk0', 'sculk0', 'sculk1')


# ---------------------------------------------------------------------------------------------------------- performers
def potato():
    return sprite('''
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


def clock(hour=0.12):
    """hour: 0..1 turns the dial with the sun and the moon on it."""
    c = Canvas(20, 20)
    x, y, _ = c.grid()
    rim = c.ellipse_mask(10, 10, 10)
    lit = ((10 - x - .5) + (10 - y - .5)) / 26 + .5
    c.field(lit, ('gold1', 'gold2', 'gold3', 'gold4'), rim, soft=0)
    c.paint(rim & ~c.ellipse_mask(10, 10, 8.7) & (lit > .82), 'cream3')
    c.paint(c.ellipse_mask(10, 10, 7.5), 'gold0')
    face = c.ellipse_mask(10, 10, 6.6)
    a = math.tau * hour
    dx, dy = x + .5 - 10, y + .5 - 10
    up = dy * math.cos(a) - dx * math.sin(a)  # below zero on the half of the dial with the day
    c.paint(face & (up < 0), 'sea3').paint(face & (up >= 0), 'night2').paint(face & (abs(up) < .7), 'cream2')
    for turn, tones in ((0, ('gold4', 'gold3')), (.5, ('cream2', 'cream1'))):
        sx, sy = 10 + 3.9 * math.sin(a + math.tau * turn), 10 - 3.9 * math.cos(a + math.tau * turn)
        spot = np.hypot(x + .5 - sx, y + .5 - sy)
        c.paint(face & (spot < 2.1), tones[1]).paint(face & (spot < 1.5), tones[0])
    c.rect(9, 9, 2, 2, 'velvet4').px(9, 9, 'velvet5')
    for px, py in ((9, 1), (10, 1), (9, 18), (10, 18), (1, 9), (1, 10), (18, 9), (18, 10)):
        c.px(px, py, 'gold0')
    return c.outlined()


def egg():
    c = Canvas(18, 20)
    x, y, _ = c.grid()
    m = (c.ellipse_mask(9, 12.5, 9, 12.5) & (y < 13)) | (c.ellipse_mask(9, 12.5, 9, 7.5) & (y >= 12))
    lx, ly = (x + .5 - 9) / 9, (y + .5 - 11) / 10
    lit = 1 - np.hypot(lx + .42, ly + .42) / 1.6
    c.field(lit * 1.12, ('chorus0', 'chorus1', 'chorus1', 'chorus2'), m, soft=0)
    row, col = y // 3, (x + (y // 3 % 2) * 2) % 4
    c.light(-1, m & (lit > .12) & ((y % 3 == 2) & (col % 4 < 2) | (y % 3 == 1) & (col == 3)))
    c.light(1, m & (lit > .4) & (y % 3 == 0) & (col == 1) & (row > 0))
    c.rect(5, 5, 2, 3, 'chorus4').px(7, 5, 'chorus4').px(4, 7, 'chorus3').px(5, 8, 'chorus3').px(7, 4, 'chorus3')
    c.paint(m & ~shift(m, -1, -1) & (lx + ly > .1), 'chorus2').paint(m & ~shift(m, -1, -1) & (lx + ly > .8), 'chorus3')
    return c.outlined()


def nautilus():
    c = sprite('''
......wwrrwww.......
....wwwrrrwwwrr.....
...rwwwrrwwwrrrw....
..rrwwwrrwwrrrwww...
.wrrrwwwwwwwrwwwrr..
.wwrrwwddddwwwwrrr..
wwwwwwdwwwwdwwrrrww.
wwwwwdwwddwwdwwwwww.
rrrwwdwdwwdwdwwwwww.
rrrrwdwdwdwwdwwwooo.
rrwwwwdwddwdwwwokkko
wwwwwwwddddwwwokkkko
.wwrrwwwwwwwwwokkkko
.wrrrwwwrrwwwwokkkko
..rrwwwrrrwwwwokkko.
...wwwwrrwwww..ooo..
.....wwrww..........
''', {'w': 'cream2', 'r': 'gold1', 'd': 'wood2', 'k': 'wood0', 'o': 'cream3'})
    x, y, _ = c.grid()
    away = np.hypot(x - 5.5, y - 4)
    return c.light(np.where(away < 4.5, 1, np.where(away > 11, -1, 0)), (x < 14) | (y < 9), soft=0).outlined()


def torchflower():
    """The same flame as in the list of items, on a stem that fits this strip."""
    c = Canvas(19, 25)
    c.rect(9, 14, 1, 11, 'leaf2').rect(10, 14, 1, 11, 'leaf1')
    for side, tones in ((-1, ('leaf3', 'leaf2')), (1, ('leaf2', 'leaf1'))):
        for i, up in enumerate((1, 2, 3, 4, 4, 5, 4)):
            c.rect(9 + (side > 0) + side * (i + 1), 24 - up, 1, 2 if 1 < i < 6 else 1, tones[0])
            c.px(9 + (side > 0) + side * (i + 1), 25 - up, tones[1])
    return bloom(c, 10, 14, size=.92, spread=1.05).outlined()


def heavy_core():
    return core(Canvas(22, 22), 11, 21, 10.5, 10).trimmed().outlined()


def hammer_core():
    """The heavy core again, seen from the front and with a ring in its top, to hammer with."""
    c = Canvas(17, 13)
    c.rect(0, 2, 17, 11, IRON[3]).rect(0, 2, 1, 11, IRON[4]).rect(16, 2, 1, 11, IRON[2])
    c.rect(1, 0, 15, 2, IRON[4]).rect(1, 0, 15, 1, IRON[5]).rect(0, 2, 17, 1, IRON[5])
    c.rect(0, 12, 17, 1, IRON[0]).rect(0, 11, 17, 1, IRON[2])
    c.rect(4, 4, 9, 6, IRON[2]).rect(4, 4, 9, 1, IRON[0]).rect(4, 9, 9, 1, IRON[4])
    c.rect(6, 5, 5, 4, IRON[0]).rect(6, 5, 4, 2, IRON[1]).rect(7, 5, 1, 1, IRON[4])
    for x in (2, 14):
        for y in (4, 9):
            c.px(x, y, IRON[5]).px(x, y + 1, IRON[0])
    return c.outlined()


def shulker_shell():
    """The lid from the list of items, one size smaller."""
    return lid(Canvas(22, 19), 11, 19, 10.5, 8).trimmed().outlined()


def spyglass():
    c = Canvas(22, 22)
    x, y, _ = c.grid()
    along = ((x + .5) + (22 - y - .5)) / math.sqrt(2)  # 0 bottom left, 31 top right
    side = ((x + .5) - (22 - y - .5)) / math.sqrt(2)
    tube = [(4, 7, 3.6, 'gold'), (7, 15, 2.6, 'wood'), (15, 17, 3.6, 'gold'), (17, 26, 3.5, 'wood'),
            (26, 29, 4.6, 'gold')]
    for start, end, half, kind in tube:
        part = (along >= start) & (along < end) & (abs(side) <= half)
        tones = ('gold1', 'wood4', 'velvet5', 'cream2') if kind == 'gold' else ('gold0', 'wood3', 'haze2', 'wood5')
        c.field((side / half + 1) / 2 * -1 + 1, tones, part, soft=0)
    glass = (((along - 28.6) / 1.5) ** 2 + (side / 3.6) ** 2) < 1
    c.paint(glass, 'chorus3').paint(glass & (side < -.5), 'chorus4')
    return c.outlined()


def pitcher(state='open'):
    """The pitcher plant. state: open, bite (leaning over to the left) or full (mouth shut, with a round belly)."""
    tones = {'a': 'sea4', 'b': 'sea3', 'c': 'sea2', 'd': 'sea1', 'p': 'chorus4', 'q': 'chorus3',
             'r': 'chorus2', 'i': 'chorus0', 'k': 'leaf3', 'l': 'leaf2', 'm': 'leaf1', 'w': 'cream3'}
    art = {'open': '''
..............bbb....
............bbbccc...
...........bbcccdd...
...ppppppqqbccd......
..pqiiiiiiiqrd.......
..qqiiiiiiiqrr.......
...qqqqqqqrrr........
...abbbbbbccd........
...awbbbbbccd........
..aawbbbbbbccd.......
..awbbqbbbbccd.......
..abbbbbbqbccd.......
..abbbbbbbbccd.......
..abbqbbbbccdd.......
...abbbbbccdd........
....bbccccdd.........
......lm.............
.kk...lm...kk........
kkll..lm..kkll.......
.kllm.lm.kkllm.......
..klllmmlllmm........
''', 'bite': '''
.....................
.....................
.....................
...bbbb..............
..bbccccc............
.bbcddddccbbb........
.bc.iiiidabbbbb......
.b.iiiiiiqabbbbbc....
..iiiiiiiqpwbbbbcc...
..qiiiiiqqawbbbbcc...
..qqiiiqqrabbqbbccd..
...ppqqqr.abbbbbccd..
.....rrr...abbbbccd..
...........bbbqbccd..
...........cbbbccdd..
.............ccclm...
..............llm....
.kk..........lm.kk...
kkll.......llm.kkll..
.kllm....llmm.kkllm..
..kllllllmmmllllmm...
''', 'full': '''
.....................
.....................
.......bbbbb.........
....bbbbcccccc.......
..bbbcccccddddd......
..qpppppppqqqqr......
...qqqqqqqqrrr.......
...aabbbbbbccd.......
..awwbbbbbbbccd......
.awwbbbbbbbbbccd.....
.awbbqbbbbbqbccd.....
.abbbbbbbbbbbccd.....
.abbbbbbqbbbbccd.....
.abbqbbbbbbbcccd.....
..abbbbbbbbcccd......
...bbbccccccdd.......
.....cclmdd..........
.kk...lm...kk........
kkll..lm..kkll.......
.kllm.lm.kkllm.......
..klllmmlllmm........
'''}[state]
    c = sprite(art, tones)
    x, y, dither = c.grid()
    foot = (y - 11) / 4 > dither  # the belly turns purple towards the leaves
    for blue, purple in (('sea4', 'chorus4'), ('sea3', 'night5'), ('sea2', 'night4'), ('sea1', 'night3')):
        c.paint(foot & (c.a[..., :3] == rgb(blue)).all(-1) & c.solid, purple)
    return c.outlined()


# --------------------------------------------------------------------------------------------------------------- props
def top_hat():
    return sprite('''
..aabbbbb..
..abbbbbc..
..abbbbbc..
..abbbbbc..
..rrrrrss..
aabbbbbbbcc
''', {'a': 'stone2', 'b': 'stone1', 'c': 'stone0', 'r': 'velvet4', 's': 'velvet2'}, 'ink')


def jar(small=False):
    """A mod is a .jar. This one keeps a star in it."""
    return sprite('''
..aabc..
..bbcc..
.iiiiii.
iwjjsjji
iwjssjji
ijssssji
ijjsssji
ijjsjsji
.iiiiii.
''' if small else '''
..aaabbbcc..
..bbbbbccc..
...iiiiii...
..iwjjjjji..
.iwjjjjjjji.
.iwjjssjjji.
.iwjjssjjji.
.ijssssssji.
.ijjssssjji.
.ijjssssjji.
.ijjsjjsjji.
.iijjjjjjii.
..iiiiiiii..
''', {'a': 'gold4', 'b': 'gold3', 'c': 'gold1', 'i': 'ice1', 'w': 'white', 'j': 'sea1', 's': 'gold4'}, 'ink')


def parachute():
    """A phantom membrane, held by its corners."""
    return sprite('''
..........aaaaaaaa..........
......aaaabbbbbbbbbbcc......
....aabbbbbdbbdbbbbdbbcc....
...abbbbbbdbbbdbbbbbdbbbcc..
..abbbbbbdbbbbdbbbbbbdbbbcc.
.abbbbbbdbbbbbdbbbbbbbdbbbcc
.abbbbbbdbbbbbdbbbbbbbdbbbcc
abbbbbbdbbbbbbdbbbbbbbbdbbbc
abbccbbdbccccbdbbccccbbdccbc
bcc..cbdc....cdcc....cbdc..c
c.....dd......d......dd.....
''', {'a': 'cream3', 'b': 'cream2', 'c': 'cream1', 'd': 'cream0'}, 'ink')


def trunk(lid):
    """The trunk with the mods. lid: 0 is shut, 1 wide open. The box itself starts at row 15."""
    w = 44
    c = Canvas(w, 27)
    lift = round(9 * lid)
    if lid > .1:  # the lid stands up behind the box and shows its lining
        top = 13 - lift
        c.rect(1, top, w - 2, lift + 3, 'ink').rect(2, top + 1, w - 4, lift + 1, 'wood2')
        c.rect(4, top + 2, w - 8, max(0, lift), 'velvet2').rect(4, top + 2, w - 8, 1, 'velvet1')
        c.rect(2, top + 1, w - 4, 1, 'gold3')
        for x in range(6, w - 4, 4):
            c.rect(x, top + 3, 1, max(0, lift - 1), 'velvet3')
        c.rect(1, 13, w - 2, 3, 'ink').rect(3, 14, w - 6, 2, 'wood0')
    else:
        c.rect(0, 8, w, 7, 'ink').rect(1, 9, w - 2, 6, 'wood3').rect(2, 8, w - 4, 1, 'ink')
        c.rect(2, 9, w - 4, 1, 'wood5').rect(1, 12, w - 2, 1, 'wood2')
        for x in (3, w - 6):
            c.rect(x, 9, 3, 6, 'gold2').rect(x, 9, 1, 6, 'gold4').rect(x, 9, 3, 1, 'gold4')
    c.rect(0, 15, w, 12, 'ink').rect(1, 16, w - 2, 10, 'wood3')
    c.rect(1, 16, w - 2, 1, 'wood5').rect(1, 20, w - 2, 1, 'wood2').rect(1, 25, w - 2, 1, 'wood1')
    for x in (3, w - 6):
        c.rect(x, 16, 3, 10, 'gold2').rect(x, 16, 1, 10, 'gold4').rect(x, 25, 3, 1, 'gold0')
    c.rect(6, 17, w - 12, 9, 'ink').rect(7, 18, w - 14, 7, 'cream2')
    text(c, w // 2, 19, 'mods', 'velvet2', 'label', align='center')
    if lid <= .1:
        c.rect(w // 2 - 2, 12, 4, 5, 'ink').rect(w // 2 - 1, 12, 2, 4, 'gold3').px(w // 2 - 1, 12, 'gold4')
    return c


def mouse(pressed):
    """A computer mouse. The right button lights up when it's pressed."""
    c = Canvas(15, 21)
    body = c.ellipse_mask(7.5, 7.5, 7.5, 7.5) | c.ellipse_mask(7.5, 13.5, 7.5, 7.5)
    x, y, _ = c.grid()
    body |= (y >= 7) & (y < 14)
    lit = (15 - x + 21 - y) / 36
    c.field(lit * 1.1, ('cream0', 'cream1', 'cream2', 'cream3'), body, soft=0)
    right = body & (x >= 8) & (y < 9)
    if pressed:
        c.paint(right, 'gold3').paint(right & ~shift(right, 1, 1), 'gold4').paint(right & (x > 11), 'gold2')
    c.paint(body & (y == 9), 'haze1').paint(body & (x == 7) & (y < 9), 'haze1')
    c.rect(6, 3, 3, 4, 'haze1').rect(7, 4, 1, 2, 'velvet4' if not pressed else 'cream3')
    return c.outlined()


SPROUTS = ['''
..l..
l.l.k
lkmk.
.kmk.
''', '''
..l....
..l..l.
l.k.lk.
.lk.k..
.kkmk..
..kmk..
...mk..
''', '''
..l...l..
.lk..lk..
.lk.lk..l
l.k.lk.lk
lk.lk..k.
.k.lk.lk.
.klkmkk..
..kkmk...
...kmk...
...kmk...
''', '''
..a...a...a.
.aba.aba.aba
.abb.abb.abb
.aba.aba.aba
.abb.abb.abb
.bcb.bcb.bcb
..c...c...c.
..k...k...k.
..k.l.k.l.k.
.lk.lkk.lkk.
..lkklklkl..
''']


def wheat(stage):
    return sprite(SPROUTS[stage], {'l': 'leaf4', 'k': 'leaf3', 'm': 'leaf2', 'a': 'gold4', 'b': 'gold3',
                                   'c': 'gold2'}, 'ink')


def planter(w):
    """A box with farmland in it."""
    c = Canvas(w, 10)
    c.rect(0, 0, w, 10, 'ink').rect(1, 1, w - 2, 3, 'wood1').rect(1, 4, w - 2, 5, 'wood3')
    for x in range(2, w - 2, 5):
        c.rect(x, 1, 2, 3, 'wood0').rect(x + 2, 1, 1, 1, 'wood2')
    c.rect(1, 4, w - 2, 1, 'wood5').rect(1, 8, w - 2, 1, 'wood2')
    for x in range(8, w - 2, 9):
        c.rect(x, 5, 1, 4, 'wood2')
    return c


def score_card(s):
    c = Canvas(bold_size(s) + 6, 13)
    c.rect(0, 0, c.w, 13, 'ink').rect(1, 1, c.w - 2, 11, 'cream2')
    c.rect(1, 1, c.w - 2, 1, 'white').rect(1, 1, 1, 11, 'cream3').rect(1, 11, c.w - 2, 1, 'cream1')
    bold(c, 3, 3, s, 'velvet3')
    return c


def switch(on):
    """on: 0..1, where the knob is."""
    c = Canvas(20, 10)
    c.rect(1, 0, 18, 10, 'ink').rect(0, 1, 20, 8, 'ink')
    tones = ('leaf2', 'leaf3', 'leaf1') if on > .5 else ('velvet1', 'velvet2', 'velvet0')
    c.rect(1, 2, 18, 6, tones[0]).rect(2, 1, 16, 8, tones[0]).rect(2, 7, 16, 2, tones[1]).rect(2, 1, 16, 1, tones[2])
    x = 1 + round(10 * on)
    c.rect(x, 1, 8, 8, 'ink').rect(x, 1, 8, 8, 'cream1').rect(x, 1, 7, 7, 'cream2').rect(x + 1, 1, 5, 1, 'white')
    c.rect(x, 1, 1, 1, tones[0]).rect(x + 7, 8, 1, 1, tones[0]).rect(x + 7, 1, 1, 1, tones[0])
    c.rect(x, 8, 1, 1, tones[0]).rect(x + 8 if on < .5 else x - 1, 1, 1, 8, 'ink')
    return c


def anvil():
    return sprite('''
.aaaaaaaaaaaaaaaaaaaaa..
abbbbbbbbbbbbbbbbbbbbccc
.bbbbbbbbbbbbbbbbbbcccd.
....cccccccccccccddd....
........bccccdd.........
.......bbcccccdd........
.....abbbbbbbcccdd......
....bbbbbbbbbccccddd....
....cccccccccccddddd....
''', {'a': 'stone4', 'b': 'stone3', 'c': 'stone2', 'd': 'stone1'}, 'ink')


def bug(step):
    """A silverfish. step: 0 or 1, for the legs."""
    legs = ('..k..k..k..k....', '.k..k..k..k.....')[step]
    return sprite(f'''
.............a..a
..............aa.
....aab...baab...
..aaabcaabcaabbb.
.aabbcabbcabbbkbb
abbbcbbbcbbbbkbb.
cccccccccccccccc.
{legs}
''', {'a': 'white', 'b': 'stone4', 'c': 'stone3', 'k': 'ink'}, 'ink')


def slimeball():
    return sprite('''
.abbb.
awbbbc
abbbbc
bbbbcc
.bccc.
''', {'w': 'cream3', 'a': 'leaf4', 'b': 'leaf3', 'c': 'leaf2'}, 'ink')


def question(style='velvet'):
    return wordmark('?', style, 1, depth=1, drop=1)


# -------------------------------------------------------------------------------------------------------- the big show
def squashed(c, by):
    """A performer that lands (by above 0) or stretches (below 0), still standing on its feet."""
    by = round(by)
    if not by:
        return c
    ys = np.minimum((np.arange(c.h - by) + .5) * c.h / (c.h - by), c.h - 1).astype(int)
    xs = np.minimum((np.arange(c.w + by) + .5) * c.w / (c.w + by), c.w - 1).astype(int)
    return Canvas.of(c.a[ys][:, xs])


def leaning(c, by):
    """Shifts the head sideways by some pixels, while the feet stay where they are."""
    out = Canvas(c.w + 2 * abs(math.ceil(by)) + 2, c.h)
    for y in range(c.h):
        dx = round(by * (1 - (y + 1) / c.h) ** 1.3)
        out.a[y, (out.w - c.w) // 2 + dx:][:c.w] = c.a[y]
    return out


def dimmed(c, steps):
    """Someone who waits in the half-dark, some tones down."""
    if steps <= 0:
        return c
    out = c.copy().light(-steps, soft=0)
    for i, tone in enumerate(IRON):  # its own ramp, which the kit doesn't know
        out.paint((c.a[..., :3] == rgb(tone)).all(-1) & c.solid, IRON[max(0, i - steps)])
    return out


def hops(k, x0, x1, n, high):
    """(x, height above the floor, squash) of someone who hops from x0 to x1 in n jumps while k goes from 0 to 1."""
    if not 0 < k < 1:
        return (x0 if k <= 0 else x1), 0, 0
    jump, part = divmod(k * n, 1)
    air = min(1, max(0, (part - .12) / .76))
    x = x0 + (x1 - x0) * (jump + ease_in_out(air) * .4 + air * .6) / n
    return x, 4 * high * air * (1 - air), 2 if part < .12 or part > .9 else 0


class Header:
    """One strip. split: where the velvet gives way to the stage. spots: (x, radius) of the lights.

    dark: (from, to) without footlights, for props with something written on them. wings: width of the curtain on the
    right, and sway: how much it moves.
    """

    def __init__(self, title, split=None, fade=44, tones=NIGHT, spots=((300, 26),), wings=18, dark=(0, 0), sway=.6,
                 seed=1):
        words = title.split(' ')
        self.title, self.style = title, ['cream'] * (len(words) - 1) + ['gold']
        self.end = 9 + self.name(None).w
        self.split = split or self.end
        self.fade, self.tones, self.spots, self.wings = fade, tones, spots, wings
        self.dark, self.sway, self.seed = dark, sway, seed

    def name(self, shine):
        return wordmark(self.title, self.style, 2, depth=2, drop=2, gap=0, shine=shine)

    @functools.lru_cache(maxsize=None)
    def _set(self, powers):
        c = Canvas(W, H, 'ink')
        middle = self.spots[0][0] if len(self.spots) == 1 else sum(x for x, _ in self.spots) / len(self.spots)
        backdrop(c, 0, 0, W, FLOOR, 0, self.tones, center=(middle, FLOOR), seed=self.seed)
        floor(c, 0, FLOOR, W, H - FLOOR - 1, 4, center=middle, seed=self.seed + 4)
        y = c.grid()[1]
        for (x, r), power in zip(self.spots, powers):
            spotlight(c, x, -10, x, MARK - 1, r, 0, power, dust=0, source=4, squash=.2, shimmer=0, mask=y < FRONT)
        return c

    def back(self, *powers):
        """The empty stage. powers: how bright every light is, in steps of a tenth."""
        return self._set(tuple(round(p, 1) for p in powers) or (1.0,) * len(self.spots)).copy()

    @functools.lru_cache(maxsize=None)
    def _velvet(self):
        c = Canvas(W, H)
        curtain(c, 0, -12, W + 8, H + 15, 0, tones=('ink', 'velvet0', 'velvet0', 'velvet1', 'velvet1', 'velvet2'),
                folds=27, sway=0, fringe=0, trim=False, seed=self.seed)
        x, y, dither = c.grid()
        c.light(-np.clip(1.3 - y / 5, 0, 1) - np.clip((y - 30) / 9, 0, 1) * .8, soft=.6)
        gone = np.clip((x + .5 - self.split) / self.fade, 0, 1)
        return c.paint(gone > dither, None)

    def veil(self, c, t):
        """What hangs in front of the stage: the curtain at the side, the lights along the edge and the velvet."""
        for x in range(W - 28, 0, -28):
            if not self.dark[0] < x + 14 < self.dark[1]:
                footlights(c, x, FRONT + 1, 28, 1, 0, .8, reach=5, small=True, seed=x)
        if self.wings:
            curtain(c, W - self.wings, 0, self.wings, FRONT, t, 'right', 3, self.sway, .62, waist=.5, fringe=2, seed=4)
        return c.blit(self._velvet(), 0, 0)

    def front(self, c, t, shine=None, veil=True):
        """The veil, unless it's already there, and the title."""
        if veil:
            self.veil(c, t)
        c.blit(self.name(shine), 8, 6)
        c.frame(0, 0, W, H, 'ink')
        c.rect(1, 1, W - 2, 1, 'gold1')  # a gilded rail along the top
        for x in range(3, W - 2, 4):
            c.px(x, 1, 'gold3')
        return c.round_corners(2)


def glint(t, start=0.0, end=.22):
    k = span(t, start, end)
    return k if 0 < k < 1 else None


def stand(c, who, x, lift=0.0, squash=0, foot=MARK, r=None):
    """Puts a performer on the boards, with its shadow."""
    shadow(c, x, foot, r or who.w * .42, lift)
    return c.center(squashed(who, squash), x, foot + 1 - lift)


def there_and_back(t, a, b, c, d):
    """0, up to 1 between a and b, back to 0 between c and d."""
    return span(t, a, b, ease_in_out) * (1 - span(t, c, d, ease_in_out))


def loop(n, start=0.0):
    """The places in the loop, beginning at start: the first frame is what people see before the GIF has loaded."""
    return [(start + i / n) % 1 for i in range(n)]


# ---------------------------------------------------------------------------------------------------------------- acts
def about():
    """The forgotten items wait in the dark. One of them steps into the light and takes a bow."""
    h = Header('About', 132, spots=((318, 30),))
    waiting = [(188, nautilus(), 0), (217, egg(), .3), (247, clock(), .6), (272, torchflower(), .8)]
    star, hat = potato(), top_hat()
    for t in loop(60):
        c = h.back()
        cheer = span(t, .14, .16) * (1 - span(t, .4, .42))
        for x, who, beat in waiting:
            stand(c, dimmed(who, 1), x, 2 * cheer * pulse(t, 14, beat), foot=MARK - 3)
        out, back = span(t, .5, .68), span(t, .78, .97)
        x, lift, squash = hops(out, 318, 402, 4, 5) if t < .73 else hops(back, 402, 318, 4, 5)
        bow = there_and_back(t, .06, .16, .30, .40)
        stand(c, leaning(squashed(star, bow), -6 * bow), x, lift, squash, r=10)
        # The hat sits on the potato, and comes off for the bow.
        c.blit(hat, x - 1 - 25 * bow, MARK - 29 - lift + squash - 3 * math.sin(math.pi * bow) + 12 * bow)
        for i, (sx, sy) in enumerate(((290, 10), (345, 13), (297, 24), (339, 5))):
            sparkle(c, sx, sy, math.sin(math.pi * span(t, .15 + .05 * i, .29 + .05 * i)))
        yield h.front(c, t, glint(t, .84, 1))


def talents():
    """Everyone gets a turn in the light."""
    h = Header('The talents', 196, fade=30, spots=((292, 25),), tones=PLUM, sway=0)
    cast = [potato(), clock(), egg(), nautilus(), torchflower(), heavy_core(), spyglass()]
    pitch, n, beat = 34, len(cast), 9
    for t in loop(n * beat):
        now = int(t * n + 1e-6)
        frame = round(t * n * beat) - now * beat
        air = (0, .22, .5, .78, 1)[min(frame, 4)]  # four frames in the air, then everyone looks at the star
        c = h.back()
        for i, who in enumerate(cast):
            slot = (i - now + 3) % n - 3  # slot 0 is the light
            for place in (slot, slot + n):
                x = 292 + (place - air) * pitch
                if 160 < x < 420:
                    lit = abs(x - 292) < 20
                    star = place == 1
                    stand(c, dimmed(who, 0 if lit else 1), x, (11 if star else 7) * 4 * air * (1 - air) * .9,
                          2 if star and frame == 4 else 0)
        for sx, sy, d in ((273, 11, 0), (312, 8, .15), (308, 21, .3)):
            sparkle(c, sx, sy, math.sin(math.pi * span(frame / beat, .45 + d * .6, .85 + d * .5)))
        yield h.front(c, t, glint(t, 0, .16))


def how_it_works():
    """A right-click with a clock, and the wheat shoots up."""
    h = Header('How it works', 184, spots=((330, 40),), tones=TEAL)
    box = planter(52)
    for t in loop(60):
        c = h.back()
        click = .1 < t < .2
        for tone, thick in (('ink', 3), ('stone3', 1)):  # the cable runs off behind the velvet
            for i in range(26):
                sag = 3 * math.sin(i / 25 * math.pi) - 6 * (i / 25) ** 2
                c.rect(251 - i, 12 - thick // 2 - sag, 1, thick, tone)
        stand(c, mouse(click), 252, 0, 1 if click else 0)
        k = span(t, .1, .25)
        if 0 < k < 1:
            for angle in (-60, -25, 10):
                dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
                near, far = 5 + 6 * k, 8 + 7 * k
                c.line(259 + dx * near, 15 + dy * near, 259 + dx * far, 15 + dy * far, 'gold4')
        rush = span(t, .16, .56, ease_in_out)
        stand(c, clock(.12 + rush * 3), 284, 5 * math.sin(math.pi * span(t, .14, .26)))
        shadow(c, 338, MARK, 27)
        for i in range(3):
            x, births = 321 + 17 * i, [.2 + .03 * i + .1 * s for s in range(3)]
            stage = sum(t >= at for at in births) if t < .9 else 0
            age = t - births[stage - 1] if stage else 1
            c.center(squashed(wheat(stage), 2 if age < .02 else -1 if age < .05 else 0), x, MARK - 7)
            for s, at in enumerate(births):
                burst(c, t, x, 17 - 3 * s, ('leaf3', 'leaf4', 'cream3'), 5, 10, at, at + .1, 2, i * 5 + s, (10, 170))
            burst(c, t, x, 16, ('gold1', 'gold3', 'gold4'), 7, 11, .9, 1.0, 9, i + 3, (20, 160))  # harvest
        c.blit(box, 312, MARK - 8)
        yield h.front(c, t, glint(t, .62, .84))


def installation():
    """A mod floats down on a phantom membrane, into the trunk with the mods."""
    h = Header('Installation', 178, spots=((322, 34),), dark=(300, 344))
    mod, chute = jar(True), parachute()
    base = MARK - 24
    for t in loop(64, .24):
        c = h.back()
        lid = 1 - span(t, .50, .56, ease_in) + span(t, .84, .90, ease_out)
        bump = 2 * math.sin(math.pi * span(t, .55, .65))
        box = trunk(lid)
        shadow(c, 322, MARK, 24)
        glide = span(t, 0, .42)
        x = 196 + 126 * (1 - (1 - glide) ** 1.7)
        y = -6 + 6 * glide ** 2 + 1.5 * wave(glide, 2) * (1 - glide)
        c.blit(box, 300, base - bump, mask=box.grid()[1] < 15)
        drop = span(t, .42, .50)
        if t < .50:
            jy = y + 14 + 14 * ease_in(drop)
            if not drop:
                for side in (-1, 1):
                    c.line(x + side * 8, y + 11, x + side * 3, jy + 1, 'cream1')
            c.center(mod, x, jy + 11, mask=mod.grid()[1] + math.floor(jy) < base + 16)
        up = span(t, .42, .64)
        if up < 1:
            c.center(chute, x + 44 * up * up, y + 13 - 32 * ease_in(up) - 2 * math.sin(math.pi * up))
        if lid > .1:
            c.blit(box, 300, base - bump, mask=box.grid()[1] >= 15)
        else:
            c.blit(box, 300, base - bump)
        for i, (sx, sy) in enumerate(((293, 14), (351, 11), (322, 6), (356, 24), (288, 25))):
            sparkle(c, sx, sy, math.sin(math.pi * span(t, .56 + .02 * i, .70 + .02 * i)))
        for foot, angles, seed in ((300, (150, 185), 5), (344, (-5, 30), 6)):
            burst(c, t, foot, MARK, ('haze0', 'haze1', 'haze2'), 5, 10, .55, .68, 0, seed, angles)
        yield h.front(c, t, glint(t, .62, .84))


def versions():
    """The jury holds up its score cards: three versions, three times yes."""
    h = Header('Supported versions', fade=22, spots=((340, 40),), wings=0, tones=PLUM)
    jury = [(303, egg(), score_card('1.20.1')), (340, clock(), score_card('1.21.1')),
            (376, nautilus(), score_card('26.x'))]
    for t in loop(56):
        c = h.veil(h.back(), t)
        for i, (x, who, card) in enumerate(jury):
            down = span(t, .46 + .015 * i, .52 + .015 * i, ease_in)
            up = span(t, .60 + .09 * i, .68 + .09 * i, ease_back)
            height = 1 - down + up
            jump = math.sin(math.pi * span(t, .60 + .09 * i, .70 + .09 * i))
            c.center(who, x - 2, 35 - 2 * jump)
            cy = 28 - 24 * height
            c.rect(x + 9, cy + 11, 3, 26, 'ink').rect(x + 10, cy + 11, 1, 26, 'wood4')
            c.center(card, x, cy + 13)
        # Their table
        c.rect(282, 27, 118, 13, 'ink').rect(283, 28, 117, 2, 'wood4').rect(283, 28, 117, 1, 'wood5')
        c.rect(284, 31, 116, 8, 'velvet2')
        x, y, _ = c.grid()
        cloth = (x >= 284) & (y >= 31) & (y < 39)
        c.paint(cloth & (x % 9 < 3), 'velvet3').paint(cloth & (x % 9 == 7), 'velvet1')
        c.paint(cloth & (y == 31), 'gold3').paint(cloth & (y == 32) & (x % 2 == 0), 'gold2')
        for i, (sx, sy) in enumerate(((284, 9), (321, 5), (357, 12), (394, 6))):
            sparkle(c, sx, sy, math.sin(math.pi * span(t, .84 + .03 * i, .96 + .01 * i)))
        yield h.front(c, t, glint(t, .1, .36), veil=False)


def settings():
    """Every talent has a switch."""
    spots = ((232, 20), (288, 20), (344, 20))
    h = Header('Settings', 142, spots=spots, tones=TEAL)
    cast = [nautilus(), egg(), torchflower()]
    windows = [(.06, .36), (.30, .60), (.52, .78)]
    for t in loop(60):
        on = [1 - span(t, a, a + .05) + span(t, b, b + .05) for a, b in windows]
        power = [1 if k > .7 else .5 if k > .5 else 0 for k in on]
        c = h.back(*power)
        for i, ((x, _), who, k) in enumerate(zip(spots, cast, on)):
            a, b = windows[i]
            shadow(c, x, 35, 17)
            c.rect(x - 14, 24, 28, 12, 'ink').rect(x - 13, 25, 26, 10, 'wood2').rect(x - 13, 25, 26, 1, 'wood5')
            c.rect(x - 13, 34, 26, 1, 'wood1')
            if not power[i]:
                c.light(-1, box_mask(c, x - 14, 24, 28, 12), soft=0)
            c.blit(switch(k), x - 10, 26)
            hop = 2 * math.sin(math.pi * span(t, b + .04, b + .14))
            c.center(dimmed(who, 0 if power[i] == 1 else 1 if power[i] else 2), x, 25 - hop)
            for d, sx, sy in ((0, -16, 8), (.03, 16, 5), (.06, 15, 17)):
                sparkle(c, x + sx, sy, math.sin(math.pi * span(t, b + .05 + d, b + .15 + d)))
        yield h.front(c, t, glint(t, .10, .30))


def box_mask(c, x, y, w, h):
    gx, gy, _ = c.grid()
    return (gx >= x) & (gx < x + w) & (gy >= y) & (gy < y + h)


def faq():
    """Which shell is the answer under?"""
    h = Header('FAQ', 120, spots=((268, 46),), tones=PLUM)
    shell, mark = shulker_shell(), question()
    slots = [232, 268, 304]
    swaps = [(0, 1), (1, 2), (0, 1), (1, 2), (0, 1), (1, 2)]  # after six swaps everyone is back
    start, each = .34, .095
    for t in loop(72):
        c = h.back()
        where = [0, 1, 2]
        pos = {}
        for i, (a, b) in enumerate(swaps):
            k = span(t, start + each * i, start + each * (i + .86), ease_in_out)
            if k >= 1:
                where[a], where[b] = where[b], where[a]
            elif k > 0:
                x0, x1 = slots[a], slots[b]
                arc = math.sin(math.pi * k)
                pos[where[a]] = (x0 + (x1 - x0) * k, -3 * arc)
                pos[where[b]] = (x1 + (x0 - x1) * k, 4 * arc)
                break
        for i, who in enumerate(where):
            pos.setdefault(who, (slots[i], 0))
        shown = 1 - span(t, .24, .30, ease_in_out) + span(t, .93, .99, ease_back)
        for who, (x, away) in sorted(pos.items(), key=lambda p: -p[1][1]):  # the one at the back first
            if who == 1 and shown > 0:
                c.center(mark, x + .5, MARK + 2 - (1 + wave(t, 8)) * shown)
            stand(c, shell, x, 14 * shown if who == 1 else 0, foot=MARK - away * (.6 if away > 0 else 1))
        for i, (sx, sy) in enumerate(((250, 20), (286, 17), (254, 8), (284, 6))):
            sparkle(c, sx, sy, math.sin(math.pi * span(t, .02 + .04 * i, .14 + .04 * i)))
        yield h.front(c, t, glint(t, .1, .26))


LUMPS = ['''
...aa...
..awwa..
.awwwwb.
abbbbbbb
''', '''
...aaaa...
..awwwab..
.awwwwwab.
.abwwwabb.
..bbbbbb..
''', '''
...aaab...
...abbb...
..awwwab..
.awwwwwab.
.awwwwwab.
.awwwwabb.
.abwwabbb.
..bbbbbb..
''']


def building():
    """The heavy core is a good hammer. Three blows, and a mod is done."""
    h = Header('Building from source', fade=26, spots=((345, 26),), wings=14)
    block, hammer, made = anvil(), hammer_core(), jar()
    lumps = [sprite(rows, {'w': 'cream3', 'a': 'gold4', 'b': 'velvet5'}, 'ink') for rows in LUMPS]
    start, n = .14, 64
    blows = [start + frame / n for frame in (4, 14, 24)]  # right on a frame, so that every blow is seen to land
    foot = MARK + 1
    top = foot - block.h + 2  # the row on which the work rests
    for t in loop(n, start):
        c = h.back()
        stand(c, block, 345, foot=foot, r=12)
        hits = sum(t >= b for b in blows)
        work = lumps[hits] if hits < 3 else made
        flat = 2 if any(b <= t < b + .03 for b in blows) else 0
        jump = 4 * math.sin(math.pi * span(t, .62, .72))
        leave = span(t, .80, .93)
        if t < .80:
            c.center(squashed(work, flat), 345, top - jump)
        elif leave < 1:  # off it goes, down from the anvil and out behind the curtain
            x, lift, squash = hops(leave, 345, 404, 2, 7)
            floor_y = top + (foot + 1 - top) * span(leave, .1, .5)
            c.center(squashed(work, squash), x, floor_y - lift)
        if t > .92:  # the next one drops in from above
            c.center(lumps[0], 345, top - 32 * (1 - ease_bounce(span(t, .92, 1))))
        swing = 1.0
        for b in blows:
            if b - .07 <= t < b:
                swing = 1 - ease_in((t - b + .07) / .07)
            elif b <= t < b + .10:
                swing = ease_out(max(0, t - b - .02) / .08)
        away = 1 - span(t, .02, .12, ease_out) + span(t, .59, .67, ease_in)
        y = top - work.h + flat - 9 * swing - 24 * away + (1 if t < blows[2] else 0)
        if away < 1:
            c.rect(344, -1, 3, max(0, y - hammer.h + 2), 'ink').rect(345, -1, 1, max(0, y - hammer.h + 2), 'wood4')
            c.center(hammer, 345.5, y)
        for i, b in enumerate(blows):
            burst(c, t, 345, top - 5, ('velvet4', 'gold2', 'gold3', 'gold4', 'cream3'), 16, 30, b, b + .13, 10, i + 1,
                  (-10, 190))
        for i, (sx, sy) in enumerate(((330, 9), (361, 7), (358, 19))):
            sparkle(c, sx, sy, math.sin(math.pi * span(t, .63 + .03 * i, .76 + .03 * i)))
        yield h.front(c, t, glint(t, .72, .94))


def support():
    """The pitcher plant takes care of bugs."""
    h = Header('Support', 138, spots=((306, 34),))
    plants = {s: pitcher(s) for s in ('open', 'bite', 'full')}
    slime = slimeball()
    for t in loop(64, .12):
        c = h.back()
        bite, gulp, burp, shut = .38, .455, .74, .79
        state = 'bite' if bite <= t < gulp else 'full' if gulp <= t < shut else 'open'
        squash = 0
        if .33 <= t < bite:
            squash = -1
        elif gulp <= t < .60:
            squash = round(1.5 * wave(t - gulp, 14))
        elif .69 <= t < burp:
            squash = 2
        elif burp <= t < shut:
            squash = -2
        shadow(c, 306, MARK, 11)
        c.center(squashed(plants[state], squash), 306, MARK + 1)
        # The bug sets out while the last one is still being digested. That way it's there when the loop starts.
        walk = (t + .30) % 1 / .70
        if t < gulp - .015 or t > .70:
            snap = span(t, bite + .02, gulp - .015, ease_in) if t < gulp else 0
            crawler = bug(int(t * 64) // 2 % 2)
            stand(c, crawler, 158 + 130 * min(1, walk) + 12 * snap, 10 * snap, r=6)
        # Two slimeballs is what is left of it.
        k = span(t, burp + .01, .93)
        for reach, high in ((34, 9), (52, 13)):
            if 0 < k < 1:  # one arc out of its mouth, and a small bounce
                air = min(1, k / .55)
                lift = min(24, 21 * (1 - air) + 3.2 * high * air * (1 - air)) if air < 1 else 20 * (k - .55) * (1 - k)
                stand(c, slime, 304 + reach * (.25 + .75 * ease_out(k)), lift, r=3)
            elif k == 1:
                c.center(slime, 304 + reach, MARK + 1, alpha=1 - span(t, .94, 1))
        sparkle(c, 326, 9, math.sin(math.pi * span(t, .54, .68)))
        sparkle(c, 285, 13, math.sin(math.pi * span(t, .58, .72)))
        yield h.front(c, t, glint(t, .1, .3))


ACTS = {'about': about, 'talents': talents, 'how-it-works': how_it_works, 'installation': installation,
        'versions': versions, 'settings': settings, 'faq': faq, 'building': building, 'support': support}


def render(out):
    for name, act in ACTS.items():
        save_gif(out / 'headers' / f'{name}.gif', act(), 4, 80)
