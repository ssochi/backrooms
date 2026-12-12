"""Level 0, rebuilt: Tape 1, A1 "the lobby" (docs/DESIGN_V2.md §3 A1, §4).

A 115.2 m wrap-around map on a 1.2 m wall lattice, laid out as districts:
pillar hall (spawn), lobby rooms, the camp, long halls, wet rooms, the kitchen
pocket, dark rooms and the sealed exit pocket. Each district is a partition of
rectangles ("leaves"); walls are the boundaries between leaves; openings are
cut per pair of neighbours with a width policy. There is no wall-end overhang:
an opening is exactly as wide as it is cut. Widths: main routes 2.4-3.6 m or
whole walls removed, ordinary doorways 1.5-2.4 m, 1.2 m doors with a lintel
only at named places, one 0.45 m crack.

    python3 tools/zones/lobby.py              # build zone 'lobby' (geometry, rasters, preview)
    SEED=7 python3 tools/zones/lobby.py       # another layout (set pieces stay put)

Then bake: blender -b -P tools/blender/build_zone.py -- lobby, and encode:
python3 tools/zones/encode.py lobby
"""
import math
import os
import random
import sys
from collections import defaultdict, deque

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, WATER, NOSPAWN  # noqa: E402

HC = 1.2                 # lattice pitch (m)
N = 96                   # lattice cells per side
S = N * HC               # 115.2 m
SUB = 8                  # raster steps per lattice cell (0.15 m)
STEP = HC / SUB
NS = N * SUB             # steps per line
T = 0.2                  # wall thickness
CEIL = 2.75
LOW = 1.15               # half-wall height (the cap sits on top)
B = 24                   # district block (cells)
NONE, FULL, LOWW = 0, 1, 2

SEED = int(os.environ.get('SEED', 19961013))
rng = random.Random(SEED)

# ----------------------------------------------------------------------------- plan
# 4 x 4 blocks of 28.8 m. Route: spawn (pillar hall, west end) -> east down the
# pillar vista to the camp -> the rope south through the long halls -> the cut
# -> west through the wet rooms to the kitchen (TV) -> west into the dark
# rooms -> the red crack -> the exit pocket.
PLAN = [
    ['ROOMS', 'PILLAR', 'PILLAR', 'CAMP'],
    ['DARK', 'ROOMS', 'ROOMS', 'LONG'],
    ['DARK', 'KITCHEN', 'WET', 'LONG'],
    ['ROOMS', 'ROOMS', 'WET', 'ROOMS'],
]

# district looks; light shares: on / flicker / off (the rest: no fixture)
STYLE = {
    'PILLAR': dict(floor='carpet', wall='wall_y', on=.92, flick=.03, off=.02, power=55, color=None, circuit='main'),
    'ROOMS': dict(floor='carpet', wall='wall_y', on=.80, flick=.04, off=.05, power=55, color=None, circuit='main'),
    'CAMP': dict(floor='carpet', wall='wall_y', on=.80, flick=.04, off=.05, power=55, color=None, circuit='main'),
    'KITCHEN': dict(floor='carpet', wall='wall_y', on=.76, flick=.05, off=.07, power=55, color=None, circuit='main'),
    'LONG': dict(floor='carpet_long', wall='wall_stripe', on=.72, flick=.06, off=.08, power=44,
                 color=(1.0, 0.90, 0.72), circuit='main'),
    'WET': dict(floor='carpet_wet', wall='wall_wet', on=.56, flick=.10, off=.12, power=50,
                color=(0.93, 1.0, 0.86), circuit='main'),
    'DARK': dict(floor='vct', wall='wall_white', on=.40, flick=.06, off=.16, power=50,
                 color=(0.93, 0.97, 1.0), circuit='dark'),
}

# internal opening policies: (width or keyword, weight)
POLICY = {
    'ROOMS': [(1.5, .10), (1.8, .14), (2.4, .22), (3.0, .12), (3.6, .08), ('wide', .12), ('remove', .16), ('low', .06)],
    'CAMP': [(1.5, .10), (1.8, .14), (2.4, .22), (3.0, .12), (3.6, .08), ('wide', .12), ('remove', .16), ('low', .06)],
    'KITCHEN': [(1.5, .12), (1.8, .16), (2.4, .24), (3.0, .12), ('wide', .12), ('remove', .18), ('low', .06)],
    'WET': [(1.8, .16), (2.4, .26), (3.0, .16), (3.6, .08), ('wide', .14), ('remove', .20)],
    'DARK': [(1.2, .16), (1.5, .26), (1.8, .26), (2.4, .20), ('wide', .06), ('remove', .06)],
    'LONG': [(1.5, .22), (1.8, .26), (2.4, .24), ('low', .14), ('wide', .08), ('remove', .06)],
}
SIDE = [(1.5, .20), (1.8, .25), (2.4, .25), ('lowgap', .22), ('wide', .08)]   # long-hall room -> corridor
EXTRA_P = {'ROOMS': .55, 'CAMP': .55, 'KITCHEN': .5, 'WET': .6, 'DARK': .35, 'LONG': .5}

# gates between different districts: count per block border, widths
GATES = {
    frozenset(['PILLAR', 'ROOMS']): (4, [2.4, 3.0, 3.6, 'wide']),
    frozenset(['PILLAR', 'CAMP']): (1, [2.4, 3.0]),
    frozenset(['PILLAR', 'WET']): (3, [2.4, 3.0, 3.6]),
    frozenset(['DARK', 'LONG']): (0, []),
    frozenset(['DARK', 'ROOMS']): (2, [1.5, 1.8, 2.4]),
    frozenset(['DARK', 'KITCHEN']): (2, [1.8, 2.4]),
    frozenset(['CAMP', 'LONG']): (2, [2.4, 3.0]),
    frozenset(['LONG', 'WET']): (2, [2.4, 3.0]),
    frozenset(['LONG', 'ROOMS']): (3, [2.4, 3.0, 3.6]),
}
GATE_DEFAULT = (3, [1.8, 2.4, 3.0, 3.6])


def pick(dist):
    r = rng.random() * sum(p for _, p in dist)
    acc = 0.0
    for v, p in dist:
        acc += p
        if r < acc:
            return v
    return dist[-1][0]


# ----------------------------------------------------------------------------- leaves
leaves = []


def add_leaf(x, z, w, h, dist, kind='room', tag=None, **kw):
    lf = dict(id=len(leaves), x=x, z=z, w=w, h=h, dist=dist, kind=kind, tag=tag, **kw)
    leaves.append(lf)
    return lf


def bsp(x, z, w, h, dist, mn=3, mx=8, pstop=0.3):
    canv, canh = w >= 2 * mn, h >= 2 * mn
    if not (canv or canh) or (max(w, h) <= mx and rng.random() < pstop):
        add_leaf(x, z, w, h, dist)
        return
    if canv and (not canh or w > h or (w == h and rng.random() < .5)):
        s = rng.randint(mn, w - mn)
        bsp(x, z, s, h, dist, mn, mx, pstop)
        bsp(x + s, z, w - s, h, dist, mn, mx, pstop)
    else:
        s = rng.randint(mn, h - mn)
        bsp(x, z, w, s, dist, mn, mx, pstop)
        bsp(x, z + s, w, h - s, dist, mn, mx, pstop)


def bsp_around(x, z, w, h, holes, dist, **kw):
    """partition a rect around reserved rects (each (x, z, w, h)), recursively"""
    if not holes:
        if w > 0 and h > 0:
            bsp(x, z, w, h, dist, **kw)
        return
    (hx, hz, hw, hh), rest = holes[0], holes[1:]

    def inside(r, a):
        return a[0] >= r[0] and a[1] >= r[1] and a[0] + a[2] <= r[0] + r[2] and a[1] + a[3] <= r[1] + r[3]
    parts = []
    if hz > z:
        parts.append((x, z, w, hz - z))
    if hz + hh < z + h:
        parts.append((x, hz + hh, w, z + h - hz - hh))
    if hx > x:
        parts.append((x, hz, hx - x, hh))
    if hx + hw < x + w:
        parts.append((hx + hw, hz, x + w - hx - hw, hh))
    for p in parts:
        bsp_around(*p, [r for r in rest if inside(p, r)], dist, **kw)


# set pieces (cells): x, z, w, h
CAMP_ROOM = (72, 8, 12, 9)          # 86.4-100.8 x 9.6-20.4
CORR_A = (75, 24, 3, 48)            # 90.0-93.6, z 28.8-86.4
CORR_B = (84, 0, 3, 72)             # 100.8-104.4, z 0-86.4 (runs past the camp)
CORR_C = (93, 24, 3, 48)            # 111.6-115.2
KITCHEN = (39, 55, 9, 7)            # 46.8-57.6 x 66.0-74.4
POCKET = (0, 62, 14, 2)             # 0-16.8 x 74.4-76.8 (sealed; its west wall backs onto corridor C)
# the fire stair inside the pocket's west end: a cross wall with the fire door at
# x = STAIR_X, then a 2.2 m wide concrete stair dropping 3 m west to a landing
STAIR_X = 10.2
STAIR_TOP, STAIR_BOT, STAIR_DROP = 8.6, 3.0, 3.0
PILLAR_HALL = (24, 0, 48, 24)
# the camp's guide line: out of the camp, south down corridor B, across a
# room to corridor A, round a pillar, over a chair, to the cut
ROPE = [(92.6, 13.6), (95.0, 15.4), (98.4, 16.6), (100.6, 16.8), (102.4, 17.8), (102.6, 22.0),
        (102.9, 30.0), (102.5, 40.0), (102.8, 48.0), (102.6, 55.4), (101.8, 57.4), (100.6, 57.6),
        (96.6, 57.7), (93.8, 57.6), (92.4, 58.4), (91.6, 60.8), (91.9, 64.9), (91.2, 65.6),
        (91.8, 66.6), (92.5, 65.9), (91.6, 69.0), (91.8, 72.0), (91.9, 76.0), (91.8, 79.0)]


