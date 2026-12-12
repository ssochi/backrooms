"""
suitcase - an old 1970s hard-shell suitcase (0.66 x 0.22 x 0.46 m case) standing upright on
its bottom edge: tan pebble-grain vinyl over a frame, a brown vinyl-covered valance strip
round the seam, brown moulded corner caps, a worn brown leather-ish handle on two brass
mounts, two brass latches and a small brass lock on the top edge, four studs underneath.
Scuffed and dirty, the vinyl rubbed pale on the edges, a peeling airline-style sticker
(stripes and a sun disc, no text) on the front. A red rope (8 mm, rope_spool's red) is tied
round it twice, under it and over the top, and knotted round the handle grip; its free end
rises straight up 0.6 m from the knot.

Origin: floor, centre. Front (sticker) faces -Y (glTF +Z); the handle is on top.
Nodes:
  suitcase   the case, the wraps and the knot
  rope_end   the free end of the rope (0.6 m, straight up); its origin is the TOP of the
             rope, where the game continues it: glTF translation (0.012, 1.1085, 0)
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

CW, CD, CH = 0.66, 0.22, 0.455
FEET = 0.010
ZB, ZT = FEET, FEET + CH                 # case bottom / top
ZC = (ZB + ZT) / 2
HALF = CD / 2
R = 0.045                                # corner radius of the big faces
RR = 0.004                               # rope radius
GRIP_Z = ZT + 0.033                      # handle grip centre height
KNOT = Vector((0.0, 0.0, GRIP_Z))
END_X = 0.012
END_Z0 = GRIP_Z + 0.0105                 # where the free end leaves the knot
END_LEN = 0.60


def corner_outline(sx, sz, inset=0.003, reach=0.068, n=3):
    """rounded-triangle corner cap outline (x, z), CCW, for the corner (sx, sz) = (+-1, +-1)"""
    cx, cz = sx * (CW / 2 - R), ZC + sz * (CH / 2 - R)
    ro = R + inset
    pts = [(CW / 2 + inset, CH / 2 - reach)]
    for k in range(n + 1):
        a = math.radians(90.0 * k / n)
        pts.append((CW / 2 - R + ro * math.cos(a), CH / 2 - R + ro * math.sin(a)))
    pts.append((CW / 2 - reach, CH / 2 + inset))
    out = [(sx * x, ZC + sz * z) for (x, z) in pts]
    if sx * sz < 0:
        out = list(reversed(out))
    return out


def build():
    vinyl = L.material('case_vinyl', '#b08a5b', rough=0.55)
    nb = L.NB(vinyl)
    pos = nb.geom('Position')
    grain = nb.remap(nb.voronoi(pos, scale=900.0, feature='F1'), 0.15, 0.5)
    c = nb.mix(nb.mul(grain, 0.18), '#b08a5b', '#8c6a42')

    def scuffs(nb_, p_):
        sv = nb_.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb_._in(sv.inputs[0], p_)
        nb_._in(sv.inputs[1], (1.0, 3.0, 4.0))
        n = nb_.remap(nb_.noise(sv.outputs[0], scale=9.0, detail=5.0, rough=0.7), 0.62, 0.72)
        low = nb_.remap(nb_.xyz(p_)[2], 0.35, 0.05, 0.4, 1.0)
        return nb_.mul(n, low)

    def rubbed(nb_, p_):
        return nb_.mul(nb_.remap(nb_.noise(p_, scale=40.0, detail=3.0), 0.62, 0.72), 0.3)
    L.wear(vinyl, base=c, mottle=0.16, mottle_scale=4.0, grime='#4a3824', cav_dist=0.02, cav_amt=0.6, floor_h=0.12,
           floor_amt=0.55, chip='#d6c29c', chip_edge=0.006, chip_amt=0.85, chip_scale=30.0, chip_thresh=0.52,
           speckle=0.35, streak=0.12,
           extra=[(scuffs, '#4d3b28'), (rubbed, '#c4a77c'),
                  (LC.stain_mask((0.18, -HALF, 0.12), 0.07, amount=0.5), '#6e5537'), A.dust(0.5, scale=8.0)])
    trim = L.material('case_trim', '#4c2f1d', rough=0.5)
    L.wear(trim, mottle=0.2, mottle_scale=10.0, grime='#22150c', cav_dist=0.01, cav_amt=0.6, floor_h=0.1,
           floor_amt=0.5, chip='#8a6646', chip_edge=0.004, chip_amt=1.0, chip_thresh=0.5, speckle=0.3,
           extra=[A.dust(0.45, scale=20.0)])
    brass = A.brass('case_brass', rough=0.38)
    leather = L.material('case_handle', '#47291a', rough=0.45)
    L.wear(leather, mottle=0.25, mottle_scale=30.0, grime='#1e120a', cav_dist=0.008, cav_amt=0.7, speckle=0.3,
           chip='#8b6243', chip_edge=0.004, chip_amt=1.0, chip_thresh=0.5,
           extra=[(LC.spot_mask((0.0, 0.0, GRIP_Z + 0.012), 0.05, amount=0.6), '#7c573a')])
    feet = A.rubber('case_feet', '#24180f', rough=0.6)
    sticker = L.material('case_sticker', '#e2d6b8', rough=0.45)

    def band(lo, hi):
        def fn(nb_, p_):
            x, y, z = nb_.xyz(p_)
            v = nb_.add(z, nb_.mul(x, 0.25))
            return nb_.mn(nb_.remap(v, lo - 0.001, lo), nb_.remap(v, hi + 0.001, hi))
        return fn

    def disc(nb_, p_):
        return nb_.remap(LC.dist3(nb_, p_, (-0.185, -HALF - 0.001, 0.345)), 0.0225, 0.0215)

    def wing(nb_, p_):
        d = LC.dist3(nb_, p_, (-0.205, -HALF - 0.001, 0.31))
        ring = nb_.remap(nb_.math('ABSOLUTE', nb_.sub(d, 0.048)), 0.0035, 0.0025)
        x, y, z = nb_.xyz(p_)
        return nb_.mul(ring, nb_.mul(nb_.math('GREATER_THAN', x, -0.20), nb_.math('GREATER_THAN', z, 0.325)))
    L.wear(sticker, mottle=0.25, mottle_scale=30.0, grime='#7a6a4c', cav_dist=0.004, cav_amt=0.4, speckle=0.4,
           extra=[(band(0.258, 0.282), '#9a2a1e'), (band(0.286, 0.296), '#22325e'), (disc, '#d69a2a'),
                  (wing, '#22325e'),
                  (lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=80.0, detail=3.0), 0.45, 0.7), 0.5),
                   '#c9b48e')])
    rope_m = A.rope_material('rope', lay=0.022, dust_amt=0.08, dirt=0.2)

    p = []
    # ------------------------------------------------------------- shell halves + valance
    out = L.rounded_rect(CW, CH, R, 4, cx=0.0, cy=ZC)
    for (y0, y1) in ((-HALF, -0.005), (0.005, HALF)):
        p.append(L.prism_y(out, y0, y1, vinyl, bev=0.014, seg=2))
    val_o = L.rounded_rect(CW + 0.007, CH + 0.007, R + 0.0035, 4, cx=0.0, cy=ZC)
    val_i = L.rounded_rect(CW - 0.012, CH - 0.012, R - 0.006, 4, cx=0.0, cy=ZC)
    p.append(L.ring_prism(val_o, val_i, -0.0115, 0.0115, trim, rot=(90, 0, 0), bev=0.002, seg=1))
    # corner caps
    for sx in (-1, 1):
        for sz in (-1, 1):
            ol = corner_outline(sx, sz)
            p.append(L.prism_y(ol, -HALF - 0.003, -HALF + 0.034, trim, bev=0.004, seg=1))
            p.append(L.prism_y(ol, HALF - 0.034, HALF + 0.003, trim, bev=0.0, seg=1))
    # feet (studs on the bottom edge)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(L.cylinder(0.012, FEET + 0.002, (sx * 0.24, sy * 0.06, (FEET + 0.002) / 2 - 0.001), mat=feet,
                                segs=6))
    # latches (base on the back half, hasp over the seam) and the lock
    for sx in (-1, 1):
        x = sx * 0.205
        p.append(L.box_mm(x - 0.024, x + 0.024, -0.004, 0.030, ZT - 0.003, ZT + 0.006, brass, bev=0.002, seg=1))
        p.append(L.box_mm(x - 0.018, x + 0.018, -0.028, 0.006, ZT, ZT + 0.0115, brass, bev=0.0025, seg=1))
        p.append(L.box_mm(x - 0.008, x + 0.008, -0.024, -0.010, ZT + 0.0105, ZT + 0.0135, brass, bev=0.0012, seg=1))
    p.append(L.box_mm(0.105, 0.135, -0.030, -0.006, ZT - 0.002, ZT + 0.004, brass, bev=0.0015, seg=1))
    p.append(L.cylinder(0.0075, 0.006, (0.12, -0.018, ZT + 0.006), mat=brass, segs=10))
    p.append(L.box_mm(0.1195, 0.1205, -0.0215, -0.0145, ZT + 0.0088, ZT + 0.0093, feet, bev=0.0))
    # handle: brass mounts on the top edge, a worn leather grip arching between them
    for sx in (-1, 1):
        p.append(L.box_mm(sx * 0.072 - 0.016, sx * 0.072 + 0.016, -0.014, 0.014, ZT - 0.002, ZT + 0.005, brass,
                          bev=0.0018, seg=1))
        p.append(L.torus(0.008, 0.0028, segs=8, sides=5, mat=brass, loc=(sx * 0.072, 0.0, ZT + 0.008),
                         rot=(90, 0, 0), arc=(0.0, math.pi)))
    grip = []
    for k in range(13):
        t = k / 12
        x = -0.072 + 0.144 * t
        z = ZT + 0.010 + 0.023 * math.sin(math.pi * t) ** 0.6
        grip.append((x, 0.0, z))
    p.append(L.sweep(grip, 0.0125, sides=8, mat=leather, scale_xy=(0.8, 1.0),
                     radius_fn=lambda t, i: 0.0125 * (0.75 + 0.25 * math.sin(math.pi * t) ** 0.5)))
    # sticker on the front, its top-right corner peeling up
    st = L.grid_plane(0.13, 0.09, 6, 4, mat=sticker)
    L.place(st, (-0.17, -HALF - 0.0012, 0.31), (90, 0, 0))
    L.bake_xform(st)

    def peel(v):
        u = (v.x - (-0.17 + 0.065 - 0.05)) / 0.05
        w = (v.z - (0.31 + 0.045 - 0.04)) / 0.04
        k = max(0.0, min(u, w))
        if k > 0:
            v.y -= 0.018 * k * k
            v.x -= 0.004 * k * k
        return v
    L.deform(st, peel)
    p.append(st)
    case_parts = list(p)

    # ------------------------------------------------------------- the rope: two wraps, knot, free end
    tree = A.bvh_of([o for o in case_parts if o is not st])
    wraps = []
    for sx in (-1, 1):
        x = sx * 0.115
        k0 = KNOT + Vector((sx * 0.020, -0.004, -0.004))
        k1 = KNOT + Vector((sx * 0.016, 0.006, 0.006))
        path = [k0, Vector((sx * 0.06, -0.03, ZT + 0.010)), Vector((x, -0.085, ZT)), Vector((x, -HALF, ZT - 0.05)),
                Vector((x, -HALF, ZB + 0.05)), Vector((x, -0.085, ZB)), Vector((x, 0.085, ZB)),
                Vector((x, HALF, ZB + 0.05)), Vector((x, HALF, ZT - 0.05)), Vector((x, 0.085, ZT)),
                Vector((sx * 0.06, 0.03, ZT + 0.010)), k1]
        pts = A.drape(tree, path, RR + 0.0006, step=0.04, relax=3, tol=0.0012)
        wraps.append(A.rope(pts, RR, rope_m, sides=5, name='wrap'))
    p += wraps
    # the knot: round turns about the grip, a half hitch over them
    gr = 0.0125 * 1.0 + RR
    for i, xo in enumerate((-0.013, 0.0, 0.013)):
        loop = []
        for k in range(10):
            a = 2 * math.pi * k / 10
            loop.append((xo + 0.0035 * math.sin(a + i), gr * 0.85 * math.cos(a), GRIP_Z + gr * math.sin(a)))
        lp = A.rope(loop + [loop[0]], RR, rope_m, sides=5, name='turn')
        p.append(lp)
    hitch = [(-0.02, -0.012, GRIP_Z + 0.004), (-0.008, -0.017, GRIP_Z + 0.015), (0.006, -0.010, GRIP_Z + 0.021),
             (0.016, 0.004, GRIP_Z + 0.019), (0.020, 0.013, GRIP_Z + 0.006), (0.012, 0.016, GRIP_Z - 0.006)]
    p.append(A.rope(hitch, RR * 1.05, rope_m, sides=6, name='hitch'))
    p.append(A.rope([(0.004, 0.006, GRIP_Z + 0.018), (END_X, 0.002, GRIP_Z + 0.019), (END_X, 0.0, END_Z0 + 0.02)],
                    RR, rope_m, sides=6, fillet=0.006, name='hitch_out'))
    case = L.join(p, 'suitcase')
    L.deform(case, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))   # the rope pressed flat under the case
    # free end, straight up from the knot: its own node, origin at the top
    end_pts = [(END_X, 0.0, END_Z0 + END_LEN * k / 8) for k in range(9)]
    fe = A.rope(end_pts, RR, rope_m, sides=6, name='rope_end')
    top = (END_X, 0.0, END_Z0 + END_LEN)
    rope_end = L.join([fe], 'rope_end', origin=top)
    return {
        'objects': [case, rope_end],
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -30, 'el': 15, 'target': (0.0, 0.0, 0.32), 'zoom': 1.6},
                              {'az': -20, 'el': 35, 'zoom': 4.5, 'target': (0.0, 0.0, ZT + 0.03)},
                              {'az': 140, 'el': 20},
                              {'az': -35, 'el': 10}]},
    }
