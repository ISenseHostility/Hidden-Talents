"""The badges at the top of the README: theatre tickets for the loaders, the versions and the links. The stub shows a
small picture of its own, not a company logo.

One art pixel is four pixels in the GIF. The README shows them at half size, 40 pixels high.
"""
import math

import numpy as np

from kit import Canvas, burst, ease_in, ease_out, loop, save_gif, shift, span, sprite, text, text_size, wave

H = 20

# Letters of 7 pixels with stems of 2, because the names have to be readable at half size. The rows below the seventh
# hang under the line.
BOLD = {
    'F': '######/##..../##..../#####./##..../##..../##....',
    'N': '##..##/###.##/######/##.###/##..##/##..##/##..##',
    'C': '.#####/##..../##..../##..../##..../##..../.#####',
    'G': '.#####/##..../##..../##.###/##..##/##..##/.#####',
    'H': '##..##/##..##/##..##/######/##..##/##..##/##..##',
    'a': '//.###./...##/.####/##.##/.####',
    'b': '##.../##.../####./##.##/##.##/##.##/####.',
    'c': '//.####/##.../##.../##.../.####',
    'e': '//.###./##.##/#####/##.../.####',
    'g': '//.####/##.##/##.##/##.##/.####/...##/####.',
    'i': '##/../##/##/##/##/##',
    'o': '//.###./##.##/##.##/##.##/.###.',
    'r': '//##.##/####./##.../##.../##...',
    's': '//.####/##.../.###./...##/####.',
    't': '.##./.##./####/.##./.##./.##./..##',
    'u': '//##.##/##.##/##.##/##.##/.####',
    'x': '//##.##/##.##/.###./##.##/##.##',
    '0': '.####./##..##/##..##/##..##/##..##/##..##/.####.',
    '1': '.##./###./.##./.##./.##./.##./####',
    '2': '.####./##..##/....##/..###./.##.../##..../######',
    '6': '.####./##..../##..../#####./##..##/##..##/.####.',
    '.': '/////##/##',
    '|': '...#/...#/..#./..#./.#../.#../#...',  # the slash, as '/' parts the rows here
    ' ': '.',
}


def bold_mask(s):
    """The bare shape of a name, and which of its columns belong to a slash. The capitals start in the first row."""
    out, slash, x = np.zeros((9, bold_size(s)), dtype=bool), np.zeros(bold_size(s), dtype=bool), 0
    for ch in s:
        rows = BOLD[ch].split('/')
        wide = max(map(len, rows))
        for y, row in enumerate(rows):
            for i, key in enumerate(row):
                out[y, x + i] = key == '#'
        slash[x:x + wide] = ch == '|'
        x += wide + 1
    return out, slash


def bold_size(s):
    return sum(max(map(len, BOLD[ch].split('/'))) + 1 for ch in s) - 1


def bold(c, x, y, s, color='cream2', shade=None):
    """Writes s with the top of the capitals at y. shade: color of a hard shadow one pixel lower."""
    mask, _ = bold_mask(s)
    ink = Canvas(mask.shape[1], mask.shape[0]).paint(mask, 'ink')
    if shade:
        c.blit(ink, x, y + 1, tint=shade)
    return c.blit(ink, x, y, tint=color)


# ------------------------------------------------------------------------------------------------------------ pictures
def spool(c, t):
    """Fabric: a spool of thread that keeps turning, with a needle."""
    c.blit(sprite('''
.aabbbbbc.
abbbbbbbcc
.dddddddd.
..dddddd..
..dddddd..
..dddddd..
..dddddd..
..dddddd..
..dddddd..
.dddddddd.
abbbbbbbcc
.bbbbbccc.
''', {'a': 'cream3', 'b': 'wood5', 'c': 'wood3', 'd': 'cream1'}, 'ink'), 1, 3)
    turn = math.floor(t * 12 + 1e-6) % 3
    for y in range(6, 14):
        wide = y in (6, 13)
        for x in range(4 - wide, 10 + wide):
            thread = (x + 2 * y - turn) % 3
            c.px(x, y, (('velvet4', 'velvet5', 'velvet3') if x < 8 else ('velvet3', 'velvet4', 'velvet2'))[thread])
    dip = wave(t, 2) > 0
    c.blit(sprite('''
.a.
a.a
a.a
.a.
.a.
.a.
.b.
.b.
.b.
''', {'a': 'stone4', 'b': 'stone3'}, 'ink'), 13, 3 + dip)


