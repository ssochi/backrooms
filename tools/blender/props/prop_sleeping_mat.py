"""
sleeping_mat - somebody's bed on the gallery floor: a blue closed-cell foam pad
(0.55 x 1.80 x 0.015 m, ribbed, both ends still curling up from being rolled) with a
rumpled red synthetic rectangular sleeping bag (0.80 x 1.92 m) on it, partly unzipped:
the top layer's head-right corner is thrown back diagonally over the bag, showing the
grey lining of both layers; quilting channels every 0.2 m, a dark binding along the
edges and the zip slider where the opening ends. The bag is wider and longer than the pad:
it lies a little toward the foot (the pad's curled head end and the head of its left edge
show) and slumps onto the floor along its right side and past the pad's foot. Dusty,
grimy at the head end, a couple of stains.

Built procedurally (no cloth sim): each bag layer is a height field over the flat bag
(support = pad / floor, loft, quilting, broad rumples), the top layer's corner is rolled
over its fold line and laid on that same field, then both get thickness (solidify: red
shell outside, grey lining inside, dark binding on the rim).

Origin: floor, centre of the pad. Long axis along Y (glTF Z), the head end at -Y (glTF
+Z, "front").
"""
import math

import bmesh
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC

PW, PL, PT = 0.55, 1.80, 0.015       # pad
BW, BL = 0.80, 1.92                  # bag (flat)
BC = (0.115, 0.150)                  # bag centre offset on the pad (head of the pad and its left edge show)
BROT = 3.0                           # bag rotation (deg)
T_BOT, T_TOP = 0.020, 0.024          # layer thickness
NU, NV = 22, 52                      # grid
FOLD = ((0.10, 0.0), (1.0, 0.56))    # fold line (bag uv): head edge -> right edge
R_ROLL = 0.026                       # loose roll at the fold line ...
R_FLAT = (T_TOP + 0.006) / 2         # ... settling to the flap lying on the bag
N_CUT = 7                            # extra grid lines along / beside the fold (no staircase)


def bag_xy(u, v):
    """flat bag (u across from the left, v along from the head end, 0..1) -> world XY"""
    x = (u - 0.5) * BW
    y = (v - 0.5) * BL
    a = math.radians(BROT)
    return Vector((BC[0] + x * math.cos(a) - y * math.sin(a), BC[1] + x * math.sin(a) + y * math.cos(a)))


def bag_uv(xy):
    a = -math.radians(BROT)
    x, y = xy.x - BC[0], xy.y - BC[1]
    return (x * math.cos(a) - y * math.sin(a)) / BW + 0.5, (x * math.sin(a) + y * math.cos(a)) / BL + 0.5


def pad_curl(y):
    t = abs(y) / (PL / 2)
    return 0.028 * LC.smoothstep(0.80, 1.0, t) ** 1.6


def support(x, y):
    """height of what the bag lies on: the pad (with its curled ends) or the floor"""
    # full pad height (+ a few mm for its bevel / noise) out to 8 mm past its edges, so the
    # pad's curled corners never poke through the bag; then down to the floor
    k = LC.smoothstep(PW / 2 + 0.06, PW / 2 + 0.008, abs(x)) * LC.smoothstep(PL / 2 + 0.06, PL / 2 + 0.008, abs(y))
    return k * (PT + pad_curl(min(abs(y), PL / 2)) + 0.003)


def edge_dist(u, v):
    return min(u * BW, (1 - u) * BW, v * BL, (1 - v) * BL)


def loft(u, v, top=True):
    """puffy fill: thick in the middle, pinched at the zipped edges and along the quilting
    seams, broad rumples"""
    e = edge_dist(u, v)
    f = 1 - (1 - min(1.0, e / 0.13)) ** 2
    s = (v * BL) % 0.20
    seam = 1 - 0.55 * math.exp(-((min(s, 0.20 - s)) / 0.022) ** 2)
    h = (0.016 if top else 0.004) * f * seam
    if top:
        h += f * (0.020 * LC.vnoise((u * 1.6, v * 3.2, 1.0), 1.0) + 0.010 * LC.vnoise((u * 4.0, v * 9.0, 2.0), 1.0)
                  + 0.014 * math.sin(6.0 * u + 9.0 * v + 1.3) * LC.smoothstep(0.35, 0.9, v))
    return h


