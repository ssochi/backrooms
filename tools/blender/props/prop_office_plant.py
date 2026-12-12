"""
office_plant - a corn plant (Dracaena fragrans 'Massangeana') in a plain grey plastic office
planter: three cut canes of different heights (bark with leaf-scar rings, pale callused cut
tops), five leafy side shoots just under the cuts, each a rosette of arching strap leaves
(real geometry, a pale stripe down the middle, parallel veins). The oldest leaves at the
bottom of each rosette yellowing or dry and brown, a few dead ones hanging down the canes,
brown tip-burn on many; dusty. Four dead leaves lie curled on the soil (dark potting mix
with perlite, a dry crust).

Planter 0.40 m across the rim, 0.37 m high; plant top about 1.45 m. Spread about 0.55 m,
grown all round (no front: it is placed at different yaws).
Origin: floor, centre of the planter.
"""
import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import props_lib as L
import props_lib_a4b as B
import props_lib_cellar as LC
import props_lib_house as LH

POT_R_TOP, POT_R_BOT, POT_H = 0.188, 0.158, 0.345    # outer wall (the rim adds to these)
SOIL_Z = 0.335
SEG = 7                         # leaf segments along the length

# canes: base (x, y), top (x, y, z), radius base / top
CANES = [((-0.045, 0.032), (-0.056, 0.040, 1.150), 0.028, 0.024),
         ((0.060, 0.018), (0.068, 0.012, 0.870), 0.026, 0.022),
         ((0.000, -0.060), (0.004, -0.068, 0.640), 0.024, 0.021)]
R_MAX = 0.29                    # leaves stay inside this radius (a 0.58 m spread at most)
# side shoots: (cane, z below the cut, heading deg, length, leaves, seed)
SHOOTS = [(0, 0.022, 140.0, 0.115, 34, 1), (0, 0.034, -25.0, 0.075, 29, 2), (1, 0.020, 35.0, 0.095, 32, 3),
          (1, 0.030, -120.0, 0.070, 27, 4), (2, 0.020, -75.0, 0.090, 31, 5)]
WIDTH = [0.30, 0.68, 0.90, 1.0, 0.97, 0.84, 0.58, 0.0]     # leaf width along its length (8 stations)


def leaf_points(base, az, pitch0, droop, length, curl=0.0):
    """centre line of an arching leaf: starts at `pitch0` above horizontal heading `az`,
    bends down by `droop` radians over its length (more toward the tip)"""
    pts = [Vector(base)]
    dirs = []
    for i in range(SEG):
        t = (i + 0.5) / SEG
        p = pitch0 - droop * t ** 1.35
        a = az + curl * t
        d = Vector((math.cos(p) * math.cos(a), math.cos(p) * math.sin(a), math.sin(p)))
        dirs.append(d)
        pts.append(pts[-1] + d * (length / SEG))
    return pts, dirs


