"""
plastic_chair - a white monobloc garden armchair (about 0.58 x 0.58 x 0.80 m), one piece of
moulded polypropylene 4 mm thick: a dished squircle seat with a rolled front edge and a skirt,
a reclined back curved in plan with seven vertical slots and a rolled rim, flat arms sweeping
forward from the back and down into the front legs, four splayed C-channel legs (open toward
the middle). Scuffed, chalky, grey with dirt in every crease, the feet black with it; the
front right leg is bent out a little further than the others.

Origin: floor, centre. Front (seat edge) faces -Y (glTF +Z).
"""
import math

import bmesh
from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

T = 0.0045                       # wall thickness
SEAT_HW, SEAT_HD, SEAT_YC = 0.232, 0.19, -0.018
FRONT_Z, BACK_Z = 0.425, 0.395   # seat height at the front / back edge
FEET = {(-1, -1): (-0.288, -0.272), (1, -1): (0.318, -0.282),      # front right leg splayed out
        (-1, 1): (-0.272, 0.285), (1, 1): (0.272, 0.285)}
BACK_B = (0.165, 0.405)          # backrest bottom (y, z)
BACK_T = (0.282, 0.800)          # backrest top (y, z)


def squircle(t, a, b, p=4.0):
    c, s = math.cos(t), math.sin(t)
    return (a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s))


def seat_z(x, y, k):
    f = (y - (SEAT_YC - SEAT_HD)) / (2 * SEAT_HD)            # 0 front .. 1 back
    return FRONT_Z + (BACK_Z - FRONT_Z) * f - 0.016 * (1 - k * k)


