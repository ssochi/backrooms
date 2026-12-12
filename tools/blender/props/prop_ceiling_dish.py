"""
ceiling_dish - cheap domestic flush ceiling light ("boob light"): frosted white glass
dome 0.36 m across and 0.09 m deep (material "lens": UV 0..1 across the dome as seen
from below, no AO; the game drives its emission), a thin white enamelled steel canopy
whose rolled lip rings the glass, and a brass finial nut on a washer at the centre.

Origin: ceiling plane, centre. The fixture hangs down from it (-Z, glTF -Y).
"""
import math

import props_lib as L

SEGS = 40
R_GLASS = 0.177      # glass rim radius
Z_RIM = -0.013       # glass rim height (tucked inside the canopy lip)
DEPTH = 0.090        # glass dome depth (bottom at -0.103)


def build():
    white = L.material('dish_canopy', '#e9e6dc', rough=0.4)
    brass = L.material('dish_finial', '#b08c4c', rough=0.3, metal=1.0)
    lens = L.material('lens', '#efede7', rough=0.42)
    L.wear(white, mottle=0.07, mottle_scale=7.0, grime='#8b8270', cav_dist=0.015, cav_amt=0.5, speckle=0.2)
    L.wear(brass, mottle=0.3, mottle_scale=90.0, grime='#3d311f', cav_dist=0.006, cav_amt=0.6, speckle=0.3)

    p = []
    # canopy pan: closed cross-section (CCW in r, z): hidden underside, rolled lip around the glass rim,
    # outer wall up to the ceiling
    prof = [(0.0, -0.0105), (0.150, -0.0105), (0.1715, -0.0125), (0.1775, -0.0152), (0.1820, -0.0148),
            (0.1846, -0.0118), (0.1850, -0.0070), (0.1838, -0.0025), (0.1805, 0.0), (0.0, 0.0)]
    p.append(L.lathe(prof, segs=SEGS, mat=white, sharp=55, name='canopy'))
    # glass: spherical cap from the bottom centre up to the rim (outward normals)
    rs = (R_GLASS ** 2 + DEPTH ** 2) / (2 * DEPTH)
    zc = Z_RIM - DEPTH + rs
    amax = math.asin(R_GLASS / rs)
    n = 9
    gp = [(rs * math.sin(amax * i / n), zc - rs * math.cos(amax * i / n)) for i in range(n + 1)]
    p.append(L.lathe(gp, segs=SEGS, mat=lens, sharp=80, name='lens'))
    # finial: washer on the glass + acorn cap nut
    zb = Z_RIM - DEPTH
    fp = [(0.0, zb - 0.0235), (0.0032, zb - 0.0232), (0.0068, zb - 0.0212), (0.0092, zb - 0.0172),
          (0.0096, zb - 0.0125), (0.0086, zb - 0.0085), (0.0060, zb - 0.0058), (0.0058, zb - 0.0036),
          (0.0118, zb - 0.0030), (0.0124, zb - 0.0012), (0.0118, zb + 0.0010), (0.0, zb + 0.0010)]
    p.append(L.lathe(fp, segs=16, mat=brass, sharp=50, name='finial'))
    ob = L.join(p, 'ceiling_dish')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'ceiling',
        'ao_dist': 0.05,
        'ao_size': 512,
        'albedo_size': 512,
        'albedo_samples': 16,
        'preview': {'exposure': -0.6, 'key': 0.7,
                    'views': [{'az': -30, 'el': -24},
                              {'az': -20, 'el': -6, 'zoom': 1.1},
                              {'az': -30, 'el': -40, 'emit': {'lens': ('#fff1d8', 4.0)}}]},
    }
