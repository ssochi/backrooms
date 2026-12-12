"""
cardboard_box - brown corrugated moving box (RSC), 0.50 x 0.40 x 0.35 m, flaps
taped shut with brown packing tape along the top seam and down the short ends.
Slightly crushed: sagging top, bulging sides, one dented top corner.

Origin: floor, centred. Front (printed arrows) faces -Y.
"""
import math
import os

import bmesh
import numpy as np
from mathutils import Vector

import props_lib as L

W, D, H = 0.50, 0.40, 0.35
TAPE = 0.024        # half tape width (48 mm tape)
TAPE_DOWN = 0.075   # tape runs down the ends

# hand-written marker label on the front: simple stroke font, letter units (height 1)
STROKES = {
    'F': [[(0, 0), (0, 1), (0.55, 1)], [(0, 0.52), (0.42, 0.52)]],
    'I': [[(0.05, 0), (0.05, 1)]],
    'L': [[(0, 1), (0, 0), (0.5, 0)]],
    'E': [[(0.55, 1), (0, 1), (0, 0), (0.55, 0)], [(0, 0.5), (0.42, 0.5)]],
    'S': [[(0.55, 0.86), (0.42, 0.99), (0.17, 1.0), (0.02, 0.86), (0.05, 0.66), (0.25, 0.54), (0.48, 0.44),
           (0.58, 0.26), (0.5, 0.07), (0.3, 0.0), (0.1, 0.02), (0.0, 0.13)]],
    '-': [[(0.05, 0.5), (0.4, 0.5)]],
    '2': [[(0.02, 0.8), (0.15, 0.97), (0.4, 1.0), (0.55, 0.85), (0.5, 0.6), (0.0, 0.0), (0.58, 0.0)]],
}
ADV = {'F': 0.78, 'I': 0.32, 'L': 0.72, 'E': 0.78, 'S': 0.82, '-': 0.6, '2': 0.8}
LABEL = 'FILES 2'
LX0, LX1, LZ0, LZ1 = -0.215, -0.005, 0.205, 0.295     # label area on the front face (m)


