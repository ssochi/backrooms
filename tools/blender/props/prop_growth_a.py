"""
growth_a - "black growth" filling a 90-degree inside corner (about 1.2 W x 0.5 D x 1.6 H):
the same glossy black-brown tar / fungus / root-mat mass as growth_b, bulbous and knobbed
in the corner at the floor, climbing the corner to ~1.6 m, spreading as a thinning mat
with root ridges along the back wall (to x ~1.2) and a little along the side wall and the
floor in front, tendrils creeping on all three surfaces. Faces lying on the walls / floor
are dropped (nothing to z-fight).

Origin: floor, in the corner. Blender: back wall = plane y = 0 (wall at y > 0), side wall =
plane x = 0 (wall at x < 0), floor z = 0; the mass is in x >= 0, y <= 0. glTF / three.js:
the back wall is the plane z = 0 behind it (the prop faces +Z like every prop), the side
wall is the plane x = 0 on its left; it spreads along +X (1.2 m) and +Z (0.5 m) from the
corner. Place it in a corner whose walls run along the prop's +X and +Z axes.
"""
import math
import random

from mathutils import Matrix, Quaternion, Vector

import props_lib as L
import props_lib_house as LH

PLANES = [('z', 0.0, 1), ('y', 0.0, -1), ('x', 0.0, 1)]


def elements(rng):
    E = []
    E.append(('ELLIPSOID', Vector((0.04, -0.04, 0.0)), 0.78, (1.0, 1.0, 0.95), None))
    E.append(('ELLIPSOID', Vector((0.30, -0.02, 0.08)), 0.52, (1.0, 0.7, 0.9), None))
    # column climbing the corner, thinning upward
    for k, (z, r) in enumerate(((0.35, 0.58), (0.58, 0.50), (0.80, 0.44), (1.02, 0.40), (1.20, 0.34), (1.34, 0.29),
                                (1.45, 0.24))):
        E.append(('BALL', Vector((0.03 + rng.uniform(0, 0.03), -0.03 - rng.uniform(0, 0.03), z)), r, None, None))
    # mat on the back wall (flattened against it), denser toward the corner
    for k in range(34):
        x = 0.12 + (rng.random() ** 1.4) * 0.98
        zmax = 1.4 * (1.0 - 0.75 * (x / 1.15))
        z = rng.uniform(0.02, max(0.1, zmax))
        q = Quaternion((0, 1, 0), rng.uniform(0, math.pi))
        E.append(('ELLIPSOID', Vector((x, 0.0, z)), rng.uniform(0.16, 0.32),
                  (1.0, rng.uniform(0.18, 0.32), rng.uniform(0.5, 0.9)), q))
    # a little on the side wall and the floor in front
    for k in range(10):
        y = -rng.uniform(0.12, 0.42)
        z = rng.uniform(0.02, 0.9 * (1 + y))
        E.append(('ELLIPSOID', Vector((0.0, y, z)), rng.uniform(0.15, 0.26), (0.22, 1.0, 0.8), None))
    for k in range(10):
        x, y = rng.uniform(0.08, 0.7), -rng.uniform(0.1, 0.42)
        E.append(('ELLIPSOID', Vector((x, y, 0.0)), rng.uniform(0.15, 0.28), (1.0, 0.8, 0.2),
                  Quaternion((0, 0, 1), rng.uniform(0, math.pi))))
    # knobs round the base and up the column
    for k in range(16):
        a = rng.uniform(-0.1, math.pi / 2 + 0.1)
        rr = rng.uniform(0.25, 0.42)
        z = rng.uniform(0.05, 0.9)
        x, y = math.cos(a) * rr * (1 - z / 1.6), -math.sin(a) * rr * (1 - z / 1.6)
        E.append(('BALL', Vector((x + 0.03, y - 0.03, z)), rng.uniform(0.07, 0.14), None, None))
    # root ridges climbing the back wall
    for k in range(12):
        x = rng.uniform(0.15, 0.95)
        z = rng.uniform(0.1, 1.1 * (1 - x / 1.3))
        q = Quaternion((0, 1, 0), math.radians(rng.uniform(40, 140)))
        E.append(('CAPSULE', Vector((x, -0.01, z)), rng.uniform(0.06, 0.09), (rng.uniform(0.10, 0.22), 1.0, 1.0), q))
    return E


def build():
    rng = random.Random(17)
    mat = LH.growth_material('growth')
    mass = LH.growth_mesh(elements(rng), PLANES, seed=5.0, mb_res=0.024, voxel=0.013, disp=0.032, crack=0.016,
                          tris=2700, mat=mat, name='growth_a')
    p = [mass]
    # roots creeping out from under the edge of the mass: back wall (out along +X / up),
    # side wall (out along -Y / up), floor (out from the corner)
    tree = LH.mass_bvh(mass)
    for k in range(6):
        a = math.radians(12 + k * 13 + rng.uniform(-4, 4))          # out through the mat's sloping top edge
        d = Vector((math.cos(a), 0.0, math.sin(a)))
        hd = Matrix.Rotation(math.radians(rng.uniform(-20, 20)), 3, 'Y') @ d
        st, reach = LH.edge_point(tree, 'y', -1, 0.0, (0.05, 0.0, 0.08), d, inset=0.05)
        p += LH.tendril(st, hd, 'y', -1, rng.uniform(0.24, 0.42), 0.014, 0.0045, rng, mat=mat, steps=8, wander=1.3,
                        branches=1 if k % 2 == 0 else 0, min_ok=lambda q: 0.03 < q.z < 1.55 and 0.03 < q.x < 1.22)
    for k in range(3):
        a = math.radians(25 + k * 20 + rng.uniform(-5, 5))
        d = Vector((0.0, -math.cos(a), math.sin(a)))
        hd = Matrix.Rotation(math.radians(rng.uniform(-15, 15)), 3, 'X') @ d
        st, reach = LH.edge_point(tree, 'x', 1, 0.0, (0.0, -0.05, 0.08), d, inset=0.05)
        p += LH.tendril(st, hd, 'x', 1, rng.uniform(0.16, 0.26), 0.013, 0.0045, rng, mat=mat, steps=7, wander=1.3,
                        min_ok=lambda q: 0.03 < q.z < 1.5 and -0.52 < q.y < -0.03)
    for k in range(4):
        a = 0.25 + k * 0.36 + rng.uniform(-0.1, 0.1)
        hd = Vector((math.cos(a), -math.sin(a), 0.0))
        st, reach = LH.edge_point(tree, 'z', 1, 0.0, (0.03, -0.03, 0.0), hd, inset=0.05)
        p += LH.tendril(st, hd, 'z', 1, rng.uniform(0.18, 0.30), 0.015, 0.0045, rng, mat=mat, steps=7, wander=1.3,
                        branches=1 if k == 1 else 0, min_ok=lambda q: 0.03 < q.x < 1.22 and -0.52 < q.y < -0.03)
    ob = L.join(p, 'growth_a')
    return {
        'objects': [ob],
        'env': 'boxes',
        'env_boxes': [(-0.2, 4.0, 0.0, 0.2, -0.05, 3.0, 'wall'), (-0.2, 0.0, -4.0, 0.2, -0.05, 3.0, 'wall'),
                      (-0.2, 4.0, -4.0, 0.2, -0.05, 0.0, 'floor')],
        'ao_dist': 0.3,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': 38, 'el': 16}, {'az': 25, 'el': 8, 'zoom': 2.4, 'target': (0.2, -0.15, 0.45)}]},
    }
