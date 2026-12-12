"""
Tape 1, A2 continued (docs/DESIGN_V2.md §3 A2.4-6): under the writing room.

You come down through the hole in the writing room's floor onto a mattress
somebody dragged under it, in a house cellar: panelled rec room, a laundry,
a storage room, the furnace room. No hum here, only the furnace. One bulb is
lit, over the stair. A switch at the foot of the stair works.

Up the stair: a white gallery around a courtyard you can see into but not
enter, lit by an overcast sky. Oak floors, long cool strips, nothing on the
walls but the marks where frames hung. Marta camped in a bay off the west
hall. At the end of the south hall, FIRE EXIT: a concrete stair that goes UP,
and a door back into yellow rooms you have never seen (older paper, long
carpet, half the lights out). Somewhere in there the tall one throws a chair
across your path. At the far end, a gap in a wall, and a clock ticking
behind it.

Levels (the move/sight rasters are 2D, so no level sits above another):
    cellar      y = -3.0   x 2.4-14.4,  z 2.4-16.8
    stair up    -3 -> 0    x 14.4-19.2, z 9.0-10.2
    gallery     y = 0      x 19.2-45.6, z 2.4-31.2 (courtyard 27.6-38.4 x 9.6-24.0)
    fire stair  0 -> +3    x 40.8-45.6, z 31.2-38.4
    yellow      y = +3.0   x 46.8-57.6, z 2.4-39.6 and x 2.4-57.6, z 39.6-55.2

    python3 tools/zones/gallery.py
    blender -b -P tools/blender/build_zone.py -- gallery
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, NOSPAWN  # noqa: E402
from rooms import Rooms  # noqa: E402

SEED = int(os.environ.get('SEED', 5303))
rng = random.Random(SEED)

W, D = 57.6, 57.6
T = 0.15
BASE = -3.0            # cellar floor
B_CEIL = BASE + 2.3    # cellar ceiling
G_CEIL = 3.4           # gallery ceiling
UP = 3.0               # the yellow rooms' floor
U_CEIL = UP + 2.75
SHAFT = U_CEIL         # fire stair shaft ceiling
SILL, HEAD = 0.55, 2.85

# cellar rooms
REC = (6.0, 4.8, 14.4, 13.2)
STORE = (2.4, 4.8, 6.0, 13.2)
LAUNDRY = (6.0, 13.2, 10.8, 16.8)
FURNACE = (6.0, 2.4, 12.0, 4.8)
HOLE = (7.8, 8.4, 9.0, 9.8)                 # in the rec room ceiling
STAIR = (14.4, 9.0, 19.2, 10.2)             # cellar -> gallery, climbing east
# gallery rooms
VEST = (19.2, 7.2, 22.8, 12.0)
WEST = (22.8, 2.4, 27.6, 31.2)
NORTH = (27.6, 2.4, 45.6, 9.6)
EAST = (38.4, 9.6, 45.6, 24.0)
SOUTH = (27.6, 24.0, 45.6, 31.2)
BAY_A = (19.2, 13.2, 22.8, 19.2)            # Marta's camp
BAY_B = (19.2, 20.4, 22.8, 26.4)
YARD = (27.6, 9.6, 38.4, 24.0)
SKY_Y = 7.0
# fire stair
FS = (40.8, 31.2, 45.6, 38.4)
FS_DOOR = (41.1, 42.0)                      # in the south hall's south wall (z 31.2)
FS_TOP_DOOR = (31.5, 32.4)                  # in the shaft's east wall (x 45.6)
# yellow sector (Rooms lattice)
YX0, YZ0 = 2.4, 2.4


def surfaces(z):
    # cellar
    z.surface('carpet_b', bake=(98, 76, 56), tier='floor', kit='carpet_brown')
    z.surface('panel', bake=(104, 72, 46), tier='wall', kit='panel')
    z.surface('ceil_b', bake=(196, 188, 168), tier='ceiling', kit='ceiling_plain')
    z.surface('bconc', bake=(112, 116, 108), tier='floor', kit='concrete_floor')
    z.surface('cmu', bake=(196, 194, 184), tier='wall', kit='cmu')
    z.surface('joist', bake=(120, 96, 70), tier='detail', kit='wood_trim')
    z.surface('trim', bake=(150, 112, 74), tier='detail', kit='wood_trim')
    z.surface('stair_wood', bake=(132, 98, 66), tier='floor', kit='oak')
    z.surface('riser', bake=(200, 196, 186), tier='detail', kit='paint')
    z.surface('duct', bake=(150, 150, 146), tier='detail', kit='paint')
    z.surface('plenum', bake=(30, 28, 26), tier='ceiling', kit='paint')
    z.surface('rug_c', bake=(96, 62, 44), tier='detail', kit='paint')
    # gallery
    z.surface('oak', bake=(168, 124, 82), tier='floor', kit='oak')
    z.surface('oak_z', bake=(168, 124, 82), tier='floor', kit='oak_z')
    z.surface('wall_white', bake=(232, 230, 224), tier='wall', kit='wall_white')
    z.surface('ceil_white', bake=(236, 236, 232), tier='ceiling', kit='plaster')
    z.surface('frame', bake=(214, 214, 210), tier='detail', kit='paint')
    z.surface('wall_ext', bake=(214, 212, 204), tier='wall', kit='wall_ext')
    z.surface('paver', bake=(150, 148, 140), tier='floor', kit='paver')
    z.surface('gravel', bake=(124, 120, 112), tier='floor', kit='concrete')
    z.surface('kerb', bake=(170, 168, 160), tier='detail', kit='concrete_soffit')
    z.surface('sky', bake=(250, 252, 255), tier='ceiling', kit='sky')
    z.surface('bench', bake=(120, 86, 56), tier='detail', kit='wood_trim')
    # fire stair
    z.surface('stair_concrete', bake=(122, 120, 112), tier='floor', kit='stair_concrete')
    z.surface('concrete_soffit', bake=(150, 150, 146), tier='ceiling', kit='concrete_soffit')
    z.surface('rail', bake=(92, 46, 34), tier='detail', kit='paint')
    # the yellow rooms (an older paper, long carpet)
    z.surface('wall_stripe', bake=(196, 178, 104), tier='wall', kit='wall_stripe')
    z.surface('carpet_long', bake=(150, 130, 84), tier='floor', kit='carpet_long')
    z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')


# --------------------------------------------------------------------------- helpers
def ext(a, b, by=T / 2):
    """extend a segment by `by` at both ends (closes outside corners)"""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    return (ax - dx * by, az - dz * by), (bx + dx * by, bz + dz * by)


def wall(z, a, b, mat, mat_b=None, y0=0.0, y1=None, openings=None, thick=T, extend=True, **kw):
    if extend:
        a, b = ext(a, b, thick / 2)
    if openings:
        off = thick / 2 if extend else 0.0
        ops = [(o[0] + off,) + tuple(o[1:]) for o in openings]
        z.wall_with_openings(a[0], a[1], b[0], b[1], ops, mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1, **kw)
    else:
        z.wall(a[0], a[1], b[0], b[1], mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1, **kw)


def window_wall(z, a, b, wins, mat, mat_b, y1, feats, thick=T):
    """a wall with fixed windows (wins: (offset, width) along a->b): sill
    and head walls, white steel frames with a centre mullion, glass drawn by
    the game. You cannot walk through a window; you can see through it."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    lx, lz = dz, -dx
    h = thick / 2
    P = lambda t: (ax + dx * t, az + dz * t)
    t = 0.0
    segs = []
    for (off, w) in sorted(wins):
        if off > t:
            segs.append((t, off))
        t = off + w
    if t < L:
        segs.append((t, L))
    for (t0, t1) in segs:
        p0, p1 = P(t0), P(t1)
        # (the ends of a solid run close against the window reveals)
        e0 = t0 == 0.0
        e1 = abs(t1 - L) < 1e-6
        if e0:
            p0 = (p0[0] - dx * h, p0[1] - dz * h)
        if e1:
            p1 = (p1[0] + dx * h, p1[1] + dz * h)
        # (no end cap where a run reaches the corner: the perpendicular wall's
        # face covers that end, and a cap there would be coplanar with it)
        z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=0.0, y1=y1,
               ends=(not e0, not e1))
    for (off, w) in wins:
        p0, p1 = P(off), P(off + w)
        # sill (blocks walking, not sight) and head
        z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=0.0, y1=SILL, sight=False,
               ends=False)
        z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=HEAD, y1=y1, ends=False,
               raster=False)
        q = [(p0[0] + lx * h, HEAD, p0[1] + lz * h), (p1[0] + lx * h, HEAD, p1[1] + lz * h),
             (p1[0] - lx * h, HEAD, p1[1] - lz * h), (p0[0] - lx * h, HEAD, p0[1] - lz * h)]
        z._add_quad(mat, q, (0, -1, 0), 'wall', [(0, 0), (w, 0), (w, thick), (0, thick)])
        # frame: jambs, head, sill members (5 cm) and a mullion
        f = 0.05
        for tt in (off, off + w - f, off + w / 2 - f / 2):
            c0, c1 = P(tt), P(tt + f)
            xs, zs = sorted((c0[0], c1[0])), sorted((c0[1], c1[1]))
            z.box(xs[0] - abs(lx) * 0.04, SILL, zs[0] - abs(lz) * 0.04, xs[1] + abs(lx) * 0.04, HEAD,
                  zs[1] + abs(lz) * 0.04, 'frame', faces='nsew', tier='detail', raster=False)
        for (yy0, yy1) in ((SILL, SILL + f), (HEAD - f, HEAD), (2.05, 2.09)):
            xs, zs = sorted((p0[0], p1[0])), sorted((p0[1], p1[1]))
            z.box(xs[0] - abs(lx) * 0.04, yy0, zs[0] - abs(lz) * 0.04, xs[1] + abs(lx) * 0.04, yy1,
                  zs[1] + abs(lz) * 0.04, 'frame', faces='nsewtb', tier='detail', raster=False)
        feats.append(('glass', dict(a=list(p0), b=list(p1), y0=SILL + 0.05, y1=HEAD - 0.05)))


