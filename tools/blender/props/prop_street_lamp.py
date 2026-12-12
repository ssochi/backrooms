"""
street_lamp - a cobra-head street light: a 7.5 m tapered galvanised steel pole (170 mm at
the foot, 110 mm at the top, domed cap) on a square base plate held by four anchor bolts on
a concrete pier, a hand-hole cover low on the back; a clamp sleeve near the top carries the
upswept tubular arm that reaches out over the street and ends level in the slip fitter of a
grey cobra-head luminaire (teardrop housing, twist-lock photocell on top, a shallow drop
refractor bowl in its door frame underneath). Zinc spangle, dark weathering streaks, white
rust, a rusty foot; the housing chalky and grimy.

Origin: ground at the pole centre; the arm reaches toward -Y (glTF +Z, over the street).
The pier stands 0.06 m proud of the ground (nothing below it).
Nodes:
  street_lamp   all of it
Materials of note:
  lens          the refractor bowl, UV 0..1, no AO (the game lights it)
Lens centre (bbox centre of the bowl): glTF (0, 7.232, 1.750); the bowl is 0.47 x 0.25 x
0.075, its lowest point 7.195 m above the ground.
"""
import math

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

POLE_H = 7.5
R0, R1 = 0.085, 0.055           # pole radius at the foot / top
PIER_H, PLATE_T = 0.06, 0.025
Z_FOOT = PIER_H + PLATE_T       # the pole stands on the plate
LENS_Y, LENS_ZR = -1.75, 7.27   # lens centre (y) and its rim (housing bottom)
LENS_A, LENS_B, LENS_D = 0.235, 0.125, 0.075
HEAD_Y0, HEAD_L = -1.36, 0.76   # housing rear end and length (toward -Y)
TENON = (-1.40, 7.36)           # end of the arm (y, z), level


def pole_r(z):
    return R0 + (R1 - R0) * (z - Z_FOOT) / (POLE_H - Z_FOOT)


def bezier2(a, c, b, n):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple((1 - t) ** 2 * a[k] + 2 * (1 - t) * t * c[k] + t * t * b[k] for k in range(3)))
    return out


def housing(mat):
    """cobra head: D-shaped sections lofted from the slip fitter (rear) to the nose"""
    st = [  # t, half width, top height above the bottom, bottom lift
        (0.00, 0.045, 0.100, 0.035), (0.06, 0.068, 0.125, 0.022), (0.15, 0.112, 0.150, 0.006),
        (0.26, 0.148, 0.168, 0.0), (0.40, 0.160, 0.170, 0.0), (0.55, 0.158, 0.155, 0.0),
        (0.70, 0.145, 0.125, 0.0), (0.82, 0.122, 0.095, 0.0), (0.92, 0.088, 0.066, 0.004),
        (0.98, 0.050, 0.044, 0.010), (1.00, 0.022, 0.030, 0.014)]
    n = 14
    loops = []
    for (t, w, h, lift) in st:
        y = HEAD_Y0 - HEAD_L * t
        zb = LENS_ZR + lift
        loop = []
        for i in range(n + 1):
            th = math.pi * i / n
            c, s = math.cos(th), math.sin(th)
            loop.append((w * math.copysign(abs(c) ** 0.75, c), y, zb + h * abs(s) ** 0.85))
        loops.append(loop)
    return L.loft(loops, mat, name='housing', sharp=55.0)


def lens(mat):
    """shallow drop refractor: a half ellipsoid hanging under the housing"""
    import bmesh
    bm = bmesh.new()
    seg = 20
    rings = [0.0, 0.45, 0.72, 0.9, 1.0]
    vs = []
    for r in rings:
        if r == 0.0:
            vs.append([bm.verts.new((0.0, LENS_Y, LENS_ZR - LENS_D))])
            continue
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(bm.verts.new((LENS_B * r * math.cos(a), LENS_Y + LENS_A * r * math.sin(a),
                                      LENS_ZR - LENS_D * math.sqrt(max(0.0, 1 - r * r)))))
        vs.append(ring)
    for k in range(seg):
        bm.faces.new((vs[0][0], vs[1][(k + 1) % seg], vs[1][k]))
    for i in range(1, len(vs) - 1):
        for k in range(seg):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % seg], vs[i + 1][(k + 1) % seg], vs[i + 1][k]))
    # open at the top (the housing's flat bottom closes it): one bowl facing down, so the
    # pipeline's per-group UV panel projects it straight from below
    bm.normal_update()
    if sum((f.normal.z * f.calc_area() for f in bm.faces), 0.0) > 0:
        for f in bm.faces:
            f.normal_flip()
    ob = L.obj_from_bm('lens', bm, mat)
    L.smooth(ob, 60.0)
    return ob


