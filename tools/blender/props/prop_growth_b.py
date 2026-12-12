"""
growth_b - "black growth", a floor patch (about 1.5 x 1.2 m, up to 0.25 m high): a glossy
black-brown mass like dried tar crossed with fungus and a root mat - a lumpy, knobbed dome
with smaller domes round it, root ridges spreading out over the floor and thinning to
sheets and islands at the edges, a fissure network with a faint red-brown in the cracks
and crevices (baked into the albedo), dull dried crust on a few tops, thin tendrils
creeping out across the floor from under its edge. Built as metaballs -> voxel remesh -> noise relief ->
decimated into budget (props_lib_house.growth_mesh); faces lying on the floor are dropped.

Origin: floor, centre of the patch. No particular front (faces -Y like the rest).
"""
import math
import random

from mathutils import Quaternion, Vector

import props_lib as L
import props_lib_house as LH

PLANES = [('z', 0.0, 1)]


def elements(rng):
    E = []
    # core domes
    for (c, r, s) in (((0.04, 0.0, 0.0), 0.56, (1.0, 0.85, 0.60)), ((0.27, 0.14, 0.0), 0.40, (1.0, 1.0, 0.55)),
                      ((-0.27, -0.09, 0.0), 0.42, (1.0, 0.9, 0.55)), ((-0.06, 0.24, 0.0), 0.33, (1.0, 1.0, 0.5))):
        E.append(('ELLIPSOID', Vector(c), r, s, None))
    # knobs on the domes
    for k in range(16):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.0, 0.34)
        x, y = math.cos(a) * rr + 0.02, math.sin(a) * rr * 0.8
        h = 0.15 * max(0.0, 1 - (rr / 0.42) ** 2)
        E.append(('BALL', Vector((x, y, h)), rng.uniform(0.08, 0.15), None, None))
    # spreading sheets and islands toward the edge
    for k in range(30):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.33, 0.66)
        x, y = math.cos(a) * rr, math.sin(a) * rr * 0.78
        q = Quaternion((0, 0, 1), rng.uniform(0, math.pi))
        E.append(('ELLIPSOID', Vector((x, y, 0.0)), rng.uniform(0.14, 0.26), (1.0, rng.uniform(0.45, 0.8),
                                                                            rng.uniform(0.10, 0.2)), q))
    # root ridges radiating out
    for k in range(16):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.3, 0.55)
        x, y = math.cos(a) * rr, math.sin(a) * rr * 0.8
        q = Quaternion((0, 0, 1), a + rng.uniform(-0.4, 0.4))
        E.append(('CAPSULE', Vector((x, y, 0.012)), rng.uniform(0.06, 0.09), (rng.uniform(0.10, 0.2), 1.0, 1.0), q))
    return E


def build():
    rng = random.Random(31)
    mat = LH.growth_material('growth')
    mass = LH.growth_mesh(elements(rng), PLANES, seed=2.0, mb_res=0.022, voxel=0.012, disp=0.03, crack=0.015,
                          tris=2600, mat=mat, name='growth_b')
    p = [mass]
    # roots creeping out over the floor from under the edge of the mass
    tree = LH.mass_bvh(mass)
    for k in range(10):
        a = 2 * math.pi * k / 10 + rng.uniform(-0.25, 0.25)
        hd = Vector((math.cos(a), math.sin(a), 0.0))
        st, reach = LH.edge_point(tree, 'z', 1, 0.0, (0.02, 0.0, 0.0), hd, inset=0.06)
        p += LH.tendril(st, hd, 'z', 1, rng.uniform(0.24, 0.40), 0.015, 0.0045, rng, mat=mat, steps=9, wander=1.3,
                        branches=1 if rng.random() < 0.7 else 0,
                        min_ok=lambda q: abs(q.x) < 0.78 and abs(q.y) < 0.60)
    ob = L.join(p, 'growth_b')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -30, 'el': 28}, {'az': 20, 'el': 14, 'zoom': 2.6, 'target': (0.1, -0.2, 0.1)}]},
    }
