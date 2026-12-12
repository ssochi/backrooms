"""
Tape 1, A3 (docs/DESIGN_V2.md §3 A3): the house.

Through the split at the end of the yellow rooms: a crawl between two
panelled walls, then yellow again, but somebody has been furnishing it. A
lamp in one room, a rug and an armchair facing a corner in the next, a
television, a clock on the wall. A brown door with a keyhole (a pale hall
behind it, little stairs going up) and in front of it a hole in the floor
with water somewhere at the bottom. Past it a doorway into a space that is
trying to be a house: beige rooms, round lights mostly off, a split level
with a white banister, shelves of books with nothing in them, a grandfather
clock that keeps time. Something was dragged up there. At the end of the
upper hall, the room it sleeps in.

Down the hole: a white-tiled pool hall, green water, a ladder up out of it
into a service passage.

Levels (the move/sight rasters are 2D, so nothing sits above anything else):
    crawl, yellow rooms, household   y = 0     (the split level and the upper hall +0.6)
    the back hall (keyhole only)     y = 0     x 26.25-28.65, z 22.9-31.2
    pool hall                        y = -3.0  x 4.8-28.8, z 33.6-50.4 (water -3.15)
    service passage                  y = +0.9  x 30.0-42.0, z 41.55-42.45

The crawl's first metres are the gallery's crawl (connector 'gallery_house'):
gallery (2.4, 3.0, 47.4) is (6.0, 0.0, 4.2) here.

    python3 tools/zones/house.py
    blender -b -P tools/blender/build_zone.py -- house
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, WATER, PIT, NOSPAWN  # noqa: E402
from rooms import Rooms  # noqa: E402

SEED = int(os.environ.get('SEED', 4417))
rng = random.Random(SEED)

W, D = 57.6, 57.6
T = 0.15
Y_CEIL = 2.75          # yellow rooms, crawl, front hall
H_CEIL = 3.5           # the household's tall rooms
UPL = 0.6              # the split level / upper hall
POOL = -3.0            # pool deck
P_CEIL = 1.2
WATER_Y = -3.15
BASIN_Y = -4.2
PASS_Y = 0.9           # service passage floor
PASS_CEIL = 3.0

# the crawl (same metres as the gallery's, then on round a corner)
CRAWL_A = (4.2, 3.6, 5.9, 4.8)
CRAWL_B = (4.2, 4.8, 5.4, 7.1)
# yellow rooms lattice
RX0, RZ0 = 2.4, 7.2
# the household
HF = (31.2, 14.4, 36.0, 21.6)          # front hall
HL = (36.0, 7.2, 48.0, 24.0)           # living room (tall)
PLAT_X = 44.4                          # the split level's edge
STEPS = (43.2, 14.4, 44.4, 16.8)
HU = (48.0, 7.2, 55.2, 9.6)            # upper hall, east
HU2 = (52.8, 9.6, 55.2, 14.4)          # upper hall, south
NEST = (48.0, 14.4, 55.2, 24.0)
HU_DOOR = (7.8, 9.0)                   # z, in the living room's east wall (on the split level)
NEST_DOOR = (53.4, 54.6)               # x, in the nest's north wall
F5_DOOR = (17.4, 18.6)                 # z, the doorway from the yellow into the front hall (x 31.2)
HF_OPEN = (15.6, 20.4)                 # z, front hall into the living room (x 36.0)
# the brown door and the hole in front of it
KEY_DOOR = (27.0, 27.9)                # x, in the south wall of the last yellow room (z 22.8)
HOLE = (26.7, 20.7, 28.2, 21.9)
HB = (26.25, 22.9, 28.65, 31.2)        # the pale hall behind it
# the pool
HALL = (4.8, 33.6, 28.8, 50.4)
BASIN = (9.6, 37.2, 24.0, 46.8)
POOL_STEPS = (9.6, 39.6, 11.4, 44.4)
LADDER_X = (20.4, 21.6)
LAND = (19.8, 42.0)
CEIL_HOLE = (19.2, 41.4, 20.4, 42.6)
ALCOVE = (28.8, 41.4, 30.0, 42.6)
PASSAGE = (30.0, 41.55, 42.0, 42.45)


def surfaces(z):
    # crawl
    z.surface('panel', bake=(104, 72, 46), tier='wall', kit='panel')
    z.surface('carpet_b', bake=(98, 76, 56), tier='floor', kit='carpet_brown')
    z.surface('ceil_b', bake=(196, 188, 168), tier='ceiling', kit='ceiling_plain')
    z.surface('plenum', bake=(30, 28, 26), tier='ceiling', kit='paint')
    # the yellow rooms (the gallery's last sector's paper and carpet)
    z.surface('wall_stripe', bake=(196, 178, 104), tier='wall', kit='wall_stripe')
    z.surface('carpet_long', bake=(150, 130, 84), tier='floor', kit='carpet_long')
    z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')
    z.surface('rug_r', bake=(112, 52, 40), tier='detail', kit='paint')
    z.surface('mat_b', bake=(70, 52, 38), tier='detail', kit='paint')
    # the household
    z.surface('wall_beige', bake=(214, 196, 166), tier='wall', kit='wall_beige')
    z.surface('carpet_beige', bake=(176, 156, 120), tier='floor', kit='carpet_beige')
    z.surface('oak', bake=(168, 124, 82), tier='floor', kit='oak')
    z.surface('oak_z', bake=(168, 124, 82), tier='floor', kit='oak_z')
    z.surface('ceil_h', bake=(226, 222, 212), tier='ceiling', kit='plaster')
    z.surface('trim_w', bake=(226, 224, 216), tier='detail', kit='paint')
    z.surface('riser', bake=(214, 210, 200), tier='detail', kit='paint')
    z.surface('stair_wood', bake=(120, 82, 52), tier='floor', kit='oak')
    z.surface('runner', bake=(120, 64, 48), tier='detail', kit='runner')
    z.surface('doormat', bake=(70, 52, 38), tier='detail', kit='doormat')
    z.surface('wall_pale', bake=(222, 220, 206), tier='wall', kit='wall_pale')
    # the pool
    z.surface('pool_tile', bake=(206, 214, 212), tier='wall', kit='pool_tile')
    z.surface('pool_wall', bake=(170, 196, 186), tier='wall', kit='pool_wall')
    z.surface('deck', bake=(196, 202, 198), tier='floor', kit='deck_tile')
    z.surface('pool_floor', bake=(120, 150, 128), tier='floor', kit='pool_floor')
    z.surface('coping', bake=(176, 180, 174), tier='detail', kit='deck_tile')
    z.surface('ceil_p', bake=(220, 224, 222), tier='ceiling', kit='plaster')
    z.surface('steel', bake=(150, 152, 150), tier='detail', kit='paint')


# --------------------------------------------------------------------------- helpers
def ext(a, b, by=T / 2):
    """extend a segment by `by` at both ends (closes outside corners)"""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    return (ax - dx * by, az - dz * by), (bx + dx * by, bz + dz * by)


def wall(z, a, b, mat, mat_b=None, y0=0.0, y1=None, openings=None, thick=T, extend=True, **kw):
    """a wall a->b (mat on the left of a->b, i.e. +x for a wall running +z);
    openings: (offset from a, width[, head])"""
    if extend:
        a, b = ext(a, b, thick / 2)
    if openings:
        off = thick / 2 if extend else 0.0
        ops = [(o[0] + off,) + tuple(o[1:]) for o in openings]
        z.wall_with_openings(a[0], a[1], b[0], b[1], ops, mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1, **kw)
    else:
        z.wall(a[0], a[1], b[0], b[1], mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1, **kw)


def casing(z, axis, line, a, b, head, base, nrm, thick, mat='trim_w'):
    """a door casing on one face of a wall (7 cm boards, 2 cm proud)"""
    w, p = 0.07, 0.02
    s = thick / 2
    if axis == 'v':
        x = line + nrm * s
        x0, x1 = sorted((x, x + nrm * p))
        z.box(x0, base, a - w, x1, base + head + w, a, mat, faces='nsewt', tier='detail', raster=False)
        z.box(x0, base, b, x1, base + head + w, b + w, mat, faces='nsewt', tier='detail', raster=False)
        z.box(x0, base + head, a, x1, base + head + w, b, mat, faces='nsewtb', tier='detail', raster=False)
    else:
        zz = line + nrm * s
        z0, z1 = sorted((zz, zz + nrm * p))
        z.box(a - w, base, z0, a, base + head + w, z1, mat, faces='nsewt', tier='detail', raster=False)
        z.box(b, base, z0, b + w, base + head + w, z1, mat, faces='nsewt', tier='detail', raster=False)
        z.box(a, base + head, z0, b, base + head + w, z1, mat, faces='nsewtb', tier='detail', raster=False)


def skirting(z, axis, line, a, b, nrm, base, mat='trim_w', h=0.1, gaps=()):
    """a skirting board along a wall face (axis 'v': wall at x=line, running
    in z from a to b; nrm: which side the room is)"""
    segs = [(a, b)]
    for (g0, g1) in gaps:
        nxt = []
        for (s0, s1) in segs:
            if g1 <= s0 or g0 >= s1:
                nxt.append((s0, s1))
                continue
            if g0 > s0:
                nxt.append((s0, g0))
            if g1 < s1:
                nxt.append((g1, s1))
        segs = nxt
    for (s0, s1) in segs:
        if s1 - s0 < 0.05:
            continue
        if axis == 'v':
            x0, x1 = sorted((line, line + nrm * 0.015))
            z.box(x0, base, s0, x1, base + h, s1, mat, faces='nsewt', tier='detail', raster=False)
        else:
            z0, z1 = sorted((line, line + nrm * 0.015))
            z.box(s0, base, z0, s1, base + h, z1, mat, faces='nsewt', tier='detail', raster=False)


def overlay(z, axis, line, a, b, y0, y1, mat, nrm, openings=()):
    """a skin of another material on one face of an existing wall (the far
    side of a wall the room lattice built in its own paper); openings:
    (a, b, head) along the wall"""
    segs = [(a, b, y0, y1)]
    for (o0, o1, head) in openings:
        nxt = []
        for (s0, s1, q0, q1) in segs:
            if o1 <= s0 or o0 >= s1:
                nxt.append((s0, s1, q0, q1))
                continue
            if o0 > s0:
                nxt.append((s0, o0, q0, q1))
            if o1 < s1:
                nxt.append((o1, s1, q0, q1))
            if head < q1:
                nxt.append((max(o0, s0), min(o1, s1), head, q1))
        segs = nxt
    for (s0, s1, q0, q1) in segs:
        if axis == 'v':
            if nrm > 0:
                z.vquad(line, s1, line, s0, q0, q1, mat, (1, 0))
            else:
                z.vquad(line, s0, line, s1, q0, q1, mat, (-1, 0))
        else:
            if nrm > 0:
                z.vquad(s0, line, s1, line, q0, q1, mat, (0, 1))
            else:
                z.vquad(s1, line, s0, line, q0, q1, mat, (0, -1))


def prop(z, model, x, y, zz, yaw, fp=None, flags=SOLID, **kw):
    return z.prop(model, (x, y, zz), yaw=yaw, footprint=fp, flags=flags if fp else 0, sight=False, **kw)


def face(dx, dz):
    """three.js yaw so that a model's front (+z) faces (dx, dz)"""
    return math.atan2(dx, dz)


