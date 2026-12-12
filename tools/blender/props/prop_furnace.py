"""
furnace - a 1970s upflow gas furnace ("highboy"), almond enamel sheet-steel cabinet
0.55 W x 0.75 D x 1.40 H with brown trim: a lower burner door with two banks of stamped
louvres and a small sight-glass window (centre 0.30 m above the floor) through which the
flame shows, an upper blower door with a rating plate and a yellow caution sticker,
a louvred return-air grille on the left side. A galvanised supply plenum sits on the top
and its trunk duct rises to the cellar ceiling at 2.30 m; a single-wall galvanised flue
rises from the back of the top to the ceiling too. The black-iron gas line comes down
the right side from the ceiling: red-lever shut-off valve, union, tee into the cabinet,
capped drip leg. A grey junction box and armoured cable on the left side. Rust along
the bottom, scuffs, chipped edges, soot over the sight glass, dust on every top.

Origin: floor, centre of the cabinet. Front faces -Y (glTF +Z).
  supply duct   x -0.20..0.20, y -0.21..0.01 (glTF z -0.01..0.21), z 1.72..2.30
  flue (5 in)   centre x 0.12, y 0.285 (glTF z -0.285), z 1.40..2.30
  gas line      x 0.355, y -0.25 (glTF z 0.25): ceiling -> tee at z 0.50 into the right side
Materials of note:
  flame  the burner flame seen through the sight glass: a 0.056 x 0.036 m panel 6 mm
         behind the glass, flat colour, UV 0..1 across it, no AO; the game makes it glow
         (emissive orange)
"""
import math

import props_lib as L
import props_lib_cellar as LC

W, D, H = 0.55, 0.75, 1.40
FY = -D / 2                       # front panel face
CEIL = 2.30
SIGHT_Z = 0.30


