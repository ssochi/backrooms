"""
Shared helpers for the Backrooms prop builders (Blender 4.5, run headless).

Geometry is built from simple parts (boxes, cylinders, lathes, swept tubes,
extruded outlines) with bmesh. Each part gets its own Bevel modifier
(harden normals) so edges catch light; parts are then joined into one mesh
per exported object.

Per exported object the driver (build_props.py) then does:
  smart-UV atlas in "UVMap" (special 0..1 panels such as the troffer lens are
  mapped separately) -> optional bake of procedural base colour (wear/grime)
  -> Cycles AO bake -> AO wired into a "glTF Material Output" group
  (Occlusion) -> GLB export.

Conventions: metres, Z up, the prop's front faces -Y (glTF +Z after export).
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

C = bpy.context
WORK = '/tmp'          # per-prop scratch dir, set by build_props.py


# =============================================================================
# colour / materials
# =============================================================================
def hexlin(h):
    """'#rrggbb' (sRGB) -> linear RGB tuple"""
    h = h.lstrip('#')
    out = []
    for i in range(3):
        s = int(h[2 * i:2 * i + 2], 16) / 255.0
        out.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def col4(c):
    if isinstance(c, str):
        c = hexlin(c)
    return (c[0], c[1], c[2], 1.0)


def material(name, color='#cccccc', rough=0.5, metal=0.0):
    """Plain Principled BSDF material (factors only)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col4(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


def bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


class NB:
    """Tiny node-building helper for procedural (bake-only) colour recipes.
    Every method accepts sockets or constants for its inputs."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.nodes = self.nt.nodes
        self.links = self.nt.links
        self.x = -1400

    def new(self, typ, **props):
        n = self.nodes.new(typ)
        n.location = (self.x, -200 * (len(self.nodes) % 12))
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def _in(self, sock, val):
        if isinstance(val, bpy.types.NodeSocket):
            self.links.new(val, sock)
        elif val is not None:
            if isinstance(val, str):
                val = col4(val)
            if sock.type == 'RGBA' and isinstance(val, (int, float)):
                val = (val, val, val, 1.0)
            if sock.type == 'RGBA' and len(val) == 3:
                val = (*val, 1.0)
            if sock.type == 'VECTOR' and isinstance(val, (int, float)):
                val = (val, val, val)
            sock.default_value = val

    def coord(self, kind='Object'):
        return self.new('ShaderNodeTexCoord').outputs[kind]

    def geom(self, out):
        return self.new('ShaderNodeNewGeometry').outputs[out]

    def xyz(self, vec):
        n = self.new('ShaderNodeSeparateXYZ')
        self._in(n.inputs[0], vec)
        return n.outputs

    def vscale(self, vec, s):
        n = self.new('ShaderNodeVectorMath', operation='MULTIPLY')
        self._in(n.inputs[0], vec)
        self._in(n.inputs[1], s if not isinstance(s, (int, float)) else (s, s, s))
        return n.outputs[0]

    def noise(self, vec=None, scale=5.0, detail=4.0, rough=0.5, distort=0.0, out='Fac'):
        n = self.new('ShaderNodeTexNoise')
        if vec is not None:
            self._in(n.inputs['Vector'], vec)
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = distort
        return n.outputs[out]

    def voronoi(self, vec=None, scale=5.0, feature='F1', out='Distance', rand=1.0):
        n = self.new('ShaderNodeTexVoronoi', feature=feature)
        if vec is not None:
            self._in(n.inputs['Vector'], vec)
        n.inputs['Scale'].default_value = scale
        n.inputs['Randomness'].default_value = rand
        return n.outputs[out]

    def wave(self, vec=None, scale=5.0, distort=0.0, detail=2.0, direction='X', wtype='BANDS', profile='SIN'):
        n = self.new('ShaderNodeTexWave', wave_type=wtype, wave_profile=profile)
        if wtype == 'BANDS':
            n.bands_direction = direction
        else:
            n.rings_direction = direction
        if vec is not None:
            self._in(n.inputs['Vector'], vec)
        n.inputs['Scale'].default_value = scale
        n.inputs['Distortion'].default_value = distort
        n.inputs['Detail'].default_value = detail
        return n.outputs['Fac']

    def math(self, op, a, b=None, clamp=False):
        n = self.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        if b is not None:
            self._in(n.inputs[1], b)
        return n.outputs[0]

    def mul(self, a, b, clamp=False):
        return self.math('MULTIPLY', a, b, clamp)

    def add(self, a, b, clamp=False):
        return self.math('ADD', a, b, clamp)

    def sub(self, a, b, clamp=False):
        return self.math('SUBTRACT', a, b, clamp)

    def mx(self, a, b):
        return self.math('MAXIMUM', a, b)

    def mn(self, a, b):
        return self.math('MINIMUM', a, b)

    def remap(self, x, a, b, c=0.0, d=1.0, clamp=True, smooth=False):
        n = self.new('ShaderNodeMapRange', clamp=clamp,
                     interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
        self._in(n.inputs['Value'], x)
        n.inputs['From Min'].default_value = a
        n.inputs['From Max'].default_value = b
        n.inputs['To Min'].default_value = c
        n.inputs['To Max'].default_value = d
        return n.outputs['Result']

    def mix(self, fac, a, b, blend='MIX', clamp=True):
        n = self.new('ShaderNodeMix', data_type='RGBA', blend_type=blend, clamp_result=clamp)
        self._in(n.inputs['Factor'], fac)
        self._in(n.inputs['A'], a)
        self._in(n.inputs['B'], b)
        return n.outputs['Result']

    def edge(self, radius=0.004):
        """convex-edge mask from the Bevel node (Cycles only - fine for baking)"""
        bev = self.new('ShaderNodeBevel', samples=4)
        bev.inputs['Radius'].default_value = radius
        d = self.new('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        self.links.new(bev.outputs['Normal'], d.inputs[0])
        self.links.new(self.geom('Normal'), d.inputs[1])
        return self.math('SUBTRACT', 1.0, d.outputs['Value'])

    def cavity(self, dist=0.05, samples=6):
        """1 - AO: crevices / contact areas"""
        n = self.new('ShaderNodeAmbientOcclusion', samples=samples, only_local=False)
        n.inputs['Distance'].default_value = dist
        return self.math('SUBTRACT', 1.0, n.outputs['AO'])


def set_base_color(mat, sock):
    mat.node_tree.links.new(sock, bsdf(mat).inputs['Base Color'])
    mat['bake_albedo'] = True


def wear(mat, base=None, *, mottle=0.10, mottle_scale=3.0, grime='#3d362c', cav_dist=0.05, cav_amt=0.55,
         floor_h=0.0, floor_amt=0.45, chip=None, chip_edge=0.003, chip_amt=1.0, chip_scale=35.0,
         chip_thresh=0.58, speckle=0.0, streak=0.0, extra=None, seed=0.0):
    """Procedural wear for baking: paint/plastic mottling, grime in cavities and
    near the floor, chipped convex edges, optional dark speckle and vertical
    streaks. `extra`: list of (fn(nb, pos) -> mask socket, '#hex') applied last.
    Uses world-space position (the bake happens with the prop in place)."""
    nb = NB(mat)
    b = bsdf(mat)
    if base is None:
        base = tuple(b.inputs['Base Color'].default_value)[:3]
    pos = nb.geom('Position')
    p = nb.new('ShaderNodeVectorMath', operation='ADD')
    nb._in(p.inputs[0], pos)
    nb._in(p.inputs[1], (seed * 7.31, seed * 3.17, seed * 1.93))
    pos_s = p.outputs[0]
    c = base
    if mottle > 0:
        n1 = nb.noise(pos_s, scale=mottle_scale, detail=4.0, rough=0.6)
        n2 = nb.noise(pos_s, scale=mottle_scale * 6.0, detail=3.0, rough=0.5)
        m = nb.add(nb.mul(nb.remap(n1, 0.3, 0.7), 0.7), nb.mul(nb.remap(n2, 0.3, 0.7), 0.3))
        c = nb.mix(nb.mul(m, mottle), c, '#6e6a62', blend='MULTIPLY')
    if cav_amt > 0:
        cav = nb.remap(nb.cavity(cav_dist), 0.08, 0.6)
        br = nb.remap(nb.noise(pos_s, scale=8.0, detail=3.0), 0.35, 0.65, 0.5, 1.0)
        c = nb.mix(nb.mul(nb.mul(cav, br), cav_amt), c, grime)
    if floor_h > 0:
        z = nb.xyz(pos)[2]
        f = nb.remap(z, 0.0, floor_h, 1.0, 0.0, smooth=True)
        br = nb.remap(nb.noise(pos_s, scale=6.0, detail=5.0, rough=0.65), 0.3, 0.7, 0.2, 1.0)
        c = nb.mix(nb.mul(nb.mul(f, br), floor_amt), c, grime)
    if streak > 0:
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos_s)
        nb._in(sv.inputs[1], (25.0, 25.0, 1.5))
        st = nb.remap(nb.noise(sv.outputs[0], scale=2.0, detail=3.0), 0.55, 0.8)
        c = nb.mix(nb.mul(st, streak), c, grime)
    if speckle > 0:
        sp = nb.remap(nb.noise(pos_s, scale=180.0, detail=1.0), 0.66, 0.74)
        c = nb.mix(nb.mul(sp, speckle), c, grime)
    if chip is not None and chip_amt > 0:
        e = nb.remap(nb.edge(chip_edge), 0.04, 0.25)
        n = nb.noise(pos_s, scale=chip_scale, detail=6.0, rough=0.7)
        nm = nb.remap(n, chip_thresh - 0.08, chip_thresh, 0.0, 1.0)
        chipm = nb.mul(nb.mx(nb.mul(e, nm), nb.mul(nb.remap(n, chip_thresh + 0.12, chip_thresh + 0.16), 0.0)), chip_amt)
        c = nb.mix(chipm, c, chip)
    for fn, colr in (extra or []):
        c = nb.mix(fn(nb, pos), c, colr)
    set_base_color(mat, c)
    return mat


# =============================================================================
# objects / geometry
# =============================================================================
def link(ob):
    C.scene.collection.objects.link(ob)
    return ob


def obj_from_bm(name, bm, mat=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def place(ob, loc=(0, 0, 0), rot=None, rot_mode='XYZ'):
    """rot: Euler angles in degrees"""
    R = Matrix.Identity(4)
    if rot is not None:
        from mathutils import Euler
        R = Euler([math.radians(a) for a in rot], rot_mode).to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation(Vector(loc)) @ R
    return ob


def smooth(ob, angle=35.0):
    me = ob.data
    me.shade_smooth()
    if angle is not None:
        me.set_sharp_from_angle(angle=math.radians(angle))
    return ob


def bevel(ob, width, segments=2, angle=35.0, limit='ANGLE', harden=True, profile=0.5, clamp=True):
    """Bevel modifier (applied when joined). Flat parts get hardened normals."""
    if width <= 0:
        return ob
    m = ob.modifiers.new('bevel', 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = limit
    if limit == 'ANGLE':
        m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    m.profile = profile
    m.use_clamp_overlap = clamp
    m.miter_outer = 'MITER_ARC' if segments > 1 else 'MITER_SHARP'
    ob.data.shade_smooth()
    return ob


def box(size, loc=(0, 0, 0), mat=None, bev=0.002, seg=2, rot=None, name='box'):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = obj_from_bm(name, bm, mat)
    if bev > 0:
        bevel(ob, bev, seg)
    else:
        smooth(ob, 30)
    return place(ob, loc, rot)


def box_mm(xmin, xmax, ymin, ymax, zmin, zmax, mat=None, bev=0.002, seg=2, name='box'):
    """axis-aligned box from min/max extents"""
    return box((xmax - xmin, ymax - ymin, zmax - zmin),
               ((xmin + xmax) / 2, (ymin + ymax) / 2, (zmin + zmax) / 2), mat, bev, seg, name=name)


def cylinder(r, depth, loc=(0, 0, 0), rot=None, mat=None, segs=16, r2=None, caps=True,
             bev=0.0, bseg=1, name='cyl', sharp=35.0):
    """Z-aligned cylinder/cone centred on loc (rotate with rot)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs,
                          radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    ob = obj_from_bm(name, bm, mat)
    smooth(ob, sharp)
    if bev > 0:
        bevel(ob, bev, bseg, angle=sharp)
    return place(ob, loc, rot)


def orient(ob, loc, direction, roll=0.0):
    """place ob so that its local +Z points along `direction` (roll in degrees about it)"""
    d = Vector(direction).normalized()
    q = d.to_track_quat('Z', 'Y')
    R = q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    ob.matrix_world = Matrix.Translation(Vector(loc)) @ R
    return ob


def rod(p0, p1, r, mat=None, segs=12, r2=None, bev=0.0, bseg=1, caps=True, name='rod', sharp=35.0):
    """cylinder (or cone, r2) from p0 to p1"""
    p0, p1 = Vector(p0), Vector(p1)
    ob = cylinder(r, (p1 - p0).length, mat=mat, segs=segs, r2=r2, caps=caps, bev=bev, bseg=bseg, name=name,
                  sharp=sharp)
    return orient(ob, (p0 + p1) / 2, p1 - p0)


def oriented_box(size, loc, direction, mat=None, bev=0.002, seg=2, roll=0.0, name='obox'):
    """box whose local Z (size[2]) is aligned with `direction`"""
    ob = box(size, (0, 0, 0), mat, bev, seg, name=name)
    return orient(ob, loc, direction, roll)


def lathe(prof, segs=24, mat=None, loc=(0, 0, 0), rot=None, name='lathe', sharp=40.0,
          close_ends=True, arc=None):
    """Revolve profile [(r, z), ...] around Z. Trace the cross-section
    counter-clockwise in the (r right, z up) plane for outward normals.
    r == 0 points become poles. arc: (a0, a1) radians for a partial revolve."""
    bm = bmesh.new()
    full = arc is None
    n_ang = segs if full else segs + 1
    rings = []
    for (r, z) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0.0, 0.0, z))])
            continue
        ring = []
        for k in range(n_ang):
            a = (2 * math.pi * k / segs) if full else (arc[0] + (arc[1] - arc[0]) * k / segs)
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    nq = segs if full else segs
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(nq):
            k1 = (k + 1) % n_ang if full else k + 1
            if len(A) == 1 and len(B) == 1:
                continue
            if len(A) == 1:
                f = (A[0], B[k1], B[k])
            elif len(B) == 1:
                f = (A[k], A[k1], B[0])
            else:
                f = (A[k], A[k1], B[k1], B[k])
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    ob = obj_from_bm(name, bm, mat)
    smooth(ob, sharp)
    return place(ob, loc, rot)


