"""
Build "the Tall One" (main Backrooms entity): geometry, rig, skin weights,
animations, glTF export.  Re-runnable, fully procedural and deterministic.

  blender -b -P tools/blender/entity/build_tall_one.py -- [--out path.glb] [--save-blend path.blend]
                                                          [--no-anim] [--no-export] [--no-qa]

Conventions: metres, Z up, the creature faces Blender -Y (glTF +Z), origin on the floor
between the feet. Its left side is +X.  Bone names use _L / _R suffixes (no dots, so the
names survive three.js PropertyBinding sanitising).

Body: every limb/torso is a bundle of thin twisted tubes ("strands") generated around
guide curves that follow the skeleton.  Because each strand is generated along a known
chain of bones, skin weights are computed analytically from the arc-length position
along that chain (smooth blends across joints) instead of bone-heat weighting.

Animations: posed by a small procedural pose solver (FK with rotations given about
armature axes, "aim" constraints for dangling arms, analytic 2-bone IK for the legs
so planted feet never slide, optional 2-bone IK for the arms (hands placed on the knees
or planted on the floor in sleep / wake), an iterative floor-contact fix for the fingers)
and keyed on every frame, so loops close exactly.
"""
import bpy
import math
import os
import sys
import time

import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


OUT = arg('--out', os.path.join(ROOT, 'public', 'models', 'entity', 'tall_one.glb'))
SAVE_BLEND = arg('--save-blend', None)
DO_ANIM = not arg('--no-anim', False)
DO_EXPORT = not arg('--no-export', False)
DO_QA = not arg('--no-qa', False)
FPS = 24
SIDES = (('L', 1.0), ('R', -1.0))


def log(*a):
    print('[tall_one %6.1fs]' % (time.time() - T_START), *a, flush=True)


# =============================================================================
# small math helpers
# =============================================================================
def V3(x, y, z):
    return np.array((x, y, z), dtype=float)


def sstep(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smoother(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (6.0 * t - 15.0) + 10.0)


def nz(x, seed, freq=1.0):
    """smooth 1D noise in ~[-1, 1] (Perlin via mathutils)"""
    return noise.noise(Vector((x * freq + 0.37, seed * 3.731 + 0.11, seed * 1.913 + 0.53)))


def nzv(p, seed):
    """smooth 3D vector noise.  Built from three scalar noise.noise() lookups because
    mathutils.noise.noise_vector() is not reproducible between Blender runs (4.5)."""
    q = Vector((p[0] + seed * 7.13, p[1] - seed * 3.71, p[2] + seed * 1.37))
    return np.array((noise.noise(q), noise.noise(q + Vector((19.31, 7.17, -3.91))),
                     noise.noise(q + Vector((-5.73, 23.29, 11.13)))))


# =============================================================================
# skeleton (rest / bind pose, standing straight, 2.90 m)
# =============================================================================
SKEL = []   # (name, parent, head, tail, x-axis hint)


def bone(name, parent, head, tail, xhint=(1.0, 0.0, 0.0)):
    SKEL.append((name, parent, Vector(head), Vector(tail), Vector(xhint)))


bone('root', None, (0, 0, 0), (0, 0, 0.25))
bone('hips', 'root', (0, 0.03, 1.56), (0, 0.03, 1.70))
bone('spine1', 'hips', (0, 0.03, 1.70), (0, 0.04, 1.94))
bone('spine2', 'spine1', (0, 0.04, 1.94), (0, 0.03, 2.18))
bone('spine3', 'spine2', (0, 0.03, 2.18), (0, 0.0, 2.44))
bone('neck', 'spine3', (0, 0.0, 2.44), (0, -0.035, 2.655))
bone('head', 'neck', (0, -0.035, 2.655), (0, -0.05, 2.88))
bone('knotA', 'head', (0.03, -0.08, 2.74), (0.03, -0.08, 2.84))
bone('knotB', 'head', (-0.03, -0.02, 2.75), (-0.03, -0.02, 2.85))
FING = {}
for side, s in SIDES:
    bone(f'shoulder_{side}', 'spine3', (s * 0.03, 0.0, 2.41), (s * 0.22, 0.02, 2.46))
    bone(f'upper_arm_{side}', f'shoulder_{side}', (s * 0.22, 0.02, 2.46), (s * 0.29, 0.05, 1.48))
    bone(f'forearm_{side}', f'upper_arm_{side}', (s * 0.29, 0.05, 1.48), (s * 0.34, 0.0, 0.56))
    bone(f'hand_{side}', f'forearm_{side}', (s * 0.34, 0.0, 0.56), (s * 0.355, -0.005, 0.42), (0, -1, 0))
    # two grouped finger chains: A = index+middle (front), B = ring+little (back)
    FING[('A', side)] = [(s * 0.355, -0.024, 0.42), (s * 0.358, -0.030, 0.29), (s * 0.36, -0.035, 0.17), (s * 0.36, -0.040, 0.04)]
    FING[('B', side)] = [(s * 0.355, 0.023, 0.42), (s * 0.358, 0.027, 0.30), (s * 0.36, 0.031, 0.19), (s * 0.36, 0.035, 0.075)]
    for g in 'AB':
        pts = FING[(g, side)]
        par = f'hand_{side}'
        for k in range(3):
            bone(f'finger{g}{k + 1}_{side}', par, pts[k], pts[k + 1], (0, -1, 0))
            par = f'finger{g}{k + 1}_{side}'
    bone(f'thigh_{side}', 'hips', (s * 0.085, 0.03, 1.56), (s * 0.105, -0.01, 0.84))
    bone(f'shin_{side}', f'thigh_{side}', (s * 0.105, -0.01, 0.84), (s * 0.115, 0.05, 0.085))
    bone(f'foot_{side}', f'shin_{side}', (s * 0.115, 0.05, 0.085), (s * 0.125, -0.12, 0.022))
    bone(f'toe_{side}', f'foot_{side}', (s * 0.125, -0.12, 0.022), (s * 0.135, -0.31, 0.012))

KNOT_C = np.array((0.0, -0.055, 2.78))      # head knot centre (rest)
BONE_NAMES = [b[0] for b in SKEL]
BONE_INDEX = {n: i for i, n in enumerate(BONE_NAMES)}
PARENT = {b[0]: b[1] for b in SKEL}
HEADPOS = {b[0]: np.array(b[2]) for b in SKEL}
TAILPOS = {b[0]: np.array(b[3]) for b in SKEL}
NB = len(BONE_NAMES)


def J(name):
    return HEADPOS[name]


def JT(name):
    return TAILPOS[name]


# =============================================================================
# strand geometry
# =============================================================================
VERTS, FACES, VWEIGHTS, VCOLS = [], [], [], []
STATS = {'strands': 0, 'group': 'misc', 'tris': {}}
COL_OUTER = np.array((0.025, 0.021, 0.019))
COL_CREVICE = np.array((0.058, 0.026, 0.018))


def catmull_rom(points, step=0.004):
    """centripetal Catmull-Rom through points -> (pos[n,3], seg[n], t[n])"""
    pts = [np.asarray(p, dtype=float) for p in points]
    n = len(pts)
    ext = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    P, S, T = [], [], []
    for i in range(n - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]

        def tj(ti, a, b):
            return ti + max(np.linalg.norm(b - a), 1e-5) ** 0.5
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        L = np.linalg.norm(p2 - p1)
        m = max(3, int(math.ceil(L / step)))
        last = (i == n - 2)
        ts = np.linspace(t1, t2, m + (1 if last else 0), endpoint=last)[:, None]
        A1 = (t1 - ts) / (t1 - t0) * p0 + (ts - t0) / (t1 - t0) * p1
        A2 = (t2 - ts) / (t2 - t1) * p1 + (ts - t1) / (t2 - t1) * p2
        A3 = (t3 - ts) / (t3 - t2) * p2 + (ts - t2) / (t3 - t2) * p3
        B1 = (t2 - ts) / (t2 - t0) * A1 + (ts - t0) / (t2 - t0) * A2
        B2 = (t3 - ts) / (t3 - t1) * A2 + (ts - t1) / (t3 - t1) * A3
        C = (t2 - ts) / (t2 - t1) * B1 + (ts - t1) / (t2 - t1) * B2
        P.append(C)
        S.append(np.full(len(ts), i))
        T.append(((ts - t1) / (t2 - t1))[:, 0])
    return np.concatenate(P), np.concatenate(S), np.concatenate(T)


def transport_frames(P, ref=(1.0, 0.0, 0.0)):
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    ref = np.asarray(ref, dtype=float)
    if abs(np.dot(ref, T[0])) > 0.9:
        ref = np.array((0.0, 1.0, 0.0)) if abs(T[0][1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    N = np.zeros_like(P)
    v = ref - T[0] * np.dot(ref, T[0])
    N[0] = v / np.linalg.norm(v)
    for i in range(1, len(P)):
        v = N[i - 1] - T[i] * np.dot(N[i - 1], T[i])
        ln = np.linalg.norm(v)
        N[i] = v / ln if ln > 1e-9 else N[i - 1]
    B = np.cross(T, N)
    return T, N, B


def emit_tube(S, th, W, cdir, crev_amt, K=5, maxseg=0.055, dense=None, cvar=1.0, seed=0, maxang=20.0):
    """Sweep a K-sided tube along fine polyline S (n,3) with radius th (n,).
    W: (n, NB) bone weights, cdir: (n,3) unit direction to the bundle centre (crevice side),
    crev_amt: (n,) 0..1 how much crevice tint applies.  dense: (n,) bool, finer sampling."""
    n = len(S)
    Tn = np.gradient(S, axis=0)
    Tn /= np.maximum(np.linalg.norm(Tn, axis=1, keepdims=True), 1e-9)
    keep = [0]
    acc = 0.0
    for i in range(1, n):
        acc += float(np.linalg.norm(S[i] - S[i - 1]))
        j = keep[-1]
        ms = maxseg if dense is None or not dense[i] else min(maxseg, 0.038)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(Tn[i], Tn[j]))))))
        dth = abs(th[i] - th[j]) / max(th[j], 1e-4)
        if acc >= ms or ang > maxang or dth > 0.45 or i == n - 1:
            keep.append(i)
            acc = 0.0
    if keep[-1] != n - 1:
        keep.append(n - 1)
    idx = np.array(keep)
    P = S[idx]
    R = th[idx]
    T, N, B = transport_frames(P)
    base = len(VERTS)
    ang = np.linspace(0, 2 * math.pi, K, endpoint=False) + (seed % 7) * 0.3
    ca, sa = np.cos(ang), np.sin(ang)
    ring_start = []
    for r, i in enumerate(idx):
        ring_start.append(len(VERTS))
        tint = 1.0 + 0.18 * nz(i * 0.004 * 3.0, seed + 5)
        for k in range(K):
            nrm = ca[k] * N[r] + sa[k] * B[r]
            VERTS.append(P[r] + R[r] * nrm)
            VWEIGHTS.append(W[i])
            crev = max(0.0, float(np.dot(nrm, cdir[i]))) ** 1.5 * crev_amt[i]
            c = COL_OUTER * cvar * tint
            c = c + (COL_CREVICE - c) * min(1.0, 0.85 * crev)
            VCOLS.append(c)
    # quads
    for r in range(len(idx) - 1):
        a, b = ring_start[r], ring_start[r + 1]
        for k in range(K):
            k1 = (k + 1) % K
            FACES.append((a + k, a + k1, b + k1, b + k))
    # end caps (cone tips)
    for end in (0, 1):
        r = 0 if end == 0 else len(idx) - 1
        i = idx[r]
        tip = P[r] + (-1 if end == 0 else 1) * T[r] * max(R[r] * 1.2, 0.002)
        ti = len(VERTS)
        VERTS.append(tip)
        VWEIGHTS.append(W[i])
        VCOLS.append(COL_OUTER * cvar)
        a = ring_start[r]
        for k in range(K):
            k1 = (k + 1) % K
            if end == 0:
                FACES.append((ti, a + k1, a + k))
            else:
                FACES.append((ti, a + k, a + k1))
    STATS['strands'] += 1
    g = STATS['group']
    STATS['tris'][g] = STATS['tris'].get(g, 0) + 2 * K * (len(idx) - 1) + 2 * K
    return len(VERTS) - base


def chain_weights(u, seg, knots_bone, U, bw):
    """bone weights along a guide: segment i belongs to knots_bone[i]; blends across
    joint k (knot k, at arc length U[k]) with half-width bw[k]."""
    n = len(u)
    nseg = len(knots_bone) - 1
    alpha = np.zeros((nseg + 1, n))
    alpha[0] = 1.0
    for k in range(1, nseg):
        alpha[k] = sstep(-bw[k], bw[k], u - U[k])
    W = np.zeros((n, NB))
    for i in range(nseg):
        wi = alpha[i] * (1.0 - alpha[i + 1]) if i + 1 < nseg else alpha[i]
        W[:, BONE_INDEX[knots_bone[i]]] += wi
    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-9)
    return W