def hammering(c, t):
    """Forge: a hammer on an anvil."""
    beat = (t * 3) % 1
    down = beat < .22
    c.blit(sprite('''
aaaaaaaaaaa.
bbbbbbbbbbbc
...bbbbcc...
....bbcc....
..bbbbbccc..
''', {'a': 'stone4', 'b': 'stone3', 'c': 'stone1'}, 'ink'), 2, 11)
    lift = 0 if down else 2 if beat < .32 or beat > .9 else 4
    c.blit(sprite('''
aab......
aabwwwwww
abbvvvvvv
abc......
abc......
''', {'a': 'stone4', 'b': 'stone3', 'c': 'stone2', 'w': 'wood5', 'v': 'wood3'}, 'ink'), 5, 6 - lift)
    for i in range(3):
        at = i / 3
        burst(c, t, 7, 10, ('gold2', 'gold3', 'gold4', 'cream3'), 6, 7, at, at + .11, 3, i + 2, (20, 160))


FLAMES = ['''
.....a....
....aab...
.a..abb...
.ab.abbb.a
.abbbcbbab
abbbccbbbb
abbccwcbbb
abbcwwccbb
.bbcwwwcb.
..bbcwcb..
''', '''
....a.....
....ab..a.
...abb..ab
a..abbb.bb
ab.bbcbbbb
abbbccbbbb
bbbcwccbbb
bbccwwccbb
.bbcwwccb.
..bbcwcb..
''', '''
...a......
...aab....
..aabb..a.
..abbb.aab
a.bbcbbabb
abbbccbbbb
abbccwccbb
bbccwwwcbb
.bbcwwccb.
..bcwwcb..
''', '''
......a...
..a..aab..
..ab.abb..
.abb.abbb.
.bbbbbcbba
abbbcccbbb
abbccwccbb
bbcwwwwcbb
.bbcwwwcb.
..bbcwcb..
''']


def fire(c, t):
    """NeoForge: a fresh fire on the hearth."""
    c.blit(sprite(FLAMES[math.floor(t * 20 + 1e-6) % 4], {'a': 'velvet4', 'b': 'gold2', 'c': 'gold3', 'w': 'cream3'},
                  'ink'), 3, 2)
    c.blit(sprite('''
aabbabbbabbc
.bbcbbcbbcc.
''', {'a': 'wood4', 'b': 'wood3', 'c': 'wood1'}, 'ink'), 2, 13)
    for i, x in enumerate((5, 12, 9)):
        up = (t * 2 + i / 3) % 1
        if up < .75:
            c.px(x + wave(up, 1), 6 - 5 * up + 2, 'gold4' if up < .4 else 'gold2')


def sprout(c, t):
    """Minecraft: a block of earth that keeps growing something."""
    c.rect(3, 9, 12, 9, 'ink').rect(4, 9, 10, 8, 'wood3').rect(4, 9, 10, 2, 'leaf3').rect(4, 9, 10, 1, 'leaf4')
    c.rect(3, 8, 12, 1, 'ink').rect(3, 17, 12, 1, 'ink')
    for x, y, tone in ((4, 11, 'leaf2'), (6, 11, 'leaf2'), (7, 11, 'leaf2'), (10, 11, 'leaf2'), (13, 11, 'leaf2'),
                       (6, 12, 'leaf2'), (10, 12, 'leaf2'), (5, 14, 'wood4'), (8, 13, 'wood2'), (11, 14, 'wood4'),
                       (12, 12, 'wood2'), (7, 16, 'wood2'), (10, 15, 'wood2'), (4, 16, 'wood2'), (13, 16, 'wood2')):
        c.px(x, y, tone)
    stage = 0 if t < .12 or t >= .94 else 1 if t < .24 else 2 if t < .36 else 3
    grown = [None, '..\nk.', 'l.l\n.k.\n.k.', '..p..\n.pwp.\n..p..\nl.k..\n.lk.l\n..kl.'][stage]
    if grown:
        s = sprite(grown, {'l': 'leaf4', 'k': 'leaf3', 'p': 'velvet5', 'w': 'gold4'}, 'ink')
        c.center(s, 9.5, 10 - (1 if stage == 3 and wave(t, 6) > .5 else 0) + (1 if stage < 3 else 0),
                 mask=s.grid()[1] < s.h - 1)


def arrow(c, t):
    """The download: an arrow that lands in its tray."""
    c.rect(2, 12, 15, 6, 'ink').rect(3, 13, 13, 4, 'gold2').rect(3, 13, 13, 1, 'gold3').rect(3, 16, 13, 1, 'gold1')
    c.rect(5, 12, 9, 3, 'ink').rect(3, 13, 1, 3, 'gold4')
    c.blit(sprite('''
..abb..
..abb..
..abb..
abbbbbc
.abbbc.
..abc..
...c...
''', {'a': 'cream3', 'b': 'cream2', 'c': 'cream1'}, 'ink'), 5, 1 + 4 * thud(t * 2 % 1))


def thud(k):
    """Down in one go, a short rest, and up again."""
    return ease_in(k / .3) if k < .3 else 1 if k < .5 else 1 - ease_out((k - .5) / .4) if k < .9 else 0


