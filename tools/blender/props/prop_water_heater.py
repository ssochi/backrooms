"""
water_heater - a 1980s 40-gallon gas water heater: tan enamel jacket 0.50 m dia x 1.50 m,
outer burner access cover at the bottom front, a black gas control valve on the front at
0.40 m (temperature dial, gas cock knob, tubes down to the burner), the black-iron gas
line from the ceiling with a red-lever shut-off, union, tee and capped drip leg. On the
top: the draft hood on three legs over the flue collar and a 4 in single-wall vent rising
to the cellar ceiling (2.30 m), cold and hot copper lines rising to the ceiling (gate valve
with a red wheel on the cold side), and the T&P relief valve high on the right side with
its copper discharge pipe running down to 0.15 m above the floor. Rating plate, yellow
energy sticker, caution label, plastic drain valve at the bottom. Rust streaks from the
fittings and the T&P valve, a rust ring along the floor, dust on top.

Origin: floor, centre of the tank. Front faces -Y (glTF +Z).
  vent      centre (0, 0, z 1.60 .. 2.30), 4 in (0.102 m) dia
  water     cold x -0.13, hot x +0.13 at y +0.05 (glTF z -0.05), up to 2.30
  gas line  x -0.235, y -0.19 (glTF z 0.19), ceiling -> tee at z 0.40
"""
import math

import props_lib as L
import props_lib_cellar as LC

R = 0.25                 # jacket radius
HJ = 1.47                # jacket top edge
CEIL = 2.30
VZ = 0.40                # gas control valve centre