def build_leaves():
    add_leaf(*PILLAR_HALL, 'PILLAR', kind='hall', tag='pillar_hall')
    add_leaf(*CAMP_ROOM, 'CAMP', kind='set', tag='camp')
    add_leaf(*CORR_A, 'LONG', kind='corr', tag='corr_a')
    add_leaf(*CORR_B, 'LONG', kind='corr', tag='corr_b')
    add_leaf(*CORR_C, 'LONG', kind='corr', tag='corr_c')
    add_leaf(*KITCHEN, 'KITCHEN', kind='set', tag='kitchen')
    add_leaf(*POCKET, 'DARK', kind='set', tag='pocket')
    for bz in range(4):
        for bx in range(4):
            d = PLAN[bz][bx]
            x0, z0 = bx * B, bz * B
            if d == 'PILLAR':
                continue
            if d == 'CAMP':
                # around the camp room and corridor B's north part
                bsp_around(x0, z0, 12, B, [(72, 8, 12, 9)], 'CAMP', mn=3, mx=7)
                bsp(87, 0, 9, B, 'CAMP', mn=3, mx=7)
            elif d == 'LONG':
                # strips between the corridors, partitioned along the halls
                bsp(72, z0, 3, B, 'LONG', mn=3, mx=6, pstop=.4)
                bsp(78, z0, 6, B, 'LONG', mn=3, mx=7, pstop=.3)
                bsp(87, z0, 6, B, 'LONG', mn=3, mx=7, pstop=.3)
            elif d == 'KITCHEN':
                bsp_around(x0, z0, B, B, [KITCHEN], 'KITCHEN', mn=3, mx=8)
            elif d == 'DARK':
                holes = [POCKET] if bz == 2 else []
                bsp_around(x0, z0, B, B, holes, 'DARK', mn=3, mx=6, pstop=.35)
            elif d == 'WET':
                bsp(x0, z0, B, B, 'WET', mn=4, mx=10, pstop=.35)
            else:
                bsp(x0, z0, B, B, d, mn=3, mx=8, pstop=.3)


# ----------------------------------------------------------------------------- lattice
owner = np.full((N, N), -1, np.int32)
hstate = np.zeros((N, NS), np.uint8)   # horizontal line j (z = j*HC); step s along x
vstate = np.zeros((N, NS), np.uint8)   # vertical line i (x = i*HC); step s along z
lintels = []                            # (axis, line, s0, s1, head)
cracks = []                             # (axis, line, s0, s1)
segs = []                               # (axis, line, c0, c1, A, B): A west/north, B east/south
pairs = defaultdict(list)


def fill_owner():
    for lf in leaves:
        for j in range(lf['z'], lf['z'] + lf['h']):
            for i in range(lf['x'], lf['x'] + lf['w']):
                if owner[j % N, i % N] != -1:
                    raise RuntimeError(f"leaf overlap at {i},{j}: {lf['tag'] or lf['dist']} over {owner[j % N, i % N]}")
                owner[j % N, i % N] = lf['id']
    if (owner < 0).any():
        j, i = np.argwhere(owner < 0)[0]
        raise RuntimeError(f'uncovered cell {i},{j}')


def find_segments():
    for i in range(N):
        j = 0
        while j < N:
            a, b = owner[j, (i - 1) % N], owner[j, i]
            if a == b:
                j += 1
                continue
            j0 = j
            while j < N and owner[j, (i - 1) % N] == a and owner[j, i] == b:
                j += 1
            segs.append(('v', i, j0, j, int(a), int(b)))
    for j in range(N):
        i = 0
        while i < N:
            a, b = owner[(j - 1) % N, i], owner[j, i]
            if a == b:
                i += 1
                continue
            i0 = i
            while i < N and owner[(j - 1) % N, i] == a and owner[j, i] == b:
                i += 1
            segs.append(('h', j, i0, i, int(a), int(b)))
    for k, sg in enumerate(segs):
        st = hstate if sg[0] == 'h' else vstate
        st[sg[1], sg[2] * SUB:sg[3] * SUB] = FULL
        pairs[(min(sg[4], sg[5]), max(sg[4], sg[5]))].append(k)


def state_of(axis):
    return hstate if axis == 'h' else vstate


def seg_len(k):
    sg = segs[k]
    return (sg[3] - sg[2]) * HC


def cut(axis, line, s0, s1, value=NONE):
    state_of(axis)[line % N, s0:s1] = value


def open_on_segment(k, w, corner_ok=True):
    """cut an opening of width w (m) somewhere on segment k; returns (s0, s1)"""
    sg = segs[k]
    a, b = sg[2] * SUB, sg[3] * SUB
    n = b - a
    wst = int(round(w / STEP))
    m = 3
    if wst > n - 2 * m:
        wst = max(4, n - 2 * m)
    lo, hi = a + m, b - m - wst
    if corner_ok and rng.random() < 0.18:
        # flush with one end: reads as a wall that simply stops at the corner
        s0 = a if rng.random() < .5 else b - wst
    elif hi >= lo:
        s0 = rng.randint(lo, hi)
    else:
        s0 = a + (n - wst) // 2
    cut(sg[0], sg[1], s0, s0 + wst)
    return s0, s0 + wst


def apply_policy(k, how):
    sg = segs[k]
    a, b = sg[2] * SUB, sg[3] * SUB
    if how == 'remove':
        cut(sg[0], sg[1], a, b)
    elif how == 'wide':
        cut(sg[0], sg[1], a + 3, b - 3) if b - a > 10 else cut(sg[0], sg[1], a, b)
    elif how == 'low':
        cut(sg[0], sg[1], a, b, LOWW)
    elif how == 'lowgap':
        cut(sg[0], sg[1], a, b, LOWW)
        open_on_segment(k, 1.8, corner_ok=False)
    else:
        open_on_segment(k, float(how))


def best_segment(ks, need):
    ks = [k for k in ks if seg_len(k) >= need]
    if not ks:
        return None
    return max(ks, key=lambda k: seg_len(k) + rng.random() * 2.4)


