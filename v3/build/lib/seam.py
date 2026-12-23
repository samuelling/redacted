"""Where a stretch of corridor meets its own copy, the light on the two ends has to agree."""
import numpy as np
from scipy.spatial import cKDTree
def texels(p, W, H):
    """Every texel of the light sheet that lies on this part: (row, column, place, facing)."""
    uv = p.LUV * [W, H] - .5; R, C, P, N = [], [], [], []
    for f in p.F:
        t = uv[f]; lo = np.maximum(np.floor(t.min(0) - .5).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + .5).astype(int), (W - 1, H - 1)); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); b = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; a = 1 - b - c; e = 1.6 / np.sqrt(abs(d)) if abs(d) > 4 else .5; ok = (a > -e) & (b > -e) & (c > -e); w = np.stack([a[ok], b[ok], c[ok]], 1); R.append(Y[ok]); C.append(X[ok]); P.append(w @ p.V[f]); N.append(np.tile(p.N[f].mean(0), (len(w), 1)))
    return (np.concatenate(R), np.concatenate(C), np.concatenate(P), np.concatenate(N)) if R else None
def close(sc, E, tag, x0, x1, reach=1.25, band=.10):
    H, W = E.shape[:2]; T = [t for t in (texels(p, W, H) for p in sc.lmp if p.tag == tag) if t]; r, c, P, N = (np.concatenate([t[i] for t in T]) for i in range(4)); _, k = np.unique(r.astype(np.int64) * W + c, return_index=True); r, c, P, N = r[k], c[k], P[k], N[k]; L = np.log(np.maximum(E[r, c], 1e-6)); key = np.c_[P[:, 1:], N * .08]; ends = []
    for a, m in ((x0, np.abs(P[:, 0] - x0) < band), (x1, np.abs(P[:, 0] - x1) < band)): tr = cKDTree(key[m]); ends.append((tr, L[m]))
    look = lambda e, q: (lambda d, i: (np.where((d < .05)[:, :, None], e[1][i], np.nan)))(*e[0].query(q, 9))
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); A, B = (np.nanmedian(look(e, key), 1) for e in ends); ok = np.isfinite(A).all(1) & np.isfinite(B).all(1); g = np.where(ok[:, None], (A - B) / 2, 0); g = np.clip(g, -.7, .7)
    s = lambda d: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / reach, 0, 1)); w0, w1 = s(np.abs(P[:, 0] - x0)), s(np.abs(P[:, 0] - x1)); E[r, c] = np.exp(L - g * w0[:, None] + g * w1[:, None]); print(f'  seam: the ends differed by {np.abs(np.exp(2 * g[ok]) - 1).mean() * 100:.0f} per cent on average, {np.percentile(np.abs(np.exp(2 * g[ok]) - 1), 95) * 100:.0f} at most; {ok.mean():.2f} of {len(r)} texels'); return E
