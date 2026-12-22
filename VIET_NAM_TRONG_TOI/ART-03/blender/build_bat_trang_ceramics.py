"""ART-03: five Bat Trang glaze-family vessels (preliminary artistic reconstructions).

Run:  blender --background --python blender/build_bat_trang_ceramics.py -- [--no-render] [--draft]

Each vessel is one closed revolved profile (underside, foot, outer wall, lip, inner wall, floor),
so it is hollow and watertight by construction. Decoration is painted into textures with numpy so
it survives GLB export. Men lam follows reference 1, men ran follows reference 2 (interpreted,
not copied).
"""
import bpy, bmesh, math, sys, shutil, time
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
TEX, EXP = ROOT / "textures", ROOT / "exports"
PREVIEW = EXP / "previews"
BLEND = ROOT / "blender" / "ART-03_Bat_Trang_Ceramics.blend"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DRAFT = "--draft" in ARGS
RENDER = "--no-render" not in ARGS
TW, TH = 2048, 2048
TAU = 2 * math.pi
V_FOOT, V_OUT = 0.04, 0.80  # texture v: underside/foot | outer wall | lip + inside


# ------------------------------------------------------------------ profiles
def catmull(pts, n=24):
    p = [np.array(pts[0], float)] + [np.array(q, float) for q in pts] + [np.array(pts[-1], float)]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2])
    return np.array(out)


def arclen(p):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])


def resample(p, step):
    s = arclen(p)
    t = np.linspace(0, s[-1], max(int(s[-1] / step) + 1, 2))
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], axis=1)


def inward(p):
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return np.stack([-d[:, 1], d[:, 0]], axis=1)


class Vessel:
    """Profile data plus metric helpers for the outer wall (s = arc length from the foot, m)."""

    def __init__(self, spec):
        self.__dict__.update(spec)
        self.outer = resample(catmull(self.profile), self.step)
        self.s = arclen(self.outer)
        self.L = self.s[-1]
        self.H = self.outer[-1, 1]

    def r_at(self, s):
        return np.interp(s, self.s, self.outer[:, 0])

    def s_at_z(self, z):  # profiles are monotonic in z
        return float(np.interp(z, self.outer[:, 1], self.s))

    def full_profile(self):
        t, o = self.wall, self.outer
        rf, H = o[0, 0], self.H
        rec, fw = 0.008, 0.012
        under = np.array([(0, rec), (rf - fw - 0.004, rec), (rf - fw, rec - 0.002)])
        foot = np.array([(rf - fw, rec - 0.002), (rf - fw + 0.002, 0.0008), (rf - fw + 0.004, 0),
                         (rf - 0.003, 0), (rf - 0.0008, 0.0008), (rf, 0.0030)])
        outer = o[o[:, 1] > 0.0035]
        R = o[-1, 0]
        a = np.linspace(0, math.pi, 10)[1:-1]
        lip = np.stack([R - t / 2 + t / 2 * np.cos(a), H + t / 2 * np.sin(a)], axis=1)
        inner = (o + inward(o) * t)[::-1]
        floor_z = rec + t
        inner = resample(inner[(inner[:, 1] > floor_z + 0.004) & (inner[:, 0] > 0.008)], self.step * 2.5)
        r0 = inner[-1, 0]
        floor = np.array([(r0 * 0.9, floor_z), (r0 * 0.5, floor_z - 0.0005), (0, floor_z - 0.001)])
        parts = [("under", under), ("foot", foot), ("outer", outer), ("lip", lip),
                 ("inner", np.concatenate([inner, floor]))]
        pts = np.concatenate([p for _, p in parts])
        tags = np.concatenate([[n] * len(p) for n, p in parts])
        return pts, tags


def wobble(theta, z, ph):
    """Relative radius error of a hand-thrown pot. Same for both walls, so thickness holds."""
    return (0.0045 * np.sin(2 * theta + 7 * z + ph) + 0.0025 * np.sin(3 * theta - 17 * z + 2 * ph)
            + 0.0010 * np.sin(7 * theta + 41 * z) + 0.0009 * np.sin(71 * z + theta))


def build_mesh(v):
    prof, tags = v.full_profile()
    N = v.segments
    theta = np.arange(N) / N * TAU
    nrm = -inward(prof)
    rings = prof[1:-1]  # the two ends are single pole vertices
    verts = np.zeros((len(rings), N, 3))
    for i, (r, z) in enumerate(rings):
        tag = tags[i + 1]
        R, Z = np.full(N, r), np.full(N, z)
        if tag == "outer":
            s = v.s_at_z(z)
            d = v.relief(theta, np.full(N, s))
            R, Z = R + d * nrm[i + 1, 0], Z + d * nrm[i + 1, 1]
        R = R * (1 + wobble(theta, z, v.phase))
        if z > v.H - 0.03:
            Z = Z + 0.0005 * np.sin(2 * theta + v.phase) * (z - v.H + 0.03) / 0.03
        verts[i] = np.stack([R * np.cos(theta), R * np.sin(theta), Z], axis=1)
    co = [(0, 0, prof[0, 1])] + verts.reshape(-1, 3).tolist() + [(0, 0, prof[-1, 1])]
    top = len(co) - 1

    # v coordinate per profile point
    lens = arclen(prof)
    vv = np.zeros(len(prof))
    io = np.where(tags == "outer")[0]
    first, last = io[0], io[-1]
    vv[:first] = lens[:first] / lens[first] * V_FOOT
    vv[io] = V_FOOT + np.array([v.s_at_z(z) for z in prof[io, 1]]) / v.L * (V_OUT - V_FOOT)
    vv[last + 1:] = vv[last] + (lens[last + 1:] - lens[last]) / (lens[-1] - lens[last]) * (1 - vv[last])

    faces, uvs, mats = [], [], []
    deep_z = v.H - v.deep

    def slot(i):  # face strip between profile point i and i+1
        a, b = tags[i], tags[i + 1]
        if a == "foot" or b == "foot":
            return 1
        if v.metal and ("lip" in (a, b) or (a == "outer" and prof[i, 1] > v.H - v.metal)):
            return 3
        if a == "inner" and prof[i, 1] < deep_z:
            return 2
        return 0

    idx = lambda i, j: 1 + (i - 1) * N + j % N
    for i in range(len(prof) - 1):
        for j in range(N):
            u0, u1 = j / N, (j + 1) / N
            if i == 0:
                faces.append((0, idx(1, j + 1), idx(1, j)))
                uvs.append([((u0 + u1) / 2, vv[0]), (u1, vv[1]), (u0, vv[1])])
            elif i == len(prof) - 2:
                faces.append((idx(i, j), idx(i, j + 1), top))
                uvs.append([(u0, vv[i]), (u1, vv[i]), ((u0 + u1) / 2, vv[i + 1])])
            else:
                faces.append((idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)))
                uvs.append([(u0, vv[i]), (u1, vv[i]), (u1, vv[i + 1]), (u0, vv[i + 1])])
            mats.append(slot(i))

    me = bpy.data.meshes.new(v.name + "_Mesh")
    me.from_pydata(co, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([c for f in uvs for c in f], np.float32).ravel())
    me.polygons.foreach_set("material_index", np.array(mats, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.update()
    assert not me.validate(), v.name + ": mesh needed repair"
    return me


# ------------------------------------------------------------------ painting
class Paint:
    """One float layer over the outer wall. Shapes are given in metres around (theta0, s0)."""

    def __init__(self, v, fill=0.0):
        self.v = v
        self.a = np.full((TH, TW), fill, np.float32)

    def row(self, s):
        return (V_FOOT + s / self.v.L * (V_OUT - V_FOOT)) * TH

    def to_px(self, th0, s0, pts):
        s = s0 + pts[:, 1]
        x = (th0 + pts[:, 0] / self.v.r_at(s)) / TAU * TW
        return x, self.row(s)

    def line(self, th0, s0, pts, width, val):
        pts = np.asarray(pts, float)
        d = arclen(pts)
        if d[-1] == 0:
            return
        t = np.linspace(0, d[-1], int(d[-1] / 0.00045) + 2)
        p = np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], axis=1)
        x, y = self.to_px(th0, s0, p)
        w = np.broadcast_to(width, len(d)) if np.ndim(width) else None
        wt = np.interp(t, d, w) if w is not None else np.full(len(t), width)
        ry = np.maximum(wt / 2 / self.v.L * (V_OUT - V_FOOT) * TH, 0.7)
        rx = np.maximum(wt / 2 / (TAU * self.v.r_at(s0 + p[:, 1])) * TW, 0.7)
        for cx, cy, a, b in zip(x, y, rx, ry):
            x0, x1 = int(math.floor(cx - a)), int(math.ceil(cx + a)) + 1
            y0, y1 = max(int(cy - b), 0), min(int(cy + b) + 2, TH)
            if y1 <= y0:
                continue
            xs, ys = np.arange(x0, x1), np.arange(y0, y1)
            m = ((xs - cx) / a) ** 2 + ((ys[:, None] - cy) / b) ** 2 <= 1
            yy, xx = np.nonzero(m)
            self.a[ys[yy], xs[xx] % TW] = val

    def fill(self, th0, s0, pts, val):
        pts = np.asarray(pts, float)
        closed = np.vstack([pts, pts[:1]])
        d = arclen(closed)
        t = np.linspace(0, d[-1], max(int(d[-1] / 0.0015), len(pts)) + 1)
        p = np.stack([np.interp(t, d, closed[:, 0]), np.interp(t, d, closed[:, 1])], axis=1)
        x, y = self.to_px(th0, s0, p)
        x0, x1 = int(x.min()), int(x.max()) + 2
        y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 2, TH)
        if y1 <= y0:
            return
        X = np.arange(x0, x1)[None, :] + 0.5
        Y = np.arange(y0, y1)[:, None] + 0.5
        inside = np.zeros((y1 - y0, x1 - x0), bool)
        for i in range(len(x) - 1):
            if y[i] == y[i + 1]:
                continue
            cross = (y[i] > Y) != (y[i + 1] > Y)
            inside ^= cross & (X < x[i] + (Y - y[i]) / (y[i + 1] - y[i]) * (x[i + 1] - x[i]))
        yy, xx = np.nonzero(inside)
        self.a[y0 + yy, (x0 + xx) % TW] = val

    def band(self, s0, width, val):
        y0, y1 = int(self.row(s0 - width / 2)), int(self.row(s0 + width / 2)) + 1
        self.a[max(y0, 0):y1] = val


