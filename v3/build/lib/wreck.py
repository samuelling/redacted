"""What is left of the East Wing, and the steel of what is going up in its place. The wing was pulled down in October 2025 and carted off; these pieces are made up in its manner:
painted stone outside, brick behind, plaster within."""
import math
import numpy as np
from .mesh import Part, box, tube, lathe, sphere, grid, polygon, extrude, sweep, quad, flat, smooth, join, subdivide, unit
from .yard import ibeam, beam, V


def noise1(n, rng, amps=((.42, 7), (.20, 17), (.10, 41), (.05, 97))): x = np.linspace(0, 1, n); return sum(a * np.interp(x, np.linspace(0, 1, k), rng.normal(0, 1, k)) for a, k in amps)
def slabwall(rings, t, front='white_stone', back='wall_in', edge='wall_brick', cell=.8):
    """A flat piece of wall from rings (x, z), counter-clockwise outside, holes after; its outer face at y = 0 looking to -y, t thick. Broken edges show the brick."""
    a = polygon(rings, 0, front); a.V = np.c_[a.V[:, 0], np.zeros(len(a.V)), a.V[:, 1]]; a.N = None; b = a.copy(); b.V = b.V + [0, t, 0]; b.mat = back; out = []
    for p, sg in ((a, -1), (b, 1)): p = subdivide(p, cell); p.N = None; p = flat(p); p = p if p.N[:, 1].mean() * sg > 0 else flat(p.flip()); p.bake = 'lm' if sg < 0 else V; out.append(p)
    for k, r in enumerate(rings):
        r = np.asarray(r, float); n = len(r); area = .5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]); r = r if (area > 0) == (k == 0) else r[::-1]; g = np.random.default_rng(n); j = np.arange(n); q = (j + 1) % n; mid = r + g.normal(0, .028 if k == 0 else 0, r.shape); W = np.r_[np.c_[r[:, 0], np.zeros(n), r[:, 1]], np.c_[mid[:, 0], np.full(n, t * .5), mid[:, 1]], np.c_[r[:, 0], np.full(n, t), r[:, 1]]]; F = np.concatenate([np.c_[j + o, q + o + n, q + o] for o in (0, n)] + [np.c_[j + o, j + o + n, q + o + n] for o in (0, n)]); e = flat(Part(W, F, edge if k == 0 else front)); e.bake = V; out.append(e)
    return out
