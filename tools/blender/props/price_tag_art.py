#!/usr/bin/env python3
"""
Front face of the Halvorsen Home Furnishings price tag (invented store), drawn with
Pillow (system python3; run by prop_price_tag.py as a subprocess):

  python3 tools/blender/props/price_tag_art.py OUT.jpg

Manila card 5 x 8 cm (portrait, the string hole at the top). Printed in dark green:
the store name, a rule and "PRICE". Handwritten in ballpoint: the old price $249
struck through; under it the closing-down price $99 in red felt marker. The hand is
a small stroke font with per-point jitter; deterministic (fixed seed).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 320, 512                     # px (64 px / cm)
CARD = (214, 190, 140)
GREEN = (38, 70, 50)
INK = (32, 36, 58)                  # blue-black ballpoint
RED = (190, 28, 26)

# strokes in a unit cell (x 0..~0.6, y 0 bottom .. 1 top)
STROKES = {
    '$': [[(0.56, 0.84), (0.44, 0.96), (0.22, 0.98), (0.06, 0.86), (0.07, 0.66), (0.28, 0.54), (0.50, 0.44),
           (0.60, 0.26), (0.51, 0.07), (0.29, 0.0), (0.09, 0.04), (0.0, 0.15)], [(0.31, 1.12), (0.29, -0.12)]],
    '2': [[(0.02, 0.78), (0.14, 0.96), (0.38, 1.0), (0.55, 0.86), (0.52, 0.62), (0.02, 0.02), (0.60, 0.0)]],
    '4': [[(0.46, 0.0), (0.46, 1.0), (0.0, 0.32), (0.62, 0.32)]],
    '9': [[(0.55, 0.72), (0.44, 0.52), (0.24, 0.46), (0.06, 0.56), (0.03, 0.80), (0.16, 0.97), (0.38, 1.0),
           (0.55, 0.88), (0.57, 0.60), (0.52, 0.26), (0.40, 0.04), (0.20, 0.0), (0.05, 0.10)]],
    '.': [[(0.05, 0.02), (0.08, 0.0)]],
    '0': [[(0.30, 1.0), (0.10, 0.90), (0.02, 0.55), (0.08, 0.15), (0.28, 0.0), (0.48, 0.12), (0.56, 0.50),
           (0.50, 0.88), (0.30, 1.0)]],
}
ADV = {'$': 0.72, '2': 0.72, '4': 0.74, '9': 0.70, '.': 0.25, '0': 0.68}


def font(px, bold=True):
    for p in ('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % ('Bold' if bold else 'Regular'),
              '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def write(d, text, x0, ybase, size, color, width, rng, slant=0.12, rot=-0.04):
    """hand-written text: baseline ybase (px, from the top), cap height `size` px"""
    x = x0
    pts_all = []
    ca, sa = np.cos(rot), np.sin(rot)
    for ch in text:
        if ch in STROKES:
            dy = rng.normal(0, 0.03)
            sc = size * rng.uniform(0.95, 1.05)
            for st in STROKES[ch]:
                q = []
                for (px, py) in st:
                    px += rng.normal(0, 0.02)
                    py += rng.normal(0, 0.02) + dy
                    X = x + (px + py * slant) * sc
                    Y = ybase - py * sc
                    X, Y = x0 + (X - x0) * ca - (Y - ybase) * sa, ybase + (X - x0) * sa + (Y - ybase) * ca
                    q.append((X, Y))
                if len(q) > 1:
                    d.line(q, fill=color, width=width, joint='curve')
                for (X, Y) in (q[0], q[-1]):
                    r = width / 2
                    d.ellipse([X - r, Y - r, X + r, Y + r], fill=color)
                pts_all += q
        x += ADV.get(ch, 0.6) * size
    return pts_all


def main():
    out = sys.argv[1]
    rng = np.random.default_rng(14)
    im = Image.new('RGB', (W, H), CARD)
    d = ImageDraw.Draw(im)
    # printed: store name, rule, PRICE label
    f = font(26)
    t = 'HALVORSEN'
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, 92), t, fill=GREEN, font=f)
    f2 = font(13, bold=False)
    t2 = 'HOME FURNISHINGS'
    w2 = d.textlength(t2, font=f2)
    d.text(((W - w2) / 2, 124), t2, fill=GREEN, font=f2)
    d.line([(28, 152), (W - 28, 152)], fill=GREEN, width=2)
    d.text((28, 162), 'PRICE', fill=GREEN, font=font(14))
    d.line([(28, 470), (W - 28, 470)], fill=GREEN, width=1)
    d.text((28, 476), 'No. 2187', fill=GREEN, font=font(12, bold=False))
    # handwritten: old price struck through (ballpoint), new price (red marker)
    pts = write(d, '$249', 60, 262, 66, INK, 5, rng)
    xs = [p[0] for p in pts]
    d.line([(min(xs) - 10, 238), (max(xs) + 12, 222)], fill=INK, width=5)
    d.line([(min(xs) - 6, 232), (max(xs) + 8, 232 - 20)], fill=INK, width=3)
    write(d, '$99', 52, 420, 120, RED, 13, rng, slant=0.16, rot=-0.06)
    # card: fibre mottling, grubby edges, a crease, the hole + reinforcement ring shadow
    a = np.asarray(im, np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = rng.random((H // 8 + 2, W // 8 + 2)).astype(np.float32)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W + 16, H + 16), Image.BICUBIC),
                   np.float32)[:H, :W] / 255.0
    a *= (0.95 + 0.07 * g)[..., None]
    a *= (0.97 + 0.03 * rng.random((H, W)))[..., None]
    edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    a *= (1 - 0.18 * np.clip(1 - edge / 18.0, 0, 1) ** 2)[..., None]
    cr = np.exp(-((yy - 0.62 * H - 0.08 * (xx - W / 2)) / 2.0) ** 2) * 0.08
    a *= (1 - cr)[..., None]
    out_im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
    out_im.save(out, quality=92)
    print('wrote', out, out_im.size)


if __name__ == '__main__':
    main()