def loft(loops, mat=None, cap_start=True, cap_end=True, name='loft', sharp=40.0):
    """Skin a list of closed loops (lists of 3D points, equal counts, same winding).
    Loops should wind counter-clockwise when looking from the last loop toward
    the first (i.e. against the loft direction) for outward normals."""
    bm = bmesh.new()
    vl = [[bm.verts.new(Vector(p)) for p in loop] for loop in loops]
    n = len(loops[0])
    for i in range(len(vl) - 1):
        a, b = vl[i], vl[i + 1]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if cap_start:
        bm.faces.new(list(reversed(vl[0])))
    if cap_end:
        bm.faces.new(vl[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = obj_from_bm(name, bm, mat)
    smooth(ob, sharp)
    return ob


def rect_loop_xz(w, h, y, cx=0.0, cz=0.0, r=0.0, segs=2):
    """rectangle (optionally rounded) in the XZ plane at depth y, CCW seen from -Y"""
    pts = rounded_rect(w, h, r, segs) if r > 0 else rect(w, h)
    return [(cx + x, y, cz + z) for (x, z) in pts]


def torus(R, r, segs=24, sides=8, mat=None, loc=(0, 0, 0), rot=None, name='torus', arc=None):
    """torus around Z (major radius R, minor r); arc=(a0, a1) for a partial ring"""
    if arc is None:
        pts = [(R * math.cos(2 * math.pi * k / segs), R * math.sin(2 * math.pi * k / segs), 0.0) for k in range(segs)]
        ob = sweep(pts, r, sides=sides, mat=mat, closed=True, name=name, up=(0, 0, 1))
    else:
        pts = [(R * math.cos(arc[0] + (arc[1] - arc[0]) * k / segs),
                R * math.sin(arc[0] + (arc[1] - arc[0]) * k / segs), 0.0) for k in range(segs + 1)]
        ob = sweep(pts, r, sides=sides, mat=mat, closed=False, name=name, up=(0, 0, 1))
    return place(ob, loc, rot)


def fillet_polyline(pts, radius, segs=4):
    """Round interior corners of a 3D polyline with circular arcs."""
    pts = [Vector(p) for p in pts]
    if radius <= 0 or len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        d1 = p1 - p0
        l1 = d1.length
        d1.normalize()
        d2 = p2 - p1
        l2 = d2.length
        d2.normalize()
        ang = d1.angle(d2, 0.0)
        if ang < 1e-3:
            out.append(p1)
            continue
        t = radius * math.tan(ang / 2)
        t = min(t, l1 * 0.49, l2 * 0.49)
        r_eff = t / math.tan(ang / 2)
        a = p1 - d1 * t
        b = p1 + d2 * t
        n = (d2 - d1 * d1.dot(d2)).normalized()
        c = a + n * r_eff
        va, vb = a - c, b - c
        s = math.sin(ang)
        for k in range(segs + 1):
            f = k / segs
            out.append(c + va * (math.sin((1 - f) * ang) / s) + vb * (math.sin(f * ang) / s))
    out.append(pts[-1])
    return out


def sweep(pts, radius, sides=12, mat=None, caps=True, closed=False, fillet=0.0, fillet_segs=4,
          radius_fn=None, name='tube', sharp=50.0, scale_xy=(1.0, 1.0), up=None):
    """Tube of `sides` along a polyline (parallel-transport frames).
    radius_fn(t, i) -> radius override along the path (t in 0..1).
    scale_xy: elliptic cross-section (normal, binormal scale)."""
    if fillet > 0:
        pts = fillet_polyline(pts, fillet, fillet_segs)
    else:
        pts = [Vector(p) for p in pts]
    n = len(pts)
    tans = []
    for i in range(n):
        if closed:
            a, b = pts[i - 1], pts[(i + 1) % n]
        else:
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tans.append((b - a).normalized())
    t0 = tans[0]
    upv = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0)))
    nrm = t0.cross(upv).normalized()
    frames = []
    for i in range(n):
        t = tans[i]
        if i > 0:
            q = tans[i - 1].rotation_difference(t)
            nrm = q @ nrm
            nrm = (nrm - t * nrm.dot(t)).normalized()
        frames.append((nrm.copy(), t.cross(nrm).normalized()))
    bm = bmesh.new()
    rings = []
    L = 0.0
    lens = [0.0]
    for i in range(1, n):
        L += (pts[i] - pts[i - 1]).length
        lens.append(L)
    for i, p in enumerate(pts):
        nv, bv = frames[i]
        r = radius_fn(lens[i] / max(L, 1e-9), i) if radius_fn else radius
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            ring.append(bm.verts.new(p + (nv * (math.cos(a) * scale_xy[0]) + bv * (math.sin(a) * scale_xy[1])) * r))
        rings.append(ring)
    for i in range(n - 1 + (1 if closed else 0)):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
    if caps and not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    ob = obj_from_bm(name, bm, mat)
    smooth(ob, sharp)
    return ob


