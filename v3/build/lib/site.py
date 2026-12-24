"""What a building site has: the fence with its black cloth, the lamps on their masts, heaps, puddles, the ruts the trucks leave."""
import math
import numpy as np
from .mesh import Part, box, tube, lathe, sphere, grid, polygon, quad, flat, smooth, join, unit, dense
V = 'vtx'


def fence(F, zf=lambda x, y: 0.0, seed=12, gap=None, gate=None, h=2.75, w0=3.5):
    """Panels of steel on concrete feet, black cloth tied to them, along the points F. gap (x, y, r): panels there are left out; gate: there they are bars and no cloth."""
    rg = np.random.default_rng(seed); F = np.asarray(F, float); fr, cl, ft = [], [], []
    for a, b in zip(F, F[1:]):
        L = np.linalg.norm(b - a); m = max(1, round(L / w0)); d = (b - a) / L; nn = np.array([-d[1], d[0]])
        for i in range(m):
            p, q = a + d * L * i / m, a + d * L * (i + 1) / m; w = L / m; mid = (p + q) / 2
            if gap is not None and np.hypot(*(mid - gap[:2])) < gap[2]: continue
            bars = gate is not None and np.hypot(*(mid - gate[:2])) < gate[2]; tip = rg.normal(0, .02); z0 = zf(*p) - .06; z1 = zf(*q) - .06; P = lambda t, z: np.r_[p + d * (.06 + t * (w - .12)) + nn * tip * z, z0 + (z1 - z0) * t + .12 + z]
            fr += [tube([P(k, 0), P(k, 1.0), P(k, 2.0), P(k, h)], .024, 5, 'steel') for k in (0, 1)] + [tube([P(0, z), P(1, z)], .02, 4, 'steel', caps=False) for z in (h - .03, .12)]
            if bars: fr += [tube([P(t, .12), P(t, 1.4), P(t, h - .03)], .012, 4, 'steel', caps=False) for t in np.linspace(.04, .96, 24)]
            else: ph, am = rg.uniform(0, 6), rg.uniform(.03, .10); c = grid(lambda u, v: tuple(np.array([P(u_, .16 + v_ * (h - .25)) for u_, v_ in zip(u, v)]).T + np.r_[nn, 0][:, None] * (am * np.sin(math.pi * u) * np.sin(math.pi * v) + .02 * np.sin(u * 19 + ph) * v)), 10, 5, 'scrim', uv=False); c.UV = None; c.N = None; cl.append(smooth(c, 60))
            f = box(-.36, -.12, 0, .36, .12, .15, 'concrete', bevel=.02); f.rot('z', math.atan2(nn[1], nn[0])); ft.append(f.move(p[0], p[1], z0 + .05))
    out = []
    for L, m in ((fr, 'steel'), (cl, 'scrim'), (ft, 'concrete')):
        if L: q = join(L, m); q.UV = None; q.bake = V; out.append(q)
    return out


def flood(sc, x, y, z, tx, ty, tz, c=(12500, 13600, 15200), k=1.0, a=(24, 46), foot=-.4, room='site', arm=.9, glow=.05, mast=True):
    """A lamp on a mast at (x, y), or hung from the steel, its head at z, turned on (tx, ty, tz)."""
    d = unit(np.array([tx - x, ty - y, tz - z], float)); s = unit(np.array([-d[1], d[0], 0])); t = np.linspace(0, 1, 12); P = [tube([(x, y, foot + (z - foot) * q) for q in t], np.interp(t, [0, 1], [.13, .075]), 9, 'galv', bake=V), box(-arm, -.09, z - .06, arm, .09, z + .06, 'iron', bake=V).rot('z', math.atan2(s[1], s[0])).move(x, y, 0), lathe([(.36, 0), (.36, .03), (.16, .10), (.15, .5)], 14, 'galv', bake=V).move(x, y, 0)]
    if not mast: P = [P[1]] + [tube([(x + s[0] * o, y + s[1] * o, z), (x + s[0] * o, y + s[1] * o, z + .9)], .02, 6, 'galv', bake=V) for o in (-.7, .7)]
    for o in (-.6, 0, .6):
        h = [box(-.24, -.10, -.17, .24, .08, .17, 'iron', .02, bake=V), flat(quad((.21, .085, -.14), (-.21, .085, -.14), (-.21, .085, .14), (.21, .085, .14), 'tube_light', bake=V))]; pi = math.asin(d[2]); [q.rot('x', pi).rot('z', math.atan2(d[1], d[0]) - math.pi / 2).move(x + s[0] * o + d[0] * .16, y + s[1] * o + d[1] * .16, z + d[2] * .16) for q in h]; P += h
    sc.add(P, room); sc.spot((x + d[0] * .5, y + d[1] * .5, z + d[2] * .5), d, tuple(v * k for v in c), *a, r=.45, glow=glow)