def bez(*p, n=20):
    t = np.linspace(0, 1, n)[:, None]
    q = [np.array(x, float) for x in p]
    while len(q) > 1:
        q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
    return q[0]


def rot(pts, ang):
    c, s = math.cos(ang), math.sin(ang)
    return np.asarray(pts) @ np.array([[c, s], [-s, c]])


def leaf_shape(length, width, bend=0.0, n=14):
    t = np.linspace(0, 1, n)
    w = width / 2 * np.sin(math.pi * t ** 0.8)
    mid = bend * length * t * t
    x = t * length
    return np.concatenate([np.stack([x, mid + w], 1), np.stack([x, mid - w], 1)[::-1][1:-1]])


def outlined(P, th, s, pts, fill, edge, w):
    P.fill(th, s, pts, fill)
    P.line(th, s, np.vstack([pts, pts[:1]]), w, edge)


def feather(length, width, bend):
    """Serrated acanthus-like leaf."""
    t = np.linspace(0, 1, 28)
    w = width / 2 * np.sin(math.pi * t ** 0.75) * (0.62 + 0.38 * np.abs(np.sin(t * 3.5 * math.pi)))
    mid = bend * length * t * t
    x = t * length
    return np.concatenate([np.stack([x, mid + w], 1), np.stack([x, mid - w], 1)[::-1][1:-1]])


def circle(R, n=28):
    a = np.linspace(0, TAU, n)
    return np.stack([np.cos(a), np.sin(a)], 1) * R


def petal(length, width, curl):
    """Narrow root, broad rounded tip: a chrysanthemum / peony petal."""
    t = np.linspace(0, math.pi / 2, 8)
    up = bez((0, 0), (0.35, 0.18), (0.55, 0.52), (0.82, 0.50))
    up = np.vstack([up, np.stack([0.82 + 0.18 * np.sin(2 * t), 0.50 * np.cos(t)], 1)])
    shape = np.vstack([up, (up * (1, -1))[::-1][1:-1]])
    shape = shape * (length, width)
    shape[:, 1] += curl * length * (shape[:, 0] / length) ** 2
    return shape


def blossom(P, th, s, R, rng):
    """Chrysanthemum head: rounded petals in layers, blue at the root and white at the tip."""
    small = R < 0.02
    P.fill(th, s, circle(R * 0.80), 0.93)
    turn = rng.uniform(0, TAU)
    layers = ((11, 1.0), (7, 0.60)) if small else ((17, 1.0), (15, 0.80), (12, 0.60), (9, 0.42))
    for layer, (n, k) in enumerate(layers):
        for i in range(n):
            a = turn + TAU * i / n + layer * 0.19 + rng.uniform(-0.06, 0.06)
            L = R * k * rng.uniform(0.90, 1.08)
            w = TAU * L * 0.80 / n * 1.20
            curl = 0.10 if layer < 3 else 0.22
            outlined(P, th, s, rot(petal(L, w, curl), a), 0.05, 0.80, 0.0008 if small else 0.0011)
            if not small:
                P.fill(th, s, rot(petal(L * 0.68, w * 0.55, curl), a), 0.34 + 0.07 * layer)
                for side in (-1, 0, 1):  # brush veins
                    vein = [(L * 0.30, side * w * 0.07), (L * 0.62, side * w * 0.19 + L * 0.04),
                            (L * 0.83, side * w * 0.27 + L * 0.07)]
                    P.line(th, s, rot(vein, a), 0.0006, 0.75)
    outlined(P, th, s, circle(R * 0.14), 0.35, 0.95, 0.0010)
    if not small:
        for i in range(7):
            P.line(th, s, rot([(R * 0.07, 0), (R * 0.07 + 0.0008, 0)], TAU * i / 7), 0.0020, 0.05)