# --------------------------------------------------------------------------- the crawl
def crawl(z, feats):
    z.vbase = 0.0
    ax0, az0, ax1, az1 = CRAWL_A
    bx0, bz0, bx1, bz1 = CRAWL_B
    z.floor(ax0, az0, ax1, az1, y=0.0, mat='carpet_b')
    z.floor(bx0, bz0, bx1, RZ0, y=0.0, mat='carpet_b')      # (on under F1's doorway, to F1's own floor)
    z.ceiling(ax0, az0, ax1, az1, y=Y_CEIL, mat='ceil_b')
    z.ceiling(bx0, bz0, bx1, bz1, y=Y_CEIL, mat='ceil_b')
    # panelling on both sides of a gap between two houses
    z.vquad(ax1, az0, ax0, az0, 0.0, Y_CEIL, 'panel', (0, 1))               # north (faces south)
    z.vquad(ax0, az0, ax0, bz1, 0.0, Y_CEIL, 'panel', (1, 0))               # west, both legs
    z.vquad(ax1, az1, ax1, az0, 0.0, Y_CEIL, 'panel', (-1, 0))              # the end where the split was
    z.vquad(bx1, az1, ax1, az1, 0.0, Y_CEIL, 'panel', (0, -1))              # south of A, east of B
    z.vquad(bx1, bz1, bx1, bz0, 0.0, Y_CEIL, 'panel', (-1, 0))              # B, east side
    z.block(ax0 - 0.3, az0 - 0.3, ax1 + 0.3, az0, SOLID, sight=True)
    z.block(ax0 - 0.3, az0, ax0, bz1, SOLID, sight=True)
    z.block(ax1, az0, ax1 + 0.3, az1, SOLID, sight=True)
    z.block(bx1, az1, ax1 + 0.3, bz1, SOLID, sight=True)
    # the same bare bulb as on the gallery's side
    z.light('bulb', (4.8, Y_CEIL - 0.156, 4.2), size=0.05, circuit='crawl', power=14.0, color=(1.0, 0.8, 0.55),
            ceil=Y_CEIL)
    z.block(ax0, az0, ax1, az1, NOENTITY | NOSPAWN, sight=False)
    z.block(bx0, bz0, bx1, bz1, NOSPAWN, sight=False)
    feats.append(('connector', dict(id='gallery_house', to='gallery', frame=[6.0, 0.0, 4.2, 0.0],
                                    rect=[ax0, az0, ax1 + 0.1, az1])))
    feats.append(('spawn', dict(pos=[5.25, 4.2], yaw=math.pi / 2)))
    feats.append(('surface', dict(rect=[ax0, az0, ax1, bz1], surface='carpet')))
    feats.append(('district', dict(name='crawl', rect=[ax0, az0, ax1, bz1])))


