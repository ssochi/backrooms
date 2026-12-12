"""
Tape 1, A5 (docs/DESIGN_V2.md §3 A5): the copy.

Out of the warped room's vent into a duct, on hands and knees. A room of
CLOSING DOWN signs, all facing you. Behind a loose sheet of drywall the store
again, built by something that never saw it lit: dust sheets over nothing,
furniture sunk into the carpet, the counter facing the wall, papered windows
and glass doors onto brick. A TV on a cart plays the store's advert; Marta's
radio hisses on a sheeted table. Round the ring of shelving at the back, a
crack in the wall; a corridor; a phone ringing by a fire door; a stairwell
going down to a door bricked up from the inside. And a room somewhere else
with a TV in it, for the end.

Levels: everything at y = 0 except the stairwell (down to y = -3); the room
with the TV is not connected to anything.

The duct's mouth is the pits' vent (connector 'pits_copy'):
pits (74.4, 0.0, 19.2) is (0.6, 0.0, 4.2) here, same heading (east).

    python3 tools/zones/copy.py
    blender -b -P tools/blender/build_zone.py -- copy
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, CROUCH, NOSPAWN  # noqa: E402

SEED = int(os.environ.get('SEED', 1996))
rng = random.Random(SEED)

W, D = 57.6, 57.6
T = 0.15
CEIL = 2.7                             # sign room, corridor, stairwell
C_CEIL = 3.0                           # the store copy
DUCT_H = 0.6
# the duct, one dog-leg: legs (x0, z0, x1, z1)
DUCT = [(0.6, 3.85, 7.3, 4.55), (6.6, 4.55, 7.3, 8.9), (6.6, 8.9, 12.0, 9.6)]
SR = (12.0, 4.8, 31.2, 14.4)           # the sign room
PANEL_Z = (8.7, 9.9)                   # the loose drywall sheet in its east wall (x 31.2)
SC = (31.2, 1.2, 56.4, 34.8)           # the store copy
DOORS_X = (42.6, 45.6)                 # its glass entrance doors (z 1.2), onto brick
CRACK_X = (44.4, 44.9)                 # the last crack (z 34.8), beside the staff door
STAFF_X = (46.8, 47.7)                 # the staff door (z 34.8), locked
BC = (42.0, 34.8, 49.2, 37.2)          # the back corridor
FD_Z = (35.4, 36.4)                    # the fire door (x 49.2)
STW = (49.2, 34.8, 56.4, 45.6)         # the stairwell, going down
CORE = (52.5, 53.1)                    # between its flights (x)
FLIGHT_Z = (37.8, 42.0)
LOW = -3.0                             # the bottom landing
BRICK_Z = (35.3, 36.3)                 # the bricked-up door (x 56.4, at the bottom)
EP = (2.4, 40.8, 9.6, 48.0)            # the room with the TV (the end)
EP_CEIL = 2.5
TV = (44.4, 15.0)                      # the TV on its cart
RADIO = (45.9, 15.9)                   # Marta's radio, on a sheeted table


def surfaces(z):
    z.surface('duct', bake=(146, 150, 150), tier='wall', kit='duct')
    z.surface('duct_floor', bake=(132, 130, 122), tier='floor', kit='duct')
    # the store's carpet, walls and ceiling (tools/zones/store.py)
    z.surface('carpet', bake=(86, 98, 112), tier='floor', kit='carpet_store')
    z.surface('wall', bake=(222, 220, 210), tier='wall', kit='wall_white')
    z.surface('ceil', bake=(214, 212, 204), tier='ceiling', kit='ceiling_store')
    z.surface('kraft', bake=(150, 118, 80), tier='detail', kit='paint')
    z.surface('alu', bake=(158, 160, 162), tier='detail', kit='paint')
    z.surface('brick', bake=(118, 66, 50), tier='wall', kit='brick')
    z.surface('rug_a', bake=(112, 86, 64), tier='detail', kit='paint')
    z.surface('rug_b', bake=(84, 92, 80), tier='detail', kit='paint')
    z.surface('drywall', bake=(206, 204, 196), tier='detail', kit='plaster')
    z.surface('hardboard', bake=(104, 80, 56), tier='detail', kit='paint')
    # back of house
    z.surface('vct', bake=(176, 172, 160), tier='floor', kit='vct')
    z.surface('cmu', bake=(196, 194, 184), tier='wall', kit='cmu')
    z.surface('soffit', bake=(150, 150, 146), tier='ceiling', kit='concrete_soffit')
    z.surface('stair_concrete', bake=(122, 120, 112), tier='floor', kit='stair_concrete')
    z.surface('rail', bake=(92, 46, 34), tier='detail', kit='paint')
    z.surface('steel', bake=(70, 72, 74), tier='detail', kit='paint')
    # the room with the TV
    z.surface('wall_ep', bake=(150, 128, 104), tier='wall', kit='wall_beige')
    z.surface('carpet_ep', bake=(120, 100, 76), tier='floor', kit='carpet_beige')
    z.surface('ceil_ep', bake=(200, 196, 186), tier='ceiling', kit='plaster')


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


def troffer_grid(z, rect, y, states, circuit, power=46.0, skip=None):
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
            if st is None:
                continue
            out.append(z.light('troffer', (cx, y - 0.012, cz), size=(1.2, 1.2), state=st, circuit=circuit,
                               power=power, cell=[ci, cj]))
    return out


def prop(z, model, x, y, zz, yaw, fp=None, flags=SOLID, sight=False, **kw):
    return z.prop(model, (x, y, zz), yaw=yaw, footprint=fp, flags=flags if fp else 0, sight=sight, **kw)


def face(dx, dz):
    """three.js yaw so that a model's front (+z) faces (dx, dz)"""
    return math.atan2(dx, dz)


