"""
carpet_hill - the room's own wall-to-wall carpet risen into a smooth mound, 3.6 x 2.8 m, 2.10 m
high, as if the floor underneath had swollen: a near-flat 0.6 x 0.6 m top centred at glTF
(x +0.10, z -0.10) for the plastic chair (game: chair at y = 2.12, hill at yaw 0.3), steep
flanks pulled into tension creases running down from the top's corners, a straight carpet
seam crossing the front flank (the pile pattern does not line up across it), and one torn
split on the left flank (about 1.1 m up) gaping onto the grey felt underlay, its cut edges
showing the jute backing. A long flared foot: height and slope run out smoothly at the
footprint's edge, where the surface passes 4 mm under the floor plane (no vertical edge, no
gap, no coplanar band to flicker).

Carpet: public/textures/l0_carpet_albedo.jpg (+ the normal map's shading term, as the floor
shader applies it) projected from above at the floor's scale (1.6 m per repeat) in the game's
world frame for this placement (pits.py: x 67.0, z 19.6, yaw 0.3), so the pattern runs on from
the floor at the foot; desaturated (mix 0.32 toward luminance) and tinted (0.74, 0.72, 0.66)
like the game's carpet_wet floor. Where the flanks are steeper than ~55 degrees the
projection blends to horizontal ones so the pile is not stretched.

Origin: floor, centre of the footprint. Front faces -Y (glTF +Z).
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import props_lib as L
import props_lib_a4b as B
import props_lib_cellar as LC
import props_lib_house as LH

HX, HY = 1.80, 1.40             # footprint half sizes (Blender x, y)
SE_P = 3.2                      # superellipse exponent of the foot's outline
H = 2.124                       # plateau top: the chair's feet (game y 2.12) press ~2-4 mm into the pile
EPS = 0.004                     # the foot runs this far under the floor at the edge
C = np.array([0.10, 0.10])      # plateau centre (glTF x +0.10, z -0.10)
PLAT = 0.30                     # plateau half size
YAW, OX, OZ = 0.3, 67.0, 19.6   # the hill's placement in pits.py (world frame of the carpet)
TILE = 1.6
TINT = (0.74, 0.72, 0.66)
Y_SEAM = -0.46                  # the seam line (Blender y), across the front flank
TEAR_XY = (-0.86, -0.16)        # tear centre in plan
TEAR_LEN, TEAR_GAPE = 0.32, 0.052
TRIS = 2900

# tension creases: (angle deg from the plateau centre, amplitude m, width m, t start, t end, bend rad)
CREASES = [(42, 0.040, 0.075, 0.04, 0.80, 0.10), (133, 0.046, 0.080, 0.03, 0.85, -0.12),
           (226, 0.044, 0.085, 0.04, 0.80, 0.10), (312, 0.040, 0.075, 0.05, 0.78, -0.08),
           (8, 0.022, 0.050, 0.10, 0.62, 0.15), (95, 0.026, 0.055, 0.08, 0.60, -0.10),
           (172, 0.022, 0.060, 0.12, 0.66, 0.08), (262, 0.026, 0.050, 0.10, 0.58, 0.12),
           (290, 0.018, 0.045, 0.20, 0.60, 0.0), (60, 0.016, 0.045, 0.18, 0.55, 0.0)]
# broad lumps (x, y, amplitude, radius): the floor under it did not rise evenly
LUMPS = [(-0.75, 0.45, 0.07, 0.45), (0.95, -0.35, -0.05, 0.40), (0.55, 0.75, 0.05, 0.35),
         (-0.40, -0.70, -0.04, 0.35)]


# =============================================================================
# the height field (numpy, vectorised)
# =============================================================================
def se_norm(x, y):
    return (np.abs(x / HX) ** SE_P + np.abs(y / HY) ** SE_P) ** (1.0 / SE_P)


def boundary_r(theta):
    """distance from the plateau centre to the foot's outline along theta (bisection)"""
    ct, st = np.cos(theta), np.sin(theta)
    lo = np.zeros_like(theta)
    hi = np.full_like(theta, 3.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        out = se_norm(C[0] + mid * ct, C[1] + mid * st) > 1.0
        hi = np.where(out, mid, hi)
        lo = np.where(out, lo, mid)
    return (lo + hi) / 2


def plateau_r(theta):
    q = 7.0
    return PLAT / (np.abs(np.cos(theta)) ** q + np.abs(np.sin(theta)) ** q) ** (1.0 / q)


def polar(x, y):
    dx, dy = x - C[0], y - C[1]
    rho = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    rp, rb = plateau_r(th), boundary_r(th)
    t = np.clip((rho - rp) / (rb - rp), 0.0, 1.0)
    return th, rho, t, rp, rb


def profile(t, th):
    """1 at the plateau's edge, 0 at the foot, a rounded shoulder, steep middle, long flare"""
    g = 0.80 + 0.08 * np.sin(2 * th + 0.7) + 0.05 * np.sin(3 * th + 2.1)
    s = t ** g
    return 0.5 * (1.0 + np.cos(np.pi * s))


def base_height(x, y):
    th, rho, t, rp, rb = polar(x, y)
    h = H * profile(t, th)
    # the plateau itself: a whisper of a dome (near flat, within ~6 mm)
    inside = rho < rp
    h = np.where(inside, H + 0.0 * rho, h)
    h -= 0.004 * np.clip(rho / PLAT, 0, 1) ** 2 * inside
    # lumps fade at the plateau and the foot
    env = np.sin(np.pi * np.clip(t, 0, 1)) ** 1.5
    for (lx, ly, a, r) in LUMPS:
        h += a * np.exp(-((x - lx) ** 2 + (y - ly) ** 2) / r ** 2) * env
    # run out under the floor at the outline (smooth, slope ~0)
    q = se_norm(x, y)
    h -= EPS * np.clip((q - 0.80) / 0.20, 0.0, 1.0) ** 2
    h = np.where(q >= 1.0, -EPS, h)
    return h


def crease_field(x, y):
    """signed crease displacement (ridges +, the troughs beside them -)"""
    th, rho, t, rp, rb = polar(x, y)
    d = np.zeros_like(x)
    for (ang, amp, w, ts, te, bend) in CREASES:
        a = math.radians(ang) + bend * t
        dth = np.angle(np.exp(1j * (th - a)))
        s = rho * np.sin(dth)
        front = np.cos(dth) > 0
        ww = w * (0.6 + 0.9 * t)
        u = s / ww
        ricker = (1.0 - 1.6 * u * u) * np.exp(-u * u)
        env = np.clip((t - ts) / 0.10, 0, 1) * np.clip((te - t) / 0.25, 0, 1)
        env = env * env * (3 - 2 * env)
        d += amp * ricker * env * front
    return d


def tear_frame():
    tx, ty = TEAR_XY
    e = 1e-3
    hz = float(base_height(np.array([tx]), np.array([ty]))[0])
    gx = float((base_height(np.array([tx + e]), np.array([ty])) - base_height(np.array([tx - e]), np.array([ty])))[0]) / (2 * e)
    gy = float((base_height(np.array([tx]), np.array([ty + e])) - base_height(np.array([tx]), np.array([ty - e])))[0]) / (2 * e)
    T0 = Vector((tx, ty, hz))
    u = Vector((-gy, gx, 0.0)).normalized()                 # along the contour
    v = Vector((gx, gy, gx * gx + gy * gy)).normalized()   # up the slope, in the surface
    return T0, u, v


def tear_lens(du, dv, soft=0.0):
    """1 inside the lens (long axis du), with an optional soft rim"""
    hl = TEAR_LEN / 2
    k = np.clip(1.0 - (du / hl) ** 2, 0.0, 1.0) ** 0.7
    half = TEAR_GAPE / 2 * k
    if soft <= 0:
        return (np.abs(dv) < half).astype(float)
    return np.clip((half + soft - np.abs(dv)) / soft, 0.0, 1.0) * (k > 0)


def displacement(x, y, z, T0, tu, tv):
    """displacement along the normal: creases, the seam's peaked ridge, the tear (sunk to the
    underlay, its lips raised)"""
    th, rho, t, rp, rb = polar(x, y)
    d = crease_field(x, y)
    fade = np.clip((z - 0.03) / 0.25, 0, 1)
    d += 0.0045 * np.exp(-((y - Y_SEAM) / 0.007) ** 2) * fade
    px, py, pz = x - T0.x, y - T0.y, z - T0.z
    du = px * tu.x + py * tu.y + pz * tu.z
    dv = px * tv.x + py * tv.y + pz * tv.z
    inner = tear_lens(du, dv, soft=0.004)
    lip = tear_lens(du, dv * 0.55, soft=0.012) * (1.0 - tear_lens(du, dv, soft=0.002))
    d += -0.014 * inner + 0.006 * lip
    return d


# =============================================================================
def axis(lo, hi, step, fine):
    """sorted breakpoints: `step` everywhere, finer inside the (a, b, step) ranges"""
    v = set(np.round(np.arange(lo, hi + 1e-9, step), 5))
    v.add(round(hi, 5))
    for (a, b, s) in fine:
        v |= set(np.round(np.arange(max(lo, a), min(hi, b) + 1e-9, s), 5))
    return np.array(sorted(v))


def build_mesh(mat):
    T0, tu, tv = tear_frame()
    xs = axis(-HX, HX, 0.025, [(TEAR_XY[0] - 0.24, TEAR_XY[0] + 0.24, 0.006)])
    ys = axis(-HY, HY, 0.025, [(TEAR_XY[1] - 0.24, TEAR_XY[1] + 0.24, 0.006), (Y_SEAM - 0.03, Y_SEAM + 0.03, 0.004)])
    X, Y = np.meshgrid(xs, ys)
    Z = base_height(X, Y)
    gy, gx = np.gradient(Z, ys, xs)
    N = np.dstack([-gx, -gy, np.ones_like(Z)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    D = displacement(X, Y, Z, T0, tu, tv)
    q = se_norm(X, Y)
    D *= (q < 0.995)
    P = np.dstack([X, Y, Z]) + N * D[..., None]
    ny, nx = X.shape
    bm = bmesh.new()
    vs = [[bm.verts.new(P[j, i]) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            # skip quads entirely outside the foot's outline (all under the floor)
            if min(q[j, i], q[j, i + 1], q[j + 1, i], q[j + 1, i + 1]) > 1.03:
                continue
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    ob = L.obj_from_bm('carpet_hill', bm, mat)
    ob.data.shade_smooth()
    print(f'[carpet_hill] grid {nx} x {ny}, {L.tri_count(ob)} tris before decimation; tear at {tuple(round(c, 3) for c in T0)}')
    LH.decimate_to(ob, TRIS)
    ob.data.shade_smooth()
    # per-vertex crease value for the bake (ridges lighter, troughs darker)
    me = ob.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    cr = crease_field(co[:, 0], co[:, 1])
    a = me.attributes.new('crease', 'FLOAT', 'POINT')
    a.data.foreach_set('value', cr.astype(np.float32))
    return ob, (T0, tu, tv)


# =============================================================================
def carpet_material(frame):
    T0, tu, tv = frame
    alb = bpy.data.images.load(f'{B.ROOT}/public/textures/l0_carpet_albedo.jpg', check_existing=True)
    nrm = bpy.data.images.load(f'{B.ROOT}/public/textures/l0_carpet_normal.jpg', check_existing=True)
    nrm.colorspace_settings.name = 'Non-Color'
    m = L.material('carpet', '#8a7d45', rough=0.95)
    nb = L.NB(m)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    n = nb.xyz(nb.geom('Normal'))
    c, s = math.cos(YAW), math.sin(YAW)
    # the game's world frame: (xw, yw) = (world x, -world z) for this placement; the floor's uv is (xw, yw) / 1.6
    xw = nb.add(nb.sub(nb.mul(x, c), nb.mul(y, s)), OX)
    yw = nb.sub(nb.add(nb.mul(x, s), nb.mul(y, c)), OZ)
    # across the seam (the far side of it is another width of carpet): the pattern is offset
    other = nb.math('LESS_THAN', y, Y_SEAM)
    xw = nb.add(xw, nb.mul(other, 0.53))
    yw = nb.add(yw, nb.mul(other, 0.29))
    k = 1.0 / TILE
    nxw = nb.sub(nb.mul(n[0], c), nb.mul(n[1], s))
    nyw = nb.add(nb.mul(n[0], s), nb.mul(n[1], c))
    wt = nb.remap(nb.math('ABSOLUTE', n[2]), 0.44, 0.62, smooth=True)          # top projection weight
    ax3 = nb.math('POWER', nb.math('ABSOLUTE', nxw), 3.0)
    ay3 = nb.math('POWER', nb.math('ABSOLUTE', nyw), 3.0)
    wxs = nb.math('DIVIDE', ax3, nb.add(nb.add(ax3, ay3), 1e-5))
    zz = nb.add(z, 0.37)

    def proj(img):
        top = LC.sample(nb, img, nb.mul(xw, k), nb.mul(yw, k))
        sx = LC.sample(nb, img, nb.mul(yw, k), nb.mul(zz, k))       # faces looking along xw
        sy = LC.sample(nb, img, nb.mul(xw, k), nb.mul(zz, k))       # faces looking along yw
        side = nb.mix(wxs, sy, sx)
        return nb.mix(wt, side, top)
    col = proj(alb)
    # the floor shader: desaturate toward luminance (mix 0.68 toward the colour), then the tint
    lum = LC.lum(nb, col)
    col = nb.mix(0.68, lum, col)
    col = nb.mix(1.0, col, (*TINT, 1.0), blend='MULTIPLY')
    # ... and its normal-map shading term: light *= mix(1, 0.5 + 0.5 * n.z, 0.5)
    nm = nb.xyz(proj(nrm))
    nx_ = nb.sub(nb.mul(nm[0], 2.0), 1.0)
    ny_ = nb.sub(nb.mul(nm[1], 2.0), 1.0)
    nz_ = nb.sub(nb.mul(nm[2], 2.0), 1.0)
    ln = nb.math('SQRT', nb.add(nb.add(nb.mul(nx_, nx_), nb.mul(ny_, ny_)), nb.mul(nz_, nz_)))
    det = nb.add(0.75, nb.mul(nb.math('DIVIDE', nz_, ln), 0.25))
    col = nb.mix(1.0, col, det, blend='MULTIPLY')

    # ---------------------------------------------------------------- wear on the carpet
    def stretched(nb_, p):
        # on the steep flanks the pile is pulled open: paler, greyer, the backing glints through
        st = nb_.remap(nb_.math('ABSOLUTE', nb_.xyz(nb_.geom('Normal'))[2]), 0.62, 0.32)
        g = nb_.remap(nb_.noise(nb_.vscale(p, (30.0, 30.0, 6.0)), scale=4.0, detail=3.0), 0.35, 0.65, 0.5, 1.0)
        return nb_.mul(nb_.mul(st, g), 0.38)

    def ridges(nb_, p):
        cr = B.attr_f(nb_, 'crease')
        return nb_.mul(nb_.remap(cr, 0.006, 0.03), 0.45)

    def troughs(nb_, p):
        cr = B.attr_f(nb_, 'crease')
        return nb_.mul(nb_.remap(cr, -0.002, -0.012), 0.5)

    def seam(nb_, p):
        x_, y_, z_ = nb_.xyz(p)
        line = nb_.remap(nb_.math('ABSOLUTE', nb_.sub(y_, Y_SEAM)), 0.0022, 0.0006)
        fray = nb_.remap(nb_.noise(nb_.vscale(p, (60.0, 400.0, 60.0)), scale=1.0, detail=2.0), 0.4, 0.6, 0.5, 1.0)
        fade = nb_.remap(z_, 0.02, 0.30)
        return nb_.mul(nb_.mul(line, fray), fade)

    def seam_side(nb_, p):
        # the other width is from another dye lot: a shade darker and a touch greener
        x_, y_, z_ = nb_.xyz(p)
        side = nb_.remap(y_, Y_SEAM + 0.001, Y_SEAM - 0.001)
        return nb_.mul(nb_.mul(side, nb_.remap(z_, 0.02, 0.45)), 0.16)

    def tear_uv(nb_, p):
        d = nb_.new('ShaderNodeVectorMath', operation='SUBTRACT')
        nb_._in(d.inputs[0], p)
        nb_._in(d.inputs[1], tuple(T0))
        du = nb_.new('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        nb_._in(du.inputs[0], d.outputs[0])
        nb_._in(du.inputs[1], tuple(tu))
        dv = nb_.new('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        nb_._in(dv.inputs[0], d.outputs[0])
        nb_._in(dv.inputs[1], tuple(tv))
        return du.outputs['Value'], dv.outputs['Value']

    def lens_half(nb_, du):
        hl = TEAR_LEN / 2
        q = nb_.math('MAXIMUM', nb_.sub(1.0, nb_.mul(nb_.math('DIVIDE', du, hl), nb_.math('DIVIDE', du, hl))), 0.0)
        return nb_.mul(nb_.math('POWER', q, 0.7), TEAR_GAPE / 2)

    def underlay(nb_, p):
        du, dv = tear_uv(nb_, p)
        half = lens_half(nb_, du)
        # ragged edge: the cut wanders by a few mm
        rag = nb_.mul(nb_.sub(nb_.noise(p, scale=90.0, detail=3.0), 0.5), 0.006)
        return nb_.math('LESS_THAN', nb_.add(nb_.math('ABSOLUTE', dv), rag), half)

    def felt(nb_, p):
        # flecks in the felt underlay
        return nb_.mul(underlay(nb_, p), nb_.mul(nb_.remap(nb_.noise(p, scale=220.0, detail=2.0), 0.55, 0.7), 0.7))

    def backing(nb_, p):
        du, dv = tear_uv(nb_, p)
        half = lens_half(nb_, du)
        rag = nb_.mul(nb_.sub(nb_.noise(p, scale=90.0, detail=3.0), 0.5), 0.006)
        e = nb_.sub(nb_.add(nb_.math('ABSOLUTE', dv), rag), half)
        band = nb_.mul(nb_.math('GREATER_THAN', e, 0.0), nb_.math('LESS_THAN', e, 0.006))
        fr = nb_.remap(nb_.noise(nb_.vscale(p, (200.0, 200.0, 200.0)), scale=1.0, detail=2.0), 0.35, 0.55)
        return nb_.mul(band, nb_.add(0.5, nb_.mul(fr, 0.5)))

    def stains(nb_, p):
        m1 = LC.tide_mask((-0.35, -0.95, 0.45), 0.22, amount=0.35, fill=0.25, seed=3.0)(nb_, p)
        m2 = LC.tide_mask((1.05, 0.55, 0.85), 0.18, amount=0.3, fill=0.2, seed=7.0)(nb_, p)
        return nb_.mx(m1, m2)

    def top_dust(nb_, p):
        up = nb_.remap(nb_.xyz(nb_.geom('Normal'))[2], 0.9, 0.99)
        hi = nb_.remap(nb_.xyz(p)[2], 1.6, 2.0)
        return nb_.mul(nb_.mul(up, hi), nb_.mul(nb_.remap(nb_.noise(p, scale=6.0, detail=3.0), 0.3, 0.7, 0.4, 1.0),
                                                0.35))

    L.wear(m, base=col, mottle=0.05, mottle_scale=2.0, grime='#3f3826', cav_dist=0.08, cav_amt=0.35, floor_h=0.0,
           speckle=0.0, extra=[(stretched, '#a39a7c'), (ridges, '#aea47e'), (troughs, '#45402c'),
                               (seam_side, '#55553a'), (seam, '#2c281d'), (stains, '#5c5134'),
                               (top_dust, '#8f8b7e'), (backing, '#7e6a4b'), (underlay, '#6a6862'),
                               (felt, '#8b8780')])
    return m


def build():
    # the frame of the tear is needed by the material: build the mesh first (with a stand-in)
    stand = L.material('carpet_tmp', '#888888')
    ob, frame = build_mesh(stand)
    mat = carpet_material(frame)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    bpy.data.materials.remove(stand)
    ob = L.join([ob], 'carpet_hill')
    T0 = frame[0]
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -40, 'el': 16}, {'az': 150, 'el': 24},
                              {'az': -95, 'el': 12, 'zoom': 4.0, 'target': (T0.x, T0.y, T0.z)},
                              {'az': -20, 'el': 62}]},
    }
