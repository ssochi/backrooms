"""
Tape 1, A4 (docs/DESIGN_V2.md §3 A4): the pits.

Out of the house's service passage through a split in the wall: a small lit
vestibule, then a hall of papered pillars that is almost entirely dark. The
expedition crossed it and left green glow sticks on the floor. A boarded
doorway at the far side; behind it a lit room whose floor is a grid of square
pits, crossed by the expedition's plank walkway, a wooden door with green
light at its cracks on the far side. Halfway, a plank gives.

Down the chute: an office floor (carpet tiles, cubicles, phones), a long
window onto a street that is indoors and lit red, three house fronts across
it, the middle one's door open. Back up the chute on Marta's rope: the far
side of the pit room, the green door, a room that went wrong, a vent.

Levels (the move/sight rasters are 2D, so nothing sits above anything else):
    vestibule, pillar hall, pit room, warped room   y = 0   (north half, z < 32)
    offices, street, the house behind the facade    y = -6  (south half, z > 40)

The vestibule's split is the house's passage end (connector 'house_pits'):
house (42.0, 0.9, 42.0) is (2.4, 0.0, 6.6) here, same heading (east).

    python3 tools/zones/pits.py
    blender -b -P tools/blender/build_zone.py -- pits
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, PIT, CROUCH, NOSPAWN  # noqa: E402

SEED = int(os.environ.get('SEED', 5303))
rng = random.Random(SEED)

W, D = 76.8, 76.8
T = 0.15
CEIL = 2.75
PH_CEIL = 3.0

VB = (2.4, 4.8, 7.2, 8.4)              # vestibule (lit)
SPLIT_Z = (6.48, 6.72)                 # the split in its west wall (x 2.4)
VB_OPEN = (5.4, 7.8)                   # z, into the pillar hall (x 7.2)
PH = (7.2, 2.4, 40.8, 31.2)            # pillar hall (dark)
BOARD_Z = (18.6, 19.8)                 # the boarded doorway (x 40.8)
BOARD_HEAD = 2.2
PR = (40.8, 9.6, 60.0, 28.8)           # pit room
GREEN_Z = (18.75, 19.65)               # the green door (x 60.0)
WR = (60.0, 7.2, 74.4, 31.2)           # warped room
VENT_Z = (18.9, 19.5)                  # the vent (x 74.4), 0.45 high

# the pit grid: 7 columns x 9 rows, 0.3 m of floor between pits (too narrow
# to stand on); rows run wall to wall
PIT_X0, PIT_SX, PIT_GAP, NCOL = 42.9, 1.8, 0.3, 7
PIT_Z0, PIT_SZ, NROW = PR[1] + T / 2, 1.85, 9
PIT_DEPTH = 3.4
ISLANDS = {(1, 4), (1, 2), (3, 2), (3, 4), (5, 4)}
# the walkway: planks across these pits ('x' = along x), in walking order
WALK = [((0, 4), 'x'), ((1, 3), 'z'), ((2, 2), 'x'), ((3, 3), 'z'), ((4, 4), 'x'), ((6, 4), 'x')]
SNAP = (4, 4)                          # pit 9: its plank gives
ROPE_PIT = (6, 6)                      # Marta's rope goes down this one
PIT_NUMBERS = {(0, 4): 4, (1, 3): 5, (2, 2): 6, (3, 3): 8, (4, 4): 9, (6, 4): 11, (6, 6): 12,
               (0, 3): 3, (2, 4): 7, (4, 3): 10, (0, 5): 2, (1, 5): 1}

OFF_Y = -6.0
OF_CEIL = OFF_Y + 2.7
OF = (2.4, 40.8, 31.2, 60.0)           # the office floor
PRIV_X = 7.2                           # private offices along the west wall (x 2.4-7.2)
SC = (26.4, 40.8, 31.2, 44.4)          # supply closet: the chute comes out here
SC_DOOR = (42.0, 43.0)                 # z, in its west wall (x 26.4)
CHUTE_Z = (42.15, 43.05)               # the chute mouth in the closet's east wall (x 31.2)
EXIT_X = (16.8, 18.6)                  # glass doors in the window wall (z 60.0)
SILL, HEAD = 0.8, 2.4                  # window sill / head above the office floor
ST = (2.4, 60.0, 40.8, 76.8)           # the street
WALK_N = (60.0, 62.4)                  # near pavement (z)
ROAD = (62.4, 69.6)
WALK_S = (69.6, 72.0)
FRONT_Z = 73.2                         # house fronts
KERB = 0.12
SKY_Y = OFF_Y + 9.0
HOUSES = (9.6, 21.6, 33.6)             # facade centres (x); the middle one is open
MH = (19.2, FRONT_Z, 24.0, 76.8)       # behind the middle facade: a dark hall
PORCH = 0.36


def pit_rect(i, j):
    x0 = PIT_X0 + i * (PIT_SX + PIT_GAP)
    z0 = PIT_Z0 + j * (PIT_SZ + PIT_GAP)
    return (x0, z0, x0 + PIT_SX, z0 + PIT_SZ)


def pit_centre(i, j):
    r = pit_rect(i, j)
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def surfaces(z):
    # Level 0 paper and carpet
    z.surface('wall_y', bake=(206, 192, 118), tier='wall', kit='wall_l0')
    z.surface('wall_wet', bake=(190, 176, 110), tier='wall', kit='wall_wet')
    z.surface('carpet', bake=(150, 136, 84), tier='floor', kit='carpet_l0')
    z.surface('carpet_wet', bake=(112, 100, 66), tier='floor', kit='carpet_wet')
    z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')
    z.surface('plenum', bake=(30, 28, 26), tier='ceiling', kit='paint')
    z.surface('pit', bake=(46, 42, 34), tier='wall', kit='paint')
    z.surface('pit_floor', bake=(10, 10, 9), tier='floor', kit='paint')
    z.surface('board', bake=(132, 104, 72), tier='detail', kit='wood_trim')
    # the warped room: the same paper pulled sideways
    z.surface('wall_stretch', bake=(204, 188, 112), tier='wall', kit='wall_stretch')
    z.surface('ceil_w', bake=(190, 184, 150), tier='ceiling', kit='ceiling_plain')
    # offices
    z.surface('carpet_tile', bake=(86, 96, 110), tier='floor', kit='carpet_tile')
    z.surface('wall_office', bake=(206, 204, 194), tier='wall', kit='wall_office')
    z.surface('ceil_o', bake=(212, 212, 206), tier='ceiling', kit='ceiling_office')
    z.surface('mullion', bake=(70, 62, 54), tier='detail', kit='paint')
    z.surface('sill', bake=(150, 146, 136), tier='detail', kit='paint')
    z.surface('steel', bake=(120, 122, 120), tier='detail', kit='paint')
    # the street
    z.surface('asphalt', bake=(74, 74, 72), tier='floor', kit='asphalt')
    z.surface('paver', bake=(150, 148, 140), tier='floor', kit='paver')
    z.surface('kerb', bake=(170, 168, 160), tier='detail', kit='concrete_soffit')
    z.surface('verge', bake=(96, 92, 80), tier='floor', kit='concrete_floor')
    z.surface('wall_ext', bake=(170, 160, 150), tier='wall', kit='wall_ext')
    z.surface('sky_red', bake=(40, 6, 4), tier='ceiling', kit='sky_red')
    # the hall behind the open front door
    z.surface('wall_hall', bake=(150, 128, 104), tier='wall', kit='wall_beige')
    z.surface('floor_hall', bake=(96, 70, 48), tier='floor', kit='oak')


# --------------------------------------------------------------------------- helpers
def ext(a, b, by=T / 2):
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


def obox(z, c, u, v, w, hu, hv, hw, mat, tier='detail'):
    """an oriented box: centre c, unit axes u v w (u along its length), half
    sizes; all six faces (for boards nailed at an angle)"""
    def P(su, sv, sw):
        return tuple(c[k] + u[k] * su * hu + v[k] * sv * hv + w[k] * sw * hw for k in range(3))
    faces = (
        ((+1, -1, -1), (+1, +1, -1), (+1, +1, +1), (+1, -1, +1), u, 2 * hv, 2 * hw),
        ((-1, -1, +1), (-1, +1, +1), (-1, +1, -1), (-1, -1, -1), tuple(-a for a in u), 2 * hv, 2 * hw),
        ((-1, +1, -1), (-1, +1, +1), (+1, +1, +1), (+1, +1, -1), v, 2 * hw, 2 * hu),
        ((-1, -1, +1), (-1, -1, -1), (+1, -1, -1), (+1, -1, +1), tuple(-a for a in v), 2 * hw, 2 * hu),
        ((-1, -1, +1), (+1, -1, +1), (+1, +1, +1), (-1, +1, +1), w, 2 * hu, 2 * hv),
        ((+1, -1, -1), (-1, -1, -1), (-1, +1, -1), (+1, +1, -1), tuple(-a for a in w), 2 * hu, 2 * hv),
    )
    for (a, b, cc, d, n, lu, lv) in faces:
        z._add_quad(mat, [P(*a), P(*b), P(*cc), P(*d)], n, tier, [(0, 0), (lu, 0), (lu, lv), (0, lv)])


def troffer_grid(z, rect, y, states, circuit, power=55.0, color=None, skip=None):
    """troffers at the 2.4 m cell centres inside rect; states(cx, cz) -> state"""
    x0, z0, x1, z1 = rect
    out = []
    for cj in range(int(math.floor(z0 / 2.4)), int(math.ceil(z1 / 2.4))):
        for ci in range(int(math.floor(x0 / 2.4)), int(math.ceil(x1 / 2.4))):
            cx, cz = (ci + 0.5) * 2.4, (cj + 0.5) * 2.4
            if not (x0 + 0.65 <= cx <= x1 - 0.65 and z0 + 0.65 <= cz <= z1 - 0.65):
                continue
            if skip and skip(cx, cz):
                continue
            st = states(cx, cz)
            out.append(z.light('troffer', (cx, y - 0.012, cz), size=(1.2, 1.2), state=st, circuit=circuit,
                               power=power, color=color, cell=[ci, cj]))
    return out


def prop(z, model, x, y, zz, yaw, fp=None, flags=SOLID, **kw):
    return z.prop(model, (x, y, zz), yaw=yaw, footprint=fp, flags=flags if fp else 0, sight=False, **kw)


def face(dx, dz):
    """three.js yaw so that a model's front (+z) faces (dx, dz)"""
    return math.atan2(dx, dz)