# --------------------------------------------------------------------------- the duct
def duct(z, feats):
    """galvanised steel, 0.7 x 0.6 m, one dog-leg; you are on hands and knees
    the whole way (the move raster's CROUCH)"""
    z.vbase = 0.0
    # everything around it is solid
    z.block(0.0, 2.4, 12.0, 12.0, SOLID, sight=True)
    for (x0, z0, x1, z1) in DUCT:
        z.floor(x0, z0, x1, z1, y=0.0, mat='duct_floor')
        z.ceiling(x0, z0, x1, z1, y=DUCT_H, mat='duct')
        z.unblock(x0, z0, x1, z1, SOLID, sight=True)
        z.block(x0, z0, x1, z1, CROUCH | NOENTITY | NOSPAWN, sight=False)
    (a0, b0, a1, b1), (c0, d0, c1, d1), (e0, f0, e1, f1) = DUCT
    H = DUCT_H
    # the outline, faces turned inwards
    z.vquad(a0, b0, a1, b0, 0.0, H, 'duct', (0, 1))           # leg 1 north
    z.vquad(a1, b0, a1, f0, 0.0, H, 'duct', (-1, 0))          # legs 1-2 east
    z.vquad(a1, f0, e1, f0, 0.0, H, 'duct', (0, 1))           # leg 3 north
    z.vquad(e1, f1, e0, f1, 0.0, H, 'duct', (0, -1))          # leg 3 south
    z.vquad(c0, f1, c0, d0, 0.0, H, 'duct', (1, 0))           # legs 2-3 west
    z.vquad(c0, b1, a0, b1, 0.0, H, 'duct', (0, -1))          # leg 1 south
    z.vquad(a0, b1, a0, b0, 0.0, H, 'duct', (1, 0))           # the end behind you
    # the grille at the mouth (drawn and pushed out by the game; shut in the bake)
    gz = (f0 + f1) / 2
    z.occluder(e1 - 0.04, 0.0, f0, e1 + 0.02, H, f1, color=(90, 92, 92), name='grille')
    z.block(e1 - 0.12, f0, e1 + 0.05, f1, SOLID, sight=False)
    feats.append(('grille', dict(pos=[e1, gz], z=[f0, f1], h=H, normal=[1, 0],
                                 rect=[round(e1 - 0.12, 3), f0, round(e1 + 0.05, 3), f1])))
    feats.append(('connector', dict(id='pits_copy', to='pits', frame=[a0, 0.0, (b0 + b1) / 2, 0.0],
                                    rect=[a0, b0, a0 + 1.0, b1])))
    feats.append(('arrive', dict(pos=[a0 + 0.7, (b0 + b1) / 2], yaw=-math.pi / 2)))
    feats.append(('checkpoint', dict(id='copy', pos=[a0 + 0.9, (b0 + b1) / 2], yaw=-math.pi / 2)))
    # a knock on the outside of the duct halfway along leg 2
    feats.append(('duct_knock', dict(pos=[c1 + 0.4, 0.3, (d0 + d1) / 2], trigger=[c0, d0 + 1.0, c1, d0 + 2.0])))
    feats.append(('surface', dict(rect=[0.0, 3.6, 12.0, 9.8], surface='duct')))
    feats.append(('district', dict(name='duct', rect=[0.0, 3.6, 12.0, 9.8])))