def sash(x, z, w, h, t, gone=0, seed=0):
    """A window in its opening: surround, sill, a pediment, what is left of the sashes and the glass."""
    r = np.random.default_rng(seed); P = []; m = 'white_stone'; f = .17
    P += [box(x - w / 2 - f, -.09, z, x - w / 2, 0, z + h + f, m, .012, bake=V), box(x + w / 2, -.09, z, x + w / 2 + f, 0, z + h + f, m, .012, bake=V), box(x - w / 2, -.09, z + h, x + w / 2, 0, z + h + f, m, .012, bake=V), box(x - w / 2 - f - .06, -.20, z - .13, x + w / 2 + f + .06, .02, z, m, .02, bake=V), box(x - w / 2 - f - .10, -.22, z + h + f, x + w / 2 + f + .10, 0, z + h + f + .10, m, .015, bake=V)]
    H = z + h + f + .10; hw = w / 2 + f + .12; pd = extrude([(-hw, 0), (hw, 0), (0, .46)], 0, .16, m, bake=V); pd.V = np.c_[pd.V[:, 0] + x, -pd.V[:, 2] - .02, pd.V[:, 1] + H]; pd.N = None; pd = flat(pd); g = (np.cross(pd.V[pd.F][:, 1] - pd.V[pd.F][:, 0], pd.V[pd.F][:, 2] - pd.V[pd.F][:, 0]) * (pd.V[pd.F].mean(1) - pd.V.mean(0))).sum(); P.append(pd if g > 0 else flat(pd.flip()))
    fr = 'window_paint'; y0, y1 = t * .35, t * .35 + .06; P += [box(x - w / 2, y0, z, x - w / 2 + .06, y1, z + h, fr, bake=V), box(x + w / 2 - .06, y0, z, x + w / 2, y1, z + h, fr, bake=V), box(x - w / 2, y0, z + h - .06, x + w / 2, y1, z + h, fr, bake=V), box(x - w / 2, y0, z, x + w / 2, y1, z + .07, fr, bake=V)]
    if gone < 2:
        P += [box(x - w / 2, y0 + .01, z + h * .5 - .025, x + w / 2, y1 - .01, z + h * .5 + .025, fr, bake=V)]
        for i in range(1, 3):
            if r.random() > .25 * gone: P.append(box(x - w / 2 + w * i / 3 - .012, y0 + .015, z + (.5 * h if gone and r.random() < .5 else 0), x - w / 2 + w * i / 3 + .012, y1 - .015, z + h, fr, bake=V))
        for j in (1, 2, 4, 5):
            if r.random() > .30 * gone: P.append(box(x - w / 2, y0 + .015, z + h * j / 6 - .012, x + w / 2, y1 - .015, z + h * j / 6 + .012, fr, bake=V))
        for i in range(3):
            for j in range(6):
                if r.random() < (.80, .30)[gone]: P.append(flat(quad((x - w / 2 + w * i / 3, y0 + .03, z + h * j / 6), (x - w / 2 + w * (i + 1) / 3, y0 + .03, z + h * j / 6), (x - w / 2 + w * (i + 1) / 3, y0 + .03, z + h * (j + 1) / 6), (x - w / 2 + w * i / 3, y0 + .03, z + h * (j + 1) / 6), 'glass_old', bake=V)))
    return P
