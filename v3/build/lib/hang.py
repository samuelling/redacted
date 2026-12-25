"""How the furniture hangs in the East Room: 2,766 pieces, one for every search photograph that shows such a thing, set as a page is set. Storey over storey,
line behind line, flush left and right, all facing the door, in the order of the files. One figure is left out: seen from the door, the gaps make a grown woman walking out.
    python -m lib.hang      -> work/hang/layout.pkl, work/hang/door.png"""
import sys, os, json, pickle, math, collections, pathlib
import numpy as np, cv2
from . import catalog as K, cast
W = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')) / 'hang'; REPO = pathlib.Path(__file__).resolve().parents[3]
X0, X1, YH, H = 13.45, 43.45, 12.1, 16.0; EYE = np.array([13.7, -.2, 1.64]); BX0, BX1, BY = 17.3, 41.9, 10.3; Z0, PITCH, NS = 2.30, 1.60, 8
FIG = ('f_slacks', 'f_maid', 'walk3', 6, 72)          # who is left out: a woman, walking; whose body, whose hair, a stance and a moment of it (cast.py), turned by so many degrees
G0, GMAX, GX = .34, .85, .34          # least room between neighbours, the most, and least between one line and the next
TOPS = {'lamp': ('nightstand', 'side_table', 'desk', 'dresser', 'coffee_table', 'dining_table', 'filing'), 'pillow': ('sofa', 'armchair', 'bed', 'chair', 'office_chair', 'ottoman'), 'tv': ('dresser', 'coffee_table', 'side_table', 'desk'), 'clock': ('dresser', 'side_table', 'desk', 'filing')}
ORD = {k: i for i, k in enumerate('bed nightstand sofa armchair coffee_table side_table desk office_chair dresser dining_table chair piano ottoman bookshelf filing lamp pillow mirror tv clock rug chandelier'.split())}

class It: __slots__ = ('n', 'ds', 'kind', 'src', 'tint', 'size', 'x', 'y', 'z', 'tops', 'base', 'k', 'seen')

def shapes():
    """(kind, source) -> size, triangles (the middle level), points spread over it, corners first"""
    L = np.load(W / 'lods.npz'); P = {}
    for kind, E in K.KINDS.items():
        for e in E:
            z = np.load(W / f'fine/{e[0]}.npz'); V = z['V'].astype(float); F = L[f'{e[0]}_1']; T = V[z['F']]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = np.random.default_rng(1); f = r.choice(len(T), 1100, p=a / a.sum()); b = r.dirichlet((1, 1, 1), 1100); i = np.unique(F); P[(kind, e[0])] = dict(size=np.ptp(V, 0), V=V, F=F, W=np.concatenate([V[r.permutation(i)[:900]], (T[f] * b[:, :, None]).sum(1)]))
    return P

def figure():
    """her, flat: triangles on a plane, one unit high, her feet at 0. A grown woman, and nobody must take her for less: eight heads tall, in trousers, upright, with a long stride; her hair is pinned up so that she has a neck, and the neck is a little longer than life, because what outlines it is chairs."""
    cast._load(); body, hair, clip, f, yaw = FIG; HEAD = [16, 17, 18]; r = math.radians(11); big, lift, slim, legs = .96, .03, .80, 1.06; got = []
    for name in (body, hair):
        b = next(x for x in cast._b if x['name'] == name); q = b['lods'][0]; d = q.idx[np.arange(len(q.V)), q.w.argmax(1)]; J = b['J']; g, p, _ = cast._c[clip]; g = g[f % len(g)]; hip = (J[0][1] - b['floor']) / (cast._b[0]['J'][0][1] - cast._b[0]['floor']); X = np.empty_like(J); X[0] = p[f % len(p)] * [1, hip, 1]
        for i in range(1, len(J)): X[i] = X[cast.PAR[i]] + g[cast.PAR[i]] @ (J[i] - J[cast.PAR[i]])
        V = np.zeros_like(q.V)
        for j in range(4): k = q.idx[:, j]; V += (q.w[:, j:j + 1] / 255.) * (np.einsum('nij,nj->ni', g[k], q.V - J[k]) + X[k])
        got.append((V @ cast.Z.T, q.F, d, X @ cast.Z.T))
    (V, F, d, X), (W_, G, e, Y) = got; W_ = W_ - Y[17] + X[17]; A = W_.copy(); H = e == 18; N = np.isin(e, HEAD[:2]); t = np.clip((W_[:, 2] - X[17][2]) / max(1e-6, X[18][2] - X[17][2]), 0, 1); q = (W_[H] - X[18]) * big
    A[H] = np.stack([q[:, 0], q[:, 1] * math.cos(r) - q[:, 2] * math.sin(r), q[:, 1] * math.sin(r) + q[:, 2] * math.cos(r)], -1) + X[18] + [0, 0, lift]          # her chin up
    for c in (0, 1): A[N, c] = X[17][c] + (W_[N, c] - X[17][c]) * slim
    A[N, 2] = W_[N, 2] + lift * t[N]; sh = max(X[10][2], X[20][2]); loose = (V[:, 2] > sh + .015) & (V[:, 1] < X[16][1] - .055); T = V[F[~(np.isin(d, HEAD)[F].all(1) | loose[F].any(1))]]; T = np.concatenate([T, A[G[np.isin(e, HEAD)[G].all(1)]]]); a = math.radians(yaw); S = np.stack([T[..., 0] * math.cos(a) + T[..., 1] * math.sin(a), T[..., 2]], -1); hip = X[0][2]; S[..., 1] = np.where(S[..., 1] < hip, hip + (S[..., 1] - hip) * legs, S[..., 1]); lo, hi = S.reshape(-1, 2).min(0), S.reshape(-1, 2).max(0); return (S - [(lo[0] + hi[0]) / 2, lo[1]]) / (hi[1] - lo[1])