def marker_label(text, wpx=512, hpx=220, seed=7):
    """thick felt-marker handwriting mask, row 0 = bottom"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:hpx, 0:wpx].astype(np.float32)
    dist = np.full((hpx, wpx), 1e9, np.float32)
    total = sum(ADV.get(c, 0.5) for c in text)
    m = 0.22
    sc = min(wpx / (total + 2 * m), hpx / (1 + 2 * m) * 0.85)
    r = 0.085 * sc
    x0 = m * sc
    slope = -0.035
    for c in text:
        if c in STROKES:
            ang = rng.normal(0.0, 0.05)
            dy = rng.normal(0.0, 0.04)
            ca, sa = np.cos(ang), np.sin(ang)
            for stroke in STROKES[c]:
                pts = np.array(stroke, float) + rng.normal(0.0, 0.022, (len(stroke), 2))
                q = []
                for px, py in pts:
                    px, py = px - 0.3, py - 0.5
                    px, py = px * ca - py * sa + 0.3, px * sa + py * ca + 0.5
                    X = x0 + px * sc
                    Y = (m + py + dy) * sc + (hpx - (1 + 2 * m) * sc) / 2 + slope * X
                    q.append((X, Y))
                for (ax, ay), (bx, by) in zip(q[:-1], q[1:]):
                    ex, ey = bx - ax, by - ay
                    l2 = max(ex * ex + ey * ey, 1e-6)
                    t = np.clip(((xx - ax) * ex + (yy - ay) * ey) / l2, 0.0, 1.0)
                    d = np.hypot(xx - (ax + t * ex), yy - (ay + t * ey))
                    dist = np.minimum(dist, d)
        x0 += ADV.get(c, 0.5) * sc
    return np.clip((r + 1.0 - dist) / 2.0, 0.0, 1.0)


def grid_box(xs, ys, zs, mats):
    bm = bmesh.new()

    def face(us, vs, f):
        vv = [[bm.verts.new(f(u, v)) for u in us] for v in vs]
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
    x0, x1, y0, y1, z0, z1 = xs[0], xs[-1], ys[0], ys[-1], zs[0], zs[-1]
    face(xs, ys, lambda u, v: (u, v, z1))
    face(xs, ys, lambda u, v: (u, v, z0))
    face(xs, zs, lambda u, v: (u, y0, v))
    face(xs, zs, lambda u, v: (u, y1, v))
    face(ys, zs, lambda u, v: (x0, u, v))
    face(ys, zs, lambda u, v: (x1, u, v))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        c = f.calc_center_median()
        n = f.normal
        tape = (n.z > 0.9 and abs(c.y) < TAPE) or (abs(n.x) > 0.9 and abs(c.y) < TAPE and c.z > H - TAPE_DOWN)
        tape = tape or (n.z < -0.9 and abs(c.y) < TAPE) or (abs(n.x) > 0.9 and abs(c.y) < TAPE and c.z < TAPE_DOWN)
        f.material_index = 1 if tape else 0
    ob = L.obj_from_bm('box', bm)
    for m in mats:
        ob.data.materials.append(m)
    return ob


def build():
    card = L.material('cardboard', '#98703f', rough=0.88)
    tape = L.material('packing_tape', '#7a5126', rough=0.3)

    def arrow(x0, z0, s):
        def fn(nb, pos):
            x, y, z = nb.xyz(pos)
            front = nb.math('LESS_THAN', y, -D / 2 + 0.02)
            dx = nb.math('ABSOLUTE', nb.sub(x, x0))
            shaft = nb.mul(nb.math('LESS_THAN', dx, 0.18 * s),
                           nb.mul(nb.math('GREATER_THAN', z, z0 - 0.55 * s), nb.math('LESS_THAN', z, z0 + 0.1 * s)))
            hz = nb.sub(z0 + 0.6 * s, z)
            head = nb.mul(nb.math('LESS_THAN', dx, nb.mul(hz, 0.75)),
                          nb.mul(nb.math('GREATER_THAN', z, z0 + 0.05 * s), nb.math('LESS_THAN', z, z0 + 0.6 * s)))
            ink = nb.remap(nb.noise(pos, scale=90.0, detail=2.0), 0.25, 0.5, 0.55, 0.85)
            return nb.mul(nb.mul(nb.mx(shaft, head), front), ink)
        return fn

    def stamp(nb, pos):
        # box maker's certificate ring on the right end
        x, y, z = nb.xyz(pos)
        side = nb.math('GREATER_THAN', x, W / 2 - 0.02)
        dy, dz = nb.sub(y, 0.08), nb.sub(z, 0.12)
        r = nb.math('SQRT', nb.add(nb.mul(dy, dy), nb.mul(dz, dz)))
        ring = nb.mul(nb.math('GREATER_THAN', r, 0.040), nb.math('LESS_THAN', r, 0.046))
        ring2 = nb.mul(nb.math('GREATER_THAN', r, 0.026), nb.math('LESS_THAN', r, 0.0285))
        ink = nb.remap(nb.noise(pos, scale=120.0, detail=2.0), 0.2, 0.5, 0.4, 0.75)
        return nb.mul(nb.mul(nb.mx(ring, ring2), side), ink)

    label = L.image_from_array('box_label', marker_label(LABEL), os.path.join(L.WORK, 'box_label.jpg'),
                               noncolor=True)

    def scrawl(nb, pos):
        # felt-marker label someone wrote on the front, upper left
        x, y, z = nb.xyz(pos)
        front = nb.math('LESS_THAN', y, -D / 2 + 0.02)
        uv = nb.new('ShaderNodeCombineXYZ')
        nb._in(uv.inputs[0], nb.mul(nb.sub(x, LX0), 1.0 / (LX1 - LX0)))
        nb._in(uv.inputs[1], nb.mul(nb.sub(z, LZ0), 1.0 / (LZ1 - LZ0)))
        tex = nb.new('ShaderNodeTexImage', image=label, extension='CLIP', interpolation='Linear')
        nb._in(tex.inputs['Vector'], uv.outputs[0])
        return nb.mul(tex.outputs['Color'], front)

    L.wear(card, mottle=0.16, mottle_scale=4.0, grime='#4f3a24', cav_dist=0.03, cav_amt=0.35, floor_h=0.10,
           floor_amt=0.45, chip='#b8936a', chip_edge=0.005, chip_amt=0.45, chip_scale=25.0, chip_thresh=0.5,
           speckle=0.4, streak=0.08,
           extra=[(arrow(0.12, 0.24, 0.05), '#3b2a1d'), (arrow(0.19, 0.24, 0.05), '#3b2a1d'),
                  (stamp, '#4a3524'), (scrawl, '#18181c')])
    L.wear(tape, mottle=0.25, mottle_scale=12.0, grime='#5b4128', cav_amt=0.2, floor_h=0.06, floor_amt=0.4)

    def br(a, b, n, extra=()):
        return sorted(set([round(v, 5) for v in np.linspace(a, b, n)] + [round(e, 5) for e in extra]))
    xs = br(-W / 2, W / 2, 9)
    ys = br(-D / 2, D / 2, 7, (-TAPE, TAPE))
    zs = br(0.0, H, 7, (H - TAPE_DOWN, TAPE_DOWN))
    ob = grid_box(xs, ys, zs, [card, tape])
    L.bevel(ob, 0.005, 2, angle=40, harden=False)
    ob = L.join([ob], 'cardboard_box')

    def crush(v):
        x, y, z = v.x, v.y, v.z
        u, w, h = x / (W / 2), y / (D / 2), z / H
        bx = max(0.0, 1 - u * u)
        by = max(0.0, 1 - w * w)
        # top sags between the folds, flap seam dips a little more
        if z > H - 0.04:
            v.z -= 0.013 * bx * by * (0.6 + 0.4 * math.exp(-(y / 0.06) ** 2)) * (z - (H - 0.04)) / 0.04
        # sides bulge outward (contents pushing), most at mid height
        s = math.sin(math.pi * min(max(h, 0), 1))
        if abs(x) > W / 2 - 0.03:
            v.x += math.copysign(0.007, x) * by * s
        if abs(y) > D / 2 - 0.03:
            v.y += math.copysign(0.009, y) * bx * s
        # dented top-front-right corner
        c = Vector((W / 2, -D / 2, H))
        d = (v - c).length
        if d < 0.15:
            f = (1 - d / 0.15) ** 2
            v += Vector((-0.6, 0.5, -1.0)).normalized() * 0.032 * f
        # small irregularities
        v.x += 0.0015 * math.sin(41 * y + 13 * z) * math.sin(23 * z)
        v.y += 0.0015 * math.sin(37 * x + 17 * z) * math.sin(29 * z + 1)
        v.z += 0.0012 * math.sin(31 * x + 7) * math.sin(27 * y) * (h > 0.5)
        return v
    L.deform(ob, crush)
    L.smooth(ob, 35)
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 24,
        'preview': {'views': [{'az': -30, 'el': 25}, {'az': 60, 'el': 35}]},
    }
