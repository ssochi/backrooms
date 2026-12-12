"""
bulb_socket - bare-bulb cellar ceiling light: an 11 cm round galvanised steel ceiling box,
a white glazed porcelain lampholder screwed under it (no turn key: it switches by its
pull chain), a frosted A19 incandescent bulb, and about 30 cm of small brass ball chain
coming out of a bushing on the front of the holder, with a little brass bell pull.

Origin: ceiling plane, centre of the box. The fixture hangs down from it (-Z, glTF -Y).
The chain hangs in front (-Y, glTF +Z) of the bulb.
  box        z 0 .. -0.038 (dia 0.11)
  porcelain  -0.038 .. -0.097 (base dia 0.10, socket 0.058)
  bulb       glass -0.100 .. -0.189, widest (dia 0.060) at -0.156 (= light centre)
  chain      from the bushing at (0, -0.036, -0.066) down to -0.36; pull to -0.385
Materials of note:
  lens  the frosted bulb glass, flat colour, UV 0..1 across the bulb seen from below,
        no AO; the game drives its emission
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC

SEG = 14
ZB = -0.038            # box bottom / porcelain top
ZG = -0.100            # top of the glass (screw base above it)
CHAIN_Z = -0.066       # chain bushing height
PITCH = 0.0048         # ball chain pitch
BEAD = 0.00165         # bead radius
CHAIN_LEN = 0.30


def build():
    steel = L.material('socket_box', '#8f908b', rough=0.5, metal=0.65)
    porc = L.material('socket_porcelain', '#ece8dc', rough=0.16)
    brass = L.material('socket_brass', '#b08a52', rough=0.35, metal=1.0)
    lens = L.material('lens', '#efece4', rough=0.32)
    L.wear(steel, mottle=0.25, mottle_scale=40.0, grime='#4a463d', cav_dist=0.01, cav_amt=0.5, speckle=0.45,
           streak=0.1)
    L.wear(porc, mottle=0.10, mottle_scale=60.0, grime='#8c8068', cav_dist=0.008, cav_amt=0.6, speckle=0.3,
           chip='#bdb6a5', chip_edge=0.0015, chip_amt=0.5, chip_scale=90.0, chip_thresh=0.62,
           extra=[(LC.dust_mask(0.45, scale=60.0, nz0=0.3, nz1=0.9), '#a39c8c')])
    L.wear(brass, mottle=0.35, mottle_scale=120.0, grime='#3a2e1c', cav_dist=0.004, cav_amt=0.6, speckle=0.3)

    p = []
    # ------------------------------------------------------------- galvanised round box (rolled bottom edge)
    prof = [(0.0, ZB), (0.0505, ZB), (0.0536, ZB + 0.0014), (0.0550, ZB + 0.0042), (0.0550, -0.0012),
            (0.0556, 0.0), (0.0, 0.0)]
    p.append(L.lathe(prof, segs=20, mat=steel, sharp=50, name='box'))
    # ------------------------------------------------------------- porcelain lampholder (cavity, lip, socket barrel,
    # shoulder, base flange)
    prof = [(0.0, -0.082), (0.0172, -0.082), (0.0172, -0.0952), (0.0230, -0.0974),
            (0.0288, -0.0940), (0.0288, -0.0740), (0.0345, -0.0640), (0.0450, -0.0565),
            (0.0503, -0.0470), (0.0495, ZB), (0.0, ZB)]
    p.append(L.lathe(prof, segs=16, mat=porc, sharp=48, name='porcelain'))
    # two brass mounting screws in the base flange
    for s in (-1, 1):
        p.append(L.cylinder(0.0034, 0.0018, (s * 0.0435, 0.0, -0.0553), mat=brass, segs=6))
    # chain bushing on the front of the holder
    p.append(L.cylinder(0.0034, 0.0075, (0.0, -0.0335, CHAIN_Z), rot=(90, 0, 0), mat=brass, segs=8))
    # ------------------------------------------------------------- bulb: brass screw shell + frosted glass
    prof = [(0.0127, ZG - 0.0012), (0.0136, ZG + 0.0030), (0.0128, ZG + 0.0095)]
    p.append(L.lathe(prof, segs=10, mat=brass, sharp=80, name='screw_base'))
    g = [(0.0, -0.0885), (0.0085, -0.0879), (0.0185, -0.0842), (0.0258, -0.0768), (0.0292, -0.0668),
         (0.0300, -0.0560), (0.0291, -0.0455), (0.0248, -0.0338), (0.0188, -0.0218), (0.0146, -0.0098),
         (0.0131, -0.0008)]
    p.append(L.lathe([(r, ZG + z) for (r, z) in g], segs=SEG, mat=lens, sharp=80, name='lens'))
    # ------------------------------------------------------------- ball chain: leaves the bushing forward,
    # turns down over a small radius and hangs straight; beads are tiny octahedra on a fine wire
    y0 = -0.0375
    rb = 0.006
    path = []
    n_arc = 3
    for i in range(n_arc + 1):
        a = (math.pi / 2) * i / n_arc
        path.append((0.0, y0 - rb * math.sin(a), CHAIN_Z - rb + rb * math.cos(a)))
    yv = y0 - rb
    z_end = CHAIN_Z - rb - (CHAIN_LEN - rb * math.pi / 2)
    # a very slight lean (it was last pulled toward the front)
    path.append((0.0015, yv - 0.003, z_end))
    # beads at equal arc length along the path
    seglens = [((Vector(path[i + 1]) - Vector(path[i])).length) for i in range(len(path) - 1)]
    total = sum(seglens)
    nb = int(total / PITCH)
    for k in range(nb + 1):
        s = k * PITCH
        acc = 0.0
        for i, sl in enumerate(seglens):
            if acc + sl >= s or i == len(seglens) - 1:
                t = min(1.0, (s - acc) / sl)
                c = Vector(path[i]).lerp(Vector(path[i + 1]), t)
                break
            acc += sl
        p.append(LC.octa(c, BEAD, BEAD * 1.1, mat=brass))
    p.append(L.sweep(path, 0.00045, sides=3, mat=brass, caps=False, name='chain_wire'))
    # bell pull at the end
    zp = z_end - 0.002
    bx, by = path[-1][0], path[-1][1]
    prof = [(0.0, zp - 0.0215), (0.0062, zp - 0.0215), (0.0068, zp - 0.0195), (0.0052, zp - 0.012),
            (0.0034, zp - 0.004), (0.0022, zp), (0.0, zp + 0.001)]
    pull = L.lathe(prof, segs=8, mat=brass, sharp=60, name='pull')
    L.place(pull, (bx, by, 0.0))
    p.append(pull)
    ob = L.join(p, 'bulb_socket')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'ceiling',
        'ao_dist': 0.05,
        'ao_size': 256,
        'albedo_size': 256,
        'albedo_samples': 16,
        'preview': {'exposure': -0.4, 'key': 0.8,
                    'views': [{'az': -30, 'el': -12},
                              {'az': -35, 'el': -18, 'zoom': 2.6, 'target': (0.0, 0.0, -0.11)},
                              {'az': -30, 'el': -12, 'emit': {'lens': ('#fff0d4', 5.0)}}]},
    }
