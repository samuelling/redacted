"""Rooms: walls with openings, mouldings, columns, doors, windows, drapery, chandeliers. Metres. Rooms are given as
counter-clockwise outlines, so the inside is on the left as you go round."""
import math
import numpy as np
from .mesh import *

# profiles run from the wall out (first number) and from low to high (second)
def ogee(x0, z0, x1, z1, n=6): t = np.linspace(0, 1, n + 1); return [(x0 + (x1 - x0) * (a - math.sin(math.tau * a) / math.tau), z0 + (z1 - z0) * a) for a in t]
def cove(x0, z0, x1, z1, n=5): t = np.linspace(0, math.pi / 2, n + 1); return [(x0 + (x1 - x0) * (1 - math.cos(a)), z0 + (z1 - z0) * math.sin(a)) for a in t]
def ovolo(x0, z0, x1, z1, n=5): t = np.linspace(0, math.pi / 2, n + 1); return [(x0 + (x1 - x0) * math.sin(a), z0 + (z1 - z0) * (1 - math.cos(a))) for a in t]
def torus(x, z0, z1, r=None, n=7): r = r or (z1 - z0) / 2; t = np.linspace(-math.pi / 2, math.pi / 2, n + 1); return [(x + r * math.cos(a), (z0 + z1) / 2 + (z1 - z0) / 2 * math.sin(a)) for a in t]

def crown(s=1.0): return np.array([(0, 0), (.03, 0), (.03, .03), *ovolo(.03, .03, .09, .10), (.09, .12), (.12, .12), (.12, .24), (.14, .24), *ovolo(.14, .24, .20, .30), (.42, .30), (.42, .36), (.44, .36), *ogee(.44, .37, .56, .49), (.56, .52), (0, .52)]) * s
def small_crown(s=1.0): return np.array([(0, 0), (.02, 0), (.02, .02), *ogee(.02, .02, .10, .12), (.10, .135), (.12, .135), (.12, .16), (0, .16)]) * s
def chair(s=1.0): return np.array([(0, 0), (.012, 0), *ovolo(.012, .0, .035, .022), (.05, .03), (.05, .05), *ogee(.05, .05, .02, .075), (0, .075)]) * s
def base(h=.22): return np.array([(0, 0), (.035, 0), (.035, h * .72), *ogee(.035, h * .72, .012, h), (0, h)])
def architrave(w=.2, d=.05): return np.array([(0, 0), (0, d * .5), (w * .3, d * .5), (w * .32, d * .62), (w * .62, d * .62), (w * .64, d * .75), (w * .78, d * .75), *[(w * .78 + (w * .2) * a, d * (.75 + .45 * math.sin(a * math.pi * .5))) for a in np.linspace(0, 1, 5)], (w, d * 1.2), (w, 0)])
def frame_profile(w=.12, d=.07): return np.array([(0, .012), (w * .12, .02), (w * .2, .02), *[(w * (.2 + .35 * a), d * (.3 + .5 * math.sin(a * math.pi / 2))) for a in np.linspace(0, 1, 5)], (w * .6, d * .7), *[(w * (.6 + .3 * a), d * (.7 + .3 * math.sin(a * math.pi))) for a in np.linspace(0, 1, 6)], (w, d * .5), (w, 0)])


def facing(p, d):
    """Turn a shape so that on the whole it looks towards d."""
    return p if float((face_normals(p.V, p.F) @ np.asarray(d, float)).sum()) > 0 else p.flip()
def edges(o, closed=True): o = np.asarray(o, float); n = len(o); return [(o[i], o[(i + 1) % n]) for i in range(n if closed else n - 1)]
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def oval(cx, cy, a, b, n=72): return [(cx + a * math.cos(i * math.tau / n), cy + b * math.sin(i * math.tau / n)) for i in range(n)]


