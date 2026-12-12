"""
tripod_camcorder - aluminium/black photo-video tripod (legs splayed ~21 deg, three
leg sections with flip locks, mid-level spreaders, centre column, pan head with
handle) carrying a 1990s Hi8 / VHS-C camcorder (~31 x 12.5 x 14.5 cm incl. lens and
viewfinder, charcoal plastic). Camera base at 1.45 m, lens facing -Y.

Origin: floor, centre between the legs. Front (lens) faces -Y.
Materials: cam_tally is the small red REC/tally lamp (the game may light it).
"""
import math

from mathutils import Vector

import props_lib as L

HINGE_Z = 1.225
SPLAY = math.radians(21.0)
ZB = 1.45            # camera base


def build():
    alu = L.material('tripod_alu', '#b6b7b4', rough=0.35, metal=1.0)
    black = L.material('tripod_black', '#171716', rough=0.5)
    body = L.material('cam_body', '#2e2f31', rough=0.5)
    cblack = L.material('cam_black', '#121212', rough=0.45)
    rubber = L.material('cam_rubber', '#0f0f0f', rough=0.85)
    glass = L.material('cam_glass', '#0a0c10', rough=0.06)
    tally = L.material('cam_tally', '#6e0c0c', rough=0.3)
    L.wear(alu, mottle=0.15, mottle_scale=20.0, grime='#4b4740', cav_dist=0.02, cav_amt=0.4, floor_h=0.15,
           floor_amt=0.35, speckle=0.3)
    L.wear(black, mottle=0.0, chip='#4a4945', chip_edge=0.002, chip_amt=0.7, chip_thresh=0.55, cav_amt=0.0)
    L.wear(body, mottle=0.12, mottle_scale=25.0, grime='#1c1c1c', cav_dist=0.015, cav_amt=0.5, chip='#55565a',
           chip_edge=0.003, chip_amt=0.6, chip_scale=60.0, chip_thresh=0.55, speckle=0.2)

    p = []
    # ---------------------------------------------------------------- legs
    for phi in (-90.0, 30.0, 150.0):
        f = math.radians(phi)
        out = Vector((math.cos(f), math.sin(f), 0.0))
        top = Vector((0, 0, HINGE_Z)) + out * 0.045
        d = (out * math.sin(SPLAY) + Vector((0, 0, -1)) * math.cos(SPLAY)).normalized()
        Lg = (HINGE_Z - 0.004) / math.cos(SPLAY)

        def at(t):
            return top + d * (Lg * t)
        p.append(L.rod(at(0.0), at(0.475), 0.0125, alu, segs=10))
        p.append(L.rod(at(0.47), at(0.80), 0.0105, alu, segs=10))
        p.append(L.rod(at(0.795), at(0.975), 0.0088, alu, segs=10))
        for t0, t1, s in ((0.455, 0.515, 0.034), (0.785, 0.835, 0.030)):
            p.append(L.oriented_box((s, s * 0.85, Lg * (t1 - t0)), at((t0 + t1) / 2), d, black, bev=0.004, seg=1,
                                    roll=phi))
            # flip-lock lever on the outside
            p.append(L.oriented_box((s * 0.55, 0.008, Lg * (t1 - t0) * 0.9), at((t0 + t1) / 2) + out * (s * 0.5),
                                    d, black, bev=0.002, seg=1, roll=phi))
        p.append(L.rod(at(0.968), at(1.0) + Vector((0, 0, 0.0012)), 0.0125, black, segs=10, r2=0.0145))
        # hinge lug on the spider
        p.append(L.oriented_box((0.03, 0.028, 0.05), at(0.012), d, black, bev=0.004, seg=1, roll=phi))
        # spreader strut from the column hub to the upper leg
        hub = Vector((0, 0, 1.085)) + out * 0.018
        p.append(L.rod(hub, at(0.34) - out * 0.012, 0.0045, black, segs=6))
        p.append(L.oriented_box((0.022, 0.018, 0.03), at(0.34), d, black, bev=0.003, seg=1, roll=phi))
    # spider casting, centre column, column hub, lock knob
    p.append(L.cylinder(0.040, 0.050, (0, 0, HINGE_Z + 0.004), mat=black, segs=14, bev=0.004, bseg=1))
    p.append(L.cylinder(0.0135, 0.32, (0, 0, 1.06 + 0.16), mat=alu, segs=12))
    p.append(L.cylinder(0.022, 0.03, (0, 0, 1.085), mat=black, segs=12, bev=0.003))
    p.append(L.rod((0.035, 0, HINGE_Z + 0.004), (0.065, 0, HINGE_Z + 0.004), 0.006, black, segs=8))
    p.append(L.cylinder(0.014, 0.010, (0.068, 0, HINGE_Z + 0.004), rot=(0, 90, 0), mat=black, segs=12, bev=0.002))
    # ---------------------------------------------------------------- pan / tilt head
    p.append(L.cylinder(0.031, 0.034, (0, 0, 1.387), mat=black, segs=14, bev=0.004, bseg=1))
    p.append(L.box_mm(-0.026, 0.026, -0.032, 0.032, 1.404, 1.436, black, bev=0.005, seg=2))
    p.append(L.cylinder(0.012, 0.072, (0, 0, 1.42), rot=(0, 90, 0), mat=alu, segs=12, bev=0.002))
    p.append(L.box_mm(-0.034, 0.034, -0.045, 0.045, 1.436, ZB, black, bev=0.003, seg=2))
    hp = [(0.036, 0.015, 1.42), (0.05, 0.12, 1.385), (0.07, 0.33, 1.29)]
    p.append(L.sweep(hp, 0.0075, sides=8, mat=alu, caps=True))
    p.append(L.rod((0.059, 0.215, 1.341), (0.07, 0.335, 1.288), 0.0115, black, segs=10, bev=0.003, bseg=1))
    # ---------------------------------------------------------------- camcorder (lens -Y)
    c = []
    c.append(L.box_mm(-0.056, 0.056, -0.125, 0.130, ZB + 0.002, ZB + 0.128, body, bev=0.016, seg=3))
    lz, lx = ZB + 0.080, -0.006
    c.append(L.rod((lx, -0.118, lz), (lx, -0.168, lz), 0.037, cblack, segs=18, bev=0.003, bseg=1))
    c.append(L.rod((lx, -0.135, lz), (lx, -0.158, lz), 0.0395, rubber, segs=18, bev=0.002, bseg=1))
    c.append(L.rod((lx, -0.166, lz), (lx, -0.190, lz), 0.041, cblack, segs=18, r2=0.043, bev=0.002, bseg=1))
    c.append(L.rod((lx, -0.184, lz), (lx, -0.1865, lz), 0.032, glass, segs=18))
    # viewfinder (operator's top left = +X, eyepiece past the rear)
    c.append(L.box_mm(0.028, 0.060, -0.005, 0.060, ZB + 0.124, ZB + 0.142, body, bev=0.006, seg=2))
    c.append(L.rod((0.044, 0.0, ZB + 0.150), (0.044, 0.152, ZB + 0.150), 0.017, cblack, segs=12, bev=0.003, bseg=1))
    c.append(L.rod((0.044, 0.148, ZB + 0.150), (0.044, 0.186, ZB + 0.150), 0.021, rubber, segs=12, bev=0.006,
                   bseg=1))
    # microphone, tally lamp, battery, hand strap, cassette door line
    c.append(L.rod((-0.028, -0.122, ZB + 0.136), (-0.028, -0.06, ZB + 0.136), 0.011, cblack, segs=10, bev=0.004,
                   bseg=1))
    c.append(L.rod((-0.040, -0.120, ZB + 0.112), (-0.040, -0.128, ZB + 0.112), 0.004, tally, segs=8))
    c.append(L.box_mm(-0.046, 0.046, 0.126, 0.153, ZB + 0.012, ZB + 0.098, cblack, bev=0.005, seg=2))
    strap = L.box_sub((0.011, 0.165, 0.092), (1, 6, 1), rubber)

    def bulge(v):
        v.x -= 0.011 * (1 - (v.y / 0.0825) ** 2)
        return v
    L.deform(strap, bulge)
    L.bevel(strap, 0.004, 1)
    L.place(strap, (-0.061, 0.0, ZB + 0.066))      # hand strap on the operator's right (-X)
    c.append(strap)
    c.append(L.box_mm(0.0545, 0.0585, -0.075, 0.095, ZB + 0.020, ZB + 0.105, body, bev=0.0015, seg=1))   # cassette door
    c.append(L.rod((-0.034, 0.131, ZB + 0.040), (-0.034, 0.136, ZB + 0.040), 0.007, tally, segs=10))   # REC button
    p += c
    ob = L.join(p, 'tripod_camcorder')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -35, 'el': 12}, {'az': -40, 'el': 18, 'zoom': 4.5, 'target': (0, 0, 1.52)},
                              {'az': 140, 'el': 15, 'zoom': 4.5, 'target': (0, 0, 1.52)}]},
    }