def branches(c, t):
    """The source: branches that grow apart and meet again."""
    path = [(5, 15), (5, 14), (5, 13), (5, 12), (5, 11), (5, 10), (5, 9), (5, 8), (5, 7), (5, 6), (5, 5), (5, 4)]
    side = [(5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 12), (11, 11), (12, 10), (12, 9), (12, 8), (12, 7)]
    for x, y in path + side:
        c.rect(x - 1, y - 1, 4, 4, 'ink')
    for x, y in path + side:
        c.rect(x, y, 2, 2, 'stone3')
    for line, phase in ((path, 0), (side, .3)):
        k = ((t * 2 + phase) % 1) * (len(line) + 3)
        for i, (x, y) in enumerate(line):
            if 0 <= k - i < 2.5:
                c.rect(x, y, 2, 2, 'leaf4')
    for x, y, kind in ((3, 3, 'leaf'), (3, 13, 'gold'), (10, 4, 'sea')):
        c.blit(sprite('.ab.\nabbc\nbbbc\n.cc.', {'a': f'{kind}4', 'b': f'{kind}3', 'c': f'{kind}2'}, 'ink'), x, y - 1)


# ------------------------------------------------------------------------------------------------------------- tickets
STUB = 21


def ticket(label, name, picture, paper, start, n=40):
    """paper: colors of the stub, from dark to light. start: when the glint runs over the name."""
    shown = name.replace('/', '|')
    mask, slash = bold_mask(shown)
    wide = STUB + 6 + max(mask.shape[1], text_size(label, 'small')[0]) + 6
    base = Canvas(wide, H)
    x, y, dither = base.grid()
    paper_shape = np.ones((H, wide), dtype=bool)
    for px in (0, STUB + .5, wide):  # punched corners, and a notch where the stub comes off
        for py in (0, H):
            paper_shape &= np.hypot(x + .5 - px, y + .5 - py) > 2.6

    def inside(shape):
        out = shape.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out &= shift(shape, dx, dy)
        return out

    rim = inside(paper_shape)
    field = inside(rim)
    base.paint(paper_shape, 'ink').paint(rim, 'gold2').paint(rim & (y < 3), 'gold3').paint(rim & (y > H - 4), 'gold1')
    body = field & (x > STUB)
    base.field((y - 1) / (H - 3), ('velvet2', 'velvet1', 'velvet1', 'velvet0'), body, soft=.8)
    stub = field & (x < STUB)
    base.field(np.hypot(x - 8, y - 7) / 15, paper[::-1], stub, soft=.7)
    for py in range(3, H - 2, 3):  # tear here
        base.px(STUB, py, 'ink').px(STUB, py + 1, 'ink').px(STUB, py + 2, 'gold1')
    text(base, STUB + 6, 3, label, 'gold3', 'small')
    frames = []
    for t in loop(n):
        c = base.copy()
        art = Canvas(19, H)
        picture(art, t)
        c.blit(art, 1, 0, mask=field[:, 1:20])
        face = Canvas(wide, H)
        letters = np.zeros((H, wide), dtype=bool)
        letters[9:18, STUB + 6:STUB + 6 + mask.shape[1]] = mask
        dim = np.zeros((H, wide), dtype=bool)
        dim[:, STUB + 6:STUB + 6 + mask.shape[1]] = slash
        face.paint(letters, 'cream2').paint(letters & (y < 11), 'cream3').paint(letters & (y > 14), 'cream1')
        face.paint(letters & dim, 'gold2')
        k = span(t, start, start + .3)
        if 0 < k < 1:
            at = STUB - 4 + k * (wide - STUB + 16)
            along = x + (y - 9) * .6 - at
            face.paint(letters & ((along > -4) & (along < 0) | (along > -7) & (along < -5)), 'white')
            edge = rim & ~field & (x > STUB)
            c.paint(edge & (along > -6) & (along < 0), 'gold4')
        c.blit(face, 0, 1, tint='ink', mask=shift(field, 0, -1)).blit(face, 0, 0)
        frames.append(c)
    return frames


TICKETS = {
    'fabric': ('Runs on', 'Fabric', spool, ('sculk0', 'sculk1', 'sculk2'), .10),
    'forge': ('Runs on', 'Forge', hammering, ('night2', 'night3', 'night4'), .22),
    'neoforge': ('Runs on', 'NeoForge', fire, ('night0', 'chorus0', 'chorus1'), .34),
    'minecraft-lts': ('Minecraft LTS', '1.20.1 / 1.21.1 / 26.x', sprout, ('sea1', 'sea2', 'sea3'), .46),
    'curseforge': ('Get it on', 'CurseForge', arrow, ('leaf0', 'leaf1', 'leaf2'), .58),
    'github': ('Source on', 'GitHub', branches, ('stone0', 'stone1', 'night3'), .70),
}


def render(out):
    for name, ticket_of in TICKETS.items():
        save_gif(out / 'badges' / f'{name}.gif', ticket(*ticket_of), 4, 80)
