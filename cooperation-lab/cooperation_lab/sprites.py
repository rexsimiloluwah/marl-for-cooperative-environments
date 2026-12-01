"""Small pictures of vans and buildings, drawn in code."""

import functools

import numpy as np
from PIL import Image, ImageDraw

SCALE = 8  # draw large, then shrink, for smooth edges
DETAIL = 3  # final pictures are this many times their nominal size


def _canvas(width, height):
    image = Image.new("RGBA", (width * SCALE, height * SCALE), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def _finish(image, width, height):
    small = image.resize((width * DETAIL, height * DETAIL), Image.LANCZOS)
    return np.asarray(small)


def _box(draw, x0, y0, x1, y1, fill, radius=0, outline=None, width=0):
    s = SCALE
    draw.rounded_rectangle(
        [x0 * s, y0 * s, x1 * s, y1 * s],
        radius=radius * s,
        fill=fill,
        outline=outline,
        width=width * s,
    )


def _circle(draw, cx, cy, r, fill, outline=None, width=0):
    s = SCALE
    draw.ellipse(
        [(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
        fill=fill,
        outline=outline,
        width=width * s,
    )


@functools.lru_cache(maxsize=None)
def van(color, loaded=True, facing_right=True):
    """A side view of a delivery van, with a crate on the roof if loaded."""
    w, h = 64, 44
    image, draw = _canvas(w, h)
    body = color
    _box(draw, 6, 14, 44, 34, body, radius=3)  # cargo box
    _box(draw, 42, 20, 58, 34, body, radius=4)  # cab
    _box(draw, 46, 22, 55, 28, (210, 230, 245, 255), radius=1)  # window
    _box(draw, 6, 28, 58, 31, (255, 255, 255, 90))  # stripe
    for cx in (16, 48):
        _circle(draw, cx, 36, 6, (45, 49, 51, 255))
        _circle(draw, cx, 36, 2.5, (190, 190, 190, 255))
    if loaded:
        _box(draw, 14, 4, 34, 14, (200, 154, 108, 255), radius=1)
        draw.line(
            [(14 * SCALE, 9 * SCALE), (34 * SCALE, 9 * SCALE)],
            fill=(150, 110, 70, 255),
            width=SCALE,
        )
    image = image if facing_right else image.transpose(Image.FLIP_LEFT_RIGHT)
    return _finish(image, w, h)


@functools.lru_cache(maxsize=None)
def clinic(state="open"):
    """A small clinic: red cross when open, a tick when served."""
    w, h = 60, 56
    image, draw = _canvas(w, h)
    wall = (233, 229, 222, 255) if state != "closed" else (205, 205, 210, 255)
    roof = (168, 164, 156, 255)
    _box(draw, 8, 20, 52, 52, wall, radius=2)
    s = SCALE
    draw.polygon(
        [(4 * s, 22 * s), (30 * s, 6 * s), (56 * s, 22 * s)], fill=roof
    )
    _box(draw, 26, 38, 34, 52, (120, 110, 100, 255), radius=1)  # door
    for x in (13, 41):
        _box(draw, x, 28, x + 7, 35, (200, 222, 240, 255), radius=1)
    if state == "open":
        _box(draw, 27, 11, 33, 23, (214, 90, 69, 255))
        _box(draw, 24, 14, 36, 20, (214, 90, 69, 255))
    elif state == "served":
        _circle(draw, 30, 16, 7, (61, 125, 42, 255))
        draw.line(
            [(26 * s, 16 * s), (29 * s, 19 * s), (34 * s, 13 * s)],
            fill=(255, 255, 255, 255),
            width=2 * s,
        )
    else:
        _box(draw, 18, 13, 42, 19, (150, 150, 155, 255), radius=1)
    return _finish(image, w, h)


@functools.lru_cache(maxsize=None)
def depot():
    """A warehouse with a roll-up door."""
    w, h = 64, 52
    image, draw = _canvas(w, h)
    s = SCALE
    _box(draw, 6, 18, 58, 50, (179, 174, 165, 255), radius=2)
    draw.polygon(
        [(2 * s, 20 * s), (32 * s, 4 * s), (62 * s, 20 * s)],
        fill=(140, 136, 128, 255),
    )
    _box(draw, 20, 28, 44, 50, (90, 86, 80, 255), radius=1)
    for y in range(31, 50, 4):
        draw.line(
            [(21 * s, y * s), (43 * s, y * s)],
            fill=(120, 116, 110, 255),
            width=s,
        )
    return _finish(image, w, h)


@functools.lru_cache(maxsize=None)
def tree():
    """A simple tree for decoration."""
    w, h = 28, 40
    image, draw = _canvas(w, h)
    _box(draw, 12, 26, 16, 38, (111, 90, 70, 255))
    s = SCALE
    draw.polygon(
        [(3 * s, 30 * s), (14 * s, 2 * s), (25 * s, 30 * s)],
        fill=(93, 122, 88, 255),
    )
    return _finish(image, w, h)