# --------------------------------------------------------------------------- north: y = 0
def vestibule(z, feats):
    """the split lets you out into a small lit room; its east side opens on
    the dark"""
    x0, z0, x1, z1 = VB
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet')
    z.ceiling(x0, z0, x1, z1, y=CEIL, mat='ceil_t')
    wall(z, (x0, z0), (x1, z0), 'wall_y', 'wall_y')
    wall(z, (x1, z1), (x0, z1), 'wall_y', 'wall_y')
    wall(z, (x0, z1), (x0, z0), 'wall_y', 'wall_y', openings=[(z1 - SPLIT_Z[1], SPLIT_Z[1] - SPLIT_Z[0])])
    # the split: a dark gap a hand wide, the passage's last metre behind it
    sx = x0 - 0.9
    z.floor(sx, SPLIT_Z[0] - 0.12, x0, SPLIT_Z[1] + 0.12, y=0.0, mat='plenum')
    z.ceiling(sx, SPLIT_Z[0] - 0.12, x0, SPLIT_Z[1] + 0.12, y=2.4, mat='plenum')
    z.vquad(sx, SPLIT_Z[0] - 0.12, x0 - T / 2, SPLIT_Z[0] - 0.12, 0.0, 2.4, 'plenum', (0, 1))
    z.vquad(x0 - T / 2, SPLIT_Z[1] + 0.12, sx, SPLIT_Z[1] + 0.12, 0.0, 2.4, 'plenum', (0, -1))
    z.vquad(sx, SPLIT_Z[1] + 0.12, sx, SPLIT_Z[0] - 0.12, 0.0, 2.4, 'plenum', (1, 0))
    z.block(sx, SPLIT_Z[0] - 0.12, x0 - T / 2, SPLIT_Z[1] + 0.12, SOLID | NOENTITY, sight=True)
    z.light('troffer', ((x0 + x1) / 2, CEIL - 0.012, (z0 + z1) / 2), size=(1.2, 1.2), state='on', circuit='vb',
            power=50.0)
    feats.append(('connector', dict(id='house_pits', to='house', frame=[x0, 0.0, (SPLIT_Z[0] + SPLIT_Z[1]) / 2, 0.0],
                                    rect=[x0 - 0.6, SPLIT_Z[0] - 0.3, x0 + 0.4, SPLIT_Z[1] + 0.3])))
    feats.append(('arrive', dict(pos=[x0 + 0.7, (SPLIT_Z[0] + SPLIT_Z[1]) / 2], yaw=-math.pi / 2)))
    feats.append(('checkpoint', dict(id='pits', pos=[x0 + 1.2, (z0 + z1) / 2], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='vestibule', rect=list(VB))))


