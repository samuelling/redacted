"""The two building sites as they see one another, over the fence and through the gap in it. skyline(): the East Wing's, from the ground outside the East Room: the torn front, the steel, the plane, the
crane with the gold dome, the two rows of cars. behind(): the house and the mound, from the East Wing's. The same things as in zones/wing.py and zones/east.py, coarser, all in the East Wing's own measure
(its gate at (0, -5), looking to +y)."""
import math
import numpy as np
from .mesh import Part, box, tube, lathe, sphere, grid, join, smooth, unit, weld, subdivide, mat4, rotm
from .yard import beam, ibeam, V
from . import wreck, big, site, crane
from .drawn import WORK

GZ, X1 = -1.1, 24.7; GAP = np.array([46.72, 54.78]); FD = unit(np.array([29.0, 7.0])); FN = np.array([-FD[1], FD[0]]); OA = math.atan2(FD[1], FD[0]); OZ = GZ - .012 * (47 - X1) - .02          # the gap in the cloth between the two sites, and how the one lies to the other
def to_east(P): P = np.asarray(P, float); return np.c_[GAP + P[:, :1] * FD + (P[:, 1:2] + 5.0) * FN, P[:, 2] + OZ]
def to_wing(P): P = np.asarray(P, float); q = P[:, :2] - GAP; return np.c_[q @ FD, q @ FN - 5.0, P[:, 2] - OZ]


def shown(P):
    """Of these only what can be seen from the ground outside the East Room, over the fence or through the gap."""
    from .drawn import sided
    eyes = [(x, y, 1.64) for y in (-24, -19, -15, -12, -9.5, -7.5, -6, -4.95) for x in (-1.3, 0, 1.3)] + [(x, y, 1.64) for y in (-9, -16, -26) for x in (-30, -20, -11, -5, 5, 11, 20, 30)]; w = np.array([[(a, -5, 0), (b, -5, 0), (b, -5, 2.7)] for a, b in ((-60, -1.9), (1.9, 60))] + [[(a, -5, 0), (b, -5, 2.7), (a, -5, 2.7)] for a, b in ((-60, -1.9), (1.9, 60))], float); out = []
    for p, (_, _, k) in zip(P, sided([p.V[p.F] for p in P] + [w], eyes)):
        if k.any(): u, inv = np.unique(p.F[k], return_inverse=True); q = Part(p.V[u], inv.reshape(-1, 3), p.mat, N=None if p.N is None else p.N[u], UV=None if p.UV is None else p.UV[u], bake=p.bake); out.append(q)
    print('over the fence', sum(len(p.F) for p in P), '->', sum(len(p.F) for p in out)); return out


def skyline():
    P = []; S = 'steel_primer'; xs = (-21, 21); H = 13.4; rise = lambda x: .75 * (1 - (x / 21) ** 2)
    for y in np.arange(36, 100, 9.0):
        P += [box(x - .2, y - .23, 0, x + .2, y + .23, H, S, bake=V) for x in xs]; t = np.linspace(-21, 21, 15); P += [beam((t[k], y, H + rise(t[k])), (t[k + 1], y, H + rise(t[k + 1])), .28, .26, S) for k in range(14)] + [beam((t[1], y, H - 2.05), (t[13], y, H - 2.05), .26, .22, S)] + [beam((t[k], y, H - 2.0), (t[k], y, H + rise(t[k])), .12, .12, S) for k in range(1, 14)]
        for k in range(1, 13): a, b = (k, k + 1) if k < 7 else (k + 1, k); P.append(beam((t[b], y, H - 2.0), (t[a], y, H + rise(t[a])), .10, .10, S))
    P += [beam((x, 36, H - .3), (x, 99, H - .3), .20, .36, S) for x in xs] + [beam((x, 36, H + rise(x) + .22), (x, 99, H + rise(x) + .22), .12, .20, S) for x in np.linspace(-21, 21, 11)[1:-1]]
    P += [p.move(0, 30, 0) for p in wreck.facade(plain=True)]
    A = math.pi + .035; T = big.boeing(); out = []
    for p in T:
        q = p.V[p.F]; k = (q[:, :, 2].min(1) > 4.4) | (q[:, :, 1].max(1) > 8.5)          # its nose comes through the front, and shows in the gap
        if k.any(): u, inv = np.unique(p.F[k], return_inverse=True); q = Part(p.V[u], inv.reshape(-1, 3), p.mat, N=p.N[u], bake=V); out.append(q.rot('z', A).move(.1, 44.2, 0))
    P += out; P += [p.rot('z', .60).move(43.0, 22.6, 0) for p in crane.mobile(far=True)]; r = 2.1; t = np.linspace(0, math.pi / 2, 9); P.append(lathe([(r + .1, -.1), (r + .1, 0)] + [(r * math.cos(a) ** .92 if a < 1.57 else 0, .05 + r * 1.02 * math.sin(a)) for a in t], 26, 'dome_gold', bake=V).move(36.9, 22.5, 3.06))
    return P


