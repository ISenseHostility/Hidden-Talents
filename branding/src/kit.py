"""The pixel-art kit behind every picture in this folder. Needs Python 3, Pillow and numpy.

One canvas pixel is one art pixel. Draw small, then let save_png or save_gif scale it up with nearest neighbor.
Everything is deterministic: random scenery comes from a seeded generator, never from the clock.

The whole kit thinks in named palette colors. Light does not mix new colors: it moves a pixel up its ramp, one named
color at a time, with an ordered dither in between. So every picture stays inside one small palette.
"""
import functools
import math
import pathlib
import struct

import numpy as np
from PIL import GifImagePlugin, Image, ImageDraw, ImageFont

FONTS = pathlib.Path(__file__).resolve().parent / 'fonts'

# ------------------------------------------------------------------------------------------------------------- palette
# Every ramp goes from dark to light. 'velvet0' is the darkest velvet, 'velvet5' the brightest.
RAMPS = {
    # The theatre
    'velvet': ('2e0a1e', '570f27', '861a30', 'b62a38', 'de4c46', 'f78a68'),  # curtains, seats, red things
    'wood': ('2b1417', '4c261c', '764326', 'a36433', 'ce8f4d', 'edbf7c'),  # stage floor, frames, brown things
    'gold': ('5e2b1a', '9c5120', 'd68a25', 'f8c03e', 'ffe684'),  # fringe, footlights, wordmark
    'cream': ('a87f70', 'dcb896', 'f8e6c2', 'fffbec'),  # spotlight, text, paper
    'night': ('140e28', '1f1740', '30235c', '473179', '66479b', '8f6cbd'),  # backdrop
    'haze': ('452c55', '774a5e', 'b27a5a', 'e4b56c'),  # air with light in it
    # The performers
    'chorus': ('2a0f38', '55206a', '8b3aa0', 'c069cc', 'eeb1e8'),  # chorus fruit, dragon, shulker
    'sculk': ('07202d', '0c4250', '14787c', '22b5a4', '86f0cf'),  # sculk, echo shard, backdrop teal
    'sea': ('13245a', '1f4a9a', '3482d2', '66bfee', 'bcf0f8'),  # water, prismarine, nautilus
    'leaf': ('17301f', '2c5a2c', '518f35', '88c145', 'd2ea78'),  # plants, poison, fragile leaves
    'stone': ('24202d', '423d4f', '696477', '9995a6', 'cdcad6'),  # stone, iron, heavy core
    'ice': ('6592d6', 'a2cdf4', 'dcf4ff'),  # ice, membrane, glass
}
C = {'ink': '150b18', 'white': 'ffffff'}
for _name, _ramp in RAMPS.items():
    for _i, _hex in enumerate(_ramp):
        C[f'{_name}{_i}'] = _hex


@functools.lru_cache(maxsize=None)
def rgb(color):
    """(r, g, b) for a palette name, a hex string with or without '#', or an (r, g, b) tuple."""
    if isinstance(color, str):
        text = C.get(color, color).lstrip('#')
        if len(text) != 6:
            raise KeyError(f'no palette color named {color!r}')
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in color[:3])


def ramp(name):
    """The color names of a ramp, dark to light: ramp('gold') is ['gold0', ..., 'gold4']. Lists pass through."""
    if isinstance(name, str):
        return [f'{name}{i}' for i in range(len(RAMPS[name]))]
    return list(name)


# What a warm light turns each color into, one step at a time. Within a ramp that is the next tone up; these are the
# places where one ramp hands over to another. The backdrop turns to haze, so a beam looks warm against the night.
_WARMER = {
    'velvet5': 'gold4', 'wood5': 'gold4', 'gold4': 'cream3', 'cream3': 'cream3', 'haze3': 'gold4', 'chorus4': 'cream3',
    'sculk4': 'cream3', 'sea4': 'cream3', 'leaf4': 'cream3', 'stone4': 'cream3', 'ice2': 'white', 'white': 'white',
    'ink': 'ink', 'night0': 'haze0', 'night1': 'haze0', 'night2': 'haze1', 'night3': 'haze1', 'night4': 'haze2',
    'night5': 'haze3',
}
_DARKER = {
    'ink': 'ink', 'white': 'ice2', 'velvet0': 'ink', 'wood0': 'ink', 'gold0': 'wood0', 'cream0': 'haze1',
    'night0': 'ink', 'haze0': 'night1', 'chorus0': 'ink', 'sculk0': 'ink', 'sea0': 'night0', 'leaf0': 'ink',
    'stone0': 'ink', 'ice0': 'sea1',
}
_REACH = 8


def _build_steps():
    up, down = dict(_WARMER), dict(_DARKER)
    for name, tones in RAMPS.items():
        for i in range(len(tones)):
            if i + 1 < len(tones):
                up.setdefault(f'{name}{i}', f'{name}{i + 1}')
            if i:
                down.setdefault(f'{name}{i}', f'{name}{i - 1}')
    table = {}
    for name in C:
        steps = [name]
        for _ in range(_REACH):
            steps.append(up[steps[-1]])
        back = [name]
        for _ in range(_REACH):
            back.append(down[back[-1]])
        table[rgb(name)] = [rgb(s) for s in back[:0:-1]] + [rgb(s) for s in steps]
    return table


