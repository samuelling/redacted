"""Simple solid shapes for things to lean on: a hull where a thing is as good as solid, boxes where it is not (chairs, crates, tables)."""
import numpy as np
from scipy.ndimage import binary_fill_holes
from scipy.spatial import ConvexHull
def surface(V, F, step):
    P = []; T = V[F]; e = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1)); e = np.maximum(e, np.linalg.norm(T[:, 2] - T[:, 1], axis=1)); n = np.clip(np.ceil(e / step).astype(int), 1, 80)
    for k in np.unique(n):
        t = T[n == k]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); m = i + j <= k; u, v = i[m] / k, j[m] / k; P.append((t[:, None, 0] * (1 - u - v)[None, :, None] + t[:, None, 1] * u[None, :, None] + t[:, None, 2] * v[None, :, None]).reshape(-1, 3))
    return np.concatenate(P)
def hull(V, n=22):
    try: h = ConvexHull(V)
    except Exception: return None, 0
    P = V[h.vertices]
    if len(P) > n:                                                   # keep the ones that stick out most in n directions
        i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; P = P[np.unique((P @ D.T).argmax(0))]
    return P, h.volume
def merge(G, limit):
    """Cover the filled cells with few boxes, largest first."""
    G = G.copy(); out = []; tot = G.sum()
    while G.any() and len(out) < limit:
        best = None; I = np.argwhere(G); pick = I[np.linspace(0, len(I) - 1, min(len(I), 14)).astype(int)]
        for s in pick:
            for order in ((0, 1, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
                lo, hi = s.copy(), s.copy() + 1
                for a in order:
                    for d in (1, -1):
                        while True:
                            l, h = lo.copy(), hi.copy()
                            if d > 0: l[a], h[a] = hi[a], hi[a] + 1
                            else: l[a], h[a] = lo[a] - 1, lo[a]
                            if l[a] < 0 or h[a] > G.shape[a] or not G[l[0]:h[0], l[1]:h[1], l[2]:h[2]].all(): break
                            if d > 0: hi[a] += 1
                            else: lo[a] -= 1
                v = (hi - lo).prod()
                if best is None or v > best[0]: best = (v, lo, hi)
        v, lo, hi = best
        if v < 2 and len(out) > 5: break
        out.append((lo, hi)); G[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] = False
        if G.sum() < .04 * tot: break
    return out
def shape(V, F, size):
    """-> ('hull', points) or ('boxes', [cx cy cz hx hy hz]), volume"""
    V = np.asarray(V, float); P, hv = hull(V); lo, hi = V.min(0), V.max(0); ext = hi - lo
    if P is None or len(P) < 5: c = (lo + hi) / 2; h = np.maximum(ext / 2, .006); return 'boxes', np.r_[c, h][None], float((h * 2).prod())
    if ext.max() < .15 or ext.min() < .02: 
        if ext.min() < .02: c = (lo + hi) / 2; h = np.maximum(ext / 2 * np.array([.97] * 3), .007); return 'boxes', np.r_[c, h][None], float((h * 2).prod())
        return 'hull', P, hv
    c = max(ext.max() / 13, .018); n = np.maximum(np.ceil(ext / c).astype(int), 1); cs = ext / n; S = surface(V, np.asarray(F), c * .45); G = np.zeros(n, bool); i = np.clip(((S - lo) / cs).astype(int), 0, n - 1); G[i[:, 0], i[:, 1], i[:, 2]] = True; full = binary_fill_holes(G); vol = full.sum() * cs.prod()
    if vol > .74 * hv * 1.12 and hv > 0: return 'hull', P, hv
    B = merge(full, 11); o = []
    for a, b in B: l, h = lo + a * cs, lo + b * cs; o.append(np.r_[(l + h) / 2, np.maximum((h - l) / 2 * .96, .007)])
    return 'boxes', np.array(o), float(vol)