def lean(P, target, ang=38):
    """The same things in fewer triangles."""
    P = P if isinstance(P, list) else [P]; L = sorted({p.mat for p in P}); W, F, mi = big.thin(np.concatenate([p.V[p.F] for p in P]), np.concatenate([np.full(len(p.F), L.index(p.mat)) for p in P]), target); out = []
    for i, m in enumerate(L):
        if (mi == i).any(): u, inv = np.unique(F[mi == i], return_inverse=True); q = smooth(Part(W[u], inv.reshape(-1, 3), m, bake=V), ang); q.bake = V; out.append(q)
    return out


HEAPS = [(-14.2, 26.2, 7.6, 4.4, 2.5, .05), (14.8, 26.6, 7.2, 4.0, 2.0, -.08), (-18.2, 34.6, 6.4, 5.4, 3.3, .3), (17.4, 35.6, 5.8, 5.2, 2.8, -.2), (-30, 27, 8.2, 5.6, 3.7, .2), (31, 34.5, 8.6, 5.2, 3.1, -.1), (-4.9, 28.9, 2.9, 3.4, 1.5, .4), (5.9, 31.6, 1.7, 2.6, .8, 0), (-52, 24, 7, 9, 3.4, .1), (53, 30, 6, 10, 3.0, 0), (-25.5, 66.5, 4.2, 3.4, 1.7, .5), (26.5, 73, 4.6, 3.6, 1.9, .2), (-23, 92, 3.4, 6.4, 1.5, 0), (20.5, 101, 3.2, 7.5, 1.6, 0), (43, 122, 9, 5, 3.0, .2), (-20, 129.5, 7, 3, 1.9, 0)]
RUTS = [(-3.0, -6), (-1.2, 2), (-.2, 10), (1.4, 18), (3.6, 25), (4.4, 32), (4.6, 40), (5.2, 50), (4.6, 60), (2.4, 70), (.6, 79), (0, 87.4)]
def lie(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return .035 * np.sin(x * .43 + 1) * np.sin(y * .37) + .018 * np.sin(x * 1.7) * np.sin(y * 1.3 + 2) - .02


def through():
    """What the gap itself shows: the ground, the red Mules, the black cars, the mounds before the front."""
    from . import yard as Y
    rng = np.random.default_rng(999); g = grid(lambda u, v: (-24 + 48 * u, -5.2 + 47 * v, lie(-24 + 48 * u, -5.2 + 47 * v)), 34, 34, 'mud', uv=False, bake=V); g.UV = None; r = site.ruts(RUTS[:7], lie, 2.3); r.bake = V; r.F = r.F[r.V[r.F][:, :, 1].min(1) > -5.15]; P = [smooth(g, 80), r]; H = site.Heaps(HEAPS); H.L = H.L[:4] + H.L[6:8]; P += H.parts(nr=9, na=30)
    put = lambda T, x, y, a: P.extend(p.copy().rot('z', a).move(x, y, 0) for p in T)
    for k in range(11): put(Y.mule('mule_blue' if k in (3, 8) else 'mule_red'), -10.4 + rng.normal(0, .06), 1.3 + 2.02 * k, -math.pi / 2 + rng.normal(0, .02))
    S, E, Z, H_ = big.suburban(target=12000), big.escalade(target=13000), big.mercedes(target=13000), big.hummer(target=11000)
    for k, T in enumerate((S, S, E, Z, H_, E, S, Z, S)): put(T, 10.6, .9 + 2.72 * k, math.pi / 2)
    return P


def behind():
    """The house, its east end torn open, and the mound that came out of it."""
    import pickle; from . import front; f = WORK / 'zones/wing/house.pkl'; f.parent.mkdir(exist_ok=True)
    seen_ = np.array([(x, y, 1.64) for y in (-3, 6, 16, 30, 60, 90) for x in (-20, -8, 0, 8, 20)], float)
    if not f.exists():
        from .eastend import east_end
        P = [p for p in east_end([tuple(e) for e in to_east(seen_)], .6, 5.4, 5.25, GZ)]; out = []
        for p in P:
            p.V = to_wing(p.V); T = p.V[p.F]; c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = (np.einsum('ni,mni->mn', n, seen_[:, None] - c[None]) > 0).any(0) & (T[:, :, 2].max(1) > 1.6)
            if k.any(): u, inv = np.unique(p.F[k], return_inverse=True); out.append(Part(p.V[u], inv.reshape(-1, 3), p.mat, UV=None, bake=V))
        pickle.dump(out, open(f, 'wb'))
    H = pickle.load(open(f, 'rb')); stone = [p for p in H if p.mat == 'limestone']; H = [smooth(subdivide(p, 2.4), 34) for p in lean(stone, 22000, 30)] + [smooth(p, 40) for p in H if p.mat != 'limestone']; [setattr(p, 'bake', V) for p in H]; print('house', sum(len(p.F) for p in H), sorted({p.mat for p in H}))
    # the mound: what shows of it, in twenty-four colours
    z = np.load(WORK / 'zones/east/far.npz'); T = to_wing(z['T'].reshape(-1, 3)).reshape(-1, 3, 3); col = z['col'] * .72; c = T.mean(1); gap = np.zeros(len(T), bool)
    for ex in (-9, -4, 0, 4, 9):
        for ey in (-4, -1, 4, 12, 24): t = (ey + 5.0) / (ey - c[:, 1]); gap |= (np.abs(ex + (c[:, 0] - ex) * t) < 2.0)
    k = (c[:, 2] > 1.4) | gap; T, col = T[k], col[k]; lum = col.mean(1, keepdims=True); r = np.random.default_rng(5); q = np.c_[.55 * np.log(lum + .02), 2.2 * (col - lum) / (lum + .06)]; C = q[r.choice(len(q), 24, replace=False)]
    for _ in range(40): a = np.concatenate([((b[:, None] - C[None]) ** 2).sum(2).argmin(1) for b in np.array_split(q, 8)]); C = np.array([q[a == i].mean(0) if (a == i).any() else C[i] for i in range(24)])
    out = []; cols = [col[a == i].mean(0) if (a == i).any() else (0, 0, 0) for i in range(24)]
    for i in range(24):
        if (a == i).any(): p = Part(T[a == i].reshape(-1, 3), np.arange(int((a == i).sum()) * 3).reshape(-1, 3), f'far{i}', bake=V); p = smooth(weld(p, 1e-3), 30); p.bake = V; out.append(p)
    g = np.c_[z['gx'].ravel(), z['gy'].ravel(), z['gz'].ravel()]; hh_, ww = z['gx'].shape; i = np.arange(hh_ * ww).reshape(hh_, ww); ok = z['gz'] > GZ + 1.0; k = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; a, b, c_, d = i[:-1, :-1][k], i[:-1, 1:][k], i[1:, 1:][k], i[1:, :-1][k]; core = smooth(Part(to_wing(g), np.r_[np.c_[a, b, c_], np.c_[a, c_, d]], 'hollow', bake=V), 80); print('mound', sum(len(p.F) for p in out), 'core', len(core.F)); return H, out + [core], [tuple(np.clip(c, .004, .9)) for c in cols]


# ---- the house and the South Lawn from the West Wing's garden. That place has its own measure: the colonnade runs along +y from the house's west side, so the house's north is its +x and west its +y
WA, WB = 5.0, 38.1
def west(P): P = np.asarray(P, float); return np.c_[P[:, 1] - WA, -P[:, 0] - WB, P[:, 2] + 4.9]
def from_west(P): P = np.asarray(P, float); return np.c_[-(P[:, 1] + WB), P[:, 0] + WA, P[:, 2] - 4.9]


def house_west(eyes):
    """What is seen of the house from the garden: its west end and the south front from the side."""
    import pickle, hashlib; from . import front, drawn; eyes = np.asarray(eyes, float); f = WORK / 'zones/west/house.pkl'; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        MAP = {'_Shingles-Asphalt01_': 'roof', '[Asphalt_New]': None, 'untitled2': 'pane2', 'untitled1': 'limestone', 'ground widow': 'night', '[Translucent_Glass_Blue]': 'night', 'Blue': 'night', '[Color_008]': 'iron', 'red': None, 'South Door': None}; G = []
        for m, c, t in drawn.load(WORK / 'skp/house_ext.npz'):
            mt = MAP.get(m, 'limestone')
            if mt is not None and len(t) and 'SS1' not in str(c): G.append((mt, c, t))
        O = drawn.orient([t for _, _, t in G], reach=8, rays=40, inside=2); R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]]); by, flat_ = {}, {}
        for (m, c, _), (_, op, sh), (t, both, seen) in zip(G, O, drawn.sided([((t.reshape(-1, 3) + [87.5, 28.7, -7.4]) @ R.T).reshape(-1, 3, 3) + [0, 5.2, -.99] for t, _, _ in O], from_west(eyes))):
            t_ = t[(op > .03) | seen]; q = t_.mean(1); flat_.setdefault(m, []).append(t_[(q[:, 0] < -8) | (q[:, 1] < -6)]); k = seen & (t[:, :, 2].max(1) > -4.8) & (t[:, :, 0].min(1) > -26.5); t, both = t[k], both[k]; by.setdefault(m, []).append(np.concatenate([t, t[both][:, ::-1]]))
        W = [(w, 'win_amber', 6) for w in front.find(np.concatenate(flat_['limestone']), z=(-.6, 4.2))] + [(w, 'win_same', 4) for w in front.find(np.concatenate(flat_['pane2']), z=(5, 9.5))]; out = []; n_ = 0
        for (c, n, w, z0, z1), m, rows in W:
            n = np.array(n, float); wst = abs(n[0]) > .8 and c[0] < -24.5; sth = n[1] < -.8 or (abs(n[1]) > .8 and c[1] < -6)
            if not (wst or sth): continue
            n = np.array([-1.0, 0]) if wst else -n if n[1] > 0 else n; out += front.pane(c, n, w, z0, z1, m, rows=rows); n_ += 1
        by.pop('pane2', None)
        for m, L in by.items():
            T = np.concatenate(L)
            if len(T): out += drawn.split(T, m, wide=.22, big=.25, cell=.9, target={'limestone': 40000}.get(m, 3000), ang=30)
        for p in out:
            p.V = west(p.V); p.UV = None; p.bake = V
        out = [p for p in out if len(p.F)]; print('west end', n_, 'windows'); pickle.dump(out, open(f, 'wb'))
    H = pickle.load(open(f, 'rb')); st = [p for p in H if p.mat == 'limestone']; H = [smooth(subdivide(p, 2.4), 34) for p in lean(st, 24000, 30)] + [smooth(p, 40) for p in H if p.mat != 'limestone']; [setattr(p, 'bake', V) for p in H]
    for p in H:          # a bare block runs out over the lawn from the corner of the house, a hedge perhaps, and hid the women from half the garden. Only its faces go: the light is kept corner by corner
        if p.mat == 'limestone': T = p.V[p.F]; lo, hi = T.min(1), T.max(1); p.F = p.F[~((hi[:, 0] < -15.4) & (lo[:, 1] > -13.05) & (hi[:, 1] < -12.05) & (hi[:, 2] < 1.4))]
    print('house', sum(len(p.F) for p in H), sorted({p.mat for p in H})); return H


