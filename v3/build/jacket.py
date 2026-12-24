"""The jacket left on the empty chair at the head of the table: hung on the chair by its shoulders and let fall (Blender's cloth). Cached as parts.

    python v3/build/jacket.py          # writes WORK/zones/jacket.pkl, for zones/dining.py"""
import sys, math, pathlib, pickle; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, numpy as np
from lib.mesh import *; from lib.scene import WORK; 
D = .0155; NJ = 48; NF = 13; WB = .248; ARM, VENT = 13, 30; RY = -.265          # rows are D apart from the shoulder down; the side seam is sewn between ARM and VENT
back_y = lambda z: np.interp(z, [0, .43, .72, .925, 1.1], [-.22, -.19, -.225, -.265, -.265])
top = lambda x: .950 - .034 * np.clip((np.abs(x) - .07) / .18, 0, 1.3) ** 1.4
edge = lambda v: np.where(v < .40, .075 - .042 * (v / .40) ** .8, .033) + .06 * np.clip((v - .62) / .1175, 0, 1) ** 2.2          # the front edge: neck, lapel, button, rounded hem


def cut():
    """Where every corner of the cloth starts: a back, two fronts, two sleeves."""
    V, idx, pin = [], {}, []
    def put(k, p, fix=False):
        if k not in idx: idx[k] = len(V); V.append(p); fix and pin.append(idx[k])
        return idx[k]
    nb = 32; DX = 2 * WB / nb; rng = np.random.default_rng(7)
    def shut(x, y, z, j, yb, yf):          # front and back come together at the side
        a = abs(x)
        if j >= VENT + 1 or a <= .212: return y
        t = min(1, (a - .212) / (WB - .212)); m = (yb + yf) / 2; return m + (y - m) * math.sqrt(max(0, 1 - t * t))
    for j in range(NJ + 1):
        v = j * D
        for i in range(nb + 1):
            x = -WB + i * DX; z = float(top(x)) - v; yb = RY - .034; yf = float(back_y(z)) + .036; y = shut(x, yb, z, j, yb, yf); fl = 1 + .10 * max(0, v - .3)
            if j == 0: y, z = RY, z + .012
            put(('b', j, i), (x * fl, y + rng.normal(0, .0008), z), j == 0 and abs(x) > .07)
    for s in (1, -1):
        for j in range(NJ + 1):
            v = j * D; xe = float(edge(np.array(v)))
            for i in range(NF + 1):
                x = WB + (xe - WB) * i / NF; ib = (nb - i if s > 0 else i)
                if j == 0: idx[('f', s, j, i)] = idx['b', 0, ib]; continue          # the shoulder seam
                if i == 0 and ARM <= j <= VENT: idx[('f', s, j, i)] = idx['b', j, nb if s > 0 else 0]; continue
                z = float(top(x)) - v; zt = .512
                if z >= zt: yb = RY - .034; yf = float(back_y(z)) + .036; y = shut(x, yf, z, j, yb, yf)
                else: y = float(back_y(zt)) + .036 + (zt - z); z = zt + .010 * math.sin((zt - z) * 20)
                put(('f', s, j, i), (s * x, y + rng.normal(0, .0008), z))
    F = []; q = lambda *k: F.append([idx[a] for a in k])
    for j in range(NJ):
        for i in range(nb): q(('b', j, i), ('b', j + 1, i), ('b', j + 1, i + 1), ('b', j, i + 1))
        for s in (1, -1):
            for i in range(NF): k = [('f', s, j, i), ('f', s, j, i + 1), ('f', s, j + 1, i + 1), ('f', s, j + 1, i)]; q(*(k[::-1] if s > 0 else k))
    M = 20; K = 40
    for s in (1, -1):
        for k in range(-5, K + 1):
            t = max(0, k / K); h = 1 if k >= 0 else math.sin((k + 5.4) / 5.4 * math.pi / 2); g = 0 if k >= 0 else -k / 5          # the head of the sleeve rolls over the end of the shoulder
            cx = .256 + .020 * t if k >= 0 else .256 - .026 * g ** 1.8; cz = .872 - .585 * t if k >= 0 else .872 + .053 * math.sin(g * math.pi / 2); cy = RY + .035 * t ** 1.6; ay = (.078 + (.060 - .078) * t) * h; ax = (.030 + (.026 - .030) * t) * h
            for m in range(M): a = m * math.tau / M; put(('s', s, k, m), (s * (cx + ax * math.cos(a)), cy + ay * math.sin(a), cz), k <= 1)
        for k in range(-5, K):
            for m in range(M): n = (m + 1) % M; f = [('s', s, k, m), ('s', s, k, n), ('s', s, k + 1, n), ('s', s, k + 1, m)]; q(*(f[::-1] if s > 0 else f))
    return np.array(V, float), F, idx, pin, nb, M, K


