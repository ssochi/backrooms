#!/usr/bin/env python3
"""
Level 0 ("the Lobby") layout generator.

Produces a toroidal (wrap-around) map so the rooms feel endless:
  * a fine collision raster (0.15 m pixels) of walls/pillars,
  * merged wall faces per 19.2 m chunk, floor/ceiling rects, and a
    lightmap UV atlas packing for every chunk (consumed by Blender),
  * ceiling light fixtures with states (on / off / flicker / broken / missing),
  * navigation data (1.2 m half-cell graph, narrow "wall gaps" flagged),
  * gameplay features (spawn, expedition camp, tape-arrow trail, exit door,
    scripted event points).

World convention (three.js): X = raster column * PX, Z = raster row * PX, Y up.
Blender convention used by the build script: (X, -Z, Y).

Run:  python3 tools/level/gen_level0.py
"""
import json, math, os, random, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT_PUBLIC = os.path.join(ROOT, 'public', 'levels', 'level0')
OUT_BUILD = os.path.join(ROOT, 'tools', 'level', 'out')

SEED = 19960713
PX = 0.15                 # metres per raster pixel
HC = 8                    # raster px per half-cell (1.2 m)
NHC = 96                  # half-cells per side
N = NHC * HC              # 768 raster px per side (115.2 m)
CELLS = NHC // 2          # 48 light cells (2.4 m)
CHUNK_HC = 16             # half-cells per chunk (19.2 m)
CHUNK_PX = CHUNK_HC * HC  # 128
NCHUNK = NHC // CHUNK_HC  # 6
WALL_H = 2.75             # floor to ceiling (m)
SIZE_M = N * PX           # 115.2

OPEN, ROOMS, CORRIDORS, MAZE = 0, 1, 2, 3
ZONE_NAMES = ['open', 'rooms', 'corridors', 'maze']

rng = random.Random(SEED)
nrng = np.random.default_rng(SEED)


# ----------------------------------------------------------------------------
# periodic noise on the torus
# ----------------------------------------------------------------------------
def torus_noise(n, terms=7, kmax=4, seed=0):
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    f = np.zeros((n, n))
    for _ in range(terms):
        kx, ky = r.integers(-kmax, kmax + 1, size=2)
        if kx == 0 and ky == 0:
            kx = 1
        amp = 1.0 / math.hypot(kx, ky)
        f += amp * np.cos(2 * math.pi * (kx * x + ky * y) + r.uniform(0, 2 * math.pi))
    f -= f.mean()
    f /= np.abs(f).max() + 1e-9
    return f


# ----------------------------------------------------------------------------
# wall lattice on half-cell lines
#   wallV[y, x] : wall on vertical line x, spanning half-cell row y
#   wallH[y, x] : wall on horizontal line y, spanning half-cell col x
#   block[y, x] : half-cell is a solid pillar
# ----------------------------------------------------------------------------
wallV = np.zeros((NHC, NHC), bool)
wallH = np.zeros((NHC, NHC), bool)
block = np.zeros((NHC, NHC), bool)
locked = np.zeros((NHC, NHC), bool)   # half-cells reserved for features


def W(a):
    return a % NHC


def set_v(x, y, v=True):
    wallV[W(y), W(x)] = v


def set_h(x, y, v=True):
    wallH[W(y), W(x)] = v


def sliver_h(x, y):
    """would a horizontal wall at line y, col x create a 1.2 m wide sliver?"""
    return wallH[W(y - 1), W(x)] or wallH[W(y + 1), W(x)]


def sliver_v(x, y):
    return wallV[W(y), W(x - 1)] or wallV[W(y), W(x + 1)]


def run_ok(cells, horiz):
    """cells: list of (x, y) lattice segments; reject if many would form slivers"""
    bad = sum((sliver_h(x, y) if horiz else sliver_v(x, y)) for x, y in cells)
    return bad <= len(cells) * 0.15


# zones on the 2.4 m cell grid
zn1 = torus_noise(CELLS, seed=SEED + 1)
zn2 = torus_noise(CELLS, seed=SEED + 2)
zone = np.full((CELLS, CELLS), ROOMS, int)
zone[zn2 > 0.40] = CORRIDORS
zone[zn2 < -0.50] = MAZE
zone[zn1 < -0.22] = OPEN


