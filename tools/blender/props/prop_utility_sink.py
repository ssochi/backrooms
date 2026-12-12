"""
utility_sink - a free-standing moulded plastic laundry tub (almond polypropylene),
0.60 W x 0.55 D, rim at 0.86 m: tapered tub with a rolled rim and a raised back deck,
four plastic legs plugged into sockets under the rim corners, an old two-handle laundry
faucet (worn chrome: cross handles with red / blue caps, swing spout with a hose thread)
on the deck, copper supply tubes running back into the wall, a strainer drain with a
black ABS tailpiece and P-trap going back to the wall at 0.40 m. Grimy inside: a dark
waterline, silt on the bottom, a rust trail under the dripping spout, dried paint
(somebody washed brushes in it); dust on the rim, a paint run down the front.

Origin: floor, centre of the footprint. Front faces -Y (glTF +Z). The supply tubes and
the trap end at y = +0.29 (glTF z -0.29), the wall behind it.
"""
import math

import props_lib as L
import props_lib_cellar as LC

RIM = 0.86
FLOOR_IN = 0.548          # basin floor (inside)
CY_IN = -0.022            # basin centre (the back rim is wider: deck)
WATERLINE = 0.615


def rloop(w, h, z, r, cy=0.0, segs=4):
    return [(x, y, z) for (x, y) in L.rounded_rect(w, h, r, segs, 0.0, cy)]


