"""
Shared helpers for the cellar / gallery props (bulb_socket, light_switch, recorder,
mattress, furnace, water_heater, washer, dryer, utility_sink, old_sofa, gallery_bench,
sleeping_mat, paint_can). Built on props_lib (imported as L); nothing here changes it.

  art()            run cellar_art.py (system python3 + Pillow) and load the JPEG it draws
  tex_material()   material whose base colour is an image (own UVs, e.g. keep_uv panels)
  sample()         bake-time projected texture lookup (u, v sockets -> colour socket)
  *_mask()         extra wear masks for L.wear(extra=[...]): dust on top faces, tide-line
                   stains, rust streaks running down from a point, hand grime round a point
  vnoise()         smooth 3D noise for vertex deformation (mathutils Perlin)
  laundry_*()      the shared cabinet / console / knob parts of the washer and dryer
"""
import math
import os
import subprocess

import bpy
from mathutils import Vector
from mathutils import noise as mnoise

import props_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# textures
# =============================================================================
def art(kind, fname, *args):
    """draw a texture with cellar_art.py (system python3 + Pillow) into the prop's scratch
    dir (L.WORK) and return it as a loaded image datablock"""
    path = os.path.join(L.WORK, fname)
    subprocess.run(['python3', '-I', os.path.join(HERE, 'cellar_art.py'), kind, path] + [str(a) for a in args],
                   check=True)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = os.path.splitext(fname)[0]
    return img


def tex_material(name, img, rough=0.5, metal=0.0, color='#ffffff'):
    """material whose base colour is `img` on the mesh's own UVs (for keep_uv panels)"""
    m = L.material(name, color, rough=rough, metal=metal)
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.location = (-500, 300)
    nt.links.new(t.outputs['Color'], L.bsdf(m).inputs['Base Color'])
    return m


def sample(nb, img, u, v, extension='REPEAT', interp='Linear'):
    """colour of `img` at (u, v) (sockets or constants), for projected textures that are
    baked into the albedo atlas"""
    c = nb.new('ShaderNodeCombineXYZ')
    nb._in(c.inputs[0], u)
    nb._in(c.inputs[1], v)
    t = nb.new('ShaderNodeTexImage', image=img, extension=extension, interpolation=interp)
    nb._in(t.inputs['Vector'], c.outputs[0])
    return t.outputs['Color']


def lum(nb, col):
    """luminance-ish scalar of a colour socket"""
    n = nb.new('ShaderNodeRGBToBW')
    nb._in(n.inputs[0], col)
    return n.outputs[0]


def dist3(nb, pos, c):
    d = nb.new('ShaderNodeVectorMath', operation='DISTANCE')
    nb._in(d.inputs[0], pos)
    nb._in(d.inputs[1], tuple(c))
    return d.outputs['Value']


def dist2(nb, a, b, ca, cb, sa=1.0, sb=1.0):
    """sqrt(((a - ca) * sa)^2 + ((b - cb) * sb)^2) for scalar sockets a, b"""
    da = nb.mul(nb.sub(a, ca), sa)
    db = nb.mul(nb.sub(b, cb), sb)
    return nb.math('SQRT', nb.add(nb.mul(da, da), nb.mul(db, db)))


# =============================================================================
# wear masks: fn(nb, pos) -> mask socket, for L.wear(extra=[(fn, '#hex'), ...])
# =============================================================================
def dust_mask(amount=0.5, scale=8.0, nz0=0.55, nz1=0.95):
    """grey dust settled on upward-facing surfaces"""
    def fn(nb, pos):
        nz = nb.xyz(nb.geom('Normal'))[2]
        up = nb.remap(nz, nz0, nz1)
        br = nb.remap(nb.noise(pos, scale=scale, detail=4.0, rough=0.6), 0.35, 0.7, 0.4, 1.0)
        return nb.mul(nb.mul(up, br), amount)
    return fn


