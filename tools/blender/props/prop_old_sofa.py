"""
old_sofa - a 1970s three-seat sofa, 2.00 x 0.90 x 0.85 m, in worn burnt-orange / brown
tweed: boxy padded track arms, an upholstered deck and back, three loose seat cushions
(seat 0.46 m) that have sagged where people sat - the left and middle ones most, one
pushed forward and askew - and three loose back cushions slumped against the back at
different angles. Short tapered walnut legs. The fabric is rubbed pale on the cushion
fronts and the arm tops, grimy on the arm fronts, a drink stain on the middle seat, dust
on the back, floor dirt round the bottom.

Origin: floor, centre. Front faces -Y (glTF +Z).
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC

W, D = 2.00, 0.90
DECK = 0.31                  # deck top (under the seat cushions)
BASE = 0.105                 # frame underside
ARM_W, ARM_H = 0.18, 0.62
IX = W / 2 - ARM_W           # inner arm face
BACK_Y = 0.30                # back frame front face


def cushion(size, cuts, mat, bev=0.035, crown=0.012, bulge=0.010, dent=None):
    """loose foam cushion: subdivided box, rounded edges, crowned faces, bulging sides;
    dent = (u, v, depth, radius) local sag on the top face (u, v in -1..1)"""
    ob = L.box_sub(size, cuts, mat)
    L.bevel(ob, bev, 2, angle=40, harden=False)
    L.apply_mods(ob)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2

    def puff(v):
        u, w, h = v.x / sx, v.y / sy, v.z / sz
        bu, bw, bh = max(0.0, 1 - u * u), max(0.0, 1 - w * w), max(0.0, 1 - h * h)
        v.z += crown * bu * bw * max(-1.0, min(1.0, h))
        v.x += bulge * bw * bh * max(-1.0, min(1.0, u))
        v.y += bulge * bu * bh * max(-1.0, min(1.0, w))
        if dent and h > -0.2:
            du, dv, dd, rr = dent
            k = math.exp(-(((u - du) / rr) ** 2 + ((w - dv) / rr) ** 2))
            v.z -= dd * k * (0.5 + 0.5 * h)
        v += Vector((0.0015 * LC.vnoise(v, 25.0), 0.0015 * LC.vnoise(v, 25.0, 1.0), 0.0025 * LC.vnoise(v, 18.0, 2.0)))
        return v
    L.deform(ob, puff)
    ob.data.shade_smooth()
    return ob


def tweed_material():
    m = L.material('sofa_tweed', '#80502f', rough=0.92)
    L.bsdf(m).inputs['Specular IOR Level'].default_value = 0.25
    nb = L.NB(m)
    pos = nb.geom('Position')
    # heathered tweed: brown / rust ground (only a faint broad variation), then fine slubs of
    # orange, cream and near-black yarn (texel-sized: they read as a heathered weave)
    c = nb.mix(nb.remap(nb.noise(pos, scale=18.0, detail=2.0), 0.35, 0.65), '#5c3320', '#6d3b21')
    c = nb.mix(nb.mul(nb.remap(nb.noise(pos, scale=380.0, detail=1.0), 0.60, 0.68), 0.65), c, '#b0602c')
    c = nb.mix(nb.mul(nb.remap(nb.noise(nb.vscale(pos, 1.7), scale=380.0, detail=1.0), 0.66, 0.72), 0.45), c,
               '#c4a172')
    c = nb.mix(nb.mul(nb.remap(nb.noise(nb.vscale(pos, 1.3), scale=380.0, detail=1.0), 0.36, 0.29), 0.7), c,
               '#24130a')

    def rubbed(nb, pos):
        """threadbare, paler: seat cushion fronts, arm tops"""
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        seat_front = nb.mul(nb.remap(y, -0.36, -0.46), nb.mul(nb.remap(z, 0.36, 0.44), nb.remap(nb.math('ABSOLUTE', x), 0.84, 0.80)))
        arm_top = nb.mul(nb.remap(n[2], 0.6, 0.9), nb.mul(nb.remap(nb.math('ABSOLUTE', x), IX + 0.02, IX + 0.06),
                                                         nb.remap(z, ARM_H - 0.06, ARM_H - 0.01)))
        br = nb.remap(nb.noise(pos, scale=14.0, detail=3.0), 0.35, 0.7, 0.35, 1.0)
        return nb.mul(nb.mx(seat_front, arm_top), br)

    def arm_grime(nb, pos):
        x, y, z = nb.xyz(pos)
        a = nb.mul(nb.remap(nb.math('ABSOLUTE', x), IX + 0.01, IX + 0.05), nb.remap(z, ARM_H - 0.25, ARM_H - 0.02))
        front = nb.remap(y, -0.30, -0.45)
        return nb.mul(nb.mul(a, front), nb.remap(nb.noise(pos, scale=20.0, detail=3.0), 0.3, 0.7, 0.3, 0.9))

    L.wear(m, base=c, mottle=0.12, mottle_scale=2.5, grime='#24160c', cav_dist=0.06, cav_amt=0.7, floor_h=0.18,
           floor_amt=0.6, speckle=0.25, seed=2.0,
           extra=[(rubbed, '#93735a'), (arm_grime, '#2a1a10'),
                  (LC.stain_mask((0.05, -0.18, 0.45), 0.10, amount=0.8, squash=(1, 1, 0.4)), '#4a2c1a'),
                  (LC.stain_mask((-0.62, -0.05, 0.44), 0.06, amount=0.6, squash=(1, 1, 0.4)), '#4a2c1a'),
                  (LC.dust_mask(0.35, scale=5.0, nz0=0.7, nz1=0.95), '#8c7f70')])
    return m


def build():
    tweed = tweed_material()
    wood = L.material('sofa_wood', '#4a2e1c', rough=0.45)
    under = L.material('sofa_underside', '#211d19', rough=0.95)
    L.wear(wood, mottle=0.15, mottle_scale=30.0, grime='#20150d', cav_dist=0.02, cav_amt=0.4, floor_h=0.04,
           floor_amt=0.4, chip='#8a6a4c', chip_edge=0.003, chip_amt=0.8, chip_thresh=0.55)

    p = []
    # ------------------------------------------------------------- frame: deck + front rail, back, arms
    deck = L.box_sub((2 * IX + 0.02, BACK_Y + D / 2 - 0.02, DECK - BASE), (6, 3, 1), tweed)
    L.bevel(deck, 0.025, 2, angle=40, harden=False)
    L.place(deck, (0.0, (BACK_Y - D / 2 + 0.02) / 2, (DECK + BASE) / 2))
    p.append(deck)
    back = L.box_sub((2 * IX + 0.02, D / 2 - BACK_Y, 0.80 - BASE), (6, 1, 3), tweed)
    L.bevel(back, 0.045, 2, angle=40, harden=False)
    L.place(back, (0.0, (BACK_Y + D / 2) / 2, (0.80 + BASE) / 2))
    p.append(back)
    for s in (-1, 1):
        arm = cushion((ARM_W, D, ARM_H - BASE), (2, 5, 4), tweed, bev=0.05, crown=0.008, bulge=0.006)
        L.place(arm, (s * (W / 2 - ARM_W / 2), 0.0, (ARM_H + BASE) / 2))
        p.append(arm)
    # dark cambric under the frame
    p.append(L.lowres(L.box_mm(-W / 2 + 0.04, W / 2 - 0.04, -D / 2 + 0.04, D / 2 - 0.04, BASE - 0.004, BASE + 0.01,
                               under, bev=0.0), 0.1))
    # ------------------------------------------------------------- seat cushions (left, middle, right)
    cw = (2 * IX) / 3
    seat_d = 0.495
    for i, (dent, dx, dy, rz) in enumerate((((0.05, -0.15, 0.065, 0.55), 0.004, -0.004, 1.2),
                                           ((0.00, -0.25, 0.055, 0.6), 0.0, -0.022, -2.4),
                                           ((-0.1, -0.1, 0.030, 0.6), -0.006, 0.0, 0.6))):
        c = cushion((cw - 0.006, seat_d, 0.14), (5, 4, 1), tweed, bev=0.04, crown=0.014, bulge=0.012, dent=dent)
        x = -IX + cw * (i + 0.5) + dx
        L.place(c, (x, -D / 2 + seat_d / 2 + dy + 0.012, DECK + 0.07), (0, 0, rz))
        p.append(c)
    # ------------------------------------------------------------- back cushions, slumped against the back
    for i, (lean, rz, dz, dent) in enumerate(((-9.0, 1.5, 0.0, (0.0, 0.2, 0.02, 0.7)),
                                              (-13.0, -1.0, -0.012, (0.1, 0.1, 0.03, 0.7)),
                                              (-7.0, 0.5, 0.004, (0.0, 0.3, 0.012, 0.7)))):
        bc = cushion((cw - 0.01, 0.17, 0.50), (4, 1, 4), tweed, bev=0.045, crown=0.0, bulge=0.016)
        # dent on the front face (sat against): rotate the cushion so its front faces -Y
        x = -IX + cw * (i + 0.5)
        a = math.radians(lean)
        # back-top edge touches the back frame; bottom on the deck
        hy, hz = 0.085, 0.25
        cy = BACK_Y - (hy * math.cos(a) - hz * math.sin(a))
        cz = DECK + 0.004 + (hy * math.sin(-a) + hz * math.cos(a))
        L.place(bc, (x, cy, cz + dz), (lean, 0, rz))
        p.append(bc)
    # ------------------------------------------------------------- tapered walnut legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.07), sy * (D / 2 - 0.07)
            p.append(L.rod((x, y, BASE + 0.004), (x + sx * 0.006, y + sy * 0.006, 0.0015), 0.022, wood, segs=10,
                           r2=0.015))
    ob = L.join(p, 'old_sofa')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 18}, {'az': -12, 'el': 30, 'zoom': 2.0, 'target': (-0.3, -0.1, 0.45)},
                              {'az': 150, 'el': 20}]},
    }
