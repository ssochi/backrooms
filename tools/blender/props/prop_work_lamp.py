"""
work_lamp - expedition 500 W halogen work light on a telescoping tripod stand.

Head: yellow die-cast housing 0.25 x 0.20 x 0.12 m (tapered, finned back), front frame
with the tempered front glass (material "lens": UV 0..1 across the glass, no AO; the
game drives its emission), wire guard (frame loop, six vertical wires, one cross wire),
carry handle with a black grip, cable gland under the back. It sits in a black U-yoke
with star knobs, tilted 17 degrees down.
Stand: black, three splayed legs (rubber feet on a 0.47 m radius, one leg forward under
the beam), brace struts on a sliding collar, three-section telescoping mast (steel inner
sections, lock collars with knobs). An orange cable leaves the head, is strapped down the
back of the mast, drops to the floor and trails 0.6 m out behind the stand.

Origin: floor, centre of the stand. Front faces -Y (glTF +Z).
  head centre / tilt pivot  (0, 0, 1.75)          glTF (0, 1.75, 0)
  beam axis                 (0, -cos17, -sin17)   glTF (0, -0.292, 0.956)
  lens centre               (0, -0.043, 1.737)    glTF (0, 1.737, 0.043)
  cable end on the floor    (0.13, 0.80, 0.0045)  glTF (0.13, 0.0045, -0.80), heading glTF -Z
"""
import math

from mathutils import Matrix, Vector

import props_lib as L

HC = Vector((0.0, 0.0, 1.75))      # head centre = tilt pivot
TILT = 17.0                        # degrees below horizontal
HINGE_Z = 0.60                     # leg hinge collar
BRACE_Z = 0.38                     # brace collar
FOOT_R = 0.47
RC = 0.0045                        # cable radius
YOKE_Z = HC.z - 0.135              # yoke cross bar (centre)


def head_matrix():
    return Matrix.Translation(HC) @ Matrix.Rotation(math.radians(TILT), 4, 'X')