def casing(z, axis, line, a, b, head, base, nrm, mat='trim'):
    """a door casing on one face of a wall (7 cm boards, 2 cm proud)"""
    w, p = 0.07, 0.02
    s = T / 2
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


def prop(z, model, x, y, zz, yaw, fp=None, flags=SOLID, **kw):
    return z.prop(model, (x, y, zz), yaw=yaw, footprint=fp, flags=flags if fp else 0, sight=False, **kw)


# --------------------------------------------------------------------------- cellar
def cellar(z, feats):
    z.vbase = BASE
    DH = BASE + 2.03                         # door heads
    # floors and ceilings
    z.floor(*REC, y=BASE, mat='carpet_b')
    for r in (STORE, LAUNDRY, FURNACE):
        z.floor(*r, y=BASE, mat='bconc')
    z.ceiling(*REC, y=B_CEIL, mat='ceil_b', holes=[HOLE])
    for r in (STORE, LAUNDRY, FURNACE):
        z.ceiling(*r, y=B_CEIL, mat='ceil_b')
    # rec room walls: panelling inside, block behind
    x0, z0, x1, z1 = REC
    wall(z, (x0, z0), (x0, z1), 'panel', 'cmu', BASE, B_CEIL, openings=[(8.1 - z0, 0.9, DH)])          # west: storage door
    wall(z, (x0, z1), (x1, z1), 'panel', 'cmu', BASE, B_CEIL, openings=[(7.5 - x0, 1.2, DH)])          # south: laundry
    wall(z, (x1, z0), (x0, z0), 'panel', 'cmu', BASE, B_CEIL, openings=[(x1 - 11.1, 0.9, DH)])         # north: furnace
    wall(z, (x1, z1), (x1, z0), 'panel', 'panel', BASE, B_CEIL, openings=[(z1 - STAIR[3], 1.2)])        # east: the stair
    casing(z, 'v', x0, 8.1, 9.0, 2.03, BASE, +1)
    casing(z, 'h', z1, 7.5, 8.7, 2.03, BASE, -1)
    casing(z, 'h', z0, 10.2, 11.1, 2.03, BASE, +1)
    # storage, laundry, furnace (block)
    sx0, sz0, sx1, sz1 = STORE
    wall(z, (sx0, sz1), (sx0, sz0), 'cmu', 'cmu', BASE, B_CEIL)
    wall(z, (sx0, sz0), (sx1, sz0), 'cmu', 'cmu', BASE, B_CEIL, extend=False)
    wall(z, (sx1, sz1), (sx0, sz1), 'cmu', 'cmu', BASE, B_CEIL, extend=False)
    lx0, lz0, lx1, lz1 = LAUNDRY
    wall(z, (lx0, lz0), (lx0, lz1), 'cmu', 'cmu', BASE, B_CEIL)
    wall(z, (lx0, lz1), (lx1, lz1), 'cmu', 'cmu', BASE, B_CEIL)
    wall(z, (lx1, lz1), (lx1, lz0), 'cmu', 'cmu', BASE, B_CEIL)
    fx0, fz0, fx1, fz1 = FURNACE
    wall(z, (fx0, fz0), (fx1, fz0), 'cmu', 'cmu', BASE, B_CEIL)
    wall(z, (fx0, fz1), (fx0, fz0), 'cmu', 'cmu', BASE, B_CEIL)
    wall(z, (fx1, fz0), (fx1, fz1), 'cmu', 'cmu', BASE, B_CEIL)

    # joists showing in the utility rooms (a ceiling nobody finished)
    for (a, b, c, d) in (STORE, LAUNDRY, FURNACE):
        x = a + 0.2
        while x < c - 0.1:
            z.box(x - 0.025, B_CEIL - 0.2, b + 0.08, x + 0.025, B_CEIL, d - 0.08, 'joist', faces='nsewb', tier='detail',
                  raster=False)
            x += 0.4
    # a duct along the furnace room into the rec room's soffit
    z.box(6.3, B_CEIL - 0.32, 3.1, 11.7, B_CEIL - 0.04, 3.5, 'duct', faces='nsewb', tier='detail', raster=False)

    # the hole you came through: a short dark shaft, torn edges
    hx0, hz0, hx1, hz1 = HOLE
    top = B_CEIL + 1.2
    z.vquad(hx0, hz0, hx1, hz0, B_CEIL, top, 'plenum', (0, 1))
    z.vquad(hx1, hz1, hx0, hz1, B_CEIL, top, 'plenum', (0, -1))
    z.vquad(hx1, hz0, hx1, hz1, B_CEIL, top, 'plenum', (-1, 0))
    z.vquad(hx0, hz1, hx0, hz0, B_CEIL, top, 'plenum', (1, 0))
    z.hquad(hx0, hz0, hx1, hz1, top, 'plenum', up=False)
    # (a lip of ceiling board and insulation hanging into it)
    z.vquad(hx0 + 0.02, hz0 + 0.02, hx1 - 0.02, hz0 + 0.02, B_CEIL - 0.05, B_CEIL + 0.02, 'ceil_b', (0, 1), tier='detail')
    z.vquad(hx1 - 0.02, hz1 - 0.02, hx0 + 0.02, hz1 - 0.02, B_CEIL - 0.07, B_CEIL + 0.02, 'ceil_b', (0, -1), tier='detail')
    feats.append(('ceiling_hole', dict(rect=list(HOLE), y=B_CEIL)))

    # under it: a mattress somebody dragged there, bits of ceiling
    cx, cz = (hx0 + hx1) / 2, (hz0 + hz1) / 2
    prop(z, 'mattress', cx + 0.1, BASE, cz + 0.1, 0.32)
    for k in range(4):
        prop(z, 'ceiling_tile', cx + rng.uniform(-1.3, 1.3), BASE + 0.02, cz + rng.uniform(-1.2, 1.2),
             rng.uniform(0, math.pi), static=True)

    # the rec room: a couch facing a dead TV, a rug, boxes, a lamp in the corner
    z.box(7.4, BASE, 10.2, 10.4, BASE + 0.012, 12.4, 'rug_c', faces='nsewt', raster=False, tier='detail')
    prop(z, 'old_sofa', 6.65, BASE, 11.3, math.pi / 2, (2.0, 0.9))
    prop(z, 'tv_cart', 10.9, BASE, 11.3, -math.pi / 2 + 0.12, (0.8, 0.6))
    prop(z, 'floor_lamp', 6.5, BASE, 12.75, 0.4, (0.4, 0.4))
    for (bx, bz, yaw) in ((13.7, 5.5, 0.1), (13.75, 6.1, -0.2), (13.6, 5.8, 0.4), (12.9, 5.4, 0.05)):
        prop(z, 'cardboard_box', bx, BASE, bz, yaw, (0.55, 0.45))
    prop(z, 'cardboard_box', 13.7, BASE + 0.36, 5.75, 0.3)
    # storage: steel shelving along both long walls, paint cans, the recorder
    for k, zz in enumerate((5.6, 7.0, 10.6, 12.0)):
        prop(z, 'shelf_rack', sx0 + 0.32, BASE, zz, math.pi / 2, (0.5, 1.25))
    prop(z, 'shelf_rack', sx1 - 0.32, BASE, 11.4, -math.pi / 2, (0.5, 1.25))
    for k in range(5):
        # (standing on the rack's bottom and middle decks, within its length)
        prop(z, 'paint_can', sx0 + 0.3 + rng.uniform(-0.1, 0.1), BASE + (0.098 if k < 3 else 0.66),
             5.15 + k * 0.24 + rng.uniform(-0.04, 0.04), rng.uniform(0, 6.28))
    feats.append(('recorder', dict(pos=[sx0 + 0.34, 8.75], y=BASE + 1.22, yaw=math.pi / 2 + 0.2)))   # on the third deck
    prop(z, 'shelf_rack', sx0 + 0.32, BASE, 8.6, math.pi / 2, (0.5, 1.25))
    # laundry: washer, dryer, sink, water heater
    prop(z, 'washer', 6.75, BASE, 16.25, math.pi, (0.7, 0.7))
    prop(z, 'dryer', 7.5, BASE, 16.25, math.pi, (0.7, 0.7))
    prop(z, 'utility_sink', 8.6, BASE, 16.43, math.pi, (0.6, 0.55))
    prop(z, 'water_heater', 10.2, BASE, 16.2, math.pi + 0.4, (0.6, 0.6))
    # furnace room
    prop(z, 'furnace', 8.4, BASE, 3.12, 0.0, (1.0, 0.8))
    prop(z, 'cardboard_box', 11.4, BASE, 2.9, 0.3, (0.55, 0.45))

    # light: the stair bulb is on; the rec room bulb is on the switch; pull
    # chains in the storage room and the laundry; the furnace's flame window
    z.light('bulb', (16.6, 0.80 - 0.156, 9.6), size=0.06, circuit='stair_b', power=40.0, ceil=0.80)   # (the slope is at ~0.81 here)
    z.light('bulb', (10.6, B_CEIL - 0.156, 7.4), size=0.06, circuit='rec', power=60.0, live='off', ceil=B_CEIL)
    z.light('bulb', (4.2, B_CEIL - 0.156, 9.0), size=0.06, circuit='store_b', power=40.0, live='off', ceil=B_CEIL)
    z.light('bulb', (8.4, B_CEIL - 0.156, 15.0), size=0.06, circuit='laundry', power=40.0, live='off', ceil=B_CEIL)
    z.light('pilot', (8.4, BASE + 0.35, 3.42), size=0.05, circuit='pilot', power=2.5)
    feats.append(('switch', dict(id='rec', circuit='rec', pos=[x1 - T / 2 - 0.005, 10.55], normal=[-1, 0], y=BASE + 1.22)))
    feats.append(('pull', dict(id='store_b', circuit='store_b', pos=[4.2, 9.0], y=B_CEIL - 1.05)))
    feats.append(('pull', dict(id='laundry', circuit='laundry', pos=[8.4, 15.0], y=B_CEIL - 1.05)))
    z.sound('furnace', (8.4, BASE + 0.8, 3.2), kind='loop', clip='basement_loop', gain=0.55)

    # the stair up: wooden treads, white risers, panelled walls, a sloped ceiling
    a, b, c, d = STAIR
    z.stairs(a, b, c, d, BASE, 0.0, 'e', 'stair_wood', mat_riser='riser', steps=16)
    wall(z, (a, b), (c, b), 'cmu', 'panel', BASE, G_CEIL, extend=False)
    wall(z, (c, d), (a, d), 'cmu', 'panel', BASE, G_CEIL, extend=False)
    z.slope(a, b + T / 2, c, d - T / 2, B_CEIL, 2.6, 'x', 'ceil_b', up=False)
    # a handrail on the south wall (two slopes: top and front)
    hr = 0.86
    z.slope(a + 0.1, d - T / 2 - 0.07, c - 0.1, d - T / 2 - 0.02, BASE + hr + 0.0625, hr + 0.0625 - 0.0, 'x', 'trim', up=True)
    z.block(a, b, c, d, NOENTITY | NOSPAWN, sight=False)
    feats.append(('stair', dict(rect=list(STAIR), top=[c + 0.4, (b + d) / 2], bottom=[a - 0.5, (b + d) / 2],
                                y0=BASE, y1=0.0, id='cellar', surface='wood_stair')))
    for r in (REC, STORE, LAUNDRY, FURNACE):
        z.block(*r, NOSPAWN, sight=False)
        feats.append(('surface', dict(rect=list(r), surface='concrete' if r != REC else 'carpet')))
    feats.append(('surface', dict(rect=list(STAIR), surface='wood')))
    feats.append(('district', dict(name='cellar', rect=[2.4, 2.4, 14.4, 16.8])))
    feats.append(('spawn', dict(pos=[cx + 0.1, cz + 0.2], yaw=-0.6, lying=True)))
    feats.append(('checkpoint', dict(id='cellar', pos=[12.6, 9.6], yaw=-math.pi / 2)))


