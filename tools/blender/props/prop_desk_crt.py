"""
desk_crt - beige 1990s steel office desk (1.40 x 0.75 x 0.74 m; laminate top with a
dark vinyl edge band, right pedestal with two box drawers + a file drawer, left
panel leg, modesty panel) with a 14" beige CRT monitor on a tilt-swivel base,
keyboard, mouse, a few typed papers and a coffee mug.

Origin: floor, centred under the desk. Front (knee space / user side) faces -Y.
Materials of note:
  screen  CRT glass, UV 0..1 across the visible screen (game can show an image)
  paper   sheets with typed text (own 0..1 UVs per sheet)
"""
import math
import os

import numpy as np

import props_lib as L

TOP = 0.740
MX, MY = -0.08, -0.035      # monitor centre x, bezel front y


def paper_texture(path, w=320, h=414, seed=3):
    rng = np.random.default_rng(seed)
    img = np.ones((h, w, 3), np.float32) * np.array(L.hexlin('#ecebe4'))[None, None]
    ink = np.array(L.hexlin('#3b3d44'))
    mx0, mx1 = int(w * 0.12), int(w * 0.88)
    y = int(h * 0.09)
    lh = max(3, int(h * 0.022))
    # heading
    img[y:y + lh + 1, mx0:mx0 + int(w * 0.35)] = img[y:y + lh + 1, mx0:mx0 + int(w * 0.35)] * 0.4 + ink * 0.6
    y += int(lh * 3.0)
    while y < h * 0.9:
        if rng.random() < 0.12:
            y += lh * 2
            continue
        x = mx0 + (int(w * 0.05) if rng.random() < 0.15 else 0)
        end = mx1 - (int(rng.random() * w * 0.4) if rng.random() < 0.2 else 0)
        while x < end:
            wl = int(rng.integers(int(w * 0.02), int(w * 0.09)))
            x1 = min(x + wl, end)
            img[y:y + lh - 1, x:x1] = img[y:y + lh - 1, x:x1] * 0.55 + ink * 0.45
            x = x1 + int(w * 0.015)
        y += int(lh * 1.9)
    # faint coffee ring on one corner
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - w * 0.8, yy - h * 0.78)
    ring = np.exp(-((r - w * 0.13) / (w * 0.006)) ** 2) * 0.35
    img = img * (1 - ring[..., None]) + np.array(L.hexlin('#8a6a46'))[None, None] * ring[..., None]
    srgb = np.where(img <= 0.0031308, img * 12.92, 1.055 * np.power(img, 1 / 2.4) - 0.055)
    return L.image_from_array('paper_text', srgb[::-1], path)


