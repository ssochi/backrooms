#!/usr/bin/env python3
"""
Encode baked (and OIDN-denoised) lightmap atlases for the web, and build the
2D irradiance probe map used to light dynamic objects (props, rope, entities).

  python3 tools/level/encode_lightmaps.py level0

Inputs : tools/level/out/<level>_geometry.json, tools/level/out/bake/<level>_c{cx}_{cy}_dn.npy
Outputs: public/levels/<level>/lm/c{cx}_{cy}.webp   sqrt(L / LMAX) in sRGB-free 8 bit, top row = v=1
         public/levels/<level>/probe.webp            floor irradiance, 0.3 m per texel, same encoding
         public/levels/<level>/lightmaps.json        {lmax, probeRes, chunks:[...]} metadata
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LEVEL = sys.argv[1] if len(sys.argv) > 1 else 'level0'
OUT = os.path.join(ROOT, 'tools', 'level', 'out')
PUB = os.path.join(ROOT, 'public', 'levels', LEVEL)
LMAX = 6.0
PROBE_M = 0.3

geo = json.load(open(os.path.join(OUT, f'{LEVEL}_geometry.json')))
L = geo['layout']
SIZE = L['size']
ATLAS = L['atlas']
os.makedirs(os.path.join(PUB, 'lm'), exist_ok=True)

pres = int(round(SIZE / PROBE_M))
probe = np.zeros((pres, pres, 3), np.float32)
pw = np.zeros((pres, pres), np.float32)


def enc(a):
    return np.clip(np.sqrt(np.clip(a, 0, None) / LMAX) * 255.0 + 0.5, 0, 255).astype(np.uint8)


meta = []
missing = []
for ch in geo['chunks']:
    cx, cy = ch['cx'], ch['cy']
    p = os.path.join(OUT, 'bake', f'{LEVEL}_c{cx}_{cy}_dn.npy')
    if not os.path.exists(p):
        p = os.path.join(OUT, 'bake', f'{LEVEL}_c{cx}_{cy}.npy')
        if not os.path.exists(p):
            missing.append((cx, cy))
            continue
    a = np.load(p).astype(np.float32)            # row 0 = v 0 (bottom in Blender)
    img = Image.fromarray(enc(a[::-1]))           # PNG/WebP top row = v 1
    img.save(os.path.join(PUB, 'lm', f'c{cx}_{cy}.webp'), quality=90, method=6)
    meta.append({'cx': cx, 'cy': cy, 'file': f'lm/c{cx}_{cy}.webp'})

    # floor rect -> probe map
    u0, v0, u1, v1 = ch['floor_uv']
    ox, oz = ch['origin']
    S = ch['size']
    floor = a[v0:v1, u0:u1]                       # rows: z increasing, cols: x increasing
    fh, fw, _ = floor.shape
    n = int(round(S / PROBE_M))
    # box-filter down to probe resolution, ignoring black (inside-wall) texels
    ys = (np.arange(fh) * n // fh)
    xs = (np.arange(fw) * n // fw)
    acc = np.zeros((n, n, 3), np.float32)
    cnt = np.zeros((n, n), np.float32)
    valid = floor.max(axis=2) > 1e-4
    for yy in range(fh):
        row = floor[yy]
        vrow = valid[yy]
        np.add.at(acc[ys[yy]], xs[vrow], row[vrow])
        np.add.at(cnt[ys[yy]], xs[vrow], 1.0)
    px0 = int(round(ox / PROBE_M))
    pz0 = int(round(oz / PROBE_M))
    probe[pz0:pz0 + n, px0:px0 + n] += acc
    pw[pz0:pz0 + n, px0:px0 + n] += cnt

ok = pw > 0
probe[ok] /= pw[ok][:, None]
# fill holes (inside walls / pillars) from neighbours, wrapping
for it in range(12):
    if ok.all():
        break
    acc = np.zeros_like(probe)
    cnt = np.zeros_like(pw)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            acc += np.roll(np.roll(probe * ok[..., None], dy, 0), dx, 1)
            cnt += np.roll(np.roll(ok.astype(np.float32), dy, 0), dx, 1)
    fill = (~ok) & (cnt > 0)
    probe[fill] = acc[fill] / cnt[fill][:, None]
    ok = ok | fill

Image.fromarray(enc(probe)).save(os.path.join(PUB, 'probe.webp'), quality=92, method=6)
json.dump({'lmax': LMAX, 'probeRes': pres, 'probeMeters': PROBE_M, 'chunks': meta},
          open(os.path.join(PUB, 'lightmaps.json'), 'w'))
print(f'encoded {len(meta)} chunks, missing {missing}, probe {pres}x{pres}, '
      f'probe mean {probe.mean():.3f} p99 {np.percentile(probe, 99):.2f}')