def build():
    jacket = L.material('heater_jacket', '#c7b48d', rough=0.38)
    brown = L.material('heater_trim', '#5a4330', rough=0.45)
    galv = L.material('heater_galv', '#a2a49f', rough=0.45, metal=0.7)
    copper = L.material('heater_copper', '#a0643c', rough=0.4, metal=0.9)
    brass = L.material('heater_brass', '#a08348', rough=0.4, metal=0.9)
    iron = L.material('heater_iron', '#2d2c2a', rough=0.55, metal=0.6)
    valve = L.material('heater_valve', '#262626', rough=0.5)
    red = L.material('heater_red', '#a3281c', rough=0.45)
    alu = L.material('heater_alu', '#bdbdb8', rough=0.35, metal=0.9)
    label = L.material('heater_label', '#e2ddcc', rough=0.6)
    yellow = L.material('heater_energy', '#e0c232', rough=0.5)
    plastic = L.material('heater_drain', '#d9d6cc', rough=0.45)

    def lines(z0, z1, n, ang0, ang1):
        """fake print lines on a label wrapped on the jacket between angles (deg, 0 = front)"""
        def fn(nb, pos):
            x, y, z = nb.xyz(pos)
            a = nb.math('ARCTAN2', x, nb.mul(y, -1.0))
            inb = nb.mul(nb.mul(nb.math('GREATER_THAN', a, math.radians(ang0)), nb.math('LESS_THAN', a, math.radians(ang1))),
                         nb.mul(nb.math('GREATER_THAN', z, z0), nb.math('LESS_THAN', z, z1)))
            rows = nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(nb.sub(z, z0), n / (z1 - z0))), 0.5)),
                            0.30, 0.16)
            words = nb.remap(nb.noise(pos, scale=120.0, detail=1.0), 0.38, 0.43)
            return nb.mul(nb.mul(inb, rows), words)
        return fn

    def rust_ring(nb, pos):
        z = nb.xyz(pos)[2]
        return nb.mul(nb.remap(z, 0.05, 0.0), nb.remap(nb.noise(pos, scale=18.0, detail=4.0), 0.4, 0.62, 0.3, 1.0))

    L.wear(jacket, mottle=0.2, mottle_scale=2.5, grime='#463a2c', cav_dist=0.03, cav_amt=0.6, floor_h=0.28,
           floor_amt=0.55, chip='#3a2c20', chip_edge=0.005, chip_amt=1.0, chip_thresh=0.52, speckle=0.45, streak=0.35,
           extra=[(LC.streak_mask(R * math.cos(math.radians(-14)), R * math.sin(math.radians(-14)), 1.37, 0.75, 0.020,
                                  amount=2.2, fade_pow=1.0), '#7a4220'),                      # T&P valve weeping
                  (LC.streak_mask(-0.233, 0.090, HJ - 0.01, 0.85, 0.026, amount=2.2, fade_pow=1.0), '#6e3c1c'),
                  (LC.streak_mask(0.233, 0.090, HJ - 0.01, 0.55, 0.020, amount=2.0, fade_pow=1.2), '#6e3c1c'),
                  (LC.streak_mask(-0.177, -0.177, HJ - 0.01, 0.45, 0.014, amount=1.8, fade_pow=1.3), '#6e3c1c'),
                  (LC.streak_mask(0.03, -R, HJ - 0.01, 0.30, 0.010, amount=1.5, fade_pow=1.3), '#6e3c1c'),
                  (LC.streak_mask(-0.05, -R, VZ - 0.05, 0.30, 0.024, amount=0.7), '#5a3a20'),
                  (LC.rust_spots_mask(scale=7.0, thresh=0.68, amount=0.8, zmax=0.6), '#6e3c1c'),
                  (rust_ring, '#6d3f1f'), (LC.dust_mask(0.6, scale=6.0), '#9d978a')])
    L.wear(brown, mottle=0.12, mottle_scale=8.0, grime='#2a1e14', cav_dist=0.02, cav_amt=0.4, chip='#8a6a4a',
           chip_edge=0.003, chip_amt=0.8, chip_thresh=0.55, speckle=0.3,
           extra=[(LC.dust_mask(0.6, scale=8.0), '#8f897d')])
    L.wear(galv, mottle=0.30, mottle_scale=12.0, grime='#4b4943', cav_dist=0.03, cav_amt=0.45, speckle=0.4,
           streak=0.2, extra=[(LC.dust_mask(0.6, scale=6.0), '#a9a59a')])
    L.wear(copper, mottle=0.35, mottle_scale=20.0, grime='#3c4a3a', cav_dist=0.02, cav_amt=0.5, speckle=0.4,
           extra=[(LC.dust_mask(0.4, scale=30.0), '#8f8a80')])
    L.wear(iron, mottle=0.25, mottle_scale=30.0, grime='#5a3a22', cav_dist=0.01, cav_amt=0.5, speckle=0.5)
    L.wear(brass, mottle=0.35, mottle_scale=40.0, grime='#3c3020', cav_dist=0.01, cav_amt=0.6, speckle=0.3)
    L.wear(valve, mottle=0.12, mottle_scale=40.0, grime='#4a463e', cav_dist=0.01, cav_amt=0.4, speckle=0.3,
           extra=[(LC.dust_mask(0.5, scale=40.0), '#7a766c')])
    L.wear(label, mottle=0.2, mottle_scale=30.0, grime='#8f7f5c', cav_amt=0.3, speckle=0.2,
           extra=[(lines(1.10, 1.24, 9, -24, 24), '#2c2a28'), (lines(0.20, 0.27, 4, -30, -2), '#8a2018')])
    L.wear(yellow, mottle=0.2, mottle_scale=30.0, grime='#7c6224', cav_amt=0.3,
           extra=[(lines(0.80, 0.97, 7, 4, 30), '#262320')])

    p = []
    # ------------------------------------------------------------- jacket: base ring, body, top cover
    prof = [(0.0, 0.0), (R - 0.006, 0.0), (R, 0.006), (R, HJ - 0.008), (R - 0.004, HJ), (R - 0.03, HJ + 0.018),
            (0.055, HJ + 0.03), (0.0, HJ + 0.03)]
    p.append(L.lathe(prof, segs=28, mat=jacket, sharp=40, name='jacket'))
    p.append(L.lathe([(R + 0.002, 0.0), (R + 0.003, 0.004), (R + 0.003, 0.03), (R + 0.0005, 0.034)], segs=28,
                     mat=brown, sharp=60, name='base_band'))
    p.append(L.lathe([(R + 0.0005, HJ - 0.03), (R + 0.003, HJ - 0.026), (R + 0.003, HJ - 0.004),
                      (R + 0.0005, HJ)], segs=28, mat=brown, sharp=60, name='top_band'))
    # outer burner access cover (curved panel on the front, bottom)
    a0, a1 = math.radians(-18), math.radians(18)
    cov = L.lathe([(R + 0.001, 0.045), (R + 0.004, 0.048), (R + 0.004, 0.152), (R + 0.001, 0.155)], segs=6,
                  mat=brown, sharp=60, name='access', arc=(a0 - math.pi / 2, a1 - math.pi / 2))
    p.append(cov)
    # ------------------------------------------------------------- gas control valve on the front
    vy = -R - 0.038
    p.append(L.box_mm(-0.055, 0.050, -R - 0.075, -R + 0.01, VZ - 0.065, VZ + 0.055, valve, bev=0.008, seg=2))
    p.append(L.cylinder(0.026, 0.016, (-0.005, -R - 0.083, VZ - 0.005), rot=(90, 0, 0), mat=red, segs=18, bev=0.003))
    p.append(L.box((0.006, 0.008, 0.036), (-0.005, -R - 0.092, VZ - 0.005), red, bev=0.002, seg=1))
    p.append(L.cylinder(0.016, 0.020, (0.015, -R - 0.035, VZ + 0.065), mat=valve, segs=14, bev=0.003))
    p.append(L.box((0.026, 0.006, 0.008), (0.015, -R - 0.035, VZ + 0.078), valve, bev=0.002, seg=1))
    p.append(L.cylinder(0.006, 0.012, (0.036, -R - 0.06, VZ + 0.058), mat=red, segs=8))          # igniter button
    # tubes from the valve down into the burner access: burner supply, pilot, thermocouple
    for (x, r, m) in ((-0.02, 0.0050, alu), (0.008, 0.0025, alu), (0.022, 0.0022, copper)):
        tp = [(x, vy + 0.004, VZ - 0.065), (x, vy + 0.004, 0.24), (x * 0.9, -R - 0.012, 0.17),
              (x * 0.9, -R + 0.005, 0.12)]
        p.append(L.sweep(tp, r, sides=6, mat=m, fillet=0.04, fillet_segs=3, name='tube'))
    # ------------------------------------------------------------- gas line from the ceiling
    gx, gy, r = -0.235, -0.19, 0.0107
    p.append(L.cylinder(r, CEIL - VZ - 0.02, (gx, gy, (CEIL + VZ + 0.02) / 2), mat=iron, segs=8, caps=False))
    p.append(L.cylinder(r, VZ - 0.28, (gx, gy, (VZ + 0.28) / 2), mat=iron, segs=8, caps=False))
    p.append(L.cylinder(0.0155, 0.026, (gx, gy, 0.275), mat=iron, segs=8, bev=0.002))
    p.append(L.cylinder(0.0155, 0.045, (gx, gy, VZ), mat=iron, segs=8, bev=0.002))
    hp = [(gx + 0.015, gy, VZ), (-0.12, gy - 0.02, VZ), (-0.055, -R - 0.03, VZ)]
    p.append(L.sweep(hp, r, sides=8, mat=iron, fillet=0.05, fillet_segs=3, name='gas_nipple'))
    for (z, rr, h) in ((0.60, 0.0175, 0.018), (0.62, 0.0155, 0.022)):
        p.append(L.cylinder(rr, h, (gx, gy, z), mat=iron, segs=6, bev=0.0015))
    vz2 = 0.92
    p.append(L.cylinder(0.0175, 0.060, (gx, gy, vz2), mat=brass, segs=8, bev=0.003))
    p.append(L.cylinder(0.021, 0.026, (gx, gy, vz2), rot=(90, 0, 0), mat=brass, segs=10, bev=0.003))
    lev = L.box((0.016, 0.006, 0.105), (0, 0, 0), red, bev=0.002, seg=1)
    L.place(lev, (gx, gy - 0.026, vz2 + 0.045), (8, 0, 0))
    p.append(lev)
    p.append(L.cylinder(0.0155, 0.022, (gx, gy, CEIL - 0.011), mat=iron, segs=8, bev=0.002))
    # ------------------------------------------------------------- draft hood + vent to the ceiling
    zt = HJ + 0.03
    p.append(L.cylinder(0.042, 0.03, (0, 0, zt + 0.015), mat=galv, segs=16, caps=False))            # flue collar
    hood = [(0.051, zt + 0.10), (0.056, zt + 0.092), (0.10, zt + 0.06), (0.104, zt + 0.045), (0.102, zt + 0.042)]
    p.append(L.lathe(list(reversed(hood)), segs=16, mat=galv, sharp=50, name='hood'))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p.append(L.box((0.016, 0.0015, 0.05), (0.098 * math.cos(a), 0.098 * math.sin(a), zt + 0.022), galv,
                       bev=0.0, rot=(0, 0, math.degrees(a) + 90)))
    p.append(L.cylinder(0.051, CEIL - zt - 0.10, (0, 0, (zt + 0.10 + CEIL) / 2), mat=galv, segs=14, caps=False))
    for z in (1.85, 2.15):
        p.append(L.cylinder(0.055, 0.03, (0, 0, z), mat=galv, segs=14, caps=False))
    # ------------------------------------------------------------- cold + hot water lines (copper) to the ceiling
    for (x, cold) in ((-0.13, True), (0.13, False)):
        y = 0.05
        p.append(L.cylinder(0.019, 0.028, (x, y, zt + 0.004), mat=galv, segs=6, bev=0.002))      # nipple hex
        p.append(L.cylinder(0.0135, 0.06, (x, y, zt + 0.045), mat=galv, segs=10))               # dielectric nipple
        p.append(L.cylinder(0.0175, 0.03, (x, y, zt + 0.085), mat=brass, segs=10, bev=0.002))   # adapter
        p.append(L.cylinder(0.0111, CEIL - zt - 0.10, (x, y, (zt + 0.10 + CEIL) / 2), mat=copper, segs=10, caps=False))
        if cold:
            gz = 1.80
            p.append(L.box_mm(x - 0.022, x + 0.022, y - 0.02, y + 0.02, gz - 0.03, gz + 0.03, brass, bev=0.006, seg=1))
            p.append(L.cylinder(0.006, 0.05, (x, y - 0.045, gz), rot=(90, 0, 0), mat=brass, segs=8))
            p.append(L.torus(0.028, 0.004, segs=14, sides=5, mat=red, loc=(x, y - 0.07, gz), rot=(90, 0, 0)))
            for k in range(3):
                a = math.radians(90 + 120 * k)
                p.append(L.rod((x, y - 0.07, gz), (x + 0.026 * math.cos(a), y - 0.07, gz + 0.026 * math.sin(a)),
                               0.0028, red, segs=5))
    # ------------------------------------------------------------- T&P relief valve (right side) + discharge pipe
    tz = 1.36
    p.append(L.cylinder(0.016, 0.05, (R + 0.02, 0.0, tz), rot=(0, 90, 0), mat=brass, segs=10, bev=0.002))
    p.append(L.cylinder(0.022, 0.035, (R + 0.05, 0.0, tz), mat=brass, segs=10, bev=0.003))
    p.append(L.box((0.034, 0.006, 0.004), (R + 0.05, 0.0, tz + 0.023), brass, bev=0.001, seg=1, rot=(0, -12, 0)))
    dp = [(R + 0.05, 0.0, tz - 0.02), (R + 0.05, 0.0, tz - 0.08), (R + 0.035, 0.0, tz - 0.16), (R + 0.035, 0.0, 0.15)]
    p.append(L.sweep(dp, 0.0111, sides=10, mat=copper, fillet=0.06, fillet_segs=3, name='discharge'))
    # ------------------------------------------------------------- labels + drain valve
    def wrap_label(z0, z1, ang0, ang1, mat, segs=6):
        return L.lathe([(R + 0.0006, z0), (R + 0.0006, z1)], segs=segs, mat=mat, sharp=80, name='label',
                       arc=(math.radians(ang0) - math.pi / 2, math.radians(ang1) - math.pi / 2))
    p.append(wrap_label(1.08, 1.26, -26, 26, label))
    p.append(wrap_label(0.78, 0.99, 2, 32, yellow))
    p.append(wrap_label(0.18, 0.29, -32, 0, label, 4))
    a = math.radians(30) - math.pi / 2
    dx, dy = math.cos(a), math.sin(a)
    p.append(L.rod((dx * (R - 0.01), dy * (R - 0.01), 0.11), (dx * (R + 0.04), dy * (R + 0.04), 0.11), 0.012, plastic,
                   segs=10))
    p.append(L.rod((dx * (R + 0.04), dy * (R + 0.04), 0.11), (dx * (R + 0.06), dy * (R + 0.06), 0.11), 0.0145,
                   plastic, segs=10))
    p.append(L.cylinder(0.008, 0.02, (dx * (R + 0.025), dy * (R + 0.025), 0.13), mat=plastic, segs=8))
    ob = L.join(p, 'water_heater')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 14},
                              {'az': -15, 'el': 10, 'zoom': 3.4, 'target': (0.0, -0.27, 0.35)},
                              {'az': 70, 'el': 22, 'zoom': 1.8, 'target': (0.1, 0.0, 1.55)}]},
    }
