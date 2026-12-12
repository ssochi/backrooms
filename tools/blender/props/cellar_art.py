#!/usr/bin/env python3
"""
Pillow artwork for the cellar props (system python3 + Pillow + numpy; Blender's bundled
Python has no PIL, so the builders run this as a subprocess, see props_lib_cellar.art):

  python3 tools/blender/props/cellar_art.py cassette OUT.jpg   # recorder: cassette face + key legends
  python3 tools/blender/props/cellar_art.py floral OUT.jpg     # mattress ticking, seamless tile
  python3 tools/blender/props/cellar_art.py paint OUT.jpg      # 1-gallon paint can wrap label

cassette (1024 x 768): rows 0..650 = the face of a C60 cassette seen from above (100.4 x
  63.8 mm, smoke shell, cream paper label with a printed header stripe, "A" side box and
  lines; handwritten in blue ballpoint "M. — 3"; the dumbbell window shows the brown tape
  packs and white hubs); rows 651..767 = the recorder's key legend strip (five columns:
  REC, PLAY, REW, FF, STOP/EJ, symbol over text) on the black body.
floral (512 x 512, tiles): 1970s mattress ticking, dusty-blue six-petal flowers, sage leaves
  on a curling vine, rose buds and dot sprigs on cream, fine woven grain.
paint (1024 x 256): wrap label, u = 0.5 faces the front: LATEX / FLAT WALL PAINT /
  INTERIOR, an avocado colour chip, ONE GALLON, three 1970s stripes; directions and
  caution blocks round the back.
No brand names. Deterministic (fixed seeds).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIRS = ['/usr/share/fonts/truetype/liberation', '/usr/share/fonts/truetype/dejavu',
             '/usr/share/fonts/truetype/freefont']


def font(px, bold=True, cond=False):
    names = (['LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf', 'FreeSansBold.ttf'] if bold else
             ['LiberationSans-Regular.ttf', 'DejaVuSans.ttf', 'FreeSans.ttf'])
    for d in FONT_DIRS:
        for f in names:
            p = os.path.join(d, f)
            if os.path.exists(p):
                return ImageFont.truetype(p, int(px))
    return ImageFont.load_default()


def text_center(d, xy, text, f, fill, anchor='mm'):
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def text_fit(im, box, text, f, fill, squeeze=1.0):
    """draw text centred in box (x0, y0, x1, y1), condensed horizontally by `squeeze`"""
    x0, y0, x1, y1 = box
    l, t, r, b = f.getbbox(text)
    w, h = r - l, b - t
    tmp = Image.new('L', (w + 8, h + 8), 0)
    ImageDraw.Draw(tmp).text((4 - l, 4 - t), text, font=f, fill=255)
    nw = max(1, int((w + 8) * squeeze))
    if nw > x1 - x0:
        nw = int(x1 - x0)
    tmp = tmp.resize((nw, h + 8), Image.LANCZOS)
    col = Image.new('RGBA', tmp.size, fill + (0,))
    col.putalpha(tmp)
    im.alpha_composite(col, (int((x0 + x1 - nw) / 2), int((y0 + y1 - h - 8) / 2)))


def catmull(pts, n=12):
    """Catmull-Rom spline through pts (list of (x, y)), n samples per segment"""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[i - 1]), np.array(P[i]), np.array(P[i + 1]), np.array(P[i + 2]))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(np.array(pts[-1]))
    return out


def noise2(shape, cells, rng, octaves=3):
    h, w = shape
    acc = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gs = max(2, int(cells * 2 ** o))
        g = rng.random((gs, max(2, int(gs * w / h)))).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


# =============================================================================
# cassette face + key legends
# =============================================================================
# handwriting strokes, letter units (cap height 1, x right, y up)
HAND = [
    ('M', [[(0.0, 0.0), (0.05, 0.55), (0.12, 1.0), (0.22, 0.70), (0.38, 0.30), (0.50, 0.62), (0.64, 1.02),
            (0.70, 0.58), (0.76, 0.0)]]),
    ('.', 'dot', (0.98, 0.03)),
    ('-', [[(1.42, 0.44), (1.90, 0.47), (2.40, 0.48)]]),
    ('3', [[(2.80, 0.84), (2.95, 0.99), (3.20, 1.00), (3.33, 0.84), (3.24, 0.64), (3.02, 0.55), (3.01, 0.55),
            (3.28, 0.47), (3.38, 0.26), (3.25, 0.06), (2.98, -0.02), (2.76, 0.10)]]),
]


def ballpoint(size, origin, cap, slant, seed=11):
    """ink coverage mask (L) of the handwriting: thin uneven ballpoint line"""
    rng = np.random.default_rng(seed)
    W, H = size
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    ox, oy = origin

    def tx(x, y):
        return (ox + (x + slant * y) * cap, oy - y * cap)
    base_w = cap * 0.036
    for item in HAND:
        if item[1] == 'dot':
            x, y = item[2]
            cx, cy = tx(x, y)
            r = base_w * 1.25
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=235)
            continue
        for stroke in item[1]:
            pts = [tx(x + rng.normal(0, 0.012), y + rng.normal(0, 0.012)) for (x, y) in stroke]
            path = catmull(pts, 16)
            nseg = len(path)
            for i, p in enumerate(path):
                t = i / max(1, nseg - 1)
                # pressure: lighter at the start/end of a stroke, small random skips
                pr = 0.75 + 0.25 * math.sin(math.pi * min(1.0, t * 1.4))
                r = base_w * (0.85 + 0.2 * pr)
                ink = int(255 * min(1.0, 0.55 + 0.45 * pr) * (0.8 if rng.random() < 0.06 else 1.0))
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=ink)
    return m


def cassette(out):
    SS = 2
    W, H = 1024 * SS, 768 * SS
    CH = 651 * SS                       # cassette rows
    s = W / 100.4                       # px per mm
    im = Image.new('RGBA', (W, H), (20, 20, 20, 255))
    d = ImageDraw.Draw(im)

    def mm(x, y):
        return (x * s, y * s)

    def rect_mm(x0, y0, x1, y1, **kw):
        d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], **kw)

    # ---------------------------------------------------------------- shell
    d.rectangle([0, 0, W, CH], fill=(30, 29, 30))
    d.rounded_rectangle([0.4 * s, 0.4 * s, 100.0 * s, 63.4 * s], radius=1.6 * s, outline=(52, 50, 50),
                        width=int(0.35 * s))
    # lower trapezoid (tape opening area) with its raised border
    trap = [mm(14.0, 63.8), mm(18.5, 49.2), mm(81.9, 49.2), mm(86.4, 63.8)]
    d.polygon(trap, fill=(24, 23, 24), outline=(58, 56, 56))
    for x in (33.0, 67.4):                       # guide holes
        d.ellipse([(x - 1.6) * s, (57.5 - 1.6) * s, (x + 1.6) * s, (57.5 + 1.6) * s], fill=(8, 8, 8))
    # ---------------------------------------------------------------- label paper
    lab = (7.0, 3.0, 93.4, 47.2)
    d.rounded_rectangle([lab[0] * s, lab[1] * s, lab[2] * s, lab[3] * s], radius=1.8 * s, fill=(236, 229, 207))
    # printed header stripe + thin rule
    rect_mm(7.0, 5.0, 93.4, 8.6, fill=(206, 86, 40))
    rect_mm(7.0, 8.6, 93.4, 9.5, fill=(150, 56, 32))
    rect_mm(7.0, 9.9, 93.4, 10.25, fill=(206, 86, 40))
    # side box with "A"
    d.rectangle([9.0 * s, 12.0 * s, 16.0 * s, 19.5 * s], outline=(58, 52, 46), width=int(0.35 * s))
    text_center(d, mm(12.5, 15.85), 'A', font(6.4 * s), (58, 52, 46))
    # writing line for the title, short line under it
    rect_mm(18.5, 19.4, 91.5, 19.6, fill=(150, 140, 120))
    # "C60" and the tape type, small print under the window
    f_small = font(2.3 * s, bold=False)
    text_center(d, mm(83.5, 41.0), 'C60', font(4.6 * s), (58, 52, 46))
    d.text(mm(10.0, 38.6), 'NORMAL POSITION  TYPE I', font=f_small, fill=(90, 82, 70))
    d.text(mm(10.0, 42.0), 'IEC I / 120µs EQ', font=f_small, fill=(90, 82, 70))
    rect_mm(9.0, 36.4, 77.0, 36.6, fill=(160, 150, 130))
    # ---------------------------------------------------------------- window cutout: tape packs + hubs
    hubs = [(28.95, 27.6), (71.45, 27.6)]
    win = Image.new('L', (W, H), 0)
    wd = ImageDraw.Draw(win)
    wd.rounded_rectangle([hubs[0][0] * s, 21.2 * s, hubs[1][0] * s, 34.0 * s], radius=2.0 * s, fill=255)
    for (x, y) in hubs:
        wd.ellipse([(x - 7.2) * s, (y - 7.2) * s, (x + 7.2) * s, (y + 7.2) * s], fill=255)
    inner = Image.new('RGBA', (W, H), (34, 31, 30, 255))
    di = ImageDraw.Draw(inner)
    for (x, y), rp in zip(hubs, (16.5, 11.0)):       # tape packs (more on the left: side A part-played)
        di.ellipse([(x - rp) * s, (y - rp) * s, (x + rp) * s, (y + rp) * s], fill=(84, 54, 34))
        for k in range(6):                            # winding rings
            rr = rp - 1.2 - k * (rp - 7) / 6
            di.ellipse([(x - rr) * s, (y - rr) * s, (x + rr) * s, (y + rr) * s], outline=(96, 63, 40),
                       width=max(1, int(0.12 * s)))
    # tape running across the bottom of the window between the packs
    di.rectangle([hubs[0][0] * s, 33.0 * s, hubs[1][0] * s, 33.6 * s], fill=(80, 52, 33))
    for (x, y) in hubs:
        di.ellipse([(x - 6.0) * s, (y - 6.0) * s, (x + 6.0) * s, (y + 6.0) * s], fill=(222, 219, 210))
        di.ellipse([(x - 4.0) * s, (y - 4.0) * s, (x + 4.0) * s, (y + 4.0) * s], fill=(20, 20, 20))
        for k in range(6):                            # drive teeth
            a = k * math.pi / 3 + 0.3
            tx_, ty_ = x + 3.6 * math.cos(a), y + 3.6 * math.sin(a)
            di.ellipse([(tx_ - 0.85) * s, (ty_ - 0.85) * s, (tx_ + 0.85) * s, (ty_ + 0.85) * s],
                       fill=(222, 219, 210))
    # smoky window plastic: darken + a faint diagonal highlight
    arr = np.asarray(inner, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hl = np.exp(-((xx - yy * 1.6 - 0.32 * W) / (0.02 * W)) ** 2) * 0.10
    arr[..., :3] = arr[..., :3] * 0.82 + hl[..., None] * 255
    inner = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    im = Image.composite(inner, im, win)
    d = ImageDraw.Draw(im)
    # cutout edge shadow on the label
    edge = win.filter(ImageFilter.MaxFilter(5)).point(lambda v: 255 if v > 0 else 0)
    ring = Image.eval(Image.merge('L', [edge]), lambda v: v)
    ring = Image.composite(Image.new('L', (W, H), 0), ring, win)
    im = Image.composite(Image.new('RGBA', (W, H), (70, 64, 56, 255)), im, ring)
    d = ImageDraw.Draw(im)
    # ---------------------------------------------------------------- screws
    for (x, y) in ((3.4, 3.4), (97.0, 3.4), (3.4, 60.4), (97.0, 60.4), (50.2, 58.2)):
        d.ellipse([(x - 1.35) * s, (y - 1.35) * s, (x + 1.35) * s, (y + 1.35) * s], fill=(150, 150, 146))
        d.line([((x - 0.9) * s, y * s), ((x + 0.9) * s, y * s)], fill=(60, 60, 58), width=int(0.3 * s))
    # ---------------------------------------------------------------- handwriting (blue ballpoint)
    ink = ballpoint((W, H), (21.5 * s, 18.6 * s), 8.6 * s, 0.16)
    blue = Image.new('RGBA', (W, H), (32, 48, 138, 255))
    im = Image.composite(blue, im, ink.point(lambda v: int(v * 0.92)))
    # ---------------------------------------------------------------- key legend strip
    d = ImageDraw.Draw(im)
    y0, y1 = CH, H
    d.rectangle([0, y0, W, y1], fill=(28, 28, 28))
    names = ['REC', 'PLAY', 'REW', 'FF', 'STOP/EJ']
    col = (214, 212, 204)
    cw = W / 5
    sy = y0 + (y1 - y0) * 0.30
    sz = (y1 - y0) * 0.16
    for i, nm in enumerate(names):
        cx = cw * (i + 0.5)
        if nm == 'REC':
            d.ellipse([cx - sz, sy - sz, cx + sz, sy + sz], fill=(205, 40, 32))
        elif nm == 'PLAY':
            d.polygon([(cx - sz, sy - sz), (cx + sz, sy), (cx - sz, sy + sz)], fill=col)
        elif nm == 'REW':
            for o in (-sz, sz * 0.9):
                d.polygon([(cx + o + sz, sy - sz), (cx + o - sz * 0.1, sy), (cx + o + sz, sy + sz)], fill=col)
        elif nm == 'FF':
            for o in (-sz * 0.9, sz):
                d.polygon([(cx + o - sz, sy - sz), (cx + o + sz * 0.1, sy), (cx + o - sz, sy + sz)], fill=col)
        else:
            d.rectangle([cx - sz * 1.9, sy - sz * 0.85, cx - sz * 0.25, sy + sz * 0.85], fill=col)
            d.polygon([(cx + sz * 0.3, sy + sz * 0.15), (cx + sz * 1.15, sy - sz * 0.9),
                       (cx + sz * 2.0, sy + sz * 0.15)], fill=col)
            d.rectangle([cx + sz * 0.3, sy + sz * 0.45, cx + sz * 2.0, sy + sz * 0.85], fill=col)
        text_fit(im, (cx - cw * 0.46, y0 + (y1 - y0) * 0.55, cx + cw * 0.46, y0 + (y1 - y0) * 0.92), nm,
                 font((y1 - y0) * 0.36), col, squeeze=0.9)
    # ---------------------------------------------------------------- age: yellowing, grime, blur
    im = im.convert('RGB').resize((1024, 768), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    rng = np.random.default_rng(4)
    g = noise2((768, 1024), 6, rng)
    a = a * (0.94 + 0.06 * g)[..., None]
    a[:651] = a[:651] * np.array([1.0, 0.985, 0.94])
    # a greasy thumb smudge on the label, lower right
    yy, xx = np.mgrid[0:768, 0:1024].astype(np.float32)
    sm = np.exp(-(((xx - 820) / 70) ** 2 + ((yy - 330) / 50) ** 2)) * noise2((768, 1024), 40, rng, 2)
    a = a * (1 - 0.12 * sm)[..., None]
    out_im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
    out_im.save(out, quality=92)
    print('wrote', out, out_im.size)


# =============================================================================
# floral ticking (seamless tile)
# =============================================================================
def floral(out, size=512):
    SS = 4
    N = size * SS
    rng = np.random.default_rng(8)
    GROUND = (233, 226, 205)
    BLUE, BLUE_D = (122, 144, 178), (78, 98, 140)
    SAGE, SAGE_D = (146, 158, 116), (102, 116, 82)
    ROSE, ROSE_D = (204, 150, 146), (160, 100, 98)
    TAN = (196, 162, 112)
    im = Image.new('RGB', (N, N), GROUND)
    d = ImageDraw.Draw(im)

    def wrapped(fn, x, y):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                fn((x + ox) * N, (y + oy) * N)

    def ellipse_poly(cx, cy, a, b, ang, n=28):
        return [(cx + a * math.cos(t) * math.cos(ang) - b * math.sin(t) * math.sin(ang),
                 cy + a * math.cos(t) * math.sin(ang) + b * math.sin(t) * math.cos(ang))
                for t in (2 * math.pi * k / n for k in range(n))]

    def leaf_poly(cx, cy, ln, wd, ang, n=16):
        pts = []
        for k in range(n + 1):
            t = k / n
            x = (t - 0.5) * ln
            y = wd * math.sin(math.pi * t) ** 0.9 * 0.5
            pts.append((x, y))
        for k in range(n - 1, 0, -1):
            t = k / n
            pts.append(((t - 0.5) * ln, -wd * math.sin(math.pi * t) ** 0.9 * 0.5))
        ca, sa = math.cos(ang), math.sin(ang)
        return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for (x, y) in pts]

    def stem(points, w):
        def fn(ox, oy):
            pts = [(ox + x * N, oy + y * N) for (x, y) in catmull(points, 10)]
            d.line(pts, fill=SAGE_D, width=int(w * N), joint='curve')
        return fn

    def flower(cx, cy, r, rot, n=6, fill=BLUE, line=BLUE_D):
        def fn(ox, oy):
            X, Y = ox, oy
            for k in range(n):
                a = rot + k * 2 * math.pi / n
                px, py = X + math.cos(a) * r * 0.55 * N, Y + math.sin(a) * r * 0.55 * N
                poly = ellipse_poly(px, py, r * 0.55 * N, r * (1.8 / n) * N, a)
                d.polygon(poly, fill=fill, outline=line)
                # petal vein
                d.line([(X + math.cos(a) * r * 0.2 * N, Y + math.sin(a) * r * 0.2 * N),
                        (X + math.cos(a) * r * 0.85 * N, Y + math.sin(a) * r * 0.85 * N)], fill=line,
                       width=max(1, int(0.004 * N)))
            rc = r * 0.26 * N
            d.ellipse([X - rc, Y - rc, X + rc, Y + rc], fill=TAN, outline=(150, 118, 74), width=int(0.003 * N))
            for k in range(7):
                a = k * 2 * math.pi / 7
                dx, dy = math.cos(a) * rc * 0.55, math.sin(a) * rc * 0.55
                q = 0.006 * N
                d.ellipse([X + dx - q, Y + dy - q, X + dx + q, Y + dy + q], fill=(150, 118, 74))
        wrapped(fn, cx, cy)

    def leaf(cx, cy, ln, wd, ang):
        def fn(ox, oy):
            d.polygon(leaf_poly(ox, oy, ln * N, wd * N, ang), fill=SAGE, outline=SAGE_D)
            ca, sa = math.cos(ang), math.sin(ang)
            d.line([(ox - ca * ln * 0.45 * N, oy - sa * ln * 0.45 * N), (ox + ca * ln * 0.45 * N, oy + sa * ln * 0.45 * N)],
                   fill=SAGE_D, width=max(1, int(0.003 * N)))
        wrapped(fn, cx, cy)

    def bud(cx, cy, r):
        def fn(ox, oy):
            rr = r * N
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=ROSE, outline=ROSE_D, width=int(0.003 * N))
            for k in range(3):
                q = rr * (0.75 - k * 0.22)
                d.arc([ox - q, oy - q * 0.9, ox + q, oy + q * 0.9], 200 + k * 40, 340 + k * 40, fill=ROSE_D,
                      width=max(1, int(0.004 * N)))
        wrapped(fn, cx, cy)

    def dots(cx, cy, r):
        def fn(ox, oy):
            for k in range(3):
                a = k * 2 * math.pi / 3 + 0.4
                q = r * N
                x, y = ox + math.cos(a) * q * 1.6, oy + math.sin(a) * q * 1.6
                d.ellipse([x - q, y - q, x + q, y + q], fill=BLUE_D)
        wrapped(fn, cx, cy)

    # vine: a curling stem through the tile (wraps at the edges)
    vine = [(-0.05, 0.62), (0.10, 0.48), (0.25, 0.30), (0.42, 0.18), (0.60, 0.20), (0.75, 0.32), (0.88, 0.52),
            (1.05, 0.62)]
    wrapped(stem(vine, 0.007), 0.0, 0.0)
    vine2 = [(0.30, 1.05), (0.42, 0.90), (0.62, 0.80), (0.75, 0.80), (0.90, 0.92), (1.0, 1.05)]
    wrapped(stem(vine2, 0.006), 0.0, 0.0)
    vine2b = [(x, y - 1.0) for (x, y) in vine2]
    wrapped(stem(vine2b, 0.006), 0.0, 0.0)
    for (x, y, ln, wd, a) in ((0.12, 0.45, 0.12, 0.05, -0.9), (0.36, 0.17, 0.11, 0.05, 0.4),
                              (0.52, 0.13, 0.12, 0.05, -0.3), (0.84, 0.40, 0.11, 0.05, 1.2),
                              (0.66, 0.88, 0.11, 0.05, 0.6), (0.50, 0.86, 0.10, 0.045, -0.5),
                              (0.95, 0.97, 0.10, 0.045, 1.0), (0.03, 0.70, 0.10, 0.045, 2.2),
                              (0.20, 0.16, 0.09, 0.04, 2.0), (0.62, 0.60, 0.10, 0.045, -1.1),
                              (0.40, 0.66, 0.09, 0.04, 0.9), (0.90, 0.16, 0.09, 0.04, -0.4)):
        leaf(x, y, ln, wd, a)
    flower(0.26, 0.30, 0.125, 0.2)
    flower(0.76, 0.80, 0.115, 0.6)
    flower(0.70, 0.27, 0.075, 0.1, n=5, fill=ROSE, line=ROSE_D)
    flower(0.22, 0.79, 0.070, 0.9, n=5, fill=ROSE, line=ROSE_D)
    bud(0.88, 0.50, 0.024)
    bud(0.42, 0.90, 0.026)
    bud(0.55, 0.40, 0.022)
    bud(0.06, 0.20, 0.022)
    for (x, y) in ((0.50, 0.55), (0.04, 0.05), (0.10, 0.92), (0.60, 0.02), (0.95, 0.66), (0.34, 0.56),
                   (0.88, 0.04), (0.45, 0.30), (0.14, 0.60), (0.80, 0.60)):
        dots(x, y, 0.008)
    im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    # woven grain: per-row / per-column jitter + a fine twill diagonal
    rows = np.convolve(rng.normal(0, 1, size), [0.25, 0.5, 0.25], 'same')
    cols = np.convolve(rng.normal(0, 1, size), [0.25, 0.5, 0.25], 'same')
    yy, xx = np.mgrid[0:size, 0:size]
    twill = 0.5 + 0.5 * np.sin((xx + yy) * 2 * math.pi / 4.0)
    weave = 1.0 + 0.012 * rows[:, None] + 0.012 * cols[None, :] - 0.025 * twill
    a = a * weave[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out, quality=92)
    print('wrote', out, (size, size))


# =============================================================================
# paint can label (wraps round the can, u = 0.5 at the front)
# =============================================================================
def paint(out, W=1024, H=256):
    SS = 2
    w, h = W * SS, H * SS
    im = Image.new('RGBA', (w, h), (240, 236, 224, 255))
    d = ImageDraw.Draw(im)
    BROWN = (74, 46, 30)
    ORANGE, GOLD, RUST = (214, 116, 40), (226, 172, 50), (150, 74, 34)
    AVOCADO = (108, 120, 56)
    # top band + rule
    d.rectangle([0, 0, w, int(0.13 * h)], fill=BROWN)
    d.rectangle([0, int(0.145 * h), w, int(0.16 * h)], fill=BROWN)
    # three 70s stripes near the bottom
    for k, c in enumerate((ORANGE, GOLD, RUST)):
        y0 = int((0.76 + k * 0.06) * h)
        d.rectangle([0, y0, w, y0 + int(0.045 * h)], fill=c)
    # front panel (u 0.28 .. 0.72)
    fx0, fx1 = 0.28 * w, 0.72 * w
    text_fit(im, (fx0, 0.0, fx1, 0.13 * h), 'INTERIOR  ·  ONE COAT COVERAGE', font(0.075 * h), (236, 226, 200),
             squeeze=0.9)
    text_fit(im, (fx0, 0.17 * h, fx1, 0.40 * h), 'LATEX', font(0.26 * h), BROWN, squeeze=0.95)
    text_fit(im, (fx0, 0.40 * h, fx1, 0.52 * h), 'FLAT WALL PAINT', font(0.11 * h), BROWN, squeeze=0.9)
    # colour chip + name
    cx = (fx0 + fx1) / 2
    d.rounded_rectangle([cx - 0.11 * w, 0.545 * h, cx - 0.035 * w, 0.725 * h], radius=int(0.01 * h), fill=AVOCADO,
                        outline=BROWN, width=SS * 2)
    text_fit(im, (cx - 0.03 * w, 0.54 * h, cx + 0.13 * w, 0.64 * h), 'AVOCADO', font(0.09 * h), BROWN, squeeze=0.9)
    text_fit(im, (cx - 0.03 * w, 0.64 * h, cx + 0.13 * w, 0.73 * h), 'ONE GALLON  3.78 L', font(0.06 * h),
             BROWN, squeeze=0.9)
    # back: directions + caution blocks of small print (grey bars)
    rng = np.random.default_rng(12)
    for (x0, x1, title) in ((0.03 * w, 0.25 * w, 'DIRECTIONS'), (0.75 * w, 0.97 * w, 'CAUTION')):
        text_fit(im, (x0, 0.18 * h, x1, 0.27 * h), title, font(0.07 * h), BROWN, squeeze=0.9)
        y = 0.30 * h
        while y < 0.72 * h:
            ln = (x1 - x0) * rng.uniform(0.55, 1.0)
            d.rectangle([x0, y, x0 + ln, y + 0.018 * h], fill=(120, 108, 96))
            y += 0.038 * h
    im = im.convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
    im.save(out, quality=92)
    print('wrote', out, im.size)


def main():
    kind, out = sys.argv[1], sys.argv[2]
    {'cassette': cassette, 'floral': floral, 'paint': paint}[kind](out)


if __name__ == '__main__':
    main()
