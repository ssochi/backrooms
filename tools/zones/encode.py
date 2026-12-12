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
import base64
import json
import math
import os
import struct
import subprocess
import sys
import zlib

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


_EXTENTS = {}


def prop_extent(model):
    """a prop model's bounds (min, max) in its own frame, from its GLB (node
    translations applied, nothing else)"""
    if model in _EXTENTS:
        return _EXTENTS[model]
    p = os.path.join(ROOT, 'public', 'models', 'props', model + '.glb')
    ext = None
    if os.path.exists(p):
        b = open(p, 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        j = json.loads(b[20:20 + n])
        mn, mx = [1e9] * 3, [-1e9] * 3
        for node in j.get('nodes', []):
            if 'mesh' not in node:
                continue
            t = node.get('translation', [0.0, 0.0, 0.0])
            for pr in j['meshes'][node['mesh']]['primitives']:
                acc = j['accessors'][pr['attributes']['POSITION']]
                if 'min' in acc:
                    for k in range(3):
                        mn[k] = min(mn[k], acc['min'][k] + t[k])
                        mx[k] = max(mx[k], acc['max'][k] + t[k])
        if mn[0] < 1e8:
            ext = (mn, mx)
    _EXTENTS[model] = ext
    return ext


def light_under_props(zone, zj, probe, probe_y, pm, ph, pw):
    """The probe is the baked floor light, and the floor under a sofa, a
    counter or a rack is in its shadow: the prop's own top, lit by the room,
    would read that shadow. Fill the cells under each static prop with the
    light of the floor round it, in the same room (a straight line to the
    cell crosses no wall) and on the same level."""
    ras_p = os.path.join(ROOT, 'public', 'zones', zone, 'rasters.json')
    if not os.path.exists(ras_p):
        return
    r = json.load(open(ras_p))
    RW, RH, RPX = r['w'], r['h'], r['px']
    move = np.frombuffer(zlib.decompress(base64.b64decode(r['move'])), np.uint8).reshape(RH, RW)
    wrap = bool(zj.get('wrap'))

    def solid(x, z):
        c, rr = int(math.floor(x / RPX)), int(math.floor(z / RPX))
        if wrap:
            c, rr = c % RW, rr % RH
        elif not (0 <= c < RW and 0 <= rr < RH):
            return True
        return bool(move[rr, c] & 1)

    def clear(x0, z0, x1, z1, own):
        """no wall between (x0, z0) and (x1, z1), ignoring the prop's own
        footprint (own(x, z): inside it)"""
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, int(L / (RPX * 0.75)))
        for i in range(1, n):
            t = i / n
            px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            if own(px, pz):
                continue
            if solid(px, pz):
                return False
        return True

    recs = []
    for pr in zj.get('props', []):
        if not pr.get('static', True):
            continue
        ext = prop_extent(pr['model'])
        if not ext:
            continue
        (mnx, _, mnz), (mxx, mxy, mxz) = ext
        s = pr.get('scale', 1.0) or 1.0
        recs.append((pr, mnx * s, mnz * s, mxx * s, mxz * s, mxy * s))
    recs.sort(key=lambda t: -(t[3] - t[1]) * (t[4] - t[2]))
    done = 0
    for pr, lx0, lz0, lx1, lz1, top in recs:
        x, y, z = pr['pos']
        yaw = pr.get('yaw', 0.0)
        c, sn = math.cos(yaw), math.sin(yaw)

        def local(px, pz):
            dx, dz = px - x, pz - z
            # three.js yaw about +y: local x = (cos, -sin), local z = (sin, cos)
            return dx * c - dz * sn, dx * sn + dz * c
        def own(px, pz):
            u, v = local(px, pz)
            return lx0 - 0.2 <= u <= lx1 + 0.2 and lz0 - 0.2 <= v <= lz1 + 0.2
        R = math.hypot(max(abs(lx0), abs(lx1)), max(abs(lz0), abs(lz1))) + 0.9
        c0, c1 = int(math.floor((x - R) / PROBE_M)), int(math.ceil((x + R) / PROBE_M))
        r0, r1 = int(math.floor((z - R) / PROBE_M)), int(math.ceil((z + R) / PROBE_M))
        under, ring = [], []
        for rr in range(r0, r1):
            zc = (rr + 0.5) * PROBE_M
            for cc in range(c0, c1):
                xc = (cc + 0.5) * PROBE_M
                u, v = local(xc, zc)
                inside = lx0 - 0.15 <= u <= lx1 + 0.15 and lz0 - 0.15 <= v <= lz1 + 0.15
                near = lx0 - 0.75 <= u <= lx1 + 0.75 and lz0 - 0.75 <= v <= lz1 + 0.75
                ri, ci = rr % ph, cc % pw
                if not wrap and not (0 <= rr < ph and 0 <= cc < pw):
                    continue
                if inside:
                    under.append((ri, ci))
                elif near and pm[ri, ci] and abs(probe_y[ri, ci] - y) < 0.6 and clear(x, z, xc, zc, own):
                    ring.append((ri, ci))
        if not under or len(ring) < 2:
            continue
        vals = np.array([probe[i, j] for i, j in ring])
        lum = vals.mean(axis=1)
        # the lit side of the ring (the shadow it casts is in the ring too)
        val = vals[lum >= np.percentile(lum, 50)].mean(axis=0)
        for i, j in under:
            if pm[i, j] and abs(probe_y[i, j] - y) < 0.6:
                probe[i, j] = np.maximum(probe[i, j], val)
        done += 1
    print(f'[encode] {zone}: light under {done} props filled from the floor round them')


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


