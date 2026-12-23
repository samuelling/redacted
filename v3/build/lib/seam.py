"""Where a stretch of corridor meets its own copy, the light on the two ends has to agree."""
import numpy as np, warnings
from scipy.spatial import cKDTree
def texels(p, W, H, edge=1.6):
    """Every texel of the light sheet that lies on this part or within a pixel or so of it: (row, column, place, facing)."""
    uv = p.LUV * [W, H] - .5; R, C, P, N = [], [], [], []
    for f in p.F:
        t = uv[f]; lo = np.maximum(np.floor(t.min(0) - edge).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + edge).astype(int), (W - 1, H - 1)); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-7: continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); b = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; a = 1 - b - c; far = [np.linalg.norm(t[(i + 1) % 3] - t[(i + 2) % 3]) * edge / abs(d) for i in range(3)]; ok = (a > -far[0]) & (b > -far[1]) & (c > -far[2]); w = np.stack([a[ok], b[ok], c[ok]], 1); R.append(Y[ok]); C.append(X[ok]); P.append(np.c_[w @ p.V[f], np.minimum(w.min(1), 0)]); N.append(np.tile(p.N[f].mean(0), (len(w), 1)))
    return (np.concatenate(R), np.concatenate(C), np.concatenate(P), np.concatenate(N)) if R else None
def close(sc, E, D, tag, x0, x1, reach=1.25, band=.10):
    H, W = E.shape[:2]; T = [t for t in (texels(p, W, H) for p in sc.lmp if p.tag == tag) if t]; r, c, P, N = (np.concatenate([t[i] for t in T]) for i in range(4)); o = np.argsort(-P[:, 3], kind='stable'); r, c, P, N = r[o], c[o], P[o], N[o]; _, k = np.unique(r.astype(np.int64) * W + c, return_index=True); r, c, P, N = r[k], c[k], P[k], N[k]; inside = P[:, 3] > -1e-6; L = np.log(np.maximum(E[r, c], 1e-6)); G = D[r, c]; key = np.c_[P[:, 1:3], N * .08]; ends = []
    for x in (x0, x1): m = (np.abs(P[:, 0] - x) < band) & inside; ends.append((cKDTree(key[m]), L[m], G[m]))
    def look(e, i_): d, i = e[0].query(key, 9); return np.nanmedian(np.where((d < .06)[:, :, None], e[i_][i], np.nan), 1)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); A, B, a, b = look(ends[0], 1), look(ends[1], 1), look(ends[0], 2), look(ends[1], 2)
    ok = np.isfinite(A).all(1) & np.isfinite(B).all(1); g = np.clip(np.where(ok[:, None], (A - B) / 2, 0), -.8, .8); q = np.where(ok[:, None], (a - b) / 2, 0); s = lambda d: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / reach, 0, 1)); w = (s(np.abs(P[:, 0] - x1)) - s(np.abs(P[:, 0] - x0)))[:, None]; E[r, c] = np.exp(L + g * w); D[r, c] = G + q * w; print(f'  seam: the ends differed by {np.abs(np.exp(2 * g[ok]) - 1).mean() * 100:.0f} per cent on average; {ok.mean():.2f} of {len(r)} texels put right'); return E, D
def close_vtx(sc, tag, x0, x1, reach=1.25):
    """The same for light held at the corners of narrow pieces: mouldings, borders."""
    o = 0; K, S = [], []
    for p in sc.vtp:
        n = len(p.V)
        if p.tag == tag: K.append(np.arange(o, o + n)); S.append(p)
        o += n
    k = np.concatenate(K); P = np.concatenate([p.V for p in S]); N = np.concatenate([p.N for p in S]); m_ = np.concatenate([np.full(len(p.V), hash(p.mat) % 997) for p in S]); L = np.log(np.maximum(sc.vlight[k, :3], 1e-6)); G = sc.vlight[k, 3:]; key = np.c_[P[:, 1:], N * .08, m_]; at = []
    for x in (x0, x1): i = np.flatnonzero(np.abs(P[:, 0] - x) < .02); at.append((cKDTree(key[i]), i))
    out = []
    for t, i in at: d, j = t.query(key); out.append((d < .012, i[j]))
    ok = out[0][0] & out[1][0]; a, b = out[0][1], out[1][1]; g = np.where(ok[:, None], (L[a] - L[b]) / 2, 0); q = np.where(ok[:, None], (G[a] - G[b]) / 2, 0); s = lambda d: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / reach, 0, 1)); w = (s(np.abs(P[:, 0] - x1)) - s(np.abs(P[:, 0] - x0)))[:, None]; sc.vlight[k, :3] = np.exp(L + g * w); sc.vlight[k, 3:] = G + q * w; print(f'  seam: mouldings, {ok.mean():.2f} of {len(k)} corners; the ends differed by {np.abs(np.exp(2 * g[ok]) - 1).mean() * 100:.0f} per cent')
