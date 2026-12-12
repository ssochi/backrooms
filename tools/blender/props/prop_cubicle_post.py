"""
cubicle_post - the corner / joining post of the cubicle_panel system (0.06 x 0.06 x 1.55 m):
a greige painted-aluminium square post with eased corners and slotted connector standards
down the middle of each face, a moulded top end cap (1.53 - 1.55 m), a base cover matching
the panels' (up to 0.095 m) and a levelling glide. A panel end butts into it: the post is
60 mm square against the panels' 58 mm trims, so the overlap hides inside it (no z-fight).

Origin: floor, post centre. Faces along +-X / +-Y (glTF +-X / +-Z).
"""
from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

S = 0.060                    # post section
H = 1.55
Z_TOP = 1.53                 # under the end cap
Z_BASE = 0.095


def slots(nb, pos):
    """connector slots: 4 x 16 mm, every 25 mm, down the middle of each face"""
    x, y, z = nb.xyz(pos)
    nx, ny, nz = nb.xyz(nb.geom('Normal'))
    on_x = nb.math('GREATER_THAN', nb.math('ABSOLUTE', nx), 0.8)      # faces normal to X: slot across Y
    across = A.lerp(nb, on_x, x, y)
    a = nb.math('ABSOLUTE', across)
    ph = nb.math('FRACT', nb.mul(nb.sub(z, 0.12), 1.0 / 0.025))
    m = nb.mul(nb.remap(a, 0.0019, 0.0013), nb.remap(nb.math('ABSOLUTE', nb.sub(ph, 0.5)), 0.30, 0.26))
    span = nb.mn(nb.remap(z, 0.115, 0.125), nb.remap(z, 1.49, 1.48))
    side = nb.math('LESS_THAN', nb.math('ABSOLUTE', nz), 0.3)
    return nb.mul(nb.mul(m, span), side)


def build():
    paint = A.plastic('post_paint', '#b3ab9a', rough=0.42, grime='#625a4b', mottle=0.12, cav_amt=0.6, floor_h=0.16,
                      floor_amt=0.55, chip='#8b877d', chip_thresh=0.6, speckle=0.3, dust_amt=0.55,
                      extra=[(lambda nb_, p_: nb_.mul(slots(nb_, p_), 0.9), '#2c2a25'),
                             (LC.box_mask((-0.05, -0.05, 0.85), (0.05, 0.05, 1.3), soft=0.08, amount=0.45,
                                          noise_scale=25.0, noise_amt=0.8), '#6f675a')])
    cap = A.plastic('post_cap', '#a59d8c', rough=0.5, grime='#5a5244', mottle=0.15, cav_amt=0.6, speckle=0.3,
                    dust_amt=0.7, floor_h=0.12, floor_amt=0.5)
    foot = A.rubber('post_foot', '#2a2926', rough=0.6)
    p = []
    p.append(L.prism(L.rounded_rect(S, S, 0.004, 2), Z_TOP - 0.016, paint, z0=0.016, bev=0.0008, seg=1))
    # top end cap: a flanged lid with a domed top
    lid = [(0.0, Z_TOP - 0.004), (S / 2 + 0.002, Z_TOP - 0.004), (S / 2 + 0.002, Z_TOP + 0.010),
           (S / 2 - 0.004, H - 0.002), (S / 2 - 0.012, H), (0.0, H)]
    ob = L.lathe(lid, segs=4, mat=cap, sharp=30)
    L.deform(ob, lambda v: Vector(((v.x - v.y), (v.x + v.y), v.z)))      # 45 deg turn and x sqrt(2): square
    p.append(ob)
    # base cover and glide
    p.append(L.prism(L.rounded_rect(S + 0.004, S + 0.004, 0.005, 2), Z_BASE - 0.012, cap, z0=0.012, bev=0.0012,
                     seg=1))
    p.append(L.cylinder(0.018, 0.012, (0, 0, 0.006), mat=foot, segs=8, bev=0.002))
    post = L.join(p, 'cubicle_post')
    return {
        'objects': [post],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 256,
        'albedo_size': 512,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -30, 'el': 12}, {'az': -40, 'el': 25, 'zoom': 4.0, 'target': (0, 0, 1.45)},
                              {'az': -30, 'el': 15, 'zoom': 4.0, 'target': (0, 0, 0.12)}]},
    }
