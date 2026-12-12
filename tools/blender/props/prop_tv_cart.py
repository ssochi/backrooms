"""
tv_cart - a school/office AV cart (dark grey powder-coated steel, three lipped
shelves, square tube legs, swivel casters) with a 20" 1990s CRT television on
top and a VCR with a tape in it on the middle shelf. Power and coax cables.

Origin: floor, centre of the cart. Front (screen) faces -Y.
Materials of note:
  screen       CRT glass, UV 0..1 across the visible screen (the game shows the tape)
  vcr_display  the VCR's display window, UV 0..1 (the game lights it)
"""
import math

import props_lib as L

W, DPT = 0.62, 0.46          # cart footprint
TOPZ = 0.86                  # top shelf surface
SH = [0.13, 0.50, TOPZ]      # shelf surfaces
TVW, TVH, TVD = 0.52, 0.47, 0.46
TVZ = TOPZ + 0.002
SX, SZ = 0.40, 0.30          # visible screen


def build():
    steel = L.material('cart_steel', '#3a3d40', rough=0.55, metal=0.3)
    rubber = L.material('cart_rubber', '#121212', rough=0.8)
    caster = L.material('cart_caster', '#a3a39c', rough=0.3, metal=1.0)
    case = L.material('tv_case', '#2b2a29', rough=0.42)
    bezel = L.material('tv_bezel', '#353331', rough=0.38)
    screen = L.material('screen', '#14191a', rough=0.08)
    vcr = L.material('vcr_body', '#1f1f1f', rough=0.35)
    vcrf = L.material('vcr_front', '#8c8b86', rough=0.3, metal=0.6)
    disp = L.material('vcr_display', '#081008', rough=0.2)
    tape = L.material('vhs_tape', '#161616', rough=0.4)
    label = L.material('vhs_label', '#e9e3cf', rough=0.7)
    cable = L.material('tv_cable', '#121212', rough=0.5)
    L.wear(steel, mottle=0.10, mottle_scale=5.0, grime='#22211f', cav_dist=0.03, cav_amt=0.5, floor_h=0.2,
           floor_amt=0.4, chip='#7d7f80', chip_edge=0.004, chip_amt=0.8, chip_thresh=0.55, speckle=0.3)
    L.wear(case, mottle=0.12, mottle_scale=6.0, grime='#5a5446', cav_dist=0.02, cav_amt=0.5, speckle=0.3, chip=None)
    L.wear(vcr, mottle=0.10, mottle_scale=6.0, grime='#4a463c', cav_dist=0.02, cav_amt=0.4, speckle=0.2, chip=None)

    p = []
    hw, hd = W / 2, DPT / 2
    # legs: square tube at the corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.018), sy * (hd - 0.018)
            p.append(L.box_mm(x - 0.0125, x + 0.0125, y - 0.0125, y + 0.0125, 0.095, TOPZ + 0.02, steel, bev=0.002,
                              seg=1))
            # caster: plate, swivel fork, wheel
            p.append(L.box_mm(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.088, 0.095, caster, bev=0.001, seg=1))
            p.append(L.box_mm(x - 0.016, x + 0.016, y - 0.02, y + 0.02, 0.05, 0.088, caster, bev=0.002, seg=1))
            p.append(L.cylinder(0.038, 0.026, (x, y + 0.012, 0.038), rot=(0, 90, 0), mat=rubber, segs=16, bev=0.004))
    # shelves: a tray with a 2.5 cm lip
    for z in SH:
        p.append(L.box_mm(-hw, hw, -hd, hd, z - 0.004, z, steel, bev=0.002, seg=1))
        for (x0, x1, y0, y1) in ((-hw, hw, -hd, -hd + 0.004), (-hw, hw, hd - 0.004, hd), (-hw, -hw + 0.004, -hd, hd),
                                 (hw - 0.004, hw, -hd, hd)):
            p.append(L.box_mm(x0, x1, y0, y1, z - 0.025, z + 0.004, steel, bev=0.0015, seg=1))
    # CRT: front bezel, tapered body, screen with bulge, controls
    fy = -0.17                       # bezel front plane
    p.append(L.box_mm(-TVW / 2, TVW / 2, fy, fy + 0.05, TVZ, TVZ + TVH, bezel, bev=0.012, seg=3))
    loops = [L.rect_loop_xz(TVW - 0.02, TVH - 0.02, fy + 0.05, 0, TVZ + TVH / 2, r=0.02, segs=2),
             L.rect_loop_xz(TVW - 0.06, TVH - 0.06, fy + 0.20, 0, TVZ + TVH / 2 + 0.005, r=0.03, segs=2),
             L.rect_loop_xz(0.30, 0.26, fy + TVD, 0, TVZ + TVH / 2 + 0.03, r=0.03, segs=2)]
    p.append(L.loft(loops, case, sharp=50))
    p.append(L.box_mm(-0.15, 0.15, fy + 0.25, fy + TVD - 0.02, TVZ, TVZ + 0.04, case, bev=0.004, seg=1))  # foot
    scr = L.grid_plane(SX, SZ, 8, 6, mat=screen)

    def bulge(v):
        u, w = v.x / (SX / 2), v.y / (SZ / 2)
        v.z += 0.014 * (1 - 0.55 * u * u - 0.45 * w * w)
        return v
    L.deform(scr, bulge)
    scz = TVZ + 0.075 + SZ / 2 + 0.01
    L.place(scr, (-0.03, fy + 0.004, scz), (90, 0, 0))
    p.append(scr)
    # screen surround (dark recess ring)
    p.append(L.ring_prism(L.rounded_rect(SX + 0.03, SZ + 0.03, 0.02, 2), L.rounded_rect(SX - 0.004, SZ - 0.004, 0.012, 2),
                          0.0, 0.006, bezel, bev=0.002, seg=1))
    L.place(p[-1], (-0.03, fy - 0.001, scz), (90, 0, 0))
    # control strip at the right of the screen: buttons + power LED
    for i in range(5):
        z = TVZ + 0.12 + i * 0.045
        p.append(L.box_mm(0.205, 0.235, fy - 0.004, fy + 0.002, z, z + 0.02, case, bev=0.003, seg=1))
    p.append(L.cylinder(0.004, 0.003, (0.22, fy - 0.003, TVZ + 0.38), rot=(90, 0, 0), mat=disp, segs=8))
    # speaker grille slots under the screen
    for i in range(9):
        x = -0.15 + i * 0.03
        p.append(L.box_mm(x, x + 0.012, fy - 0.002, fy + 0.002, TVZ + 0.03, TVZ + 0.06, case, bev=0.0, seg=1))
    # VCR on the middle shelf
    vz = SH[1]
    p.append(L.box_mm(-0.18, 0.18, -0.15, 0.13, vz, vz + 0.088, vcr, bev=0.004, seg=1))
    p.append(L.box_mm(-0.178, 0.178, -0.154, -0.148, vz + 0.006, vz + 0.082, vcrf, bev=0.002, seg=1))
    # cassette slot with the tape pushed most of the way in
    p.append(L.box_mm(-0.105, 0.105, -0.157, -0.150, vz + 0.04, vz + 0.068, tape, bev=0.001, seg=1))
    p.append(L.box_mm(-0.094, 0.094, -0.17, -0.150, vz + 0.042, vz + 0.066, tape, bev=0.002, seg=1))
    p.append(L.box_mm(-0.06, 0.06, -0.1705, -0.169, vz + 0.046, vz + 0.062, label, bev=0.0, seg=1))
    dsp = L.grid_plane(0.07, 0.016, 1, 1, mat=disp)
    L.set_uv_planar(dsp)
    L.place(dsp, (0.11, -0.1585, vz + 0.055), (90, 0, 0))
    p.append(dsp)
    for i in range(4):
        x = 0.06 + i * 0.022
        p.append(L.box_mm(x, x + 0.014, -0.16, -0.152, vz + 0.018, vz + 0.028, vcrf, bev=0.002, seg=1))
    # an empty tape sleeve on the bottom shelf
    p.append(L.box_mm(-0.2, -0.01, -0.06, 0.05, SH[0], SH[0] + 0.026, label, bev=0.003, seg=1))
    # cables: VCR -> TV, TV power down the back to the floor
    p.append(L.sweep([(0.12, 0.13, vz + 0.05), (0.14, 0.2, vz + 0.1), (0.13, 0.22, TOPZ - 0.05),
                      (0.1, fy + TVD - 0.06, TVZ + 0.08)], 0.004, sides=6, mat=cable, fillet=0.05))
    p.append(L.sweep([(-0.08, fy + TVD - 0.04, TVZ + 0.06), (-0.12, 0.25, TVZ + 0.02), (-0.2, 0.26, 0.6),
                      (-0.26, 0.27, 0.15), (-0.3, 0.33, 0.006), (-0.36, 0.55, 0.006)], 0.0035, sides=6, mat=cable,
                     fillet=0.06))
    ob = L.join(p, 'tv_cart')
    return {
        'objects': [ob],
        'special': ('screen', 'vcr_display'),
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 18}, {'az': 150, 'el': 20}]},
    }