def glb_coverage(path, S, margin):
    """texels of a chunk's lightmap atlas that belong to a face: every face is
    its own rectangle island, so the union of its triangles' TEXCOORD_1 bounds,
    grown by the bake's margin. (A face the bake left pitch black is still a
    face: it must stay black, not be filled from its neighbours.)
    Rows count from the bottom (v = 0), as the bakes do. None if unreadable."""
    import struct
    try:
        b = open(path, 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        js = json.loads(b[20:20 + n])
        o = 20 + n
        bl = struct.unpack('<I', b[o:o + 4])[0]
        bin_ = b[o + 8:o + 8 + bl]
    except (OSError, ValueError, struct.error):
        return None

    def acc(i):
        a = js['accessors'][i]
        bv = js['bufferViews'][a['bufferView']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride', 0)
        item = np.dtype(dt).itemsize * k
        if stride and stride != item:
            raw = np.frombuffer(bin_, dtype=np.uint8, count=stride * (a['count'] - 1) + item, offset=off)
            rows = np.stack([raw[i * stride:i * stride + item] for i in range(a['count'])])
            return rows.view(dt).reshape(a['count'], k)
        arr = np.frombuffer(bin_, dtype=dt, count=a['count'] * k, offset=off)
        return arr.reshape(a['count'], k) if k > 1 else arr

    cov = np.zeros((S, S), bool)
    any_uv = False
    for m in js.get('meshes', []):
        for pr in m.get('primitives', []):
            at = pr.get('attributes', {})
            if 'TEXCOORD_1' not in at:
                continue
            uv = acc(at['TEXCOORD_1']).astype(np.float64)
            idx = acc(pr['indices']).reshape(-1, 3) if 'indices' in pr else np.arange(len(uv)).reshape(-1, 3)
            t = uv[idx]                               # tris x 3 x 2 (glTF v runs down)
            u = t[..., 0] * S
            v = (1.0 - t[..., 1]) * S                 # back to Blender's v (up)
            c0 = np.clip(np.floor(u.min(1)) - margin, 0, S).astype(int)
            c1 = np.clip(np.ceil(u.max(1)) + margin, 0, S).astype(int)
            r0 = np.clip(np.floor(v.min(1)) - margin, 0, S).astype(int)
            r1 = np.clip(np.ceil(v.max(1)) + margin, 0, S).astype(int)
            for a0, a1, b0, b1 in zip(r0, r1, c0, c1):
                cov[a0:a1, b0:b1] = True
            any_uv = True
    return cov if any_uv else None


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
        cov = glb_coverage(os.path.join(pub, 'chunks', name + '.glb'), S, 4)
        if cov is not None:
            dark = int((cov & ~mask).sum())
            if dark:
                print(f'[encode] {zone} {name}: {dark} texels of faces left dark by the bake stay dark')
            mask = cov | mask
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
    light_under_props(zone, zj, probe, probe_y, pm, ph, pw)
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