def form():
    """What the cloth feels of the chair: its back as one rounded slab, its seat as a block."""
    V, F = [], []; n = 20; zs = np.r_[np.linspace(.40, .905, 16), .917, .925]; hs = np.r_[np.full(16, 1.0), .72, .25]
    for z, h in zip(zs, hs):
        for a in np.arange(n) * math.tau / n: c, s = math.cos(a), math.sin(a); V.append((.200 * abs(c) ** .35 * (1 if c > 0 else -1), float(back_y(z)) + .0155 * h * abs(s) ** .7 * (1 if s > 0 else -1), z))
    for k in range(len(zs) - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, k * n + n + j, k * n + n + i))
    F += [tuple(range(n))[::-1], tuple((len(zs) - 1) * n + i for i in range(n))]; me = bpy.data.meshes.new('form'); me.from_pydata(V, [], F); b = box(-.205, -.202, .40, .205, .205, .498, 'seat', .014); m2 = to_blender(b, 'seat'); return me, m2


def hang(V, F, pin, frames=110):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_end = frames; 
    for q in form(): co = bpy.data.objects.new('form', q); sc.collection.objects.link(co); co.modifiers.new('c', 'COLLISION'); co.collision.thickness_outer = .004; co.collision.cloth_friction = 14; co.collision.use_culling = False
    me = bpy.data.meshes.new('j'); me.from_pydata(V.tolist(), [], F); me.update(); ob = bpy.data.objects.new('j', me); sc.collection.objects.link(ob); g = ob.vertex_groups.new(name='pin'); g.add(pin, 1.0, 'REPLACE'); m = ob.modifiers.new('cl', 'CLOTH'); s = m.settings; s.vertex_group_mass = 'pin'; s.quality = 9; s.mass = .26; s.tension_stiffness = 22; s.compression_stiffness = 22; s.shear_stiffness = 9; s.bending_stiffness = 3.2; s.air_damping = 1.4; c = m.collision_settings; c.use_self_collision = True; c.self_distance_min = .005; c.distance_min = .005; c.collision_quality = 4; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = ev.to_mesh(); W = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', W); return W.reshape(-1, 3).astype(float)


