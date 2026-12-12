"""
price_tag - a manila card price tag (5 x 8 cm, top corners clipped, paper
reinforcement ring round the hole) hanging on a loop of cotton string. Front: the
store's printed name and "PRICE", the old price $249 struck through in ballpoint and
the closing-down price $99 in red marker (drawn by price_tag_art.py); back: plain card.

Origin: top of the string (the point it hangs from); the tag hangs below, its top
edge 0.105 m down, turned a little (15 deg) to the right. Front faces -Y.
Materials of note:
  price_tag  the printed / handwritten front, UV 0..1 across the card, own texture, no AO
"""
import math
import os
import subprocess

import bmesh
import bpy
from mathutils import Matrix, Vector

import props_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
TW, TH = 0.050, 0.080          # card
CLIP = 0.009                   # clipped top corners
HOLE_D = 0.009                 # hole centre below the card top
HOLE_R, RING_R = 0.0027, 0.0063
STR_R = 0.0006
DROP = 0.105                   # string top -> card top
YAW, TILT = -15.0, 4.0


def outline():
    """card outline in (x, z), hole centre at the origin, CCW seen from the front (-Y)"""
    t = HOLE_D
    b = t - TH
    hw = TW / 2
    return [(hw, b), (hw, t - CLIP), (hw - CLIP, t), (-hw + CLIP, t), (-hw, t - CLIP), (-hw, b)]


def flat_poly(pts_xz, y, mat, name='poly', flip=False):
    """single n-gon in the plane y (normal -Y, or +Y when flip)"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for (x, z) in pts_xz]
    f = bm.faces.new(vs)
    bm.normal_update()
    if (f.normal.y > 0) != flip:
        f.normal_flip()
    return L.obj_from_bm(name, bm, mat)


def tag_art(path):
    subprocess.run(['python3', '-I', os.path.join(HERE, 'price_tag_art.py'), path], check=True)
    return bpy.data.images.load(path, check_existing=False)


def build():
    art = L.material('price_tag', '#d6be8c', rough=0.85)
    card = L.material('tag_card', '#d6be8c', rough=0.85)
    ring = L.material('tag_ring', '#ece8dc', rough=0.7)
    hole = L.material('tag_hole', '#151311', rough=0.9)
    string = L.material('tag_string', '#e2dccb', rough=0.9)
    L.wear(card, mottle=0.2, mottle_scale=200.0, grime='#8c7650', cav_dist=0.003, cav_amt=0.3, speckle=0.2)
    L.wear(string, mottle=0.2, mottle_scale=300.0, grime='#9a9282', cav_dist=0.002, cav_amt=0.3)
    nt = art.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = tag_art(os.path.join(L.WORK, 'price_tag_art.jpg'))
    nt.links.new(t.outputs['Color'], L.bsdf(art).inputs['Base Color'])

    ol = outline()
    q = []
    body = L.prism([(x, z) for (x, z) in ol], 0.00036, card, rot=(90, 0, 0), name='card')   # XY outline -> XZ
    q.append(body)
    front = flat_poly(ol, -0.00024, art, 'front')
    L.set_uv_planar(front, u_axis=(1, 0, 0), v_axis=(0, 0, 1))
    q.append(front)
    for side in (-1, 1):
        y = side * 0.00034
        circ = [(RING_R * math.cos(2 * math.pi * k / 16), RING_R * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        inner = [(HOLE_R * math.cos(2 * math.pi * k / 16), HOLE_R * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        r = L.ring_prism(circ, inner, 0.0, 0.00008, ring, name='ring')
        L.place(r, (0, y, 0), (90 * side, 0, 0))
        q.append(r)
        hd = flat_poly([(HOLE_R * math.cos(2 * math.pi * k / 12), HOLE_R * math.sin(2 * math.pi * k / 12))
                        for k in range(12)], side * 0.0003, hole, 'hole', flip=side > 0)
        q.append(hd)
    # hang the tag: hole centre below the string top, turned and tilted a little
    zc = -(DROP + HOLE_D)
    M = Matrix.Translation((0, 0, zc)) @ Matrix.Rotation(math.radians(YAW), 4, 'Z') @ \
        Matrix.Rotation(math.radians(TILT), 4, 'X')
    for o in q:
        o.matrix_world = M @ o.matrix_world
    # string loop: knot just under the top, two strands down to the hole, through it
    top = Vector((0, 0, -0.0035))
    zt = HOLE_R - STR_R * 1.2
    a, b = M @ Vector((0.0, -0.0013, zt + 0.0006)), M @ Vector((0.0, 0.0013, zt + 0.0006))
    lo1, lo2 = M @ Vector((0.0, -0.0004, zt)), M @ Vector((0.0, 0.0004, zt))
    loop = [top + Vector((0.0008, -0.0006, 0)), top + (a - top) * 0.5 + Vector((0.0006, -0.0003, 0)), a, lo1, lo2, b,
            top + (b - top) * 0.5 + Vector((-0.0006, 0.0003, 0)), top + Vector((-0.0008, 0.0006, 0))]
    p = list(q)
    p.append(L.sweep(loop, STR_R, sides=5, mat=string, fillet=0.004, fillet_segs=2, caps=True))
    # knot + the loop it is tied round (origin = top of that little loop) + two cut tails
    p.append(L.cylinder(0.0016, 0.0028, (0, 0, -0.0032), mat=string, segs=8, bev=0.0008, bseg=1))
    p.append(L.torus(0.0022, STR_R, segs=10, sides=4, mat=string, loc=(0, 0, -0.0022), rot=(90, 0, 20)))
    for d in ((0.006, -0.002, -0.009), (-0.004, 0.003, -0.010)):
        p.append(L.rod((0, 0, -0.004), d, STR_R * 0.9, string, segs=4))
    ob = L.join(p, 'price_tag')
    return {
        'objects': [ob],
        'keep_uv': ('price_tag',),
        'env': 'none',
        'ao_dist': 0.005,
        'ao_size': 256,
        'albedo_size': 256,
        'preview': {'world': 0.5,
                    'views': [{'az': -5, 'el': 5}, {'az': 160, 'el': 10},
                              {'az': -10, 'el': 0, 'zoom': 2.0, 'target': (0, 0, -0.145)}]},
    }