def top_z(u, v):
    """height of the top layer's mid surface (zipped part) at bag uv"""
    p = bag_xy(u, v)
    # gap 8 mm: clears the bottom layer's own loft (<= 4 mm) after decimation
    return support(p.x, p.y) + T_BOT + 0.008 + T_TOP / 2 + max(0.0, loft(u, v))


def grid(fn, mat_index, name, cuts=()):
    """sheet over the bag grid; fn(u, v) -> Vector. The flat grid is first cut along the
    lines `cuts` = [(point, normal), ...] (world XY of the flat bag), so a fold along them
    is sampled by straight edges instead of the grid's staircase."""
    bm = bmesh.new()
    vs = [[bm.verts.new((*bag_xy(i / NU, j / NV), 0.0)) for i in range(NU + 1)] for j in range(NV + 1)]
    for j in range(NV):
        for i in range(NU):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index = mat_index
    for (co, no) in cuts:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(co.x, co.y, 0.0), plane_no=(no.x, no.y, 0.0))
    for v in bm.verts:
        u, w = bag_uv(v.co)
        v.co = fn(min(1.0, max(0.0, u)), min(1.0, max(0.0, w)))
    return L.obj_from_bm(name, bm)


def outline(u, v, p):
    """soften the rectangle: wavy edges, slightly pulled-in corners"""
    e = edge_dist(u, v)
    w = math.exp(-(e / 0.05) ** 2)
    q = Vector((p.x, p.y))
    q += Vector((0.012 * LC.vnoise((u * 3.0, v * 7.0, 5.0), 1.0), 0.012 * LC.vnoise((u * 3.0, v * 7.0, 6.0), 1.0))) * w
    cu, cv = min(u, 1 - u) * BW, min(v, 1 - v) * BL
    corner = math.exp(-((cu ** 2 + cv ** 2) / 0.06 ** 2))
    c = bag_xy(0.5, 0.5)
    q += (Vector((c.x, c.y)) - q).normalized() * 0.02 * corner
    return q


