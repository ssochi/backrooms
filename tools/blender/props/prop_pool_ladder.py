"""
pool_ladder - a chrome swimming-pool ladder: two 48 mm tubular handrails rising from deck
anchors (round escutcheon plates) 0.30 m back from the edge to ~1.0 m above the deck,
arching over the coping and dropping into the pool 15 cm in front of the wall, three
stainless treads with ribbed grey non-slip pads between them (tops 0.28 / 0.56 / 0.84 m
below the deck), black rubber bumpers on the bent-back rail ends against the wall at
1.08 m down. Limescale and water spots, a dull film below the waterline (~0.15 m down),
pitting round the tread brackets.

Origin: the deck edge (deck surface level), centred between the rails. Front faces -Y
(glTF +Z) = into the pool: the pool wall is the plane y = 0 (glTF z = 0) below the deck,
the deck is y > 0 (glTF z < 0). The ladder hangs below the origin (glTF y down to -1.10).
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

RX = 0.25                        # rail centre lines at x = +-RX
TR = 0.024                       # tube radius
STEPS = [-0.28, -0.56, -0.84]    # tread tops
RY = -0.155                      # descending rails (y)
# rail control points (y, z): deck anchor -> rise -> arch -> drop -> bend back to the wall
CTRL = [(0.30, -0.06), (0.30, 0.20), (0.30, 0.55), (0.27, 0.84), (0.15, 0.975), (0.0, 0.965), (-0.11, 0.83),
        (-0.15, 0.58), (RY, 0.30), (RY, -0.40), (RY, -0.90), (-0.135, -1.03), (-0.08, -1.075), (-0.042, -1.08)]


def catmull(pts, n=6):
    """Catmull-Rom through pts (2D), n samples per span"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    # drop samples on straight runs (direction change under ~2 degrees)
    keep = [out[0]]
    for i in range(1, len(out) - 1):
        a, b = (out[i] - keep[-1]).normalized(), (out[i + 1] - out[i]).normalized()
        if a.dot(b) < math.cos(math.radians(2.0)):
            keep.append(out[i])
    keep.append(out[-1])
    return keep


def build():
    chrome = L.material('ladder_chrome', '#d9dadb', rough=0.09, metal=1.0)

    def waterline(nb, pos):
        z = nb.xyz(pos)[2]
        below = nb.remap(z, -0.13, -0.18)
        n = nb.remap(nb.noise(pos, scale=12.0, detail=4.0), 0.3, 0.7, 0.5, 1.0)
        return nb.mul(nb.mul(below, n), 0.55)

    def scale_spots(nb, pos):
        n = nb.remap(nb.noise(pos, scale=140.0, detail=2.0), 0.66, 0.72)
        return nb.mul(n, 0.7)

    def pitting(nb, pos):
        x, y, z = nb.xyz(pos)
        m = None
        for zt in STEPS:
            for sx in (-1, 1):
                d = LC.dist3(nb, pos, (sx * (RX - 0.01), RY, zt - 0.02))
                k = nb.remap(d, 0.06, 0.02)
                m = k if m is None else nb.mx(m, k)
        n = nb.remap(nb.noise(pos, scale=260.0, detail=2.0), 0.58, 0.66)
        return nb.mul(m, n)
    L.wear(chrome, mottle=0.12, mottle_scale=6.0, grime='#8a8b86', cav_dist=0.01, cav_amt=0.35, speckle=0.0,
           extra=[(waterline, '#b8bcb2'), (scale_spots, '#f2f2ec'), (pitting, '#6a4a30')])
    pad = L.material('ladder_tread', '#45484a', rough=0.85)
    L.wear(pad, mottle=0.2, mottle_scale=20.0, grime='#2a2c2c', cav_dist=0.006, cav_amt=0.6,
           extra=[(lambda nb, pos: nb.mul(nb.remap(nb.noise(pos, scale=90.0, detail=2.0), 0.6, 0.7), 0.6),
                   '#a9aaa4')])
    rubber = L.material('ladder_rubber', '#161616', rough=0.75)

    p = []
    path = catmull(CTRL, 4)
    for sx in (-1, 1):
        pts = [(sx * RX, q.x, q.y) for q in path]
        p.append(L.sweep(pts, TR, sides=12, mat=chrome, name='rail', sharp=60))
        # deck escutcheon plate round the rail
        p.append(L.lathe([(0.0, 0.0), (0.052, 0.0), (0.052, 0.002), (0.046, 0.006), (0.0, 0.007)][::1], segs=20,
                         mat=chrome, loc=(sx * RX, CTRL[0][0], 0.0), sharp=50))
        # rubber bumper on the rail end, touching the wall (y = 0)
        y0 = CTRL[-1][0]
        p.append(L.cylinder(0.029, -y0, (sx * RX, y0 / 2, CTRL[-1][1]), rot=(90, 0, 0), mat=rubber, segs=14,
                            bev=0.004, bseg=1))
    # treads: stainless channel between the rails, ribbed non-slip pad on top, end brackets
    ix = RX - TR - 0.001
    for zt in STEPS:
        prof = [(-0.05, -0.035), (-0.046, -0.035), (-0.046, -0.003), (0.046, -0.003), (0.046, -0.035),
                (0.05, -0.035), (0.05, 0.0), (-0.05, 0.0)]
        prof = [(RY + y, zt - 0.004 + z) for (y, z) in prof]
        p.append(L.prism_x(prof, -ix, ix, chrome, bev=0.0015, seg=1))
        p.append(L.box_mm(-ix + 0.012, ix - 0.012, RY - 0.044, RY + 0.044, zt - 0.004, zt, pad, bev=0.0015, seg=1))
        for k in range(5):
            yy = RY - 0.034 + k * 0.017
            p.append(L.box_mm(-ix + 0.016, ix - 0.016, yy - 0.0025, yy + 0.0025, zt, zt + 0.0025, pad, bev=0.0))
        for sx in (-1, 1):
            # bracket plate clamping the tread end to the rail (wraps the tube's inner half)
            p.append(L.box_mm(sx * (RX - 0.032) - 0.006, sx * (RX - 0.032) + 0.006, RY - 0.052, RY + 0.052,
                              zt - 0.045, zt - 0.002, chrome, bev=0.002, seg=1))
            p.append(L.cylinder(0.0065, 0.008, (sx * (RX - 0.042), RY, zt - 0.022), rot=(0, 90, 0), mat=chrome,
                                segs=6))
    ob = L.join(p, 'pool_ladder')
    return {
        'objects': [ob],
        'env': 'boxes',
        'env_boxes': [(-4.0, 4.0, 0.0, 4.0, -0.05, 0.0, 'floor'),          # deck
                      (-4.0, 4.0, 0.0, 0.25, -1.6, -0.05, 'wall'),          # pool wall below the coping
                      (-4.0, 4.0, -4.0, 0.0, -1.65, -1.6, 'floor')],        # pool floor
        'ao_dist': 0.2,
        'ao_size': 512,
        'albedo_size': 512,
        'preview': {'world': 2.2, 'key': 0.8,
                    'views': [{'az': -35, 'el': 12, 'target': (0.0, -0.05, -0.05)},
                              {'az': 60, 'el': 5, 'target': (0.0, -0.05, -0.1)},
                              {'az': -20, 'el': 35, 'zoom': 2.5, 'target': (0.0, -0.15, -0.3)}]},
    }