_STEPS = _build_steps()


def _luma(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


# -------------------------------------------------------------------------------------------------------------- dither
_B2 = np.array([[0, 2], [3, 1]])
_B4 = np.block([[4 * _B2, 4 * _B2 + 2], [4 * _B2 + 3, 4 * _B2 + 1]])
BAYER = (_B4 + 0.5) / 16.0


@functools.lru_cache(maxsize=64)
def _grid(w, h):
    y, x = np.mgrid[0:h, 0:w]
    dither = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    for a in (x, y, dither):
        a.setflags(write=False)
    return x, y, dither


def _snap(position, dither, soft):
    """Turns a float position into whole steps. soft is how much of each step is dithered: 0 none, 1 all of it."""
    if soft <= 0:
        return np.floor(position + 0.5).astype(int)
    whole = np.floor(position)
    part = (position - whole - 0.5) / soft + 0.5
    return (whole + (part > dither)).astype(int)


# -------------------------------------------------------------------------------------------------------------- canvas
class Canvas:
    """A small RGBA picture: c.a is the numpy array [y, x, rgba]. Alpha is always 0 or 255.

    Coordinates may be floats and may lie outside: they are rounded down and clipped. Drawing methods return the canvas,
    so calls can be chained.
    """

    def __init__(self, w, h, fill=None):
        self.w, self.h = int(w), int(h)
        self.a = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        if fill is not None:
            self.a[:] = (*rgb(fill), 255)

    @classmethod
    def of(cls, array):
        c = cls(array.shape[1], array.shape[0])
        c.a = array.copy()
        return c

    def copy(self):
        return Canvas.of(self.a)

    def crop(self, x, y, w, h):
        out = Canvas(w, h)
        return out.blit(self, -int(x), -int(y))

    def flipped(self, x=True, y=False):
        return Canvas.of(self.a[::-1 if y else 1, ::-1 if x else 1])

    def turned(self, quarters=1):
        """Turned clockwise by quarter turns."""
        return Canvas.of(np.rot90(self.a, -quarters))

    def grid(self):
        """x, y and the dither threshold for every pixel, to build your own masks and fields."""
        return _grid(self.w, self.h)

    @property
    def solid(self):
        """Boolean mask of the pixels that are not transparent."""
        return self.a[..., 3] > 0

    # ---- plain shapes
    def paint(self, mask, color):
        """Fills a boolean mask. color None erases."""
        self.a[mask] = (0, 0, 0, 0) if color is None else (*rgb(color), 255)
        return self

    def px(self, x, y, color):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = (0, 0, 0, 0) if color is None else (*rgb(color), 255)
        return self

    def rect(self, x, y, w, h, color):
        x0, y0 = math.floor(x), math.floor(y)
        x1, y1 = max(0, x0 + int(w)), max(0, y0 + int(h))
        self.a[max(0, y0):y1, max(0, x0):x1] = (0, 0, 0, 0) if color is None else (*rgb(color), 255)
        return self

    def frame(self, x, y, w, h, color, thick=1):
        """The outline of a rectangle."""
        self.rect(x, y, w, thick, color).rect(x, y + h - thick, w, thick, color)
        return self.rect(x, y, thick, h, color).rect(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        x0, y0, x1, y1 = (math.floor(v) for v in (x0, y0, x1, y1))
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        o = (thick - 1) // 2
        for i in range(steps + 1):
            x = math.floor(x0 + (x1 - x0) * i / steps + 0.5)
            y = math.floor(y0 + (y1 - y0) * i / steps + 0.5)
            self.rect(x - o, y - o, thick, thick, color)
        return self

    def ellipse_mask(self, cx, cy, rx, ry=None):
        x, y, _ = self.grid()
        ry = rx if ry is None else ry
        return ((x + 0.5 - cx) / max(rx, 0.01)) ** 2 + ((y + 0.5 - cy) / max(ry, 0.01)) ** 2 <= 1

    def ellipse(self, cx, cy, rx, ry, color):
        """The centre counts from pixel edges: cx 12, rx 5 covers the columns 7 to 16."""
        return self.paint(self.ellipse_mask(cx, cy, rx, ry), color)

    def disc(self, cx, cy, r, color):
        return self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, color, thick=1):
        return self.paint(self.ellipse_mask(cx, cy, r) & ~self.ellipse_mask(cx, cy, r - thick), color)

    def poly_mask(self, points):
        """Even-odd test against the middle of every pixel."""
        x, y, _ = self.grid()
        px, py = x + 0.5, y + 0.5
        inside = np.zeros((self.h, self.w), dtype=bool)
        for (ax, ay), (bx, by) in zip(points, list(points[1:]) + [points[0]]):
            if ay == by:
                continue
            inside ^= ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / (by - ay) + ax)
        return inside

    def poly(self, points, color):
        return self.paint(self.poly_mask(points), color)

    # ---- dithered fills
    def field(self, value, tones, mask=None, soft=1.0):
        """Paints a float field (0 is the first tone, 1 the last) with a dither between neighboring tones.

        tones is a ramp name or a list of colors; None in the list leaves pixels alone. soft below 1 keeps flat bands
        with a thin dithered seam between them, which suits folds and small shapes.
        """
        tones = ramp(tones)
        _, _, dither = self.grid()
        step = np.clip(_snap(np.clip(value, 0, 1) * (len(tones) - 1), dither, soft), 0, len(tones) - 1)
        step = np.broadcast_to(step, (self.h, self.w))
        for i, tone in enumerate(tones):
            if tone is not None:
                here = step == i
                self.paint(here if mask is None else here & mask, tone)
        return self

    def gradient(self, x0, y0, x1, y1, tones, mask=None, soft=1.0):
        """Linear gradient from one point to the other, over the whole canvas or a mask."""
        x, y, _ = self.grid()
        dx, dy = x1 - x0, y1 - y0
        value = ((x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy) / max(dx * dx + dy * dy, 0.01)
        return self.field(value, tones, mask, soft)

    def radial(self, cx, cy, r, tones, squash=1.0, mask=None, soft=1.0):
        """Radial gradient: the first tone sits in the middle, the last at radius r. squash 0.5 is half as tall."""
        x, y, _ = self.grid()
        d = np.hypot(x + 0.5 - cx, (y + 0.5 - cy) / squash) / r
        return self.field(d, tones, (d < 1) if mask is None else mask & (d < 1), soft)

    # ---- light
    def light(self, amount, mask=None, soft=1.0, limit=None):
        """Lights the picture: amount is how many ramp steps up, as a number or a float field. Negative is shade.

        Transparent pixels and ink stay as they are. The steps between whole numbers are dithered. limit: a color; no
        pixel gets brighter than that one, which keeps overlapping lights from burning out to white.
        """
        _, _, dither = self.grid()
        step = np.clip(_snap(np.broadcast_to(amount, (self.h, self.w)), dither, soft), -_REACH, _REACH)
        touch = self.solid & (step != 0)
        if mask is not None:
            touch &= mask
        if not touch.any():
            return self
        flat = self.a[touch][:, :3].astype(np.int32)
        keys, where = np.unique(flat[:, 0] << 16 | flat[:, 1] << 8 | flat[:, 2], return_inverse=True)
        table = []
        for key in keys:
            c = (int(key) >> 16, int(key) >> 8 & 255, int(key) & 255)
            steps = _STEPS.get(c) or [tuple(max(0, min(255, round(v + k * add))) for v, add in zip(c, (30, 25, 14)))
                                      for k in range(-_REACH, _REACH + 1)]
            if limit is not None:
                steps = list(steps)
                for k in range(_REACH + 1, 2 * _REACH + 1):
                    if _luma(steps[k]) > _luma(rgb(limit)):
                        steps[k] = steps[k - 1]
            table.append(steps)
        lut = np.array(table, dtype=np.uint8)
        self.a[touch, :3] = lut[where.reshape(-1), step[touch] + _REACH]
        return self

    def glow(self, cx, cy, r, steps=3, squash=1.0, mask=None):
        """A round pool of light, strongest in the middle."""
        x, y, _ = self.grid()
        d = np.hypot(x + 0.5 - cx, (y + 0.5 - cy) / squash) / r
        return self.light(np.clip(1 - d, 0, 1) * steps, mask)

    # ---- pictures on pictures
    def blit(self, src, x, y, flip=False, flip_y=False, mask=None, alpha=1.0, tint=None):
        """Draws another canvas with its top left corner at x, y.

        mask: boolean mask in the size of src. alpha: below 1 drops pixels in dither order, so sprites can fade without
        half-transparent pixels. tint: draw the shape in one flat color.
        """
        x, y = math.floor(x), math.floor(y)
        a = src.a[::-1 if flip_y else 1, ::-1 if flip else 1]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + src.w), min(self.h, y + src.h)
        if x0 >= x1 or y0 >= y1:
            return self
        cut = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        a = a[cut]
        show = a[..., 3] > 0
        if mask is not None:
            show = show & mask[::-1 if flip_y else 1, ::-1 if flip else 1][cut]
        if alpha < 1:
            show = show & (self.grid()[2][y0:y1, x0:x1] < alpha)
        target = self.a[y0:y1, x0:x1]
        target[show] = a[show] if tint is None else (*rgb(tint), 255)
        return self

    def center(self, src, cx, bottom, **how):
        """blit, but placed by the middle of its bottom edge: the way a performer stands on a stage."""
        return self.blit(src, cx - src.w / 2, bottom - src.h, **how)

    def outlined(self, color='ink', corners=False, thick=1):
        """A copy with an outline around everything solid. It grows by `thick` on every side."""
        out = Canvas(self.w + 2 * thick, self.h + 2 * thick).blit(self, thick, thick)
        for _ in range(thick):
            out.paint(_grow(out.solid, corners) & ~out.solid, color)
        return out

    def shadowed(self, dx=1, dy=1, color='ink'):
        """A copy with a hard drop shadow."""
        out = Canvas(self.w + abs(dx), self.h + abs(dy))
        ox, oy = max(0, -dx), max(0, -dy)
        return out.blit(self, ox + dx, oy + dy, tint=color).blit(self, ox, oy)

    def trimmed(self):
        """Cut down to the solid part."""
        ys, xs = np.nonzero(self.solid)
        if not len(ys):
            return Canvas(1, 1)
        return self.crop(xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)

    def round_corners(self, r=2):
        """Knocks the corners off in steps, like the house banners."""
        for i in range(r):
            n = r - i
            for ys in (slice(i, i + 1), slice(self.h - 1 - i, self.h - i)):
                self.a[ys, :n] = 0
                self.a[ys, self.w - n:] = 0
        return self

    def image(self, scale=1):
        return Image.fromarray(np.repeat(np.repeat(self.a, scale, 0), scale, 1), 'RGBA')


