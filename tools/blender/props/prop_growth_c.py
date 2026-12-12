"""
growth_c - "black growth" hanging from the top of a wall (about 1.0 W x 0.6 D x 1.2 H): the
glossy black-brown tar / fungus mass packed into the wall / ceiling junction, spreading out
over the ceiling as a thinning knobbed sheet (to ~0.6 m from the wall) and draping down the
wall in lobes that run into tarry drips with bulbous ends; viscous strands hang free below
it with drops on their ends, roots creep out over the ceiling. Faces lying on the
wall / ceiling are dropped.

Origin: on the wall surface at its top edge (the wall / ceiling junction), centred.
Blender: wall = plane y = 0 (wall at y > 0), ceiling = plane z = 0 (ceiling above); the
mass is in y <= 0, z <= 0. glTF: hangs down (-Y) from the origin and stands out toward +Z.
"""
import math
import random

from mathutils import Quaternion, Vector

import props_lib as L
import props_lib_house as LH

PLANES = [('z', 0.0, -1), ('y', 0.0, -1)]


def elements(rng):
    E = []
    # mass packed into the junction
    for k in range(6):
        x = -0.30 + k * 0.12 + rng.uniform(-0.03, 0.03)
        E.append(('ELLIPSOID', Vector((x, -0.02, -0.02)), rng.uniform(0.34, 0.44), (1.0, 1.0, 1.1), None))
    # sheet over the ceiling, thinning outward
    for k in range(18):
        x, y = rng.uniform(-0.34, 0.34), -rng.uniform(0.12, 0.50)
        E.append(('ELLIPSOID', Vector((x, y, 0.0)), rng.uniform(0.16, 0.28), (1.0, rng.uniform(0.6, 1.0), 0.28),
                  Quaternion((0, 0, 1), rng.uniform(0, math.pi))))
    for k in range(9):
        x, y = rng.uniform(-0.35, 0.35), -rng.uniform(0.08, 0.38)
        E.append(('BALL', Vector((x, y, -0.03)), rng.uniform(0.07, 0.12), None, None))
    # lobes draping down the wall
    lobes = []
    for k in range(6):
        x = -0.31 + k * 0.124 + rng.uniform(-0.03, 0.03)
        zb = -rng.uniform(0.62, 1.05)
        r = rng.uniform(0.17, 0.24)
        E.append(('ELLIPSOID', Vector((x, 0.0, zb / 2)), r, (0.9, 0.36, -zb / 0.45), None))
        # tarry drip running on down from the lobe's visible bottom, thinning to a bulb
        z = zb / 2 - 0.575 * r * (-zb / 0.45) + 0.035
        lobes.append((x, z))
        rd = rng.uniform(0.075, 0.1)
        for j in range(rng.randint(4, 6)):
            z -= rd * 0.42
            E.append(('BALL', Vector((x + rng.uniform(-0.008, 0.008), -0.004, z)), rd, None, None))
            rd *= 0.84
        E.append(('BALL', Vector((x, -0.006, z - rd * 0.35)), rd * 1.35, None, None))
    return E, lobes


def build():
    rng = random.Random(23)
    mat = LH.growth_material('growth')
    E, lobes = elements(rng)
    mass = LH.growth_mesh(E, PLANES, seed=8.0, mb_res=0.02, voxel=0.011, disp=0.026, crack=0.014, tris=2800,
                          mat=mat, name='growth_c')
    p = [mass]
    tree = LH.mass_bvh(mass)

    def underside(x, y):
        """lowest surface point of the mass above (x, y), or None"""
        hit = tree.ray_cast(Vector((x, y, -2.0)), Vector((0, 0, 1)), 2.5)
        return hit[0]

    # viscous strands hanging free from the undersides (thick where they leave the mass)
    spots = [(x + rng.uniform(-0.03, 0.03), -0.03, rng.uniform(0.14, 0.24)) for (x, z) in lobes[1::2]]
    spots += [(rng.uniform(-0.25, 0.25), -rng.uniform(0.12, 0.28), rng.uniform(0.07, 0.15)) for k in range(2)]
    for (x, y, ln) in spots:
        h = underside(x, y)
        if h is None:
            continue
        p += LH.dangle((h.x, h.y, h.z + 0.012), ln, 0.012, 0.0035, rng, mat=mat, steps=6,
                       drop=rng.uniform(0.0065, 0.009))
    # roots creeping out from under the edge of the mass over the ceiling
    for k in range(5):
        x = -0.30 + k * 0.15 + rng.uniform(-0.03, 0.03)
        hd = Vector((rng.uniform(-0.4, 0.4), -1.0, 0.0))
        st, reach = LH.edge_point(tree, 'z', -1, 0.0, (x, -0.03, 0.0), (0.0, -1.0, 0.0), inset=0.05)
        p += LH.tendril(st, hd, 'z', -1, rng.uniform(0.12, 0.2), 0.014, 0.0045, rng, mat=mat, steps=7, wander=1.3,
                        min_ok=lambda q: -0.60 < q.y < -0.03 and abs(q.x) < 0.5)
    ob = L.join(p, 'growth_c')
    return {
        'objects': [ob],
        'env': 'boxes',
        'env_boxes': [(-3.0, 3.0, 0.0, 0.2, -3.0, 0.05, 'wall'), (-3.0, 3.0, -3.0, 0.2, 0.0, 0.05, 'ceiling')],
        'ao_dist': 0.3,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'light_below': True, 'views': [{'az': -30, 'el': -12}, {'az': 20, 'el': -25, 'zoom': 1.8}]},
    }