def strand(knots, seed, K=5, thick=0.012, rho=0.8, theta0=0.0, twist=1.5, bulges=(),
           taper=(0.05, 0.07), tip=0.18, wob=0.0035, ellipse=(1.0, 1.0), maxseg=0.07,
           cvar=1.0, wextra=None, side=None, maxang=20.0):
    """knots: list of (pos, R, bone[, blend half-width[, thickness mult]]).  `bone` is the
    bone of the segment that STARTS at this knot.  R = radius of the bundle around the
    guide at that knot (the strand is offset by R*rho and twists around the guide)."""
    pos = [np.asarray(k[0], dtype=float) for k in knots]
    Rk = np.array([k[1] for k in knots], dtype=float)
    kb = [k[2] if (k[2] in BONE_INDEX or side is None) else f'{k[2]}_{side}' for k in knots]
    bw = [k[3] if len(k) > 3 and k[3] is not None else 0.06 for k in knots]
    tk = np.array([k[4] if len(k) > 4 else 1.0 for k in knots], dtype=float)
    G, seg, tt = catmull_rom(pos)
    n = len(G)
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=1))])
    L = u[-1]
    U = [0.0] + [float(u[np.argmax(seg >= k)]) for k in range(1, len(pos) - 1)] + [L]
    sm = smoother(tt)
    Ru = Rk[seg] + (Rk[np.minimum(seg + 1, len(pos) - 1)] - Rk[seg]) * sm
    tku = tk[seg] + (tk[np.minimum(seg + 1, len(pos) - 1)] - tk[seg]) * sm
    Tg, N, B = transport_frames(G)
    # twist + bulges (strands splitting away from the bundle and re-joining)
    theta = theta0 + 2 * math.pi * twist * u + np.array([0.6 * nz(x, seed, 1.3) for x in u])
    rr = np.full(n, rho, dtype=float)
    for (kc, w, amp) in bulges:
        k0 = min(int(kc), len(U) - 2)
        uc = U[k0] + (kc - k0) * (U[k0 + 1] - U[k0])      # bulge centre given as fractional knot index
        x = np.clip((u - uc) / w, -1.0, 1.0)
        rr += amp * np.cos(x * math.pi / 2) ** 2
    rr += 0.18 * np.array([nz(x, seed + 3, 2.1) for x in u])
    off = (np.cos(theta) * ellipse[0])[:, None] * N + (np.sin(theta) * ellipse[1])[:, None] * B
    S = G + (Ru * np.maximum(rr, 0.0))[:, None] * off
    if wob > 0:
        S = S + wob * np.array([nzv(p * 2.3, seed) for p in G])
    th = thick * tku * (1.0 + 0.22 * np.array([nz(x, seed + 11, 3.0) for x in u]))
    th *= tip + (1.0 - tip) * sstep(0.0, taper[0], u) * sstep(0.0, taper[1], L - u)
    W = chain_weights(u, seg, kb, U, bw)
    if wextra is not None:
        W = wextra(W, u, S)
    cd = G - S
    cl = np.linalg.norm(cd, axis=1, keepdims=True)
    cdir = cd / np.maximum(cl, 1e-6)
    crev_amt = np.clip(cl[:, 0] / 0.012, 0.0, 1.0)
    dense = np.zeros(n, dtype=bool)
    for k in range(1, len(pos) - 1):
        if kb[k - 1] != kb[k]:
            dense |= np.abs(u - U[k]) < bw[k]
    emit_tube(S, th, W, cdir, crev_amt, K=K, maxseg=maxseg, dense=dense, cvar=cvar, seed=seed, maxang=maxang)
    return S


def onehot(*pairs):
    w = np.zeros(NB)
    for name, v in pairs:
        w[BONE_INDEX[name]] += v
    return w / w.sum()


def free_strand(S, th, W, center, K=5, maxseg=0.03, cvar=1.0, seed=0, maxang=26.0):
    """tube along an explicit fine path S (used for the head knot / tendrils)"""
    n = len(S)
    cd = np.asarray(center)[None, :] - S
    cdir = cd / np.maximum(np.linalg.norm(cd, axis=1, keepdims=True), 1e-6)
    emit_tube(S, th, W, cdir, np.full(n, 0.8), K=K, maxseg=maxseg, cvar=cvar, seed=seed, maxang=maxang)


def resample_path(points, step=0.004):
    G, _, _ = catmull_rom(points, step)
    return G


# -----------------------------------------------------------------------------
def build_body():
    rng = np.random.default_rng(20261212)

    def rnd(a, b):
        return float(rng.uniform(a, b))

    # ---------------- legs: thick core strand + 4 twisted outer strands per leg
    for side, s in SIDES:
        STATS['group'] = 'legs'
        sgn = 1 if s > 0 else -1
        hipj, knee, ankle = J(f'thigh_{side}'), J(f'shin_{side}'), J(f'foot_{side}')
        thigh_mid = hipj + (knee - hipj) * 0.45 + V3(s * 0.006, -0.014, 0)
        shin_mid = knee + (ankle - knee) * 0.45 + V3(0, 0.012, 0)
        toes = [(V3(s * 0.100, -0.125, 0.026), V3(s * 0.076, -0.318, 0.012)),
                (V3(s * 0.128, -0.130, 0.026), V3(s * 0.140, -0.350, 0.012)),
                (V3(s * 0.155, -0.122, 0.026), V3(s * 0.197, -0.302, 0.012))]

        def leg_knots(top, toe=None, end=None):
            k = [(top, 0.018, 'spine1', 0.05, 0.85),
                 (V3(s * 0.05, 0.035, 1.67), 0.028, 'hips', 0.06, 1.0),
                 (hipj, 0.034, 'thigh', 0.09, 1.08),
                 (thigh_mid, 0.040, 'thigh', None, 1.0),
                 (knee, 0.022, 'shin', 0.07, 1.22),          # knobbly knee
                 (shin_mid, 0.027, 'shin', None, 0.92)]
            if toe is not None:
                tb, tt_ = toe
                k += [(ankle + V3(0, 0, 0.004), 0.011, 'foot', 0.04, 0.8),
                      (tb, 0.004, 'toe', 0.035, 0.7),
                      (tb + (tt_ - tb) * 0.5 + V3(0, 0, 0.01), 0.002, 'toe', None, 0.5),
                      (tt_, 0.0, 'toe', None, 0.3)]
            else:
                k += end
            return k
        strand(leg_knots(V3(s * 0.02, 0.04, 1.86), toes[1]), 100 + (0 if s > 0 else 500), K=5, thick=0.0165,
               rho=0.0, wob=0.002, taper=(0.06, 0.05), tip=0.35, side=side, maxseg=0.07)
        outs = [('toe', toes[0]), ('heel', None), ('toe', toes[2]), ('ankle', None)]
        for i, (kind, toe) in enumerate(outs):
            sd = 110 + i * 17 + (0 if s > 0 else 500)
            th0 = 2 * math.pi * i / 4 + rnd(-0.3, 0.3)
            top = V3(s * rnd(0.0, 0.045), rnd(0.0, 0.08), rnd(1.82, 1.98))
            bul = []
            if rng.uniform() < 0.8:
                bul.append((rnd(2.5, 3.5), rnd(0.10, 0.16), rnd(0.9, 1.6)))     # thigh split
            if rng.uniform() < 0.6:
                bul.append((rnd(4.5, 5.4), rnd(0.08, 0.13), rnd(0.8, 1.4)))     # shin split
            if kind == 'toe':
                k = leg_knots(top, toe)
            elif kind == 'heel':
                k = leg_knots(top, end=[(ankle + V3(0, 0.012, 0.0), 0.012, 'foot', 0.04, 0.9),
                                        (ankle + V3(0, 0.06, -0.062), 0.0, 'foot', None, 0.55)])
            else:
                k = leg_knots(top, end=[(ankle + V3(s * 0.004, 0.0, 0.035), 0.01, 'shin', None, 0.7)])
            strand(k, sd, K=5, thick=rnd(0.0115, 0.0135), rho=rnd(0.85, 1.05), theta0=th0,
                   twist=rnd(1.2, 1.6) * sgn, bulges=bul, taper=(0.06, 0.05), tip=0.3, side=side)
        # (no wrap around the knee: it reads as a bright ring when the knee folds in the run)

    # ---------------- arms: core + 3 outer strands (torso -> hand), 1 short strand (torso -> forearm)
    for side, s in SIDES:
        STATS['group'] = 'arms'
        sgn = 1 if s > 0 else -1
        shj, elbow, wrist = JT(f'shoulder_{side}'), J(f'forearm_{side}'), J(f'hand_{side}')
        ua_mid = shj + (elbow - shj) * 0.5 + V3(s * 0.006, 0.01, 0)
        fa_mid = elbow + (wrist - elbow) * 0.5 + V3(0, -0.008, 0)
        hand_end = J(f'hand_{side}') + (JT(f'hand_{side}') - J(f'hand_{side}')) * 0.6

        def arm_knots(start, short=False):
            k = [(start, 0.018, 'spine2', 0.06, 0.85),
                 (V3(s * 0.075, start[1] * 0.5, 2.27), 0.022, 'spine3', 0.06, 0.95),
                 (V3(s * 0.15, 0.012, 2.42), 0.026, 'shoulder', 0.05, 1.05),
                 (shj + V3(s * 0.012, 0, -0.012), 0.028, 'upper_arm', 0.07, 1.1),
                 (ua_mid, 0.029, 'upper_arm', None, 1.0),
                 (elbow, 0.019, 'forearm', 0.07, 1.22)]
            if short:
                k += [(elbow + (wrist - elbow) * rnd(0.35, 0.55), 0.02, 'forearm', None, 0.6)]
            else:
                k += [(fa_mid, 0.024, 'forearm', None, 0.95),
                      (wrist, 0.011, 'hand', 0.05, 0.85),
                      (hand_end, 0.005, 'hand', None, 0.6)]
            return k
        strand(arm_knots(V3(s * 0.04, 0.03, 2.02)), 300 + (0 if s > 0 else 500), K=5, thick=0.0125, rho=0.0,
               wob=0.0015, taper=(0.06, 0.06), tip=0.35, side=side, maxseg=0.07)
        starts = [V3(s * 0.035, -0.075, 1.98), V3(s * 0.07, 0.10, 2.00), V3(s * 0.04, -0.02, 1.90), V3(s * 0.06, 0.09, 2.10)]
        for i in range(3):
            sd = 310 + i * 13 + (0 if s > 0 else 500)
            th0 = 2 * math.pi * i / 3.0 + rnd(-0.3, 0.3)
            bul = []
            if rng.uniform() < 0.75:
                bul.append((rnd(3.6, 4.4), rnd(0.10, 0.16), rnd(0.9, 1.6)))
            if i < 3 and rng.uniform() < 0.55:
                bul.append((rnd(5.5, 6.4), rnd(0.08, 0.13), rnd(0.8, 1.4)))
            strand(arm_knots(starts[i], short=(i == 3)), sd, K=5, thick=rnd(0.0092, 0.0108), rho=rnd(0.85, 1.05),
                   theta0=th0, twist=rnd(1.3, 1.8) * sgn, bulges=bul, taper=(0.06, 0.06), tip=0.3, side=side)
        # deltoid: a thick strand over the shoulder cap gives the shoulder some mass
        strand([(V3(s * 0.07, -0.04, 2.33), 0.0, 'spine3', 0.05, 0.7), (V3(s * 0.15, -0.025, 2.45), 0.0, 'shoulder', 0.05, 1.0),
                 (shj + V3(s * 0.03, -0.01, 0.005), 0.0, 'upper_arm', 0.07, 1.1), (shj + V3(s * 0.045, 0.02, -0.16), 0.0, 'upper_arm', None, 0.9),
                 (shj + V3(s * 0.05, 0.035, -0.34), 0.0, 'upper_arm', None, 0.5)],
               360 + (0 if s > 0 else 500), K=5, thick=0.0175, rho=0.0, wob=0.002, taper=(0.06, 0.12), tip=0.3, side=side)
        strand([(V3(s * 0.05, 0.07, 2.30), 0.0, 'spine3', 0.05, 0.7), (V3(s * 0.15, 0.05, 2.44), 0.0, 'shoulder', 0.05, 1.0),
                 (shj + V3(s * 0.025, 0.035, -0.01), 0.0, 'upper_arm', 0.07, 1.0), (shj + V3(s * 0.04, 0.05, -0.22), 0.0, 'upper_arm', None, 0.5)],
               370 + (0 if s > 0 else 500), K=5, thick=0.015, rho=0.0, wob=0.002, taper=(0.06, 0.1), tip=0.3, side=side)
        # trapezius: strands from the neck along the top of the shoulder (fills the neck/shoulder gap)
        strand([(V3(s * 0.01, 0.02, 2.60), 0.0, 'neck', 0.05, 0.6), (V3(s * 0.06, 0.035, 2.50), 0.0, 'spine3', 0.05, 1.0),
                 (V3(s * 0.16, 0.03, 2.47), 0.0, 'shoulder', 0.05, 1.1), (shj + V3(s * 0.04, 0.025, -0.06), 0.0, 'upper_arm', 0.06, 1.0),
                 (shj + V3(s * 0.05, 0.03, -0.26), 0.0, 'upper_arm', None, 0.5)],
               380 + (0 if s > 0 else 500), K=5, thick=0.0145, rho=0.0, wob=0.002, taper=(0.08, 0.1), tip=0.3, side=side)
        strand([(V3(s * 0.03, -0.01, 2.56), 0.0, 'neck', 0.05, 0.6), (V3(s * 0.10, -0.02, 2.47), 0.0, 'spine3', 0.05, 1.0),
                 (V3(s * 0.19, -0.02, 2.45), 0.0, 'shoulder', 0.05, 1.0), (shj + V3(s * 0.03, -0.03, -0.12), 0.0, 'upper_arm', 0.06, 0.6)],
               390 + (0 if s > 0 else 500), K=5, thick=0.012, rho=0.0, wob=0.002, taper=(0.08, 0.1), tip=0.3, side=side)
        STATS['group'] = 'wraps'
        strand([(elbow + V3(0, 0.0, 0.07), 0.029, 'upper_arm', 0.07), (elbow, 0.03, 'forearm', 0.07),
                (elbow + V3(0, -0.005, -0.06), 0.027, 'forearm', 0.07)],
               950 + (0 if s > 0 else 50), K=4, thick=0.0072, rho=1.0, theta0=rnd(0, 6), twist=13.0 * sgn,
               taper=(0.03, 0.03), tip=0.3, maxseg=0.025, wob=0.0015, side=side)

        # ---------------- fingers (4 long + thumb), separate strands rooted in the hand
        STATS['group'] = 'fingers'
        hb = J(f'hand_{side}')
        for g, offs in (('A', (-0.013, 0.012)), ('B', (-0.011, 0.012))):
            pts = [np.array(p) for p in FING[(g, side)]]
            for fi, dy in enumerate(offs):
                sd = 400 + fi * 7 + (0 if g == 'A' else 31) + (0 if s > 0 else 500)
                spread = np.array([0.0, dy * 0.6, 0.0])
                lenf = 1.0 if (g, fi) in (('A', 1), ('B', 0)) else 0.93
                fp = [pts[0] + np.array([0, dy, 0]),
                      pts[1] + np.array([0, dy, 0]) + spread * 0.5,
                      pts[2] + np.array([s * 0.003, dy, 0]) + spread * 1.0,
                      pts[2] + (pts[3] - pts[2]) * lenf + np.array([s * 0.006, dy, 0]) + spread * 1.6]
                k = [(hb + V3(s * 0.002, dy * 0.5, -0.02), 0.006, f'hand_{side}', 0.03, 0.85),
                     (fp[0], 0.005, f'finger{g}1_{side}', 0.025, 1.2),
                     (fp[1], 0.004, f'finger{g}2_{side}', 0.025, 1.12),
                     (fp[2], 0.003, f'finger{g}3_{side}', 0.022, 1.0),
                     (fp[3], 0.0, f'finger{g}3_{side}', None, 0.45)]
                strand(k, sd, K=4, thick=rnd(0.0062, 0.007), rho=0.8, theta0=rnd(0, 6), twist=3.0,
                       taper=(0.03, 0.10), tip=0.25, wob=0.0012, maxseg=0.045)
        sd = 470 + (0 if s > 0 else 500)
        th_pts = [hb + V3(-s * 0.008, -0.012, -0.02), hb + V3(-s * 0.025, -0.035, -0.11),
                  hb + V3(-s * 0.035, -0.06, -0.21), hb + V3(-s * 0.04, -0.075, -0.30)]
        k = [(th_pts[0], 0.005, f'hand_{side}', 0.03, 0.95), (th_pts[1], 0.004, f'hand_{side}', None, 1.1),
             (th_pts[2], 0.003, f'fingerA1_{side}', 0.05, 0.9), (th_pts[3], 0.0, f'fingerA1_{side}', None, 0.45)]
        strand(k, sd, K=4, thick=0.0062, rho=0.8, theta0=0.0, twist=3.0, taper=(0.03, 0.08), tip=0.25,
               wob=0.0012, maxseg=0.045)

    # ---------------- torso: thick spine core into the head knot + spiralling outer strands
    C = KNOT_C
    STATS['group'] = 'torso'
    strand([(V3(0, 0.04, 1.50), 0.0, 'hips', 0.06, 0.8),
            (V3(0, 0.03, 1.70), 0.0, 'spine1', 0.07, 1.0),
            (V3(0, 0.05, 1.93), 0.0, 'spine2', 0.07, 0.9),
            (V3(0, 0.045, 2.17), 0.0, 'spine3', 0.07, 1.05),
            (V3(0, 0.01, 2.41), 0.0, 'neck', 0.06, 0.95),
            (V3(0, -0.03, 2.61), 0.0, 'head', 0.05, 0.85),
            (C + V3(0, 0.0, -0.01), 0.0, 'head', None, 0.8)],
           600, K=5, thick=0.021, rho=0.0, wob=0.002, taper=(0.06, 0.04), tip=0.4, maxseg=0.07)
    for i in range(5):
        sd = 610 + i * 11
        th0 = 2 * math.pi * i / 5.0 + rnd(-0.25, 0.25)
        k = [(V3(rnd(-0.02, 0.02), 0.04, 1.50), 0.035, 'hips', 0.06, 0.9),
             (V3(0, 0.03, 1.70), 0.045, 'spine1', 0.07, 1.0),
             (V3(0, 0.05, 1.92), 0.032, 'spine2', 0.07, 0.95),     # thin waist
             (V3(0, 0.04, 2.16), 0.078, 'spine3', 0.07, 1.1),      # chest
             (V3(0, 0.01, 2.40), 0.05, 'neck', 0.06, 1.0),
             (V3(0, -0.03, 2.61), 0.03, 'head', 0.05, 1.0),
             (C + V3(rnd(-0.04, 0.04), rnd(-0.02, 0.04), -0.02), 0.035, 'head', None, 0.9)]
        bul = [(rnd(2.6, 3.4), rnd(0.10, 0.16), rnd(0.4, 0.9))] if i % 2 == 0 else []
        strand(k, sd, K=5, thick=rnd(0.0135, 0.0165), rho=rnd(0.8, 1.0), theta0=th0, twist=rnd(0.7, 1.0),
               bulges=bul, ellipse=(1.4, 0.85), taper=(0.08, 0.06), tip=0.35)

    # ---------------- head: lumpy knot of coiled strands + stray tendrils
    def knot_w(alpha_a):
        return onehot(('head', 0.45), ('knotA', 0.55 * alpha_a), ('knotB', 0.55 * (1 - alpha_a)))

    STATS['group'] = 'head'
    for i in range(5):
        sd = 800 + i * 19
        r = np.random.default_rng(sd)
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        pts = []
        for j in range(7):
            rad = 0.082 * r.uniform(0.82, 1.18)
            pts.append(C + d * rad * np.array((1.0, 0.92, 1.12)))
            nd = r.normal(size=3)
            nd -= d * np.dot(nd, d)
            nd /= np.linalg.norm(nd)
            ang = r.uniform(1.3, 2.0)
            d = d * math.cos(ang) + nd * math.sin(ang)
        S = resample_path(pts)
        uu = np.linspace(0, 1, len(S))
        th = 0.0175 * r.uniform(0.85, 1.15) * (0.3 + 0.7 * sstep(0, 0.08, uu) * sstep(0, 0.08, 1 - uu))
        th *= 1.0 + 0.25 * np.array([nz(x * 5, sd) for x in uu])
        sb = 1.0 if i % 2 == 0 else -1.0
        W = np.array([knot_w(float(np.clip(0.5 + 0.5 * sb * (0.4 + (p[0] - C[0]) / 0.08), 0, 1))) for p in S])
        free_strand(S, th, W, C, K=5, maxseg=0.045, seed=sd, maxang=34.0)
    tend = [((0.055, -0.065, -0.06), 0.34, 0.0), ((-0.065, -0.03, -0.065), 0.24, 1.0),
            ((0.0, -0.09, -0.04), 0.16, 0.5), ((-0.035, 0.05, -0.075), 0.28, 0.2)]
    for i, (o, ln, aa) in enumerate(tend):
        sd = 880 + i * 7
        r = np.random.default_rng(sd)
        o = np.array(o)
        dvec = o / np.linalg.norm(o)
        pts = [C + o * 0.6, C + o]
        cur = C + o
        for j in range(4):
            dirn = np.array((dvec[0] * 0.5 + r.uniform(-0.25, 0.25), dvec[1] * 0.5 + r.uniform(-0.25, 0.25), -1.0))
            dirn /= np.linalg.norm(dirn)
            cur = cur + dirn * (ln / 4)
            pts.append(cur.copy())
        pts[-1] = pts[-1] + np.array((r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03), 0.04))
        S = resample_path(pts)
        uu = np.linspace(0, 1, len(S))
        th = 0.007 * (0.25 + 0.75 * sstep(0, 0.1, uu) * (1 - 0.8 * uu)) * (1 + 0.2 * np.array([nz(x * 6, sd) for x in uu]))
        W = np.array([knot_w(aa) * (1 - min(1, x * 1.5)) + onehot(('knotA', aa + 0.01), ('knotB', 1.01 - aa)) * min(1, x * 1.5)
                      for x in uu])
        free_strand(S, th, W, C, K=4, maxseg=0.04, seed=sd)