def lotus(P, th, s, R):
    """Side view of a lotus bloom: a fan of pointed petals."""
    P.fill(th, s + R * 0.25, circle(R * 0.70), 0.93)
    for ang, L, w in ((-0.15, .85, .34), (math.pi + 0.15, .85, .34), (0.35, .95, .36), (math.pi - 0.35, .95, .36),
                      (0.85, 1.05, .38), (math.pi - 0.85, 1.05, .38), (math.pi / 2, 1.2, .44)):
        outlined(P, th, s, rot(leaf_shape(R * L, R * w), ang), 0.06, 0.88, 0.0011)
        P.fill(th, s, rot(leaf_shape(R * L * 0.7, R * w * 0.5), ang), 0.45)
        P.line(th, s, rot([(R * L * 0.15, 0), (R * L * 0.85, 0)], ang), 0.0008, 0.85)
    for x in np.linspace(-0.5, 0.5, 5):
        P.line(th, s, bez((0, -R * 0.1), (x * R, -R * 0.45), (x * R * 1.7, -R * 0.2)), 0.0018, 0.07)


def scroll(P, th, s, R, turn, rng, val=0.08, width=0.0018):
    """Vine curl dressed with serrated leaves."""
    t = np.linspace(0, 1, 46)
    a = turn * t * 1.55 * TAU + rng.uniform(0, TAU)
    rad = R * (1 - 0.78 * t)
    pts = np.stack([rad * np.cos(a), rad * np.sin(a)], 1)
    P.line(th, s, pts, width, val)
    for k in range(2, 42, 3):
        out = math.atan2(pts[k, 1], pts[k, 0])
        for side, size in ((out - turn * 0.55, 0.46), (out + math.pi + turn * 0.9, 0.30)):
            L = R * size * (1 - 0.45 * t[k]) * rng.uniform(0.8, 1.2)
            P.fill(th, s, rot(feather(L, L * 0.52, 0.45 * turn), side) + pts[k], val)
            if L > 0.008:
                P.line(th, s, rot([(L * 0.1, 0), (L * 0.55, L * 0.08 * turn), (L * 0.85, L * 0.3 * turn)], side) + pts[k], 0.0006, 0.6)


def paint_blue_white(v, P, rng):
    sz, r = v.s_at_z, v.r_at
    lo, hi = sz(0.030), sz(0.262)
    P.a[int(P.row(lo)):int(P.row(hi))] = 0.93
    rows = np.linspace(lo + 0.018, hi - 0.040, 8)
    for k, s in enumerate(rows):
        n = max(int(TAU * r(s) / 0.043), 8)
        for i in range(n):
            th = TAU * (i + 0.5 * (k % 2)) / n + rng.uniform(-0.04, 0.04)
            scroll(P, th, s + rng.uniform(-0.006, 0.006), rng.uniform(0.020, 0.025), 1 if (i + k) % 2 else -1, rng)
        for i in range(n * 3):  # leaf sprigs and dots in the gaps
            th, y = TAU * (i + rng.uniform(0, 1)) / (n * 3), s + rng.uniform(0.008, 0.022)
            P.fill(th, y, rot(feather(rng.uniform(0.009, 0.014), 0.006, 0.4), rng.uniform(0, TAU)), 0.10)
            P.line(th + 0.05, y - 0.012, [(0, 0), (0.0008, 0)], 0.0028, 0.15)
    # long undulating stems on top of the curls, edged dark so they read
    for k, z in enumerate((0.070, 0.125, 0.180)):
        x = np.linspace(0, TAU, 400)
        s = sz(z)
        for width, val in ((0.0062, 0.93), (0.0028, 0.05)):
            for i in range(len(x) - 1):
                seg = [(0, 0.022 * math.sin(6 * x[i] + 2 * k)), ((x[i + 1] - x[i]) * r(s), 0.022 * math.sin(6 * x[i + 1] + 2 * k))]
                P.line(x[i], s, seg, width, val)
    for i in range(4):
        th = TAU * i / 4
        blossom(P, th, sz(0.108), 0.062, rng)
        lotus(P, th + TAU / 8, sz(0.150), 0.034)
        blossom(P, th + TAU / 8, sz(0.064), 0.027, rng)
        blossom(P, th + 0.30, sz(0.190), 0.025, rng)
    # cloud-collar lappets hanging over the shoulder
    top, n = sz(0.262), 10
    for i in range(n):
        th = TAU * i / n
        w = TAU * r(top - 0.025) / n * 0.50
        half = bez((w, 0), (w * 1.15, -0.026), (w * 0.45, -0.014), (w * 0.50, -0.032))
        half = np.vstack([half, bez((w * 0.50, -0.032), (w * 0.55, -0.047), (0.004, -0.040), (0, -0.056))])
        shape = np.vstack([half, (half * (-1, 1))[::-1]])
        outlined(P, th, top, shape, 0.10, 0.92, 0.0032)
        P.line(th, top, shape * (0.83, 0.83), 0.0012, 0.88)
        for sgn in (-1, 1):
            scroll(P, th + sgn * w * 0.42 / r(top), top - 0.015, 0.010, sgn, rng, val=0.88, width=0.0012)
        blossom(P, th, top - 0.028, 0.0115, rng)
        lotus(P, th + TAU / n / 2, top - 0.020, 0.012)
    for z, w in ((0.028, 0.0028), (0.033, 0.0012), (0.262, 0.0030), (0.267, 0.0012), (0.272, 0.0028), (0.306, 0.0028)):
        P.band(sz(z), w, 0.92)
    # lotus-petal collar above the foot
    s0, L, n = sz(0.004), sz(0.027) - sz(0.004), 24
    for i in range(n):
        pet = rot(leaf_shape(L, TAU * r(s0) / n * 0.95), math.pi / 2)
        outlined(P, TAU * i / n, s0, pet, 0.45, 0.95, 0.0018)
        outlined(P, TAU * i / n, s0, pet * (0.6, 0.72), 0.08, 0.85, 0.0010)
        P.line(TAU * i / n, s0, [(0, 0.002), (0, L * 0.6)], 0.0012, 0.92)
    # shoulder flower band
    s, n = sz(0.2890), 9
    for i in range(n):
        th = TAU * i / n
        blossom(P, th, s, 0.0155, rng)
        for side in (-1, 1):
            scroll(P, th + side * 0.29, s, 0.014, side, rng, val=0.85, width=0.0014)
    # lower neck: upright fleur finials over a dense floral collar
    base, n = sz(0.309), 6
    P.a[int(P.row(base)):int(P.row(base + 0.021))] = 0.75
    for i in range(n * 3):
        scroll(P, TAU * i / (n * 3), base + 0.0105, 0.0100, 1 if i % 2 else -1, rng, val=0.06, width=0.0012)
    P.band(base + 0.022, 0.0018, 0.92)
    for i in range(n):
        th = TAU * i / n
        s0 = base + 0.022
        half = bez((0, 0), (0.030, 0.004), (0.030, 0.030), (0.008, 0.032))
        half = np.vstack([half, bez((0.008, 0.032), (0.026, 0.046), (0.012, 0.062), (0.0, 0.078))])
        shape = np.vstack([half, (half * (-1, 1))[::-1]])
        outlined(P, th, s0, shape, 0.55, 0.92, 0.0024)
        P.line(th, s0, shape * (0.80, 0.86) + (0, 0.003), 0.0012, 0.08)
        for sgn in (-1, 1):
            curl = bez((0, 0.006), (sgn * 0.022, 0.012), (sgn * 0.020, 0.034), (sgn * 0.008, 0.024))
            P.line(th, s0, curl, 0.0022, 0.95)
            P.line(th, s0, curl * 0.62 + (0, 0.032), 0.0018, 0.06)
            P.fill(th, s0, rot(feather(0.014, 0.008, 0.3 * sgn), math.pi / 2 - sgn * 0.9) + (sgn * 0.004, 0.050), 0.93)
        blossom(P, th, s0 + 0.023, 0.0092, rng)
        t2 = th + TAU / n / 2
        for sgn in (-1, 1):
            P.line(t2, s0, bez((0, 0), (sgn * 0.018, 0.006), (sgn * 0.016, 0.028), (0, 0.030)), 0.0030, 0.95)
            P.line(t2, s0, bez((0, 0.012), (sgn * 0.010, 0.014), (sgn * 0.009, 0.024), (sgn * 0.003, 0.021)), 0.0016, 0.9)
        P.fill(t2, s0, rot(leaf_shape(0.030, 0.011), math.pi / 2) + (0, 0.020), 0.95)
    # top of neck: hanging ruyi-shaped pendants
    top, n = sz(v.H - v.metal), 6
    for i in range(n):
        th = TAU * i / n + 0.2
        w = TAU * r(top - 0.02) / n * 0.49
        half = bez((w, 0), (w * 1.1, -0.040), (w * 0.35, -0.022), (w * 0.30, -0.050))
        half = np.vstack([half, bez((w * 0.30, -0.050), (w * 0.3, -0.066), (0.003, -0.060), (0, -0.082))])
        shape = np.vstack([half, (half * (-1, 1))[::-1]])
        outlined(P, th, top, shape, 0.90, 0.95, 0.003)
        P.line(th, top, shape * (0.84, 0.82) + (0, -0.002), 0.0016, 0.08)
        for sgn in (-1, 1):
            scroll(P, th + sgn * w * 0.45 / r(top), top - 0.018, 0.012, sgn, rng, width=0.0012)
            scroll(P, th, top - 0.040 - 0.006 * sgn, 0.0065, sgn, rng, width=0.0010)
        blossom(P, th, top - 0.020, 0.0130, rng)
        P.fill(th, top, rot(leaf_shape(0.020, 0.008), -math.pi / 2) + (0, -0.086), 0.9)
        t2 = th + TAU / n / 2
        P.line(t2, top, [(0, 0), (0, -0.020)], 0.0016, 0.9)
        lotus(P, t2, top - 0.030, 0.0085)
    P.band(top - 0.002, 0.003, 0.95)


