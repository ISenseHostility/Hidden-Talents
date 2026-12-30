"""The closing picture: the last performer has fallen asleep, and the curtain closes. It keeps snoring behind it.

One art pixel is four pixels in the GIF: 400x60 becomes 1600x240.
"""
import functools
import math

import numpy as np

from kit import Canvas, ease_in_out, loop, save_gif, shift, span, sprite, text, wave, wordmark
from stage import backdrop, curtain, floor, footlights, shadow, spotlight, valance

W, H = 400, 60
LEFT, CX, SIDE = 230, 333, 50  # where the curtain begins, the middle of the stage, and how far it opens
FLOOR, FRONT, MARK = 37, 53, 49
VELVET = 238  # where the dark velvet starts to give way

CAP = '''
..........bbbb.......
.......aabbbbbcc.....
.....aabbbsbbbbcc....
....abbbbssbbbbbcc...
...abbbccbbbbbbbbcc..
..abbcc.cbbbbbbsbbc..
.abbc...cbbsbbbssbcc.
.abc....cbssbbbbbbbc.
.pp.....cbbbbbbbbbbcc
ppgg..aaaaaaaaaaaaadd
pggg..aaaaaaaaaaaaddd
.gg....ddddddddddddd.
'''
BED = 64


def potato(breath):
    """The poisonous potato, tucked in. breath: 0..1, how full of air it is."""
    c = Canvas(BED, 36)
    x, y, _ = c.grid()
    up = 2 * breath
    # The bed: headboard and mattress
    c.rect(0, 7, 5, 29, 'ink').rect(1, 8, 3, 27, 'wood3').rect(1, 8, 1, 27, 'wood5').rect(3, 8, 1, 27, 'wood2')
    c.rect(0, 4, 5, 4, 'ink').rect(1, 5, 3, 2, 'gold3').px(1, 5, 'gold4').px(3, 6, 'gold1')
    c.rect(4, 23, BED - 8, 7, 'ink').rect(4, 24, BED - 8, 5, 'cream1').rect(4, 24, BED - 8, 2, 'cream2')
    pillow = c.ellipse_mask(12, 21, 8.5, 5.4)
    c.paint(outline(pillow), 'ink')
    c.paint(pillow, 'cream2').paint(pillow & (y < 18), 'cream3').paint(pillow & (y > 22), 'cream1')
    # It lies on its back, and most of it is under the blanket.
    skin = c.ellipse_mask(24, 17.6 - up * .3, 12.5, 9 + up * .3) | c.ellipse_mask(37, 18.6 - up * .4, 15, 8 + up * .4)
    lit = ((22 - x) * .8 + (13 - y) * 1.5) / 28 + .62
    c.paint(outline(skin), 'ink').field(lit, ('wood3', 'wood4', 'wood5', 'cream2', 'cream3'), skin, soft=0)
    under = np.where(x > 19, ~shift(skin, 0, -1), ~shift(skin, 1, -1) & (y > 20))
    c.paint(skin & under, 'leaf2')
    rise = round(up * .7)
    for px, py in ((14, 21), (32, 11), (31, 21)):
        c.px(px, py - rise, 'wood2').px(px, py + 1 - rise, 'cream2')
    for px, py, r in ((34, 13, 3.4), (11.5, 20, 2.1)):  # poisonous, but only a little
        c.paint(c.ellipse_mask(px, py - rise, r) & skin, 'leaf4').paint(c.ellipse_mask(px, py - rise, r * .66) & skin, 'leaf3')
        c.paint(c.ellipse_mask(px, py - rise, r * .3) & skin, 'leaf1')
    for ex in (16, 26):  # fast asleep
        ey = 16 - rise
        c.px(ex - 1, ey, 'ink').rect(ex, ey + 1, 3, 1, 'ink').px(ex + 3, ey, 'ink')
        c.rect(ex - 2 if ex < 20 else ex + 2, ey + 3, 3, 1, 'velvet5')
    if breath > .4:
        c.rect(22, 20 - rise, 4, 3, 'wood2').rect(23, 20 - rise, 2, 2, 'wood0')
    else:
        c.rect(22, 21 - rise, 3, 1, 'wood1')
    # The blanket, with the sheet turned down over its edge
    top = 18.6 - up * .4 - (9 + up * .4) * np.sqrt(np.clip(1 - ((x + .5 - 37) / 17) ** 2, 0, 1))
    top = np.minimum(np.where(x > 45, top + np.clip((x - 45) / 14, 0, 1) * 1.5, top), 20 - (x % 7 == 3))
    start = 37 - np.round((y - 8) * .16)
    cover = (x >= start) & (x < BED - 5) & (y + .5 >= top) & (y < 29)
    c.paint(outline(cover), 'ink')
    waves = np.sin((x - y * .6) * .7)
    c.field(np.clip(.80 - (y - top) / 24 + waves * .13, 0, 1), ('sea0', 'sea1', 'sea2'), cover, soft=.3)
    row, across = (y + rise) // 4, x + ((y + rise) // 4 % 2) * 4
    c.paint(cover & (y > top + 2) & ((y + rise) % 4 == 1) & (across % 8 == 2) & (row > 2), 'gold3')
    hem = cover & (x < start + 4)
    c.paint(hem, 'cream2').paint(hem & (x == start), 'cream3').paint(hem & (x == start + 3), 'cream0')
    # The footboard and the rail
    n = BED - 5
    c.rect(n, 13, 5, 23, 'ink').rect(n + 1, 14, 3, 21, 'wood3').rect(n + 1, 14, 1, 21, 'wood5')
    c.rect(n + 3, 14, 1, 21, 'wood2').rect(n, 10, 5, 4, 'ink').rect(n + 1, 11, 3, 2, 'gold3').px(n + 1, 11, 'gold4')
    c.px(n + 3, 12, 'gold1').rect(4, 29, BED - 8, 5, 'ink').rect(4, 30, BED - 8, 3, 'wood3')
    c.rect(4, 30, BED - 8, 1, 'wood4').rect(4, 32, BED - 8, 1, 'wood2')
    cap = sprite(CAP, {'a': 'chorus4', 'b': 'chorus3', 'c': 'chorus2', 'd': 'chorus3', 's': 'gold4', 'p': 'gold4',
                       'g': 'gold3'}, 'ink')
    c.blit(cap, 7, 1 - rise)
    return c