def leaf_at(x, z):
    return leaves[owner[int(z // HC) % N, int(x // HC) % N]]


def authored_opening(axis, line_m, a_m, b_m, head=None, value=NONE):
    """an opening at an exact place (metres): along the line from a to b"""
    line = int(round(line_m / HC)) % N
    s0, s1 = int(round(a_m / STEP)), int(round(b_m / STEP))
    cut(axis, line, s0, s1, value)
    if head is not None:
        lintels.append((axis, line, s0, s1, head))
    return line, s0, s1


def connect():
    # 1) inside each district: a random spanning tree, then extra loops
    by_dist = defaultdict(list)
    for lf in leaves:
        if lf['kind'] in ('room', 'corr'):
            by_dist[lf['dist']].append(lf['id'])
    for d, ids in by_dist.items():
        idset = set(ids)
        edges = [(p, ks) for p, ks in pairs.items() if p[0] in idset and p[1] in idset]
        rng.shuffle(edges)
        parent = {i: i for i in ids}

        def root(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for (a, b), ks in edges:
            kind_a, kind_b = leaves[a]['kind'], leaves[b]['kind']
            side = 'corr' in (kind_a, kind_b)
            if side and kind_a == kind_b:
                continue
            pol = SIDE if side else POLICY[d]
            k = best_segment(ks, 2.4)
            if k is None:
                continue
            ra, rb = root(a), root(b)
            if ra != rb:
                parent[ra] = rb
                how = pick(pol)
                while how in ('low',):
                    how = pick(pol)
                # big merged rooms only from smallish leaves
                if how == 'remove' and leaves[a]['w'] * leaves[a]['h'] + leaves[b]['w'] * leaves[b]['h'] > 70:
                    how = 2.4
                apply_policy(k, how)
            elif rng.random() < EXTRA_P[d]:
                how = pick(pol)
                if how == 'remove' and leaves[a]['w'] * leaves[a]['h'] + leaves[b]['w'] * leaves[b]['h'] > 70:
                    how = 'wide'
                apply_policy(k, how)
    # 2) gates between districts, per block border
    def block_of(lf):
        return (lf['x'] // B, lf['z'] // B)
    borders = defaultdict(list)
    for (a, b), ks in pairs.items():
        la, lb = leaves[a], leaves[b]
        if 'set' in (la['kind'], lb['kind']) or la['dist'] == lb['dist']:
            continue
        for k in ks:
            sg = segs[k]
            # the block on each side of this segment's middle
            mid = (sg[2] + sg[3]) / 2
            if sg[0] == 'v':
                ba = (((sg[1] - 1) % N) // B, int(mid) // B)
                bb = ((sg[1] % N) // B, int(mid) // B)
            else:
                ba = (int(mid) // B, ((sg[1] - 1) % N) // B)
                bb = (int(mid) // B, (sg[1] % N) // B)
            borders[(min(ba, bb), max(ba, bb))].append(k)
    for key, ks in sorted(borders.items()):
        (bxa, bza), (bxb, bzb) = key
        da, db = PLAN[bza][bxa], PLAN[bzb][bxb]
        n, widths = GATES.get(frozenset([da, db]), GATE_DEFAULT)
        ks = [k for k in ks if seg_len(k) >= 3.6]
        rng.shuffle(ks)
        # spread gates: at most one per segment, prefer long segments
        ks.sort(key=lambda k: -seg_len(k) - rng.random() * 6)
        for k in ks[:n]:
            apply_policy(k, rng.choice(widths))


def passages():
    """leaf graph through walkable openings (>= 0.6 m) and its components"""
    g = defaultdict(set)
    for (a, b), ks in pairs.items():
        for k in ks:
            sg = segs[k]
            st = state_of(sg[0])[sg[1], sg[2] * SUB:sg[3] * SUB]
            run = best = 0
            for v in st:
                run = run + 1 if v == NONE else 0
                best = max(best, run)
            if best >= 4:
                g[a].add(b)
                g[b].add(a)
                break
    return g


def reach(g, start):
    seen = {start}
    q = deque([start])
    while q:
        a = q.popleft()
        for b in g[a]:
            if b not in seen:
                seen.add(b)
                q.append(b)
    return seen


def ensure_connected(start, sealed):
    for _ in range(400):
        g = passages()
        seen = reach(g, start)
        todo = [lf['id'] for lf in leaves if lf['id'] not in seen and lf['id'] not in sealed]
        if not todo:
            return
        # open the unreached leaf with the longest wall to a reached one
        best = None
        for a in todo:
            for (p, q), ks in pairs.items():
                if a not in (p, q):
                    continue
                o = q if p == a else p
                if o not in seen or o in sealed or leaves[o]['kind'] == 'set' or leaves[a]['kind'] == 'set':
                    continue
                for k in ks:
                    if seg_len(k) >= 2.4 and (best is None or seg_len(k) > seg_len(best[0])):
                        best = (k, a, o)
        if best is None:
            raise RuntimeError(f'cannot connect leaves {todo[:8]}')
        k, a, o = best
        da = leaves[a]['dist']
        apply_policy(k, rng.choice([1.8, 2.4]) if da != 'DARK' else 1.5)
    raise RuntimeError('connectivity did not converge')


# ----------------------------------------------------------------------------- stubs
def add_stubs():
    """free-standing partition stubs: in the pillar hall and in big rooms"""
    # big lobby rooms: a stub off one wall
    for lf in leaves:
        if lf['kind'] != 'room' or lf['dist'] not in ('ROOMS', 'CAMP', 'WET', 'KITCHEN'):
            continue
        if lf['w'] < 6 or lf['h'] < 6 or rng.random() > .45:
            continue
        if rng.random() < .5:
            i = lf['x'] + rng.randint(2, lf['w'] - 2)
            L = rng.randint(2, max(2, lf['h'] // 2 - 1))
            north = rng.random() < .5
            j0 = lf['z'] if north else lf['z'] + lf['h'] - L
            jw = lf['z'] if north else lf['z'] + lf['h']
            # only off a solid stretch of wall (never into a doorway)
            if not (hstate[jw % N, (i * SUB - 3) % NS:(i * SUB + 3) % NS] == FULL).all():
                continue
            vstate[i % N, (j0 % N) * SUB:(j0 % N + L) * SUB] = FULL
        else:
            j = lf['z'] + rng.randint(2, lf['h'] - 2)
            L = rng.randint(2, max(2, lf['w'] // 2 - 1))
            west = rng.random() < .5
            i0 = lf['x'] if west else lf['x'] + lf['w'] - L
            iw = lf['x'] if west else lf['x'] + lf['w']
            if not (vstate[iw % N, (j * SUB - 3) % NS:(j * SUB + 3) % NS] == FULL).all():
                continue
            hstate[j % N, (i0 % N) * SUB:(i0 % N + L) * SUB] = FULL


# ----------------------------------------------------------------------------- set pieces (openings)
def author_openings():
    # camp: the vista gate (pillar hall -> camp room) and the way to corridor B
    authored_opening('v', 86.4, 12.6, 16.2)
    authored_opening('v', 100.8, 15.6, 18.0)
    # the camp room's other side: a door to the rooms north of it
    authored_opening('h', 9.6, 90.0, 91.8)
    # corridor B through the camp block: open to its rooms here and there
    # (decided by the LONG side policy already); the rope crossing B -> A at z 57.6
    xa = leaf_at(96.6, 57.6)
    authored_opening('v', 100.8, 56.4, 58.8)
    authored_opening('v', 93.6, 56.4, 58.8)
    # the cut: A's west wall -> strip room -> the wet rooms gate
    authored_opening('v', 90.0, 79.2, 81.0)
    authored_opening('v', 86.4, 78.6, 81.0)
    # the kitchen: east door from the wet rooms, west door to the yellow rooms
    authored_opening('v', 57.6, 69.6, 70.8, head=2.1)
    authored_opening('v', 46.8, 70.8, 72.0, head=2.1)
    # the first sighting: it steps out of this room into corridor B
    authored_opening('v', 104.4, 51.0, 52.8)
    # the cache room off corridor B, between the two clips at z 39-40
    authored_opening('v', 100.8, 38.85, 40.35)
    # the exit pocket: the crack in its north wall (lit red from inside)
    line, s0, s1 = authored_opening('h', 74.4, 14.4, 15.0, head=1.95)
    cracks.append(('h', line, s0, s1))
    return xa


def clear_path(points, w=1.8):
    """cut an opening wherever a polyline (the rope) crosses a wall"""
    half = int(round(w / 2 / STEP))
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, int(L / 0.05))
        for t in range(n + 1):
            x, zz = x0 + (x1 - x0) * t / n, z0 + (z1 - z0) * t / n
            i = round(x / HC)
            if abs(x - i * HC) < 0.03:
                sm = int(zz / STEP)
                if vstate[i % N, sm % NS] != NONE:
                    cut('v', i, sm - half, sm + half)
            j = round(zz / HC)
            if abs(zz - j * HC) < 0.03:
                sm = int(x / STEP)
                if hstate[j % N, sm % NS] != NONE:
                    cut('h', j, sm - half, sm + half)


def astar(z, a, b, clear=0.4, step=0.3):
    """shortest walkable path (wrap) between two points on a coarse grid,
    keeping `clear` from walls; string-pulled to straight runs"""
    import heapq
    mv = (z.move & SOLID) > 0
    r = int(math.ceil(clear / z.px))
    blk = mv.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                blk |= np.roll(np.roll(mv, dy, 0), dx, 1)
    n = int(round(S / step))
    idx = ((np.arange(n) + 0.5) * step / z.px).astype(int)
    g = blk[np.ix_(idx, idx)]
    sa = (int(a[1] / step) % n, int(a[0] / step) % n)
    sb = (int(b[1] / step) % n, int(b[0] / step) % n)
    g[sa] = g[sb] = False
    dist = {sa: 0.0}
    prev = {}
    pq = [(0.0, sa)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == sb:
            break
        if d > dist.get(u, 1e18):
            continue
        for dj, di, c in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            v = ((u[0] + dj) % n, (u[1] + di) % n)
            if g[v] or (dj and di and (g[(u[0] + dj) % n, u[1]] or g[u[0], (u[1] + di) % n])):
                continue
            nd = d + c
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    if sb not in prev:
        raise RuntimeError(f'no path {a} -> {b}')
    cells = [sb]
    while cells[-1] != sa:
        cells.append(prev[cells[-1]])
    cells.reverse()
    # unwrap into continuous metres
    pts = [(a[0], a[1])]
    cx, cz = a
    for (pj, pi), (qj, qi) in zip(cells, cells[1:]):
        di = (qi - pi + n // 2) % n - n // 2
        dj = (qj - pj + n // 2) % n - n // 2
        cx += di * step
        cz += dj * step
        pts.append((cx, cz))
    pts[-1] = (b[0] + round((cx - b[0]) / S) * S, b[1] + round((cz - b[1]) / S) * S)

    def los(p, q):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        k = max(1, int(L / 0.1))
        for t in range(k + 1):
            x = p[0] + (q[0] - p[0]) * t / k
            y = p[1] + (q[1] - p[1]) * t / k
            if blk[int(y / z.px) % z.nz, int(x / z.px) % z.nx]:
                return False
        return True
    out = [pts[0]]
    i = 0
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not los(pts[i], pts[j]):
            j -= 1
        out.append(pts[j])
        i = j
    return out


# ----------------------------------------------------------------------------- emit
def mat_of_leaf(lid, what):
    lf = leaves[lid]
    if lf['tag'] == 'kitchen':
        return {'wall': 'wall_y', 'floor': 'lino'}[what]
    if lf['tag'] == 'pocket':
        return {'wall': 'wall_white', 'floor': 'vct'}[what]
    return STYLE[lf['dist']][what]


def cell_owner(i, j):
    return owner[j % N, i % N]


def emit_walls(z):
    # posts at lattice points where full walls meet from both axes
    post = np.zeros((N, N), bool)
    for j in range(N):
        for i in range(N):
            E = hstate[j, (i * SUB) % NS] == FULL
            W = hstate[j, (i * SUB - 1) % NS] == FULL
            Sx = vstate[i, (j * SUB) % NS] == FULL
            Nn = vstate[i, (j * SUB - 1) % NS] == FULL
            if (E or W) and (Sx or Nn):
                post[j, i] = True
    nwall = 0
    for axis in ('h', 'v'):
        st = state_of(axis)
        for line in range(N):
            row = st[line]
            # side materials per step
            def mats(s):
                c = s // SUB
                if axis == 'h':
                    return (mat_of_leaf(cell_owner(c, line - 1), 'wall'), mat_of_leaf(cell_owner(c, line), 'wall'))
                return (mat_of_leaf(cell_owner(line, c), 'wall'), mat_of_leaf(cell_owner(line - 1, c), 'wall'))
            s = 0
            # start scanning at a break so runs do not straddle the seam
            while s < NS:
                v = row[s]
                if v == NONE:
                    s += 1
                    continue
                m = mats(s)
                s0 = s
                while s < NS and row[s] == v and mats(s) == m:
                    # split at posts (full walls only)
                    if s > s0 and s % SUB == 0 and v == FULL:
                        pi = s // SUB
                        if (axis == 'h' and post[line, pi]) or (axis == 'v' and post[pi, line]):
                            break
                    s += 1
                emit_run(z, axis, line, s0, s, v, m, post)
                nwall += 1
    # posts
    for j in range(N):
        for i in range(N):
            if not post[j, i]:
                continue
            x, zz = i * HC, j * HC
            h = T / 2
            E = hstate[j, (i * SUB) % NS] == FULL
            W = hstate[j, (i * SUB - 1) % NS] == FULL
            Sx = vstate[i, (j * SUB) % NS] == FULL
            Nn = vstate[i, (j * SUB - 1) % NS] == FULL
            nw = mat_of_leaf(cell_owner(i - 1, j - 1), 'wall')
            ne = mat_of_leaf(cell_owner(i, j - 1), 'wall')
            sw = mat_of_leaf(cell_owner(i - 1, j), 'wall')
            se = mat_of_leaf(cell_owner(i, j), 'wall')
            if not Nn:
                z.vquad(x + h, zz - h, x - h, zz - h, 0, CEIL, ne if not E else nw, (0, -1))
            if not Sx:
                z.vquad(x - h, zz + h, x + h, zz + h, 0, CEIL, sw if not W else se, (0, 1))
            if not E:
                z.vquad(x + h, zz + h, x + h, zz - h, 0, CEIL, se if not Sx else ne, (1, 0))
            if not W:
                z.vquad(x - h, zz - h, x - h, zz + h, 0, CEIL, nw if not Nn else sw, (-1, 0))
            z.block(x - h, zz - h, x + h, zz + h, SOLID, sight=True)
    # lintels over named doors and the crack
    for (axis, line, s0, s1, head) in lintels:
        p = line * HC
        a, b = s0 * STEP, s1 * STEP
        if axis == 'h':
            m = (mat_of_leaf(cell_owner(s0 // SUB, line - 1), 'wall'), mat_of_leaf(cell_owner(s0 // SUB, line), 'wall'))
            z.wall(a, p, b, p, mat=m[0], mat_b=m[1], y0=head, thick=T, ends=False, raster=False)
            z._add_quad(m[0], [(a, head, p - T / 2), (b, head, p - T / 2), (b, head, p + T / 2), (a, head, p + T / 2)],
                        (0, -1, 0), 'wall', [(0, 0), (b - a, 0), (b - a, T), (0, T)])
        else:
            m = (mat_of_leaf(cell_owner(line, s0 // SUB), 'wall'), mat_of_leaf(cell_owner(line - 1, s0 // SUB), 'wall'))
            z.wall(p, a, p, b, mat=m[0], mat_b=m[1], y0=head, thick=T, ends=False, raster=False)
            z._add_quad(m[0], [(p - T / 2, head, a), (p + T / 2, head, a), (p + T / 2, head, b), (p - T / 2, head, b)],
                        (0, -1, 0), 'wall', [(0, 0), (T, 0), (T, b - a), (0, b - a)])
    return nwall


def emit_run(z, axis, line, s0, s1, v, m, post):
    """one straight wall piece on a lattice line between steps s0 and s1"""
    p = line * HC
    a, b = s0 * STEP, s1 * STEP
    end_a = end_b = True
    h = T / 2
    st = state_of(axis)
    perp = vstate if axis == 'h' else hstate

    def at_post(s):
        if s % SUB:
            return False
        pi = (s // SUB) % N
        return post[line, pi] if axis == 'h' else post[pi, line]

    def perp_full(s):
        # a full wall crossing this line at step s (for low walls ending on it)
        if s % SUB:
            return False
        pi = (s // SUB) % N
        return perp[pi, (line * SUB) % NS] == FULL or perp[pi, (line * SUB - 1) % NS] == FULL
    if v == FULL:
        if at_post(s0):
            a += h
            end_a = False
        elif st[line, (s0 - 1) % NS] == FULL:
            end_a = False      # continues collinearly (material change): hidden joint
        if at_post(s1):
            b -= h
            end_b = False
        elif st[line, s1 % NS] == FULL:
            end_b = False
    else:
        if perp_full(s0) or at_post(s0):
            a += h
            end_a = False
        elif st[line, (s0 - 1) % NS] == LOWW:
            end_a = False
        if perp_full(s1) or at_post(s1):
            b -= h
            end_b = False
        elif st[line, s1 % NS] == LOWW:
            end_b = False
    if b - a < 0.02:
        return
    y1 = CEIL if v == FULL else LOW
    cap = None if v == FULL else 'wood'
    if axis == 'h':
        z.wall(a, p, b, p, mat=m[0], mat_b=m[1], y1=y1, thick=T, ends=(end_a, end_b), cap=cap,
               sight=(v == FULL))
    else:
        z.wall(p, a, p, b, mat=m[0], mat_b=m[1], y1=y1, thick=T, ends=(end_a, end_b), cap=cap,
               sight=(v == FULL))


def bar(z, a, b, s, mat, tier='detail'):
    """a square bar (side s) between 3D points a and b, in a vertical plane:
    four long faces and two end caps (a handrail, a bracket)"""
    d = [b[i] - a[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in d))
    d = [c / L for c in d]
    # u: horizontal, perpendicular to the bar; v: completes the frame
    hx, hz = -d[2], d[0]
    hl = math.hypot(hx, hz) or 1.0
    u = (hx / hl, 0.0, hz / hl)
    v = (u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0])
    h = s / 2

    def pt(p, su, sv):
        return tuple(p[i] + u[i] * su * h + v[i] * sv * h for i in range(3))
    for (su0, sv0, su1, sv1, n) in ((1, -1, 1, 1, u), (-1, 1, -1, -1, tuple(-c for c in u)),
                                   (1, 1, -1, 1, v), (-1, -1, 1, -1, tuple(-c for c in v))):
        pts = [pt(a, su0, sv0), pt(b, su0, sv0), pt(b, su1, sv1), pt(a, su1, sv1)]
        z._add_quad(mat, pts, n, tier, [(0, 0), (L, 0), (L, s), (0, s)])
    for (p, sg) in ((a, -1), (b, 1)):
        pts = [pt(p, -1, -1), pt(p, 1, -1), pt(p, 1, 1), pt(p, -1, 1)]
        z._add_quad(mat, pts, tuple(sg * c for c in d), tier, [(0, 0), (s, 0), (s, s), (0, s)])


def build_stair(z, feats):
    """the fire stair in the pocket's west end (see STAIR_X): one 2.2 m wide
    flight of 18 risers dropping 3 m west to a landing and a second fire door.
    The door at the top is baked closed (an occluder) and opened by the game;
    the one at the bottom stays shut in this zone (the next zone carries an
    identical copy of the stair, where it opens)."""
    pz0, pz1 = POCKET[1] * HC, (POCKET[1] + POCKET[3]) * HC
    zi0, zi1 = pz0 + T / 2, pz1 - T / 2                 # stair-side faces of the side walls
    zc = (pz0 + pz1) / 2
    xw, xwt = STAIR_X, 0.15                              # cross wall: the door frame's 15 cm
    xw0, xw1 = xw - xwt / 2, xw + xwt / 2
    xi = T / 2                                           # west wall face (stair side)
    yb = -STAIR_DROP
    xt, xb = STAIR_TOP, STAIR_BOT
    head = 0.10 + 2.043                                  # door opening height (door model)
    half = 0.458
    # side walls: the lattice walls stay (the dark rooms see them, and the bake
    # hashes of the other chunks do not change); the stair gets one tall block
    # face 1 cm in front of each, from the bottom landing up to the ceiling
    ef = 0.01
    z.vquad(xw0, zi0 + ef, xi + ef, zi0 + ef, yb, CEIL, 'cmu', (0, 1))
    z.vquad(xi + ef, zi1 - ef, xw0, zi1 - ef, yb, CEIL, 'cmu', (0, -1))
    # cross wall with the fire door (corridor side white, stair side block)
    z.wall_with_openings(xw, zi0, xw, zi1, [(zc - half - zi0, 2 * half, head)], mat='wall_white', mat_b='cmu',
                         thick=xwt, ends=False)
    z.block(xw0, zc - half, xw1, zc + half, SOLID, sight=True)          # the door, shut
    z.occluder(xw0, 0.0, zc - half, xw1, head, zc + half, color=(157, 150, 130), name='door_pocket')
    # west wall below the corridor floor: block face around the bottom door
    z.vquad(xi + ef, zi0, xi + ef, zc - half, yb, -0.25, 'cmu', (1, 0))
    z.vquad(xi + ef, zc + half, xi + ef, zi1, yb, -0.25, 'cmu', (1, 0))
    z.vquad(xi + ef, zc - half, xi + ef, zc + half, yb + head, -0.25, 'cmu', (1, 0))
    z.occluder(xi - 0.15, yb, zc - half, xi, yb + head, zc + half, color=(157, 150, 130), name='door_bottom')
    # floors: top landing, the flight, the bottom landing
    z.floor(xt, zi0, xw, zi1, y=0.0, mat='stair_concrete')
    z.stairs(xb, zi0, xt, zi1, yb, 0.0, 'e', 'stair_concrete', steps=18)
    z.floor(xi, zi0, xb, zi1, y=yb, mat='stair_concrete')
    # soffits: 2.75 m above every tread
    z.hquad(xt, zi0, xw, zi1, CEIL - 0.01, 'concrete_soffit', up=False)
    z.slope(xb, zi0, xt, zi1, yb + CEIL, CEIL, 'x', 'concrete_soffit', up=False)
    z.hquad(xi, zi0, xb, zi1, yb + CEIL, 'concrete_soffit', up=False)
    # handrail on the north wall: pipe on brackets, 0.9 m above the nosings
    zr = zi0 + ef + 0.075
    ry = 0.9
    bar(z, (xw0 - 0.25, ry, zr), (xt, ry, zr), 0.042, 'rail')
    bar(z, (xt, ry, zr), (xb, yb + ry, zr), 0.042, 'rail')
    bar(z, (xb, yb + ry, zr), (xb - 0.6, yb + ry, zr), 0.042, 'rail')
    for bx in (xw0 - 0.45, xt - 0.3, (xt + xb) / 2, xb + 0.4, xb - 0.45):
        if bx >= xt:
            by = ry
        elif bx <= xb:
            by = yb + ry
        else:
            by = yb + ry + (bx - xb) / (xt - xb) * STAIR_DROP
        z.box(bx - 0.018, by - 0.06, zi0 + ef, bx + 0.018, by - 0.015, zr, 'rail', faces='sewtb', raster=False, tier='detail')
    feats.extend([
        ('fire_door', dict(id='pocket', pos=[xw1, zc], y=0.0, normal=[1, 0], width=2 * half,
                           rect=[xw0, zc - half, xw1, zc + half])),
        ('fire_door', dict(id='stair_bottom', pos=[xi, zc], y=yb, normal=[1, 0], width=2 * half,
                           rect=[xi - 0.15, zc - half, xi, zc + half], locked=True, void=True)),
        ('stair', dict(rect=[xi, zi0, xw0, zi1], top=[xt + 0.6, zc], bottom=[xb - 1.2, zc], y0=yb, y1=0.0)),
        ('checkpoint', dict(id='stair', pos=[xt + 0.7, zc], yaw=math.pi / 2)),
    ])


def stair_lights(z):
    """caged bulkheads on their own circuit (the stair keeps its light in the
    blackout). Called last: light ids are list positions."""
    pz0, pz1 = POCKET[1] * HC, (POCKET[1] + POCKET[3]) * HC
    zi0, zc = pz0 + T / 2 + 0.01, (pz0 + pz1) / 2
    xw0, xi = STAIR_X - 0.075, T / 2 + 0.01
    xt, xb, yb = STAIR_TOP, STAIR_BOT, -STAIR_DROP
    xm = (xt + xb) / 2
    ym = yb + (xm - xb) / (xt - xb) * STAIR_DROP
    z.light('bulkhead', (xw0 - 0.09, 2.40, zc), size=(0.28, 0.14), dir=(-1, 0, 0), circuit='stair', power=20,
            mount=[xw0, 2.40, zc])
    z.light('bulkhead', (xm, ym + 2.30, zi0 + 0.09), size=(0.28, 0.14), dir=(0, 0, 1), circuit='stair', power=18,
            state='flicker', mount=[xm, ym + 2.30, zi0])
    z.light('bulkhead', (xi + 0.09, yb + 2.45, zc), size=(0.28, 0.14), dir=(1, 0, 0), circuit='stair', power=18,
            mount=[xi, yb + 2.45, zc])


# half the width of each wall-mounted feature (m), for on_wall
WALL_HALF = {'clock': 0.2, 'outlet': 0.06, 'phone': 0.08, 'wall_map': 0.85, 'tally': 0.2}


def on_wall(z, pos, normal, half, reach=8.0):
    """pos on a wall face (normal out of the wall). If the wall is not there
    behind it over its whole width (an opening, a gap), slide along the wall
    to the nearest spot where it is, with the room free in front. None if
    there is no such spot within reach."""
    def solid(x, zz):
        c = int(math.floor(x / z.px)) % z.nx
        r = int(math.floor(zz / z.px)) % z.nz
        return bool(z.move[r, c] & SOLID)
    nx, nz = normal
    tx, tz = -nz, nx

    steps = max(2, int(math.ceil(2 * half / 0.08)))
    span = [-half + 2 * half * k / steps for k in range(steps + 1)]

    def ok(x, zz):
        for s in span:
            if not solid(x + tx * s - nx * 0.07, zz + tz * s - nz * 0.07):
                return False
            if solid(x + tx * s + nx * 0.16, zz + tz * s + nz * 0.16):
                return False
        return True
    x, zz = pos
    if ok(x, zz):
        return pos
    d = 0.05
    while d <= reach:
        for sgn in (1, -1):
            cx, cz = x + tx * d * sgn, zz + tz * d * sgn
            if ok(cx, cz):
                return [round(cx, 4), round(cz, 4)]
        d += 0.05
    return None


def cross_pillar(z, cx, cz, a=0.75, h=0.3, mat='wall_y'):
    q = z.vquad
    q(cx + a, cz - h, cx + a, cz + h, 0, CEIL, mat, (1, 0))
    q(cx - a, cz + h, cx - a, cz - h, 0, CEIL, mat, (-1, 0))
    q(cx + h, cz + a, cx - h, cz + a, 0, CEIL, mat, (0, 1))
    q(cx - h, cz - a, cx + h, cz - a, 0, CEIL, mat, (0, -1))
    q(cx + h, cz - h, cx + a, cz - h, 0, CEIL, mat, (0, -1))
    q(cx + a, cz + h, cx + h, cz + h, 0, CEIL, mat, (0, 1))
    q(cx - a, cz - h, cx - h, cz - h, 0, CEIL, mat, (0, -1))
    q(cx - h, cz + h, cx - a, cz + h, 0, CEIL, mat, (0, 1))
    q(cx - h, cz - h, cx - h, cz - a, 0, CEIL, mat, (-1, 0))
    q(cx + h, cz - a, cx + h, cz - h, 0, CEIL, mat, (1, 0))
    q(cx - h, cz + a, cx - h, cz + h, 0, CEIL, mat, (-1, 0))
    q(cx + h, cz + h, cx + h, cz + a, 0, CEIL, mat, (1, 0))
    z.block(cx - a, cz - h, cx + a, cz + h, SOLID, sight=True)
    z.block(cx - h, cz - a, cx + h, cz + a, SOLID, sight=True)


def run_clear(z, x0, x1, zw, depth=0.6, side='n'):
    """where a counter run from x0 toward x1 along the wall face z = zw must
    stop: 2 cm short of the first wall, stub or pillar inside its footprint"""
    sgn = 1 if side == 'n' else -1

    def solid(x, zz):
        c = int(math.floor(x / z.px)) % z.nx
        r = int(math.floor(zz / z.px)) % z.nz
        return bool(z.move[r, c] & SOLID)
    x = x0
    while x < x1:
        for d in (0.08, depth / 2, depth - 0.05):
            if solid(x + 0.03, zw + sgn * d):
                return round(x - 0.02, 3)
        x += 0.05
    return x1


def cabinet_run(z, x0, x1, zw, depth=0.6, uppers=True, side='n'):
    """a kitchen counter run along a wall face at z = zw (side 'n': wall to the north),
    cut short where a wall stub stands in the way"""
    want = x1
    x1 = run_clear(z, x0, x1, zw, depth, side)
    if x1 != want:
        print(f'  counter run at z={zw:.2f}: x {x0:.2f}-{want:.2f} cut to {x1:.2f}')
    if x1 - x0 < 0.5:
        return None
    sgn = 1 if side == 'n' else -1
    za, zb = zw, zw + sgn * depth
    zc = zw + sgn * (depth + 0.03)
    z.box(x0, 0, za, x1, 0.86, zb, 'laminate', faces='sewt' if side == 'n' else 'newt', flags=SOLID, sight=False)
    z.box(x0 - 0.02, 0.86, za, x1 + 0.02, 0.90, zc, 'counter', faces='nsewt', raster=False)
    if uppers:
        zu = zw + sgn * 0.34
        z.box(x0, 1.45, za, x1, 2.12, zu, 'laminate', faces='sewb' if side == 'n' else 'newb', raster=False)
    # (the extents as built, so the runtime can draw doors, pulls and the toe-kick on them)
    return ('counter_run', dict(pos=[(x0 + x1) / 2, zw + sgn * depth / 2], x0=x0, x1=x1, zw=zw,
                                depth=depth, side=side, uppers=uppers))


def ceiling_hole(z, cx, cz, holes):
    """a missing 1.2 m ceiling tile (the dark plenum above shows)"""
    x0, z0, x1, z1 = cx - 0.6, cz - 0.6, cx + 0.6, cz + 0.6
    holes.append((x0, z0, x1, z1))
    top = CEIL + 0.55
    z.vquad(x0, z0, x1, z0, CEIL, top, 'plenum', (0, 1))
    z.vquad(x1, z1, x0, z1, CEIL, top, 'plenum', (0, -1))
    z.vquad(x1, z0, x1, z1, CEIL, top, 'plenum', (-1, 0))
    z.vquad(x0, z1, x0, z0, CEIL, top, 'plenum', (1, 0))
    z.hquad(x0, z0, x1, z1, top, 'plenum', up=False)


def wall_free_square(z, cx, cz, r):
    """no sight-blocking raster inside the square (cx +- r, cz +- r)"""
    c0, r0, c1, r1 = z._rect_px(cx - r, cz - r, cx + r, cz + r)
    rows = [rr % z.nz for rr in range(r0, r1)]
    cols = [cc % z.nx for cc in range(c0, c1)]
    return not z.sight[np.ix_(rows, cols)].any()


# ----------------------------------------------------------------------------- main
def main():
    build_leaves()
    fill_owner()
    find_segments()
    connect()
    author_openings()
    spawn = (33.6, 14.4)
    sealed = {lf['id'] for lf in leaves if lf['tag'] == 'pocket'}
    clear_path(ROPE, 1.8)
    ensure_connected(leaf_at(*spawn)['id'], sealed)
    add_stubs()
    rope = ROPE

    z = Zone('lobby', kind='lobby', size=(S, S), wrap=True, ceil=CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    z.surface('carpet', bake=(150, 136, 84), tier='floor', kit='carpet_l0')
    z.surface('carpet_long', bake=(150, 126, 82), tier='floor', kit='carpet_long')
    z.surface('carpet_wet', bake=(112, 100, 66), tier='floor', kit='carpet_wet')
    z.surface('vct', bake=(146, 146, 140), tier='floor', kit='vct')
    z.surface('lino', bake=(186, 182, 150), tier='floor', kit='lino')
    z.surface('wall_y', bake=(206, 192, 118), tier='wall', kit='wall_l0')
    z.surface('wall_stripe', bake=(200, 182, 104), tier='wall', kit='wall_stripe')
    z.surface('wall_wet', bake=(190, 176, 110), tier='wall', kit='wall_wet')
    z.surface('wall_white', bake=(220, 218, 208), tier='wall', kit='wall_white')
    z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')
    z.surface('plenum', bake=(46, 44, 40), tier='ceiling', kit='paint')
    z.surface('wood', bake=(120, 84, 52), tier='module', kit='wood_trim')
    z.surface('laminate', bake=(214, 204, 178), tier='module', kit='laminate')
    z.surface('counter', bake=(196, 182, 156), tier='module', kit='counter')
    z.surface('steel', bake=(150, 152, 150), tier='module', kit='paint')
    z.surface('appliance', bake=(222, 220, 212), tier='module', kit='paint')
    z.surface('fabric', bake=(112, 92, 70), tier='module', kit='paint')
    z.surface('cmu', bake=(196, 194, 184), tier='wall', kit='cmu')
    z.surface('stair_concrete', bake=(122, 120, 112), tier='floor', kit='stair_concrete')
    z.surface('concrete_soffit', bake=(150, 150, 146), tier='ceiling', kit='concrete_soffit')
    z.surface('rail', bake=(92, 46, 34), tier='detail', kit='paint')

    # floors: one quad per leaf
    for lf in leaves:
        x0, z0 = lf['x'] * HC, lf['z'] * HC
        if lf['tag'] == 'pocket':
            x0 = STAIR_X          # (the stair has its own floors)
        z.floor(x0, z0, lf['x'] * HC + lf['w'] * HC, z0 + lf['h'] * HC, mat=mat_of_leaf(lf['id'], 'floor'))

    nwall = emit_walls(z)

    # pillar hall: big cruciform pillars (3.6 m tip to tip, 1.2 m arms) on a
    # 7.2 m pitch; the lanes between rows are 3.6 m clear
    for k in range(8):
        for m in range(4):
            cross_pillar(z, 28.8 + 3.6 + 7.2 * k, 3.6 + 7.2 * m, a=1.8, h=0.6)

    holes = []
    feats = []
    # ------------------------------------------------------------------ the kitchen
    kx0, kz0 = KITCHEN[0] * HC, KITCHEN[1] * HC
    kx1, kz1 = kx0 + KITCHEN[2] * HC, kz0 + KITCHEN[3] * HC
    wall_n = kz0 + T / 2
    runs = [cabinet_run(z, kx0 + 0.6, 50.4, wall_n), cabinet_run(z, 51.15, 54.6, wall_n)]
    z.box(50.35, 1.55, wall_n, 51.2, 1.95, wall_n + 0.55, 'steel', faces='nsewtb', raster=False)   # hood, no stove
    z.box(54.75, 0, wall_n + 0.02, 55.55, 1.76, wall_n + 0.74, 'appliance', faces='nsewt')          # fridge
    # (the boxes' extents for the runtime detail: fronts, pulls, grilles)
    feats += [r for r in runs if r]
    feats.append(('hood', dict(pos=[50.775, wall_n + 0.275], box=[50.35, 1.55, wall_n, 51.2, 1.95, wall_n + 0.55], side='n')))
    feats.append(('fridge_box', dict(pos=[55.15, wall_n + 0.38], box=[54.75, 0.0, wall_n + 0.02, 55.55, 1.76, wall_n + 0.74], side='n')))
    z.box(50.1, 0.72, 69.3, 52.5, 0.76, 70.5, 'wood', faces='nsewtb', raster=False)                   # table top
    z.block(50.1, 69.3, 52.5, 70.5, SOLID, sight=False)
    for (lx, lz) in ((50.18, 69.38), (52.38, 69.38), (50.18, 70.38), (52.38, 70.38)):
        z.box(lx, 0, lz, lx + 0.05, 0.72, lz + 0.05, 'wood', faces='nsew', flags=SOLID)
    z.light('round', (51.6, CEIL - 0.03, 70.2), size=0.42, power=34, circuit='kitchen')
    z.light('tv', (48.6, 0.95, 72.62), size=(0.42, 0.32), dir=(0.55, 0, -0.83), circuit='tv', power=2.2)
    z.block(kx0 + T / 2, kz0 + T / 2, kx1 - T / 2, kz1 - T / 2, NOENTITY | NOSPAWN, sight=False)
    feats += [
        ('kitchen', dict(pos=[51.6, 70.2], rect=[kx0, kz0, kx1, kz1])),
        ('tv', dict(pos=[48.6, 72.7], yaw=math.atan2(-0.55, 0.83))),
        ('fridge', dict(pos=[55.15, 66.48], yaw=math.pi)),
        ('fridge_note', dict(pos=[55.15, 66.84], y=1.38, normal=[0, 1])),
        ('stretched_chair', dict(pos=[50.6, 68.8], yaw=0.3)),
        ('stretched_chair', dict(pos=[52.3, 71.1], yaw=2.8)),
        ('stretched_chair', dict(pos=[49.4, 70.4], yaw=1.4)),
        ('checkpoint', dict(id='kitchen', pos=[52.8, 72.6], yaw=math.pi / 2)),
    ]
    z.sound('tv', (48.6, 1.0, 72.7), kind='beacon', clip='tv_programme', gain=1.0)
    z.sound('fridge', (55.15, 0.4, 66.5), kind='loop', clip='fridge_hum', gain=0.5)

    # ------------------------------------------------------------------ the exit pocket
    px0, pz0 = POCKET[0] * HC, POCKET[1] * HC
    px1, pz1 = px0 + POCKET[2] * HC, pz0 + POCKET[3] * HC
    pzc = (pz0 + pz1) / 2
    z.light('exit_sign', (STAIR_X + 0.075 + 0.16, 2.62 - 0.1, pzc), size=(0.30, 0.16), dir=(1, 0, 0), circuit='emergency',
            fixture='exit_sign_pendant')
    z.light('bulkhead', (14.6, 2.35, pz1 - T / 2 - 0.05), size=(0.34, 0.16), dir=(0, 0, -1), circuit='emergency',
            color=(1.0, 0.16, 0.08), power=26, mount=[14.6, 2.35, pz1 - T / 2])
    z.light('linear', (13.4, CEIL - 0.03, pzc), size=(1.5, 0.18), circuit='dark', power=26)
    build_stair(z, feats)
    z.block(px0 + T / 2, pz0 + T / 2, px1 - T / 2, pz1 - T / 2, NOENTITY | NOSPAWN, sight=False)
    for (axis, line, s0, s1) in cracks:
        a, b = s0 * STEP, s1 * STEP
        z.block(a - 0.15, line * HC - 0.45, b + 0.15, line * HC + 0.45, NOENTITY | NOSPAWN, sight=False)
        feats.append(('crack', dict(pos=[(a + b) / 2, line * HC], normal=[0, -1], width=b - a)))
    feats += [
        ('phone', dict(pos=[12.2, pz1 - T / 2], y=1.42, normal=[0, -1])),
        ('pocket', dict(rect=[STAIR_X, pz0, px1, pz1])),
        # the stair carries on in the next zone (an identical copy there)
        ('connector', dict(id='lobby_a2', to='a2', frame=[5.8, -1.5, pzc, 0.0], rect=[0.0, pz0, STAIR_X + 0.075, pz1])),
    ]
    z.sound('phone', (12.2, 1.4, pz1 - 0.2), kind='beacon', clip='phone_ring', gain=1.0)

    # ------------------------------------------------------------------ the camp
    camp = (93.0, 13.8)
    z.light('work_lamp', (96.2, 1.75, 15.0), dir=(-0.93, -0.30, -0.2), angle=1.2, power=150, circuit='camp')
    feats += [
        ('camp', dict(pos=list(camp), yaw=-math.pi / 2)),
        ('checkpoint', dict(id='camp', pos=[91.2, 16.8], yaw=math.pi)),
        ('wall_map', dict(pos=[93.0, 9.6 + T / 2], normal=[0, 1], y=1.5)),
    ]
    z.sound('radio', (92.4, 0.6, 12.6), kind='beacon', clip='camp_radio', gain=1.0)

    # ------------------------------------------------------------------ the rope and the cut
    z.box(91.5, 0, 65.7, 92.1, CEIL, 66.3, 'wall_stripe', faces='nsew')   # the pillar the rope goes round
    feats += [
        ('rope', dict(points=[list(p) for p in rope])),
        ('rope_chair', dict(pos=[91.8, 72.0], yaw=0.2)),
        ('rope_cut', dict(pos=[91.8, 79.2])),
        ('checkpoint', dict(id='cut', pos=[91.8, 78.0], yaw=0.0)),
        ('outlet', dict(pos=[90.0 + T / 2, 79.8], normal=[1, 0], live=True)),
        ('sighting', dict(player=[102.6, 31.0], entity=[105.6, 52.0], toward=[102.6, 70.0])),
    ]
    for n, (x, zz, yaw) in enumerate([(97.0, 15.8, -1.9), (102.6, 26.0, 0.0), (102.6, 39.0, 0.0),
                                      (102.6, 40.2, 0.0), (97.6, 57.7, 1.57), (91.8, 63.0, 0.0),
                                      (91.8, 75.0, 0.0)]):
        feats.append(('clip', dict(pos=[x, zz], yaw=yaw, n=n + 1)))
    # the cache room off corridor B (two clips at z 39-40 mark the branch)
    cache = leaf_at(99.0, 39.6)
    cx0, cz0 = cache['x'] * HC, cache['z'] * HC
    feats.append(('cache', dict(pos=[cx0 + cache['w'] * HC / 2, cz0 + cache['h'] * HC / 2],
                                rect=[cx0, cz0, cx0 + cache['w'] * HC, cz0 + cache['h'] * HC])))
    z.sound('ballast', (102.6, 2.7, 44.0), kind='loop', clip='ballast_buzz', gain=0.5)

    # ------------------------------------------------------------------ landmarks in the lobby rooms
    # half-kitchen insert (no stove under the hood) in the north-west rooms
    hk = max((lf for lf in leaves if lf['kind'] == 'room' and lf['dist'] == 'ROOMS' and lf['x'] < 24 and lf['z'] < 24
              and lf['w'] >= 4 and lf['h'] >= 4), key=lambda lf: lf['w'] * lf['h'])
    hx0, hz0 = hk['x'] * HC, hk['z'] * HC
    runs = [cabinet_run(z, hx0 + 0.6, hx0 + 2.4, hz0 + T / 2),
            cabinet_run(z, hx0 + 3.15, hx0 + min(hk['w'] * HC - 0.6, 5.4), hz0 + T / 2)]
    z.box(hx0 + 2.35, 1.55, hz0 + T / 2, hx0 + 3.2, 1.95, hz0 + T / 2 + 0.55, 'steel', faces='nsewtb', raster=False)
    feats += [r for r in runs if r]
    feats.append(('hood', dict(pos=[hx0 + 2.775, hz0 + T / 2 + 0.275],
                               box=[hx0 + 2.35, 1.55, hz0 + T / 2, hx0 + 3.2, 1.95, hz0 + T / 2 + 0.55], side='n')))
    feats.append(('half_kitchen', dict(pos=[hx0 + hk['w'] * HC / 2, hz0 + hk['h'] * HC / 2])))
    feats.append(('stretched_chair', dict(pos=[hx0 + 2.0, hz0 + 2.4], yaw=2.2)))
    # the lone couch: middle of a big room south of the pillar hall
    cr = max((lf for lf in leaves if lf['kind'] == 'room' and lf['dist'] == 'ROOMS' and 24 <= lf['x'] < 48
              and 24 <= lf['z'] < 48), key=lambda lf: min(lf['w'], lf['h']) * 100 + lf['w'] * lf['h'])
    ccx, ccz = (cr['x'] + cr['w'] / 2) * HC, (cr['z'] + cr['h'] / 2) * HC
    # (the worn sofa model, its back to +z like the boxes it replaced)
    z.prop('old_sofa', (ccx, 0.0, ccz), yaw=math.pi, footprint=(2.0, 0.93), flags=SOLID, sight=False)
    feats.append(('couch', dict(pos=[ccx, ccz], yaw=math.pi)))
    # the stopped clock: on a wall in the rooms south of the east pillar hall
    ck = max((lf for lf in leaves if lf['kind'] == 'room' and lf['dist'] == 'ROOMS' and 48 <= lf['x'] < 72
              and 24 <= lf['z'] < 48), key=lambda lf: lf['w'])
    feats.append(('clock', dict(pos=[(ck['x'] + ck['w'] / 2) * HC, ck['z'] * HC + T / 2], y=2.05, normal=[0, 1])))

    # ------------------------------------------------------------------ ceiling holes (wet and dark)
    tried = 0
    for dist, count in (('WET', 7), ('DARK', 9)):
        done = 0
        while done < count and tried < 4000:
            tried += 1
            cx, cz = rng.randint(1, N - 1) * HC, rng.randint(1, N - 1) * HC
            lf = leaf_at(cx + 0.01, cz + 0.01)
            if lf['dist'] != dist or lf['kind'] != 'room':
                continue
            if any(abs(cx - (h[0] + 0.6)) < 2.4 and abs(cz - (h[1] + 0.6)) < 2.4 for h in holes):
                continue
            if not wall_free_square(z, cx, cz, 0.75):
                continue
            # (fixtures sit at odd multiples of 1.2; keep holes off them)
            if (round(cx / HC) % 2 == 1) and (round(cz / HC) % 2 == 1):
                continue
            ceiling_hole(z, cx, cz, holes)
            feats.append(('fallen_tile', dict(pos=[cx + rng.uniform(-0.4, 0.4), cz + rng.uniform(-0.4, 0.4)],
                                              yaw=rng.uniform(-3, 3), wet=dist == 'WET')))
            if dist == 'WET':
                feats.append(('puddle', dict(pos=[cx, cz], r=rng.uniform(0.7, 1.2))))
                z.sound(f'drip{done}', (cx, 2.6, cz), kind='loop', clip='drip', gain=0.6)
            done += 1
    z.ceiling(0, 0, S, S, mat='ceil_t', holes=holes)

    # ------------------------------------------------------------------ troffers
    nfix = 0
    for cj in range(N // 2):
        for ci in range(N // 2):
            cx, cz = (ci + 0.5) * 2.4, (cj + 0.5) * 2.4
            lf = leaf_at(cx + 0.01, cz + 0.01)
            if lf['tag'] in ('kitchen', 'pocket'):
                continue
            if any(h[0] < cx < h[2] and h[1] < cz < h[3] for h in holes):
                continue
            if not wall_free_square(z, cx, cz, 0.6):
                continue
            st = STYLE[lf['dist']]
            r = rng.random()
            if lf['tag'] == 'camp':
                state = 'on' if r < .7 else 'off'
            elif r < st['on']:
                state = 'on'
            elif r < st['on'] + st['flick']:
                state = 'flicker'
            elif r < st['on'] + st['flick'] + st['off']:
                state = 'off'
            else:
                continue
            # spawn: everything around the blue square works
            if math.hypot(cx - 33.6, cz - 14.4) < 9:
                state = 'on'
            z.light('troffer', (cx, CEIL - 0.012, cz), size=(1.2, 1.2), state=state, circuit=st['circuit'],
                    power=st['power'], color=st['color'], cell=[ci, cj])
            nfix += 1

    # ------------------------------------------------------------------ the wet rooms: puddles and buckets
    for _ in range(14):
        for _ in range(40):
            lf = rng.choice([l for l in leaves if l['dist'] == 'WET'])
            x = (lf['x'] + rng.uniform(0.8, lf['w'] - 0.8)) * HC
            zz = (lf['z'] + rng.uniform(0.8, lf['h'] - 0.8)) * HC
            if z.free(x, zz, 0.5):
                feats.append(('puddle', dict(pos=[x, zz], r=rng.uniform(0.5, 1.4))))
                break
    for _ in range(6):
        for _ in range(40):
            lf = rng.choice([l for l in leaves if l['dist'] == 'WET'])
            x = (lf['x'] + rng.uniform(0.6, lf['w'] - 0.6)) * HC
            zz = (lf['z'] + rng.uniform(0.6, lf['h'] - 0.6)) * HC
            if z.free(x, zz, 0.45):
                feats.append(('bucket', dict(pos=[x, zz], yaw=rng.uniform(-3, 3))))
                z.block(x - 0.16, zz - 0.16, x + 0.16, zz + 0.16, SOLID, sight=False)
                break
    for f in feats:
        if f[0] == 'puddle':
            x, zz = f[1]['pos']
            r = f[1]['r'] * 0.6
            z.block(x - r, zz - r, x + r, zz + r, WATER, sight=False)

    # ------------------------------------------------------------------ the cord and Dan's arrows
    cord = astar(z, (90.45, 79.8), (48.9, 72.3), clear=0.45)
    feats.append(('cord', dict(points=[[round(p[0], 3), round(p[1], 3)] for p in cord])))
    darr = astar(z, (45.9, 71.4), (14.62, 73.7), clear=0.55)
    acc, last = 0.0, None
    for p, q in zip(darr, darr[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        yaw = math.atan2(-(q[0] - p[0]), -(q[1] - p[1]))
        t = 0.0
        while t < L:
            if acc <= 0:
                x, zz = p[0] + (q[0] - p[0]) * t / L, p[1] + (q[1] - p[1]) * t / L
                feats.append(('refl_arrow', dict(pos=[x % S, zz % S], yaw=yaw)))
                acc = 5.5
            step_ = min(0.3, L - t)
            t += step_
            acc -= step_
    feats.append(('dan_path', dict(points=[[round(p[0], 3), round(p[1], 3)] for p in darr])))

    # ------------------------------------------------------------------ spawn, scatter, districts
    feats += [
        ('spawn', dict(pos=list(spawn), yaw=-math.pi / 2)),
        ('checkpoint', dict(id='start', pos=list(spawn), yaw=-math.pi / 2)),
        ('tape_square', dict(pos=list(spawn), size=1.2)),
        # on the tip of the cruciform pillar ahead of the spawn (39.6, 10.8),
        # its face toward you as you set off
        ('tally', dict(pos=[39.6, 10.8 + 1.8], normal=[0, 1], y=1.3)),
    ]
    z.block(spawn[0] - 8, spawn[1] - 8, spawn[0] + 8, spawn[1] + 8, NOSPAWN, sight=False)
    # outlets and vents along walls, office chairs and boxes in rooms
    for _ in range(90):
        for _ in range(30):
            lf = rng.choice(leaves)
            if lf['kind'] not in ('room',):
                continue
            side = rng.choice('nsew')
            if side in 'ns':
                x = (lf['x'] + rng.uniform(0.5, lf['w'] - 0.5)) * HC
                zz = (lf['z'] if side == 'n' else lf['z'] + lf['h']) * HC
                st = hstate[(lf['z'] if side == 'n' else lf['z'] + lf['h']) % N, int(x / STEP) % NS]
                nrm = [0, 1] if side == 'n' else [0, -1]
                zz += nrm[1] * T / 2
            else:
                zz = (lf['z'] + rng.uniform(0.5, lf['h'] - 0.5)) * HC
                x = (lf['x'] if side == 'w' else lf['x'] + lf['w']) * HC
                st = vstate[(lf['x'] if side == 'w' else lf['x'] + lf['w']) % N, int(zz / STEP) % NS]
                nrm = [1, 0] if side == 'w' else [-1, 0]
                x += nrm[0] * T / 2
            if st != FULL:
                continue
            feats.append(('outlet' if rng.random() < .6 else 'vent', dict(pos=[x, zz], normal=nrm)))
            break
    for kind, n in (('chair', 9), ('box', 12)):
        for _ in range(n):
            for _ in range(40):
                lf = rng.choice(leaves)
                if lf['kind'] != 'room' or lf['dist'] in ('LONG',):
                    continue
                x = (lf['x'] + rng.uniform(0.7, lf['w'] - 0.7)) * HC
                zz = (lf['z'] + rng.uniform(0.7, lf['h'] - 0.7)) * HC
                if z.free(x, zz, 0.6):
                    feats.append((kind, dict(pos=[x, zz], yaw=rng.uniform(-3.1, 3.1))))
                    break
    # wall-mounted things were placed before the openings were widened: slide
    # each along its own wall to the nearest stretch that is really there
    kept = []
    for t, kw in feats:
        if t in WALL_HALF and 'normal' in kw:
            p = on_wall(z, kw['pos'], kw['normal'], WALL_HALF[t])
            if p is None:
                print(f'[lobby] {t} at {kw["pos"]}: no wall near it, left out')
                continue
            if p != kw['pos']:
                print(f'[lobby] {t} moved along its wall {kw["pos"]} -> {p}')
                kw = dict(kw, pos=p)
        kept.append((t, kw))
    for t, kw in kept:
        z.feature(t, **kw)
    districts = []
    for bz in range(4):
        for bx in range(4):
            districts.append({'name': PLAN[bz][bx], 'rect': [bx * B * HC, bz * B * HC, (bx + 1) * B * HC, (bz + 1) * B * HC]})
    districts.append({'name': 'stair', 'rect': [0.0, POCKET[1] * HC, STAIR_X, (POCKET[1] + POCKET[3]) * HC]})
    for lf in leaves:
        if lf['tag'] in ('corr_a', 'corr_b', 'corr_c', 'kitchen', 'pocket', 'camp'):
            districts.append({'name': lf['tag'], 'rect': [lf['x'] * HC, lf['z'] * HC, (lf['x'] + lf['w']) * HC,
                                                          (lf['z'] + lf['h']) * HC]})
    stair_lights(z)
    z.meta.update({'districts': districts, 'fixtureGrid': True, 'seed': SEED})
    report(z, nwall, nfix)
    z.export(extra={'districts': districts, 'fixtureGrid': True, 'rope': [list(p) for p in rope]})
    preview(z, rope, cord, darr)


def report(z, nwall, nfix):
    """opening widths (walkable runs between two wall ends) and counts"""
    widths = defaultdict(int)
    for st in (hstate, vstate):
        for line in range(N):
            row = st[line]
            s = 0
            while s < NS:
                if row[s] != NONE:
                    s += 1
                    continue
                s0 = s
                while s < NS and row[s] == NONE:
                    s += 1
                if 0 < s0 and s < NS and row[s0 - 1] != NONE and row[s % NS] != NONE:
                    w = round((s - s0) * STEP, 2)
                    if w < 4.0:
                        widths[w] += 1
    tot = sum(widths.values())
    narrow = sum(v for w, v in widths.items() if w < 1.3)
    print(f'[lobby] seed {SEED}: {len(leaves)} leaves, {len(segs)} wall segments, {nwall} wall pieces, '
          f'{nfix} fixtures, {len(z.quads)} quads')
    print('[lobby] openings between wall ends:', tot, 'of which < 1.3 m:', narrow,
          ' widths:', sorted(widths.items()))


def preview(z, rope, cord=(), darr=()):
    from PIL import Image, ImageDraw
    sc = 6
    img = Image.new('RGB', (int(S * sc), int(S * sc)), (20, 20, 20))
    d = ImageDraw.Draw(img)
    col = {'PILLAR': (70, 66, 40), 'ROOMS': (52, 48, 30), 'CAMP': (40, 52, 60), 'LONG': (64, 46, 30),
           'WET': (30, 46, 52), 'KITCHEN': (52, 48, 30), 'DARK': (16, 16, 20)}
    for lf in leaves:
        c = col[lf['dist']]
        if lf['tag'] == 'kitchen':
            c = (60, 80, 50)
        if lf['tag'] == 'pocket':
            c = (90, 20, 20)
        d.rectangle([lf['x'] * HC * sc, lf['z'] * HC * sc, (lf['x'] + lf['w']) * HC * sc - 1,
                     (lf['z'] + lf['h']) * HC * sc - 1], fill=c)
    mv = z.move
    rgb = np.asarray(img).copy()
    big = np.kron(mv, np.ones((int(sc * z.px), int(sc * z.px)), np.uint8)) if sc * z.px == int(sc * z.px) else None
    if big is None:
        ys = (np.arange(rgb.shape[0]) / (sc * z.px)).astype(int).clip(0, z.nz - 1)
        xs = (np.arange(rgb.shape[1]) / (sc * z.px)).astype(int).clip(0, z.nx - 1)
        big = mv[np.ix_(ys, xs)]
    rgb[(big & SOLID) > 0] = (225, 214, 160)
    rgb[((big & WATER) > 0) & ((big & SOLID) == 0)] = (60, 110, 140)
    img = Image.fromarray(rgb)
    d = ImageDraw.Draw(img)
    for L in z.lights:
        x, zz = L['pos'][0] * sc, L['pos'][2] * sc
        c = {'on': (255, 255, 200), 'flicker': (255, 160, 60), 'off': (90, 90, 90)}.get(L['state'], (255, 0, 0))
        if L['kind'] != 'troffer':
            c = (255, 60, 60) if L['circuit'] == 'emergency' else (120, 200, 255)
            d.ellipse([x - 4, zz - 4, x + 4, zz + 4], outline=c)
        else:
            d.point((x, zz), fill=c)
    d.line([(p[0] * sc, p[1] * sc) for p in rope], fill=(220, 30, 30), width=2)
    if cord:
        d.line([(p[0] * sc, p[1] * sc) for p in cord], fill=(255, 140, 0), width=2)
    if darr:
        d.line([(p[0] * sc, p[1] * sc) for p in darr], fill=(120, 255, 120), width=1)
    for f in z.features:
        if 'pos' not in f:
            continue
        x, zz = f['pos'][0] * sc, f['pos'][1] * sc
        if f['type'] in ('spawn', 'camp', 'tv', 'exit_door', 'crack', 'rope_cut', 'phone', 'couch', 'half_kitchen', 'cache'):
            d.ellipse([x - 5, zz - 5, x + 5, zz + 5], outline=(255, 0, 255), width=2)
            d.text((x + 6, zz - 6), f['type'], fill=(255, 200, 255))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'lobby', 'districts.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print('[lobby] preview', out)


if __name__ == '__main__':
    main()
