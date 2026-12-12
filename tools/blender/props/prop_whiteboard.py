"""
whiteboard - a wall-mounted office whiteboard, 1.80 x 1.20 m: off-white melamine writing
surface in a thin satin-aluminium frame with grey plastic corner pieces, an aluminium marker
tray along the bottom with three markers (black, red, blue) and a felt eraser in it.

The writing surface is the material `board` (no AO): UV 0..1 across the visible white area
(1.756 x 1.156 m), u to the right and v UP AS THREE.JS SEES IT (TEXCOORD_0 v = 1 at the top,
so a CanvasTexture with the default flipY = true lands upright). Its own albedo (`board_ghost`
from props_lib_a4.py, 1024 x 675) is plain off-white with faint ghosts of old wiped writing;
the game can swap the material or its map freely.

Origin: on the wall surface (Blender y = 0 = glTF z = 0), bottom centre of the frame; the
board stands out toward -Y (glTF +Z). The tray hangs 3 cm below the frame and stands 8 cm
out. Mounting height is the game's choice (a 0.9 m frame bottom puts the top at 2.1 m).
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC
import props_lib_house as LH

W, H = 1.80, 1.20
FW = 0.018                     # frame face width (outer edge to the lip)
IW, IH = W / 2 - FW, H / 2 - FW        # inner half extents of the frame (s = 0)
LIP = 0.004                    # frame lip over the surface
VX0, VX1 = -(IW - LIP), IW - LIP       # visible white area
VZ0, VZ1 = FW + LIP, H - FW - LIP
YS = -0.0155                   # writing surface plane
# frame section (s outward from the inner rectangle, t out from the wall)
FRAME = [(FW, 0.0), (FW, 0.019), (FW - 0.002, 0.0215), (FW - 0.006, 0.0225), (0.0, 0.0205), (-LIP + 0.001, 0.0195),
         (-LIP, 0.0182), (-LIP, 0.0158)]
TRAY_X = 0.62                  # half length of the tray


def marker(x, color_mat, body_mat, rot=0.0, roll=0.0):
    """a whiteboard marker lying along X centred at x in the tray (cap to +X)"""
    q = []
    r = 0.0092
    q.append(L.cylinder(r, 0.098, (0, 0, 0), rot=(0, 90, 0), mat=body_mat, segs=12, bev=0.0012))
    q.append(L.cylinder(r * 0.92, 0.006, (-0.0515, 0, 0), rot=(0, 90, 0), mat=color_mat, segs=12, bev=0.001))
    q.append(L.cylinder(r * 1.12, 0.034, (0.064, 0, 0), rot=(0, 90, 0), mat=color_mat, segs=12, bev=0.002))
    # pocket clip on the cap
    q.append(L.box((0.026, 0.004, 0.003), (0.066, 0, r * 1.12 + 0.0012), color_mat, bev=0.0008, seg=1))
    for o in q:
        L.apply_mods(o)
        L.bake_xform(o)
        L.place(o, (x, -0.040, -0.0215 + 0.0103 + 0.0003), (roll, 0, rot))
        L.bake_xform(o)
    return q


def build():
    ghost = A.art('board_ghost', 'board_ghost.jpg')
    board = LC.tex_material('board', ghost, rough=0.18)
    alu = L.material('wb_frame', '#b8bab8', rough=0.32, metal=0.9)

    def smudge(nb, pos):
        # marker-grey finger smudges along the bottom rail and in the tray
        x, y, z = nb.xyz(pos)
        low = nb.remap(z, 0.03, -0.01)
        n = nb.remap(nb.noise(pos, scale=30.0, detail=4.0), 0.45, 0.7)
        return nb.mul(nb.mul(low, n), 0.6)
    L.wear(alu, mottle=0.25, mottle_scale=20.0, grime='#4c4b45', cav_dist=0.01, cav_amt=0.6, speckle=0.35,
           streak=0.1, extra=[(smudge, '#5c5d60'), A.dust(0.6, scale=20.0, col='#a29d92')])
    corner = A.plastic('wb_corner', '#5d5f60', rough=0.45, grime='#2c2c2a', cav_amt=0.6, dust_amt=0.6)
    back = L.material('wb_back', '#6c6a64', rough=0.8)
    body = A.plastic('marker_body', '#cfcfca', rough=0.35, grime='#77736a', mottle=0.15, cav_amt=0.6,
                     speckle=0.3, dust_amt=0.3,
                     extra=[(lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=120.0, detail=3.0), 0.55, 0.75),
                                                     0.6), '#7a7a80')])
    caps = {}
    for name, col in (('marker_black', '#1d1d1f'), ('marker_red', '#a3201b'), ('marker_blue', '#1f3f8f')):
        caps[name] = A.plastic(name, col, rough=0.35, grime='#101010', mottle=0.12, cav_amt=0.5, speckle=0.2,
                               dust_amt=0.25)
    felt = L.material('eraser_felt', '#8a8a86', rough=0.95)

    def ink(nb, pos):
        n = nb.remap(nb.noise(pos, scale=60.0, detail=4.0, rough=0.7), 0.4, 0.75)
        down = nb.remap(nb.xyz(nb.geom('Normal'))[2], -0.5, -0.9)
        return nb.add(nb.mul(nb.mul(n, down), 0.85), nb.mul(n, 0.25))
    L.wear(felt, mottle=0.2, mottle_scale=40.0, grime='#3a3a40', cav_dist=0.006, cav_amt=0.5, speckle=0.4,
           extra=[(ink, '#2e3038')])
    ehandle = A.plastic('eraser_back', '#2a2a2c', rough=0.5, grime='#151515', cav_amt=0.5, dust_amt=0.4)

    p = []
    # ------------------------------------------------------------- frame, backing panel, surface
    fr = LH.frame_mould(2 * IW, 2 * IH, FRAME, cx=0.0, cz=H / 2, y0=0.0, mat=alu, name='frame')
    p.append(fr)
    p.append(L.lowres(L.box_mm(-IW - 0.004, IW + 0.004, -0.010, -0.0015, FW - 0.004, H - FW + 0.004, back, bev=0.0),
                      0.1))
    surf = L.grid_plane(VX1 - VX0, VZ1 - VZ0, 1, 1, loc=(0.0, YS, (VZ0 + VZ1) / 2), rot=(90, 0, 0), mat=board)
    p.append(surf)
    for sx in (-1, 1):
        for zc in (0.0, H):
            cz = 0.017 if zc == 0.0 else H - 0.017
            cp = L.box((0.036, 0.026, 0.036), (sx * (W / 2 - 0.017), -0.0125, cz), corner, bev=0.006, seg=2)
            p.append(cp)
    # ------------------------------------------------------------- marker tray (aluminium channel)
    prof = [(0.0, -0.030), (0.0, 0.006), (-0.006, 0.006), (-0.006, -0.0185), (-0.010, -0.0215), (-0.066, -0.0215),
            (-0.070, -0.0185), (-0.070, -0.004), (-0.074, -0.004), (-0.077, -0.008), (-0.077, -0.024),
            (-0.072, -0.030)]
    p.append(L.prism_x(prof, -TRAY_X, TRAY_X, alu, bev=0.0012, seg=1))
    for sx in (-1, 1):
        endc = [(y, z) for (y, z) in prof]
        ec = L.prism_x(endc, sx * TRAY_X - 0.003, sx * TRAY_X + 0.003, corner, bev=0.001, seg=1)
        p.append(ec)
    # three markers and the eraser in the tray
    p += marker(-0.42, caps['marker_black'], body, rot=2.0)
    p += marker(-0.27, caps['marker_red'], body, rot=-3.0, roll=40.0)
    p += marker(-0.155, caps['marker_blue'], body, rot=5.0, roll=-25.0)
    er = []
    er.append(L.box((0.128, 0.050, 0.010), (0, 0, 0.005), felt, bev=0.002, seg=1))
    hb = L.box_sub((0.128, 0.050, 0.022), (4, 2, 1), ehandle)
    L.deform(hb, lambda v: Vector((v.x, v.y * (1 - 0.18 * (v.z + 0.011) / 0.022), v.z)))
    L.bevel(hb, 0.007, 2, angle=30)
    L.place(hb, (0, 0, 0.010 + 0.011))
    er.append(hb)
    for o in er:
        L.apply_mods(o)
        L.bake_xform(o)
        L.place(o, (0.20, -0.038, -0.0215 + 0.0003), (0, 0, -2.0))
        L.bake_xform(o)
    p += er
    ob = L.join(p, 'whiteboard')
    # board UVs: u 0..1 to the right; Blender v = 1 at the bottom so that the exported
    # TEXCOORD_0 (v' = 1 - v) runs 0 at the bottom to 1 at the top (three.js "v up")
    A.uv_by_material(ob, 'board', lambda co: ((co.x - VX0) / (VX1 - VX0), 1.0 - (co.z - VZ0) / (VZ1 - VZ0)))
    return {
        'objects': [ob],
        'keep_uv': ('board',),
        'env': 'wall',
        'ao_dist': 0.15,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'floor_z': -0.9,
                    'views': [{'az': -25, 'el': 8},
                              {'az': -20, 'el': 30, 'zoom': 4.0, 'target': (-0.15, -0.04, 0.0)},
                              {'az': -10, 'el': 5, 'zoom': 1.8, 'target': (-0.3, 0.0, 0.6)}]},
    }