def build():
    tub = L.material('sink_tub', '#ddd4c0', rough=0.42)
    chrome = L.material('sink_chrome', '#c3c3be', rough=0.25, metal=1.0)
    copper = L.material('sink_copper', '#9c623b', rough=0.4, metal=0.9)
    abs_ = L.material('sink_abs', '#1c1c1b', rough=0.55)
    red = L.material('sink_red', '#a52a20', rough=0.4)
    blue = L.material('sink_blue', '#2c4f9a', rough=0.4)
    dark = L.material('sink_dark', '#121212', rough=0.7)

    def inside(nb, pos):
        """1 on the basin's inner walls / floor"""
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        d = nb.add(nb.mul(n[0], x), nb.mul(n[1], nb.sub(y, CY_IN)))
        wall = nb.mul(nb.math('LESS_THAN', d, 0.0), nb.math('LESS_THAN', z, RIM - 0.012))
        flo = nb.mul(nb.math('GREATER_THAN', n[2], 0.8), nb.math('LESS_THAN', z, FLOOR_IN + 0.01))
        return nb.mx(wall, flo)

    def waterline(nb, pos):
        z = nb.xyz(pos)[2]
        band = nb.remap(nb.math('ABSOLUTE', nb.sub(z, WATERLINE)), 0.010, 0.002)
        below = nb.mul(nb.remap(z, WATERLINE, WATERLINE - 0.02), 0.5)
        return nb.mul(inside(nb, pos), nb.mx(band, below))

    def runs(nb, pos):
        # dirty water / mop-bucket runs down the inner walls: vertically stretched noise
        z = nb.xyz(pos)[2]
        st = nb.noise(nb.vscale(pos, (1.0, 1.0, 0.12)), scale=38.0, detail=3.0)
        r = nb.mul(nb.remap(st, 0.52, 0.68), nb.remap(z, RIM - 0.015, RIM - 0.06))
        return nb.mul(nb.mul(inside(nb, pos), r), nb.remap(z, FLOOR_IN, WATERLINE + 0.05, 0.4, 0.8))

    def silt(nb, pos):
        z = nb.xyz(pos)[2]
        low = nb.remap(z, FLOOR_IN + 0.04, FLOOR_IN)
        return nb.mul(nb.mul(inside(nb, pos), low), nb.remap(nb.noise(pos, scale=25.0, detail=4.0), 0.3, 0.7, 0.3, 1.0))

    def paint_blobs(cs, r, amt=1.0):
        def fn(nb, pos):
            m = None
            for c in cs:
                d = LC.dist3(nb, pos, c)
                # splash outline: low-frequency wobble + finer splatter edge
                wob = nb.add(nb.mul(nb.sub(nb.noise(pos, scale=0.9 / r, detail=2.0), 0.5), r * 2.2),
                             nb.mul(nb.sub(nb.noise(pos, scale=4.0 / r, detail=3.0), 0.5), r * 0.9))
                dd = nb.add(d, wob)
                k = nb.remap(dd, r, r * 0.8)
                m = k if m is None else nb.mx(m, k)
            return nb.mul(m, amt)
        return fn

    L.wear(tub, mottle=0.12, mottle_scale=6.0, grime='#5b5144', cav_dist=0.04, cav_amt=0.6, floor_h=0.10,
           floor_amt=0.4, speckle=0.35, chip=None, streak=0.1,
           extra=[(runs, '#8c806a'), (waterline, '#7a6f5c'), (silt, '#6a5a44'),
                  (LC.spot_mask((0.0, 0.10, FLOOR_IN), 0.06, amount=0.8, scale=60.0), '#8a5a2c'),
                  (LC.streak_mask(0.0, 0.205, RIM - 0.01, 0.26, 0.022, amount=0.7), '#8f6a3a'),
                  (paint_blobs([(0.10, -0.07, FLOOR_IN), (0.16, -0.12, FLOOR_IN), (-0.12, 0.05, FLOOR_IN),
                                (0.24, -0.20, 0.70)], 0.025, 0.8), '#5f6b38'),
                  (paint_blobs([(-0.27, -0.10, RIM), (0.05, -0.27, RIM), (0.20, -0.27, RIM - 0.005)], 0.012),
                   '#e8e4d6'),
                  (LC.face_run_mask('x', 0.12, RIM - 0.004, 0.21, 0.007, amount=0.9, where=(1, -1.0, -0.1)),
                   '#5f6b38'),
                  (LC.face_run_mask('x', 0.145, RIM - 0.004, 0.09, 0.005, amount=0.85, where=(1, -1.0, -0.1)),
                   '#5f6b38'),
                  (LC.face_run_mask('x', -0.16, RIM - 0.01, 0.26, 0.016, amount=0.45, where=(1, -1.0, -0.1)),
                   '#8a7e68'),
                  (LC.face_run_mask('y', -0.05, RIM - 0.01, 0.22, 0.014, facing=(1.0, 0.0, 0.0), amount=0.4,
                                    where=(0, 0.1, 1.0)), '#8a7e68'),
                  (LC.dust_mask(0.4, scale=8.0), '#9e988b')])
    L.wear(chrome, mottle=0.35, mottle_scale=80.0, grime='#5a5146', cav_dist=0.01, cav_amt=0.7, speckle=0.5,
           extra=[(LC.spot_mask((0.0, 0.105, 0.93), 0.03, amount=0.7), '#d8d3c2')])
    L.wear(copper, mottle=0.4, mottle_scale=20.0, grime='#3c4a3a', cav_dist=0.02, cav_amt=0.5, speckle=0.4)
    L.wear(abs_, mottle=0.15, mottle_scale=20.0, grime='#4a4438', cav_dist=0.02, cav_amt=0.4, speckle=0.3,
           extra=[(LC.dust_mask(0.5, scale=20.0), '#7d786e')])

    p = []
    # ------------------------------------------------------------- tub shell: outer wall, rolled rim, basin
    loops = [rloop(0.500, 0.420, 0.530, 0.050),
             rloop(0.585, 0.525, 0.828, 0.060),
             rloop(0.600, 0.550, 0.832, 0.065),
             rloop(0.600, 0.550, 0.855, 0.065),
             rloop(0.592, 0.542, RIM, 0.062),
             rloop(0.556, 0.456, RIM, 0.050, CY_IN),
             rloop(0.548, 0.448, RIM - 0.010, 0.047, CY_IN),
             rloop(0.470, 0.370, FLOOR_IN, 0.040, CY_IN + 0.004)]
    shell = L.loft(loops, tub, sharp=45, name='tub')
    p.append(shell)
    # back deck (faucet riser) on the wide back rim
    p.append(L.box_mm(-0.215, 0.215, 0.208, 0.272, RIM - 0.01, RIM + 0.085, tub, bev=0.014, seg=3))
    # leg sockets under the rim corners + legs + feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 0.258, sy * 0.228
            p.append(L.box_mm(cx - 0.032, cx + 0.032, cy - 0.032, cy + 0.032, 0.745, 0.835, tub, bev=0.012, seg=2))
            fx, fy = sx * 0.272, sy * 0.243
            p.append(L.rod((cx, cy, 0.75), (fx, fy, 0.02), 0.0175, tub, segs=10))
            p.append(L.cylinder(0.022, 0.022, (fx, fy, 0.011), mat=dark, segs=10, bev=0.004))
    # drain strainer
    p.append(L.cylinder(0.042, 0.004, (0.0, CY_IN, FLOOR_IN + 0.001), mat=chrome, segs=20))
    p.append(L.cylinder(0.026, 0.002, (0.0, CY_IN, FLOOR_IN + 0.0035), mat=dark, segs=16))
    for k in range(4):
        a = math.radians(45 * k)
        bar = L.box((0.052, 0.004, 0.002), (0.0, CY_IN, FLOOR_IN + 0.004), chrome, bev=0.0, rot=(0, 0, math.degrees(a)))
        p.append(bar)
    # ------------------------------------------------------------- faucet on the deck
    dz = RIM + 0.085
    p.append(L.box_mm(-0.078, 0.078, 0.222, 0.258, dz - 0.004, dz + 0.020, chrome, bev=0.009, seg=2))
    for (sx, cap) in ((-1, red), (1, blue)):
        x = sx * 0.0508
        p.append(L.cylinder(0.011, 0.026, (x, 0.240, dz + 0.030), mat=chrome, segs=10, bev=0.002))
        for a in (45, 135):
            arm = L.box((0.060, 0.010, 0.012), (x, 0.240, dz + 0.046), chrome, bev=0.0035, seg=1, rot=(0, 0, a))
            p.append(arm)
        p.append(L.cylinder(0.011, 0.008, (x, 0.240, dz + 0.055), mat=cap, segs=10, bev=0.002))
    spout = [(0.0, 0.228, dz + 0.008), (0.0, 0.180, dz + 0.012), (0.0, 0.122, dz + 0.004), (0.0, 0.106, dz - 0.040)]
    p.append(L.sweep(spout, 0.0095, sides=10, mat=chrome, fillet=0.03, fillet_segs=4, name='spout'))
    p.append(L.cylinder(0.0125, 0.022, (0.0, 0.106, dz - 0.050), mat=chrome, segs=10, bev=0.002))
    # supply tubes from under the deck back into the wall
    for x in (-0.0508, 0.0508):
        tp = [(x, 0.248, RIM - 0.03), (x, 0.262, RIM - 0.12), (x * 1.6, 0.268, 0.66), (x * 1.6, 0.268, 0.60),
              (x * 1.6, 0.292, 0.60)]
        p.append(L.sweep(tp, 0.0055, sides=6, mat=copper, fillet=0.03, fillet_segs=3, name='supply'))
        p.append(L.cylinder(0.020, 0.004, (x * 1.6, 0.288, 0.60), rot=(90, 0, 0), mat=chrome, segs=10))
    # ------------------------------------------------------------- tailpiece + P-trap back to the wall
    tr = [(0.0, CY_IN, 0.535), (0.0, CY_IN, 0.42), (0.0, CY_IN, 0.365), (0.0, 0.07, 0.345), (0.0, 0.10, 0.40),
          (0.0, 0.14, 0.40), (0.0, 0.292, 0.40)]
    p.append(L.sweep(tr, 0.0205, sides=10, mat=abs_, fillet=0.045, fillet_segs=4, name='trap'))
    for (y, z, rot) in ((CY_IN, 0.50, None), (0.105, 0.40, (90, 0, 0)), (0.24, 0.40, (90, 0, 0))):
        p.append(L.cylinder(0.026, 0.024, (0.0, y, z), rot=rot, mat=abs_, segs=10, bev=0.003))
    ob = L.join(p, 'utility_sink')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 28},
                              {'az': -10, 'el': 55, 'zoom': 2.0, 'target': (0.0, 0.0, 0.75)},
                              {'az': 140, 'el': 20}]},
    }
