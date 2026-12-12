"""
breaker_panel - grey steel electrical panel / disconnect box (0.50 x 0.75 x 0.10 m)
with a hinged front door, latch, warning label, two EMT conduits rising 0.80 m
into the ceiling, and a big side lever.

Origin: wall surface (y = 0), bottom centre of the box. Front faces -Y.
Objects:
  breaker_panel  the box (+ conduits)
  breaker_lever  side handle; object origin = its pivot (x = 0.262, y = -0.045,
                 z = 0.52). Modelled in the OFF (down) position. Rotating it about
                 its local X axis by -90 degrees (three.js: rotation.x = -PI/2)
                 swings it up to ON.
Conduits reach z = 1.55 above the box bottom (a 2.75 m ceiling when the box
bottom is mounted at 1.20 m).
"""
import math

import props_lib as L

PIVOT = (0.262, -0.045, 0.52)


def build():
    paint = L.material('panel_paint', '#868a87', rough=0.45)
    steel = L.material('panel_steel', '#a9aaa6', rough=0.35, metal=1.0)
    conduit = L.material('panel_conduit', '#9c9e9b', rough=0.4, metal=1.0)
    white = L.material('panel_label', '#ebe8de', rough=0.6)
    red = L.material('panel_label_red', '#b0231c', rough=0.55)
    ink = L.material('panel_label_ink', '#262422', rough=0.6)
    grip = L.material('lever_grip', '#a3221b', rough=0.4)
    dark = L.material('lever_steel', '#3c3d3c', rough=0.5, metal=0.7)
    L.wear(paint, mottle=0.10, mottle_scale=4.0, grime='#45433d', cav_dist=0.03, cav_amt=0.5, chip='#3f403e',
           chip_edge=0.003, chip_amt=0.9, chip_scale=40.0, chip_thresh=0.62, speckle=0.3, streak=0.12)
    L.wear(conduit, mottle=0.15, mottle_scale=5.0, grime='#4a4843', cav_amt=0.3, streak=0.2)
    L.wear(dark, mottle=0.1, chip='#8b8c88', chip_edge=0.002, chip_amt=0.8, chip_thresh=0.6, cav_amt=0.3)

    p = []
    p.append(L.box_mm(-0.250, 0.250, -0.086, 0.0, 0.0, 0.750, paint, bev=0.003, seg=2))          # tub
    p.append(L.box_mm(-0.246, 0.246, -0.100, -0.0855, 0.006, 0.744, paint, bev=0.004, seg=2))    # door
    p.append(L.box_mm(-0.200, 0.200, -0.1016, -0.0995, 0.070, 0.680, paint, bev=0.0012, seg=1))  # raised panel
    p.append(L.cylinder(0.0045, 0.67, (-0.2495, -0.0935, 0.375), mat=steel, segs=10))           # piano hinge
    # latch: escutcheon + flush lever + lock cylinder
    p.append(L.box_mm(0.172, 0.218, -0.1045, -0.0995, 0.325, 0.435, steel, bev=0.003, seg=2))
    p.append(L.box_mm(0.183, 0.207, -0.1125, -0.1035, 0.352, 0.412, steel, bev=0.004, seg=2))
    p.append(L.cylinder(0.0075, 0.006, (0.195, -0.1065, 0.338), rot=(90, 0, 0), mat=dark, segs=12, bev=0.001))
    # warning label: white card, red header band, a few lines of "text"
    p.append(L.box_mm(-0.105, 0.105, -0.1020, -0.1015, 0.545, 0.665, white, bev=0))
    p.append(L.box_mm(-0.105, 0.105, -0.1023, -0.1019, 0.628, 0.665, red, bev=0))
    for z, w in ((0.607, 0.150), (0.590, 0.170), (0.573, 0.120), (0.556, 0.160)):
        p.append(L.box_mm(-w / 2, w / 2, -0.1023, -0.1019, z - 0.0035, z + 0.0035, ink, bev=0))
    # knockout rings on the bottom face
    for x in (-0.12, 0.0, 0.12):
        p.append(L.cylinder(0.0175, 0.0012, (x, -0.043, -0.0004), mat=paint, segs=16))
    # two EMT conduits with compression connectors, up into the ceiling
    for x in (-0.12, 0.08):
        p.append(L.cylinder(0.0165, 0.022, (x, -0.043, 0.761), mat=steel, segs=6, bev=0.002))   # hex nut
        p.append(L.cylinder(0.0125, 0.030, (x, -0.043, 0.787), mat=steel, segs=14, bev=0.002))
        p.append(L.cylinder(0.0105, 0.80 - 0.02, (x, -0.043, 0.75 + 0.02 + 0.39), mat=conduit, segs=12, caps=False))
        # coupling half-way up
        p.append(L.cylinder(0.0122, 0.035, (x, -0.043, 1.25), mat=conduit, segs=12, bev=0.002))
        # strap bracket to the wall
        p.append(L.box_mm(x - 0.016, x + 0.016, -0.0565, 0.0, 1.11, 1.13, steel, bev=0.002, seg=1))
    # lever escutcheon plate on the right side
    p.append(L.box_mm(0.250, 0.2545, -0.080, -0.012, 0.400, 0.645, steel, bev=0.0015, seg=1))
    for z, c in ((0.625, red), (0.418, ink)):
        p.append(L.box_mm(0.2545, 0.2550, -0.060, -0.032, z - 0.007, z + 0.007, c, bev=0))
    panel = L.join(p, 'breaker_panel')

    # ------------------------------------------------------------- lever (OFF = pointing down-forward)
    lv = []
    _, py, pz = PIVOT
    lv.append(L.cylinder(0.024, 0.016, (0.2625, py, pz), rot=(0, 90, 0), mat=dark, segs=20, bev=0.002))
    lv.append(L.cylinder(0.010, 0.012, (0.2765, py, pz), rot=(0, 90, 0), mat=steel, segs=12, bev=0.0015))
    d = (0.0, -math.cos(math.radians(45)), -math.sin(math.radians(45)))
    arm_len = 0.215
    arm = L.box((0.009, 0.026, arm_len), (0, 0, 0), dark, bev=0.003, seg=2)
    # arm local +Z points along d: rotate the box about X by +135 degrees
    L.place(arm, (0.2665, py + d[1] * arm_len / 2, pz + d[2] * arm_len / 2), (135, 0, 0))
    lv.append(arm)
    ex, ey, ez = 0.2665, py + d[1] * arm_len, pz + d[2] * arm_len
    lv.append(L.cylinder(0.015, 0.080, (ex + 0.042, ey, ez), rot=(0, 90, 0), mat=grip, segs=16, bev=0.006, bseg=3))
    lv.append(L.cylinder(0.009, 0.012, (ex + 0.006, ey, ez), rot=(0, 90, 0), mat=dark, segs=12))
    lever = L.join(lv, 'breaker_lever', origin=PIVOT)
    return {
        'objects': [panel, lever],
        'env': 'wall',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'floor_z': -1.2,
                    'views': [{'az': -30, 'el': 10, 'target': (0.0, -0.05, 0.55), 'zoom': 1.9},
                              {'az': 55, 'el': 8, 'target': (0.25, -0.08, 0.45), 'zoom': 3.0},
                              {'az': 55, 'el': 8, 'target': (0.25, -0.08, 0.45), 'zoom': 3.0,
                               'pose': {'breaker_lever': ('X', -90)}}]},
    }