def add_leaf(bm, lay, lay2, base, az, pitch0, droop, length, width, age, tip, rnd, fold=0.22, twist=0.0,
             curl=0.0, floor_z=None, rmax=None):
    pts, dirs = leaf_points(base, az, pitch0, droop, length, curl)
    for _ in range(12):
        if rmax is None or max(math.hypot(p.x, p.y) for p in pts) + 0.5 * width <= rmax:
            break
        if pitch0 < math.radians(78):
            pitch0 += math.radians(6)
            droop *= 0.96
        else:
            length *= 0.92
        pts, dirs = leaf_points(base, az, pitch0, droop, length, curl)
    if floor_z is not None:
        for p in pts:
            p.z = max(p.z, floor_z)
    rows = []
    for i in range(SEG):
        P = pts[i]
        T = (dirs[max(0, i - 1)] + dirs[i]).normalized() if i > 0 else dirs[0]
        S = T.cross(Vector((0, 0, 1)))
        if S.length < 1e-4:
            S = Vector((math.sin(az), -math.cos(az), 0.0))
        S.normalize()
        t = i / SEG
        tw = twist * t
        R = Matrix.Rotation(tw, 3, T)
        S = R @ S
        N = S.cross(T).normalized()
        hw = 0.5 * width * WIDTH[i]
        k = fold * (1.0 - t)
        rows.append([P - S * hw + N * hw * k, P.copy() - N * hw * 0.05, P + S * hw + N * hw * k])
    tipv = bm.verts.new(pts[-1])
    vr = [[bm.verts.new(c) for c in r] for r in rows]

    def setc(f, coords):
        for l_, (t_, s_) in zip(f.loops, coords):
            l_[lay] = (t_, s_, age)
            l_[lay2] = (tip, rnd, 0.0)
    for i in range(SEG - 1):
        t0, t1 = i / SEG, (i + 1) / SEG
        f = bm.faces.new((vr[i][0], vr[i][1], vr[i + 1][1], vr[i + 1][0]))
        setc(f, ((t0, -1.0), (t0, 0.0), (t1, 0.0), (t1, -1.0)))
        f = bm.faces.new((vr[i][1], vr[i][2], vr[i + 1][2], vr[i + 1][1]))
        setc(f, ((t0, 0.0), (t0, 1.0), (t1, 1.0), (t1, 0.0)))
    t0 = (SEG - 1) / SEG
    f = bm.faces.new((vr[-1][0], vr[-1][1], tipv))
    setc(f, ((t0, -1.0), (t0, 0.0), (1.0, 0.0)))
    f = bm.faces.new((vr[-1][1], vr[-1][2], tipv))
    setc(f, ((t0, 0.0), (t0, 1.0), (1.0, 0.0)))


