"""
zonekit: author one zone of the tape in Python.

A zone is a self-contained space (its own coordinates, size, ceiling heights,
surfaces, lights, rasters and lightmaps) joined to other zones by connectors.
A zone script builds one with this API and calls export(); the Blender build
(tools/blender/build_zone.py) bakes it; tools/zones/encode.py encodes the
lightmaps; the game loads public/zones/<zone>/.

Coordinates are three.js world metres: x east, y up, z south. The zone spans
[0, W] x [0, D] on the ground. Rasters have 0.15 m pixels: column = x / px,
row = z / px.

    z = Zone('a2_stair', kind='stair', size=(19.2, 19.2), ceil=3.0)
    z.surface('concrete', bake=(128, 126, 120), tier='floor')
    z.floor(0, 0, 19.2, 19.2, mat='concrete')
    z.wall(2, 2, 10, 2, mat='paint_grey')           # 0.15 m thick, full height
    z.light('bulkhead', (5, 2.6, 2.2), state='on')
    z.export()

Geometry lands in chunks of `chunk` metres (one lightmap atlas each).
Everything is split at chunk lines so each chunk owns its own faces.
"""
import base64
import json
import math
import os
import zlib

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT_SRC = os.path.join(ROOT, 'tools', 'zones', 'out')
OUT_PUB = os.path.join(ROOT, 'public', 'zones')

# move raster bit flags
SOLID = 1        # blocks everyone
NOENTITY = 2     # the player fits, the tall one does not (cracks, vents)
WATER = 4        # wading: slow
PIT = 8          # walking in means falling
CROUCH = 16      # crouch only (low vent)
NOSPAWN = 32     # the director may not place the entity here (rests)

# lightmap density tiers (texels per metre)
TIERS = {'floor': 20.0, 'wall': 20.0, 'ceiling': 12.0, 'module': 28.0, 'detail': 40.0, 'hall': 16.0, 'hallceil': 8.0}

# light kinds: bake shape + default power (W) + colour (linear-ish, warm white)
LIGHT_KINDS = {
    'troffer': {'shape': 'rect', 'power': 55.0, 'color': (1.0, 0.962, 0.875)},     # 1.2 x 1.2 4-tube, Level 0
    'troffer_2x4': {'shape': 'rect', 'power': 48.0, 'color': (1.0, 0.97, 0.90)},
    'linear': {'shape': 'rect', 'power': 30.0, 'color': (0.95, 0.98, 1.0)},         # long strip (gallery)
    'round': {'shape': 'disk', 'power': 22.0, 'color': (1.0, 0.90, 0.72)},          # domestic ceiling dish
    'bulb': {'shape': 'point', 'power': 40.0, 'color': (1.0, 0.82, 0.58)},          # bare incandescent
    'bulkhead': {'shape': 'rect', 'power': 18.0, 'color': (1.0, 0.93, 0.78)},       # caged stair light
    'recessed': {'shape': 'disk', 'power': 16.0, 'color': (0.92, 0.97, 1.0)},       # pool / gallery downlight
    'work_lamp': {'shape': 'spot', 'power': 140.0, 'color': (1.0, 0.94, 0.82)},     # expedition halogen
    'exit_sign': {'shape': 'rect', 'power': 1.2, 'color': (1.0, 0.08, 0.04)},
    'red_window': {'shape': 'rect', 'power': 60.0, 'color': (1.0, 0.12, 0.05)},
    'green_crack': {'shape': 'rect', 'power': 4.0, 'color': (0.3, 1.0, 0.35)},
    'tv': {'shape': 'rect', 'power': 3.0, 'color': (0.55, 0.65, 1.0)},              # baked dim; flicker is live
    'street': {'shape': 'rect', 'power': 5.0, 'color': (0.55, 0.65, 0.95)},         # night street through glass
    'seam': {'shape': 'rect', 'power': 3.0, 'color': (1.0, 0.86, 0.48)},            # the yellow through a wall
    'sky': {'shape': 'rect', 'power': 12000.0, 'color': (0.86, 0.90, 1.0)},         # overcast sky over a courtyard
    'pilot': {'shape': 'point', 'power': 2.5, 'color': (1.0, 0.45, 0.12)},          # furnace flame window
    'lamp': {'shape': 'point', 'power': 26.0, 'color': (1.0, 0.76, 0.5)},           # floor lamp under its shade
    'pool_light': {'shape': 'rect', 'power': 14.0, 'color': (0.55, 0.95, 0.8)},     # in a pool wall, under water
    'glow': {'shape': 'point', 'power': 1.6, 'color': (0.36, 1.0, 0.42)},           # a chemical light stick on the floor
    'sodium': {'shape': 'rect', 'power': 70.0, 'color': (1.0, 0.32, 0.12)},         # a street lamp gone red
}
BAKED_STATES = ('on', 'flicker')


def _r(v, n=4):
    return round(float(v), n)


