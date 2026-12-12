"""
wastebin - small round office waste-paper bin, charcoal-grey moulded plastic, 0.28 m across
the rolled rim, 0.33 m high, tapering to 0.23 m at the foot. Inside: a crumpled ball of
printer paper on the bottom and a loosely crumpled sheet wedged across the bin higher up
(it shows over the rim from a standing eye height). Scuffed, dusty rim, a dried coffee
run down the inside, grime in the foot ring.

Origin: floor, centre. No particular front (placed at random yaws).
"""
import math

import props_lib as L
import props_lib_a4b as B
import props_lib_cellar as LC

R_TOP, R_BOT, H = 0.1385, 0.114, 0.33
T = 0.0032                          # wall thickness


def build():
    def scuffs(nb, pos):
        # pale scuffs and short scratches round the outside (kicked about under desks):
        # stretched along the wall (horizontal), more of them low down
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (7.0, 7.0, 70.0))
        st = nb.remap(nb.noise(sv.outputs[0], scale=2.5, detail=3.0), 0.64, 0.74)
        low = nb.remap(nb.xyz(pos)[2], 0.26, 0.03, 0.35, 1.0)
        out = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.5, 0.2)        # side walls only
        blot = nb.mul(nb.remap(nb.noise(pos, scale=16.0, detail=4.0), 0.62, 0.72),
                      nb.remap(nb.xyz(pos)[2], 0.14, 0.02))
        return nb.mul(nb.mx(nb.mul(st, low), nb.mul(blot, 0.6)), nb.mul(out, 0.75))

    def coffee_run(nb, pos):
        # a dried coffee dribble down the inside wall (a cup thrown in half full) and its
        # dried puddle on the floor of the bin
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        inner = nb.math('LESS_THAN', nb.add(nb.mul(n[0], x), nb.mul(n[1], y)), 0.0)   # faces the axis
        ang = nb.add(nb.math('ARCTAN2', y, x), nb.mul(nb.sub(nb.noise(pos, scale=18.0, detail=2.0), 0.5), 0.12))
        s = nb.math('ABSOLUTE', nb.sub(ang, 0.9))
        w = nb.mul(0.075, nb.remap(z, 0.03, 0.30, 0.35, 1.0))
        run = nb.mul(nb.math('DIVIDE', nb.sub(w, s), nb.mul(w, 0.4), clamp=True),
                     nb.mul(nb.math('GREATER_THAN', z, 0.008), nb.remap(z, 0.31, 0.27)))
        edge = nb.mul(nb.sub(1.0, nb.math('DIVIDE', nb.math('ABSOLUTE', nb.sub(s, nb.mul(w, 0.8))), nb.mul(w, 0.25)),
                             clamp=True), 0.5)
        pud = nb.mul(nb.math('LESS_THAN', z, 0.012), nb.remap(LC.dist3(nb, pos, (0.05, 0.07, 0.008)), 0.06, 0.04))
        k = nb.remap(nb.noise(pos, scale=60.0, detail=3.0), 0.3, 0.7, 0.55, 0.85)
        return nb.mul(nb.mul(nb.mx(nb.mx(nb.mul(run, 0.6), edge), pud), inner), k)

    plast = B.plastic('bin_plastic', '#26272a', rough=0.62, grime='#141412', mottle=0.10, mottle_scale=9.0,
                      cav_dist=0.04, cav_amt=0.45, floor_h=0.05, floor_amt=0.5, speckle=0.45, dust_amt=0.6,
                      extra=[(scuffs, '#5b5c5c'), (coffee_run, '#2e1d10')])

    def print_lines(nb, pos):
        # faint lines of print on the sheets (illegible grey bands)
        x, y, z = nb.xyz(pos)
        a = nb.add(nb.mul(x, 0.7), nb.mul(y, 0.71))
        band = nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(nb.add(a, nb.mul(z, 0.3)), 1 / 0.009)),
                                                   0.5)), 0.32, 0.22)
        words = nb.remap(nb.noise(nb.vscale(pos, (90.0, 90.0, 9.0)), scale=1.0, detail=1.0), 0.45, 0.5)
        return nb.mul(nb.mul(band, words), 0.45)
    paper = B.plastic('bin_paper', '#e7e4da', rough=0.9, grime='#8c877a', mottle=0.10, mottle_scale=40.0,
                      cav_dist=0.02, cav_amt=0.8, speckle=0.1, dust_amt=0.0,
                      extra=[(print_lines, '#77746c')])

    p = []
    # moulded bin: foot ring, tapered wall, rolled rim, inner wall, flat floor (closed section)
    prof = [(0.0, 0.0), (R_BOT - 0.004, 0.0), (R_BOT, 0.004), (R_BOT + 0.0005, 0.016), (R_TOP - 0.0012, H - 0.016),
            (R_TOP + 0.0045, H - 0.010), (R_TOP + 0.0055, H - 0.004), (R_TOP + 0.002, H), (R_TOP - 0.0025, H - 0.002),
            (R_TOP - T, H - 0.012), (R_BOT - T + 0.0005, 0.014), (R_BOT - T - 0.004, T + 0.0045), (0.0, T + 0.0045)]
    p.append(L.lathe(prof, segs=24, mat=plast, sharp=50.0, name='bin'))
    # crumpled ball on the bottom, a loosely balled sheet wedged higher up against the wall
    ball = B.crumple(0.050, paper, seed=3, squash=(1.05, 0.95, 0.85), folds=8)
    L.place(ball, (-0.035, 0.03, T + 0.0045 + 0.040), (12, -20, 30))
    p.append(ball)
    ball2 = B.crumple(0.052, paper, seed=21, squash=(1.0, 0.9, 0.8), folds=8)
    L.place(ball2, (0.045, -0.035, T + 0.0045 + 0.040), (-30, 10, 75))
    p.append(ball2)
    sheet = B.crumple(0.075, paper, seed=8, squash=(1.2, 0.85, 0.6), amt=0.34, folds=9)
    L.place(sheet, (0.012, 0.004, 0.268), (-28, 22, 70))
    p.append(sheet)
    ob = L.join(p, 'wastebin')

    # the wall flexes a little out of round (thin moulded plastic)
    def oval(v):
        if v.length < 1e-9:
            return v
        r = math.hypot(v.x, v.y)
        if r > R_BOT - 0.02 and v.z > 0.02:
            a = math.atan2(v.y, v.x)
            k = 1.0 + 0.012 * math.cos(2 * a + 0.4) * (v.z / H)
            v.x *= k
            v.y *= k
        return v
    L.deform(ob, oval)
    # the bottom never shows
    B.lowres_where(ob, lambda poly: poly.normal.z < -0.9 and poly.center.z < 0.002, 0.15)
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 512,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 38}, {'az': 25, 'el': 72, 'zoom': 1.3}, {'az': 160, 'el': 12}]},
    }