def paint_landscape(v, P, rng):
    """Crackle vase: rim scallops, neck leaves, landscape belly and base panels (reference 2)."""
    sz, r = v.s_at_z, v.r_at
    P.band(sz(v.H - 0.002), 0.005, 0.95)
    n = 16
    for i in range(n):
        w = TAU * r(sz(v.H - 0.015)) / n / 2
        P.line(TAU * i / n, sz(v.H - 0.013), bez((-w, 0.004), (-w * .5, -0.010), (w * .5, -0.010), (w, 0.004)), 0.0016, 0.8)
    for z in (0.384, 0.338, 0.332, 0.214, 0.205, 0.186, 0.052, 0.014, 0.008):
        P.band(sz(z), 0.0021, 0.82)
    # six tall leaves on the neck
    base, L = sz(0.215), sz(0.305) - sz(0.215)
    for i in range(6):
        th = TAU * i / 6 + 0.15
        w = TAU * r(base) / 6 * 0.40
        t = np.linspace(0, 1, 40)
        half = w * (1 - t) ** 0.55 * (1 + 0.07 * np.abs(np.sin(t * 34)))
        narrow = np.minimum(1, r(base + t * L) / r(base) * 1.6)
        shape = np.vstack([np.stack([half * narrow, t * L], 1), np.stack([-half * narrow, t * L], 1)[::-1]])
        outlined(P, th, base, shape, 0.10, 0.85, 0.0017)
        P.line(th, base, [(0, 0), (0, L * 0.93)], 0.0016, 0.85)
        for k in np.linspace(0.04, 0.80, 15):
            hw = np.interp(k + 0.1, t, half * narrow) * 0.92
            for sgn in (-1, 1):
                P.line(th, base, [(0, k * L), (sgn * hw, (k + 0.10) * L)], 0.0008, 0.6)
    # little cloud scrolls on the shoulder
    for i in range(5):
        a = np.linspace(0, 1, 30) * 2.6 * math.pi
        curl = np.stack([np.cos(a), np.sin(a)], 1) * (0.008 * (1 - a / a[-1] * 0.8))[:, None]
        for k in range(4):
            P.line(TAU * i / 5, sz(0.1955), curl + ((k - 1.5) * 0.014, 0), 0.0012, 0.75)

    def wash(th, s, w, h, val):  # ragged ink blob
        a = np.linspace(0, TAU, 40)
        k = 1 + rng.uniform(-0.18, 0.18, 40)
        P.fill(th, s, np.stack([np.cos(a) * w * k, np.sin(a) * h * k], 1), val)

    def pine(th, s, h, lean):
        trunk = bez((0, 0), (lean * 0.035, h * 0.3), (-lean * 0.02, h * 0.6), (lean * 0.04, h))
        P.line(th, s, trunk, np.linspace(0.011, 0.003, len(trunk)), 0.80)
        for k in (7, 10, 13, 16, 19):
            x, y = trunk[k]
            for sgn in (-1, 1):
                L = rng.uniform(0.022, 0.050) * (1 - k / 40)
                tip = (x + sgn * L, y + rng.uniform(-0.004, 0.012))
                P.line(th, s, [(x, y), tip], 0.0026, 0.75)
                for c in range(2):
                    cx, cy = tip[0] - sgn * c * 0.015, tip[1] + 0.004
                    wash(th + cx / r(s + cy), s + cy, 0.015, 0.008, 0.28)
                    for q in np.linspace(0.05, 0.95, 11):
                        ang = q * math.pi
                        P.line(th, s, [(cx, cy - 0.003), (cx + 0.016 * math.cos(ang), cy - 0.003 + 0.011 * math.sin(ang))], 0.0007, 0.9)

    def house(th, s, w):
        outlined(P, th, s, np.array([(-w, 0), (w, 0), (w, w * .55), (-w, w * .55)]), 0.05, 0.85, 0.0013)
        roof = np.array([(-w * 1.3, w * .5), (w * 1.3, w * .5), (w * .7, w * 1.15), (-w * .7, w * 1.15)])
        outlined(P, th, s, roof, 0.30, 0.9, 0.0015)
        for x in np.linspace(-w, w, 11):
            P.line(th, s, [(x * .75, w * 1.12), (x * 1.2, w * .53)], 0.0007, 0.7)
        for x in (-w * .5, w * .35):
            P.fill(th, s, np.array([(x, 0), (x + w * .28, 0), (x + w * .28, w * .36), (x, w * .36)]), 0.75)

    def mountain(th, s, w, h):
        x = np.linspace(-w, w, 24)
        y = h * np.maximum(0, 1 - (x / w) ** 2) * (0.65 + 0.35 * np.abs(np.sin(x / w * 7 + rng.uniform(0, 3))))
        P.fill(th, s, np.vstack([np.stack([x, y], 1), [(w * .6, -0.006), (-w * .6, -0.006)]]), 0.38)
        P.line(th, s, np.stack([x, y], 1), 0.0018, 0.78)

    for side in (0, 1):
        th = side * math.pi - math.pi / 2 - 0.55
        pine(th, sz(0.075), 0.11, 1)
        for i in range(4):  # rocks
            x = 0.012 + i * 0.022
            rock = bez((-0.020, 0), (-0.012, 0.028), (0.014, 0.030), (0.022, 0))
            outlined(P, th + x / r(sz(0.07)), sz(0.064 + 0.004 * (i % 2)), rock, 0.22, 0.85, 0.0018)
            P.line(th + x / r(sz(0.07)), sz(0.066), rock * 0.6, 0.0022, 0.55)
        house(th + 0.36, sz(0.102), 0.021)
        house(th + 0.70, sz(0.099), 0.015)
        for dx, h in ((0.60, 0.062), (0.73, 0.048)):  # palms
            s = sz(0.115)
            P.line(th + dx, s, bez((0, 0), (0.006, h * .4), (-0.003, h * .8), (0.002, h)), 0.0030, 0.85)
            for a in np.linspace(-0.35, math.pi + 0.35, 8):
                frond = bez((0, h), (0.012 * math.cos(a), h + 0.014 * math.sin(a) + 0.004),
                            (0.022 * math.cos(a), h + 0.016 * math.sin(a) - 0.006))
                P.line(th + dx, s, frond, np.linspace(0.0032, 0.0006, len(frond)), 0.85)
        for i in range(14):  # shore foliage
            wash(th + rng.uniform(0.1, 0.95), sz(rng.uniform(0.086, 0.102)), rng.uniform(0.008, 0.016), 0.006,
                 rng.uniform(0.35, 0.75))
        mountain(th + 0.90, sz(0.158), 0.060, 0.026)
        mountain(th + 1.38, sz(0.152), 0.045, 0.018)
        for i in range(9):  # water
            x, y, w = th + rng.uniform(0.9, 2.0), sz(rng.uniform(0.066, 0.125)), rng.uniform(0.012, 0.032)
            P.line(x, y, [(-w, 0), (0, 0.0012), (w, 0)], 0.0011, 0.45)
        bx, by = th + 1.62, sz(0.092)
        P.fill(bx, by, np.array([(-0.020, 0.004), (0.022, 0.004), (0.011, -0.004), (-0.012, -0.004)]), 0.82)
        P.fill(bx, by, np.array([(-0.002, 0.006), (0.010, 0.024), (0.011, 0.007)]), 0.55)
        P.line(bx, by, [(-0.002, 0.004), (-0.002, 0.028)], 0.0012, 0.85)
        for i, (dx, z) in enumerate(((1.45, .150), (1.53, .143), (1.60, .155))):
            P.line(th + dx, sz(z), [(-0.006, 0.003), (-0.002, 0), (0, 0.0015), (0.002, 0), (0.006, 0.003)], 0.0011, 0.8)
        pine(th + 2.45, sz(0.078), 0.085, -1)
        for k, x in enumerate((-0.02, 0.0, 0.022)):
            rock = bez((-0.022, 0), (-0.012, 0.024), (0.014, 0.026), (0.024, 0))
            outlined(P, th + 2.45 + x / r(sz(0.07)), sz(0.066 + 0.004 * (k % 2)), rock, 0.25, 0.8, 0.0017)
    # base: framed petal panels with a small knot inside
    s0, n = sz(0.016), 12
    h = sz(0.049) - s0
    for i in range(n):
        w = TAU * r(s0 + h / 2) / n * 0.45
        frame = np.vstack([bez((-w, 0), (-w, h * .9), (-w * .3, h * .6), (0, h)),
                           bez((0, h), (w * .3, h * .6), (w, h * .9), (w, 0))])
        P.line(TAU * i / n, s0, frame, 0.0022, 0.80)
        for a in range(5):
            x, y = 0.004 * math.cos(a * TAU / 5), h * .38 + 0.004 * math.sin(a * TAU / 5)
            P.line(TAU * i / n, s0, [(x, y), (x + 0.001, y)], 0.0035, 0.6)


