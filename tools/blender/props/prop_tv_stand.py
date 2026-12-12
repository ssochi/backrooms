"""
tv_stand - a 1980s 20" colour CRT television on a low walnut-effect TV cabinet
(0.75 x 0.45 x 1.03 m overall). The set (props_lib_tv.crt): a rounded
wood-grain vinyl cabinet, a moulded silver-grey front mask with the convex screen set back
in a black inner bezel, a control column on the right (power button, red LED, two rotary
knobs, speaker slots), channel buttons and a plain badge under the screen, a tapered black
rear housing with vent slots, rubber feet, power lead down the back to the floor. The cabinet: veneered top and sides on a
recessed plinth, a shelf inside, a frameless smoked-glass door hinged on the left with a
chrome knob; behind it a silver front-loading VCR on the shelf and VHS tapes in sleeves
standing and lying on the bottom.

Origin: floor, centre of the cabinet. Front (screen) faces -Y.
Materials of note:
  screen       CRT glass, UV 0..1 across the visible screen (0.40 x 0.30 m, centre at
               (-0.05, 0.815) Blender = glTF (-0.05, 0.815, ~0.21)), dark grey, no AO
  stand_glass  the smoked glass door (alpha blend)
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH
import props_lib_tv as TV

SW, SD, SH = 0.75, 0.45, 0.56          # stand
TV_W, TV_H = 0.56, 0.46
TVZ = SH + 0.015                       # TV case bottom (on its feet)
FY = -0.205                            # TV front (bezel face)
SX, SZ = 0.40, 0.30                    # visible screen
SCX, SCZ = -0.05, TVZ + 0.245          # screen centre


def build():
    veneer = LH.wood('stand_walnut', base='#4a2e1c', dark='#24130a', light='#6a4630', rough=0.4, grain=0.55,
                     grime='#1d120a', chip='#8a6a4c', chip_thresh=0.6, floor_h=0.12,
                     extra=[(LC.dust_mask(0.5, scale=8.0, nz0=0.6, nz1=0.95), '#8c8374')])
    dark = L.material('stand_dark', '#1c1410', rough=0.8)
    L.wear(dark, mottle=0.15, mottle_scale=10.0, grime='#0c0806', cav_dist=0.05, cav_amt=0.4)
    glass = LH.glass('stand_glass', '#101311', alpha=0.42, rough=0.05)
    chrome = L.material('stand_chrome', '#c9c9c4', rough=0.18, metal=1.0)
    L.wear(chrome, mottle=0.3, mottle_scale=50.0, grime='#4a453c', cav_dist=0.006, cav_amt=0.5, speckle=0.3)
    vinyl = LH.wood('tv_woodgrain', base='#5b3a22', dark='#31190b', light='#7a5234', rough=0.5, grain=0.6,
                    grime='#2a1a0f', chip=None, floor_h=0.0, scale=14.0,
                    extra=[(LC.dust_mask(0.6, scale=6.0, nz0=0.6, nz1=0.95), '#8f8778')])
    silver = L.material('tv_silver', '#9a9a96', rough=0.35, metal=0.55)
    L.wear(silver, mottle=0.12, mottle_scale=20.0, grime='#4a4842', cav_dist=0.01, cav_amt=0.6, speckle=0.35,
           extra=[(LC.dust_mask(0.4, scale=12.0, nz0=0.5, nz1=0.9), '#8e8a80')])
    black = L.material('tv_black', '#1a1715', rough=0.45)
    L.wear(black, mottle=0.12, mottle_scale=12.0, grime='#3b362e', cav_dist=0.02, cav_amt=0.5, speckle=0.25,
           extra=[(LC.dust_mask(0.7, scale=8.0, nz0=0.5, nz1=0.9), '#77726a')])
    screen = L.material('screen', '#1b1e1d', rough=0.08)
    led = L.material('tv_led', '#8a1a12', rough=0.25)
    mask = L.material('tv_mask', '#121212', rough=0.55)
    slot = L.material('tv_slot', '#070707', rough=0.9)
    vcr_s = L.material('vcr_silver', '#b2b1ab', rough=0.3, metal=0.6)
    L.wear(vcr_s, mottle=0.1, mottle_scale=20.0, grime='#55524a', cav_dist=0.008, cav_amt=0.6, speckle=0.3)
    vcr_b = L.material('vcr_black', '#151414', rough=0.4)
    sleeve = L.material('vhs_sleeve', '#1a1a1c', rough=0.55)
    label = L.material('vhs_label', '#e4ddc8', rough=0.75)
    L.wear(label, mottle=0.2, mottle_scale=60.0, grime='#8a7d62', cav_dist=0.005, cav_amt=0.3)
    rubber = L.material('tv_rubber', '#121212', rough=0.85)
    cable = L.material('tv_cable', '#141313', rough=0.5)

    p = []

    def V(ob, axis='x'):
        LH.set_grain(ob, axis)
        p.append(ob)
        return ob

    hw, hd = SW / 2, SD / 2
    # ------------------------------------------------------------- cabinet
    V(L.box_mm(-hw, hw, -hd, hd, SH - 0.022, SH, veneer, bev=0.004, seg=2))
    for sx in (-1, 1):
        V(L.box_mm(sx * (hw - 0.018), sx * hw, -hd + 0.004, hd - 0.004, 0.05, SH - 0.022, veneer, bev=0.002, seg=1),
          'z')
    V(L.box_mm(-hw + 0.018, hw - 0.018, -hd + 0.004, hd - 0.01, 0.05, 0.068, veneer, bev=0.002, seg=1))
    p.append(L.box_mm(-hw + 0.03, hw - 0.03, -hd + 0.035, hd - 0.03, 0.0, 0.05, dark, bev=0.002, seg=1))
    p.append(L.lowres(L.box_mm(-hw + 0.018, hw - 0.018, hd - 0.01, hd - 0.004, 0.068, SH - 0.022, dark, bev=0.0), 0.4))
    V(L.box_mm(-hw + 0.018, hw - 0.018, -hd + 0.02, hd - 0.01, 0.29, 0.308, veneer, bev=0.002, seg=1))
    # smoked glass door (frameless, hinge pins at the left) + chrome knob
    gy0, gy1 = -hd - 0.007, -hd - 0.001
    p.append(L.box_mm(-hw + 0.02, hw - 0.02, gy0, gy1, 0.072, SH - 0.026, glass, bev=0.0015, seg=1))
    for (z0, z1) in ((0.068, 0.088), (SH - 0.046, SH - 0.026)):
        p.append(L.box_mm(-hw + 0.012, -hw + 0.05, gy0 - 0.003, gy1, z0, z1, chrome, bev=0.0015, seg=1))
    p.append(L.cylinder(0.011, 0.016, (hw - 0.06, gy0 - 0.008, 0.30), rot=(90, 0, 0), mat=chrome, segs=12,
                        bev=0.003, bseg=2))
    # VCR on the shelf: black case, brushed silver front, cassette flap, piano keys, display
    vz = 0.308
    p.append(L.box_mm(-0.19, 0.19, -0.17, 0.14, vz + 0.006, vz + 0.095, vcr_b, bev=0.003, seg=1))
    p.append(L.box_mm(-0.188, 0.188, -0.176, -0.17, vz + 0.008, vz + 0.093, vcr_s, bev=0.002, seg=1))
    p.append(L.box_mm(-0.17, -0.01, -0.179, -0.175, vz + 0.045, vz + 0.078, vcr_b, bev=0.0015, seg=1))   # flap
    for i in range(6):
        x = -0.165 + i * 0.026
        p.append(L.box_mm(x, x + 0.022, -0.183, -0.174, vz + 0.016, vz + 0.034, vcr_s, bev=0.0025, seg=1))
    p.append(L.box_mm(0.03, 0.12, -0.178, -0.175, vz + 0.055, vz + 0.075, vcr_b, bev=0.001, seg=1))      # display
    for i in range(3):
        p.append(L.cylinder(0.006, 0.008, (0.145 + i * 0.0, -0.178, vz + 0.025 + i * 0.022), rot=(90, 0, 0),
                            mat=vcr_b, segs=8))
    for (x, y) in ((-0.17, -0.15), (0.17, -0.15), (-0.17, 0.12), (0.17, 0.12)):
        p.append(L.cylinder(0.012, 0.006, (x, y, vz + 0.003), mat=rubber, segs=8))
    # VHS tapes in sleeves on the bottom: five standing, two lying
    bz = 0.068
    for i in range(5):
        x = -0.33 + i * 0.027
        sl = L.box_mm(0.0, 0.025, 0.0, 0.105, 0.0, 0.19, sleeve, bev=0.0015, seg=1)
        lb = L.box_mm(0.003, 0.022, -0.0008, 0.0, 0.03, 0.16, label, bev=0.0)
        for o in (sl, lb):
            if i < 4:
                LH.put(o, (x, -0.17, bz))
            else:       # leaning left against the fourth, resting on its bottom-left edge
                px = -0.33 + 3 * 0.027 + 0.025 + 0.19 * math.sin(math.radians(8.0))
                LH.put(o, (px, -0.17, bz), (0, -8.0, 0))
            p.append(o)
    for k, (x, turn) in enumerate(((0.05, 6.0), (0.06, -3.0))):
        sl = L.box_mm(-0.095, 0.095, -0.0525, 0.0525, 0.0, 0.025, sleeve, bev=0.0015, seg=1)
        lb = L.box_mm(-0.065, 0.065, -0.0533, -0.0525, 0.004, 0.021, label, bev=0.0)
        for o in (sl, lb):
            LH.put(o, (x, -0.11, bz + k * 0.025), (0, 0, turn))
            p.append(o)

    # ------------------------------------------------------------- the television
    # (props_lib_tv.crt: wood-grain wrapped cabinet, silver front mask, black rear housing)
    m = {'front': silver, 'shell': vinyl, 'rear': black, 'slot': slot, 'label': label, 'rubber': rubber,
         'screen': screen, 'mask': mask, 'button': black, 'led': led, 'badge': silver}
    tv = TV.crt(p, m, cx=-0.015, W=TV_W, H=TV_H, z0=TVZ, fy=FY, depth=0.42, scx=SCX, scz=SCZ, sx=SX, sz=SZ,
                feet_h=TVZ - SH, shell_d=0.2)
    LH.set_grain(tv['shell'], 'y')
    # power lead out of the back, down behind the cabinet and along the floor behind it
    back = tv['back_y']
    p.append(L.sweep([(0.06, back - 0.01, TVZ + 0.16), (0.08, back + 0.03, TVZ + 0.14), (0.12, 0.258, SH - 0.05),
                      (0.14, 0.255, 0.25), (0.16, 0.258, 0.03), (0.20, 0.262, 0.0036), (0.34, 0.256, 0.0036)], 0.0035,
                     sides=6, mat=cable, fillet=0.04))
    ob = L.join(p, 'tv_stand')
    return {
        'objects': [ob],
        'special': ('screen',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 15}, {'az': -15, 'el': 2, 'zoom': 2.0, 'target': (0.0, -0.2, 0.3)},
                              {'az': 145, 'el': 22}]},
    }