def pillar_hall(z, feats):
    """33.6 x 28.8 m of papered pillars on a 4.8 m grid, nearly all of it
    dark; the expedition's glow sticks across it"""
    x0, z0, x1, z1 = PH
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet')
    z.ceiling(x0, z0, x1, z1, y=PH_CEIL, mat='ceil_t')
    wall(z, (x1, z0), (x0, z0), 'wall_y', 'wall_y', y1=PH_CEIL)                              # north
    wall(z, (x0, z1), (x1, z1), 'wall_y', 'wall_y', y1=PH_CEIL)                              # south
    wall(z, (x0, z0), (x0, z1), 'wall_y', 'wall_y', y1=PH_CEIL,                              # west (vestibule)
         openings=[(VB_OPEN[0] - z0, VB_OPEN[1] - VB_OPEN[0], 2.4)])
    # east: the boarded doorway into the pit room (the pit room's west wall too)
    wall(z, (x1, z1), (x1, z0), 'wall_y', 'wall_y', y1=PH_CEIL,
         openings=[(z1 - BOARD_Z[1], BOARD_Z[1] - BOARD_Z[0], BOARD_HEAD)])
    # the pillars: 0.9 m square, a few of them 1.2; one is missing
    pillars = []
    for i in range(7):
        for j in range(6):
            cx, cz = 9.6 + 4.8 * i, 4.8 + 4.8 * j
            if (i, j) == (3, 5):
                continue
            a = 0.6 if (i * 7 + j * 3) % 11 == 0 else 0.45
            z.box(cx - a, 0.0, cz - a, cx + a, PH_CEIL, cz + a, 'wall_y', faces='nsew')
            pillars.append([cx, cz, a])
    feats.append(('pillars', dict(list=pillars)))
    # fixtures on the 2.4 m grid between the pillars: three still burn, one
    # stutters, the rest are dead or gone
    live = {(39.6, 18.0): 'on', (13.2, 27.6): 'on', (32.4, 3.6): 'on', (25.2, 22.8): 'flicker'}

    def st(cx, cz):
        for (px, pz), s in live.items():
            if abs(cx - px) < 0.1 and abs(cz - pz) < 0.1:
                return s
        return 'off' if rng.random() < 0.7 else 'missing'

    def near_pillar(cx, cz):
        return any(abs(cx - p[0]) < p[2] + 0.7 and abs(cz - p[1]) < p[2] + 0.7 for p in pillars)

    troffer_grid(z, PH, PH_CEIL, st, 'hall', power=55.0, skip=near_pillar)
    # the glow sticks: the expedition's way across; and one short way off to
    # the north that ends at what somebody dropped
    sticks = [(8.7, 6.7, 1.0), (12.2, 7.5, 0.55), (16.6, 9.9, 0.9), (21.4, 12.3, 0.7), (26.2, 14.6, 1.0),
              (31.0, 16.9, 0.6), (35.8, 19.0, 0.85), (39.4, 19.3, 1.0)]
    branch = [(21.9, 8.2, 0.45), (23.6, 4.1, 0.35)]
    for (x, zz, b) in sticks + branch:
        z.light('glow', (x, 0.03, zz), size=0.05, state='on', circuit='glow', power=1.6 * b)
    feats.append(('glowsticks', dict(points=[[x, zz, b] for (x, zz, b) in sticks],
                                     branch=[[x, zz, b] for (x, zz, b) in branch], seed=3)))
    feats.append(('dropped', dict(pos=[24.4, 3.4], glove=[24.2, 3.3], battery=[24.7, 3.55])))
    # the sighting: something tall between two pillars at the edge of the light
    feats.append(('sighting', dict(trigger=[24.0, 9.6, 33.6, 19.2], pos=[36.0, 25.2], hide=[38.4, 24.0])))
    feats.append(('checkpoint', dict(id='hall', pos=[21.6, 12.0], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='hall', rect=list(PH))))
    z.sound('hall_hum', (39.6, 2.8, 18.0), kind='loop', clip='hum_loop_b', gain=0.3)


def boards(z, feats):
    """planks nailed across the doorway on the hall side; the bottom one is
    gone (you crouch under the rest)"""
    x = PH[2] - T / 2 - 0.03
    zc = (BOARD_Z[0] + BOARD_Z[1]) / 2
    r = random.Random(41)
    for k, y in enumerate((0.78, 1.12, 1.47, 1.83)):
        tilt = r.uniform(-0.12, 0.12)
        u = (0.0, math.sin(tilt), math.cos(tilt))
        v = (0.0, math.cos(tilt), -math.sin(tilt))
        w = (1.0, 0.0, 0.0)
        obox(z, (x - k * 0.002, y, zc + r.uniform(-0.12, 0.12)), u, v, w, 0.78, 0.095, 0.017, 'board')
    # (nails' heads, a stray board leaning on the wall)
    obox(z, (x - 0.35, 0.62, BOARD_Z[0] - 0.55), (0.0, 0.97, 0.243), (0.0, -0.243, 0.97), (1.0, 0.0, 0.0),
         0.65, 0.095, 0.017, 'board')
    # walking: the doorway is open below 0.7 m only
    # (it does not fit under them: NOENTITY)
    z.block(PH[2] - T / 2 - 0.1, BOARD_Z[0], PH[2] + T / 2, BOARD_Z[1], CROUCH | NOENTITY, sight=False)
    feats.append(('boarded', dict(rect=[PH[2] - 0.6, BOARD_Z[0], PH[2] + 0.6, BOARD_Z[1]], x=PH[2],
                                  z=list(BOARD_Z), gap=0.7)))


