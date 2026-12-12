"""
rooms: rooms on a 1.2 m lattice for any zone (wrapping or not), with the
Level 0 wall grammar of the lobby generator: walls wherever two rooms (or a
room and the outside) meet, 0.2 m thick, posts where walls meet across axes,
hidden joints where a wall changes material along its run, openings cut at
0.15 m steps, lintels over named doors.

    R = Rooms(z, x0=24.0, z0=4.8, w=28, h=24, base=-3.0)   # region in metres + cells
    a = R.room(0, 0, 6, 5, wall='wall_y', floor='carpet')
    b = R.room(6, 0, 5, 5, wall='wall_y', floor='carpet')
    R.build()                        # walls from the room boundaries
    R.door(a, b, 1.8)                # an opening in their shared wall
    R.opening('v', 31.2, 6.0, 7.5)   # or at an exact place (metres)
    R.emit()                         # geometry + rasters
    R.troffers(rng, on=.6, flick=.05)

Rooms are rectangles in cells (x, z, w, h) relative to the region origin;
cells not covered by a room are outside (no floor, no ceiling; their side of
a wall is never seen).
"""
import math

import numpy as np

from zonekit import SOLID

NONE, FULL, LOWW = 0, 1, 2


class Rooms:
    def __init__(self, z, x0, z0, w, h, cell=1.2, sub=8, thick=0.2, base=0.0, height=2.75):
        self.z = z
        self.ox, self.oz = float(x0), float(z0)
        self.W, self.H = w, h                      # cells
        self.HC, self.SUB = cell, sub
        self.STEP = cell / sub
        self.T = thick
        self.base = base
        self.height = height
        self.owner = np.full((h, w), -1, np.int32)
        self.rooms = []
        self.hstate = np.zeros((h + 1, w * sub), np.uint8)   # line j (z = oz + j*HC), step s along x
        self.vstate = np.zeros((w + 1, h * sub), np.uint8)   # line i (x = ox + i*HC), step s along z
        self.lintels = []
        self.doors = []          # {a, b, axis, line, lo, hi} in metres (along the wall)
        self.built = False

    # ------------------------------------------------------------------ rooms
    def room(self, x, z, w, h, wall='wall_y', floor='carpet', ceiling='ceil_t', tag=None, height=None,
             ceiling_on=True, floor_on=True, wall_out=None):
        rid = len(self.rooms)
        r = {'id': rid, 'x': x, 'z': z, 'w': w, 'h': h, 'wall': wall, 'floor': floor, 'ceiling': ceiling,
             'tag': tag, 'height': height or self.height, 'ceiling_on': ceiling_on, 'floor_on': floor_on}
        for j in range(z, z + h):
            for i in range(x, x + w):
                if not (0 <= i < self.W and 0 <= j < self.H):
                    raise ValueError(f'room {tag or rid} outside the region at cell {i},{j}')
                if self.owner[j, i] != -1:
                    raise ValueError(f'room {tag or rid} overlaps room {self.owner[j, i]} at cell {i},{j}')
                self.owner[j, i] = rid
        self.rooms.append(r)
        return rid

    def rect(self, rid):
        """a room's rectangle in metres (x0, z0, x1, z1)"""
        r = self.rooms[rid]
        return (self.ox + r['x'] * self.HC, self.oz + r['z'] * self.HC,
                self.ox + (r['x'] + r['w']) * self.HC, self.oz + (r['z'] + r['h']) * self.HC)

    def centre(self, rid):
        x0, z0, x1, z1 = self.rect(rid)
        return ((x0 + x1) / 2, (z0 + z1) / 2)

    def own(self, i, j):
        if 0 <= i < self.W and 0 <= j < self.H:
            return int(self.owner[j, i])
        return -1

    # ------------------------------------------------------------------ walls
    def build(self):
        """walls on every boundary between different owners (one side a room)"""
        S = self.SUB
        for j in range(self.H + 1):
            for i in range(self.W):
                a, b = self.own(i, j - 1), self.own(i, j)
                if a != b:
                    self.hstate[j, i * S:(i + 1) * S] = FULL
        for i in range(self.W + 1):
            for j in range(self.H):
                a, b = self.own(i - 1, j), self.own(i, j)
                if a != b:
                    self.vstate[i, j * S:(j + 1) * S] = FULL
        self.built = True

    def opening(self, axis, line_m, a_m, b_m, head=None, value=NONE):
        """cut an opening in the wall on lattice line `line_m` (metres: x for a
        'v' wall, z for an 'h' wall) between a_m and b_m along it"""
        if axis == 'h':
            line = int(round((line_m - self.oz) / self.HC))
            s0 = int(round((a_m - self.ox) / self.STEP))
            s1 = int(round((b_m - self.ox) / self.STEP))
            self.hstate[line, s0:s1] = value
        else:
            line = int(round((line_m - self.ox) / self.HC))
            s0 = int(round((a_m - self.oz) / self.STEP))
            s1 = int(round((b_m - self.oz) / self.STEP))
            self.vstate[line, s0:s1] = value
        if head is not None:
            self.lintels.append((axis, line, s0, s1, head))
        return line, s0, s1

    def shared(self, ra, rb):
        """the walls two rooms share: list of (axis, line, c0, c1) in cells"""
        out = []
        A, B = self.rooms[ra], self.rooms[rb]
        for (P, Q) in ((A, B), (B, A)):
            # Q to the east of P
            if P['x'] + P['w'] == Q['x']:
                c0, c1 = max(P['z'], Q['z']), min(P['z'] + P['h'], Q['z'] + Q['h'])
                if c1 > c0:
                    out.append(('v', Q['x'], c0, c1))
            # Q to the south of P
            if P['z'] + P['h'] == Q['z']:
                c0, c1 = max(P['x'], Q['x']), min(P['x'] + P['w'], Q['x'] + Q['w'])
                if c1 > c0:
                    out.append(('h', Q['z'], c0, c1))
        return out

    def door(self, ra, rb, width=1.5, at=None, head=None, margin=0.45):
        """an opening of `width` m in the wall rooms ra and rb share; `at` is a
        fraction along the shared run (default the middle)"""
        sh = self.shared(ra, rb)
        if not sh:
            raise ValueError(f'rooms {ra} and {rb} share no wall')
        axis, line, c0, c1 = max(sh, key=lambda t: t[3] - t[2])
        L = (c1 - c0) * self.HC
        if width > L - 2 * margin:
            width = max(0.6, L - 2 * margin)
        t = 0.5 if at is None else at
        mid = c0 * self.HC + margin + width / 2 + (L - 2 * margin - width) * t
        a = round((mid - width / 2) / self.STEP) * self.STEP
        b = a + round(width / self.STEP) * self.STEP
        if axis == 'h':
            self.doors.append({'a': ra, 'b': rb, 'axis': 'h', 'line': self.oz + line * self.HC,
                               'lo': self.ox + a, 'hi': self.ox + b})
            return self.opening('h', self.oz + line * self.HC, self.ox + a, self.ox + b, head)
        self.doors.append({'a': ra, 'b': rb, 'axis': 'v', 'line': self.ox + line * self.HC,
                           'lo': self.oz + a, 'hi': self.oz + b})
        return self.opening('v', self.ox + line * self.HC, self.oz + a, self.oz + b, head)

    def path(self, ra, rb):
        """rooms and doors from room ra to room rb (fewest doors): [(room, door_out), ...]"""
        from collections import deque
        adj = {}
        for d in self.doors:
            adj.setdefault(d['a'], []).append((d['b'], d))
            adj.setdefault(d['b'], []).append((d['a'], d))
        prev = {ra: None}
        q = deque([ra])
        while q:
            r = q.popleft()
            if r == rb:
                break
            for n, d in adj.get(r, []):
                if n not in prev:
                    prev[n] = (r, d)
                    q.append(n)
        if rb not in prev:
            return None
        out = []
        r = rb
        while prev[r] is not None:
            pr, d = prev[r]
            out.append((pr, d))
            r = pr
        return out[::-1]

    def solid_at(self, axis, line_m, t_m):
        """is the wall on lattice line `line_m` solid (full height) at t_m along it"""
        if axis == 'h':
            line = int(round((line_m - self.oz) / self.HC))
            s = int((t_m - self.ox) / self.STEP)
            st = self.hstate
        else:
            line = int(round((line_m - self.ox) / self.HC))
            s = int((t_m - self.oz) / self.STEP)
            st = self.vstate
        if not (0 <= line < st.shape[0] and 0 <= s < st.shape[1]):
            return False
        return st[line, s] == FULL

    # ------------------------------------------------------------------ emit
    def mat(self, rid, what):
        if rid < 0:
            return None
        return self.rooms[rid][what]

    def emit(self):
        if not self.built:
            self.build()
        z = self.z
        vb0 = z.vbase
        z.vbase = self.base
        n = self._emit_walls()
        for r in self.rooms:
            x0, z0, x1, z1 = self.rect(r['id'])
            if r['floor_on']:
                z.floor(x0, z0, x1, z1, y=self.base, mat=r['floor'], holes=r.get('holes', ()))
            if r['ceiling_on']:
                z.hquad(x0, z0, x1, z1, self.base + r['height'], r['ceiling'], up=False)
        z.vbase = vb0
        return n

    def _emit_walls(self):
        z, S, N_, H_ = self.z, self.SUB, self.W, self.H
        hs, vs = self.hstate, self.vstate
        hget = lambda j, s: hs[j, s] if 0 <= j <= H_ and 0 <= s < N_ * S else NONE
        vget = lambda i, s: vs[i, s] if 0 <= i <= N_ and 0 <= s < H_ * S else NONE
        post = np.zeros((H_ + 1, N_ + 1), bool)
        for j in range(H_ + 1):
            for i in range(N_ + 1):
                E = hget(j, i * S) == FULL
                W = hget(j, i * S - 1) == FULL
                Sx = vget(i, j * S) == FULL
                Nn = vget(i, j * S - 1) == FULL
                if (E or W) and (Sx or Nn):
                    post[j, i] = True
        nwall = 0
        for axis in ('h', 'v'):
            st = hs if axis == 'h' else vs
            for line in range(st.shape[0]):
                row = st[line]

                def mats(s):
                    c = s // S
                    if axis == 'h':
                        return (self.mat(self.own(c, line - 1), 'wall'), self.mat(self.own(c, line), 'wall'))
                    return (self.mat(self.own(line, c), 'wall'), self.mat(self.own(line - 1, c), 'wall'))
                s = 0
                while s < len(row):
                    v = row[s]
                    if v == NONE:
                        s += 1
                        continue
                    m = mats(s)
                    s0 = s
                    while s < len(row) and row[s] == v and mats(s) == m:
                        if s > s0 and s % S == 0 and v == FULL:
                            pi = s // S
                            if (axis == 'h' and post[line, pi]) or (axis == 'v' and post[pi, line]):
                                break
                        s += 1
                    self._emit_run(axis, line, s0, s, v, m, post)
                    nwall += 1
        # posts
        h = self.T / 2
        y0, y1 = self.base, self.base + self.height
        for j in range(H_ + 1):
            for i in range(N_ + 1):
                if not post[j, i]:
                    continue
                x, zz = self.ox + i * self.HC, self.oz + j * self.HC
                E = hget(j, i * S) == FULL
                W = hget(j, i * S - 1) == FULL
                Sx = vget(i, j * S) == FULL
                Nn = vget(i, j * S - 1) == FULL
                nw = self.mat(self.own(i - 1, j - 1), 'wall')
                ne = self.mat(self.own(i, j - 1), 'wall')
                sw = self.mat(self.own(i - 1, j), 'wall')
                se = self.mat(self.own(i, j), 'wall')
                pick = lambda *ms: next((m for m in ms if m), None)
                if not Nn:
                    m = pick(ne if not E else nw, nw, ne)
                    if m:
                        z.vquad(x + h, zz - h, x - h, zz - h, y0, y1, m, (0, -1))
                if not Sx:
                    m = pick(sw if not W else se, se, sw)
                    if m:
                        z.vquad(x - h, zz + h, x + h, zz + h, y0, y1, m, (0, 1))
                if not E:
                    m = pick(se if not Sx else ne, ne, se)
                    if m:
                        z.vquad(x + h, zz + h, x + h, zz - h, y0, y1, m, (1, 0))
                if not W:
                    m = pick(nw if not Nn else sw, sw, nw)
                    if m:
                        z.vquad(x - h, zz - h, x - h, zz + h, y0, y1, m, (-1, 0))
                z.block(x - h, zz - h, x + h, zz + h, SOLID, sight=True)
        # lintels over named doors
        for (axis, line, s0, s1, head) in self.lintels:
            a, b = s0 * self.STEP, s1 * self.STEP
            if axis == 'h':
                p = self.oz + line * self.HC
                c = s0 // S
                m = (self.mat(self.own(c, line - 1), 'wall'), self.mat(self.own(c, line), 'wall'))
                m0, m1 = m[0] or m[1], m[1] or m[0]
                ax, bx = self.ox + a, self.ox + b
                z.wall(ax, p, bx, p, mat=m0, mat_b=m1, y0=self.base + head, y1=y1, thick=self.T, ends=False, raster=False)
                z._add_quad(m0, [(ax, self.base + head, p - h), (bx, self.base + head, p - h), (bx, self.base + head, p + h),
                                 (ax, self.base + head, p + h)], (0, -1, 0), 'wall', [(0, 0), (b - a, 0), (b - a, self.T), (0, self.T)])
            else:
                p = self.ox + line * self.HC
                c = s0 // S
                m = (self.mat(self.own(line, c), 'wall'), self.mat(self.own(line - 1, c), 'wall'))
                m0, m1 = m[0] or m[1], m[1] or m[0]
                az, bz = self.oz + a, self.oz + b
                z.wall(p, az, p, bz, mat=m0, mat_b=m1, y0=self.base + head, y1=y1, thick=self.T, ends=False, raster=False)
                z._add_quad(m0, [(p - h, self.base + head, az), (p + h, self.base + head, az), (p + h, self.base + head, bz),
                                 (p - h, self.base + head, bz)], (0, -1, 0), 'wall', [(0, 0), (self.T, 0), (self.T, b - a), (0, b - a)])
        return nwall

    def _emit_run(self, axis, line, s0, s1, v, m, post):
        S, h = self.SUB, self.T / 2
        st = self.hstate if axis == 'h' else self.vstate
        a, b = s0 * self.STEP, s1 * self.STEP
        end_a = end_b = True
        at_post = lambda s: (s % S == 0) and (post[line, s // S] if axis == 'h' else post[s // S, line])
        if at_post(s0):
            a += h
            end_a = False
        elif s0 > 0 and st[line, s0 - 1] == FULL:
            end_a = False
        if at_post(s1):
            b -= h
            end_b = False
        elif s1 < st.shape[1] and st[line, s1] == FULL:
            end_b = False
        if b - a < 0.02:
            return
        m0, m1 = m[0] or m[1], m[1] or m[0]
        y0, y1 = self.base, self.base + self.height
        if axis == 'h':
            p = self.oz + line * self.HC
            self.z.wall(self.ox + a, p, self.ox + b, p, mat=m0, mat_b=m1, y0=y0, y1=y1, thick=self.T,
                        ends=(end_a, end_b), sight=True)
        else:
            p = self.ox + line * self.HC
            self.z.wall(p, self.oz + a, p, self.oz + b, mat=m0, mat_b=m1, y0=y0, y1=y1, thick=self.T,
                        ends=(end_a, end_b), sight=True)

    # ------------------------------------------------------------------ generation
    def bsp(self, rng, x, z, w, h, mn=3, mx=7, pstop=0.3, **kw):
        """split a free rectangle (cells) into rooms"""
        out = []

        def rec(x, z, w, h, depth):
            big = max(w, h)
            if big <= mx and (min(w, h) <= mn * 2 or rng.random() < pstop or big < mn * 2):
                out.append(self.room(x, z, w, h, **kw))
                return
            if w >= h:
                if w < 2 * mn:
                    out.append(self.room(x, z, w, h, **kw))
                    return
                c = rng.randint(mn, w - mn)
                rec(x, z, c, h, depth + 1)
                rec(x + c, z, w - c, h, depth + 1)
            else:
                if h < 2 * mn:
                    out.append(self.room(x, z, w, h, **kw))
                    return
                c = rng.randint(mn, h - mn)
                rec(x, z, w, c, depth + 1)
                rec(x, z + c, w, h - c, depth + 1)
        rec(x, z, w, h, 0)
        return out

    def bsp_around(self, rng, x, z, w, h, holes, **kw):
        """split a rectangle into rooms, leaving the holes (cells) out"""
        holes = [hh for hh in holes if hh[0] < x + w and hh[0] + hh[2] > x and hh[1] < z + h and hh[1] + hh[3] > z]
        if not holes:
            return self.bsp(rng, x, z, w, h, **kw)
        hx, hz, hw, hh = holes[0]
        hx0, hz0 = max(hx, x), max(hz, z)
        hx1, hz1 = min(hx + hw, x + w), min(hz + hh, z + h)
        out = []
        parts = []
        if hz0 > z:
            parts.append((x, z, w, hz0 - z))
        if hz1 < z + h:
            parts.append((x, hz1, w, z + h - hz1))
        if hx0 > x:
            parts.append((x, hz0, hx0 - x, hz1 - hz0))
        if hx1 < x + w:
            parts.append((hx1, hz0, x + w - hx1, hz1 - hz0))
        for p in parts:
            out += self.bsp_around(rng, *p, holes[1:], **kw)
        return out

    def neighbours(self, ids=None):
        """pairs of rooms sharing a wall of at least 2 cells"""
        ids = set(range(len(self.rooms))) if ids is None else set(ids)
        out = []
        L = sorted(ids)
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                sh = self.shared(a, b)
                if sh and max(t[3] - t[2] for t in sh) >= 2:
                    out.append((a, b))
        return out

    def connect(self, rng, ids=None, widths=((1.5, .3), (1.8, .3), (2.4, .3), ('wide', .1)), extra=0.3, keep=()):
        """a random spanning tree of doors between the rooms, plus extra
        loops; widths: (metres or 'wide', weight); keep: pairs already joined"""
        pairs = self.neighbours(ids)
        parent = {}

        def find(a):
            while parent.get(a, a) != a:
                parent[a] = parent.get(parent[a], parent[a])
                a = parent[a]
            return a
        for (a, b) in keep:
            parent[find(a)] = find(b)
        rng.shuffle(pairs)
        made = []

        def pick():
            t = rng.random() * sum(w for _, w in widths)
            for v, w in widths:
                t -= w
                if t <= 0:
                    return v
            return widths[-1][0]
        for (a, b) in pairs:
            ra, rb = find(a), find(b)
            if ra == rb:
                continue
            parent[ra] = rb
            self._join(a, b, pick(), rng)
            made.append((a, b))
        for (a, b) in pairs:
            if (a, b) in made or rng.random() > extra:
                continue
            self._join(a, b, pick(), rng)
            made.append((a, b))
        return made

    def _join(self, a, b, w, rng):
        if w == 'wide':
            axis, line, c0, c1 = max(self.shared(a, b), key=lambda t: t[3] - t[2])
            L = (c1 - c0) * self.HC
            return self.door(a, b, L - 0.9, margin=0.45)
        return self.door(a, b, w, at=rng.uniform(0.15, 0.85))

    # ------------------------------------------------------------------ lights
    def troffers(self, rng, on=0.6, flick=0.05, off=0.2, power=55.0, circuit='main', rooms=None, skip=()):
        """troffers at the 2.4 m cell centres inside rooms (the lobby's
        fixture grid: world cells, so lenses line up across regions)"""
        z = self.z
        out = []
        for r in self.rooms:
            if rooms is not None and r['id'] not in rooms:
                continue
            if r['tag'] in skip or not r['ceiling_on']:
                continue
            x0, z0, x1, z1 = self.rect(r['id'])
            ci0, ci1 = int(math.floor(x0 / 2.4)), int(math.ceil(x1 / 2.4))
            cj0, cj1 = int(math.floor(z0 / 2.4)), int(math.ceil(z1 / 2.4))
            for cj in range(cj0, cj1):
                for ci in range(ci0, ci1):
                    cx, cz = (ci + 0.5) * 2.4, (cj + 0.5) * 2.4
                    if not (x0 + 0.65 <= cx <= x1 - 0.65 and z0 + 0.65 <= cz <= z1 - 0.65):
                        continue
                    u = rng.random()
                    state = 'on' if u < on else 'flicker' if u < on + flick else 'off' if u < on + flick + off else 'missing'
                    out.append(z.light('troffer', (cx, self.base + r['height'] - 0.012, cz), size=(1.2, 1.2), state=state,
                                       circuit=circuit, power=power, cell=[ci, cj]))
        return out