def prism(poly, depth, mat=None, loc=(0, 0, 0), rot=None, bev=0.0, seg=2, name='prism', z0=None):
    """Extrude a 2D outline (counter-clockwise, XY plane) along +Z by depth
    (from z0, default centred)."""
    bm = bmesh.new()
    zb = -depth / 2 if z0 is None else z0
    vb = [bm.verts.new((x, y, zb)) for (x, y) in poly]
    vt = [bm.verts.new((x, y, zb + depth)) for (x, y) in poly]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    m = len(poly)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    ob = obj_from_bm(name, bm, mat)
    if bev > 0:
        bevel(ob, bev, seg)
    else:
        smooth(ob, 30)
    return place(ob, loc, rot)


def prism_x(profile_yz, x0, x1, mat=None, bev=0.0, seg=2, name='prism_x'):
    """Extrude a CCW (y, z) outline along X from x0 to x1."""
    return prism(profile_yz, x1 - x0, mat, loc=(0, 0, 0), rot=(90, 0, 90), bev=bev, seg=seg, name=name, z0=x0)


def prism_y(profile_xz, y0, y1, mat=None, bev=0.0, seg=2, name='prism_y'):
    """Extrude a CCW (x, z) outline (as seen from the front, -Y) along Y from y0 to y1."""
    return prism(profile_xz, y1 - y0, mat, loc=(0, 0, 0), rot=(90, 0, 0), bev=bev, seg=seg, name=name, z0=-y1)