def cornicebit(x0, x1, z, m='white_stone'): return [box(x0, -.10, z - .55, x1, 0, z - .42, m, .015, bake=V), box(x0, -.34, z - .16, x1, 0, z, m, .03, bake=V), box(x0, -.24, z - .28, x1, 0, z - .16, m, .02, bake=V)] + [box(x - .07, -.22, z - .39, x + .07, 0, z - .28, m, .008, bake=V) for x in np.arange(x0 + .16, x1 - .05, .30)]
def facade(x0=-17.0, x1=17.0, H=9.3, gap=(-6.2, 6.6), t=.62, seed=5, plain=False):
    """The entrance front, two storeys, torn open in the middle. Faces -y; the ground at z = 0."""
    r = np.random.default_rng(seed); P = []; bays = [-15.0, -11.7, -8.4, 8.7, 12.0, 15.2]; lo = [(x, 1.05, 1.18, 2.35) for x in bays]; up = [(x, 5.55, 1.18, 1.95) for x in bays]
    for (a, b, torn, full) in ((x0, gap[0], 1, 0), (gap[1], x1, 0, 1)):
        n = 74; z = np.linspace(-.3, 1, n) * 1.0; h = np.linspace(-.4, H, n); inner = (b if torn else a) + noise1(n, r) * .85 + (1 if torn else -1) * (1.6 * np.clip(1 - h / 3.2, 0, 1) ** 2 - .9 * np.clip((h - 5.5) / 4, 0, 1) - .3); xs = np.linspace(0, 1, 60)          # the edge at the gap, wider at the top
        outer = (a if torn else b); m = 60; X = np.linspace(outer, inner[-1], m); drop = noise1(m, r) * .8; k = np.abs(X - outer) / abs(inner[-1] - outer); top = H - np.clip(drop + 2.6 * np.clip(k - .55, 0, 1) ** 1.4 * 2.2 + (.5 if torn else 1.5) * np.clip(.22 - k, 0, 1) * 6 * (0 if torn else 1), 0, 5.5); whole = drop < .25; top = np.where(k < .5, np.maximum(top, H - .02 * (drop > 0) - np.clip(drop - .35, 0, 1)), top); inner = np.where(h > top[-1], np.nan, inner); g = ~np.isnan(inner); side = np.c_[inner[g], h[g]]
        ring = np.r_[np.array([(outer, -.4)]), side, np.c_[X[::-1], top[::-1]][1:]] if torn else np.r_[side[::-1], np.array([(outer, -.4)])[:1], np.c_[X, top][:-1]]
        ring = np.r_[[(outer, -.4)], side, np.c_[X[::-1], np.minimum(top[::-1], H)]]; L = [w for w in lo + up if (min(a, b) + .9 < w[0] < max(a, b) - .9) and _inside(ring, w)]; holes = [[(x - w / 2, z0), (x - w / 2, z0 + h_), (x + w / 2, z0 + h_), (x + w / 2, z0)] for x, z0, w, h_ in L]
        P += slabwall([ring] + holes, t); plain or [P.extend(sash(x, z0, w, h_, t, int(r.random() < .55) + int(r.random() < .2), i + 7)) for i, (x, z0, w, h_) in enumerate(L)]
        ok = np.minimum(top[::-1], H) > H - .05; xx = X[::-1][ok]
        if len(xx) > 4: P += cornicebit(xx.min(), xx.max(), H); bx = np.arange(xx.min() + .3, xx.max() - .3, .42); P += [box(xx.min(), .02, H, xx.max(), .40, H + .16, 'white_stone', .02, bake=V)] + [q.move(x, .21, H + .16) for x in bx if r.random() < .82 for q in (baluster() if not plain else baluster(seg=5))] + [box(c - .35, .0, H, c + .35, .44, H + 1.02, 'white_stone', .02, bake=V) for c in (xx.min() + .3, xx.max() - .5)] + [box(xx.min(), .04, H + .80, xx.min() + (xx.max() - xx.min()) * .62, .38, H + .94, 'white_stone', .03, bake=V)]
        q0, q1 = sorted((outer, side[(side[:, 1] > .3) & (side[:, 1] < .9), 0].mean())); P += [box(q0, -.12, 0, q1 - .1 if outer < 0 else q1, 0, .62, 'white_stone', .02, bake=V), box(q0, -.08, 4.75, q1 - 1.4 if outer < 0 else q1, 0, 5.02, 'white_stone', .02, bake=V) if outer < 0 else box(q0 + 1.4, -.08, 4.75, q1, 0, 5.02, 'white_stone', .02, bake=V)]
        if plain: continue
        # floors that hung on it: joists and a strip of boards
        import cv2; C_ = np.asarray(ring, np.float32).reshape(-1, 1, 2); held = lambda x, z: cv2.pointPolygonTest(C_, (float(x), float(z)), True) > .22
        for zf, dp in ((4.70, 2.2), (8.75, 1.5)):
            for x in np.arange(min(q0, q1) + .3, max(q0, q1) + 1.5, .42):
                if held(x, zf) and r.random() < .8: d = dp * r.uniform(.35, 1.15); P.append(beam((x, t, zf), (x + r.normal(0, .05), t + d, zf - r.uniform(0, .5) * (r.random() < .5)), .06, .26, 'timber'))
            for x in np.arange(min(q0, q1) + .3, max(q0, q1) + .5, 1.9):
                if held(x, zf) and held(x + 1.8, zf) and r.random() < .75: P.append(box(x, t, zf + .13, x + 1.8, t + dp * r.uniform(.3, .7), zf + .17, 'boards', bake=V))
    return P