def stain_mask(c, r, amount=0.55, fill=0.3, rim=0.55, squash=(1.0, 1.0, 1.0)):
    """water / tea stain: pale fill and a darker tide line, wobbly outline (world sphere)"""
    def fn(nb, pos):
        p = nb.new('ShaderNodeVectorMath', operation='SUBTRACT')
        nb._in(p.inputs[0], pos)
        nb._in(p.inputs[1], tuple(c))
        q = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(q.inputs[0], p.outputs[0])
        nb._in(q.inputs[1], tuple(squash))
        d = nb.new('ShaderNodeVectorMath', operation='LENGTH')
        nb._in(d.inputs[0], q.outputs[0])
        wob = nb.add(nb.mul(nb.sub(nb.noise(pos, scale=3.0 / r, detail=2.0, rough=0.5), 0.5), r * 1.3),
                     nb.mul(nb.sub(nb.noise(pos, scale=14.0 / r, detail=2.0), 0.5), r * 0.25))
        dd = nb.add(d.outputs['Value'], wob)
        f = nb.mul(nb.remap(dd, r, r * 0.55), fill)
        rm = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(dd, r * 0.96)), r * 0.14, 0.0, smooth=True), rim)
        return nb.mul(nb.mx(f, rm), amount)
    return fn


def tide_mask(c, r, amount=1.0, fill=0.45, rings=((1.0, 1.0), (0.74, 0.55)), squash=(1.0, 1.0, 1.0), seed=0.0,
              part='both'):
    """dried water stain on fabric: lobed outline, a thin dark tide line at the edge (dirt
    carried outward), fainter inner tide lines from later wettings, patchy fill that is
    darker toward the edge. rings = [(radius factor, strength), ...]. part = 'fill' /
    'ring' / 'both' (call twice with the same shape to colour fill and tide lines apart)."""
    def fn(nb, pos):
        p = nb.new('ShaderNodeVectorMath', operation='SUBTRACT')
        nb._in(p.inputs[0], pos)
        nb._in(p.inputs[1], tuple(c))
        q = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(q.inputs[0], p.outputs[0])
        nb._in(q.inputs[1], tuple(squash))
        d = nb.new('ShaderNodeVectorMath', operation='LENGTH')
        nb._in(d.inputs[0], q.outputs[0])
        sp = nb.new('ShaderNodeVectorMath', operation='ADD')
        nb._in(sp.inputs[0], pos)
        nb._in(sp.inputs[1], (seed * 3.1, seed * 1.7, seed * 2.3))
        sp = sp.outputs[0]
        wob = nb.add(nb.mul(nb.sub(nb.noise(sp, scale=1.3 / r, detail=1.0, rough=0.4), 0.5), r * 1.0),
                     nb.add(nb.mul(nb.sub(nb.noise(sp, scale=5.0 / r, detail=2.0), 0.5), r * 0.05),
                            nb.mul(nb.sub(nb.noise(sp, scale=30.0 / r, detail=2.0), 0.5), r * 0.012)))
        dd = nb.add(d.outputs['Value'], wob)
        inside = nb.remap(dd, r * 1.005, r * 0.985)
        patchy = nb.remap(nb.noise(sp, scale=4.0 / r, detail=3.0), 0.3, 0.7, 0.55, 1.0)
        f = nb.mul(nb.mul(nb.mul(inside, nb.remap(dd, r * 0.1, r * 0.97, 0.35, 1.0)), patchy), fill)
        m = None
        for (k, s) in rings:
            w = r * 0.03
            ring = nb.remap(nb.math('ABSOLUTE', nb.sub(dd, r * k - w)), w * 1.6, 0.0, smooth=True)
            # tide lines are sharp on the outside, bleed a little inward
            ring = nb.mul(ring, s)
            m = ring if m is None else nb.mx(m, ring)
        if part == 'fill' or m is None:
            m = f
        elif part == 'both':
            m = nb.mx(m, f)
        return nb.mul(m, amount)
    return fn


