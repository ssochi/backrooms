"""
plank_snap - the same scaffold board as `plank` (2.40 x 0.225 x 0.038 m, same seed, bands,
splits and wear), broken in the middle into two nodes that meet at a jagged, splintered
break: long splinters peeled off the underside (the tension side), shorter torn fibres and
crushed wood on the top, a hairline gap (1.6 mm along X) so the crack shows faintly. The
break faces are fresh pale wood (`plank_break`, own fibre texture, no AO: they only show
once the halves come apart).

Origin: centre of the underside (as plank). Long axis X.
Nodes (both at rotation 0 line up as one straight board):
  plank_a   x -1.20 .. ~0 (splinters reach to +0.16); origin = its OUTER end on the
            underside, glTF translation (-1.20, 0, 0); rotation.z < 0 drops its broken end
  plank_b   x ~0 .. +1.20; origin (+1.20, 0, 0); rotation.z > 0 drops its broken end
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

GAP = 0.0016
Y0, Y1, NY = -0.135, 0.135, 22
Z0, Z1, NZ = -0.012, 0.056, 8


def fracture_field(seed=11):
    """x = F(y, z) on a grid: a wavy, slanted break line with zig-zag spikes, larger toward
    the underside, and a few long splinters"""
    rng = random.Random(seed)
    F = []
    for i in range(NY + 1):
        y = Y0 + (Y1 - Y0) * i / NY
        row = []
        for j in range(NZ + 1):
            z = Z0 + (Z1 - Z0) * j / NZ
            depth = 1.0 - min(1.0, max(0.0, z / A.BOARD_T))          # 1 at the underside
            base = 0.03 * math.sin(y * 21.0 + 0.6) + 0.025 * (y / 0.1125)
            amp = 0.010 + 0.045 * depth ** 1.5
            v = rng.uniform(-1.0, 1.0) * amp
            if rng.random() < 0.10 + 0.18 * depth:
                v += rng.choice((-1, 1)) * rng.uniform(0.05, 0.10 + 0.08 * depth)
            row.append(base + v)
        F.append(row)
    return F


def cutter(F, dx, mat, x_far=-3.0):
    """closed volume x < F(y, z) + dx (the -X side of the break), for booleans"""
    bm = bmesh.new()
    g = [[bm.verts.new((F[i][j] + dx, Y0 + (Y1 - Y0) * i / NY, Z0 + (Z1 - Z0) * j / NZ)) for j in range(NZ + 1)]
         for i in range(NY + 1)]
    for i in range(NY):
        for j in range(NZ):
            a, b, c, d = g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]
            bm.faces.new((a, b, c))
            bm.faces.new((a, c, d))
    ring = [g[i][0] for i in range(NY + 1)] + [g[NY][j] for j in range(1, NZ + 1)] + \
           [g[i][NZ] for i in range(NY - 1, -1, -1)] + [g[0][j] for j in range(NZ - 1, 0, -1)]
    far = [bm.verts.new((x_far, v.co.y, v.co.z)) for v in ring]
    n = len(ring)
    for k in range(n):
        bm.faces.new((ring[k], ring[(k + 1) % n], far[(k + 1) % n], far[k]))
    bm.faces.new(far)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm('fracture', bm, mat)
    return ob


def build():
    wood, band = A.board_materials()
    brk_img = A.fibre_texture('plank_fibre', os.path.join(L.WORK, 'plank_fibre.jpg'))
    brk = LC.tex_material('plank_break', brk_img, rough=0.85)
    F = fracture_field()
    halves = []
    for side in (-1, 1):
        b, bands = A.board_parts(wood, band, seed=3)
        cut = cutter(F, -GAP / 2 if side < 0 else GAP / 2, brk)
        A.boolean(b, cut, 'INTERSECT' if side < 0 else 'DIFFERENCE', transfer=True, sharp=40.0)
        bpy.data.objects.remove(cut, do_unlink=True)
        keep = [o for o in bands if (sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)) * side > 0]
        for o in bands:
            if o not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
        name = 'plank_a' if side < 0 else 'plank_b'
        ob = L.join([b] + keep, name, origin=(side * A.BOARD_L / 2, 0.0, 0.0))
        # fibre texture on the break: streaks along the grain (X)
        A.uv_by_material(ob, 'plank_break', lambda co: (co.x / 0.09, (co.y * 0.6 + co.z) / 0.03))
        halves.append(ob)
    return {
        'objects': halves,
        'keep_uv': ('plank_break',),
        'env': 'boxes',
        'env_boxes': A.PIT_ENV,
        'ao_dist': 0.08,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -25, 'el': 30},
                              {'az': -20, 'el': 50, 'zoom': 5.0, 'target': (0.0, 0.0, 0.03)},
                              {'az': -30, 'el': 14, 'zoom': 1.6, 'target': (0.0, 0.0, -0.25),
                               'pose': {'plank_a': ('Y', 22), 'plank_b': ('Y', -22)}},
                              {'az': -70, 'el': -8, 'zoom': 4.0, 'target': (0.0, 0.0, -0.35),
                               'pose': {'plank_a': ('Y', 22), 'plank_b': ('Y', -22)}}]},
    }
