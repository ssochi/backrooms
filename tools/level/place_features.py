#!/usr/bin/env python3
"""
Chapter 1 route & set dressing for Level 0, placed on the already generated
(and baked) layout - geometry and lights are not touched, so no re-bake.

  python3 tools/level/place_features.py

Reads  public/levels/level0/{layout.json,collision.png,nav.png}
Writes the 'features' list back into layout.json and a preview image
tools/level/out/level0_route.png.

Route: spawn -> expedition camp (note, tripod, rope spool) -> follow the red
guide rope -> (distant howl) -> (sighting down a long hall) -> rope cut ->
blue tape arrows -> (blackout) -> (voice from a side room) -> (footsteps
behind) -> chase start -> narrow wall gap -> fire-exit door.
"""
import heapq
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PUB = os.path.join(ROOT, 'public', 'levels', 'level0')
L = json.load(open(os.path.join(PUB, 'layout.json')))
solid = np.array(Image.open(os.path.join(PUB, 'collision.png')).convert('L')) > 127
navb = np.array(Image.open(os.path.join(PUB, 'nav.png')).convert('L')).astype(np.int32)
N = solid.shape[0]
NHC = navb.shape[0]
PXM = L['px']
HCM = L['hc'] * PXM          # 1.2 m
S = L['size']
rng = random.Random(1996)
zones = np.array(L['zones'])  # 48x48 light cells: 0 rooms,1 corridors,2 maze,3 open (see generator)


def W(v):
    return v % NHC


def wd(a, b):
    d = (b - a) % S
    return d - S if d > S / 2 else d


def hc_center(x, y):
    return ((x + 0.5) * HCM, (y + 0.5) * HCM)


def neighbours(x, y, player):
    em = 1 | 4 if player else 1
    sm = 2 | 8 if player else 2
    b = navb
    here = b[y, x]
    e = here & em
    w = b[y, W(x - 1)] & em
    s = here & sm
    n = b[W(y - 1), x] & sm
    out = []
    if e: out.append((W(x + 1), y, 1.0))
    if w: out.append((W(x - 1), y, 1.0))
    if s: out.append((x, W(y + 1), 1.0))
    if n: out.append((x, W(y - 1), 1.0))
    D = math.sqrt(2)
    if e and s and (b[y, W(x + 1)] & sm) and (b[W(y + 1), x] & em): out.append((W(x + 1), W(y + 1), D))
    if w and s and (b[y, W(x - 1)] & sm) and (b[W(y + 1), W(x - 1)] & em): out.append((W(x - 1), W(y + 1), D))
    if e and n and (b[W(y - 1), W(x + 1)] & sm) and (b[W(y - 1), x] & em): out.append((W(x + 1), W(y - 1), D))
    if w and n and (b[W(y - 1), W(x - 1)] & sm) and (b[W(y - 1), W(x - 1)] & em): out.append((W(x - 1), W(y - 1), D))
    return out


def dijkstra(src, player=True):
    dist = np.full((NHC, NHC), np.inf)
    par = -np.ones((NHC, NHC, 2), np.int32)
    pq = []
    for (x, y) in src:
        dist[y, x] = 0
        heapq.heappush(pq, (0.0, x, y))
    while pq:
        d, x, y = heapq.heappop(pq)
        if d > dist[y, x]:
            continue
        for nx, ny, c in neighbours(x, y, player):
            nd = d + c * HCM
            if nd < dist[ny, nx]:
                dist[ny, nx] = nd
                par[ny, nx] = (x, y)
                heapq.heappush(pq, (nd, nx, ny))
    return dist, par


def trace(par, x, y):
    out = [(x, y)]
    while True:
        px, py = par[y, x]
        if px < 0:
            break
        x, y = int(px), int(py)
        out.append((x, y))
    return out[::-1]


def free_hc(x, y, m=1):
    r0, c0 = y * 8 + m, x * 8 + m
    rr = [(r0 + i) % N for i in range(8 - 2 * m)]
    cc = [(c0 + i) % N for i in range(8 - 2 * m)]
    return not solid[np.ix_(rr, cc)].any()


