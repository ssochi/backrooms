"""
Shared helpers for the A3 "house" props (grandfather_clock, bookshelf, tv_stand, sideboard,
armchair, rug, portrait, backpack, pool_ladder, interior_door, growth_a/b/c). Built on
props_lib (imported as L) and props_lib_cellar (LC); nothing here changes them.

  art()             run house_art.py (system python3 + Pillow) and load the JPEG it draws
  profile_sweep()   sweep a 2D moulding profile along a polyline with mitred corners
  hmould()          horizontal moulding round the front and both sides of a box (open back)
  set_grain()       tag a part's faces with its wood-grain direction (x / y / z)
  wood()            veneer material: grain along each part's tagged direction + wear
  attr()            Attribute node (bake-time lookups of per-part data)
  glass()           thin glass (alpha blend, glTF alphaMode BLEND)
  triplanar()       bake-time projected image (upholstery patterns) blended by the normal
  blob / growth     metaball masses -> voxel remesh -> noise relief -> decimate (growth_*)
"""
import math
import os
import subprocess

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils import noise as mnoise

import props_lib as L
import props_lib_cellar as LC

HERE = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# textures
# =============================================================================
def art(kind, fname=None):
    """draw a texture with house_art.py into the prop's scratch dir (L.WORK), load it"""
    fname = fname or f'{kind}.jpg'
    path = os.path.join(L.WORK, fname)
    subprocess.run(['python3', '-I', os.path.join(HERE, 'house_art.py'), kind, path], check=True)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = os.path.splitext(fname)[0]
    return img


def attr(nb, name, out='Vector'):
    """Attribute node output (Vector / Fac / Color) for a mesh attribute"""
    n = nb.new('ShaderNodeAttribute', attribute_name=name, attribute_type='GEOMETRY')
    return n.outputs[out]


def set_face_attr(ob, name, value):
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'FACE')
    a.data.foreach_set('value', [float(value)] * len(me.polygons))
    return ob


def set_point_vec(ob, name, fn):
    """FLOAT_VECTOR point attribute = fn(local vertex co) (not exported to glTF)"""
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT_VECTOR', 'POINT')
    vals = []
    for v in me.vertices:
        vals.extend(fn(v.co))
    a.data.foreach_set('vector', vals)
    return ob


def set_corner_vec(ob, name, fn):
    """FLOAT_VECTOR corner attribute = fn(poly, loop vertex co)"""
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT_VECTOR', 'CORNER')
    vals = [0.0] * (len(me.loops) * 3)
    for p in me.polygons:
        for li in p.loop_indices:
            q = fn(p, me.vertices[me.loops[li].vertex_index].co)
            vals[li * 3:li * 3 + 3] = q
    a.data.foreach_set('vector', vals)
    return ob


# =============================================================================
# materials
# =============================================================================
def glass(name, color='#1f2523', alpha=0.22, rough=0.04):
    """thin window glass: alpha blend (the exporter writes alphaMode BLEND for alpha < 1)"""
    m = L.material(name, color, rough=rough)
    b = L.bsdf(m)
    b.inputs['Alpha'].default_value = alpha
    b.inputs['IOR'].default_value = 1.5
    m.surface_render_method = 'BLENDED'
    return m


def set_grain(ob, axis):
    """wood-grain direction of a part: 'x', 'y' or 'z' (face attribute, read by wood())"""
    return set_face_attr(ob, 'grain', {'x': 0.0, 'y': 1.0, 'z': 2.0}[axis])


