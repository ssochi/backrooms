"""
tv_cart - a school AV cart (dark grey powder-coated steel, three shelves with rolled
edges on round tube posts, swivel casters with forks) with a 20" late-1980s CRT
television strapped on top and a VCR with a tape in it on the middle shelf. Power
and coax cables. The set itself comes from props_lib_tv.crt().

Origin: floor, centre of the cart. Front (screen) faces -Y.
Materials of note:
  screen       CRT glass, UV 0..1 across the visible screen (the game shows the tape)
  vcr_display  the VCR's display window, UV 0..1 (the game lights it)
"""
import props_lib as L
import props_lib_tv as TV

W, DPT = 0.62, 0.46          # cart footprint
TOPZ = 0.86                  # top shelf surface
SH = [0.13, 0.50, TOPZ]      # shelf surfaces
TVW, TVH, TVD = 0.56, 0.47, 0.46
TVZ = TOPZ + 0.008           # underside of the set (on its feet)
SX, SZ = 0.40, 0.30          # visible screen
FY = -0.17                   # front face of the set


def build():
    steel = L.material('cart_steel', '#3a3d40', rough=0.5, metal=0.35)
    rubber = L.material('cart_rubber', '#121212', rough=0.8)
    caster = L.material('cart_caster', '#a3a39c', rough=0.3, metal=1.0)
    case = L.material('tv_case', '#2b2a29', rough=0.5)
    bezel = L.material('tv_bezel', '#323130', rough=0.45)
    mask = L.material('tv_mask', '#121212', rough=0.55)
    slot = L.material('tv_slot', '#070707', rough=0.9)
    btn = L.material('tv_button', '#1d1c1b', rough=0.4)
    badge = L.material('tv_badge', '#a9a8a2', rough=0.3, metal=0.8)
    led = L.material('tv_led', '#8a1a12', rough=0.25)
    tlabel = L.material('tv_label', '#8e897c', rough=0.7)
    screen = L.material('screen', '#14191a', rough=0.08)
    vcr = L.material('vcr_body', '#1f1f1f', rough=0.35)
    vcrf = L.material('vcr_front', '#8c8b86', rough=0.3, metal=0.6)
    disp = L.material('vcr_display', '#081008', rough=0.2)
    tape = L.material('vhs_tape', '#161616', rough=0.4)
    label = L.material('vhs_label', '#e9e3cf', rough=0.7)
    cable = L.material('tv_cable', '#121212', rough=0.5)
    strap = L.material('cart_strap', '#1a1b1d', rough=0.85)
    L.wear(steel, mottle=0.10, mottle_scale=5.0, grime='#22211f', cav_dist=0.03, cav_amt=0.5, floor_h=0.2,
           floor_amt=0.4, chip='#7d7f80', chip_edge=0.004, chip_amt=0.8, chip_thresh=0.55, speckle=0.3)
    L.wear(case, mottle=0.12, mottle_scale=6.0, grime='#5a5446', cav_dist=0.02, cav_amt=0.5, speckle=0.3, chip=None)
    L.wear(bezel, mottle=0.10, mottle_scale=8.0, grime='#5a5446', cav_dist=0.015, cav_amt=0.5, speckle=0.25, chip=None)
    L.wear(vcr, mottle=0.10, mottle_scale=6.0, grime='#4a463c', cav_dist=0.02, cav_amt=0.4, speckle=0.2, chip=None)

    p = []
    hw, hd = W / 2, DPT / 2
    # posts: round tube at the corners, each on a swivel caster
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.02), sy * (hd - 0.02)
            p.append(L.cylinder(0.0135, TOPZ + 0.02 - 0.1, (x, y, (TOPZ + 0.02 + 0.1) / 2), mat=steel, segs=12,
                                bev=0.002))
            p.append(L.cylinder(0.016, 0.006, (x, y, TOPZ + 0.023), mat=rubber, segs=12, bev=0.002))   # end cap
            # caster: mounting plate, swivel crown, fork legs, wheel, axle bolt
            p.append(L.box_mm(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.094, 0.1, caster, bev=0.0015, seg=1))
            p.append(L.cylinder(0.022, 0.01, (x, y, 0.088), mat=caster, segs=14, bev=0.002))
            p.append(L.box_mm(x - 0.019, x + 0.019, y - 0.016, y + 0.03, 0.074, 0.083, caster, bev=0.002, seg=1))
            for k in (-1, 1):
                p.append(L.box_mm(x + k * 0.0165 - 0.0015, x + k * 0.0165 + 0.0015, y - 0.004, y + 0.03, 0.03, 0.078,
                                  caster, bev=0.001, seg=1))
            wy = y + 0.016
            p.append(L.cylinder(0.037, 0.024, (x, wy, 0.037), rot=(0, 90, 0), mat=rubber, segs=18, bev=0.005, bseg=2))
            p.append(L.cylinder(0.018, 0.026, (x, wy, 0.037), rot=(0, 90, 0), mat=caster, segs=12, bev=0.001))
            p.append(L.cylinder(0.005, 0.04, (x, wy, 0.037), rot=(0, 90, 0), mat=caster, segs=8))
    # shelves: a pressed tray with a folded lip and rolled front and back edges
    for z in SH:
        p.append(L.box_mm(-hw, hw, -hd, hd, z - 0.004, z, steel, bev=0.002, seg=1))
        for sy in (-1, 1):
            p.append(L.cylinder(0.008, W - 0.004, (0, sy * (hd - 0.008), z + 0.002), rot=(0, 90, 0), mat=steel, segs=12,
                                bev=0.002))
            y0, y1 = (hd - 0.004, hd) if sy > 0 else (-hd, -hd + 0.004)
            p.append(L.box_mm(-hw, hw, y0, y1, z - 0.03, z - 0.004, steel, bev=0.0015, seg=1))
        for sx in (-1, 1):
            x0, x1 = (hw - 0.004, hw) if sx > 0 else (-hw, -hw + 0.004)
            p.append(L.box_mm(x0, x1, -hd + 0.01, hd - 0.01, z - 0.03, z + 0.01, steel, bev=0.0015, seg=1))

    # the television
    m = {'front': bezel, 'shell': case, 'rear': case, 'slot': slot, 'label': tlabel, 'rubber': rubber,
         'screen': screen, 'mask': mask, 'button': btn, 'led': led, 'badge': badge}
    tv = TV.crt(p, m, cx=0.0, W=TVW, H=TVH, z0=TVZ, fy=FY, depth=TVD, scx=-0.03, scz=TOPZ + 0.002 + 0.075 + SZ / 2 + 0.01,
                sx=SX, sz=SZ, feet_h=TVZ - TOPZ)
    # a strap over the back of the set, buckled to the top shelf's side lips
    ys = FY + 0.31
    shw, top = tv['section'](ys)
    path = [(-hw + 0.004, ys, TOPZ - 0.02), (-hw + 0.004, ys, TOPZ + 0.012), (-shw - 0.006, ys, TOPZ + 0.12),
            (-shw - 0.006, ys, top - 0.035), (-shw + 0.035, ys, top + 0.005), (shw - 0.035, ys, top + 0.005),
            (shw + 0.006, ys, top - 0.035), (shw + 0.006, ys, TOPZ + 0.12), (hw - 0.004, ys, TOPZ + 0.012),
            (hw - 0.004, ys, TOPZ - 0.02)]
    st = L.sweep(path, 0.0025, sides=8, mat=strap, fillet=0.02)

    def flat(v):
        v.y = ys + (v.y - ys) * 7.0
        return v
    L.deform(st, flat)
    p.append(st)
    for sx in (-1, 1):
        p.append(L.box_mm(sx * hw - 0.006, sx * hw + 0.006, ys - 0.022, ys + 0.022, TOPZ - 0.012, TOPZ + 0.01, caster,
                          bev=0.002, seg=1))
    # front corner brackets: bent steel tabs bolted to the shelf, hooked over the feet
    for sx in (-1, 1):
        x = sx * (TVW / 2 - 0.04)
        p.append(L.box_mm(x - 0.02, x + 0.02, FY - 0.016, FY - 0.004, TOPZ, TOPZ + 0.028, steel, bev=0.002, seg=1))
        p.append(L.cylinder(0.005, 0.004, (x, FY - 0.017, TOPZ + 0.014), rot=(90, 0, 0), mat=caster, segs=8))

    # VCR on the middle shelf
    vz = SH[1]
    p.append(L.box_mm(-0.18, 0.18, -0.15, 0.13, vz + 0.005, vz + 0.093, vcr, bev=0.004, seg=2))
    p.append(L.box_mm(-0.178, 0.178, -0.154, -0.148, vz + 0.011, vz + 0.087, vcrf, bev=0.002, seg=1))
    for (x, y) in ((-0.16, -0.13), (0.16, -0.13), (-0.16, 0.11), (0.16, 0.11)):
        p.append(L.cylinder(0.01, 0.005, (x, y, vz + 0.0025), mat=rubber, segs=8))
    # cassette slot with the tape pushed most of the way in
    p.append(L.box_mm(-0.105, 0.105, -0.157, -0.150, vz + 0.045, vz + 0.073, tape, bev=0.001, seg=1))
    p.append(L.box_mm(-0.094, 0.094, -0.17, -0.150, vz + 0.047, vz + 0.071, tape, bev=0.002, seg=1))
    p.append(L.box_mm(-0.06, 0.06, -0.1705, -0.169, vz + 0.051, vz + 0.067, label, bev=0.0, seg=1))
    dsp = L.grid_plane(0.07, 0.016, 1, 1, mat=disp)
    L.set_uv_planar(dsp)
    L.place(dsp, (0.11, -0.1585, vz + 0.06), (90, 0, 0))
    p.append(dsp)
    for i in range(5):
        x = 0.05 + i * 0.022
        p.append(L.box_mm(x, x + 0.016, -0.161, -0.152, vz + 0.022, vz + 0.033, vcrf, bev=0.002, seg=2))
    p.append(L.box_mm(-0.165, -0.13, -0.161, -0.152, vz + 0.022, vz + 0.033, vcr, bev=0.002, seg=2))   # power
    # an empty tape sleeve on the bottom shelf
    p.append(L.box_mm(-0.2, -0.01, -0.06, 0.05, SH[0], SH[0] + 0.026, label, bev=0.003, seg=1))
    # cables: VCR -> TV, TV power down the back to the floor
    back = tv['back_y']
    p.append(L.sweep([(0.12, 0.13, vz + 0.05), (0.14, 0.2, vz + 0.1), (0.13, 0.215, TOPZ - 0.05),
                      (0.1, back - 0.02, TVZ + 0.17), (0.08, back - 0.03, TVZ + 0.17)], 0.004, sides=6, mat=cable,
                     fillet=0.05))
    p.append(L.sweep([(-0.06, back - 0.03, TVZ + 0.14), (-0.08, back + 0.01, TVZ + 0.12), (-0.12, 0.25, TVZ + 0.02),
                      (-0.2, 0.26, 0.6), (-0.26, 0.27, 0.15), (-0.3, 0.33, 0.006), (-0.36, 0.55, 0.006)], 0.0035,
                     sides=6, mat=cable, fillet=0.06))
    ob = L.join(p, 'tv_cart')
    return {
        'objects': [ob],
        'special': ('screen', 'vcr_display'),
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 18}, {'az': 150, 'el': 20},
                              {'az': -20, 'el': 5, 'zoom': 2.2, 'target': (0.0, -0.2, 1.1)}]},
    }
