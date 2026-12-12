"""
sign_closing - a wooden A-frame pavement / showroom sign (0.62 x 0.50 x 1.22 m): two
painted (dark green) frames with hardboard panels, a hand-hole in the top rails,
two butt hinges at the apex, steel stays on the sides, rubber feet. A "CLOSING DOWN"
poster (Halvorsen Home Furnishings, drawn by poster_closing.py) is stuck on each face
with masking tape at the corners.

Origin: floor, centre between the feet. Front faces -Y (the back face carries the
same poster).
Materials of note:
  poster  the paper poster, UV 0..1 across each poster face (0.50 x 0.707 m),
          own baseColor texture, no AO (the game may swap the texture)
"""
import math
import os
import subprocess

import bpy
from mathutils import Matrix

import props_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
W = 0.62                       # outer width
H = 1.20                       # frame height (hinge knuckles a little higher)
DEPTH = 0.50                   # foot to foot
T = 0.022                      # frame thickness
TH = math.atan((DEPTH / 2 - T * 0.99) / H)    # lean of each panel from vertical
LS = H / math.cos(TH)          # frame length along the slant
PW, PH = 0.50, 0.50 * 1.4142   # poster


def poster_material(name='poster', rough=0.72):
    """paper poster material with the CLOSING DOWN artwork (drawn by poster_closing.py
    with the system python3 + Pillow) as its base colour"""
    path = os.path.join(L.WORK, 'poster_closing.jpg')
    subprocess.run(['python3', '-I', os.path.join(HERE, 'poster_closing.py'), path], check=True)
    m = L.material(name, '#f2d33a', rough=rough)
    img = bpy.data.images.load(path, check_existing=False)
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.links.new(t.outputs['Color'], L.bsdf(m).inputs['Base Color'])
    return m


def panel(paint, board, poster, tape, metal, rubber):
    """one frame in local coordinates: front face in the plane y = 0 (faces -Y), body
    toward +Y, bottom at z = 0, top at z = LS"""
    p = []
    hw = W / 2
    sw = 0.045                                     # stile width
    for s in (-1, 1):
        x0, x1 = sorted((s * hw, s * (hw - sw)))
        p.append(L.box_mm(x0, x1, 0.0, T, 0.0, LS, paint, bev=0.003, seg=1))
        # rubber foot pad under the stile
        p.append(L.box_mm(x0 + 0.004, x1 - 0.004, 0.002, T - 0.002, -0.006, 0.0005, rubber, bev=0.0))
    ix = hw - sw
    # top rail with a hand-hole slot (0.13 x 0.032)
    p.append(L.box_mm(-ix, ix, 0.0, T, LS - 0.105, LS - 0.068, paint, bev=0.003, seg=1))
    p.append(L.box_mm(-ix, ix, 0.0, T, LS - 0.036, LS, paint, bev=0.003, seg=1))
    for s in (-1, 1):
        x0, x1 = sorted((s * ix, s * 0.065))
        p.append(L.box_mm(x0, x1, 0.0, T, LS - 0.068, LS - 0.036, paint, bev=0.002, seg=1))
    # bottom rail, raised so the stiles act as feet
    p.append(L.box_mm(-ix, ix, 0.0, T, 0.035, 0.105, paint, bev=0.003, seg=1))
    # hardboard panel, recessed 6 mm behind the frame face
    p.append(L.box_mm(-ix, ix, 0.006, 0.012, 0.105, LS - 0.105, board, bev=0.0))
    # poster on the panel (UV 0..1, text upright from the front)
    zt = LS - 0.128
    sh = L.grid_plane(PW, PH, 1, 1, mat=poster)
    L.set_uv_planar(sh)
    L.place(sh, (0.0, 0.0055, zt - PH / 2), (90, 0, 0))
    p.append(sh)
    # masking tape over the four corners
    for (x, z, a) in ((-PW / 2, zt, 45), (PW / 2, zt, -45), (-PW / 2, zt - PH, -45), (PW / 2, zt - PH, 45)):
        p.append(L.box((0.065, 0.0006, 0.022), (x, 0.0049, z), tape, bev=0.0, rot=(0, a, 0)))
    # butt hinge leaves on the top rail (front panel only carries half of each hinge)
    for x in (-0.19, 0.19):
        p.append(L.box_mm(x - 0.035, x + 0.035, T - 0.0005, T + 0.0015, LS - 0.05, LS + 0.004, metal, bev=0.0))
    return p


def build():
    paint = L.material('sign_paint', '#26392b', rough=0.5)
    board = L.material('sign_board', '#22301f', rough=0.6)
    metal = L.material('sign_metal', '#9a9a94', rough=0.4, metal=1.0)
    rubber = L.material('sign_rubber', '#141413', rough=0.85)
    tape = L.material('sign_tape', '#d9cfa8', rough=0.6)
    poster = poster_material()
    L.wear(paint, mottle=0.12, mottle_scale=6.0, grime='#151a14', cav_dist=0.02, cav_amt=0.45, floor_h=0.25,
           floor_amt=0.5, chip='#8b7356', chip_edge=0.004, chip_amt=1.0, chip_scale=30.0, chip_thresh=0.5,
           speckle=0.25, streak=0.15)
    L.wear(board, mottle=0.15, mottle_scale=5.0, grime='#141812', cav_dist=0.03, cav_amt=0.5, floor_h=0.3,
           floor_amt=0.45, speckle=0.3, streak=0.2)
    L.wear(metal, mottle=0.25, mottle_scale=30.0, grime='#4a463e', cav_dist=0.01, cav_amt=0.5, speckle=0.3)
    L.wear(tape, mottle=0.3, mottle_scale=50.0, grime='#8f7a4d', cav_amt=0.2, speckle=0.2)

    parts = []
    for side in (0, 1):
        q = panel(paint, board, poster, tape, metal, rubber)
        M = (Matrix.Rotation(math.pi * side, 4, 'Z') @ Matrix.Translation((0, -DEPTH / 2, 0)) @
             Matrix.Rotation(-TH, 4, 'X'))
        for o in q:
            o.matrix_world = M @ o.matrix_world
        parts += q
    # hinge knuckles at the apex
    for x in (-0.19, 0.19):
        parts.append(L.cylinder(0.0055, 0.07, (x, 0.0, H + 0.002), rot=(0, 90, 0), mat=metal, segs=8))
    # side stays (flat steel strips with a centre rivet) between the stiles
    zs = 0.42
    yf = -DEPTH / 2 + zs * math.tan(TH) + T / math.cos(TH)
    for s in (-1, 1):
        x = s * (W / 2 - 0.03)
        parts.append(L.box_mm(x - 0.0015, x + 0.0015, yf, -yf, zs - 0.009, zs + 0.009, metal, bev=0.0))
        parts.append(L.cylinder(0.005, 0.006, (x, 0.0, zs), rot=(0, 90, 0), mat=metal, segs=8))
    ob = L.join(parts, 'sign_closing')
    # the square-cut stile ends (and their pads) dip below z = 0 once the frames lean: stand it on them
    zmin = min(v.co.z for v in ob.data.vertices)
    ob.data.transform(Matrix.Translation((0.0, 0.0, -zmin)))
    return {
        'objects': [ob],
        'keep_uv': ('poster',),
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -28, 'el': 12}, {'az': 70, 'el': 10},
                              {'az': -10, 'el': 8, 'zoom': 1.8, 'target': (0.0, -0.2, 0.78)}]},
    }