def ring_prism(outer, inner, z0, z1, mat=None, loc=(0, 0, 0), rot=None, bev=0.0, seg=2, name='ring',
               inner_z=None):
    """Solid ring between two CCW outlines with equal vertex counts (XY plane),
    from z0 to z1 (inner_z=(z0', z1') lets the inner wall differ in height)."""
    assert len(outer) == len(inner)
    iz0, iz1 = inner_z if inner_z else (z0, z1)
    bm = bmesh.new()
    ob_ = [bm.verts.new((x, y, z0)) for (x, y) in outer]
    ot = [bm.verts.new((x, y, z1)) for (x, y) in outer]
    ib = [bm.verts.new((x, y, iz0)) for (x, y) in inner]
    it = [bm.verts.new((x, y, iz1)) for (x, y) in inner]
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))
        bm.faces.new((it[i], it[j], ib[j], ib[i]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ib[i], ib[j], ob_[j], ob_[i]))
    ob = obj_from_bm(name, bm, mat)
    if bev > 0:
        bevel(ob, bev, seg)
    else:
        smooth(ob, 30)
    return place(ob, loc, rot)


def rect(w, h, cx=0.0, cy=0.0):
    return [(cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2)]


def open_box(xmin, xmax, ymin, ymax, zmin, zmax, mat=None, open_face='BOTTOM', name='obox'):
    """box with one face removed (normals outward)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((xmin + xmax) / 2 + v.co.x * (xmax - xmin), (ymin + ymax) / 2 + v.co.y * (ymax - ymin),
                       (zmin + zmax) / 2 + v.co.z * (zmax - zmin)))
    bm.normal_update()
    axis = {'BOTTOM': Vector((0, 0, -1)), 'TOP': Vector((0, 0, 1)), 'FRONT': Vector((0, -1, 0)),
            'BACK': Vector((0, 1, 0))}[open_face]
    for f in list(bm.faces):
        if f.normal.dot(axis) > 0.9:
            bm.faces.remove(f)
    ob = obj_from_bm(name, bm, mat)
    smooth(ob, 30)
    return ob


def rounded_rect(w, h, r, segs=3, cx=0.0, cy=0.0):
    """CCW outline of a rounded rectangle"""
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5)
    pts = []
    corners = [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
               (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]
    # start at right edge going up -> CCW
    for (x, y, a0) in corners:
        for k in range(segs + 1):
            a = math.radians(a0 + 90.0 * k / segs)
            pts.append((cx + x + r * math.cos(a), cy + y + r * math.sin(a)))
    return pts


def grid_plane(w, h, nx, ny, loc=(0, 0, 0), rot=None, mat=None, name='plane'):
    """Subdivided plane in XY, normal +Z"""
    bm = bmesh.new()
    vs = [[bm.verts.new((-w / 2 + w * i / nx, -h / 2 + h * j / ny, 0.0)) for i in range(nx + 1)]
          for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    ob = obj_from_bm(name, bm, mat)
    return place(ob, loc, rot)


def grid_box(xs, ys, zs, mat=None, name='gbox'):
    """closed box surface with vertex grids at the given breakpoints (sorted
    coordinate lists along x, y, z), outward normals"""
    bm = bmesh.new()

    def face(us, vs, f):
        vv = [[bm.verts.new(f(u, v)) for u in us] for v in vs]
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
    x0, x1, y0, y1, z0, z1 = xs[0], xs[-1], ys[0], ys[-1], zs[0], zs[-1]
    face(xs, ys, lambda u, v: (u, v, z1))
    face(xs, ys, lambda u, v: (u, v, z0))
    face(xs, zs, lambda u, v: (u, y0, v))
    face(xs, zs, lambda u, v: (u, y1, v))
    face(ys, zs, lambda u, v: (x0, u, v))
    face(ys, zs, lambda u, v: (x1, u, v))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from_bm(name, bm, mat)


def box_sub(size, cuts=(4, 1, 1), mat=None, name='sbox'):
    """box centred on the origin with (nx, ny, nz) grid divisions (for bending)"""
    xs = [-size[0] / 2 + size[0] * i / cuts[0] for i in range(cuts[0] + 1)]
    ys = [-size[1] / 2 + size[1] * i / cuts[1] for i in range(cuts[1] + 1)]
    zs = [-size[2] / 2 + size[2] * i / cuts[2] for i in range(cuts[2] + 1)]
    return grid_box(xs, ys, zs, mat, name)


def set_uv_planar(ob, u_axis=(1, 0, 0), v_axis=(0, 1, 0), rot90=0, flip_u=False):
    """UVMap 0..1 over the part's own (local) extent along u_axis/v_axis.
    Call before place()/join (local coordinates)."""
    me = ob.data
    uvl = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    U, V = Vector(u_axis), Vector(v_axis)
    us = [v.co.dot(U) for v in me.vertices]
    vs = [v.co.dot(V) for v in me.vertices]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        u = (co.dot(U) - u0) / (u1 - u0)
        v = (co.dot(V) - v0) / (v1 - v0)
        if flip_u:
            u = 1 - u
        for _ in range(rot90 % 4):
            u, v = 1 - v, u
        uvl.data[loop.index].uv = (u, v)
    return ob


def apply_mods(ob):
    with C.temp_override(object=ob, active_object=ob, selected_objects=[ob],
                         selected_editable_objects=[ob]):
        for m in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)


def bake_xform(ob):
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)


def join(parts, name, origin=(0, 0, 0)):
    """Apply modifiers + transforms, join, set object/mesh name, origin at `origin`
    (object location = origin, mesh relative to it)."""
    parts = [p for p in parts if p is not None]
    for p in parts:
        apply_mods(p)
        bake_xform(p)
    if os.environ.get('PROPS_PART_TRIS'):
        rows = sorted(((tri_count(p), p.data.materials[0].name if p.data.materials else '-',
                        tuple(round(c, 2) for c in (sum((v.co for v in p.data.vertices), Vector()) /
                                                     max(1, len(p.data.vertices)))))
                       for p in parts), reverse=True)
        agg = {}
        for t, m, c in rows:
            agg[m] = agg.get(m, 0) + t
        print(f'  [{name}] parts={len(parts)} by material: {sorted(agg.items(), key=lambda kv: -kv[1])}')
        for t, m, c in rows[:12]:
            print(f'     {t:5d} {m:16s} at {c}')
    ob = parts[0]
    if len(parts) > 1:
        with C.temp_override(active_object=ob, object=ob, selected_objects=parts,
                             selected_editable_objects=parts):
            bpy.ops.object.join()
    ob.name = name
    ob.data.name = name
    o = Vector(origin)
    if o.length > 0:
        ob.data.transform(Matrix.Translation(-o))
        ob.matrix_world = Matrix.Translation(o)
    # merge material slots that reference the same material
    dedupe_slots(ob)
    return ob


def dedupe_slots(ob):
    me = ob.data
    mats = [s.material for s in ob.material_slots]
    uniq = []
    remap = []
    for m in mats:
        if m in uniq:
            remap.append(uniq.index(m))
        else:
            uniq.append(m)
            remap.append(len(uniq) - 1)
    if len(uniq) == len(mats):
        return
    idx = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', idx)
    idx = np.array(remap, np.int32)[idx]
    me.materials.clear()
    for m in uniq:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', idx)
    me.update()


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def deform(ob, fn):
    """apply fn(Vector)->Vector to every vertex (world space = mesh space after join)"""
    me = ob.data
    for v in me.vertices:
        v.co = fn(v.co.copy())
    me.update()


# =============================================================================
# UVs
# =============================================================================
def select_only(objs, active=None):
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    C.view_layer.objects.active = active or objs[0]


def lowres(ob, factor=0.25):
    """Tag a part's faces as hidden/unimportant: they get `factor` x the texel
    density of the rest in the UV atlas (so visible faces get more AO/albedo pixels)."""
    me = ob.data
    a = me.attributes.get('uv_lowres') or me.attributes.new('uv_lowres', 'FLOAT', 'FACE')
    a.data.foreach_set('value', [factor] * len(me.polygons))
    return ob


def _face_select(objs, pred):
    for ob in objs:
        me = ob.data
        names = [s.material.name if s.material else '' for s in ob.material_slots]
        lr = me.attributes.get('uv_lowres')
        vals = [0.0] * len(me.polygons)
        if lr:
            lr.data.foreach_get('value', vals)
        for p in me.polygons:
            p.select = pred(names[p.material_index] if names else '', vals[p.index])


def _smart(angle, margin):
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), margin_method='FRACTION',
                             island_margin=margin, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False, rotate_method='AXIS_ALIGNED')
    bpy.ops.object.mode_set(mode='OBJECT')


def uv_atlas(objs, special=(), margin=0.012, angle=60.0, keep=(), fixed=()):
    """Smart-project all non-special faces of all objects into one shared
    atlas ("UVMap"); faces tagged lowres() are shrunk before packing; faces with
    a material in `special` get their own 0..1 panel mapping (uv_panels).
    `fixed`: materials whose UV layout the builder already made (e.g. a cloth's
    flat-sheet layout): not re-projected, but scaled to the atlas texel density
    and packed (and baked) with the rest."""
    for ob in objs:
        if not ob.data.uv_layers:
            ob.data.uv_layers.new(name='UVMap')
        ob.data.uv_layers[0].name = 'UVMap'
    select_only(objs)
    special = tuple(special) + tuple(keep)       # keep: faces whose UVs the builder already set
    fixed = tuple(fixed)
    has_lr = any(ob.data.attributes.get('uv_lowres') for ob in objs)
    _face_select(objs, lambda m, lr: m not in special and m not in fixed and (lr == 0.0))
    _smart(angle, margin)
    if fixed:
        # bring the builder's islands to the same texel density as the projected ones
        _face_select(objs, lambda m, lr: m not in special and lr == 0.0)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT')
    if has_lr:
        _face_select(objs, lambda m, lr: m not in special and m not in fixed and lr > 0.0)
        _smart(angle, margin)
        # shrink the low-res islands relative to the rest (both passes were fit to 0..1)
        for ob in objs:
            me = ob.data
            vals = [0.0] * len(me.polygons)
            lr = me.attributes.get('uv_lowres')
            if not lr:
                continue
            lr.data.foreach_get('value', vals)
            uv = me.uv_layers['UVMap'].data
            for p in me.polygons:
                if vals[p.index] > 0:
                    for li in p.loop_indices:
                        uv[li].uv = uv[li].uv * vals[p.index]
    _face_select(objs, lambda m, lr: m not in special)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin,
                            shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objs:
        uv_panels(ob, [m for m in special if m not in keep])
        if ob.data.attributes.get('uv_lowres'):
            ob.data.attributes.remove(ob.data.attributes['uv_lowres'])


def uv_panels(ob, special, up=(0, 0, 1)):
    """Each connected group of faces using a special material is projected
    on its average-normal plane and normalised to 0..1 (text reads correctly
    when viewed from outside)."""
    if not special:
        return
    me = ob.data
    names = [s.material.name for s in ob.material_slots]
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv['UVMap']
    faces = [f for f in bm.faces if names[f.material_index] in special]
    seen = set()
    for f0 in faces:
        if f0.index in seen:
            continue
        grp = []
        stack = [f0]
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            grp.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen and g.material_index == f0.material_index:
                        seen.add(g.index)
                        stack.append(g)
        n = Vector((0, 0, 0))
        for f in grp:
            n += f.normal * f.calc_area()
        n.normalize()
        u = Vector(up)
        if abs(n.dot(u)) > 0.9:
            u = Vector((0, 1, 0))
        right = u.cross(n).normalized()
        upv = n.cross(right).normalized()
        cs = [(l.vert.co.dot(right), l.vert.co.dot(upv)) for f in grp for l in f.loops]
        u0 = min(c[0] for c in cs)
        u1 = max(c[0] for c in cs)
        v0 = min(c[1] for c in cs)
        v1 = max(c[1] for c in cs)
        for f in grp:
            for l in f.loops:
                l[uvl].uv = ((l.vert.co.dot(right) - u0) / (u1 - u0), (l.vert.co.dot(upv) - v0) / (v1 - v0))
    bm.to_mesh(me)
    bm.free()


# =============================================================================
# images
# =============================================================================
def new_image(name, size, noncolor=False):
    w, h = (size, size) if isinstance(size, int) else size
    img = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    if noncolor:
        img.colorspace_settings.name = 'Non-Color'
    return img


def img_to_np(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def np_to_img(img, a):
    img.pixels.foreach_set(a.astype(np.float32).ravel())


def save_jpeg(img, path, quality=90, noncolor=False):
    """write image to JPEG and return a FILE image datablock loaded from it"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.file_format = 'JPEG'
    img.save(filepath=path, quality=quality)
    name = img.name
    bpy.data.images.remove(img)
    out = bpy.data.images.load(path, check_existing=False)
    out.name = name
    if noncolor:
        out.colorspace_settings.name = 'Non-Color'
    return out


