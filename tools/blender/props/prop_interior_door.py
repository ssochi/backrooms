"""
interior_door - a four-panel interior door (leaf 0.80 x 2.00 x 0.04 m) in a white-painted
wooden frame: dark-brown stained and varnished pine (stiles, rails, muntin; two tall upper
and two lower raised-and-fielded panels with ogee mouldings on both faces), brass round
knob on a round rose and, below it, a separate brass escutcheon with a real bit-key keyhole
(10 mm round top over a tapered slot, 22 mm tall) cut right through the escutcheons and
the lock stile, so light shows through. Frame: 20 mm jamb linings through a 15 cm wall,
12 mm stops, moulded 70 mm casings on both faces (inner edge 5 mm back from the jamb),
three brass butt hinges (knuckles on the back), brass strike plate. Worn: hand grime round
the knob and on the lock stile, kick scuffs on the bottom rail, the varnish dulled; the
white trim yellowed, chipped at the floor, grubby on the latch side.

Origin: floor, door centre; y = 0 is the wall's front surface (Blender; glTF z = 0), the
wall runs back to y = +0.15 (glTF z = -0.15). Front faces -Y (glTF +Z).
Nodes:
  door_frame  jambs, stops, casings (front y -0.018..0, back 0.15..0.168), strike, knuckles
  door_leaf   leaf + knobs, roses, escutcheons. Origin = hinge axis at (-0.402, 0.150, 0)
              Blender = glTF translation (-0.402, 0, -0.150), hinges on the left seen
              from the front. door_leaf.rotation.y > 0 (glTF / three.js, about +Y) swings
              it away from the front into the room behind (it opens away from the player
              on the front side); it clears the back casing up to ~100 deg.
Keyhole centre: x 0.340, 0.878 m above the floor; knob centre 0.950 m.
"""
import bpy
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

LW, LH_, LT = 0.80, 2.00, 0.040          # leaf
Z0 = 0.008                               # floor gap
LY0, LY1 = 0.106, 0.146                  # leaf faces (front, back)
WALL = 0.15
OX = LW / 2 + 0.003                      # jamb inner face (half opening)
OH = Z0 + LH_ + 0.003                    # head jamb underside
CI = OX + 0.005                          # casing inner edge (5 mm reveal)
CW = 0.070                               # casing width
PIVOT = (-(LW / 2) - 0.002, WALL, 0.0)
KX, KZ, KNOB_Z = 0.340, 0.878, 0.950     # keyhole / knob

CASING = [(CW, 0.0), (CW, 0.015), (CW - 0.003, 0.0185), (CW - 0.008, 0.019), (CW - 0.011, 0.016),
          (CW - 0.013, 0.013), (0.040, 0.0115), (0.020, 0.0095), (0.010, 0.0105), (0.006, 0.012), (0.003, 0.0115),
          (0.0005, 0.009), (0.0, 0.005), (0.0, 0.0)]
# panel sticking: ogee from the stile face down onto the panel margin (s < 0 = over the panel)
STICK = [(0.0, 0.012), (-0.002, 0.012), (-0.004, 0.0105), (-0.0055, 0.008), (-0.0075, 0.0055), (-0.0105, 0.004),
         (-0.013, 0.0025), (-0.015, 0.0)]


def panel(x0, x1, z0, z1, mat):
    """raised-and-fielded panel filling the opening, faces at the leaf's front and back:
    margin 12 mm behind the stile faces, field rising to 6 mm behind them"""
    inset = 0.032
    ym, yf = 0.012, 0.006
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    loops = [L.rect_loop_xz(w - 2 * inset, h - 2 * inset, LY0 + yf, cx, cz),
             L.rect_loop_xz(w, h, LY0 + ym, cx, cz),
             L.rect_loop_xz(w, h, LY1 - ym, cx, cz),
             L.rect_loop_xz(w - 2 * inset, h - 2 * inset, LY1 - yf, cx, cz)]
    ob = L.loft(loops, mat, sharp=30)
    return ob