def zone_at_hc(x, y):
    return zone[W(y) // 2, W(x) // 2]


# --- corridor zones: long parallel walls --------------------------------------
def gen_corridors():
    for _ in range(230):
        cx, cy = rng.randrange(NHC), rng.randrange(NHC)
        if zone_at_hc(cx, cy) != CORRIDORS:
            continue
        horiz = rng.random() < 0.5
        length = rng.randint(8, 22)
        width = 2 if rng.random() < 0.8 else 1          # 2.4 m or 1.2 m hallway
        ok = True
        for i in range(length):
            x, y = (cx + i, cy) if horiz else (cx, cy + i)
            if zone_at_hc(x, y) not in (CORRIDORS, ROOMS):
                length = i
                break
        if length < 6:
            continue
        segs0 = [((cx + i, cy) if horiz else (cx, cy + i)) for i in range(length)]
        segsw = [((cx + i, cy + width) if horiz else (cx + width, cy + i)) for i in range(length)]
        if not (run_ok(segs0, horiz) and run_ok(segsw, horiz)):
            continue
        for side in (0, width):
            # openings: occasional side doorways
            i = 0
            while i < length:
                gap = rng.random() < 0.10
                glen = rng.randint(1, 2) if gap else 0
                if gap and 1 < i < length - 2:
                    i += glen
                    continue
                if horiz:
                    set_h(cx + i, cy + side)
                else:
                    set_v(cx + side, cy + i)
                i += 1


# --- room zones: rectangles with doorways ----------------------------------------
def gen_rooms():
    for _ in range(320):
        x0, y0 = rng.randrange(NHC), rng.randrange(NHC)
        if zone_at_hc(x0, y0) != ROOMS:
            continue
        w, h = rng.randint(4, 10), rng.randint(4, 10)
        if sum(zone_at_hc(x0 + i, y0 + j) == ROOMS for i in range(w) for j in range(h)) < w * h * 0.7:
            continue
        sides = []
        sides.append([('h', x0 + i, y0) for i in range(w)])
        sides.append([('h', x0 + i, y0 + h) for i in range(w)])
        sides.append([('v', x0, y0 + j) for j in range(h)])
        sides.append([('v', x0 + w, y0 + j) for j in range(h)])
        if not (run_ok([(x0 + i, y0) for i in range(w)] + [(x0 + i, y0 + h) for i in range(w)], True)
                and run_ok([(x0, y0 + j) for j in range(h)] + [(x0 + w, y0 + j) for j in range(h)], False)):
            continue
        nopen = rng.choice([2, 2, 3, 3, 4])
        open_sides = rng.sample(range(4), nopen)
        for si, segs in enumerate(sides):
            if rng.random() < 0.12 and si not in open_sides:
                continue  # missing wall entirely -> alcove-like spaces
            cut = set()
            if si in open_sides and len(segs) >= 3:
                glen = 1 if len(segs) < 5 or rng.random() < 0.6 else 2
                start = rng.randint(1, len(segs) - 1 - glen)
                cut = set(range(start, start + glen))
            for k, (t, x, y) in enumerate(segs):
                if k in cut:
                    continue
                (set_h if t == 'h' else set_v)(x, y)


# --- open zones: pillars and free-standing wall stubs -----------------------------
crosses = []   # cruciform pillars, centred on 2.4 m cell vertices: (vx, vy) in half-cell units


def gen_open():
    for y in range(0, NHC, 1):
        for x in range(0, NHC, 1):
            if zone_at_hc(x, y) != OPEN:
                continue
            if x % 4 == 1 and y % 4 == 1 and rng.random() < 0.30:
                block[y, x] = True
                if rng.random() < 0.25:
                    block[y, W(x + 1)] = True
    # cross pillars on a regular 4.8 m lattice with some dropouts (the "main chamber" look)
    for vy in range(0, NHC, 4):
        for vx in range(2, NHC, 4):
            if zone_at_hc(vx, vy) != OPEN or zone_at_hc(vx - 1, vy - 1) != OPEN:
                continue
            if rng.random() < 0.8:
                crosses.append((vx, vy))
    for _ in range(300):
        x, y = rng.randrange(NHC), rng.randrange(NHC)
        if zone_at_hc(x, y) != OPEN:
            continue
        horiz = rng.random() < 0.5
        L = rng.randint(2, 7)
        if not run_ok([((x + i, y) if horiz else (x, y + i)) for i in range(L)], horiz):
            continue
        for i in range(L):
            if horiz:
                set_h(x + i, y)
            else:
                set_v(x, y + i)
        if rng.random() < 0.35:   # L-shape
            L2 = rng.randint(2, 4)
            for i in range(L2):
                if horiz:
                    set_v(x + L, y + i)
                else:
                    set_h(x + i, y + L)


# --- maze zones: spanning tree on 2.4 m cells ---------------------------------------
def gen_maze():
    cells = [(cx, cy) for cy in range(CELLS) for cx in range(CELLS) if zone[cy, cx] == MAZE]
    cellset = set(cells)
    if not cells:
        return
    # close every wall between maze cells
    for (cx, cy) in cells:
        x, y = cx * 2, cy * 2
        for k in range(2):
            set_h(x + k, y)
            set_h(x + k, y + 2)
            set_v(x, y + k)
            set_v(x + 2, y + k)
    seen = set()
    for start in cells:
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        while stack:
            cx, cy = stack[-1]
            nb = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = ((cx + dx) % CELLS, (cy + dy) % CELLS)
                if n in cellset and n not in seen:
                    nb.append((dx, dy, n))
            if not nb:
                stack.pop()
                continue
            dx, dy, n = rng.choice(nb)
            open_between(cx, cy, dx, dy)
            seen.add(n)
            stack.append(n)
    # braid: extra loops
    for (cx, cy) in cells:
        if rng.random() < 0.22:
            dx, dy = rng.choice(((1, 0), (0, 1)))
            open_between(cx, cy, dx, dy)


def open_between(cx, cy, dx, dy):
    x, y = cx * 2, cy * 2
    if dx == 1:
        set_v(x + 2, y, False); set_v(x + 2, y + 1, False)
    elif dx == -1:
        set_v(x, y, False); set_v(x, y + 1, False)
    elif dy == 1:
        set_h(x, y + 2, False); set_h(x + 1, y + 2, False)
    else:
        set_h(x, y, False); set_h(x + 1, y, False)


gen_open()
gen_rooms()
gen_corridors()
gen_maze()

# Break up any huge featureless areas with a few stubs (keeps the "maze of walls" feel)
for _ in range(60):
    x, y = rng.randrange(NHC), rng.randrange(NHC)
    if zone_at_hc(x, y) == OPEN:
        continue
    if not (wallV[y, x] or wallH[y, x]):
        if rng.random() < 0.5:
            if run_ok([(x, y), (x, y + 1)], False):
                set_v(x, y); set_v(x, y + 1)
        else:
            if run_ok([(x, y), (x + 1, y)], True):
                set_h(x, y); set_h(x + 1, y)


# ----------------------------------------------------------------------------
# connectivity on the half-cell graph (blocks impassable)
# ----------------------------------------------------------------------------
def neighbors(x, y):
    """yield (nx, ny, wall_kind, wx, wy) for 4-neighbours"""
    yield W(x + 1), y, 'v', W(x + 1), y
    yield W(x - 1), y, 'v', x, y
    yield x, W(y + 1), 'h', x, W(y + 1)
    yield x, W(y - 1), 'h', x, y


def has_wall(kind, wx, wy):
    return wallV[wy, wx] if kind == 'v' else wallH[wy, wx]


def components():
    comp = -np.ones((NHC, NHC), int)
    cid = 0
    sizes = []
    for y in range(NHC):
        for x in range(NHC):
            if block[y, x] or comp[y, x] >= 0:
                continue
            q = deque([(x, y)])
            comp[y, x] = cid
            n = 0
            while q:
                cx, cy = q.popleft()
                n += 1
                for nx, ny, k, wx, wy in neighbors(cx, cy):
                    if block[ny, nx] or comp[ny, nx] >= 0 or has_wall(k, wx, wy):
                        continue
                    comp[ny, nx] = cid
                    q.append((nx, ny))
            sizes.append(n)
            cid += 1
    return comp, sizes


def connect_all():
    while True:
        comp, sizes = components()
        if len(sizes) <= 1:
            return
        # connect the smallest component to a neighbour by removing one wall
        smallest = int(np.argmin(sizes))
        cands = []
        ys, xs = np.nonzero(comp == smallest)
        for x, y in zip(xs, ys):
            for nx, ny, k, wx, wy in neighbors(x, y):
                if block[ny, nx]:
                    continue
                if comp[ny, nx] != smallest and has_wall(k, wx, wy):
                    cands.append((k, wx, wy))
        if not cands:
            # enclosed by pillars: clear a pillar next to it
            for x, y in zip(xs, ys):
                for nx, ny, k, wx, wy in neighbors(x, y):
                    if block[ny, nx]:
                        block[ny, nx] = False
                        break
                else:
                    continue
                break
            continue
        k, wx, wy = rng.choice(cands)
        if k == 'v':
            wallV[wy, wx] = False
        else:
            wallH[wy, wx] = False


connect_all()


# ----------------------------------------------------------------------------
# rasterise
# ----------------------------------------------------------------------------
def rasterize():
    s = np.zeros((N, N), bool)
    ys, xs = np.nonzero(wallV)
    for y, x in zip(ys, xs):
        c0 = x * HC - 1
        r0, r1 = y * HC - 1, (y + 1) * HC + 1
        for r in range(r0, r1):
            s[r % N, c0 % N] = True
            s[r % N, (c0 + 1) % N] = True
    ys, xs = np.nonzero(wallH)
    for y, x in zip(ys, xs):
        r0 = y * HC - 1
        c0, c1 = x * HC - 1, (x + 1) * HC + 1
        for c in range(c0, c1):
            s[r0 % N, c % N] = True
            s[(r0 + 1) % N, c % N] = True
    ys, xs = np.nonzero(block)
    for y, x in zip(ys, xs):
        for r in range(y * HC - 1, (y + 1) * HC + 1):
            for c in range(x * HC - 1, (x + 1) * HC + 1):
                s[r % N, c % N] = True
    for (vx, vy) in crosses:
        cr, cc = vy * HC, vx * HC          # pixel-corner centre
        for r in range(cr - 5, cr + 5):    # arms 1.5 m long, 0.6 m thick
            for c in range(cc - 2, cc + 2):
                s[r % N, c % N] = True
        for r in range(cr - 2, cr + 2):
            for c in range(cc - 5, cc + 5):
                s[r % N, c % N] = True
    return s


solid = rasterize()


# ----------------------------------------------------------------------------
# path distances (half-cell BFS) used for feature placement
# ----------------------------------------------------------------------------
def bfs_dist(sx, sy, allow_narrow=True):
    d = -np.ones((NHC, NHC), int)
    d[sy, sx] = 0
    q = deque([(sx, sy)])
    while q:
        x, y = q.popleft()
        for nx, ny, k, wx, wy in neighbors(x, y):
            if block[ny, nx] or d[ny, nx] >= 0 or has_wall(k, wx, wy):
                continue
            d[ny, nx] = d[y, x] + 1
            q.append((nx, ny))
    return d


def path_to(dist, tx, ty):
    """walk back along decreasing distance from target to source"""
    path = [(tx, ty)]
    x, y = tx, ty
    while dist[y, x] > 0:
        best = None
        for nx, ny, k, wx, wy in neighbors(x, y):
            if block[ny, nx] or has_wall(k, wx, wy):
                continue
            if dist[ny, nx] == dist[y, x] - 1:
                best = (nx, ny)
                break
        x, y = best
        path.append(best)
    return path[::-1]


def free_hc(x, y):
    """half-cell completely free of solid pixels (incl. the wall bands on its edges)"""
    r0, c0 = y * HC + 1, x * HC + 1
    return not solid[r0:r0 + HC - 2, c0:c0 + HC - 2].any()


def hc_center(x, y):
    return ((x + 0.5) * HC * PX, (y + 0.5) * HC * PX)


# spawn: a free half-cell inside a ROOMS zone near the map centre with open space around
def pick_spawn():
    best = None
    for y in range(NHC):
        for x in range(NHC):
            if block[y, x] or zone_at_hc(x, y) != OPEN:
                continue
            if not all(free_hc(W(x + dx), W(y + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            score = abs(x - 48) + abs(y - 48) + rng.random() * 6
            if best is None or score < best[0]:
                best = (score, x, y)
    return best[1], best[2]


spawn_hc = pick_spawn()
dist0 = bfs_dist(*spawn_hc)
maxd = dist0.max()

# exit: a dead-end-ish half-cell far away (path distance ~ 70-85 half-cells = 85-100 m)
def pick_exit():
    cands = []
    for y in range(NHC):
        for x in range(NHC):
            d = dist0[y, x]
            if d < 62 or d > 92 or block[y, x]:
                continue
            # a wall on exactly one side that is a straight wall run >= 3 segments -> door location
            for side, (k, wx, wy) in enumerate([('h', x, y), ('h', x, W(y + 1)), ('v', x, y), ('v', W(x + 1), y)]):
                if not has_wall(k, wx, wy):
                    continue
                # straight run around the door segment
                if k == 'h':
                    run = has_wall('h', W(wx - 1), wy) and has_wall('h', W(wx + 1), wy)
                else:
                    run = has_wall('v', wx, W(wy - 1)) and has_wall('v', wx, W(wy + 1))
                if not run:
                    continue
                if not free_hc(x, y):
                    continue
                cands.append((d, x, y, side))
    rng.shuffle(cands)
    cands.sort(key=lambda c: -abs(c[0] - 78) * -1)  # prefer near 78
    cands.sort(key=lambda c: abs(c[0] - 78))
    return cands[0]


ex_d, ex_x, ex_y, ex_side = pick_exit()
exit_path = path_to(dist0, ex_x, ex_y)

# The exit door is set into the wall on side ex_side of half-cell (ex_x, ex_y).
# Behind it we carve nothing (the door leads "out" of the level); it is a prop.
side_info = {
    0: ('h', ex_x, ex_y, (0.0, -1.0)),          # wall on north edge, door faces south (+Z) into the cell
    1: ('h', ex_x, W(ex_y + 1), (0.0, 1.0)),
    2: ('v', ex_x, ex_y, (-1.0, 0.0)),
    3: ('v', W(ex_x + 1), ex_y, (1.0, 0.0)),
}[ex_side]
k, wx, wy, outward = side_info
if k == 'h':
    door_pos = ((wx + 0.5) * HC * PX, wy * HC * PX)
else:
    door_pos = (wx * HC * PX, (wy + 0.5) * HC * PX)
# door faces into the room: normal = -outward
door_normal = (-outward[0], -outward[1])

# ----------------------------------------------------------------------------
# wall gaps: narrow slits the tall entity cannot pass. Cut into wall segments
# whose two sides are far apart along the path graph (=useful shortcuts).
# ----------------------------------------------------------------------------
gaps = []


def cut_gap(kind, wx, wy):
    # 3 px opening (0.45 m) in the middle of a wall segment
    if kind == 'v':
        c0 = wx * HC - 1
        rmid = wy * HC + HC // 2
        for r in range(rmid - 1, rmid + 2):
            solid[r % N, c0 % N] = False
            solid[r % N, (c0 + 1) % N] = False
        pos = (wx * HC * PX, (wy + 0.5) * HC * PX)
    else:
        r0 = wy * HC - 1
        cmid = wx * HC + HC // 2
        for c in range(cmid - 1, cmid + 2):
            solid[r0 % N, c % N] = False
            solid[(r0 + 1) % N, c % N] = False
        pos = ((wx + 0.5) * HC * PX, wy * HC * PX)
    return pos


gap_cands = []
for y in range(NHC):
    for x in range(NHC):
        for k, wx, wy, nx, ny in (('v', W(x + 1), y, W(x + 1), y), ('h', x, W(y + 1), x, W(y + 1))):
            if not has_wall(k, wx, wy):
                continue
            if block[y, x] or block[ny, nx]:
                continue
            # wall must continue on both sides (so the gap reads as a slit)
            if k == 'v':
                if not (has_wall('v', wx, W(wy - 1)) and has_wall('v', wx, W(wy + 1))):
                    continue
            else:
                if not (has_wall('h', W(wx - 1), wy) and has_wall('h', W(wx + 1), wy)):
                    continue
            if not (free_hc(x, y) and free_hc(nx, ny)):
                continue
            a, b = dist0[y, x], dist0[ny, nx]
            if a < 0 or b < 0:
                continue
            detour = abs(int(a) - int(b))
            if detour >= 10:
                gap_cands.append((detour + rng.random(), k, wx, wy, x, y, nx, ny))
gap_cands.sort(reverse=True)
used = []
for c in gap_cands:
    _, k, wx, wy, x, y, nx, ny = c
    if any(abs(wx - u[0]) + abs(wy - u[1]) < 14 for u in used):
        continue
    if (x, y) == (ex_x, ex_y):
        continue
    pos = cut_gap(k, wx, wy)
    used.append((wx, wy))
    gaps.append({'pos': [round(pos[0], 3), round(pos[1], 3)], 'kind': k,
                 'cells': [[x, y], [nx, ny]]})
    if len(gaps) >= 14:
        break


# ----------------------------------------------------------------------------
# lights: one fixture per 2.4 m cell (centre), states driven by darkness noise
# ----------------------------------------------------------------------------
dn = torus_noise(CELLS, terms=9, kmax=5, seed=SEED + 7)
lights = []
path_cells = [(x // 2, y // 2) for (x, y) in exit_path]
# force a dark sector around 55% of the way to the exit
dark_center = exit_path[int(len(exit_path) * 0.55)]
dcx, dcy = dark_center[0] // 2, dark_center[1] // 2


def torus_d(a, b, n):
    d = abs(a - b) % n
    return min(d, n - d)


for cy in range(CELLS):
    for cx in range(CELLS):
        z = zone[cy, cx]
        # centre of cell
        x = (cx + 0.5) * 2 * HC * PX
        y = (cy + 0.5) * 2 * HC * PX
        w, d = 1.2, 1.2
        state = 'on'
        darkness = dn[cy, cx]
        dist_dark = math.hypot(torus_d(cx, dcx, CELLS), torus_d(cy, dcy, CELLS))
        if dist_dark < 4.5:
            darkness = max(darkness, 0.9 - dist_dark * 0.08)
        if darkness > 0.62:
            state = 'off' if rng.random() < 0.92 else 'flicker'
        elif darkness > 0.5:
            state = rng.choice(['off', 'on', 'flicker', 'off'])
        else:
            r = rng.random()
            if r < 0.025:
                state = 'flicker'
            elif r < 0.045:
                state = 'off'
            elif r < 0.052:
                state = 'missing'
        # never put a fixture inside a pillar: check raster at centre
        px, py = int(x / PX), int(y / PX)
        if solid[py % N, px % N]:
            continue
        lights.append({'x': round(x, 3), 'z': round(y, 3), 'w': w, 'd': d, 'state': state,
                       'cell': [cx, cy]})

# keep the spawn area well lit and the exit lit (with its own flicker)
sx, sy = spawn_hc
for L in lights:
    cx, cy = L['cell']
    if torus_d(cx, sx // 2, CELLS) <= 3 and torus_d(cy, sy // 2, CELLS) <= 3:
        L['state'] = 'on'
    if torus_d(cx, ex_x // 2, CELLS) <= 1 and torus_d(cy, ex_y // 2, CELLS) <= 1:
        L['state'] = 'on'

# ----------------------------------------------------------------------------
# features: expedition camp, tape arrows, scripted events
# ----------------------------------------------------------------------------
features = []
features.append({'type': 'spawn', 'pos': list(hc_center(*spawn_hc)),
                 'yaw': 0.0})

# face the spawn toward the first step of the path
p1 = exit_path[min(6, len(exit_path) - 1)]
sxm, sym = hc_center(*spawn_hc)
pxm, pym = hc_center(*p1)
features[-1]['yaw'] = math.atan2(pxm - sxm, pym - sym)

# camp ~ 22% along the path, in the nearest free half-cell beside the path
camp_hc = exit_path[int(len(exit_path) * 0.22)]
features.append({'type': 'camp', 'pos': list(hc_center(*camp_hc))})

# tape arrows every ~9 half-cells along the path (skip the very start)
for i in range(10, len(exit_path) - 4, 9):
    (x0, y0), (x1, y1) = exit_path[i], exit_path[min(i + 3, len(exit_path) - 1)]
    a = hc_center(x0, y0)
    b = hc_center(x1, y1)
    dx = (b[0] - a[0] + SIZE_M / 2) % SIZE_M - SIZE_M / 2
    dz = (b[1] - a[1] + SIZE_M / 2) % SIZE_M - SIZE_M / 2
    features.append({'type': 'tape_arrow', 'pos': [round(a[0], 3), round(a[1], 3)],
                     'yaw': round(math.atan2(dx, dz), 4)})

# scripted event anchors along the path
for name, frac in (('event_howl', 0.12), ('event_sighting', 0.36), ('event_blackout', 0.55),
                   ('event_footsteps', 0.70), ('event_chase', 0.86)):
    hc = exit_path[int(len(exit_path) * frac)]
    features.append({'type': name, 'pos': list(hc_center(*hc)), 'path_index': int(len(exit_path) * frac)})

features.append({'type': 'exit_door', 'pos': [round(door_pos[0], 3), round(door_pos[1], 3)],
                 'normal': [door_normal[0], door_normal[1]], 'wall': [k, int(wx), int(wy)]})

# ----------------------------------------------------------------------------
# geometry extraction: merged wall faces, split at chunk borders
# ----------------------------------------------------------------------------
MAX_FACE_PX = 64   # split long faces (9.6 m) for atlas packing


def extract_faces():
    faces = []  # (chunk_x, chunk_y, x0, z0, x1, z1, nx, nz) metres, face from (x0,z0) to (x1,z1)
    # faces facing -Z / +Z lie on horizontal raster lines (between row r-1 and r)
    for r in range(N):
        a = solid[(r - 1) % N, :]
        b = solid[r, :]
        for facing, mask in (('+z', a & ~b), ('-z', b & ~a)):
            c = 0
            while c < N:
                if not mask[c]:
                    c += 1
                    continue
                c0 = c
                while c < N and mask[c] and (c == c0 or c % CHUNK_PX != 0) and c - c0 < MAX_FACE_PX:
                    c += 1
                z = r * PX
                nz = 1.0 if facing == '+z' else -1.0
                cxk, cyk = c0 // CHUNK_PX, (r if facing == '+z' else r - 1) % N // CHUNK_PX
                # put the face in the chunk that contains the free side pixel
                free_row = r if facing == '+z' else (r - 1) % N
                cyk = free_row // CHUNK_PX
                faces.append((cxk, cyk, c0 * PX, z, c * PX, z, 0.0, nz))
    for c in range(N):
        a = solid[:, (c - 1) % N]
        b = solid[:, c]
        for facing, mask in (('+x', a & ~b), ('-x', b & ~a)):
            r = 0
            while r < N:
                if not mask[r]:
                    r += 1
                    continue
                r0 = r
                while r < N and mask[r] and (r == r0 or r % CHUNK_PX != 0) and r - r0 < MAX_FACE_PX:
                    r += 1
                x = c * PX
                nx = 1.0 if facing == '+x' else -1.0
                free_col = c if facing == '+x' else (c - 1) % N
                cxk = free_col // CHUNK_PX
                cyk = r0 // CHUNK_PX
                faces.append((cxk, cyk, x, r0 * PX, x, r * PX, nx, 0.0))
    return faces


faces = extract_faces()

# ----------------------------------------------------------------------------
# lightmap atlas packing per chunk (shelf packer)
# ----------------------------------------------------------------------------
ATLAS = 1024
PAD = 3


def pack_chunk(rects, density):
    """rects: list of (key, w_m, h_m). returns {key: (u0,v0,u1,v1)} in texels, or None"""
    items = []
    for key, wm, hm in rects:
        w = max(2, int(math.ceil(wm * density)))
        h = max(2, int(math.ceil(hm * density)))
        items.append((key, w, h))
    items.sort(key=lambda t: -t[2])
    x = y = shelf_h = 0
    out = {}
    for key, w, h in items:
        W2, H2 = w + 2 * PAD, h + 2 * PAD
        if W2 > ATLAS:
            return None
        if x + W2 > ATLAS:
            x = 0
            y += shelf_h
            shelf_h = 0
        if y + H2 > ATLAS:
            return None
        out[key] = (x + PAD, y + PAD, x + PAD + w, y + PAD + h)
        x += W2
        shelf_h = max(shelf_h, H2)
    return out


chunks = []
for cy in range(NCHUNK):
    for cx in range(NCHUNK):
        cfaces = [f for f in faces if f[0] == cx and f[1] == cy]
        csize = CHUNK_PX * PX
        rects = [('floor', csize, csize), ('ceiling', csize, csize)]
        for i, f in enumerate(cfaces):
            length = math.hypot(f[4] - f[2], f[5] - f[3])
            rects.append((('wall', i), length, WALL_H))
        density = 24.0
        packed = None
        while packed is None:
            packed = pack_chunk(rects, density)
            if packed is None:
                density -= 0.5
        walls_out = []
        for i, f in enumerate(cfaces):
            u0, v0, u1, v1 = packed[('wall', i)]
            walls_out.append({'a': [round(f[2], 4), round(f[3], 4)], 'b': [round(f[4], 4), round(f[5], 4)],
                              'n': [f[6], f[7]], 'uv': [u0, v0, u1, v1]})
        chunks.append({
            'cx': cx, 'cy': cy,
            'origin': [cx * csize, cy * csize], 'size': csize,
            'density': density,
            'floor_uv': list(packed['floor']),
            'ceiling_uv': list(packed['ceiling']),
            'walls': walls_out,
        })
        print(f'chunk {cx},{cy}: {len(cfaces)} wall faces, density {density}', file=sys.stderr)

# ----------------------------------------------------------------------------
# navigation: half-cell graph edges with clear widths measured on the raster
# ----------------------------------------------------------------------------
def clear_run_v(x_line, y):
    """max free run (px) across vertical line x_line for half-cell row y (checking the wall band)"""
    c0 = x_line * HC - 1
    best = run = 0
    for r in range(y * HC, (y + 1) * HC):
        if not solid[r % N, c0 % N] and not solid[r % N, (c0 + 1) % N]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def clear_run_h(x, y_line):
    r0 = y_line * HC - 1
    best = run = 0
    for c in range(x * HC, (x + 1) * HC):
        if not solid[r0 % N, c % N] and not solid[(r0 + 1) % N, c % N]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


# nav bits per half-cell: bit0 east passable(entity), bit1 south passable(entity),
# bit2 east passable(player only, narrow), bit3 south passable(player narrow), bit4 cell blocked
nav = np.zeros((NHC, NHC), np.uint8)
for y in range(NHC):
    for x in range(NHC):
        r0, c0 = y * HC, x * HC
        interior = solid[r0 + 1:r0 + HC - 1, c0 + 1:c0 + HC - 1]
        if interior.mean() > 0.5:
            nav[y, x] |= 16
        e = clear_run_v(W(x + 1), y)
        s = clear_run_h(x, W(y + 1))
        if e >= 6:
            nav[y, x] |= 1
        elif e >= 3:
            nav[y, x] |= 4
        if s >= 6:
            nav[y, x] |= 2
        elif s >= 3:
            nav[y, x] |= 8

# ----------------------------------------------------------------------------
# write outputs
# ----------------------------------------------------------------------------
os.makedirs(OUT_PUBLIC, exist_ok=True)
os.makedirs(OUT_BUILD, exist_ok=True)

layout = {
    'name': 'level0',
    'seed': SEED,
    'px': PX, 'n': N, 'hc': HC, 'nhc': NHC, 'size': SIZE_M,
    'wallHeight': WALL_H,
    'chunkSize': CHUNK_PX * PX, 'nChunk': NCHUNK,
    'atlas': ATLAS,
    'wrap': True,
    'lights': lights,
    'features': features,
    'gaps': gaps,
    'zones': [[int(v) for v in row] for row in zone],
    'exitPathLen': len(exit_path),
}
with open(os.path.join(OUT_PUBLIC, 'layout.json'), 'w') as f:
    json.dump(layout, f, separators=(',', ':'))

# build-time geometry (Blender)
with open(os.path.join(OUT_BUILD, 'level0_geometry.json'), 'w') as f:
    json.dump({'layout': {k: layout[k] for k in ('px', 'n', 'size', 'wallHeight', 'chunkSize', 'nChunk', 'atlas')},
               'chunks': chunks, 'lights': lights, 'features': features}, f)

# collision raster (1 = solid) and nav bits as PNG (lossless)
Image.fromarray((solid * 255).astype(np.uint8)).save(os.path.join(OUT_PUBLIC, 'collision.png'), optimize=True)
Image.fromarray(nav).save(os.path.join(OUT_PUBLIC, 'nav.png'), optimize=True)

# preview map for humans
S = 2
img = Image.new('RGB', (N * S, N * S), (0, 0, 0))
pix = np.zeros((N, N, 3), np.uint8)
zcol = {OPEN: (70, 70, 40), ROOMS: (60, 60, 30), CORRIDORS: (50, 64, 40), MAZE: (64, 48, 48)}
zz = np.kron(zone, np.ones((2 * HC, 2 * HC), int))
for zid, col in zcol.items():
    pix[zz == zid] = col
pix[solid] = (230, 220, 120)
img = Image.fromarray(pix).resize((N * S, N * S), Image.NEAREST)
d = ImageDraw.Draw(img)
for L in lights:
    col = {'on': (255, 255, 255), 'off': (0, 0, 0), 'flicker': (255, 120, 0), 'broken': (120, 0, 0), 'missing': (0, 0, 160)}[L['state']]
    x, y = L['x'] / PX * S, L['z'] / PX * S
    d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=col)
for (x, y) in exit_path:
    cx, cy = hc_center(x, y)
    d.point((cx / PX * S, cy / PX * S), fill=(0, 255, 255))
for g in gaps:
    x, y = g['pos']
    d.ellipse([x / PX * S - 5, y / PX * S - 5, x / PX * S + 5, y / PX * S + 5], outline=(255, 0, 255))
for ftr in features:
    x, y = ftr['pos']
    col = {'spawn': (0, 255, 0), 'exit_door': (255, 0, 0), 'camp': (0, 120, 255)}.get(ftr['type'], (255, 255, 0))
    r = 7 if ftr['type'] in ('spawn', 'exit_door', 'camp') else 3
    d.ellipse([x / PX * S - r, y / PX * S - r, x / PX * S + r, y / PX * S + r], fill=col)
for i in range(1, NCHUNK):
    d.line([(i * CHUNK_PX * S, 0), (i * CHUNK_PX * S, N * S)], fill=(255, 0, 0))
    d.line([(0, i * CHUNK_PX * S), (N * S, i * CHUNK_PX * S)], fill=(255, 0, 0))
img.save(os.path.join(OUT_BUILD, 'level0_map.png'))

nstate = {}
for L in lights:
    nstate[L['state']] = nstate.get(L['state'], 0) + 1
print(f'spawn {spawn_hc} exit ({ex_x},{ex_y}) path {len(exit_path)} hc ({len(exit_path)*1.2:.0f} m), '
      f'gaps {len(gaps)}, faces {len(faces)}, lights {nstate}', file=sys.stderr)
