"""
shelf_rack - grey steel boltless (rivet) stockroom shelving, 1.20 x 0.45 x 1.80 m:
four 38 mm angle posts with keyhole slots (baked into the albedo), step beams front,
back and at the ends of four levels, 16 mm particle-board decks resting on the beam
ledges, a centre support under each deck, black plastic foot caps. Scuffed and
chipped paint, rust where mops have hit the feet, stained and dusty decks.

Deck tops at 0.10, 0.66, 1.22 and 1.78 m. Origin: floor, centre. Front faces -Y.
"""
import props_lib as L

W, D, H = 1.20, 0.45, 1.80
A, T = 0.038, 0.0018           # post angle flange, sheet thickness
BH = 0.042                     # beam height
DECK = 0.016
LEVELS = [0.10, 0.66, 1.22, 1.78]


def step_profile(o, zt, inward):
    """step-beam cross-section in (s, z): outer face at s = o, the ledge (deck seat)
    reaching `inward` (+1 / -1) 20 mm in, 16 mm below the top. CCW for inward = +1."""
    zb = zt - BH
    pts = [(0.0, zb), (T, zb), (T, zt - DECK - T), (0.020, zt - DECK - T), (0.020, zt - DECK), (T, zt - DECK),
           (T, zt), (0.0, zt)]
    pts = [(o + inward * s, z) for (s, z) in pts]
    return pts if inward > 0 else pts[::-1]


