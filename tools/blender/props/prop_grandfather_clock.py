"""
grandfather_clock - a dark walnut longcase clock (0.50 x 0.28 x 2.05 m): moulded plinth and
base with a fielded panel, waist moulding, a trunk with a glazed door (brass escutcheon,
hinges) through which the brass pendulum and the two brass weights on their chains show,
a hood with an arched dial aperture, turned columns with brass caps, a break-arch cornice
and three brass finials. Painted arched dial (house_art.py dial: Roman hours, minute track,
seconds dial, winding holes, rose spandrels, moon in the arch), blackened steel spade hands
at eight minutes to twelve.

Origin: floor, centre. Front faces -Y. The back is one flat plane (y = +0.135) to stand
against a wall.
Nodes: grandfather_clock, clock_pendulum. The pendulum's origin is its pivot (suspension)
at (0, 0.075, 1.625) Blender = glTF translation (0, 1.625, -0.075); it hangs straight
down (bob centre 0.965 below the pivot). Swing it left-right: rotate about its local
front-back axis (glTF Z; Blender Y), +-5 deg max (the bob clears the trunk sides).
Materials of note:
  clock_face   the painted dial, UV 0..1 across the arched dial (0.28 x 0.42 m), own
               texture (house_art.py dial), no AO; the hands are geometry in front of it
  clock_glass  hood and trunk door glass (alpha blend)
"""
import math

import bpy

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

YB = 0.135                       # back plane
TZ0, TZ1 = 0.46, 1.34            # trunk
HZ0 = TZ1 + 0.05                 # hood bottom (top of the trunk-to-hood moulding)
SH_Z = HZ0 + 0.37                # hood shoulders = springing of the hood arch
AR = 0.17                        # hood arch radius
DZ = HZ0 + 0.065                 # dial bottom
DIAL_Y = -0.095                  # dial plate (recess bottom)
DC = (0.0, DZ + 0.14)            # dial centre (x, z): chapter ring centre of the square part
PIV = (0.0, 0.075, DC[1] + 0.03)  # pendulum pivot (suspension, behind the dial)
BOB_Z = PIV[2] - 0.965


def cove(s0, s1, t0, t1, n=4):
    """concave quarter from (s0, t0) to (s1, t1) (centre of curvature outside the solid)"""
    pts = []
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        if s0 > s1:     # stepping in while rising
            pts.append((s1 + (s0 - s1) * (1 - math.sin(a)) ** 1, t0 + (t1 - t0) * (1 - math.cos(a))))
        else:           # stepping out while rising
            pts.append((s0 + (s1 - s0) * (1 - math.cos(a)), t0 + (t1 - t0) * math.sin(a)))
    return pts


def ovolo(s0, s1, t0, t1, n=4):
    """convex quarter from (s0, t0) to (s1, t1)"""
    pts = []
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        if s0 > s1:
            pts.append((s1 + (s0 - s1) * math.cos(a), t0 + (t1 - t0) * math.sin(a)))
        else:
            pts.append((s0 + (s1 - s0) * math.sin(a), t0 + (t1 - t0) * (1 - math.cos(a))))
    return pts


def join_pts(*segs):
    out = []
    for s in segs:
        for p in s:
            if not out or (abs(out[-1][0] - p[0]) > 1e-7 or abs(out[-1][1] - p[1]) > 1e-7):
                out.append(p)
    return out


def band_outline(hw, zs, r, d_in, d_out, n=16):
    """CCW (x, z) polygon of the band between the hood's top outline (flat shoulders at zs
    out to +-hw, semicircular arch of radius r centred at (0, zs)) offset by d_in and d_out"""
    def top(d):
        a0 = math.asin(max(-0.99, min(0.99, d / (r + d))))
        pts = [(hw + d, zs + d)]
        for k in range(n + 1):
            a = a0 + (math.pi - 2 * a0) * k / n
            pts.append(((r + d) * math.cos(a), zs + (r + d) * math.sin(a)))
        pts.append((-(hw + d), zs + d))
        return pts
    outer = top(d_out)
    inner = list(reversed(top(d_in)))
    return [(hw + d_out, zs + d_in)] + outer + [(-(hw + d_out), zs + d_in)] + inner