def streak_mask(x, y, z_top, length, width, amount=0.8, axis_xy=None, fade_pow=2.0):
    """rust / dirt streak running down from (x, y, z_top) over `length`, `width` wide,
    on surfaces near that vertical line (distance measured in XY). amount > 1 saturates
    the core of the streak; fade_pow < 2 keeps it strong further down."""
    def fn(nb, pos):
        px, py, pz = nb.xyz(pos)
        d = dist2(nb, px, py, x, y)
        # wiggly width along the run
        w = nb.mul(width, nb.remap(nb.noise(pos, scale=18.0, detail=2.0), 0.3, 0.7, 0.6, 1.3))
        across = nb.math('LESS_THAN', d, w)
        soft = nb.sub(1.0, nb.mul(nb.math('DIVIDE', d, w), 0.75))
        below = nb.math('LESS_THAN', pz, z_top)
        fade = nb.remap(pz, z_top - length, z_top, 0.0, 1.0)
        fade = nb.mul(fade, fade) if fade_pow == 2.0 else nb.math('POWER', fade, fade_pow)
        n = nb.remap(nb.noise(pos, scale=60.0, detail=3.0), 0.3, 0.65, 0.45, 1.0)
        return nb.mul(nb.mul(nb.mul(nb.mul(across, soft), below), fade), nb.mul(n, amount))
    return fn


def face_run_mask(axis, c, z_top, length, width, facing=(0.0, -1.0, 0.0), amount=0.8, where=None):
    """a run down a (possibly sloped) face: distance measured along one horizontal axis
    ('x' or 'y') from c, only on faces whose normal points along `facing`;
    where = (axis index, lo, hi): also only where lo < position[axis] < hi (to keep it off
    an inner wall that faces the same way)"""
    def fn(nb, pos):
        px, py, pz = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        d = nb.math('ABSOLUTE', nb.sub(px if axis == 'x' else py, c))
        w = nb.mul(width, nb.remap(nb.noise(pos, scale=22.0, detail=2.0), 0.3, 0.7, 0.6, 1.25))
        w = nb.mul(w, nb.remap(pz, z_top - length, z_top, 0.55, 1.0))      # thins as it runs
        across = nb.math('DIVIDE', nb.sub(w, d), nb.mul(w, 0.3), clamp=True)    # 1 inside 0.7 w, 0 at w
        fac = nb.add(nb.add(nb.mul(n[0], facing[0]), nb.mul(n[1], facing[1])), nb.mul(n[2], facing[2]))
        on = nb.math('GREATER_THAN', fac, 0.5)
        span = nb.mul(nb.math('LESS_THAN', pz, z_top), nb.math('GREATER_THAN', pz, z_top - length))
        # rounded bead at the end of the run
        dz = nb.sub(pz, z_top - length)
        bead = nb.math('LESS_THAN', nb.math('SQRT', nb.add(nb.mul(d, d), nb.mul(dz, dz))), width * 0.9)
        if where is not None:
            v = (px, py, pz)[where[0]]
            on = nb.mul(on, nb.mul(nb.math('GREATER_THAN', v, where[1]), nb.math('LESS_THAN', v, where[2])))
        return nb.mul(nb.mul(nb.mx(nb.mul(across, span), bead), on), amount)
    return fn


