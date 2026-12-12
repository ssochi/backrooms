"""
air_vent - 600 x 600 mm lay-in square ceiling diffuser (4-way, concentric
stepped square cones), white enamel, dark duct neck behind the slots.

Origin: ceiling plane, centred; the face hangs down from it (-Z).
"""
import math

import props_lib as L

R2 = math.sqrt(2.0)


def square_lathe(prof, mat, name='sq', sharp=30.0):
    """closed (half_size, z) cross-section, traced CCW in (r, z), revolved as
    squares (4-segment lathe rotated 45 degrees)."""
    prof = list(prof) + [prof[0]]
    return L.lathe([(h * R2, z) for (h, z) in prof], segs=4, mat=mat, rot=(0, 0, 45), name=name, sharp=sharp)


def build():
    white = L.material('vent_white', '#e3e1da', rough=0.42)
    dark = L.material('vent_duct', '#1b1a19', rough=0.7)

    def dust(nb, pos):
        # grey dust smudged onto the leading edge of every louvre by the outflow
        x, y, z = nb.xyz(pos)
        d = nb.mx(nb.math('ABSOLUTE', x), nb.math('ABSOLUTE', y))
        m = None
        for e in (0.254, 0.196, 0.136, 0.080):
            band = nb.mul(nb.math('GREATER_THAN', d, e - 0.002), nb.remap(d, e + 0.024, e, smooth=True))
            m = band if m is None else nb.mx(m, band)
        n = nb.remap(nb.noise(pos, scale=9.0, detail=2.0), 0.25, 0.75)
        return nb.mul(nb.mul(m, nb.add(nb.mul(n, 0.6), 0.4)), 0.8)

    L.wear(white, mottle=0.05, mottle_scale=6.0, grime='#77705f', cav_dist=0.03, cav_amt=0.5, speckle=0.25,
           extra=[(dust, '#77715f')])

    t = 0.0012          # half sheet thickness
    parts = []
    # outer face frame: flat 46 mm border, 6 mm below the ceiling
    parts.append(L.ring_prism(L.rect(0.600, 0.600), L.rect(0.508, 0.508), -0.006, 0.004, white, bev=0.002, seg=2))
    # three stepped cones (sloped sheet rings), each inner edge lower than its outer edge;
    # the dark gaps between them are the air slots
    for (a, b, za, zb) in [(0.250, 0.196, 0.010, -0.010), (0.186, 0.136, 0.002, -0.018),
                           (0.126, 0.080, -0.006, -0.025)]:
        parts.append(square_lathe([(a, za - t), (a, za + t), (b, zb + t), (b, zb - t)], white))
    # centre core plate
    parts.append(L.box_mm(-0.072, 0.072, -0.072, 0.072, -0.029, -0.022, white, bev=0.002, seg=2))
    # duct neck / plenum box behind the face (seen through the slots)
    parts.append(L.lowres(L.open_box(-0.254, 0.254, -0.254, 0.254, 0.004, 0.16, dark), 0.3))
    ob = L.join(parts, 'air_vent')
    return {
        'objects': [ob],
        'env': 'ceiling',
        'hole': (-0.30, 0.30, -0.30, 0.30),
        'ao_dist': 0.08,
        'ao_size': 512,
        'albedo_size': 512,
        'preview': {'exposure': -0.6, 'key': 0.7,
                    'views': [{'az': -25, 'el': -35}, {'az': -10, 'el': -60, 'zoom': 1.6}]},
    }
