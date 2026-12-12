"""
backpack - a 1990s internal-frame expedition pack (0.40 x 0.30 x 0.60 m) standing on its
base, slumped: red nylon (ripstop weave) main bag, half empty so the top has sagged
forward over itself, navy base, navy lid pocket flopped forward on top, navy front pocket.
Black webbing compression straps with buckles on both sides, two lid straps running down
the front over a coil of red climbing rope (blue tracer) strapped to the front; a small
yellow headlamp clipped onto the left lid strap by its elastic band. Padded navy shoulder
straps, a hip belt and a haul loop on the back (harness) side. Faded, mud on the base,
dusty, grubby where hands go.

Origin: floor, centre of the base. Front (pockets, rope) faces -Y; the harness side
(+Y = glTF -Z) is flat enough to stand it against a wall.
"""
import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

BW, BD, BH = 0.34, 0.20, 0.56           # main bag (before slumping)
BZ = BH / 2 + 0.012                     # main bag centre height


def bvh_of(objs):
    """BVH of the evaluated (modifiers applied, world space) meshes"""
    bm = bmesh.new()
    for o in objs:
        L.apply_mods(o)
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    return tree, bm


def strap(tree, pts, width, mat, lift=0.003, thick=0.0022, up=None, name='strap'):
    """flat webbing strap following a path snapped onto the surface (BVH): each point is
    moved to the nearest surface point + lift along its normal; the strap's width runs
    across the path in the surface plane (or along `up` projected into it)"""
    snapped = []
    for p in pts:
        loc, nrm, _, _ = tree.find_nearest(Vector(p))
        snapped.append([loc, nrm])
    for _ in range(2):                    # relax the path a little (no kinks between surfaces)
        q = [s_[0].copy() for s_ in snapped]
        for i in range(1, len(q) - 1):
            snapped[i][0] = q[i] * 0.5 + (q[i - 1] + q[i + 1]) * 0.25
        for i in range(len(snapped)):
            loc, nrm, _, _ = tree.find_nearest(snapped[i][0])
            snapped[i] = [loc, nrm]
    n_ = len(snapped)
    snapped = [(loc + nrm * (lift if 0 < i < n_ - 1 else -0.0015), nrm) for i, (loc, nrm) in enumerate(snapped)]
    bm = bmesh.new()
    rings = []
    for i, (p, n) in enumerate(snapped):
        a = snapped[max(i - 1, 0)][0]
        b = snapped[min(i + 1, len(snapped) - 1)][0]
        t = (b - a).normalized()
        side = n.cross(t).normalized() if up is None else (Vector(up) - n * Vector(up).dot(n)).normalized()
        w = width / 2
        rings.append([bm.verts.new(p - side * w), bm.verts.new(p + side * w),
                      bm.verts.new(p + side * w + n * thick), bm.verts.new(p - side * w + n * thick)])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm(name, bm, mat)
    L.smooth(ob, 50)
    return ob, snapped


