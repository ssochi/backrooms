"""
vent_grille - a loose stamped-steel return-air grille, lying face up on the floor:
flanged face frame 0.60 x 0.46 m (30 mm border with the outer edge hemmed under), a
26 mm sleeve round the opening, 13 fixed louvres along X at about 38 degrees (front
edges up), four screw holes through the flange (real holes, bare steel round them where a
screwdriver slipped). White paint gone ivory, chipped to grey steel along the edges and
the blade lips, grey-brown dust packed in the louvres, one corner (+x, front) bent up
about 15 degrees where it was prised off the wall.

Origin: bottom centre (rests on the floor at y = 0); the face with the louvres points +Y
(glTF), the sleeve's back edge is the bottom. The back is open between the blades (seen
through), so it works stood up in a duct mouth too (rotate +90 deg about x: the face looks
along +Z, the blades slope up toward the viewer).
"""
import math

import bpy
from mathutils import Vector

import props_lib as L
import props_lib_a4b as B
import props_lib_cellar as LC
import props_lib_house as LH

HX, HY = 0.27, 0.20             # half size of the opening (sleeve centre plane)
BORDER = 0.031                  # flange width outward from the sleeve
NB_ = 13                        # louvres
BEND_C = Vector((HX + BORDER, -(HY + BORDER)))       # the bent corner
BEND_D = Vector((1.0, -0.82)).normalized()           # outward across the bend line
BEND_AT = 0.105                 # bend line's distance in from the corner (along BEND_D)
BEND_ANG = math.radians(15.0)
HOLES = [(sx * 0.240, sy * (HY + 0.0155)) for sx in (-1, 1) for sy in (-1, 1)]


def flange_profile():
    """closed sheet cross-section (s outward from the opening, t up), counter-clockwise"""
    t = 0.0008
    return [(-t, 0.0), (t, 0.0), (t, 0.0262), (BORDER - 0.002, 0.0262), (BORDER, 0.0276), (BORDER, 0.0290),
            (BORDER - 0.002, 0.0302), (0.006, 0.0302), (0.0015, 0.0298), (-t, 0.0284), (-t, 0.0)]


