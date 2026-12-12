"""
Shared cloth-drape helper for the dust-sheet props (sheet_sofa, sheet_armchair,
sheet_table, sheet_dresser).

A subdivided plane (the sheet; its UVs are the flat cloth layout) is laid onto a
simple collision model of the furniture - dropped flat, or started just above a
blurred height field of it as if smoothed down by hand - and simulated with
Blender's cloth solver (frames stepped with scene.frame_set). Optionally the floor
starts low and rises to z = 0 once the sheet hangs still, so cloth that is longer
than the drop piles up in folds on the floor instead of sliding out flat. The
result is taken from the evaluated mesh (= cloth modifier applied), lightly
smoothed and collapse-decimated to the triangle budget; the caller deletes the
collision body and keeps only the parts that show (feet, legs ...).
"""
import math
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import props_lib as L


def collider(parts, name='_collider', thickness=0.006, friction=8.0):
    """join collision parts into one collider object (deleted after the sim)"""
    ob = L.join(parts, name)
    ob.modifiers.new('Collision', 'COLLISION')
    ob.collision.thickness_outer = thickness
    ob.collision.thickness_inner = 0.05
    ob.collision.cloth_friction = friction
    ob.collision.damping = 0.5
    return ob


def conform_heights(xy, collider, blur, clearance, res):
    """height field of the collider's top seen from above at the grid points xy
    (ny+1, nx+1, 2): gaps filled outward from the furniture, Gaussian-blurred
    (blur in m), never below the real top + clearance"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(collider, dg)
    ny1, nx1 = xy.shape[:2]
    H = np.full((ny1, nx1), np.nan)
    for j in range(ny1):
        for i in range(nx1):
            hit = tree.ray_cast(Vector((xy[j, i, 0], xy[j, i, 1], 5.0)), Vector((0, 0, -1)))
            if hit[0] is not None:
                H[j, i] = hit[0].z
    raw = H.copy()
    while np.isnan(H).any():                      # grow the edge heights outward
        P = np.pad(H, 1, constant_values=np.nan)
        nb = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        cand = np.nanmax(np.where(np.isnan(nb), -1e9, nb), axis=0)
        H = np.where(np.isnan(H) & (cand > -1e8), cand, H)
    sig = max(blur / res, 0.5)
    k = np.exp(-0.5 * (np.arange(-int(3 * sig) - 1, int(3 * sig) + 2) / sig) ** 2)
    k /= k.sum()
    pad = len(k) // 2
    B = np.pad(H, pad, mode='edge')
    B = np.apply_along_axis(lambda r: np.convolve(r, k, mode='valid'), 1, B)
    B = np.apply_along_axis(lambda c: np.convolve(c, k, mode='valid'), 0, B)
    top = np.where(np.isnan(raw), -1e9, raw)
    return np.maximum(B, top) + clearance


def sheet_grid(w, d, res, center, z, rot_z=0.0, seed=0, noise=0.004, mat=None,
               conform=None, blur=0.10, clearance=0.03, creases=()):
    """sheet grid in XY at height z, rotated rot_z (deg) about its centre;
    UVMap = the flat sheet layout (same scale in u and v, the long side 0..1); a
    little random height noise breaks the symmetry. Vertex index = j * (nx + 1) + i.
    conform=collider: start the sheet lying just above a blurred height field of
    the furniture instead of flat at z (as if smoothed down by hand: the cloth
    then keeps its slack in the hollows, e.g. a sofa seat).
    creases: [('u'|'v', t 0..1, amp m), ...] storage fold lines across the sheet,
    built into the rest shape as small ridges (+amp) or valleys (-amp)."""
    nx, ny = max(2, int(round(w / res))), max(2, int(round(d / res)))
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    R = Matrix.Rotation(math.radians(rot_z), 3, 'Z')
    xy = np.zeros((ny + 1, nx + 1, 2))
    for j in range(ny + 1):
        for i in range(nx + 1):
            p = R @ Vector((-w / 2 + w * i / nx, -d / 2 + d * j / ny, 0.0))
            xy[j, i] = (p.x + center[0], p.y + center[1])
    Z = np.full((ny + 1, nx + 1), float(z))
    if conform is not None:
        Z = conform_heights(xy, conform, blur, clearance, w / nx)
    if creases:
        U, V = np.meshgrid(np.linspace(0, w, nx + 1), np.linspace(0, d, ny + 1))
        for (axis, t, amp) in creases:
            dist = np.abs((U - t * w) if axis == 'u' else (V - t * d))
            Z = Z + amp * np.exp(-(dist / 0.025) ** 2)
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            row.append(bm.verts.new((xy[j, i, 0], xy[j, i, 1], Z[j, i] + rng.normal(0.0, noise))))
        vs.append(row)
    su, sv = w / max(w, d), d / max(w, d)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (su * a / nx, sv * b / ny)
    ob = L.obj_from_bm('sheet', bm, mat)
    ob['grid'] = (nx, ny)
    return ob


def simulate(sheet, frames=140, quality=7, mass=0.35, tension=15.0, shear=5.0, bend=0.15, air=1.5,
             self_coll=True, dist=0.006, floor_rise=None, floor_friction=12.0, log=True):
    """Cloth-simulate `sheet` against every object with a Collision modifier plus a
    floor; return the settled mesh as a new object (cloth applied).
    floor_rise = (z_start, f0, f1): the floor sits at z_start until frame f0 and
    rises linearly to z = 0 at frame f1."""
    sc = bpy.context.scene
    floor = L.box_mm(-8, 8, -8, 8, -0.2, 0.0, bev=0, name='_floor_col')
    L.bake_xform(floor)                       # top face at z = location.z
    floor.modifiers.new('Collision', 'COLLISION')
    floor.collision.thickness_outer = 0.004
    floor.collision.cloth_friction = floor_friction
    floor.collision.damping = 0.8
    if floor_rise:
        z0, f0, f1 = floor_rise
        floor.location.z = z0
        floor.keyframe_insert('location', index=2, frame=1)
        floor.keyframe_insert('location', index=2, frame=f0)
        floor.location.z = 0.0
        floor.keyframe_insert('location', index=2, frame=f1)
        for fc in floor.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    m = sheet.modifiers.new('Cloth', 'CLOTH')
    s = m.settings
    s.quality = quality
    s.mass = mass
    s.air_damping = air
    s.tension_stiffness = tension
    s.compression_stiffness = tension
    s.shear_stiffness = shear
    s.bending_stiffness = bend
    s.tension_damping = 5.0
    s.compression_damping = 5.0
    s.shear_damping = 5.0
    s.bending_damping = 0.5
    c = m.collision_settings
    c.collision_quality = 3
    c.distance_min = dist
    c.use_self_collision = self_coll
    c.self_distance_min = dist * 0.8
    c.self_friction = 6.0
    m.point_cache.frame_start = 1
    m.point_cache.frame_end = frames
    sc.frame_start = 1
    sc.frame_end = frames
    t0 = time.time()
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if log and f % 20 == 0:
            print(f'   cloth frame {f}/{frames} {time.time() - t0:.0f}s', flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(sheet.evaluated_get(dg))
    me.transform(sheet.matrix_world)
    out = bpy.data.objects.new('sheet_cloth', me)
    sc.collection.objects.link(out)
    out['grid'] = sheet['grid']
    for mt in sheet.data.materials:
        if mt.name not in [x.name for x in me.materials]:
            me.materials.append(mt)
    bpy.data.objects.remove(sheet, do_unlink=True)
    bpy.data.objects.remove(floor, do_unlink=True)
    sc.frame_set(1)
    return out


def hem_report(ob, name='sheet'):
    """print hem heights per edge of the original grid (front = j 0 = -Y side when rot 0)"""
    nx, ny = ob['grid']
    co = np.array([v.co[:] for v in ob.data.vertices])
    idx = {'front(j0)': [i for i in range(nx + 1)],
           'back(jN)': [ny * (nx + 1) + i for i in range(nx + 1)],
           'left(i0)': [j * (nx + 1) for j in range(ny + 1)],
           'right(iN)': [j * (nx + 1) + nx for j in range(ny + 1)]}
    lines = []
    for k, ids in idx.items():
        z = co[ids, 2]
        lines.append(f'{k}: z p10 {np.percentile(z, 10):.3f} p50 {np.median(z):.3f} p90 {np.percentile(z, 90):.3f} '
                     f'min {z.min():.3f} on-floor {np.mean(z < 0.03) * 100:.0f}%')
    lo, hi = co.min(0), co.max(0)
    lines.append(f'bounds x {lo[0]:.3f}..{hi[0]:.3f} y {lo[1]:.3f}..{hi[1]:.3f} z {lo[2]:.3f}..{hi[2]:.3f}')
    print(f'[{name}] hem ' + '\n   '.join(lines), flush=True)


def finish(ob, tris, smooth_iters=2, smooth_fac=0.4, floor_clear=0.002):
    """settle onto the floor plane, light smoothing (removes collision jaggies),
    collapse-decimate to about `tris` triangles, smooth shading"""
    me = ob.data
    for v in me.vertices:
        if v.co.z < floor_clear:
            v.co.z = floor_clear
    if smooth_iters:
        sm = ob.modifiers.new('smooth', 'SMOOTH')
        sm.factor = smooth_fac
        sm.iterations = smooth_iters
        L.apply_mods(ob)
    n = L.tri_count(ob)
    if n > tris:
        dm = ob.modifiers.new('decimate', 'DECIMATE')
        dm.decimate_type = 'COLLAPSE'
        dm.ratio = tris / n
        dm.use_collapse_triangulate = True
        dm.delimit = {'UV'}
        L.apply_mods(ob)
    me.shade_smooth()
    return ob


def cotton(name='sheet_cotton', base='#d6ccb6', stains=(), dust=0.6, seed=0.0, floor_h=0.10):
    """Unbleached cotton dust sheet: warm off-white with cotton-seed flecks, mottling,
    grime in the folds, grey dust settled on the upward-facing parts, dirtier hem
    near the floor, and faint tea/water stains with a darker tide line.
    stains: [(x, y, z, radius), ...] world-space spheres where the sheet is stained."""
    m = L.material(name, base, rough=0.96)
    L.bsdf(m).inputs['Specular IOR Level'].default_value = 0.25

    def dust_top(nb, pos):
        nz = nb.xyz(nb.geom('Normal'))[2]
        up = nb.remap(nz, 0.55, 0.95)
        br = nb.remap(nb.noise(pos, scale=7.0, detail=4.0, rough=0.6), 0.35, 0.7, 0.45, 1.0)
        return nb.mul(nb.mul(up, br), dust)

    def stain(cx, cy, cz, r):
        def fn(nb, pos):
            d = nb.new('ShaderNodeVectorMath', operation='DISTANCE')
            nb._in(d.inputs[0], pos)
            nb._in(d.inputs[1], (cx, cy, cz))
            wob = nb.add(nb.mul(nb.sub(nb.noise(pos, scale=3.0 / r, detail=2.0, rough=0.5), 0.5), r * 1.3),
                         nb.mul(nb.sub(nb.noise(pos, scale=14.0 / r, detail=2.0), 0.5), r * 0.25))
            dd = nb.add(d.outputs['Value'], wob)
            fill = nb.mul(nb.remap(dd, r, r * 0.55), 0.3)
            rim = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(dd, r * 0.96)), r * 0.16, 0.0, smooth=True), 0.55)
            return nb.mul(nb.mx(fill, rim), 0.55)
        return fn

    extra = [(dust_top, '#97938a')]
    for (x, y, z, r) in stains:
        extra.append((stain(x, y, z, r), '#a5895a'))
    L.wear(m, mottle=0.10, mottle_scale=2.5, grime='#7f7462', cav_dist=0.10, cav_amt=0.55, floor_h=floor_h,
           floor_amt=0.45, chip=None, speckle=0.55, extra=extra, seed=seed)
    return m