def build():
    wood = LH.wood('door_wood', base='#3e2414', dark='#1c0e06', light='#5a3720', rough=0.38, grain=0.6,
                   grime='#160c06', chip='#7a5534', chip_thresh=0.6, floor_h=0.25,
                   extra=[(LC.spot_mask((KX, LY0, KNOB_Z), 0.13, amount=0.6), '#1a0f08'),
                          (LC.spot_mask((KX, LY1, KNOB_Z), 0.13, amount=0.5), '#1a0f08'),
                          (LC.box_mask((-0.4, -0.02, 0.008), (0.4, 0.2, 0.18), soft=0.03, amount=0.5,
                                       noise_scale=30.0, noise_amt=0.9), '#5c4632'),
                          (LC.dust_mask(0.45, scale=8.0, nz0=0.6, nz1=0.95), '#857b6c')])
    trim = L.material('door_trim', '#e3dccb', rough=0.42)

    def latch_grime(nb, pos):
        x, y, z = nb.xyz(pos)
        fx = nb.remap(x, OX - 0.02, OX + 0.05)
        fz = nb.remap(nb.math('ABSOLUTE', nb.sub(z, 1.1)), 0.35, 0.7, 1.0, 0.0)
        return nb.mul(nb.mul(fx, fz), nb.remap(nb.noise(pos, scale=12.0, detail=4.0), 0.35, 0.7, 0.2, 0.6))
    L.wear(trim, mottle=0.12, mottle_scale=3.0, grime='#8a7e66', cav_dist=0.02, cav_amt=0.6, floor_h=0.18,
           floor_amt=0.55, chip='#8a6e52', chip_edge=0.003, chip_amt=1.0, chip_thresh=0.55, speckle=0.3, streak=0.1,
           extra=[(latch_grime, '#7a6e5a'), (LC.dust_mask(0.5, scale=10.0, nz0=0.6, nz1=0.95), '#9b9384')])
    brass = L.material('door_brass', '#b58e48', rough=0.28, metal=1.0)
    L.wear(brass, mottle=0.4, mottle_scale=30.0, grime='#3b2c16', cav_dist=0.006, cav_amt=0.8, speckle=0.4,
           streak=0.1)

    # ------------------------------------------------------------- frame
    fr = []
    for sx in (-1, 1):
        fr.append(L.lowres(L.box_mm(*sorted((sx * OX, sx * (OX + 0.02))), 0.0, WALL, 0.0, OH + 0.02, trim, bev=0.0015,
                                    seg=1), 0.6))
        fr.append(L.box_mm(*sorted((sx * (OX - 0.012), sx * OX)), LY0 - 0.030, LY0, 0.0, OH, trim, bev=0.0015,
                           seg=1))
    fr.append(L.lowres(L.box_mm(-OX - 0.02, OX + 0.02, 0.0, WALL, OH, OH + 0.02, trim, bev=0.0015, seg=1), 0.6))
    fr.append(L.box_mm(-OX, OX, LY0 - 0.030, LY0, OH - 0.012, OH, trim, bev=0.0015, seg=1))
    front_path = [(CI, 0.0, 0.0), (CI, 0.0, OH + 0.005), (-CI, 0.0, OH + 0.005), (-CI, 0.0, 0.0)]
    fr.append(LH.profile_sweep(front_path, CASING, n=(0, -1, 0), mat=trim, name='casing'))
    back_path = [(-CI, WALL, 0.0), (-CI, WALL, OH + 0.005), (CI, WALL, OH + 0.005), (CI, WALL, 0.0)]
    fr.append(L.lowres(LH.profile_sweep(back_path, CASING, n=(0, 1, 0), mat=trim, name='casing_back'), 0.5))
    # strike plate on the latch jamb, hinge knuckles (frame half)
    fr.append(L.box_mm(OX - 0.001, OX + 0.0005, LY0 + 0.004, LY0 + 0.030, KNOB_Z - 0.035, KNOB_Z + 0.035, brass,
                       bev=0.0005, seg=1))
    for zc in (0.25, 1.05, 1.80):
        for dz in (-0.03, 0.03):
            fr.append(L.cylinder(0.0062, 0.03, (PIVOT[0], PIVOT[1], zc + dz), mat=brass, segs=10, bev=0.001))
        fr.append(L.cylinder(0.0045, 0.004, (PIVOT[0], PIVOT[1], zc + 0.047), mat=brass, segs=8))
        fr.append(L.cylinder(0.0045, 0.004, (PIVOT[0], PIVOT[1], zc - 0.047), mat=brass, segs=8))
    frame = L.join(fr, 'door_frame')

    # ------------------------------------------------------------- leaf
    lf = []

    def V(ob, axis='x'):
        LH.set_grain(ob, axis)
        lf.append(ob)
        return ob
    SW_ = 0.115                    # stile width
    TOPR = (Z0 + LH_ - 0.12, Z0 + LH_)
    LOCKR = (0.86, 1.06)
    BOTR = (Z0, Z0 + 0.22)
    MX = 0.05                      # half muntin
    V(L.box_mm(-LW / 2, -LW / 2 + SW_, LY0, LY1, Z0, Z0 + LH_, wood, bev=0.002, seg=1), 'z')
    lock_stile = L.box_mm(LW / 2 - SW_, LW / 2, LY0, LY1, Z0, Z0 + LH_, wood, bev=0.002, seg=1)
    for (z0, z1) in (TOPR, LOCKR, BOTR):
        V(L.box_mm(-LW / 2 + SW_, LW / 2 - SW_, LY0, LY1, z0, z1, wood, bev=0.002, seg=1))
    for (z0, z1) in ((BOTR[1], LOCKR[0]), (LOCKR[1], TOPR[0])):
        V(L.box_mm(-MX, MX, LY0, LY1, z0, z1, wood, bev=0.002, seg=1), 'z')
    for (z0, z1) in ((BOTR[1], LOCKR[0]), (LOCKR[1], TOPR[0])):
        for (x0, x1) in ((-LW / 2 + SW_, -MX), (MX, LW / 2 - SW_)):
            pn = panel(x0, x1, z0, z1, wood)
            LH.set_grain(pn, 'z')
            lf.append(pn)
            for (y0, fac) in ((LY0 + 0.012, -1), (LY1 - 0.012, 1)):
                m = LH.frame_mould(x1 - x0, z1 - z0, STICK, cx=(x0 + x1) / 2, cz=(z0 + z1) / 2, y0=y0, mat=wood,
                                   facing=fac, name='sticking')
                LH.set_grain(m, 'z')
                lf.append(m)
    # hardware: knob on a rose (both faces), separate keyhole escutcheons
    knob = [(0.0, 0.0), (0.008, 0.0), (0.008, 0.012), (0.011, 0.02), (0.022, 0.034), (0.027, 0.045), (0.027, 0.052),
            (0.022, 0.06), (0.012, 0.064), (0.0, 0.065)]
    rose = [(0.0, 0.0), (0.027, 0.0), (0.027, 0.003), (0.022, 0.007), (0.010, 0.009), (0.0, 0.009)]
    esc_parts = []
    for (yface, d) in ((LY0, -1), (LY1, 1)):
        rot = (90, 0, 0) if d < 0 else (-90, 0, 0)
        lf.append(L.lathe(knob, segs=16, mat=brass, loc=(KX, yface, KNOB_Z), rot=rot, sharp=50))
        lf.append(L.lathe(rose, segs=16, mat=brass, loc=(KX, yface, KNOB_Z), rot=rot, sharp=50))
        esc = L.lathe([(0.0, 0.0), (0.017, 0.0), (0.017, 0.0015), (0.0145, 0.003), (0.0, 0.003)], segs=16, mat=brass,
                      loc=(KX, yface, KZ), rot=rot, sharp=50)
        esc_parts.append(esc)
    cutter = LH.keyhole_cutter(KX, KZ + 0.005, LY0 - 0.02, LY1 + 0.02)
    for ob in esc_parts + [lock_stile]:
        LH.boolean_cut(ob, cutter)
    bpy.data.objects.remove(cutter, do_unlink=True)
    LH.set_grain(lock_stile, 'z')
    lf.append(lock_stile)
    lf += esc_parts
    # leaf halves of the hinges (knuckle segments between the frame's)
    for zc in (0.25, 1.05, 1.80):
        lf.append(L.cylinder(0.0062, 0.03, (PIVOT[0], PIVOT[1], zc), mat=brass, segs=10, bev=0.001))
    leaf = L.join(lf, 'door_leaf', origin=PIVOT)
    return {
        'objects': [frame, leaf],
        'env': 'door',
        'hole': (-OX - 0.02, OX + 0.02, -1.0, OH + 0.02),
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'floor_z': 0.0,
                    'views': [{'az': -28, 'el': 8},
                              {'az': 12, 'el': 4, 'zoom': 5.0, 'target': (KX, 0.08, 0.91)},
                              {'az': 32, 'el': 12, 'pose': {'door_leaf': ('Z', 70)}}]},
    }