def image_from_array(name, arr, path, noncolor=False, quality=92):
    """arr: HxWx3 float 0..1 (row 0 = bottom, Blender convention) -> JPEG FILE image"""
    h, w = arr.shape[:2]
    img = new_image(name, (w, h), noncolor)
    a = np.ones((h, w, 4), np.float32)
    a[:, :, :3] = arr[:, :, :3] if arr.ndim == 3 else arr[:, :, None]
    np_to_img(img, a)
    return save_jpeg(img, path, quality, noncolor)


def dilate_blur(a, mask, iters=1):
    """light 3x3 blur restricted to the baked area"""
    out = a.copy()
    for _ in range(iters):
        acc = out * 4
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
            acc = acc + np.roll(out, s, axis=ax)
        out = np.where(mask[..., None], acc / 8.0, out)
    return out


# =============================================================================
# baking
# =============================================================================
def cycles_setup(samples=32, threads=2):
    sc = C.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = False
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = threads
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    return sc


def _bake(objs, btype, margin, samples):
    sc = cycles_setup(samples)
    sc.render.bake.margin = margin
    sc.render.bake.margin_type = 'EXTEND'
    sc.render.bake.use_clear = True
    select_only(objs)
    bpy.ops.object.bake(type=btype, margin=margin, use_clear=True)