class Zone:
    def __init__(self, name, kind, size, wrap=False, px=0.15, chunk=19.2, ceil=2.75, seed=1, samples=64):
        self.name = name
        self.kind = kind
        self.W, self.D = float(size[0]), float(size[1])
        self.wrap = wrap
        self.px = px
        self.chunk = chunk
        self.ceil = ceil
        self.seed = seed
        self.samples = samples
        self.nx = int(round(self.W / px))
        self.nz = int(round(self.D / px))
        self.ncx = max(1, int(math.ceil(self.W / chunk - 1e-6)))
        self.ncz = max(1, int(math.ceil(self.D / chunk - 1e-6)))
        self.move = np.zeros((self.nz, self.nx), np.uint8)
        self.sight = np.zeros((self.nz, self.nx), np.uint8)
        # floor height (cm); everything starts at 0
        self.height = np.zeros((self.nz, self.nx), np.int16)
        self.surfaces = {}
        self.quads = []          # {m, p: 4 points, n, tier, uv0: 4 (u,v) in metres}
        self.modules = []        # {name, pos, yaw, params, tier, mats}
        self.props = []          # {model, pos, yaw, scale, static}
        self.occluders = []      # bake-only boxes (a closed door): in the bake scene, not in the chunk
        self.lights = []
        self.features = []
        self.sounds = []         # placed sound sources / beacons
        self.meta = {}
        # walls' material v is the height above this level (the wallpaper's
        # baseboard, damp and drips follow the floor a wall stands on)
        self.vbase = 0.0

    # ------------------------------------------------------------------ surfaces
    def surface(self, name, bake, tier='wall', **runtime):
        """a material: `bake` is its average sRGB albedo (0-255) for the bake;
        `runtime` is passed to the game (kit name, tint...)"""
        self.surfaces[name] = {'bake': list(bake), 'tier': tier, **runtime}
        return name

    # ------------------------------------------------------------------ raster helpers
    def _px(self, x):
        return int(math.floor(x / self.px + 1e-6))

    def _rect_px(self, x0, z0, x1, z1):
        a, b = sorted((x0, x1)), sorted((z0, z1))
        return self._px(a[0]), self._px(b[0]), int(math.ceil(a[1] / self.px - 1e-6)), int(math.ceil(b[1] / self.px - 1e-6))

    def _paint(self, arr, x0, z0, x1, z1, value, mode='or'):
        c0, r0, c1, r1 = self._rect_px(x0, z0, x1, z1)
        if self.wrap:
            rows = [r % self.nz for r in range(r0, r1)]
            cols = [c % self.nx for c in range(c0, c1)]
            ix = np.ix_(rows, cols)
        else:
            c0, c1 = max(0, c0), min(self.nx, c1)
            r0, r1 = max(0, r0), min(self.nz, r1)
            if c0 >= c1 or r0 >= r1:
                return
            ix = (slice(r0, r1), slice(c0, c1))
        if mode == 'or':
            arr[ix] |= value
        elif mode == 'clear':
            arr[ix] &= ~np.uint8(value)
        else:
            arr[ix] = value

    def _paint_poly(self, arr, pts, value, mode='or'):
        """fill a convex polygon (list of (x, z)) in a raster"""
        xs = [p[0] for p in pts]
        zs = [p[1] for p in pts]
        c0, r0, c1, r1 = self._rect_px(min(xs), min(zs), max(xs), max(zs))
        n = len(pts)
        for r in range(r0, r1):
            zc = (r + 0.5) * self.px
            for c in range(c0, c1):
                xc = (c + 0.5) * self.px
                inside = True
                sgn = 0
                for i in range(n):
                    ax, az = pts[i]
                    bx, bz = pts[(i + 1) % n]
                    cr = (bx - ax) * (zc - az) - (bz - az) * (xc - ax)
                    if abs(cr) < 1e-9:
                        continue
                    s = 1 if cr > 0 else -1
                    if sgn == 0:
                        sgn = s
                    elif s != sgn:
                        inside = False
                        break
                if not inside:
                    continue
                rr, cc = r, c
                if self.wrap:
                    rr, cc = r % self.nz, c % self.nx
                elif not (0 <= rr < self.nz and 0 <= cc < self.nx):
                    continue
                if mode == 'or':
                    arr[rr, cc] |= value
                elif mode == 'clear':
                    arr[rr, cc] &= ~np.uint8(value)
                else:
                    arr[rr, cc] = value

    def block(self, x0, z0, x1, z1, flags=SOLID, sight=True):
        """mark a rectangle in the rasters (no geometry)"""
        self._paint(self.move, x0, z0, x1, z1, flags)
        if sight:
            self._paint(self.sight, x0, z0, x1, z1, 1)

    def unblock(self, x0, z0, x1, z1, flags=0xFF, sight=True):
        self._paint(self.move, x0, z0, x1, z1, flags, mode='clear')
        if sight:
            self._paint(self.sight, x0, z0, x1, z1, 1, mode='clear')

    def set_height(self, x0, z0, x1, z1, y):
        self._paint(self.height, x0, z0, x1, z1, int(round(y * 100)), mode='set')

    def height_ramp(self, x0, z0, x1, z1, y0, y1, axis):
        """linear floor height over a rectangle (stairs as ramps for walking).
        axis 'x' or 'z': the height goes from y0 at the low end to y1 at the high end"""
        c0, r0, c1, r1 = self._rect_px(x0, z0, x1, z1)
        for r in range(r0, r1):
            for c in range(c0, c1):
                t = ((c + 0.5) * self.px - min(x0, x1)) / abs(x1 - x0) if axis == 'x' else ((r + 0.5) * self.px - min(z0, z1)) / abs(z1 - z0)
                t = min(1.0, max(0.0, t))
                rr, cc = (r % self.nz, c % self.nx) if self.wrap else (r, c)
                if 0 <= rr < self.nz and 0 <= cc < self.nx:
                    self.height[rr, cc] = int(round((y0 + (y1 - y0) * t) * 100))

    # ------------------------------------------------------------------ geometry splitting
    def _chunk_lines(self, a, b, step):
        """chunk boundaries strictly inside (a, b)"""
        lo, hi = min(a, b), max(a, b)
        k0 = int(math.floor(lo / step)) + 1
        out = []
        k = k0
        while k * step < hi - 1e-6:
            out.append(k * step)
            k += 1
        return out

    def _add_quad(self, mat, pts, n, tier, uv0):
        self.quads.append({
            'm': mat,
            'p': [[_r(c) for c in p] for p in pts],
            'n': [_r(c, 3) for c in n],
            'tier': tier,
            'uv': [[_r(c) for c in t] for t in uv0],
        })

    def hquad(self, x0, z0, x1, z1, y, mat, up=True, tier=None):
        """horizontal rectangle at height y, split at chunk lines; up = faces +y"""
        tier = tier or self.surfaces.get(mat, {}).get('tier', 'floor' if up else 'ceiling')
        xs = [min(x0, x1)] + self._chunk_lines(x0, x1, self.chunk) + [max(x0, x1)]
        zs = [min(z0, z1)] + self._chunk_lines(z0, z1, self.chunk) + [max(z0, z1)]
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                a, b, c, d = xs[i], xs[i + 1], zs[j], zs[j + 1]
                if b - a < 1e-4 or d - c < 1e-4:
                    continue
                pts = [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
                # material uv: metres, u east, v north (so textures are not mirrored from above)
                uv = [(p[0], -p[2]) for p in pts]
                self._add_quad(mat, pts, (0, 1 if up else -1, 0), tier, uv)

    def slope(self, x0, z0, x1, z1, y0, y1, axis, mat, up=False, tier=None):
        """a rectangle over [x0,x1] x [z0,z1] whose height runs linearly along
        `axis` ('x' or 'z') from y0 at the low coordinate to y1 at the high one
        (a stair soffit, a ramp). up = faces up. Split at chunk lines."""
        tier = tier or self.surfaces.get(mat, {}).get('tier', 'floor' if up else 'ceiling')
        a, b = sorted((x0, x1))
        c, d = sorted((z0, z1))
        lo, hi = (a, b) if axis == 'x' else (c, d)
        k = (y1 - y0) / (hi - lo)
        yat = lambda t: y0 + (t - lo) * k
        L = math.sqrt(1 + k * k)
        if axis == 'x':
            n = (-k / L, 1 / L, 0) if up else (k / L, -1 / L, 0)
        else:
            n = (0, 1 / L, -k / L) if up else (0, -1 / L, k / L)
        xs = [a] + self._chunk_lines(a, b, self.chunk) + [b]
        zs = [c] + self._chunk_lines(c, d, self.chunk) + [d]
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                qa, qb, qc, qd = xs[i], xs[i + 1], zs[j], zs[j + 1]
                if qb - qa < 1e-4 or qd - qc < 1e-4:
                    continue
                corners = [(qa, qc), (qb, qc), (qb, qd), (qa, qd)]
                pts = [(px, yat(px if axis == 'x' else pz), pz) for (px, pz) in corners]
                # material uv in metres along the surface (no stretching on the slope)
                if axis == 'x':
                    uv = [((p[0] - lo) * L, -p[2]) for p in pts]
                else:
                    uv = [(p[0], -(p[2] - lo) * L) for p in pts]
                if not up:
                    pts = pts[::-1]
                    uv = uv[::-1]
                self._add_quad(mat, pts, n, tier, uv)

    def occluder(self, x0, y0, z0, x1, y1, z1, color=(120, 120, 120), name=None):
        """a box that only exists in the bake (it casts shadow and blocks light,
        then the game draws its own object there: a closed door)"""
        rec = {'box': [_r(v) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))],
               'color': list(color)}
        if name:
            rec['name'] = name
        self.occluders.append(rec)
        return rec

    def vquad(self, ax, az, bx, bz, y0, y1, mat, normal, tier=None, u0=0.0):
        """vertical rectangle from (ax,az) to (bx,bz), y0..y1, facing `normal`
        ((nx, nz) horizontal). Split at chunk lines along its length."""
        tier = tier or self.surfaces.get(mat, {}).get('tier', 'wall')
        L = math.hypot(bx - ax, bz - az)
        if L < 1e-4 or y1 - y0 < 1e-4:
            return
        dx, dz = (bx - ax) / L, (bz - az) / L
        # split parameters where the segment crosses chunk lines
        ts = {0.0, 1.0}
        for xl in self._chunk_lines(ax, bx, self.chunk):
            if abs(bx - ax) > 1e-6:
                ts.add((xl - ax) / (bx - ax))
        for zl in self._chunk_lines(az, bz, self.chunk):
            if abs(bz - az) > 1e-6:
                ts.add((zl - az) / (bz - az))
        ts = sorted(t for t in ts if -1e-6 <= t <= 1 + 1e-6)
        nx, nz = normal
        for i in range(len(ts) - 1):
            t0, t1 = ts[i], ts[i + 1]
            if (t1 - t0) * L < 1e-4:
                continue
            p0 = (ax + (bx - ax) * t0, az + (bz - az) * t0)
            p1 = (ax + (bx - ax) * t1, az + (bz - az) * t1)
            pts = [(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])]
            # u runs along the wall as seen from the front (left to right):
            # looking along -normal, "right" is (nz, -nx) (x east, z south)
            s0, s1 = u0 + t0 * L, u0 + t1 * L
            if dx * nz - dz * nx < 0:
                s0, s1 = -s0, -s1
            vb = self.vbase
            uv = [(s0, y0 - vb), (s1, y0 - vb), (s1, y1 - vb), (s0, y1 - vb)]
            self._add_quad(mat, pts, (nx, 0, nz), tier, uv)

    # ------------------------------------------------------------------ primitives
    def floor(self, x0, z0, x1, z1, y=0.0, mat='floor', holes=(), raster=True):
        """floor rectangle(s) at height y; holes = list of rects left open"""
        rects = [(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1))]
        for h in holes:
            hx0, hz0, hx1, hz1 = min(h[0], h[2]), min(h[1], h[3]), max(h[0], h[2]), max(h[1], h[3])
            nxt = []
            for (a, c, b, d) in rects:
                if hx1 <= a or hx0 >= b or hz1 <= c or hz0 >= d:
                    nxt.append((a, c, b, d))
                    continue
                if c < hz0:
                    nxt.append((a, c, b, hz0))
                if hz1 < d:
                    nxt.append((a, hz1, b, d))
                mz0, mz1 = max(c, hz0), min(d, hz1)
                if a < hx0:
                    nxt.append((a, mz0, hx0, mz1))
                if hx1 < b:
                    nxt.append((hx1, mz0, b, mz1))
            rects = nxt
        for (a, c, b, d) in rects:
            self.hquad(a, c, b, d, y, mat, up=True)
            if raster and abs(y) > 1e-6:
                self.set_height(a, c, b, d, y)
        return rects

    def ceiling(self, x0, z0, x1, z1, y=None, mat='ceiling', holes=()):
        y = self.ceil if y is None else y
        rects = [(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1))]
        for h in holes:
            hx0, hz0, hx1, hz1 = min(h[0], h[2]), min(h[1], h[3]), max(h[0], h[2]), max(h[1], h[3])
            nxt = []
            for (a, c, b, d) in rects:
                if hx1 <= a or hx0 >= b or hz1 <= c or hz0 >= d:
                    nxt.append((a, c, b, d))
                    continue
                if c < hz0:
                    nxt.append((a, c, b, hz0))
                if hz1 < d:
                    nxt.append((a, hz1, b, d))
                mz0, mz1 = max(c, hz0), min(d, hz1)
                if a < hx0:
                    nxt.append((a, mz0, hx0, mz1))
                if hx1 < b:
                    nxt.append((hx1, mz0, b, mz1))
            rects = nxt
        for (a, c, b, d) in rects:
            self.hquad(a, c, b, d, y, mat, up=False)
        return rects

    def wall(self, ax, az, bx, bz, mat='wall', y0=0.0, y1=None, thick=0.15, mat_b=None,
             ends=True, sight=None, flags=SOLID, cap=None, raster=True):
        """an axis-aligned or diagonal wall slab of thickness `thick` centred
        on the line a->b, from y0 to y1 (default: the ceiling). Both faces are
        built (mat on the left of a->b... see below; mat_b on the other side),
        plus end faces and a top face if it stops below the ceiling.
        `cap` = material of a cap/top board for half walls.
        sight: does it block line of sight (default: if it reaches ~1.7 m)"""
        y1 = self.ceil if y1 is None else y1
        L = math.hypot(bx - ax, bz - az)
        if L < 1e-4:
            return
        dx, dz = (bx - ax) / L, (bz - az) / L
        # left normal of the direction a->b (three.js: x east, z south): (dz, -dx)
        lx, lz = dz, -dx
        h = thick / 2
        # face A on the left side, face B on the right side
        a1 = (ax + lx * h, az + lz * h)
        b1 = (bx + lx * h, bz + lz * h)
        a2 = (ax - lx * h, az - lz * h)
        b2 = (bx - lx * h, bz - lz * h)
        self.vquad(a1[0], a1[1], b1[0], b1[1], y0, y1, mat, (lx, lz))
        self.vquad(b2[0], b2[1], a2[0], a2[1], y0, y1, mat_b or mat, (-lx, -lz))
        ea, eb = (ends, ends) if isinstance(ends, bool) else ends
        if ea:
            self.vquad(a2[0], a2[1], a1[0], a1[1], y0, y1, mat, (-dx, -dz), tier='wall')
        if eb:
            self.vquad(b1[0], b1[1], b2[0], b2[1], y0, y1, mat, (dx, dz), tier='wall')
        if y1 < self.ceil - 1e-3 or cap:
            # top face (a thin horizontal strip); for a capped half wall, a
            # wider board with a lip
            cm = cap or mat
            if cap:
                ch = h + 0.025
                c1 = (ax + lx * ch - dx * 0.02, az + lz * ch - dz * 0.02)
                c2 = (bx + lx * ch + dx * 0.02, bz + lz * ch + dz * 0.02)
                c3 = (bx - lx * ch + dx * 0.02, bz - lz * ch + dz * 0.02)
                c4 = (ax - lx * ch - dx * 0.02, az - lz * ch - dz * 0.02)
                yt = y1 + 0.03
                self._add_quad(cm, [(c1[0], yt, c1[1]), (c2[0], yt, c2[1]), (c3[0], yt, c3[1]), (c4[0], yt, c4[1])],
                               (0, 1, 0), 'module', [(0, 0), (L, 0), (L, thick), (0, thick)])
                # lip faces of the board
                self.vquad(c1[0], c1[1], c2[0], c2[1], y1, yt, cm, (lx, lz), tier='module')
                self.vquad(c3[0], c3[1], c4[0], c4[1], y1, yt, cm, (-lx, -lz), tier='module')
                self.vquad(c4[0], c4[1], c1[0], c1[1], y1, yt, cm, (-dx, -dz), tier='module')
                self.vquad(c2[0], c2[1], c3[0], c3[1], y1, yt, cm, (dx, dz), tier='module')
            else:
                self._add_quad(cm, [(a1[0], y1, a1[1]), (b1[0], y1, b1[1]), (b2[0], y1, b2[1]), (a2[0], y1, a2[1])],
                               (0, 1, 0), 'wall', [(0, 0), (L, 0), (L, thick), (0, thick)])
        if raster:
            # (thresholds are above the floor the wall stands on, z.vbase: a
            # lintel or a shaft over a cellar ceiling does not block walking)
            fl = self.vbase
            blocks_sight = (y1 - y0 > 1.6 and y0 < fl + 0.5) if sight is None else sight
            if abs(dx) < 1e-6 or abs(dz) < 1e-6:
                x0, x1 = min(a1[0], a2[0], b1[0], b2[0]), max(a1[0], a2[0], b1[0], b2[0])
                z0, z1 = min(a1[1], a2[1], b1[1], b2[1]), max(a1[1], a2[1], b1[1], b2[1])
                if y0 < fl + 1.0:  # (a soffit above head height does not block walking)
                    self._paint(self.move, x0, z0, x1, z1, flags)
                if blocks_sight:
                    self._paint(self.sight, x0, z0, x1, z1, 1)
            else:
                poly = [a1, b1, b2, a2]
                if y0 < fl + 1.0:
                    self._paint_poly(self.move, poly, flags)
                if blocks_sight:
                    self._paint_poly(self.sight, poly, 1)

    def wall_with_openings(self, ax, az, bx, bz, openings, mat='wall', thick=0.15, mat_b=None,
                           lintel=None, y1=None, **kw):
        """a straight wall with openings: list of (offset, width) or
        (offset, width, head) along a->b in metres. An opening with a head
        below the ceiling gets a lintel (wall above it) of the same material
        or `lintel`."""
        y1 = self.ceil if y1 is None else y1
        L = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / L, (bz - az) / L
        cuts = sorted(openings, key=lambda o: o[0])
        t = 0.0
        for o in cuts:
            off, w = o[0], o[1]
            head = o[2] if len(o) > 2 else None
            if off > t + 1e-4:
                self.wall(ax + dx * t, az + dz * t, ax + dx * off, az + dz * off, mat=mat, thick=thick, mat_b=mat_b, y1=y1, **kw)
            if head is not None and head < y1 - 1e-3:
                # lintel above the opening (no end faces: it joins the wall)
                self.wall(ax + dx * off, az + dz * off, ax + dx * (off + w), az + dz * (off + w), mat=lintel or mat,
                          thick=thick, mat_b=mat_b, y0=head, y1=y1, ends=False, raster=False)
                # underside of the lintel
                lx, lz = dz, -dx
                h = thick / 2
                p = [(ax + dx * off + lx * h, head, az + dz * off + lz * h),
                     (ax + dx * (off + w) + lx * h, head, az + dz * (off + w) + lz * h),
                     (ax + dx * (off + w) - lx * h, head, az + dz * (off + w) - lz * h),
                     (ax + dx * off - lx * h, head, az + dz * off - lz * h)]
                self._add_quad(lintel or mat, p, (0, -1, 0), 'wall', [(0, 0), (w, 0), (w, thick), (0, thick)])
            t = off + w
        if t < L - 1e-4:
            self.wall(ax + dx * t, az + dz * t, bx, bz, mat=mat, thick=thick, mat_b=mat_b, y1=y1, **kw)

    def box(self, x0, y0, z0, x1, y1, z1, mat, faces='nsewt', tier='module', flags=SOLID, sight=None, raster=True):
        """axis-aligned box (pillar, counter, crate). faces: subset of n s e w t b"""
        a, b = sorted((x0, x1))
        c, d = sorted((z0, z1))
        if 't' in faces:
            self.hquad(a, c, b, d, y1, mat, up=True, tier=tier)
        if 'b' in faces:
            self.hquad(a, c, b, d, y0, mat, up=False, tier=tier)
        if 'n' in faces:
            self.vquad(b, c, a, c, y0, y1, mat, (0, -1), tier=tier)
        if 's' in faces:
            self.vquad(a, d, b, d, y0, y1, mat, (0, 1), tier=tier)
        if 'e' in faces:
            self.vquad(b, d, b, c, y0, y1, mat, (1, 0), tier=tier)
        if 'w' in faces:
            self.vquad(a, c, a, d, y0, y1, mat, (-1, 0), tier=tier)
        fl = self.vbase
        if raster and y0 < fl + 1.0:
            self._paint(self.move, a, c, b, d, flags)
            if (y1 > fl + 1.6) if sight is None else sight:
                self._paint(self.sight, a, c, b, d, 1)

    def stairs(self, x0, z0, x1, z1, y0, y1, up_dir, mat_tread, mat_riser=None, steps=None, side_mat=None):
        """a straight flight. up_dir in 'n','s','e','w' (the direction you
        climb). Builds treads and risers; the height raster gets a ramp."""
        a, b = sorted((x0, x1))
        c, d = sorted((z0, z1))
        rise = y1 - y0
        n = steps or max(2, int(round(abs(rise) / 0.18)))
        h = rise / n
        mat_riser = mat_riser or mat_tread
        along_x = up_dir in ('e', 'w')
        length = (b - a) if along_x else (d - c)
        g = length / n
        for i in range(n):
            yt = y0 + h * (i + 1)
            yb = y0 + h * i
            if up_dir == 'e':
                s0, s1 = a + g * i, a + g * (i + 1)
                self.hquad(s0, c, s1, d, yt, mat_tread, up=True, tier='module')
                self.vquad(s0, d, s0, c, yb, yt, mat_riser, (-1, 0), tier='module')
            elif up_dir == 'w':
                s1, s0 = b - g * i, b - g * (i + 1)
                self.hquad(s0, c, s1, d, yt, mat_tread, up=True, tier='module')
                self.vquad(s1, c, s1, d, yb, yt, mat_riser, (1, 0), tier='module')
            elif up_dir == 's':
                s0, s1 = c + g * i, c + g * (i + 1)
                self.hquad(a, s0, b, s1, yt, mat_tread, up=True, tier='module')
                self.vquad(b, s0, a, s0, yb, yt, mat_riser, (0, -1), tier='module')
            else:  # 'n'
                s1, s0 = d - g * i, d - g * (i + 1)
                self.hquad(a, s0, b, s1, yt, mat_tread, up=True, tier='module')
                self.vquad(a, s1, b, s1, yb, yt, mat_riser, (0, 1), tier='module')
        # walking: a ramp from the bottom edge to the top edge
        if up_dir in ('e', 'w'):
            lo, hi = (y0, y1) if up_dir == 'e' else (y1, y0)
            self.height_ramp(a, c, b, d, lo, hi, 'x')
        else:
            lo, hi = (y0, y1) if up_dir == 's' else (y1, y0)
            self.height_ramp(a, c, b, d, lo, hi, 'z')

    def module(self, name, pos, yaw=0.0, footprint=None, params=None, flags=SOLID, sight=False, tier='module'):
        """a procedural Blender module (see tools/blender/modules.py), baked
        into the chunk atlas. footprint (w, d) in metres (local x, z) is
        rasterised as an oriented rectangle."""
        rec = {'name': name, 'pos': [_r(c) for c in pos], 'yaw': _r(yaw), 'params': params or {}, 'tier': tier}
        self.modules.append(rec)
        if footprint:
            self._footprint(pos, yaw, footprint, flags, sight)
        return rec

    def prop(self, model, pos, yaw=0.0, scale=1.0, static=True, footprint=None, flags=SOLID, sight=False, **extra):
        """a library model (Poly Haven etc., see public/props/props.json).
        Static props are bake occluders. footprint (w, d) for collision."""
        rec = {'model': model, 'pos': [_r(c) for c in pos], 'yaw': _r(yaw), 'scale': _r(scale), 'static': static, **extra}
        self.props.append(rec)
        if footprint:
            self._footprint(pos, yaw, footprint, flags, sight)
        return rec

    def _footprint(self, pos, yaw, fp, flags, sight):
        w, d = fp
        cy, sy = math.cos(yaw), math.sin(yaw)
        # local +x = (cos, -sin), local +z = (sin, cos) for a three.js yaw about +y
        pts = []
        for (u, v) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            pts.append((pos[0] + u * cy + v * sy, pos[2] - u * sy + v * cy))
        if flags:
            self._paint_poly(self.move, pts, flags)
        if sight:
            self._paint_poly(self.sight, pts, 1)

    def light(self, kind, pos, size=(1.2, 1.2), state='on', circuit='main', power=None, color=None,
              yaw=0.0, dir=None, angle=None, fixture=None, **extra):
        """a light fixture. pos is the emitting surface centre. size (w, d)
        for rects (local x, z), diameter for disks. dir: spot direction.
        fixture: the visible model kind the game draws (default from kind)"""
        k = LIGHT_KINDS[kind]
        rec = {
            'id': len(self.lights),
            'kind': kind,
            'pos': [_r(c) for c in pos],
            'size': [_r(s) for s in size] if isinstance(size, (list, tuple)) else _r(size),
            'state': state,
            'circuit': circuit,
            'power': _r(power if power is not None else k['power'], 2),
            'color': [_r(c, 3) for c in (color or k['color'])],
            'yaw': _r(yaw),
            'fixture': fixture or kind,
            **extra,
        }
        if dir is not None:
            rec['dir'] = [_r(c, 3) for c in dir]
        if angle is not None:
            rec['angle'] = _r(angle)
        self.lights.append(rec)
        return rec

    def feature(self, type, **kw):
        rec = {'type': type}
        for k, v in kw.items():
            if isinstance(v, tuple):
                v = list(v)
            if isinstance(v, list):
                v = [_r(c) if isinstance(c, float) else c for c in v]
            elif isinstance(v, float):
                v = _r(v)
            rec[k] = v
        self.features.append(rec)
        return rec

    def sound(self, id, pos, kind='loop', **kw):
        rec = {'id': id, 'pos': [_r(c) for c in pos], 'kind': kind, **kw}
        self.sounds.append(rec)
        return rec

    # ------------------------------------------------------------------ queries
    def free(self, x, z, r=0.3):
        """is a circle of radius r around (x, z) clear of SOLID?"""
        c0, r0, c1, r1 = self._rect_px(x - r, z - r, x + r, z + r)
        for rr in range(r0, r1):
            for cc in range(c0, c1):
                if self.wrap:
                    v = self.move[rr % self.nz, cc % self.nx]
                elif 0 <= rr < self.nz and 0 <= cc < self.nx:
                    v = self.move[rr, cc]
                else:
                    return False
                if v & SOLID:
                    return False
        return True

    # ------------------------------------------------------------------ export
    def _b64(self, arr):
        return base64.b64encode(zlib.compress(np.ascontiguousarray(arr).tobytes(), 9)).decode('ascii')

    def chunk_of(self, x, z):
        return (min(self.ncx - 1, max(0, int(x // self.chunk))), min(self.ncz - 1, max(0, int(z // self.chunk))))

    def _ledges(self):
        """a floor height jump of more than 0.4 m between neighbouring pixels
        is a ledge: mark the higher side solid (no climbing up, no stepping
        off) unless it is already a pit edge"""
        h = self.height.astype(np.int32)
        for axis in (0, 1):
            d = np.diff(h, axis=axis)
            jump = np.abs(d) > 40
            if self.wrap:
                dw = h.take([0], axis=axis) - h.take([-1], axis=axis)
                jw = np.abs(dw) > 40
            if axis == 0:
                hi_first = jump & (d < 0)      # row r higher than row r+1
                hi_second = jump & (d > 0)
                self.move[:-1][hi_first] |= SOLID
                self.move[1:][hi_second] |= SOLID
            else:
                hi_first = jump & (d < 0)
                hi_second = jump & (d > 0)
                self.move[:, :-1][hi_first] |= SOLID
                self.move[:, 1:][hi_second] |= SOLID

    def export(self, extra=None):
        self._ledges()
        src_dir = os.path.join(OUT_SRC, self.name)
        pub_dir = os.path.join(OUT_PUB, self.name)
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(pub_dir, exist_ok=True)
        # which chunk owns each quad (by its centre)
        for q in self.quads:
            cxm = sum(p[0] for p in q['p']) / 4
            czm = sum(p[2] for p in q['p']) / 4
            # nudge by the normal so wall faces on a chunk line go to the side they face
            cxm += q['n'][0] * 1e-3
            czm += q['n'][2] * 1e-3
            if self.wrap:
                # a face just past the seam belongs to the chunk on the other
                # side: move it there (the bake and the runtime place each
                # chunk's geometry around the chunk's own position)
                kx, kz = math.floor(cxm / self.W), math.floor(czm / self.D)
                if kx or kz:
                    q['p'] = [[_r(p[0] - kx * self.W), p[1], _r(p[2] - kz * self.D)] for p in q['p']]
                cxm -= kx * self.W
                czm -= kz * self.D
            q['c'] = list(self.chunk_of(cxm, czm))
        for m in self.modules:
            m['c'] = list(self.chunk_of(m['pos'][0] % self.W if self.wrap else m['pos'][0],
                                        m['pos'][2] % self.D if self.wrap else m['pos'][2]))
        chunks = []
        for cz in range(self.ncz):
            for cx in range(self.ncx):
                nq = sum(1 for q in self.quads if q['c'] == [cx, cz])
                nm = sum(1 for m in self.modules if m['c'] == [cx, cz])
                if nq or nm:
                    chunks.append({'cx': cx, 'cz': cz, 'quads': nq, 'modules': nm})
        src = {
            'zone': self.name, 'kind': self.kind, 'wrap': self.wrap,
            'size': [self.W, self.D], 'px': self.px, 'chunk': self.chunk, 'nChunk': [self.ncx, self.ncz],
            'ceil': self.ceil, 'seed': self.seed, 'samples': self.samples,
            'surfaces': self.surfaces, 'tiers': TIERS,
            'quads': self.quads, 'modules': self.modules, 'props': self.props,
            'lights': self.lights, 'chunks': chunks,
        }
        if self.occluders:
            src['occluders'] = self.occluders
        with open(os.path.join(src_dir, 'src.json'), 'w') as f:
            json.dump(src, f, separators=(',', ':'))
        runtime = {
            'zone': self.name, 'kind': self.kind, 'wrap': self.wrap,
            'size': [self.W, self.D], 'px': self.px, 'chunk': self.chunk, 'nChunk': [self.ncx, self.ncz],
            'ceil': self.ceil,
            'surfaces': self.surfaces,
            'lights': self.lights,
            'props': self.props,
            'features': self.features,
            'sounds': self.sounds,
            'chunks': [{'cx': c['cx'], 'cz': c['cz']} for c in chunks],
            'meta': self.meta,
        }
        if extra:
            runtime.update(extra)
        # keep the lightmap section of the last encode: the chunk models and
        # their lightmaps both come from the last bake and still go together
        # (re-bake and re-encode after changing geometry)
        zpath = os.path.join(pub_dir, 'zone.json')
        if 'lm' not in runtime and os.path.exists(zpath):
            try:
                old_lm = json.load(open(zpath)).get('lm')
            except (OSError, ValueError):
                old_lm = None
            if old_lm and all(os.path.exists(os.path.join(pub_dir, c['file'])) for c in old_lm.get('chunks', {}).values()):
                runtime['lm'] = old_lm
                print(f'[zonekit] {self.name}: kept the lightmaps of the last encode')
        with open(zpath, 'w') as f:
            json.dump(runtime, f, separators=(',', ':'))
        rasters = {
            'w': self.nx, 'h': self.nz, 'px': self.px, 'enc': 'deflate-b64',
            'move': self._b64(self.move),
            'sight': self._b64(self.sight),
            'height': self._b64(self.height.astype('<i2')),
        }
        with open(os.path.join(pub_dir, 'rasters.json'), 'w') as f:
            json.dump(rasters, f, separators=(',', ':'))
        self._preview(os.path.join(src_dir, 'map.png'))
        print(f'[zonekit] {self.name}: {len(self.quads)} quads, {len(self.modules)} modules, {len(self.props)} props, '
              f'{len(self.lights)} lights, {len(chunks)} chunks -> {pub_dir}')
        return src

    def _preview(self, path, scale=2):
        try:
            from PIL import Image
        except ImportError:
            return
        img = np.zeros((self.nz, self.nx, 3), np.uint8)
        img[:] = (40, 38, 30)
        img[self.move & SOLID > 0] = (230, 210, 120)
        img[(self.move & SOLID > 0) & (self.sight == 0)] = (150, 140, 90)   # half walls
        img[self.move & NOENTITY > 0] = (220, 60, 60)
        img[self.move & PIT > 0] = (10, 10, 10)
        img[self.move & WATER > 0] = (40, 90, 120)
        hz = self.height != 0
        img[hz & (self.move == 0)] = (90, 70, 110)
        for L in self.lights:
            c, r = int(L['pos'][0] / self.px), int(L['pos'][2] / self.px)
            if 0 <= r < self.nz and 0 <= c < self.nx:
                img[max(0, r - 1):r + 2, max(0, c - 1):c + 2] = (255, 255, 255) if L['state'] in BAKED_STATES else (90, 90, 90)
        for f in self.features:
            if 'pos' in f and isinstance(f['pos'], list) and len(f['pos']) >= 2:
                x, z = f['pos'][0], f['pos'][-1]
                c, r = int(x / self.px), int(z / self.px)
                if 0 <= r < self.nz and 0 <= c < self.nx:
                    img[max(0, r - 2):r + 3, max(0, c - 2):c + 3] = (60, 200, 255)
        Image.fromarray(img).resize((self.nx * scale, self.nz * scale), Image.NEAREST).save(path)