def build():
    def blade_dust(nb, pos):
        # fluffy dust packed along the blade lips and down in the slots (return air drags it in)
        x, y, z = nb.xyz(pos)
        pitch = 2 * HY / NB_
        ph = nb.math('FRACT', nb.mul(nb.add(y, HY), 1.0 / pitch))
        lip = nb.remap(nb.math('ABSOLUTE', nb.sub(ph, 0.5)), 0.28, 0.5)      # near the blade edges
        low = nb.remap(z, 0.024, 0.008)
        inside = nb.mul(nb.remap(nb.math('ABSOLUTE', x), HX, HX - 0.01), nb.remap(nb.math('ABSOLUTE', y), HY, HY - 0.01))
        fl = nb.remap(nb.noise(pos, scale=40.0, detail=4.0, rough=0.7), 0.3, 0.7, 0.35, 1.0)
        return nb.mul(nb.mul(nb.mx(nb.mul(lip, 0.8), low), inside), fl)

    def holes(nb, pos):
        # bare steel round the screw holes (screwdriver slips) and darker grime in the rings
        x, y, z = nb.xyz(pos)
        m = None
        for (hx, hy) in HOLES:
            d = LC.dist2(nb, x, y, hx, hy)
            r = nb.mul(nb.remap(d, 0.0068, 0.0045), nb.remap(nb.noise(pos, scale=300.0, detail=2.0), 0.3, 0.55))
            m = r if m is None else nb.mx(m, r)
        return m

    def bent(nb, pos):
        # paint cracked and flaked along the bend line
        x, y, z = nb.xyz(pos)
        e = nb.add(nb.add(nb.mul(nb.sub(x, BEND_C.x), BEND_D.x), nb.mul(nb.sub(y, BEND_C.y), BEND_D.y)), BEND_AT)
        band = nb.remap(nb.math('ABSOLUTE', nb.sub(e, 0.004)), 0.012, 0.0)
        n = nb.remap(nb.noise(pos, scale=140.0, detail=3.0), 0.45, 0.6)
        return nb.mul(band, n)

    def yellow(nb, pos):
        # old enamel gone ivory, unevenly (blotchy, worse toward one end)
        x = nb.xyz(pos)[0]
        n = nb.remap(nb.noise(pos, scale=2.4, detail=3.0), 0.32, 0.72)
        return nb.mul(n, nb.remap(x, -0.35, 0.35, 0.45, 0.8))

    def fluff(nb, pos):
        # grey fluff clumps caught on the blade lips and in the slot corners
        x, y, z = nb.xyz(pos)
        pitch = 2 * HY / NB_
        ph = nb.math('FRACT', nb.mul(nb.add(y, HY), 1.0 / pitch))
        lip = nb.remap(nb.math('ABSOLUTE', nb.sub(ph, 0.5)), 0.36, 0.5)
        clump = nb.remap(nb.noise(nb.vscale(pos, (1.0, 3.0, 3.0)), scale=26.0, detail=5.0, rough=0.7), 0.52, 0.66)
        ends = nb.remap(nb.math('ABSOLUTE', x), HX - 0.05, HX - 0.005, 0.0, 0.8)
        return nb.mul(nb.mx(nb.mul(lip, clump), nb.mul(ends, clump)), 0.95)

    def wall_line(nb, pos):
        # dirt line round the outer edge of the face where the flange met the wall, and the
        # paler band just inside it that the wall paint did not reach
        x, y, z = nb.xyz(pos)
        dx = nb.sub(HX + BORDER, nb.math('ABSOLUTE', x))
        dy = nb.sub(HY + BORDER, nb.math('ABSOLUTE', y))
        d = nb.mn(dx, dy)
        up = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.3, 0.7)
        n = nb.remap(nb.noise(pos, scale=30.0, detail=3.0), 0.3, 0.7, 0.5, 1.0)
        return nb.mul(nb.mul(nb.remap(d, 0.007, 0.002), up), n)

    def rim_chips(nb, pos):
        # paint knocked off the hemmed outer edge and the corners down to grey steel
        x, y, z = nb.xyz(pos)
        dx = nb.sub(HX + BORDER, nb.math('ABSOLUTE', x))
        dy = nb.sub(HY + BORDER, nb.math('ABSOLUTE', y))
        d = nb.mn(dx, dy)
        corner = nb.remap(nb.add(dx, dy), 0.05, 0.0)
        n = nb.noise(pos, scale=70.0, detail=6.0, rough=0.7)
        edge = nb.mul(nb.remap(d, 0.0035, 0.001), nb.remap(n, 0.42, 0.5))
        return nb.mx(edge, nb.mul(corner, nb.remap(n, 0.5, 0.56)))

    def drips(nb, pos):
        # grime run down the face from when it hung on the wall (down = -y), short and faint
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (30.0, 1.6, 30.0))
        st = nb.remap(nb.noise(sv.outputs[0], scale=2.2, detail=3.0), 0.56, 0.74)
        return nb.mul(st, 0.55)

    paint = L.material('grille_paint', '#dcd7c8', rough=0.5, metal=0.05)
    L.wear(paint, mottle=0.12, mottle_scale=6.0, grime='#463f35', cav_dist=0.02, cav_amt=0.9, floor_h=0.0,
           chip='#5c6064', chip_edge=0.003, chip_amt=1.0, chip_scale=48.0, chip_thresh=0.5, speckle=0.7,
           streak=0.0,
           extra=[(yellow, '#c7ba96'), (drips, '#8b8270'), (wall_line, '#6b6456'), (blade_dust, '#5a5246'),
                  (fluff, '#8e877a'), (rim_chips, '#62666a'), (bent, '#62676b'), (holes, '#6f7376'),
                  (LC.spot_mask((0.24, -0.16, 0.03), 0.09, amount=0.55, scale=40.0), '#6e675a'),
                  (LC.spot_mask((-0.26, 0.19, 0.03), 0.08, amount=0.45, scale=40.0), '#746c5e'),
                  (LC.rust_spots_mask(scale=30.0, thresh=0.70, amount=0.8), '#7b4a2a'),
                  B.dust(0.4, scale=20.0, col='#a39c8c')])

    # ---------------------------------------------------------------- flange + sleeve (one sheet)
    xs_b = [-HX, 0.0, 0.10, 0.16, 0.21, HX]            # bottom side (y = -HY), toward the bent corner
    ys_r = [-HY, -0.14, -0.08, 0.0, HY]                # right side (x = +HX)
    path = [(x, -HY, 0.0) for x in xs_b[:-1]] + [(HX, y, 0.0) for y in ys_r[:-1]] + \
           [(x, HY, 0.0) for x in (HX, 0.0)] + [(-HX, y, 0.0) for y in (HY, 0.0)]
    fl = LH.profile_sweep(path, flange_profile(), n=(0, 0, 1), closed=True, mat=paint, name='flange', sharp=50.0)
    for (hx, hy) in HOLES:
        cut = L.cylinder(0.0029, 0.03, (hx, hy, 0.028), mat=paint, segs=8)
        LH.boolean_cut(fl, cut, sharp=50.0)
        bpy.data.objects.remove(cut, do_unlink=True)
    parts = [fl]
    # ---------------------------------------------------------------- louvres
    pitch = 2 * HY / NB_
    ang = math.radians(38.0)
    c = 0.0355                                        # chord
    th = 0.0009
    hc, vc = 0.5 * c * math.cos(ang), 0.5 * c * math.sin(ang)
    zc = 0.0158
    xb = [-HX + 0.0008, -0.09, 0.09, 0.15, 0.21, HX - 0.0008]
    for i in range(NB_):
        yc = -HY + (i + 0.5) * pitch
        a = (yc - hc, zc - vc)
        b = (yc + hc, zc + vc)
        nrm = (-math.sin(ang) * th, math.cos(ang) * th)
        prof = [(a[0], a[1]), (b[0], b[1]), (b[0] + nrm[0], b[1] + nrm[1]), (a[0] + nrm[0], a[1] + nrm[1])]
        rows = []
        for x in xb:
            rows.append([(x, py, pz) for (py, pz) in prof] + [(x, prof[0][0], prof[0][1])])
        bl = B.ribbon(rows, paint, name='blade')
        L.smooth(bl, 50.0)
        parts.append(bl)
    ob = L.join(parts, 'vent_grille')
    B.merge_close(ob, 1e-6)

    # ---------------------------------------------------------------- the bent corner + a slight warp
    def bend(v):
        p2 = Vector((v.x, v.y))
        e = (p2 - BEND_C).dot(BEND_D) + BEND_AT
        # the sheet is a little wavy overall (it was prised off and dropped)
        v.z += 0.0012 * math.sin(v.x * 9.0 + 0.6) * math.sin(v.y * 11.0) * (1.0 if v.z > 0.002 else 0.3)
        if e > 0:
            a = BEND_ANG * min(1.0, e / 0.025) ** 1.5
            zc_ = 0.0
            dz = v.z - zc_
            e2 = e * math.cos(a) - dz * math.sin(a)
            z2 = e * math.sin(a) + dz * math.cos(a) + zc_
            # a dent across the bent tip
            z2 += 0.003 * math.sin(min(1.0, e / 0.10) * math.pi) * LC.smoothstep(0.0, 0.03, e)
            p2 = p2 + BEND_D * (e2 - e)
            v.x, v.y, v.z = p2.x, p2.y, z2
        return v
    L.deform(ob, bend)
    zmin = min(v.co.z for v in ob.data.vertices)
    L.deform(ob, lambda v: Vector((v.x, v.y, v.z - zmin)))
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.035,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -32, 'el': 42},
                              {'az': 35, 'el': 30, 'zoom': 2.6, 'target': (0.22, -0.16, 0.03)},
                              {'az': -5, 'el': 80, 'zoom': 1.15}]},
    }
