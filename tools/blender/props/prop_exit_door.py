"""
exit_door - single steel fire-exit door (36" x 84" leaf) in a hollow-metal frame.

Origin: floor, centred on the door; y = 0 is the wall surface = the leaf's front
face. Front (push-bar side) faces -Y. Two objects:
  door_frame  casing (5 cm face, 2 cm proud of the wall), jambs/head through a
              15 cm wall, back casing, aluminium threshold, hinge knuckles, rim strike
  door_leaf   0.91 x 2.13 x 0.045 m leaf + panic bar (rim exit device, centre at
              1.0 m), parallel-arm closer on top, kick plate.
              Object origin = hinge axis (x = -0.4565, y = 0.0505); rotating it
              about its local Z (glTF/three.js: +Y) by a positive angle swings the
              door away from the front (it opens outward, away from the player).
"""
import props_lib as L

LW, LH, LT = 0.91, 2.13, 0.045
Z0 = 0.010                    # floor gap under the leaf
ZT = Z0 + LH                  # leaf top 2.140
OW = LW / 2 + 0.003           # half clear opening 0.458
OH = ZT + 0.003               # opening height 2.143
CI, CIT = 0.446, 2.131        # casing inner (lip overlaps the leaf by 9-12 mm = stop)
CO, COT = 0.496, 2.181        # casing outer  (5 cm visible face)
JO, JOT = 0.488, 2.173        # jamb outer (inside the wall)
WALL = 0.15
PIVOT = (-(LW / 2) - 0.0015, LT + 0.0055, 0.0)


def u_outline(xi, zi, xo, zo):
    """CCW inverted-U outline (seen from the front): inner half-width xi, inner
    top zi, outer half-width xo, outer top zo, legs down to z = 0."""
    return [(-xo, 0.0), (-xi, 0.0), (-xi, zi), (xi, zi), (xi, 0.0), (xo, 0.0), (xo, zo), (-xo, zo)]


