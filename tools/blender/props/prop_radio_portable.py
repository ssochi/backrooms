"""
radio_portable - a small 1980s-90s portable AM/FM radio (body 0.30 x 0.095 x 0.175 m),
silver-grey plastic: louvred speaker grille on the left, tuning dial window with an
AM/FM scale (drawn by radio_dial_art.py) on the right, big tuning knob and volume knob
below it, AM/FM slide switch, black fold-down carry handle lying flat on the top,
chrome telescopic antenna pulled out and leaning back-right (about 0.55 m), rubber
feet. Worn silver paint on the edges, dust on the top, grime round the knobs.

Origin: bottom centre (on the surface it stands on). Front faces -Y.
Materials of note:
  radio_dial  the dial scale behind the window, UV 0..1 across it, own texture, no AO
              (the game may light it: emissive)
"""
import os
import subprocess

import bpy
from mathutils import Vector

import props_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
W, D, H = 0.30, 0.095, 0.175
FZ = 0.005                      # feet
TOP = FZ + H
FY = -D / 2


def build():
    body = L.material('radio_body', '#969792', rough=0.36, metal=0.45)
    trim = L.material('radio_trim', '#2b2b2a', rough=0.5)
    knob = L.material('radio_knob', '#151515', rough=0.45)
    chrome = L.material('radio_chrome', '#d2d2cf', rough=0.15, metal=1.0)
    rubber = L.material('radio_rubber', '#121212', rough=0.85)
    dial = L.material('radio_dial', '#1c1814', rough=0.2)
    path = os.path.join(L.WORK, 'radio_dial.jpg')
    subprocess.run(['python3', '-I', os.path.join(HERE, 'radio_dial_art.py'), path], check=True)
    t = dial.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=False)
    dial.node_tree.links.new(t.outputs['Color'], L.bsdf(dial).inputs['Base Color'])

    def fingers(nb, pos):
        # grimy fingermarks round the knobs and the top front edge
        x, y, z = nb.xyz(pos)
        dx, dz = nb.sub(x, 0.08), nb.sub(z, FZ + 0.06)
        d = nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(dz, dz)))
        m = nb.mul(nb.remap(d, 0.06, 0.02), nb.math('LESS_THAN', y, FY + 0.012))
        return nb.mul(m, nb.remap(nb.noise(pos, scale=90.0, detail=3.0), 0.45, 0.7, 0.0, 0.7))

    def dust(nb, pos):
        nz = nb.xyz(nb.geom('Normal'))[2]
        return nb.mul(nb.remap(nz, 0.6, 0.95), nb.remap(nb.noise(pos, scale=40.0, detail=3.0), 0.3, 0.7, 0.25, 0.6))

    L.wear(body, mottle=0.10, mottle_scale=20.0, grime='#45433d', cav_dist=0.01, cav_amt=0.6, chip='#3c3c3a',
           chip_edge=0.004, chip_amt=1.0, chip_scale=60.0, chip_thresh=0.52, speckle=0.3,
           extra=[(fingers, '#5a5648'), (dust, '#8f8b80')])
    L.wear(trim, mottle=0.1, mottle_scale=30.0, grime='#555249', cav_dist=0.008, cav_amt=0.5, speckle=0.3)
    L.wear(knob, mottle=0.1, mottle_scale=50.0, grime='#4a463e', cav_dist=0.006, cav_amt=0.5,
           chip='#5a5a58', chip_edge=0.002, chip_amt=0.6, chip_thresh=0.55)
    L.wear(chrome, mottle=0.3, mottle_scale=80.0, grime='#4f4a40', cav_dist=0.005, cav_amt=0.5, speckle=0.3)

    p = []
    # body
    p.append(L.box_mm(-W / 2, W / 2, -D / 2, D / 2, FZ, TOP, body, bev=0.013, seg=3))
    # speaker grille: dark recess with horizontal silver louvres, framed
    gx0, gx1, gz0, gz1 = -0.135, -0.012, FZ + 0.022, FZ + 0.153
    p.append(L.box_mm(gx0, gx1, FY - 0.001, FY + 0.004, gz0, gz1, trim, bev=0.0))
    n = 13
    for i in range(n):
        z = gz0 + 0.006 + i * (gz1 - gz0 - 0.012) / (n - 1)
        p.append(L.box_mm(gx0 + 0.004, gx1 - 0.004, FY - 0.003, FY - 0.0005, z - 0.0026, z + 0.0026, body, bev=0.0008,
                          seg=1))
    p.append(L.ring_prism(L.rect(gx1 - gx0 + 0.012, gz1 - gz0 + 0.012), L.rect(gx1 - gx0, gz1 - gz0), 0.0, 0.004,
                          body, bev=0.0012, seg=1))
    L.place(p[-1], ((gx0 + gx1) / 2, FY + 0.001, (gz0 + gz1) / 2), (90, 0, 0))
    # dial window: scale behind, chrome bezel
    dx0, dx1, dz0, dz1 = 0.020, 0.132, FZ + 0.112, FZ + 0.152
    dl = L.grid_plane(dx1 - dx0, dz1 - dz0, 1, 1, mat=dial)
    L.set_uv_planar(dl)
    L.place(dl, ((dx0 + dx1) / 2, FY - 0.0005, (dz0 + dz1) / 2), (90, 0, 0))
    p.append(dl)
    p.append(L.ring_prism(L.rect(dx1 - dx0 + 0.008, dz1 - dz0 + 0.008), L.rect(dx1 - dx0, dz1 - dz0), 0.0, 0.003,
                          chrome, bev=0.001, seg=1))
    L.place(p[-1], ((dx0 + dx1) / 2, FY + 0.0005, (dz0 + dz1) / 2), (90, 0, 0))
    # knobs: tuning (big) and volume, ribbed black with a silver cap
    for (x, z, r) in ((0.098, FZ + 0.058, 0.024), (0.040, FZ + 0.052, 0.016)):
        p.append(L.cylinder(r, 0.014, (x, FY - 0.007, z), rot=(90, 0, 0), mat=knob, segs=18, bev=0.002, bseg=1))
        p.append(L.cylinder(r * 0.62, 0.0015, (x, FY - 0.0145, z), rot=(90, 0, 0), mat=chrome, segs=14))
        p.append(L.box_mm(x - 0.0012, x + 0.0012, FY - 0.0155, FY - 0.0145, z + r * 0.3, z + r * 0.58, knob, bev=0.0))
    # AM/FM slide switch + a small headphone socket on the right end
    p.append(L.box_mm(0.012, 0.062, FY - 0.0008, FY + 0.001, FZ + 0.086, FZ + 0.096, trim, bev=0.0))
    p.append(L.box_mm(0.040, 0.054, FY - 0.006, FY - 0.0005, FZ + 0.0865, FZ + 0.0955, knob, bev=0.0015, seg=1))
    p.append(L.cylinder(0.0035, 0.002, (W / 2 + 0.0005, 0.02, FZ + 0.04), rot=(0, 90, 0), mat=trim, segs=10))
    # fold-down carry handle lying flat on the top, toward the back
    for s in (-1, 1):
        p.append(L.box_mm(s * 0.118 - 0.008, s * 0.118 + 0.008, 0.005, 0.03, TOP - 0.002, TOP + 0.012, trim, bev=0.003,
                          seg=1))
    p.append(L.sweep([(-0.118, 0.02, TOP + 0.007), (-0.118, 0.04, TOP + 0.007), (0.118, 0.04, TOP + 0.007),
                      (0.118, 0.02, TOP + 0.007)], 0.0055, sides=6, mat=trim, fillet=0.012, fillet_segs=2,
                     scale_xy=(1.0, 0.6), up=(0, 0, 1)))
    # telescopic antenna: swivel at the back right corner, six sections, ball tip
    base = Vector((0.128, 0.030, TOP))
    p.append(L.cylinder(0.008, 0.008, (base.x, base.y, TOP + 0.002), mat=trim, segs=10))
    dirv = Vector((0.16, 0.11, 1.0)).normalized()
    pos = base + Vector((0, 0, 0.004))
    for i, r in enumerate((0.0036, 0.0031, 0.0027, 0.0023, 0.0019, 0.0016)):
        ln = 0.092
        p.append(L.rod(pos, pos + dirv * ln, r, chrome, segs=8))
        pos = pos + dirv * (ln - 0.006)
    p.append(L.cylinder(0.0035, 0.006, tuple(pos + dirv * 0.008), mat=chrome, segs=8, bev=0.0015))
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(L.cylinder(0.008, FZ, (sx * 0.12, sy * 0.03, FZ / 2), mat=rubber, segs=10))
    # battery door outline on the back
    p.append(L.box_mm(-0.10, 0.10, D / 2 - 0.0002, D / 2 + 0.0008, FZ + 0.03, FZ + 0.11, body, bev=0.002, seg=1))
    ob = L.join(p, 'radio_portable')
    return {
        'objects': [ob],
        'keep_uv': ('radio_dial',),
        'env': 'floor',
        'ao_dist': 0.05,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -25, 'el': 15},
                              {'az': -15, 'el': 10, 'zoom': 2.2, 'target': (0.0, -0.05, 0.10)},
                              {'az': 140, 'el': 20}]},
    }