def buckle(p, n, along, mat, size=(0.03, 0.04, 0.008)):
    """plastic side-release buckle on a strap at p (normal n), long axis along `along`"""
    ob = L.box(size, (0, 0, 0), mat, bev=0.003, seg=1)
    z = n.normalized()
    y = (Vector(along) - z * Vector(along).dot(z)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    ob.matrix_world = Matrix.Translation(p + z * (size[2] / 2 + 0.001)) @ M
    L.bake_xform(ob)
    return ob


def build():
    red = L.material('pack_red', '#a3231b', rough=0.62)
    navy = L.material('pack_navy', '#1d2741', rough=0.6)

    def weave(nb, pos):
        x, y, z = nb.xyz(pos)
        gx = nb.math('GREATER_THAN', nb.math('SINE', nb.mul(nb.add(x, y), 1200.0)), 0.93)
        gz = nb.math('GREATER_THAN', nb.math('SINE', nb.mul(z, 1200.0)), 0.93)
        return nb.mul(nb.mx(gx, gz), 0.35)

    def mud(nb, pos):
        z = nb.xyz(pos)[2]
        low = nb.remap(z, 0.11, 0.0)
        n = nb.remap(nb.noise(pos, scale=18.0, detail=5.0, rough=0.7), 0.42, 0.62)
        return nb.mul(nb.mul(low, n), 0.9)
    for m, fade, wc in ((red, '#c46a58', '#5e140d'), (navy, '#4a5670', '#0e1322')):
        L.wear(m, mottle=0.18, mottle_scale=4.0, grime='#2a1e16', cav_dist=0.04, cav_amt=0.75, floor_h=0.16,
               floor_amt=0.5, speckle=0.3, seed=1.0,
               extra=[(weave, wc), (mud, '#4a3a28'),
                      (lambda nb, pos: nb.mul(nb.remap(nb.xyz(pos)[2], 0.40, 0.62), 0.3), fade),
                      (LC.dust_mask(0.3, scale=6.0, nz0=0.6, nz1=0.95), '#9a8f80')])
    web = L.material('pack_webbing', '#18181a', rough=0.75)
    L.wear(web, mottle=0.2, mottle_scale=30.0, grime='#4a4236', cav_dist=0.01, cav_amt=0.3, floor_h=0.1,
           floor_amt=0.4, extra=[(LC.dust_mask(0.5, scale=15.0, nz0=0.5, nz1=0.9), '#77706a')])
    plastic = L.material('pack_buckle', '#141414', rough=0.4)
    rope = L.material('pack_rope', '#b8261e', rough=0.8)

    def tracer(nb, pos):
        x, y, z = nb.xyz(pos)
        h = nb.math('FRACT', nb.mul(nb.add(nb.add(x, z), nb.mul(y, 0.5)), 90.0))
        return nb.mul(nb.math('LESS_THAN', h, 0.18), 0.85)
    L.wear(rope, mottle=0.2, mottle_scale=25.0, grime='#3a1a12', cav_dist=0.015, cav_amt=0.8, speckle=0.25,
           extra=[(tracer, '#2d4f8a'), (LC.dust_mask(0.35, scale=10.0), '#9a8070')])
    lampm = L.material('headlamp_body', '#d8b31e', rough=0.4)
    L.wear(lampm, mottle=0.15, mottle_scale=40.0, grime='#4a3f22', cav_dist=0.008, cav_amt=0.6, speckle=0.3)
    lens = L.material('headlamp_lens', '#d9dcd6', rough=0.08)
    elastic = L.material('headlamp_band', '#2a2a2e', rough=0.8)

    p = []
    # ------------------------------------------------------------- main bag: soft box, slumped
    body = LH.cushion((BW, BD, BH), (5, 4, 8), red, bev=0.06, crown=0.0, bulge=0.022, seed=3.0, wob=0.003)

    def slump(v):
        t = (v.z + BH / 2) / BH                      # 0 base -> 1 top
        k = (1 + 0.10 * (1 - t) ** 2) * (1 - 0.10 * t)        # settled bottom, narrower top
        v.x *= k
        v.y *= k
        s = max(0.0, t - 0.42) / 0.58
        v.y -= 0.10 * s * s                          # the half-empty top folds forward
        v.x += 0.025 * s * s                         # ... and a little to one side
        v.z -= 0.10 * s * s * (1 - 0.5 * min(1.0, abs(v.x) / (BW / 2)))
        # folds across the front and sides where it has sagged
        fold = math.sin(t * 24.0 + v.x * 7.0 + 1.3 * math.sin(v.x * 13.0)) * max(0.0, t - 0.28)
        v.y += 0.014 * fold * (1.0 if v.y < 0 else 0.35)
        v.x += 0.008 * fold * (1.0 if abs(v.x) > BW * 0.38 else 0.0) * math.copysign(1, v.x)
        return v
    L.deform(body, slump)
    LH.put(body, (0.0, 0.01, BZ))
    L.deform(body, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))
    # navy base: a separate panel hugging the bottom 9 cm
    base = LH.cushion((BW + 0.03, BD + 0.03, 0.10), (4, 3, 1), navy, bev=0.045, crown=0.0, bulge=0.01, seed=8.0,
                      wob=0.002)
    LH.put(base, (0.0, 0.01, 0.05))
    L.deform(base, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))
    p += [body, base]
    # lid pocket flopped forward over the top
    lid = LH.cushion((0.31, 0.26, 0.07), (5, 5, 1), navy, bev=0.03, crown=0.01, bulge=0.012, seed=4.0,
                     dent=(0.0, 0.1, 0.02, 0.6), wob=0.004)
    # floppy: droops over the front and the sides
    L.deform(lid, lambda v: Vector((v.x, v.y, v.z - 0.07 * max(0.0, -v.y / 0.13) ** 2 - 0.03 * (v.x / 0.155) ** 2)))
    LH.put(lid, (0.0, 0.0, 0.0), (-16.0, 0, 4.0))
    LH.put(lid, (0.02, -0.07, BH - 0.075))
    p.append(lid)
    # front pocket (navy)
    fp = LH.cushion((0.22, 0.055, 0.19), (4, 1, 4), navy, bev=0.025, crown=0.0, bulge=0.016, seed=6.0, wob=0.003)
    L.deform(fp, lambda v: Vector((v.x, v.y - 0.012 * (1 - (v.z / 0.095) ** 2), v.z)))       # bulging, half full
    LH.put(fp, (0.0, 0.0, 0.0), (6.0, 0, -2.0))
    LH.put(fp, (0.0, -BD / 2 - 0.022, 0.15))
    p.append(fp)
    # rope coil strapped to the front: two flattened loops of red rope
    coil = []
    for k, (rx, rz, rr, dy) in enumerate(((0.135, 0.105, 0.016, 0.0), (0.118, 0.09, 0.014, -0.012))):
        pts = []
        n = 22
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((rx * math.cos(a), 0.0, rz * math.sin(a)))
        t = L.sweep(pts, rr, sides=6, mat=rope, closed=True, name='coil',
                    radius_fn=lambda tt, i: rr * (0.85 + 0.15 * math.cos(i * 2.1)))
        LH.put(t, (0.0, -BD / 2 - 0.040 + dy, 0.36 + k * 0.008), (8.0, 0, 3.0 + 4 * k))
        coil.append(t)
    # binding wraps round the coil at both ends
    for sx in (-1, 1):
        wr = L.torus(0.024, 0.006, segs=10, sides=5, mat=rope, loc=(sx * 0.125, -BD / 2 - 0.045, 0.365),
                     rot=(0, 90, 0))
        coil.append(wr)
    p += coil
    tree, tbm = bvh_of([body, base, lid, fp] + coil)
    # ------------------------------------------------------------- harness: padded shoulder straps, hip belt, haul loop
    # (snapped onto the back panel: they lie against it, over the top edge at their upper ends)
    for sx in (-1, 1):
        pts = [(sx * 0.055, 0.0, 0.60), (sx * 0.065, 0.3, 0.47), (sx * 0.08, 0.3, 0.38), (sx * 0.095, 0.3, 0.29),
               (sx * 0.115, 0.3, 0.20), (sx * 0.14, 0.3, 0.13)]
        ss, _ = strap(tree, pts, 0.065, navy, lift=0.002, thick=0.016, name='shoulder')
        p.append(ss)
        lo = [(sx * 0.14, 0.3, 0.13), (sx * 0.17, 0.3, 0.09), (sx * 0.20, 0.25, 0.06)]
        ws, _ = strap(tree, lo, 0.022, web, lift=0.003, name='shoulder_web')
        p.append(ws)
    belt, _ = strap(tree, [(-0.21, -0.02, 0.085), (-0.19, 0.12, 0.085), (-0.09, 0.3, 0.085), (0.0, 0.3, 0.085),
                           (0.09, 0.3, 0.085), (0.19, 0.12, 0.085), (0.21, -0.02, 0.085)], 0.07, navy, lift=0.002,
                    thick=0.016, up=(0, 0, 1), name='belt')
    p.append(belt)
    loop, _ = strap(tree, [(-0.03, 0.3, 0.42), (-0.027, 0.3, 0.465), (0.0, 0.3, 0.49), (0.027, 0.3, 0.465),
                           (0.03, 0.3, 0.42)], 0.02, web, lift=0.004, thick=0.003, name='haul_loop')
    p.append(loop)
    # ------------------------------------------------------------- webbing: lid straps down the front, side compression
    lid_straps = []
    for sx in (-1, 1):
        x = sx * 0.085
        pts = [(x, -0.09, 0.58), (x, -0.15, 0.54), (x, -0.19, 0.48), (x, -0.20, 0.40), (x, -0.19, 0.33),
               (x, -0.17, 0.28), (x, -0.15, 0.20), (x, -0.145, 0.12)]
        s_, sn = strap(tree, pts, 0.025, web, lift=0.004, up=(1, 0, 0), name='lid_strap')
        p.append(s_)
        lid_straps.append(sn)
        bp, bn = sn[5]
        p.append(buckle(bp, bn, sn[4][0] - sn[6][0], plastic))
    for sx in (-1, 1):
        for zc in (0.18, 0.40):
            pts = [(sx * 0.20, 0.09, zc), (sx * 0.215, 0.04, zc + 0.005), (sx * 0.22, -0.01, zc + 0.01),
                   (sx * 0.21, -0.07, zc + 0.012), (sx * 0.17, -0.11, zc + 0.012)]
            s_, sn = strap(tree, pts, 0.022, web, lift=0.003, up=(0, 0, 1), name='side_strap')
            p.append(s_)
            bp, bn = sn[2]
            p.append(buckle(bp, bn, sn[1][0] - sn[3][0], plastic, size=(0.026, 0.036, 0.007)))
    # ------------------------------------------------------------- headlamp clipped on the left lid strap
    sp, sn_ = lid_straps[0][3]
    hp = sp + sn_ * 0.018
    lamp = L.box((0.055, 0.035, 0.03), (0, 0, 0), lampm, bev=0.008, seg=2)
    zax = sn_.normalized()
    yax = Vector((0, 0, 1))
    yax = (yax - zax * yax.dot(zax)).normalized()
    xax = yax.cross(zax)
    M = Matrix((xax, yax, zax)).transposed().to_4x4()
    lamp.matrix_world = Matrix.Translation(hp) @ M
    L.bake_xform(lamp)
    p.append(lamp)
    ln_ = L.cylinder(0.012, 0.004, (0, 0, 0), mat=lens, segs=12)
    ln_.matrix_world = Matrix.Translation(hp + zax * 0.016) @ M
    L.bake_xform(ln_)
    p.append(ln_)
    # elastic head band: loops behind the strap and hangs down in a slack U
    band_pts = [hp - xax * 0.03 - zax * 0.005, sp - xax * 0.03 - zax * 0.0, sp - xax * 0.02 + zax * 0.001 - yax * 0.06,
                sp + xax * 0.0 + zax * 0.004 - yax * 0.09, sp + xax * 0.025 + zax * 0.002 - yax * 0.07,
                sp + xax * 0.03 + zax * 0.0, hp + xax * 0.03 - zax * 0.005]
    bt, _ = strap(tree, band_pts, 0.018, elastic, lift=0.006, thick=0.002, name='band')
    p.append(bt)
    tbm.free()
    ob = L.join(p, 'backpack')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -30, 'el': 15}, {'az': -10, 'el': 25, 'zoom': 2.0, 'target': (-0.05, -0.2, 0.38)},
                              {'az': 135, 'el': 20}]},
    }