def loose(gap=(-6.2, 6.6), H=9.3, seed=3, y=.3):
    """What hangs out of the torn edges: cable, pipe, lath."""
    r = np.random.default_rng(seed); P = []
    for k in range(16):
        s = -1 if k % 2 else 1; e = gap[1] if s > 0 else gap[0]; z = r.uniform(3.6, 8.4); x = e + s * r.uniform(-.1, .8); L = r.uniform(.8, 2.6); t = np.linspace(0, 1, 9); out = r.uniform(.3, 1.0); w = r.uniform(-.25, .25)
        if k < 10: P.append(tube(np.c_[x - s * out * np.sin(t * 1.9) * .8, y + w * t + .05 * np.sin(t * 9), z - L * t ** 1.5], r.choice([.007, .011, .016]), 5, 'rubber' if k % 3 else 'mule_red', caps=False, bake=V))
        else: P.append(tube([(x + s * .5, y, z), (x - s * out * .6, y, z), (x - s * out * .9, y + w * .5, z - .12 * L), (x - s * out * 1.25, y + w, z - .35 * L)], r.choice([.022, .034]), 8, 'copper' if k % 2 else 'galv', bake=V))
    return P
def _inside(ring, w):
    import cv2
    c = np.asarray(ring, np.float32).reshape(-1, 1, 2); x, z0, a, h = w; return all(cv2.pointPolygonTest(c, (float(px), float(pz)), True) > .16 for px in (x - a / 2 - .1, x, x + a / 2 + .1) for pz in (z0 - .1, z0 + h / 2, z0 + h + .1))
def baluster(h=.64, m='white_stone', seg=9): return [lathe([(.075, 0), (.075, .05), (.045, .08), (.04, .12), (.088, .24), (.080, .32), (.040, .46), (.045, .53), (.07, .56), (.075, h)], seg, m, angle=50, bake=V)]
def balustrade(n=6): return [box(-.05, -.17, 0, n * .30 + .05, .17, .14, 'white_stone', .02, bake=V), box(-.05, -.15, .78, n * .30 + .05, .15, .92, 'white_stone', .03, bake=V)] + [q.move(.15 + .30 * i, 0, .14) for i in range(n) for q in baluster()]
def column(L=5.6, r=.36, broken=0, seed=0, capital=True, base=True):
    """Along +z from the ground. broken: 1 its upper end, 2 both."""
    g = np.random.default_rng(seed); n = 40; m = 14; a = np.arange(n) * math.tau / n; end = lambda k: noise1(n + 1, g, ((.13, 5), (.07, 11), (.04, 23)))[:n] * (1 if k else 0); z0, z1 = (end(broken > 1), L + end(broken > 0)); R = lambda t: r * (1 - .15 * np.clip(t - .3, 0, 1) / .7); V_ = np.array([np.c_[np.cos(a) * R(t), np.sin(a) * R(t), z0 + (z1 - z0) * t] for t in np.linspace(0, 1, m + 1)]).reshape(-1, 3); F = np.array([f for i in range(m) for j in range(n) for p, q in [(i * n + j, i * n + (j + 1) % n)] for f in ((p, q, q + n), (p, q + n, p + n))]); P = [smooth(Part(V_, F, 'white_stone', bake=V), 40)]
    for k, zz, up in ((broken > 1, z0, -1), (broken > 0, z1, 1)):
        rr = r * (.85 if up > 0 else 1)
        if not k: q_ = polygon([np.c_[np.cos(a), np.sin(a)] * rr], float(zz.mean()), 'white_stone', up > 0, bake=V); P.append(q_); continue
        T_ = np.linspace(1, 0, 8)[:-1]; lump = lambda x, y: .055 * np.sin(x * 21 + seed) * np.sin(y * 17 + 1.7 * seed) + .032 * np.sin(x * 47 + 2.1 * seed) * np.sin(y * 53 + .6 * seed) + .014 * np.sin(x * 101) * np.sin(y * 93 + seed); J = [(a + (g.normal(0, .055, n) if i else 0), np.clip(t * (1 + (g.normal(0, .05, n) if i else 0)), 0, 1)) for i, t in enumerate(T_)]; X = [np.c_[np.cos(b_) * rr * t, np.sin(b_) * rr * t, zz.mean() + (zz - zz.mean()) * t ** 1.6 + up * lump(np.cos(b_) * rr * t, np.sin(b_) * rr * t) * (1 - t ** 6)] for b_, t in J]; c = np.r_[np.concatenate(X), [[0, 0, zz.mean()]]]; m_ = len(T_); f = [t for i in range(m_ - 1) for j in range(n) for q in [(j + 1) % n] for t in ((i * n + j, i * n + q, (i + 1) * n + q), (i * n + j, (i + 1) * n + q, (i + 1) * n + j))] + [((m_ - 1) * n + j, (m_ - 1) * n + (j + 1) % n, m_ * n) for j in range(n)]; f = np.array(f); e = smooth(Part(c, f if up > 0 else f[:, ::-1], 'stone_core'), 24); e.bake = V; P.append(e)
    if base: P += [lathe([(r * 1.32, 0), (r * 1.32, .10), (r * 1.36, .14), (r * 1.30, .20), (r * 1.14, .23), (r * 1.18, .28), (r * 1.06, .33), (r, .36)], 40, 'white_stone', bake=V), box(-r * 1.42, -r * 1.42, -.14, r * 1.42, r * 1.42, .01, 'white_stone', .012, bake=V)]
    if capital and not broken: q = .85 * r; P += [lathe([(q, L - .30), (q * 1.10, L - .28), (q * 1.10, L - .24), (q, L - .22), (q, L - .14), (q * 1.34, L - .03), (q * 1.36, L)], 40, 'white_stone', bake=V), box(-q * 1.48, -q * 1.48, L, q * 1.48, q * 1.48, L + .13, 'white_stone', .012, bake=V)]
    return P