def build():
    paint = L.material('door_paint', '#9d9682', rough=0.52)
    alu = L.material('door_alu', '#b9bab5', rough=0.36, metal=1.0)
    black = L.material('door_black', '#1c1c1b', rough=0.55)
    hinge = L.material('door_hinge', '#77736a', rough=0.45, metal=0.85)
    steel = L.material('door_kickplate', '#b3b3ae', rough=0.30, metal=1.0)

    def hand_grime(nb, pos):
        x, _, z = nb.xyz(pos)
        dx = nb.mul(nb.sub(x, 0.30), 1.0 / 0.22)
        dz = nb.mul(nb.sub(z, 1.06), 1.0 / 0.30)
        d = nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(dz, dz)))
        n = nb.remap(nb.noise(pos, scale=14.0, detail=5.0, rough=0.7), 0.35, 0.7, 0.3, 1.0)
        return nb.mul(nb.remap(d, 0.3, 1.0, 0.32, 0.0, smooth=True), n)

    def edge_grime(nb, pos):
        # darker band along the latch edge where hands push the door
        x, _, z = nb.xyz(pos)
        fx = nb.remap(x, 0.33, 0.45, 0.0, 1.0, smooth=True)
        fz = nb.remap(nb.math('ABSOLUTE', nb.sub(z, 1.15)), 0.25, 0.6, 1.0, 0.0, smooth=True)
        n = nb.remap(nb.noise(pos, scale=9.0, detail=4.0), 0.4, 0.7, 0.4, 1.0)
        return nb.mul(nb.mul(nb.mul(fx, fz), n), 0.22)

    L.wear(paint, mottle=0.10, mottle_scale=2.0, grime='#4b4337', cav_dist=0.04, cav_amt=0.45, floor_h=0.30,
           floor_amt=0.40, chip='#5e5a51', chip_edge=0.004, chip_amt=0.9, chip_scale=30.0, chip_thresh=0.60,
           speckle=0.35, streak=0.07, extra=[(hand_grime, '#5a5143'), (edge_grime, '#4a4236')])
    L.wear(alu, mottle=0.12, mottle_scale=6.0, grime='#4d4a44', cav_dist=0.02, cav_amt=0.5, speckle=0.3)
    L.wear(steel, mottle=0.15, mottle_scale=8.0, grime='#55524a', cav_amt=0.0, floor_h=0.12, floor_amt=0.35,
           streak=0.3, speckle=0.4)

    # ------------------------------------------------------------- frame
    fr = []
    fr.append(L.prism_y(u_outline(CI, CIT, CO, COT), -0.020, 0.0, paint, bev=0.0035, seg=2))
    fr.append(L.lowres(L.prism_y(u_outline(OW, OH, JO, JOT), 0.0, WALL, paint, bev=0.002, seg=1), 0.5))
    fr.append(L.lowres(L.prism_y(u_outline(OW + 0.005, OH + 0.005, CO, COT), WALL, WALL + 0.016, paint,
                                 bev=0.003, seg=1), 0.25))
    # threshold (extruded saddle profile), sits between the casing legs
    thr = [(-0.050, 0.0), (0.165, 0.0), (0.165, 0.0015), (0.125, 0.0075), (-0.008, 0.0075), (-0.050, 0.0015)]
    fr.append(L.prism_x(thr, -CI, CI, alu, bev=0.0008, seg=1))
    # rim strike on the frame stop, latch side
    fr.append(L.box_mm(0.440, 0.490, -0.058, -0.019, 0.955, 1.045, alu, bev=0.005, seg=2))
    # hinge knuckles (pull side) + pin tips
    for zc in (0.321, 1.140, 1.956):
        fr.append(L.cylinder(0.0068, 0.112, (PIVOT[0], PIVOT[1], zc), mat=hinge, segs=12, bev=0.0012, bseg=1))
        for s in (-1, 1):
            fr.append(L.cylinder(0.0048, 0.006, (PIVOT[0], PIVOT[1], zc + s * 0.059), mat=hinge, segs=10))
    frame = L.join(fr, 'door_frame')

    # ------------------------------------------------------------- leaf
    lf = []
    lf.append(L.box_mm(-LW / 2, LW / 2, 0.0, LT, Z0, ZT, paint, bev=0.0025, seg=2))
    lf.append(L.box_mm(-0.430, 0.430, -0.0013, 0.0, 0.022, 0.262, steel, bev=0.0006, seg=1))
    # rim exit device ("panic bar"), centre line at 1.0 m
    zc = 1.0
    lf.append(L.box_mm(-0.392, 0.300, -0.050, 0.0, zc - 0.031, zc + 0.031, alu, bev=0.007, seg=2))      # rail
    lf.append(L.box_mm(-0.410, -0.388, -0.056, 0.0, zc - 0.036, zc + 0.036, black, bev=0.007, seg=3))   # end cap
    lf.append(L.box_mm(0.292, 0.434, -0.062, 0.0, zc - 0.047, zc + 0.047, alu, bev=0.010, seg=3))      # mech. case
    lf.append(L.box_mm(-0.315, 0.268, -0.068, -0.046, zc - 0.022, zc + 0.022, alu, bev=0.008, seg=3))  # push pad
    lf.append(L.box_mm(-0.316, -0.300, -0.069, -0.046, zc - 0.023, zc + 0.023, black, bev=0.006, seg=2))
    lf.append(L.box_mm(0.252, 0.269, -0.069, -0.046, zc - 0.023, zc + 0.023, black, bev=0.006, seg=2))
    lf.append(L.box_mm(0.433, 0.452, -0.048, -0.026, zc - 0.016, zc + 0.016, alu, bev=0.003, seg=2))   # latch
    # parallel-arm door closer on the push side, hinge end of the top rail
    lf.append(L.box_mm(-0.425, -0.135, -0.060, 0.0, 2.052, 2.120, alu, bev=0.012, seg=3))
    lf.append(L.cylinder(0.011, 0.012, (-0.165, -0.066, 2.098), rot=(90, 0, 0), mat=black, segs=14, bev=0.002))
    lf.append(L.box_mm(-0.170, 0.150, -0.080, -0.070, 2.090, 2.108, black, bev=0.003, seg=2))           # arm
    lf.append(L.box_mm(0.115, 0.180, -0.074, -0.021, 2.098, 2.128, black, bev=0.004, seg=2))           # shoe
    leaf = L.join(lf, 'door_leaf', origin=PIVOT)

    return {
        'objects': [frame, leaf],
        'env': 'door',
        'hole': (-JO, JO, -1.0, JOT),
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'floor_z': 0.0,
                    'views': [{'az': -28, 'el': 8},
                              {'az': 25, 'el': 5, 'zoom': 2.6, 'target': (0.0, -0.05, 1.55)},
                              {'az': -35, 'el': 10, 'pose': {'door_leaf': ('Z', 70)}}]},
    }