def los(ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    n = int(math.hypot(dx, dz) / (PXM * 0.5)) + 1
    for i in range(1, n):
        t = i / n
        c = int(math.floor((ax + dx * t) / PXM)) % N
        r = int(math.floor((az + dz * t) / PXM)) % N
        if solid[r, c]:
            return False
    return True


def ray_len(x, z, dx, dz, maxd=40):
    d = 0.0
    while d < maxd:
        d += PXM * 0.5
        c = int(math.floor((x + dx * d) / PXM)) % N
        r = int(math.floor((z + dz * d) / PXM)) % N
        if solid[r, c]:
            return d
    return maxd


def lit(x, y):
    # fraction of working fixtures within ~4 m of a half-cell
    cx, cy = x // 2, y // 2
    on = tot = 0
    for Lg in L['lights']:
        lx, ly = Lg['cell']
        dx = min(abs(lx - cx), 48 - abs(lx - cx))
        dy = min(abs(ly - cy), 48 - abs(ly - cy))
        if dx <= 1 and dy <= 1:
            tot += 1
            on += Lg['state'] in ('on', 'flicker')
    return on / max(tot, 1)


feat_old = {f['type']: f for f in L['features']}
spawn_m = feat_old['spawn']['pos']
spawn = (int(spawn_m[0] // HCM), int(spawn_m[1] // HCM))
dS, pS = dijkstra([spawn])

# ---------------------------------------------------------------- gap + exit
gaps = L['gaps']
best = None
for gi, g in enumerate(gaps):
    (ax, ay), (bx, by) = g['cells']
    for before, after in (((ax, ay), (bx, by)), ((bx, by), (ax, ay))):
        dE, _ = dijkstra([before], player=False)
        if not np.isfinite(dE[after[1], after[0]]) or dE[after[1], after[0]] < 22:
            continue
        dP_after, pA = dijkstra([after], player=True)
        # exit door candidates on the far side: wall edges of free half-cells
        for y in range(NHC):
            for x in range(NHC):
                d = dP_after[y, x]
                if not (6 <= d <= 20) or not free_hc(x, y):
                    continue
                if dE[y, x] < 30:   # the entity must take a long detour to get there
                    continue
                cx, cz = hc_center(x, y)
                for (nx, nz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    # wall face straight ahead within ~0.6 m, continuing >= 0.9 m to each side
                    dwall = ray_len(cx, cz, nx, nz, 1.2)
                    if not (0.35 < dwall < 0.8):
                        continue
                    tx, tz = -nz, nx
                    ok = True
                    for off in (-0.7, -0.35, 0.35, 0.7):
                        dd = ray_len(cx + tx * off, cz + tz * off, nx, nz, 1.2)
                        if abs(dd - dwall) > 0.08:
                            ok = False
                            break
                    if not ok:
                        continue
                    # space in front of the door (the player stands here)
                    back = ray_len(cx, cz, -nx, -nz, 6)
                    if back < 1.8:
                        continue
                    if lit(x, y) < 0.5:
                        continue
                    score = dE[y, x] + min(back, 4) * 2 - abs(d - 12)
                    if best is None or score > best[0]:
                        door = (cx + nx * dwall, cz + nz * dwall)
                        best = (score, gi, before, after, (x, y), door, (-nx, -nz))
assert best, 'no exit candidate'
_, gi, g_before, g_after, exit_hc, door_pos, door_n = best
print('gap', gi, gaps[gi]['pos'], 'exit hc', exit_hc, 'door', door_pos, door_n)

dExit, pExit = dijkstra([exit_hc])
dGapB, _ = dijkstra([g_before])

# ---------------------------------------------------------------- chase start
# 22-34 m before the gap; the shortest way to the exit must go through the gap,
# and the entity's way round must be much longer
dAfter, _ = dijkstra([g_after])
through_tail = dAfter[exit_hc[1], exit_hc[0]] + HCM
dEexit, _ = dijkstra([exit_hc], player=False)
cands = []
for y in range(NHC):
    for x in range(NHC):
        d = dGapB[y, x]
        if not (22 <= d <= 34) or not free_hc(x, y):
            continue
        through = d + through_tail
        if dExit[y, x] < through - 0.6:      # a shorter way avoids the gap
            continue
        if dEexit[y, x] < through + 20:      # the entity would not be slowed enough
            continue
        cands.append((abs(d - 28) + rng.random(), (x, y)))
print('chase candidates', len(cands))
cands.sort()
chase_hc = cands[0][1]
print('chase start', chase_hc, dGapB[chase_hc[1], chase_hc[0]])
dChase, pChase = dijkstra([chase_hc])

# ---------------------------------------------------------------- camp + cut
# spawn -> camp 35..55 m (lit room), camp -> cut 55..80 m, cut -> chase 50..75 m;
# penalise routes that revisit cells.


def path_cells(par, frm):
    return trace(par, *frm)


best_route = None
cells_all = [(x, y) for y in range(NHC) for x in range(NHC) if free_hc(x, y)]
camp_c = [c for c in cells_all if 35 <= dS[c[1], c[0]] <= 55 and lit(*c) > 0.8 and free_hc(c[0], c[1], 0)]
rng.shuffle(camp_c)
for camp in camp_c[:24]:
    dCamp, pCamp = dijkstra([camp])
    cut_c = [c for c in cells_all if 55 <= dCamp[c[1], c[0]] <= 80 and 50 <= dChase[c[1], c[0]] <= 75]
    rng.shuffle(cut_c)
    for cut in cut_c[:14]:
        A = path_cells(pCamp, spawn)[::-1] if False else trace(pS, *camp)          # spawn -> camp
        dCut, pCut = dijkstra([cut])
        B = trace(pCamp, *cut)                                                    # camp -> cut
        C = trace(pCut, *chase_hc)                                                # cut -> chase
        D = trace(pChase, *exit_hc)                                               # chase -> exit
        seen = {}
        overlap = 0
        for seg in (A, B, C, D):
            sset = set(seg)
            for c in sset:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        k = (W(c[0] + dx), W(c[1] + dy))
                        if k in seen and seen[k] is not seg:
                            overlap += 1
                            break
            for c in sset:
                seen[c] = seg
        total = len(A) + len(B) + len(C) + len(D)
        score = total * HCM - overlap * 4.0
        if best_route is None or score > best_route[0]:
            best_route = (score, camp, cut, A, B, C, D, overlap)
score, camp, cut, A, B, C, D, overlap = best_route
print(f'route: A {len(A)*HCM:.0f} m, B {len(B)*HCM:.0f} m, C {len(C)*HCM:.0f} m, D {len(D)*HCM:.0f} m, overlap {overlap}')


def unwrap(cells):
    """continuous metre coordinates along a cell path"""
    pts = []
    x0, y0 = cells[0]
    px, pz = hc_center(x0, y0)
    pts.append((px, pz))
    for (a, b), (c, d) in zip(cells, cells[1:]):
        dx = (c - a + NHC // 2) % NHC - NHC // 2
        dy = (d - b + NHC // 2) % NHC - NHC // 2
        px += dx * HCM
        pz += dy * HCM
        pts.append((px, pz))
    return pts


def yaw_of(dx, dz):
    return math.atan2(dx, dz)


A_m, B_m, C_m, D_m = unwrap(A), unwrap(B), unwrap(C), unwrap(D)
features = []
sx, sz = hc_center(*spawn)
look = A_m[min(5, len(A_m) - 1)]
features.append({'type': 'spawn', 'pos': [round(sx, 3), round(sz, 3)], 'yaw': round(yaw_of(look[0] - sx, look[1] - sz), 4)})

# camp: centre of camp half-cell; props are arranged around it in the engine
cpx, cpz = hc_center(*camp)
nxt = B_m[min(3, len(B_m) - 1)]
features.append({'type': 'camp', 'pos': [round(cpx, 3), round(cpz, 3)],
                 'yaw': round(yaw_of(nxt[0] - cpx, nxt[1] - cpz), 4)})

# rope: along B from camp to cut, with small lateral jitter (metres, unwrapped)
rope = []
for i, (x, z) in enumerate(B_m):
    jx = (rng.random() - 0.5) * 0.3
    jz = (rng.random() - 0.5) * 0.3
    rope.append([round(x + jx, 3), round(z + jz, 3)])
features.append({'type': 'rope', 'points': rope})
features.append({'type': 'rope_cut', 'pos': [round(B_m[-1][0] % S, 3), round(B_m[-1][1] % S, 3)]})


def at(seg_m, frac):
    i = min(len(seg_m) - 1, max(0, int(len(seg_m) * frac)))
    x, z = seg_m[i]
    return i, [round(x % S, 3), round(z % S, 3)]


# howl ~25% along the rope
i, p = at(B_m, 0.25)
features.append({'type': 'event_howl', 'pos': p, 'radius': 2.5})

# sighting: point in B[35%..85%] with the longest straight view ahead
bestS = None
for i in range(int(len(B) * 0.35), int(len(B) * 0.85)):
    x, z = B_m[i]
    j = min(i + 2, len(B_m) - 1)
    dx, dz = B_m[j][0] - x, B_m[j][1] - z
    n = math.hypot(dx, dz)
    if n < 1e-6:
        continue
    dx, dz = dx / n, dz / n
    if abs(dx) > 0.1 and abs(dz) > 0.1:
        continue
    view = ray_len(x % S, z % S, dx, dz, 40)
    if view > 16 and (bestS is None or view > bestS[0]):
        bestS = (view, i, (x, z), (dx, dz))
if bestS:
    view, i, (x, z), (dx, dz) = bestS
    dist = min(view - 1.2, 24.0)
    ex, ez = x + dx * dist, z + dz * dist
    # walk-off target: a free cell ~6-10 m from the entity, not visible from the trigger
    ehc = (int((ex % S) // HCM), int((ez % S) // HCM))
    dE, pE = dijkstra([ehc], player=False)
    tgt = None
    for y in range(NHC):
        for xx in range(NHC):
            d = dE[y, xx]
            if 5 <= d <= 11:
                tx, tz = hc_center(xx, y)
                if not los(x % S, z % S, tx, tz):
                    cand = (abs(d - 7) + rng.random() * 0.5, (tx, tz))
                    if tgt is None or cand[0] < tgt[0]:
                        tgt = cand
    features.append({'type': 'event_sighting', 'pos': [round(x % S, 3), round(z % S, 3)], 'radius': 1.6,
                     'entity': [round(ex % S, 3), round(ez % S, 3)],
                     'exit': [round(tgt[1][0], 3), round(tgt[1][1], 3)] if tgt else None,
                     'view': round(view, 2)})
    print(f'sighting at B[{i}] view {view:.1f} m, entity at {dist:.1f} m')

# tape arrows along C and D every ~8 m, at turns first
CD = C + D[1:]
CD_m = unwrap(CD)
last = -99
for i in range(2, len(CD_m) - 2):
    a, b, c = CD_m[i - 1], CD_m[i], CD_m[i + 1]
    turn = abs((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0])) > 0.1
    if (turn and i - last >= 3) or i - last >= 7:
        j = min(i + 2, len(CD_m) - 1)
        features.append({'type': 'tape_arrow', 'pos': [round(b[0] % S, 3), round(b[1] % S, 3)],
                         'yaw': round(yaw_of(CD_m[j][0] - b[0], CD_m[j][1] - b[1]), 4)})
        last = i

# blackout ~22% along C, voice ~48%, footsteps ~70%
i, p = at(C_m, 0.22)
features.append({'type': 'event_blackout', 'pos': p, 'radius': 2.0, 'reach': 26})
i, p = at(C_m, 0.48)
# voice source: a free cell 6-11 m away (entity graph), not visible from the trigger
vhc = (int(p[0] // HCM), int(p[1] // HCM))
dV, _ = dijkstra([vhc], player=False)
vs = None
for y in range(NHC):
    for x in range(NHC):
        if 6 <= dV[y, x] <= 11:
            tx, tz = hc_center(x, y)
            if not los(p[0], p[1], tx, tz):
                # prefer points off the route
                off = min(math.hypot(wd(tx, q[0] % S), wd(tz, q[1] % S)) for q in C_m)
                cand = (-off + rng.random(), (tx, tz))
                if vs is None or cand[0] < vs[0]:
                    vs = cand
features.append({'type': 'event_voice', 'pos': p, 'radius': 1.8,
                 'source': [round(vs[1][0], 3), round(vs[1][1], 3)] if vs else p})
i, p = at(C_m, 0.72)
back = C_m[max(0, i - 9)]
features.append({'type': 'event_footsteps', 'pos': p, 'radius': 1.8,
                 'source': [round(back[0] % S, 3), round(back[1] % S, 3)]})

# chase: entity appears ~13 m behind the player at the chase start, out of sight
cx, cz = hc_center(*chase_hc)
behind = None
for k in range(len(C_m) - 1, -1, -1):
    x, z = C_m[k]
    d = math.hypot(wd(x % S, cx), wd(z % S, cz))
    if d >= 11 and not los(cx, cz, x % S, z % S):
        behind = (x % S, z % S)
        break
if behind is None:
    behind = (C_m[max(0, len(C_m) - 11)][0] % S, C_m[max(0, len(C_m) - 11)][1] % S)
features.append({'type': 'event_chase', 'pos': [round(cx, 3), round(cz, 3)], 'radius': 2.0,
                 'entity': [round(behind[0], 3), round(behind[1], 3)]})
gp = gaps[gi]['pos']
features.append({'type': 'escape_gap', 'pos': gp, 'before': list(g_before), 'after': list(g_after)})

features.append({'type': 'exit_door', 'pos': [round(door_pos[0] % S, 3), round(door_pos[1] % S, 3)],
                 'normal': [door_n[0], door_n[1]]})

# checkpoints (respawn after capture)
# (2.6 m back from the camp, looking at it: not inside the tripod)
_fx, _fz = nxt[0] - cpx, nxt[1] - cpz
_fl = math.hypot(_fx, _fz) or 1.0
features.append({'type': 'checkpoint', 'id': 'camp',
                 'pos': [round((cpx - 2.6 * _fx / _fl) % S, 3), round((cpz - 2.6 * _fz / _fl) % S, 3)],
                 'yaw': features[1]['yaw']})
i, p = at(C_m, 0.0)
j = min(3, len(C_m) - 1)
features.append({'type': 'checkpoint', 'id': 'cut', 'pos': p,
                 'yaw': round(yaw_of(C_m[j][0] - C_m[0][0], C_m[j][1] - C_m[0][1]), 4)})
i, p = at(C_m, 0.62)
j = min(i + 3, len(C_m) - 1)
features.append({'type': 'checkpoint', 'id': 'dark', 'pos': p,
                 'yaw': round(yaw_of(C_m[j][0] - C_m[i][0], C_m[j][1] - C_m[i][1]), 4)})
dm = unwrap(D)
j = min(3, len(dm) - 1)
features.append({'type': 'checkpoint', 'id': 'chase', 'pos': [round(cx, 3), round(cz, 3)],
                 'yaw': round(yaw_of(dm[j][0] - dm[0][0], dm[j][1] - dm[0][1]), 4)})

# ---------------------------------------------------------------- set dressing
# wall outlets: on long straight wall faces, ~1 per 9 m of wall, 0.3 m high
outlets = []
for k in range(1400):
    x, y = rng.randrange(NHC), rng.randrange(NHC)
    if not free_hc(x, y):
        continue
    cx_, cz_ = hc_center(x, y)
    for (nx, nz) in rng.sample([(1, 0), (-1, 0), (0, 1), (0, -1)], 4):
        dwall = ray_len(cx_, cz_, nx, nz, 1.0)
        if not (0.35 < dwall < 0.8):
            continue
        tx, tz = -nz, nx
        if any(abs(ray_len(cx_ + tx * o, cz_ + tz * o, nx, nz, 1.0) - dwall) > 0.05 for o in (-0.3, 0.3)):
            continue
        p = (cx_ + nx * dwall, cz_ + nz * dwall)
        if any(math.hypot(wd(p[0], q[0]), wd(p[1], q[1])) < 9 for q in outlets):
            continue
        outlets.append(p)
        features.append({'type': 'outlet', 'pos': [round(p[0] % S, 3), round(p[1] % S, 3)],
                         'normal': [-nx, -nz]})
        break
# a few chairs / boxes (sparse: the Backrooms are mostly empty)
props = 0
tries = 0
while props < 14 and tries < 4000:
    tries += 1
    x, y = rng.randrange(NHC), rng.randrange(NHC)
    if not free_hc(x, y, 0):
        continue
    cx_, cz_ = hc_center(x, y)
    if math.hypot(wd(cx_, cpx), wd(cz_, cpz)) < 8 or math.hypot(wd(cx_, sx), wd(cz_, sz)) < 6:
        continue
    kind = rng.choice(['chair', 'chair', 'box', 'box', 'chair_fallen'])
    features.append({'type': kind, 'pos': [round(cx_ + rng.uniform(-0.25, 0.25), 3), round(cz_ + rng.uniform(-0.25, 0.25), 3)],
                     'yaw': round(rng.uniform(-math.pi, math.pi), 3)})
    props += 1
# ceiling vents: in some 2.4 m cells, the tile slot offset by (1.2, 0) from the fixture
vents = 0
for Lg in L['lights']:
    if rng.random() < 0.03:
        vx, vz = Lg['x'] + 1.2, Lg['z']
        if not solid[int(vz / PXM) % N, int(vx / PXM) % N]:
            features.append({'type': 'vent', 'pos': [round(vx % S, 3), round(vz % S, 3)]})
            vents += 1

L['features'] = features
L['route'] = {'A': len(A), 'B': len(B), 'C': len(C), 'D': len(D)}
with open(os.path.join(PUB, 'layout.json'), 'w') as f:
    json.dump(L, f, separators=(',', ':'))
print(f'{len(features)} features ({len(outlets)} outlets, {props} props, {vents} vents)')

# ---------------------------------------------------------------- preview
SC = 12
img = Image.new('RGB', (N * SC // 8 * 8 // 8, N * SC // 8 * 8 // 8))
img = Image.fromarray(np.where(solid[..., None], np.array([200, 190, 110], np.uint8),
                               np.array([60, 55, 30], np.uint8)).astype(np.uint8)).resize((N * 2, N * 2), Image.NEAREST)
dr = ImageDraw.Draw(img)
k = 2 / PXM


def P(x, z):
    return ((x % S) * k, (z % S) * k)


for seg, col in ((A_m, (0, 255, 0)), (B_m, (255, 40, 40)), (C_m, (60, 160, 255)), (unwrap(D), (255, 255, 255))):
    for (a, b) in zip(seg, seg[1:]):
        pa, pb = P(*a), P(*b)
        if abs(pa[0] - pb[0]) < 50 and abs(pa[1] - pb[1]) < 50:
            dr.line([pa, pb], fill=col, width=3)
for f in features:
    if 'pos' not in f:
        continue
    x, y = P(*f['pos'])
    col = {'spawn': (0, 255, 0), 'camp': (0, 120, 255), 'exit_door': (255, 0, 0), 'escape_gap': (255, 0, 255),
           'event_chase': (255, 128, 0), 'event_sighting': (255, 255, 0), 'event_blackout': (0, 0, 0),
           'event_voice': (0, 255, 255), 'event_howl': (128, 255, 128), 'event_footsteps': (255, 160, 160),
           'tape_arrow': (40, 80, 255), 'checkpoint': (255, 255, 255)}.get(f['type'])
    if col is None:
        continue
    r = 8 if f['type'] in ('spawn', 'camp', 'exit_door', 'escape_gap') else 5
    dr.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(0, 0, 0))
    if f['type'] == 'event_sighting':
        ex, ey = P(*f['entity'])
        dr.line([(x, y), (ex, ey)], fill=(255, 255, 0), width=1)
        dr.rectangle([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 255, 0))
os.makedirs(os.path.join(ROOT, 'tools', 'level', 'out'), exist_ok=True)
img.save(os.path.join(ROOT, 'tools', 'level', 'out', 'level0_route.png'))
