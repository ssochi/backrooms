"""
floor_lamp - a classic floor lamp, switched off and unplugged: weighted brass dome
base on a felt pad, 22 mm brass stem with a coupling knuckle, brass socket with a
turn-key switch, frosted bulb, wire harp and finial holding a linen drum shade
(0.45 dia x 0.30 m, 1.30-1.60 m). The cloth-covered cord leaves the back of the base
and ends in a plug on the floor.

Origin: floor, centre of the base. Front faces -Y (the switch key points -Y/+X).
Materials of note:
  shade      the drum shade (outside and inside), own linen texture, UV: U 0..1 around
             the drum (seam at +X), V 0..1 bottom to top, no AO; the game may make it
             glow (emissive)
  lamp_bulb  frosted bulb glass (flat factors)
"""
import math
import os

import bmesh
import numpy as np
from mathutils import Vector

import props_lib as L

SR, SZ0, SZ1 = 0.225, 1.30, 1.60     # shade radius, bottom, top
SOCK = 1.255                         # socket bottom / harp saddle
HARP_TOP = SZ1 - 0.012


def linen_texture(path, w=1024, h=256, seed=21):
    """shade fabric (row 0 = bottom): cream linen slubs, heat-browned toward the top
    rim, a tide-line water stain, dust settled on the top edge"""
    rng = np.random.default_rng(seed)
    base = np.array(L.hexlin('#e3d8bd'))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    # threads: per-row / per-column brightness jitter (slubs), smoothed a little
    rows = rng.normal(0, 1, h)
    cols = rng.normal(0, 1, w)
    rows = np.convolve(rows, [0.25, 0.5, 0.25], 'same')
    cols = np.convolve(cols, [0.25, 0.5, 0.25], 'same')
    weave = 1.0 + 0.035 * rows[:, None] + 0.035 * cols[None, :]
    slub = rng.random((h, w)) < 0.004
    weave = np.where(slub, weave * 0.9, weave)

    def blob(scale):
        """smooth value noise with cells of `scale` px, periodic around the drum (u)"""
        cy, cx = max(1, int(h / scale)), max(1, int(w / scale))
        g = rng.random((cy + 1, cx + 1))
        g[:, cx] = g[:, 0]
        ys, xs = np.linspace(0, cy, h), np.linspace(0, cx, w)
        y0, x0 = np.minimum(ys.astype(int), cy - 1), np.minimum(xs.astype(int), cx - 1)
        fy, fx = ys - y0, xs - x0
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        top = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
        bot = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
        return top * (1 - fy[:, None]) + bot * fy[:, None]
    mott = 0.94 + 0.06 * blob(16)
    col = base[None, None] * (weave * mott)[..., None]
    # heat browning toward the top rim (strongest where the bulb sits, all round)
    heat = np.clip((v - 0.55) / 0.45, 0, 1) ** 2 * (0.7 + 0.3 * blob(32))
    col = col * (1 - 0.30 * heat[..., None]) + np.array(L.hexlin('#a0773d'))[None, None] * (0.30 * heat[..., None])
    # dust on the top edge, grime near the bottom edge where hands touch it
    top = np.clip((v - 0.93) / 0.07, 0, 1)
    col = col * (1 - 0.25 * top[..., None]) + np.array(L.hexlin('#8c867a'))[None, None] * (0.25 * top[..., None])
    bot = np.clip((0.06 - v) / 0.06, 0, 1) * (0.5 + 0.5 * blob(8))
    col = col * (1 - 0.18 * bot[..., None])
    # water stain: tide line ring at the back-left
    cx, cy, r = 0.62 * w, 0.42 * h, 0.085 * w
    d = np.hypot(xx - cx, (yy - cy) * 1.6) + (blob(6) - 0.5) * r * 0.5
    fill = np.clip((r - d) / (r * 0.4), 0, 1) * 0.10
    rim = np.exp(-((d - r) / (r * 0.06)) ** 2) * 0.30
    st = np.maximum(fill, rim)
    col = col * (1 - st[..., None]) + np.array(L.hexlin('#9a7a48'))[None, None] * st[..., None]
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 0, 1), 1 / 2.4) - 0.055)
    return L.image_from_array('shade_linen', srgb, path)