def arrange(seed=18, draw=True):
    RNG = np.random.default_rng(seed); M = json.load(open(REPO / 'v2/data/manifest.json'))['objects']; GAL = json.load(open(REPO / 'v2/data/gallery.json')); SEEN = {x[0] for v in GAL.values() for x in v}; P = shapes()
    # ---- who hangs: every photograph that shows such a thing gives one, in the order of the files
    ITEMS = sorted(((int(f[4:]), int(d[7:]), k) for k in K.KINDS for f, d in M[k]['files']), key=lambda t: (t[0], ORD[t[2]])); print(len(ITEMS), 'pieces', len({t[0] for t in ITEMS}), 'photographs')
    def deck(kind):
        E = [e for e in K.KINDS[kind]]; w = np.array([e[4] for e in E]); w = w / w.sum(); L = []; need = len(M[kind]['files']); c = np.zeros(len(E))
        for i in range(need): d = w * (i + 1) - c + RNG.uniform(0, .9, len(E)); j = int(d.argmax()); c[j] += 1; L.append(E[j])
        for i in range(1, need):          # not the same twice running
            if L[i][0] == L[i - 1][0]:
                for j in range(i + 1, min(need, i + 12)):
                    if L[j][0] != L[i - 1][0]: L[i], L[j] = L[j], L[i]; break
        return iter(L)
    DK = {k: deck(k) for k in K.KINDS}; its = []
    for n, ds, k in ITEMS: e = next(DK[k]); t = It(); t.n, t.ds, t.kind, t.src = n, ds, k, e[0]; t.tint = e[5][RNG.integers(len(e[5]))]; t.size = P[(k, e[0])]['size']; t.tops = []; t.base = None; t.seen = f'EFTA{n:08d}' in SEEN; its.append(t)
    # ---- the figure that is left out
    S2 = figure(); V0, V1 = math.tan(math.radians(4.5)), math.tan(math.radians(23.9)); RES = .0009; UH = .55; mw, mh = int(2 * UH / RES), int(.75 / RES); MASK = np.zeros((mh, mw), np.uint8); X_ = np.stack([(S2[..., 0] * (V1 - V0) + UH) / RES, (S2[..., 1] * (V1 - V0) + V0 + .08) / RES], -1)
    for t in np.round(X_ * 16).astype(np.int32): cv2.fillConvexPoly(MASK, t, 255, cv2.LINE_8, 4)
    MASK[:] = cv2.morphologyEx(MASK, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); k_ = max(cv2.findContours(MASK, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); MASK[:] = 0; cv2.drawContours(MASK, [k_], -1, 255, -1); DIST = cv2.distanceTransform(255 - MASK, cv2.DIST_L2, 5) * RES
    global HER; HER = (MASK, RES, UH)
    def look(t, x, y, z): Q = P[(t.kind, t.src)]['W']; dx = Q[:, 0] + x - EYE[0]; return (Q[:, 1] + y - EYE[1]) / dx, (Q[:, 2] + z - EYE[2]) / dx
    def clear(t, x, y, z, m=.0011):
        if t.kind in ('lamp', 'chandelier'): m = .010          # nothing lit close to her
        u, v = look(t, x, y, z); i = ((u + UH) / RES).astype(int); j = ((v + .08) / RES).astype(int); ok = (i >= 0) & (j >= 0) & (i < mw) & (j < mh); return not (ok.any() and (DIST[j[ok], i[ok]] < m).any())
    # ---- what floats over what
    HOVER = .13
    def topz(b, t, x, y): d, w = t.size[0] / 2 * .8, t.size[1] / 2 * .8; C = P[(b.kind, b.src)]['W']; s = (np.abs(C[:, 0] - x) < d) & (np.abs(C[:, 1] - y) < w); return float(C[s, 2].max()) if s.any() else 0.
    def stack(b, t):
        d, w, h = b.size; best = None
        if t.kind == 'pillow' and b.kind in ('sofa', 'bed'):
            for y in RNG.permutation(np.linspace(-.32, .32, 5)) * w:
                x = (.02 if b.kind == 'sofa' else .30) * d; z = topz(b, t, x, y) + HOVER
                if all(abs(y - o.y) > (o.size[1] + t.size[1]) / 2 for o in b.tops) and z + t.size[2] < PITCH - .10: best = (x, y, z); break
        else:
            y = RNG.uniform(-.25, .25) * max(0, w - t.size[1]); z = topz(b, t, 0, y) + HOVER
            if z + t.size[2] < PITCH - .08 and all(abs(y - o.y) > (o.size[1] + t.size[1]) / 2 + .05 for o in b.tops): best = (0., y, z)
        if best is not None: t.x, t.y, t.z = best; t.base = b; b.tops.append(t)
    for i, t in enumerate(its):
        if t.kind not in TOPS or t.size[2] > 1.2 or (i % 11 == 3 and t.kind != 'tv'): continue          # some small ones hang by themselves, for the gaps
        c = [j for j in range(max(0, i - 26), min(len(its), i + 26)) if its[j].kind in TOPS[t.kind] and its[j].base is None and len(its[j].tops) < (3 if its[j].kind in ('sofa', 'bed') else 1)]; c.sort(key=lambda j: (its[j].n != t.n, abs(j - i)))          # the nearest piece in the files that it could stand on, its own photograph first
        for j in c[:14]:
            if t.size[1] <= its[j].size[1] * 1.12 + .05 and t.size[0] <= its[j].size[0] * 1.35 + .12: stack(its[j], t)
            if t.base is not None: break
    for i, t in enumerate(its):          # a rolled carpet over something low and wide
        if t.kind != 'rug': continue
        c = [j for j in range(max(0, i - 70), min(len(its), i + 70)) if its[j].base is None and its[j].kind in ('coffee_table', 'sofa', 'dresser', 'desk', 'bed', 'dining_table', 'side_table', 'ottoman') and its[j].size[1] > .62 * t.size[1] and its[j].size[2] < 1.15 and sum(o.kind == 'rug' for o in its[j].tops) == 0]; c.sort(key=lambda j: abs(j - i))
        for j in c:
            b = its[j]; z = max([b.size[2]] + [o.z + o.size[2] for o in b.tops]) + .16
            if z + t.size[2] < PITCH - .07: t.x, t.y, t.z = 0., float(RNG.uniform(-.05, .05)), z; t.base = b; b.tops.append(t); break
    base = [t for t in its if t.base is None]; print(len(base), 'stand by themselves;', len(its) - len(base), 'float over something'); ext = lambda t: (max([t.size[0] / 2] + [abs(o.x) + o.size[0] / 2 for o in t.tops]), max([t.size[1] / 2] + [abs(o.y) + o.size[1] / 2 for o in t.tops])); allclear = lambda t, x, y, z: clear(t, x, y, z) and all(clear(o, x + o.x, y + o.y, z + o.z) for o in t.tops)
    thin = [i for i, t in enumerate(base) if not t.tops and t.kind in ('chair', 'nightstand', 'side_table', 'office_chair', 'clock', 'filing', 'armchair', 'mirror', 'ottoman', 'tv') and t.size[1] < .95]; KEPT = [base[i] for i in thin[3::max(1, len(thin) // 150)]][:150]; kept = set(map(id, KEPT)); base = [t for t in base if id(t) not in kept]
    # ---- the lines
    CY = .05; NY = int(2 * BY / CY); sky = np.full((NS, NY), BX0); q = collections.deque(base); placed = []; lines = [0]; yi = lambda y: int(np.clip((y + BY) / CY, 0, NY - 1)); front = lambda k, y0, y1: float(sky[k, yi(y0 + .01):yi(y1 - .01) + 1].max())
    def down(t, k, x, y): ex, ey = ext(t); t.x, t.y, t.z, t.k = x, y, Z0 + PITCH * k, k; placed.append(t); sky[k, yi(y - ey + .01):yi(y + ey - .01) + 1] = x + ex
    def tangent(t, k, side, lim, ymin=None):
        """As near the figure as the piece can hang on storey k, on its left (side 1) or right (-1): (x, y of its middle), how badly its edge follows the outline."""
        ex, ey = ext(t); z = Z0 + PITCH * k; y = EYE[1]
        for _ in range(3):
            f = front(k, y - ey, y + ey); x = f + ex + (0 if f <= BX0 + 1e-6 else GX); yy = EYE[1] - side * ey * .6; st = .12
            if ymin is not None: yy = max(yy, ymin + ey) if side > 0 else min(yy, ymin - ey)
            while side * (yy - lim) < 0 and not allclear(t, x, yy, z): yy += side * st
            if side * (yy - lim) >= 0: return None
            yy -= side * st
            if ymin is not None: yy = max(yy, ymin + ey) if side > 0 else min(yy, ymin - ey)
            while not allclear(t, x, yy, z): yy += side * .01
            if abs(yy - y) < .02: break
            y = yy
        y = yy; u, v = look(t, x, y, z); j = np.clip(((v + .08) / RES).astype(int), 0, mh - 1); lo, hi = j.min(), j.max(); g = []
        for a in np.linspace(lo, hi, 9)[:-1].astype(int):
            m = (j >= a) & (j <= a + max(2, (hi - lo) // 8)); row = np.flatnonzero(MASK[min(mh - 1, a + (hi - lo) // 16)])
            if m.any() and len(row): e = (row[-1] if side > 0 else row[0]) * RES - UH; g.append(abs((u[m].min() if side > 0 else u[m].max()) - e))
        return x, y, float(np.mean(g)) if g else 9.
    def run(k, ya, yb, s, deep=18):
        """Pieces side by side from ya to yb, the last one flush with yb."""
        Wd = abs(yb - ya); L = []; w = 0
        while q and len(L) < 40:
            pick = None
            for a in range(min(len(q), deep)):
                t = q[a]; hw = 2 * ext(t)[1]
                if w + hw + G0 * len(L) <= Wd + 1e-6 and front(k, min(ya, yb), max(ya, yb)) + 2 * ext(t)[0] < BX1 + .02: pick = a; break
            if pick is None: break
            t = q[pick]; del q[pick]; L.append(t); w += 2 * ext(t)[1]
        if not L: return 0
        n = len(L); gap = min(GMAX, (Wd - w) / max(1, n - 1)) if n > 1 else 0; y = yb - s * (w + gap * (n - 1)); got = 0
        for t in L:
            ex, ey = ext(t); yc = y + s * ey; f = front(k, yc - ey, yc + ey); x = f + ex + (0 if f <= BX0 + 1e-6 else GX + RNG.uniform(0, .10)); z = Z0 + PITCH * k; y = yc + s * (ey + gap)
            if x + ex > BX1 + .05 or not allclear(t, x, yc, z): q.appendleft(t); continue
            down(t, k, x, yc); got += 1
        return got
    def half(k, side, ymin=None):
        """One line on storey k from the figure out to the wall, set flush at both ends."""
        best = None
        for a in range(min(len(q), 24)):
            t = q[a]
            if 2 * ext(t)[1] > 4: continue
            r = tangent(t, k, side, side * (BY - ext(t)[1]), ymin)
            if r is None or r[0] + ext(t)[0] > BX1 + .03: continue
            c = r[2] + .0004 * a + (0 if r[2] < 8 else .02)
            if best is None or c < best[0]: best = (c, a, r)
        if best is None: return False
        t = q[best[1]]; del q[best[1]]; x, y, _ = best[2]; down(t, k, x, y); lines[0] += 1; ey = ext(t)[1]; run(k, y + side * (ey + G0), side * BY, side); return y - side * ey
    def full(k, deep=18): lines[0] += 1; return run(k, -BY, BY, 1, deep) if RNG.random() < .5 else run(k, BY, -BY, -1, deep)
    def span(k, x):
        """Where the figure stands on storey k about depth x: from, to; or nothing."""
        lo, hi = 1e9, -1e9
        for xx in (x, x + .9):
            z0, z1 = Z0 + PITCH * k, Z0 + PITCH * k + 1.4; d = xx - EYE[0]; j0, j1 = max(0, int(((z0 - EYE[2]) / d + .08) / RES)), min(mh, int(((z1 - EYE[2]) / d + .08) / RES))
            if j1 <= j0: continue
            c = MASK[j0:j1].any(0)
            if c.any(): i = np.flatnonzero(c); lo = min(lo, EYE[1] + (i[0] * RES - UH) * d); hi = max(hi, EYE[1] + (i[-1] * RES - UH) * d)
        return (lo, hi) if hi > lo else None
    dead = set(); guard = 0
    while q and len(dead) < NS and guard < 4000:
        guard += 1; k = min((k for k in range(NS) if k not in dead), key=lambda k: (round(float(sky[k].mean()), 1), -k)); x = float(sky[k].mean()) + .5; s = span(k, x); before = len(placed)
        if s is None: full(k)
        else: e = half(k, 1); half(k, -1, None if e is False else e - G0)
        if len(placed) == before and not full(k, 400): dead.add(k)
    # round the figure nothing may shine through that is not her: small pieces, the ones kept back and some from the rows, are hung along her outline
    if os.environ.get('HANG_DUMP'): pickle.dump((placed, KEPT, P, MASK, DIST, RES, UH, V0, V1), open(W / 'before.pkl', 'wb'))
    placed, left = outline(placed, KEPT, P, MASK, DIST, RES, UH, V0, V1); q.extend(left)
    # what is left over goes wherever there is still room for it: behind, between, beside
    left = list(q); q.clear(); n0 = len(left)
    if left:
        CG = .06; gx, gy = int((BX1 - BX0) / CG) + 1, int(2 * BY / CG) + 1; occ = np.zeros((NS, gx, gy), np.uint8)
        for t in placed: ex, ey = ext(t); occ[max(0, int((t.z - Z0) / PITCH + 1e-6)):int((t.z + max([t.size[2]] + [o.z + o.size[2] for o in t.tops]) - Z0) / PITCH) + 1, max(0, int((t.x - ex - BX0 - .10) / CG)):int((t.x + ex - BX0 + .10) / CG) + 1, max(0, int((t.y - ey + BY - .14) / CG)):int((t.y + ey + BY + .14) / CG) + 1] = 1
        for t in sorted(left, key=lambda t: -ext(t)[0] * ext(t)[1]):
            ex, ey = ext(t); a, b = int(math.ceil(2 * ex / CG)) + 1, int(math.ceil(2 * ey / CG)) + 1; best = None
            for k in RNG.permutation(NS):
                I = cv2.integral(occ[k]); S = I[a:, b:] - I[:-a, b:] - I[a:, :-b] + I[:-a, :-b]; i, j = np.nonzero(S == 0)
                for m in RNG.permutation(len(i))[:60]:
                    x, y = BX0 + (i[m] + a / 2) * CG, -BY + (j[m] + b / 2) * CG
                    if x + ex < BX1 + .05 and abs(y) + ey < BY + .02 and allclear(t, x, y, Z0 + PITCH * k): best = (k, x, y, i[m], j[m]); break
                if best: break
            if best is None: q.append(t); continue
            k, x, y, i, j = best; down(t, int(k), x, y); occ[k, max(0, i - 2):i + a + 2, max(0, j - 2):j + b + 2] = 1
    print(len(placed), 'placed in', lines[0], 'lines;', n0, 'found a gap later;', len(q), 'left over', collections.Counter(t.kind for t in q)); allp = []
    for t in placed:
        allp.append((t, t.x, t.y, t.z))
        for o in t.tops: allp.append((o, t.x + o.x, t.y + o.y, t.z + o.z))
    print(len(allp), 'hang; storeys end at', [round(float(sky[k].mean()), 1) for k in range(NS)]); out = [dict(n=t.n, ds=t.ds, kind=t.kind, src=t.src, tint=tuple(t.tint), size=t.size, p=(float(x), float(y), float(z)), floats=t.base is not None, seen=t.seen) for t, x, y, z in allp]
    shade(out, P, DIST, RES, UH)
    # each one hangs from one to four cables, which end at whatever is over them
    if draw: door(out, P, MASK, RES, UH)
    return out, P

SMALL = 'chair mirror office_chair side_table ottoman nightstand filing clock tv pillow'.split()
def light(src, _c={}):
    """how light a model is, on the whole"""
    if src not in _c: z = np.load(W / f'fine/{src}.npz'); A = z['A'].astype(float) / 255; T = z['V'][z['F']].astype(float); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); u = z['U'][z['F']].mean(1); n = A.shape[0]; C = A[np.clip((u[:, 1] * n).astype(int), 0, n - 1), np.clip((u[:, 0] * n).astype(int), 0, n - 1), :3] ** 2.2; _c[src] = (C * a[:, None]).sum(0) / a.sum()
    return _c[src]
lum = lambda src, tint: float((light(src) * np.array(tint)) @ [.3, .6, .1])
def outline(placed, kept, P, MASK, DIST, RES, UH, V0, V1, most=260):
    """The last hour of hanging: small pieces taken from the back of the room and hung one by one along her outline, each where it shuts out most of the light that is not her."""
    import heapq
    R2 = .0018; w2, h2 = int(2 * .16 / R2), int(.56 / R2); U0, Y0 = -.16, .02; E = EYE; GAP = .06          # a window on the plane before the eye: (y, z) / x
    px = lambda V: np.c_[(V[:, 1] / V[:, 0] - U0) / R2 - .5, (V[:, 2] / V[:, 0] - Y0) / R2 - .5]
    def sil(q, x, y, z, im=None):
        V = q['V'] + [x, y, z] - E; V[:, 0] = np.maximum(V[:, 0], .05); T = np.clip(np.round(px(V)[q['F']] * 16), -3e5, 3e5).astype(np.int32); im = np.zeros((h2, w2), np.uint8) if im is None else im
        for a in T: cv2.fillConvexPoly(im, a, 1, cv2.LINE_8, 4)
        return im
    ii, jj = np.meshgrid(((np.arange(w2) + .5) * R2 + U0 + UH) / RES - .5, ((np.arange(h2) + .5) * R2 + Y0 + .08) / RES - .5); far = cv2.remap(DIST.astype(np.float32), ii.astype(np.float32), jj.astype(np.float32), cv2.INTER_LINEAR, borderValue=1.); her = (cv2.remap(MASK, ii.astype(np.float32), jj.astype(np.float32), cv2.INTER_LINEAR) > 127) | (far < .0012); vv = (np.arange(h2)[:, None] + .5) * R2 + Y0
    hull = np.zeros((h2, w2), np.uint8); cv2.fillConvexPoly(hull, cv2.convexHull(np.argwhere(her)[:, ::-1].astype(np.int32)), 1); W_ = np.where(~her & (far < .085) & (vv > V0 - .020) & (vv < V1 + .08), np.exp(-far / .02) * (1 + 2. * hull) * (1 + 2.5 * np.clip((vv - V0 - .74 * (V1 - V0)) / (.05 * (V1 - V0)), 0, 1)), 0).astype(np.float32)
    n = np.zeros((h2, w2), np.int32); own = {}; ALL = [(o, t.x + dx, t.y + dy, t.z + dz) for t in placed for o, dx, dy, dz in [(t, 0, 0, 0)] + [(o, o.x, o.y, o.z) for o in t.tops]]
    for o, x, y, z in ALL:
        im = sil(P[(o.kind, o.src)], x, y, z); n += im
        if o.kind in SMALL and not o.tops and o.base is None and o.size[1] < .95 and o.size[2] < 1.45 and x > 19.5: own[id(o)] = im
    take = [t for t in placed if id(t) in own and float(W_[(own[id(t)] > 0) & (n == 1)].sum()) < 1.5]; take.sort(key=lambda t: (float(W_[(own[id(t)] > 0) & (n == 1)].sum()) > 0, -t.x)); per = {}; out_ = []          # at most so many of one model, from the back
    for t in take:
        if per.get(t.src, 0) < 14: per[t.src] = per.get(t.src, 0) + 1; out_.append(t)
    for t in out_: n -= own[id(t)]
    home = {id(t): (t.x, t.y, t.z, t.k) for t in out_}; have = collections.defaultdict(list); [have[(t.kind, t.src)].append(t) for t in out_ + list(kept)]; gone = set(map(id, out_)); dark = {k: 1.1 - min(.75, 1.6 * min(lum(k[1], c) for c in next(e[5] for e in K.KINDS[k[0]] if e[0] == k[1]))) for k in have}; BOX = [(x, y, z, o.size[0] / 2, o.size[1] / 2, o.size[2]) for o, x, y, z in ALL if id(o) not in gone]; want = np.where(n == 0, W_, 0).astype(np.float32); first = float(want.sum()); print(len(out_), 'small pieces taken down,', len(kept), 'kept back, to be hung along the outline')
    C = {}; Q = []
    def shut(c, b): x, y, z, dx, dy, h = b; d = c['d']; ex, ey, eh = c['s']; X = E[0] + d; return None if abs(x - X) >= dx + ex + GAP else ((y - dy - ey - GAP - E[1]) / d, (y + dy + ey + GAP - E[1]) / d, (z - eh - GAP - E[2]) / d, (z + h + GAP - E[2]) / d)
    def bar(c, b):          # where its middle, or its foot, may not be because something hangs there
        r = shut(c, b)
        if r: i0, i1, j0, j1 = [int(round(v)) for v in ((r[0] - U0) / R2 - .5, (r[1] - U0) / R2 - .5, (r[2] - Y0) / R2 - .5, (r[3] - Y0) / R2 - .5)]; c['no'][max(0, j0):max(0, j1 + 1), max(0, i0):max(0, i1 + 1)] = 1
    for key in have:
        q = P[key]; s = q['size']
        for d in (9., 11., 13., 15., 17., 19., 21., 23., 25., 26.5, 27.6):
            for v in (.13, .22, .31, .40):
                x = E[0] + d; z = E[2] + v * d
                if x + s[0] / 2 > BX1 or x - s[0] / 2 < BX0: continue
                im = sil(q, x, E[1], z); jx = np.flatnonzero(im.any(1)); ix = np.flatnonzero(im.any(0))
                if not len(jx): continue
                k = im[jx[0]:jx[-1] + 1, ix[0]:ix[-1] + 1].astype(np.float32); c = dict(key=key, d=d, v=v, s=(s[0] / 2, s[1] / 2, s[2]), k=k, a=(int(round(-U0 / R2 - .5)) - ix[0], int(round((v - Y0) / R2 - .5)) - jx[0]))          # the anchor: its middle, its foot
                pad = 80; H_ = cv2.copyMakeBorder(her.astype(np.float32), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); c['hit'] = cv2.filter2D(H_, cv2.CV_32F, k, anchor=(min(max(c['a'][0], 0), k.shape[1] - 1), min(max(c['a'][1], 0), k.shape[0] - 1)), borderType=cv2.BORDER_CONSTANT)[pad:-pad, pad:-pad] > .5
                c['off'] = (c['a'][0] - min(max(c['a'][0], 0), k.shape[1] - 1), c['a'][1] - min(max(c['a'][1], 0), k.shape[0] - 1)); c['no'] = np.zeros((h2, w2), np.uint8); y_ = (np.arange(w2) + .5) * R2 + U0; z_ = (np.arange(h2) + .5) * R2 + Y0; c['no'][:, np.abs(E[1] + y_ * d) + s[1] / 2 > BY] = 1; c['no'][(E[2] + z_ * d < Z0) | (E[2] + z_ * d + s[2] > GRID - .9) | (np.abs(z_ - v) > .062)] = 1
                for b in BOX: bar(c, b)
                C[len(C)] = c; heapq.heappush(Q, (-1e9, len(C) - 1))
    def best(c):
        """where on the plane it shuts out most; its gain there"""
        k = c['k']; a = (min(max(c['a'][0], 0), k.shape[1] - 1), min(max(c['a'][1], 0), k.shape[0] - 1)); g = cv2.filter2D(want, cv2.CV_32F, k, anchor=a, borderType=cv2.BORDER_CONSTANT); no = c['no'] > 0; g = np.where(c['hit'] | no, -1, g); m = int(g.argmax()); return float(g.flat[m]) * dark[c['key']], m % w2, m // w2
    hung = 0; NEW, on = [], []; exact = lambda q, x, y, z: q['W'] + [x, y, z] - E
    def free(q, x, y, z, m=.0010): V = exact(q, x, y, z); i, j = ((V[:, 1] / V[:, 0] + UH) / RES).astype(int), ((V[:, 2] / V[:, 0] + .08) / RES).astype(int); ok = (i >= 0) & (j >= 0) & (i < MASK.shape[1]) & (j < MASK.shape[0]); return not (DIST[j[ok], i[ok]] < m).any()
    while Q and hung < most:
        g0, i = heapq.heappop(Q); c = C[i]
        if not have[c['key']]: continue
        g, u, v = best(c)
        if g < 1.6: continue
        if Q and g < -Q[0][0] - 1e-6: heapq.heappush(Q, (-g, i)); continue
        q = P[c['key']]; d = c['d']; x = E[0] + d; y0, z0 = E[1] + ((u + .5) * R2 + U0) * d, E[2] + ((v + .5) * R2 + Y0) * d; top = None
        for dy in np.arange(-3, 3.1, .5):
            for dz in np.arange(-3, 3.1, .5):
                y, z = y0 + dy * R2 * d, z0 + dz * R2 * d
                if not free(q, x, y, z) or any(abs(b[0] - x) < b[3] + c['s'][0] + .03 and abs(b[1] - y) < b[4] + c['s'][1] + .03 and z < b[2] + b[5] + .03 and b[2] < z + c['s'][2] + .03 for b in BOX): continue
                e = float(want[sil(q, x, y, z) > 0].sum()) * dark[c['key']]
                if top is None or e > top[0]: top = (e, y, z)
        if top is None or top[0] < .5 * g: c['no'][max(0, v - 2):v + 3, max(0, u - 2):u + 3] = 1; heapq.heappush(Q, (-g, i)); continue
        t = have[c['key']].pop(); t.x, t.y, t.z = x, top[1], top[2]; t.k = int(np.clip((t.z - Z0) / PITCH, 0, NS - 1)); t.tint = min(next(e[5] for e in K.KINDS[t.kind] if e[0] == t.src), key=lambda c: lum(t.src, c)); b = (t.x, t.y, t.z, t.size[0] / 2, t.size[1] / 2, t.size[2]); BOX.append(b); NEW.append(b); want[sil(q, t.x, t.y, t.z) > 0] = 0; hung += 1; gone.discard(id(t)); on.append(t)
        for c_ in C.values(): bar(c_, b)
        heapq.heappush(Q, (-g, i))
    left = []; back = 0
    for t in (t for v in have.values() for t in v):          # the others go back where they hung, unless something is there now
        if id(t) not in home: left.append(t); continue
        t.x, t.y, t.z, t.k = home[id(t)]
        if any(abs(b[0] - t.x) < b[3] + t.size[0] / 2 + GAP and abs(b[1] - t.y) < b[4] + t.size[1] / 2 + GAP and t.z < b[2] + b[5] + GAP and b[2] < t.z + t.size[2] + GAP for b in NEW): left.append(t)
        else: on.append(t); back += 1
    print(f'{hung} hung along the outline; stray light left {float(want.sum()) / max(first, 1e-6):.0%}; {back} went back, {len(left)} look for a new place'); return [t for t in placed if id(t) not in home] + on, left

def shade(L, P, DIST, RES, UH):
    """what hangs close to her is dark wood and dark cloth: a light piece there gets a darker coat"""
    n = 0
    for t in L:
        Q = P[(t['kind'], t['src'])]['W'] + t['p'] - EYE; i, j = ((Q[:, 1] / Q[:, 0] + UH) / RES).astype(int), ((Q[:, 2] / Q[:, 0] + .08) / RES).astype(int); ok = (Q[:, 0] > .2) & (i >= 0) & (j >= 0) & (i < DIST.shape[1]) & (j < DIST.shape[0])
        if not ok.any() or t['kind'] in ('lamp', 'chandelier', 'mirror'): continue
        d = float(DIST[j[ok], i[ok]].min()); l = lum(t['src'], t['tint']); m = .13 + max(0, d - .010) * 9
        if d < .045 and l > m: k = max(.2, round(m / l * 5) / 5); t['tint'] = tuple(round(float(c) * k, 3) for c in t['tint']); n += 1
    print(n, 'pieces near her darkened')

def door(L, P, MASK, RES, UH, path=None, f=2600, Wd=1000, Hd=1500):
    im = np.full((Hd, Wd), 255, np.uint8)
    for t in sorted(L, key=lambda t: -t['p'][0]):
        q = P[(t['kind'], t['src'])]; V = q['V'] + t['p'] - EYE; d = np.maximum(V[:, 0], .05); u = np.c_[Wd / 2 - V[:, 1] / d * f, Hd * .93 - V[:, 2] / d * f]; T = np.clip(np.round(u[q['F']] * 8), -3e4, 3e4).astype(np.int32); g = int(40 + 110 * np.clip((t['p'][0] - BX0) / (BX1 - BX0), 0, 1))
        for tr in T: cv2.fillConvexPoly(im, tr, g, cv2.LINE_8, 3)
    ov = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    for c_ in cv2.findContours(MASK, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]: pt = c_[:, 0].astype(float); uu = pt[:, 0] * RES - UH; vv = pt[:, 1] * RES - .08; cv2.polylines(ov, [np.round(np.c_[Wd / 2 - uu * f, Hd * .93 - vv * f]).astype(np.int32)], True, (0, 0, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(path or W / 'door.png'), ov); print('open share above the slot', round(float((im[:int(Hd * .90)] == 255).mean()), 4))



# ---- what holds them, what names them, and from where each can be seen
FOUR = 'sofa bed desk dresser bookshelf nightstand side_table coffee_table dining_table piano filing ottoman armchair chair office_chair'.split(); TWO = 'mirror tv pillow clock rug'.split(); GRID = 15.55
TAG = (.092, .058)          # a card, in metres
def ties(P):
    """for every shape: the places its cables are tied to, and the place its card hangs from"""
    out = {}
    for (kind, src), q in P.items():
        z = np.load(W / f'fine/{src}.npz'); T = z['V'][z['F']].astype(float); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = np.random.default_rng(5); f = r.choice(len(T), 30000, p=a / a.sum()); b = r.dirichlet((1, 1, 1), 30000); S = np.concatenate([(T[f] * b[:, :, None]).sum(1), T.reshape(-1, 3)]); d, w, h = q['size']; C = []
        if kind in FOUR:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for k in np.linspace(.90, .15, 26):
                        m = np.hypot(S[:, 0] - sx * d / 2 * k, S[:, 1] - sy * w / 2 * k) < .022
                        if m.sum() > 1: j = np.flatnonzero(m)[S[m, 2].argmax()]; C.append(S[j]); break
            C = [c for i, c in enumerate(C) if all(np.linalg.norm(c - o) > .05 for o in C[:i])]
        elif kind in TWO:
            for sy in (-1, 1):
                for k in np.linspace(.74, .1, 20):
                    m = np.abs(S[:, 1] - sy * w / 2 * k) < .02
                    if m.sum() > 2 and S[m, 2].max() > .45 * h: j = np.flatnonzero(m)[S[m, 2].argmax()]; C.append(S[j]); break
        else: C.append(S[S[:, 2].argmax()])
        best = None
        for y0 in (-.30, -.2, -.38, .3, .2, 0, -.1, .1):          # the card: on the right of its front, below the middle
            m = (np.abs(S[:, 1] - y0 * w) < max(.02, .03 * w)) & (S[:, 2] > .30 * h) & (S[:, 2] < .85 * h)
            if m.sum() < 3: continue
            G = S[m]; x = G[:, 0].min(); g = G[G[:, 0] < x + .012]; g = g[g[:, 2].argmin()] if kind in ('sofa', 'bed', 'armchair', 'ottoman') else g[len(g) // 2]; c = (x + d / 2) + .02 * abs(y0 + .3)
            if best is None or c < best[0]: best = (c, g)
        g = best[1] if best else S[S[:, 0].argmin()]; out[(kind, src)] = (np.array(C), g)
    return out

def over_her(c):
    """whether a cable going up from here would be seen, from the door, before the light that is her"""
    M, RES, UH = HER; d = c[0] - EYE[0]; i, j0, j1 = int(((c[1] - EYE[1]) / d + UH) / RES), max(0, int(((c[2] - EYE[2]) / d + .08) / RES)), int(((GRID - EYE[2]) / d + .08) / RES); return 0 <= i < M.shape[1] and bool(M[j0:j1, i].any())

def rig(L, P, rays=30000, eyes=22):
    R = ties(P); keys = list(P); kid = {k: i for i, k in enumerate(keys)}; pts = []; own = []; tags = []; rng = np.random.default_rng(8)
    for i, t in enumerate(L):
        C, g = R[(t['kind'], t['src'])]; o = np.array(t['p'])
        if len(C) > 2 and any(over_her(c + o) for c in C): C = C[[0, -1]]          # what hangs lower than she does hangs from two cables only, so that few lines cross her
        pts += [c + o for c in C]; own += [i] * len(C); tags.append(g + o)
    pts, own = np.array(pts), np.array(own); nx, ny = 15, 13; E, G = [], []
    for j in range(ny):
        for i in range(nx): x0, y0 = X0 + 2 * i, -13 + 2 * j; e = np.c_[rng.uniform(x0, x0 + 2, eyes), np.clip(rng.uniform(y0, y0 + 2, eyes), -YH, YH), rng.choice([1.02, 1.64, 1.75, 2.1, -1.64, -1.64, -1.1], eyes)]; E.append(e); G.append([-1] + [0] * 7)
    e = np.c_[rng.uniform(-2, 13.2, eyes), rng.uniform(-2.2, 1.8, eyes), rng.uniform(1.5, 1.8, eyes)]; E.append(e); G.append([0, 13.27, -1.35, .95, 0, 3.5, 0, 0]); e = np.c_[rng.uniform(43.6, 64, eyes), rng.uniform(-2, 16, eyes), rng.uniform(1.3, 1.9, eyes)]; E.append(e); G.append([0, 43.3, 6.3, 9.1, 0, 3.5, 0, 0])
    B = [np.array([len(keys), len(L), len(pts), len(E), eyes, rays], '<u4').tobytes()]
    for k in keys: V, F = P[k]['V'], P[k]['F']; B += [np.array([len(V), len(F)], '<u4').tobytes(), V.astype('<f4').tobytes(), F.astype('<u4').tobytes()]
    for t in L: B += [np.array([kid[(t['kind'], t['src'])]], '<u4').tobytes(), np.array(t['p'], '<f4').tobytes()]
    B += [np.c_[pts, own].astype('<f4').tobytes(), np.concatenate(E).astype('<f4').tobytes(), np.array(G, '<f4').tobytes()]; (W / 'see.in').write_bytes(b''.join(B)); import subprocess; subprocess.run([str(W.parent / 'bake/hangsee'), str(W / 'see.in'), str(W / 'see.out')], check=True); o = (W / 'see.out').read_bytes(); n = len(pts); up = np.frombuffer(o, '<f4', n); who = np.frombuffer(o, '<i4', n, n * 4); S = np.frombuffer(o, np.uint8, len(E) * len(L), n * 8).reshape(len(E), len(L))
    top = np.minimum(up, GRID); print(f'{n} cables, {int((who < 0).sum())} of them up to the ceiling, {float((top - pts[:, 2]).sum()):.0f} m; from one spot {S[:-2].sum(1).mean():.0f} pieces are to be seen on average, at most {S[:-2].sum(1).max()}, from the hall {S[-2].sum()}, from the heap {S[-1].sum()}')
    return dict(cables=np.c_[pts, top], own=own, who=who, tags=np.array(tags), see=S, grid=(X0, -13., 2., nx, ny))

if __name__ == '__main__': L, P = arrange(); pickle.dump((L, rig(L, P)), open(W / 'layout.pkl', 'wb'))
