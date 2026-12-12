"""
mattress - an old full-size innerspring mattress (1.37 x 1.90 x 0.20 m) lying flat on the
floor: 1970s floral ticking (dusty-blue and rose flowers on a cream ground, drawn by
cellar_art.py) gone yellow with age, diamond quilting, 24 tufting buttons in dimples, a
tan cord welt round the top edge, webbing handles and brass vent grommets on the long
sides. It sags in two body troughs, the long edges have collapsed a little, the border
bulges. Big tide-line water stains on the top and one side, floor grime round the
bottom. The front right corner is torn open: the ticking is ripped back (frayed edge,
the welt broken) and the yellowed foam shows in a shallow crater.

Origin: floor, centre. Long axis along Y (glTF Z); the torn corner is at +X / -Y
(glTF: +x, front +z).
"""
import math

import bmesh
import numpy as np
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC

W, D, H = 1.37, 1.90, 0.20
TILE = 0.30                               # floral repeat (m)
C = Vector((W / 2, -D / 2, H))            # torn corner
TEAR_R = 0.22
ZSQ = 1.35                                # tear: z squash of the distance
BUTTONS = [(x, y) for x in (-0.51, -0.17, 0.17, 0.51) for y in (-0.80, -0.48, -0.16, 0.16, 0.48, 0.80)]
INWARD = Vector((-0.55, 0.55, -1.0)).normalized()   # tear crater displacement direction


def tear_dist(p):
    """ellipsoidal distance from the torn corner (z squashed: the rip runs further along
    the top than down the border)"""
    return math.sqrt((p.x - C.x) ** 2 + (p.y - C.y) ** 2 + ((p.z - C.z) * ZSQ) ** 2)


def deform(p):
    """undeformed box-surface point -> sagging, bulging old mattress"""
    x, y, z = p.x, p.y, p.z
    q = Vector(p)
    on_x = abs(abs(x) - W / 2) < 1e-6
    on_y = abs(abs(y) - D / 2) < 1e-6
    top = abs(z - H) < 1e-6
    side = on_x or on_y
    hz = max(0.0, z / H)
    # border bulges out (springs pushing), most at mid height
    if side and 0.0 < z < H:
        b = 0.008 * math.sin(math.pi * hz)
        if on_x:
            q.x += math.copysign(b, x)
        if on_y:
            q.y += math.copysign(b, y)
    # top edge rolled over (tape edge)
    if top and side:
        if on_x:
            q.x -= math.copysign(0.004, x)
        if on_y:
            q.y -= math.copysign(0.004, y)
        q.z -= 0.005
    # crown of the quilted top panel away from the edges, dimples at the tufts
    if top and not side:
        de = min(W / 2 - abs(x), D / 2 - abs(y))
        q.z += 0.012 * LC.smoothstep(0.0, 0.14, de)
        for (bx, by) in BUTTONS:
            q.z -= 0.022 * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / 0.055 ** 2)
    # body troughs, general sag, long edges collapsed in the middle, slight unevenness
    s = (0.044 * math.exp(-(((x - 0.32) / 0.26) ** 2 + ((y - 0.10) / 0.55) ** 2)) +
         0.056 * math.exp(-(((x + 0.30) / 0.27) ** 2 + ((y - 0.03) / 0.60) ** 2)) +
         0.014 * math.exp(-((x / 0.60) ** 2 + (y / 0.80) ** 2)) +
         0.022 * math.exp(-((y - 0.10) / 0.45) ** 2) * LC.smoothstep(0.45, W / 2, abs(x)))
    q.z -= s * hz * hz
    q.z += 0.004 * hz * LC.vnoise((x, y, 0.0), 3.0, seed=2.0)
    # torn corner: the exposed padding sits in a shallow crater
    d = tear_dist(p)
    if d < TEAR_R + 0.02:
        dep = 0.052 * LC.smoothstep(TEAR_R + 0.02, TEAR_R - 0.10, d)
        dep += 0.016 * max(0.0, LC.vnoise((x, y, z), 22.0, seed=5.0)) * (d < TEAR_R)
        dep += 0.010 * LC.smoothstep(TEAR_R * 0.6, 0.0, d)        # the corner itself crumbled away
        # one smooth displacement field (into the corner, mostly down) for top, sides and
        # edges alike: per-face directions would make the edge vertices cross their
        # neighbours and fold faces over
        q += INWARD * dep
    return q