def held():
    """The women of the South Lawn in the garden's measure: where, heading, size, width of the light."""
    import json, pathlib; J = json.load(open(pathlib.Path(__file__).resolve().parents[2] / 'data/lawn_s/zone.json')); W = [f for f in J['figs'] if f.get('held', '').startswith('bar')]; return J, [(p, f['r'] - math.pi / 2, f.get('k', 1), (.40, .46, .52, .60)[int(f['held'][3:])]) for p, f in zip(west([f['p'] for f in W]), W)]


def women(sc, gz, room):
    """Who holds the lights: black, in the fewest faces that still stand like somebody."""
    from . import cast; J, W = held(); B = [f['b'] for f in J['figs'] if f.get('held', '').startswith('bar')]
    for b in sorted(set(B)): p = cast.posed(b, 'hold', 0, 2); sc.kind('far_' + b, [p], [lean([p], 150), lean([p], 70)], dist=(38, 64))
    for b, (p, a, k, _) in zip(B, W): sc.put('far_' + b, mat4(rotm('z', a) * k, (p[0], p[1], float(gz(p[0], p[1])))), room=room)
    print('women', len(W), [len(sc.kinds['far_' + b]['lods'][i][0].F) for b in sorted(set(B)) for i in (0, 1, 2)])


def southlawn(gz):
    """The women's lights on the lawn, each as she holds it (women() has the women)."""
    J, W = held(); Wd, F = [], []
    for (x, y, _), a, k, w in W:
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); zc = float(gz(x, y)) + 1.045 * k
        for d in (.277, .293): o = len(Wd); c = np.array([x, y]) + v * d * k; l, r_ = c - u * w / 2 * k, c + u * w / 2 * k; Wd += [(*l, zc - .03), (*r_, zc - .03), (*r_, zc + .03), (*l, zc + .03)]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o, o + 2, o + 1), (o, o + 3, o + 2)]
    return [Part(np.array(Wd), np.array(F), 'far_bar', N=np.tile([1.0, 0, 0], (len(Wd), 1)), bake=V)]


def stone(place, far=.60, fog=.08, lights=False):
    """The Monument on the horizon: nothing to build and no light to work out, src/stone.js draws it (FAR). Where it stands in a place's own measure, and how far that place is turned against the lawns.
    far: how bright the numbers are. fog: how much of the haze it takes, above its foot. lights: with the women's lights before it, for whoever looks over the roof."""
    import json, pathlib; J = json.load(open(pathlib.Path(__file__).resolve().parents[2] / 'data/lawn_s/zone.json')); S, v = J['stone'], J['vigil']; P = np.array([[*S['c'], S['z']]], float); n = P + [0, -5.2, .99]; e = n - [.48, -.44, 0]
    c, a = dict(lawn_n=(n, 0), east=(e, 0), wing=(to_wing(e), -OA), west=(west(P), -math.pi / 2))[place]; o = dict(n=S['n'], moon=S['moon'], c=[round(float(q), 2) for q in np.asarray(c)[0][:2]], z=round(float(np.asarray(c)[0][2]), 4), far=far, fog=fog)
    if a: o['a'] = round(float(a), 6)
    if lights: o['vigil'] = [v[0], round(v[1] - 5.2, 2), *v[2:6]]
    return o