# =============================================================================
# scene, armature, mesh, material
# =============================================================================
def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.unit_settings.system = 'METRIC'

    arm_data = bpy.data.armatures.new('TallOneRig')
    arm = bpy.data.objects.new('TallOne', arm_data)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name, parent, head, tail, xh in SKEL:
        eb = arm_data.edit_bones.new(name)
        eb.head, eb.tail = head, tail
        y = (tail - head).normalized()
        eb.align_roll(xh.cross(y))      # make the local X axis follow the hint
        eb.use_deform = True
        if parent:
            eb.parent = arm_data.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    arm_data.display_type = 'STICK'
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'

    build_body()
    log(f'strands: {STATS["strands"]}, verts: {len(VERTS)}, faces: {len(FACES)}, tris by group: {STATS["tris"]}')

    me = bpy.data.meshes.new('TallOneMesh')
    me.from_pydata([tuple(v) for v in VERTS], [], FACES)
    me.validate(clean_customdata=False)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new('TallOneMesh', me)
    sc.collection.objects.link(ob)
    # outward normals
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ntri = sum(len(p.vertices) - 2 for p in me.polygons)
    log(f'mesh: {len(me.vertices)} verts, {ntri} triangles')

    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    cols = np.ones((len(VCOLS), 4))
    cols[:, :3] = np.array(VCOLS)
    ca.data.foreach_set('color', cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0

    # weights: keep 4 strongest influences
    W = np.array(VWEIGHTS)
    order = np.argsort(-W, axis=1)
    Wk = np.zeros_like(W)
    rows = np.arange(len(W))[:, None]
    Wk[rows, order[:, :4]] = W[rows, order[:, :4]]
    Wk[Wk < 0.01] = 0.0
    Wk /= Wk.sum(axis=1, keepdims=True)
    groups = {name: ob.vertex_groups.new(name=name) for name in BONE_NAMES}
    for bi, name in enumerate(BONE_NAMES):
        idx = np.nonzero(Wk[:, bi])[0]
        g = groups[name]
        for vi in idx:
            g.add([int(vi)], float(Wk[vi, bi]), 'REPLACE')
    ob.parent = arm
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm

    mat = bpy.data.materials.new('TallOneSkin')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    vc = nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name = 'Col'
    vc.location = (-300, 200)
    nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.45
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Specular IOR Level'].default_value = 0.5
    me.materials.append(mat)
    return arm, ob, ntri


# =============================================================================
# pose solver
# =============================================================================
class Rig:
    def __init__(self, arm):
        self.arm = arm
        bones = arm.data.bones
        self.rest = {n: bones[n].matrix_local.copy() for n in BONE_NAMES}
        self.rest_q = {n: self.rest[n].to_quaternion() for n in BONE_NAMES}
        self.rest3 = {n: self.rest[n].to_3x3() for n in BONE_NAMES}
        self.length = {n: bones[n].length for n in BONE_NAMES}
        self.rest_rel = {}
        for n in BONE_NAMES:
            p = PARENT[n]
            self.rest_rel[n] = (self.rest[p].inverted() @ self.rest[n]) if p else self.rest[n].copy()

    def to_local(self, name, q):
        r = self.rest_q[name]
        return r.inverted() @ q @ r


def qarm(e):
    """(pitch, roll, yaw) in degrees about armature X (left), Y (back), Z (up);
    pitch>0 tips an upward bone forward / swings a hanging limb backward,
    roll>0 tips an upward bone toward its left (+X), yaw>0 turns the front toward its left."""
    p, r, y = (math.radians(float(v)) for v in e)
    return Quaternion((0, 0, 1), y) @ Quaternion((0, 1, 0), r) @ Quaternion((1, 0, 0), p)


IDENT = Matrix.Identity(4)
LEG = set()
for _side, _s in SIDES:
    LEG |= {f'thigh_{_side}', f'shin_{_side}', f'foot_{_side}', f'toe_{_side}'}


def new_pose():
    return {'hips_off': V3(0, 0, 0), 'rot': {}, 'aim': {}, 'scale': {}, 'feet': {}, 'pole': {}}


def addrot(p, name, e):
    p['rot'][name] = p['rot'].get(name, V3(0, 0, 0)) + np.asarray(e, dtype=float)


def arm_ik_dirs(rig, side, S, ik, stats):
    """2-bone IK for an arm: shoulder joint S (upper_arm head) -> wrist target ik['wrist'],
    elbow bent toward the world point ik['elbow'] (or the world direction ik['pole']).
    Returns world aim directions for the upper arm and the forearm."""
    L1, L2 = rig.length[f'upper_arm_{side}'], rig.length[f'forearm_{side}']
    W = Vector(ik['wrist'])
    dv = W - S
    d = dv.length
    dmax = (L1 + L2) * 0.999
    clamp = 0.0
    if d > dmax:
        clamp = d - dmax
        d = dmax
    u = dv.normalized()
    pole = Vector(ik['elbow']) - S if 'elbow' in ik else Vector(ik['pole'])
    p = (pole - u * pole.dot(u)).normalized()
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    a = math.acos(max(-1.0, min(1.0, ca)))
    E = S + L1 * (math.cos(a) * u + math.sin(a) * p)
    if stats is not None:
        stats['arm_ik_clamp'] = max(stats.get('arm_ik_clamp', 0.0), clamp)
    return E - S, (S + u * d) - E


def solve(rig, pose, floor_fix=True, stats=None):
    basis, P = {}, {}
    basis['root'] = IDENT.copy()
    P['root'] = rig.rest['root'].copy()
    qh = qarm(pose['rot'].get('hips', (0, 0, 0)))
    Pd = Matrix.Translation(rig.rest['hips'].translation + Vector(pose['hips_off'])) @ (qh @ rig.rest_q['hips']).to_matrix().to_4x4()
    basis['hips'] = rig.rest['hips'].inverted() @ Pd
    P['hips'] = Pd
    arm_ik = pose.get('arm_ik', {})     # optional (sleep / wake): {side: {'wrist', 'pole', 'w'}}
    ik_dir = {}
    for name in BONE_NAMES:
        if name in ('root', 'hips') or name in LEG:
            continue
        par = PARENT[name]
        base = P[par] @ rig.rest_rel[name]
        rel = rig.to_local(name, qarm(pose['rot'].get(name, (0, 0, 0))))
        if name.startswith('upper_arm_') and name[-1] in arm_ik:
            side = name[-1]
            ik = arm_ik[side]
            du, df = arm_ik_dirs(rig, side, base.translation, ik, stats)
            w = float(ik.get('w', 1.0))
            ik_dir[name] = (du, w)
            ik_dir[f'forearm_{side}'] = (df, w)
        if name in ik_dir:
            # IK direction, optionally blended (slerp) with the pose's aim direction by weight w
            R0 = base.to_3x3()
            y0 = R0 @ Vector((0, 1, 0))
            d, w = ik_dir[name]
            tgt = d.normalized()
            if name in pose['aim'] and w < 1.0:
                tgt = Vector(pose['aim'][name]).normalized().slerp(tgt, w)
            q = y0.rotation_difference(tgt)
            M = (R0.inverted() @ q.to_matrix() @ R0) @ rel.to_matrix()
            M = M.to_4x4()
        elif name in pose['aim']:
            R0 = base.to_3x3()
            y0 = R0 @ Vector((0, 1, 0))
            tgt = Vector(pose['aim'][name]).normalized()
            q = y0.rotation_difference(tgt)
            M = (R0.inverted() @ q.to_matrix() @ R0) @ rel.to_matrix()
            M = M.to_4x4()
        else:
            M = rel.to_matrix().to_4x4()
        sc = pose['scale'].get(name)
        if sc is not None:
            M = M @ Matrix.Diagonal((sc, sc, sc, 1.0))
        basis[name] = M
        P[name] = base @ M
    for side, s in SIDES:
        solve_leg(rig, side, s, pose, P, basis, stats)
    if floor_fix:
        for side, s in SIDES:
            fix_arm(rig, side, P, basis, stats, pose.get('knuckle_floor', {}).get(side, KNUCKLE_FLOOR))
            fix_fingers(rig, side, pose, P, basis, stats)
    return basis, P


KNUCKLE_FLOOR = 0.13


def fix_arm(rig, side, P, basis, stats, knuckle_floor=KNUCKLE_FLOOR):
    """if the hand would sink below the floor, bend the elbow (whichever way lifts it).
    knuckle_floor: lowest allowed height of the knuckles (hand tail); a pose may lower it
    for a hand that is deliberately planted on the floor (sleep / wake)."""
    fa, ha = f'forearm_{side}', f'hand_{side}'
    below = [n for n in BONE_NAMES if n.startswith('finger') and n.endswith('_' + side)]

    def fk(bf):
        Pf = P[f'upper_arm_{side}'] @ rig.rest_rel[fa] @ bf
        Ph = Pf @ rig.rest_rel[ha] @ basis[ha]
        return Pf, Ph

    def knuckle(Ph):
        return (Ph @ Vector((0, rig.length[ha], 0))).z
    cur = basis[fa]
    Pf, Ph = fk(cur)
    z = knuckle(Ph)
    total = 0
    while z < knuckle_floor and total < 120:
        best = None
        for ax in ((-5, 0, 0), (5, 0, 0), (0, 5, 0), (0, -5, 0)):
            tr = cur @ rig.to_local(fa, qarm(ax)).to_matrix().to_4x4()
            a, b = fk(tr)
            zt = knuckle(b)
            if best is None or zt > best[0]:
                best = (zt, tr, a, b)
        if best[0] <= z + 1e-5:
            break
        z, cur, Pf, Ph = best
        total += 5
    if total:
        basis[fa] = cur
        P[fa], P[ha] = Pf, Ph
        for n in below:     # children of the hand follow
            par = PARENT[n]
            P[n] = P[par] @ rig.rest_rel[n] @ basis[n]
    if stats is not None:
        stats['elbow_fix'] = max(stats.get('elbow_fix', 0), total)


def solve_leg(rig, side, s, pose, P, basis, stats):
    th, sh, fo, to = f'thigh_{side}', f'shin_{side}', f'foot_{side}', f'toe_{side}'
    ft = pose['feet'].get(side) or {}
    rest_ball = rig.rest[to].translation
    ball = Vector(ft.get('ball', tuple(rest_ball)))
    yaw = ft.get('yaw', 0.0)
    qf = qarm((ft.get('pitch', 0.0), ft.get('roll', 0.0), yaw))
    Rf = qf.to_matrix()
    ankle = ball + Rf @ (rig.rest[fo].translation - rest_ball)
    H = (P['hips'] @ rig.rest_rel[th]).translation
    L1, L2 = rig.length[th], rig.length[sh]
    dv = ankle - H
    d = dv.length
    dmax = (L1 + L2) * 0.9993
    clamp = 0.0
    if d > dmax:
        clamp = d - dmax
        d = dmax
    u = dv.normalized()
    T = H + u * d
    hd = P['hips'].to_3x3() @ rig.rest3['hips'].transposed()
    pole = Vector(pose['pole'].get(side, (s * 0.12, -1.0, 0.0)))
    pole = hd @ pole
    p = (pole - u * pole.dot(u)).normalized()
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    a = math.acos(max(-1.0, min(1.0, ca)))
    K = H + L1 * (math.cos(a) * u + math.sin(a) * p)
    X = p.cross(u).normalized()
    Yt = (K - H).normalized()
    Rt = Matrix((X, Yt, X.cross(Yt))).transposed()
    par = P['hips'] @ rig.rest_rel[th]
    basis[th] = (par.to_3x3().inverted() @ Rt).to_4x4()
    P[th] = par @ basis[th]
    Ys = (T - K).normalized()
    Rs = Matrix((X, Ys, X.cross(Ys))).transposed()
    par = P[th] @ rig.rest_rel[sh]
    basis[sh] = (par.to_3x3().inverted() @ Rs).to_4x4()
    P[sh] = par @ basis[sh]
    par = P[sh] @ rig.rest_rel[fo]
    basis[fo] = (par.to_3x3().inverted() @ (Rf @ rig.rest3[fo])).to_4x4()
    P[fo] = par @ basis[fo]
    par = P[fo] @ rig.rest_rel[to]
    tp = ft.get('toe', 0.0)
    for _ in range(30):     # toe floor guard: curl the toe up until its tip clears the floor
        Rtoe = qarm((tp, 0.0, yaw)).to_matrix() @ rig.rest3[to]
        tipz = (par.translation + Rtoe @ Vector((0, rig.length[to], 0))).z
        if tipz >= TOE_FLOOR:
            break
        tp -= 3.0
    basis[to] = (par.to_3x3().inverted() @ Rtoe).to_4x4()
    P[to] = par @ basis[to]
    if stats is not None:
        stats['ik_clamp'] = max(stats.get('ik_clamp', 0.0), clamp)


FINGER_FLOOR = 0.02
TOE_FLOOR = 0.016


def fix_fingers(rig, side, pose, P, basis, stats):
    """curl finger chains (try a few axes) until every finger joint is above the floor"""
    for g in 'AB':
        chain = [f'finger{g}{k}_{side}' for k in (1, 2, 3)]

        def fk(bas):
            out = {}
            par = P[f'hand_{side}']
            for n in chain:
                M = par @ rig.rest_rel[n] @ bas[n]
                out[n] = M
                par = M
            return out

        def low(Pc):
            zs = []
            for n in chain:
                tail = Pc[n] @ Vector((0, rig.length[n], 0))
                zs.append(tail.z)
            return min(zs)
        cur = {n: basis[n] for n in chain}
        Pc = fk(cur)
        z = low(Pc)
        total = 0.0
        it = 0
        while z < FINGER_FLOOR and it < 24:
            best = None
            for ax in ((6, 0, 0), (-6, 0, 0), (0, 6, 0), (0, -6, 0)):
                trial = {}
                for wi, n in enumerate(chain):
                    e = np.array(ax) * (0.6 + 0.3 * wi)
                    trial[n] = cur[n] @ rig.to_local(n, qarm(e)).to_matrix().to_4x4()
                Pt = fk(trial)
                zt = low(Pt)
                if best is None or zt > best[0]:
                    best = (zt, trial, Pt)
            if best[0] <= z + 1e-5:
                break
            z, cur, Pc = best
            total += 6
            it += 1
        for n in chain:
            basis[n] = cur[n]
            P[n] = Pc[n]
        if stats is not None:
            stats['finger_curl'] = max(stats.get('finger_curl', 0.0), total)
            stats['finger_low'] = min(stats.get('finger_low', 9.0), z)


# =============================================================================
# animation helpers
# =============================================================================
def pkeys(ph, keys):
    """periodic uniform Catmull-Rom through (phase, value) keys, phase in [0,1)"""
    ks = sorted(keys, key=lambda k: k[0])
    xs = [k[0] for k in ks]
    vs = [np.asarray(k[1], dtype=float) for k in ks]
    n = len(ks)
    ph = ph % 1.0
    i = n - 1
    for j in range(n):
        if xs[j] > ph:
            i = j - 1
            break
    i0, i1 = i % n, (i + 1) % n
    x0 = xs[i0]
    x1 = xs[i1] + (1.0 if i1 <= i0 else 0.0)
    if ph < x0:
        ph += 1.0
    t = (ph - x0) / (x1 - x0)
    p0, p1, p2, p3 = vs[(i0 - 1) % n], vs[i0], vs[i1], vs[(i1 + 1) % n]
    # tension-scaled tangents using neighbouring spacing (non-uniform keys)
    xm = xs[(i0 - 1) % n] - (1.0 if (i0 - 1) % n >= i0 else 0.0)
    xp = xs[(i1 + 1) % n] + (1.0 if (i1 + 1) % n <= i0 else 0.0) + (1.0 if i1 <= i0 and (i1 + 1) % n > i1 else 0.0)
    m1 = (p2 - p0) / max(x1 - xm, 1e-6) * (x1 - x0)
    m2 = (p3 - p1) / max(xp - x0, 1e-6) * (x1 - x0)
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p1 + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2 + (t3 - t2) * m2


def keyed(f, keys):
    """non-periodic keyed curve.  keys: [(frame, value, mode)], mode = transition to the next key:
       's' smooth, 'l' linear, 'i' ease-in, 'o' ease-out (fast start),
       ('q', n) reach the next value within n frames then hold (sudden move),
       ('n', n) hold, then move during the last n frames (hold then sudden move)."""
    if f <= keys[0][0]:
        return np.asarray(keys[0][1], dtype=float)
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f <= b[0]:
            va, vb = np.asarray(a[1], dtype=float), np.asarray(b[1], dtype=float)
            span = b[0] - a[0]
            t = (f - a[0]) / span if span > 0 else 1.0
            mode = a[2] if len(a) > 2 else 's'
            if mode == 's':
                al = smoother(t)
            elif mode == 'l':
                al = t
            elif mode == 'i':
                al = t ** 2.2
            elif mode == 'o':
                al = 1 - (1 - t) ** 2.6
            elif isinstance(mode, tuple) and mode[0] == 'q':
                tq = min(1.0, (f - a[0]) / max(mode[1], 0.5))
                al = 1 - (1 - tq) ** 3
            elif isinstance(mode, tuple) and mode[0] == 'n':
                st = b[0] - mode[1]
                al = 0.0 if f < st else float(smoother((f - st) / max(mode[1], 0.5)))
            else:
                al = t
            return va + (vb - va) * al
    return np.asarray(keys[-1][1], dtype=float)


def loop_trem(f, N, seed, harmonics=(3, 5, 8), amp=1.0):
    """smooth loopable wobble built from integer harmonics of the loop length"""
    r = np.random.default_rng(seed)
    v = 0.0
    for h in harmonics:
        v += math.sin(2 * math.pi * h * f / N + r.uniform(0, 6.283)) / len(harmonics)
    return v * amp


def jitter(f, seed, amp=1.0, hz=11.0):
    """fast irregular tremor (non-looping)"""
    return amp * (0.6 * nz(f / FPS * hz, seed) + 0.4 * nz(f / FPS * hz * 2.3, seed + 9))


def arm_dir(fwd_deg, s, out=0.07, side_deg=0.0):
    """unit direction for a hanging limb segment: fwd_deg = swing forward from vertical
    (world), side_deg = abduction outward"""
    a = math.radians(fwd_deg)
    b = math.radians(side_deg)
    v = np.array((s * (out + math.sin(b)), -math.sin(a), -math.cos(a) * math.cos(b)))
    return v / np.linalg.norm(v)


def dir_from(pitch_down_deg, yaw_out_deg, s):
    """direction pointing FORWARD (-Y), tilted down by pitch and outward by yaw (reaching arms)"""
    p = math.radians(pitch_down_deg)
    y = math.radians(yaw_out_deg)
    v = np.array((s * math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), -math.sin(p)))
    return v / np.linalg.norm(v)


