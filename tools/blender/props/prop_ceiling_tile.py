"""
ceiling_tile - a 1.2 m mineral-fibre ceiling tile that came down: one big
piece lying bowed on the floor, a broken corner leaning on it, crumbs.
Water-stained (brown tide rings) on the face that was up.

Origin: floor, centre of the big piece.
"""
import math

import props_lib as L


def build():
    tile = L.material('tile_fibre', '#d9d2bf', rough=0.9)
    back = L.material('tile_back', '#9c9078', rough=0.95)
    L.wear(tile, mottle=0.22, mottle_scale=3.0, grime='#7a5f3a', cav_dist=0.01, cav_amt=0.6, speckle=0.5,
           chip='#bfb59b', chip_edge=0.006, chip_amt=0.8, chip_scale=20.0, chip_thresh=0.5)
    p = []
    # big piece (an L: the tile minus the broken corner), bowed slightly
    poly = [(-0.6, -0.6), (0.6, -0.6), (0.6, 0.15), (0.2, 0.22), (-0.05, 0.6), (-0.6, 0.6)]
    big = L.prism(poly, 0.016, tile, loc=(0, 0, 0.008))
    L.deform(big, lambda v: (setattr(v, 'z', v.z + 0.025 * (1 - (v.x / 0.6) ** 2) * (1 - (v.y / 0.6) ** 2)) or v))
    p.append(big)
    # the broken corner, leaning on the big piece
    corner = L.prism([(0.0, 0.0), (0.42, 0.0), (0.42, 0.38), (0.12, 0.42)], 0.016, tile)
    L.place(corner, (0.18, 0.28, 0.12), (-28, 12, 18))
    p.append(corner)
    # crumbs
    import random
    r = random.Random(5)
    for i in range(14):
        s = r.uniform(0.01, 0.035)
        p.append(L.box((s, s * r.uniform(0.6, 1.2), 0.012), (r.uniform(-0.8, 0.9), r.uniform(-0.7, 0.9), 0.006), tile,
                       bev=0.0, rot=(0, 0, r.uniform(0, 90))))
    ob = L.join(p, 'ceiling_tile')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.1,
        'ao_size': 512,
        'albedo_size': 512,
        'preview': {'views': [{'az': -30, 'el': 35}]},
    }