def _grow(mask, corners=False):
    pad = np.pad(mask, 1)
    out = pad.copy()
    out[1:] |= pad[:-1]
    out[:-1] |= pad[1:]
    if corners:
        pad = out.copy()
    out[:, 1:] |= pad[:, :-1]
    out[:, :-1] |= pad[:, 1:]
    return out[1:-1, 1:-1]


def shift(mask, dx, dy):
    """A mask moved by whole pixels, with False coming in from the sides."""
    out = np.zeros_like(mask)
    h, w = mask.shape
    if abs(dx) < w and abs(dy) < h:
        out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = \
            mask[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


# ------------------------------------------------------------------------------------------------------------- sprites
def sprite(art, legend, outline=None):
    """A canvas from rows of characters. '.' and space are transparent, '#' is ink unless the legend says otherwise.

    art is one string with a line per row, or a list of rows. legend maps a character to a palette color.
    outline='ink' adds a 1px outline around it, which makes the sprite 2 pixels wider and taller.
    """
    rows = [r for r in art.strip('\n').split('\n')] if isinstance(art, str) else list(art)
    legend = {'#': 'ink', **legend}
    c = Canvas(max(map(len, rows)), len(rows))
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key in '. ':
                continue
            if key not in legend:
                raise KeyError(f'sprite row {y}, column {x}: no color for {key!r}')
            c.px(x, y, legend[key])
    return c.outlined(outline) if outline else c


def shaded(mask, tones, light=(-1, -1), depth=None, soft=0.35):
    """A rounded, lit shape from a boolean mask: dark tones on the far side of the light, bright ones towards it.

    Good for blobs, stones and letters. For small items, a hand-made ASCII sprite looks better.
    """
    h, w = mask.shape
    c = Canvas(w, h)
    height = np.zeros((h, w))
    inner = mask.copy()
    limit = depth or max(2, min(w, h) // 3)
    for _ in range(limit):
        if not inner.any():
            break
        height += inner
        inner = ~_grow(~np.pad(inner, 1), False)[1:-1, 1:-1] & inner
    height = np.sqrt(height / max(height.max(), 1))
    pad = np.pad(height, 1)
    gx = (pad[1:-1, 2:] - pad[1:-1, :-2])
    gy = (pad[2:, 1:-1] - pad[:-2, 1:-1])
    lit = (gx * -light[0] + gy * -light[1]) * -1
    x, y, _ = c.grid()
    slope = ((x / max(w - 1, 1) - 0.5) * light[0] + (y / max(h - 1, 1) - 0.5) * light[1])
    return c.field(np.clip(0.55 + slope * 0.45 - lit * 0.45, 0, 1), tones, mask, soft)


# ---------------------------------------------------------------------------------------------------------------- text
class Font:
    """A pixel font at the one size where its squares fall on whole pixels.

    tight: ignore the font's own spacing and leave one pixel between letters. redraw: letters drawn here instead,
    because the font's own shape is hard to read at this size. Their first row is the top of the capitals.
    """

    def __init__(self, file, size, rise, space, tight=False, redraw=None):
        self.file, self.size, self.rise, self.space = file, size, rise, space
        self.tight, self.redraw = tight, redraw or {}

    @functools.cached_property
    def face(self):
        return ImageFont.truetype(str(FONTS / self.file), self.size, layout_engine=ImageFont.Layout.BASIC)

    @functools.lru_cache(maxsize=None)
    def _raw(self, ch):
        im = Image.new('1', (44, 40))
        draw = ImageDraw.Draw(im)
        draw.fontmode = '1'
        draw.text((10, 10 + self.rise), ch, font=self.face, fill=1, anchor='ls')
        return np.array(im)

    @functools.lru_cache(maxsize=None)
    def glyph(self, ch):
        """(mask, column of the pen, advance). Row 10 of the mask is the top of the capitals."""
        box = np.zeros((40, 44), dtype=bool)
        if ch in self.redraw:
            rows = self.redraw[ch].split('/')
            for y, row in enumerate(rows):
                for x, key in enumerate(row):
                    box[10 + y, 10 + x] = key == '#'
            return box, 10, max(map(len, rows)) + 1
        box = self._raw(ch)
        if np.array_equal(box, self._raw('\uffff')):
            raise KeyError(f'{self.file} has no letter {ch!r}')
        if self.tight and box.any():
            xs = np.nonzero(box.any(0))[0]
            return box, int(xs[0]), int(xs[-1] - xs[0]) + 2
        return box, 10, max(1, round(self.face.getlength(ch)))


FONT = {
    'title': Font('Jersey10-Regular.ttf', 1400 / 75, 10, 4),  # capitals 10 px tall: names, headers, wordmarks
    'text': Font('PixelifySans-Medium.ttf', 11, 7, 3, tight=True, redraw={  # 7 px tall: sentences and taglines
        'f': '..##/.#../####/.#../.#../.#../.#..', 'j': '..#/.../..#/..#/..#/..#/..#/#.#/.#.',
        "'": '#/#', '"': '#.#/#.#', ',': '../../../../../.#/.#/#.', ';': '../../.#/../../.#/.#/#.',
        'B': '####./#...#/#...#/####./#...#/#...#/####.', 'R': '####./#...#/#...#/####./#.#../#..#./#...#',
    }),
    'small': Font('Silkscreen-Regular.ttf', 8, 5, 4),  # capitals only, 5 px tall: chips and labels
    'label': Font('Silkscreen-Bold.ttf', 8, 5, 4),  # the same, bold
}


def text_mask(s, font='title', scale=1, gap=0, line=None, head=0):
    """The bare shape of a text as a boolean mask, cut to its ink. scale repeats pixels, gap adds space per letter.

    The first row is the top of the capitals. head keeps that many rows above it, for accents and brackets.
    """
    f = FONT[font]
    line = line or f.rise + 5
    rows = s.split('\n')
    out = np.zeros((line * len(rows) + 44, 64 + sum(f.glyph(ch)[2] + max(gap, 0) + 4 for ch in s)), dtype=bool)
    for r, row in enumerate(rows):
        x = 10
        for ch in row:
            if ch == ' ':
                x += f.space + gap
                continue
            mask, pen, advance = f.glyph(ch)
            out[r * line:r * line + 40, x - 2:x + 44 - pen] |= mask[:, pen - 2:]
            x += advance + gap
    # Keep the full line height, so that lines and labels align, but cut the sides.
    out = out[10 - head:]
    xs, ys = np.nonzero(out.any(0))[0], np.nonzero(out.any(1))[0]
    if not len(xs):
        return np.zeros((1, 1), dtype=bool)
    out = out[:max(ys[-1] + 1, line * (len(rows) - 1) + f.rise + head), xs[0]:xs[-1] + 1]
    return np.repeat(np.repeat(out, scale, 0), scale, 1)


def text_size(s, font='title', scale=1, gap=0, line=None):
    """(width, height) without outline. The top row is the top of the capitals."""
    m = text_mask(s, font, scale, gap, line)
    return m.shape[1], m.shape[0]


def text(c, x, y, s, color='cream2', font='text', outline=None, shadow=None, align='left', scale=1, gap=0, line=None):
    """Writes text with the top of its capitals at y. align: left, center or right of x. Returns its width.

    outline: color of a 1px outline around it. shadow: color of a hard shadow one pixel lower. Several lines are
    split at the line breaks and aligned one by one.
    """
    if '\n' in s:
        pitch = (line or FONT[font].rise + 5) * scale
        return max(text(c, x, y + i * pitch, row, color, font, outline, shadow, align, scale, gap)
                   for i, row in enumerate(s.split('\n')))
    head = 4
    mask = text_mask(s, font, scale, gap, head=head)
    h, w = mask.shape
    y = math.floor(y) - (head * scale if h > 1 else 0)
    x = math.floor(x) - {'left': 0, 'center': w // 2, 'right': w}[align]
    ink = Canvas(w, h).paint(mask, color)
    if shadow:
        drop = Canvas(w, h + scale).paint(shift(np.pad(mask, ((0, scale), (0, 0))), 0, scale), shadow)
        ink = drop.blit(ink, 0, 0)
    if outline:
        c.blit(ink.outlined(outline, corners=True), x - 1, y - 1)
    else:
        c.blit(ink, x, y)
    return w


# Face tones from top to bottom, then the side of the letters, light to dark.
STYLES = {
    'gold': (('cream3', 'gold4', 'gold3', 'gold2'), ('gold1', 'gold0')),
    'cream': (('white', 'cream3', 'cream2', 'cream1'), ('cream0', 'haze1')),
    'velvet': (('gold4', 'velvet5', 'velvet4', 'velvet3'), ('velvet2', 'velvet1')),
    'chorus': (('cream3', 'chorus4', 'chorus3', 'chorus2'), ('chorus1', 'chorus0')),
    'sculk': (('cream3', 'sculk4', 'sculk3', 'sculk2'), ('sculk1', 'sculk0')),
    'sea': (('white', 'sea4', 'sea3', 'sea2'), ('sea1', 'sea0')),
    'leaf': (('cream3', 'leaf4', 'leaf3', 'leaf2'), ('leaf1', 'leaf0')),
}


def wordmark(s, style='gold', scale=1, depth=2, drop=2, font='title', gap=1, shine=None, soft=0.5, line=None):
    """A title as a canvas: gradient face, bright top edge, extruded side, ink outline and a hard ink shadow.

    style: a name from STYLES, or a list with one name per word ('cream gold' does the same).
    scale: font pixels per art pixel (the letters are 10 * scale tall). depth: thickness of the letters, straight down.
    drop: extra ink below that. shine: 0..1 sweeps a slanted glint across; None shows none, and so do 0 and 1.
    Lines start at the same left edge. To centre two lines, make two wordmarks.
    """
    names = style.split() if isinstance(style, str) else list(style)
    mask = text_mask(s, font, scale, gap, line)
    h, w = mask.shape
    pad = scale + 1
    big = np.pad(mask, ((pad, pad + depth + drop), (pad, pad + 1)))
    out = Canvas(big.shape[1], big.shape[0])

    # Which word a pixel belongs to, so that every word can have its own style.
    word = np.zeros(big.shape, dtype=int)
    pitch = (line or FONT[font].rise + 5) * scale
    if len(names) > 1:
        count = 0
        for r, row in enumerate(s.split('\n')):
            top_row = 0 if r == 0 else pad + r * pitch - scale
            words = row.split(' ')
            for i in range(len(words)):
                left = pad + text_mask(' '.join(words[:i]), font, scale, gap).shape[1] + 1 if i else 0
                word[top_row:, left:] = min(count, len(names) - 1)
                count += 1

    body = np.zeros_like(big)
    for d in range(depth + 1):
        body |= shift(big, 0, d)
    shade = np.zeros_like(big)
    for d in range(drop + 1):
        shade |= shift(body, 0, d)
    out.paint(_grow(shade, True) if scale == 1 else _grow(_grow(shade, True), False), 'ink')

    _, y, _ = out.grid()
    rows = max(1, FONT[font].rise * scale)
    down = (y - pad) % pitch if '\n' in s else y - pad
    top = big & ~shift(big, 0, 1)
    low = big & ~shift(big, 0, -1)
    for i, name in enumerate(names):
        face, side = STYLES[name]
        here = word == i
        for d in range(depth, 0, -1):
            edge = side[min(len(side) - 1, (d - 1) * len(side) // max(depth, 1))]
            out.paint(shift(big, 0, d) & here, edge)
        fall = np.clip((down + 0.5) / rows, 0, 1)
        if scale == 1:  # too small for edges: flat bands read best
            bands = np.minimum((fall * 3).astype(int), 2)
            for i_band, tone in enumerate((face[1], face[2], face[3])):
                out.paint(big & here & (bands == i_band), tone)
            out.paint(top & here & (down == 0), face[0])
        else:
            out.field(fall, face[1:], big & here, soft)
            out.light(np.where(fall < 0.55, 2, 1), top & here)
            out.light(-1, low & here & ~top)
    if shine is not None and 0 < shine < 1:
        x, y, _ = out.grid()
        at = -h + shine * (w + 3 * h)
        along = x + y * 0.6 - at
        band = (along > 0) & (along < 3 * scale + 2) | (along > 3 * scale + 4) & (along < 4 * scale + 5)
        out.paint(big & band, 'white')
    return out


# ------------------------------------------------------------------------------------------------- loops and easing
# t is always the place in the loop, 0 up to but not including 1: frame i of n has t = i / n.
def loop(n):
    """[0, 1/n, 2/n, ...]: one t per frame."""
    return [i / n for i in range(n)]


def wave(t, cycles=1, offset=0.0):
    """Sine from -1 to 1. Seamless as long as cycles is a whole number."""
    return math.sin(2 * math.pi * (t * cycles + offset))


def pulse(t, cycles=1, offset=0.0):
    """The same wave from 0 to 1, starting at 0."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t * cycles + offset))


def pingpong(t):
    """Straight up from 0 to 1 and back."""
    t %= 1
    return 2 * t if t < 0.5 else 2 - 2 * t


def linear(k):
    return k


def ease_in(k):
    return k * k * k


def ease_out(k):
    return 1 - (1 - k) ** 3


def ease_in_out(k):
    return 4 * k ** 3 if k < 0.5 else 1 - (2 - 2 * k) ** 3 / 2


def ease_back(k):
    """Overshoots a little before it settles: for things that pop up."""
    return 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2


def ease_bounce(k):
    """Falls and bounces to rest."""
    for a, b, c in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, 0.75), (2.5 / 2.75, 2.25 / 2.75, 0.9375)):
        if k < a:
            return 7.5625 * (k - b) ** 2 + c
    return 7.5625 * (k - 2.625 / 2.75) ** 2 + 0.984375


def span(t, start, end, ease=linear):
    """How far t is through the window start..end: 0 before it, 1 after it."""
    return ease(min(1.0, max(0.0, (t - start) / (end - start))))


def keys(t, *points, ease=ease_in_out):
    """Moves through (time, value) points and back to the first, so it always loops. Values are numbers or tuples."""
    points = sorted(points)
    t %= 1
    if t < points[0][0]:
        t += 1
    points.append((points[0][0] + 1, points[0][1]))
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t0 <= t <= t1:
            k = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(a, (tuple, list)):
                return tuple(p + (q - p) * k for p, q in zip(a, b))
            return a + (b - a) * k
    return points[-1][1]


def flicker(t, seed=0, waves=4):
    """An uneven, seamless wobble between 0 and 1, for flames and bulbs."""
    r = Random(seed)
    total = size = 0.0
    for i in range(waves):
        size += 1 / (i + 1)
        total += wave(t, r.whole(1, 3) + 2 * i, r()) / (i + 1)
    return 0.5 + 0.5 * total / size


# ------------------------------------------------------------------------------------------- randomness and particles
class Random:
    """A small seeded generator (mulberry32): the same numbers on every machine and version. r() is 0 up to 1."""

    def __init__(self, seed=1):
        self.state = (seed * 2654435761 + 12345) & 0xffffffff

    def __call__(self, low=0.0, high=1.0):
        self.state = (self.state + 0x6d2b79f5) & 0xffffffff
        t = self.state
        t = ((t ^ t >> 15) * (t | 1)) & 0xffffffff
        t ^= (t + ((t ^ t >> 7) * (t | 61) & 0xffffffff)) & 0xffffffff
        return low + ((t ^ t >> 14) & 0xffffffff) / 4294967296 * (high - low)

    def whole(self, low, high):
        """A whole number from low to high, both included."""
        return low + int(self() * (high - low + 1))

    def pick(self, options):
        return options[int(self() * len(options))]


def motes(c, t, n, box, seed=1, tones=('haze3', 'gold4', 'cream3'), rise=1, sway=2.0, mask=None):
    """Dust that hangs in a beam: n single pixels drifting up through box = (x, y, w, h), fading in and out.

    rise: how many times a mote crosses the box per loop, a whole number (0 floats in place, negative sinks).
    """
    r = Random(seed)
    x0, y0, w, h = box
    for _ in range(n):
        px, py, phase, swing, twinkle = r(), r(), r(), r(0.4, 1) * sway, r.whole(1, 3)
        up = (py + t * rise) % 1 if rise else py
        x = x0 + px * w + wave(t, twinkle, phase) * swing
        y = y0 + h - up * h + (wave(t, 1, phase) * swing if not rise else 0)
        fade = min(1, math.sin(math.pi * up) * 1.6) if rise else 1
        shine = fade * (0.55 + 0.45 * wave(t, twinkle, py))
        if shine < 0.18:
            continue
        x, y = math.floor(x), math.floor(y)
        if mask is not None and not (0 <= x < c.w and 0 <= y < c.h and mask[y, x]):
            continue
        c.px(x, y, tones[min(len(tones) - 1, int(shine * len(tones)))])
    return c


def burst(c, t, cx, cy, tones, n=14, reach=16, start=0.0, end=0.5, gravity=6.0, seed=1, angles=(0, 360), size=1):
    """Sparks flying out of a point between start and end, invisible outside that window. angles: 0 right, 90 up."""
    k = (t - start) / (end - start)
    if not 0 <= k < 1:
        return c
    r = Random(seed)
    tones = ramp(tones)
    for _ in range(n):
        angle, far, life = math.radians(r(*angles)), r(0.35, 1) * reach, r(0.55, 1)
        tone, big = r(), size + (r() < 0.25)
        if k > life:
            continue
        q = k / life
        x = cx + math.cos(angle) * far * ease_out(q)
        y = cy - math.sin(angle) * far * ease_out(q) + gravity * q * q
        big = max(1, big if q < 0.5 else big - 1)
        c.rect(x, y, big, big, tones[max(0, min(len(tones) - 1, int((1 - q * 0.8) * len(tones) - tone)))])
    return c


def sparkle(c, x, y, k, color='cream3', dim='gold4'):
    """A four-pointed star at x, y. k from 0 to 1: how far it has opened."""
    r = round(k * 3)
    if r <= 0:
        return c
    for i in range(1, r + 1):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            c.px(x + dx, y + dy, dim if i == r and r > 1 else color)
    return c.px(x, y, color)


# -------------------------------------------------------------------------------------------------------------- export
WRITTEN = []  # every file saved so far, for the list that render.py prints


def _palette_of(canvases, limit):
    """All colors used, as packed ints, at most `limit`: the rarest ones are folded into their nearest neighbor."""
    counts = {}
    for c in canvases:
        p = _pack(c)
        keys_, n = np.unique(p[p >= 0], return_counts=True)
        for k, v in zip(keys_.tolist(), n.tolist()):
            counts[k] = counts.get(k, 0) + v
    order = sorted(counts, key=lambda k: (-counts[k], k))
    keep, spill = order[:limit], order[limit:]
    fold = {}
    if spill:
        print(f'  note: {len(order)} colors, the {len(spill)} rarest were folded into the other {limit}')
        have = np.array([[k >> 16, k >> 8 & 255, k & 255] for k in keep])
        for k in spill:
            fold[k] = keep[int(((have - [k >> 16, k >> 8 & 255, k & 255]) ** 2).sum(1).argmin())]
    return sorted(keep), fold


def _pack(c):
    a = c.a.astype(np.int32)
    return np.where(a[..., 3] > 0, a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2], -1)


def _index(c, colors, fold):
    """Palette indexes: 0 is transparent, the colors start at 1."""
    p = _pack(c)
    for a, b in fold.items():
        p[p == a] = b
    return np.where(p < 0, 0, np.searchsorted(np.array(colors), p) + 1).astype(np.uint8)


def _place(path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    WRITTEN.append(path)
    return path


def save_png(path, c, scale=1):
    """Writes a canvas as an indexed PNG (RGBA when it has more than 255 colors), scaled up by whole pixels."""
    path = _place(path)
    seen = np.unique(_pack(c))
    if (seen >= 0).sum() > 255:
        c.image(scale).save(path, optimize=True)
        return path
    colors = [int(k) for k in seen if k >= 0]
    index = np.repeat(np.repeat(_index(c, colors, {}), scale, 0), scale, 1)
    clear = bool((index == 0).any())
    im = Image.fromarray(index if clear else index - 1)
    im.putpalette(b''.join(struct.pack('>I', k)[1:] for k in ([0] if clear else []) + colors))
    im.save(path, optimize=True, **({'transparency': 0} if clear else {}))
    return path


def save_gif(path, frames, scale=1, ms=80, check=True):
    """Writes canvases as an endless GIF with one palette for all frames.

    ms: how long a frame shows, one number or one per frame. GIF counts in steps of 10 ms, and browsers slow down
    anything under 20, so other values are refused. Frames that look the same are merged into one longer frame.
    Only the pixels that change are stored. check reopens the file and compares every frame with what went in.
    """
    path = _place(path)
    frames = list(frames)
    times = list(ms) if isinstance(ms, (list, tuple)) else [ms] * len(frames)
    if not frames or len(times) != len(frames):
        raise ValueError(f'{len(frames)} frames but {len(times)} durations')
    if any(m != int(m) or m < 20 or m % 10 for m in times):
        raise ValueError('durations must be whole multiples of 10 ms, 20 or more')
    colors, fold = _palette_of(frames, 255)
    pictures, shown = [], []
    for c, m in zip(frames, times):
        if c.w != frames[0].w or c.h != frames[0].h:
            raise ValueError('all frames must have the same size')
        i = _index(c, colors, fold)
        if pictures and np.array_equal(pictures[-1], i) and shown[-1] + m <= 655350:
            shown[-1] += int(m)
        else:
            pictures.append(i)
            shown.append(int(m))

    h, w = pictures[0].shape
    bits = max(1, (len(colors)).bit_length() - 1)  # the table holds 2 ** (bits + 1) colors
    table = b'\0\0\0' + b''.join(struct.pack('>I', k)[1:] for k in colors)
    out = [b'GIF89a', struct.pack('<HHBBB', w * scale, h * scale, 0x80 | 0x70 | bits, 0, 0),
           table.ljust(3 * 2 ** (bits + 1), b'\0'), b'\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0']
    screen = np.zeros((h, w), dtype=np.uint8)
    for n, want in enumerate(pictures):
        after = pictures[(n + 1) % len(pictures)]
        change = screen != want
        # A GIF can only take pixels away by clearing the area of the frame before, so that area has to cover them.
        vanish = (want > 0) & (after == 0)
        ys, xs = np.nonzero(change | vanish)
        x0, y0, x1, y1 = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(ys) else (0, 0, 1, 1)
        cut = (slice(y0, y1), slice(x0, x1))
        diff = np.where(change[cut], want[cut], 0).astype(np.uint8)
        data = _lzw(diff, x0, y0, scale)
        if not (want[cut] == 0).any() and change[cut].any():
            data = min(data, _lzw(want[cut], x0, y0, scale), key=len)
        clear = bool(vanish.any())
        out.append(struct.pack('<BBBBHBB', 0x21, 0xf9, 4, (2 if clear else 1) << 2 | 1, shown[n] // 10, 0, 0) + data)
        screen = want.copy()
        if clear:
            screen[cut] = 0
    path.write_bytes(b''.join(out) + b';')
    if check:
        check_gif(path, frames, scale, times, colors, fold)
    return path


def _lzw(index, x, y, scale):
    im = Image.fromarray(np.repeat(np.repeat(index, scale, 0), scale, 1))
    return b''.join(GifImagePlugin.getdata(im, (int(x) * scale, int(y) * scale)))


def check_gif(path, frames, scale, times, colors=None, fold=None):
    """Raises an error unless the GIF shows exactly these canvases for exactly these times, forever."""
    if colors is None:
        colors, fold = _palette_of(frames, 255)
    look = np.array([(0, 0, 0, 0)] + [(k >> 16, k >> 8 & 255, k & 255, 255) for k in colors], dtype=np.uint8)
    with Image.open(path) as im:
        if im.info.get('loop') != 0:
            raise AssertionError(f'{path}: does not loop forever')
        at, left = -1, 0
        for n, (c, m) in enumerate(zip(frames, times)):
            if left == 0:
                at += 1
                im.seek(at)
                left = im.info['duration']
                got = np.asarray(im.convert('RGBA'))
                if got.shape != (c.h * scale, c.w * scale, 4):
                    raise AssertionError(f'{path}: wrong size {got.shape}')
                small = got[::scale, ::scale].copy()
                if not np.array_equal(np.repeat(np.repeat(small, scale, 0), scale, 1), got):
                    raise AssertionError(f'{path}: frame {n} is not a clean upscale')
                small[small[..., 3] == 0] = 0
            if not np.array_equal(small, look[_index(c, colors, fold)]):
                raise AssertionError(f'{path}: frame {n} differs from its source')
            left -= m
            if left < 0:
                raise AssertionError(f'{path}: frame {n} has the wrong duration')
        if left or at + 1 != im.n_frames:
            raise AssertionError(f'{path}: {im.n_frames} frames, expected {at + 1}')