def outline(mask):
    return mask | shift(mask, 1, 0) | shift(mask, -1, 0) | shift(mask, 0, -1) | shift(mask, 0, 1)


def rose(flip=False):
    s = sprite('''
.ab......
abcb..l..
bcbcmmmkm
.cc...l..
''', {'a': 'velvet5', 'b': 'velvet4', 'c': 'velvet2', 'm': 'leaf2', 'k': 'leaf1', 'l': 'leaf3'}, 'ink')
    return s.flipped() if flip else s


@functools.lru_cache(maxsize=None)
def stage(power):
    c = Canvas(W, H, 'ink')
    backdrop(c, 0, 0, W, FLOOR, 0, center=(CX, FLOOR), seed=3)
    floor(c, 0, FLOOR, W, H - FLOOR, 5, center=CX, seed=5)
    spotlight(c, CX, -12, CX, MARK - 2, 44, 0, power, dust=0, source=9, squash=.22, shimmer=0,
              mask=c.grid()[1] < FRONT)
    shadow(c, CX, MARK, 30)
    c.blit(rose(), 284, 46).blit(rose(True), 370, 45)
    return c


@functools.lru_cache(maxsize=None)
def velvet():
    c = Canvas(W, H)
    curtain(c, 0, -12, W + 8, H + 15, 0, tones=('ink', 'velvet0', 'velvet0', 'velvet1', 'velvet1', 'velvet2'), folds=27,
            sway=0, fringe=0, trim=False, seed=1)
    x, y, dither = c.grid()
    c.light(-np.clip(1.3 - y / 6, 0, 1) - np.clip((y - 46) / 12, 0, 1) * .9, soft=.6)
    return c.paint(np.clip((x + .5 - VELVET) / 34, 0, 1) > dither, None)


Z = {2: '####\n..#.\n.#..\n####', 3: '#####\n...##\n..##.\n.##..\n##...\n#####',
     4: '#######\n#######\n....##.\n...##..\n..##...\n.##....\n#######\n#######'}


def snore(c, t, cycles):
    """Three Zs on their way up, each bigger than the last. cycles: how many of them go up per loop."""
    for i in range(3):
        k = (t * cycles + i / 3) % 1
        if k < .04:
            continue
        size = 2 if k < .3 else 3 if k < .62 else 4
        z = sprite(Z[size], {'#': 'cream3' if k < .8 else 'cream1'}, 'ink')
        x = CX + 8 + 24 * k + 3 * wave(k, 1)
        c.blit(z, x - z.w / 2, 20 - 17 * k - z.h / 2, alpha=1 if k < .86 else (1 - k) / .14)


def render(out):
    n = 96
    line = 'Never throw away a poisonous potato again.'
    beds = {b / 4: potato(b / 4) for b in range(5)}
    frames = []
    for t in loop(n):
        shut = span(t, .46, .60, ease_in_out) - span(t, .80, .94, ease_in_out)
        dim = span(t, .38, .46) - span(t, .90, .98)
        c = stage(round(1 - .6 * dim, 1)).copy()
        breath = .5 - .5 * math.cos(math.tau * t * 4)
        c.blit(beds[round(breath * 4) / 4], CX - BED // 2, MARK - 35)
        footlights(c, CX - 126, FRONT + 1, 196, 7, 0, .8, reach=6, small=True)
        left, right = SIDE + (CX + 1 - LEFT - SIDE) * shut, W - LEFT - SIDE - 104 + (W - CX - 16) * shut
        hem, sway = FRONT - 1, math.floor(t * n / 2) * 2 / n  # the cloth moves on every other frame
        curtain(c, LEFT, 0, left, hem, sway * 2 % 1, 'left', 9, .8, seed=1)
        curtain(c, W - round(right), 0, right, hem, (sway * 2 + .5) % 1, 'right', 6, .8, seed=2)
        valance(c, LEFT - 16, 0, W - LEFT + 16, 12, sway, 4, seed=4, sway=.8)
        snore(c, t, 4)
        c.blit(velvet(), 0, 0)
        shine = span(t, .56, .72)
        c.blit(wordmark("That's the show!", 'cream cream gold', 2, depth=2, drop=2, gap=0, shine=shine), 11, 7)
        text(c, 14, 41, line, 'cream2', outline='ink', shadow='ink')
        c.frame(0, 0, W, H, 'ink').rect(1, 1, W - 2, 1, 'gold1')
        for x in range(3, W - 2, 4):
            c.px(x, 1, 'gold3')
        frames.append(c.round_corners(2))
    save_gif(out / 'footer.gif', frames, 4, 100)