def pit_room(z, feats):
    """lit, humming; the floor is a grid of square black pits with the
    expedition's plank walkway across it"""
    x0, z0, x1, z1 = PR
    z.vbase = 0.0
    holes = []
    pits = []
    for i in range(NCOL):
        for j in range(NROW):
            if (i, j) in ISLANDS:
                continue
            holes.append(pit_rect(i, j))
            pits.append([i, j] + [round(v, 3) for v in pit_rect(i, j)])
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet', holes=holes)
    z.ceiling(x0, z0, x1, z1, y=CEIL, mat='ceil_t')
    wall(z, (x1, z0), (x0, z0), 'wall_y', 'wall_y')                                         # north
    wall(z, (x0, z1), (x1, z1), 'wall_y', 'wall_y')                                         # south
    # (the east wall, with the green door, is the warped room's west wall)
    for (px0, pz0, px1, pz1) in holes:
        y0 = -PIT_DEPTH
        z.vquad(px0, pz0, px1, pz0, y0, 0.0, 'pit', (0, 1))
        z.vquad(px1, pz1, px0, pz1, y0, 0.0, 'pit', (0, -1))
        z.vquad(px1, pz0, px1, pz1, y0, 0.0, 'pit', (-1, 0))
        z.vquad(px0, pz1, px0, pz0, y0, 0.0, 'pit', (1, 0))
        z.hquad(px0, pz0, px1, pz1, y0, 'pit_floor', up=True)
        z.block(px0, pz0, px1, pz1, PIT, sight=False)
    feats.append(('pits', dict(list=pits, depth=PIT_DEPTH)))
    # the walkway: two scaffold boards side by side over each pit, bearing on
    # the floor either side (walkable 0.8 m wide: with a 0.2 m body radius
    # your centre stays over the 0.46 m of boards)
    planks = []
    for (ij, ax) in WALK:
        cx, cz = pit_centre(*ij)
        if ax == 'x':
            rect = [cx - 1.2, cz - 0.4, cx + 1.2, cz + 0.4]
            yaw = 0.0
            offs = [(0.0, -0.117), (0.0, 0.117)]
        else:
            rect = [cx - 0.4, cz - 1.2, cx + 0.4, cz + 1.2]
            yaw = math.pi / 2
            offs = [(-0.117, 0.0), (0.117, 0.0)]
        snap = ij == SNAP
        for k, (ox, oz) in enumerate(offs):
            jit = rng.uniform(-0.02, 0.02)
            model = 'plank_snap' if snap and k == 0 else 'plank'
            prop(z, model, cx + ox + (jit if ax == 'z' else 0), 0.0, cz + oz + (jit if ax == 'x' else 0),
                 yaw + rng.uniform(-0.015, 0.015))
        # a plank over a pit can be walked on (the board under the other one
        # of pit 9 is already cracked: both go)
        z.unblock(rect[0], rect[1], rect[2], rect[3], PIT, sight=False)
        z.set_height(rect[0], rect[1], rect[2], rect[3], 0.04)
        planks.append(dict(pit=list(ij), rect=rect, axis=ax, snap=snap, n=PIT_NUMBERS.get(ij)))
        # (boards sound like boards: before the room's carpet, which floorAt would find first)
        feats.append(('surface', dict(rect=[round(v, 3) for v in rect], surface='wood')))
    feats.append(('planks', dict(list=planks)))
    sx, sz = pit_centre(*SNAP)
    feats.append(('snap_plank', dict(pit=list(SNAP), pos=[sx, sz], rect=list(pit_rect(*SNAP)),
                                     trigger=[sx - 0.45, sz - 0.3, sx + 0.45, sz + 0.3])))
    # floor tape and marker numbers on the strips by the pits they mark
    tapes = []
    for (i, j), n in PIT_NUMBERS.items():
        r = pit_rect(i, j)
        # on the west strip of the pit (towards where you come from)
        tapes.append([round(r[0] - 0.15, 3), round(r[1] + 0.35, 3), n, round(rng.uniform(-0.3, 0.3), 3)])
    feats.append(('pit_tape', dict(list=tapes)))
    # the expedition's end: a work lamp on the entry landing aimed over the
    # pits, the rope coil, a filing cabinet on the far landing with Marta's
    # rope tied to its foot and over the edge into pit 12
    lx, lz = x0 + 0.9, 21.3
    z.light('work_lamp', (lx, 1.74, lz), size=0.2, dir=(0.95, -0.29, -0.1), angle=0.9, circuit='work', power=110.0)
    z.block(lx - 0.45, lz - 0.45, lx + 0.45, lz + 0.45, SOLID, sight=False)
    prop(z, 'rope_spool', x0 + 0.8, 0.0, 17.2, 1.2, (0.55, 0.55))
    prop(z, 'flight_case', x0 + 0.7, 0.0, 15.9, 1.5, (0.62, 0.45))
    fx, fz = x1 - 0.55, 23.4
    prop(z, 'filing_cabinet', fx, 0.0, fz, -math.pi / 2, (0.5, 0.75))
    rcx, rcz = pit_centre(*ROPE_PIT)
    rr = pit_rect(*ROPE_PIT)
    feats.append(('marta_rope', dict(points=[[fx - 0.3, 0.06, fz + 0.2], [fx - 0.9, 0.02, fz + 0.3], [rr[2] + 0.05, 0.02, rcz + 0.2],
                                       [rr[2] - 0.05, -0.05, rcz + 0.2], [rr[2] - 0.08, -1.6, rcz + 0.15],
                                       [rr[2] - 0.1, -3.3, rcz + 0.1]], color='red')))
    # where the rope brings you up: out of pit 12, onto the far landing
    feats.append(('haul_top', dict(pit=list(ROPE_PIT), from_=[rcx, rcz], pos=[x1 - 1.4, 21.6], yaw=-math.pi / 2)))
    # the green door: closed until you come up the rope
    gz = (GREEN_Z[0] + GREEN_Z[1]) / 2
    prop(z, 'interior_door', x1 - T / 2, 0.0, gz, -math.pi / 2, tint='green_door')
    z.light('green_crack', (x1 - T / 2 - 0.01, 0.02, gz), size=(0.06, 0.9), dir=(-1.0, 0.1, 0.0), circuit='green',
            power=5.0)
    z.light('green_crack', (x1 - T / 2 - 0.01, 1.0, GREEN_Z[1] + 0.01), size=(0.04, 1.9), dir=(-1.0, 0.0, 0.0),
            circuit='green', power=1.5)
    # (shut until it is opened: the game clears this when the leaf swings)
    dr = [x1 - T / 2 - 0.05, GREEN_Z[0], x1 + T / 2 + 0.05, GREEN_Z[1]]
    z.block(dr[0], dr[1], dr[2], dr[3], SOLID, sight=True)
    feats.append(('green_door', dict(pos=[x1, gz], z=list(GREEN_Z), x=x1, normal=[-1, 0], y=0.0,
                                     rect=[round(v, 3) for v in dr])))
    # fixtures: most burn
    troffer_grid(z, PR, CEIL, lambda cx, cz: 'on' if rng.random() < 0.8 else ('flicker' if rng.random() < 0.3 else 'off'),
                 'pits', power=52.0)
    z.sound('pit_air', (pit_centre(3, 6)[0], -1.0, pit_centre(3, 6)[1]), kind='loop', clip='drip_loop', gain=0.25)
    feats.append(('checkpoint', dict(id='pit_room', pos=[x0 + 1.0, 19.2], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='pit_room', rect=list(PR))))
    feats.append(('surface', dict(rect=list(PR), surface='carpet')))