def build():
    enamel = L.material('furnace_enamel', '#cdbf9f', rough=0.4)
    brown = L.material('furnace_brown', '#4e3626', rough=0.45)
    galv = L.material('furnace_galv', '#a0a29d', rough=0.45, metal=0.7)
    dark = L.material('furnace_dark', '#141312', rough=0.8)
    iron = L.material('furnace_iron', '#2d2c2a', rough=0.55, metal=0.6)
    red = L.material('furnace_red', '#a3281c', rough=0.45)
    brass = L.material('furnace_brass', '#9a7d48', rough=0.4, metal=0.9)
    label = L.material('furnace_label', '#d8d1bb', rough=0.6)
    yellow = L.material('furnace_sticker', '#d8ae33', rough=0.5)
    flame = L.material('flame', '#2a1a10', rough=0.4)

    def lines(x0, x1, z0, z1, n, y):
        """fake print: n text lines on a label face at depth y"""
        def fn(nb, pos):
            x, yy, z = nb.xyz(pos)
            inb = nb.mul(nb.mul(nb.math('GREATER_THAN', x, x0), nb.math('LESS_THAN', x, x1)),
                         nb.mul(nb.math('GREATER_THAN', z, z0), nb.math('LESS_THAN', z, z1)))
            rows = nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(nb.sub(z, z0), n / (z1 - z0))), 0.5)),
                            0.30, 0.18)
            words = nb.remap(nb.noise(pos, scale=140.0, detail=1.0), 0.38, 0.42)
            return nb.mul(nb.mul(inb, rows), words)
        return fn

    def soot(nb, pos):
        # soot / heat stain over the sight glass
        x, y, z = nb.xyz(pos)
        d = LC.dist2(nb, x, z, 0.0, SIGHT_Z + 0.07, 1.0, 0.6)
        front = nb.math('LESS_THAN', y, FY + 0.004)
        return nb.mul(nb.mul(nb.remap(d, 0.09, 0.0), front),
                      nb.remap(nb.noise(pos, scale=30.0, detail=4.0), 0.3, 0.7, 0.35, 0.85))

    L.wear(enamel, mottle=0.22, mottle_scale=2.5, grime='#463c30', cav_dist=0.03, cav_amt=0.6, floor_h=0.35,
           floor_amt=0.6, chip='#4f3b2a', chip_edge=0.004, chip_amt=1.0, chip_scale=40.0, chip_thresh=0.53,
           speckle=0.45, streak=0.32,
           extra=[(LC.floor_rust_mask(h=0.15, amount=1.0, scale=20.0, thresh=0.47), '#6d3f1f'),
                  (LC.spot_mask((0.21, FY, 0.62), 0.07, amount=0.6), '#4a3f33'),
                  (LC.spot_mask((-0.21, FY, 0.62), 0.07, amount=0.6), '#4a3f33'),
                  (LC.stain_mask((-0.275, 0.20, 0.95), 0.16, amount=0.6), '#7f6a4a'),
                  (LC.streak_mask(0.355 - 0.08, -0.25, 0.50, 0.30, 0.02, amount=0.6), '#6b4426'),
                  (soot, '#2d2622'), (LC.dust_mask(0.7, scale=6.0), '#9b968a')])
    L.wear(brown, mottle=0.12, mottle_scale=6.0, grime='#241a12', cav_dist=0.02, cav_amt=0.4, floor_h=0.12,
           floor_amt=0.5, chip='#7a5a3e', chip_edge=0.003, chip_amt=0.8, chip_thresh=0.55, speckle=0.3,
           extra=[(LC.floor_rust_mask(h=0.05, amount=0.8), '#6d3f1f')])
    L.wear(galv, mottle=0.30, mottle_scale=12.0, grime='#4b4943', cav_dist=0.03, cav_amt=0.45, speckle=0.4,
           streak=0.15, extra=[(LC.dust_mask(0.75, scale=5.0), '#a9a59a')])
    L.wear(iron, mottle=0.25, mottle_scale=30.0, grime='#5a3a22', cav_dist=0.01, cav_amt=0.5, speckle=0.5,
           extra=[(LC.dust_mask(0.5, scale=40.0), '#8f8a80')])
    L.wear(red, mottle=0.2, mottle_scale=40.0, grime='#3a1a12', cav_amt=0.4, chip='#6b6b66', chip_edge=0.002,
           chip_amt=0.8, chip_thresh=0.55)
    L.wear(label, mottle=0.2, mottle_scale=30.0, grime='#8f7f5c', cav_amt=0.3, speckle=0.2,
           extra=[(lines(-0.075, 0.075, 1.12, 1.19, 6, FY), '#2c2a28')])
    L.wear(yellow, mottle=0.25, mottle_scale=40.0, grime='#7c6224', cav_amt=0.3,
           extra=[(lines(-0.20, -0.09, 1.25, 1.31, 4, FY), '#262320')])

    p = []
    hw = W / 2
    # ------------------------------------------------------------- cabinet: body, doors, trim
    p.append(L.box_mm(-hw, hw, FY + 0.010, D / 2, 0.035, H, enamel, bev=0.006, seg=2))      # body (front open)
    p.append(L.box_mm(-hw + 0.004, hw - 0.004, FY + 0.006, D / 2 - 0.004, 0.0, 0.035, brown, bev=0.003, seg=1))
    p.append(L.box_mm(-hw + 0.012, hw - 0.012, FY + 0.0085, FY + 0.012, 0.035, H - 0.012, dark, bev=0.0))
    # lower (burner) door with the sight-glass hole
    zl0, zl1 = 0.045, 0.640
    outer = L.rounded_rect(W - 0.028, zl1 - zl0, 0.004, 1)
    hole = L.rounded_rect(0.058, 0.038, 0.004, 1, 0.0, SIGHT_Z - (zl0 + zl1) / 2)
    door = L.ring_prism(outer, hole, 0.0, 0.010, enamel, bev=0.0025, seg=2, name='burner_door')
    L.place(door, (0.0, FY + 0.010, (zl0 + zl1) / 2), (90, 0, 0))
    p.append(door)
    # upper (blower) door
    p.append(L.box_mm(-hw + 0.014, hw - 0.014, FY, FY + 0.010, 0.652, H - 0.016, enamel, bev=0.0025, seg=2))
    # brown trim strip between the doors
    p.append(L.box_mm(-hw + 0.004, hw - 0.004, FY + 0.002, FY + 0.010, 0.640, 0.652, brown, bev=0.0015, seg=1))
    # stamped louvres: dark slot + pressed-out lip, two banks on the burner door
    for (z0, n) in ((0.085, 5), (0.470, 6)):
        for i in range(n):
            z = z0 + i * 0.022
            p.append(L.box_mm(-0.17, 0.17, FY - 0.0006, FY + 0.001, z - 0.0055, z + 0.0055, dark, bev=0.0))
            lip = L.box((0.344, 0.0016, 0.0145), (0, 0, 0), enamel, bev=0.0)
            L.place(lip, (0.0, FY - 0.0028, z + 0.0015), (-32, 0, 0))
            p.append(lip)
    # sight glass: frame + flame panel behind it
    fr = L.ring_prism(L.rounded_rect(0.080, 0.058, 0.006, 2), L.rounded_rect(0.056, 0.036, 0.004, 2), 0.0, 0.004,
                      iron, bev=0.0012, seg=1, name='sight_frame')
    L.place(fr, (0.0, FY, SIGHT_Z), (90, 0, 0))
    p.append(fr)
    for sx in (-1, 1):
        p.append(L.cylinder(0.0035, 0.003, (sx * 0.033, FY - 0.0045, SIGHT_Z + 0.022), rot=(90, 0, 0), mat=brass,
                            segs=6))
    fl = L.grid_plane(0.056, 0.036, 1, 1, mat=flame)
    L.place(fl, (0.0, FY + 0.0062, SIGHT_Z), (90, 0, 0))
    p.append(fl)
    # door screws (top corners of each door)
    for z in (zl1 - 0.025, H - 0.045):
        for sx in (-1, 1):
            p.append(L.cylinder(0.0045, 0.003, (sx * (hw - 0.04), FY - 0.0012, z), rot=(90, 0, 0), mat=galv,
                                segs=8))
    # rating plate + caution sticker on the blower door
    p.append(L.box_mm(-0.085, 0.085, FY - 0.0012, FY, 1.10, 1.21, label, bev=0.0))
    p.append(L.box_mm(-0.21, -0.08, FY - 0.0012, FY, 1.24, 1.32, yellow, bev=0.0))
    # return-air grille on the left side (louvred), filter slot above it
    gx = -hw
    p.append(L.box_mm(gx - 0.002, gx + 0.001, -0.22, 0.26, 0.10, 0.50, dark, bev=0.0))
    for i in range(12):
        z = 0.115 + i * 0.032
        sl = L.box((0.0016, 0.47, 0.022), (0, 0, 0), enamel, bev=0.0)
        L.place(sl, (gx - 0.004, 0.02, z), (0, 35, 0))
        p.append(sl)
    p.append(L.ring_prism(L.rect(0.50, 0.42), L.rect(0.48, 0.40), 0.0, 0.006, enamel, bev=0.0015, seg=1))
    L.place(p[-1], (gx - 0.002, 0.02, 0.30), (90, 0, -90))
    p.append(L.box_mm(gx - 0.003, gx + 0.001, -0.25, 0.30, 0.545, 0.565, dark, bev=0.0))
    # ------------------------------------------------------------- supply plenum + trunk duct to the ceiling
    p.append(L.box_mm(-0.262, 0.262, -0.33, 0.20, H, H + 0.012, galv, bev=0.002, seg=1))       # flange
    p.append(L.box_mm(-0.255, 0.255, -0.325, 0.195, H + 0.012, 1.72, galv, bev=0.004, seg=1))
    p.append(L.box_mm(-0.258, 0.258, -0.328, 0.198, 1.56, 1.572, galv, bev=0.0015, seg=1))   # drive cleat
    p.append(L.box_mm(-0.205, 0.205, -0.215, 0.015, 1.72, 1.735, galv, bev=0.0015, seg=1))   # collar
    p.append(L.box_mm(-0.20, 0.20, -0.21, 0.01, 1.735, CEIL, galv, bev=0.003, seg=1))
    p.append(L.box_mm(-0.203, 0.203, -0.213, 0.013, 2.02, 2.034, galv, bev=0.0015, seg=1))   # joint
    # ------------------------------------------------------------- flue: collar + single-wall pipe, crimped joints
    fx, fy, fr_ = 0.12, 0.285, 0.0635
    p.append(L.cylinder(fr_ + 0.012, 0.03, (fx, fy, H + 0.015), mat=galv, segs=16))
    p.append(L.cylinder(fr_, CEIL - H - 0.03, (fx, fy, (H + 0.03 + CEIL) / 2), mat=galv, segs=16, caps=False))
    for z in (1.62, 2.12):
        p.append(L.cylinder(fr_ + 0.004, 0.035, (fx, fy, z), mat=galv, segs=16, caps=False))
    # ------------------------------------------------------------- gas line down the right side
    gx, gy, r = 0.355, -0.25, 0.0107
    zt = 0.50
    p.append(L.cylinder(r, CEIL - zt - 0.02, (gx, gy, (CEIL + zt + 0.02) / 2), mat=iron, segs=8, caps=False))
    p.append(L.cylinder(r, zt - 0.38, (gx, gy, (zt + 0.38) / 2), mat=iron, segs=8, caps=False))     # drip leg
    p.append(L.cylinder(0.0155, 0.026, (gx, gy, 0.375), mat=iron, segs=8, bev=0.002))              # cap
    p.append(L.cylinder(0.0155, 0.045, (gx, gy, zt), mat=iron, segs=8, bev=0.002))                 # tee
    p.append(L.cylinder(0.0155, 0.026, (gx - 0.03, gy, zt), rot=(0, 90, 0), mat=iron, segs=8, bev=0.002))
    p.append(L.cylinder(r, gx - hw, ((gx + hw) / 2, gy, zt), rot=(0, 90, 0), mat=iron, segs=8, caps=False))
    p.append(L.cylinder(0.019, 0.012, (hw + 0.003, gy, zt), rot=(0, 90, 0), mat=dark, segs=10))     # grommet
    for (z, rr, h) in ((0.86, 0.0175, 0.018), (0.88, 0.0155, 0.022)):                               # union
        p.append(L.cylinder(rr, h, (gx, gy, z), mat=iron, segs=6, bev=0.0015))
    # red-lever ball valve
    vz = 1.12
    p.append(L.cylinder(0.0175, 0.060, (gx, gy, vz), mat=brass, segs=8, bev=0.003))
    p.append(L.cylinder(0.021, 0.026, (gx, gy, vz), rot=(90, 0, 0), mat=brass, segs=10, bev=0.003))
    p.append(L.cylinder(0.004, 0.016, (gx, gy - 0.02, vz), rot=(90, 0, 0), mat=galv, segs=6))
    lev = L.box((0.016, 0.006, 0.105), (0, 0, 0), red, bev=0.002, seg=1)
    L.place(lev, (gx, gy - 0.030, vz + 0.045), (8, 0, 0))     # open: lever along the pipe
    p.append(lev)
    p.append(L.cylinder(0.0155, 0.022, (gx, gy, CEIL - 0.011), mat=iron, segs=8, bev=0.002))        # coupling
    # ------------------------------------------------------------- junction box + armoured cable (left side)
    jx = -hw - 0.022
    p.append(L.box_mm(jx - 0.022, -hw, -0.12, -0.02, 1.15, 1.25, galv, bev=0.003, seg=1))
    bx = [(jx - 0.002, -0.07, 1.25), (jx - 0.002, -0.07, 1.33), (jx - 0.004, -0.06, 1.60),
          (jx - 0.004, -0.04, CEIL)]
    p.append(L.sweep(bx, 0.0075, sides=6, mat=galv, fillet=0.06, fillet_segs=3, caps=False, name='bx'))
    ob = L.join(p, 'furnace')
    return {
        'objects': [ob],
        'special': ('flame',),
        'env': 'floor',
        'ao_dist': 0.3,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -32, 'el': 14},
                              {'az': -20, 'el': 8, 'zoom': 3.2, 'target': (0.0, -0.38, 0.32),
                               'emit': {'flame': ('#ff7a20', 6.0)}},
                              {'az': 125, 'el': 16}]},
    }
