"""
props_lib_tv - a late-1980s CRT television set, shared by prop_tv_cart and prop_tv_stand.

crt(p, m, ...) appends the parts of one set to the list p. Blender axes: front (screen)
faces -Y, Z up. The screen is its own connected patch of material 'screen' (the builder
projects it to a 0..1 UV panel across the visible picture, so the game's programme fits).
"""
import math

from mathutils import Vector

import props_lib as L


def screen_patch(sx, sz, r, mat, bulge, rings=5, segs=5):
    """rounded-corner glass in XY (normal +Z): concentric rings of the outline down
    to the centre, bulged forward like a tube face"""
    import bmesh
    outline = L.rounded_rect(sx, sz, r, segs)
    bm = bmesh.new()
    loops = []
    for k in range(rings):
        s = 1.0 - k / rings
        loops.append([bm.verts.new((x * s, y * s, 0.0)) for (x, y) in outline])
    c = bm.verts.new((0.0, 0.0, 0.0))
    n = len(outline)
    for k in range(rings - 1):
        a, b = loops[k], loops[k + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    last = loops[-1]
    for i in range(n):
        bm.faces.new((last[i], last[(i + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm('screen', bm, mat)
    # make sure the glass faces +Z before it is placed
    if sum(f.normal.z for f in ob.data.polygons) < 0:
        for f in ob.data.polygons:
            f.flip()

    def bul(v):
        u, w = min(1.0, abs(v.x) / (sx / 2)), min(1.0, abs(v.y) / (sz / 2))
        v.z += bulge * (1 - u * u) * (1 - w * w) + 0.002
        return v
    L.deform(ob, bul)
    L.smooth(ob, 60)
    return ob


def crt(p, m, *, cx, W, H, z0, fy, depth, scx, scz, sx, sz, feet_h=0.008, mask_d=0.05, shell_d=0.1,
        recess=0.024, ctrl='right'):
    """cx: cabinet centre x; z0: underside of the cabinet (feet below it, down to z0 - feet_h);
    fy: front face; depth: front face to back plate; scx, scz, sx, sz: visible screen."""
    zc = z0 + H / 2
    hole_w, hole_h, hole_r = sx + 0.032, sz + 0.032, 0.034
    # front mask: a moulded frame with the picture opening, its edges rounded over
    outer = L.rounded_rect(W, H, 0.024, 4, cx, 0.0)
    inner = L.rounded_rect(hole_w, hole_h, hole_r, 4, scx, scz - zc)
    p.append(L.ring_prism(outer, inner, 0.0, mask_d, m['front'], bev=0.007, seg=3))
    L.place(p[-1], (0, fy + mask_d, zc), (90, 0, 0))
    # the cabinet shell behind it: the seam between the two reads as a moulding line
    p.append(L.box_mm(cx - W / 2 + 0.002, cx + W / 2 - 0.002, fy + mask_d - 0.004, fy + mask_d + shell_d, z0 + 0.002,
                      z0 + H - 0.002, m['shell'], bev=0.016, seg=3))
    shell_ob = p[-1]
    # tapered rear housing round the tube's neck
    y0 = fy + mask_d + shell_d - 0.01
    loops = [L.rect_loop_xz(W - 0.03, H - 0.03, y0, cx, zc, r=0.03, segs=4),
             L.rect_loop_xz(W - 0.07, H - 0.07, y0 + 0.05, cx, zc + 0.004, r=0.04, segs=4),
             L.rect_loop_xz(W * 0.62, H * 0.6, fy + depth - 0.018, cx, zc + 0.02, r=0.045, segs=4),
             L.rect_loop_xz(W * 0.6 - 0.012, H * 0.6 - 0.012, fy + depth, cx, zc + 0.02, r=0.04, segs=4)]
    p.append(L.loft(loops, m['rear'], sharp=50))
    # moulded vent slots on the sloping top of the housing and on the back plate
    ya, yb = y0 + 0.05, fy + depth - 0.018
    ta, tb = zc + 0.004 + (H - 0.07) / 2, zc + 0.02 + H * 0.3
    ang = math.degrees(math.atan2(tb - ta, yb - ya))
    for i in range(7):
        t = 0.15 + i * 0.11
        y = ya + (yb - ya) * t
        z = ta + (tb - ta) * t
        wv = (W - 0.07) + (W * 0.62 - (W - 0.07)) * t - 0.12
        sw = min(0.012, (yb - ya) * 0.11 * 0.6)
        p.append(L.box((wv, sw, 0.004), (cx, y, z + 0.0005), m['slot'], bev=0.0012, seg=1, rot=(ang, 0, 0)))
    bw, bh = W * 0.6 - 0.012, H * 0.6 - 0.012
    for i in range(6):
        z = zc + 0.02 + bh / 2 - 0.04 - i * 0.016
        p.append(L.box_mm(cx - bw / 2 + 0.05, cx + bw / 2 - 0.05, fy + depth - 0.001, fy + depth + 0.0015, z, z + 0.007,
                          m['slot'], bev=0.0))
    # rating label on the back
    p.append(L.box_mm(cx + 0.02, cx + 0.11, fy + depth, fy + depth + 0.0008, zc - 0.06, zc - 0.015, m['label'], bev=0.0))
    # a wedge under the housing down to the base, and four rubber feet
    def bottom(y):
        t = (y - (y0 + 0.05)) / ((fy + depth - 0.018) - (y0 + 0.05))
        return (zc + 0.004 - (H - 0.07) / 2) * (1 - t) + (zc + 0.02 - H * 0.3) * t
    yp0, yp1 = fy + mask_d + shell_d - 0.02, fy + depth - 0.07
    h0, h1 = bottom(yp0) - z0 + 0.01, bottom(yp1) - z0 + 0.01
    p.append(L.loft([L.rect_loop_xz(0.34, h0, yp0, cx, z0 + h0 / 2), L.rect_loop_xz(0.34, h1, yp1, cx, z0 + h1 / 2)],
                    m['rear'], sharp=30))
    for (fx, fyy) in ((-W / 2 + 0.05, fy + 0.04), (W / 2 - 0.05, fy + 0.04), (-0.13, fy + depth - 0.09),
                      (0.13, fy + depth - 0.09)):
        p.append(L.cylinder(0.016, feet_h, (cx + fx, fyy, z0 - feet_h / 2), mat=m['rubber'], segs=10, bev=0.002))
    # screen: slightly convex glass with rounded corners, set back in a dark inner bezel
    ys = fy + recess
    scr = screen_patch(sx, sz, 0.026, m['screen'], 0.016)
    L.place(scr, (scx, ys, scz), (90, 0, 0))
    p.append(scr)
    o2 = L.rounded_rect(hole_w - 0.002, hole_h - 0.002, hole_r - 0.001, 4)
    i2 = L.rounded_rect(sx + 0.003, sz + 0.003, 0.0275, 4)
    p.append(L.ring_prism(o2, i2, 0.0, recess - 0.002, m['mask'], bev=0.0015, seg=1, inner_z=(0.0, 0.004)))
    L.place(p[-1], (scx, ys, scz), (90, 0, 0))
    # controls in the column at the side of the screen
    hx1 = scx + hole_w / 2
    kx = (hx1 + cx + W / 2) / 2                   # middle of the control column
    colw = (cx + W / 2) - hx1
    top = z0 + H
    # power button + LED
    p.append(L.box_mm(kx - 0.02, kx + 0.012, fy - 0.006, fy + 0.002, top - 0.075, top - 0.055, m['button'],
                      bev=0.003, seg=2))
    p.append(L.cylinder(0.0032, 0.004, (kx + 0.024, fy - 0.0012, top - 0.065), rot=(90, 0, 0), mat=m['led'], segs=10,
                        bev=0.001))
    # two rotary knobs (volume, tuning): fluted skirt, cap, pointer line
    for k, z in enumerate((top - 0.13, top - 0.19)):
        p.append(L.cylinder(0.019, 0.006, (kx, fy - 0.003, z), rot=(90, 0, 0), mat=m['button'], segs=20, bev=0.0015))
        p.append(L.cylinder(0.0155, 0.016, (kx, fy - 0.012, z), rot=(90, 0, 0), mat=m['button'], segs=16, r2=0.0135,
                            bev=0.0025, bseg=2))
        p.append(L.box_mm(kx - 0.0012, kx + 0.0012, fy - 0.0205, fy - 0.0195, z + 0.003, z + 0.012, m['badge'], bev=0.0))
    # speaker grille: slots in the lower part of the column
    for i in range(11):
        z = z0 + 0.035 + i * 0.011
        p.append(L.box_mm(kx - colw * 0.32, kx + colw * 0.32, fy - 0.0008, fy + 0.002, z, z + 0.005, m['slot'],
                          bev=0.0))
    # a row of channel buttons under the screen, in a recessed strip
    by = z0 + (scz - hole_h / 2 - z0) * 0.45
    bx0 = scx + 0.02
    p.append(L.box_mm(bx0 - 0.006, bx0 + 0.166, fy - 0.0008, fy + 0.002, by - 0.011, by + 0.011, m['slot'], bev=0.001,
                      seg=1))
    for i in range(8):
        x = bx0 + i * 0.02
        p.append(L.box_mm(x, x + 0.016, fy - 0.005, fy + 0.001, by - 0.008, by + 0.008, m['button'], bev=0.0025, seg=2))
    # small generic badge under the left of the screen
    p.append(L.box_mm(scx - sx / 2 + 0.01, scx - sx / 2 + 0.07, fy - 0.0012, fy + 0.001, by - 0.006, by + 0.006,
                      m['badge'], bev=0.001, seg=1))
    def section(y):
        """half width and top of the rear housing at depth y"""
        t = max(0.0, min(1.0, (y - ya) / (yb - ya)))
        return ((W - 0.07) / 2 * (1 - t) + W * 0.31 * t, ta + (tb - ta) * t)
    return {'back_y': fy + depth, 'zc': zc, 'section': section, 'shell': shell_ob}
