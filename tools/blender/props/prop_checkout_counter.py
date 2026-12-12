"""
checkout_counter - a shop checkout counter (1.60 x 0.70 m, worktop 0.96 m): oak-effect
laminate front and ends, grey speckled laminate worktop with a bullnose front edge,
recessed black kick plate (scuffed by shoes), open back on the cashier's side with
two white melamine shelves and a stack of paper bags. On the top: a beige 1990s
electronic cash register on its cash drawer (sloped keyboard and VFD facing the
cashier, pop-up customer display facing the front, receipt printer with a paper tail),
a pen pot with three pens and a loose stack of curled receipts.

Origin: floor, centre. Front (customer side) faces -Y; the cashier stands at +Y.
Materials of note:
  register_display  the two dark VFD windows (operator + customer), UV 0..1 each,
                    no AO; the game may light them (emissive, e.g. cyan-green)
"""
import math

from mathutils import Vector

import props_lib as L

W, D, TOP = 1.60, 0.70, 0.96
TT = 0.032                      # worktop thickness
KICK, KREC = 0.10, 0.05         # kick plate height, recess
RX, RY = -0.24, 0.02            # register centre on the top


def build():
    lam = L.material('counter_oak', '#a7804f', rough=0.45)
    top = L.material('counter_top', '#bcb7ab', rough=0.4)
    edge = L.material('counter_edge', '#4b4136', rough=0.4)
    kick = L.material('counter_kick', '#1b1b1a', rough=0.6)
    mel = L.material('counter_melamine', '#dcd9d0', rough=0.5)
    bags = L.material('counter_bags', '#a88a5e', rough=0.9)
    beige = L.material('register_beige', '#cdc2a3', rough=0.45)
    drawer = L.material('register_drawer', '#bfb497', rough=0.4, metal=0.2)
    keys = L.material('register_keys', '#d9d2bf', rough=0.5)
    disp = L.material('register_display', '#0e1612', rough=0.15)
    metal = L.material('register_metal', '#a7a6a0', rough=0.35, metal=1.0)
    paper = L.material('receipt_paper', '#ece9df', rough=0.75)
    pot = L.material('pen_pot', '#2f4f6e', rough=0.3)
    pen_b = L.material('pen_blue', '#1d3e8f', rough=0.35)
    pen_w = L.material('pen_white', '#e8e5dc', rough=0.4)
    pen_r = L.material('pen_red', '#a01c18', rough=0.35)

    def grain(nb, pos):
        x, y, z = nb.xyz(pos)
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(nb.add(x, y), 7.0))
        nb._in(v.inputs[1], nb.mul(z, 0.35))
        nb._in(v.inputs[2], nb.mul(nb.add(x, y), 0.4))
        g = nb.remap(nb.wave(v.outputs[0], scale=5.0, distort=7.0, detail=3.0, direction='X'), 0.3, 0.95)
        return nb.mul(g, 0.28)

    def shoe(nb, pos):
        # black shoe scuffs on the oak just above the kick plate on the customer side
        x, y, z = nb.xyz(pos)
        band = nb.mul(nb.remap(z, KICK + 0.12, KICK), nb.math('LESS_THAN', y, -D / 2 + 0.03))
        n = nb.remap(nb.noise(pos, scale=25.0, detail=4.0, rough=0.7), 0.58, 0.72)
        return nb.mul(band, n)

    def worn_top(nb, pos):
        # the laminate is worn pale where things were slid across in front of the till
        x, y, z = nb.xyz(pos)
        dx, dy = nb.sub(x, 0.15), nb.sub(y, 0.12)
        d = nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(nb.mul(dy, dy), 4.0)))
        m = nb.mul(nb.remap(d, 0.35, 0.05), nb.math('GREATER_THAN', z, TOP - 0.002))
        return nb.mul(m, nb.remap(nb.noise(pos, scale=30.0, detail=3.0), 0.3, 0.7, 0.3, 0.7))

    def keycaps(nb, pos):
        # key grid on the sloped keyboard: dark gaps between 19 mm keys
        x, y, z = nb.xyz(pos)
        kx = nb.math('FRACT', nb.mul(nb.sub(x, RX), 1 / 0.0215))
        ky = nb.math('FRACT', nb.mul(nb.sub(y, RY), 1 / 0.0205))
        gx = nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.sub(kx, 0.5)), 0.40)
        gy = nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.sub(ky, 0.5)), 0.40)
        return nb.sub(1.0, nb.mul(gx, gy))

    def dept(nb, pos):
        # the right-hand block of department keys is darker grey, the TOTAL key red-brown
        x, y, z = nb.xyz(pos)
        return nb.mul(nb.math('GREATER_THAN', x, RX + 0.065), 0.6)

    L.wear(lam, mottle=0.10, mottle_scale=4.0, grime='#3e3022', cav_dist=0.03, cav_amt=0.45, floor_h=0.25,
           floor_amt=0.4, chip='#d8c7a6', chip_edge=0.003, chip_amt=0.9, chip_thresh=0.55,
           extra=[(grain, '#6e4f2c'), (shoe, '#2a2522')])
    L.wear(top, mottle=0.12, mottle_scale=3.0, grime='#6f6a60', cav_dist=0.03, cav_amt=0.4, speckle=1.0,
           extra=[(worn_top, '#d2cec3')])
    L.wear(kick, mottle=0.2, mottle_scale=8.0, grime='#4a4741', cav_amt=0.3, floor_h=0.05, floor_amt=0.5,
           chip='#6a6862', chip_edge=0.003, chip_amt=1.0, chip_scale=30.0, chip_thresh=0.5, streak=0.3)
    L.wear(mel, mottle=0.1, mottle_scale=6.0, grime='#77736a', cav_dist=0.05, cav_amt=0.6, floor_h=0.2, floor_amt=0.4)
    L.wear(bags, mottle=0.2, mottle_scale=20.0, grime='#5a4a34', cav_dist=0.02, cav_amt=0.5)
    L.wear(beige, mottle=0.14, mottle_scale=10.0, grime='#7a6f55', cav_dist=0.015, cav_amt=0.55, speckle=0.3,
           chip=None)
    L.wear(drawer, mottle=0.14, mottle_scale=8.0, grime='#6d6450', cav_dist=0.015, cav_amt=0.5,
           chip='#59564f', chip_edge=0.002, chip_amt=0.7, chip_thresh=0.6)
    L.wear(keys, mottle=0.1, mottle_scale=40.0, grime='#5d5646', cav_dist=0.006, cav_amt=0.5,
           extra=[(dept, '#8f8a7f'), (keycaps, '#3b372f')])
    L.wear(paper, mottle=0.15, mottle_scale=30.0, grime='#a49f92', cav_dist=0.004, cav_amt=0.3)

    p = []
    hw, hd = W / 2, D / 2
    # ---------------------------------------------------------------- counter carcass
    zt0 = TOP - TT
    for s in (-1, 1):                                                     # end panels
        x0, x1 = sorted((s * (hw - 0.03), s * (hw - 0.048)))
        p.append(L.box_mm(x0, x1, -hd + 0.03, hd - 0.03, KICK, zt0, lam, bev=0.002, seg=1))
        p.append(L.box_mm(x0 + 0.004, x1 - 0.004, -hd + 0.03 + KREC, hd - 0.03, 0.0, KICK, kick, bev=0.0))
    p.append(L.box_mm(-hw + 0.03, hw - 0.03, -hd + 0.03, -hd + 0.048, KICK, zt0, lam, bev=0.002, seg=1))    # front
    p.append(L.box_mm(-hw + 0.03, hw - 0.03, -hd + 0.03 + KREC, -hd + 0.048 + KREC, 0.0, KICK, kick,
                      bev=0.001, seg=1))                                                                # kick plate
    p.append(L.box_mm(-hw + 0.048, hw - 0.048, -hd + 0.048, hd - 0.04, KICK - 0.018, KICK, mel, bev=0.0))  # base
    p.append(L.box_mm(-hw + 0.048, hw - 0.048, -hd + 0.048, hd - 0.06, 0.46, 0.478, mel, bev=0.0015, seg=1))  # shelf
    p.append(L.box_mm(-0.009, 0.009, -hd + 0.048, hd - 0.04, KICK, zt0, mel, bev=0.0015, seg=1))   # centre divider
    # front: a shallow raised band near the top (oak) + a dark reveal line
    p.append(L.box_mm(-hw + 0.03, hw - 0.03, -hd + 0.024, -hd + 0.03, zt0 - 0.11, zt0 - 0.012, lam, bev=0.002, seg=1))
    p.append(L.box_mm(-hw + 0.035, hw - 0.035, -hd + 0.0265, -hd + 0.03, zt0 - 0.124, zt0 - 0.11, edge, bev=0.0))
    # worktop + dark edge band, bullnose front
    p.append(L.box_mm(-hw, hw, -hd, hd, zt0 + 0.002, TOP, top, bev=0.004, seg=2))
    p.append(L.box_mm(-hw - 0.003, hw + 0.003, -hd - 0.003, hd + 0.003, zt0, zt0 + 0.006, edge, bev=0.003, seg=2))
    # paper bags on the bottom shelf, a till-roll box on the middle shelf
    for i, (x, rz) in enumerate(((-0.45, 2.0), (-0.44, -3.0), (-0.455, 5.0))):
        b = L.box((0.30, 0.20, 0.012), (0, 0, 0), bags, bev=0.002, seg=1)
        L.place(b, (x, 0.12, KICK + 0.006 + 0.012 * i), (0, 0, rz))
        p.append(b)
    p.append(L.box_mm(0.25, 0.47, 0.02, 0.27, 0.478, 0.578, bags, bev=0.003, seg=1))
    # ---------------------------------------------------------------- cash register
    zb = TOP
    # cash drawer: beige steel box, front (cashier side, +Y) with a finger recess + lock
    p.append(L.box_mm(RX - 0.205, RX + 0.205, RY - 0.21, RY + 0.21, zb, zb + 0.098, drawer, bev=0.004, seg=1))
    p.append(L.box_mm(RX - 0.19, RX + 0.19, RY + 0.21, RY + 0.216, zb + 0.008, zb + 0.09, drawer, bev=0.003, seg=1))
    p.append(L.box_mm(RX - 0.08, RX + 0.08, RY + 0.2125, RY + 0.2175, zb + 0.008, zb + 0.022, kick, bev=0.0))
    p.append(L.cylinder(0.008, 0.008, (RX + 0.15, RY + 0.218, zb + 0.06), rot=(90, 0, 0), mat=metal, segs=10,
                        bev=0.001))
    # body: wedge profile in (y, z) - keyboard slope toward the cashier, hump at the back
    zb2 = zb + 0.098
    prof = [(RY - 0.195, zb2), (RY + 0.195, zb2), (RY + 0.195, zb2 + 0.035), (RY - 0.02, zb2 + 0.085),
            (RY - 0.035, zb2 + 0.125), (RY - 0.195, zb2 + 0.125)]
    body = L.prism_x(prof, RX - 0.18, RX + 0.18, beige, bev=0.006, seg=2)
    p.append(body)
    # keyboard panel on the slope (raised 3 mm)
    sl = math.degrees(math.atan2(0.05, 0.215))
    kb = L.box((0.30, 0.19, 0.006), (0, 0, 0), keys, bev=0.002, seg=1)
    L.place(kb, (RX - 0.005, RY + 0.0882, zb2 + 0.063), (-sl, 0, 0))
    p.append(kb)
    # operator VFD in the riser of the hump, facing the cashier
    vfd = L.grid_plane(0.13, 0.022, 1, 1, mat=disp)
    L.set_uv_planar(vfd)
    L.place(vfd, (RX + 0.02, RY - 0.0261, zb2 + 0.1055), (69.4, 0, 180))
    p.append(vfd)
    # receipt printer on the left of the hump: cover, tear bar slot, paper tail
    p.append(L.box_mm(RX - 0.17, RX - 0.05, RY - 0.185, RY - 0.04, zb2 + 0.125, zb2 + 0.133, beige, bev=0.003, seg=1))
    p.append(L.box_mm(RX - 0.155, RX - 0.065, RY - 0.047, RY - 0.040, zb2 + 0.126, zb2 + 0.1345, kick, bev=0.0))
    tail = L.grid_plane(0.058, 0.07, 1, 6, mat=paper)

    def curl(v):
        t = (v.y + 0.035) / 0.07
        v.z = -0.018 * t * t
        return v
    L.deform(tail, curl)
    L.place(tail, (RX - 0.11, RY - 0.0435, zb2 + 0.169), (90, 0, 0))
    p.append(tail)
    # customer pole display at the back, facing the customer (-Y)
    p.append(L.cylinder(0.011, 0.11, (RX + 0.12, RY - 0.15, zb2 + 0.18), mat=beige, segs=10))
    p.append(L.box_mm(RX + 0.05, RX + 0.19, RY - 0.175, RY - 0.125, zb2 + 0.232, zb2 + 0.282, beige, bev=0.006, seg=2))
    cdp = L.grid_plane(0.11, 0.026, 1, 1, mat=disp)
    L.set_uv_planar(cdp)
    L.place(cdp, (RX + 0.12, RY - 0.1755, zb2 + 0.257), (90, 0, 0))
    p.append(cdp)
    # mode key lock on the right of the hump
    p.append(L.cylinder(0.009, 0.006, (RX + 0.14, RY - 0.09, zb2 + 0.128), mat=metal, segs=10, bev=0.001))
    # ---------------------------------------------------------------- pen pot with three pens
    px, py = 0.52, 0.12
    prof = [(0.0, TOP), (0.034, TOP), (0.036, TOP + 0.004), (0.036, TOP + 0.098), (0.032, TOP + 0.098),
            (0.032, TOP + 0.008), (0.0, TOP + 0.008)]
    p.append(L.lathe(prof, segs=16, mat=pot, loc=(px, py, 0.0), sharp=50))
    for (dx, dy, tx, ty, ln, m) in ((0.010, 0.006, 0.020, 0.030, 0.145, pen_b),
                                    (-0.012, 0.004, -0.035, 0.010, 0.15, pen_w),
                                    (0.002, -0.012, 0.006, -0.040, 0.14, pen_r)):
        a = Vector((px + dx, py + dy, TOP + 0.01))
        dvec = Vector((tx, ty, ln)).normalized()
        b = a + dvec * ln
        p.append(L.rod(a, b, 0.0045, m, segs=6))
        p.append(L.rod(b, b + dvec * 0.012, 0.0045, pen_w if m is not pen_w else pen_b, segs=6, r2=0.003))
    # ---------------------------------------------------------------- loose stack of curled receipts
    for i, (x, y, rz) in enumerate(((0.16, 0.04, 12.0), (0.17, 0.05, -8.0), (0.15, 0.03, 25.0), (0.18, 0.035, 3.0),
                                    (0.165, 0.06, -20.0))):
        r = L.grid_plane(0.08, 0.16 - 0.015 * (i % 3), 1, 6, mat=paper)

        def rcurl(v, k=i):
            t = v.y / 0.08
            v.z = 0.006 * t * t * (1.0 + 0.3 * (k % 2))
            return v
        L.deform(r, rcurl)
        L.place(r, (x, y, TOP + 0.0006 + 0.0007 * i), (0, 0, rz))
        p.append(r)
    ob = L.join(p, 'checkout_counter')
    return {
        'objects': [ob],
        'special': ('register_display',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 22}, {'az': 155, 'el': 25},
                              {'az': 160, 'el': 30, 'zoom': 3.2, 'target': (RX, RY, TOP + 0.14)}]},
    }
