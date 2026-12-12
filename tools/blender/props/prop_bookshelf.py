"""
bookshelf - a 1970s teak-veneer bookcase (0.90 x 0.30 x 1.80 m): veneered chipboard
carcass on a recessed plinth, hardboard back, five book levels (bottom shelf + four
adjustable shelves on pins, sagging a few mm under the books). Filled unevenly: a set of
encyclopaedia volumes and atlases on the bottom shelf with a stack of big books lying flat,
paperbacks, cloth hardbacks, a few books leaning into the gaps, a short stack lying on the
top shelf; a Staffordshire-style china spaniel on the middle shelf and a small framed photo
lying face-down on the top shelf. Books are bevelled prisms (rounded spine, no hidden
bottom / back faces); their spines are cells of a spine sheet (house_art.py spines: cloth
hardbacks with gilt bands and labels, jacketed books, paperbacks, invented titles) baked
into the albedo atlas.

Origin: floor, centre. Front faces -Y. Back flat at y = +0.15 (stands against a wall).
"""
import math

import bmesh
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

W, D, H = 0.90, 0.30, 1.80
T = 0.018                        # board
IX = W / 2 - T                   # inner face of the sides
FY = -D / 2
SHELF_TOPS = [0.088, 0.436, 0.764, 1.092, 1.420]     # surfaces the books stand on
TOP_Z = H - T                    # underside of the top
NC = 32                          # cells in the spine sheet; the last one = page edges
SAG = [0.0015, 0.004, 0.003, 0.0035, 0.002]


def sag_at(i, x):
    return SAG[i] * max(0.0, 1.0 - (x / IX) ** 2)


def book(w, h, d, cell, mat, c=0.0025):
    """book prism in local coordinates: x 0..w (thickness), y 0..d (spine at y = 0, facing
    -Y), z 0..h. Rounded spine (two chamfers), no bottom / back faces. Corner attribute
    book_uv: spine -> its cell of the sheet, top -> the page cell, sides -> cover colour."""
    c = min(c, w * 0.3)
    sec = [(0.0, c), (c, 0.0), (w - c, 0.0), (w, c), (w, d), (0.0, d)]
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, 0.0)) for (x, y) in sec]
    hi = [bm.verts.new((x, y, h)) for (x, y) in sec]
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        if i == 4:                       # back (y = d): hidden
            continue
        f = bm.faces.new((lo[j], lo[i], hi[i], hi[j]))
        faces.append((f, i))
    top = bm.faces.new(hi)
    bm.normal_update()
    for f in bm.faces:                   # make every face point outward
        cen = f.calc_center_median()
        if f.normal.dot(cen - Vector((w / 2, d / 2, h / 2))) < 0:
            f.normal_flip()
    ob = L.obj_from_bm('book', bm, mat)
    me = ob.data
    a = me.attributes.new('book_uv', 'FLOAT_VECTOR', 'CORNER')
    u0, cw = cell / NC, 1.0 / NC
    vals = [0.0] * (len(me.loops) * 3)
    for p in me.polygons:
        nrm = p.normal
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if nrm.z > 0.9:                                      # top: page edges
                uv = ((NC - 1 + 0.15 + 0.7 * co.x / w) / NC, 0.1 + 0.8 * co.y / d)
            elif nrm.y < -0.3:                                   # spine + chamfers
                uv = (u0 + cw * (0.06 + 0.88 * co.x / w), co.z / h)
            else:                                                # sides: cover colour
                uv = (u0 + cw * 0.03, 0.5)
            vals[li * 3:li * 3 + 3] = (uv[0], uv[1], 0.0)
    a.data.foreach_set('vector', vals)
    L.smooth(ob, 50)
    return ob