def slab(w=4.2, d=3.4, t=.24, seed=0, top='boards', under='stone_core', bars=True):
    """A piece of floor, broken all round, its bars bent out of it."""
    r = np.random.default_rng(seed); n = 46; a = np.arange(n) * math.tau / n; e = .82 + noise1(n + 1, r, ((.10, 7), (.07, 15), (.04, 31)))[:n]; c, s = np.cos(a), np.sin(a); k = 1 / np.maximum(np.abs(c), np.abs(s)); ring = np.c_[c * k * w / 2 * e, s * k * d / 2 * e]; P = [subdivide(polygon([ring], t, top, bake=V), .9), polygon([ring], 0, under, False, bake=V)]; j = np.arange(n); q = (j + 1) % n; m = ring * (1 + r.normal(0, .02, (n, 1))); W = np.r_[np.c_[ring, np.zeros(n)], np.c_[m, np.full(n, t * .5)], np.c_[ring, np.full(n, t)]]; f = flat(Part(W, np.concatenate([np.c_[j + o, q + o, q + o + n] for o in (0, n)] + [np.c_[j + o, q + o + n, j + o + n] for o in (0, n)]), under)); f.bake = V; P.append(f)
    if bars:
        for i in range(0, n, 2):
            if r.random() < .7: b = np.r_[ring[i], t * .5]; o = np.r_[c[i], s[i], 0]; L = r.uniform(.2, .9); w_ = r.normal(0, .5, 3); P.append(tube([b - o * .1, b + o * L * .4, b + o * L * .75 + w_ * L * .18, b + o * L * .95 + w_ * L * .5], .009, 5, 'rust_bar', caps=False, bake=V))
    return P
def chunk(seed, s=(.3, .22, .16), m='stone_core', n=14):
    """A broken lump: the hull of a few points."""
    import trimesh
    r = np.random.default_rng(seed); p = r.normal(0, 1, (n, 3)); p /= np.abs(p).max(1)[:, None] ** .8 + 1e-6; p *= np.array(s) / 2; h = trimesh.convex.convex_hull(p); q = flat(Part(np.array(h.vertices), np.array(h.faces), m)); q.bake = V; return q
