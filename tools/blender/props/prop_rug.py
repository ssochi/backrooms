"""
rug - a hand-knotted wool rug, 2.0 x 1.4 m and 1 cm thick (house_art.py rug: brick-red
field, navy stepped medallion and corner pieces, navy border of cream stepped lozenges,
guard stripes; abrash, sun-faded along one long side, a worn walking path with bald
patches, stains; plain kilim ends and overcast selvedges), baked into the albedo atlas
through each vertex's flat (rest) position so the pattern follows the curl. The front-right
corner is upturned (rolls up about 5-6 cm, showing the paler knotted back); the short ends
carry a cotton warp fringe (7 cm tassels) lying loosely on the floor, the ones on the
lifted corner hanging from it. Low ripples in the middle.

Origin: floor, centre of the rug. Long axis X, pattern upright seen from the front (-Y).
"""
import math
import random

import bmesh
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

LX, LY, T = 2.0, 1.4, 0.010
CORNER = Vector((LX / 2, -LY / 2))       # the upturned corner (front right)
NRM = Vector((1.0, -1.0)).normalized()   # toward the corner
FOLD = 0.19                              # fold line distance from the corner
R = 0.27                                 # curl radius


def curl(p):
    """rest point (x, y, h) -> curled position (h = height above the floor)"""
    q = Vector((p[0], p[1]))
    d = (q - CORNER).dot(NRM) + FOLD       # > 0 beyond the fold line
    if d <= 0:
        return Vector((p[0], p[1], p[2]))
    a = d / R
    base = q - NRM * d                     # foot on the fold line
    along = (R - p[2]) * math.sin(a)
    z = R - (R - p[2]) * math.cos(a)
    xy = base + NRM * along
    return Vector((xy.x, xy.y, z))


def ripple(x, y):
    """low interior ripples (mm), zero at the edges"""
    e = min(LX / 2 - abs(x), LY / 2 - abs(y))
    k = LC.smoothstep(0.05, 0.3, e)
    return k * 0.0025 * max(0.0, LC.vnoise((x, y, 0.0), 2.2, 4.0) + 0.25)


def build():
    img = LH.art('rug', 'rug.jpg')
    wool = L.material('rug_wool', '#8a3a2a', rough=0.95)
    L.bsdf(wool).inputs['Specular IOR Level'].default_value = 0.2
    nb = L.NB(wool)
    rest = nb.xyz(LH.attr(nb, 'rest'))
    u = nb.add(nb.mul(rest[0], 1.0 / LX), 0.5)
    v = nb.add(nb.mul(rest[1], 1.0 / LY), 0.5)
    pat = LC.sample(nb, img, u, nb.sub(1.0, v), extension='EXTEND')
    # the back: paler, flatter copy of the pattern (knots seen through the foundation)
    down = nb.remap(nb.xyz(nb.geom('Normal'))[2], -0.3, -0.7)
    backc = nb.mix(0.55, pat, '#b9a88a')
    c = nb.mix(down, pat, backc)
    L.wear(wool, base=c, mottle=0.10, mottle_scale=1.5, grime='#3a2a20', cav_dist=0.02, cav_amt=0.35, speckle=0.2,
           seed=3.0, extra=[(LC.dust_mask(0.25, scale=3.0, nz0=0.7, nz1=0.95), '#8c8070')])
    cotton = L.material('rug_fringe', '#d9ccb0', rough=0.9)
    L.wear(cotton, mottle=0.25, mottle_scale=20.0, grime='#6e6250', cav_dist=0.01, cav_amt=0.3,
           extra=[(lambda nb, pos: nb.mul(nb.remap(nb.math('ABSOLUTE', nb.xyz(pos)[0]), LX / 2 + 0.03, LX / 2 + 0.075),
                                          0.55), '#8a7d66')])

    # ------------------------------------------------------------- the rug slab
    xs = [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.55, 0.65, 0.73, 0.79, 0.85, 0.9, 0.95, 1.0]
    ys = [-0.7, -0.65, -0.6, -0.55, -0.5, -0.44, -0.36, -0.25, -0.1, 0.1, 0.3, 0.5, 0.7]
    slab = L.grid_box(xs, ys, [0.0, T], wool)
    LH.set_point_vec(slab, 'rest', lambda co: (co.x, co.y, 0.0))

    L.deform(slab, lambda v: curl((v.x, v.y, v.z + ripple(v.x, v.y))))
    L.smooth(slab, 60)
    p = [slab]

    # ------------------------------------------------------------- fringe: tassels at both short ends
    rng = random.Random(9)
    bm = bmesh.new()
    for sx in (-1, 1):
        n = 64
        for i in range(n):
            y = -LY / 2 + 0.02 + (LY - 0.04) * (i + 0.5) / n + rng.uniform(-0.003, 0.003)
            root = curl((sx * LX / 2, y, T * 0.45))
            ln = rng.uniform(0.06, 0.08)
            ang = rng.uniform(-0.25, 0.25)
            dirv = Vector((sx * math.cos(ang), math.sin(ang), 0.0))
            pts = []
            lifted = root.z > T
            for k in range(5):
                t = k / 4
                pt = Vector((root.x, root.y, 0.0)) + dirv * ln * t
                pt += Vector((0.0, 0.004 * math.sin(t * 5.0 + i), 0.0))
                if lifted:
                    # hangs from the lifted edge: droops down toward the floor
                    hz = root.z * (1 - t) ** 1.6 + 0.0015
                    pt = Vector((root.x + dirv.x * ln * 0.45 * t, root.y + dirv.y * ln * 0.45 * t, hz))
                else:
                    pt.z = root.z * (1 - t) + 0.0016 * t if k < 2 else 0.0016
                pts.append(pt)
            wv = rng.uniform(0.0022, 0.0032)
            side = Vector((-dirv.y, dirv.x, 0.0))
            prev = None
            for k, pt in enumerate(pts):
                w = wv * (1.0 if k < 4 else 1.4)
                a_ = bm.verts.new(pt - side * w)
                b_ = bm.verts.new(pt + side * w)
                if prev:
                    bm.faces.new((prev[0], prev[1], b_, a_))
                prev = (a_, b_)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    fr = L.obj_from_bm('fringe', bm, cotton)
    fr.data.shade_smooth()
    p.append(fr)
    ob = L.join(p, 'rug')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -25, 'el': 35}, {'az': -50, 'el': 18, 'zoom': 3.0, 'target': (0.85, -0.55, 0.03)},
                              {'az': 0, 'el': 89}]},
    }