def seat(mat, n=28, rings=(0.0, 0.3, 0.6, 0.85, 1.0)):
    """dished squircle seat: concentric rings, then the rolled edge and the skirt"""
    bm = bmesh.new()
    loops = []
    for k in rings:
        if k == 0.0:
            loops.append([bm.verts.new((0.0, SEAT_YC, seat_z(0, SEAT_YC, 0.0)))])
            continue
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = squircle(t, SEAT_HW * k, SEAT_HD * k)
            y += SEAT_YC
            ring.append(bm.verts.new((x, y, seat_z(x, y, k))))
        loops.append(ring)
    # rolled edge: out and over, then the skirt straight down
    for (grow, drop) in ((0.006, 0.004), (0.010, 0.015), (0.012, 0.050)):
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = squircle(t, SEAT_HW + grow, SEAT_HD + grow)
            y += SEAT_YC
            ring.append(bm.verts.new((x, y, seat_z(x, y, 1.0) - drop)))
        loops.append(ring)
    for a, b in zip(loops[:-1], loops[1:]):
        if len(a) == 1:
            for i in range(n):
                bm.faces.new((a[0], b[i], b[(i + 1) % n]))
        else:
            for i in range(n):
                bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm('seat', bm, mat)
    # normals up (solidify then grows the shell downward)
    if sum(p.normal.z for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def back_point(u, w, roll=0.0):
    """backrest surface: u -1..1 across, w 0..1 bottom to top; curved in plan (the sides
    come forward), reclined"""
    yb, zb = BACK_B
    yt, zt = BACK_T
    hw = 0.212 + 0.026 * w
    y = yb + (yt - yb) * w - 0.040 * u * u + 0.012 * math.sin(math.pi * w)
    z = zb + (zt - zb) * w
    return Vector((hw * u, y + roll, z))


def backrest(mat, nu=22, nw=12):
    """the slotted back panel between the frame tubes (its sides and top run into them)"""
    bm = bmesh.new()
    us = [-0.97 + 1.94 * i / nu for i in range(nu + 1)]
    ws = [-0.06 + 1.04 * j / nw for j in range(nw + 1)]
    V = [[bm.verts.new(back_point(u, w)) for u in us] for w in ws]
    slots = {3, 6, 9, 12, 15, 18}
    for j in range(nw):
        for i in range(nu):
            if i in slots and 3 <= j < 10:
                continue
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm('back', bm, mat)
    if sum(p.normal.y for p in ob.data.polygons) > 0:          # face the sitter (-Y)
        ob.data.flip_normals()
    return ob


def taper(r0, r1, t1):
    """radius along a sweep: r0 at the start growing to r1 by t1, then constant"""
    return lambda t, i: r0 + (r1 - r0) * min(1.0, t / t1)


def build():
    pl = L.material('chair_plastic', '#dcdad2', rough=0.5)

    def creases(nb, pos):
        return nb.mul(nb.remap(nb.cavity(0.04, 8), 0.05, 0.35), 0.9)

    def dirt_film(nb, pos):
        up = nb.remap(nb.xyz(nb.geom('Normal'))[2], -0.2, 0.9, 0.35, 1.0)
        n = nb.remap(nb.noise(pos, scale=5.0, detail=5.0, rough=0.65), 0.3, 0.7, 0.3, 1.0)
        return nb.mul(nb.mul(up, n), 0.75)

    def scuffs(nb, pos):
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (4.0, 1.0, 1.0))
        return nb.mul(nb.remap(nb.noise(sv.outputs[0], scale=14.0, detail=4.0, rough=0.7), 0.64, 0.74), 0.8)
    L.wear(pl, mottle=0.22, mottle_scale=3.0, grime='#5d5a51', cav_dist=0.05, cav_amt=0.75, floor_h=0.22,
           floor_amt=0.75, speckle=0.45, streak=0.45, seed=2.0,
           extra=[(creases, '#4f4c44'), (dirt_film, '#9c988c'), (scuffs, '#7a776e'),
                  (LC.floor_rust_mask(h=0.05, amount=0.8, scale=30.0, thresh=0.42), '#2e2b26'),
                  (lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=7.0, detail=4.0), 0.6, 0.72), 0.35),
                   '#7f8673')])
    p = []
    s_ = seat(pl, n=28)
    A.solidify(s_, T, offset=-1.0)
    p.append(s_)
    b = backrest(pl)
    A.solidify(b, T, offset=1.0)
    p.append(b)
    for sx in (-1, 1):
        # front foot -> front leg -> over the arm's front corner -> armrest -> into the back frame
        fx, fy = FEET[(sx, -1)]
        ab = back_point(sx, 0.58) + Vector((sx * 0.012, 0.0, 0.0))
        path = [(fx, fy, 0.0), (sx * 0.262, -0.238, 0.22), (sx * 0.250, -0.216, 0.42), (sx * 0.250, -0.212, 0.575),
                (sx * 0.252, -0.165, 0.622), (sx * 0.254, -0.02, 0.628), (sx * 0.252, 0.12, 0.632), tuple(ab)]
        p.append(L.sweep(path, 0.03, sides=8, mat=pl, fillet=0.055, fillet_segs=4, scale_xy=(0.6, 1.0),
                         up=(1, 0, 0), radius_fn=taper(0.023, 0.033, 0.33), sharp=60))
        # back foot -> back leg -> up the side of the back to its top corner
        bx, by = FEET[(sx, 1)]
        side = [back_point(sx, w) + Vector((sx * 0.010, 0.004, 0.0)) for w in (0.0, 0.3, 0.6, 0.85, 1.0)]
        path = [(bx, by, 0.0), (sx * 0.248, 0.222, 0.22)] + [tuple(v) for v in side]
        p.append(L.sweep(path, 0.028, sides=8, mat=pl, fillet=0.06, fillet_segs=3, scale_xy=(0.68, 1.0),
                         up=(1, 0, 0), radius_fn=taper(0.022, 0.030, 0.35), sharp=60))
    # top rail: a thick rolled edge across the top of the back
    rail = [back_point(u, 1.0) + Vector((0, 0.004, 0.004)) for u in [-1.04 + 2.08 * k / 16 for k in range(17)]]
    p.append(L.sweep(rail, 0.016, sides=8, mat=pl, scale_xy=(1.0, 0.8), sharp=60))
    ob = L.join(p, 'plastic_chair')
    L.deform(ob, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))     # tube end caps flat on the floor
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -35, 'el': 18}, {'az': 145, 'el': 22}, {'az': -80, 'el': 8},
                              {'az': -20, 'el': -8, 'zoom': 1.6, 'target': (0.1, -0.1, 0.25)}]},
    }