def sewn(W, F, idx, nb, M, K):
    """The settled cloth with its thickness, its lining, collar, lapels, pockets and buttons."""
    T = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]); fn = face_normals(W, T); N = np.zeros_like(W); [np.add.at(N, T[:, k], fn) for k in range(3)]; N = unit(N); out = []
    t = .0013; o = Part(W + N * t, T, 'jacket', bake='vtx'); e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); d = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, inv, ct = np.unique(e, axis=0, return_inverse=True, return_counts=True); b = d[ct[inv.reshape(-1)] == 1]; n = len(W)
    rim = Part(np.r_[W + N * t, W - N * t], np.r_[np.c_[b[:, 0], b[:, 1] + n, b[:, 1]], np.c_[b[:, 0], b[:, 0] + n, b[:, 1] + n]], 'jacket', bake='vtx'); out += [smooth(o, 180), flat(rim)]
    G = {}; G['b'] = np.array([[idx['b', j, i] for i in range(nb + 1)] for j in range(NJ + 1)])
    for s in (1, -1): G[s] = np.array([[idx['f', s, j, i] for i in range(NF + 1)] for j in range(NJ + 1)])
    L = []; half = lambda g, r=2: [L.append((g[a, b], g[a, d], g[c, d], g[c, b])) for a, c in zip(range(0, g.shape[0] - 1, r), [*range(r, g.shape[0] - 1, r), g.shape[0] - 1]) for b, d in zip(range(0, g.shape[1] - 1, r), [*range(r, g.shape[1] - 1, r), g.shape[1] - 1])]
    half(G['b']); L = np.array(L); L = np.r_[L[:, [0, 1, 2]], L[:, [0, 2, 3]]]; q = (face_normals(W, L) * N[L[:, 0]]).sum(1) > 0; L[q] = L[q][:, ::-1]
    L = np.r_[(L, *(T[np.isin(T, w).all(1)][:, ::-1] for w in (G[1], G[-1], *([idx['s', s, k, m] for k in range(K - 4, K + 1) for m in range(M)] for s in (1, -1)))))]
    u_, k_ = np.unique(L, return_inverse=True); out.append(smooth(Part(W[u_] - N[u_] * np.where(np.isin(u_, G['b'][1:-1, 1:-1]), .0075, .0018)[:, None], k_.reshape(-1, 3), 'lining', bake='vtx'), 180))
    def at(g, j, i):          # a place on a panel, by row and column, and which way it faces
        j, i = np.clip(j, 0, NJ - 1e-6), np.clip(i, 0, G[g].shape[1] - 1 - 1e-6); a, b_ = j.astype(int), i.astype(int); u, v = (j - a)[:, None], (i - b_)[:, None]; w = lambda X: (X[G[g][a, b_]] * (1 - u) + X[G[g][a + 1, b_]] * u) * (1 - v) + (X[G[g][a, b_ + 1]] * (1 - u) + X[G[g][a + 1, b_ + 1]] * u) * v; return w(W), unit(w(N))
    front = lambda s, v, d_: at(s, v / D, NF - d_ / ((WB - edge(v)) / NF)); rear = lambda x, v: at('b', v / D, (x + WB) / (2 * WB / nb))
    def patch(P, Q, off, mat='jacket', th=.0022, flip=False):          # P, Q (nv, nu, 3): a piece laid on the cloth
        nv, nu = P.shape[:2]; A_, B_ = (P + Q * (off + th)[..., None]).reshape(-1, 3), (P + Q * .0006).reshape(-1, 3); a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).reshape(-1); f = np.r_[np.c_[a, a + 1, a + nu + 1], np.c_[a, a + nu + 1, a + nu]]; n_ = nv * nu; ring = np.r_[np.arange(nu), np.arange(1, nv) * nu + nu - 1, (nv - 1) * nu + np.arange(nu - 2, -1, -1), np.arange(nv - 2, 0, -1) * nu]; r2 = np.roll(ring, -1); sk = np.r_[np.c_[ring, ring + n_, r2 + n_], np.c_[ring, r2 + n_, r2]]
        g0 = face_normals(A_, f).sum(0) @ Q.reshape(-1, 3).mean(0) < 0; f = f[:, ::-1] if g0 else f; sk = sk[:, ::-1] if g0 else sk; out.append(smooth(Part(A_, f, mat, bake='vtx'), 60)); out.append(flat(Part(np.r_[A_, B_], sk, mat, bake='vtx')))
    lin = np.linspace
    for s in (1, -1):
        v, q = np.meshgrid(lin(0, 1, 30), lin(0, 1, 8), indexing='ij'); v0 = .0665 + .012 * q; vv = v0 + (.415 - v0) * v; w = .094 * np.clip(1 - (vv - .080) / (.415 - .080), 0, 1) ** .85; P, Q = front(s, vv.ravel(), (q * w + .0005).ravel()); patch(P.reshape(30, 8, 3), Q.reshape(30, 8, 3), (.0015 + .0065 * q ** .8) * np.clip((1 - v) * 9, 0, 1))
        v, q = np.meshgrid(lin(.476, .522, 5), lin(.075, .205, 10), indexing='ij'); P, Q = front(s, v.ravel(), q.ravel()); patch(P.reshape(5, 10, 3), Q.reshape(5, 10, 3), np.full(v.shape, .0016))
    v, q = np.meshgrid(lin(.176, .200, 3), lin(.098, .196, 8), indexing='ij'); P, Q = front(-1, (v + (q - .098) * -.12).ravel(), q.ravel()); patch(P.reshape(3, 8, 3), Q.reshape(3, 8, 3), np.full(v.shape, .0010))
    # the collar: up one front, round the neck, down the other
    I, O, NI, NO = [], [], [], []
    def add(pi, po): I.append(pi[0]); NI.append(pi[1]); O.append(po[0]); NO.append(po[1])
    for s in (1, -1):
        row = []
        for v in lin(.066, .004, 9): row.append((front(s, np.array([v]), np.array([.0005])), front(s, np.array([max(.002, v - .009)]), np.array([.050]))))
        for a in lin(.12, math.pi / 2, 7): row.append((rear(np.array([s * .075]), np.array([.001])), rear(np.array([s * (.075 + .050 * math.cos(a))]), np.array([.050 * math.sin(a)]))))
        if s > 0: [add(*r) for r in row]; [add(rear(np.array([x]), np.array([.001])), rear(np.array([x * .98]), np.array([.050]))) for x in lin(.060, -.060, 11)]
        else: [add(*r) for r in row[::-1]]
    I, O, NI, NO = (np.concatenate(x) for x in (I, O, NI, NO)); m = 7; q = lin(0, 1, m)[None, :, None]; P = I[:, None] * (1 - q) + O[:, None] * q; Q = unit(NI[:, None] * (1 - q) + NO[:, None] * q); lift = .012 * (1 - q[..., 0]) ** 1.5 * np.ones((len(I), 1)); P = P + np.array([0, 0, 1.0]) * lift[..., None]; patch(P, Q, .004 + .006 * np.sin(q[..., 0] * math.pi) * np.ones((len(I), 1)))
    e = np.linspace(0, 1, 4)[None, :, None]; up = np.array([0, 0, 1.0]); A_ = I + up * .0135; B_ = I - NI * .0045 - up * .012; P = A_[:, None] * (1 - e) + B_[:, None] * e; Q = -unit(NI[:, None] * np.ones((1, 4, 1)) - up * .25); patch(P, Q, np.full(P.shape[:2], .0008), th=.0012)          # and its stand, inside the neck, down to the lining
    def button(p, n, r): d = lathe([(0, .0034), (r * .72, .0034), (r * .8, .0044), (r, .0036), (r, .0008)], 12, 'horn', bake='vtx'); u = unit(np.cross(n, (.3, .1, 1))); R = np.stack([u, np.cross(n, u), n], 1); d.V = d.V @ R.T + p; d.N = d.N @ R.T; out.append(d)
    for v in (.425, .515): p, n_ = front(-1, np.array([v]), np.array([.020])); button(p[0], n_[0], .0095)
    for s in (1, -1):
        for k in (34, 36, 38): c = idx['s', s, k, 14]; button(W[c], N[c], .0068)
    return out


if __name__ == '__main__':
    V, F, idx, pin, nb, M, K = cut(); c = WORK / 'zones/jacket_cloth.npy'; W = np.load(c) if 'sew' in sys.argv else hang(V, F, pin); np.save(c, W); P = sewn(W, F, idx, nb, M, K); print(sum(len(p.F) for p in P), 'faces', np.concatenate([p.V for p in P]).min(0).round(2), np.concatenate([p.V for p in P]).max(0).round(2)); pickle.dump(P, open(WORK / 'zones/jacket.pkl', 'wb'))