def drip_mask(x0, y0, z_top, runs, amount=1.0):
    """vertical paint / rust runs on a vertical surface near (x0, y0): runs = [(dx_along, length,
    width), ...] measured along the horizontal tangent of that surface. Rounded drop ends."""
    def fn(nb, pos):
        px, py, pz = nb.xyz(pos)
        ang = nb.math('ARCTAN2', nb.sub(py, 0.0), nb.sub(px, 0.0))
        # slow sideways wander of the runs (paint never runs dead straight)
        wob = nb.sub(nb.noise(pos, scale=55.0, detail=2.0), 0.5)
        m = None
        for i, (dx, ln, w) in enumerate(runs):
            # dx measured as arc length around the vertical axis through the origin
            rr = math.hypot(x0, y0)
            a0 = math.atan2(y0, x0) + dx / max(rr, 1e-6)
            da = nb.math('ABSOLUTE', nb.sub(ang, a0))
            s = nb.math('ABSOLUTE', nb.add(nb.mul(da, rr), nb.mul(wob, w * (0.9 if i % 2 else -0.9))))
            zz = nb.sub(z_top, pz)                   # distance below the top
            # width: spreads into the rim spill at the top, thins slowly down the run
            wz = nb.mul(w, nb.add(nb.remap(zz, 0.0, ln, 1.05, 0.70), nb.mul(nb.remap(zz, 0.014, 0.0), 1.4)))
            body = nb.mul(nb.math('LESS_THAN', s, wz),
                          nb.mul(nb.math('GREATER_THAN', zz, -0.002), nb.math('LESS_THAN', zz, ln)))
            # tear-drop bead at the end of the run (taller than wide, sits on the end of the run)
            dz = nb.mul(nb.sub(zz, ln - w * 0.6), 0.62)
            bulb = nb.math('LESS_THAN', nb.math('SQRT', nb.add(nb.mul(s, s), nb.mul(dz, dz))), w * 1.12)
            r = nb.mx(body, bulb)
            m = r if m is None else nb.mx(m, r)
        return nb.mul(m, amount)
    return fn


def spot_mask(c, r, amount=0.6, scale=None):
    """soft grime round a world point (hands round a knob, a handle)"""
    def fn(nb, pos):
        d = dist3(nb, pos, c)
        f = nb.remap(d, r, r * 0.25)
        n = nb.remap(nb.noise(pos, scale=scale or (12.0 / r), detail=3.0), 0.35, 0.7, 0.3, 1.0)
        return nb.mul(nb.mul(f, n), amount)
    return fn


def box_mask(lo, hi, soft=0.01, amount=1.0, noise_scale=0.0, noise_amt=0.0):
    """mask of an axis-aligned world box (soft edges)"""
    def fn(nb, pos):
        px, py, pz = nb.xyz(pos)
        m = None
        for v, a, b in ((px, lo[0], hi[0]), (py, lo[1], hi[1]), (pz, lo[2], hi[2])):
            k = nb.mn(nb.remap(v, a - soft, a + soft), nb.remap(v, b + soft, b - soft))
            m = k if m is None else nb.mn(m, k)
        if noise_amt:
            m = nb.mul(m, nb.remap(nb.noise(pos, scale=noise_scale, detail=3.0), 0.3, 0.7, 1.0 - noise_amt, 1.0))
        return nb.mul(m, amount)
    return fn


def floor_rust_mask(h=0.06, amount=0.9, scale=25.0, thresh=0.52):
    """rust blooms along the bottom edge of steel cabinets (damp floor)"""
    def fn(nb, pos):
        z = nb.xyz(pos)[2]
        low = nb.remap(z, h, 0.0)
        n = nb.remap(nb.noise(pos, scale=scale, detail=5.0, rough=0.7), thresh, thresh + 0.16)
        return nb.mul(nb.mul(low, n), amount)
    return fn


# =============================================================================
# geometry helpers
# =============================================================================
def vnoise(p, scale=1.0, seed=0.0):
    """smooth noise in about -1..1 at point p (Vector / tuple)"""
    q = Vector(p) * scale + Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    return mnoise.noise(q, noise_basis='PERLIN_ORIGINAL')


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def tri_sum(objs):
    return sum(L.tri_count(o) for o in objs)


def set_uv_rect(ob, u0, v0, u1, v1, u_axis=(1, 0, 0), v_axis=(0, 1, 0)):
    """planar UVs over the part's own extent, squeezed into the rect (u0, v0)-(u1, v1)
    (a region of a shared texture). Call before place()/join (local coordinates)."""
    L.set_uv_planar(ob, u_axis, v_axis)
    uvl = ob.data.uv_layers['UVMap']
    for d in uvl.data:
        u, v = d.uv
        d.uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    return ob