def build():
    paint = L.material('lamp_paint', '#e8a40c', rough=0.45)
    black = L.material('lamp_black', '#1c1c1b', rough=0.55)
    steel = L.material('lamp_steel', '#b2b2ac', rough=0.32, metal=0.9)
    cable = L.material('lamp_cable', '#d4561a', rough=0.6)
    lens = L.material('lens', '#d5d2c8', rough=0.15)

    def heat(nb, pos):
        # browned paint on the top of the head above the glass (halogen heat)
        x, y, z = nb.xyz(pos)
        m = nb.mul(nb.remap(z, HC.z + 0.05, HC.z + 0.085), nb.remap(y, HC.y + 0.01, HC.y - 0.06))
        m = nb.mul(m, nb.remap(nb.math('ABSOLUTE', x), 0.11, 0.06))
        return nb.mul(m, nb.remap(nb.noise(pos, scale=25.0, detail=4.0), 0.3, 0.7, 0.45, 0.85))

    L.wear(paint, mottle=0.08, mottle_scale=12.0, grime='#4b3c22', cav_dist=0.02, cav_amt=0.55, chip='#4c4b47',
           chip_edge=0.003, chip_amt=0.9, chip_scale=40.0, chip_thresh=0.6, speckle=0.3, extra=[(heat, '#6e4a1e')])
    L.wear(black, mottle=0.08, mottle_scale=10.0, grime='#3a372f', cav_dist=0.03, cav_amt=0.35, floor_h=0.12,
           floor_amt=0.5, chip='#6a6a64', chip_edge=0.002, chip_amt=0.7, chip_thresh=0.58, speckle=0.25)
    L.wear(steel, mottle=0.2, mottle_scale=25.0, grime='#45413a', cav_dist=0.02, cav_amt=0.35, speckle=0.3)
    L.wear(cable, mottle=0.12, mottle_scale=15.0, grime='#3c3026', cav_dist=0.02, cav_amt=0.25, floor_h=0.05,
           floor_amt=0.55)

    p = []
    # ================================================================= head (built around the pivot, then tilted)
    h = []
    loops = [L.rect_loop_xz(0.250, 0.200, -0.040, r=0.014, segs=3),
             L.rect_loop_xz(0.244, 0.194, -0.008, r=0.016, segs=3),
             L.rect_loop_xz(0.222, 0.172, 0.030, r=0.020, segs=3),
             L.rect_loop_xz(0.190, 0.140, 0.050, r=0.024, segs=3)]
    h.append(L.loft(loops, paint, sharp=40, name='housing'))
    for i in range(6):                                                   # cooling fins on the back
        x = -0.075 + 0.03 * i
        h.append(L.box_mm(x - 0.002, x + 0.002, 0.046, 0.061, -0.052, 0.052, paint, bev=0))
    # front frame + glass, recessed 5 mm
    fr = L.ring_prism(L.rounded_rect(0.256, 0.206, 0.016, 3), L.rounded_rect(0.214, 0.164, 0.008, 3), 0.0385,
                      0.0505, paint, bev=0.0025, seg=1)
    h.append(L.place(fr, (0, 0, 0), (90, 0, 0)))                         # local +Z -> -Y
    h.append(L.grid_plane(0.220, 0.170, 1, 1, loc=(0, -0.045, 0), rot=(90, 0, 0), mat=lens))
    for x in (-0.095, 0.095):                                            # frame screws
        h.append(L.cylinder(0.0045, 0.003, (x, -0.0515, -0.093), rot=(90, 0, 0), mat=steel, segs=6))
    # wire guard: frame loop on four standoffs, six vertical wires, one cross wire
    gy = -0.059
    h.append(L.sweep([(x, gy, z) for (x, z) in L.rounded_rect(0.232, 0.182, 0.014, 2)], 0.0026, sides=6,
                     closed=True, mat=steel, name='guard_loop'))
    for i in range(6):
        x = -0.0825 + 0.033 * i
        h.append(L.rod((x, gy - 0.0005, -0.0905), (x, gy - 0.0005, 0.0905), 0.0019, steel, segs=5))
    h.append(L.rod((-0.1155, gy - 0.0040, 0.0), (0.1155, gy - 0.0040, 0.0), 0.0019, steel, segs=5))
    for x in (-0.1155, 0.1155):
        for z in (-0.055, 0.055):
            h.append(L.rod((x, -0.050, z), (x, gy, z), 0.0022, steel, segs=5))
    # carry handle: steel loop into two bosses on the top, black grip
    hz = 0.142
    h.append(L.sweep([(-0.075, -0.004, 0.088), (-0.075, -0.004, hz), (0.075, -0.004, hz), (0.075, -0.004, 0.088)],
                     0.0050, sides=6, mat=steel, fillet=0.022, fillet_segs=3, name='handle'))
    h.append(L.cylinder(0.0115, 0.096, (0, -0.004, hz), rot=(0, 90, 0), mat=black, segs=10, bev=0.004, sharp=50))
    for x in (-0.075, 0.075):
        h.append(L.cylinder(0.011, 0.012, (x, -0.004, 0.098), mat=paint, segs=10))
    # pivot bosses on the sides, rocker switch, cable gland under the back
    for s in (-1, 1):
        h.append(L.cylinder(0.016, 0.0175, (s * 0.12475, 0, 0), rot=(0, 90, 0), mat=paint, segs=12))
    h.append(L.box_mm(-0.072, -0.048, 0.050, 0.058, 0.030, 0.046, black, bev=0))
    h.append(L.cylinder(0.0085, 0.020, (0.055, 0.035, -0.088), mat=black, segs=8))
    M = head_matrix()
    for o in h:
        o.matrix_world = M @ o.matrix_world
    p += h
    gland = M @ Vector((0.055, 0.035, -0.098))

    # ================================================================= yoke (does not tilt)
    for s in (-1, 1):
        p.append(L.box_mm(s * 0.1335 - 0.0025, s * 0.1335 + 0.0025, -0.014, 0.014, YOKE_Z - 0.0025, HC.z + 0.016,
                          black, bev=0.002, seg=1))
        # star knob + hub on the pivot axis
        p.append(L.cylinder(0.0085, 0.010, (s * 0.141, 0, HC.z), rot=(0, 90, 0), mat=black, segs=8))
        p.append(L.cylinder(0.018, 0.012, (s * 0.152, 0, HC.z), rot=(0, 90, 0), mat=black, segs=8))
    p.append(L.box_mm(-0.136, 0.136, -0.014, 0.014, YOKE_Z - 0.0025, YOKE_Z + 0.0025, black, bev=0.0015, seg=1))
    p.append(L.box_mm(-0.020, 0.020, -0.016, 0.016, YOKE_Z - 0.0205, YOKE_Z - 0.0025, black, bev=0.002, seg=1))

    # ================================================================= mast: three telescoping sections
    def knob(z, r):
        p.append(L.rod((r - 0.002, 0, z), (r + 0.020, 0, z), 0.0040, steel, segs=6))
        p.append(L.cylinder(0.0105, 0.014, (r + 0.026, 0, z), rot=(0, 90, 0), mat=black, segs=8))
    p.append(L.cylinder(0.0165, 0.73, (0, 0, 0.30 + 0.365), mat=black, segs=12))
    p.append(L.cylinder(0.022, 0.040, (0, 0, 1.03), mat=black, segs=12))
    knob(1.03, 0.022)
    p.append(L.cylinder(0.0135, 0.38, (0, 0, 1.03 + 0.19), mat=steel, segs=12))
    p.append(L.cylinder(0.019, 0.032, (0, 0, 1.40), mat=black, segs=12))
    knob(1.40, 0.019)
    p.append(L.cylinder(0.011, YOKE_Z - 0.02 - 1.40, (0, 0, (1.40 + YOKE_Z - 0.02) / 2), mat=steel, segs=10))
    p.append(L.cylinder(0.0185, 0.012, (0, 0, 0.294), mat=black, segs=12))     # bottom cap

    # ================================================================= legs, braces, collars, feet
    p.append(L.cylinder(0.030, 0.050, (0, 0, HINGE_Z), mat=black, segs=12))
    p.append(L.cylinder(0.024, 0.030, (0, 0, BRACE_Z), mat=black, segs=12))
    kd = Vector((math.cos(math.radians(-30)), math.sin(math.radians(-30)), 0.0))     # between two legs
    p.append(L.rod(Vector((0, 0, BRACE_Z)) + kd * 0.022, Vector((0, 0, BRACE_Z)) + kd * 0.040, 0.004, steel, segs=6))
    p.append(L.orient(L.cylinder(0.0095, 0.012, mat=black, segs=8), Vector((0, 0, BRACE_Z)) + kd * 0.046,
                      kd))
    for phi in (-90.0, 30.0, 150.0):
        f = math.radians(phi)
        out = Vector((math.cos(f), math.sin(f), 0.0))
        top = Vector((0, 0, HINGE_Z)) + out * 0.036
        foot = out * FOOT_R + Vector((0, 0, 0.016))
        d = (foot - top).normalized()
        p.append(L.rod(top, foot, 0.0095, black, segs=8))
        p.append(L.oriented_box((0.024, 0.020, 0.040), top + d * 0.012, d, black, bev=0, roll=phi))
        p.append(L.cylinder(0.018, 0.016, (foot.x, foot.y, 0.008), mat=black, segs=10))
        lp = top + (foot - top) * 0.42
        p.append(L.rod(Vector((0, 0, BRACE_Z)) + out * 0.022, lp - out * 0.006, 0.0055, black, segs=6))
        p.append(L.oriented_box((0.022, 0.018, 0.026), lp, d, black, bev=0, roll=phi))

    # ================================================================= cable: head -> down the back of the mast
    # (two straps) -> floor -> trails 0.6 m out behind the stand
    cy = 0.028
    pts = [gland, gland + Vector((0.004, 0.012, -0.035)), Vector((0.045, 0.072, 1.54)), Vector((0.006, cy, 1.43)),
           Vector((0, cy, 0.70)), Vector((0, 0.037, 0.60)), Vector((0, 0.031, 0.34)),
           Vector((0.010, 0.060, 0.22)), Vector((0.025, 0.145, 0.05)), Vector((0.035, 0.215, RC)),
           Vector((0.070, 0.360, RC)), Vector((0.065, 0.520, RC)), Vector((0.110, 0.660, RC)),
           Vector((0.130, 0.740, RC)), Vector((0.130, 0.800, RC))]
    p.append(L.sweep(pts, RC, sides=6, mat=cable, fillet=0.045, fillet_segs=2, name='cable'))
    for z, r, c in ((1.22, 0.0245, 0.0095), (0.86, 0.026, 0.008)):
        p.append(L.cylinder(r, 0.012, (0, c, z), mat=black, segs=12))
    ob = L.join(p, 'work_lamp')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -35, 'el': 12},
                              {'az': -40, 'el': 14, 'zoom': 4.0, 'target': (0, -0.02, 1.72)},
                              {'az': 150, 'el': 22},
                              {'az': 130, 'el': 22, 'zoom': 4.0, 'target': (0, 0.03, 1.70)},
                              {'az': -20, 'el': 4, 'zoom': 4.0, 'target': (0, -0.03, 1.72),
                               'emit': {'lens': ('#fff1d6', 8.0)}}]},
    }
