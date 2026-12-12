"""
armchair - a worn 1970s upholstered armchair (0.85 x 0.85 x 0.95 m) in a faded floral
(burnt-orange / rust / mustard dahlias and olive leaves on oatmeal, house_art.py floral,
projected and baked into the atlas): padded arms with teak arm caps (rounded fronts, the
finish rubbed through where hands rest), a sprung base with an upholstered front rail, a
loose seat cushion that has sagged in the middle and slid forward a little, a loose back
cushion slumped against the tall upholstered back, short tapered teak legs. Threadbare and
paler at the cushion front and the arm fronts, grubby on the arm sides, a tea stain on the
seat, sun-faded and dusty on the top of the back, floor dirt round the bottom.

Origin: floor, centre. Front faces -Y (glTF +Z). Seat cushion top ~0.50 m (0.46 in the dip).
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

W, D = 0.85, 0.85
BASE = 0.13                     # frame underside
DECK = 0.38                     # deck under the seat cushion
ARM_X = 0.3675                  # arm centre line
ARM_W = 0.115
ARM_TOP = 0.60


def fabric_material():
    img = LH.art('floral', 'floral.jpg')
    m = L.material('armchair_fabric', '#b9a27e', rough=0.9)
    L.bsdf(m).inputs['Specular IOR Level'].default_value = 0.3
    nb = L.NB(m)
    pos = nb.geom('Position')
    c = LH.triplanar(nb, img, pos, 0.34)
    # dingy with age: the whole cover a shade darker and browner, blotchy
    dn = nb.remap(nb.noise(pos, scale=2.5, detail=3.0), 0.3, 0.7, 0.2, 0.42)
    c = nb.mix(dn, c, '#5a4632')

    def rubbed(nb, pos):
        """threadbare and paler: seat cushion front edge, arm fronts"""
        x, y, z = nb.xyz(pos)
        seat_front = nb.mul(nb.remap(y, -0.36, -0.44), nb.mul(nb.remap(z, 0.40, 0.48),
                                                              nb.remap(nb.math('ABSOLUTE', x), 0.30, 0.26)))
        arm_front = nb.mul(nb.remap(y, -0.34, -0.42), nb.remap(nb.math('ABSOLUTE', x), 0.30, 0.33))
        br = nb.remap(nb.noise(pos, scale=16.0, detail=3.0), 0.35, 0.7, 0.4, 1.0)
        return nb.mul(nb.mx(seat_front, nb.mul(arm_front, 0.8)), br)

    def arm_grime(nb, pos):
        x, y, z = nb.xyz(pos)
        a = nb.mul(nb.remap(nb.math('ABSOLUTE', x), 0.30, 0.33), nb.remap(z, ARM_TOP - 0.2, ARM_TOP - 0.02))
        return nb.mul(nb.mul(a, nb.remap(y, 0.1, -0.35)), nb.remap(nb.noise(pos, scale=22.0, detail=3.0), 0.3, 0.7,
                                                                    0.3, 0.9))

    def sun(nb, pos):
        """sun-faded top of the back"""
        z = nb.xyz(pos)[2]
        return nb.mul(nb.remap(z, 0.75, 0.93), 0.5)
    L.wear(m, base=c, mottle=0.18, mottle_scale=3.0, grime='#2e2116', cav_dist=0.07, cav_amt=0.85, floor_h=0.22,
           floor_amt=0.55, speckle=0.2, seed=4.0,
           extra=[(sun, '#d6c7a6'), (rubbed, '#c4b08c'), (arm_grime, '#4a3626'),
                  (LC.stain_mask((0.06, -0.12, 0.50), 0.085, amount=0.75, squash=(1, 1, 0.35)), '#6a4a2a'),
                  (LC.stain_mask((-0.37, -0.30, 0.45), 0.05, amount=0.5, squash=(0.4, 1, 1)), '#5a4028'),
                  (LC.dust_mask(0.4, scale=5.0, nz0=0.7, nz1=0.95), '#9b9182')])
    return m


def build():
    fabric = fabric_material()
    teak = LH.wood('armchair_teak', base='#5e3820', dark='#2f170a', light='#7b4f30', rough=0.4, grain=0.5,
                   grime='#24140a', chip='#a07a54', chip_thresh=0.58, floor_h=0.05,
                   extra=[(LC.spot_mask((ARM_X, -0.38, ARM_TOP + 0.025), 0.09, amount=0.55), '#9c7a58'),
                          (LC.spot_mask((-ARM_X, -0.38, ARM_TOP + 0.025), 0.09, amount=0.55), '#9c7a58')])
    under = L.material('armchair_underside', '#1f1b17', rough=0.95)

    p = []
    # ------------------------------------------------------------- base: deck + upholstered front rail
    base = LH.cushion((2 * (ARM_X - ARM_W / 2) + 0.01, 0.72, DECK - BASE), (5, 4, 2), fabric, bev=0.03, crown=0.0,
                      bulge=0.008, seed=1.0)
    L.place(base, (0.0, -0.03, (DECK + BASE) / 2))
    p.append(base)
    p.append(L.lowres(L.box_mm(-W / 2 + 0.03, W / 2 - 0.03, -D / 2 + 0.06, D / 2 - 0.06, BASE - 0.005, BASE + 0.01,
                               under, bev=0.0), 0.1))
    # ------------------------------------------------------------- arms + teak caps
    for sx in (-1, 1):
        arm = LH.cushion((ARM_W, 0.74, ARM_TOP - BASE - 0.004), (2, 6, 4), fabric, bev=0.045, crown=0.0, bulge=0.01,
                         seed=2.0 + sx)
        L.place(arm, (sx * ARM_X, -0.03, (ARM_TOP + BASE) / 2 - 0.002))
        p.append(arm)
        # cap: rounded front, flat back end, 25 mm teak
        r = 0.066
        out = [(r, 0.30), (-r, 0.30)]
        for k in range(9):
            a = math.pi + math.pi * k / 8
            out.append((r * math.cos(a), -0.36 + r * math.sin(a)))
        cap = L.prism(out, 0.025, teak, loc=(0, 0, 0), bev=0.006, seg=2, name='cap', z0=0.0)
        LH.put(cap, (sx * ARM_X, 0.0, ARM_TOP - 0.003))
        LH.set_grain(cap, 'y')
        p.append(cap)
    # ------------------------------------------------------------- back (tall, reclined) + loose back cushion
    lean = 7.0
    back = LH.cushion((W - 0.004, 0.15, 0.79), (6, 2, 6), fabric, bev=0.05, crown=0.0, bulge=0.012, seed=5.0)
    L.deform(back, lambda v: Vector((v.x, v.y, v.z + 0.022 * (1 - (v.x / (W / 2)) ** 2) * max(0.0, v.z / 0.395))))
    LH.put(back, (0.0, 0.0, 0.0), (-lean, 0, 0))
    LH.put(back, (0.0, 0.30, BASE + 0.395 + 0.005))
    p.append(back)
    bc = LH.cushion((2 * (ARM_X - ARM_W / 2) - 0.02, 0.15, 0.40), (5, 1, 4), fabric, bev=0.05, crown=0.0,
                    bulge=0.02, dent=None, seed=7.0)
    # front face dented where it was leant on
    L.deform(bc, lambda v: Vector((v.x, v.y + 0.018 * math.exp(-((v.x / 0.18) ** 2 + ((v.z + 0.02) / 0.16) ** 2))
                                   * (1 if v.y < 0 else 0), v.z)))
    LH.put(bc, (0, 0, 0), (-16.0, 0, 1.5))
    LH.put(bc, (0.004, 0.150, DECK + 0.115 + 0.20))
    p.append(bc)
    # ------------------------------------------------------------- seat cushion: sagged in the middle, slid forward
    seat = LH.cushion((2 * (ARM_X - ARM_W / 2) - 0.012, 0.60, 0.135), (6, 6, 1), fabric, bev=0.04, crown=0.016,
                      bulge=0.012, dent=(0.05, -0.15, 0.05, 0.55), seed=3.0)
    LH.put(seat, (0.0, -0.105, DECK + 0.0675), (0, 0, -1.2))
    p.append(seat)
    # ------------------------------------------------------------- tapered teak legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.355, sy * 0.30 - 0.03
            leg = L.rod((x, y, BASE + 0.004), (x + sx * 0.012, y + sy * 0.018, -0.004), 0.021, teak, segs=10,
                        r2=0.014)
            L.apply_mods(leg)
            L.bake_xform(leg)
            L.deform(leg, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))
            LH.set_grain(leg, 'z')
            p.append(leg)
    ob = L.join(p, 'armchair')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -32, 'el': 18}, {'az': -12, 'el': 34, 'zoom': 1.9, 'target': (0.0, -0.1, 0.5)},
                              {'az': 145, 'el': 20}]},
    }
