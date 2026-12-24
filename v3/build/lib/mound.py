"""The mound as the lawns see it: of the 180,000 things (zones/east.py --things writes out where each lies) those that show from where a visitor can stand, the large and near ones in their coarse shape, the rest as boxes of their size and colour."""
import math
import numpy as np
from .mesh import Part, smooth, unit
from .drawn import WORK
from .seen import seen
BX = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float); BF = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]); BN = np.array([(0, 0, -1), (0, 0, 1), (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)], float)


def turn(q): x, y, z, w = np.asarray(q, float).T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], 1)


def mound(eyes, walls, move, high=(), keep=lambda p: np.ones(len(p), bool), tris=80000, share=.82, mat='heap_', rays=400000, seed=4):
    """move: from the East Room's measure to this place's, one point for each thing. keep: which of them are there at all. high: those of the eyes that look down on it. -> [the things, what lies under them]; .COL is the colour of each corner (tinted())."""
    Z = np.load(WORK / 'zones/east/things.npz'); r = np.random.default_rng(seed); k, q = Z['k'], Z['q']; p = np.asarray(move(Z['p'].astype(float)), float); on = keep(p); k, q, p = k[on], q[on], p[on]; S = []
    vo, fo = np.r_[0, np.cumsum(Z['n2'][:, 0])], np.r_[0, np.cumsum(Z['n2'][:, 1])]
    for i in range(len(Z['n2'])): S.append((Z['V2'][vo[i]:vo[i + 1]].astype(float), Z['F2'][fo[i]:fo[i + 1]], (Z['C2'][vo[i]:vo[i + 1]] / 255.0) ** 2))
    eyes = np.asarray(eyes, float); hits = seen([Part(V, F) for V, F, _ in S], k, p, q, eyes, walls, rays).astype(float); w = np.flatnonzero(hits > 0); size = np.array([np.ptp(V, axis=0).max() for V, _, _ in S])[k]
    from scipy.spatial import cKDTree
    d = np.percentile(np.linalg.norm(eyes[None, ::max(1, len(eyes) // 60)] - p[w][:, None], axis=2), 12, axis=1); a = size[w] / d; o = np.argsort(-hits[w]); w, a = w[o], a[o]          # those that take up most of the view come first
    E = np.concatenate([eyes[r.choice(len(eyes), min(26, len(eyes)), replace=False)], np.asarray(high, float).reshape(-1, 3)]); R = turn(q[w]); V_, F_, N_, C_ = [], [], [], []; n = nt = 0; whole = {}; cnt = [0, 0]; close = cKDTree(np.array([e for e in eyes if e[2] < 3])).query(p[w])[0]; tell = []
    for i, j in enumerate(w):
        V, F, C = S[k[j]]; tn = r.uniform(.72, 1.0)
        if close[i] < 16.5 and hits[j] > 5 and size[j] > .16: c_ = R[i] @ ((V.min(0) + V.max(0)) / 2) + p[j]; tell.append((*c_, float(np.linalg.norm(np.ptp(V, axis=0))) / 2, str(Z['kind'][k[j]])))
        if a[i] < .0045 or hits[j] < 2 or nt > tris: continue
        if a[i] > .0085 and nt < tris * share:
            if k[j] not in whole:
                g = smooth(Part(V.copy(), F.copy()), 42); near = cKDTree(V).query(g.V)[1]; whole[k[j]] = (g.V, g.F, g.N, C[near])
            v, f, nn, c = whole[k[j]]; v = v @ R[i].T + p[j]; T = v[f]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = (np.einsum('ni,mni->mn', fn, E[:, None] - T.mean(1)[None]) > 0).any(0); u, inv = np.unique(f[ok], return_inverse=True)
            if not len(u): continue
            V_.append(v[u]); N_.append(nn[u] @ R[i].T); C_.append(c[u] * tn); F_.append(inv.reshape(-1, 3) + n); n += len(u); nt += int(ok.sum()); cnt[0] += 1
        else:
            lo, hi = V.min(0), V.max(0); h = np.maximum((hi - lo) / 2 * .86, .012); v = ((lo + hi) / 2 + BX * h) @ R[i].T + p[j]; bn = BN @ R[i].T; ok = (np.einsum('ni,mni->mn', bn, E[:, None] - v[BF].mean(1)[None]) > 0).any(0); m = int(ok.sum())
            if not m: continue
            V_.append(v[BF[ok]].reshape(-1, 3)); N_.append(np.repeat(bn[ok], 4, 0)); C_.append(np.repeat(C[F].mean((0, 1))[None] * tn, 4 * m, 0) * np.repeat(r.uniform(.86, 1.1, (m, 1)), 4, 0)); b = np.arange(m)[:, None] * 4 + n; F_.append(np.concatenate([b + [0, 1, 2], b + [0, 2, 3]])); n += 4 * m; nt += 2 * m; cnt[1] += 1
    P = Part(np.concatenate(V_), np.concatenate(F_), mat, N=np.concatenate(N_), bake='vtx'); C = np.concatenate(C_); P.COL = (C + (C.mean(1, keepdims=True) - C) * .34) * .80          # by night
    from scipy.ndimage import minimum_filter; gz = minimum_filter(Z['gz'].astype(float), 3); G = np.c_[Z['gx'].ravel(), Z['gy'].ravel(), np.minimum(gz, 15.5).ravel() - .9]; top = (G[:, 2] > -1.6) & (G[:, 0] > 25.6); G = np.asarray(move(G), float); hh, ww = Z['gx'].shape; i = np.arange(hh * ww).reshape(hh, ww); ok = (top & keep(G)).reshape(hh, ww); m = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; a_, b_, c_, d_ = i[:-1, :-1][m], i[:-1, 1:][m], i[1:, 1:][m], i[1:, :-1][m]; core = smooth(Part(G, np.r_[np.c_[a_, b_, c_], np.c_[a_, c_, d_]], 'hollow', bake='vtx'), 80); core = core if core.N[:, 2].mean() > 0 else core.flip()
    # under the house itself its map says wall, not heap: that part is left out
    P.tell = tell; print(f'  mound: {len(w)} things show, {cnt[0]} in their shape and {cnt[1]} as boxes, {nt} triangles, {n} corners; {len(core.F)} under them, top {p[w][:, 2].max():.1f}'); return P, core


def tinted(sc, grey=.42):
    """Every thing in its own colour, though they are all of one material: the colour is put into the light."""
    was = getattr(sc, 'retouch_v', None)
    def go():
        was and was(); o = 0
        for p in sc.vtp:
            c = getattr(p, 'COL', None)
            if c is not None and p.mat == 'heap_': sc.vlight[o:o + len(p.V), :3] *= np.clip(c, .004, .9) / grey
            o += len(p.V)
    sc.retouch_v = go


def words(sc, P, order):
    """What each of the things near enough to click is called (build/files/words.py); order: the list the viewer keeps them in."""
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'files')); from words import C
    L = [[round(float(x), 2), round(float(y), 2), round(float(z), 2), round(q, 2), order.index(C[c])] for x, y, z, q, c in P.tell if C.get(c) in order]; sc.extra['pile'] = L; print('  to click:', len(L), 'of', len(P.tell))
