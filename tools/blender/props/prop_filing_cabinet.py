"""
filing_cabinet - a four-drawer grey steel filing cabinet (0.47 x 0.62 x 1.32 m): recessed
plinth, drawer fronts with a chrome pull and a label holder (yellowed cards), lock
barrel at the top right. The second drawer from the top is pulled out 9 cm: its
steel sides and the green suspension files inside show. Dents in the left side and
the top, a knock in the bottom drawer front; chipped, scuffed paint, rust spots
where the mop hit the base, dust on the top.

Origin: floor, centre. Front faces -Y.
Nodes: filing_cabinet, cabinet_drawer (the open drawer + its files). The drawer node's
origin is the centre of its front face; its glTF translation is (0, 0.848, 0.418):
z = 0.328 is shut, 0.418 as modelled (9 cm open), about 0.83 fully out (slide along +Z).
"""
import math

from mathutils import Vector

import props_lib as L

W, D, H = 0.47, 0.62, 1.32
PL = 0.05                        # plinth height
FY = -D / 2                      # carcass front plane
T = 0.0012                       # sheet steel
DR = [(0.062, 0.370), (0.378, 0.686), (0.694, 1.002), (1.010, 1.290)]  # drawer fronts z (bottom -> top)
OPEN_I = 2                       # the pulled-out drawer (second from the top)
OPEN = 0.09

DENTS = [  # (centre, inward normal, radius, depth)
    (Vector((-W / 2, 0.05, 0.78)), Vector((1, 0, 0)), 0.10, 0.015),
    (Vector((-W / 2, -0.17, 0.30)), Vector((1, 0, 0)), 0.07, 0.010),
    (Vector((0.08, 0.10, H)), Vector((0, 0, -1)), 0.08, 0.008),
]
KNOCK = (Vector((0.17, FY - 0.018, 0.10)), 0.085, 0.012)      # trolley knock, bottom drawer front


def dented_plate(w, h, nx, ny, loc, rot, mat, name='plate'):
    """outer skin of a carcass panel as a subdivided plane (its inside is never seen),
    dented where DENTS says"""
    ob = L.grid_plane(w, h, nx, ny, mat=mat, name=name)
    L.place(ob, loc, rot)
    L.bake_xform(ob)

    def dent(v):
        for (c, n, r, dep) in DENTS:
            if abs((v - c).dot(n)) < 0.03:
                d = ((v - c) - n * (v - c).dot(n)).length
                if d < r:
                    v = v + n * dep * (1.0 - (d / r) ** 2) ** 2       # sheet-metal dent: flat floor, firm rim
        return v
    L.deform(ob, dent)
    L.smooth(ob, 30)
    return ob


def drawer_front(z0, z1, paint, chrome, card, dark, y=FY, cuts=None):
    q = []
    x0, x1 = -W / 2 + 0.012, W / 2 - 0.012
    if cuts:
        fr = L.box_sub((x1 - x0, 0.018, z1 - z0), cuts, paint)
        L.bevel(fr, 0.004, 2, angle=40)
        L.place(fr, ((x0 + x1) / 2, y - 0.009, (z0 + z1) / 2))
        q.append(fr)
    else:
        q.append(L.box_mm(x0, x1, y - 0.018, y, z0, z1, paint, bev=0.004, seg=2))
    zc = z1 - 0.075
    # chrome pull with a dark recess behind it
    q.append(L.box_mm(-0.075, 0.075, y - 0.0185, y - 0.017, zc - 0.022, zc + 0.008, dark, bev=0.0))
    q.append(L.box_mm(-0.07, 0.07, y - 0.034, y - 0.028, zc - 0.014, zc - 0.004, chrome, bev=0.003, seg=1))
    for xp in (-0.062, 0.062):
        q.append(L.box_mm(xp - 0.006, xp + 0.006, y - 0.03, y - 0.017, zc - 0.013, zc - 0.005, chrome, bev=0.002,
                          seg=1))
    # label holder (chrome frame) with a card
    q.append(L.ring_prism(L.rect(0.084, 0.036), L.rect(0.074, 0.026), 0.0, 0.0025, chrome, bev=0.0008, seg=1))
    L.place(q[-1], (0, y - 0.018, zc + 0.034), (90, 0, 0))
    q.append(L.box_mm(-0.037, 0.037, y - 0.0195, y - 0.018, zc + 0.021, zc + 0.047, card, bev=0.0))
    return q