def warped_room(z, feats):
    """through the green door: the paper pulled sideways, the ceiling too high
    and sagging, a hill of carpet with one chair on top, furniture sunk into
    the walls; a vent at the far end"""
    x0, z0, x1, z1 = WR
    z.vbase = 0.0
    hi = 6.4
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet_wet')
    # walls to the top of the highest ceiling
    wall(z, (x1, z0), (x0, z0), 'wall_stretch', 'wall_y', y1=hi)
    wall(z, (x0, z1), (x1, z1), 'wall_stretch', 'wall_y', y1=hi)
    wall(z, (x0, z0), (x0, z1), 'wall_stretch', 'wall_wet', y1=hi,
         openings=[(GREEN_Z[0] - z0, GREEN_Z[1] - GREEN_Z[0], 2.03)])
    wall(z, (x1, z1), (x1, z0), 'wall_stretch', 'wall_y', y1=hi,
         openings=[(z1 - VENT_Z[1], VENT_Z[1] - VENT_Z[0], 0.45)])
    # the ceiling: a flat stretch at 4.2 m by the door, then it sags and
    # rises in long uneven folds to the far end
    xs = [x0, 63.6, 66.0, 68.4, 70.8, x1]
    ys = [4.2, 4.2, 5.6, 4.9, 6.2, 5.4]
    z.ceiling(xs[0], z0, xs[1], z1, y=ys[0], mat='ceil_w')
    for k in range(1, len(xs) - 1):
        z.slope(xs[k], z0, xs[k + 1], z1, ys[k], ys[k + 1], 'x', 'ceil_w', up=False)
    # the parts of the walls above each ceiling segment are hidden; nothing to do
    # light: two tubes with a green cast on the flat part, a bulb on a long
    # flex hanging out of the high fold
    z.light('troffer', (61.8, 4.2 - 0.012, 15.6), size=(1.2, 1.2), state='on', circuit='warp', power=46.0,
            color=(0.62, 1.0, 0.58))
    z.light('troffer', (61.8, 4.2 - 0.012, 22.8), size=(1.2, 1.2), state='flicker', circuit='warp', power=46.0,
            color=(0.62, 1.0, 0.58))
    z.light('bulb', (69.6, 2.6, 19.2), size=0.06, state='on', circuit='warp', power=28.0, flex=3.4)
    # the hill and its chair; furniture half sunk into the walls and floor
    prop(z, 'carpet_hill', 67.0, 0.0, 19.6, 0.3, (3.6, 2.8))
    prop(z, 'plastic_chair', 67.1, 2.12, 19.5, 2.6)
    prop(z, 'old_sofa', 66.0, 0.0, z0 + T / 2 + 0.1, 0.0, (2.0, 0.6))              # its back in the north wall
    prop(z, 'sideboard', 71.4, -0.48, 27.6, math.pi, (1.6, 0.5))                   # sunk into the floor
    prop(z, 'kitchen_chair', 62.6, 1.35, z1 - T / 2 - 0.05, math.pi)               # in the south wall, up high
    prop(z, 'bookshelf', x1 - T / 2 - 0.05, 0.0, 11.6, -math.pi / 2)              # half in the east wall
    prop(z, 'wall_clock', 64.8, 3.2, z0 + T / 2, 0.0)
    # the vent: its grille taken off and leant against the wall beside it
    # (stood up on its long edge, face to the room, top resting on the wall)
    lean = 0.25
    prop(z, 'vent_grille', x1 - T / 2 - 0.062, 0.23 * math.cos(lean), VENT_Z[0] - 0.62, -math.pi / 2,
         tilt=round(math.pi / 2 - lean, 4))
    feats.append(('vent', dict(pos=[x1, (VENT_Z[0] + VENT_Z[1]) / 2], z=list(VENT_Z), x=x1, h=0.45,
                               rect=[x1 - 0.8, VENT_Z[0] - 0.2, x1, VENT_Z[1] + 0.2])))
    z.block(x1 - T / 2 - 0.2, VENT_Z[0], x1 + 0.1, VENT_Z[1], CROUCH, sight=False)
    feats.append(('connector', dict(id='pits_copy', to='copy', frame=[x1, 0.0, (VENT_Z[0] + VENT_Z[1]) / 2, 0.0],
                                    rect=[x1 - 0.4, VENT_Z[0] - 0.2, x1 + 0.4, VENT_Z[1] + 0.2])))
    feats.append(('screech', dict(pos=[x1 + 6.0, 1.2, 12.0])))
    feats.append(('district', dict(name='warped', rect=list(WR))))
    feats.append(('checkpoint', dict(id='warped', pos=[x0 + 1.2, 19.2], yaw=-math.pi / 2)))


# --------------------------------------------------------------------------- south: y = -6
def window_wall(z, a, b, wins, mat, mat_b, y0, y1, feats, thick=T, doors=()):
    """a wall with fixed windows (wins: (offset, width)) and open doorways
    (doors: (offset, width, head)) along a->b; frames in dark bronze, glass
    drawn by the game"""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    lx, lz = dz, -dx
    h = thick / 2
    P = lambda t: (ax + dx * t, az + dz * t)
    gaps = sorted([(o, w, 'w') for (o, w) in wins] + [(o, w, 'd', hd) for (o, w, hd) in doors])
    t = 0.0
    for g in gaps:
        if g[0] > t:
            p0, p1 = P(t), P(g[0])
            z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1)
        t = g[0] + g[1]
    if t < L:
        p0, p1 = P(t), P(L)
        z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y1)
    for g in gaps:
        off, w = g[0], g[1]
        p0, p1 = P(off), P(off + w)
        if g[2] == 'w':
            z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=y0, y1=y0 + SILL,
                   sight=False, ends=False)
            top = y0 + HEAD
        else:
            top = y0 + g[3]
        z.wall(p0[0], p0[1], p1[0], p1[1], mat=mat, mat_b=mat_b, thick=thick, y0=top, y1=y1, ends=False,
               raster=False)
        q = [(p0[0] + lx * h, top, p0[1] + lz * h), (p1[0] + lx * h, top, p1[1] + lz * h),
             (p1[0] - lx * h, top, p1[1] - lz * h), (p0[0] - lx * h, top, p0[1] - lz * h)]
        z._add_quad(mat, q, (0, -1, 0), 'wall', [(0, 0), (w, 0), (w, thick), (0, thick)])
        f = 0.05
        bot = y0 + (SILL if g[2] == 'w' else 0.0)
        for tt in ((off, off + w - f, off + w / 2 - f / 2) if g[2] == 'w' else (off, off + w - f)):
            c0, c1 = P(tt), P(tt + f)
            xs, zs = sorted((c0[0], c1[0])), sorted((c0[1], c1[1]))
            z.box(xs[0] - abs(lx) * 0.05, bot, zs[0] - abs(lz) * 0.05, xs[1] + abs(lx) * 0.05, top,
                  zs[1] + abs(lz) * 0.05, 'mullion', faces='nsew', tier='detail', raster=False)
        xs, zs = sorted((p0[0], p1[0])), sorted((p0[1], p1[1]))
        rows = ((bot, bot + f), (top - f, top)) if g[2] == 'w' else ((top - f, top),)
        for (yy0, yy1) in rows:
            z.box(xs[0] - abs(lx) * 0.05, yy0, zs[0] - abs(lz) * 0.05, xs[1] + abs(lx) * 0.05, yy1,
                  zs[1] + abs(lz) * 0.05, 'mullion', faces='nsewtb', tier='detail', raster=False)
        if g[2] == 'w':
            # a deep sill board on the office side
            z.box(xs[0] - abs(lx) * 0.2 * (lx > 0), y0 + SILL - 0.03, zs[0] - 0.2 * (lz < 0) * abs(lz),
                  xs[1] + abs(lx) * 0.2 * (lx < 0), y0 + SILL, zs[1] + 0.2 * (lz > 0) * abs(lz), 'sill',
                  faces='nsewt', tier='detail', raster=False)
            feats.append(('glass', dict(a=list(p0), b=list(p1), y0=y0 + SILL + 0.05, y1=top - 0.05)))