# --------------------------------------------------------------------------- the furnished yellow rooms
def yellow(z, feats):
    z.vbase = 0.0
    R = Rooms(z, x0=RX0, z0=RZ0, w=24, h=13, base=0.0, height=Y_CEIL)
    kw = dict(wall='wall_stripe', floor='carpet_long', ceiling='ceil_t')
    F1 = R.room(0, 0, 6, 4, tag='f1', **kw)                    # x 2.4-9.6,  z 7.2-12.0
    F2 = R.room(6, 0, 6, 5, tag='f2', **kw)                    # x 9.6-16.8, z 7.2-13.2
    F3 = R.room(12, 0, 6, 5, tag='f3', **kw)                   # x 16.8-24.0, z 7.2-13.2
    F4 = R.room(18, 0, 6, 7, tag='f4', **kw)                   # x 24.0-31.2, z 7.2-15.6
    F5 = R.room(18, 7, 6, 6, tag='f5', **kw)                   # x 24.0-31.2, z 15.6-22.8
    fill = R.bsp_around(rng, 0, 4, 18, 9, [(6, 0, 6, 5), (12, 0, 6, 5)], mn=3, mx=6, pstop=0.35, **kw)
    R.build()
    # the crawl comes in through F1's north wall
    R.opening('h', RZ0, CRAWL_B[0], CRAWL_B[2], head=2.2)
    # the way on: one door per room along the top, then down into the last one
    R.door(F1, F2, 1.8, at=0.7)
    R.door(F2, F3, 1.5, at=0.35)
    R.door(F3, F4, 1.8, at=0.5)
    R.door(F4, F5, 2.4, at=0.5)
    keep = [(F1, F2), (F2, F3), (F3, F4)]
    R.connect(rng, ids=fill + [F1, F2, F3], extra=0.25, keep=keep)
    # one way round from the side rooms into the last room (a loop for a chase)
    west = [r for r in fill if R.shared(r, F5)]
    if west:
        R.door(max(west, key=lambda r: max(t[3] - t[2] for t in R.shared(r, F5))), F5, 1.5, at=0.3)
    # the doorway into the household, and the brown door
    R.opening('v', 31.2, F5_DOOR[0], F5_DOOR[1], head=2.4)
    R.opening('h', 22.8, KEY_DOOR[0], KEY_DOOR[1], head=2.03)
    # the hole in front of the brown door
    R.rooms[F5]['holes'] = [HOLE]
    R.emit()
    # the door itself is locked: wall it in the rasters
    z.block(KEY_DOOR[0], 22.7, KEY_DOOR[1], 22.9, SOLID, sight=True)

    # light: the first rooms are the gallery's yellow; then the ceiling goes
    # dark room by room and lamps take over
    R.troffers(rng, on=0.55, flick=0.05, off=0.35, power=50.0, circuit='main', rooms=[F1] + fill)
    R.troffers(rng, on=0.0, flick=0.25, off=0.75, power=50.0, circuit='main', rooms=[F2])
    R.troffers(rng, on=0.3, flick=0.1, off=0.6, power=50.0, circuit='main', rooms=[F3, F4])
    R.troffers(rng, on=0.0, flick=0.2, off=0.8, power=46.0, circuit='main', rooms=[F5])

    f2, f3, f4, f5 = R.rect(F2), R.rect(F3), R.rect(F4), R.rect(F5)
    h = R.T / 2
    # F2: a floor lamp lit in the far corner, its cord to the outlet
    lx, lz = f2[2] - 0.55, f2[3] - 0.6
    cdx, cdz = f2[2] - h - lx, -0.7                 # lamp -> outlet (the cord's run, within its 0.85 m)
    z.light('lamp', (lx, 1.45, lz), size=0.12, circuit='lamp_f2', power=30.0, floor=0.0,
            yaw=face(-cdx, -cdz), fixture='lamp')
    z.block(lx - 0.22, lz - 0.22, lx + 0.22, lz + 0.22, SOLID, sight=False)
    prop(z, 'wall_outlet', f2[2] - h, 0.32, lz + cdz, -math.pi / 2)
    # F3: a rug, and an armchair on it turned to face the corner
    cx, cz = (f3[0] + f3[2]) / 2, (f3[1] + f3[3]) / 2
    prop(z, 'rug', cx, 0.0, cz, 0.0)
    prop(z, 'armchair', f3[2] - 1.05, 0.0, f3[1] + 1.0, face(1, -1), (0.85, 0.85))
    # F4: a television on a stand, an armchair in front of it, a sideboard,
    # a clock on the wall above it (stopped)
    tvx, tvz = (f4[0] + f4[2]) / 2 + 0.6, f4[1] + h + 0.3
    prop(z, 'tv_stand', tvx, 0.0, tvz, 0.0, (1.0, 0.5))
    feats.append(('tv', dict(id='f4', pos=[tvx, tvz], yaw=0.0, room=list(f4))))
    # (its glow, for when it comes on by itself)
    z.light('tv', (tvx, 0.95, tvz + 0.35), size=(0.42, 0.32), dir=(0, 0, 1), circuit='tv_f4', live='off')
    prop(z, 'armchair', tvx - 0.2, 0.0, tvz + 2.5, math.pi + 0.15, (0.85, 0.85))
    prop(z, 'sideboard', f4[2] - h - 0.25, 0.0, f4[1] + 4.6, -math.pi / 2, (1.6, 0.48))
    prop(z, 'wall_clock', f4[2] - h, 1.95, f4[1] + 4.6, -math.pi / 2)
    prop(z, 'floor_lamp', f4[0] + 0.6, 0.0, f4[1] + 0.6, face(1, 1), (0.4, 0.4))
    # F5: dark; a doormat at the doorway; the hole; the brown door
    z.box(31.2 - h - 0.75, 0.0, F5_DOOR[0] + 0.12, 31.2 - h - 0.02, 0.012, F5_DOOR[1] - 0.12, 'doormat',
          faces='nsewt', tier='detail', raster=False)
    # side rooms: now and then a chair turned to a wall, a lamp that does not
    # work, boxes
    for r in fill:
        x0, z0, x1, z1 = R.rect(r)
        u = rng.random()
        if u < 0.25:
            # a kitchen chair facing the wall, a little out from it
            side = rng.choice('nsew')
            if side == 'n':
                prop(z, 'kitchen_chair', rng.uniform(x0 + 0.8, x1 - 0.8), 0.0, z0 + h + 0.45, math.pi, (0.45, 0.45))
            elif side == 's':
                prop(z, 'kitchen_chair', rng.uniform(x0 + 0.8, x1 - 0.8), 0.0, z1 - h - 0.45, 0.0, (0.45, 0.45))
            elif side == 'w':
                prop(z, 'kitchen_chair', x0 + h + 0.45, 0.0, rng.uniform(z0 + 0.8, z1 - 0.8), -math.pi / 2, (0.45, 0.45))
            else:
                prop(z, 'kitchen_chair', x1 - h - 0.45, 0.0, rng.uniform(z0 + 0.8, z1 - 0.8), math.pi / 2, (0.45, 0.45))
        elif u < 0.4:
            prop(z, 'floor_lamp', x0 + 0.45, 0.0, z1 - 0.45, face(1, -1), (0.4, 0.4))
        elif u < 0.52:
            rng.choice((0.0, math.pi / 2))          # (drawn as before, so later rooms come out the same)
            cw, cd = x1 - x0 - 2 * h, z1 - z0 - 2 * h
            if max(cw, cd) >= 2.36 and min(cw, cd) >= 1.6:
                prop(z, 'rug', (x0 + x1) / 2, 0.0, (z0 + z1) / 2, 0.0 if cw >= cd else math.pi / 2)

    # the hole: torn carpet and broken boards round a dark shaft; somewhere
    # under it, water
    jagged_hole(z, HOLE, 0.0, 'carpet_long')
    z.sound('hole', ((HOLE[0] + HOLE[2]) / 2, -0.8, (HOLE[1] + HOLE[3]) / 2), kind='loop', clip='pool_loop', gain=0.18)
    feats.append(('floor_hole', dict(rect=list(HOLE), y=0.0)))
    # the brown door (locked; the keyhole looks into the pale hall)
    dx = (KEY_DOOR[0] + KEY_DOOR[1]) / 2
    # (the model's origin is on the face of the wall with its casing, +z out of
    # it; turned round, the latch and its keyhole come out on the west side)
    # (frame made for a 0.15 m wall: origin on the north face)
    prop(z, 'interior_door', dx, 0.0, 22.8 - T / 2, math.pi)
    kx = dx - 0.34
    feats.append(('keyhole_door', dict(id='brown', pos=[dx, 22.8], normal=[0, -1], y=0.0,
                                       keyhole=[kx, 0.88, 22.8 - T / 2 + 0.126], view=[kx, 0.88, 23.0],
                                       look=[0.0, -0.05, 1.0])))
    feats.append(('surface', dict(rect=[RX0, RZ0, 31.2, 22.8], surface='carpet')))
    feats.append(('district', dict(name='yellow', rect=[RX0, RZ0, 31.2, 22.8])))
    feats.append(('checkpoint', dict(id='house', pos=[4.8, 8.4], yaw=math.pi)))
    feats.append(('yellow_rooms', dict(f=[list(R.rect(r)) for r in (F1, F2, F3, F4, F5)])))
    route = [R.centre(r) for r in (F1, F2, F3, F4, F5)]
    feats.append(('house_route', dict(points=[list(p) for p in route])))
    return R, (F1, F2, F3, F4, F5), fill