def china_dog(mat, loc, scale=1.0, turn=0.0):
    """seated Staffordshire-style spaniel facing -Y on a flat oval base (metaballs ->
    remesh -> decimate). Returns (parts, to_world) - to_world maps dog-local points."""
    s = scale
    E = []

    def ball(c, r, size=None):
        E.append(('ELLIPSOID' if size else 'BALL', Vector(c) * s, r * s, size, None))
    ball((0, 0.012, 0.050), 0.040, (0.85, 1.0, 1.15))            # body
    ball((0, -0.018, 0.068), 0.030)                              # chest
    for sx in (-1, 1):
        ball((sx * 0.024, 0.024, 0.030), 0.026)                  # haunches
        ball((sx * 0.015, -0.034, 0.020), 0.012, (1.0, 1.0, 2.2))    # front legs
        ball((sx * 0.015, -0.040, 0.008), 0.012)                 # paws
        ball((sx * 0.025, -0.016, 0.092), 0.019, (0.5, 0.8, 1.7))    # ears, hanging against the head
    ball((0, -0.018, 0.118), 0.030)                              # head
    ball((0, -0.046, 0.110), 0.016)                              # muzzle
    ball((0.022, 0.052, 0.020), 0.012)                           # tail
    ob = LH.metaball_mesh(E, resolution=0.004 * s, threshold=0.6, name='dog')
    LH.voxel_remesh(ob, 0.003 * s)
    LH.decimate_to(ob, 420)
    L.deform(ob, lambda v: Vector((v.x, v.y, max(v.z, 0.006 * s))))
    ob.data.materials.append(mat)
    ob.data.shade_smooth()
    base = L.cylinder(0.042 * s, 0.008 * s, (0, -0.005 * s, 0.004 * s), mat=mat, segs=16, bev=0.002 * s)
    base.scale = (1.0, 1.25, 1.0)
    L.apply_mods(base)
    L.bake_xform(base)
    parts = [ob, base]
    for o in parts:
        L.bake_xform(o)
        L.place(o, loc, (0, 0, turn))
        L.bake_xform(o)
    a = math.radians(turn)

    def to_world(c):
        x, y, z = (c[0] * s, c[1] * s, c[2] * s)
        return (loc[0] + x * math.cos(a) - y * math.sin(a), loc[1] + x * math.sin(a) + y * math.cos(a), loc[2] + z)
    return parts, to_world


def dog_paint(to_world):
    """painted Staffordshire decoration: rust-red ears and patches, black eyes and nose,
    a gilt chain and locket, gilt line round the base (masks for L.wear extra)"""
    def blobs(cs, r):
        def fn(nb, pos):
            m = None
            for c in cs:
                d = LC.dist3(nb, pos, to_world(c))
                k = nb.remap(d, r, r * 0.75)
                m = k if m is None else nb.mx(m, k)
            n = nb.remap(nb.noise(pos, scale=180.0, detail=2.0), 0.3, 0.7, 0.75, 1.0)
            return nb.mul(m, n)
        return fn

    def chain(nb, pos):
        c = to_world((0, -0.018, 0.084))
        d = LC.dist3(nb, pos, c)
        z = nb.xyz(pos)[2]
        band = nb.remap(nb.math('ABSOLUTE', nb.sub(z, c[2] - 0.002)), 0.0026, 0.0014)
        near = nb.remap(d, 0.04, 0.03)
        lock = nb.remap(LC.dist3(nb, pos, to_world((0, -0.045, 0.074))), 0.006, 0.004)
        return nb.mx(nb.mul(band, near), lock)

    def base_line(nb, pos):
        z = nb.xyz(pos)[2]
        c = to_world((0, 0, 0.0065))
        return nb.remap(nb.math('ABSOLUTE', nb.sub(z, c[2])), 0.0012, 0.0006)
    return [(blobs([(0.025, -0.016, 0.092), (-0.025, -0.016, 0.092)], 0.024), '#8a3a1c'),
            (blobs([(0.012, 0.03, 0.06), (-0.02, 0.02, 0.035), (0.0, 0.005, 0.075)], 0.014), '#8a3a1c'),
            (chain, '#c89a3c'), (base_line, '#c89a3c'),
            (blobs([(0.012, -0.044, 0.124), (-0.012, -0.044, 0.124)], 0.0045), '#141210'),
            (blobs([(0.0, -0.062, 0.112)], 0.005), '#141210')]