def grain_mask(nb, pos, scale=10.0, distort=9.0, along_k=0.4, seed=0.0):
    """0..1 dark-grain mask: figure runs along the part's tagged 'grain' axis"""
    x, y, z = nb.xyz(pos)
    g = attr(nb, 'grain', 'Fac')
    out = None
    for i, (along, a1, a2) in enumerate(((x, y, z), (y, x, z), (z, x, y))):
        across = nb.add(a1, nb.mul(a2, 0.83))
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.add(nb.mul(across, scale), seed * 3.1))
        nb._in(v.inputs[1], nb.mul(along, along_k))
        nb._in(v.inputs[2], nb.mul(across, 0.5))
        w = nb.remap(nb.wave(v.outputs[0], scale=5.0, distort=distort, detail=3.0, direction='X'), 0.35, 0.95)
        sel = nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.sub(g, float(i))), 0.5)
        term = nb.mul(w, sel)
        out = term if out is None else nb.add(out, term)
    return out


def wood(name, base='#4a2c1a', dark='#2a170c', light=None, rough=0.42, grain=0.45, grime='#22140b',
         chip='#9a7656', chip_thresh=0.57, floor_h=0.10, extra=(), seed=0.0, mottle=0.12, cav_amt=0.5,
         scale=10.0):
    """veneer / solid wood with the grain of every part along its tag (set_grain), wear"""
    m = L.material(name, base, rough=rough)
    nb = L.NB(m)
    pos = nb.geom('Position')
    gm = grain_mask(nb, pos, scale=scale, seed=seed)
    c = nb.mix(nb.mul(gm, grain), base, dark)
    if light:
        fl = nb.remap(nb.noise(pos, scale=3.0, detail=3.0, rough=0.5), 0.4, 0.7)
        c = nb.mix(nb.mul(fl, 0.25), c, light)
    L.wear(m, base=c, mottle=mottle, mottle_scale=5.0, grime=grime, cav_dist=0.03, cav_amt=cav_amt,
           floor_h=floor_h, floor_amt=0.35, chip=chip, chip_edge=0.003, chip_amt=0.85, chip_thresh=chip_thresh,
           speckle=0.15, seed=seed, extra=list(extra))
    return m


def triplanar(nb, img, pos, size, rot=0.0):
    """colour of a tiling image projected along X, Y and Z (tile = `size` metres),
    blended by the normal (sharp blend); bake-time only"""
    x, y, z = nb.xyz(pos)
    nx, ny, nz = nb.xyz(nb.geom('Normal'))
    k = 1.0 / size
    sx = LC.sample(nb, img, nb.mul(y, k), nb.mul(z, k))
    sy = LC.sample(nb, img, nb.mul(x, k), nb.mul(z, k))
    sz = LC.sample(nb, img, nb.mul(x, k), nb.mul(y, k))
    wx = nb.math('POWER', nb.math('ABSOLUTE', nx), 4.0)
    wy = nb.math('POWER', nb.math('ABSOLUTE', ny), 4.0)
    wz = nb.math('POWER', nb.math('ABSOLUTE', nz), 4.0)
    tot = nb.add(nb.add(wx, wy), wz)
    c = nb.mix(nb.math('DIVIDE', wy, nb.add(wx, wy)), sx, sy)
    return nb.mix(nb.math('DIVIDE', wz, tot), c, sz)