def jagged_hole(z, rect, y, mat, depth=1.6):
    """a hole broken through a floor: a dark shaft, torn carpet lips and
    snapped boards sticking out over the edge"""
    x0, z0, x1, z1 = rect
    z.vquad(x0, z0, x1, z0, y - depth, y, 'plenum', (0, 1))
    z.vquad(x1, z1, x0, z1, y - depth, y, 'plenum', (0, -1))
    z.vquad(x1, z0, x1, z1, y - depth, y, 'plenum', (-1, 0))
    z.vquad(x0, z1, x0, z0, y - depth, y, 'plenum', (1, 0))
    z.hquad(x0, z0, x1, z1, y - depth, 'plenum', up=True)
    r = random.Random(77)
    # carpet tongues hanging over the edge, and the underlay below them
    for (ax, az, bx, bz, nx, nz) in ((x0, z0, x1, z0, 0, 1), (x1, z1, x0, z1, 0, -1),
                                     (x1, z0, x1, z1, -1, 0), (x0, z1, x0, z0, 1, 0)):
        L = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / L, (bz - az) / L
        t = 0.0
        while t < L - 0.05:
            w = r.uniform(0.08, 0.26)
            reach = r.uniform(0.03, 0.17)
            t1 = min(L, t + w)
            p0 = (ax + dx * t, az + dz * t)
            p1 = (ax + dx * t1, az + dz * t1)
            q0 = (p0[0] + nx * reach * r.uniform(0.5, 1.0), p0[1] + nz * reach * r.uniform(0.5, 1.0))
            q1 = (p1[0] + nx * reach, p1[1] + nz * reach)
            sag = r.uniform(0.0, 0.05)
            z._add_quad(mat, [(p0[0], y + 0.004, p0[1]), (p1[0], y + 0.004, p1[1]),
                              (q1[0], y - sag, q1[1]), (q0[0], y - sag * 0.6, q0[1])], (0, 1, 0), 'detail',
                        [(0, 0), (w, 0), (w, reach), (0, reach)])
            z._add_quad('plenum', [(q0[0], y - sag * 0.6 - 0.02, q0[1]), (q1[0], y - sag - 0.02, q1[1]),
                                   (p1[0], y - 0.02, p1[1]), (p0[0], y - 0.02, p0[1])], (0, -1, 0), 'detail',
                        [(0, 0), (w, 0), (w, reach), (0, reach)])
            t = t1 + r.uniform(0.0, 0.12)
    # two snapped joists across the shaft, under the floor
    for k in range(2):
        zz = z0 + (z1 - z0) * (0.3 + 0.4 * k) + r.uniform(-0.05, 0.05)
        brk = r.uniform(0.3, 0.6)
        z.box(x0, y - 0.24, zz - 0.025, x0 + (x1 - x0) * brk, y - 0.04, zz + 0.025, 'mat_b', faces='nsewtb',
              tier='detail', raster=False)
    z.block(x0, z0, x1, z1, PIT, sight=False)


