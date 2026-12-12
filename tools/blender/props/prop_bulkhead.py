"""
bulkhead - caged oval wall bulkhead for a concrete fire stair (1980s-90s industrial).

Painted cast-aluminium oval base 0.30 x 0.16 m with a stepped bezel ring, a frosted
polycarbonate dome (material "lens": UV 0..1 across the dome, no AO; the game drives
its emission), a wire guard over the dome (perimeter ring, five transverse bars and a
longitudinal wire) clamped by two hex screws at the ends of the long axis, and a short
20 mm galvanised conduit entering the boss on top and turning into the wall 0.25 m
above the centre.

Origin: wall surface (y = 0) at the fixture centre. The fixture sticks out along -Y
(glTF +Z); the light comes out of the front. Depth 0.10 m (guard).
"""
import math

import bmesh

import props_lib as L

N = 32               # points around the oval
SE = 2.4             # superellipse exponent of the oval (2 = ellipse)
Y_LIP = -0.0445      # bezel front face
DA, DB = 0.121, 0.051     # dome opening semi-axes
DH = 0.046           # dome height (apex at y = -0.0905)
CC = 0.007           # guard clearance over the dome
RW = 0.0022          # guard bar radius
RR = 0.0027          # guard ring radius
CY = -0.019          # conduit axis (distance from the wall)


def oval(a, b, n=N):
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        out.append((a * math.copysign(abs(c) ** (2 / SE), c), b * math.copysign(abs(s) ** (2 / SE), s)))
    return out


def loop(a, b, y, n=N):
    """oval in the XZ plane at depth y, CCW seen from the front (-Y)"""
    return [(x, y, z) for (x, z) in oval(a, b, n)]


def cap_pt(x, z, a, b, h, y0):
    """point on the superellipsoid cap (opening a x b at y0, apex h in front of it)"""
    rho = min(1.0, ((abs(x) / a) ** SE + (abs(z) / b) ** SE) ** (1 / SE))
    return (x, y0 - h * math.sqrt(max(0.0, 1 - rho * rho)), z)


def dome(a, b, h, y0, mat, rings=7, name='dome'):
    """open cap, rim at y0, apex at y0 - h; faces wound to face the front (-Y)"""
    bm = bmesh.new()
    loops = []
    for i in range(rings):
        t = (math.pi / 2) * i / rings
        loops.append([bm.verts.new(p) for p in loop(a * math.cos(t), b * math.cos(t), y0 - h * math.sin(t))])
    pole = bm.verts.new((0.0, y0 - h, 0.0))
    for i in range(rings - 1):
        A, B = loops[i], loops[i + 1]
        for k in range(N):
            k1 = (k + 1) % N
            bm.faces.new((A[k], A[k1], B[k1], B[k]))
    A = loops[-1]
    for k in range(N):
        bm.faces.new((A[k], A[(k + 1) % N], pole))
    ob = L.obj_from_bm(name, bm, mat)
    L.smooth(ob, 70)
    return ob