def finial(x, z, y, s, brass):
    """turned ball-and-spire finial standing at (x, y, z), scale s"""
    prof = [(0.0, 0.0), (0.019, 0.0), (0.019, 0.006), (0.010, 0.014), (0.016, 0.024), (0.019, 0.036),
            (0.015, 0.047), (0.006, 0.054), (0.007, 0.064), (0.0015, 0.095), (0.0, 0.100)]
    return L.lathe([(r * s, zz * s) for (r, zz) in prof], segs=8, mat=brass, loc=(x, y, z), sharp=50)


def hand(outline, y, thick, mat, angle_deg):
    """flat hand from an (x, z) outline pointing up (+Z) at the dial centre, rotated
    clockwise (seen from the front) by angle_deg"""
    a = math.radians(angle_deg)
    pts = [(DC[0] + px * math.cos(a) + pz * math.sin(a), DC[1] - px * math.sin(a) + pz * math.cos(a))
           for (px, pz) in outline]
    return L.prism_y(pts, y - thick, y, mat, bev=0.0, name='hand')


def build():
    walnut = LH.wood('clock_walnut', base='#2e1b0f', dark='#130904', light='#4f3220', rough=0.34, grain=0.65,
                     grime='#160c06', chip='#6b4a2e', chip_thresh=0.6, floor_h=0.12,
                     extra=[(LC.dust_mask(0.55, scale=6.0, nz0=0.6, nz1=0.95), '#857a6a'),
                            (LC.spot_mask((0.13, -0.075, 0.93), 0.10, amount=0.5), '#160c06')])
    interior = L.material('clock_interior', '#24160d', rough=0.7)
    L.wear(interior, mottle=0.15, mottle_scale=8.0, grime='#0d0805', cav_dist=0.05, cav_amt=0.5)
    brass = L.material('clock_brass', '#b58e48', rough=0.3, metal=1.0)
    L.wear(brass, mottle=0.4, mottle_scale=14.0, grime='#3c2e18', cav_dist=0.015, cav_amt=0.75, speckle=0.4,
           streak=0.15)
    steel = L.material('clock_hands', '#15130f', rough=0.38, metal=0.6)
    glass = LH.glass('clock_glass')
    face = LC.tex_material('clock_face', LH.art('dial', 'clock_dial.jpg'), rough=0.45)

    p = []

    def W(ob, axis='x'):
        LH.set_grain(ob, axis)
        p.append(ob)
        return ob

    # ------------------------------------------------------------- plinth + base
    W(L.box_mm(-0.25, 0.25, -0.14, 0.14, 0.0, 0.075, walnut, bev=0.004, seg=2))
    # plinth-to-base moulding (ovolo + fillet), around the base box
    prof = join_pts(ovolo(0.020, 0.004, 0.0, 0.018, 3), [(0.0, 0.022), (0.0, 0.026)])
    W(LH.hmould(prof, 0.23, -0.12, YB, 0.075, walnut))
    W(L.box_mm(-0.23, 0.23, -0.12, YB, 0.10, 0.40, walnut, bev=0.003, seg=1))
    # fielded front panel: moulded frame + raised field
    W(LH.frame_mould(0.30, 0.21, [(0.018, 0.0), (0.012, 0.006), (0.004, 0.004), (0.0, 0.0)], cz=0.25, y0=-0.12,
                     mat=walnut))
    fld = L.box_mm(-0.145, 0.145, -0.128, -0.118, 0.1485, 0.3515, walnut, bev=0.006, seg=2)
    W(fld)
    # base cap + waist cove up to the trunk
    W(L.box_mm(-0.238, 0.238, -0.128, YB, 0.40, 0.42, walnut, bev=0.006, seg=2))
    W(LH.hmould(join_pts([(0.045, 0.0)], cove(0.045, 0.0, 0.0, 0.040, 5)), 0.175, -0.065, YB, 0.42, walnut))

    # ------------------------------------------------------------- trunk (open box) + glazed door
    W(L.box_mm(-0.175, -0.157, -0.065, YB, TZ0 - 0.004, TZ1 + 0.06, walnut, bev=0.002, seg=1), 'z')
    W(L.box_mm(0.157, 0.175, -0.065, YB, TZ0 - 0.004, TZ1 + 0.06, walnut, bev=0.002, seg=1), 'z')
    p.append(L.lowres(L.box_mm(-0.157, 0.157, 0.115, YB, TZ0 - 0.004, TZ1 + 0.06, interior, bev=0.0), 0.6))
    p.append(L.box_mm(-0.157, 0.157, -0.065, 0.115, TZ0 - 0.004, TZ0 + 0.01, interior, bev=0.0))  # floor
    W(L.box_mm(-0.157, 0.157, -0.065, -0.050, TZ0, TZ0 + 0.04, walnut, bev=0.002, seg=1))       # bottom rail
    W(L.box_mm(-0.157, 0.157, -0.065, -0.050, TZ1 - 0.04, TZ1, walnut, bev=0.002, seg=1))       # top rail
    # door: frame of stiles and rails (proud 4 mm), glass, moulding round the glass
    DZ0, DZ1 = TZ0 + 0.045, TZ1 - 0.045
    GX, GZ0, GZ1 = 0.102, DZ0 + 0.06, DZ1 - 0.055
    dy0, dy1 = -0.069, -0.052
    W(L.box_mm(-0.152, -GX, dy0, dy1, DZ0, DZ1, walnut, bev=0.003, seg=1), 'z')
    W(L.box_mm(GX, 0.152, dy0, dy1, DZ0, DZ1, walnut, bev=0.003, seg=1), 'z')
    W(L.box_mm(-GX, GX, dy0, dy1, DZ0, GZ0, walnut, bev=0.003, seg=1))
    W(L.box_mm(-GX, GX, dy0, dy1, GZ1, DZ1, walnut, bev=0.003, seg=1))
    W(LH.frame_mould(2 * GX, GZ1 - GZ0, [(0.011, 0.0), (0.008, 0.0045), (0.003, 0.004), (0.0, 0.0)],
                     cz=(GZ0 + GZ1) / 2, y0=dy0, mat=walnut))
    gl = L.grid_plane(2 * GX, GZ1 - GZ0, 1, 1, mat=glass)
    L.place(gl, (0.0, dy0 + 0.006, (GZ0 + GZ1) / 2), (90, 0, 0))
    p.append(gl)
    # brass escutcheon with keyhole (right stile) and two hinges (left)
    esc = L.prism_y([(0.0, -0.016), (0.008, -0.008), (0.008, 0.012), (0.0, 0.018), (-0.008, 0.012),
                     (-0.008, -0.008)], dy0 - 0.0015, dy0, brass, bev=0.0006, seg=1)
    L.place(esc, (0.128, 0, 0.90))
    p.append(esc)
    p.append(L.box_mm(0.1275, 0.1285, dy0 - 0.0018, dy0 - 0.0014, 0.892, 0.906, steel, bev=0.0))
    for zc in (DZ0 + 0.09, DZ1 - 0.09):
        p.append(L.cylinder(0.0035, 0.045, (-0.1535, dy0 + 0.004, zc), mat=brass, segs=8))

    # ------------------------------------------------------------- trunk-to-hood moulding + hood
    prof = join_pts([(0.0, -0.002)], cove(0.0, 0.048, 0.0, 0.040, 5), [(0.060, 0.044), (0.060, 0.050)])
    W(LH.hmould(prof, 0.175, -0.065, YB, TZ1, walnut))
    HW, HYF = 0.235, -0.125
    out = LH.arch_outline(2 * HW, SH_Z, AR, n=14, z0=HZ0)
    hood = L.prism_y(out, HYF, YB, walnut, bev=0.0, name='hood')
    # dial aperture (recess down to the dial plate)
    AP_W, AP_R, AP_Z0, AP_ZS = 0.27, 0.135, DZ + 0.01, DZ + 0.28
    ap = LH.arch_outline(AP_W, AP_ZS, AP_R, n=18, z0=AP_Z0)
    cut = L.prism_y(ap, HYF - 0.02, DIAL_Y, None, bev=0.0, name='ap_cut')
    LH.boolean_cut(hood, cut)
    bpy.data.objects.remove(cut, do_unlink=True)
    L.bevel(hood, 0.004, 1, angle=40)
    W(hood)
    # bead round the aperture
    ap_path = [(x, HYF, z) for (x, z) in LH.arch_outline(AP_W, AP_ZS, AP_R, n=18, z0=AP_Z0)]
    bead = [(0.011, 0.0), (0.009, 0.0025), (0.005, 0.004), (0.001, 0.003), (-0.002, 0.0)]
    W(LH.profile_sweep(ap_path, bead, n=(0, -1, 0), closed=True, mat=walnut, name='bead'))
    # hood glass + dial + hands
    gl = LH.ngon_plate(ap, HYF + 0.010, glass, name='hood_glass')
    p.append(gl)
    dial = LH.ngon_plate(LH.arch_outline(0.28, DZ + 0.28, 0.14, n=24, z0=DZ), DIAL_Y, face, name='dial')
    me = dial.data
    uvl = me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = ((co.x + 0.14) / 0.28, (co.z - DZ) / 0.42)
    p.append(dial)
    hour = [(-0.0035, -0.022), (0.0035, -0.022), (0.002, 0.040), (0.010, 0.052), (0.007, 0.062), (0.0015, 0.066),
            (0.0006, 0.080), (-0.0006, 0.080), (-0.0015, 0.066), (-0.007, 0.062), (-0.010, 0.052), (-0.002, 0.040)]
    minute = [(-0.003, -0.028), (0.003, -0.028), (0.0016, 0.040), (0.0045, 0.050), (0.0012, 0.060),
              (0.0005, 0.112), (-0.0005, 0.112), (-0.0012, 0.060), (-0.0045, 0.050), (-0.0016, 0.040)]
    hh, mm = 11, 52
    p.append(hand(hour, DIAL_Y - 0.0015, 0.0012, steel, (hh + mm / 60) * 30))
    p.append(hand(minute, DIAL_Y - 0.0032, 0.0012, steel, mm * 6))
    p.append(L.cylinder(0.0045, 0.006, (DC[0], DIAL_Y - 0.004, DC[1]), rot=(90, 0, 0), mat=brass, segs=10))
    sec = [(-0.0007, -0.004), (0.0007, -0.004), (0.0003, 0.016), (-0.0003, 0.016)]
    sh_ = L.prism_y([(DC[0] + x, DC[1] + 0.047 + z) for (x, z) in sec], DIAL_Y - 0.0012, DIAL_Y - 0.0004, steel)
    p.append(sh_)
    # cornice: two stepped bands over the shoulders and the arch, projecting at the front
    band = L.prism_y(band_outline(HW, SH_Z, AR, -0.022, 0.016, n=14), HYF - 0.016, YB - 0.002, walnut, bev=0.005,
                     seg=1)
    W(band)
    # columns at the front corners (walnut shafts, brass bases and capitals)
    for sx in (-1, 1):
        x, y = sx * 0.212, HYF - 0.007
        z0, z1 = HZ0 + 0.012, SH_Z - 0.012
        prof = [(0.0, z0), (0.019, z0), (0.019, z0 + 0.012), (0.014, z0 + 0.018), (0.016, z0 + 0.024),
                (0.0, z0 + 0.024)]
        p.append(L.lathe(prof, segs=12, mat=brass, loc=(x, y, 0), sharp=50))
        shaft = [(0.0, z0 + 0.024), (0.0125, z0 + 0.024), (0.0115, (z0 + z1) / 2), (0.0105, z1 - 0.026),
                 (0.0, z1 - 0.026)]
        W(L.lathe(shaft, segs=12, mat=walnut, loc=(x, y, 0), sharp=50), 'z')
        prof = [(0.0, z1 - 0.026), (0.015, z1 - 0.026), (0.013, z1 - 0.018), (0.019, z1 - 0.010), (0.019, z1),
                (0.0, z1)]
        p.append(L.lathe(prof, segs=12, mat=brass, loc=(x, y, 0), sharp=50))
    # finials: plinth blocks on the shoulders and on the arch top
    for sx in (-1, 1):
        zt = SH_Z + 0.016
        W(L.box_mm(sx * 0.212 - 0.02, sx * 0.212 + 0.02, -0.06, -0.02, zt - 0.004, zt + 0.026, walnut, bev=0.003,
                   seg=1))
        p.append(finial(sx * 0.212, zt + 0.026, -0.04, 0.85, brass))
    zt = SH_Z + AR + 0.016
    W(L.box_mm(-0.022, 0.022, -0.062, -0.018, zt - 0.008, zt + 0.018, walnut, bev=0.003, seg=1))
    p.append(finial(0.0, zt + 0.018, -0.04, (2.05 - zt - 0.018) / 0.1, brass))     # top at 2.05

    # ------------------------------------------------------------- weights on chains (in the trunk)
    for (x, zb) in ((-0.075, 0.98), (0.075, 0.86)):
        prof = [(0.0, zb), (0.022, zb), (0.031, zb + 0.008), (0.032, zb + 0.016), (0.032, zb + 0.184),
                (0.030, zb + 0.192), (0.022, zb + 0.20), (0.0, zb + 0.20)]
        p.append(L.lathe(prof, segs=12, mat=brass, loc=(x, 0.005, 0), sharp=40))
        # hook + pulley
        p.append(L.rod((x, 0.005, zb + 0.20), (x, 0.005, zb + 0.235), 0.0025, brass, segs=6))
        p.append(L.cylinder(0.016, 0.006, (x, 0.005, zb + 0.245), rot=(0, 90, 0), mat=brass, segs=12))
        for dx in (-0.015, 0.015):
            p.append(L.rod((x + dx, 0.005, zb + 0.245), (x + dx, 0.005, HZ0 + 0.004), 0.0018, brass, segs=4))
    clock = L.join(p, 'grandfather_clock')

    # ------------------------------------------------------------- pendulum (own node)
    q = []
    px, py, pz = PIV
    q.append(L.box_mm(-0.009, 0.009, py - 0.004, py + 0.004, pz - 0.02, pz + 0.004, brass, bev=0.001, seg=1))
    q.append(L.box_mm(-0.0045, 0.0045, py - 0.0015, py + 0.0015, BOB_Z, pz - 0.02, brass, bev=0.0006, seg=1))
    bob = [(0.0, -0.009), (0.030, -0.0075), (0.055, -0.004), (0.065, 0.0), (0.055, 0.004), (0.030, 0.0075),
           (0.0, 0.009)]
    b = L.lathe([(r, z) for (r, z) in bob], segs=18, mat=brass, sharp=60)
    L.place(b, (0.0, py, BOB_Z), (90, 0, 0))
    q.append(b)
    q.append(L.cylinder(0.0022, 0.05, (0.0, py, BOB_Z - 0.085), mat=brass, segs=6))
    q.append(L.cylinder(0.006, 0.010, (0.0, py, BOB_Z - 0.098), mat=brass, segs=8))
    pend = L.join(q, 'clock_pendulum', origin=PIV)
    return {
        'objects': [clock, pend],
        'keep_uv': ('clock_face',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -28, 'el': 10},
                              {'az': -15, 'el': 4, 'zoom': 3.2, 'target': (0.0, -0.1, 1.68)},
                              {'az': -20, 'el': 8, 'zoom': 2.2, 'target': (0.0, -0.05, 0.95),
                               'pose': {'clock_pendulum': ('Y', 5)}}]},
    }