# =============================================================================
# poses
# =============================================================================
REST_BALL = {'L': V3(0.125, -0.12, 0.022), 'R': V3(-0.125, -0.12, 0.022)}


def stand_pose():
    """idle stance: tall, shoulders hunched up unevenly, head bowed and tilted, arms hanging to the floor"""
    p = new_pose()
    p['hips_off'] = V3(0.0, 0.012, -0.065)
    addrot(p, 'hips', (2, 0, 0))
    addrot(p, 'spine1', (2, 1.0, 0))
    addrot(p, 'spine2', (3, 1.0, 0))
    addrot(p, 'spine3', (7, 0, 0))
    addrot(p, 'neck', (16, -3, 0))
    addrot(p, 'head', (17, -13, 5))                 # bowed and tilted toward its right
    addrot(p, 'shoulder_L', (0, -10, -8))           # uneven hunched shoulders
    addrot(p, 'shoulder_R', (0, 5, 6))
    for side, s in SIDES:
        p['aim'][f'upper_arm_{side}'] = arm_dir(2, s, 0.12)
        p['aim'][f'forearm_{side}'] = arm_dir(6, s, 0.07)      # elbow slightly hyper-extended
        p['aim'][f'hand_{side}'] = arm_dir(2, s, 0.03)
        for g in 'AB':
            addrot(p, f'finger{g}1_{side}', (0, s * 6, 0))
            addrot(p, f'finger{g}2_{side}', (0, s * 8, 0))
            addrot(p, f'finger{g}3_{side}', (0, s * 10, 0))
        p['feet'][side] = {'ball': REST_BALL[side] + V3(s * 0.04, 0.0, 0.0), 'yaw': s * 6.0}
        p['pole'][side] = V3(-s * 0.2, -1.0, 0.0)               # slightly knock-kneed
    return p


