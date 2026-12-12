"""
wall_phone - a beige 1980s wall-mounted landline: base with the dial pad,
the handset hanging in its cradle, a coiled cord looping down.

Origin: wall surface, centre of the base (base 0.105 W x 0.21 H, 0.05 deep).
The front faces -Y (away from the wall at y = 0).
"""
import math

import props_lib as L


def build():
    plast = L.material('phone_plastic', '#cbbd9c', rough=0.35)
    keys = L.material('phone_keys', '#e2dccb', rough=0.4)
    dark = L.material('phone_dark', '#2b2925', rough=0.5)
    L.wear(plast, mottle=0.12, mottle_scale=8.0, grime='#7d6f55', cav_dist=0.015, cav_amt=0.6, speckle=0.3, chip=None)
    p = []
    # base
    p.append(L.box_mm(-0.0525, 0.0525, -0.05, 0.0, -0.105, 0.105, plast, bev=0.01, seg=3))
    # keypad: 4 x 3 keys below the handset
    for r in range(4):
        for c in range(3):
            x = -0.026 + c * 0.026
            z = -0.012 - r * 0.02
            p.append(L.box_mm(x - 0.008, x + 0.008, -0.056, -0.049, z - 0.006, z + 0.006, keys, bev=0.002, seg=1))
    # handset hanging on the front: two cups joined by a handle
    hy = -0.07
    p.append(L.box_mm(-0.022, 0.022, hy - 0.012, hy + 0.012, -0.095, 0.105, plast, bev=0.01, seg=2))
    for z, s in ((0.098, 1), (-0.088, -1)):
        cup = L.cylinder(0.026, 0.03, (0, hy - 0.004, z), rot=(90, 0, 0), mat=plast, segs=18, bev=0.006, bseg=2)
        p.append(cup)
        p.append(L.cylinder(0.019, 0.002, (0, hy - 0.0205, z), rot=(90, 0, 0), mat=dark, segs=14))
    # coiled cord: from the handset bottom down in a loop and back into the base
    pts = []
    n = 220
    for i in range(n + 1):
        t = i / n
        # path: a hanging U below the phone
        a = math.pi * t
        cx = -0.03 * math.cos(a)
        cz = -0.11 - 0.22 * math.sin(a)
        ang = t * 2 * math.pi * 34
        pts.append((cx + 0.007 * math.cos(ang), -0.045 + 0.007 * math.sin(ang), cz + 0.004 * math.sin(ang)))
    p.append(L.sweep(pts, 0.0022, sides=5, mat=dark))
    ob = L.join(p, 'wall_phone')
    return {
        'objects': [ob],
        'env': 'wall',
        'ao_dist': 0.06,
        'ao_size': 256,
        'albedo_size': 512,
        'preview': {'views': [{'az': -25, 'el': 10}]},
    }
