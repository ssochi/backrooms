#!/usr/bin/env python3
"""
Encode a zone's baked lightmaps for the game.

  python3 tools/zones/encode.py <zone> [--no-denoise] [--quality 90]

1. Denoises every bake that is newer than its _dn.npy (OIDN through Blender,
   tools/blender/denoise_bakes.py).
2. Encodes each atlas with a log curve (dark texels keep their precision):
       s = ln(1 + L / A0) / ln(1 + LMAX / A0),  L = A0 * (exp(s K) - 1)
   after a push-pull fill of the empty atlas space (so lossy WebP blocks never
   straddle a lit island and black background), as WebP.
3. Builds the probe map (floor irradiance at 0.3 m) from the up-facing faces.
4. Writes the lightmap section into public/zones/<zone>/zone.json.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BLENDER = os.environ.get('BLENDER', '/opt/blender/blender-4.5.17-linux-x64/blender')
A0 = 0.02
LMAX = 6.0
K = math.log(1 + LMAX / A0)
PROBE_M = 0.3


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--') else True
    return default


def enc(a):
    s = np.log1p(np.clip(a, 0, LMAX) / A0) / K
    return np.clip(s * 255.0 + 0.5, 0, 255).astype(np.uint8)


def push_pull(a, mask):
    """fill texels outside `mask` with a smooth extension of the inside"""
    levels = [(a * mask[..., None], mask.astype(np.float32))]
    while min(levels[-1][1].shape) > 1:
        v, w = levels[-1]
        h, wd = w.shape
        h2, w2 = (h + 1) // 2, (wd + 1) // 2
        vp = np.zeros((h2 * 2, w2 * 2, 3), np.float32)
        wp = np.zeros((h2 * 2, w2 * 2), np.float32)
        vp[:h, :wd] = v
        wp[:h, :wd] = w
        vs = vp.reshape(h2, 2, w2, 2, 3).sum(axis=(1, 3))
        ws = wp.reshape(h2, 2, w2, 2).sum(axis=(1, 3))
        levels.append((vs, ws))
    # normalise each level, then pull down
    filled = None
    for v, w in reversed(levels):
        cur = np.where(w[..., None] > 0, v / np.maximum(w[..., None], 1e-9), 0)
        if filled is not None:
            up = np.repeat(np.repeat(filled, 2, axis=0), 2, axis=1)[:w.shape[0], :w.shape[1]]
            cur = np.where(w[..., None] > 0, cur, up)
        filled = cur
    return np.where(mask[..., None], a, filled)


def main():
    zone = sys.argv[1]
    q = int(arg('--quality', 90))
    src_dir = os.path.join(ROOT, 'tools', 'zones', 'out', zone)
    bake_dir = os.path.join(src_dir, 'bake')
    pub = os.path.join(ROOT, 'public', 'zones', zone)
    os.makedirs(os.path.join(pub, 'lm'), exist_ok=True)
    atlas = json.load(open(os.path.join(src_dir, 'atlas.json')))
    zj_path = os.path.join(pub, 'zone.json')
    zj = json.load(open(zj_path))

    raw = sorted(f for f in os.listdir(bake_dir) if f.endswith('.npy') and not f.endswith('_dn.npy'))
    if not arg('--no-denoise', False):
        todo = []
        for f in raw:
            p = os.path.join(bake_dir, f)
            dn = p[:-4] + '_dn.npy'
            if not os.path.exists(dn) or os.path.getmtime(p) > os.path.getmtime(dn):
                todo.append(p)
        if todo:
            subprocess.run([BLENDER, '-b', '-P', os.path.join(ROOT, 'tools', 'blender', 'denoise_bakes.py'), '--'] + todo,
                           check=True, stdout=subprocess.DEVNULL)

    W, D = zj['size']
    pw, ph = int(math.ceil(W / PROBE_M)), int(math.ceil(D / PROBE_M))
    probe = np.zeros((ph, pw, 3), np.float32)
    probe_y = np.full((ph, pw), -1e9, np.float32)
    chunks = {}
    for f in raw:
        name = f[:-4]                     # c{cx}_{cz}
        key = name[1:]
        p = os.path.join(bake_dir, name + '_dn.npy')
        if not os.path.exists(p):
            p = os.path.join(bake_dir, f)
        a = np.load(p).astype(np.float32)   # row 0 = bottom (Blender)
        S = a.shape[0]
        mask = a.max(axis=2) > 0
        filled = push_pull(a, mask)
        img = Image.fromarray(enc(filled[::-1]))   # file top row = v 1
        out = os.path.join(pub, 'lm', name + '.webp')
        img.save(out, quality=q, method=6)
        chunks[key] = {'file': f'lm/{name}.webp', 'size': S}
        # probe: sample up-facing faces at probe cell centres
        for (x0, z0, x1, z1, y, tx, ty, tw, th, rot) in atlas.get(key, {}).get('floors', []):
            c0, c1 = int(math.floor(x0 / PROBE_M)), int(math.ceil(x1 / PROBE_M))
            r0, r1 = int(math.floor(z0 / PROBE_M)), int(math.ceil(z1 / PROBE_M))
            for r in range(r0, r1):
                zc = (r + 0.5) * PROBE_M
                if not (z0 <= zc <= z1):
                    continue
                for c in range(c0, c1):
                    xc = (c + 0.5) * PROBE_M
                    if not (x0 <= xc <= x1):
                        continue
                    fu = (xc - x0) / max(1e-6, x1 - x0)
                    fv = (z1 - zc) / max(1e-6, z1 - z0)     # v runs north
                    if rot:
                        px, py = tx + fv * th, ty + fu * tw
                    else:
                        px, py = tx + fu * tw, ty + fv * th
                    ix, iy = min(S - 1, int(px)), min(S - 1, int(py))
                    rr, cc = r % ph, c % pw
                    if y >= probe_y[rr, cc] - 0.05:
                        probe[rr, cc] = filled[iy, ix]
                        probe_y[rr, cc] = y
    # cells with no floor (inside walls): fill from neighbours so dynamic
    # objects next to walls do not pick up black
    pm = probe_y > -1e8
    if pm.any():
        probe = push_pull(probe, pm)
    Image.fromarray(enc(probe)).save(os.path.join(pub, 'probe.webp'), quality=95, method=6)
    zj['lm'] = {'enc': 'log', 'a0': A0, 'lmax': LMAX, 'chunks': chunks,
                'probe': {'file': 'probe.webp', 'res': [pw, ph], 'cell': PROBE_M}}
    with open(zj_path, 'w') as fo:
        json.dump(zj, fo, separators=(',', ':'))
    print(f'[encode] {zone}: {len(chunks)} lightmaps, probe {pw}x{ph}')


if __name__ == '__main__':
    main()