# ------------------------------------------------------------------ idle
IDLE_N = 96


def pose_idle(f):
    N = IDLE_N
    ph = f / N
    p = stand_pose()
    tw = 2 * math.pi
    p['hips_off'] += V3(0.013 * math.sin(tw * ph) + 0.004 * math.sin(tw * 3 * ph + 1.1),
                        0.007 * math.sin(tw * 2 * ph + 0.6), 0.004 * math.sin(tw * 2 * ph + 2.0))
    addrot(p, 'hips', (0.6 * math.sin(tw * 2 * ph), -1.5 * math.sin(tw * ph), 1.2 * math.sin(tw * ph + 0.8)))
    addrot(p, 'spine1', (0.8 * math.sin(tw * 2 * ph + 0.4), 1.4 * math.sin(tw * ph + 0.5), 0.8 * math.sin(tw * ph + 1.3)))
    addrot(p, 'spine2', (0.6 * math.sin(tw * 2 * ph + 0.9), 1.0 * math.sin(tw * ph + 0.9), 0.0))
    addrot(p, 'spine3', (1.0 * math.sin(tw * 2 * ph + 1.4), 0.6 * math.sin(tw * ph + 1.3), -0.8 * math.sin(tw * ph + 1.0)))
    # head: long hold, sudden snap to the other side at f30, hold, slow drift back; small jerk at f74
    hv = keyed(f, [(0, (0, 0, 0), 's'), (29, (0, 0, 0), ('q', 2)), (31, (0, 28, -16), 'l'), (45, (0, 28, -16), 's'),
                   (62, (0, 0, 0), 's'), (73, (0, 0, 0), ('q', 1)), (74, (-5, -7, 7), 'l'), (77, (-5, -7, 7), 's'),
                   (87, (0, 0, 0), 's'), (96, (0, 0, 0), 's')])
    addrot(p, 'head', hv + V3(1.5 * math.sin(tw * ph + 2.0), 0, 2.0 * math.sin(tw * ph + 0.3)))
    addrot(p, 'neck', V3(0.8 * math.sin(tw * 2 * ph + 1.9), 0, 0) + hv * 0.25)
    addrot(p, 'knotA', (loop_trem(f, N, 1, amp=3), loop_trem(f, N, 2, amp=3), 0))
    addrot(p, 'knotB', (loop_trem(f, N, 3, amp=3), 0, loop_trem(f, N, 4, amp=3)))
    # arms: pendulum lag of the body sway, right shoulder hitch at f63
    sh = keyed(f, [(0, 0, 's'), (62, 0, ('q', 1)), (63, 1.0, 'l'), (65, 1.0, 's'), (72, 0, 's'), (96, 0, 's')])
    for side, s in SIDES:
        p['aim'][f'upper_arm_{side}'] = arm_dir(2 + 1.2 * math.sin(tw * 2 * ph + 0.3 * s), s, 0.12 - 0.012 * math.sin(tw * ph - 0.6))
        p['aim'][f'forearm_{side}'] = arm_dir(6 + 1.8 * math.sin(tw * 2 * ph - 0.4 + 0.3 * s), s, 0.07 - 0.018 * math.sin(tw * ph - 1.2))
        p['aim'][f'hand_{side}'] = arm_dir(2 + 2.5 * math.sin(tw * 2 * ph - 1.0), s, 0.03 + 0.02 * math.sin(tw * ph - 0.9))
    addrot(p, 'shoulder_R', (0, sh * 10, sh * 6))
    addrot(p, 'upper_arm_R', (sh * -4, 0, 0))
    # finger twitch on the left hand at f52 (curl hard in 2 frames, hold, release)
    fA = keyed(f, [(0, 0, 's'), (51, 0, ('q', 2)), (53, 40, 'l'), (57, 40, 's'), (66, 0, 's'), (96, 0, 's')])
    fB = keyed(f, [(0, 0, 's'), (52, 0, ('q', 2)), (54, 32, 'l'), (57, 32, 's'), (68, 0, 's'), (96, 0, 's')])
    for k, m in ((1, 0.6), (2, 1.0), (3, 1.2)):
        addrot(p, f'fingerA{k}_L', (0, fA * m * 0.5, 0))
        addrot(p, f'fingerB{k}_L', (0, fB * m * 0.5, 0))
        for side, s in SIDES:
            for g in 'AB':
                addrot(p, f'finger{g}{k}_{side}', (0, s * 3.0 * math.sin(tw * ph + k * 0.5 + (0.0 if g == 'A' else 1.2)), 0))
    return p


# ------------------------------------------------------------------ walk / run feet
def foot_cycle(ph, strike, lift, y_strike, D, x, lift_h, drag=False, heel_off=0.25, yaw=0.0,
               max_heel=32.0, swing_keys=None):
    beta = (lift - strike) % 1.0
    s = (ph - strike) % 1.0
    z0 = 0.022
    if s < beta:
        y = y_strike + D * s
        h = float(sstep(beta * (1 - heel_off), beta, s))
        return {'ball': V3(x, y, z0), 'pitch': max_heel * h, 'toe': 0.0, 'yaw': yaw}
    q = (s - beta) / (1.0 - beta)
    y_lift = y_strike + D * beta
    if swing_keys is not None:
        # explicit swing path: list of (q, dy_fraction 0..1 (0=lift pos, 1=strike pos), z, pitch, toe)
        v = keyed(q, [(k[0], k[1:], 's') for k in swing_keys])
        y = y_lift + (y_strike - y_lift) * v[0]
        return {'ball': V3(x, y, v[1]), 'pitch': v[2], 'toe': v[3], 'yaw': yaw}
    if drag:
        # dragging leg: heel up, toes scraping along the floor, little lift
        e = float(smoother(q))
        y = y_lift + (y_strike - y_lift) * e
        a = float(sstep(0.0, 0.3, q)) * float(1 - sstep(0.72, 1.0, q))
        pitch = max_heel + (52 - max_heel) * a
        pitch = pitch * (1 - float(sstep(0.75, 1.0, q)))
        toe = 40 * a
        z = z0 + a * (0.19 * math.sin(math.radians(toe)) + 0.034) + lift_h * math.sin(math.pi * q) ** 2
        return {'ball': V3(x, y, z), 'pitch': pitch, 'toe': toe, 'yaw': yaw}
    e = float(smoother(q))
    y = y_lift + (y_strike - y_lift) * e
    zq = math.sin(math.pi * min(1.0, q / 0.88)) ** 1.4 if q < 0.88 else 0.0     # quick stomp down at the end
    z = z0 + lift_h * zq
    pitch = max_heel * (1 - float(sstep(0.0, 0.55, q))) - 4.0 * float(sstep(0.4, 0.75, q)) * (1 - float(sstep(0.8, 0.95, q)))
    toe = 12.0 * math.sin(math.pi * q)
    return {'ball': V3(x, y, z), 'pitch': pitch, 'toe': toe, 'yaw': yaw}


# ------------------------------------------------------------------ walk
WALK_N = 38
WALK_STRIDE = 1.2


def pose_walk(f):
    N = WALK_N
    ph = (f % N) / N
    tw = 2 * math.pi
    p = new_pose()
    # uneven, limping gait: right leg strong & high stepping, left leg drags its toes
    p['feet']['R'] = foot_cycle(ph, 0.0, 0.66, -0.42, WALK_STRIDE, -0.14, 0.15, yaw=-4)
    p['feet']['L'] = foot_cycle(ph, 0.58, 0.14, -0.36, WALK_STRIDE, 0.145, 0.02, drag=True, yaw=7)
    p['pole']['R'] = V3(0.10, -1.0, 0.0)
    p['pole']['L'] = V3(0.35, -1.0, 0.0)          # dragging leg: knee turned out
    z = pkeys(ph, [(0.0, -0.105), (0.2, -0.08), (0.38, -0.065), (0.56, -0.085), (0.65, -0.145), (0.8, -0.12)])
    x = pkeys(ph, [(0.05, -0.012), (0.36, -0.045), (0.62, 0.0), (0.85, 0.05)])
    y = pkeys(ph, [(0.0, 0.02), (0.3, -0.02), (0.6, 0.03), (0.8, -0.005)])
    p['hips_off'] = V3(float(x), float(y), float(z))
    hy = 7 * math.cos(tw * ph)
    hroll = float(pkeys(ph, [(0.1, 0.0), (0.35, 4.0), (0.6, 0.0), (0.82, -6.5)]))
    addrot(p, 'hips', (9 + 2 * math.sin(tw * 2 * ph), hroll, hy))
    # lurch: when the weak leg lands the torso drops & jerks forward, then recovers
    lurch = float(pkeys(ph, [(0.0, 0.0), (0.57, 0.0), (0.62, 1.0), (0.7, 0.9), (0.9, 0.15)]))
    addrot(p, 'spine1', (4 + 2 * lurch, -0.4 * hroll, -0.35 * hy))
    addrot(p, 'spine2', (5 + 5 * lurch, -0.5 * hroll + 1.5, -0.35 * hy))
    addrot(p, 'spine3', (6 + 3 * lurch, -0.3 * hroll, -0.25 * hy))
    # head: hangs, bobs with lag, snaps to a tilt mid-cycle and snaps back later
    hs = float(np.clip(pkeys(ph, [(0.0, 0.0), (0.26, 0.0), (0.30, 1.0), (0.70, 1.0), (0.74, 0.0)]), -0.1, 1.1))
    addrot(p, 'neck', (12 - 5 * lurch + 3 * math.sin(tw * 2 * ph - 1.2), -2, 0.3 * hy))
    addrot(p, 'head', (12 + 4 * math.sin(tw * 2 * ph - 1.8), -10 - 18 * hs + 3 * math.sin(tw * ph), 4 + 10 * hs))
    addrot(p, 'knotA', (loop_trem(f, N, 11, amp=4), loop_trem(f, N, 12, amp=4), 0))
    addrot(p, 'knotB', (0, loop_trem(f, N, 13, amp=4), loop_trem(f, N, 14, amp=4)))
    # arms: hang loose and drag the fingers, swinging opposite to the legs with lag
    for side, s in SIDES:
        off = 0.0 if side == 'L' else 0.58
        a_up = -5 + 12 * math.cos(tw * (ph - off - 0.07))
        a_fo = a_up - 3 + 9 * math.cos(tw * (ph - off - 0.17))
        a_ha = a_fo - 4 + 12 * math.cos(tw * (ph - off - 0.27))
        p['aim'][f'upper_arm_{side}'] = arm_dir(a_up, s, 0.13)
        p['aim'][f'forearm_{side}'] = arm_dir(a_fo, s, 0.08)
        p['aim'][f'hand_{side}'] = arm_dir(a_ha, s, 0.03)
        addrot(p, f'shoulder_{side}', (0, -s * (6 + 3 * lurch), -s * (6 + 4 * math.cos(tw * (ph - off)))))
        for g in 'AB':
            for k in (1, 2, 3):
                addrot(p, f'finger{g}{k}_{side}', (-6, s * 6, 0))
    return p


