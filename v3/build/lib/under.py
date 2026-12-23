"""Two repairs to the light pictures. Where one flat thing lies flush on another, the light under it is nought, and at its edge that night
showed through the grain of the picture: uncover() carries the light on underneath. And in the dark, colour is only noise: plain() takes
the colour of a dark grain from the brighter ones beside it."""
import numpy as np, cv2
W3 = np.array([.2126, .7152, .0722], np.float32)

def charts(V, F, L):
    """The pieces of a flat floor in the light picture: [(triangles in metres, 3 x 2 map from x, y, 1 to grains)]"""
    par = list(range(len(V)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in F: r = f(a); par[f(b)] = r; par[f(c)] = r
    g = {}; [g.setdefault(f(t[0]), []).append(t) for t in F]; o = []
    for T in g.values(): T = np.array(T); i = np.unique(T); M, *_ = np.linalg.lstsq(np.c_[V[i, :2], np.ones(len(i))], L[i], rcond=None); o.append((V[T][:, :, :2], M))
    return o

def paint(shape, T, M, x0, y0, up=8):
    """how much of each grain the triangles cover"""
    h, w = shape; a = np.zeros((h * up, w * up), np.uint8); P = (np.einsum('tkc,cd->tkd', np.concatenate([T, np.ones(T.shape[:2] + (1,))], 2), M) - [x0, y0]) * up
    for p in P: cv2.fillConvexPoly(a, np.round((p - .5) * 16).astype(np.int32), 255, cv2.LINE_8, 4)
    return cv2.resize(a.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)

def uncover(maps, floor, over, ring=1.6):
    """maps: float pictures of the light. floor: one of charts(), lying under `over`, more of them. What lies under takes the light of what lies on it."""
    T, M = floor; P = np.concatenate([T.reshape(-1, 2), np.ones((T.size // 2, 1))], 1) @ M; x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int); h, w = y1 - y0, x1 - x0; own = paint((h, w), T, M, x0, y0) > .02
    A = M[:2].T; B = np.linalg.inv(A); gx, gy = np.meshgrid(np.arange(w) + x0 + .5, np.arange(h) + y0 + .5); xy = (np.stack([gx, gy], -1) - M[2]) @ B.T; cov = np.zeros((h, w), np.float32); src = [np.zeros((h, w, 3), np.float32) for _ in maps]; got = np.zeros((h, w), bool)
    for T2, M2 in over:
        c = paint((h, w), T2, M, x0, y0); cov = np.maximum(cov, c); m = c > .5
        if not m.any(): continue
        Q = np.concatenate([T2.reshape(-1, 2), np.ones((T2.size // 2, 1))], 1) @ M2; lo, hi = Q.min(0) + 1.0, Q.max(0) - 1.0
        if (hi < lo).any(): continue
        p = np.c_[xy[m], np.ones(m.sum())] @ M2; p = np.clip(p, lo, hi).astype(np.float32) - .5
        for s, a in zip(src, maps): s[m] = cv2.remap(a, p[None, :, 0], p[None, :, 1], cv2.INTER_LINEAR)[0]
        got |= m
    inside = cov > .5; d_in = cv2.distanceTransform(inside.astype(np.uint8), cv2.DIST_L2, 5); d_out = cv2.distanceTransform((~inside).astype(np.uint8), cv2.DIST_L2, 5)
    known = (got & (d_in > .9)) | (~inside & (cov < .02) & (d_out > ring) & own); redo = own & ((cov > .02) | (d_out <= ring))
    for s, a in zip(src, maps):
        R = a[y0:y1, x0:x1]; v = np.where(got[..., None] & inside[..., None], s, R); out = np.zeros_like(v); have = np.zeros((h, w), np.float32)
        for sg in (.8, 1.6, 3.2, 7.):          # from the nearest that are known, and only if there are none, from farther off
            k = cv2.GaussianBlur(known.astype(np.float32), (0, 0), sg); b = cv2.GaussianBlur(v * known[..., None], (0, 0), sg) / np.maximum(k, 1e-6)[..., None]; use = (have < .5) & (k > .08); out[use] = b[use]; have[use] = 1
        keep = got & inside & (d_in > .9); fill = redo & ~keep & (have > .5); R[keep & own] = v[keep & own]; R[fill] = out[fill]
    return int(redo.sum())

def labels(cov):
    """which piece of the picture each grain belongs to; those between go with the nearest"""
    n, L = cv2.connectedComponents((cov > 0).astype(np.uint8), connectivity=8); _, near = cv2.distanceTransformWithLabels((cov == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); t = np.zeros(near.max() + 1, np.int32); m = cov > 0; t[near[m]] = L[m]; return t[near]

def plain(L, C, lab, r=2):
    """L brightness, C any picture of colour (h, w, k): in grains much darker than those beside them the colour is the brighter ones'."""
    num = np.zeros_like(C); den = np.full(L.shape, 1e-9, np.float32); top = L.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            s = lambda a: np.roll(a, (dy, dx), (0, 1)); same = s(lab) == lab; l = np.where(same, s(L), 0) * math_w(dx, dy); num += s(C) * l[..., None]; den += l
            if abs(dx) < 2 and abs(dy) < 2: top = np.maximum(top, np.where(same, s(L), 0))
    m = np.clip((L / np.maximum(top, 1e-9) - .12) / .5, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; return C * m + num / den[..., None] * (1 - m)
def math_w(dx, dy): return float(np.exp(-(dx * dx + dy * dy) / 3.))