def build():
    rng = np.random.default_rng(1996)

    # ------------------------------------------------------------------ materials
    def leaf_colour(nb):
        lf = nb.xyz(LH.attr(nb, 'leaf'))
        l2 = nb.xyz(LH.attr(nb, 'leaf2'))
        t, s, age = lf
        tip, rnd = l2[0], l2[1]
        a_s = nb.math('ABSOLUTE', s)
        c = nb.mix(nb.math('MINIMUM', age, 1.0, clamp=True), '#4b7d2b', '#22421a')
        c = nb.mix(nb.math('SUBTRACT', age, 1.0, clamp=True), c, '#b39a26')
        c = nb.mix(nb.math('SUBTRACT', age, 2.0, clamp=True), c, '#6a4722')
        # the cultivar's pale stripe down the middle (fades as the leaf yellows)
        green = nb.sub(1.0, nb.math('SUBTRACT', age, 1.2, clamp=True))
        stripe = nb.mul(nb.mul(nb.remap(a_s, 0.20, 0.07), green), nb.remap(t, 0.0, 0.15, 0.25, 0.6))
        c = nb.mix(stripe, c, '#7f9a3c')
        # parallel veins and a darker margin
        vein = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(a_s, 9.0)), 0.5)), 0.1, 0.0), 0.12)
        c = nb.mix(vein, c, '#1d3317')
        c = nb.mix(nb.mul(nb.remap(a_s, 0.8, 1.0), 0.35), c, '#223a1a')
        # yellow halo then dry brown tip (tip burn), length per leaf
        tt = nb.sub(1.0, t)
        halo = nb.mul(nb.math('DIVIDE', nb.sub(nb.add(tip, 0.07), tt), 0.07, clamp=True), nb.math('GREATER_THAN', tip, 0.005))
        c = nb.mix(nb.mul(halo, 0.8), c, '#a8922c')
        burn = nb.math('DIVIDE', nb.sub(tip, tt), 0.012, clamp=True)
        c = nb.mix(burn, c, '#5e4123')
        # per-leaf variation
        return nb.mix(nb.mul(rnd, 0.3), c, '#365a21')

    leafm = L.material('plant_leaf', '#2f5a25', rough=0.36)
    nbl = L.NB(leafm)
    base_c = leaf_colour(nbl)
    L.wear(leafm, base=base_c, mottle=0.10, mottle_scale=25.0, grime='#18200f', cav_dist=0.08, cav_amt=0.45,
           speckle=0.2, extra=[B.dust(0.22, scale=30.0, col='#8f8e80', nz0=0.4, nz1=0.95)])

    def rings(nb, pos):
        # leaf-scar rings up the canes and shoots, vertical bark fissures
        z = nb.xyz(pos)[2]
        w = nb.add(z, nb.mul(nb.noise(pos, scale=25.0, detail=2.0), 0.006))
        f = nb.math('FRACT', nb.mul(w, 1.0 / 0.0135))
        ring = nb.remap(nb.math('ABSOLUTE', nb.sub(f, 0.5)), 0.12, 0.04)
        sv = nb.vscale(pos, (60.0, 60.0, 4.0))
        fis = nb.remap(nb.noise(sv, scale=1.0, detail=3.0), 0.62, 0.72)
        return nb.mx(nb.mul(ring, 0.75), nb.mul(fis, 0.5))

    def callus(nb, pos):
        # pale callused cut on top of each cane, a dark ring round it
        up = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.75, 0.9)
        return up

    cane = L.material('plant_cane', '#75685a', rough=0.85)
    L.wear(cane, mottle=0.25, mottle_scale=12.0, grime='#2e271f', cav_dist=0.03, cav_amt=0.6, floor_h=0.0,
           speckle=0.3, extra=[(rings, '#3d342a'), (callus, '#b59f7b'),
                               (lambda nb, p: nb.mul(nb.remap(nb.noise(p, scale=40.0, detail=3.0), 0.6, 0.7), 0.6),
                                '#9d9080'), B.dust(0.4, scale=20.0, col='#9c978b')])
    stem = L.material('plant_stem', '#5f6a3d', rough=0.7)
    L.wear(stem, mottle=0.2, mottle_scale=20.0, grime='#2b2c1c', cav_dist=0.03, cav_amt=0.5, speckle=0.2,
           extra=[(rings, '#46432c')])

    def perlite(nb, pos):
        return nb.mul(nb.remap(nb.noise(pos, scale=300.0, detail=1.0), 0.72, 0.75), 0.8)

    def crust(nb, pos):
        return nb.mul(nb.remap(nb.noise(pos, scale=14.0, detail=4.0, rough=0.7), 0.5, 0.65), 0.7)

    def chips(nb, pos):
        return nb.mul(nb.remap(nb.voronoi(pos, scale=70.0, feature='F1', out='Distance'), 0.12, 0.05), 0.55)

    soil = L.material('plant_soil', '#33251a', rough=0.95)
    L.wear(soil, mottle=0.3, mottle_scale=20.0, grime='#1a120c', cav_dist=0.03, cav_amt=0.6, speckle=0.0,
           extra=[(crust, '#5d4d3e'), (chips, '#5a3f28'), (perlite, '#c2beb2'),
                  B.dust(0.25, scale=12.0, col='#7f776b')])

    def limescale(nb, pos):
        # pale water marks run down the outside from the rim, a tide ring where a saucer stood
        x, y, z = nb.xyz(pos)
        sv = nb.vscale(pos, (40.0, 40.0, 2.5))
        st = nb.remap(nb.noise(sv, scale=2.0, detail=3.0), 0.58, 0.72)
        top = nb.remap(z, 0.10, 0.36, 0.2, 1.0)
        ring = nb.remap(nb.math('ABSOLUTE', nb.sub(z, 0.045)), 0.006, 0.002)
        n = nb.remap(nb.noise(pos, scale=30.0, detail=3.0), 0.3, 0.7, 0.3, 1.0)
        out = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.5, 0.2)
        return nb.mul(nb.mx(nb.mul(st, top), nb.mul(ring, n)), nb.mul(out, 0.6))

    pot = B.plastic('plant_pot', '#6d6f71', rough=0.55, grime='#2e2d2a', mottle=0.12, mottle_scale=6.0,
                    cav_dist=0.03, cav_amt=0.5, floor_h=0.08, floor_amt=0.55, speckle=0.4, dust_amt=0.55,
                    extra=[(limescale, '#b8b6ab'),
                           (lambda nb, p: nb.mul(nb.remap(nb.noise(nb.vscale(p, (6.0, 6.0, 60.0)), scale=2.0,
                                                                   detail=3.0), 0.64, 0.74),
                                                 nb.remap(nb.xyz(p)[2], 0.2, 0.03)), '#3b3b3a')])

    parts = []
    # ------------------------------------------------------------------ planter (closed section)
    prof = [(0.0, 0.0), (POT_R_BOT - 0.005, 0.0), (POT_R_BOT, 0.006), (POT_R_TOP, POT_H), (POT_R_TOP + 0.008, POT_H + 0.006),
            (POT_R_TOP + 0.010, POT_H + 0.020), (POT_R_TOP + 0.006, POT_H + 0.028), (POT_R_TOP - 0.004, POT_H + 0.028),
            (POT_R_TOP - 0.008, POT_H + 0.018), (POT_R_TOP - 0.012, SOIL_Z - 0.04), (0.0, SOIL_Z - 0.04)]
    parts.append(L.lathe(prof, segs=32, mat=pot, sharp=50.0, name='pot'))
    # ------------------------------------------------------------------ soil (a lumpy disc)
    bm = bmesh.new()
    rr = [0.0, 0.06, 0.12, POT_R_TOP - 0.006]
    nseg = 20
    rings_v = []
    for j, r in enumerate(rr):
        ring = []
        n = 1 if r == 0 else nseg
        for k in range(n):
            a = 2 * math.pi * k / nseg
            x, y = r * math.cos(a), r * math.sin(a)
            z = SOIL_Z + 0.006 * LC.vnoise((x, y, 0.0), 14.0, 3.0) + (0.004 if r < 0.1 else 0.0)
            if j == len(rr) - 1:
                z = SOIL_Z - 0.002
            ring.append(bm.verts.new((x, y, z)))
        rings_v.append(ring)
    for k in range(nseg):
        bm.faces.new((rings_v[0][0], rings_v[1][k], rings_v[1][(k + 1) % nseg]))
    for j in range(1, len(rr) - 1):
        for k in range(nseg):
            bm.faces.new((rings_v[j][k], rings_v[j + 1][k], rings_v[j + 1][(k + 1) % nseg], rings_v[j][(k + 1) % nseg]))
    sob = L.obj_from_bm('soil', bm, soil)
    sob.data.shade_smooth()
    parts.append(sob)
    # ------------------------------------------------------------------ canes and shoots
    tops = []
    for (bxy, top, r0, r1) in CANES:
        b = Vector((bxy[0], bxy[1], SOIL_Z - 0.03))
        tp = Vector(top)
        mid = b.lerp(tp, 0.5) + Vector((0.004, -0.003, 0.0))
        pts = [b.lerp(mid, t / 3) for t in range(3)] + [mid.lerp(tp, t / 4) for t in range(5)]
        c = L.sweep(pts, r0, sides=10, mat=cane, caps=True, radius_fn=lambda t, i, r0=r0, r1=r1: r0 + (r1 - r0) * t,
                    name='cane', sharp=60.0)
        parts.append(c)
        tops.append((tp, r1))
    # the leaves: one bmesh for all of them
    lbm = bmesh.new()
    lay = lbm.loops.layers.float_vector.new('leaf')
    lay2 = lbm.loops.layers.float_vector.new('leaf2')
    for si, (ci, dz, head, ln, nleaf, seed) in enumerate(SHOOTS):
        r = np.random.default_rng(100 + seed)
        tp, rc = tops[ci]
        h = math.radians(head)
        hd = Vector((math.cos(h), math.sin(h), 0.0))
        s0 = Vector((tp.x, tp.y, tp.z - dz)) + hd * (rc * 0.7)
        s1 = s0 + hd * (ln * 0.40) + Vector((0, 0, ln * 0.60))
        s2 = s1 + hd * (ln * 0.12) + Vector((0, 0, ln * 0.85))
        spts = [s0 - hd * 0.012, s0, s0.lerp(s1, 0.5), s1, s1.lerp(s2, 0.5), s2]
        parts.append(L.sweep(spts, 0.0125, sides=7, mat=stem, caps=True, name='shoot', sharp=60.0,
                             radius_fn=lambda t, i: 0.0125 - 0.003 * t))
        up = (s2 - s1).normalized()
        az0 = r.uniform(0, 2 * math.pi)
        attach = 0.085
        for k in range(nleaf):
            hh = k / (nleaf - 1)
            base = s2 - up * (1.0 - hh) * attach + Vector((0, 0, 0.004))
            az = az0 + k * math.radians(137.5) + r.uniform(-0.15, 0.15)
            if hh > 0.84:                               # young: upright, narrow, short (still unfurling)
                age = r.uniform(0.0, 0.25)
                pitch0, droop = math.radians(r.uniform(68, 84)), r.uniform(0.15, 0.4)
                length, width = r.uniform(0.11, 0.18) * (1.25 - hh * 0.4), r.uniform(0.020, 0.030)
            elif hh > 0.17:                             # mature: arching
                age = r.uniform(0.75, 1.0)
                pitch0 = math.radians(14 + 58 * (hh - 0.17) / 0.67 + r.uniform(-6, 6))
                droop = r.uniform(0.7, 1.15) * (1.25 - hh * 0.5)
                length, width = r.uniform(0.21, 0.28), r.uniform(0.044, 0.056)
            else:                                       # old: low, drooping, yellowing / dry
                age = 1.6 + (0.17 - hh) / 0.17 * 1.3 + r.uniform(-0.2, 0.2)
                pitch0, droop = math.radians(r.uniform(4, 18)), r.uniform(1.1, 1.6)
                length, width = r.uniform(0.20, 0.26), r.uniform(0.042, 0.052)
            tip = r.uniform(0.02, 0.09) if r.random() < 0.55 else 0.0
            if age > 2.0:
                tip = max(tip, r.uniform(0.15, 0.4))
            add_leaf(lbm, lay, lay2, base, az, pitch0, droop, length, width, min(age, 3.0), tip, r.random(),
                     fold=0.25 if age < 2.0 else 0.4, twist=r.uniform(-0.6, 0.6) + (0.8 if age > 2.4 else 0.0),
                     curl=r.uniform(-0.25, 0.25), rmax=R_MAX)
        # dead leaves hanging down the cane under the rosette
        for k in range(2 if si < 3 else 1):
            az = az0 + r.uniform(0, 2 * math.pi)
            base = s0 + Vector((0, 0, r.uniform(-0.02, 0.01)))
            add_leaf(lbm, lay, lay2, base, az, math.radians(r.uniform(-75, -60)), r.uniform(-0.25, 0.1),
                     r.uniform(0.18, 0.26), r.uniform(0.024, 0.034), 3.0, 0.6, r.random(), fold=0.6,
                     twist=r.uniform(1.0, 2.0), curl=r.uniform(-0.4, 0.4), rmax=R_MAX)
    # fallen leaves curled on the soil
    # (from, to) inside the soil disc, clear of the canes
    for (a, b, age) in (((0.03, 0.125), (-0.13, 0.085), 2.9), ((0.13, -0.02), (0.08, -0.12), 2.6),
                        ((-0.14, -0.03), (-0.065, -0.135), 3.0), ((0.125, 0.075), (0.06, 0.145), 2.3)):
        a, b = Vector((a[0], a[1], SOIL_Z + 0.006)), Vector((b[0], b[1], SOIL_Z + 0.006))
        d = b - a
        add_leaf(lbm, lay, lay2, a, math.atan2(d.y, d.x), math.radians(6), 0.35, d.length * 1.02, 0.036, age, 0.3,
                 rng.random(), fold=0.5, twist=rng.uniform(-1.0, 1.0), curl=rng.uniform(-0.2, 0.2),
                 floor_z=SOIL_Z + 0.003)
    lob = L.obj_from_bm('leaves', lbm, leafm)
    lob.data.shade_smooth()
    parts.append(lob)
    ob = L.join(parts, 'office_plant')
    # hidden: the pot's underside and the soil's buried floor
    B.lowres_where(ob, lambda poly: poly.normal.z < -0.9 and poly.center.z < 0.01, 0.1)
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 12}, {'az': 150, 'el': 22},
                              {'az': 60, 'el': 62, 'zoom': 2.2, 'target': (0.0, 0.0, 0.36)}]},
    }

