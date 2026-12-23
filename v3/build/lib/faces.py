"""A plain face, nobody's: the front of the average head, cast thin, with a clean edge. Seen from behind it is hollow."""
import sys, pathlib; import numpy as np, cv2
from .mesh import *
def _clip(V, F, g):
    """Keep the part of a surface where g >= 0, cut along the line where it is 0."""
    s = g[F] >= 0; k = s.sum(1); out = [F[k == 3]]; Vn, gn = [V], len(V); E = {}; new = []
    def mid(a, b):
        nonlocal gn
        key = (min(a, b), max(a, b))
        if key not in E: t = g[a] / (g[a] - g[b]); new.append(V[a] + (V[b] - V[a]) * t); E[key] = gn; gn += 1
        return E[key]
    T = []
    for f, m in zip(F[(k == 1) | (k == 2)], s[(k == 1) | (k == 2)]):
        i = int(np.argmax(m if m.sum() == 1 else ~m)); a, b, c = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; p, q = mid(a, b), mid(a, c)
        T += [(a, p, q)] if m.sum() == 1 else [(p, b, c), (p, c, q)]
    return np.concatenate([V, np.array(new).reshape(-1, 3)]), np.concatenate([out[0], np.array(T, int).reshape(-1, 3)])
def _tidy(V, F):
    u, inv = np.unique(F, return_inverse=True); m = weld(Part(V[u], inv.reshape(-1, 3), 'mask'), 1e-5); a = np.linalg.norm(face_normals(m.V, m.F), axis=1); return m.V, m.F[a > 1e-12]
def loops(F):
    """The open edges of a surface, as closed runs of vertices, each going round with the surface on its left."""
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); S = {(int(a), int(b)) for a, b in e}; nx = {}; [nx.setdefault(a, []).append(b) for a, b in S if (b, a) not in S]; out = []
    while nx:
        a = next(iter(nx)); r = [a]
        while True:
            b = nx[r[-1]].pop(); (not nx[r[-1]]) and nx.pop(r[-1])
            if b == a or b not in nx: break
            r.append(b)
        out.append(r)
    return sorted(out, key=len, reverse=True)
def _relief(P, F, lo, wh, px):
    """The surface seen from straight in front, as a relief: the height of the nearest point under each pixel."""
    W, H = int(wh[0] / px), int(wh[1] / px); D = np.full((H, W), -9.0, np.float32); q = (P[F][:, :, :2] - lo) / px - .5; z = P[F][:, :, 2]
    for t, h in zip(q, z):
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int), (W - 1, H - 1))
        if x1 < x0 or y1 < y0: continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); b = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; a = 1 - b - c; ok = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6); S = D[y0:y1 + 1, x0:x1 + 1]; v = a * h[0] + b * h[1] + c * h[2]; S[ok] = np.maximum(S[ok], v[ok])
    return D
def cast(seed=0, thick=.0032, n=2600, px=.0005, step=3):
    """-> (hollow side, edge, outer side), each a Part: x along the wall, z up, nose along -y into the wall."""
    import people as K
    rng = np.random.default_rng(seed); w = rng.uniform(.2, .8); a = rng.uniform(.0, .5); mix = {('young', 'averagemuscle-averageweight'): 1 - a, ('old', 'averagemuscle-averageweight'): a}; V = K.shape('male', mix) * (1 - w) + K.shape('female', mix) * w; P = V[:K.NBODY]; F = K.BT; hd = K.W[:K.NBODY, K.BI['Head']] > .5; H = P[hd]; f = F[hd[F].all(1)]
    zf, lo = H[:, 2].max(), H[:, :2].min(0) - .004; D = _relief(P, f, lo, np.ptp(H[:, :2], axis=0) + .008, px); D = np.maximum(D, zf - .16); el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r / px) + 1,) * 2); D1 = cv2.erode(cv2.dilate(D, el(.0016)), el(.0016)); big = cv2.erode(cv2.dilate(D, el(.0075)), el(.0075)); h, w_ = D.shape; Y, X = np.mgrid[:h, :w_]; X = (X + .5) * px + lo[0]; Y = (Y + .5) * px + lo[1]
    chin = Y[(D > zf - .045) & (np.abs(X) < .01)].min(); top = H[:, 1].max(); cy = chin + (top - chin) * .47; hy = cy - chin - .0035; hx = .0632 * (1 + .03 * rng.uniform(-1, 1)); x, y = X / hx, (Y - cy) / hy; g = 1 - (np.abs(x / np.where(y < 0, 1 - .15 * y * y, 1)) ** 2.3 + np.abs(y) ** 2.3) ** (1 / 2.3)          # an even oval, inside the turn of the cheek
    eye = ((big - D > .0032) & (np.abs(np.abs(X) - .031) < .021) & (Y > cy - .02) & (Y < cy + .045)).astype(np.uint8); k, lab, st, _ = cv2.connectedComponentsWithStats(eye); keep = np.zeros(k, bool); keep[[i for i in range(1, k) if st[i, 4] * px * px > 2.2e-5]] = True; E = cv2.GaussianBlur(keep[lab].astype(np.float32), (0, 0), .0009 / px); g = np.minimum(g, (.42 - E) * .06); Z = np.where(E > .2, big - .002, D1); Z = cv2.GaussianBlur(Z, (0, 0), 1.2)
    Xs, Ys, Zs, gs = (q[step // 2::step, step // 2::step] for q in (X, Y, Z, g)); m, n_ = Xs.shape; i = np.arange(m * n_).reshape(m, n_); a_, b_, c_, d_ = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); V, F = _tidy(*_clip(np.c_[Xs.ravel(), Ys.ravel(), Zs.ravel()].astype(float), np.r_[np.c_[a_, b_, c_], np.c_[a_, c_, d_]], gs.ravel().astype(float)))
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2), directed=False); F = F[l[F[:, 0]] == np.bincount(l[F[:, 0]]).argmax()]; V, F = _tidy(V, F)
    for r in loops(F):          # ease the edges
        q = V[r]
        for _ in range(12): q = q * .5 + (np.roll(q, 1, 0) + np.roll(q, -1, 0)) * .25
        V[r] = q
    m = Part(V, F, 'mask'); m = weld(simplify(m, n), 1e-6) if n and len(F) > n else m; V, F = m.V, m.F; fn = face_normals(V, F); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; N = unit(N); s = .235 / np.ptp(V[:, 1]); O = V + N * thick / s; A, B = [], []
    for r in loops(F):
        for i in range(len(r)): p, q = r[i], r[(i + 1) % len(r)]; b = len(A); A += [V[p], V[q], O[q], O[p]]; B += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    c = np.array([0, cy, V[:, 2].min()]); T = lambda q: np.c_[(q[:, 0] - c[0]) * s, -(q[:, 2] - c[2]) * s, (q[:, 1] - c[1]) * s]; A = np.array(A); return Part(T(V), F[:, ::-1], 'mask'), weld(Part(T(A), np.array(B), 'mask'), 1e-6), Part(T(O), F, 'mask')
