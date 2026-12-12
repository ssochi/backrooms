"""
portal_frame - heavy industrial doorway frame for the research portal.

A 1.20 x 2.40 m opening (left empty) in a massive safety-yellow steel frame
(0.28 m posts / header, 0.44 m deep) with dark gunmetal lips and rows of hex
bolts, copper solenoid coil packs on the sides and behind the header, black cable bundles
running down to the floor and out to junction boxes at both sides, hazard-striped
base plates and a lamp panel. Indicator lamp lenses use material "indicator"
(the game drives their emission).

Origin: floor, centre of the opening. Front faces -Y.
"""
import math

import props_lib as L

OW, OH = 0.60, 2.40        # opening half width / height
FW = 0.28                  # frame member width
FD = 0.22                  # frame half depth
XO, ZO = OW + FW, OH + FW  # outer half width 0.88 / outer top 2.68


def u_outline(xi, zi, xo, zo):
    return [(-xo, 0.0), (-xi, 0.0), (-xi, zi), (xi, zi), (xi, 0.0), (xo, 0.0), (xo, zo), (-xo, zo)]


def build():
    yellow = L.material('portal_yellow', '#c99a1e', rough=0.5)
    steel = L.material('portal_steel', '#4a4b4c', rough=0.45, metal=0.8)
    copper = L.material('portal_copper', '#b8703f', rough=0.35, metal=1.0)
    cable = L.material('portal_cable', '#141414', rough=0.6)
    hazard = L.material('portal_hazard', '#c99a1e', rough=0.55)
    box = L.material('portal_box', '#5d6062', rough=0.5)
    ind = L.material('indicator', '#8a6a2a', rough=0.2)

    L.wear(yellow, mottle=0.12, mottle_scale=2.5, grime='#4a3d22', cav_dist=0.06, cav_amt=0.55, floor_h=0.35,
           floor_amt=0.5, chip='#2f2d2a', chip_edge=0.006, chip_amt=1.0, chip_scale=18.0, chip_thresh=0.58,
           speckle=0.35, streak=0.2)
    L.wear(steel, mottle=0.15, mottle_scale=8.0, grime='#262421', cav_dist=0.03, cav_amt=0.5, chip='#8a8986',
           chip_edge=0.003, chip_amt=0.6, chip_thresh=0.6, speckle=0.3)
    # copper windings: fine bands along the coil axis direction handled by world z / x
    nb = L.NB(copper)
    pos = nb.geom('Position')
    nrm = nb.xyz(nb.geom('Normal'))
    x, y, z = nb.xyz(pos)
    bz = nb.math('SINE', nb.mul(z, 2 * math.pi / 0.0045))
    bx = nb.math('SINE', nb.mul(x, 2 * math.pi / 0.0045))
    horiz = nb.remap(nb.math('ABSOLUTE', nrm[0]), 0.3, 0.6)           # header coil (axis X) faces
    band = nb.mix(horiz, bz, bx)
    col = nb.mix(nb.mul(nb.remap(band, 0.4, 1.0), 0.45), '#c27a46', '#6e3a1c')
    col = nb.mix(nb.mul(nb.remap(nb.noise(pos, scale=6.0, detail=4.0), 0.45, 0.75), 0.5), col, '#5b4a2c')
    L.set_base_color(copper, col)
    # hazard stripes on the base plates
    nb = L.NB(hazard)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    d = nb.math('FRACT', nb.mul(nb.add(nb.add(x, y), z), 1.0 / 0.12))
    stripe = nb.math('LESS_THAN', d, 0.5)
    col = nb.mix(stripe, '#c99a1e', '#1a1917')
    col = nb.mix(nb.mul(nb.remap(nb.noise(pos, scale=10.0, detail=5.0), 0.5, 0.75), 0.55), col, '#3e3424')
    L.set_base_color(hazard, col)
    L.wear(box, mottle=0.1, grime='#2b2a28', cav_amt=0.5, chip='#9a9b98', chip_edge=0.003, chip_amt=0.6,
           chip_thresh=0.6)

    p = []
    # ------------------------------------------------------------- frame
    p.append(L.prism_y(u_outline(OW, OH, XO, ZO), -FD, FD, yellow, bev=0.012, seg=2))
    for y0, y1 in ((-FD - 0.022, -FD + 0.002), (FD - 0.002, FD + 0.022)):
        p.append(L.prism_y(u_outline(OW - 0.004, OH - 0.004, OW + 0.065, OH + 0.065), y0, y1, steel,
                           bev=0.004, seg=1))
        p.append(L.prism_y(u_outline(XO - 0.05, ZO - 0.05, XO + 0.006, ZO + 0.006), y0 + 0.008, y1 - 0.008, steel,
                           bev=0.003, seg=1))
    # bolts: inner lip row (front + back), outer row (front)
    def bolt(x, y, z, front=True):
        yy = y - 0.006 if front else y + 0.006
        p.append(L.cylinder(0.0125, 0.012, (x, yy, z), rot=(90, 0, 0), mat=steel, segs=6))
    yf, yb = -FD - 0.022, FD + 0.022
    for zc in [0.18 + 0.30 * i for i in range(8)]:
        for s in (-1, 1):
            bolt(s * (OW + 0.032), yf, zc)
            bolt(s * (OW + 0.032), yb, zc, False)
            bolt(s * (XO - 0.022), yf + 0.008, zc)
    for xc in (-0.45, -0.15, 0.15, 0.45):
        bolt(xc, yf, OH + 0.032)
        bolt(xc, yb, OH + 0.032, False)
        bolt(xc, yf + 0.008, ZO - 0.022)
    # ------------------------------------------------------------- base plates (hazard striped)
    for s in (-1, 1):
        xa, xb = sorted((s * (OW - 0.05), s * (XO + 0.20)))
        p.append(L.box_mm(xa, xb, -0.34, 0.34, 0.0, 0.035, hazard, bev=0.006, seg=2))
        for yy in (-0.29, 0.29):
            for xx in (s * (OW + 0.02), s * (XO + 0.14)):
                p.append(L.cylinder(0.014, 0.014, (xx, yy, 0.042), mat=steel, segs=6))
    # ------------------------------------------------------------- coil packs
    coils = []
    for s in (-1, 1):
        for zc in (0.55, 1.25, 1.95):
            cx = s * (XO + 0.105)
            p.append(L.cylinder(0.082, 0.30, (cx, 0.0, zc), mat=copper, segs=20, caps=False))
            for dz in (-0.16, 0.16):
                p.append(L.cylinder(0.098, 0.024, (cx, 0.0, zc + dz), mat=steel, segs=20))
            p.append(L.box_mm(min(s * XO, s * (XO + 0.03)), max(s * XO, s * (XO + 0.03)), -0.06, 0.06, zc - 0.13,
                              zc + 0.13, steel, bev=0.004, seg=1))
            coils.append((cx, zc, s))
    # header coil (axis X) bolted to the back of the header, so the whole frame stays under a
    # 2.75 m ceiling (top of frame 2.686 m)
    HY, HZ = FD + 0.13, ZO - 0.14
    p.append(L.cylinder(0.082, 0.80, (0, HY, HZ), rot=(0, 90, 0), mat=copper, segs=20, caps=False))
    for dx in (-0.41, 0.41):
        p.append(L.cylinder(0.098, 0.024, (dx, HY, HZ), rot=(0, 90, 0), mat=steel, segs=20))
    for dx in (-0.3, 0.3):
        p.append(L.box_mm(dx - 0.05, dx + 0.05, FD + 0.022, HY - 0.06, HZ - 0.04, HZ + 0.04, steel, bev=0.004,
                          seg=1))
    # ------------------------------------------------------------- cables: from each coil's back down to the
    # floor, then out sideways to a junction box at each side
    for i, (cx, zc, s) in enumerate(coils):
        k = i % 3
        yb_ = 0.07 + 0.045 * k
        xr = s * (XO + 0.105 + 0.11 + 0.02 * k)
        pts = [(cx, 0.06, zc - 0.17), (cx + s * 0.04, yb_, zc - 0.24), (xr, yb_, zc - 0.36), (xr, yb_, 0.12),
               (xr + s * 0.05, yb_, 0.025), (s * 1.45, yb_ + 0.02, 0.025), (s * 1.52, yb_, 0.10)]
        p.append(L.sweep(pts, 0.021, sides=6, mat=cable, fillet=0.09, fillet_segs=2))
    hp = [(0.36, HY, HZ), (0.62, HY + 0.01, HZ), (XO + 0.02, 0.37, HZ - 0.12), (XO + 0.02, 0.37, 0.18),
          (XO + 0.10, 0.37, 0.026), (1.45, 0.37, 0.026), (1.52, 0.37, 0.10)]
    p.append(L.sweep(hp, 0.026, sides=6, mat=cable, fillet=0.12, fillet_segs=2))
    for s in (-1, 1):
        xa, xb = sorted((s * 1.46, s * 1.78))
        p.append(L.box_mm(xa, xb, -0.05, 0.42, 0.0, 0.42, box, bev=0.008, seg=2))
        xa, xb = sorted((s * 1.50, s * 1.74))
        p.append(L.box_mm(xa, xb, -0.058, -0.049, 0.08, 0.36, box, bev=0.003, seg=1))
    # ------------------------------------------------------------- lamp panel on the right post + header lamps
    p.append(L.box_mm(OW + 0.08, XO - 0.06, -FD - 0.075, -FD + 0.01, 1.12, 1.46, box, bev=0.006, seg=2))
    for zc in (1.39, 1.31, 1.23):
        xc = OW + 0.08 + (XO - 0.06 - OW - 0.08) / 2
        p.append(L.cylinder(0.021, 0.008, (xc, -FD - 0.079, zc), rot=(90, 0, 0), mat=steel, segs=14, bev=0.002))
        p.append(L.cylinder(0.014, 0.014, (xc, -FD - 0.088, zc), rot=(90, 0, 0), mat=ind, segs=14, bev=0.004,
                            bseg=2))
    p.append(L.box_mm(OW + 0.10, XO - 0.08, -FD - 0.078, -FD - 0.074, 1.14, 1.18, steel, bev=0.001, seg=1))
    for xc in (-0.12, 0.12):
        p.append(L.cylinder(0.024, 0.01, (xc, -FD - 0.027, OH + 0.14), rot=(90, 0, 0), mat=steel, segs=14,
                            bev=0.002))
        p.append(L.cylinder(0.016, 0.016, (xc, -FD - 0.038, OH + 0.14), rot=(90, 0, 0), mat=ind, segs=14,
                            bev=0.005, bseg=2))
    ob = L.join(p, 'portal_frame')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -28, 'el': 12}, {'az': 35, 'el': 10, 'zoom': 2.5, 'target': (0.8, -0.2, 1.3)},
                              {'az': 155, 'el': 14}]},
    }