def build():
    steel = L.material('rack_steel', '#767a7b', rough=0.55, metal=0.15)
    deck = L.material('rack_deck', '#b39a73', rough=0.85)
    foot = L.material('rack_foot', '#151515', rough=0.7)

    def keyholes(nb, pos):
        # rows of keyhole slots down the middle of both flanges of each post
        x, y, z = nb.xyz(pos)
        ax, ay = nb.math('ABSOLUTE', x), nb.math('ABSOLUTE', y)
        on_post = nb.mul(nb.math('GREATER_THAN', ax, W / 2 - A - 0.002), nb.math('GREATER_THAN', ay, D / 2 - A - 0.002))
        n = nb.geom('Normal')
        nx = nb.math('ABSOLUTE', nb.xyz(n)[0])
        # distance from the post corner along the flange the face belongs to
        along = nb.add(nb.mul(nx, nb.sub(D / 2, ay)), nb.mul(nb.sub(1.0, nx), nb.sub(W / 2, ax)))
        col = nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.sub(along, 0.022)), 0.0035)
        ph = nb.math('FRACT', nb.mul(nb.sub(z, 0.012), 1.0 / 0.0381))
        hole = nb.mul(nb.math('LESS_THAN', ph, 0.42), col)
        head = nb.mul(nb.math('LESS_THAN', ph, 0.16),
                      nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.sub(along, 0.022)), 0.0055))
        return nb.mul(nb.mx(hole, head), on_post)

    def rust(nb, pos):
        x, y, z = nb.xyz(pos)
        low = nb.remap(z, 0.09, 0.0)
        n = nb.remap(nb.noise(pos, scale=30.0, detail=5.0, rough=0.7), 0.5, 0.68)
        return nb.mul(nb.mul(low, n), 0.85)

    def rings(nb, pos):
        # tide rings from paint tins / cups on the deck tops
        x, y, z = nb.xyz(pos)
        out = None
        for (cx, cy, cz, r) in ((-0.32, -0.05, LEVELS[1], 0.055), (0.25, 0.08, LEVELS[1], 0.045),
                                (0.4, -0.1, LEVELS[0], 0.07), (-0.1, 0.1, LEVELS[2], 0.05)):
            dx, dy = nb.sub(x, cx), nb.sub(y, cy)
            d = nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(dy, dy)))
            ring = nb.remap(nb.math('ABSOLUTE', nb.sub(d, r)), 0.005, 0.0)
            ring = nb.mul(ring, nb.remap(nb.math('ABSOLUTE', nb.sub(z, cz)), 0.004, 0.001))
            out = ring if out is None else nb.mx(out, ring)
        return nb.mul(out, nb.remap(nb.noise(pos, scale=60.0, detail=2.0), 0.3, 0.6, 0.55, 0.95))

    def scrapes(nb, pos):
        # boxes dragged along the beams and pallet-truck knocks on the posts: bare, darker steel
        x, y, z = nb.xyz(pos)
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (1.5, 40.0, 60.0))
        st = nb.remap(nb.noise(sv.outputs[0], scale=3.0, detail=4.0, rough=0.6), 0.6, 0.72)
        knock = nb.mul(nb.remap(z, 0.45, 0.15), nb.remap(nb.noise(pos, scale=18.0, detail=4.0), 0.58, 0.68))
        return nb.mx(nb.mul(st, 0.8), knock)

    def chips(nb, pos):
        # particle board: pale and dark wood chips pressed together
        return nb.mul(nb.remap(nb.noise(pos, scale=260.0, detail=1.0), 0.6, 0.72), 0.7)

    def oil(nb, pos):
        x, y, z = nb.xyz(pos)
        dx, dy = nb.sub(x, -0.25), nb.sub(y, 0.05)
        d = nb.add(nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(dy, dy))),
                   nb.mul(nb.sub(nb.noise(pos, scale=9.0, detail=3.0), 0.5), 0.08))
        m = nb.mul(nb.remap(d, 0.13, 0.08), nb.remap(nb.math('ABSOLUTE', nb.sub(z, LEVELS[0])), 0.004, 0.001))
        return nb.mul(m, 0.75)

    def dust(nb, pos):
        nz = nb.xyz(nb.geom('Normal'))[2]
        return nb.mul(nb.remap(nz, 0.6, 0.95), nb.remap(nb.noise(pos, scale=8.0, detail=3.0), 0.3, 0.7, 0.2, 0.5))

    L.wear(steel, mottle=0.12, mottle_scale=5.0, grime='#3a3a36', cav_dist=0.03, cav_amt=0.5, floor_h=0.25,
           floor_amt=0.45, chip='#4e4a44', chip_edge=0.003, chip_amt=1.0, chip_scale=45.0, chip_thresh=0.55,
           speckle=0.35, streak=0.15, extra=[(scrapes, '#4a4b49'), (keyholes, '#141414'), (rust, '#6a3f22')])
    L.wear(deck, mottle=0.25, mottle_scale=12.0, grime='#5a4a34', cav_dist=0.03, cav_amt=0.5, floor_h=0.1,
           floor_amt=0.3, chip='#d2bd98', chip_edge=0.004, chip_amt=0.6, chip_scale=30.0, chip_thresh=0.55,
           speckle=1.0, extra=[(chips, '#d9c7a0'), (rings, '#5e4a2e'), (oil, '#4a3a26'), (dust, '#9d978a')])

    p = []
    # posts: L-angles, flanges toward the inside of the unit
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = sx * W / 2, sy * D / 2
            poly = [(x0, y0), (x0 - sx * A, y0), (x0 - sx * A, y0 - sy * T), (x0 - sx * T, y0 - sy * T),
                    (x0 - sx * T, y0 - sy * A), (x0, y0 - sy * A)]
            if sx * sy < 0:                  # mirrored once: keep the outline CCW
                poly = poly[::-1]
            p.append(L.prism(poly, H - 0.012, steel, z0=0.012, name='post'))
            # plastic foot cap
            p.append(L.box_mm(min(x0, x0 - sx * A), max(x0, x0 - sx * A), min(y0, y0 - sy * A),
                              max(y0, y0 - sy * A), 0.0, 0.014, foot, bev=0.002, seg=1))
    for zt in LEVELS:
        # front / back beams along X between the posts (outer face flush with the posts)
        for sy in (-1, 1):
            prof = step_profile(sy * (D / 2 - T), zt, -sy)
            p.append(L.prism_x(prof, -W / 2 + T, W / 2 - T, steel, name='beam'))
        # end beams along Y
        for sx in (-1, 1):
            prof = step_profile(sx * (W / 2 - T), zt, -sx)
            p.append(L.prism_y(prof, -D / 2 + T + 0.002, D / 2 - T - 0.002, steel, name='end_beam'))
        # centre support (flat bar on edge) under the deck, front to back
        p.append(L.box_mm(-0.012, 0.012, -D / 2 + 0.02, D / 2 - 0.02, zt - DECK - 0.030, zt - DECK, steel, bev=0.0))
        # particle-board deck on the ledges
        p.append(L.box_mm(-W / 2 + T + 0.002, W / 2 - T - 0.002, -D / 2 + T + 0.002, D / 2 - T - 0.002, zt - DECK,
                          zt - 0.0005, deck, bev=0.0015, seg=1))
    ob = L.join(p, 'shelf_rack')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.35,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 15},
                              {'az': -40, 'el': 10, 'zoom': 3.0, 'target': (-0.55, -0.2, 0.15)}]},
    }