def offices(z, feats):
    x0, z0, x1, z1 = OF
    y = OFF_Y
    z.vbase = y
    z.floor(x0, z0, x1, z1, y=y, mat='carpet_tile')
    z.ceiling(x0, z0, x1, z1, y=OF_CEIL, mat='ceil_o')
    wall(z, (x1, z0), (x0, z0), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL)                  # north
    wall(z, (x0, z0), (x0, z1), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL)                  # west
    wall(z, (x1, z1), (x1, z0), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL,                  # east (chute)
         openings=[(z1 - CHUTE_Z[1], CHUTE_Z[1] - CHUTE_Z[0], 0.9)])
    # south: the long window onto the street, and the glass doors
    wins = []
    t = PRIV_X + 0.6
    while t + 2.0 <= x1 - 0.4:
        if not (t + 2.0 > EXIT_X[0] - 0.4 and t < EXIT_X[1] + 0.4):
            wins.append((t - x0 + T / 2, 2.0))
        t += 2.4
    window_wall(z, (x0 - T / 2, z1), (x1 + T / 2, z1), wins, 'wall_office', 'wall_ext', y, OF_CEIL, feats,
                doors=[(EXIT_X[0] - x0 + T / 2, EXIT_X[1] - EXIT_X[0], 2.3)])
    feats.append(('exit_doors', dict(x=list(EXIT_X), z=z1, y=y)))
    # the supply closet in the north-east corner: the chute comes out here
    cx0, cz0, cx1, cz1 = SC
    wall(z, (cx0, cz0), (cx0, cz1), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL,
         openings=[(SC_DOOR[0] - cz0, SC_DOOR[1] - SC_DOOR[0], 2.1)])
    wall(z, (cx1, cz1), (cx0, cz1), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL)
    # the chute mouth: a steel lip in the east wall at the floor, darkness up
    # inside it
    mx = x1 + T / 2
    z.box(mx - 0.06, y, CHUTE_Z[0] - 0.05, mx + 0.02, y + 0.95, CHUTE_Z[0], 'steel', faces='nsewt', tier='detail',
          raster=False)
    z.box(mx - 0.06, y, CHUTE_Z[1], mx + 0.02, y + 0.95, CHUTE_Z[1] + 0.05, 'steel', faces='nsewt', tier='detail',
          raster=False)
    z.box(mx - 0.06, y + 0.9, CHUTE_Z[0] - 0.05, mx + 0.02, y + 0.95, CHUTE_Z[1] + 0.05, 'steel', faces='nsewtb',
          tier='detail', raster=False)
    z.slope(mx, CHUTE_Z[0], mx + 1.6, CHUTE_Z[1], y + 0.02, y + 1.3, 'x', 'steel', up=True)
    z.vquad(mx, CHUTE_Z[0], mx + 1.6, CHUTE_Z[0], y, y + 2.2, 'plenum', (0, 1))
    z.vquad(mx + 1.6, CHUTE_Z[1], mx, CHUTE_Z[1], y, y + 2.2, 'plenum', (0, -1))
    z.vquad(mx + 1.6, CHUTE_Z[0], mx + 1.6, CHUTE_Z[1], y, y + 2.2, 'plenum', (-1, 0))
    z.hquad(mx, CHUTE_Z[0], mx + 1.6, CHUTE_Z[1], y + 0.9, 'plenum', up=False)
    z.block(mx - 0.1, CHUTE_Z[0], mx + 1.7, CHUTE_Z[1], SOLID | NOENTITY, sight=False)
    cmz = (CHUTE_Z[0] + CHUTE_Z[1]) / 2
    feats.append(('chute', dict(mouth=[mx, y, cmz], land=[mx - 1.1, cmz], land_yaw=math.pi / 2,
                                rect=[mx - 0.8, CHUTE_Z[0], mx, CHUTE_Z[1]])))
    # Marta's rope comes down out of it, the suitcase tied to its end
    prop(z, 'suitcase', mx - 0.55, y, cmz - 0.1, -math.pi / 2 + 0.3, (0.5, 0.4))
    feats.append(('suitcase', dict(pos=[mx - 0.55, cmz - 0.1], y=y, rope=[[mx + 0.4, y + 0.85, cmz], [mx - 0.05, y + 0.8, cmz],
                                                                        [mx - 0.45, y + 0.55, cmz - 0.08]])))
    prop(z, 'shelf_rack', cx0 + 1.4, y, cz0 + T / 2 + 0.26, 0.0, (1.25, 0.5))
    prop(z, 'cardboard_box', cx0 + 2.9, y, cz0 + 0.5, 0.3, (0.55, 0.45))
    prop(z, 'bucket', cx0 + 0.5, y, cz1 - 0.5, 0.0, (0.35, 0.35))
    z.light('bulb', (cx0 + 2.4, OF_CEIL - 0.156, cz0 + 1.8), size=0.06, state='off', circuit='closet', power=30.0,
            fixture='bulb_socket', ceil=OF_CEIL)
    feats.append(('district', dict(name='closet', rect=list(SC))))
    # private offices along the west wall
    wall(z, (PRIV_X, z0), (PRIV_X, z1), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL,
         openings=[(2.0, 0.95, 2.1), (8.4, 0.95, 2.1), (14.8, 0.95, 2.1)])
    for zz in (47.2, 53.6):
        wall(z, (x0, zz), (PRIV_X, zz), 'wall_office', 'wall_office', y0=y, y1=OF_CEIL)
    for (oz0, oz1) in ((z0, 47.2), (47.2, 53.6), (53.6, z1)):
        oc = (oz0 + oz1) / 2
        prop(z, 'desk_crt', 4.4, y, oc, math.pi / 2, (1.4, 0.7))
        prop(z, 'office_chair', 5.5, y, oc + 0.2, -math.pi / 2 + rng.uniform(-0.5, 0.5))
        prop(z, 'filing_cabinet', x0 + T / 2 + 0.38, y, oz1 - 0.6, math.pi / 2, (0.5, 0.75))
    # Marta's whiteboard: on the private offices' east wall, looking over the
    # open floor
    wbz = 50.4
    prop(z, 'whiteboard', PRIV_X + T / 2, y + 0.9, wbz, math.pi / 2)
    feats.append(('whiteboard', dict(pos=[PRIV_X + T / 2 + 0.03, wbz], y=y + 0.9, normal=[1, 0], w=1.8, h=1.2)))
    # cubicle pods: 2 x 2 cubicles of 2.4 m (panels 1.53 high); each opens
    # onto the aisle at one corner; a desk against the spine in each
    pods = [(9.6, 45.6), (16.8, 45.6), (24.0, 46.8), (9.6, 52.8), (21.6, 52.8)]
    PANEL = (1.2, 0.08)
    for (px, pz) in pods:
        cxm, czm = px + 2.4, pz + 2.4
        for k in range(4):
            xk, zk = px + 0.6 + 1.2 * k, pz + 0.6 + 1.2 * k
            if k not in (0, 3):
                prop(z, 'cubicle_panel', xk, y, pz, 0.0, PANEL)
                prop(z, 'cubicle_panel', xk, y, pz + 4.8, 0.0, PANEL)
            prop(z, 'cubicle_panel', px, y, zk, math.pi / 2, PANEL)
            prop(z, 'cubicle_panel', px + 4.8, y, zk, math.pi / 2, PANEL)
            prop(z, 'cubicle_panel', xk, y, czm, 0.0, PANEL)
            prop(z, 'cubicle_panel', cxm, y, zk, math.pi / 2, PANEL)
        for (qx, qz) in ((px, pz), (px + 4.8, pz), (px, pz + 4.8), (px + 4.8, pz + 4.8), (cxm, czm),
                         (px, czm), (px + 4.8, czm), (cxm, pz), (cxm, pz + 4.8)):
            prop(z, 'cubicle_post', qx, y, qz, 0.0)
        for (qx, qz, yaw) in ((px + 1.25, czm - 0.42, math.pi), (px + 3.55, czm - 0.42, math.pi),
                              (px + 1.25, czm + 0.42, 0.0), (px + 3.55, czm + 0.42, 0.0)):
            prop(z, 'desk_crt', qx, y, qz, yaw, (1.4, 0.7))
            if rng.random() < 0.75:
                back = -1.0 if yaw == math.pi else 1.0
                prop(z, 'office_chair', qx + rng.uniform(-0.3, 0.3), y, qz + back * 0.75,
                     (0.0 if yaw == math.pi else math.pi) + rng.uniform(-0.7, 0.7))
    # the phones that ring one after another: from the closet to the board
    order = [(24.0 + 3.55, 46.8 + 2.4 - 0.42, math.pi), (16.8 + 1.25, 45.6 + 2.4 + 0.42, 0.0),
             (9.6 + 3.55, 52.8 + 2.4 - 0.42, math.pi), (9.6 + 1.25, 45.6 + 2.4 + 0.42, 0.0)]
    phones = []
    for n, (qx, qz, yaw) in enumerate(order):
        # on the desk top (0.74 m), to one side of the screen, near its front
        sx = math.cos(yaw) * 0.45 + math.sin(yaw) * 0.15
        sz = -math.sin(yaw) * 0.45 + math.cos(yaw) * 0.15
        prop(z, 'desk_phone', qx + sx, y + 0.74, qz + sz, yaw + rng.uniform(-0.3, 0.3))
        phones.append(dict(n=n, pos=[qx + sx, y + 0.8, qz + sz]))
    feats.append(('phones', dict(list=phones)))
    # the break corner: water cooler, copier, a plant, bins
    prop(z, 'water_cooler', 20.6, y, z0 + T / 2 + 0.3, 0.0, (0.4, 0.4))
    prop(z, 'copier', 23.4, y, z0 + T / 2 + 0.45, 0.0, (1.15, 0.7))
    prop(z, 'office_plant', PRIV_X + 0.5, y, z1 - 0.6, 0.0, (0.5, 0.5))
    prop(z, 'office_plant', x1 - 0.5, y, z1 - 0.6, 1.0, (0.5, 0.5))
    for (bx, bz) in ((14.2, 51.0), (21.0, 51.2), (28.0, 52.0)):
        prop(z, 'wastebin', bx, y, bz, rng.uniform(0, 6.28))
    # light: the cooler white of an office; some tubes out, one flickering
    troffer_grid(z, OF, OF_CEIL, lambda cx, cz: ('off' if rng.random() < 0.2 else 'flicker' if rng.random() < 0.06 else 'on'),
                 'office', power=50.0, color=(0.93, 0.97, 1.0),
                 skip=lambda cx, cz: (SC[0] - 0.4 < cx < SC[2] and SC[1] < cz < SC[3] + 0.4))
    feats.append(('checkpoint', dict(id='offices', pos=[mx - 1.6, cmz], yaw=math.pi / 2)))
    feats.append(('district', dict(name='offices', rect=list(OF))))
    feats.append(('surface', dict(rect=list(OF), surface='carpet')))