# --------------------------------------------------------------------------- the sign room
def sign_room(z, feats):
    """lit; rows of the same wooden A-board, CLOSING DOWN, all turned to face
    the duct; the same poster every 1.2 m along both walls"""
    x0, z0, x1, z1 = SR
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet')
    z.ceiling(x0, z0, x1, z1, y=CEIL, mat='ceil')
    # (north and south stop inside the store's west wall at x1: extended past
    # it, their end faces sat in the plane of its store-side face)
    wall(z, (x1, z0), (x0 - T / 2, z0), 'wall', 'wall', y1=CEIL, extend=False)           # north
    wall(z, (x0 - T / 2, z1), (x1, z1), 'wall', 'wall', y1=CEIL, extend=False)           # south
    (_, _, _, _), (_, _, _, _), (e0, f0, e1, f1) = DUCT
    wall(z, (x0, z0), (x0, z1), 'wall', 'duct', y1=CEIL, openings=[(f0 - z0, f1 - f0, DUCT_H)])   # west, the mouth
    # (east: the store copy's west wall, with the loose sheet)
    # (the two by the loose sheet are dead: the TV's light shows round it)
    troffer_grid(z, SR, CEIL, lambda cx, cz: 'flicker' if (round(cx, 2), round(cz, 2)) in ((20.4, 6.0), (27.6, 13.2))
                 else 'off' if (round(cx, 2), round(cz, 2)) in ((30.0, 8.4), (30.0, 10.8)) else 'on',
                 'signs', power=44.0)
    # the A-boards: four rows of six, the aisle down the middle from the duct to
    # the loose sheet left clear (but for one, turned the other way)
    aisle = (PANEL_Z[0] + PANEL_Z[1]) / 2
    yaw_w = face(-1, 0)
    k = 0
    for zz in (6.1, 7.55, 11.05, 12.6):
        for xx in (15.0, 17.4, 19.8, 22.2, 24.6, 27.0):
            jit = rng.uniform(-0.03, 0.03)
            prop(z, 'sign_closing', xx + rng.uniform(-0.05, 0.05), 0.0, zz + rng.uniform(-0.05, 0.05), yaw_w + jit,
                 (0.62, 0.5))
            k += 1
    # one in the aisle, facing the other way
    prop(z, 'sign_closing', 21.0, 0.0, aisle + 0.35, face(1, 0) + 0.06, (0.62, 0.5))
    # two sunk to their hinges in the floor, by the aisle
    prop(z, 'sign_closing', 16.2, -0.95, aisle - 0.55, yaw_w + 0.1, (0.5, 0.3))
    prop(z, 'sign_closing', 25.8, -0.88, aisle + 0.6, yaw_w - 0.12, (0.5, 0.3))
    # the posters, every 1.2 m along both long walls
    for i in range(15):
        xx = x0 + 0.9 + i * 1.2 + 0.3
        if xx > x1 - 0.6:
            break
        prop(z, 'wall_poster_closing', xx, 1.5 + rng.uniform(-0.02, 0.02), z0 + T / 2, 0.0)
        prop(z, 'wall_poster_closing', xx, 1.5 + rng.uniform(-0.02, 0.02), z1 - T / 2, math.pi)
    feats.append(('checkpoint', dict(id='signs', pos=[x0 + 1.2, aisle], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='signs', rect=list(SR))))
    feats.append(('surface', dict(rect=list(SR), surface='carpet')))