def frame(ys=None, xs=(-21, 21), H=13.4, depth=2.3, open_from=0, seed=1, deck=(6, 9), gone=()):
    """The ballroom's steel: columns down both sides, a truss over every pair, rods and rails between; deck laid over the far bays."""
    ys = np.arange(9) * 9.0 if ys is None else ys; P = []; S = 'steel_primer'; r = np.random.default_rng(seed); X0, X1 = xs; W = X1 - X0
    for i, y in enumerate(ys):
        for x in xs: P += [ibeam((x, y, 0), (x, y, H), .46, .40, .032, .022, S, (0, 1, 0), 1.5), box(x - .36, y - .36, 0, x + .36, y + .36, .05, S, bake=V), box(x - .28, y - .28, -.5, x + .28, y + .28, 0, 'concrete', bake=V)] + [tube([(x + a, y + b, .05), (x + a, y + b, .13)], .022, 6, 'steel_worn', bake=V) for a in (-.27, .27) for b in (-.27, .27)] + [box(x - .29, y - .24, z, x + .29, y + .24, z + .03, S, bake=V) for z in (H - .55, H - .05)]
        if i in gone: continue
        n = 14; t = np.linspace(X0, X1, n + 1); rise = lambda x: .75 * (1 - ((x - (X0 + X1) / 2) / (W / 2)) ** 2); P += [ibeam((t[k], y, H + rise(t[k])), (t[k + 1], y, H + rise(t[k + 1])), .26, .28, .024, .016, S, cell=2.2) for k in range(n)] + [ibeam((t[k], y, H - depth + .25), (t[k + 1], y, H - depth + .25), .22, .26, .022, .014, S, cell=3) for k in range(1, n - 1)]
        for k in range(1, n): P.append(beam((t[k], y, H - depth + .3), (t[k], y, H + rise(t[k])), .12, .12, S)); 
        for k in range(1, n - 1): a, b = (k, k + 1) if k < n / 2 else (k + 1, k); P.append(beam((t[b], y, H - depth + .3), (t[a], y, H + rise(t[a])), .10, .10, S))
        P += [beam((t[0], y, H - .1), (t[1], y, H - depth + .3), .12, .12, S), beam((t[n], y, H - .1), (t[n - 1], y, H - depth + .3), .12, .12, S)]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        for x in xs: P += [ibeam((x, a, H - .30), (x, b, H - .30), .36, .20, .018, .012, S, cell=2.2), ibeam((x, a, 4.6), (x, b, 4.6), .36, .20, .018, .012, S, cell=2.2)] + ([tube([(x, a, 4.9), (x, b, H - .6)], .022, 6, S, caps=False, bake=V), tube([(x, b, 4.9), (x, a, H - .6)], .022, 6, S, caps=False, bake=V)] if i % 3 == 1 else [])
        if i in gone or i + 1 in gone: continue
        for x in np.linspace(X0, X1, 11)[1:-1]: z = H + .75 * (1 - ((x - (X0 + X1) / 2) / (W / 2)) ** 2) + .22; P.append(ibeam((x, a, z), (x, b, z), .20, .12, .012, .010, S, cell=3))
        if deck[0] <= i < deck[1]:          # corrugated deck, some sheets not laid yet
            for x0 in np.linspace(X0, X1, 9)[:-1]:
                if r.random() < .12: continue
                w = W / 8; z = lambda x: H + .75 * (1 - ((x - (X0 + X1) / 2) / (W / 2)) ** 2) + .36
                for f in (0, 1): g = grid(lambda u, v: (x0 + w * u, a + (b - a) * v, z(x0 + w * u) + .035 * np.sign(np.sin(u * w * 20.9)) * .5 - .004 * f), 34, 3, 'roof_sheet', uv=False, bake=V); P.append(g if not f else g.flip())
    # cables along the open edge, and a line of bare lamps
    return P