# ------------------------------------------------------------------ surface noise
def worley(p, cell, seed):
    """F2 - F1 distance (metres) of a jittered-grid Voronoi, evaluated on 3D surface points."""
    q = p / cell
    base = np.floor(q).astype(np.int64)
    f1 = np.full(len(p), 9.0, np.float32)
    f2 = f1.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + (dx, dy, dz)
                h = (c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ seed)
                jit = np.stack([((h * m) % 10007) / 10007 for m in (31, 57, 101)], 1)
                d = np.linalg.norm(c + jit - q, axis=1).astype(np.float32)
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d))
                f1 = np.where(near, d, f1)
    return (f2 - f1) * cell


def vnoise(p, cell, seed):
    """Smooth 3D value noise in 0..1 (seamless around the pot)."""
    q = p / cell
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(p), np.float32)
    for c in range(8):
        o = np.array([(c >> 0) & 1, (c >> 1) & 1, (c >> 2) & 1])
        k = i + o
        h = ((k[:, 0] * 374761393 + k[:, 1] * 668265263 + k[:, 2] * 2147483647 + seed * 1013) & 0x7fffffff)
        h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
        w = np.prod(np.where(o, f, 1 - f), axis=1)
        out += w * ((h % 65521) / 65521).astype(np.float32)
    return out


def surface_points(v, w, h):
    """3D position of every texel centre of a w x h grid over the whole UV square."""
    vv = (np.arange(h) + 0.5) / h
    s = np.clip((vv - V_FOOT) / (V_OUT - V_FOOT), 0, 1) * v.L
    r, z = v.r_at(s), np.interp(s, v.s, v.outer[:, 1])
    inside = vv > V_OUT
    k = (vv[inside] - V_OUT) / (1 - V_OUT)
    z[inside] = v.H * (1 - k)
    r[inside] = np.maximum(np.interp(z[inside], v.outer[:, 1], v.outer[:, 0]) - v.wall, 0.01)
    th = (np.arange(w) + 0.5) / w * TAU
    P = np.stack([r[:, None] * np.cos(th), r[:, None] * np.sin(th), np.repeat(z[:, None], w, 1)], 2)
    return P.reshape(-1, 3), np.repeat(s[:, None], w, 1), np.repeat(z[:, None], w, 1)