# --------------------------------------------------------------------------- the household
def household(z, feats):
    z.vbase = 0.0
    hx0, hz0, hx1, hz1 = HF
    lx0, lz0, lx1, lz1 = HL
    # ---- the front hall: oak, beige, a round light on
    z.floor(31.2, hz0, hx1, hz1, y=0.0, mat='oak')
    z.ceiling(31.2, hz0, hx1, hz1, y=Y_CEIL, mat='ceil_h')
    wall(z, (31.3, hz0), (hx1, hz0), 'wall_beige', 'wall_beige', 0.0, Y_CEIL, extend=False)
    wall(z, (hx1, hz1), (31.3, hz1), 'wall_beige', 'wall_beige', 0.0, Y_CEIL, extend=False)
    # (the yellow rooms' wall, papered beige on this side)
    overlay(z, 'v', 31.301, hz0 + T / 2, hz1 - T / 2, 0.0, Y_CEIL, 'wall_beige', +1, openings=[(F5_DOOR[0], F5_DOOR[1], 2.4)])
    casing(z, 'v', 31.2, F5_DOOR[0], F5_DOOR[1], 2.4, 0.0, +1, 0.2)
    casing(z, 'v', 31.2, F5_DOOR[0], F5_DOOR[1], 2.4, 0.0, -1, 0.2)
    skirting(z, 'v', 31.302, hz0 + T / 2, hz1 - T / 2, +1, 0.0, gaps=[F5_DOOR])
    skirting(z, 'h', hz0 + T / 2, 31.3, hx1, +1, 0.0)
    skirting(z, 'h', hz1 - T / 2, 31.3, hx1, -1, 0.0)
    z.light('round', (33.6, Y_CEIL - 0.01, 18.0), size=0.36, circuit='hall', power=24.0, ceil=Y_CEIL)
    prop(z, 'sideboard', 33.6, 0.0, hz0 + T / 2 + 0.25, 0.0, (1.6, 0.48))
    z.box(31.6, 0.0, 17.55, lx0 - 0.2, 0.01, 18.45, 'runner', faces='nsewt', tier='detail', raster=False)
    prop(z, 'light_switch', 31.3, 1.2, F5_DOOR[1] + 0.25, math.pi / 2)

    # ---- the living room: tall, carpet, the split level along the east side
    z.floor(lx0, lz0, PLAT_X, lz1, y=0.0, mat='carpet_beige', holes=[STEPS])
    z.floor(PLAT_X, lz0, lx1, lz1, y=UPL, mat='oak_z')
    z.ceiling(lx0, lz0, lx1, lz1, y=H_CEIL, mat='ceil_h')
    wall(z, (lx0, lz0), (lx1, lz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL)                  # north
    wall(z, (lx1, lz1), (lx0, lz1), 'wall_beige', 'wall_beige', 0.0, H_CEIL)                  # south
    wall(z, (lx0, lz1), (lx0, lz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL,                  # west: the front hall
         openings=[(lz1 - HF_OPEN[1], HF_OPEN[1] - HF_OPEN[0], Y_CEIL)])
    wall(z, (lx1, lz0), (lx1, lz1), 'wall_beige', 'wall_beige', 0.0, H_CEIL,                  # east: the upper hall
         openings=[(HU_DOOR[0] - lz0, HU_DOOR[1] - HU_DOOR[0], UPL + 2.4)])
    casing(z, 'v', lx0, HF_OPEN[0], HF_OPEN[1], Y_CEIL - 0.08, 0.0, +1, T)
    casing(z, 'v', lx1, HU_DOOR[0], HU_DOOR[1], 2.4, UPL, -1, T)
    casing(z, 'v', lx1, HU_DOOR[0], HU_DOOR[1], 2.4, UPL, +1, T)
    skirting(z, 'h', lz0 + T / 2, lx0, PLAT_X, +1, 0.0)
    skirting(z, 'h', lz1 - T / 2, lx0, PLAT_X, -1, 0.0)
    skirting(z, 'h', lz0 + T / 2, PLAT_X, lx1, +1, UPL)
    skirting(z, 'h', lz1 - T / 2, PLAT_X, lx1, -1, UPL)
    skirting(z, 'v', lx0 + T / 2, lz0, lz1, +1, 0.0, gaps=[HF_OPEN])
    skirting(z, 'v', lx1 - T / 2, lz0, lz1, -1, UPL, gaps=[HU_DOOR])
    # the split level: its edge, four steps, a white banister
    sx0, sz0, sx1, sz1 = STEPS
    z.vquad(PLAT_X, lz0 + T / 2, PLAT_X, sz0, 0.0, UPL, 'oak', (-1, 0), tier='module')
    z.vquad(PLAT_X, sz1, PLAT_X, lz1 - T / 2, 0.0, UPL, 'oak', (-1, 0), tier='module')
    z.stairs(sx0, sz0, sx1, sz1, 0.0, UPL, 'e', 'stair_wood', mat_riser='riser', steps=4)
    g = (sx1 - sx0) / 4
    for i in range(4):
        a, b = sx0 + g * i, sx1
        yt = UPL / 4 * (i + 1)
        z.vquad(b, sz0, a, sz0, UPL / 4 * i, yt, 'riser', (0, -1), tier='detail')
        z.vquad(a, sz1, b, sz1, UPL / 4 * i, yt, 'riser', (0, 1), tier='detail')
    banister(z, PLAT_X + 0.05, lz0 + T / 2, sz0, UPL)
    banister(z, PLAT_X + 0.05, sz1, lz1 - T / 2, UPL)
    z.block(PLAT_X - 0.05, lz0, PLAT_X + 0.12, sz0, SOLID, sight=False)
    z.block(PLAT_X - 0.05, sz1, PLAT_X + 0.12, lz1, SOLID, sight=False)
    feats.append(('stair', dict(rect=list(STEPS), top=[sx1 + 0.4, (sz0 + sz1) / 2], bottom=[sx0 - 0.5, (sz0 + sz1) / 2],
                                y0=0.0, y1=UPL, id='split', surface='wood_stair')))
    # round lights in rows: most dead, one flickering, one on over the clock
    states = {(38.4, 10.8): 'off', (42.0, 10.8): 'flicker', (38.4, 15.6): 'off', (42.0, 15.6): 'off',
              (38.4, 20.4): 'off', (42.0, 20.4): 'missing', (46.2, 10.8): 'off', (46.2, 15.6): 'on',
              (46.2, 20.4): 'off'}
    for (x, zz), st in states.items():
        if st == 'missing':
            continue
        z.light('round', (x, H_CEIL - 0.01, zz), size=0.36, state=st, circuit='living', power=22.0, ceil=H_CEIL)
    # bookshelves along the north wall (nothing written in the books)
    for k in range(5):
        prop(z, 'bookshelf', 37.4 + k * 1.15, 0.0, lz0 + T / 2 + 0.17, 0.0, (0.95, 0.36))
    # a reading corner: armchair, lamp (off)
    prop(z, 'armchair', 42.8, 0.0, 9.6, face(-1, 1), (0.85, 0.85))
    prop(z, 'floor_lamp', 43.6, 0.0, 8.0, face(-1, 1), (0.4, 0.4))
    # the sitting area: rug, sofa, armchair, television; a lamp on by the sofa
    prop(z, 'rug', 40.2, 0.0, 21.7, 0.0)
    prop(z, 'old_sofa', 40.2, 0.0, lz1 - T / 2 - 0.5, math.pi, (2.0, 0.92))
    prop(z, 'armchair', 37.4, 0.0, 21.7, face(1, 0), (0.85, 0.85))
    prop(z, 'tv_stand', 40.2, 0.0, 19.8, 0.0, (1.0, 0.5))
    feats.append(('tv', dict(id='living', pos=[40.2, 19.8], yaw=0.0, room=list(HL))))
    z.light('lamp', (42.0, 1.45, lz1 - 0.55), size=0.12, circuit='lamp_l', power=28.0, floor=0.0, yaw=face(-1, -1),
            fixture='lamp')
    z.block(42.0 - 0.22, lz1 - 0.77, 42.0 + 0.22, lz1 - 0.33, SOLID, sight=False)
    # on the split level: the grandfather clock against the east wall, facing
    # whoever comes in from the hall; a bookshelf
    ck = (lx1 - T / 2 - 0.16, 18.6)
    prop(z, 'grandfather_clock', ck[0], UPL, ck[1], -math.pi / 2, (0.6, 0.4))
    feats.append(('grandfather_clock', dict(pos=list(ck), y=UPL, yaw=-math.pi / 2)))
    z.sound('clock', (ck[0] - 0.15, UPL + 1.6, ck[1]), kind='beacon', clip='clock_tick_loop', gain=0.75)
    prop(z, 'bookshelf', lx1 - T / 2 - 0.17, UPL, 11.6, -math.pi / 2, (0.95, 0.36))
    for r in (HF,):
        feats.append(('surface', dict(rect=list(r), surface='wood')))
    feats.append(('surface', dict(rect=[lx0, lz0, PLAT_X, lz1], surface='carpet')))
    feats.append(('surface', dict(rect=[PLAT_X, lz0, lx1, lz1], surface='wood')))

    # ---- the upper hall: east, then south to the last room
    ux0, uz0, ux1, uz1 = HU
    vx0, vz0, vx1, vz1 = HU2
    z.floor(ux0, uz0, ux1, uz1, y=UPL, mat='oak')
    z.floor(vx0, vz0, vx1, vz1, y=UPL, mat='oak_z')
    z.ceiling(ux0, uz0, ux1, uz1, y=H_CEIL, mat='ceil_h')
    z.ceiling(vx0, vz0, vx1, vz1, y=H_CEIL, mat='ceil_h')
    wall(z, (ux0, uz0), (ux1, uz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL, extend=False)          # north
    wall(z, (ux1, uz0), (ux1, NEST[3]), 'wall_beige', 'wall_beige', 0.0, H_CEIL)                    # east (hall + nest)
    wall(z, (vx0, vz0), (ux0, vz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL, extend=False)          # south of the hall
    wall(z, (vx0, NEST[1]), (vx0, vz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL, extend=False)      # west of the turn
    skirting(z, 'h', uz0 + T / 2, ux0, ux1, +1, UPL)
    skirting(z, 'h', vz0 - T / 2, ux0, vx0, -1, UPL)
    skirting(z, 'v', vx0 + T / 2, vz0, NEST[1], +1, UPL)
    skirting(z, 'v', ux1 - T / 2, uz0, NEST[1], -1, UPL)
    z.box(ux0 + 0.4, UPL, 8.05, vx1 - 0.6, UPL + 0.01, 8.75, 'runner', faces='nsewt', tier='detail', raster=False)
    z.light('round', (50.4, H_CEIL - 0.01, 8.4), size=0.36, state='off', circuit='upper', power=20.0, ceil=H_CEIL)
    z.light('round', (54.0, H_CEIL - 0.01, 12.0), size=0.36, state='flicker', circuit='upper', power=20.0, ceil=H_CEIL)
    feats.append(('surface', dict(rect=list(HU), surface='wood')))
    feats.append(('surface', dict(rect=list(HU2), surface='wood')))

    # ---- the nest: the last room. black growth; it sleeps in the far corner
    nx0, nz0, nx1, nz1 = NEST
    z.floor(nx0, nz0, nx1, nz1, y=UPL, mat='carpet_beige')
    z.ceiling(nx0, nz0, nx1, nz1, y=H_CEIL, mat='ceil_h')
    wall(z, (nx1, nz0), (nx0, nz0), 'wall_beige', 'wall_beige', 0.0, H_CEIL, extend=False,          # north, the door
         openings=[(nx1 - NEST_DOOR[1], NEST_DOOR[1] - NEST_DOOR[0], UPL + 2.4)])
    wall(z, (nx1, nz1), (nx0, nz1), 'wall_beige', 'wall_beige', 0.0, H_CEIL)                        # south
    casing(z, 'h', nz0, NEST_DOOR[0], NEST_DOOR[1], 2.4, UPL, -1, T)
    casing(z, 'h', nz0, NEST_DOOR[0], NEST_DOOR[1], 2.4, UPL, +1, T)
    skirting(z, 'h', nz1 - T / 2, nx0, nx1, -1, UPL)
    skirting(z, 'v', nx0 + T / 2, nz0, nz1, +1, UPL)
    z.light('round', (51.6, H_CEIL - 0.01, 19.2), size=0.36, state='off', circuit='nest', power=20.0, ceil=H_CEIL)
    # where it sleeps: the south-west corner, folded up, facing out (the
    # sleep clip wants its origin 0.31 m from each wall, the corner behind it)
    sleeper = (nx0 + T / 2 + 0.31, nz1 - T / 2 - 0.31)
    feats.append(('sleeper', dict(pos=list(sleeper), y=UPL, yaw=face(1, -1), rect=list(NEST))))
    # Marta's pack where it was dragged to, her headlamp beside it on the
    # floor, still on, pointed at the corner
    pk = (51.4, 19.4)
    prop(z, 'backpack', pk[0], UPL, pk[1], 2.3, (0.45, 0.35))
    feats.append(('pack', dict(id='marta_pack', pos=list(pk), y=UPL)))
    hl = (pk[0] - 0.45, pk[1] + 0.35)
    dd = (sleeper[0] - hl[0], sleeper[1] - hl[1])
    dl = math.hypot(*dd)
    z.light('work_lamp', (hl[0], UPL + 0.06, hl[1]), size=0.05, dir=(dd[0] / dl, 0.12, dd[1] / dl), angle=0.55,
            circuit='headlamp', power=22.0, color=(1.0, 0.95, 0.86), fixture='headlamp')
    feats.append(('headlamp', dict(pos=[hl[0], hl[1]], y=UPL + 0.03, dir=[dd[0] / dl, dd[1] / dl])))
    # the expedition's things it brought here: a camera on its tripod, still
    # pointed at the corner; the end of a red rope
    prop(z, 'tripod_camcorder', 50.3, UPL, 21.4, face(sleeper[0] - 50.3, sleeper[1] - 21.4), (0.6, 0.6))
    prop(z, 'rope_spool', 53.6, UPL, 22.6, 0.7, (0.45, 0.45))
    # the portrait on the west wall
    # (origin at the bottom of the frame, on the wall)
    feats.append(('portrait', dict(pos=[nx0 + T / 2 + 0.01, 17.4], normal=[1, 0], y=UPL + 1.62)))
    prop(z, 'portrait', nx0 + T / 2, UPL + 1.22, 17.4, math.pi / 2)
    # growth: thick in its corner, out along the walls and the ceiling,
    # thinning towards the door and a little way into the hall
    # growth_a stands in a corner (origin in the corner, its long side along
    # model +x, its depth along +z); growth_b is a mound on the floor (origin
    # in the middle); growth_c hangs from where a wall meets the ceiling
    # (origin on that line, +z out of the wall)
    wx, wz = nx0 + T / 2, nz1 - T / 2          # inside faces of the west and south walls
    ex, nz = nx1 - T / 2, nz0 + T / 2
    # (its own corner stays clear: the growth climbs the walls and hangs
    # from the ceiling over it, and fills the other south corner)
    for (model, x, y, zz, yaw) in (('growth_a', ex, UPL, wz, math.pi),
                                   ('growth_b', wx + 0.5, UPL, nz1 - 2.4, math.pi / 2),
                                   ('growth_b', nx0 + 2.3, UPL, wz - 0.5, math.pi),
                                   ('growth_b', ex - 0.5, UPL, 18.0, -math.pi / 2),
                                   ('growth_b', vx0 + T / 2 + 0.42, UPL, 13.2, math.pi / 2),
                                   ('growth_c', wx, H_CEIL, wz - 0.75, math.pi / 2),
                                   ('growth_c', wx + 0.8, H_CEIL, wz, math.pi),
                                   ('growth_c', wx, H_CEIL, nz1 - 2.9, math.pi / 2),
                                   ('growth_c', ex, H_CEIL, 21.0, -math.pi / 2),
                                   ('growth_c', 50.2, H_CEIL, nz, 0.0)):
        prop(z, model, x, y, zz, yaw)
    feats.append(('growth_patch', dict(points=[[nx0, nz1], [nx0, nz1 - 4.2], [nx0 + 3.6, nz1]], seed=11)))
    feats.append(('surface', dict(rect=list(NEST), surface='carpet')))
    # the drag trail: from the doorway, across the hall and the living room,
    # up the steps, along the upper hall into the nest, to the pack
    trail = [[30.6, 0.0, 18.3], [33.0, 0.0, 18.1], [36.2, 0.0, 17.6], [39.6, 0.0, 16.4], [42.6, 0.0, 15.7],
             [43.2, 0.0, 15.6], [44.4, UPL, 15.5], [45.3, UPL, 14.0], [46.2, UPL, 10.4], [47.2, UPL, 8.6],
             [48.6, UPL, 8.4], [51.6, UPL, 8.5], [53.7, UPL, 9.2], [54.0, UPL, 12.0], [54.0, UPL, 14.4],
             [53.4, UPL, 16.6], [52.2, UPL, 18.4], [pk[0] + 0.2, UPL, pk[1] - 0.2]]
    feats.append(('drag_trail', dict(points=trail, w=0.34, seed=5)))
    # it is not to be woken from anywhere but here: the rasters keep the
    # director's own appearances out of the house
    for r in (HF, HL, HU, HU2, NEST):
        z.block(*r, NOSPAWN, sight=False)
    feats.append(('district', dict(name='household', rect=[31.2, lz0, lx1, lz1])))
    feats.append(('district', dict(name='upper', rect=[ux0, uz0, ux1, NEST[1]])))
    feats.append(('district', dict(name='nest', rect=list(NEST))))
    feats.append(('checkpoint', dict(id='household', pos=[33.0, 18.0], yaw=-math.pi / 2)))


def banister(z, x, za, zb, base):
    """a white banister along x from za to zb on a floor at `base`: newels,
    handrail, bottom rail, square balusters"""
    top = base + 0.92
    z.box(x - 0.035, top - 0.06, za, x + 0.035, top, zb, 'trim_w', faces='nsewtb', tier='detail', raster=False)
    z.box(x - 0.025, base, za, x + 0.025, base + 0.06, zb, 'trim_w', faces='nsewt', tier='detail', raster=False)
    for zz in (za + 0.05, zb - 0.05):
        z.box(x - 0.05, base, zz - 0.05, x + 0.05, top + 0.12, zz + 0.05, 'trim_w', faces='nsewt', tier='detail',
              raster=False)
    n = max(2, int((zb - za) / 0.16))
    for i in range(1, n):
        zz = za + (zb - za) * i / n
        z.box(x - 0.014, base + 0.06, zz - 0.014, x + 0.014, top - 0.06, zz + 0.014, 'trim_w', faces='nsew',
              tier='detail', raster=False)


# --------------------------------------------------------------------------- behind the brown door
def back_hall(z, feats):
    """a pale hall and small brown stairs going up: only ever seen through
    the keyhole"""
    z.vbase = 0.0
    x0, z0, x1, z1 = HB
    sx0, sx1 = 26.85, 28.05
    s0, s1 = 27.6, 30.0
    top = 1.5
    z.floor(x0, z0, x1, s0, y=0.0, mat='carpet_beige')
    z.ceiling(x0, z0, x1, s0, y=2.6, mat='ceil_h')
    z.vquad(x0, s0, x0, z0, 0.0, 2.6, 'wall_pale', (1, 0))
    z.vquad(x1, z0, x1, s0, 0.0, 2.6, 'wall_pale', (-1, 0))
    # (the yellow room's wall, pale on this side)
    overlay(z, 'h', 22.901, x0, x1, 0.0, 2.6, 'wall_pale', +1, openings=[(KEY_DOOR[0], KEY_DOOR[1], 2.03)])
    # the stairwell narrows in
    z.vquad(x0, s0, sx0, s0, 0.0, 2.6, 'wall_pale', (0, -1))
    z.vquad(sx1, s0, x1, s0, 0.0, 2.6, 'wall_pale', (0, -1))
    z.vquad(sx0, z1, sx0, s0, 0.0, 4.2, 'wall_pale', (1, 0))
    z.vquad(sx1, s0, sx1, z1, 0.0, 4.2, 'wall_pale', (-1, 0))
    z.vquad(sx0, s0, sx1, s0, 2.6, 4.2, 'wall_pale', (0, 1))
    z.stairs(sx0, s0, sx1, s1, 0.0, top, 's', 'stair_wood', mat_riser='stair_wood', steps=8)
    z.floor(sx0, s1, sx1, z1, y=top, mat='stair_wood')
    z.vquad(sx1, z1, sx0, z1, top, 4.2, 'wall_pale', (0, -1))
    z.ceiling(sx0, s0, sx1, z1, y=4.2, mat='ceil_h')
    skirting(z, 'v', x0 + 0.002, z0, s0, +1, 0.0)
    skirting(z, 'v', x1 - 0.002, z0, s0, -1, 0.0)
    z.light('round', ((x0 + x1) / 2, 2.59, 25.0), size=0.3, circuit='hb', power=12.0, ceil=2.6)
    z.light('bulb', ((sx0 + sx1) / 2, 4.2 - 0.156, 30.6), size=0.05, circuit='hb_top', power=10.0, live='off', ceil=4.2)
    z.block(x0, z0, x1, z1, SOLID | NOENTITY | NOSPAWN, sight=True)
    feats.append(('back_hall', dict(rect=list(HB), stairs=[sx0, s0, sx1, s1], top=top)))


# --------------------------------------------------------------------------- the pool
def pool(z, feats):
    z.vbase = POOL
    x0, z0, x1, z1 = HALL
    bx0, bz0, bx1, bz1 = BASIN
    px0, pz0, px1, pz1 = POOL_STEPS
    # deck, basin, steps
    z.floor(x0, z0, x1, z1, y=POOL, mat='deck', holes=[BASIN])
    z.floor(bx0, bz0, bx1, bz1, y=BASIN_Y, mat='pool_floor', holes=[POOL_STEPS])
    z.stairs(px0, pz0, px1, pz1, BASIN_Y, POOL, 'w', 'pool_floor', mat_riser='pool_wall', steps=4)
    g = (px1 - px0) / 4
    for i in range(4):
        a, b = px0, px1 - g * i
        yb = BASIN_Y + (POOL - BASIN_Y) / 4 * i
        yt = BASIN_Y + (POOL - BASIN_Y) / 4 * (i + 1)
        z.vquad(a, pz0, b, pz0, yb, yt, 'pool_wall', (0, 1), tier='detail')
        z.vquad(b, pz1, a, pz1, yb, yt, 'pool_wall', (0, -1), tier='detail')
    # basin walls (tile with a scum line at the water)
    z.vquad(bx1, bz0, bx0, bz0, BASIN_Y, POOL, 'pool_wall', (0, 1))
    z.vquad(bx0, bz1, bx1, bz1, BASIN_Y, POOL, 'pool_wall', (0, -1))
    z.vquad(bx1, bz1, bx1, bz0, BASIN_Y, POOL, 'pool_wall', (-1, 0))
    z.vquad(bx0, bz0, bx0, pz0, BASIN_Y, POOL, 'pool_wall', (1, 0))
    z.vquad(bx0, pz1, bx0, bz1, BASIN_Y, POOL, 'pool_wall', (1, 0))
    # coping round the edge
    c = 0.3
    for (a, b, cc, d) in ((bx0 - c, bz0 - c, bx1 + c, bz0), (bx0 - c, bz1, bx1 + c, bz1 + c),
                          (bx0 - c, bz0, bx0, pz0), (bx0 - c, pz1, bx0, bz1), (bx1, bz0, bx1 + c, bz1)):
        z.hquad(a, b, cc, d, POOL + 0.004, 'coping', up=True, tier='detail')
    # the rim stops you walking off the deck into the water (and out of it
    # except at the steps and the ladders)
    r = 0.22
    for (a, b, cc, d) in ((bx0, bz0, LADDER_X[0], bz0 + r), (LADDER_X[1], bz0, bx1, bz0 + r),
                          (bx0, bz1 - r, LADDER_X[0], bz1), (LADDER_X[1], bz1 - r, bx1, bz1),
                          (bx1 - r, bz0, bx1, bz1), (bx0, bz0, bx0 + r, pz0), (bx0, pz1, bx0 + r, bz1)):
        z.block(a, b, cc, d, SOLID, sight=False)
    # ladders at the deep end: walkable as steep ramps
    lad = 0.75
    z.height_ramp(LADDER_X[0], bz0, LADDER_X[1], bz0 + lad, POOL, BASIN_Y, 'z')
    z.height_ramp(LADDER_X[0], bz1 - lad, LADDER_X[1], bz1, BASIN_Y, POOL, 'z')
    prop(z, 'pool_ladder', (LADDER_X[0] + LADDER_X[1]) / 2, POOL, bz0, 0.0)
    prop(z, 'pool_ladder', (LADDER_X[0] + LADDER_X[1]) / 2, POOL, bz1, math.pi)
    feats.append(('pool_ladder', dict(rect=[LADDER_X[0], bz0, LADDER_X[1], bz0 + lad], top=[(LADDER_X[0] + LADDER_X[1]) / 2, bz0 - 0.4])))
    feats.append(('pool_ladder', dict(rect=[LADDER_X[0], bz1 - lad, LADDER_X[1], bz1], top=[(LADDER_X[0] + LADDER_X[1]) / 2, bz1 + 0.4])))
    z.block(bx0, bz0, bx1, bz1, WATER | NOSPAWN, sight=False)
    feats.append(('water', dict(rect=list(BASIN), y=WATER_Y, floor=BASIN_Y)))
    feats.append(('surface', dict(rect=list(HALL), surface='tile')))

    # hall walls (white tile, 4.2 m), the ceiling with the hole you came
    # through, the exit alcove in the east wall
    ax0, az0, ax1, az1 = ALCOVE
    wall(z, (x0, z0), (x1, z0), 'pool_tile', 'pool_tile', POOL, P_CEIL)
    wall(z, (x1, z1), (x0, z1), 'pool_tile', 'pool_tile', POOL, P_CEIL)
    wall(z, (x0, z1), (x0, z0), 'pool_tile', 'pool_tile', POOL, P_CEIL)
    wall(z, (x1, z0), (x1, z1), 'pool_tile', 'pool_tile', POOL, P_CEIL, openings=[(az0 - z0, az1 - az0)])
    z.ceiling(x0, z0, x1, z1, y=P_CEIL, mat='ceil_p', holes=[CEIL_HOLE])
    hx0, hz0, hx1, hz1 = CEIL_HOLE
    z.vquad(hx0, hz0, hx1, hz0, P_CEIL, P_CEIL + 1.4, 'plenum', (0, 1))
    z.vquad(hx1, hz1, hx0, hz1, P_CEIL, P_CEIL + 1.4, 'plenum', (0, -1))
    z.vquad(hx1, hz0, hx1, hz1, P_CEIL, P_CEIL + 1.4, 'plenum', (-1, 0))
    z.vquad(hx0, hz1, hx0, hz0, P_CEIL, P_CEIL + 1.4, 'plenum', (1, 0))
    z.hquad(hx0, hz0, hx1, hz1, P_CEIL + 1.4, 'plenum', up=False)
    feats.append(('ceiling_hole', dict(rect=list(CEIL_HOLE), y=P_CEIL)))
    # recessed lights on a grid, two dead; lights in the basin walls under water
    k = 0
    for x in (7.2, 10.8, 14.4, 18.0, 21.6, 25.2):
        for zz in (35.4, 39.6, 44.4, 48.6):
            k += 1
            st = 'off' if k in (6, 17) else 'on'
            z.light('recessed', (x, P_CEIL - 0.01, zz), size=0.22, state=st, circuit='pool', power=18.0, ceil=P_CEIL)
    for x in (12.6, 16.2, 19.8):
        for (zz, nz) in ((bz0 + 0.01, 1), (bz1 - 0.01, -1)):
            z.light('pool_light', (x, -3.85, zz), size=(0.32, 0.22), dir=(0, 0, nz), circuit='pool_uw', power=12.0,
                    mount=[x, -3.85, zz - nz * 0.01])
    z.sound('pool', ((bx0 + bx1) / 2, POOL + 0.6, (bz0 + bz1) / 2), kind='loop', clip='pool_loop', gain=0.55)
    # benches along the north wall
    for bx in (8.4, 13.2, 18.0):
        prop(z, 'gallery_bench', bx, POOL, z0 + T / 2 + 0.3, 0.0, (1.6, 0.45))
    feats.append(('pool_land', dict(pos=list(LAND), y=BASIN_Y, yaw=math.pi / 2)))
    feats.append(('district', dict(name='pool', rect=list(HALL))))
    feats.append(('checkpoint', dict(id='pool', pos=[22.2, 36.0], yaw=-math.pi / 2)))

    # ---- the exit: an alcove with a ladder up to a service passage
    top = PASS_Y
    z.floor(ax0, az0, ax1, az1, y=POOL, mat='deck')
    z.vquad(ax1, az0, x1 + T / 2, az0, POOL, PASS_CEIL + 0.2, 'pool_tile', (0, 1))
    z.vquad(x1 + T / 2, az1, ax1, az1, POOL, PASS_CEIL + 0.2, 'pool_tile', (0, -1))
    z.vquad(ax1, az1, ax1, az0, POOL, top, 'pool_tile', (-1, 0))
    z.vquad(ax1, az1, ax1, az0, PASS_CEIL, PASS_CEIL + 0.2, 'pool_tile', (-1, 0))
    z.vquad(x1 - T / 2, az0, x1 - T / 2, az1, P_CEIL, PASS_CEIL + 0.2, 'pool_tile', (1, 0))
    # (its side walls carry on over the hall wall's thickness above the pool
    # ceiling, where the hall wall stops)
    z.vquad(x1 + T / 2, az0, x1 - T / 2, az0, P_CEIL, PASS_CEIL + 0.2, 'pool_tile', (0, 1))
    z.vquad(x1 - T / 2, az1, x1 + T / 2, az1, P_CEIL, PASS_CEIL + 0.2, 'pool_tile', (0, -1))
    # (the back wall beside the passage mouth, which is narrower than the alcove)
    z.vquad(ax1, PASSAGE[1], ax1, az0, top, PASS_CEIL, 'pool_tile', (-1, 0))
    z.vquad(ax1, az1, ax1, PASSAGE[3], top, PASS_CEIL, 'pool_tile', (-1, 0))
    z.hquad(x1 - T / 2, az0, ax1, az1, PASS_CEIL + 0.2, 'ceil_p', up=False)
    z.block(ax0, az0 - 0.3, ax1 + 0.3, az0, SOLID, sight=True)
    z.block(ax0, az1, ax1 + 0.3, az1 + 0.3, SOLID, sight=True)
    z.block(ax1 - 0.05, az0, ax1 + 0.3, az1, SOLID, sight=True)
    # the ladder: two rails and rungs on the back wall
    lx = ax1 - 0.12
    for zz in ((az0 + az1) / 2 - 0.22, (az0 + az1) / 2 + 0.22):
        z.box(lx - 0.02, POOL, zz - 0.02, lx + 0.02, top + 1.05, zz + 0.02, 'steel', faces='nsewt', tier='detail',
              raster=False)
    y = POOL + 0.28
    while y < top + 0.9:
        z.box(lx - 0.015, y - 0.015, (az0 + az1) / 2 - 0.22, lx + 0.015, y + 0.015, (az0 + az1) / 2 + 0.22, 'steel',
              faces='nsewtb', tier='detail', raster=False)
        y += 0.28
    z.light('bulb', (ax0 + 0.6, PASS_CEIL + 0.2 - 0.156, (az0 + az1) / 2), size=0.05, power=14.0, circuit='alcove',
            ceil=PASS_CEIL + 0.2)
    feats.append(('exit_ladder', dict(rect=[ax0 + 0.5, az0, ax1, az1], base=[lx - 0.45, (az0 + az1) / 2], y0=POOL,
                                      top=[ax1 + 0.5, (az0 + az1) / 2], y1=top)))
    # the passage: tiled, narrow, one caged bulb; at the end a split with
    # yellow light behind it
    qx0, qz0, qx1, qz1 = PASSAGE
    z.vbase = PASS_Y
    z.floor(qx0, qz0, qx1, qz1, y=PASS_Y, mat='deck')
    z.ceiling(qx0, qz0, qx1, qz1, y=PASS_CEIL, mat='ceil_p')
    z.vquad(qx1, qz0, qx0, qz0, PASS_Y, PASS_CEIL, 'pool_tile', (0, 1))
    z.vquad(qx0, qz1, qx1, qz1, PASS_Y, PASS_CEIL, 'pool_tile', (0, -1))
    z.block(qx0, qz0 - 0.3, qx1 + 0.3, qz0, SOLID, sight=True)
    z.block(qx0, qz1, qx1 + 0.3, qz1 + 0.3, SOLID, sight=True)
    # (the end wall, split down the middle)
    gz = (qz0 + qz1) / 2
    z.vquad(qx1, qz1, qx1, gz + 0.12, PASS_Y, PASS_CEIL, 'pool_tile', (-1, 0))
    z.vquad(qx1, gz - 0.12, qx1, qz0, PASS_Y, PASS_CEIL, 'pool_tile', (-1, 0))
    z.block(qx1, qz0, qx1 + 0.3, qz1, SOLID, sight=True)
    z.light('bulb', (36.0, PASS_CEIL - 0.156, gz), size=0.05, circuit='passage', power=16.0, ceil=PASS_CEIL)
    z.light('seam', (qx1 + 0.05, PASS_Y + 1.1, gz), size=(0.2, 1.8), dir=(-1, 0, 0), circuit='seam', power=4.0)
    feats.append(('passage_end', dict(pos=[qx1, gz], rect=[qx1 - 1.2, qz0, qx1, qz1], y=PASS_Y, h=PASS_CEIL - PASS_Y)))
    # the split is the pits' vestibule wall (tools/zones/pits.py, same heading)
    feats.append(('connector', dict(id='house_pits', to='pits', frame=[qx1, PASS_Y, gz, 0.0],
                                    rect=[qx1 - 1.2, qz0, qx1, qz1])))
    feats.append(('surface', dict(rect=[ax0, az0, qx1, qz1], surface='tile')))
    feats.append(('district', dict(name='passage', rect=[ax0, az0, qx1, az1])))
    z.vbase = 0.0


def main():
    z = Zone('house', kind='rooms', size=(W, D), wrap=False, ceil=Y_CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    crawl(z, feats)
    R, F, fill = yellow(z, feats)
    household(z, feats)
    back_hall(z, feats)
    pool(z, feats)
    for t, kw in feats:
        z.feature(t, **kw)
    z.meta.update({'levels': {'house': 0.0, 'upper': UPL, 'pool': POOL, 'passage': PASS_Y},
                   'water': {'y': WATER_Y}})
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet', 'humScale': 0.8, 'humKinds': ['troffer'],
                    'atmos': {'fog': [0.12, 0.12, 0.11], 'density': 0.008}})
    print('[house] props', len(z.props), 'lights', len(z.lights), 'rooms', len(R.rooms))


if __name__ == '__main__':
    main()