# --------------------------------------------------------------------------- gallery
def gallery(z, feats):
    z.vbase = 0.0
    # floors (planks along each room's length) and ceilings
    z.floor(*VEST, y=0.0, mat='oak')
    z.floor(*WEST, y=0.0, mat='oak_z')
    z.floor(*NORTH, y=0.0, mat='oak')
    z.floor(*EAST, y=0.0, mat='oak_z')
    z.floor(*SOUTH, y=0.0, mat='oak')
    z.floor(*BAY_A, y=0.0, mat='oak')
    z.floor(*BAY_B, y=0.0, mat='oak')
    for r in (VEST, WEST, NORTH, EAST, SOUTH, BAY_A, BAY_B):
        z.ceiling(*r, y=G_CEIL, mat='ceil_white')
    # the courtyard walls with their windows (white inside, render outside)
    yx0, yz0, yx1, yz1 = YARD
    wins_long = [(0.6, 2.4), (4.2, 2.4), (7.8, 2.4), (11.4, 2.4)]     # 14.4 m sides
    wins_short = [(0.6, 2.4), (4.2, 2.4), (7.8, 2.4)]                 # 10.8 m sides
    window_wall(z, (yx0, yz0), (yx0, yz1), wins_long, 'wall_ext', 'wall_white', G_CEIL, feats)
    window_wall(z, (yx1, yz0), (yx0, yz0), wins_short, 'wall_ext', 'wall_white', G_CEIL, feats)
    window_wall(z, (yx1, yz1), (yx1, yz0), wins_long, 'wall_ext', 'wall_white', G_CEIL, feats)
    window_wall(z, (yx0, yz1), (yx1, yz1), wins_short, 'wall_ext', 'wall_white', G_CEIL, feats)
    # outer walls of the ring (white inside; nothing outside)
    wx0, wz0, wx1, wz1 = WEST
    # west wall: the vestibule (wide), the two bays, solid between
    wall(z, (wx0, wz1), (wx0, wz0), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(wz1 - BAY_B[3] + 0.6, 4.8, 2.9), (wz1 - BAY_A[3] + 0.6, 4.8, 2.9),
                   (wz1 - 10.8, 2.4, 2.8)])
    wall(z, (wx0, wz0), (NORTH[2], wz0), 'wall_white', 'wall_white', 0.0, G_CEIL)                 # north
    wall(z, (NORTH[2], wz0), (NORTH[2], SOUTH[3]), 'wall_white', 'wall_white', 0.0, G_CEIL)       # east
    wall(z, (SOUTH[2], SOUTH[3]), (wx0, SOUTH[3]), 'cmu', 'wall_white', 0.0, G_CEIL,              # south (shaft behind)
         openings=[(SOUTH[2] - FS_DOOR[1], FS_DOOR[1] - FS_DOOR[0], 2.13)])
    # the hall corners: wide openings between the west hall and the north and
    # south halls (pilasters), likewise for the east hall
    wall(z, (YARD[0], wz0), (YARD[0], YARD[1]), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(0.45, 6.3, 2.95)], extend=False)
    wall(z, (YARD[0], YARD[3]), (YARD[0], wz1), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(0.45, 6.3, 2.95)], extend=False)
    wall(z, (YARD[2], YARD[1]), (NORTH[2], YARD[1]), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(0.45, 6.3, 2.95)], extend=False)
    wall(z, (YARD[2], YARD[3]), (NORTH[2], YARD[3]), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(0.45, 6.3, 2.95)], extend=False)
    # vestibule and bays
    vx0, vz0, vx1, vz1 = VEST
    wall(z, (vx0, vz1), (vx0, vz0), 'wall_white', 'wall_white', 0.0, G_CEIL,
         openings=[(vz1 - STAIR[3], STAIR[3] - STAIR[1], 2.6)])
    wall(z, (vx0, vz0), (vx1, vz0), 'wall_white', 'wall_white', 0.0, G_CEIL, extend=False)
    wall(z, (vx1, vz1), (vx0, vz1), 'wall_white', 'wall_white', 0.0, G_CEIL, extend=False)
    for (bx0, bz0, bx1, bz1) in (BAY_A, BAY_B):
        wall(z, (bx0, bz1), (bx0, bz0), 'wall_white', 'wall_white', 0.0, G_CEIL)
        wall(z, (bx0, bz0), (bx1, bz0), 'wall_white', 'wall_white', 0.0, G_CEIL, extend=False)
        wall(z, (bx1, bz1), (bx0, bz1), 'wall_white', 'wall_white', 0.0, G_CEIL, extend=False)

    # the courtyard: paving, a kerb, two planters of gravel with nothing in
    # them, a bench; render walls up to the roof line; the sky
    z.floor(*YARD, y=0.0, mat='paver')
    for (px0, pz0, px1, pz1) in ((29.4, 12.0, 31.8, 13.2), (34.2, 20.4, 36.6, 21.6)):
        z.box(px0, 0.0, pz0, px1, 0.48, pz1, 'kerb', faces='nsewt', tier='module', flags=SOLID, sight=False)
        z.hquad(px0 + 0.08, pz0 + 0.08, px1 - 0.08, pz1 - 0.08, 0.485, 'gravel', up=True, tier='detail')
    prop(z, 'gallery_bench', 33.0, 0.0, 16.65, 0.0, (1.6, 0.45))
    h = T / 2
    z.vquad(yx0 + h, yz1 - h, yx0 + h, yz0 + h, G_CEIL, SKY_Y, 'wall_ext', (1, 0))
    z.vquad(yx0 + h, yz0 + h, yx1 - h, yz0 + h, G_CEIL, SKY_Y, 'wall_ext', (0, 1))
    z.vquad(yx1 - h, yz0 + h, yx1 - h, yz1 - h, G_CEIL, SKY_Y, 'wall_ext', (-1, 0))
    z.vquad(yx1 - h, yz1 - h, yx0 + h, yz1 - h, G_CEIL, SKY_Y, 'wall_ext', (0, -1))
    z.hquad(yx0 + h, yz0 + h, yx1 - h, yz1 - h, SKY_Y, 'sky', up=False)
    z.light('sky', ((yx0 + yx1) / 2, SKY_Y - 0.05, (yz0 + yz1) / 2), size=(yx1 - yx0 - 0.3, yz1 - yz0 - 0.3),
            dir=(0, -1, 0), circuit='sky')
    z.block(*YARD, SOLID, sight=False)
    z.sound('yard', ((yx0 + yx1) / 2, 2.0, (yz0 + yz1) / 2), kind='loop', clip='outdoor_night_loop', gain=0.12)

    # long cool strips down the middle of every hall, a few dead
    def strips(x0, z0, x1, z1, along):
        if along == 'z':
            x = (x0 + x1) / 2
            zz = z0 + 1.8
            while zz < z1 - 1.0:
                st = 'on' if rng.random() > 0.12 else ('off' if rng.random() < 0.6 else 'flicker')
                z.light('linear', (x, G_CEIL - 0.03, zz), size=(1.5, 0.18), yaw=math.pi / 2, state=st, power=30.0,
                        ceil=G_CEIL)
                zz += 2.4
        else:
            zz = (z0 + z1) / 2
            x = x0 + 1.8
            while x < x1 - 1.0:
                st = 'on' if rng.random() > 0.12 else ('off' if rng.random() < 0.6 else 'flicker')
                z.light('linear', (x, G_CEIL - 0.03, zz), size=(1.5, 0.18), state=st, power=30.0, ceil=G_CEIL)
                x += 2.4
    strips(*WEST, 'z')
    strips(*EAST, 'z')
    strips(NORTH[0] - 4.8 + 4.8, NORTH[1], NORTH[2], NORTH[3], 'x')
    strips(SOUTH[0], SOUTH[1], SOUTH[2], SOUTH[3], 'x')
    z.light('linear', ((VEST[0] + VEST[2]) / 2, G_CEIL - 0.03, (VEST[1] + VEST[3]) / 2), size=(1.5, 0.18),
            yaw=math.pi / 2, power=26.0, ceil=G_CEIL)
    z.light('linear', ((BAY_B[0] + BAY_B[2]) / 2, G_CEIL - 0.03, (BAY_B[1] + BAY_B[3]) / 2), size=(1.5, 0.18),
            yaw=math.pi / 2, power=26.0, state='off', ceil=G_CEIL)
    # (Marta's bay: her lamp on the floor, pointed at the wall she drew on)
    ax0, az0, ax1, az1 = BAY_A
    z.light('work_lamp', (ax1 - 0.9, 0.55, az0 + 1.1), size=0.12, dir=(-0.82, 0.18, 0.55), angle=1.25,
            circuit='camp_g', power=90.0)

    # benches; the marks where frames hung; the camp
    prop(z, 'gallery_bench', 33.0, 0.0, 6.6, 0.0, (1.6, 0.45))
    prop(z, 'gallery_bench', 41.6, 0.0, 16.8, math.pi / 2, (1.6, 0.45))
    prop(z, 'gallery_bench', 20.4, 0.0, 23.4, math.pi / 2, (1.6, 0.45))
    for (x, zz, nx, nz, w, hh) in ((30.0, 2.4 + h, 0, 1, 1.2, 0.9), (34.8, 2.4 + h, 0, 1, 2.0, 1.4),
                                   (40.2, 2.4 + h, 0, 1, 0.9, 1.2), (NORTH[2] - h, 5.4, -1, 0, 1.6, 1.1),
                                   (NORTH[2] - h, 13.8, -1, 0, 1.0, 1.3), (NORTH[2] - h, 20.4, -1, 0, 1.4, 1.0),
                                   (31.8, SOUTH[3] - h, 0, -1, 1.8, 1.2), (37.2, SOUTH[3] - h, 0, -1, 1.1, 0.8),
                                   (BAY_B[0] + h, 23.4, 1, 0, 1.6, 1.2), (WEST[0] + h, 4.8, 1, 0, 0.8, 1.0),
                                   (WEST[0] + h, 28.8, 1, 0, 1.3, 0.9)):
        feats.append(('frame_mark', dict(pos=[x, zz], normal=[nx, nz], y=1.55 + rng.uniform(-0.1, 0.1), w=w, h=hh,
                                         seed=rng.randrange(1 << 20))))
    # Marta's camp: mat, case, the empty spool, the lamp, her log, a battery
    prop(z, 'sleeping_mat', ax0 + 1.0, 0.0, az0 + 3.2, math.pi / 2 + 0.1)
    prop(z, 'flight_case', ax0 + 2.3, 0.0, az0 + 1.0, 0.35, (0.7, 0.5))
    prop(z, 'rope_spool', ax0 + 2.8, 0.0, az0 + 4.9, 1.2, (0.4, 0.4))
    # her notebook open on the mat where she slept; the battery on the case
    # ("1 battery on the case"), well apart so you pick up the one you aim at
    feats.append(('log_note', dict(pos=[ax0 + 1.05, az0 + 2.35], y=0.004, yaw=0.3)))
    feats.append(('battery', dict(pos=[ax0 + 2.38, az0 + 1.02], y=0.252)))
    feats.append(('wall_map', dict(id='gallery', pos=[ax0 + h, (az0 + az1) / 2], normal=[1, 0], y=1.55, w=2.2, h=1.5,
                                   seed=rng.randrange(1 << 20))))
    feats.append(('gallery_camp', dict(pos=[ax0 + 1.8, (az0 + az1) / 2], id='gallery')))
    feats.append(('checkpoint', dict(id='gallery', pos=[ax1 + 1.2, (az0 + az1) / 2], yaw=-math.pi / 2)))

    # FIRE EXIT at the end of the south hall
    fx = (FS_DOOR[0] + FS_DOOR[1]) / 2
    feats.append(('fire_door', dict(id='gexit', pos=[fx, SOUTH[3]], y=0.0, normal=[0, -1], sign='fire',
                                    width=FS_DOOR[1] - FS_DOOR[0], rect=[FS_DOOR[0], SOUTH[3] - T / 2, FS_DOOR[1], SOUTH[3] + T / 2])))
    z.light('exit_sign', (fx, 2.55, SOUTH[3] - 0.3), size=(0.30, 0.16), dir=(0, 0, -1), circuit='emergency',
            fixture='exit_sign_pendant')
    for r in (VEST, WEST, NORTH, EAST, SOUTH, BAY_A, BAY_B):
        z.block(*r, NOSPAWN, sight=False)
        feats.append(('surface', dict(rect=list(r), surface='wood')))
    feats.append(('district', dict(name='gallery', rect=[19.2, 2.4, 45.6, 31.2])))