# --------------------------------------------------------------------------- the store copy
def store_copy(z, feats):
    """the prologue's showroom as something that never saw it lit would make
    it: nearly dark; dust sheets over shapes, some of them sunk into the
    carpet; the counter turned to the wall; the storefront's papered windows
    and its glass doors onto brick; a ring of shelving at the back"""
    x0, z0, x1, z1 = SC
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet')
    z.ceiling(x0, z0, x1, z1, y=C_CEIL, mat='ceil')
    # storefront (north): papered windows either side of the doors
    wall(z, (x1, z0), (x0, z0), 'wall', 'brick', y1=C_CEIL, openings=[(x1 - DOORS_X[1], DOORS_X[1] - DOORS_X[0], 2.4)])
    for (a, b) in ((x0 + 1.2, DOORS_X[0] - 1.0), (DOORS_X[1] + 1.0, x1 - 1.2)):
        z.vquad(a, z0 + T / 2 + 0.01, b, z0 + T / 2 + 0.01, 0.55, 2.65, 'kraft', (0, 1))
    # the doors: aluminium frames, glass (drawn by the game), brick right behind
    for x in (DOORS_X[0], (DOORS_X[0] + DOORS_X[1]) / 2, DOORS_X[1]):
        z.box(x - 0.04, 0.0, z0 - 0.02, x + 0.04, 2.4, z0 + 0.06, 'alu', faces='nsewt', raster=False, tier='detail')
    z.box(DOORS_X[0], 2.34, z0 - 0.02, DOORS_X[1], 2.4, z0 + 0.06, 'alu', faces='sb', raster=False, tier='detail')
    z.box(DOORS_X[0], 1.0, z0 + 0.0, DOORS_X[1], 1.06, z0 + 0.05, 'alu', faces='nsbt', raster=False, tier='detail')
    z.vquad(DOORS_X[0] - 0.2, z0 - 0.06, DOORS_X[1] + 0.2, z0 - 0.06, -0.1, 2.6, 'brick', (0, 1))
    z.block(DOORS_X[0], z0 - 0.4, DOORS_X[1], z0 + 0.1, SOLID, sight=True)
    feats.append(('glass', dict(a=[DOORS_X[0] + 0.04, z0 + 0.02], b=[DOORS_X[1] - 0.04, z0 + 0.02], y0=0.03, y1=2.33)))
    # east wall
    wall(z, (x1, z1), (x1, z0), 'wall', 'wall', y1=C_CEIL)
    # west wall (the sign room's east wall): the loose sheet
    wall(z, (x0, z0), (x0, z1), 'wall', 'wall', y1=C_CEIL,
         openings=[(PANEL_Z[0] - z0, PANEL_Z[1] - PANEL_Z[0], 2.4)])
    pz = (PANEL_Z[0] + PANEL_Z[1]) / 2
    z.occluder(x0 - 0.06, 0.0, PANEL_Z[0], x0 + 0.06, 2.4, PANEL_Z[1], color=(206, 204, 196), name='panel')
    z.block(x0 - T / 2 - 0.05, PANEL_Z[0], x0 + T / 2 + 0.05, PANEL_Z[1], SOLID, sight=True)
    feats.append(('panel', dict(pos=[x0, pz], z=list(PANEL_Z), h=2.4, x=x0, normal=[-1, 0],
                                rect=[round(x0 - T / 2 - 0.05, 3), PANEL_Z[0], round(x0 + T / 2 + 0.05, 3), PANEL_Z[1]])))
    # south wall: the crack (the tall one does not fit) and the staff door (locked)
    wall(z, (x0, z1), (x1, z1), 'wall', 'cmu', y1=C_CEIL,
         openings=[(CRACK_X[0] - x0, CRACK_X[1] - CRACK_X[0], 2.0), (STAFF_X[0] - x0, STAFF_X[1] - STAFF_X[0], 2.13)])
    z.block(CRACK_X[0] - 0.1, z1 - 0.3, CRACK_X[1] + 0.1, z1 + 0.3, NOENTITY, sight=False)
    # the crack is not a doorway: the board is broken through between two
    # studs (its ragged edges, and a hairline running up the wall, are drawn
    # by the game on both faces); one stud bent into view, the rubble on the
    # carpet in front of it
    # a steel stud at the right of the gap, kinked where the board broke
    sx_ = CRACK_X[1] - 0.03
    z.box(sx_, 0.0, z1 - 0.045, sx_ + 0.012, 0.95, z1 + 0.045, 'alu', faces='nsewt', raster=False, tier='detail')
    z.box(sx_ - 0.035, 0.95, z1 - 0.045, sx_ - 0.023, 1.5, z1 + 0.045, 'alu', faces='nsewtb', raster=False, tier='detail')
    z.box(sx_, 1.5, z1 - 0.045, sx_ + 0.012, 2.0, z1 + 0.045, 'alu', faces='nsewb', raster=False, tier='detail')
    # rubble: gypsum lumps and paper on the carpet, store side
    for k in range(11):
        rx = rng.uniform(CRACK_X[0] - 0.35, CRACK_X[1] + 0.35)
        rz = z1 - T / 2 - rng.uniform(0.04, 0.5)
        a_ = rng.uniform(0.03, 0.11)
        z.box(rx, 0.0, rz, rx + a_, rng.uniform(0.012, 0.045), rz + a_ * rng.uniform(0.5, 1.2), 'drywall',
              faces='nsewt', raster=False, tier='detail')
    feats.append(('crack', dict(pos=[(CRACK_X[0] + CRACK_X[1]) / 2, z1], x=list(CRACK_X), normal=[0, -1])))
    sx = (STAFF_X[0] + STAFF_X[1]) / 2
    feats.append(('fire_door', dict(id='staff_copy', pos=[sx, z1 - T / 2], y=0.0, normal=[0, -1],
                                    width=STAFF_X[1] - STAFF_X[0], rect=[STAFF_X[0], z1 - T / 2, STAFF_X[1], z1 + T / 2],
                                    sign='staff', locked=True)))
    # rugs under the furniture sets (some of the sets are under the rugs)
    for (a, b, c, d, m) in ((33.6, 4.2, 40.2, 9.0, 'rug_a'), (47.4, 4.8, 54.0, 9.6, 'rug_b'),
                            (34.2, 13.8, 40.2, 18.6, 'rug_b'), (48.6, 15.6, 54.6, 20.4, 'rug_a')):
        z.box(a, 0.0, b, c, 0.012, d, m, faces='nsewt', raster=False, tier='detail')

    def put(model, x, zz, yaw, fp, y=0.0, sight=False):
        prop(z, model, x, y, zz, yaw, fp, sight=sight)
    # the sets: dust sheets; some of what is under them has sunk into the floor
    put('sheet_sofa', 36.6, 5.4, math.pi + 0.04, (2.2, 1.0))
    put('sheet_armchair', 34.6, 7.8, math.pi / 2 + 0.25, (0.95, 0.95))
    put('sheet_table', 37.8, 8.0, 0.1, (1.7, 1.0), y=-0.32)
    put('sheet_armchair', 39.6, 6.6, -math.pi / 2 - 0.1, (0.95, 0.95), y=-0.48)
    put('sheet_sofa', 50.6, 6.2, math.pi - 0.08, (2.2, 1.0), y=-0.22)
    put('sheet_dresser', 53.4, 8.4, -math.pi / 2, (1.25, 0.55))
    put('sheet_armchair', 48.6, 8.4, math.pi / 2, (0.95, 0.95))
    put('sheet_sofa', 37.2, 17.4, 0.06, (2.2, 1.0), y=-0.4)
    put('sheet_table', 36.0, 15.0, 0.4, (1.7, 1.0))
    put('sheet_dresser', x0 + 0.45, 21.6, math.pi / 2, (1.25, 0.55))
    put('sheet_sofa', 51.6, 18.6, math.pi + 0.3, (2.2, 1.0))
    put('sheet_armchair', 49.8, 16.8, 0.6, (0.95, 0.95), y=-0.3)
    put('sheet_dresser', x1 - 0.45, 13.2, -math.pi / 2, (1.25, 0.55), y=-0.6)
    put('floor_lamp', 40.2, 18.6, 0.0, (0.4, 0.4))
    # the counter, in the middle of the floor, facing the wall
    put('checkout_counter', 44.4, 4.2, 0.0, (1.7, 0.8))
    # A-boards, the same ones
    put('sign_closing', 42.0, 10.8, math.pi - 0.2, (0.62, 0.5))
    put('sign_closing', 47.4, 12.0, face(-1, 1), (0.62, 0.5))
    put('sign_closing', 33.0, 12.0, face(1, 0.2), (0.62, 0.5))
    # the TV on its cart, turned to the loose sheet; Marta's radio on a sheeted
    # table beside it (the game draws the TV and the radio)
    feats.append(('tv', dict(pos=list(TV), yaw=face(x0 - TV[0], PANEL_Z[0] + 0.6 - TV[1]))))
    z.light('tv', (TV[0] - 0.25, 0.95, TV[1]), size=(0.36, 0.28), dir=(-1, 0, 0), circuit='tv', power=8.0)
    put('sheet_table', RADIO[0] + 0.15, RADIO[1] + 0.1, 0.2, (1.7, 1.0))
    feats.append(('radio', dict(pos=list(RADIO), y=0.78, yaw=face(-1, -0.4), note='marta_last')))
    # the ring of shelving at the back: an island of back-to-back racks with
    # racks along the walls round it; you can run round and round it
    ring = []
    for (zz, yaw) in ((24.6, math.pi), (25.2, 0.0), (29.4, math.pi), (30.0, 0.0)):
        for i in range(8):
            xx = 38.4 + 0.6 + i * 1.26
            ring.append((xx, zz, yaw))
    # (back to back with hardboard between them and stock on the decks, the
    # island hides you from it, and it from you)
    for (xx, zz, yaw) in ring:
        put('shelf_rack', xx, zz, yaw, (1.25, 0.5), sight=True)
    rx0, rx1 = 38.4 + 0.6 - 0.62, 38.4 + 0.6 + 7 * 1.26 + 0.62
    for zc in (24.9, 29.7):
        z.box(rx0, 0.0, zc - 0.009, rx1, 1.79, zc + 0.009, 'hardboard', faces='nsewt', raster=False, tier='detail')
    for (xx, zz, yaw) in ring:
        for deck in (0.10, 0.66, 1.22):
            for side in (-0.29, 0.29):
                if rng.random() < 0.42:
                    continue
                dx = side * math.cos(yaw) + rng.uniform(-0.04, 0.04)
                put('cardboard_box', xx + dx, zz + rng.uniform(-0.03, 0.03), yaw + rng.uniform(-0.12, 0.12), None,
                    y=deck + 0.012)
    # racks along the back wall, leaving the crack and the staff door clear
    for i in range(16):
        xx = x0 + 1.2 + i * 1.26
        if CRACK_X[0] - 1.0 < xx < CRACK_X[1] + 1.0 or STAFF_X[0] - 1.0 < xx < STAFF_X[1] + 1.0:
            continue
        if xx > x1 - 1.0:
            break
        put('shelf_rack', xx, z1 - 0.45, math.pi, (1.25, 0.5))
    for (xx, zz) in ((40.8, 26.9), (46.2, 27.7), (43.0, 22.2), (50.4, 32.6)):
        put('cardboard_box', xx, zz, rng.uniform(-0.5, 0.5), (0.55, 0.45))
    # lighting: dead, all but a line of tubes along the cross aisle in front of
    # the ring (they go out one after another, towards you, when it comes) and
    # one far off by the storefront
    line = {(c, 9) for c in range(14, 23)}

    def st(cx, cz):
        cell = (int(cx // 2.4), int(cz // 2.4))
        if cell in line:
            return 'on'
        if cell == (21, 0):
            return 'flicker'
        return 'off'
    troffer_grid(z, SC, C_CEIL, st, 'copy', power=44.0)
    z.light('exit_sign', (sx, 2.5, z1 - 0.3), size=(0.30, 0.16), dir=(0, 0, -1), circuit='emergency',
            fixture='exit_sign_pendant', ceil=C_CEIL)
    feats.append(('light_line', dict(cells=sorted([list(c) for c in line]), from_='east')))
    feats.append(('ring', dict(rect=[38.4, 23.4, 49.2, 31.2], out=[37.2, 22.2, 50.4, 33.0])))
    feats.append(('checkpoint', dict(id='store', pos=[x0 + 1.4, pz], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='copy', rect=list(SC))))
    feats.append(('surface', dict(rect=list(SC), surface='carpet')))


# --------------------------------------------------------------------------- the back, the stair down
def back(z, feats):
    """a block corridor behind the crack; a phone ringing on the wall by a
    fire door with an EXIT sign; behind it a stairwell going down, two
    flights, to a door bricked up from the inside"""
    x0, z0, x1, z1 = BC
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='vct')
    z.ceiling(x0, z0, x1, z1, y=CEIL, mat='soffit')
    # (they stop inside the walls they meet: the store's back wall at z0, the
    # stairwell's wall at x1; extended, their end faces fought with those faces)
    wall(z, (x0 - T / 2, z1), (x1, z1), 'cmu', 'cmu', y1=CEIL, extend=False)             # south
    wall(z, (x0, z0), (x0, z1), 'cmu', 'cmu', y1=CEIL, extend=False)                     # west
    z.light('bulkhead', (CRACK_X[0] + 0.3, CEIL - 0.1, z1 - 0.09), size=(0.28, 0.14), dir=(0, 0, -1), power=16.0,
            circuit='back', state='flicker', mount=[CRACK_X[0] + 0.3, CEIL - 0.1, z1])
    z.light('bulkhead', (x1 - 3.0, CEIL - 0.1, z1 - 0.09), size=(0.28, 0.14), dir=(0, 0, -1), power=16.0,
            circuit='back', mount=[x1 - 3.0, CEIL - 0.1, z1])
    # the phone on the wall by the door
    fz = (FD_Z[0] + FD_Z[1]) / 2
    prop(z, 'wall_phone', x1 - 1.0, 1.45, z1 - T / 2, math.pi)
    feats.append(('wall_phone', dict(pos=[x1 - 1.0, 1.45, z1 - T / 2 - 0.08], normal=[0, -1])))
    feats.append(('checkpoint', dict(id='back', pos=[(CRACK_X[0] + CRACK_X[1]) / 2, z0 + 1.2], yaw=-math.pi / 2)))
    feats.append(('district', dict(name='back', rect=list(BC))))
    feats.append(('surface', dict(rect=list(BC), surface='concrete')))

    # the stairwell
    sx0, sz0, sx1, sz1 = STW
    i0, i1, k0, k1 = sx0 + T / 2, sx1 - T / 2, sz0 + T / 2, sz1 - T / 2
    c0, c1 = CORE
    f0, f1 = FLIGHT_Z
    # walls (full height, down to the bottom); the fire door in the west wall
    z.vbase = 0.0
    wall(z, (sx0, sz0), (sx0, sz1), 'cmu', 'cmu', y0=0.0, y1=CEIL, openings=[(FD_Z[0] - sz0, FD_Z[1] - FD_Z[0], 2.13)],
         extend=False)   # (stops inside the store's back wall; the south wall covers the far corner)
    wall(z, (sx0, sz0), (sx0, sz1), 'cmu', 'cmu', y0=LOW, y1=0.0, raster=False)
    z.vquad(sx1, sz0 + T / 2, sx0, sz0 + T / 2, LOW, 0.0, 'cmu', (0, 1), tier='wall')
    z.vbase = LOW
    wall(z, (sx0, sz1), (sx1, sz1), 'cmu', 'cmu', y0=LOW, y1=CEIL)                          # south
    wall(z, (sx1, sz1), (sx1, sz0), 'cmu', 'brick', y0=LOW, y1=CEIL,
         openings=[(sz1 - BRICK_Z[1], BRICK_Z[1] - BRICK_Z[0], LOW + 2.1)])               # east, the bricked door
    # the bricks in the doorway, set back a little; a steel frame round them
    z.vquad(sx1 + 0.04, BRICK_Z[1], sx1 + 0.04, BRICK_Z[0], LOW, LOW + 2.1, 'brick', (-1, 0))
    z.block(sx1 - T / 2 - 0.02, BRICK_Z[0], sx1 + 0.1, BRICK_Z[1], SOLID, sight=True)
    for (a, b) in ((BRICK_Z[0] - 0.05, BRICK_Z[0]), (BRICK_Z[1], BRICK_Z[1] + 0.05)):
        z.box(sx1 - T / 2 - 0.02, LOW, a, sx1 - T / 2 + 0.01, LOW + 2.15, b, 'steel', faces='nsew', raster=False,
              tier='detail')
    z.box(sx1 - T / 2 - 0.02, LOW + 2.1, BRICK_Z[0] - 0.05, sx1 - T / 2 + 0.01, LOW + 2.15, BRICK_Z[1] + 0.05, 'steel',
          faces='wtb', raster=False, tier='detail')
    feats.append(('bricked', dict(pos=[sx1 - T / 2, (BRICK_Z[0] + BRICK_Z[1]) / 2], y=LOW, normal=[-1, 0],
                                  view=[i1 - 1.6, LOW + 1.45, (BRICK_Z[0] + BRICK_Z[1]) / 2])))
    # the core between the flights
    z.vbase = LOW
    z.box(c0, LOW, k0, c1, CEIL, f1, 'cmu', faces='sewn', tier='module')
    # landings and flights
    z.floor(i0, k0, c0, f0, y=0.0, mat='stair_concrete')                       # top landing
    z.stairs(i0, f0, c0, f1, -1.5, 0.0, 'n', 'stair_concrete', steps=9)       # flight 1, down going south
    z.floor(i0, f1, i1, k1, y=-1.5, mat='stair_concrete')                      # mid landing
    z.stairs(c1, f0, i1, f1, LOW, -1.5, 's', 'stair_concrete', steps=9)       # flight 2, down going north
    z.floor(c1, k0, i1, f0, y=LOW, mat='stair_concrete')                       # bottom landing
    # the faces you see from below: the top landing's slab edge, the mid
    # landing's front over flight 2's foot
    z.vquad(c0, f0, i0, f0, -0.25, 0.0, 'soffit', (0, 1), tier='module')
    z.vquad(c1, f1, i1, f1, LOW, -1.5, 'cmu', (0, -1), tier='module')
    z.ceiling(i0, k0, i1, k1, y=CEIL, mat='soffit')
    # red handrails on the walls
    z.slope(i0 + 0.02, f0, i0 + 0.07, f1, 0.92, -1.5 + 0.92, 'z', 'rail', up=True)
    z.slope(i1 - 0.07, f0, i1 - 0.02, f1, LOW + 0.92, -1.5 + 0.92, 'z', 'rail', up=True)
    # bulkheads: top (flickers), mid, bottom (dying)
    z.light('bulkhead', (i0 + 0.09, 2.45, k0 + 1.4), size=(0.28, 0.14), dir=(1, 0, 0), power=16.0, circuit='stair',
            state='flicker', mount=[i0, 2.45, k0 + 1.4])
    z.light('bulkhead', ((i0 + i1) / 2, -1.5 + 2.2, k1 - 0.09), size=(0.28, 0.14), dir=(0, 0, -1), power=16.0,
            circuit='stair', mount=[(i0 + i1) / 2, -1.5 + 2.2, k1])
    z.light('bulkhead', (i1 - 0.09, LOW + 2.25, f0 - 0.4), size=(0.28, 0.14), dir=(-1, 0, 0), power=12.0,
            circuit='stair_low', state='flicker', mount=[i1, LOW + 2.25, f0 - 0.4])
    z.vbase = 0.0
    # the fire door into it (push bar on the corridor side) and its sign
    feats.append(('fire_door', dict(id='exit_copy', pos=[sx0 - T / 2, fz], y=0.0, normal=[-1, 0],
                                    width=FD_Z[1] - FD_Z[0], rect=[sx0 - T / 2, FD_Z[0], sx0 + T / 2, FD_Z[1]],
                                    sign='fire')))
    z.light('exit_sign', (sx0 - T / 2 - 0.1, 2.36, fz), size=(0.30, 0.16), dir=(-1, 0, 0), circuit='emergency',
            fixture='exit_sign')
    z.block(sx0, sz0, sx1, sz1, NOENTITY | NOSPAWN, sight=False)
    z.block(c0, k0, c1, f1, SOLID, sight=True)
    feats.append(('stair', dict(rect=[sx0, sz0, sx1, sz1], top=[i0 + 0.9, k0 + 1.4], bottom=[i1 - 0.9, k0 + 1.4],
                                y0=LOW, y1=0.0, id='down')))
    feats.append(('stair_end', dict(rect=[c1, k0, i1, f0 - 0.6], y=LOW)))
    feats.append(('checkpoint', dict(id='stair', pos=[i0 + 0.9, k0 + 1.2], yaw=math.pi)))
    feats.append(('district', dict(name='stair', rect=list(STW))))
    feats.append(('surface', dict(rect=list(STW), surface='concrete')))


# --------------------------------------------------------------------------- the room with the TV
def epilogue(z, feats):
    """somewhere else: a small dim room, a TV on a stand playing the tape, an
    armchair facing it. Not reachable; the end is filmed here"""
    x0, z0, x1, z1 = EP
    z.vbase = 0.0
    z.floor(x0, z0, x1, z1, y=0.0, mat='carpet_ep')
    z.ceiling(x0, z0, x1, z1, y=EP_CEIL, mat='ceil_ep')
    wall(z, (x1, z0), (x0, z0), 'wall_ep', 'wall_ep', y1=EP_CEIL)
    wall(z, (x0, z1), (x1, z1), 'wall_ep', 'wall_ep', y1=EP_CEIL)
    wall(z, (x0, z0), (x0, z1), 'wall_ep', 'wall_ep', y1=EP_CEIL)
    wall(z, (x1, z1), (x1, z0), 'wall_ep', 'wall_ep', y1=EP_CEIL)
    cx = (x0 + x1) / 2
    prop(z, 'tv_stand', cx, 0.0, z0 + T / 2 + 0.3, 0.0, (0.75, 0.5))
    prop(z, 'armchair', cx + 0.2, 0.0, z0 + 3.6, math.pi - 0.08, (0.9, 0.9))
    prop(z, 'rug', cx, 0.0, z0 + 2.2, 0.05)
    prop(z, 'floor_lamp', x0 + 0.6, 0.0, z0 + 0.6, 0.0, (0.4, 0.4))
    prop(z, 'sideboard', x1 - 0.3, 0.0, z0 + 3.0, -math.pi / 2, (1.6, 0.5))
    # the screen's own light (the picture is live)
    z.light('tv', (cx - 0.05, 0.82, z0 + T / 2 + 0.55), size=(0.4, 0.3), dir=(0, 0, 1), circuit='ep_tv', power=7.0)
    z.light('lamp', (x0 + 0.6, 1.45, z0 + 0.6), state='off', circuit='ep_lamp', power=20.0)
    feats.append(('epilogue', dict(tv=[cx, z0 + T / 2 + 0.3], cam=[cx + 0.3, 1.05, z0 + 2.2],
                                   look=[cx - 0.05, 0.82, z0 + 0.5])))
    z.block(x0, z0, x1, z1, NOENTITY | NOSPAWN, sight=False)
    feats.append(('district', dict(name='epilogue', rect=list(EP))))


def main():
    z = Zone('copy', kind='rooms', size=(W, D), wrap=False, ceil=CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    duct(z, feats)
    sign_room(z, feats)
    store_copy(z, feats)
    back(z, feats)
    epilogue(z, feats)
    for t, kw in feats:
        z.feature(t, **kw)
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet', 'humScale': 0.5, 'humKinds': ['troffer'],
                    'atmos': {'density': 0.008,
                              'areas': [{'rect': list(SC), 'tint': [0.15, 0.17, 0.21], 'density': 0.011},
                                        {'rect': list(SR), 'tint': [0.40, 0.40, 0.38], 'density': 0.006},
                                        {'rect': list(EP), 'tint': [0.30, 0.30, 0.32], 'density': 0.004}]}})
    print('[copy] props', len(z.props), 'lights', len(z.lights))


if __name__ == '__main__':
    main()
