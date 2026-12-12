#!/usr/bin/env python3
"""
Builds the runtime surface textures from CC0 ambientCG scans plus procedural
detail (all tileable):

  public/textures/l0_wall_albedo.jpg   mono-yellow chevron-stripe wallpaper (1.2 m x 1.2 m tile)
  public/textures/l0_wall_normal.jpg   paper relief (from Wallpaper001A) + strip seams
  public/textures/l0_carpet_albedo.jpg damp olive carpet (Carpet011, regraded)
  public/textures/l0_carpet_normal.jpg
  public/textures/l0_ceiling_albedo.jpg acoustic tiles with T-bar grid (OfficeCeiling001, regraded, 3.6 m tile)
  public/textures/grime.jpg            large-scale tileable grime/water-stain mask (R: stains, G: soft noise, B: wet patches)
  public/textures/troffer_lens.png     prismatic lens emission pattern for 2x2 / 2x4 fixtures
  ... plus concrete for the basement level.

Source scans are expected in SRC (downloaded from ambientcg.com, CC0).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/966232576945/scratchpad/tex/dl'
OUT = os.path.join(ROOT, 'public', 'textures')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def load(name, kind, size=None):
    p = os.path.join(SRC, name, f'{name}_2K-JPG_{kind}.jpg')
    im = Image.open(p).convert('RGB')
    if size:
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def save(arr, name, q=90):
    arr = np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    p = os.path.join(OUT, name)
    if name.endswith('.png'):
        im.save(p, optimize=True)
    else:
        im.save(p, quality=q, optimize=True, progressive=False)
    print('wrote', name, im.size)


def tile_noise(n, octaves=5, base=4, seed=0, persistence=0.55):
    """tileable value-ish noise via random-phase periodic cosines summed over octaves"""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    f = np.zeros((n, n), np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        k = base * (2 ** o)
        for _ in range(6):
            kx, ky = r.integers(-k, k + 1, size=2)
            if kx == 0 and ky == 0:
                continue
            f += amp * np.cos(2 * math.pi * (kx * x + ky * y) + r.uniform(0, 2 * math.pi)).astype(np.float32)
        tot += amp * 6
        amp *= persistence
    f = (f - f.min()) / (f.max() - f.min())
    return f


def srgb(c):
    return np.array(c, np.float32) / 255.0


# -----------------------------------------------------------------------------
# Wallpaper: 1.2 m x 1.2 m tile at 1024 px. Pattern: wide pale bands separated by
# thin double pinstripes; columns of stacked chevrons ("flame" ikat) between them.
# Low contrast - from a few metres away it reads as plain yellow, up close it is
# the familiar old office wallpaper.
# -----------------------------------------------------------------------------
def wallpaper():
    n = 1024
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u = x / n * 1.2   # metres
    v = y / n * 1.2
    base = srgb((214, 198, 124))
    dark = srgb((188, 170, 96))
    light = srgb((222, 208, 140))
    # columns repeat every 0.15 m (8 per tile)
    col = (u / 0.15) % 1.0
    # pinstripes at the column edges
    pin = np.exp(-((col - 0.04) / 0.012) ** 2) + np.exp(-((col - 0.10) / 0.010) ** 2) * 0.7
    # chevrons in the middle of the column: stacked V shapes every 0.075 m vertically
    cx = (col - 0.58) / 0.30                        # -1..1 across chevron column
    inside = np.clip(1.0 - np.abs(cx) ** 6, 0, 1)
    phase = (v / 0.075 + np.abs(cx) * 0.9) % 1.0
    chev = (np.exp(-((phase - 0.5) / 0.09) ** 2)) * inside
    # ragged ikat edges: jitter chevron with noise
    jitter = tile_noise(n, octaves=4, base=16, seed=11)
    chev *= np.clip(0.55 + jitter * 0.8, 0, 1)
    pat = np.clip(pin * 0.55 + chev * 0.65, 0, 1)[..., None]
    alb = base * (1 - pat) + dark * pat
    # broad light band between columns
    band = np.exp(-((col - 0.25) / 0.05) ** 2)[..., None] * 0.35
    alb = alb * (1 - band) + light * band
    # paper fibre / print irregularity
    fib = load('Wallpaper001A', 'Color', n)
    fibl = fib.mean(axis=2, keepdims=True)
    alb *= 0.86 + 0.14 * (fibl / fibl.mean())
    # slight low-frequency discolouration
    lf = tile_noise(n, octaves=3, base=2, seed=12)[..., None]
    alb *= 0.95 + 0.07 * lf
    # vertical seam between wallpaper strips every 0.6 m (2 strips per tile)
    seam = (np.abs(((u / 0.6) % 1.0) - 0.0) < 0.0025) | (np.abs(((u / 0.6) % 1.0) - 1.0) < 0.0025)
    alb[seam] *= 0.93
    save(alb, 'l0_wall_albedo.jpg', 88)
    # normal: paper relief from scan, plus seam groove
    nrm = load('Wallpaper001A', 'NormalGL', n)
    nrm = (nrm - 0.5) * 0.8 + 0.5
    seam_x = ((u / 0.6) % 1.0)
    groove = np.where(seam_x < 0.004, -0.25, np.where(seam_x > 0.996, 0.25, 0.0))
    nrm[..., 0] = np.clip(nrm[..., 0] + groove, 0, 1)
    save(nrm, 'l0_wall_normal.jpg', 90)


# -----------------------------------------------------------------------------
# Carpet: Carpet011 regraded from bright yellow to damp olive/khaki; covers 1.5 m.
# -----------------------------------------------------------------------------
def carpet():
    n = 1024
    c = load('Carpet011', 'Color', n)
    lum = c.mean(axis=2, keepdims=True)
    tint = srgb((150, 134, 80))
    alb = tint * (0.70 + 0.55 * (lum / lum.mean() - 1.0) + 0.30)
    alb = np.clip(alb * 0.95, 0, 1)
    save(alb, 'l0_carpet_albedo.jpg', 86)
    nrm = load('Carpet011', 'NormalGL', n)
    save(nrm, 'l0_carpet_normal.jpg', 88)


# -----------------------------------------------------------------------------
# Ceiling: OfficeCeiling001 (6x6 tiles = 3.6 m), regraded to aged off-white/yellow,
# T-bar grid slightly darker, a few water-stained tiles.
# -----------------------------------------------------------------------------
def ceiling():
    n = 1024
    c = load('OfficeCeiling001', 'Color', n)
    lum = c.mean(axis=2, keepdims=True)
    tint = srgb((200, 194, 164))
    alb = tint * (lum / np.percentile(lum, 70))
    # grid lines: detect darker thin lines in source and darken further (dirty T-bar)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    t = n / 6.0
    gx = np.minimum(x % t, t - x % t)
    gy = np.minimum(y % t, t - y % t)
    grid = (np.minimum(gx, gy) < 4.0)[..., None]
    alb = np.where(grid, alb * 0.78, alb)
    # stains on 4 random tiles
    stain = tile_noise(n, octaves=5, base=3, seed=21)
    for _ in range(4):
        ti, tj = rng.integers(0, 6, size=2)
        m = np.zeros((n, n), np.float32)
        m[int(tj * t):int((tj + 1) * t), int(ti * t):int((ti + 1) * t)] = 1.0
        cxp, cyp = (ti + 0.5) * t, (tj + 0.5) * t
        rr = np.sqrt((x - cxp) ** 2 + (y - cyp) ** 2) / t
        ring = np.clip(1.0 - np.abs(rr - 0.32 - stain * 0.12) / 0.05, 0, 1) * 0.35
        blot = np.clip(0.45 - rr - stain * 0.2, 0, 1) * 0.5
        alb *= 1 - (m * (ring + blot))[..., None] * np.array([0.25, 0.32, 0.55])
    save(alb, 'l0_ceiling_albedo.jpg', 86)


# -----------------------------------------------------------------------------
# Grime mask (tileable, 512): R = blotchy stains (from Wallpaper002B scan),
# G = soft broad noise, B = wet carpet patches.
# -----------------------------------------------------------------------------
def grime():
    n = 512
    g = load('Wallpaper002B', 'Color', n).mean(axis=2)
    stains = 1.0 - (g - g.min()) / (g.max() - g.min())
    stains = np.clip((stains - 0.15) * 1.6, 0, 1)
    soft = tile_noise(n, octaves=4, base=2, seed=31)
    wet = tile_noise(n, octaves=5, base=3, seed=32, persistence=0.6)
    wet = np.clip((wet - 0.62) * 4.0, 0, 1)
    arr = np.stack([stains, soft, wet], axis=2)
    save(arr, 'grime.jpg', 90)


# -----------------------------------------------------------------------------
# Troffer lens: prismatic acrylic (tiny pyramids) with brighter bands where the
# tubes are. 256x256 for a 2x2 fixture (use 2 tubes), 256x512 for 2x4 (3 tubes).
# -----------------------------------------------------------------------------
def troffer():
    for name, w, h, tubes in (('troffer_lens_2x2.png', 256, 256, 2), ('troffer_lens_2x4.png', 256, 512, 3)):
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        u = x / w
        v = y / h
        # tube glow along v (tubes run the long way)
        glow = np.zeros_like(u)
        for i in range(tubes):
            c = (i + 0.5) / tubes
            glow += np.exp(-((u - c) / 0.11) ** 2)
        glow = 0.72 + 0.28 * glow / glow.max()
        # prismatic micro-pattern
        p = 5.0
        prism = 0.92 + 0.08 * np.abs(np.sin(x * math.pi / p) * np.sin(y * math.pi / p))
        # darker ends (tube sockets) and frame falloff
        edge = np.clip(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) / 0.06, 0, 1) ** 0.5
        lum = glow * prism * (0.75 + 0.25 * edge)
        arr = np.stack([lum, lum * 0.985, lum * 0.94], axis=2)
        save(arr, name)


# -----------------------------------------------------------------------------
# Concrete for the basement levels
# -----------------------------------------------------------------------------
def concrete():
    n = 1024
    f = load('Concrete047A', 'Color', n)
    save(f * np.array([0.92, 0.92, 0.9]), 'l1_floor_albedo.jpg', 86)
    save(load('Concrete047A', 'NormalGL', n), 'l1_floor_normal.jpg', 88)
    w = load('Concrete034', 'Color', n)
    save(w * np.array([0.82, 0.82, 0.8]), 'l1_wall_albedo.jpg', 86)
    save(load('Concrete034', 'NormalGL', n), 'l1_wall_normal.jpg', 88)
    p = load('Concrete031', 'Color', n)
    save(p, 'l1_pillar_albedo.jpg', 86)


if __name__ == '__main__':
    wallpaper()
    carpet()
    ceiling()
    grime()
    troffer()
    concrete()