def build():
    paint = L.material('bulkhead_paint', '#4a4e48', rough=0.55)
    steel = L.material('bulkhead_steel', '#9a9c97', rough=0.42, metal=0.85)
    lens = L.material('lens', '#e4e0d4', rough=0.35)
    L.wear(paint, mottle=0.12, mottle_scale=9.0, grime='#2c2b27', cav_dist=0.02, cav_amt=0.55, chip='#a4a59f',
           chip_edge=0.0025, chip_amt=0.9, chip_scale=45.0, chip_thresh=0.6, speckle=0.35, streak=0.15)
    L.wear(steel, mottle=0.22, mottle_scale=30.0, grime='#4a4741', cav_dist=0.02, cav_amt=0.4, speckle=0.3,
           streak=0.2)

    p = []
    # ------------------------------------------------------------- cast base + bezel (one closed loft)
    prof = [(0.1500, 0.0800, 0.0000),      # against the wall
            (0.1500, 0.0800, -0.0040),     # flange
            (0.1465, 0.0765, -0.0075),     # chamfer
            (0.1415, 0.0715, -0.0290),     # sloped side
            (0.1385, 0.0685, -0.0330),     # shoulder
            (0.1360, 0.0660, -0.0335),     # step in to the bezel ring
            (0.1360, 0.0660, -0.0410),     # bezel side
            (0.1330, 0.0630, -0.0445),     # bezel front (rounded)
            (0.1225, 0.0525, -0.0445)]     # inner lip around the dome
    p.append(L.loft([loop(a, b, y) for (a, b, y) in prof], paint, sharp=40, name='base'))
    # ------------------------------------------------------------- frosted dome (lens)
    p.append(dome(DA, DB, DH, Y_LIP + 0.0005, lens, rings=7, name='lens'))
    # ------------------------------------------------------------- wire guard: perimeter ring on the bezel,
    # transverse bars + one longitudinal wire following the dome at a constant clearance
    ga, gb, gh = DA + CC, DB + CC, DH + CC
    p.append(L.sweep([(x, Y_LIP - RR, z) for (x, z) in oval(ga, gb, 40)], RR, sides=6, closed=True, mat=paint,
                     name='guard_ring'))
    for x0 in (-0.088, -0.044, 0.0, 0.044, 0.088):
        zmax = gb * max(0.0, 1 - (abs(x0) / ga) ** SE) ** (1 / SE)
        pts = [cap_pt(x0, zmax * math.sin(-math.pi / 2 + math.pi * i / 10), ga, gb, gh, Y_LIP) for i in range(11)]
        p.append(L.sweep(pts, RW, sides=5, mat=paint, name='guard_bar'))
    pts = [cap_pt(ga * math.sin(-math.pi / 2 + math.pi * i / 16), 0.0, ga, gb, gh, Y_LIP) for i in range(17)]
    p.append(L.sweep(pts, RW, sides=5, mat=paint, name='guard_spine'))
    # clamp plates + hex screws at both ends of the long axis
    for s in (-1, 1):
        x = s * ga
        p.append(L.box((0.012, 0.0016, 0.012), (x, Y_LIP - 2 * RR - 0.0008, 0.0), paint, bev=0.0005, seg=1))
        p.append(L.cylinder(0.0062, 0.0008, (x, Y_LIP - 2 * RR - 0.0020, 0.0), rot=(90, 0, 0), mat=steel, segs=12))
        p.append(L.cylinder(0.0046, 0.0032, (x, Y_LIP - 2 * RR - 0.0040, 0.0), rot=(90, 0, 0), mat=steel, segs=6,
                            bev=0.0006))
    # ------------------------------------------------------------- conduit: boss on top, lock nut, 20 mm EMT
    # rising 16 cm and turning into the wall, wall collar
    p.append(L.cylinder(0.0135, 0.026, (0.0, CY, 0.077), mat=paint, segs=14, bev=0.0015))
    p.append(L.cylinder(0.0158, 0.006, (0.0, CY, 0.093), mat=steel, segs=6, bev=0.0008))
    zt = 0.255
    rb = -CY                                     # bend radius: the bend ends right at the wall
    bend = [(0.0, -rb * math.cos(a), zt - rb + rb * math.sin(a)) for a in
            (math.radians(90.0 * i / 5) for i in range(6))]
    p.append(L.sweep([(0.0, CY, 0.094)] + bend + [(0.0, 0.004, zt)], 0.0105, sides=10, mat=steel, name='conduit'))
    p.append(L.cylinder(0.0165, 0.004, (0.0, -0.002, zt), rot=(90, 0, 0), mat=steel, segs=14, bev=0.001))
    ob = L.join(p, 'bulkhead')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'wall',
        'ao_dist': 0.04,
        'ao_size': 512,
        'albedo_size': 512,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 12},
                              {'az': 25, 'el': -20, 'zoom': 1.0},
                              {'az': -15, 'el': -10, 'emit': {'lens': ('#fff0d4', 5.0)}}]},
    }