def build():
    veneer = LH.wood('shelf_teak', base='#6b4026', dark='#3d200f', light='#8a5a36', rough=0.45, grain=0.5,
                     grime='#2a180c', chip='#a8825c', chip_thresh=0.6, floor_h=0.10,
                     extra=[(LC.dust_mask(0.5, scale=7.0, nz0=0.6, nz1=0.95), '#8d8476')])
    back = L.material('shelf_back', '#3a2618', rough=0.75)
    L.wear(back, mottle=0.2, mottle_scale=6.0, grime='#1c120a', cav_dist=0.06, cav_amt=0.6)
    sheet = LH.art('spines', 'book_spines.jpg')
    books = L.material('books', '#7a6a5a', rough=0.7)
    nb = L.NB(books)
    uv = nb.xyz(LH.attr(nb, 'book_uv'))
    base = LC.sample(nb, sheet, uv[0], uv[1], extension='EXTEND')
    L.wear(books, base=base, mottle=0.08, mottle_scale=12.0, grime='#2a241c', cav_dist=0.03, cav_amt=0.45,
           extra=[(LC.dust_mask(0.55, scale=9.0, nz0=0.7, nz1=0.95), '#9a9184')])
    china = L.material('china_glaze', '#ece6da', rough=0.12)
    frame_m = L.material('photo_frame', '#a99c80', rough=0.35, metal=0.8)
    card = L.material('photo_back', '#5a4632', rough=0.85)
    L.wear(frame_m, mottle=0.3, mottle_scale=40.0, grime='#3b3326', cav_dist=0.01, cav_amt=0.6, speckle=0.3)
    L.wear(card, mottle=0.2, mottle_scale=30.0, grime='#2c2218', cav_dist=0.01, cav_amt=0.4,
           extra=[(LC.dust_mask(0.5, scale=20.0), '#8a8274')])

    p = []

    def V(ob, axis='x'):
        LH.set_grain(ob, axis)
        p.append(ob)
        return ob

    # ------------------------------------------------------------- carcass
    for sx in (-1, 1):
        V(L.box_mm(sx * IX, sx * W / 2, FY, D / 2, 0.0, H, veneer, bev=0.0025, seg=1), 'z')
    V(L.box_mm(-IX, IX, FY, D / 2, TOP_Z, H, veneer, bev=0.0025, seg=1))
    V(L.box_mm(-IX, IX, FY + 0.03, FY + 0.048, 0.0, SHELF_TOPS[0] - T, veneer, bev=0.002, seg=1))   # plinth
    p.append(L.lowres(L.box_mm(-IX, IX, D / 2 - 0.006, D / 2 - 0.002, SHELF_TOPS[0] - T, TOP_Z, back, bev=0.0), 0.5))
    for i, zt in enumerate(SHELF_TOPS):
        sh = L.box_sub((2 * IX - 0.002, D - 0.011, T), (8, 1, 1), veneer)
        L.bevel(sh, 0.0025, 1)
        L.apply_mods(sh)
        L.place(sh, (0.0, (FY + 0.005 + D / 2 - 0.006) / 2, zt - T / 2))
        L.bake_xform(sh)
        if i > 0:
            L.deform(sh, lambda v, i=i: Vector((v.x, v.y, v.z - sag_at(i, v.x))))
        V(sh)
        if i > 0:                      # shelf pins under each corner
            for sx in (-1, 1):
                for yy in (FY + 0.04, D / 2 - 0.05):
                    p.append(L.cylinder(0.0025, 0.012, (sx * (IX - 0.006), yy, zt - T - 0.003), rot=(0, 90, 0),
                                        mat=frame_m, segs=6))

    # ------------------------------------------------------------- books
    rng = __import__('random').Random(7)
    bk = []

    def stand(x, i, w, h, d, cell, yoff=None):
        """standing book with its left face at x on level i; returns its right x"""
        o = book(w, h, d, cell, books)
        zb = SHELF_TOPS[i] - sag_at(i, x + w / 2) - 0.0004
        y = FY + 0.012 + (rng.random() * 0.02 if yoff is None else yoff)
        L.place(o, (x, y, zb))
        L.bake_xform(o)
        bk.append(o)
        return x + w

    def lean(x_against, i, w, h, d, cell, ang_deg, nb_h, side=-1):
        """book leaning toward side (-1 = left) against a neighbour face at x_against of
        height nb_h; returns the far x of its foot"""
        a = math.radians(ang_deg)
        o = book(w, h, d, cell, books)
        reach = h * math.sin(a) if h * math.cos(a) <= nb_h else nb_h * math.tan(a)
        if side < 0:
            px = x_against + reach                     # pivot = bottom-left edge
            rot, piv = -ang_deg, (px, 0.0)
            far = px + w * math.cos(a)
        else:
            px = x_against - reach                     # pivot = bottom-right edge
            rot, piv = ang_deg, (px - w, 0.0)
            far = px - w * math.cos(a)
        zb = SHELF_TOPS[i] - sag_at(i, px) - 0.0004
        y = FY + 0.015 + rng.random() * 0.015
        if side < 0:
            L.place(o, (px, y, zb), (0, rot, 0))
        else:
            # rotate about the bottom-right edge: shift the book so that edge is at the origin
            L.deform(o, lambda v: Vector((v.x - w, v.y, v.z)))
            L.place(o, (px, y, zb), (0, rot, 0))
        L.bake_xform(o)
        bk.append(o)
        return far

    def lie(x, z, i, w, h, d, cell, turn=0.0, yoff=0.0):
        """book lying on its back cover, spine to the front, from x along +X; returns top z"""
        o = book(w, h, d, cell, books)
        L.place(o, (0, 0, 0), (0, 90, 0))          # height -> +X, thickness -> -Z
        L.bake_xform(o)
        L.deform(o, lambda v: Vector((v.x, v.y, v.z + w)))
        cx = x + h / 2
        L.place(o, (cx, FY + 0.012 + yoff, z), (0, 0, turn))
        L.deform(o, lambda v: Vector((v.x - h / 2, v.y, v.z)))
        L.bake_xform(o)
        bk.append(o)
        return z + w

    def cells(n, pool):
        return [pool[rng.randrange(len(pool))] for _ in range(n)]

    cloth = [c for c in range(NC - 1) if c % 3 != 2]
    paper = [c for c in range(NC - 1) if c % 3 == 2]
    x0 = -IX + 0.003
    # level 0: encyclopaedia set, atlases, a stack of big books lying flat, a gap
    x = x0
    enc = cloth[3]
    for k in range(8):
        x = stand(x, 0, 0.044, 0.285, 0.215, enc, yoff=0.006) + 0.0008
    for (w, h, d) in ((0.03, 0.30, 0.24), (0.055, 0.27, 0.21), (0.024, 0.255, 0.19)):
        x = stand(x, 0, w, h, d, rng.choice(cloth)) + 0.001
    z = SHELF_TOPS[0] - 0.0004
    for (w, h, d, t) in ((0.045, 0.31, 0.24, 2.0), (0.032, 0.28, 0.22, -3.0), (0.028, 0.25, 0.19, 5.0)):
        z = lie(x + 0.02, z, 0, w, h, d, rng.choice(cloth), t)
    # level 1: paperbacks, two leaning into the gap at the right
    x = x0
    hs = []
    for k in range(26):
        w = rng.uniform(0.014, 0.03)
        h = rng.uniform(0.176, 0.198)
        hs.append(h)
        x = stand(x, 1, w, h, rng.uniform(0.105, 0.13), rng.choice(paper + cloth[:4])) + 0.0006
    x = lean(x, 1, 0.022, 0.19, 0.12, rng.choice(paper), 14.0, hs[-1])
    x = lean(x + 0.002, 1, 0.018, 0.181, 0.11, rng.choice(paper), 16.0, 0.19 * math.cos(math.radians(14)) - 0.01)
    # level 2: cloth hardbacks, then the china dog in the gap
    x = x0
    for k in range(13):
        x = stand(x, 2, rng.uniform(0.022, 0.042), rng.uniform(0.2, 0.255), rng.uniform(0.14, 0.18),
                  rng.choice(cloth)) + 0.0008
    x = lean(x, 2, 0.03, 0.23, 0.16, rng.choice(cloth), 11.0, 0.21)
    dog_x = 0.24
    dog, to_world = china_dog(china, (dog_x, -0.06, SHELF_TOPS[2] - sag_at(2, dog_x) - 0.0003), 1.0, -12.0)
    p.extend(dog)
    L.wear(china, mottle=0.05, mottle_scale=40.0, grime='#7a705e', cav_dist=0.008, cav_amt=0.5,
           extra=dog_paint(to_world) + [(LC.dust_mask(0.4, scale=30.0, nz0=0.6, nz1=0.95), '#a59c8c')])
    # a short row at the right end
    x = IX - 0.003 - 3 * 0.03
    for k in range(3):
        x = stand(x, 2, 0.029, rng.uniform(0.21, 0.24), 0.16, rng.choice(cloth)) + 0.0005
    # level 3: mixed run, a gap in the middle with a book leaning into it, the rest
    x = x0
    for k in range(11):
        x = stand(x, 3, rng.uniform(0.016, 0.04), rng.uniform(0.18, 0.25), rng.uniform(0.12, 0.17),
                  rng.choice(cloth + paper)) + 0.0007
    x = lean(x, 3, 0.026, 0.24, 0.16, rng.choice(cloth), 22.0, 0.20)
    x += 0.09
    for k in range(10):
        if x > IX - 0.045:
            break
        x = stand(x, 3, rng.uniform(0.018, 0.038), rng.uniform(0.18, 0.26), rng.uniform(0.12, 0.17),
                  rng.choice(cloth + paper)) + 0.0007
    # level 4: a few books, a stack lying flat, the photo frame face-down
    x = x0
    for k in range(7):
        x = stand(x, 4, rng.uniform(0.02, 0.04), rng.uniform(0.2, 0.27), rng.uniform(0.13, 0.18),
                  rng.choice(cloth)) + 0.0008
    x = lean(x, 4, 0.024, 0.22, 0.15, rng.choice(cloth), 9.0, 0.21)
    z = SHELF_TOPS[4] - sag_at(4, 0.0) - 0.0004
    for (w, h, d, t, yo) in ((0.03, 0.24, 0.17, -4.0, 0.0), (0.022, 0.21, 0.15, 3.0, 0.01),
                            (0.018, 0.19, 0.13, -2.0, 0.015)):
        z = lie(-0.12, z, 4, w, h, d, rng.choice(cloth + paper), t, yo)
    # photo frame lying face-down: frame moulding (silvered), card back, folded strut
    fx, fy, fz = 0.30, -0.035, SHELF_TOPS[4] - sag_at(4, 0.30)
    fr = []
    fr.append(L.box_mm(-0.065, 0.065, -0.09, 0.09, 0.0, 0.014, frame_m, bev=0.003, seg=1))
    fr.append(L.box_mm(-0.055, 0.055, -0.08, 0.08, 0.014, 0.0165, card, bev=0.0006, seg=1))
    fr.append(L.box_mm(-0.012, 0.012, -0.07, 0.035, 0.0165, 0.0185, card, bev=0.0006, seg=1))
    for o in fr:
        LH.put(o, (fx, fy, fz), (0, 0, 17.0))
    p.extend(fr)
    p.extend(bk)
    ob = L.join(p, 'bookshelf')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -25, 'el': 12}, {'az': -12, 'el': 10, 'zoom': 2.4, 'target': (0.1, -0.1, 0.95)},
                              {'az': 20, 'el': 25, 'zoom': 2.6, 'target': (0.05, -0.1, 1.5)}]},
    }