def save_image(name, rgb, data=False):
    img = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0], alpha=False)
    if data:
        img.colorspace_settings.name = "Non-Color"
    a = np.ones((*rgb.shape[:2], 4), np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw = str(TEX / (name + ".png"))
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def mix(a, b, t):
    return a + (np.asarray(b, np.float32) - a) * t[..., None]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def textures(v, rng):
    pts, s, z = surface_points(v, TW, TH)
    sh = (TH, TW)
    n_big = vnoise(pts, 0.055, v.seed).reshape(sh)
    n_mid = vnoise(pts, 0.014, v.seed + 1).reshape(sh)
    n_fine = vnoise(pts, 0.0028, v.seed + 2).reshape(sh)
    col = np.ones((*sh, 3), np.float32) * np.array(v.base, np.float32)
    col *= (1 + 0.07 * (n_big - 0.5) + 0.035 * (n_mid - 0.5))[..., None]
    rough = v.rough + 0.07 * (n_mid - 0.5) + 0.03 * (n_fine - 0.5)
    height = 0.00012 * n_mid + 0.000025 * n_fine  # metres: faint orange-peel

    specks = smooth(0.80, 0.88, vnoise(pts, 0.0016, v.seed + 3).reshape(sh)) * smooth(0.55, 0.75, n_mid)
    if v.kind in ("lam", "ran"):
        P = Paint(v)
        (paint_blue_white if v.kind == "lam" else paint_landscape)(v, P, rng)
        ink = P.a
        for _ in range(1 if v.kind == "lam" else 2):  # brush bleed under the glaze
            ink = (2 * ink + np.roll(ink, 1, 0) + np.roll(ink, -1, 0) + np.roll(ink, 1, 1) + np.roll(ink, -1, 1)) / 6
        ink = np.clip(ink * (0.72 + 0.40 * n_mid + 0.16 * n_fine), 0, 1)
        mid, deep = ((0.36, 0.52, 0.74), (0.055, 0.095, 0.30)) if v.kind == "lam" else ((0.39, 0.45, 0.47), (0.085, 0.14, 0.21))
        tone = mix(np.ones((*sh, 3), np.float32) * np.array(mid, np.float32), deep, smooth(0.45, 0.95, ink))
        col = col + (tone - col) * smooth(0.0, 0.5, ink)[..., None]
        col = mix(col, (0.2, 0.17, 0.12), specks * (0.25 if v.kind == "lam" else 0.45))
    if v.kind == "ran":
        warp = np.stack([vnoise(pts, 0.011, 40 + i) - 0.5 for i in range(3)], 1)
        q = pts + warp * 0.0050
        big = worley(q, 0.019, 11).reshape(sh)
        fine = worley(q + warp * 0.002, 0.0052, 12).reshape(sh)
        c1 = 1 - smooth(0.00006, 0.00036, big)
        c2 = (1 - smooth(0.00004, 0.00028, fine)) * smooth(0.25, 0.55, n_mid + 0.15)
        col = mix(col, (0.30, 0.22, 0.13), np.clip(c1 * (0.20 + 0.35 * n_big) + c2 * 0.24, 0, 0.45))
        rough += 0.06 * np.maximum(c1, c2)
        height -= 0.00005 * c1 + 0.000025 * c2
    if v.kind == "nau":
        streak = vnoise(pts * (1, 1, 0.14), 0.012, 21).reshape(sh)
        col = mix(col, (0.45, 0.20, 0.055), smooth(0.52, 0.80, streak) * 0.75)
        col = mix(col, (0.075, 0.032, 0.015), smooth(0.45, 0.80, n_big))
        thin = np.exp(-((z - v.H) / 0.008) ** 2) + sum(np.exp(-((s - v.s_at_z(g)) / 0.0035) ** 2) for g in v.grooves)
        col = mix(col, (0.52, 0.28, 0.10), np.clip(thin, 0, 1) * 0.65)
        col = mix(col, (0.72, 0.45, 0.19), specks * 0.5)
        # glaze stops in an uneven drip line above the foot, showing the clay body
        th = np.arctan2(pts[:, 1], pts[:, 0]).reshape(sh)
        edge = 0.030 + 0.006 * np.sin(3 * th + 1) + 0.004 * np.sin(7 * th) + 0.010 * (n_big - 0.5)
        bare = (1 - smooth(edge - 0.0008, edge + 0.0008, z)) * (np.arange(TH)[:, None] < V_OUT * TH)
        bead = np.exp(-((z - edge - 0.0025) / 0.0022) ** 2)
        col = mix(col, (0.07, 0.03, 0.015), bead * 0.6)
        col = mix(col, (0.55, 0.40, 0.28), bare * 1.0)
        col *= (1 + bare * 0.30 * (n_fine - 0.5))[..., None]
        rough = np.where(bare > 0.5, 0.82, rough)
        height += 0.0007 * bead - 0.0003 * bare
    if v.kind == "ngoc":
        th = np.arctan2(pts[:, 1], pts[:, 0]).reshape(sh) % TAU
        outside = np.arange(TH)[:, None] < V_OUT * TH
        d = v.relief(th, s) * outside
        dn = v.relief(th, s + 0.0035) * outside
        pool = np.clip((dn - d) / 0.0012, 0, 1)                   # glaze gathers below ridges
        ridge = smooth(0.0016, 0.0042, d)                          # and thins on them
        col = mix(col, (0.27, 0.47, 0.34), smooth(0.35, 0.80, n_big) * 0.6)
        col = mix(col, (0.13, 0.31, 0.22), pool * 1.0)
        col = mix(col, (0.66, 0.79, 0.66), ridge * 0.65 + np.exp(-((z - v.H) / 0.004) ** 2) * 0.6)
        depth_in = np.clip((v.H - z) / v.H, 0, 1) * (~outside)
        col = mix(col, (0.24, 0.45, 0.33), depth_in * 0.7)
        cloud = vnoise(pts, 0.006, 33).reshape(sh)
        col *= (1 + 0.09 * (cloud - 0.5))[..., None]
        col = mix(col, (0.30, 0.30, 0.18), specks * 0.3)
    if v.kind == "trang":
        col = mix(col, (0.89, 0.84, 0.72), smooth(0.45, 0.85, n_big) * 0.45)
        th = np.arctan2(pts[:, 1], pts[:, 0]).reshape(sh) % TAU
        groove = np.clip(-v.relief(th, s) / 0.0009, 0, 1) * (np.arange(TH)[:, None] < V_OUT * TH)
        col = mix(col, (0.76, 0.74, 0.62), groove * 0.55)
        col = mix(col, (0.55, 0.46, 0.32), specks * 0.18)

    dy, dx = np.gradient(height)
    r_row = np.sqrt(pts[:, 0] ** 2 + pts[:, 1] ** 2).reshape(sh)
    mx = TAU * r_row / TW
    my = v.L / ((V_OUT - V_FOOT) * TH)
    nx, ny = -dx / mx, -dy / my
    n = np.stack([nx, ny, np.ones(sh)], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    orm = np.stack([np.ones(sh), np.clip(rough, 0.04, 1), np.zeros(sh)], 2)
    return (save_image(f"{v.key}_basecolor", col),
            save_image(f"{v.key}_roughness", orm, data=True),
            save_image(f"{v.key}_normal", n * 0.5 + 0.5, data=True))


# ------------------------------------------------------------------ materials
def material(name, color=None, rough=0.3, metal=0.0, coat=0.0, maps=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if color:
        b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["IOR"].default_value = 1.5
    if maps:
        def tex(img):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = img
            return t
        nt.links.new(tex(maps[0]).outputs["Color"], b.inputs["Base Color"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(tex(maps[1]).outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex(maps[2]).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ specs
def grooves(s, centres, depth=0.0011, width=0.0022):
    return sum(-depth * np.exp(-((s - c) / width) ** 2) for c in centres)


def petals(th, s, s0, s1, n, h, off=0.0):
    """Raised pointed petals pointing from s0 towards s1 (s1 may be below s0)."""
    u = ((th + off) / TAU * n) % 1 * 2 - 1
    t = (s - s0) / (s1 - s0)
    w = np.clip(1 - np.clip(t, 0, 1) ** 2, 0, 1) ** 0.7 * 0.96
    inside = (t >= 0) & (t <= 1)
    edge = np.clip((w - np.abs(u)) / 0.22, 0, 1)
    fade = np.clip(t / 0.15, 0, 1)
    dome = np.sqrt(edge) * (0.7 + 0.3 * edge)
    rib = 0.35 * np.exp(-(u / 0.07) ** 2) * np.clip((0.85 - t) * 4, 0, 1)
    return h * (dome + rib * edge) * fade * inside


def specs():
    none = lambda self, th, s: np.zeros_like(s)

    def rim_relief(self, th, s):  # blue and white: embossed metal mount seen on reference 1
        start = self.s_at_z(self.H - self.metal)
        on = smooth(start - 0.0012, start + 0.0012, s)
        scallop = 0.0007 * np.abs(np.sin(th * 14 + np.sin((s - start) * 500) * 1.6)) * np.abs(np.sin((s - start) * 420))
        return on * (0.0016 + scallop + 0.0009 * np.exp(-((s - start - 0.003) / 0.002) ** 2))

    def celadon_relief(self, th, s):
        sz = self.s_at_z
        a = petals(th, s, sz(0.020), sz(0.108), 14, 0.0036)
        b = petals(th, s, sz(0.020), sz(0.082), 14, 0.0027, TAU / 28)
        band = grooves(s, [sz(0.119), sz(0.127)], 0.0010, 0.0016)
        return np.maximum(a, b) + band

    def brown_relief(self, th, s):
        return grooves(s, [self.s_at_z(g) for g in self.grooves], 0.0015, 0.0024)

    def white_relief(self, th, s):
        sz = self.s_at_z
        d = grooves(s, [sz(0.062), sz(0.070), sz(0.262), sz(0.269)], 0.0009, 0.0019)
        d = d + 0.0014 * np.exp(-((s - sz(0.2655)) / 0.0016) ** 2)
        lo, hi = sz(0.012), sz(0.058)
        u = (th / TAU * 20) % 1 * 2 - 1
        t = (s - lo) / (hi - lo)
        w = np.clip(1 - np.clip(t, 0, 1) ** 2, 0, 1) ** 0.6 * 0.9
        line = np.exp(-((np.abs(u) - w) / 0.11) ** 2) * ((t >= 0) & (t <= 1.02))
        return d - 0.0009 * line

    common = dict(metal=0.0, deep=0.10, step=0.0025, segments=160, grooves=(), relief_fn=none)
    out = [
        dict(key="men_lam", name="ART03_01_MenLam", kind="lam", file="men-lam", coll="COLLECTION_01_BLUE_WHITE",
             mat="M_Glaze_Blue_White", base=(0.885, 0.905, 0.895), rough=0.13, coat=0.6, wall=0.007, seed=101,
             phase=0.4, metal=0.022, relief_fn=rim_relief, pos=(0.0, 0.16), deep=0.09, segments=192,
             profile=[(0.092, 0.0), (0.108, 0.018), (0.140, 0.062), (0.155, 0.125), (0.146, 0.195),
                      (0.110, 0.255), (0.070, 0.294), (0.052, 0.330), (0.045, 0.390), (0.047, 0.455),
                      (0.054, 0.510), (0.061, 0.545)]),
        dict(key="men_ran", name="ART03_02_MenRan", kind="ran", file="men-ran", coll="COLLECTION_02_CRACKLE",
             mat="M_Glaze_Crackle", base=(0.845, 0.790, 0.650), rough=0.17, coat=0.55, wall=0.0065, seed=202,
             phase=2.1, pos=(-0.31, 0.03),
             profile=[(0.078, 0.0), (0.083, 0.020), (0.108, 0.055), (0.130, 0.110), (0.127, 0.158),
                      (0.100, 0.195), (0.062, 0.220), (0.045, 0.252), (0.0405, 0.295), (0.0415, 0.345),
                      (0.050, 0.378), (0.072, 0.400)]),
        dict(key="men_nau", name="ART03_03_MenNau", kind="nau", file="men-nau", coll="COLLECTION_03_BROWN",
             mat="M_Glaze_Brown", base=(0.20, 0.080, 0.027), rough=0.10, coat=0.7, wall=0.008, seed=303,
             phase=4.0, pos=(-0.50, -0.20), relief_fn=brown_relief, grooves=(0.196, 0.205, 0.068), deep=0.07,
             profile=[(0.082, 0.0), (0.088, 0.016), (0.118, 0.060), (0.140, 0.125), (0.136, 0.180),
                      (0.110, 0.222), (0.078, 0.244), (0.070, 0.262), (0.072, 0.276), (0.084, 0.290)]),
        dict(key="men_ngoc", name="ART03_04_MenNgoc", kind="ngoc", file="men-ngoc", coll="COLLECTION_04_CELADON",
             mat="M_Glaze_Celadon", base=(0.445, 0.645, 0.505), rough=0.11, coat=0.8, wall=0.0085, seed=404,
             phase=1.2, pos=(0.50, -0.22), relief_fn=celadon_relief, deep=0.20, step=0.0017, segments=336,
             profile=[(0.064, 0.0), (0.066, 0.014), (0.098, 0.030), (0.128, 0.058), (0.146, 0.095),
                      (0.152, 0.130), (0.157, 0.142)]),
        dict(key="men_trang", name="ART03_05_MenTrang", kind="trang", file="men-trang", coll="COLLECTION_05_WHITE",
             mat="M_Glaze_White", base=(0.915, 0.885, 0.805), rough=0.09, coat=0.7, wall=0.0065, seed=505,
             phase=5.3, pos=(0.31, 0.03), relief_fn=white_relief, segments=240, step=0.0018,
             profile=[(0.066, 0.0), (0.064, 0.022), (0.072, 0.075), (0.098, 0.160), (0.110, 0.225),
                      (0.102, 0.268), (0.068, 0.296), (0.037, 0.312), (0.033, 0.335), (0.047, 0.352)]),
    ]
    res = []
    for d in out:
        d = {**common, **d}
        fn = d.pop("relief_fn")
        v = Vessel(d)
        v.relief = fn.__get__(v)
        res.append(v)
    return res


# ------------------------------------------------------------------ scene
def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def look_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def area_light(coll, name, loc, target, energy, size, color, size_y=None):
    l = bpy.data.lights.new(name, "AREA")
    l.energy, l.size, l.color = energy, size, color
    if size_y:
        l.shape, l.size_y = "RECTANGLE", size_y
    o = bpy.data.objects.new(name, l)
    o.location = loc
    look_at(o, target)
    coll.objects.link(o)
    return o


def camera(coll, name, target, direction, dist, lens=85):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    o = bpy.data.objects.new(name, c)
    o.location = Vector(target) + Vector(direction).normalized() * dist
    look_at(o, target)
    coll.objects.link(o)
    return o


def studio(lights):
    # seamless floor-to-wall sweep, not exported
    prof = [(-3.0, 0.0), (0.45, 0.0)] + [(0.45 + 0.5 * math.sin(a), 0.5 - 0.5 * math.cos(a))
                                         for a in np.linspace(0, math.pi / 2, 16)[1:]] + [(0.95, 3.0)]
    verts = [(x, y, z - 0.0005) for y, z in prof for x in (-4, 4)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]
    me = bpy.data.meshes.new("Museum_Backdrop_Mesh")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(material("M_Museum_Backdrop", (0.050, 0.040, 0.034), rough=0.75))
    lights.objects.link(bpy.data.objects.new("Museum_Backdrop", me))
    t = (0, 0, 0.2)
    area_light(lights, "Light_Key_Warm", (-1.3, -1.3, 1.5), t, 34, 0.7, (1.0, 0.90, 0.78))
    area_light(lights, "Light_Fill_Large", (1.7, -1.4, 0.7), t, 14, 2.0, (0.93, 0.95, 1.0))
    area_light(lights, "Light_Rim", (1.1, 0.55, 1.1), t, 20, 0.4, (1.0, 0.93, 0.85))
    area_light(lights, "Light_Strip_Reflection", (-1.6, -0.35, 0.45), t, 8, 0.12, (1.0, 0.97, 0.93), size_y=1.1)
    area_light(lights, "Light_Top_Soft", (0, -0.2, 1.9), t, 10, 1.2, (1.0, 0.95, 0.9))
    w = bpy.data.worlds.new("World_Museum")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.16, 0.135, 0.115, 1)
    bg.inputs["Strength"].default_value = 1.0


def render_setup(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
    except (TypeError, RuntimeError) as e:
        print("GPU unavailable, using CPU:", e)
    scene.cycles.samples = 32 if DRAFT else 128
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.render.image_settings.file_format = "PNG"


def shoot(scene, cam, path, size):
    scene.camera = cam
    k = 0.6 if DRAFT else 1
    scene.render.resolution_x, scene.render.resolution_y = int(size[0] * k), int(size[1] * k)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ QC and export
def check(v, o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    flipped = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    vol = bm.calc_volume(signed=True)
    bvh = BVHTree.FromBMesh(bm)
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    thick = []
    for vert in bm.verts:
        r = math.hypot(vert.co.x, vert.co.y)
        if 0.06 < vert.co.z < v.H - 0.03 and r > v.r_at(v.s_at_z(vert.co.z)) - v.wall / 2 and vert.index % 37 == 0:
            n = vert.normal
            hit = bvh.ray_cast(vert.co - n * 1e-4, -n)
            if hit[0]:
                thick.append(hit[3])
    down = bvh.ray_cast(Vector((0.0005, 0.0003, v.H + 0.2)), Vector((0, 0, -1)))
    bm.free()
    q = dict(tris=sum(len(p.vertices) - 2 for p in o.data.polygons), faces=len(o.data.polygons),
             open_edges=bad, flipped_edges=flipped, volume_cm3=vol * 1e6,
             wall_min_mm=min(thick) * 1000, wall_median_mm=float(np.median(thick)) * 1000,
             inner_depth_cm=(v.H - down[0].z) * 100, dims_cm=[round(d * 100, 1) for d in o.dimensions])
    assert bad == 0 and flipped == 0 and vol > 0, f"{v.name}: bad mesh {q}"
    assert q["wall_min_mm"] > 3, f"{v.name}: wall too thin {q}"
    assert down[0].z < v.H * 0.3, f"{v.name}: not hollow {q}"
    return q


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_yup=True,
                              export_image_format="JPEG", export_image_quality=92, export_cameras=False,
                              export_lights=False, export_apply=True, export_tangents=True)


def backup():
    if "--no-backup" in ARGS:
        return
    old = [p for p in [BLEND, *EXP.glob("*.glb"), *PREVIEW.glob("*.png")] if p.exists()]
    if old:
        dst = ROOT / "backups" / time.strftime("%Y%m%d-%H%M%S")
        for p in old:
            (dst / p.parent.relative_to(ROOT)).mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst / p.relative_to(ROOT))
        print("Backed up previous outputs to", dst)


def main():
    t0 = time.time()
    for d in (TEX, EXP, PREVIEW):
        d.mkdir(parents=True, exist_ok=True)
    backup()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    vessels = specs()
    colls = {v.coll: collection(v.coll) for v in vessels}
    lights, cams = collection("COLLECTION_LIGHTING"), collection("COLLECTION_CAMERAS")
    clay = material("M_Ceramic_Clay", (0.40, 0.25, 0.15), rough=0.85)
    recess = material("M_Ceramic_Dark_Recess", (0.045, 0.035, 0.028), rough=0.35)
    metal = material("M_Metal_Rim", (0.13, 0.085, 0.042), rough=0.48, metal=1.0)
    objs, report = [], {}
    for v in vessels:
        rng = np.random.default_rng(v.seed)
        me = build_mesh(v)
        glaze = material(v.mat, rough=v.rough, coat=v.coat, maps=textures(v, rng))
        dark = recess
        if v.kind == "ngoc":  # open bowl: its whole inside is visible, keep it glazed
            dark = glaze
        for m in [glaze, clay] + ([dark] if dark is not glaze else []) + ([metal] if v.metal else []):
            me.materials.append(m)
        o = bpy.data.objects.new(v.name, me)
        colls[v.coll].objects.link(o)
        o.location = (*v.pos, 0)
        objs.append(o)
        bpy.context.view_layer.update()
        report[v.name] = check(v, o)
        report[v.name]["materials"] = [m.name for m in me.materials]
        print("built", v.name, report[v.name])

    studio(lights)
    views = {"front": (0, -1, 0.16), "side": (0, -1, 0.16), "threequarter": (0, -1, 0.36)}
    turns = {"front": 0, "side": -math.pi / 2, "threequarter": -0.67}
    shots = []
    for v, o in zip(vessels, objs):
        d = o.dimensions
        size = max(d.z * 1.0, d.x * 1.25)
        target = (v.pos[0], v.pos[1], d.z * 0.49)
        for view, direction in views.items():
            shots.append((o, view, camera(cams, f"CAM_{v.name[6:8]}_{view}", target, direction, size * 3.15)))
    hero = camera(cams, "CAM_Collection", (0.0, 0, 0.215), (0.10, -1, 0.30), 3.0, lens=75)
    scene.camera = hero

    for o in objs:
        o.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for v, o in zip(vessels, objs):
        export(EXP / f"{v.file}.glb", [o])
    for v, o in zip(vessels, objs):
        o.location = (*v.pos, 0)
    bpy.context.view_layer.update()
    export(EXP / "bat-trang-ceramics-collection.glb", objs)
    render_setup(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)

    if RENDER:
        shoot(scene, hero, PREVIEW / "collection.png", (1600, 900))
        for v, o in zip(vessels, objs):
            for other in objs:
                other.hide_render = other is not o
            for owner, view, cam in shots:
                if owner is o:
                    o.rotation_euler.z = turns[view]
                    shoot(scene, cam, PREVIEW / f"{v.file}_{view}.png", (900, 1100))
            o.rotation_euler.z = 0

    print("\n===== ART-03 REPORT =====")
    print("Preliminary artistic reconstructions. Vessels:", len(objs))
    for name, q in report.items():
        print(name, q)
    files = [BLEND, EXP / "bat-trang-ceramics-collection.glb"] + [EXP / f"{v.file}.glb" for v in vessels]
    for f in files:
        assert f.exists() and f.stat().st_size > 10000, f"missing export {f}"
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size / 1e6:.2f} MB")
    for f in files[1:]:  # export integrity: re-import each GLB
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(f))
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        want = [v.name for v in vessels] if "collection" in f.name else [v.name for v in vessels if f.stem == v.file]
        assert sorted(o.name for o in meshes) == sorted(want), f"{f.name}: {[o.name for o in meshes]}"
        print("re-import OK", f.name, [o.name for o in meshes], "images:", len(bpy.data.images))
    print(f"Done in {time.time() - t0:.0f}s")


main()