# =============================================================================
# geometry
# =============================================================================
def profile_sweep(path, profile, n=(0, 0, 1), closed=False, mat=None, name='moulding', caps=True, sharp=40.0):
    """Sweep a 2D profile [(s, t), ...] along a polyline `path` with mitred corners.
    s = outward offset in the path plane (to the right of the walking direction when the
    plane normal `n` points at the viewer, i.e. outward for a counter-clockwise path),
    t = offset along n. Profile order: solid on the left when walking the profile with
    s to the right and t up (counter-clockwise outline, may be open)."""
    P = [Vector(p) for p in path]
    N = Vector(n).normalized()
    m = len(P)
    rings = []
    for i in range(m):
        if closed:
            d1 = (P[i] - P[i - 1]).normalized()
            d2 = (P[(i + 1) % m] - P[i]).normalized()
        else:
            d1 = (P[i] - P[max(i - 1, 0)]).normalized() if i > 0 else (P[1] - P[0]).normalized()
            d2 = (P[min(i + 1, m - 1)] - P[i]).normalized() if i < m - 1 else d1
        s1 = d1.cross(N).normalized()
        s2 = d2.cross(N).normalized()
        mv = (s1 + s2)
        mv = mv.normalized() if mv.length > 1e-6 else s1
        sc = 1.0 / max(0.2, mv.dot(s1))
        rings.append([P[i] + mv * (s * sc) + N * t for (s, t) in profile])
    bm = bmesh.new()
    vr = [[bm.verts.new(q) for q in r] for r in rings]
    k = len(profile)
    nseg = m if closed else m - 1
    for i in range(nseg):
        a, b = vr[i], vr[(i + 1) % m]
        for j in range(k - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    if caps and not closed and k > 2:
        try:
            bm.faces.new(list(reversed(vr[0])))
            bm.faces.new(vr[-1])
        except ValueError:
            pass
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    # orient: the profile's right-hand side is outside
    f0 = bm.faces[0]
    (s0, t0), (s1_, t1) = profile[0], profile[1]
    d = (P[1] - P[0]).normalized()
    sdir = d.cross(N).normalized()
    want = sdir * (t1 - t0) - N * (s1_ - s0)
    if f0.normal.dot(want) < 0:
        for f in bm.faces:
            f.normal_flip()
    ob = L.obj_from_bm(name, bm, mat)
    L.smooth(ob, sharp)
    return ob


def hmould(profile, hw, yf, yb, z0, mat=None, name='hmould', sharp=40.0):
    """moulding round the front and both sides of a box footprint (x -hw..hw, front yf,
    back yb), open at the back; profile [(s outward, dz), ...] from z0"""
    path = [(-hw, yb, z0), (-hw, yf, z0), (hw, yf, z0), (hw, yb, z0)]
    return profile_sweep(path, profile, (0, 0, 1), closed=False, mat=mat, name=name, sharp=sharp)


def frame_mould(w, h, profile, cx=0.0, cz=0.0, y0=0.0, mat=None, name='frame', sharp=40.0, facing=-1):
    """closed rectangular moulding in the XZ plane facing -Y (facing=-1: picture frames,
    panel mouldings) or +Y (facing=+1: the back of a door): s = outward from the w x h
    rectangle, t = toward the viewer from y0"""
    hw, hh = w / 2, h / 2
    # counter-clockwise seen from the viewer
    path = [(cx + hw, y0, cz - hh), (cx + hw, y0, cz + hh), (cx - hw, y0, cz + hh), (cx - hw, y0, cz - hh)]
    if facing > 0:
        path = list(reversed(path))
    return profile_sweep(path, profile, (0, facing, 0), closed=True, mat=mat, name=name, sharp=sharp)


def arch_outline(w, zs, r, n=16, z0=0.0, cx=0.0):
    """CCW (x, z) outline: rectangle w wide from z0 to zs with a semicircular arch of
    radius r (centred on cx, springing at zs) on top"""
    hw = w / 2
    pts = [(cx + hw, z0)]
    if r < hw - 1e-6:
        pts.append((cx + hw, zs))
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((cx + r * math.cos(a), zs + r * math.sin(a)))
    if r < hw - 1e-6:
        pts.append((cx - hw, zs))
    pts.append((cx - hw, z0))
    # drop duplicate neighbours
    out = []
    for p in pts:
        if not out or (abs(out[-1][0] - p[0]) > 1e-7 or abs(out[-1][1] - p[1]) > 1e-7):
            out.append(p)
    return out


def ngon_plate(outline_xz, y, mat=None, name='plate', facing=-1):
    """single flat face from an (x, z) outline at depth y, normal toward `facing` * Y"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for (x, z) in outline_xz]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y * facing < 0:
        f.normal_flip()
    ob = L.obj_from_bm(name, bm, mat)
    return ob


def keyhole_cutter(cx, cz, y0, y1, r=0.0052, slot_w0=0.0036, slot_w1=0.0062, slot_len=0.0125, segs=16):
    """bit-key keyhole prism along Y (round top, tapered slot below), for boolean cuts"""
    pts = []
    # circle from the right of the slot, over the top, to the left
    a0 = math.asin(min(0.99, slot_w0 / 2 / r))
    for k in range(segs + 1):
        a = -math.pi / 2 + a0 + (2 * math.pi - 2 * a0) * k / segs
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    pts.append((cx - slot_w1 / 2, cz - slot_len - r * 0.2))
    pts.append((cx + slot_w1 / 2, cz - slot_len - r * 0.2))     # CCW seen from the front
    ob = L.prism_y(pts, y0, y1, None, bev=0.0, name='keyhole_cut')
    return ob


def put(ob, loc, rot=None):
    """move a part that already sits where it was modelled (its own offset baked in) by
    loc / rot (degrees) about the origin, and bake the result"""
    L.apply_mods(ob)
    L.bake_xform(ob)
    L.place(ob, loc, rot)
    L.bake_xform(ob)
    return ob


def boolean_cut(ob, cutter, sharp=35.0):
    """apply ob's own modifiers, then an exact boolean difference with cutter (kept); the
    custom (hardened) normals are cleared and edges sharper than `sharp` split, so the
    long triangles the cut leaves across a flat face shade flat (no streaks)"""
    L.apply_mods(ob)
    m = ob.modifiers.new('cut', 'BOOLEAN')
    m.operation = 'DIFFERENCE'
    m.solver = 'EXACT'
    m.object = cutter
    L.apply_mods(ob)
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob],
                                   selected_editable_objects=[ob]):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    L.smooth(ob, sharp)
    return ob


def cushion(size, cuts, mat, bev=0.035, crown=0.012, bulge=0.010, dent=None, seed=0.0, wob=0.0015,
            bseg=2):
    """loose foam cushion centred on the origin: subdivided box, rounded edges, crowned top,
    bulging sides; dent = (u, v, depth, radius): a sag in the top face (u, v in -1..1)"""
    ob = L.box_sub(size, cuts, mat)
    L.bevel(ob, bev, bseg, angle=40, harden=False)
    L.apply_mods(ob)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2

    def puff(v):
        u, w, h = v.x / sx, v.y / sy, v.z / sz
        bu, bw, bh = max(0.0, 1 - u * u), max(0.0, 1 - w * w), max(0.0, 1 - h * h)
        v.z += crown * bu * bw * max(-1.0, min(1.0, h))
        v.x += bulge * bw * bh * max(-1.0, min(1.0, u))
        v.y += bulge * bu * bh * max(-1.0, min(1.0, w))
        if dent and h > -0.3:
            du, dv, dd, rr = dent
            k = math.exp(-(((u - du) / rr) ** 2 + ((w - dv) / rr) ** 2))
            v.z -= dd * k * (0.45 + 0.55 * max(0.0, h))
        if wob:
            v += Vector((wob * LC.vnoise(v, 25.0, seed), wob * LC.vnoise(v, 25.0, seed + 1.0),
                         1.6 * wob * LC.vnoise(v, 18.0, seed + 2.0)))
        return v
    L.deform(ob, puff)
    ob.data.shade_smooth()
    return ob


# =============================================================================
# organic masses (growth_*)
# =============================================================================
def metaball_mesh(elements, resolution=0.03, threshold=0.6, name='blob'):
    """elements: [(type, co, radius, size_xyz or None, rot quaternion or None), ...] ->
    evaluated mesh object (metaball converted)"""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = resolution
    mb.render_resolution = resolution
    mb.threshold = threshold
    for (typ, co, rad, size, rot) in elements:
        e = mb.elements.new(type=typ)
        e.co = co
        e.radius = rad
        if size is not None:
            e.size_x, e.size_y, e.size_z = size
        if rot is not None:
            e.rotation = rot
    ob = bpy.data.objects.new(name, mb)
    L.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    out = bpy.data.objects.new(name + '_mesh', me)
    L.link(out)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.metaballs.remove(mb)
    return out


def voxel_remesh(ob, size):
    m = ob.modifiers.new('remesh', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = size
    m.adaptivity = 0.0
    m.use_smooth_shade = True
    L.apply_mods(ob)
    return ob


def smooth_mesh(ob, factor=0.5, iterations=4):
    m = ob.modifiers.new('smooth', 'SMOOTH')
    m.factor = factor
    m.iterations = iterations
    L.apply_mods(ob)
    return ob


def decimate_to(ob, tris):
    n = L.tri_count(ob)
    if n <= tris:
        return ob
    m = ob.modifiers.new('dec', 'DECIMATE')
    m.decimate_type = 'COLLAPSE'
    m.ratio = tris / n
    m.use_collapse_triangulate = True
    L.apply_mods(ob)
    return ob


def fbm3(p, scale, octaves=4, seed=0.0, basis='PERLIN_ORIGINAL'):
    """fractal noise about -1..1 at point p"""
    q = Vector(p) * scale + Vector((seed * 17.3, seed * 9.1, seed * 5.7))
    return mnoise.fractal(q, 0.5, 2.0, octaves, noise_basis=basis)


def cracks(p, scale, seed=0.0):
    """0..1 fissure mask (1 = in a fissure) from Voronoi F2 - F1 at point p"""
    q = Vector(p) * scale + Vector((seed * 3.7, seed * 1.3, seed * 8.1))
    # domain warp so the fissures wander
    q += Vector((mnoise.noise(q * 0.7), mnoise.noise(q * 0.7 + Vector((5.2, 1.3, 7.7))),
                 mnoise.noise(q * 0.7 + Vector((2.1, 8.4, 3.3))))) * 0.35
    d, _ = mnoise.voronoi(q, distance_metric='DISTANCE', exponent=2.5)
    e = d[1] - d[0]
    return max(0.0, 1.0 - e / 0.16) ** 2


def vert_normals(ob):
    me = ob.data
    n = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('normal', n)
    return n.reshape(-1, 3)


def store_float(ob, name, values, domain='POINT'):
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', domain)
    a.data.foreach_set('value', [float(v) for v in values])
    return a


def clip_planes(ob, planes):
    """keep every vertex on the allowed side of each plane (axis, value, side): side +1
    means coordinate >= value; vertices beyond are pushed onto the plane"""
    me = ob.data
    for v in me.vertices:
        for (ax, val, side) in planes:
            i = 'xyz'.index(ax)
            if (v.co[i] - val) * side < 0:
                v.co[i] = val
    me.update()


def drop_contact_faces(ob, planes, eps=2e-4):
    """delete faces lying flat on a contact plane (they would only z-fight with the wall
    or floor they sit on)"""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    dead = []
    for f in bm.faces:
        for (ax, val, side) in planes:
            i = 'xyz'.index(ax)
            if all(abs(v.co[i] - val) < eps for v in f.verts):
                dead.append(f)
                break
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def growth_mesh(elements, planes, seed=0.0, mb_res=0.025, voxel=0.014, disp=0.035, crack=0.018, tris=2800,
                lump_scale=3.0, name='growth', mat=None):
    """organic mass: metaballs -> voxel remesh (dense) -> smoothed -> knobbly noise relief
    and fissures along the normals -> clipped to the contact planes (their faces dropped)
    -> collapse-decimated to `tris`"""
    ob = metaball_mesh(elements, resolution=mb_res, threshold=0.6, name=name)
    voxel_remesh(ob, voxel)
    smooth_mesh(ob, 0.6, 6)
    me = ob.data
    nrm = vert_normals(ob)
    cos = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', cos)
    cos = cos.reshape(-1, 3)
    out = cos.copy()
    for i in range(len(cos)):
        p = Vector(cos[i])
        h = 0.55 * fbm3(p, lump_scale, 4, seed)
        k = mnoise.noise(p * lump_scale * 2.7 + Vector((seed, 0.0, 0.0)))
        h += 0.6 * max(0.0, k) ** 1.5                        # knobs
        h = disp * h - crack * cracks(p, 3.2, seed)
        out[i] = cos[i] + nrm[i] * h
    me.vertices.foreach_set('co', out.ravel())
    me.update()
    clip_planes(ob, planes)
    drop_contact_faces(ob, planes)
    decimate_to(ob, tris)
    clip_planes(ob, planes)
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    ob.data.shade_smooth()
    return ob


def tendril(start, heading, axis, sign, length, r0, r1, rng, mat=None, steps=10, wander=0.9, sides=5,
            value=0.0, name='tendril', flat=0.45, branches=0, min_ok=None):
    """root / tendril crawling over the plane coordinate[axis] = value (sign = +1 if the
    free side is +axis: floor 'z' +1, ceiling 'z' -1, back wall 'y' -1, left wall 'x' +1):
    a wandering path from `start` along `heading`, tapering r0 -> r1, a flattened section
    (`flat` = height / width) resting on the plane. `branches` side shoots split off along
    the way. min_ok(point) -> False stops the path (keeps it off a neighbouring plane).
    Returns a list of objects."""
    i = 'xyz'.index(axis)
    nvec = Vector([1.0 if j == i else 0.0 for j in range(3)])
    d = Vector(heading)
    d[i] = 0.0
    d.normalize()
    p = Vector(start)
    p[i] = value
    seg = length / steps
    ang = 0.0
    path = []
    for k in range(steps + 1):
        if min_ok is not None and k > 1 and not min_ok(p):
            break
        path.append(p.copy())
        ang = ang * 0.55 + rng.uniform(-wander, wander) * 0.45
        d = (Matrix.Rotation(ang * 0.4, 3, nvec) @ d).normalized()
        p = p + d * seg
    n = len(path) - 1
    if n < 2:
        return []
    pts = []
    for k, q in enumerate(path):
        r = r0 + (r1 - r0) * k / n
        q = q.copy()
        q[i] = value + sign * r * flat * 0.92
        pts.append(q)
    out = [L.sweep(pts, r0, sides=sides, mat=mat, name=name, up=nvec, scale_xy=(1.0, flat),
                   radius_fn=lambda t, j: r0 + (r1 - r0) * t, sharp=80)]
    for b in range(branches):
        k = rng.randint(max(1, n // 4), max(1, (3 * n) // 4))
        t = k / n
        rb = r0 + (r1 - r0) * t
        hd = path[min(k + 1, n)] - path[k]
        hd = Matrix.Rotation(rng.choice((-1, 1)) * rng.uniform(0.5, 0.95), 3, nvec) @ hd
        out += tendril(path[k], hd, axis, sign, length * (1 - t) * rng.uniform(0.5, 0.8), rb * 0.8, r1, rng,
                       mat=mat, steps=max(3, (steps * 2) // 3), wander=wander, sides=max(4, sides - 1),
                       value=value, name=name, flat=flat, branches=0, min_ok=min_ok)
    return out


def mass_bvh(ob):
    """BVH of a mesh object in world space"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree


def edge_point(tree, axis, sign, value, centre, direction, step=0.01, maxr=1.6, inset=0.05, thick=0.006):
    """walk from `centre` along `direction` in the plane coordinate[axis] = value and
    return the point `inset` back from where the mass (BVH) last covers the plane by more
    than `thick` - a root start hidden under the edge of the mass"""
    i = 'xyz'.index(axis)
    nvec = Vector([1.0 if j == i else 0.0 for j in range(3)]) * sign
    d = Vector(direction)
    d[i] = 0.0
    d.normalize()
    c = Vector(centre)
    c[i] = value
    last = 0.0
    r = 0.0
    while r < maxr:
        q = c + d * r
        hit = tree.ray_cast(q + nvec * 2.0, -nvec, 2.0)
        if hit[0] is not None and (2.0 - hit[3]) > thick:
            last = r
        r += step
    return c + d * max(0.0, last - inset), last


def dangle(start, length, r0, r1, rng, mat=None, steps=8, sway=0.04, sides=5, drop=0.0, name='dangle'):
    """a viscous strand hanging from `start` under gravity, slightly swaying, thick where it
    leaves the mass and quickly thinning, with a teardrop of radius `drop` at its end"""
    p = Vector(start)
    pts = []
    ox, oy = rng.uniform(-1, 1) * sway, rng.uniform(-1, 1) * sway * 0.5
    for k in range(steps + 1):
        t = k / steps
        pts.append(p + Vector((ox * t * t, oy * t * t, -length * t)))
    ob = L.sweep(pts, r0, sides=sides, mat=mat, name=name, radius_fn=lambda t, j: r1 + (r0 - r1) * (1 - t) ** 2,
                 sharp=80)
    out = [ob]
    if drop > 0:
        e = pts[-1]
        prof = [(0.0, -1.0), (0.55, -0.88), (0.86, -0.55), (0.9, -0.15), (0.66, 0.3), (0.3, 0.72), (0.0, 1.0)]
        prof = [(r * drop, z * drop * 1.25) for (r, z) in prof]
        out.append(L.lathe(prof, segs=8, mat=mat, loc=(e.x, e.y, e.z - drop * 0.95), sharp=80))
    return out


def growth_material(name='growth', rough=0.40):
    """black growth: wet black-brown (linear ~0.015-0.03), a fissure network (Voronoi edges,
    domain-warped) and crevices tinted a faint red-brown, dull dried crust on some exposed
    tops; glossy (roughness ~0.4)"""
    m = L.material(name, '#2a2320', rough=rough)
    nb = L.NB(m)
    pos = nb.geom('Position')
    wn = nb.new('ShaderNodeTexNoise')
    nb._in(wn.inputs['Vector'], pos)
    wn.inputs['Scale'].default_value = 4.0
    wn.inputs['Detail'].default_value = 3.0
    wv = nb.new('ShaderNodeVectorMath', operation='SCALE')
    nb._in(wv.inputs[0], wn.outputs['Color'])
    wv.inputs['Scale'].default_value = 0.06
    wp = nb.new('ShaderNodeVectorMath', operation='ADD')
    nb._in(wp.inputs[0], pos)
    nb._in(wp.inputs[1], wv.outputs[0])
    wpos = wp.outputs[0]
    e1 = nb.voronoi(wpos, scale=7.0, feature='DISTANCE_TO_EDGE')
    e2 = nb.voronoi(wpos, scale=22.0, feature='DISTANCE_TO_EDGE')
    crack1 = nb.mul(nb.remap(e1, 0.03, 0.0), nb.remap(nb.noise(pos, scale=3.0, detail=2.0), 0.38, 0.58))
    crack2 = nb.mul(nb.remap(e2, 0.045, 0.0), 0.5)
    mott = nb.remap(nb.noise(pos, scale=9.0, detail=4.0, rough=0.6), 0.3, 0.7)
    c = nb.mix(mott, '#1f1917', '#2f2622')
    c = nb.mix(nb.mul(crack2, 0.4), c, '#311810')
    c = nb.mix(nb.mul(crack1, 0.55), c, '#3f1d12')
    cav = nb.remap(nb.cavity(0.05, 8), 0.15, 0.6)
    c = nb.mix(nb.mul(cav, 0.8), c, '#40190f')
    up = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.4, 0.9)
    crust = nb.mul(nb.mul(nb.remap(nb.noise(pos, scale=5.0, detail=3.0), 0.56, 0.7), up), 0.55)
    c = nb.mix(crust, c, '#34302c')
    L.set_base_color(m, c)
    return m