def drum_uv(ob, z0, z1):
    """U = angle / 2pi around Z (seam at +X, wrap fixed per face), V = height"""
    me = ob.data
    uvl = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        us, vs = [], []
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            us.append((math.atan2(co.y, co.x) / (2 * math.pi)) % 1.0)
            vs.append(min(1.0, max(0.0, (co.z - z0) / (z1 - z0))))
        if max(us) - min(us) > 0.5:
            us = [x + 1.0 if x < 0.5 else x for x in us]
        for li, uu, vv in zip(poly.loop_indices, us, vs):
            uvl.data[li].uv = (uu, vv)


def build():
    brass = L.material('lamp_brass', '#b48a45', rough=0.32, metal=1.0)
    felt = L.material('lamp_felt', '#2b2622', rough=0.95)
    cord = L.material('lamp_cord', '#3a2c22', rough=0.8)
    plug = L.material('lamp_plug', '#d9d3c4', rough=0.45)
    prong = L.material('lamp_prong', '#bdbbb4', rough=0.3, metal=1.0)
    bulb = L.material('lamp_bulb', '#efece3', rough=0.35)
    shade = L.material('shade', '#e3d8bd', rough=0.9)
    L.wear(brass, mottle=0.35, mottle_scale=9.0, grime='#3f321e', cav_dist=0.02, cav_amt=0.6, floor_h=0.06,
           floor_amt=0.45, speckle=0.35, streak=0.1)
    L.wear(cord, mottle=0.15, mottle_scale=30.0, grime='#1d1712', cav_amt=0.3, floor_h=0.03, floor_amt=0.4)
    L.wear(plug, mottle=0.15, mottle_scale=60.0, grime='#77705f', cav_dist=0.006, cav_amt=0.5, speckle=0.2)

    tex = linen_texture(os.path.join(L.WORK, 'shade_linen.jpg'))
    nt = shade.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = tex
    nt.links.new(t.outputs['Color'], L.bsdf(shade).inputs['Base Color'])

    p = []
    # ---------------------------------------------------------------- base
    p.append(L.cylinder(0.142, 0.003, (0, 0, 0.0015), mat=felt, segs=32))
    prof = [(0.0, 0.003), (0.146, 0.003), (0.149, 0.007), (0.147, 0.013), (0.128, 0.022), (0.090, 0.031),
            (0.045, 0.037), (0.024, 0.043), (0.019, 0.050), (0.019, 0.058), (0.0, 0.058)]
    p.append(L.lathe(prof, segs=32, mat=brass, sharp=40))
    # ---------------------------------------------------------------- stem + coupling knuckle
    p.append(L.cylinder(0.011, SOCK - 0.058 - 0.02, (0, 0, (0.058 + SOCK - 0.02) / 2), mat=brass, segs=14, caps=False))
    prof = [(0.0, 0.67), (0.0125, 0.67), (0.016, 0.678), (0.017, 0.69), (0.016, 0.702), (0.0125, 0.71), (0.0, 0.71)]
    p.append(L.lathe(prof, segs=14, mat=brass, sharp=50))
    # ---------------------------------------------------------------- harp saddle, socket, switch key
    p.append(L.cylinder(0.009, 0.02, (0, 0, SOCK - 0.012), mat=brass, segs=12))
    p.append(L.box_mm(-0.032, 0.032, -0.006, 0.006, SOCK - 0.004, SOCK + 0.002, brass, bev=0.002, seg=1))
    prof = [(0.0, SOCK), (0.016, SOCK), (0.019, SOCK + 0.006), (0.019, SOCK + 0.052), (0.0175, SOCK + 0.058),
            (0.0175, SOCK + 0.068), (0.014, SOCK + 0.072), (0.0, SOCK + 0.072)]
    p.append(L.lathe(prof, segs=16, mat=brass, sharp=40))
    kd = Vector((0.6, -0.8, 0.0))
    p.append(L.rod(Vector((0, 0, SOCK + 0.03)) + kd * 0.018, Vector((0, 0, SOCK + 0.03)) + kd * 0.032, 0.0025, brass,
                   segs=6))
    key = L.box((0.004, 0.016, 0.014), (0, 0, 0), brass, bev=0.002, seg=1)
    L.orient(key, Vector((0, 0, SOCK + 0.03)) + kd * 0.036, kd, roll=90)
    p.append(key)
    # ---------------------------------------------------------------- bulb (A19, frosted)
    bz = SOCK + 0.07
    prof = [(0.0, bz - 0.004), (0.0125, bz - 0.004), (0.0135, bz + 0.012), (0.020, bz + 0.035), (0.029, bz + 0.058),
            (0.0305, bz + 0.075), (0.027, bz + 0.093), (0.016, bz + 0.105), (0.0, bz + 0.109)]
    p.append(L.lathe(prof, segs=16, mat=bulb, sharp=60))
    # ---------------------------------------------------------------- harp, spider, finial
    harp = [(0.029, 0, SOCK - 0.001), (0.075, 0, SOCK + 0.10), (0.068, 0, SOCK + 0.25), (0.0, 0, HARP_TOP - 0.006)]
    for s in (-1, 1):
        p.append(L.sweep([(s * x, y, z) for (x, y, z) in harp], 0.0019, sides=6, mat=brass, fillet=0.06,
                         fillet_segs=4))
    p.append(L.cylinder(0.008, 0.012, (0, 0, HARP_TOP), mat=brass, segs=10))
    p.append(L.cylinder(0.016, 0.003, (0, 0, HARP_TOP + 0.007), mat=brass, segs=12))      # spider washer
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p.append(L.rod((0.014 * math.cos(a), 0.014 * math.sin(a), HARP_TOP + 0.007),
                       ((SR - 0.004) * math.cos(a), (SR - 0.004) * math.sin(a), SZ1 - 0.004), 0.0016, brass, segs=5))
    prof = [(0.0, HARP_TOP + 0.0085), (0.009, HARP_TOP + 0.0085), (0.010, HARP_TOP + 0.014), (0.006, HARP_TOP + 0.02),
            (0.0045, HARP_TOP + 0.024), (0.010, HARP_TOP + 0.034), (0.0105, HARP_TOP + 0.040),
            (0.007, HARP_TOP + 0.048),
            (0.0, HARP_TOP + 0.051)]
    p.append(L.lathe(prof, segs=14, mat=brass, sharp=50))
    # top and bottom wire rings of the shade frame (inside the fabric edge)
    for z in (SZ0 + 0.004, SZ1 - 0.004):
        p.append(L.torus(SR - 0.0045, 0.0018, segs=40, sides=4, mat=brass, loc=(0, 0, z)))
    # ---------------------------------------------------------------- shade: thin fabric drum with turned edges
    prof = [(SR - 0.003, SZ0), (SR + 0.0015, SZ0), (SR + 0.0015, SZ1), (SR - 0.003, SZ1), (SR - 0.003, SZ0)]
    sh = L.lathe(prof, segs=48, mat=shade, sharp=60)
    bm = bmesh.new()
    bm.from_mesh(sh.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bm.to_mesh(sh.data)
    bm.free()
    drum_uv(sh, SZ0, SZ1)
    p.append(sh)
    # ---------------------------------------------------------------- cord out of the back of the base + plug
    rc = 0.0032
    pts = [(0.0, 0.135, 0.009), (0.0, 0.17, rc), (0.03, 0.28, rc), (0.11, 0.42, rc), (0.12, 0.56, rc),
           (0.06, 0.70, rc), (0.04, 0.80, rc)]
    p.append(L.sweep(pts, rc, sides=6, mat=cord, fillet=0.06, fillet_segs=3))
    p.append(L.box_mm(0.022, 0.058, 0.80, 0.835, 0.0, 0.016, plug, bev=0.004, seg=1))
    for x in (0.032, 0.048):
        p.append(L.box_mm(x - 0.0008, x + 0.0008, 0.835, 0.851, 0.005, 0.0115, prong, bev=0.0))
    ob = L.join(p, 'floor_lamp')
    return {
        'objects': [ob],
        'keep_uv': ('shade',),
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 512,
        'preview': {'views': [{'az': -30, 'el': 12},
                              {'az': -20, 'el': -12, 'zoom': 3.2, 'target': (0, 0, 1.42)},
                              {'az': 20, 'el': 4, 'zoom': 3.0, 'target': (0, 0, 1.42),
                               'emit': {'shade': ('#ffd9a0', 2.5), 'lamp_bulb': ('#fff0d0', 6.0)}}]},
    }