def wall(a, b, z0, z1, holes=(), bands=None, mat='plaster', depth=.35, reveal='trim', outside=False):
    """A flat wall seen from its left (inside). holes: (from a, to, z0, z1) in metres along it. bands: [(z, material below it)...]."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); xs = sorted({0.0, L, *[max(0, min(L, h[0])) for h in holes], *[max(0, min(L, h[1])) for h in holes]}); bands = bands or [(z1, mat)]; zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes], *[z for z, _ in bands]}); zs = [z for z in zs if z0 <= z <= z1]; groups = {}
    P = lambda s, z, o=0.0: (a[0] + d[0] * s - n[0] * o, a[1] + d[1] * s - n[1] * o, z)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            sm, zm = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if xs[i + 1] - xs[i] < 1e-6 or zs[j + 1] - zs[j] < 1e-6 or any(h[0] < sm < h[1] and h[2] < zm < h[3] for h in holes): continue
            m = next(k for z, k in bands if zm < z); g = groups.setdefault(m, ([], [])); o = len(g[0]); g[0].extend([P(xs[i + 1], zs[j]), P(xs[i], zs[j]), P(xs[i], zs[j + 1]), P(xs[i + 1], zs[j + 1])]); g[1].extend([(o, o + 1, o + 2), (o, o + 2, o + 3)])
    out = []
    for m, (V, F) in groups.items(): out.append(Part(V, F, m, N=np.tile([n[0], n[1], 0], (len(V), 1))))
    if depth:
        for h in holes:          # an opening that runs past the end of this piece goes on in the next: no jamb there
            s0, s1, w0, w1 = max(0.0, h[0]), min(L, h[1]), h[2], h[3]
            if s1 - s0 < 1e-6: continue
            q = [(P(s0, w1), P(s0, w1, depth), P(s1, w1, depth), P(s1, w1))]
            ends = h[4] if len(h) > 4 else (h[0] > 1e-6 or h[1] <= L + 1e-6, h[1] <= L + 1e-6)
            if ends[0]: q.append((P(s0, w0), P(s0, w0, depth), P(s0, w1, depth), P(s0, w1)))
            if ends[1]: q.append((P(s1, w0, depth), P(s1, w0), P(s1, w1), P(s1, w1, depth)))
            if w0 > z0 + .01: q.append((P(s0, w0, depth), P(s0, w0), P(s1, w0), P(s1, w0, depth)))
            for k in q: out.append(flat(quad(*k[::-1], mat=reveal)))
    return out


def runs(outline, gaps):
    """The parts of an outline left standing between door gaps, as open or closed paths. gaps: {edge: [(s0, s1)]}"""
    E = edges(outline); segs = []
    for i, (a, b) in enumerate(E):
        L = np.linalg.norm(b - a); d = (b - a) / L; s = 0.0
        for g in sorted(gaps.get(i, [])):
            if g[0] > s + 1e-4: segs.append([i, a + d * s, a + d * g[0], s < 1e-6, False])
            s = g[1]
        if s < L - 1e-4: segs.append([i, a + d * s, b, s < 1e-6, True])
    paths = []; cur = None; last = -2
    for i, p, q, st, en in segs:
        if cur is not None and st and cur[1] and i == last + 1: cur[0].append(q); cur[1] = en
        else: cur = [[p, q], en]; paths.append(cur)
        last = i
    if len(paths) > 1 and paths[-1][1] and segs[0][3] and segs[0][0] == 0 and segs[-1][0] == len(E) - 1: paths[0][0] = paths[-1][0] + paths[0][0][1:]; paths.pop()
    closed = len(paths) == 1 and not gaps
    return [(np.array(p[0][:-1] if closed else p[0]), closed) for p in paths]


def along(profile, path, closed, z, mat, step=.4, **k):
    """A moulding inside a counter-clockwise path."""
    p = dense(np.asarray(path, float)[::-1], step, closed); return sweep(profile, np.c_[p, np.full(len(p), z)], closed=closed, mat=mat, bake='vtx', **k)


def shell(outline, h, z=0.0, holes=None, floor='parquet', bands=None, wallm='plaster', ceiling='ceiling', cornice=None, cornice_mat='trim', dado=None, basem='trim', baseh=.22, depth=.35, reveal='trim', dentils=True, ceil=True, room_floor=True, step=.3):
    """A whole room's skin. holes: {edge: [(s0, s1, z0, z1)]}, those that reach the floor break the skirting."""
    o = np.asarray(outline, float); out = []; holes = holes or {}; bands = bands or ([(z + dado, 'trim'), (z + h, wallm)] if dado else [(z + h, wallm)])
    n_ = len(o); whole = lambda q: q[0] == 0 and q[1] == 9; wide = {i for i, v in holes.items() if any(whole(q) for q in v)}          # a round room's door takes several pieces whole: a jamb where the first begins and where the last ends
    for i, (a, b) in enumerate(edges(o)): out += wall(a, b, z, z + h, [(0, 9, q[2], q[3], ((i - 1) % n_ not in wide, (i + 1) % n_ not in wide)) if whole(q) else q for q in holes.get(i, ())], bands, depth=depth, reveal=reveal)
    if room_floor: out.append(polygon([o], z, floor, True))
    if ceil: out.append(polygon([o], z + h, ceiling, False))
    gaps = {i: [(q[0], q[1]) for q in v if q[2] <= z + .05] for i, v in holes.items()}; gaps = {i: v for i, v in gaps.items() if v}; gd = {i: [(q[0], q[1]) for q in v if dado and q[2] < z + dado < q[3]] for i, v in holes.items()}; gd = {i: v for i, v in gd.items() if v}
    if baseh: out += [along(base(baseh), p, c, z, basem) for p, c in runs(o, gaps)]
    if dado: out += [along(chair(1.2), p, c, z + dado - .02, 'trim') for p, c in runs(o, gd)]
    if cornice is not None:
        ch = cornice[:, 1].max(); out.append(along(cornice, o, True, z + h - ch, cornice_mat))
        if dentils and len(o) < 40: out.append(blocks(o, z + h - ch, cornice, cornice_mat))
    return out