def _materials(objs):
    out = []
    for ob in objs:
        for s in ob.material_slots:
            if s.material and s.material not in out:
                out.append(s.material)
    return out


def bake_albedo(objs, size, path, samples=8, margin=6, special=()):
    """Bake the procedural Base Color of materials flagged 'bake_albedo' into a
    shared atlas (EMIT trick) and replace the procedural input with it."""
    mats = _materials(objs)
    flagged = [m for m in mats if m.get('bake_albedo') and m.name not in special]
    if not flagged:
        return None
    img = new_image(objs[0].name + '_albedo', size)
    dummy = new_image('_dummy_albedo', 8)
    temp = []
    for m in mats:
        nt = m.node_tree
        out = nt.nodes['Material Output']
        b = bsdf(m)
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img if m in flagged else dummy
        nt.nodes.active = tex
        em = nt.nodes.new('ShaderNodeEmission')
        bc = b.inputs['Base Color']
        if bc.is_linked:
            nt.links.new(bc.links[0].from_socket, em.inputs['Color'])
        else:
            em.inputs['Color'].default_value = bc.default_value
        old = out.inputs['Surface'].links[0].from_socket
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        temp.append((m, tex, em, old))
    _bake(objs, 'EMIT', margin, samples)
    path_img = save_jpeg(img, path, 90)
    for (m, tex, em, old) in temp:
        nt = m.node_tree
        nt.links.new(old, nt.nodes['Material Output'].inputs['Surface'])
        nt.nodes.remove(em)
        nt.nodes.remove(tex)
        if m in flagged:
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = path_img
            t.location = (-500, 300)
            nt.links.new(t.outputs['Color'], bsdf(m).inputs['Base Color'])
    bpy.data.images.remove(dummy)
    return path_img


