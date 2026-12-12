"""
rope_spool - plywood cable reel (0.45 m flanges, 0.35 m tall) lying on its side
(axis vertical) wound with red 10 mm polypropylene rope; the free end runs off the
front, drops to the floor and trails 0.6 m forward.

Origin: floor contact, centre of the reel. Front faces -Y.
Rope end on the floor (where the game's rope continues): Blender (0.30, -0.86, 0.005)
= glTF (0.30, 0.005, 0.86), heading +Z (glTF).
"""
import math

import props_lib as L

RF = 0.225          # flange radius
TF = 0.018          # flange thickness
HT = 0.35           # overall height
RW = 0.170          # wound rope outer radius
RD = 0.010          # rope diameter


def build():
    wood = L.material('spool_wood', '#b48c5c', rough=0.75)
    rope_w = L.material('rope_wound', '#a3171b', rough=0.72)
    rope = L.material('rope', '#a3171b', rough=0.72)
    steel = L.material('spool_bolt', '#8d8a82', rough=0.45, metal=0.9)
    dark = L.material('spool_hole', '#2a2219', rough=0.9)

    # wood: veneer grain on the flange faces, ply stripes on the rims
    nb = L.NB(wood)
    pos = nb.geom('Position')
    nrm = nb.xyz(nb.geom('Normal'))
    v = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
    nb._in(v.inputs[0], pos)
    nb._in(v.inputs[1], (1.0, 9.0, 1.0))
    grain = nb.wave(v.outputs[0], scale=4.0, distort=6.0, detail=4.0, direction='Y', profile='SIN')
    g2 = nb.noise(pos, scale=30.0, detail=4.0)
    face_col = nb.mix(nb.remap(grain, 0.2, 0.9), '#bd9566', '#9c7446')
    face_col = nb.mix(nb.mul(nb.remap(g2, 0.35, 0.65), 0.35), face_col, '#7f5c36')
    x, y, z = nb.xyz(pos)
    ply = nb.math('SINE', nb.mul(z, 2 * math.pi / 0.0036))
    rim_col = nb.mix(nb.remap(ply, 0.2, 0.9), '#c9a678', '#6b4b2c')
    top = nb.remap(nb.math('ABSOLUTE', nrm[2]), 0.6, 0.8)
    col = nb.mix(top, rim_col, face_col)
    # dirt: darker toward the floor and on the rims, scuffs
    cav = nb.remap(nb.cavity(0.04), 0.1, 0.6)
    col = nb.mix(nb.mul(cav, 0.5), col, '#3e2d1c')
    dz = nb.remap(z, 0.0, 0.06, 0.45, 0.0)
    col = nb.mix(nb.mul(dz, nb.remap(nb.noise(pos, scale=8.0), 0.3, 0.7, 0.4, 1.0)), col, '#4a3a28')
    st = nb.remap(nb.noise(pos, scale=5.0, detail=6.0, rough=0.7), 0.62, 0.75)
    col = nb.mix(nb.mul(st, 0.4), col, '#5a4129')
    L.set_base_color(wood, col)

    # rope winding: helical turns (pitch = rope diameter) with 3-strand twist
    nb = L.NB(rope_w)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    th = nb.math('ARCTAN2', y, x)
    turns = nb.sub(nb.mul(z, 1.0 / RD), nb.mul(th, 1.0 / (2 * math.pi)))
    groove = nb.remap(nb.math('COSINE', nb.mul(turns, 2 * math.pi)), 0.2, 1.0, 0.0, 1.0)
    strand = nb.math('SINE', nb.mul(nb.add(nb.mul(th, RW / RD), nb.mul(z, 1.0 / RD)), 2 * math.pi * 1.6))
    col = nb.mix(nb.mul(nb.remap(strand, 0.3, 1.0), 0.35), '#a8191d', '#5e0b0e')
    col = nb.mix(nb.mul(groove, 0.75), col, '#2e0507')
    dirt = nb.remap(nb.noise(pos, scale=6.0, detail=5.0), 0.55, 0.75, 0.0, 0.35)
    col = nb.mix(dirt, col, '#4a2a22')
    L.set_base_color(rope_w, col)
    L.wear(steel, mottle=0.2, mottle_scale=40.0, grime='#4a3c2c', cav_amt=0.4, speckle=0.5)

    p = []
    # flanges with a central arbor hole (lathe, CCW cross-section)
    ra = 0.027
    for z0 in (0.0, HT - TF):
        prof = [(ra, z0), (RF - 0.004, z0), (RF, z0 + 0.004), (RF, z0 + TF - 0.004), (RF - 0.004, z0 + TF),
                (ra, z0 + TF), (ra, z0)]
        p.append(L.lathe(prof, segs=48, mat=wood, sharp=30))
    # dark arbor hole lining + drum
    p.append(L.lathe([(ra, HT), (ra, 0.0)], segs=20, mat=dark, sharp=30))      # faces the axis
    # wound rope: slightly convex body between the flanges
    prof = []
    n = 12
    for i in range(n + 1):
        t = i / n
        zz = TF + t * (HT - 2 * TF)
        prof.append((RW + 0.006 * math.sin(math.pi * t) - 0.003 * (t in (0, 1)), zz))
    prof = [(0.09, TF)] + prof + [(0.09, HT - TF)]
    p.append(L.lathe(prof, segs=48, mat=rope_w, sharp=60))
    # tie rods with washers + nuts on the top flange
    for k in range(4):
        a = math.radians(45 + 90 * k)
        cx, cy = 0.125 * math.cos(a), 0.125 * math.sin(a)
        p.append(L.cylinder(0.018, 0.003, (cx, cy, HT + 0.0015), mat=steel, segs=14))
        p.append(L.cylinder(0.012, 0.010, (cx, cy, HT + 0.008), mat=steel, segs=6, bev=0.0015))
        p.append(L.cylinder(0.0055, 0.012, (cx, cy, HT + 0.019), mat=steel, segs=8))
    # free end: leaves the winding tangentially at the front, drops to the floor, trails forward
    zr = 0.245
    a0 = math.radians(-60)
    pts = [(RW * math.cos(a0 - 0.5), RW * math.sin(a0 - 0.5), zr + 0.003),
           (RW * math.cos(a0 - 0.25) + 0.001, RW * math.sin(a0 - 0.25), zr + 0.003),
           (RW * math.cos(a0) + 0.004, RW * math.sin(a0), zr),
           (0.115, -0.215, zr - 0.03), (0.15, -0.28, 0.12), (0.175, -0.33, 0.03), (0.19, -0.37, 0.006),
           (0.22, -0.47, 0.005), (0.26, -0.62, 0.005), (0.285, -0.75, 0.005), (0.30, -0.86, 0.005)]
    p.append(L.sweep(pts, RD / 2, sides=8, mat=rope, fillet=0.04, fillet_segs=3, sharp=70))
    ob = L.join(p, 'rope_spool')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.1,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -25, 'el': 28}, {'az': -10, 'el': 60, 'zoom': 1.4}]},
    }