# ------------------------------------------------------------------ run
RUN_N = 19
RUN_STRIDE = 2.7


def pose_run(f):
    N = RUN_N
    ph = (f % N) / N
    tw = 2 * math.pi
    p = new_pose()
    swing = [(0.0, 0.0, 0.022, 35, 0), (0.25, 0.10, 0.42, 75, 25), (0.6, 0.62, 0.40, 20, 10),
             (0.85, 0.93, 0.12, -6, 0), (1.0, 1.0, 0.022, 0, 0)]
    p['feet']['R'] = foot_cycle(ph, 0.0, 0.33, -0.50, RUN_STRIDE, -0.13, 0.0, swing_keys=swing, yaw=-3)
    p['feet']['L'] = foot_cycle(ph, 0.53, 0.85, -0.47, RUN_STRIDE, 0.13, 0.0, swing_keys=swing, yaw=5)
    p['pole']['R'] = V3(0.15, -1.0, 0.0)
    p['pole']['L'] = V3(-0.15, -1.0, 0.0)
    z = pkeys(ph, [(0.0, -0.20), (0.16, -0.25), (0.4, -0.13), (0.53, -0.19), (0.69, -0.24), (0.92, -0.12)])
    y = pkeys(ph, [(0.0, -0.10), (0.25, -0.15), (0.5, -0.10), (0.75, -0.15)])
    x = pkeys(ph, [(0.15, -0.03), (0.68, 0.03)])
    p['hips_off'] = V3(float(x), float(y), float(z))
    hy = 10 * math.cos(tw * ph)
    addrot(p, 'hips', (22 + 3 * math.sin(tw * 2 * ph), 4 * math.sin(tw * ph), hy))
    jerk = float(pkeys(ph, [(0.0, 0.0), (0.12, 1.0), (0.3, 0.0), (0.53, 0.0), (0.62, -0.8), (0.8, 0.0)]))
    addrot(p, 'spine1', (8, -2 * math.sin(tw * ph), -0.4 * hy))
    addrot(p, 'spine2', (6 + 3 * jerk, 0, -0.4 * hy))
    addrot(p, 'spine3', (4 + 2 * jerk, 0, -0.3 * hy))
    addrot(p, 'neck', (-10 + 4 * math.sin(tw * 2 * ph + 0.6), 0, 0.3 * hy))
    addrot(p, 'head', (-8 + 6 * math.sin(tw * 2 * ph + 1.2), 8 * math.sin(tw * ph + 0.5), -6 * jerk))
    addrot(p, 'knotA', (loop_trem(f, N, 21, (2, 3, 5), 7), loop_trem(f, N, 22, (2, 3, 5), 7), 0))
    addrot(p, 'knotB', (0, loop_trem(f, N, 23, (2, 3, 5), 7), loop_trem(f, N, 24, (2, 3, 5), 7)))
    for side, s in SIDES:
        off = 0.0 if side == 'L' else 0.53
        c = math.cos(tw * (ph - off - 0.05))
        a_up = 42 + 26 * c                         # long arms flail forward (world angle from vertical)
        a_fo = a_up + 14 + 18 * math.cos(tw * (ph - off - 0.15))
        a_ha = a_fo + 10 * math.cos(tw * (ph - off - 0.3))
        p['aim'][f'upper_arm_{side}'] = arm_dir(a_up, s, 0.2)
        p['aim'][f'forearm_{side}'] = arm_dir(a_fo, s, 0.12)
        p['aim'][f'hand_{side}'] = arm_dir(a_ha, s, 0.05)
        addrot(p, f'shoulder_{side}', (0, -s * 4, -s * (14 + 8 * c)))
        for g, sp in (('A', -10), ('B', 10)):
            addrot(p, f'finger{g}1_{side}', (sp, s * 10, 0))
            addrot(p, f'finger{g}2_{side}', (0, s * 14 + 8 * c, 0))
            addrot(p, f'finger{g}3_{side}', (0, s * 16, 0))
    return p


# ------------------------------------------------------------------ peek
PEEK_N = 48


def pose_peek(f):
    p = stand_pose()
    # lean (to its right, -X) creeps out slowly, holds, then snaps back
    lean = float(keyed(f, [(0, 0, 's'), (7, 0, 's'), (22, 1.0, 's'), (34, 1.0, ('n', 4)), (38, 0.0, 'o'), (43, -0.05, 's'), (48, 0.0, 's')]))
    arm = float(keyed(f, [(0, 0, 's'), (3, 0, 's'), (13, 1.0, 's'), (32, 1.0, ('n', 4)), (36, 0.0, 's'), (48, 0.0, 's')]))
    grip = float(keyed(f, [(0, 0, 's'), (10, 0, ('q', 2)), (12, 1.0, 's'), (31, 1.0, ('q', 2)), (33, 0.0, 's'), (48, 0.0, 's')]))
    tilt = keyed(f, [(0, (0, 0, 0), 's'), (21, (0, 0, 0), ('q', 2)), (23, (-10, 34, -6), 'l'), (27, (-10, 34, -6), ('q', 2)),
                     (29, (-16, 58, 10), 'l'), (32, (-16, 58, 10), ('q', 2)), (34, (-4, 20, 0), 's'), (38, (0, 0, 0), 's'), (48, (0, 0, 0), 's')])
    p['hips_off'] += V3(0.15 * lean, -0.01 * lean, -0.06 * lean)
    addrot(p, 'hips', (0, -11 * lean, 0))
    addrot(p, 'spine1', (-2 * lean, -21 * lean, -2 * lean))
    addrot(p, 'spine2', (-3 * lean, -25 * lean, -3 * lean))
    addrot(p, 'spine3', (-3 * lean, -22 * lean, -3 * lean))
    addrot(p, 'neck', (-6 * lean, -14 * lean, 0))
    addrot(p, 'head', tilt + V3(jitter(f, 31, 1.5), jitter(f, 32, 1.5), 0))
    addrot(p, 'knotA', (jitter(f, 33, 5), jitter(f, 34, 5), 0))
    addrot(p, 'knotB', (0, jitter(f, 35, 5), jitter(f, 36, 5)))
    # right arm folds up like a mantis leg: elbow high and out, hand gripping the corner edge
    up_grip = np.array((-0.86, -0.16, 0.30))
    fo_grip = np.array((0.58, -0.26, -0.77))
    ha_grip = np.array((0.15, -0.65, -0.74))
    p['aim']['upper_arm_R'] = (1 - arm) * arm_dir(2, -1, 0.12) + arm * up_grip
    p['aim']['forearm_R'] = (1 - arm) * arm_dir(6, -1, 0.07) + arm * fo_grip
    p['aim']['hand_R'] = (1 - arm) * arm_dir(2, -1, 0.03) + arm * ha_grip
    tap = keyed(f, [(0, 0, 's'), (27, 0, ('q', 1)), (28, 16, 'l'), (29, 16, ('q', 1)), (30, 0, 's'), (48, 0, 's')])
    for k, m in ((1, 0.8), (2, 1.0), (3, 1.0)):
        addrot(p, f'fingerA{k}_R', (0, -(34 * grip + tap) * m, 0))
        addrot(p, f'fingerB{k}_R', (0, -(40 * grip) * m, 0))
    # left arm just hangs (gravity) while the body leans away from it
    p['aim']['upper_arm_L'] = arm_dir(4 + 6 * lean, 1, 0.12 - 0.12 * lean)
    p['aim']['forearm_L'] = arm_dir(6 + 8 * lean, 1, 0.07 - 0.1 * lean)
    p['aim']['hand_L'] = arm_dir(2 + 4 * lean, 1, 0.03 - 0.06 * lean)
    return p


# ------------------------------------------------------------------ scream
SCREAM_N = 36


