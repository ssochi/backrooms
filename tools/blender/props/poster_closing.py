#!/usr/bin/env python3
"""
The "CLOSING DOWN" poster of Halvorsen Home Furnishings (invented store), drawn with
Pillow (system python3; Blender's bundled Python has no PIL, so the sign builders run
this as a subprocess):

  python3 tools/blender/props/poster_closing.py OUT.jpg [--width 724]

Portrait, ISO proportions (1 : 1.414, e.g. A2 0.42 x 0.594 m). Bold condensed
sans-serif: "CLOSING DOWN" big in red, "LAST DAYS · EVERYTHING MUST GO" smaller in
black, "HALVORSEN HOME FURNISHINGS" small at the bottom, on yellow poster paper. Aged:
sun-faded from the top right (the window side), quarter-folded (two creases with
cracked ink), a few wrinkles, grime toward the edges, old tape marks, paper grain.
Deterministic (fixed seeds).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIRS = ['/usr/share/fonts/truetype/liberation', '/usr/share/fonts/truetype/dejavu',
             '/usr/share/fonts/truetype/freefont']
FONTS = ['LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf', 'FreeSansBold.ttf']

PAPER = (242, 211, 58)        # poster yellow
RED = (205, 30, 24)
BLACK = (24, 22, 20)


def font(px):
    for d in FONT_DIRS:
        for f in FONTS:
            p = os.path.join(d, f)
            if os.path.exists(p):
                return ImageFont.truetype(p, px)
    raise SystemExit('no bold sans-serif TrueType font found')


def text_block(text, height, width, color, squeeze=0.78, track=0.0):
    """render text as an RGBA image: cap height `height` px, condensed by `squeeze`,
    then fitted to at most `width` px wide"""
    f = font(int(height * 1.45))
    l, t, r, b = f.getbbox(text)
    pad = int(height * 0.2)
    im = Image.new('L', (r - l + 2 * pad + int(track * len(text)), b - t + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    if track:
        x = pad
        for ch in text:
            d.text((x - l, pad - t), ch, fill=255, font=f)
            x += f.getlength(ch) + track
    else:
        d.text((pad - l, pad - t), text, fill=255, font=f)
    im = im.crop(im.getbbox())
    w, h = im.size
    sx = squeeze * height / h
    nw, nh = int(w * sx), int(height)
    if nw > width:
        nw = width
    im = im.resize((nw, nh), Image.LANCZOS)
    out = Image.new('RGBA', im.size, color + (0,))
    out.putalpha(im)
    return out


def paste_center(canvas, block, cy):
    W = canvas.size[0]
    canvas.alpha_composite(block, ((W - block.size[0]) // 2, int(cy - block.size[1] / 2)))


def noise(shape, scale, rng, octaves=4):
    """smooth value noise in 0..1 (sum of upsampled random grids)"""
    h, w = shape
    acc = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gs = max(2, int(scale * 2 ** o))
        g = rng.random((gs, max(2, int(gs * w / h)))).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


def draw_poster(W=1448):
    H = int(round(W * 1.4142))
    im = Image.new('RGBA', (W, H), PAPER + (255,))
    d = ImageDraw.Draw(im)
    m = int(W * 0.045)
    # border: thick red frame with a thin black line inside
    d.rectangle([m, m, W - m, H - m], outline=RED, width=int(W * 0.022))
    mi = m + int(W * 0.035)
    d.rectangle([mi, mi, W - mi, H - mi], outline=BLACK, width=max(2, int(W * 0.004)))
    inner = W - 2 * mi - int(W * 0.06)
    # CLOSING / DOWN
    paste_center(im, text_block('CLOSING', int(H * 0.195), inner, RED, squeeze=0.80), H * 0.215)
    paste_center(im, text_block('DOWN', int(H * 0.195), inner, RED, squeeze=0.80), H * 0.445)
    # black rules around LAST DAYS · EVERYTHING MUST GO
    for y in (int(H * 0.588), int(H * 0.742)):
        d.rectangle([mi + int(W * 0.06), y, W - mi - int(W * 0.06), y + int(H * 0.008)], fill=BLACK)
    paste_center(im, text_block('LAST DAYS \u00b7 EVERYTHING MUST GO', int(H * 0.075), int(inner * 0.96), BLACK,
                                squeeze=0.80), H * 0.667)
    # store name, small
    paste_center(im, text_block('HALVORSEN HOME FURNISHINGS', int(H * 0.028), int(inner * 0.82), BLACK,
                                squeeze=1.0, track=W * 0.006), H * 0.855)
    return im.convert('RGB')


def age(im, seed=5):
    rng = np.random.default_rng(seed)
    a = np.asarray(im, np.float32) / 255.0
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    # sun fade from the top right: inks lighten and desaturate, paper bleaches
    fade = np.clip(0.55 * (u * 0.7 + (1 - v) * 0.7) - 0.05, 0, 1) ** 1.2
    fade *= 0.75 + 0.25 * noise((H, W), 3, rng)
    lum = (a * np.array([0.3, 0.59, 0.11])).sum(-1, keepdims=True)
    faded = a * 0.38 + lum * 0.25 + 0.36
    a = a * (1 - fade[..., None] * 0.75) + faded * (fade[..., None] * 0.75)
    # paper grain + mottling
    a *= (0.97 + 0.03 * noise((H, W), 60, rng, 2))[..., None]
    a *= (0.95 + 0.05 * noise((H, W), 6, rng))[..., None]
    # quarter folds: a ridge line with a light and a dark side, ink cracked along the fold
    def crease(dist, width):
        ridge = np.exp(-(dist / width) ** 2)
        side = np.tanh(dist / (width * 2.0)) * np.exp(-(dist / (width * 4)) ** 2)
        return ridge, side
    cracks = noise((H, W), 220, rng, 1) > 0.74
    for dist, wdt in ((xx - W * 0.5 + 3 * np.sin(yy / 90.0), W * 0.0035), (yy - H * 0.5, W * 0.0035)):
        ridge, side = crease(dist, wdt)
        a *= (1 + 0.10 * side)[..., None]
        a = a * (1 - 0.06 * ridge[..., None])
        crack = (np.abs(dist) < wdt * 1.2) & cracks
        a = np.where(crack[..., None], a * 0.6 + 0.4 * np.array([0.93, 0.88, 0.70]), a)
    # wrinkles near two corners
    for (cx, cy, ang) in ((0.08, 0.95, 0.7), (0.93, 0.06, 2.4), (0.15, 0.10, -0.6)):
        for k in range(5):
            t = ang + rng.normal(0, 0.25)
            ox, oy = cx * W + rng.normal(0, W * 0.03), cy * H + rng.normal(0, H * 0.02)
            dd = (xx - ox) * np.sin(t) - (yy - oy) * np.cos(t)
            along = (xx - ox) * np.cos(t) + (yy - oy) * np.sin(t)
            L = W * rng.uniform(0.05, 0.12)
            m = np.exp(-(dd / (W * 0.002)) ** 2) * np.clip(1 - np.abs(along) / L, 0, 1)
            a *= (1 - 0.07 * m)[..., None]
    # grime toward the edges, a couple of fingerprint-ish smudges
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    g = np.clip(1 - edge / 0.06, 0, 1) ** 2 * (0.5 + 0.5 * noise((H, W), 12, rng))
    a = a * (1 - 0.22 * g[..., None]) + np.array([0.35, 0.30, 0.22]) * (0.22 * g[..., None]) * 0.5
    for (cx, cy, r) in ((0.82, 0.62, 0.035), (0.20, 0.80, 0.03)):
        dd = np.hypot((u - cx) * W / H, v - cy)
        sm = np.clip(1 - dd / r, 0, 1) * noise((H, W), 40, rng, 2)
        a *= (1 - 0.10 * sm)[..., None]
    # old tape marks in the corners (yellowed adhesive from an earlier hanging)
    for (cx, cy) in ((0.035, 0.03), (0.965, 0.03), (0.035, 0.97), (0.965, 0.97)):
        dd = np.maximum(np.abs(u - cx) * 1.0, np.abs(v - cy) * W / H * 1.6)
        tm = (dd < 0.03) * (0.5 + 0.5 * noise((H, W), 30, rng, 2))
        a = a * (1 - 0.18 * tm[..., None]) + np.array([0.62, 0.48, 0.22]) * (0.18 * tm[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    out = sys.argv[1]
    w = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 724
    im = draw_poster(w * 2)
    im = im.resize((w, int(round(w * 1.4142))), Image.LANCZOS)
    im = age(im)
    im = im.filter(ImageFilter.GaussianBlur(0.4))
    im.save(out, quality=92)
    print('wrote', out, im.size)


if __name__ == '__main__':
    main()