def octa(c, r, rz=None, mat=None, name='bead'):
    """small octahedron 'bead' (6 verts, 8 tris), smooth shaded"""
    import bmesh
    bm = bmesh.new()
    rz = r if rz is None else rz
    vs = [bm.verts.new(Vector(c) + Vector(d)) for d in
          ((r, 0, 0), (0, r, 0), (-r, 0, 0), (0, -r, 0), (0, 0, rz), (0, 0, -rz))]
    for i in range(4):
        a, b = vs[i], vs[(i + 1) % 4]
        bm.faces.new((a, b, vs[4]))
        bm.faces.new((b, a, vs[5]))
    ob = L.obj_from_bm(name, bm, mat)
    ob.data.shade_smooth()
    return ob


def ngon_disc(c, r, n, h, mat=None, axis='Z', name='disc'):
    """flat n-gon cylinder (cheap round detail: screws, grommets)"""
    rot = {'Z': None, 'Y': (90, 0, 0), 'X': (0, 90, 0)}[axis]
    return L.cylinder(r, h, c, rot=rot, mat=mat, segs=n, name=name)


# =============================================================================
# washer / dryer (shared)
# =============================================================================
APP_W, APP_D, APP_H = 0.69, 0.69, 1.07      # overall (console top)
TOP_Z = 0.91                                # work top
CAB_D = 0.684                               # cabinet depth (+ 6 mm top overhang at the front = 0.69)
KICK = 0.055                                # toe kick height


def laundry_materials(prefix):
    """enamel cabinet, console trim, knob plastic, chrome, rubber feet, dark (openings)"""
    m = {
        'enamel': L.material(prefix + '_enamel', '#e9e7df', rough=0.3),
        'panel': L.material(prefix + '_panel', '#3b2f26', rough=0.4),
        'knob': L.material(prefix + '_knob', '#d9d6cc', rough=0.35),
        'chrome': L.material(prefix + '_chrome', '#c8c8c3', rough=0.22, metal=1.0),
        'dark': L.material(prefix + '_dark', '#191817', rough=0.7),
        'rubber': L.material(prefix + '_rubber', '#141414', rough=0.85),
    }
    return m


def rust_spots_mask(scale=10.0, thresh=0.67, amount=0.9, zmax=None):
    """sparse rust blooms anywhere (old enamel), optionally only below zmax"""
    def fn(nb, pos):
        n1 = nb.noise(pos, scale=scale, detail=5.0, rough=0.7)
        m = nb.remap(n1, thresh, thresh + 0.05)
        if zmax is not None:
            m = nb.mul(m, nb.remap(nb.xyz(pos)[2], zmax, zmax - 0.1))
        return nb.mul(m, amount)
    return fn


def laundry_wear(m, extra=(), seed=0.0):
    """shared wear of the washer / dryer enamel: yellowed, blotchy, rust blooming along the
    bottom and from chips, scuffed kick, grimy where hands go, dusty top"""
    L.bsdf(m['enamel']).inputs['Base Color'].default_value = L.col4('#e0dacb')
    L.wear(m['enamel'], mottle=0.2, mottle_scale=2.0, grime='#4f473c', cav_dist=0.03, cav_amt=0.65, floor_h=0.24,
           floor_amt=0.6, chip='#33291f', chip_edge=0.006, chip_amt=1.0, chip_scale=28.0, chip_thresh=0.5,
           speckle=0.45, streak=0.3, seed=seed,
           extra=[(floor_rust_mask(h=0.17, amount=1.0, scale=16.0, thresh=0.45), '#6b3a1c'),
                  (rust_spots_mask(scale=9.0, thresh=0.68, amount=0.85), '#7a4524'),
                  (spot_mask((0.0, -APP_D / 2, TOP_Z), 0.16, amount=0.55, scale=30.0), '#6a6152'),
                  (dust_mask(0.55, scale=4.0), '#a39d90')] + list(extra))
    L.wear(m['panel'], mottle=0.12, mottle_scale=20.0, grime='#1d1712', cav_dist=0.01, cav_amt=0.4, speckle=0.25,
           extra=[(dust_mask(0.4, scale=20.0, nz0=0.15, nz1=0.5), '#8f897d')])
    L.wear(m['knob'], mottle=0.2, mottle_scale=60.0, grime='#5c554a', cav_dist=0.008, cav_amt=0.7, speckle=0.35)
    L.wear(m['chrome'], mottle=0.35, mottle_scale=60.0, grime='#4a453c', cav_dist=0.008, cav_amt=0.7, speckle=0.5)