def build():
    paint = L.material('cabinet_paint', '#7b7f7c', rough=0.5, metal=0.15)
    chrome = L.material('cabinet_chrome', '#c9c9c4', rough=0.2, metal=1.0)
    dark = L.material('cabinet_dark', '#1b1c1b', rough=0.7)
    card = L.material('cabinet_label', '#e2d7b5', rough=0.8)
    files = L.material('cabinet_files', '#3d6a4b', rough=0.7)
    tabs = L.material('cabinet_tabs', '#dad6c8', rough=0.6)

    def rust(nb, pos):
        x, y, z = nb.xyz(pos)
        low = nb.remap(z, 0.08, 0.0)
        n = nb.remap(nb.noise(pos, scale=25.0, detail=5.0, rough=0.7), 0.52, 0.68)
        return nb.mul(nb.mul(low, n), 0.9)

    def hand(nb, pos):
        # grubby paint round the pulls
        x, y, z = nb.xyz(pos)
        front = nb.math('LESS_THAN', y, FY - 0.01)
        m = None
        for (z0, z1) in DR:
            zc = z1 - 0.075
            dz = nb.math('ABSOLUTE', nb.sub(z, zc - 0.01))
            band = nb.mul(nb.remap(dz, 0.05, 0.01), nb.remap(nb.math('ABSOLUTE', x), 0.14, 0.07))
            m = band if m is None else nb.mx(m, band)
        return nb.mul(nb.mul(m, front), nb.remap(nb.noise(pos, scale=50.0, detail=3.0), 0.35, 0.7, 0.2, 0.7))

    def dust(nb, pos):
        nz = nb.xyz(nb.geom('Normal'))[2]
        return nb.mul(nb.remap(nz, 0.6, 0.95), nb.remap(nb.noise(pos, scale=10.0, detail=3.0), 0.3, 0.7, 0.3, 0.7))

    def scraped(nb, pos):
        # paint scraped and scuffed where the dents were struck
        m = None
        for (c, r) in [(c, r) for (c, n, r, dep) in DENTS] + [(KNOCK[0], KNOCK[1])]:
            d = nb.new('ShaderNodeVectorMath', operation='DISTANCE')
            nb._in(d.inputs[0], pos)
            nb._in(d.inputs[1], tuple(c))
            k = nb.remap(d.outputs['Value'], r * 0.75, r * 0.15)
            m = k if m is None else nb.mx(m, k)
        return nb.mul(m, nb.remap(nb.noise(pos, scale=70.0, detail=4.0, rough=0.7), 0.45, 0.65))

    def writing(nb, pos):
        # faint handwriting scribble on the label cards
        x, y, z = nb.xyz(pos)
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(x, 140.0))
        nb._in(v.inputs[1], nb.mul(z, 9.0))
        nb._in(v.inputs[2], y)
        w = nb.remap(nb.wave(v.outputs[0], scale=1.0, distort=6.0, detail=2.0, direction='X'), 0.75, 0.95)
        lines = None
        for (z0, z1) in DR:
            zc = z1 - 0.075 + 0.034
            ln = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(z, zc)), 0.006, 0.003),
                        nb.remap(nb.math('ABSOLUTE', x), 0.03, 0.022))
            lines = ln if lines is None else nb.mx(lines, ln)
        return nb.mul(w, lines)

    L.wear(paint, mottle=0.10, mottle_scale=4.0, grime='#3d3d38', cav_dist=0.02, cav_amt=0.5, floor_h=0.2,
           floor_amt=0.45, chip='#4b4a45', chip_edge=0.003, chip_amt=1.0, chip_scale=50.0, chip_thresh=0.56,
           speckle=0.3, streak=0.12,
           extra=[(rust, '#6b3f21'), (hand, '#4d4b43'), (scraped, '#4f4e49'), (dust, '#a29e93')])
    L.wear(chrome, mottle=0.3, mottle_scale=60.0, grime='#4c473d', cav_dist=0.006, cav_amt=0.5, speckle=0.3)
    L.wear(card, mottle=0.3, mottle_scale=80.0, grime='#9c8b5e', cav_dist=0.004, cav_amt=0.4,
           extra=[(writing, '#2c3350')])
    L.wear(files, mottle=0.2, mottle_scale=30.0, grime='#2a3a2c', cav_dist=0.02, cav_amt=0.5)

    p = []
    # carcass: dented side + top plates, plain right side + back, front frame rails, plinth
    p.append(dented_plate(D, H - PL, 12, 24, (-W / 2, 0.0, PL + (H - PL) / 2), (90, 0, -90), paint, 'left'))
    p.append(L.box_mm(W / 2 - 2 * T, W / 2, -D / 2, D / 2, PL, H, paint, bev=0.0015, seg=1))
    p.append(dented_plate(W, D, 8, 10, (0.0, 0.0, H), None, paint, 'top'))
    p.append(L.lowres(L.box_mm(-W / 2, W / 2, D / 2 - 2 * T, D / 2, PL, H - 2 * T, paint, bev=0.0), 0.3))
    for (z0, z1) in [(PL, DR[0][0]), (DR[0][1], DR[1][0]), (DR[1][1], DR[2][0]), (DR[2][1], DR[3][0]),
                     (DR[3][1], H - 2 * T)]:
        p.append(L.box_mm(-W / 2 + 2 * T, W / 2 - 2 * T, FY, FY + 0.02, z0, z1, paint, bev=0.001, seg=1))
    p.append(L.box_mm(-W / 2 + 0.03, W / 2 - 0.03, FY + 0.03, D / 2 - 0.02, 0.0, PL, dark, bev=0.0))
    for s in (-1, 1):                                        # plinth feet strips under the sides
        x0, x1 = sorted((s * W / 2, s * (W / 2 - 0.03)))
        p.append(L.box_mm(x0, x1, -D / 2, D / 2, 0.0, PL, paint, bev=0.002, seg=1))
    # dark drawer opening behind each front (shows round the gaps)
    p.append(L.box_mm(-W / 2 + 0.01, W / 2 - 0.01, FY + 0.006, FY + 0.012, PL, H - 0.01, dark, bev=0.0))
    # lock barrel top right
    p.append(L.cylinder(0.0095, 0.012, (W / 2 - 0.045, FY - 0.004, H - 0.016), rot=(90, 0, 0), mat=chrome, segs=12,
                        bev=0.0015))
    p.append(L.box_mm(W / 2 - 0.0465, W / 2 - 0.0435, FY - 0.0105, FY - 0.0095, H - 0.022, H - 0.010, dark, bev=0.0))
    # closed drawers (the bottom one knocked in at a corner)
    for i, (z0, z1) in enumerate(DR):
        if i == OPEN_I:
            continue
        q = drawer_front(z0, z1, paint, chrome, card, dark, cuts=(12, 1, 8) if i == 0 else None)
        if i == 0:
            c, kr, kd = KNOCK

            def knock(v, c=c, kr=kr, kd=kd):
                d = (v - c).length
                if d < kr and v.y < FY - 0.009:
                    v.y += kd * (1 - (d / kr) ** 2) ** 2
                return v
            L.apply_mods(q[0])
            L.bake_xform(q[0])
            L.deform(q[0], knock)
        p += q
    cab = L.join(p, 'filing_cabinet')

    # ---------------------------------------------------------------- the open drawer (own node)
    z0, z1 = DR[OPEN_I]
    q = drawer_front(z0, z1, paint, chrome, card, dark)
    # drawer body: steel sides / back / bottom behind the front
    bx0, bx1 = -W / 2 + 0.03, W / 2 - 0.03
    for (xa, xb) in ((bx0, bx0 + T * 2), (bx1 - T * 2, bx1)):
        q.append(L.box_mm(xa, xb, FY, D / 2 - 0.04, z0 + 0.01, z1 - 0.035, paint, bev=0.0))
    q.append(L.box_mm(bx0, bx1, FY, D / 2 - 0.04, z0 + 0.01, z0 + 0.012, paint, bev=0.0))
    q.append(L.box_mm(bx0, bx1, D / 2 - 0.042, D / 2 - 0.04, z0 + 0.01, z1 - 0.035, paint, bev=0.0))
    # suspension rails + green hanging files with tabs
    for s in (-1, 1):
        q.append(L.box_mm(s * 0.19 - 0.004, s * 0.19 + 0.004, FY + 0.01, D / 2 - 0.05, z1 - 0.034, z1 - 0.028, chrome,
                          bev=0.0))
    for k in range(11):
        y = FY + 0.035 + k * 0.045
        lean = (k % 3 - 1) * 3.0
        f = L.box((0.37, 0.004, 0.24), (0, 0, 0), files, bev=0.0)
        L.place(f, (0.0, y, z1 - 0.03 - 0.12), (lean, 0, 0))
        q.append(f)
        tx = -0.13 + (k * 0.071) % 0.26
        q.append(L.box_mm(tx, tx + 0.05, y - 0.0025, y + 0.0025, z1 - 0.034, z1 - 0.012, tabs, bev=0.0))
    ref = (0.0, FY - 0.018, (z0 + z1) / 2)
    drw = L.join(q, 'cabinet_drawer', origin=ref)
    drw.location.y -= OPEN
    return {
        'objects': [cab, drw],
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 15}, {'az': -60, 'el': 30, 'zoom': 2.2, 'target': (0, -0.3, 0.85)},
                              {'az': 130, 'el': 20}]},
    }