def ticking_material():
    tile = LC.art('floral', 'mattress_floral.jpg')
    m = L.material('mattress_ticking', '#e2d9c0', rough=0.88)
    L.bsdf(m).inputs['Specular IOR Level'].default_value = 0.3
    nb = L.NB(m)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    nz = nb.xyz(nb.geom('Normal'))[2]
    t = nb.math('GREATER_THAN', nz, 0.6)
    # top: (x, y); border: (x + y, z) - one projection serves all four sides
    u = nb.add(nb.mul(nb.add(x, y), 1.0 / TILE), nb.mul(t, nb.sub(nb.mul(x, 1.0 / TILE), nb.mul(nb.add(x, y), 1.0 / TILE))))
    v = nb.add(nb.mul(z, 1.0 / TILE), nb.mul(t, nb.sub(nb.mul(y, 1.0 / TILE), nb.mul(z, 1.0 / TILE))))
    col = LC.sample(nb, tile, u, v)
    # age: yellowed overall, more in blotches
    yel = nb.remap(nb.noise(pos, scale=1.6, detail=3.0, rough=0.6), 0.35, 0.7, 0.7, 1.0)
    col = nb.mix(yel, col, '#c9a45c', blend='MULTIPLY')
    # print faded: pull the pattern toward the (yellowed) ground colour
    col = nb.mix(0.35, col, '#cdb27a')

    def quilt(nb, pos):
        x, y, z = nb.xyz(pos)
        top = nb.math('GREATER_THAN', nb.xyz(nb.geom('Normal'))[2], 0.6)
        s = 0.17
        a = nb.math('FRACT', nb.mul(nb.add(x, y), 1.0 / s))
        b = nb.math('FRACT', nb.mul(nb.sub(x, y), 1.0 / s))
        da = nb.mul(nb.mn(a, nb.sub(1.0, a)), s)
        db = nb.mul(nb.mn(b, nb.sub(1.0, b)), s)
        ln = nb.remap(nb.mn(da, db), 0.0035, 0.001)
        # border: two stitch lines along the side
        side = nb.sub(1.0, top)
        sl = nb.mx(nb.remap(nb.math('ABSOLUTE', nb.sub(z, 0.065)), 0.003, 0.001),
                   nb.remap(nb.math('ABSOLUTE', nb.sub(z, 0.140)), 0.003, 0.001))
        return nb.mul(nb.mx(nb.mul(ln, top), nb.mul(sl, side)), 0.45)

    def tear(nb, pos, edge=False, shrink=0.0):
        d = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        dv = nb.new('ShaderNodeVectorMath', operation='SUBTRACT')
        nb._in(dv.inputs[0], pos)
        nb._in(dv.inputs[1], tuple(C))
        nb._in(d.inputs[0], dv.outputs[0])
        nb._in(d.inputs[1], (1.0, 1.0, ZSQ))
        ln = nb.new('ShaderNodeVectorMath', operation='LENGTH')
        nb._in(ln.inputs[0], d.outputs[0])
        wob = nb.add(nb.mul(nb.sub(nb.noise(pos, scale=9.0, detail=2.0), 0.5), 0.07),
                     nb.mul(nb.sub(nb.noise(pos, scale=45.0, detail=3.0), 0.5), 0.022))
        dd = nb.add(ln.outputs['Value'], wob)
        if edge:      # frayed band just outside the hole
            return nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(dd, TEAR_R + 0.006)), 0.008, 0.002),
                          nb.remap(nb.noise(pos, scale=300.0, detail=1.0), 0.35, 0.6))
        return nb.remap(dd, TEAR_R + 0.001 - shrink, TEAR_R - 0.002 - shrink)

    def foam(nb, pos):
        return tear(nb, pos)

    def foam_dark(nb, pos):
        # crumbs and grime in the exposed padding
        pits = nb.remap(nb.noise(pos, scale=45.0, detail=4.0, rough=0.7), 0.5, 0.7, 0.0, 0.85)
        return nb.mul(tear(nb, pos, shrink=0.03), pits)

    def fray(nb, pos):
        return tear(nb, pos, edge=True)

    def batting(nb, pos):
        # matted grey-white cotton batting between the ticking and the foam, a band inside
        # the rip, fibrous (streaky noise)
        inner = tear(nb, pos, shrink=0.035)
        band = nb.mul(tear(nb, pos), nb.sub(1.0, inner))
        return nb.mul(band, nb.remap(nb.noise(pos, scale=140.0, detail=2.0), 0.3, 0.55, 0.5, 1.0))

    def dimples(nb, pos):
        # the ticking gathers into each tuft dimple (and holds dirt there)
        x, y, z = nb.xyz(pos)
        m = None
        for (bx, by) in BUTTONS:
            d = LC.dist2(nb, x, y, bx, by)
            k = nb.remap(d, 0.05, 0.008)
            m = k if m is None else nb.mx(m, k)
        return nb.mul(nb.mul(m, nb.math('GREATER_THAN', z, H - 0.06)), 0.55)

    extra = [(quilt, '#7a6a4a'),
             (dimples, '#9a7d50')]
    # water stains: a yellow-brown patchy fill and darker brown tide lines (same shapes)
    for (c, r, fill, rings, seed, sq) in (
            ((-0.20, 0.32, H), 0.30, 0.6, ((1.0, 0.9), (0.72, 0.5)), 1.0, (1.0, 1.0, 0.3)),
            ((0.30, -0.36, H), 0.20, 0.55, ((1.0, 0.9), (0.70, 0.55), (0.45, 0.35)), 2.0, (1.0, 1.0, 0.3)),
            ((-0.46, -0.66, H), 0.13, 0.5, ((1.0, 0.8),), 3.0, (1.0, 1.0, 0.3)),
            ((0.15, 0.70, H), 0.10, 0.65, ((1.0, 0.9),), 4.0, (1.0, 1.0, 0.3)),
            ((-W / 2, 0.55, 0.06), 0.18, 0.55, ((1.0, 0.8), (0.7, 0.4)), 5.0, (1.0, 1.0, 1.0)),
            ((0.42, 0.42, H), 0.07, 0.8, ((1.0, 0.8),), 6.0, (1.0, 1.0, 0.3))):
        extra.append((LC.tide_mask(c, r, fill=fill, rings=rings, squash=sq, seed=seed, part='fill'), '#ad8a4c'))
        extra.append((LC.tide_mask(c, r, fill=fill, rings=rings, squash=sq, seed=seed, part='ring'), '#76532a'))
    extra += [
             (LC.dust_mask(0.25, scale=3.0), '#9a9384'),
             (foam, '#b8873e'), (batting, '#b9b19c'), (fray, '#d6cbad'), (foam_dark, '#5a3c18')]
    L.wear(m, base=col, mottle=0.25, mottle_scale=2.2, grime='#5a4a32', cav_dist=0.05, cav_amt=0.65, floor_h=0.10,
           floor_amt=0.65, speckle=0.4, extra=extra, seed=1.5)
    return m