def blocks(o, z, prof, mat, w=.10, gap=.13, big=False):
    """A row of dentils under the projecting part of a cornice."""
    s = prof[:, 1].max() / .52; x0, x1, za, zb = .12 * s, .20 * s, z + .135 * s, z + .235 * s; P = []
    for a, b in edges(o):
        L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); m = max(1, int((L - .5 * s) / ((w + gap) * s))); st = (L - .5 * s) / m; R = np.array([[d[0], n[0], 0], [d[1], n[1], 0], [0, 0, 1.0]]); one = box(-w * s / 2, x0 - .02 * s, za - z, w * s / 2, x1, zb - z, mat, skip='yZ')
        V = np.concatenate([one.V @ R.T + [a[0] + d[0] * (.25 * s + (i + .5) * st), a[1] + d[1] * (.25 * s + (i + .5) * st), z] for i in range(m)]); N = np.tile(one.N @ R.T, (m, 1)); F = np.concatenate([one.F + i * len(one.V) for i in range(m)]); P.append(Part(V, F, mat, N=N, bake='vtx'))
    return join(P, mat, 'vtx')


def place(part, a, b, s, z=0.0, out=0.0):
    """Put something modelled against a wall (x along it, y out of it, z up) at distance s along the wall a -> b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = np.array([-d[1], d[0]]); M = np.eye(4); M[:3, 0] = [d[0], d[1], 0]; M[:3, 1] = [n[0], n[1], 0]; M[:3, 3] = [a[0] + d[0] * s + n[0] * out, a[1] + d[1] * s + n[1] * out, z]; ps = part if isinstance(part, (list, tuple)) else [part]; r = [p.copy().xf(M) for p in ps]; return r if isinstance(part, (list, tuple)) else r[0]


def wall_m(a, b, s, z=0.0, out=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = np.array([-d[1], d[0]]); M = np.eye(4); M[:3, 0] = [d[0], d[1], 0]; M[:3, 1] = [n[0], n[1], 0]; M[:3, 3] = [a[0] + d[0] * s + n[0] * out, a[1] + d[1] * s + n[1] * out, z]; return M


def surround(w, h, aw=.2, d=.06, mat='trim', hood=True, z0=0.0):
    """Architrave round an opening w x h centred on x = 0, with frieze and a small cornice over it."""
    pr = architrave(aw, d); pth = [(-w / 2, 0, z0), (-w / 2, 0, h), (w / 2, 0, h), (w / 2, 0, z0)]; out = [sweep(np.c_[pr[:, 0], pr[:, 1]], dense([(x, 0, z) for x, _, z in pth], .5), mat=mat, up=(0, 1, 0), bake='vtx', flip=True)]
    if hood: out.append(box(-w / 2 - aw, 0, h + aw, w / 2 + aw, d * .7, h + aw + .17, mat, .004, bake='vtx')); c = small_crown(1.25); x = w / 2 + aw; out.append(sweep(c, dense([(x, 0, h + aw + .17), (x, d * .7, h + aw + .17), (-x, d * .7, h + aw + .17), (-x, 0, h + aw + .17)][::-1], .5), mat=mat, bake='vtx'))
    return out


def door(w, h, mat='mahogany', gold=True, t=.055, knob=1):
    """One leaf, hinged on x = 0, six raised panels, thin gilt lines and a brass knob. Lies along +x, faces both ways."""
    out = [box(0, -t / 2, .01, w, t / 2, h, mat, .004, bake='vtx')]; m = .13 * min(1, w / .9); cw = (w - 3 * m) / 2; rows = [(.16, .36), (.42, .76), (.81, .95)]
    for side in (1, -1):
        for c in range(2):
            x0 = m + c * (cw + m); x1 = x0 + cw
            for a, b in rows:
                z0, z1 = h * a, h * b; y = side * t / 2; q = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; pr = [(0, 0), (.006, .010), (.018, .013), (.03, .006), (.05, .012)]; out.append(facing(sweep(pr, q if side < 0 else q[::-1], closed=True, mat=mat, up=(0, side, 0), bake='vtx', caps=False), (0, side, 0))); out.append(box(x0 + .05, min(y, y + side * .012), z0 + .05, x1 - .05, max(y, y + side * .012), z1 - .05, mat, bake='vtx'))
                if gold: g = .012; out.append(facing(sweep([(-g, .0), (-g, .003), (0, .003)], q if side < 0 else q[::-1], closed=True, mat='gold', up=(0, side, 0), bake='vtx', caps=False), (0, side, 0)))
        if knob: k = lathe([(0, 0), (.026, 0), (.026, .006), (.011, .012), (.010, .035), (.024, .045), (.028, .058), (.02, .07), (0, .073)], 14, 'brass', bake='vtx').rot('x', -side * math.pi / 2).move(w - .07, side * t / 2, h * .39); out.append(k)
    return out


def column(h, r=.36, mat='marble', flutes=0, ionic=False, seg=36, base_mat=None):
    """A Roman Doric (or simply Ionic) column standing at the origin."""
    b = r * 1.0; out = [box(-b * 1.36, -b * 1.36, 0, b * 1.36, b * 1.36, b * .34, base_mat or mat, .006, bake='vtx')]; z = b * .34; pr = [(0, z), *torus(b * 1.12, z, z + b * .30), (b * 1.12, z + b * .34), *[(b * 1.04 + .06 * b * math.cos(a), z + b * .42 + .08 * b * math.sin(a)) for a in np.linspace(-1.4, 1.4, 4)], (b * 1.0, z + b * .54)]; z += b * .54; zc = h - b * 1.0; n = 12
    for i in range(n + 1): t = i / n; rr = r * (1 - .155 * max(0, (t - .3) / .7) ** 1.7); pr.append((rr, z + (zc - z) * t))
    rt = r * .845; pr += [(rt * 1.05, zc + b * .02), (rt * 1.05, zc + b * .08), (rt, zc + b * .1), (rt, zc + b * .4), (rt * 1.06, zc + b * .42), (rt * 1.06, zc + b * .47), *ovolo(rt * 1.08, zc + b * .49, rt * 1.4, zc + b * .70), (rt * 1.38, zc + b * .72), (0, zc + b * .72)]
    out.append(lathe(pr, seg, mat, bake='vtx', angle=50)); q = b * 1.24; out.append(box(-q, -q, zc + b * .72, q, q, h, base_mat or mat, .006, bake='vtx')); return out


def pilaster(h, w=.55, d=.12, mat='marble'):
    out = [box(-w / 2, 0, .3, w / 2, d, h - .34, mat, .004, bake='lm'), box(-w / 2 - .06, 0, 0, w / 2 + .06, d + .06, .2, mat, .005, bake='vtx'), box(-w / 2 - .03, 0, .2, w / 2 + .03, d + .03, .3, mat, .012, bake='vtx')]; pr = [(0, 0), (.02, 0), (.02, .03), (0, .04), (0, .12), *ovolo(.02, .14, .10, .22), (.13, .23), (.13, .34), (0, .34)]
    out.append(sweep(pr, [(-w / 2, 0, h - .34), (-w / 2, d, h - .34), (w / 2, d, h - .34), (w / 2, 0, h - .34)], mat=mat, bake='vtx')); out.append(box(-w / 2, 0, h - .34, w / 2, d, h, mat, bake='vtx')); return out


def picture(w, h, mat='gold', fw=.13, inner='void', d=.07):
    """A frame with its picture, centred, lying on a wall."""
    q = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]; return [facing(sweep(frame_profile(fw, d), dense(q, .5, True), closed=True, mat=mat, up=(0, 1, 0), bake='vtx', caps=False), (0, 1, 0)), quad((w / 2, .014, -h / 2), (-w / 2, .014, -h / 2), (-w / 2, .014, h / 2), (w / 2, .014, h / 2), inner, bake='vtx')]


def panel(w, h, mat='trim', d=.02, fw=.05): q = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]; return facing(sweep([(0, 0), (.0, d * .5), (fw * .3, d * .6), (fw * .5, d), (fw * .8, d * .8), (fw, 0)], dense(q, .5, True), closed=True, mat=mat, up=(0, 1, 0), bake='vtx', caps=False), (0, 1, 0))


def drape(w, h, depth=.10, folds=7, mat='drape_red', gather=0.0, seed=0, nu=None, nv=14, sway=.0):
    """A hanging curtain, w wide and h high, from z = h down to the floor, at y = 0. gather pulls its waist to x = 0 side."""
    rng = np.random.default_rng(seed); ph = rng.uniform(0, math.tau, 4); nu = nu or folds * 8
    def f(u, v):
        t = 1 - v; amp = depth * (.55 + .45 * np.minimum(1, t * 3)); a = u * folds * math.tau + .5 * np.sin(u * 9 + ph[0]) + .25 * np.sin(v * 3 + ph[1]); y = amp * (.5 + .5 * np.sin(a)) + .18 * amp * np.sin(a * 2.1 + ph[2] + v * 2); g = 1 - gather * np.exp(-((v - .36) / .16) ** 2) - gather * .55 * np.maximum(0, .36 - v) / .36; x = w * u * g + .15 * amp * np.cos(a); return x, y + sway * (1 - v), h * v
    p = grid(f, nu, nv, mat, bake='vtx', uv=False); p.UV = None; return smooth(p, 80)


def curtain(w, h, depth=.08, folds=12, mat='drape_red', seed=0, per=10, nv=26, tie=None, gather=.68):
    """A drawn curtain, w wide, z = h down to 0, hanging at y = 0 to 2 depths, facing -y: pinched at the head, folds of uneven width that wander and open towards the hem. tie: the height of a cord that draws it to its x = 0 side."""
    rng = np.random.default_rng(seed); W_ = rng.lognormal(0, .30, folds); W_ /= W_.sum(); C = np.r_[0, np.cumsum(W_)]; A = rng.uniform(.55, 1.0, folds + 1); nk = 5; Dk = np.cumsum(rng.normal(0, .010, (nk, folds + 1)), 0); Dk -= Dk[0]; Dk[:, [0, -1]] = 0; Ak = 1 + np.cumsum(rng.normal(0, .09, (nk, folds + 1)), 0); nu = folds * per
    def f(u, v):
        t = 1 - v; k = np.clip(t * (nk - 1), 0, nk - 1.001); i = k.astype(int); q = k - i; q = q * q * (3 - 2 * q); s = np.interp(u, np.linspace(0, 1, folds + 1), np.arange(folds + 1)); j = np.clip(s.astype(int), 0, folds - 1); r = s - j; mix = lambda K: (K[i, j] * (1 - q) + K[i + 1, j] * q) * (1 - r) + (K[i, j + 1] * (1 - q) + K[i + 1, j + 1] * q) * r
        x = C[j] * (1 - r) + C[j + 1] * r + mix(Dk); g = (A[j] * (1 - r) + A[j + 1] * r) * np.clip(mix(Ak), .6, 1.4); head = np.minimum(1, .34 + t * 9); a = r * math.tau; am = depth * .5 * g * head * (1 + .22 * t ** 2); y = am * (1 - np.cos(a)) + .010 * np.sin(2.3 * a + 5 * t) * t; x = x * w + .34 * am * np.sin(2 * a) * np.minimum(1, t * 6) + .12 * am * np.sin(a)
        z = h * v; y = y + .004 * np.sin(u * 31 + t * 4) * t
        if tie: e = (z - tie) / (h - tie); g = np.where(e > 0, 1 - gather * np.exp(-(np.maximum(e, 0) / .34) ** 1.6), 1 - gather + gather * .46 * np.clip(-e * (h - tie) / tie, 0, 1) ** .7); x = x * g; y = y * (1 + .55 * (1 - g)) + .05 * np.exp(-((z - tie * .72) / (tie * .34)) ** 2) * u; z = z - .10 * u ** 1.4 * np.exp(-((z - tie * 1.05) / .34) ** 2) * (z > .02)
        return x, y, z
    p = grid(f, nu, nv, mat, bake='vtx', uv=False); p.UV = None; return smooth(p, 80)


def swag(w, drop, mat='drape_red', depth=.16, folds=5, nu=26, nv=22):
    """A festoon hung between two points w apart."""
    def f(u, v):
        s = 2 * u - 1; c = 1 - s ** 2; z = -(drop * (.12 + .88 * v)) * c - .05 * v * (1 - c); y = depth * c * (.35 + .65 * np.sin(math.pi * np.minimum(1, v * .9))) + .028 * np.sin(v * folds * math.tau + 1.2 * abs(s)) * (.3 + c); return s * w / 2, y, z
    p = grid(f, nu, nv, mat, bake='vtx', uv=False); p.UV = None; return smooth(p, 80)


def fringe(path, mat='gold_silk', drop=.09, w=.018):
    """Tassels along a line of points."""
    P = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1] / w)); s = np.linspace(0, L[-1], n); q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1); one = lathe([(0, 0), (.0035, -.004), (.007, -.02), (.004, -.03), (.0075, -.05), (.0045, -drop), (0, -drop)][::-1], 5, mat); V = (one.V[None] + q[:, None]).reshape(-1, 3); return Part(V, (one.F[None] + (np.arange(n) * len(one.V))[:, None, None]).reshape(-1, 3), mat, N=np.tile(one.N, (n, 1)), bake='vtx')


def window(w=1.5, sill=.5, head=4.2, mat='trim', swagm='drape_red', panes=(3, 6), drapes=True, glass='night', depth=.3):
    """A tall sash in its reveal, with drapery. Wall plane y = 0, room towards +y; x centred."""
    out = [quad((w / 2, -depth, sill), (-w / 2, -depth, sill), (-w / 2, -depth, head), (w / 2, -depth, head), glass, bake='vtx')]; b = lambda *a, m=mat: out.append(box(*a, m, .003, bake='vtx')); H = head - sill; f = .055
    b(-w / 2, -depth, sill, -w / 2 + f, -depth + .07, head); b(w / 2 - f, -depth, sill, w / 2, -depth + .07, head); b(-w / 2, -depth, sill, w / 2, -depth + .07, sill + f * 1.3); b(-w / 2, -depth, head - f, w / 2, -depth + .07, head); b(-w / 2, -depth, sill + H / 2 - .03, w / 2, -depth + .085, sill + H / 2 + .03)
    for i in range(1, panes[0]): x = -w / 2 + w * i / panes[0]; b(x - .011, -depth, sill, x + .011, -depth + .045, head)
    for j in range(1, panes[1]):
        if j * 2 != panes[1]: z = sill + H * j / panes[1]; b(-w / 2, -depth, z - .011, w / 2, -depth + .045, z + .011)
    b(-w / 2 - .22, -.02, sill - .06, w / 2 + .22, .07, sill); out += surround(w, head, .17, .05, mat, hood=True, z0=sill)
    if drapes:
        W = w + .62; top = head + .42; out.append(box(-W / 2 - .06, .06, top - .02, W / 2 + .06, .30, top + .10, 'gold', .02, bake='vtx'))
        for s in (-1, 1): d = curtain(.60, top - .02, .11, 7, swagm, seed=int(s + 3), per=9, nv=34, tie=top * .36); d.move(0, 0, .02); d.V = np.c_[d.V[:, 0] * -s + s * (W / 2), .26 - d.V[:, 1], d.V[:, 2]]; (face_normals(d.V, d.F)[:, 1].sum() < 0) and d.flip(); d.N = None; smooth(d, 80); out.append(d); q = np.array([(-.012, .05), (-.022, .16), (-.004, .262), (.05, .290), (.12, .290), (.178, .268), (.206, .19), (.200, .08), (.185, .03)]); k_ = np.linspace(0, 8, 33); q = np.c_[np.interp(k_, range(9), q[:, 0]), np.interp(k_, range(9), q[:, 1])]; q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; zt = top * .36 + .02; out += [tube([(s * (W / 2 - a), b, zt + dz - .05 * math.sin(math.pi * i / 32)) for i, (a, b) in enumerate(q)], .0085, 7, 'gold_silk', bake='vtx') for dz in (-.009, .009)]; ta = lathe([(0, 0), (.004, -.004), (.013, -.022), (.013, -.036), (.008, -.046), (.017, -.062), (.021, -.15), (.017, -.19), (0, -.19)][::-1], 12, 'gold_silk', bake='vtx').move(s * (W / 2 - .085), .298, zt - .050); out.append(ta)
        k = 2 if w > 1.2 else 1
        for i in range(k): c = (i - (k - 1) / 2) * W / k; g = swag(W / k * 1.08, .52, swagm).move(c, .16, top); out.append(g); u = np.linspace(0, 1, 27); s = 2 * u - 1; cc = 1 - s ** 2; out.append(fringe(np.c_[c + s * W / k * .54, .16 + .16 * cc * .5, top - .52 * cc - .05 * (1 - cc)]))
    return out


def chandelier(R=.75, H=1.35, arms=16, tiers=2, drops=True, metal='brass', candles=True, sparse=1.0):
    """Cut-glass chandelier hung from z = 0, reaching to z = -H. Returns (parts, lamp points)."""
    out, pts = [], []; out.append(tube([(0, 0, 0), (0, 0, -H * .12)], .012, 8, metal, bake='vtx')); out.append(lathe([(0, -H * .10), (.05, -H * .11), (.09, -H * .16), (.05, -H * .2), (.035, -H * .3), (.07, -H * .36), (.10, -H * .42), (.06, -H * .47), (.045, -H * .6), (.09, -H * .66), (.17, -H * .7), (.20, -H * .74), (.12, -H * .8), (.05, -H * .86), (.03, -H * .9), (0, -H * .94)][::-1], 20, 'crystal', bake='vtx', angle=20))
    bead = sphere(1, 6, 4, 'crystal', bake='vtx'); prism = Part([(0, 0, 0), (1, 0, -.35), (0, .55, -.35), (-1, 0, -.35), (0, -.55, -.35), (0, 0, -1)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], 'crystal', bake='vtx'); B, S, PR = [], [], []
    def beads(a, b, sag, n, r):
        t = np.linspace(0, 1, n); q = np.outer(1 - t, a) + np.outer(t, b); q[:, 2] -= sag * 4 * t * (1 - t); B.extend(q); S.extend([r] * n)
    for k in range(tiers):
        rr = R * (1 - .42 * k); z = -H * (.70 - .27 * k); n = max(4, int(arms * (1 - .35 * k)))
        for i in range(n):
            a = math.tau * (i + .5 * k) / n; c, s = math.cos(a), math.sin(a); t = np.linspace(0, 1, 11); x = .10 + (rr - .10) * t; zz = z - H * .10 * np.sin(t * math.pi * 1.15) + H * .10 * t ** 2; out.append(tube(np.c_[x * c, x * s, zz], .009, 5, 'crystal', bake='vtx', caps=False)); e = np.array([rr * c, rr * s, zz[-1]])
            out.append(lathe([(0, -.012), (.045, .0), (.055, .014), (.012, .012), (.014, .05), (0, .05)][::1], 10, 'crystal', bake='vtx', angle=30).move(*e)); out.append(tube([e + [0, 0, .05], e + [0, 0, .14]], .010, 7, 'candle', bake='vtx')); out.append(lathe([(0, 0), (.011, .012), (.009, .03), (0, .06)], 7, 'bulb', bake='vtx').move(*(e + [0, 0, .14]))); pts.append(e + [0, 0, .165]); PR.append((e + [0, 0, -.015], .012, .075))
            for j in range(3): b = a + math.tau * (j - 1) * .05; PR.append((e + [math.cos(b + j * 2.1) * .045, math.sin(b + j * 2.1) * .045, .0], .008, .05))
            a2 = math.tau * (i + 1 + .5 * k) / n; e2 = np.array([rr * math.cos(a2), rr * math.sin(a2), zz[-1]]); beads(e, e2, .07, 9, .0075); beads(e, np.array([0, 0, -H * (.36 - .22 * k)]), .10, int(20 * sparse), .0075)
    for i in range(22): a = i * math.tau / 22; PR.append((np.array([.19 * math.cos(a), .19 * math.sin(a), -H * .745]), .011, .09)); PR.append((np.array([.1 * math.cos(a), .1 * math.sin(a), -H * .81]), .010, .08))
    if drops:
        q = np.array(B); s = np.array(S)[:, None, None]; V = (bead.V[None] * s + q[:, None]).reshape(-1, 3); smooth(bead); m = len(bead.V); V = (bead.V[None] * s + q[:, None]).reshape(-1, 3); out.append(Part(V, (bead.F[None] + (np.arange(len(q)) * m)[:, None, None]).reshape(-1, 3), 'crystal', N=np.tile(bead.N, (len(q), 1)), bake='vtx')); flat(prism); m = len(prism.V); V = np.concatenate([prism.V * [w, w, l] + p for p, w, l in PR]); N = np.tile(prism.N, (len(PR), 1)); out.append(Part(V, (prism.F[None] + (np.arange(len(PR)) * m)[:, None, None]).reshape(-1, 3), 'crystal', N=N, bake='vtx'))
    return out, pts


def mantel(w=1.9, h=1.45, ow=1.15, oh=.98, d=.28, mat='marble', back='marble_black'):
    """A chimney-piece against a wall, opening ow x oh, room towards +y."""
    out = [box(-w / 2 + .05, 0, 0, -ow / 2, d - .06, h - .22, mat, .006), box(ow / 2, 0, 0, w / 2 - .05, d - .06, h - .22, mat, .006), box(-w / 2 + .05, 0, oh, w / 2 - .05, d - .05, h - .16, mat, .006), box(-w / 2 - .06, 0, h - .06, w / 2 + .06, d + .07, h, mat, .012), quad((ow / 2, .012, 0), (-ow / 2, .012, 0), (-ow / 2, .012, oh), (ow / 2, .012, oh), back), box(-w / 2 - .1, 0, 0, w / 2 + .1, d + .42, .025, back, .004)]
    pr = [(0, 0), (.02, .01), (.03, .04), *ogee(.03, .04, .09, .10), (0, .10)]; x = w / 2 - .05; out.append(sweep(pr, [(-x, 0, h - .16), (-x, d - .05, h - .16), (x, d - .05, h - .16), (x, 0, h - .16)], mat=mat, bake='vtx')); out += [sweep(architrave(.10, .03), dense([(-ow / 2, d - .06, 0), (-ow / 2, d - .06, oh), (ow / 2, d - .06, oh), (ow / 2, d - .06, 0)], .3), mat=mat, up=(0, 1, 0), bake='vtx', flip=True)]
    for s in (-1, 1):
        x = s * (ow / 2 + (w / 2 - .05 - ow / 2) / 2); out.append(place(panel(.17, h - .62, mat, .014, .03), (0, 0), (1, 0), x, (h - .3) / 2 + .02, d - .06))
        out.append(lathe([(.05, 0), (.05, .02), (.03, .05), (.045, .12), (.05, .2), (.03, .3), (.045, .33), (0, .34)], 10, 'gold_dull', bake='vtx').move(s * ow * .3, .3, .03)); out.append(tube([(s * ow * .3, .3, .06), (s * ow * .3, .12, .10)], .012, 6, 'iron', bake='vtx'))
    return out
