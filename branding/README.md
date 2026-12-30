# Branding

Every picture of Hidden Talents: the banner, the logo, the section headers, the badges, the footer, the scenes and the
items. They are drawn in Python, one art pixel at a time, and scaled up with nearest neighbor. There are no source
images. To change a picture, change the code and render it again.

## Rendering

You need Python 3 with Pillow and numpy.

```bash
python3 -m pip install pillow numpy
```

```bash
python3 branding/render.py                # everything
python3 branding/render.py banner footer  # only these
python3 branding/render.py --out /tmp/x   # write somewhere else
```

It runs up to three modules at once and prints the size of every file it wrote. The same code always gives the same
bytes, so git only shows the pictures that really changed.

## What is in this folder

| File | What it is for |
| --- | --- |
| [`render.py`](render.py) | Runs the modules below |
| [`src/kit.py`](src/kit.py) | Palette, canvas, dithering, light, sprites, text, movement, PNG and GIF export |
| [`src/stage.py`](src/stage.py) | The theatre: curtains, floor, footlights, spotlight, backdrop, audience, bulb sign |
| [`src/fonts/`](src/fonts) | Jersey 10, Pixelify Sans and Silkscreen, under the [SIL Open Font License](src/fonts/OFL.txt) |

Each of these modules has one function, `render(out)`, that writes its pictures into this folder. `render.py` skips the
ones that don't exist.

| Module in `src/` | What it draws |
| --- | --- |
| `banner` | The wide picture at the top of the README and the CurseForge page: `banner.gif` and `banner.png` |
| `logo` | The project icon: `logo.png`, and `logo.gif` that moves |
| `headers` | The strip above each section, in `headers/` |
| `badges` | Loaders, versions and links, in `badges/` |
| `footer` | The closing picture: `footer.gif` |
| `scenes` | Talents at work, in `scenes/`, and the three steps of `how-it-works.gif` |
| `items_a`, `items_b`, `items_c` | The 28 items, in `items/` |

## A tiny example

Save this as `src/gem.py`, add `'gem'` to `NAMES` in `render.py`, and run `python3 branding/render.py gem`:

```python
from kit import loop, pulse, save_gif, sprite
from stage import Stage, shadow

GEM = sprite('''
..ab..
.aabc.
aabbcc
.bbcc.
..bc..
''', {'a': 'sculk4', 'b': 'sculk3', 'c': 'sculk1'}, outline='ink')


def render(out):
    stage = Stage(160, 80)
    frames = []
    for t in loop(24):
        lift = 5 * pulse(t, 2)
        c = stage.back(t)
        shadow(c, stage.cx, stage.mark, 5, lift)
        c.center(GEM, stage.cx, stage.mark - lift)
        frames.append(stage.front(c, t))
    save_gif(out / 'gem.gif', frames, scale=5, ms=80)
```

## The kit

**Colors** have names: `ink`, `white` and twelve ramps from dark to light, such as `velvet0` to `velvet5`. The ramps
are `velvet`, `wood`, `gold`, `cream`, `night`, `haze`, `chorus`, `sculk`, `sea`, `leaf`, `stone` and `ice`. A hex
string works wherever a name does. `ramp('gold')` lists the names in a ramp.

**Canvas(w, h, fill)** is a small picture with hard edges, no half-transparent pixels. The methods return the canvas.

| Method | What it does |
| --- | --- |
| `px`, `rect`, `frame`, `line`, `disc`, `ellipse`, `ring`, `poly` | Plain shapes |
| `paint(mask, color)` | Fills a numpy mask. `grid()` gives `x`, `y` and the dither thresholds to build one |
| `gradient`, `radial`, `field` | Dithered fills between any number of tones. `soft` below 1 gives flatter bands |
| `light(amount)`, `glow` | Moves pixels up their ramp, or down when negative. No new colors appear |
| `blit`, `center` | Draws another canvas: by its corner, or standing on a spot. With `flip`, `mask`, `alpha`, `tint` |
| `outlined`, `shadowed`, `flipped`, `turned`, `trimmed`, `crop`, `copy` | Return a new canvas |

**Sprites:** `sprite(rows, legend, outline='ink')` as above. `.` is transparent and `#` is ink. `shaded(mask, tones)`
makes a rounded, lit shape from a mask. House rules: three to four tones, light from the top left, an ink outline.

**Text:** `text(c, x, y, 'words', color, font, outline, shadow, align)`. The fonts are `title` (10 pixels tall), `text`
(7), `small` and `label` (5, capitals only). `wordmark('Hidden Talents', 'cream gold', scale=2)` returns a canvas with a
gradient, a bright top edge, thickness, an ink outline and a shadow. Give it one style, or one per word.

**Movement:** `t` runs from 0 up to 1 over a loop, and `loop(n)` gives one `t` per frame. `wave`, `pulse`, `pingpong`,
`flicker` and `keys` always end where they began, as long as `cycles` is a whole number. `span(t, a, b, ease)` is for
one-off moves. `motes`, `burst` and `sparkle` draw particles; `Random(seed)` is the only source of chance.

**Saving:** `save_png(path, canvas, scale)` and `save_gif(path, frames, scale, ms)`. A GIF gets one palette for all
frames, up to 255 colors plus transparent, and stores only what changes. After saving, it is opened again and every
frame is compared with its source. Light that flickers over a large area is what makes a GIF big: `shimmer=0` on
`spotlight` or fewer frames help most.

## The stage

`Stage(w, h)` puts a whole theatre together at any size. Call `back(t)`, draw the performers on `(cx, mark)`, then call
`front(c, t)`. `front(..., open=0)` closes the curtains. `seats=0` leaves out the audience, `lights=0` the footlights,
`curtains=0` the side curtains and `top=0` the valance. Every piece can also be used on its own: `backdrop`, `floor`,
`curtain`, `valance`, `spotlight`, `lamp`, `footlights`, `audience`, `marquee`, `tassel` and `shadow`.