def build():
    body = L.material('desk_body', '#bcb093', rough=0.5)
    top = L.material('desk_top', '#cdbf9c', rough=0.55)
    edgeb = L.material('desk_edge', '#463b30', rough=0.45)
    metal = L.material('desk_pull', '#b4b2ab', rough=0.3, metal=1.0)
    black = L.material('desk_black', '#171716', rough=0.6)
    plastic = L.material('crt_plastic', '#c8bc9d', rough=0.45)
    screen = L.material('screen', '#1e2421', rough=0.12)
    led = L.material('crt_led', '#2f7a2c', rough=0.3)
    keys = L.material('keyboard_keys', '#d8d1bd', rough=0.5)
    paper = L.material('paper', '#ecebe4', rough=0.8)
    mug = L.material('mug', '#e6e1d6', rough=0.22)
    coffee = L.material('coffee', '#24140a', rough=0.08)

    L.wear(body, mottle=0.10, mottle_scale=3.0, grime='#57503f', cav_dist=0.04, cav_amt=0.45, floor_h=0.25,
           floor_amt=0.45, chip='#7c7462', chip_edge=0.003, chip_amt=0.7, chip_thresh=0.62, speckle=0.3)
    L.wear(top, mottle=0.12, mottle_scale=2.0, grime='#6a5e47', cav_dist=0.05, cav_amt=0.35, speckle=0.25,
           streak=0.0)
    L.wear(plastic, mottle=0.14, mottle_scale=6.0, grime='#7d725b', cav_dist=0.02, cav_amt=0.5, speckle=0.25,
           chip=None)

    # keyboard keycaps: brick-texture grid in world XY, a darker function-key row
    nb = L.NB(keys)
    pos = nb.geom('Position')
    br = nb.new('ShaderNodeTexBrick', offset=0.5, offset_frequency=2, squash=1.0, squash_frequency=1)
    nb._in(br.inputs['Vector'], pos)
    br.inputs['Color1'].default_value = L.col4('#dbd4c1')
    br.inputs['Color2'].default_value = L.col4('#cfc7b2')
    br.inputs['Mortar'].default_value = L.col4('#4b463d')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.0032
    br.inputs['Mortar Smooth'].default_value = 0.3
    br.inputs['Brick Width'].default_value = 0.0190
    br.inputs['Row Height'].default_value = 0.0190
    y = nb.xyz(pos)[1]
    frow = nb.math('GREATER_THAN', y, -0.205 + 0.050)
    col = nb.mix(nb.mul(frow, 0.6), br.outputs['Color'], '#9f998a')
    cav = nb.remap(nb.cavity(0.01), 0.1, 0.6)
    col = nb.mix(nb.mul(cav, 0.5), col, '#5a5345')
    L.set_base_color(keys, col)

    p = []
    # ------------------------------------------------------------- desk
    p.append(L.box_mm(-0.698, 0.698, -0.373, 0.373, 0.712, TOP, top, bev=0.0015, seg=1))
    p.append(L.ring_prism(L.rounded_rect(1.404, 0.754, 0.006, 1), L.rounded_rect(1.396, 0.746, 0.002, 1),
                          0.711, TOP + 0.0005, edgeb, bev=0.0015, seg=1))
    p.append(L.box_mm(0.270, 0.690, -0.358, 0.358, 0.028, 0.711, body, bev=0.004, seg=2))     # pedestal
    for z0, z1 in ((0.577, 0.703), (0.444, 0.569), (0.040, 0.436)):
        p.append(L.box_mm(0.279, 0.681, -0.369, -0.357, z0, z1, body, bev=0.005, seg=2))       # drawer fronts
        zt = z1 - 0.030
        p.append(L.box_mm(0.400, 0.560, -0.383, -0.373, zt - 0.007, zt + 0.007, metal, bev=0.004, seg=1))
        for xx in (0.405, 0.555):
            p.append(L.box_mm(xx - 0.006, xx + 0.006, -0.374, -0.368, zt - 0.006, zt + 0.006, metal, bev=0))
    p.append(L.cylinder(0.009, 0.006, (0.640, -0.371, 0.672), rot=(90, 0, 0), mat=metal, segs=12))
    p.append(L.box_mm(-0.690, -0.652, -0.358, 0.358, 0.028, 0.711, body, bev=0.004, seg=2))   # left panel leg
    p.append(L.box_mm(-0.652, 0.270, 0.312, 0.328, 0.230, 0.711, body, bev=0.003, seg=1))    # modesty panel
    for xx, yy in ((0.290, -0.335), (0.670, -0.335), (0.290, 0.335), (0.670, 0.335), (-0.671, -0.335),
                   (-0.671, 0.335)):
        p.append(L.box_mm(xx - 0.016, xx + 0.016, yy - 0.016, yy + 0.016, 0.0, 0.028, black, bev=0.003, seg=1))
    # ------------------------------------------------------------- CRT monitor
    p.append(L.cylinder(0.108, 0.016, (MX, MY + 0.17, TOP + 0.008), mat=plastic, segs=20, bev=0.005, bseg=1))
    p.append(L.box_mm(MX - 0.060, MX + 0.060, MY + 0.11, MY + 0.24, TOP + 0.016, TOP + 0.052, plastic, bev=0.008,
                      seg=2))
    zc = TOP + 0.052 + 0.168
    bez = L.ring_prism(L.rounded_rect(0.362, 0.336, 0.020, 2), L.rounded_rect(0.287, 0.217, 0.010, 2),
                       0.0, 0.026, plastic, bev=0.004, seg=1)
    # ring_prism extrudes along local +Z -> world -Y; place so the bezel spans MY .. MY+0.026
    L.place(bez, (MX, MY + 0.026, zc), (90, 0, 0))
    p.append(bez)
    p.append(L.box_mm(MX - 0.176, MX + 0.176, MY + 0.020, MY + 0.205, zc - 0.164, zc + 0.164, plastic, bev=0.014,
                      seg=3))
    loops = [L.rect_loop_xz(0.330, 0.300, MY + 0.204, MX, zc + 0.004, r=0.03, segs=2),
             L.rect_loop_xz(0.300, 0.270, MY + 0.270, MX, zc + 0.008, r=0.035, segs=2),
             L.rect_loop_xz(0.210, 0.190, MY + 0.375, MX, zc + 0.012, r=0.03, segs=2)]
    p.append(L.loft(loops, plastic, sharp=50))
    scr = L.grid_plane(0.287, 0.217, 8, 6, mat=screen)

    def bulge(v):
        u, w = v.x / 0.1435, v.y / 0.1085
        v.z += 0.011 * (1 - 0.55 * u * u - 0.45 * w * w)
        return v
    L.deform(scr, bulge)
    L.place(scr, (MX, MY + 0.021, zc), (90, 0, 0))
    p.append(scr)
    p.append(L.box_mm(MX + 0.118, MX + 0.146, MY - 0.003, MY + 0.002, zc - 0.152, zc - 0.140, plastic, bev=0.002,
                      seg=1))
    p.append(L.cylinder(0.0025, 0.002, (MX + 0.105, MY - 0.0005, zc - 0.146), rot=(90, 0, 0), mat=led, segs=8))
    # ------------------------------------------------------------- keyboard + mouse
    kx, ky = MX, -0.235
    prof = [(-0.0875, 0.0), (0.0875, 0.0), (0.0875, 0.034), (-0.0875, 0.021)]
    kb = L.prism_x([(ky + a, TOP + b) for a, b in prof], kx - 0.2275, kx + 0.2275, plastic, bev=0.004, seg=2)
    p.append(kb)
    slope = math.degrees(math.atan2(0.013, 0.175))
    kf = L.box((0.425, 0.150, 0.010), (0, 0, 0), keys, bev=0.002, seg=1)
    L.place(kf, (kx, ky + 0.006, TOP + 0.0285), (slope, 0, 0))
    p.append(kf)
    mouse = L.box_sub((0.060, 0.102, 0.030), (1, 3, 1), plastic)

    def mshape(v):
        if v.z > 0:
            v.z += 0.006 * (1 - (v.y / 0.051 - 0.2) ** 2)
        return v
    L.deform(mouse, mshape)
    L.bevel(mouse, 0.013, 2, angle=30)
    L.place(mouse, (0.235, -0.215, TOP + 0.015), (0, 0, -8))
    p.append(mouse)
    # mouse cable runs back and drops through a black cable grommet in the desk top
    cable = [(0.242, -0.163, TOP + 0.012), (0.246, -0.12, TOP + 0.0025), (0.23, -0.02, TOP + 0.0025),
             (0.17, 0.12, TOP + 0.0025), (0.15, 0.25, TOP + 0.0025), (0.14, 0.305, TOP + 0.0025),
             (0.14, 0.32, TOP - 0.015)]
    p.append(L.sweep(cable, 0.0022, sides=5, mat=black, fillet=0.05, fillet_segs=2))
    p.append(L.cylinder(0.026, 0.0024, (0.14, 0.32, TOP + 0.0012), mat=black, segs=16, bev=0.0008, bseg=1))
    # ------------------------------------------------------------- papers (own UVs) + mug
    ptex = paper_texture(os.path.join(L.WORK, 'paper_text.jpg'))
    nt = paper.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = ptex
    nt.links.new(t.outputs['Color'], L.bsdf(paper).inputs['Base Color'])
    for i, (x, y, rz, rot90, flip) in enumerate(((-0.47, -0.10, 7.0, 0, False), (-0.44, -0.15, -6.0, 2, False),
                                                 (-0.40, -0.06, 16.0, 0, True))):
        sh = L.grid_plane(0.216, 0.279, 1, 1, mat=paper)
        L.set_uv_planar(sh, rot90=rot90, flip_u=flip)
        L.place(sh, (x, y, TOP + 0.0006 + 0.0006 * i), (0, 0, rz))
        p.append(sh)
    gx, gy = 0.40, -0.02
    prof = [(0.0, TOP), (0.036, TOP), (0.040, TOP + 0.003), (0.0405, TOP + 0.010), (0.0415, TOP + 0.094),
            (0.0405, TOP + 0.097), (0.0375, TOP + 0.097), (0.0368, TOP + 0.090), (0.0365, TOP + 0.074),
            (0.0, TOP + 0.074)]
    p.append(L.lathe(prof, segs=20, mat=mug, loc=(gx, gy, 0), sharp=50))
    p.append(L.cylinder(0.0366, 0.001, (gx, gy, TOP + 0.0745), mat=coffee, segs=20, caps=True))
    p.append(L.torus(0.026, 0.0055, segs=10, sides=6, mat=mug, loc=(gx + 0.0445, gy, TOP + 0.052), rot=(90, 0, 0),
                     arc=(math.radians(-105), math.radians(105))))
    ob = L.join(p, 'desk_crt')
    return {
        'objects': [ob],
        'special': ('screen',),
        'keep_uv': ('paper',),
        'env': 'floor',
        'ao_dist': 0.18,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 25},
                              {'az': -15, 'el': 30, 'zoom': 2.2, 'target': (-0.05, -0.08, 0.86)}]},
    }