def pose_scream(f):
    p = stand_pose()
    up = float(keyed(f, [(0, 0, 's'), (2, 0, ('q', 4)), (7, 1.0, 's'), (29, 1.0, 's'), (36, 0.3, 's')]))
    arms = float(keyed(f, [(0, 0, 's'), (3, 0, ('q', 5)), (9, 1.0, 's'), (28, 1.0, 's'), (36, 0.15, 's')]))
    conv = float(keyed(f, [(0, 0, 's'), (6, 0, ('q', 2)), (8, 1.0, 's'), (27, 1.0, 's'), (33, 0.0, 's'), (36, 0.0, 's')]))
    fwd = float(keyed(f, [(0, 0, 's'), (28, 0, 's'), (36, 1.0, 's')]))
    p['hips_off'] += V3(0, -0.02 * up, -0.125 * up - 0.04 * fwd)
    addrot(p, 'hips', (-3 * up + 12 * fwd, 0, 0))
    addrot(p, 'spine1', (-3 * up + 4 * fwd, -1 * up, 0))
    addrot(p, 'spine2', (-4 * up + 5 * fwd, -1 * up, 0))
    addrot(p, 'spine3', (-6 * up + 5 * fwd, 0, 0))
    addrot(p, 'neck', (-18 * up, 3 * up, 0))
    addrot(p, 'head', (-22 * up + 14 * fwd, 13 * up, -5 * up))
    # convulsions: fast irregular jerks of the head knot, pulsing scale
    hv = V3(jitter(f, 41, 13, 9), jitter(f, 42, 15, 8), jitter(f, 43, 13, 10)) * conv
    if conv > 0.2 and f % 2 == 0:
        hv += V3(0, (6 if (f // 2) % 2 else -6), 0) * conv
    addrot(p, 'head', hv)
    addrot(p, 'neck', hv * 0.3)
    addrot(p, 'knotA', V3(jitter(f, 44, 30, 13), jitter(f, 45, 30, 13), jitter(f, 46, 30, 13)) * conv)
    addrot(p, 'knotB', V3(jitter(f, 47, 30, 13), jitter(f, 48, 30, 13), jitter(f, 49, 30, 13)) * conv)
    p['scale']['knotA'] = 1.0 + conv * (0.12 + 0.1 * jitter(f, 50, 1, 14))
    p['scale']['knotB'] = 1.0 + conv * (0.10 + 0.1 * jitter(f, 51, 1, 14))
    p['scale']['head'] = 1.0 + conv * (0.04 + 0.05 * jitter(f, 52, 1, 12))
    for side, s in SIDES:
        sh = V3(jitter(f, 60 + s, 4, 12), jitter(f, 62 + s, 4, 12), jitter(f, 64 + s, 3, 12)) * arms
        addrot(p, f'shoulder_{side}', V3(0, -s * 12 * arms, s * 5 * arms) + sh * 0.5)
        # arms spread out and down (a wide inverted V), fingers splayed and shuddering
        spread_up = arm_dir(-10, s, 0.0, side_deg=44)
        spread_fo = arm_dir(-12, s, 0.0, side_deg=28)
        spread_ha = arm_dir(-14, s, 0.0, side_deg=20)
        fwd_up = arm_dir(35, s, 0.12)
        fwd_fo = arm_dir(48, s, 0.06)
        base_up, base_fo, base_ha = arm_dir(2, s, 0.12), arm_dir(6, s, 0.07), arm_dir(2, s, 0.03)
        a_up = base_up * (1 - arms) + spread_up * arms
        a_fo = base_fo * (1 - arms) + spread_fo * arms
        a_ha = base_ha * (1 - arms) + spread_ha * arms
        p['aim'][f'upper_arm_{side}'] = a_up * (1 - fwd) + fwd_up * fwd
        p['aim'][f'forearm_{side}'] = a_fo * (1 - fwd) + fwd_fo * fwd
        p['aim'][f'hand_{side}'] = a_ha
        addrot(p, f'upper_arm_{side}', sh)
        addrot(p, f'forearm_{side}', sh * 1.3)
        for g, sp in (('A', -14), ('B', 16)):
            addrot(p, f'finger{g}1_{side}', (sp * arms + jitter(f, 70 + s, 6, 13) * arms, -s * 14 * arms, 0))
            addrot(p, f'finger{g}2_{side}', (0, -s * 8 * arms + jitter(f, 72 + s, 8, 13) * arms, 0))
            addrot(p, f'finger{g}3_{side}', (0, s * 10 * arms, 0))
    return p


# ------------------------------------------------------------------ lunge
LUNGE_N = 22


def pose_lunge(f):
    p = stand_pose()
    ant = float(keyed(f, [(0, 0, 's'), (1, 0, 'o'), (4, 1.0, 's'), (7, 0.0, 's'), (22, 0.0, 's')]))
    go = float(keyed(f, [(0, 0, 's'), (3, 0, 'o'), (11, 1.0, 's'), (22, 1.0, 's')]))
    reach = float(keyed(f, [(0, 0, 's'), (4, 0, 'o'), (12, 1.05, 's'), (16, 0.98, 's'), (22, 1.0, 's')]))
    step = float(keyed(f, [(0, 0, 's'), (3, 0, 's'), (10, 1.0, 's'), (22, 1.0, 's')]))
    lift = math.sin(math.pi * step) if 0 < step < 1 else 0.0
    p['hips_off'] += V3(0, 0.03 * ant - 0.45 * go, -0.05 * ant - 0.16 * go)
    addrot(p, 'hips', (-4 * ant + 14 * go, 0, 4 * go))
    addrot(p, 'spine1', (-3 * ant + 5 * go, 0, -2 * go))
    addrot(p, 'spine2', (-3 * ant + 5 * go, 0, -2 * go))
    addrot(p, 'spine3', (-2 * ant + 4 * go, 0, 0))
    addrot(p, 'neck', (-20 * go + 6 * ant, 0, 0))
    addrot(p, 'head', (-14 * go, 13 * go + jitter(f, 81, 6) * go, jitter(f, 82, 6) * go))
    addrot(p, 'knotA', (jitter(f, 83, 15, 12) * go, jitter(f, 84, 15, 12) * go, 0))
    addrot(p, 'knotB', (0, jitter(f, 85, 15, 12) * go, jitter(f, 86, 15, 12) * go))
    # right foot steps far forward, left foot stays planted (heel peels up)
    rb = REST_BALL['R'] + V3(-0.04, 0, 0)
    p['feet']['R'] = {'ball': rb + V3(-0.02 * step, -0.80 * step, 0.13 * lift), 'pitch': 12 * lift, 'yaw': -4}
    lb = REST_BALL['L'] + V3(0.04, 0, 0)
    p['feet']['L'] = {'ball': lb, 'pitch': 30 * go, 'yaw': 8}
    for side, s in SIDES:
        trem = V3(jitter(f, 90 + s, 3, 11), jitter(f, 92 + s, 3, 11), 0) * reach
        back_up = arm_dir(-24, s, 0.12)
        rest_up, rest_fo, rest_ha = arm_dir(2, s, 0.12), arm_dir(6, s, 0.07), arm_dir(2, s, 0.03)
        tgt_up = dir_from(12, 7, s)        # straight at the viewer, hands end ~1.6 m high
        tgt_fo = dir_from(14, 4, s)
        tgt_ha = dir_from(16, 2, s)
        u = rest_up * (1 - ant) + back_up * ant
        r = min(reach, 1.0)
        over = max(0.0, reach - 1.0)
        p['aim'][f'upper_arm_{side}'] = u * (1 - r) + tgt_up * r + np.array((0, 0, 1.5 * over))
        p['aim'][f'forearm_{side}'] = rest_fo * (1 - r) + tgt_fo * r + np.array((0, 0, 1.5 * over))
        p['aim'][f'hand_{side}'] = rest_ha * (1 - r) + tgt_ha * r
        addrot(p, f'upper_arm_{side}', trem)
        addrot(p, f'shoulder_{side}', (0, -s * 4 * reach, s * 10 * reach))
        for g, sp in (('A', -16), ('B', 18)):
            addrot(p, f'finger{g}1_{side}', (sp * reach, -s * 10 * reach, 0))
            addrot(p, f'finger{g}2_{side}', (0, s * 12 * reach + jitter(f, 95 + s, 8, 13) * reach, 0))
            addrot(p, f'finger{g}3_{side}', (0, s * 22 * reach, 0))
    return p


# ------------------------------------------------------------------ sleep
SLEEP_N = 108       # 4.5 s loop = one slow, deep breath
# arm IK targets of the folded pose: wrist on the opposite knee, elbow resting on the floor
# outside and in front of the foot (the forearms cross over the front of the shins)
SLEEP_ARM = {'L': {'wrist': V3(-0.17, -0.30, 0.87), 'elbow': V3(0.40, -0.52, 0.06)},
             'R': {'wrist': V3(0.16, -0.37, 0.83), 'elbow': V3(-0.38, -0.58, 0.08)}}


def sleep_base():
    """folded into a corner: pelvis on the floor, back against the corner behind it (+Y),
    knees drawn up, arms folded around the shins, head bowed onto the knees"""
    p = new_pose()
    p['hips_off'] = V3(0.0, 0.05, -1.475)
    addrot(p, 'hips', (-20, 0, 0))
    addrot(p, 'spine1', (10, 0, 0))
    addrot(p, 'spine2', (10, -2, 0))
    addrot(p, 'spine3', (15, -3, 2))
    addrot(p, 'neck', (60, -4, 0))
    addrot(p, 'head', (45, -12, 6))             # resting on the knees, tilted toward its right
    p['arm_ik'] = {}
    for side, s in SIDES:
        addrot(p, f'shoulder_{side}', (0, -s * 26, -s * 16))         # shoulders hunched up around the head
        p['feet'][side] = {'ball': V3(s * 0.22, -0.6, 0.022), 'yaw': s * 10.0}
        p['pole'][side] = V3(s * 0.2, -1.0, 0.2)
        a = SLEEP_ARM[side]
        p['arm_ik'][side] = {'wrist': a['wrist'].copy(), 'elbow': a['elbow'].copy()}
        p['aim'][f'hand_{side}'] = V3(-s * 0.05, -0.5, -1.0)          # hand hangs over the knee
        for g in 'AB':                                                 # fingers drape down the shin
            for k, m in ((1, 0.6), (2, 1.0), (3, 1.2)):
                addrot(p, f'finger{g}{k}_{side}', (8 * m, s * 14 * m, 0))
    return p


def sleep_breath(f):
    """0 = breathed out, 1 = breathed in: inhale, short hold, longer exhale, rest (loops)"""
    return float(keyed(f % SLEEP_N, [(0, 0.0, 's'), (40, 1.0, 's'), (50, 0.95, 's'), (92, 0.0, 's'), (SLEEP_N, 0.0, 's')]))


def pose_sleep(f):
    p = sleep_base()
    b = sleep_breath(f)
    # breathing: the curled back rises and straightens a little, the shoulders lift,
    # neck/head bow further so the head stays resting on the knees; the head knot swells
    addrot(p, 'spine1', (-0.4 * b, 0, 0))
    addrot(p, 'spine2', (-0.8 * b, 0, 0))
    addrot(p, 'spine3', (-1.0 * b, 0, 0))
    addrot(p, 'neck', (3.2 * b, 0, 0))
    addrot(p, 'head', (0.6 * b, 0, 0))
    for side, s in SIDES:
        addrot(p, f'shoulder_{side}', (0, -s * 4.5 * b, -s * 1.5 * b))
    p['scale']['knotA'] = 1.0 + 0.03 * b
    p['scale']['knotB'] = 1.0 + 0.025 * b
    # a tiny head shift (settles a little further onto the right knee, drifts back)
    hs = keyed(f, [(0, (0, 0, 0), 's'), (64, (0, 0, 0), ('q', 4)), (68, (1.0, -2.5, 1.5), 's'),
                   (84, (1.0, -2.5, 1.5), 's'), (SLEEP_N, (0, 0, 0), 's')])
    addrot(p, 'head', hs)
    addrot(p, 'knotA', (loop_trem(f, SLEEP_N, 101, (1, 2, 3), 1.5), loop_trem(f, SLEEP_N, 102, (1, 2, 3), 1.5), 0))
    addrot(p, 'knotB', (0, loop_trem(f, SLEEP_N, 103, (1, 2, 3), 1.5), loop_trem(f, SLEEP_N, 104, (1, 2, 3), 1.5)))
    # one small finger twitch per loop (right hand, draped over the left knee)
    fa = float(keyed(f, [(0, 0, 's'), (29, 0, ('q', 2)), (31, 1.0, 'l'), (33, 1.0, 's'), (42, 0, 's'), (SLEEP_N, 0, 's')]))
    fb = float(keyed(f, [(0, 0, 's'), (30, 0, ('q', 2)), (32, 0.7, 'l'), (33, 0.7, 's'), (44, 0, 's'), (SLEEP_N, 0, 's')]))
    for k, m in ((1, 0.5), (2, 1.0), (3, 1.3)):
        addrot(p, f'fingerA{k}_R', (3.5 * fa * m, -8 * fa * m, 0))
        addrot(p, f'fingerB{k}_R', (3 * fb * m, -7 * fb * m, 0))
    return p


# ------------------------------------------------------------------ wake
WAKE_N = 76


def hips_frame(p, v):
    """a knee pole given in world space -> the hips frame solve_leg() expects"""
    w = qarm(p['rot'].get('hips', (0, 0, 0))).inverted() @ Vector(tuple(v))
    return V3(w.x, w.y, w.z)


def pose_wake(f):
    """sleep frame 0 -> stand_pose() (= the first frame of scream / peek / lunge, ~idle f0).
    f1-5 the fingers twitch; f0-20 the head lifts off the knees and turns to stare at the viewer
    (held, shivering); f24-26 a jerky head tilt; f31-35 the hands snap down onto the floor;
    f35-39 it snaps off the corner into a squat over its feet (head still staring), holds;
    f42-47 the legs snap straight (hips up, torso folded, head hanging) while the feet snap back
    under it one after the other, holds; f50-70 the spine unrolls bottom-up, one segment every
    3 frames, the head comes up last; f70-76 settle into the stance."""
    N = WAKE_N
    if f <= 0:
        return pose_sleep(0)
    if f >= N:
        return stand_pose()
    A, B = pose_sleep(0), stand_pose()

    def ra(n):
        return A['rot'].get(n, V3(0, 0, 0))

    def rb(n):
        return B['rot'].get(n, V3(0, 0, 0))

    def unroll(n, folded, t):
        # hold the folded value, then snap to the stance within 5 frames starting at frame t
        return [(47, folded, 's'), (t, folded, ('q', 5)), (t + 5, rb(n), 's')]

    def rise(stare, squat):
        # stare value until the hands are down, snap into the squat (f35-39), hold
        return [(20, stare, 's'), (35, stare, ('q', 4)), (39, squat, 's'), (42, squat, ('q', 5))]
    p = new_pose()
    # ---- torso and head (absolute rotations)
    keys = {
        # the pelvis tips forward (no sliding on the floor) so the back leaves the corner as the head lifts
        'hips': [(0, ra('hips'), 's'), (20, ra('hips') + V3(6, 0, 0), 's'), (35, ra('hips') + V3(6, 0, 0), ('q', 4)),
                 (39, V3(30, 0, 0), 's'), (42, V3(30, 0, 0), ('q', 5))] + unroll('hips', V3(64, 0, 0), 50),
        'spine1': [(0, ra('spine1'), 's')] + rise(V3(8, 0, 0), V3(14, 0, 0)) + unroll('spine1', V3(16, 0, 0), 53),
        'spine2': [(0, ra('spine2'), 's')] + rise(V3(9, -2, 0), V3(16, 0, 0)) + unroll('spine2', V3(18, 0, 0), 56),
        'spine3': [(0, ra('spine3'), 's')] + rise(V3(10, -3, 2), V3(14, 0, 0)) + unroll('spine3', V3(16, 0, 0), 59),
        'neck': [(0, ra('neck'), 'i')] + rise(V3(10, -2, 0), V3(-15, 0, 0)) + unroll('neck', V3(35, 0, 0), 62),
        'head': [(0, ra('head'), 'i'), (20, V3(-14, 0, 0), 's'), (24, V3(-14, 0, 0), ('q', 2)), (26, V3(-12, 22, -6), 's'),
                 (35, V3(-12, 22, -6), ('q', 4)), (39, V3(-25, 8, 0), 's'), (42, V3(-25, 8, 0), ('q', 5)), (47, V3(30, 0, 0), 's'),
                 (65, V3(30, 0, 0), ('q', 4)), (69, V3(22, -24, 9), 's'), (75, rb('head'), 's')],
    }
    for side, s in SIDES:
        n = f'shoulder_{side}'
        keys[n] = [(0, ra(n), 's'), (20, ra(n) + V3(0, -s * 3, -s * 3), 's'), (31, ra(n) + V3(0, -s * 3, -s * 3), ('q', 4)),
                   (35, V3(0, -s * 2, -s * 16), 's'), (56, V3(0, -s * 2, -s * 16), 's'), (66, rb(n), 's')]
    for n, k in keys.items():
        addrot(p, n, keyed(f, k))
    # tremor: a faint shiver in the stare, stronger while it holds the squat / the folded pose
    tr = float(keyed(f, [(0, 0, 's'), (18, 0.4, 's'), (31, 0.4, 's'), (39, 1.0, 's'), (50, 1.0, 's'), (66, 0, 's'), (N, 0, 's')]))
    addrot(p, 'head', V3(jitter(f, 151, 2.0, 13), jitter(f, 152, 2.0, 13), jitter(f, 153, 1.5, 13)) * tr)
    addrot(p, 'neck', V3(jitter(f, 154, 1.2, 11), 0, jitter(f, 155, 1.0, 11)) * tr)
    addrot(p, 'spine3', V3(jitter(f, 156, 1.0, 9), jitter(f, 157, 0.8, 9), 0) * tr)
    # head knot: wakes first (irregular jerks) and swells during the stare
    k = float(keyed(f, [(0, 0, 's'), (4, 1, 's'), (50, 1, 's'), (N, 0, 's')]))
    addrot(p, 'knotA', ra('knotA') * (1 - f / N) + V3(jitter(f, 141, 6, 9), jitter(f, 142, 6, 9), 0) * k)
    addrot(p, 'knotB', ra('knotB') * (1 - f / N) + V3(0, jitter(f, 143, 6, 9), jitter(f, 144, 6, 9)) * k)
    sw = float(keyed(f, [(0, 0, 's'), (14, 1, 's'), (26, 1, 's'), (40, 0, 's'), (N, 0, 's')]))
    p['scale']['knotA'] = 1.0 + 0.07 * sw
    p['scale']['knotB'] = 1.0 + 0.06 * sw
    # ---- hips: stay seated through the stare, snap up into a squat over the feet,
    # snap the legs straight (hips high, torso hanging), unroll, settle
    ho = keyed(f, [(0, A['hips_off'], 's'), (35, A['hips_off'], ('q', 4)), (39, V3(0, -0.33, -0.86), 's'),
                   (42, V3(0, -0.33, -0.86), ('q', 5)), (47, V3(0, -0.10, -0.30), 's'), (50, V3(0, -0.10, -0.30), 's'),
                   (58, V3(0, -0.02, -0.13), 's'), (66, V3(0, 0.012, -0.08), 's'), (70, V3(0, 0.012, -0.095), 's'),
                   (75, B['hips_off'], 's')])
    p['hips_off'] = V3(*ho)
    # ---- legs: feet stay planted, then snap back to the stance one after the other
    for side, s, t0 in (('L', 1.0, 42), ('R', -1.0, 45)):
        fa, fb = A['feet'][side], B['feet'][side]
        st = float(keyed(f, [(0, 0, 's'), (t0, 0, ('q', 4)), (t0 + 4, 1.0, 's'), (N, 1.0, 's')]))
        lift = math.sin(math.pi * st) if 0 < st < 1 else 0.0
        ball = fa['ball'] + (fb['ball'] - fa['ball']) * st + V3(0, 0, 0.09 * lift)
        heel = float(keyed(f, [(0, 0, 's'), (35, 0, ('q', 4)), (39, 18, 's'), (N, 0, 's')]))
        p['feet'][side] = {'ball': ball, 'yaw': fa['yaw'] + (fb['yaw'] - fa['yaw']) * st,
                           'pitch': heel * (1 - st) + 25 * lift, 'toe': 15 * lift}
        pole_a = qarm(A['rot']['hips']) @ Vector(tuple(A['pole'][side]))
        pole_b = qarm(B['rot']['hips']) @ Vector(tuple(B['pole'][side]))
        pw = keyed(f, [(0, V3(*pole_a), 's'), (35, V3(*pole_a), ('q', 4)), (39, V3(s * 0.3, -1.0, 0.3), 's'),
                       (42, V3(s * 0.3, -1.0, 0.3), ('q', 5)), (47, V3(-s * 0.1, -1.0, 0.0), 's'), (68, V3(*pole_b), 's')])
        p['pole'][side] = hips_frame(p, pw)
    # ---- arms: the hands lift off the knees and snap down onto the floor (IK, planted while it
    # pushes itself up), then let go and swing into the hanging stance (IK weight -> 0)
    p['arm_ik'] = {}
    w = float(keyed(f, [(0, 1, 's'), (51, 1, 's'), (60, 0, 's'), (N, 0, 's')]))
    pl = float(keyed(f, [(0, 0, 's'), (31, 0, ('q', 4)), (35, 1, 's'), (51, 1, 's'), (60, 0, 's'), (N, 0, 's')]))
    for side, s in SIDES:
        ia = A['arm_ik'][side]
        plant = V3(s * 0.48, -1.0, 0.2)
        wr = keyed(f, [(0, ia['wrist'], 's'), (31, ia['wrist'], ('q', 2)), (33, V3(s * 0.3, -1.0, 0.45), 's'), (35, plant, 's'),
                       (51, plant, 's'), (60, V3(s * 0.42, -0.3, 0.6), 's')])
        el = keyed(f, [(0, ia['elbow'], 's'), (31, ia['elbow'], ('q', 1)), (32, V3(s * 0.5, -0.5, 1.2), 's'),
                       (35, V3(s * 0.75, -0.85, 0.85), 's')])
        if w > 0:
            p['arm_ik'][side] = {'wrist': V3(*wr), 'elbow': V3(*el), 'w': w}
        for n in (f'upper_arm_{side}', f'forearm_{side}'):
            p['aim'][n] = B['aim'][n].copy()
        ha = keyed(f, [(0, A['aim'][f'hand_{side}'], 's'), (31, A['aim'][f'hand_{side}'], ('q', 4)),
                       (35, V3(s * 0.3, -1.0, -0.5), 's'), (51, V3(s * 0.3, -1.0, -0.5), 's'), (61, B['aim'][f'hand_{side}'], 's')])
        p['aim'][f'hand_{side}'] = V3(*ha)
        if pl > 0.0:
            p.setdefault('knuckle_floor', {})[side] = KNUCKLE_FLOOR - (KNUCKLE_FLOOR - 0.08) * pl
        tw = float(keyed(f, [(0, 0, 's'), (1, 0, ('q', 2)), (3, 1.0, 's'), (5, 1.0, 's'), (12, 0.3, 's'), (31, 0.3, 's'), (35, 0, 's')]))
        for g, sp in (('A', -14), ('B', 14)):
            for kk, m in ((1, 0.6), (2, 1.0), (3, 1.2)):
                n = f'finger{g}{kk}_{side}'
                splay = V3(sp * (kk == 1) - 10 * m, -s * 6 * m, 0)
                fk = keyed(f, [(0, ra(n), 's'), (31, ra(n), ('q', 4)), (35, splay, 's'), (51, splay, 's'), (63, rb(n), 's')])
                addrot(p, n, fk + V3(8, s * 16, 0) * m * tw)
    return p


ANIMS = [
    # name, frames (last frame index), loop, pose fn, stride (m per cycle)
    ('idle', IDLE_N, True, pose_idle, 0.0),
    ('walk', WALK_N, True, pose_walk, WALK_STRIDE),
    ('run', RUN_N, True, pose_run, RUN_STRIDE),
    ('peek', PEEK_N, False, pose_peek, 0.0),
    ('scream', SCREAM_N, False, pose_scream, 0.0),
    ('lunge', LUNGE_N, False, pose_lunge, 0.0),
    ('sleep', SLEEP_N, True, pose_sleep, 0.0),
    ('wake', WAKE_N, False, pose_wake, 0.0),
]


# =============================================================================
# keying
# =============================================================================
SCALE_BONES = ('head', 'knotA', 'knotB')


def bake_action(rig, arm, name, nframes, fn):
    stats = {}
    rots = {n: [] for n in BONE_NAMES}
    locs = []
    scls = {n: [] for n in SCALE_BONES}
    tips = []
    for f in range(nframes + 1):
        basis, P = solve(rig, fn(f), stats=stats)
        for n in BONE_NAMES:
            if n == 'root':
                continue
            loc, rot, scl = basis[n].decompose()
            q = np.array(rot)
            if rots[n] and np.dot(q, rots[n][-1]) < 0:
                q = -q
            rots[n].append(q)
            if n == 'hips':
                locs.append(np.array(loc))
            if n in SCALE_BONES:
                scls[n].append(np.array(scl))
        tips.append({side: (P[f'fingerA3_{side}'] @ Vector((0, rig.length[f'fingerA3_{side}'], 0))).copy() for side, _ in SIDES})
    act = bpy.data.actions.new(name)
    frames = np.arange(nframes + 1, dtype=float)

    def put(path, idx, vals, group):
        fc = act.fcurves.new(path, index=idx, action_group=group)
        fc.keyframe_points.add(len(vals))
        co = np.empty(2 * len(vals))
        co[0::2] = frames
        co[1::2] = vals
        fc.keyframe_points.foreach_set('co', co)
        fc.keyframe_points.foreach_set('interpolation', [1] * len(vals))   # LINEAR
        fc.update()

    for n in BONE_NAMES:
        if n == 'root':
            continue
        arr = np.array(rots[n])
        for i in range(4):
            put(f'pose.bones["{n}"].rotation_quaternion', i, arr[:, i], n)
    arr = np.array(locs)
    for i in range(3):
        put('pose.bones["hips"].location', i, arr[:, i], 'hips')
    for n in SCALE_BONES:
        arr = np.array(scls[n])
        for i in range(3):
            put(f'pose.bones["{n}"].scale', i, arr[:, i], n)
    act.use_frame_range = True
    act.frame_start = 0
    act.frame_end = nframes
    act.use_fake_user = True
    return act, stats, tips


def qa_action(arm, ob, act, nframes):
    """deformed-mesh extents per frame (floor / ceiling checks)"""
    arm.animation_data.action = act
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    zmin, zmax = (9.0, -1, ''), (-9.0, -1, '')
    ymin = 9.0
    me = ob.data
    dom = {}
    for v in me.vertices:
        if v.groups:
            g = max(v.groups, key=lambda gg: gg.weight)
            dom[v.index] = ob.vertex_groups[g.group].name
    for f in range(0, nframes + 1, 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        eo = ob.evaluated_get(dg)
        m = eo.to_mesh()
        co = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get('co', co)
        eo.to_mesh_clear()
        co = co.reshape(-1, 3)
        lo, hi = co[:, 2].min(), co[:, 2].max()
        if lo < zmin[0]:
            zmin = (lo, f, dom.get(int(np.argmin(co[:, 2])), '?'))
        if hi > zmax[0]:
            zmax = (hi, f, dom.get(int(np.argmax(co[:, 2])), '?'))
        ymin = min(ymin, co[:, 1].min())
    return zmin, zmax, ymin


# =============================================================================
def main():
    arm, ob, ntri = build_scene()
    rig = Rig(arm)
    # rest-pose sanity
    b, P = solve(rig, new_pose(), floor_fix=False)
    maxdev = max((P[n].to_translation() - rig.rest[n].to_translation()).length for n in BONE_NAMES)
    log(f'rest-pose solver round trip: max joint deviation {maxdev * 1000:.2f} mm')
    report = {'triangles': ntri, 'anims': []}
    if DO_ANIM:
        arm.animation_data_create()
        acts = []
        for name, n, loop, fn, stride in ANIMS:
            act, stats, tips = bake_action(rig, arm, name, n, fn)
            acts.append((act, n))
            msg = (f'{name}: {n} frames = {n / FPS:.3f} s, loop={loop}, stride={stride} m, '
                   f'ik clamp {stats.get("ik_clamp", 0) * 100:.1f} cm, elbow fix {stats.get("elbow_fix", 0):.0f} deg, finger curl fix {stats.get("finger_curl", 0):.0f} deg, '
                   f'lowest finger joint {stats.get("finger_low", 0):.3f} m')
            if DO_QA:
                zmin, zmax, ymin = qa_action(arm, ob, act, n)
                msg += (f' | mesh z min {zmin[0]:.3f} (f{zmin[1]} {zmin[2]}), max {zmax[0]:.3f} (f{zmax[1]} {zmax[2]}), '
                        f'most forward y {ymin:.2f}')
            if name == 'lunge':
                t = tips[-1]
                msg += ' | final fingertips ' + ', '.join(f'{k}: ({v.x:.2f}, {v.y:.2f}, {v.z:.2f})' for k, v in t.items())
            log(msg)
            report['anims'].append(msg)
        arm.animation_data.action = None
        for act, n in acts:
            tr = arm.animation_data.nla_tracks.new()
            tr.name = act.name
            st = tr.strips.new(act.name, 0, act)
            st.name = act.name
            tr.mute = False
        bpy.context.scene.frame_set(0)
    # reset pose
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)
    if SAVE_BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE_BLEND))
        log('saved', SAVE_BLEND)
    if DO_EXPORT:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT')
        arm.select_set(True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.gltf(
            filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
            export_texcoords=False, export_normals=True, export_tangents=False,
            export_materials='EXPORT', export_vertex_color='MATERIAL',
            export_skins=True, export_influence_nb=4, export_all_influences=False, export_def_bones=False,
            export_animations=DO_ANIM, export_animation_mode='ACTIONS', export_frame_range=False,
            export_force_sampling=True, export_frame_step=1, export_anim_slide_to_zero=False,
            export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=True,
            export_reset_pose_bones=True, export_rest_position_armature=True, export_anim_single_armature=True,
            export_morph=False, export_cameras=False, export_lights=False, export_extras=False)
        log('exported', OUT, f'{os.path.getsize(OUT) / 1024:.0f} KiB')
    log('done')


main()