def street(z, feats):
    """indoors and wrong: kerbs, asphalt, three house fronts, street lamps,
    a sky that is a dark red ceiling; nothing moves"""
    x0, z0, x1, z1 = ST
    y = OFF_Y
    z.vbase = y
    # pavements (raised), road
    z.floor(x0, WALK_N[0], x1, WALK_N[1], y=y + KERB, mat='paver')
    z.floor(x0, ROAD[0], x1, ROAD[1], y=y, mat='asphalt')
    z.floor(x0, WALK_S[0], x1, WALK_S[1], y=y + KERB, mat='paver')
    z.floor(x0, WALK_S[1], x1, FRONT_Z, y=y + KERB, mat='verge')
    for zz, n in ((WALK_N[1], (0, 1)), (WALK_S[0], (0, -1))):
        a, b = (x0, zz), (x1, zz)
        if n[1] > 0:
            z.vquad(x0, zz, x1, zz, y, y + KERB, 'kerb', n)
        else:
            z.vquad(x1, zz, x0, zz, y, y + KERB, 'kerb', n)
    z.ceiling(x0, z0, x1, z1, y=SKY_Y, mat='sky_red')
    # the street's ends and the north side past the offices: walls of the
    # same dark red, lost in the haze
    wall(z, (x0, z1), (x0, z0), 'wall_ext', 'sky_red', y0=y, y1=SKY_Y)
    wall(z, (x1, z0), (x1, z1), 'wall_ext', 'sky_red', y0=y, y1=SKY_Y)
    wall(z, (OF[2], z0), (x1, z0), 'wall_ext', 'wall_ext', y0=y, y1=SKY_Y)
    # above the offices' window wall the building goes on up
    z.vquad(x0, z0 + T / 2, OF[2], z0 + T / 2, OF_CEIL, SKY_Y, 'wall_ext', (0, 1))
    # the house fronts; behind them a wall up to the sky; the middle one's
    # door opens into a short dark hall
    bz = FRONT_Z + 0.25
    z.vquad(x1, bz, MH[2], bz, y, SKY_Y, 'sky_red', (0, -1))
    z.vquad(MH[0], bz, x0, bz, y, SKY_Y, 'sky_red', (0, -1))
    z.vquad(MH[2], bz, MH[0], bz, y + KERB + PORCH + 2.5, SKY_Y, 'sky_red', (0, -1))
    for hx in HOUSES:
        prop(z, 'house_facade', hx, y + KERB, FRONT_Z, math.pi)
    z.block(x0, FRONT_Z - 0.15, x1, FRONT_Z + 0.3, SOLID | NOENTITY, sight=True)
    door_x = HOUSES[1]
    z.unblock(door_x - 0.5, FRONT_Z - 0.15, door_x + 0.5, FRONT_Z + 0.3, SOLID | NOENTITY, sight=True)
    feats.append(('house_door', dict(pos=[door_x, FRONT_Z], y=y + KERB + PORCH, normal=[0, -1])))
    # (the porch: two steps up)
    z.height_ramp(door_x - 1.2, FRONT_Z - 1.0, door_x + 1.2, FRONT_Z - 0.15, y + KERB, y + KERB + PORCH, 'z')
    hx0, hz0, hx1, hz1 = MH
    hy = y + KERB + PORCH
    z.vbase = hy
    z.floor(hx0, hz0 + 0.3, hx1, hz1, y=hy, mat='floor_hall')
    # the threshold through the front wall (the porch's top to the hall): a
    # floor, or the export takes the doorway for a drop and walls it off
    z.floor(door_x - 0.5, FRONT_Z, door_x + 0.5, hz0 + 0.3, y=hy, mat='floor_hall')
    z.set_height(door_x - 0.5, FRONT_Z - 0.15, door_x + 0.5, hz0 + 0.3, hy)
    z.ceiling(hx0, hz0 + 0.3, hx1, hz1, y=hy + 2.5, mat='ceil_w')
    wall(z, (hx0, hz1), (hx0, hz0 + 0.3), 'wall_hall', 'wall_ext', y0=hy, y1=hy + 2.5)
    wall(z, (hx1, hz0 + 0.3), (hx1, hz1), 'wall_hall', 'wall_ext', y0=hy, y1=hy + 2.5)
    wall(z, (hx1, hz1), (hx0, hz1), 'wall_hall', 'wall_ext', y0=hy, y1=hy + 2.5)
    z.block(hx0, hz0 + 0.3, hx1, hz1, NOSPAWN, sight=False)
    prop(z, 'sideboard', hx0 + 0.3, hy, hz1 - 1.4, math.pi / 2, (1.6, 0.5))
    prop(z, 'wall_clock', hx1 - T / 2, hy + 1.9, hz0 + 1.6, -math.pi / 2)
    feats.append(('lure', dict(pos=[door_x, hz1 - 0.8], y=hy, rect=[hx0, hz0, hx1, hz1],
                               voice=[door_x, hy + 1.6, hz1 - 1.0], trigger=[door_x - 1.0, FRONT_Z - 0.3, door_x + 1.0, FRONT_Z + 1.2])))
    z.vbase = y
    # street lamps along the near pavement, sodium gone red
    for k, lxp in enumerate((6.0, 18.0, 30.0, 39.0)):
        prop(z, 'street_lamp', lxp, y + KERB, WALK_N[1] - 0.45, 0.0, (0.3, 0.3))
        z.light('sodium', (lxp, y + 7.35, WALK_N[1] - 0.45 + 1.75), size=(0.5, 0.25), dir=(0.0, -1.0, 0.0),
                state='on' if k != 2 else 'off', circuit='street', power=70.0)
    prop(z, 'mailbox', 26.0, y + KERB, WALK_S[1] - 0.4, math.pi, (0.3, 0.3))     # its door to the road
    # the sky gives a little light of its own
    z.light('sky', ((x0 + x1) / 2, SKY_Y - 0.05, (z0 + z1) / 2), size=(x1 - x0 - 1.0, z1 - z0 - 1.0), state='on',
            circuit='sky', power=900.0, color=(1.0, 0.16, 0.09))
    feats.append(('district', dict(name='street', rect=[x0, z0 + 0.1, x1, z1])))
    feats.append(('surface', dict(rect=[x0, ROAD[0], x1, ROAD[1]], surface='concrete')))
    feats.append(('surface', dict(rect=[x0, WALK_N[0], x1, WALK_N[1]], surface='concrete')))
    feats.append(('surface', dict(rect=[x0, WALK_S[0], x1, FRONT_Z], surface='concrete')))
    feats.append(('surface', dict(rect=list(MH), surface='wood')))
    feats.append(('acoustic', dict(rect=[x0, z0 + 0.1, x1, FRONT_Z], ir='ir_hall', wet=0.3)))


def main():
    z = Zone('pits', kind='rooms', size=(W, D), wrap=False, ceil=CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    vestibule(z, feats)
    pillar_hall(z, feats)
    boards(z, feats)
    pit_room(z, feats)
    warped_room(z, feats)
    offices(z, feats)
    street(z, feats)
    for t, kw in feats:
        z.feature(t, **kw)
    z.meta.update({'levels': {'pits': 0.0, 'offices': OFF_Y}})
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet', 'humScale': 0.9, 'humKinds': ['troffer'],
                    'atmos': {'density': 0.009,
                              'areas': [{'rect': list(ST), 'tint': [0.34, 0.045, 0.03], 'density': 0.03},
                                        {'rect': list(WR), 'tint': [0.30, 0.42, 0.22], 'density': 0.014},
                                        # (white office light: a grey haze, thin)
                                        {'rect': list(OF), 'tint': [0.40, 0.41, 0.40], 'density': 0.007}]}})
    print('[pits] props', len(z.props), 'lights', len(z.lights))


if __name__ == '__main__':
    main()