# --------------------------------------------------------------------------- the fire stair (up)
def fire_stair(z, feats):
    x0, z0, x1, z1 = FS
    t = 0.2
    i0, i1, k0, k1 = x0 + t / 2, x1 - t / 2, z0 + t / 2, z1 - t / 2      # inside faces
    core = (42.3, k0, 44.1, 35.0)
    # shaft walls (block), the gallery door in the north wall, the top door in the east wall
    z.vbase = 0.0
    wall(z, (x0, z1), (x0, z0), 'cmu', 'cmu', 0.0, SHAFT, thick=t, extend=False)                 # west (stops at the gallery wall)
    wall(z, (x1, z1), (x0, z1), 'cmu', 'cmu', 0.0, SHAFT, thick=t)                               # south
    wall(z, (x0, z0), (x1, z0), 'wall_white', 'cmu', G_CEIL, SHAFT, thick=t, extend=False, raster=False)   # north, upper
    z.vbase = 0.0
    wall(z, (x1, z0), (x1, z1), 'cmu', 'cmu', 0.0, SHAFT, thick=t,
         openings=[(FS_TOP_DOOR[0] - z0, FS_TOP_DOOR[1] - FS_TOP_DOOR[0], UP + 2.13)])
    # the core between the flights
    z.box(core[0], 0.0, core[1], core[2], SHAFT, core[3], 'cmu', faces='nsew', tier='module')
    # landings and flights
    z.floor(i0, k0, core[0], 32.6, y=0.0, mat='stair_concrete')                    # bottom landing
    z.stairs(i0, 32.6, core[0], 35.0, 0.0, 1.5, 's', 'stair_concrete', steps=8)
    z.floor(i0, 35.0, i1, k1, y=1.5, mat='stair_concrete')                         # mid landing
    z.vquad(i0, 35.0, i1, 35.0, 0.0, 1.5, 'concrete_soffit', (0, -1), tier='module')   # (its front, under flight 1's end)
    z.stairs(core[2], 32.6, i1, 35.0, 1.5, UP, 'n', 'stair_concrete', steps=8)
    z.floor(core[2], k0, i1, 32.6, y=UP, mat='stair_concrete')                     # top landing
    # the top landing's slab edge and the flight's side, seen from below
    z.vquad(core[2], 32.6, core[2], k0, 0.0, UP, 'cmu', (-1, 0), tier='module')
    z.ceiling(i0, k0, i1, k1, y=SHAFT, mat='concrete_soffit')
    # (below the top door: wall, under the top landing)
    z.wall(x1, FS_TOP_DOOR[0], x1, FS_TOP_DOOR[1], mat='cmu', mat_b='cmu', thick=t, y0=0.0, y1=UP, ends=False,
           raster=False)
    # red steel handrails along the flights (on the walls)
    z.slope(i0 + 0.02, 32.6, i0 + 0.07, 35.0, 0.92, 1.5 + 0.92, 'z', 'rail', up=True)
    z.slope(i1 - 0.07, 32.6, i1 - 0.02, 35.0, UP + 0.92, 1.5 + 0.92, 'z', 'rail', up=True)
    # bulkheads: bottom landing, mid landing, top landing
    z.light('bulkhead', (i0 + 0.09, 2.3, 31.9), size=(0.28, 0.14), dir=(1, 0, 0), power=18.0, circuit='fs',
            mount=[i0, 2.3, 31.9])
    z.light('bulkhead', ((i0 + i1) / 2, 1.5 + 2.2, k1 - 0.09), size=(0.28, 0.14), dir=(0, 0, -1), power=18.0,
            circuit='fs', state='flicker', mount=[(i0 + i1) / 2, 1.5 + 2.2, k1])
    z.light('bulkhead', (core[2] + 0.09, UP + 2.25, 31.95), size=(0.28, 0.14), dir=(1, 0, 0), power=16.0,
            circuit='fs', mount=[core[2], UP + 2.25, 31.95])
    # the door at the top, into the yellow (locks behind you)
    tz = (FS_TOP_DOOR[0] + FS_TOP_DOOR[1]) / 2
    feats.append(('fire_door', dict(id='gtop', pos=[x1, tz], y=UP, normal=[-1, 0],
                                    width=FS_TOP_DOOR[1] - FS_TOP_DOOR[0], rect=[x1 - t / 2, FS_TOP_DOOR[0], x1 + t / 2, FS_TOP_DOOR[1]])))
    # the short passage beyond it (through the thickness of the building)
    px0, px1 = x1 + t / 2, 46.8 - 0.1
    z.vbase = UP
    z.floor(px0, 31.2, 46.8, 32.4, y=UP, mat='carpet_long')          # (on under the doorway: no gap at the threshold)
    z.ceiling(px0, 31.2, px1, 32.4, y=U_CEIL, mat='ceil_t')
    z.vquad(px1, 31.2, px0, 31.2, UP, U_CEIL, 'wall_stripe', (0, 1))
    z.vquad(px0, 32.4, px1, 32.4, UP, U_CEIL, 'wall_stripe', (0, -1))
    z.block(px0, 31.2 - 0.3, px1, 31.2, SOLID, sight=True)
    z.block(px0, 32.4, px1, 32.4 + 0.3, SOLID, sight=True)
    z.vbase = 0.0
    z.block(x0, z0, x1, z1, NOENTITY | NOSPAWN, sight=False)
    z.block(*core[:2], *core[2:], SOLID, sight=True)
    feats.append(('stair', dict(rect=[x0, z0, x1, z1], top=[core[2] + 0.7, 31.95], bottom=[i0 + 0.7, 31.95],
                                y0=0.0, y1=UP, id='fire_up')))
    feats.append(('surface', dict(rect=list(FS), surface='concrete')))
    feats.append(('district', dict(name='fire_stair', rect=list(FS))))
    feats.append(('checkpoint', dict(id='fire_stair', pos=[i0 + 0.7, 32.0], yaw=math.pi)))