def ruts(path, zf, w=2.6, seed=3, mat='tracks'):
    """Where the trucks go in and out."""
    rg = np.random.default_rng(seed); R = dense(np.asarray(path, float), .8); d = unit(np.gradient(R, axis=0)); n = np.c_[-d[:, 1], d[:, 0]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; W = np.array([-1, -.68, -.36, 0, .36, .68, 1]) * w; e = [np.convolve(rg.normal(0, .55, len(R) + 4), np.ones(3) / 3, 'valid')[:len(R)] for _ in range(2)]; w_ = np.repeat(W[None], len(R), 0); w_[:, 0] += e[0]; w_[:, -1] += e[1]; w_[[0, -1]] *= .5; X = R[:, None] + n[:, None] * w_[:, :, None]; Z = zf(X[:, :, 0], X[:, :, 1]) + .022; k = np.arange((len(R) - 1) * 6); r, c = k // 6, k % 6; a = r * 7 + c
    p = Part(np.c_[X.reshape(-1, 2), Z.ravel()], np.concatenate([np.c_[a, a + 8, a + 1], np.c_[a, a + 7, a + 8]]), mat, UV=np.stack([np.repeat(s[:, None], 7, 1), w_ + 2.6], 2).reshape(-1, 2)); p = smooth(p, 80); p = p if p.N[:, 2].mean() > 0 else p.flip(); p.bake = 'lm'; return p


class Heaps:
    """Mounds of what came down. (x, y, half width, half depth, height, turn)"""
    def __init__(s, L, seed=8):
        s.L = [(*m, i) for i, m in enumerate(L)]; r = np.random.default_rng(seed); s.ph = r.uniform(0, 6.28, (len(L), 8))
    def one(s, m, x, y):
        cx, cy, a, b, h, t, i = m; p = s.ph[i]; c, q = math.cos(t), math.sin(t); u = ((x - cx) * c + (y - cy) * q) / a; v = (-(x - cx) * q + (y - cy) * c) / b; an = np.arctan2(v, u); d = np.hypot(u, v) / (1 + .13 * np.sin(3 * an + p[0]) + .09 * np.sin(5 * an + p[1]) + .05 * np.sin(9 * an + p[2])); k = np.clip(1 - d, 0, 1)
        return h * (k ** 1.25) * (1 + .20 * np.sin(x * 1.3 + p[3]) * np.sin(y * 1.1 + p[4]) + .10 * np.sin(x * 3.1 + p[5]) * np.sin(y * 2.7 + p[6])) + np.where(d < 1, .05 * np.sin(x * 7 + p[7]) * np.sin(y * 6.3) * k, -.35 * (d - 1))
    def __call__(s, x, y): x, y = np.asarray(x, float), np.asarray(y, float); return np.maximum(0, np.max([s.one(m, x, y) for m in s.L], 0))
    def parts(s, mat='debris_', nr=15, na=46):
        out = []
        for m in s.L:
            cx, cy, a, b, h, t, i = m; c, q = math.cos(t), math.sin(t)
            def f(u, v): r = 1.12 * (1 - v); an = u * math.tau; X, Y = r * a * np.cos(an), r * b * np.sin(an); x, y = cx + X * c - Y * q, cy + X * q + Y * c; return x, y, s.one(m, x, y)
            p = grid(f, na, nr, mat, uv=False, bake=V); p.V = p.V; p.UV = None; from .mesh import weld; p = weld(p, 1e-4); p = smooth(p, 75); p = p if p.N[:, 2].mean() > 0 else p.flip(); p.bake = V; out.append(p)
        return out
    def scatter(s, n, r, spread=.25, floor=.015):
        """Places on and round them: x, y, z and the way up."""
        w = np.array([m[2] * m[3] * (1 + .5 * m[4]) for m in s.L]); k = r.choice(len(s.L), n, p=w / w.sum()); a = r.uniform(0, math.tau, n); d = np.sqrt(r.random(n)) * (1.0 + spread * np.abs(r.normal(0, 1, n))); M = np.array([m[:6] for m in s.L])[k]; X, Y = d * M[:, 2] * np.cos(a), d * M[:, 3] * np.sin(a); c, q = np.cos(M[:, 5]), np.sin(M[:, 5]); x, y = M[:, 0] + X * c - Y * q, M[:, 1] + X * q + Y * c; z = s(x, y); e = .12; N = unit(np.c_[-(s(x + e, y) - s(x - e, y)) / (2 * e), -(s(x, y + e) - s(x, y - e)) / (2 * e), np.ones(n)]); return np.c_[x, y, z], N


def puddle(x, y, a, b, t=0, seed=0, z=.012, mat='puddle'):
    r = np.random.default_rng(seed); n = 40; q = np.arange(n) * math.tau / n; k = 1 + .16 * np.sin(2 * q + r.uniform(0, 6)) + .12 * np.sin(3 * q + r.uniform(0, 6)) + .07 * np.sin(5 * q + r.uniform(0, 6)) + .04 * np.sin(9 * q + r.uniform(0, 6)); X, Y = a * k * np.cos(q), b * k * np.sin(q); p = polygon([np.c_[x + X * math.cos(t) - Y * math.sin(t), y + X * math.sin(t) + Y * math.cos(t)]], z, mat); p.bake = V; return p