def unflip(ob, passes=4):
    """collapse decimation can leave a small triangle folded over (normal opposite to its
    neighbours): it shows as a dark pit after solidify / AO. Collapse such faces to a point."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    fixed = 0
    for _ in range(passes):
        bm.normal_update()
        bad = []
        for f in bm.faces:
            acc = Vector()
            for e in f.edges:
                for g in e.link_faces:
                    if g is not f:
                        acc += g.normal * g.calc_area()
            if acc.length > 1e-12 and f.normal.dot(acc.normalized()) < -0.2:
                bad.append(f)
        if not bad:
            break
        for f in bad:
            if f.is_valid:
                bmesh.ops.collapse(bm, edges=list(f.edges), uvs=False)
                fixed += 1
    bm.to_mesh(ob.data)
    bm.free()
    print(f'[sleeping_mat] {ob.name}: collapsed {fixed} folded-over faces')


def thicken(ob, mats, thick, offset, mat_off, rim_off, tris):
    """collapse-decimate the sheet to `tris`, then solidify: the original faces stay on the
    normal side (up), the new ones below them"""
    me = ob.data
    for mt in mats:
        me.materials.append(mt)
    n = L.tri_count(ob)
    if n > tris:
        dm = ob.modifiers.new('decimate', 'DECIMATE')
        dm.decimate_type = 'COLLAPSE'
        dm.ratio = tris / n
        dm.use_collapse_triangulate = True
        L.apply_mods(ob)
        unflip(ob)
    so = ob.modifiers.new('solidify', 'SOLIDIFY')
    so.thickness = thick
    so.offset = offset
    so.use_rim = True
    so.material_offset = mat_off
    so.material_offset_rim = rim_off
    L.apply_mods(ob)
    unflip(ob)          # solidify can fold a few faces in tight creases too
    me.shade_smooth()
    return ob


def build():
    foam = L.material('mat_foam', '#2c5470', rough=0.85)
    shell = L.material('bag_shell', '#6e1510', rough=0.8)
    L.bsdf(shell).inputs['Specular IOR Level'].default_value = 0.3
    lining = L.material('bag_lining', '#6a6862', rough=0.95)
    binding = L.material('bag_binding', '#252222', rough=0.6)
    metal = L.material('bag_zip', '#9b9b95', rough=0.35, metal=0.9)

    def ribs(nb, pos):
        x, y, z = nb.xyz(pos)
        top = nb.math('GREATER_THAN', nb.xyz(nb.geom('Normal'))[2], 0.5)
        r = nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(y, 1.0 / 0.018)), 0.5))
        return nb.mul(nb.mul(nb.remap(r, 0.18, 0.08), top), 0.55)

    L.wear(foam, mottle=0.15, mottle_scale=6.0, grime='#22323e', cav_dist=0.03, cav_amt=0.6, floor_h=0.02,
           floor_amt=0.4, speckle=0.35, extra=[(ribs, '#2b4e66'), (LC.dust_mask(0.3, scale=8.0), '#7d8a90')])

    def seams(nb, pos):
        x, y, z = nb.xyz(pos)
        yy = nb.sub(y, BC[1] - BL / 2)
        r = nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(yy, 1.0 / 0.20)), 0.5))
        return nb.mul(nb.remap(r, 0.46, 0.495), 0.6)

    L.wear(shell, mottle=0.2, mottle_scale=4.0, grime='#33110e', cav_dist=0.06, cav_amt=0.7, floor_h=0.04,
           floor_amt=0.5, speckle=0.3, seed=1.0,
           extra=[(seams, '#4e1410'),
                  (LC.spot_mask((BC[0] - 0.12, -0.80, 0.06), 0.25, amount=0.5, scale=8.0), '#46201a'),
                  (LC.spot_mask((0.10, 0.35, 0.06), 0.15, amount=0.55, scale=10.0), '#4a1a14'),
                  (LC.dust_mask(0.15, scale=6.0), '#857873')])
    L.wear(lining, mottle=0.22, mottle_scale=5.0, grime='#3e3c38', cav_dist=0.05, cav_amt=0.65, speckle=0.3,
           extra=[(seams, '#5d5c57'), (LC.spot_mask((BC[0] + 0.22, -0.62, 0.06), 0.13, amount=0.5, scale=10.0), '#5a5246'),
                  (LC.spot_mask((BC[0] + 0.1, -0.88, 0.05), 0.22, amount=0.45, scale=8.0), '#55524a')])
    L.wear(binding, mottle=0.2, mottle_scale=20.0, grime='#141212', cav_amt=0.3)

    # ------------------------------------------------------------- pad: ends curling up
    pad = L.box_sub((PW, PL, PT), (1, 24, 1), foam)

    def curl(v):
        lift = pad_curl(v.y)
        v.z += PT / 2 + lift + 0.0015 * LC.vnoise((v.x, v.y, 0), 4.0)
        if lift > 0:
            v.y -= math.copysign(lift * 0.35, v.y)
        return v
    L.deform(pad, curl)
    L.bevel(pad, 0.004, 1, angle=40, harden=False)
    p = [pad]

    # ------------------------------------------------------------- bottom layer (lying on the pad / floor)
    def bottom_pt(u, v):
        xy = outline(u, v, bag_xy(u, v))
        return Vector((xy.x, xy.y, support(xy.x, xy.y) + 0.002 + max(0.0, loft(u, v, top=False))))
    bot = grid(bottom_pt, 1, 'bag_bottom')
    # lining on top (original faces), red shell underneath, binding on the rim
    thicken(bot, [shell, lining, binding], T_BOT, 1.0, -1, 1, 450)
    p.append(bot)

    # ------------------------------------------------------------- top layer, head-right corner thrown back
    A, B = bag_xy(*FOLD[0]), bag_xy(*FOLD[1])
    t = (B - A).normalized()
    n = Vector((t.y, -t.x))
    if (bag_xy(1.0, 0.0) - A).dot(n) < 0:
        n = -n

    def top_pt(u, v):
        flat = bag_xy(u, v)
        d = (flat - A).dot(n)
        if d <= 0:
            xy = outline(u, v, flat)
            return Vector((xy.x, xy.y, top_z(u, v)))
        foot = flat - n * d
        fu, fv = bag_uv(foot)
        z0 = top_z(min(1.0, max(0.0, fu)), min(1.0, max(0.0, fv)))
        if d < math.pi * R_ROLL:
            ph = d / R_ROLL
            xy = foot + n * (R_ROLL * math.sin(ph))
            return Vector((xy.x, xy.y, z0 + R_ROLL * (1 - math.cos(ph))))
        dd = d - math.pi * R_ROLL
        xy = foot - n * dd
        du, dv = bag_uv(xy)
        zz = top_z(min(1.0, max(0.0, du)), min(1.0, max(0.0, dv)))
        # beyond the roll the flap settles from the roll's height down onto the bag, keeps a
        # little of its own loft and lies a hair above what is under it
        hgt = 2 * R_FLAT + (2 * R_ROLL - 2 * R_FLAT) * math.exp(-dd / 0.07)
        own = 0.7 * max(0.0, loft(u, v)) + 0.008 * max(0.0, LC.vnoise((u * 5.0, v * 5.0, 9.0), 1.0))
        z_on = max(zz, z0) + hgt + own * LC.smoothstep(0.0, 0.08, dd)
        # where the thrown-back corner reaches past the bag's edge it drapes down to the
        # floor / pad over a few cm instead of hovering
        out = max(0.0, -du * BW, (du - 1.0) * BW, -dv * BL, (dv - 1.0) * BL)
        if out <= 0.0:
            return Vector((xy.x, xy.y, z_on))
        z_off = support(xy.x, xy.y) + 0.002 + T_TOP / 2
        w = LC.smoothstep(0.0, 0.07, out)
        return Vector((xy.x, xy.y, z_on + (z_off - z_on) * w))
    cuts = [(A + n * (math.pi * R_ROLL * k / (N_CUT - 1)), n) for k in range(N_CUT)]
    cuts += [(A + n * (math.pi * R_ROLL + dd), n) for dd in (0.035, 0.08)]
    top = grid(top_pt, 0, 'bag_top', cuts)
    # relax small kinks (where the flap's height field switches between what lies under
    # it, the fold roll and the drape): z-only smoothing of the inner vertices
    bm = bmesh.new()
    bm.from_mesh(top.data)
    inner = [v for v in bm.verts if not v.is_boundary]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=inner, factor=0.45, use_axis_x=False, use_axis_y=False, use_axis_z=True)
    bm.to_mesh(top.data)
    bm.free()
    # zip slider where the opening ends (fold line meets the right edge)
    zp = top_pt(1.0, FOLD[1][1])
    # red shell up (original faces), grey lining underneath (the thrown-back corner shows it)
    thicken(top, [shell, lining, binding], T_TOP, 0.0, 1, 2, 950)
    p.append(top)
    side = Vector((math.cos(math.radians(BROT)), math.sin(math.radians(BROT)), 0.0))
    slider = L.box((0.012, 0.030, 0.008), (0, 0, 0), metal, bev=0.002, seg=1)
    L.place(slider, tuple(zp + side * 0.006), (0, 0, BROT))
    p.append(slider)
    tab = L.box((0.011, 0.024, 0.0025), (0, 0, 0), metal, bev=0.0008, seg=1)
    L.place(tab, tuple(zp + side * 0.012 + Vector((0.0, 0.022, -0.006))), (0, 25, BROT + 15))
    p.append(tab)
    ob = L.join(p, 'sleeping_mat')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -35, 'el': 35}, {'az': -20, 'el': 50, 'zoom': 2.0, 'target': (0.15, -0.5, 0.05)},
                              {'az': 150, 'el': 30}]},
    }