# --------------------------------------------------------------------------- the yellow rooms
def yellow(z, feats):
    R = Rooms(z, x0=YX0, z0=YZ0, w=46, h=44, base=UP, height=U_CEIL - UP)
    kw = dict(wall='wall_stripe', floor='carpet_long', ceiling='ceil_t')
    # east strip x 46.8-57.6 (cells 37-45), z 2.4-39.6 (cells 0-30); south strip z 39.6-55.2 (cells 31-43)
    entry = R.room(37, 23, 4, 4, tag='entry', **kw)                 # x 46.8-51.6, z 30.0-34.8
    east = R.bsp_around(rng, 37, 0, 9, 31, [(37, 23, 4, 4)], mn=3, mx=6, pstop=0.35, **kw)
    gap_room = R.room(0, 35, 4, 5, tag='gap', **kw)                   # x 2.4-7.2, z 44.4-50.4 (the far end)
    south = R.bsp_around(rng, 0, 31, 46, 13, [(0, 35, 4, 5)], mn=3, mx=7, pstop=0.3, **kw)
    R.build()
    # the passage from the fire stair comes in through the entry room's west wall
    R.opening('v', 46.8, 31.2, 32.4, head=2.2)
    # the gap: a split in the far west wall of the last room
    gx0, gz0, gx1, gz1 = R.rect(gap_room)
    gz = round(((gz0 + gz1) / 2) / 0.15) * 0.15
    # (0.6 m: tight, but a body gets through without hunting for the spot)
    R.opening('v', gx0, gz - 0.3, gz + 0.3)
    ids = [entry, gap_room] + east + south
    R.connect(rng, ids=ids, extra=0.3)
    R.emit()
    R.troffers(rng, on=0.42, flick=0.08, off=0.4, power=50.0, circuit='main')
    # the route from the entry to the gap, and a corner on it for the chair
    route = R.path(entry, gap_room) or []
    feats.append(('yellow_entry', dict(rect=list(R.rect(entry)))))
    if len(route) >= 4:
        k = max(2, len(route) // 3)
        room, d = route[k]
        nxt = route[k + 1][0] if k + 1 < len(route) else gap_room
        cx, cz = R.centre(room)
        dx = (d['lo'] + d['hi']) / 2 if d['axis'] == 'h' else d['line']
        dz = d['line'] if d['axis'] == 'h' else (d['lo'] + d['hi']) / 2
        feats.append(('chair_throw', dict(door=[dx, dz], axis=d['axis'], width=d['hi'] - d['lo'],
                                          room=list(R.rect(room)), next=list(R.rect(nxt)), centre=[cx, cz])))
    feats.append(('yellow_route', dict(points=[list(R.centre(r)) for r, _ in route] + [list(R.centre(gap_room))])))
    # beyond the split: a narrow gap between two walls, panelled on the far
    # side (somebody's house), warm light, a clock ticking
    z.vbase = UP
    cx0 = 0.6
    # (floor and ceiling run on into the split, to the room's own at gx0)
    z.floor(cx0, gz - 0.6, gx0, gz + 0.6, y=UP, mat='carpet_b')
    z.ceiling(cx0, gz - 0.6, gx0, gz + 0.6, y=U_CEIL, mat='ceil_b')
    z.vquad(gx0 - 0.1, gz - 0.6, cx0, gz - 0.6, UP, U_CEIL, 'panel', (0, 1))
    z.vquad(cx0, gz + 0.6, gx0 - 0.1, gz + 0.6, UP, U_CEIL, 'panel', (0, -1))
    z.vquad(cx0, gz - 0.6, cx0, gz + 0.6, UP, U_CEIL, 'panel', (1, 0))
    z.block(cx0 - 0.3, gz - 0.9, gx0 - 0.1, gz - 0.6, SOLID, sight=True)
    z.block(cx0 - 0.3, gz + 0.6, gx0 - 0.1, gz + 0.9, SOLID, sight=True)
    z.block(cx0 - 0.3, gz - 0.6, cx0, gz + 0.6, SOLID, sight=True)
    feats.append(('gap', dict(pos=[gx0, gz], normal=[1, 0], y=UP, h=U_CEIL - UP, half=R.T / 2,
                              rect=[cx0, gz - 0.6, gx0 + 0.3, gz + 0.6])))
    # the house (tools/zones/house.py) carries these metres of crawl too
    feats.append(('connector', dict(id='gallery_house', to='house', frame=[gx0, UP, gz, 0.0],
                                    rect=[cx0, gz - 0.6, gx0 + 0.3, gz + 0.6])))
    z.light('bulb', (cx0 + 0.6, U_CEIL - 0.156, gz), size=0.05, circuit='gap', power=14.0, color=(1.0, 0.8, 0.55),
            ceil=U_CEIL)
    z.sound('clock', (cx0 + 0.4, UP + 1.2, gz), kind='beacon', clip='clock_tick_loop', gain=0.7)
    z.block(cx0, gz - 0.6, gx0 + 0.3, gz + 0.6, NOENTITY | NOSPAWN, sight=False)
    # the walls' rasters run a little into the split: clear it to its full
    # width, so you squeeze through rather than hunt for the one spot that fits
    z.unblock(gx0 - 0.25, gz - 0.3, gx0 + 0.25, gz + 0.3, SOLID)
    feats.append(('district', dict(name='yellow', rect=[2.4, 2.4, 57.6, 55.2])))
    feats.append(('checkpoint', dict(id='yellow', pos=[47.6, 31.8], yaw=-math.pi / 2)))
    return R, entry, gap_room


def main():
    z = Zone('gallery', kind='rooms', size=(W, D), wrap=False, ceil=G_CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    cellar(z, feats)
    gallery(z, feats)
    fire_stair(z, feats)
    R, entry, gap_room = yellow(z, feats)
    for t, kw in feats:
        z.feature(t, **kw)
    z.meta.update({'base': BASE, 'levels': {'cellar': BASE, 'gallery': 0.0, 'yellow': UP}})
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet', 'humScale': 0.9, 'humKinds': ['troffer', 'linear'],
                    'atmos': {'fog': [0.13, 0.13, 0.12], 'density': 0.008}})
    print('[gallery] props', len(z.props), 'lights', len(z.lights), 'rooms', len(R.rooms))


if __name__ == '__main__':
    main()