def build():
    tick = ticking_material()
    button = L.material('mattress_button', '#5f4e33', rough=0.8)
    welt = L.material('mattress_welt', '#5d6270', rough=0.8)
    lining = L.material('mattress_lining', '#bba57a', rough=0.9)
    L.wear(lining, mottle=0.3, mottle_scale=12.0, grime='#5e5038', cav_dist=0.02, cav_amt=0.7, speckle=0.4,
           chip='#e0d4b4', chip_edge=0.004, chip_amt=0.8, chip_scale=200.0, chip_thresh=0.45,
           extra=[(LC.stain_mask((C.x - 0.16, C.y + 0.22, H), 0.07, amount=0.8), '#8a6a3c')])
    brass = L.material('mattress_brass', '#9c8550', rough=0.45, metal=0.85)
    L.wear(button, mottle=0.2, mottle_scale=50.0, grime='#4b3e28', cav_amt=0.4)
    L.wear(welt, mottle=0.25, mottle_scale=8.0, grime='#4a4232', cav_dist=0.02, cav_amt=0.5, floor_h=0.05,
           floor_amt=0.5, speckle=0.3, chip='#b0a68e', chip_edge=0.003, chip_amt=0.4, chip_thresh=0.55)
    L.wear(brass, mottle=0.3, mottle_scale=80.0, grime='#3c3222', cav_amt=0.5, speckle=0.4)

    # ------------------------------------------------------------- body: box surface, bottom = one n-gon
    def br(a, b, n, extra=()):
        return sorted(set([round(v, 5) for v in np.linspace(a, b, n)] + [round(e, 5) for e in extra]))
    # grid lines run through every tufting button (so the dimples are sampled), plus extra
    # lines round the torn corner
    xs = br(-0.68, 0.68, 17, (-W / 2, W / 2, W / 2 - 0.03, W / 2 - 0.12, W / 2 - 0.20))
    ys = br(-0.88, 0.88, 23, (-D / 2, D / 2, -D / 2 + 0.03, -D / 2 + 0.12, -D / 2 + 0.20))
    zs = [0.0, 0.05, 0.10, 0.15, 0.18, H]
    ob = L.grid_box(xs, ys, zs, tick, 'mattress')
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context='FACES')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lr = bm.faces.layers.float.new('uv_lowres')
    for f in bm.faces:
        if f.normal.z < -0.9:
            f[lr] = 0.12
    for v in bm.verts:
        v.co = deform(v.co.copy())
    bm.to_mesh(ob.data)
    bm.free()
    L.smooth(ob, 40)
    p = [ob]
    # ------------------------------------------------------------- tufting buttons in the dimples
    for (bx, by) in BUTTONS:
        q = Vector((bx, by, H))
        if tear_dist(q) < TEAR_R + 0.06:
            continue
        c = deform(q)
        p.append(L.cylinder(0.013, 0.005, (c.x, c.y, c.z + 0.0005), mat=button, segs=6))
    # ------------------------------------------------------------- welt cord round the top edge, broken at the tear
    per = []
    n_side = {'x': 9, 'y': 12}
    corners = [(W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2), (-W / 2, -D / 2), (W / 2, -D / 2)]
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[i + 1]
        n = n_side['y'] if abs(x1 - x0) < 1e-6 else n_side['x']
        for k in range(n):
            per.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    per.append(corners[-1])
    # keep the part of the loop outside the tear: rotate so the tear sits at the ends
    pts = []
    for (x, y) in per:
        q = Vector((x, y, H))
        if tear_dist(q) > TEAR_R + 0.015:
            c = deform(q)
            o = Vector((math.copysign(1, x) if abs(abs(x) - W / 2) < 1e-6 else 0.0,
                        math.copysign(1, y) if abs(abs(y) - D / 2) < 1e-6 else 0.0, 0.0))
            pts.append(c + o * 0.003 + Vector((0, 0, -0.001)))
    # the loop starts on the right side after the tear and ends on the front side before it
    p.append(L.sweep(pts, 0.0058, sides=4, mat=welt, fillet=0.03, fillet_segs=2, name='welt'))
    # ------------------------------------------------------------- handles + vents on the long sides
    for s in (-1, 1):
        for yc in (-0.45, 0.45):
            hp = []
            for k in range(5):
                t = k / 4
                y = yc - 0.075 + 0.15 * t
                base = deform(Vector((s * W / 2, y, 0.10)))
                hp.append(base + Vector((s * (0.004 + 0.016 * math.sin(math.pi * t)), 0, -0.004 * math.sin(math.pi * t))))
            p.append(L.sweep(hp, 0.016, sides=4, mat=welt, scale_xy=(0.22, 1.0), up=(0, 0, 1), name='handle'))
        for yc in (-0.15, 0.15):
            c = deform(Vector((s * W / 2, yc, 0.12)))
            p.append(L.cylinder(0.0085, 0.003, (c.x + s * 0.0005, c.y, c.z), rot=(0, 90, 0), mat=brass, segs=8))
    # ------------------------------------------------------------- the ripped ticking, peeled back onto the top
    # (hinged on the inner rim of the tear, lying upside down: the plain back of the cloth up)
    ns, nt = 7, 5
    bm = bmesh.new()
    rows = []
    for i in range(ns + 1):
        s_ = i / ns
        th = math.radians(112 + 46 * s_)                     # arc round the corner, toward the centre
        hdir = Vector((math.cos(th), math.sin(th), 0.0))
        hinge = Vector((C.x, C.y, H)) + hdir * (TEAR_R + 0.004)
        ln = 0.03 + 0.10 * math.sin(math.pi * s_) ** 0.7 * (0.8 + 0.45 * LC.vnoise((s_ * 3.0, 0.3, 0.0), 1.0))
        ln *= 0.7 + 0.3 * s_
        row = []
        for j in range(nt + 1):
            t = j / nt
            q = hinge + hdir * (0.012 + ln * t)
            q.z = H
            top = deform(Vector((q.x, q.y, H)))
            lift = 0.004 * math.sin(math.pi * min(1.0, t * 2.2)) ** 0.7 if t < 0.46 else 0.0
            ztop = top.z + 0.002 + lift + 0.0025 * LC.vnoise((q.x, q.y, 0.0), 40.0) * t
            if j == 0:
                ztop = deform(Vector((hinge.x, hinge.y, H))).z - 0.001
            row.append(bm.verts.new((top.x, top.y, ztop)))
        rows.append(row)
    for i in range(ns):
        for j in range(nt):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    flap = L.obj_from_bm('flap', bm, lining)
    L.smooth(flap, 60)
    p.append(flap)
    ob = L.join(p, 'mattress')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 32},
                              {'az': -40, 'el': 28, 'zoom': 3.2, 'target': (0.55, -0.85, 0.12)},
                              {'az': 160, 'el': 40}]},
    }