def ellipse(a, b, n, cy=0.0):
    return [(b * math.cos(2 * math.pi * k / n), cy + a * math.sin(2 * math.pi * k / n)) for k in range(n)]


def build():
    galv = A.galvanised('lamp_pole', rough=0.5, rust_h=0.45, streak=0.45, white_rust=0.5, seed=3.0)
    paint = A.painted_metal('lamp_housing', '#8b8f8b', rough=0.55, chip='#b9bbb4', rust=False, streak=0.4,
                            dust_amt=0.5, extra=[(LC.rust_spots_mask(scale=9.0, thresh=0.72, amount=0.5), '#6b5a46')])
    cell = A.plastic('lamp_photocell', '#3d3732', rough=0.6, grime='#1e1b18', mottle=0.2, dust_amt=0.6)
    pier = L.material('lamp_pier', '#9a968c', rough=0.9)
    L.wear(pier, mottle=0.3, mottle_scale=6.0, grime='#4c473c', cav_dist=0.03, cav_amt=0.5, floor_h=0.04,
           floor_amt=0.7, chip='#b7b3a8', chip_edge=0.006, chip_amt=0.8, chip_thresh=0.55, speckle=0.6,
           extra=[(LC.floor_rust_mask(h=0.08, amount=0.6, scale=12.0, thresh=0.45), '#7a5536')])
    glass = L.material('lens', '#d6d0bc', rough=0.25)
    p = []
    # ------------------------------------------------------------------ pier, base plate, anchor bolts
    p.append(L.cylinder(0.30, PIER_H, (0, 0, PIER_H / 2), mat=pier, segs=24, bev=0.012, bseg=1))
    p.append(L.box_mm(-0.17, 0.17, -0.17, 0.17, PIER_H, Z_FOOT, galv, bev=0.006, seg=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.125, sy * 0.125
            p.append(L.cylinder(0.025, 0.004, (x, y, Z_FOOT + 0.002), mat=galv, segs=10))
            p.append(L.cylinder(0.020, 0.018, (x, y, Z_FOOT + 0.013), mat=galv, segs=6, bev=0.0015, bseg=1))
            p.append(L.cylinder(0.011, 0.034, (x, y, Z_FOOT + 0.035), mat=galv, segs=8))
    # ------------------------------------------------------------------ pole: lower part, upper part (less texel), cap
    zs = 2.4
    p.append(L.lathe([(0.0, Z_FOOT), (pole_r(Z_FOOT), Z_FOOT), (pole_r(zs), zs), (0.0, zs)], segs=20, mat=galv,
                     sharp=60))
    p.append(L.lowres(L.lathe([(0.0, zs), (pole_r(zs), zs), (pole_r(POLE_H - 0.03), POLE_H - 0.03),
                               (0.0, POLE_H - 0.03)], segs=20, mat=galv, sharp=60), 0.4))
    cap = [(0.0, POLE_H - 0.045), (R1 + 0.004, POLE_H - 0.045), (R1 + 0.005, POLE_H - 0.01), (R1 - 0.004, POLE_H + 0.022),
           (0.03, POLE_H + 0.04), (0.0, POLE_H + 0.045)]
    p.append(L.lathe(cap, segs=20, mat=galv, sharp=50))
    # a weld bead / collar at the foot
    p.append(L.torus(pole_r(Z_FOOT) + 0.002, 0.006, segs=20, sides=6, mat=galv, loc=(0, 0, Z_FOOT + 0.004)))
    # hand-hole cover on the back (away from the street), two screws
    zh = 0.58
    rh = pole_r(zh)
    p.append(L.box_mm(-0.046, 0.046, rh - 0.03, rh + 0.004, zh - 0.12, zh + 0.12, galv, bev=0.005, seg=1))
    p.append(L.box_mm(-0.038, 0.038, rh, rh + 0.010, zh - 0.11, zh + 0.11, galv, bev=0.004, seg=1))
    for dz in (-0.09, 0.09):
        p.append(L.cylinder(0.007, 0.006, (0, rh + 0.012, zh + dz), rot=(90, 0, 0), mat=galv, segs=8))
    # ------------------------------------------------------------------ clamp sleeve and the upswept arm
    za = 6.88
    p.append(L.cylinder(pole_r(za) + 0.010, 0.34, (0, 0, za + 0.02), mat=galv, segs=20, bev=0.004, bseg=1))
    for dz in (-0.12, 0.16):
        p.append(L.cylinder(pole_r(za) + 0.016, 0.03, (0, 0, za + dz), mat=galv, segs=20, bev=0.003, bseg=1))
    ang = math.radians(36)
    dy = (TENON[1] - za) / math.tan(ang)
    path = [(0.0, 0.03, za - 0.02)] + bezier2((0.0, 0.0, za), (0.0, -dy, TENON[1]), (0.0, TENON[0] + 0.25, TENON[1]), 14)
    path.append((0.0, TENON[0] - 0.06, TENON[1]))
    p.append(L.sweep(path, 0.036, sides=12, mat=galv, radius_fn=lambda t, i: 0.037 - 0.007 * t,
                     scale_xy=(0.85, 1.1), sharp=60))
    # ------------------------------------------------------------------ cobra head
    p.append(housing(paint))
    # door frame round the refractor (a little lip below the housing)
    n = 24
    p.append(L.ring_prism(ellipse(LENS_A + 0.018, LENS_B + 0.018, n, LENS_Y), ellipse(LENS_A, LENS_B, n, LENS_Y),
                          LENS_ZR - 0.014, LENS_ZR + 0.004, paint, bev=0.0))
    p.append(lens(glass))
    # latch at the nose, hinge lugs at the rear of the door
    p.append(L.box_mm(-0.022, 0.022, LENS_Y - LENS_A - 0.045, LENS_Y - LENS_A - 0.012, LENS_ZR - 0.016,
                      LENS_ZR + 0.004, paint, bev=0.003, seg=1))
    for sx in (-1, 1):
        p.append(L.cylinder(0.008, 0.03, (sx * 0.05, LENS_Y + LENS_A + 0.022, LENS_ZR - 0.004), rot=(0, 90, 0),
                            mat=paint, segs=8))
    # slip fitter clamp bolts on the rear top, photocell (twist-lock) on the crown
    for sx in (-1, 1):
        p.append(L.cylinder(0.009, 0.014, (sx * 0.028, HEAD_Y0 - 0.06, LENS_ZR + 0.152), mat=galv, segs=6))
    yc = HEAD_Y0 - HEAD_L * 0.33
    p.append(L.cylinder(0.030, 0.012, (0, yc, LENS_ZR + 0.170), mat=paint, segs=14))
    p.append(L.lathe([(0.0, 0.0), (0.040, 0.0), (0.041, 0.040), (0.036, 0.052), (0.022, 0.060), (0.0, 0.062)],
                     segs=14, mat=cell, loc=(0, yc, LENS_ZR + 0.175), sharp=50))
    ob = L.join(p, 'street_lamp')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -40, 'el': 8},
                              {'az': -55, 'el': 18, 'zoom': 5.0, 'target': (0.0, -1.2, 7.25)},
                              {'az': -30, 'el': -25, 'zoom': 5.0, 'target': (0.0, -1.3, 7.2),
                               'emit': {'lens': ('#ff9a40', 8.0)}},
                              {'az': 150, 'el': 22, 'zoom': 9.0, 'target': (0.0, 0.0, 0.25)}]},
    }