def gltf_output_group():
    ng = bpy.data.node_groups.get('glTF Material Output')
    if ng is None:
        ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        ng.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        ng.nodes.new('NodeGroupOutput')
        gi = ng.nodes.new('NodeGroupInput')
        gi.location = (-200, 0)
    return ng


def bake_ao(objs, size, dist, path, samples=96, margin=4, special=(), blur=1):
    """Cycles AO bake of all objs into one atlas; wire it as glTF occlusion
    (via the 'glTF Material Output' group) for every non-special material."""
    mats = _materials(objs)
    img = new_image(objs[0].name + '_ao', size, noncolor=True)
    dummy = new_image('_dummy_ao', 8, noncolor=True)
    temp = []
    for m in mats:
        nt = m.node_tree
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = dummy if m.name in special else img
        nt.nodes.active = tex
        temp.append((m, tex))
    C.scene.world.light_settings.distance = dist
    _bake(objs, 'AO', margin, samples)
    a = img_to_np(img)
    if blur:
        mask = np.ones(a.shape[:2], bool)
        a[..., :3] = dilate_blur(a[..., :3], mask, blur)
    np_to_img(img, a)
    ao = save_jpeg(img, path, 92, noncolor=True)
    ng = gltf_output_group()
    for (m, tex) in temp:
        nt = m.node_tree
        nt.nodes.remove(tex)
        if m.name in special:
            continue
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = ao
        t.location = (-500, -400)
        t.label = 'AO (glTF occlusion)'
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        sep.location = (-200, -400)
        g = nt.nodes.new('ShaderNodeGroup')
        g.node_tree = ng
        g.location = (100, -400)
        nt.links.new(t.outputs['Color'], sep.inputs[0])
        nt.links.new(sep.outputs['Red'], g.inputs['Occlusion'])
    bpy.data.images.remove(dummy)
    return ao


# =============================================================================
# occluder / staging helpers (only used for AO bakes and previews, never exported)
# =============================================================================
def env_plane(size, loc, rot, mat=None, name='_env'):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    ob = obj_from_bm(name, bm, mat)
    place(ob, loc, rot)
    ob['env'] = True
    return ob


def env_box(xmin, xmax, ymin, ymax, zmin, zmax, mat=None, name='_env'):
    ob = box_mm(xmin, xmax, ymin, ymax, zmin, zmax, mat, bev=0, name=name)
    ob['env'] = True
    return ob


def remove_env():
    for o in list(bpy.data.objects):
        if o.get('env'):
            bpy.data.objects.remove(o, do_unlink=True)