def laundry_cabinet(m, front_parts=True):
    """the enamel cabinet shared by washer and dryer: body with rounded vertical corners,
    porcelain top with a rolled front edge, recessed toe kick, levelling feet.
    Front faces -Y; back at +CAB_D/2. Returns parts."""
    p = []
    hw, hd = APP_W / 2, CAB_D / 2
    y0 = -APP_D / 2 + 0.006              # front plane (the top overhangs it by 6 mm)
    yb = -APP_D / 2 + CAB_D              # back plane
    # body shell (rounded vertical corners), from the toe kick to just under the top
    body = L.prism(L.rounded_rect(APP_W - 0.004, CAB_D - 0.004, 0.018, 3), TOP_Z - 0.03 - KICK, m['enamel'],
                   loc=(0, (y0 + yb) / 2, 0), bev=0.004, seg=2, z0=KICK)
    p.append(body)
    # top: a slab with a rolled front edge (bevel), slightly overhanging the front
    top = L.box_mm(-hw, hw, y0 - 0.006, yb, TOP_Z - 0.032, TOP_Z, m['enamel'], bev=0.012, seg=3)
    p.append(top)
    # toe kick: recessed dark plinth + four levelling feet
    p.append(L.box_mm(-hw + 0.02, hw - 0.02, y0 + 0.035, yb - 0.03, 0.012, KICK + 0.004, m['dark'], bev=0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.05), (y0 + 0.07) if sy < 0 else (yb - 0.07)
            p.append(L.cylinder(0.018, 0.012, (x, y, 0.006), mat=m['rubber'], segs=8))
            p.append(L.cylinder(0.006, 0.02, (x, y, 0.02), mat=m['chrome'], segs=6))
    return p


def laundry_console(m, dials, buttons=(), badge=True):
    """back control console on the top: enamel end caps, sloped front panel (dark brown
    graphics panel) with chrome-skirted dials. dials = [(x, radius), ...] on the panel;
    buttons = [x, ...] small push buttons. Returns (parts, panel_info)."""
    p = []
    hw = APP_W / 2
    yb = -APP_D / 2 + CAB_D                    # console back, flush with the cabinet back
    yf_bot, yf_top = yb - 0.115, yb - 0.075    # sloped front: bottom edge further forward
    z0, z1 = TOP_Z, APP_H
    # console body: closed prism in the YZ plane extruded along X (end caps = enamel)
    prof = [(yb, z0), (yb, z1 - 0.012), (yb - 0.012, z1), (yf_top, z1), (yf_top - 0.004, z1 - 0.006),
            (yf_bot, z0 + 0.012), (yf_bot, z0)]
    body = L.prism_x(prof, -hw, hw, m['enamel'], bev=0.003, seg=2)
    p.append(body)
    # graphics panel inset on the sloped face (dark brown), with a thin chrome trim strip on top
    ang = math.atan2(z1 - 0.006 - (z0 + 0.012), (yf_top - 0.004) - yf_bot)   # slope of the face
    face_mid = Vector((0.0, (yf_bot + yf_top - 0.004) / 2, (z0 + 0.012 + z1 - 0.006) / 2))
    fn = Vector((0.0, -math.sin(ang), math.cos(ang)))        # outward normal of the face (y-, z+)
    if fn.y > 0:
        fn = -fn
    flen = math.hypot((yf_top - 0.004) - yf_bot, (z1 - 0.006) - (z0 + 0.012))
    pan = L.box((APP_W - 0.06, flen - 0.018, 0.003), (0, 0, 0), m['panel'], bev=0.0012, seg=1)
    L.orient(pan, face_mid + fn * 0.0008, fn, roll=0)
    # orient() aligns local Z with fn; make sure the panel's long side stays along X
    p.append(pan)
    dial_parts = []
    for (x, r) in dials:
        c = face_mid + fn * 0.002 + Vector((x, 0, 0))
        sk = L.cylinder(r * 1.12, 0.006, (0, 0, 0), mat=m['chrome'], segs=24, bev=0.0015)
        L.orient(sk, c + fn * 0.003, fn)
        kb = L.cylinder(r, 0.026, (0, 0, 0), mat=m['knob'], segs=20, r2=r * 0.9, bev=0.003, bseg=2)
        L.orient(kb, c + fn * 0.019, fn)
        # pointer fin across the knob face
        fin = L.box((r * 1.5, 0.006, 0.010), (0, 0, 0), m['knob'], bev=0.002, seg=1)
        L.orient(fin, c + fn * 0.035, fn, roll=25.0)
        dial_parts += [sk, kb, fin]
    for x in buttons:
        c = face_mid + fn * 0.002 + Vector((x, 0, 0))
        b = L.box((0.022, 0.014, 0.010), (0, 0, 0), m['knob'], bev=0.003, seg=1)
        L.orient(b, c + fn * 0.005, fn)
        dial_parts.append(b)
    p += dial_parts
    up = Vector((0.0, 0.0, 1.0)) - fn * fn.z
    up.normalize()
    info = {'mid': face_mid, 'normal': fn, 'up': up, 'y_front_bot': yf_bot, 'y_back': yb, 'dials': dials,
            'buttons': buttons, 'half_h': (flen - 0.018) / 2}
    return p, info


def console_print(info, seed=0.0):
    """light print on the console's graphics panel: tick rings round the dials, short
    label bars above them, a thin rule along the top (mask for L.wear extra)"""
    mid, up = info['mid'], info['up']

    def fn(nb, pos):
        x, y, z = nb.xyz(pos)
        v = nb.add(nb.mul(nb.sub(y, mid.y), up.y), nb.mul(nb.sub(z, mid.z), up.z))
        m = nb.remap(nb.math('ABSOLUTE', nb.sub(v, info['half_h'] - 0.010)), 0.0012, 0.0004)
        for (xd, r) in info['dials']:
            dx = nb.sub(x, xd)
            rho = nb.math('SQRT', nb.add(nb.mul(dx, dx), nb.mul(v, v)))
            th = nb.math('ARCTAN2', v, dx)
            n = 30.0 if r > 0.03 else 8.0
            ring = nb.mul(nb.math('GREATER_THAN', rho, r * 1.12 + 0.004), nb.math('LESS_THAN', rho, r * 1.12 + 0.011))
            tick = nb.math('LESS_THAN', nb.math('FRACT', nb.mul(th, n / (2 * math.pi))), 0.28)
            m = nb.mx(m, nb.mul(ring, tick))
            # label bar above the dial
            bar = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(v, r * 1.12 + 0.022)), 0.0035, 0.0025),
                         nb.remap(nb.math('ABSOLUTE', dx), r * 0.9, r * 0.8))
            m = nb.mx(m, nb.mul(bar, nb.remap(nb.noise(pos, scale=160.0, detail=1.0), 0.40, 0.44)))
        for xb in info['buttons']:
            bar = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(v, 0.022)), 0.003, 0.002),
                         nb.remap(nb.math('ABSOLUTE', nb.sub(x, xb)), 0.022, 0.018))
            m = nb.mx(m, bar)
        return m
    return fn
