#!/usr/bin/env python3
"""
Pillow / numpy artwork for the A3 "house" props (system python3; Blender's bundled
Python has no PIL, so the builders run this as a subprocess, see props_lib_house.art):

  python3 tools/blender/props/house_art.py portrait OUT.jpg   # oil portrait (portrait canvas)
  python3 tools/blender/props/house_art.py dial OUT.jpg       # painted arched longcase dial
  python3 tools/blender/props/house_art.py rug OUT.jpg        # wool rug design, 2.0 x 1.4 m
  python3 tools/blender/props/house_art.py floral OUT.jpg     # 1970s upholstery floral, seamless tile
  python3 tools/blender/props/house_art.py spines OUT.jpg     # book spine sheet (32 cells + pages)
  python3 tools/blender/props/house_art.py lace OUT.jpg       # crochet lace mask, seamless tile

portrait (736 x 1024 = the 0.46 x 0.64 m canvas): an original head-and-shoulders figure in
  a dark coat against a brown-olive ground, painted as thousands of bristle strokes over an
  underpainting; the pale face has been dragged down while wet (eyes run into streaks, the
  mouth smeared sideways), the head a little too long and tilted, a ghost of an earlier head
  painted out beside it. Darkened yellow-brown varnish, fine craquelure, rubbed edges.
dial (682 x 1024, u = 0..1 across, v = 0..1 up over the arched dial 0.28 x 0.42 m): ivory
  painted iron dial: Roman hours, minute track with Arabic five-minute numbers, seconds
  dial, two winding holes with key scuffs, rose spandrels, a night sky with a pale moon in
  the arch, invented maker's name; crazed and yellowed.
rug (1600 x 1120, x = length 2.0 m, y = width 1.4 m): knotted on a 5 mm grid: navy main
  border with cream stepped lozenges, guard stripes, brick-red field with a lattice of small
  stars and hooks, navy stepped medallion, corner pieces; abrash bands, sun-fading, a worn
  walking path, stains, plain kilim ends, overcast selvedges.
floral (512 x 512, about 0.32 m, tiles): faded burnt-orange / rust / mustard dahlias and
  olive leaves on oatmeal, coarse weave.
spines (1024 x 512): 32 spine designs of 32 x 512 px (cloth hardbacks with gilt bands and
  labels, jacketed hardbacks, paperbacks; invented titles), cell 31 = page edges.
lace (256 x 256, about 0.10 m, tiles): white = thread, black = hole.
Deterministic (fixed seeds). No real people, paintings, makers or titles.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIRS = ['/usr/share/fonts/truetype/liberation', '/usr/share/fonts/truetype/crosextra',
             '/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/freefont']


def font(px, kind='serif'):
    names = {'serif': ['LiberationSerif-Regular.ttf', 'Caladea-Regular.ttf', 'DejaVuSerif.ttf', 'FreeSerif.ttf'],
             'serif_b': ['LiberationSerif-Bold.ttf', 'Caladea-Bold.ttf', 'DejaVuSerif-Bold.ttf', 'FreeSerifBold.ttf'],
             'serif_i': ['LiberationSerif-Italic.ttf', 'Caladea-Italic.ttf', 'FreeSerifItalic.ttf'],
             'sans_b': ['LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf', 'FreeSansBold.ttf'],
             'sans': ['LiberationSans-Regular.ttf', 'DejaVuSans.ttf', 'FreeSans.ttf']}[kind]
    for d in FONT_DIRS:
        for f in names:
            p = os.path.join(d, f)
            if os.path.exists(p):
                return ImageFont.truetype(p, int(px))
    return ImageFont.load_default()


# =============================================================================
# shared numpy helpers
# =============================================================================
def value_noise(h, w, cell, rng, periodic=False):
    """smooth value noise (bicubic-ish) with cells of `cell` px"""
    cy, cx = max(1, int(round(h / cell))), max(1, int(round(w / cell)))
    g = rng.random((cy + 3, cx + 3))
    if periodic:
        g[:, cx:cx + 3] = g[:, 0:3]
        g[cy:cy + 3, :] = g[0:3, :]
    ys = np.linspace(0, cy, h, endpoint=not periodic)
    xs = np.linspace(0, cx, w, endpoint=not periodic)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
    return a * (1 - fy[:, None]) + b * fy[:, None]


def fbm(h, w, cell, rng, octaves=4, periodic=False):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(h, w, max(1.0, cell / 2 ** o), rng, periodic)
        tot += amp
        amp *= 0.5
    return out / tot


def voronoi_edges(h, w, cell, rng, jitter=0.9):
    """F2 - F1 distance (px) of a jittered-grid Voronoi diagram: small on cell borders"""
    gy, gx = int(math.ceil(h / cell)) + 2, int(math.ceil(w / cell)) + 2
    px = (np.arange(gx)[None, :] + 0.5 + (rng.random((gy, gx)) - 0.5) * jitter) * cell - cell
    py = (np.arange(gy)[:, None] + 0.5 + (rng.random((gy, gx)) - 0.5) * jitter) * cell - cell
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy = (yy // cell).astype(int) + 1
    cxx = (xx // cell).astype(int) + 1
    f1 = np.full((h, w), 1e9, np.float32)
    f2 = np.full((h, w), 1e9, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            iy = np.clip(cy + dy, 0, gy - 1)
            ix = np.clip(cxx + dx, 0, gx - 1)
            d = np.hypot(xx - px[iy, ix], yy - py[iy, ix])
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    return f2 - f1


def craquelure(h, w, rng, cells=((13, 0.55), (34, 0.8)), warp=3.0):
    """crack network 0..1 (1 = crack), wobbly Voronoi borders at a few scales"""
    out = np.zeros((h, w), np.float32)
    for cell, s in cells:
        e = voronoi_edges(h, w, cell, rng)
        e = e + (fbm(h, w, cell * 0.7, rng, 3) - 0.5) * warp
        line = np.clip(1.0 - e / 1.1, 0, 1) ** 1.5
        # cracks are not continuous everywhere
        gate = np.clip((fbm(h, w, cell * 3, rng, 2) - 0.32) * 4.0, 0, 1)
        out = np.maximum(out, line * gate * s)
    return out


def to_img(a):
    return Image.fromarray(np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8))


def save(im, path, quality=90):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    im.convert('RGB').save(path, quality=quality)
    print('wrote', path, im.size)


def C(*rgb):
    return np.array(rgb, np.float32) / 255.0


# =============================================================================
# portrait
# =============================================================================
def _stroke(cv, x, y, ang, ln, wd, col, alpha, rng, dry=0.35):
    """one tapered bristle stroke (numpy splat into the float canvas cv, HxWx3)"""
    H, W = cv.shape[:2]
    r = ln / 2 + wd
    x0, x1 = int(max(0, x - r)), int(min(W, x + r + 1))
    y0, y1 = int(max(0, y - r)), int(min(H, y + r + 1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ca, sa = math.cos(ang), math.sin(ang)
    dx, dy = xx - x, yy - y
    s = (dx * ca + dy * sa) / (ln / 2)                    # -1 .. 1 along the stroke
    t = -dx * sa + dy * ca                                # px across
    half = wd / 2 * (1.0 - 0.3 * s * s)
    a = np.clip((half - np.abs(t)) / 1.3, 0, 1) * np.clip((1.0 - np.abs(s)) * ln / 5.0, 0, 1)
    nb = int(wd * 2) + 4
    bristle = rng.random(nb)
    bristle = 0.5 * bristle + 0.25 * np.roll(bristle, 1) + 0.25 * np.roll(bristle, -1)
    bi = np.clip((t + wd).astype(int), 0, nb - 1)
    b = bristle[bi]
    # dry brush toward the end of the stroke: the paint breaks up between the bristles
    gap = np.clip((s - (1 - dry * 2)) / (dry * 2 + 1e-6), 0, 1)
    a *= np.clip((b - gap * 0.8) * 3.0, 0, 1)
    a *= alpha
    c = col[None, None, :] * (0.9 + 0.2 * b[..., None])
    sub = cv[y0:y1, x0:x1]
    cv[y0:y1, x0:x1] = sub * (1 - a[..., None]) + c * a[..., None]


def portrait(path, W=736, H=1024, seed=1871):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H                                  # v = 0 at the top
    # ---------------------------------------------------------------- underpainting
    n1 = fbm(H, W, 260, rng, 4)
    n2 = fbm(H, W, 70, rng, 3)
    bg_dark, bg_mid, bg_warm = C(40, 36, 22), C(104, 94, 60), C(110, 80, 48)
    glow = np.exp(-(((u - 0.36) / 0.45) ** 2 + ((v - 0.30) / 0.42) ** 2))
    t = np.clip(glow * 0.95 + (n1 - 0.5) * 0.45, 0, 1)
    img = bg_dark * (1 - t[..., None]) + bg_mid * t[..., None]
    img = img * (1 - 0.3 * n2[..., None]) + bg_warm * (0.3 * n2[..., None])
    img *= np.clip(1.0 - 0.42 * (((u - 0.45) / 0.70) ** 2 + ((v - 0.42) / 0.80) ** 2), 0.5, 1)[..., None]
    # warmer, lighter ground low on the left where the light spills past the shoulder
    spill = np.exp(-(((u - 0.10) / 0.25) ** 2 + ((v - 0.62) / 0.20) ** 2)) * 0.35
    img = img * (1 - spill[..., None]) + C(112, 98, 62) * spill[..., None]
    # ghost of an earlier head, painted out (a lighter oval, faint eye marks), to the right
    gx, gy = 0.70, 0.29
    rg = np.hypot((u - gx) / 0.12, (v - gy) / 0.17)
    ghost = np.clip(1.0 - rg, 0, 1) ** 0.8 * 0.20
    img = img * (1 - ghost[..., None]) + C(128, 116, 84) * ghost[..., None]
    for ex in (-0.04, 0.04):
        ge = np.exp(-(((u - gx - ex) / 0.016) ** 2 + ((v - gy + 0.005) / 0.010) ** 2)) * 0.22
        img = img * (1 - ge[..., None]) + C(44, 38, 26) * ge[..., None]

    # head: a little too long, tilted, slightly left of centre
    hx, hy, ha, hb, tilt = 0.475, 0.34, 0.125, 0.19, math.radians(-6.0)
    ca, sa = math.cos(tilt), math.sin(tilt)
    dx, dy = (u - hx) * W, (v - hy) * H
    lx = (dx * ca + dy * sa) / (ha * W)
    ly = (-dx * sa + dy * ca) / (hb * H)                  # +ly = down the face
    rhead = np.hypot(lx, ly * (1.0 + 0.12 * np.clip(ly, 0, 1)))     # narrower jaw

    # body: dark coat with sloping shoulders, cut by the canvas edges
    neck_y = 0.578
    sv = np.clip((v - neck_y) / 0.20, 0, 1)
    sh_half = 0.075 + 0.62 * sv ** 0.75 + 0.05 * np.sin(np.pi * np.clip(sv * 1.6, 0, 1))
    body = np.clip((sh_half - np.abs(u - 0.48)) * 30.0, 0, 1) * np.clip((v - neck_y + 0.01) * 40.0, 0, 1)
    coat = C(26, 22, 18) * (1 - 0.45 * n2[..., None]) + C(48, 42, 32) * (0.45 * n2[..., None])
    lit = np.clip(1.0 - np.hypot((u - 0.22) / 0.22, (v - 0.73) / 0.12), 0, 1) ** 1.2 * 0.6
    coat = coat * (1 - lit[..., None]) + C(84, 78, 60) * lit[..., None]
    rim = np.clip(body * (1 - np.clip((sh_half - np.abs(u - 0.48) - 0.012) * 60, 0, 1)), 0, 1) * \
        np.clip((0.82 - v) * 8, 0, 1) * (0.55 + 0.45 * (u < 0.48))
    coat = coat * (1 - 0.7 * rim[..., None]) + C(96, 88, 66) * (0.7 * rim[..., None])
    img = img * (1 - body[..., None]) + coat * body[..., None]
    # lapels and the pale stock / collar at the throat
    for sx in (-1, 1):
        lap = np.exp(-((u - 0.48 - sx * (0.03 + (v - 0.62) * 0.45)) / 0.007) ** 2) * (v > 0.64) * \
            np.clip((0.80 - v) * 10, 0, 1)
        img = img * (1 - 0.45 * lap[..., None]) + C(8, 7, 6) * (0.45 * lap[..., None])
    collar = np.clip((1.0 - np.hypot((u - 0.48) / 0.078, (v - 0.606) / 0.036)) * 3, 0, 1)
    img = img * (1 - collar[..., None] * 0.95) + C(214, 206, 180) * (collar[..., None] * 0.95)
    neck = np.clip((0.052 - np.abs(u - 0.478 - (v - 0.5) * 0.05)) * 70, 0, 1) * np.clip((v - 0.48) * 40, 0, 1) * \
        np.clip((0.595 - v) * 60, 0, 1)
    img = img * (1 - neck[..., None]) + C(140, 124, 100) * neck[..., None]

    # face: pale, greenish half-shadow on the right, softly modelled
    face = np.clip((1.0 - rhead) * 14.0, 0, 1)
    shade = np.clip(0.45 + lx * 0.6 + ly * 0.12, 0, 1)
    skin = C(220, 206, 182) * (1 - shade[..., None]) + C(132, 122, 96) * shade[..., None]
    img = img * (1 - face[..., None]) + skin * face[..., None]
    # hair: dark, parted, falling to the ears; temples show
    rh2 = np.hypot(lx * 0.95, (ly + 0.06) * 0.97)
    hairline = -0.64 + 0.34 * np.abs(lx) ** 3 - 0.05 * np.sin(lx * 4.0 + 0.6)
    hair = np.clip((1.06 - rh2) * 12, 0, 1) * np.clip((hairline - ly) * 9, 0, 1)
    hair = np.maximum(hair, np.clip((1.10 - rh2) * 10, 0, 1) * np.clip((np.abs(lx) - 0.84) * 10, 0, 1) *
                      np.clip((0.10 - ly) * 6, 0, 1))
    img = img * (1 - hair[..., None]) + C(34, 26, 19) * hair[..., None]
    # features: deep sockets with no catch-lights (set a touch low), nose shadow, mouth
    feats = np.zeros((H, W), np.float32)
    for ex in (-0.37, 0.39):
        feats = np.maximum(feats, 0.85 * np.exp(-(((lx - ex) / 0.21) ** 2 + ((ly + 0.0) / 0.11) ** 2)))
        feats = np.maximum(feats, np.exp(-(((lx - ex) / 0.09) ** 2 + ((ly + 0.0) / 0.05) ** 2)))
    feats = np.maximum(feats, 0.30 * np.exp(-(((lx - 0.10) / 0.08) ** 2 + ((ly - 0.27) / 0.16) ** 2)))
    feats = np.maximum(feats, 0.75 * np.exp(-(((lx + 0.03) / 0.25) ** 2 + ((ly - 0.53) / 0.032) ** 2)))
    feats *= face
    img = img * (1 - 0.8 * feats[..., None]) + C(58, 44, 36) * (0.8 * feats[..., None])
    under = np.clip(img, 0, 1)

    # ---------------------------------------------------------------- brush strokes
    cv = under.copy()
    flow = (fbm(H, W, 200, rng, 2) - 0.5) * 3.2 + 0.7
    passes = [(5200, (12, 26), (30, 80), 0.75, 'bg'), (3000, (7, 14), (20, 50), 0.75, 'body'),
              (2600, (5, 10), (12, 30), 0.7, 'all'), (2600, (3, 6), (8, 20), 0.65, 'face')]
    for (n, (w0, w1), (l0, l1), alpha, where) in passes:
        for _ in range(n):
            x, y = rng.random() * W, rng.random() * H
            iy, ix = int(y), int(x)
            fz = max(face[iy, ix], hair[iy, ix], collar[iy, ix])
            if where == 'face' and fz < 0.3:
                continue
            if where == 'bg' and (fz > 0.05 or body[iy, ix] > 0.3):
                continue
            if where == 'body' and body[iy, ix] < 0.5:
                continue
            if fz > 0.3:
                ang = math.pi / 2 + (rng.random() - 0.5) * 0.5 + tilt         # down the face
            elif body[iy, ix] > 0.5:
                ang = math.atan2(1.0, (u[iy, ix] - 0.48) * 2.5) + (rng.random() - 0.5) * 0.6
            else:
                ang = flow[iy, ix] + (rng.random() - 0.5) * 0.7
            ln = l0 + rng.random() * (l1 - l0)
            wd = w0 + rng.random() * (w1 - w0)
            # colour: the underpainting a little way along the stroke, plus a mixing error
            sx_ = int(np.clip(x + math.cos(ang) * ln * 0.25, 0, W - 1))
            sy_ = int(np.clip(y + math.sin(ang) * ln * 0.25, 0, H - 1))
            col = under[sy_, sx_] * (1 + (rng.random() - 0.5) * 0.16) + (rng.random(3) - 0.5) * 0.025
            _stroke(cv, x, y, ang, ln, wd, np.clip(col, 0, 1), alpha, rng)
    img = cv
    # ---------------------------------------------------------------- the smear
    # the face dragged downward while wet (eyes run into streaks), then a sideways wipe
    ck = value_noise(1, W, 2.5, rng)[0]
    col_k = np.where(ck > 0.55, 0.985, 0.55 + 0.6 * ck)            # some columns drag long streaks
    band = np.clip((1.10 - rhead) * 5, 0, 1) * np.clip((ly + 0.12) * 4, 0, 1)
    out = img.copy()
    for y in range(1, H):
        k = (band[y] * col_k)[:, None]
        if k.max() > 0:
            out[y] = out[y] * (1 - k) + out[y - 1] * k
    mband = np.exp(-((ly - 0.52) / 0.10) ** 2) * np.clip((1.0 - rhead) * 6, 0, 1)
    for x in range(1, W):
        k = (mband[:, x] * 0.75)[:, None]
        out[:, x] = out[:, x] * (1 - k) + out[:, x - 1] * k
    img = img * (1 - 0.85 * band[..., None]) + out * (0.85 * band[..., None])
    img = np.where(mband[..., None] > 0.05, out, img)

    # ---------------------------------------------------------------- age: varnish, grime, crackle
    lum = img.mean(axis=2)
    img = img * C(255, 216, 146) * 0.84 + 0.010
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    img *= (1 - 0.40 * np.clip(1.0 - edge / 0.09, 0, 1) ** 2)[..., None]
    img *= (0.88 + 0.16 * fbm(H, W, 90, rng, 3))[..., None]
    cr = craquelure(H, W, rng, cells=((11, 0.35), (30, 0.55)), warp=3.5)
    img *= (1 - cr * (0.16 + 0.34 * lum))[..., None]
    img += (np.roll(cr, 1, axis=0) - cr).clip(0, 1)[..., None] * 0.02
    # a few small losses at the bottom corners (ground showing through)
    loss = (fbm(H, W, 5, rng, 2) > 0.84) & (edge < 0.018) & (v > 0.8)
    img = np.where(loss[..., None], C(120, 102, 72), img)
    img = np.clip(img + rng.normal(0, 0.010, (H, W, 1)), 0, 1)
    save(to_img(img), path)


# =============================================================================
# dial
# =============================================================================
def dial(path, W=682, H=1024, seed=77):
    rng = np.random.default_rng(seed)
    S = 2
    w, h = W * S, H * S
    ivory = (232, 225, 204)
    im = Image.new('RGB', (w, h), ivory)
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h - w / 2                             # chapter ring centre (square part)
    ink = (24, 22, 20)
    gold = (176, 138, 62)
    px = w / 0.28                                         # pixels per metre

    def P(r, a):                                          # a: 0 = 12 o'clock, clockwise (deg)
        t = math.radians(a)
        return cx + r * math.sin(t), cy - r * math.cos(t)

    # ------------------------------------------------ arch: night sky, moon, hemispheres
    ar = w / 2
    acy = h - w                                           # arch centre (top of the square part)
    sky = Image.new('RGB', (w, int(ar) + 2), (32, 44, 78))
    sd = ImageDraw.Draw(sky)
    for k in range(60):
        x, y = rng.random() * w, rng.random() * ar
        r = 2 + rng.random() * 4
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(214, 182, 96))
    # moon: pale disc with a soft, faintly-wrong face
    mx, my, mr = w * 0.5, ar * 0.60, ar * 0.30
    sd.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(222, 208, 166))
    # soft painted features: shadowed sockets looking aside, a faint nose and closed mouth
    for ex in (-0.34, 0.30):
        sd.ellipse([mx + ex * mr - mr * 0.16, my - mr * 0.16 - mr * 0.08, mx + ex * mr + mr * 0.16,
                    my - mr * 0.16 + mr * 0.08], fill=(188, 172, 132))
        sd.ellipse([mx + ex * mr - mr * 0.02, my - mr * 0.16 - mr * 0.04, mx + ex * mr + mr * 0.08,
                    my - mr * 0.16 + mr * 0.04], fill=(96, 84, 64))
    sd.line([(mx + mr * 0.02, my - mr * 0.05), (mx + mr * 0.06, my + mr * 0.22)], fill=(190, 174, 136), width=5)
    sd.line([(mx - mr * 0.18, my + mr * 0.42), (mx + mr * 0.16, my + mr * 0.40)], fill=(168, 150, 112), width=5)
    for k in range(30):
        a = rng.random() * 2 * math.pi
        rr = mr * (0.4 + 0.5 * rng.random())
        r2 = mr * 0.05 * rng.random()
        sd.ellipse([mx + math.cos(a) * rr - r2, my + math.sin(a) * rr - r2, mx + math.cos(a) * rr + r2,
                    my + math.sin(a) * rr + r2], fill=(204, 190, 150))
    # the two hemispheres at the base of the arch
    for sx in (-1, 1):
        hx0 = w / 2 + sx * ar * 0.62
        sd.ellipse([hx0 - ar * 0.36, ar - ar * 0.26, hx0 + ar * 0.36, ar + ar * 0.46], fill=(64, 92, 110))
        for k in range(3):
            yy0 = ar - ar * 0.18 + k * ar * 0.08
            sd.arc([hx0 - ar * 0.36, yy0 - ar * 0.05, hx0 + ar * 0.36, yy0 + ar * 0.05], 180, 360,
                   fill=(110, 130, 120), width=3)
    sky = sky.filter(ImageFilter.GaussianBlur(2.0))
    mask = Image.new('L', (w, int(ar) + 2), 0)
    ImageDraw.Draw(mask).ellipse([0 + 18, 18, w - 18, 2 * ar - 18], fill=255)
    im.paste(sky, (0, 0), mask)
    d.arc([18, 18, w - 18, 2 * ar - 18], 180, 360, fill=gold, width=7)
    d.line([(18, ar), (w - 18, ar)], fill=gold, width=5)

    # ------------------------------------------------ spandrels: painted roses in the corners
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        bx, by = cx + sx * w * 0.41, cy + sy * w * 0.41
        for k in range(7):
            ang = math.radians(rng.random() * 360)
            lr = w * (0.025 + rng.random() * 0.03)
            lx, ly = bx - sx * rng.random() * w * 0.05 + math.cos(ang) * w * 0.04, \
                by - sy * rng.random() * w * 0.05 + math.sin(ang) * w * 0.04
            d.ellipse([lx - lr, ly - lr * 0.5, lx + lr, ly + lr * 0.5], fill=(78, 104, 62))
        for k, (rr, col) in enumerate(((0.045, (160, 52, 50)), (0.032, (196, 86, 80)), (0.016, (120, 30, 30)))):
            r = w * rr
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
        for k in range(3):
            ox, oy = bx - sx * w * (0.07 + 0.03 * k), by - sy * w * (0.02 + 0.05 * k)
            r = w * 0.018
            d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(210, 160, 70) if k % 2 else (186, 70, 80))
        d.arc([bx - w * 0.12, by - w * 0.12, bx + w * 0.12, by + w * 0.12], 0, 360, fill=gold, width=3)

    # ------------------------------------------------ chapter ring
    R0, R1 = 0.112 * px, 0.118 * px                      # minute track
    d.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], fill=ivory, outline=ink, width=5)
    d.ellipse([cx - R0, cy - R0, cx + R0, cy + R0], outline=ink, width=4)
    for m in range(60):
        a = m * 6
        if m % 5 == 0:
            x, y = P((R0 + R1) / 2, a)
            r = 7
            d.ellipse([x - r, y - r, x + r, y + r], fill=ink)
        else:
            d.line([P(R0, a), P(R1, a)], fill=ink, width=4)
    # Arabic five-minute numbers outside the track
    fa = font(int(0.0105 * px), 'serif')
    for m in range(5, 61, 5):
        x, y = P(R1 + 0.010 * px, m * 6)
        d.text((x, y), str(m), font=fa, fill=ink, anchor='mm')
    # Roman hours, radial (feet toward the centre), IIII for four
    fr = font(int(0.024 * px), 'serif')
    rom = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for k, s in enumerate(rom):
        a = k * 30
        l, t, r, b = fr.getbbox(s)
        tw, th = r - l + 8, b - t + 8
        tmp = Image.new('L', (tw, th), 0)
        ImageDraw.Draw(tmp).text((4 - l, 4 - t), s, font=fr, fill=255)
        tmp = tmp.resize((int(tw * 0.82), th), Image.LANCZOS)
        rot = tmp.rotate(-a, resample=Image.BICUBIC, expand=True)
        x, y = P(0.093 * px, a)
        im.paste(Image.new('RGB', rot.size, ink), (int(x - rot.size[0] / 2), int(y - rot.size[1] / 2)), rot)
    d.ellipse([cx - 0.074 * px, cy - 0.074 * px, cx + 0.074 * px, cy + 0.074 * px], outline=ink, width=3)
    # seconds dial below XII
    sx0, sy0, sr = cx, cy - 0.047 * px, 0.018 * px
    d.ellipse([sx0 - sr, sy0 - sr, sx0 + sr, sy0 + sr], outline=ink, width=3)
    for k in range(60):
        a = math.radians(k * 6)
        r0 = sr * (0.78 if k % 5 else 0.68)
        d.line([(sx0 + r0 * math.sin(a), sy0 - r0 * math.cos(a)), (sx0 + sr * math.sin(a), sy0 - sr * math.cos(a))],
               fill=ink, width=2)
    fs = font(int(0.0055 * px), 'serif')
    for k in range(10, 61, 10):
        a = math.radians(k * 6)
        d.text((sx0 + sr * 1.35 * math.sin(a), sy0 - sr * 1.35 * math.cos(a)), str(k), font=fs, fill=ink,
               anchor='mm')
    # maker's name (invented) above VI
    fm = font(int(0.0085 * px), 'serif_i')
    d.text((cx, cy + 0.040 * px), 'Thos. Alderwick', font=fm, fill=(40, 34, 30), anchor='mm')
    # winding holes (dark, brass bushes) with key scuffs round them
    for wx in (-1, 1):
        x, y = cx + wx * 0.040 * px, cy + 0.018 * px
        for k in range(14):
            rr = 0.0105 * px + rng.random() * 0.006 * px
            a0 = rng.random() * 360
            d.arc([x - rr, y - rr, x + rr, y + rr], a0, a0 + 40 + rng.random() * 120, fill=(150, 140, 120),
                  width=2)
        r = 0.0062 * px
        d.ellipse([x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35], fill=(150, 116, 52))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(14, 12, 10))
    im = im.resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # age: yellowed toward the edges, grime, crazing, a few flakes, dust
    ed = np.clip(1.0 - np.minimum(xx, W - 1 - xx) / (W * 0.12), 0, 1)
    a *= (1 - 0.18 * ed)[..., None]
    a = a * (1 - 0.10) + a * C(255, 236, 196) * 0.10
    blot = fbm(H, W, 70, rng, 3)
    a *= (0.92 + 0.10 * blot)[..., None]
    cr = craquelure(H, W, rng, cells=((9, 0.45), (26, 0.6)), warp=2.0)
    a *= (1 - 0.22 * cr)[..., None]
    # a few flakes off the edges and round the winding holes (iron showing)
    near = np.zeros((H, W), bool)
    for wx in (-1, 1):
        near |= np.hypot(xx - (W / 2 + wx * 0.040 * W / 0.28), yy - (H - W / 2 + 0.018 * W / 0.28)) < W * 0.07
    near |= np.minimum(xx, W - 1 - xx) < W * 0.03
    flake = (fbm(H, W, 6, rng, 2) > 0.76) & near
    a = np.where(flake[..., None], C(84, 78, 70), a)
    a = np.clip(a + rng.normal(0, 0.01, (H, W, 1)), 0, 1)
    save(to_img(a), path)


# =============================================================================
# rug
# =============================================================================
def rug(path, seed=5):
    rng = np.random.default_rng(seed)
    NX, NY = 400, 280                                     # knots (5 mm) along the length / width
    RED, NAVY, CREAM, RUST, SKY, BROWN = 0, 1, 2, 3, 4, 5
    pal = {RED: C(150, 52, 38), NAVY: C(32, 40, 70), CREAM: C(214, 198, 160), RUST: C(176, 92, 52),
           SKY: C(92, 110, 130), BROWN: C(62, 42, 32)}
    g = np.full((NY, NX), RED, np.int8)
    X, Y = np.meshgrid(np.arange(NX), np.arange(NY))
    # distance to the nearest long / short edge in knots
    dl = np.minimum(Y, NY - 1 - Y)
    ds = np.minimum(X, NX - 1 - X)
    ring = np.minimum(dl, ds - 6)                         # 6 knots of plain kilim at each end
    # border bands from the outside in
    g[ring < 3] = NAVY
    band = (ring >= 3) & (ring < 7)
    g[band] = CREAM
    # small red / navy reciprocal dots in the outer guard
    along = np.where(dl <= ds - 6, X, Y)
    g[band & (((along // 3) % 2) == 0) & ((ring == 4) | (ring == 5))] = RED
    main = (ring >= 7) & (ring < 37)
    g[main] = NAVY
    # stepped lozenges along the main border (cream outline, red / rust centres)
    rel = ring - 22                                       # across the border, centred
    period = 26
    ph = (along % period) - period // 2
    loz = np.abs(ph) + np.abs(rel)
    g[main & (loz <= 13) & (loz >= 11)] = CREAM
    g[main & (loz <= 8)] = RED
    g[main & (loz <= 8) & (loz >= 7)] = CREAM
    g[main & (loz <= 3)] = np.where(((along // period) % 2 == 0)[main & (loz <= 3)], RUST, NAVY)
    # little hooks between the lozenges
    hook = main & (np.abs(np.abs(ph) - 13) <= 1) & (np.abs(rel) <= 2)
    g[hook] = CREAM
    inner = (ring >= 37) & (ring < 41)
    g[inner] = CREAM
    g[inner & (((along + 1) // 2) % 3 == 0)] = NAVY
    g[(ring >= 41) & (ring < 43)] = NAVY
    field = ring >= 43
    # field lattice: small eight-pointed stars and hooked diamonds
    fx, fy = X - NX / 2, Y - NY / 2
    lx, ly = (fx % 34) - 17, (fy % 30) - 15
    star = (np.abs(lx) + np.abs(ly) <= 5) | ((np.abs(lx) <= 1) & (np.abs(ly) <= 7)) | \
        ((np.abs(ly) <= 1) & (np.abs(lx) <= 7))
    alt = ((np.floor(fx / 34) + np.floor(fy / 30)) % 2 == 0)
    g[field & star & alt] = NAVY
    g[field & star & ~alt] = CREAM
    g[field & (np.abs(lx) + np.abs(ly) <= 2)] = RUST
    lx2, ly2 = ((fx + 17) % 34) - 17, ((fy + 15) % 30) - 15
    hd = np.abs(lx2) + np.abs(ly2)
    g[field & (hd >= 3) & (hd <= 4)] = BROWN
    # central medallion: stepped hexagon, navy with cream hooks, red heart, navy star
    mx, my = np.abs(fx), np.abs(fy)
    hexd = np.maximum(mx * 0.62 + my * 0.78, my * 1.25)
    med = field & (hexd <= 62)
    g[med] = NAVY
    g[field & (hexd <= 62) & (hexd >= 59)] = CREAM
    g[field & (hexd <= 46)] = RED
    g[field & (hexd <= 46) & (hexd >= 44)] = CREAM
    hk = field & (hexd > 48) & (hexd < 57) & ((((mx + my) // 4) % 3) == 0)
    g[hk] = CREAM
    cst = (mx + my <= 22) | ((mx <= 3) & (my <= 30)) | ((my <= 3) & (mx <= 30))
    g[field & cst] = NAVY
    g[field & (mx + my <= 10)] = CREAM
    g[field & (mx + my <= 4)] = RUST
    # corner quarter medallions
    for (sx, sy) in ((0, 0), (NX - 1, 0), (0, NY - 1), (NX - 1, NY - 1)):
        md = np.abs(X - sx) + np.abs(Y - sy)
        g[field & (md <= 140)] = NAVY
        g[field & (md <= 140) & (md >= 137)] = CREAM
        g[field & (md <= 128) & (md % 9 < 2)] = SKY
        g[field & (md <= 128) & (md % 9 == 4)] = RUST
    # plain kilim ends + overcast selvedges
    g[ds < 6] = CREAM
    g[(dl < 2) & (ds >= 6)] = NAVY
    # ---------------------------------------------------------------- colour the knots
    col = np.zeros((NY, NX, 3), np.float32)
    for k, c in pal.items():
        col[g == k] = c
    # abrash: bands across the length (rows of knots dyed from different batches)
    ab = np.repeat(fbm(1, NX, 25, rng, 2), NY, axis=0)
    col *= (0.9 + 0.18 * ab)[..., None]
    col *= (0.94 + 0.12 * rng.random((NY, NX)))[..., None]          # knot-to-knot jitter
    # upsample to the image (4 px per knot), soften
    S = 4
    big = np.repeat(np.repeat(col, S, axis=0), S, axis=1)
    H, W = big.shape[:2]
    im = to_img(np.clip(big, 0, 1)).filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    # wool: fine pile noise + knot rows
    a *= (0.93 + 0.1 * rng.random((H, W)))[..., None]
    a *= (0.96 + 0.04 * np.cos(xx * 2 * np.pi / S))[..., None]
    # sun-fading: stronger along one long side (v = 1, the window side)
    fade = 0.2 + 0.35 * np.clip(v, 0, 1) ** 1.5 + 0.15 * fbm(H, W, 200, rng, 2)
    grey = a.mean(axis=2, keepdims=True)
    a = a * (1 - fade[..., None] * 0.5) + (grey * 1.1 + 0.04) * (fade[..., None] * 0.5)
    # worn walking path along the length: pile rubbed down, pale warp showing
    worn = np.exp(-((v - 0.42 - 0.08 * np.sin(u * 3.0)) / 0.17) ** 2) * (0.5 + 0.5 * fbm(H, W, 60, rng, 3))
    warp = (0.85 + 0.15 * np.cos(yy * 2 * np.pi / 3.0))[..., None]
    a = a * (1 - 0.55 * worn[..., None]) + C(190, 176, 146) * warp * (0.55 * worn[..., None])
    # bald patches where the pile is gone (warp and weft show as a pale grid)
    bald = np.clip((fbm(H, W, 40, rng, 3) - 0.62) * 8, 0, 1) * worn
    grid = (0.8 + 0.2 * np.cos(xx * 2 * np.pi / S) * np.cos(yy * 2 * np.pi / S))[..., None]
    a = a * (1 - 0.7 * bald[..., None]) + C(206, 192, 160) * grid * (0.7 * bald[..., None])
    # stains: a dark tea / wine blot and a faint brown tide mark
    for (sx, sy, r, cc, k) in ((0.70, 0.30, 0.07, C(70, 40, 30), 0.45), (0.24, 0.62, 0.05, C(110, 80, 50), 0.35)):
        dd = np.hypot((u - sx) * 1.43, v - sy) + (fbm(H, W, 30, rng, 3) - 0.5) * r * 0.8
        st = np.clip((r - dd) / (r * 0.3), 0, 1) * k + np.exp(-((dd - r) / (r * 0.08)) ** 2) * k * 0.6
        a = a * (1 - st[..., None]) + cc * st[..., None]
    # grime toward the edges, dust
    e = np.clip(1 - np.minimum(np.minimum(u, 1 - u) * 1.43, np.minimum(v, 1 - v)) / 0.06, 0, 1)
    a *= (1 - 0.18 * e)[..., None]
    save(to_img(np.clip(a, 0, 1)), path)


# =============================================================================
# floral upholstery
# =============================================================================
def floral(path, N=512, seed=19):
    rng = np.random.default_rng(seed)
    S = 2
    n = N * S
    ground = (172, 150, 112)
    im = Image.new('RGB', (n, n), ground)
    d = ImageDraw.Draw(im)

    def wrapped(fn, x, y, r):
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -r < x + ox < n + r and -r < y + oy < n + r:
                    fn(x + ox, y + oy)

    def leaf(x, y, ang, ln, wd, col):
        pts = []
        for k in range(13):
            t = k / 12
            r = math.sin(math.pi * t) * wd
            pts.append((t * ln, r))
        for k in range(12, -1, -1):
            t = k / 12
            r = math.sin(math.pi * t) * wd * 0.8
            pts.append((t * ln, -r))
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([(x + px_ * ca - py_ * sa, y + px_ * sa + py_ * ca) for px_, py_ in pts], fill=col)
        d.line([(x, y), (x + ln * 0.9 * ca, y + ln * 0.9 * sa)], fill=(92, 88, 52), width=3)

    def flower(x, y, R, cols, petals):
        def draw(xx, yy):
            for ring, (rr, col) in enumerate(zip((1.0, 0.72, 0.45), cols)):
                k = petals - ring * 2
                for p in range(k):
                    a = 2 * math.pi * (p + 0.5 * ring) / k
                    px_, py_ = xx + math.cos(a) * R * rr * 0.62, yy + math.sin(a) * R * rr * 0.62
                    pr = R * rr * 0.42
                    d.ellipse([px_ - pr, py_ - pr, px_ + pr, py_ + pr], fill=col)
            c = R * 0.2
            d.ellipse([xx - c, yy - c, xx + c, yy + c], fill=(92, 52, 30))
            for k in range(10):
                a = rng.random() * 2 * math.pi
                rr = rng.random() * R * 0.15
                dd = R * 0.04
                d.ellipse([xx + math.cos(a) * rr - dd, yy + math.sin(a) * rr - dd, xx + math.cos(a) * rr + dd,
                           yy + math.sin(a) * rr + dd], fill=(206, 160, 70))
        wrapped(draw, x, y, R * 1.2)

    # leaves first (under the flowers)
    centres = [(0.22, 0.25, 0.15), (0.72, 0.18, 0.12), (0.55, 0.62, 0.16), (0.12, 0.78, 0.11), (0.90, 0.70, 0.10),
               (0.42, 0.05, 0.08), (0.30, 0.50, 0.07), (0.82, 0.44, 0.08), (0.62, 0.92, 0.09), (0.05, 0.52, 0.06)]
    for (cx, cy, r) in centres:
        for k in range(4):
            ang = rng.random() * 2 * math.pi
            col = (118, 112, 62) if k % 2 else (96, 94, 56)

            def lf(xx, yy, ang=ang, col=col, r=r):
                leaf(xx, yy, ang, r * n * 1.5, r * n * 0.32, col)
            wrapped(lf, cx * n, cy * n, r * n * 1.8)
    palettes = [((156, 64, 28), (188, 98, 40), (210, 146, 56)), ((122, 44, 28), (160, 70, 40), (196, 124, 62)),
                ((176, 126, 40), (200, 152, 66), (222, 184, 110))]
    for i, (cx, cy, r) in enumerate(centres):
        flower(cx * n, cy * n, r * n, palettes[(i * 2) % 3], 12 if r > 0.12 else 9)
    # small sprigs
    for k in range(18):
        x, y = rng.random() * n, rng.random() * n

        def spr(xx, yy):
            r = n * 0.012
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(176, 96, 48))
        wrapped(spr, x, y, n * 0.02)
    im = im.resize((N, N), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    # faded: lower contrast toward the ground colour
    a = a * 0.80 + C(*ground) * 0.20
    # coarse weave (period 4 px both ways) + slubs
    weave = 0.93 + 0.05 * np.cos(xx * 2 * np.pi / 4) * np.cos(yy * 2 * np.pi / 4) + \
        0.03 * np.cos(yy * 2 * np.pi / 2)
    a *= weave[..., None]
    a *= (0.95 + 0.08 * fbm(N, N, 32, rng, 3, periodic=True))[..., None]
    a *= (0.96 + 0.06 * rng.random((N, N)))[..., None]
    save(to_img(np.clip(a, 0, 1)), path)


# =============================================================================
# book spines
# =============================================================================
TITLES = ['THE QUIET HOUSE', 'BIRDS OF THE NORTH', 'SELECTED POEMS', 'HOME COOKERY', 'MOTHS', 'LONG SUMMER',
          'COUNTY HISTORY', 'HOUSEHOLD MANUAL', 'SHORT STORIES', 'ROAD ATLAS', 'HYMNS', 'THE NIGHT VISITOR',
          'CARE OF ROSES', 'MENDING', 'AFTER DARK', 'FAMILY TREES', 'WINTER ROAD', 'THE RIVER', 'LETTERS HOME',
          'ROOMS', 'THE SEA', 'CLOCKS', 'GARDEN BIRDS', 'THE LODGER', 'DOGS', 'A FIELD GUIDE', 'LAKES',
          'THE OTHER ROOM', 'NEEDLEWORK', 'SUNDAY', 'THE COTTAGE', 'OLD HOUSES', 'THE STAIRS', 'KNITTING']
NAMES = ['ARNOLD', 'H. PELL', 'M. DRAYCOTT', 'WYNNE', 'CARVER', 'E. LOWRY', 'J. ASHBY', 'TEMPLE', 'R. FENN',
         'MOORCROFT', 'S. HALE', 'BRANDT']


def spines(path, CW=32, H=512, NC=32, seed=11):
    rng = np.random.default_rng(seed)
    S = 2
    im = Image.new('RGB', (CW * NC * S, H * S), (0, 0, 0))
    cloth = [(88, 28, 26), (30, 38, 66), (30, 56, 40), (70, 46, 30), (60, 66, 76), (132, 102, 40), (116, 54, 42),
             (28, 26, 26), (122, 94, 66), (76, 76, 42), (78, 40, 54), (36, 68, 74), (94, 94, 88), (52, 34, 26)]
    paper = [(216, 206, 178), (196, 108, 48), (48, 78, 128), (206, 172, 66), (172, 54, 40), (224, 220, 206),
             (40, 94, 78), (36, 34, 34)]

    def vtext(img, box, text, px, col, kind='serif_b', squeeze=1.0):
        """text running up the spine (rotated 90 deg), fitted into box"""
        x0, y0, x1, y1 = box
        f = font(px, kind)
        l, t, r, b = f.getbbox(text)
        tw, th = r - l + 6, b - t + 6
        tmp = Image.new('L', (tw, th), 0)
        ImageDraw.Draw(tmp).text((3 - l, 3 - t), text, font=f, fill=255)
        maxlen = int(y1 - y0)
        if tw > maxlen:
            tmp = tmp.resize((maxlen, th), Image.LANCZOS)
        if squeeze != 1.0:
            tmp = tmp.resize((tmp.size[0], max(1, int(th * squeeze))), Image.LANCZOS)
        rot = tmp.rotate(90, expand=True)
        w_, h_ = rot.size
        if w_ > x1 - x0:
            rot = rot.resize((int(x1 - x0), h_), Image.LANCZOS)
            w_ = rot.size[0]
        px_ = int((x0 + x1) / 2 - w_ / 2)
        py_ = int((y0 + y1) / 2 - h_ / 2)
        img.paste(Image.new('RGB', rot.size, col), (px_, py_), rot)

    for c in range(NC):
        x0, x1 = c * CW * S, (c + 1) * CW * S
        cell = Image.new('RGB', (CW * S, H * S))
        d = ImageDraw.Draw(cell)
        w, h = CW * S, H * S
        title = str(rng.choice(TITLES))
        name = str(rng.choice(NAMES))
        if c == NC - 1:
            # page edges (book tops): cream with fine lines
            d.rectangle([0, 0, w, h], fill=(222, 210, 178))
            for y in range(0, h, 3):
                g = int(200 + rng.random() * 30)
                d.line([(0, y), (w, y)], fill=(g, int(g * 0.95), int(g * 0.8)))
        elif c % 3 != 2:
            base = cloth[int(rng.integers(len(cloth)))]
            d.rectangle([0, 0, w, h], fill=base)
            gold = (170, 140, 76) if rng.random() < 0.75 else (20, 18, 16)
            for y in (int(h * 0.04), int(h * 0.075), int(h * 0.925), int(h * 0.96)):
                d.rectangle([0, y, w, y + 3], fill=gold)
            if rng.random() < 0.6:
                lab = tuple(int(q * 0.55) for q in base) if rng.random() < 0.5 else (30, 26, 24)
                d.rectangle([4, int(h * 0.12), w - 4, int(h * 0.55)], fill=lab)
                d.rectangle([4, int(h * 0.12), w - 4, int(h * 0.55)], outline=gold, width=2)
                vtext(cell, (6, h * 0.13, w - 6, h * 0.54), title, 30, gold)
            else:
                vtext(cell, (6, h * 0.12, w - 6, h * 0.6), title, 30, gold)
            vtext(cell, (8, h * 0.62, w - 8, h * 0.85), name, 22, gold, 'serif')
        else:
            base = paper[int(rng.integers(len(paper)))]
            d.rectangle([0, 0, w, h], fill=base)
            ink = (20, 20, 22) if sum(base) > 400 else (236, 230, 214)
            band = paper[int(rng.integers(len(paper)))]
            yb = int(h * (0.08 + rng.random() * 0.1))
            d.rectangle([0, yb, w, yb + int(h * 0.05)], fill=band)
            vtext(cell, (6, h * 0.2, w - 6, h * 0.72), title, 30, ink, 'sans_b')
            vtext(cell, (8, h * 0.74, w - 8, h * 0.9), name, 22, ink, 'sans')
            r = w * 0.28
            d.ellipse([w / 2 - r, h * 0.94 - r, w / 2 + r, h * 0.94 + r], fill=band)
        # keep a 2 px plain edge (cover colour, sampled for the book sides)
        if c != NC - 1:
            d.rectangle([0, 0, 2, h], fill=base)
            d.rectangle([w - 3, 0, w, h], fill=base)
        im.paste(cell, (x0, 0))
    im = im.resize((CW * NC, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:CW * NC].astype(np.float32)
    # cloth weave, sun-faded spines, scuffed heads and tails
    a *= (0.94 + 0.06 * rng.random(a.shape[:2]))[..., None]
    grey = a.mean(axis=2, keepdims=True)
    fade = 0.06 + 0.14 * np.repeat(rng.random((1, NC)), CW, axis=1)
    a = a * (1 - fade[..., None]) + (grey * 1.1 + 0.04) * fade[..., None]
    ends = np.clip(1 - np.minimum(yy, H - 1 - yy) / 14.0, 0, 1)
    a = a * (1 - 0.3 * ends[..., None]) + 0.55 * (0.3 * ends[..., None])
    save(to_img(np.clip(a, 0, 1)), path)


# =============================================================================
# lace
# =============================================================================
def lace(path, N=256, seed=3):
    S = 2
    n = N * S
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    step = n / 2
    for j in range(3):
        for i in range(3):
            cx, cy = i * step, j * step
            # rosette: outer ring of petals, inner ring, centre
            for k in range(12):
                a = 2 * math.pi * k / 12
                r = step * 0.30
                px_, py_ = cx + math.cos(a) * r, cy + math.sin(a) * r
                pr = step * 0.09
                d.ellipse([px_ - pr, py_ - pr, px_ + pr, py_ + pr], outline=255, width=int(step * 0.035))
            for rr in (0.16, 0.42):
                r = step * rr
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=int(step * 0.04))
            r = step * 0.05
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
            # bars linking to the neighbours (net)
            for k in range(8):
                a = 2 * math.pi * k / 8 + math.pi / 8
                d.line([(cx + math.cos(a) * step * 0.42, cy + math.sin(a) * step * 0.42),
                        (cx + math.cos(a) * step * 0.72, cy + math.sin(a) * step * 0.72)], fill=255,
                       width=int(step * 0.03))
    # small picots in the gaps
    for j in range(2):
        for i in range(2):
            cx, cy = (i + 0.5) * step, (j + 0.5) * step
            r = step * 0.07
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=int(step * 0.03))
    im = im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    save(im.convert('RGB'), path)


if __name__ == '__main__':
    kind, out = sys.argv[1], sys.argv[2]
    {'portrait': portrait, 'dial': dial, 'rug': rug, 'floral': floral, 'spines': spines, 'lace': lace}[kind](out)
