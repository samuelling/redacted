"""Meshes as plain arrays: making, bending, welding, smoothing. Metres, z up, x east, y north.

A Part is triangles in one material: V (n,3), F (m,3), optional N (n,3), UV (n,2) for surfaces that need their own
mapping (the rest are mapped by position in the viewer). `bake` says how it takes light: 'lm' a lightmap, 'vtx' per
vertex, 'none' only blocks light.
"""
import math
import numpy as np
import mapbox_earcut as earcut

TAU = math.tau
A = lambda *v: np.array(v, float)


class Part:
    def __init__(s, V, F, mat='plaster', N=None, UV=None, bake='lm', name=''):
        s.V = np.asarray(V, float).reshape(-1, 3); s.F = np.asarray(F, np.int64).reshape(-1, 3); s.mat = mat; s.N = None if N is None else np.asarray(N, float); s.UV = None if UV is None else np.asarray(UV, float); s.bake = bake; s.name = name

    def copy(s): return Part(s.V.copy(), s.F.copy(), s.mat, None if s.N is None else s.N.copy(), None if s.UV is None else s.UV.copy(), s.bake, s.name)

    def move(s, x=0, y=0, z=0): s.V = s.V + A(x, y, z); return s

    def scale(s, x, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z; s.V = s.V * A(x, y, z)
        if s.N is not None: s.N = unit(s.N / A(x, y, z))
        if x * y * z < 0: s.F = s.F[:, ::-1]
        return s

    def rot(s, axis, a, o=(0, 0, 0)):
        R = rotm(axis, a); o = A(*o); s.V = (s.V - o) @ R.T + o
        if s.N is not None: s.N = s.N @ R.T
        return s

    def xf(s, M):
        """4x4 matrix."""
        M = np.asarray(M, float); s.V = s.V @ M[:3, :3].T + M[:3, 3]
        if s.N is not None: s.N = unit(s.N @ np.linalg.inv(M[:3, :3]))
        if np.linalg.det(M[:3, :3]) < 0: s.F = s.F[:, ::-1]
        return s

    def flip(s):
        s.F = s.F[:, ::-1]
        if s.N is not None: s.N = -s.N
        return s

    def bounds(s): return s.V.min(0), s.V.max(0)


def unit(v):
    l = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(l < 1e-12, 1, l)


def rotm(axis, a):
    ax = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    x, y, z = unit(A(*ax)); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def mat4(R=None, t=(0, 0, 0), s=1.0):
    M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) * np.asarray(s, float); M[:3, 3] = t; return M


def join(parts, mat=None, bake=None, name=''):
    parts = [p for p in parts if len(p.F)]; V, F, N, U, o = [], [], [], [], 0; hn = all(p.N is not None for p in parts); hu = all(p.UV is not None for p in parts)
    for p in parts: V.append(p.V); F.append(p.F + o); o += len(p.V); N.append(p.N); U.append(p.UV)
    if not V: return Part(np.zeros((0, 3)), np.zeros((0, 3), int), mat or 'plaster')
    return Part(np.concatenate(V), np.concatenate(F), mat or parts[0].mat, np.concatenate(N) if hn else None, np.concatenate(U) if hu else None, bake or parts[0].bake, name or parts[0].name)


def face_normals(V, F):
    return np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])


def smooth(p, angle=40, eps=1e-5):
    """Split normals: faces meeting at less than `angle` share a normal, others keep an edge. Vertices are re-split to suit."""
    V, F = p.V, p.F
    if not len(F): p.N = np.zeros_like(V); return p
    fn = face_normals(V, F); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-14; F = F[ok]; fn = fn[ok]; ar = ar[ok]; fu = fn / ar[:, None]
    key = np.round(V / eps).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.reshape(-1); C = w[F].reshape(-1); fc = np.repeat(np.arange(len(F)), 3); order = np.argsort(C, kind='stable'); Cs = C[order]; st = np.flatnonzero(np.r_[True, Cs[1:] != Cs[:-1]]); cnt = np.diff(np.r_[st, len(Cs)]); out = np.zeros((len(C), 3)); ct = math.cos(math.radians(angle))
    # corner angles as weights
    P = V[F]; e = lambda a, b: unit(P[:, b] - P[:, a]); an = np.stack([np.arccos(np.clip((e(0, 1) * e(0, 2)).sum(1), -1, 1)), np.arccos(np.clip((e(1, 2) * e(1, 0)).sum(1), -1, 1)), np.arccos(np.clip((e(2, 0) * e(2, 1)).sum(1), -1, 1))], 1).reshape(-1)
    for k in np.unique(cnt):
        g = st[cnt == k]; ix = order[g[:, None] + np.arange(k)[None]]
        for a in range(0, len(ix), 60000 // max(1, k) + 1):
            q = ix[a:a + 60000 // max(1, k) + 1]; n = fu[fc[q]]; d = np.einsum('nic,njc->nij', n, n) >= ct; wt = an[q][:, None, :] * d; out[q] = np.einsum('nij,njc->nic', wt, n)
    out = unit(out); U = None if p.UV is None else p.UV[F].reshape(-1, 2); K = np.concatenate([C[:, None], np.round(out * 512).astype(np.int64)] + ([np.round(U * 65536).astype(np.int64)] if U is not None else []), 1)
    _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p.V = P.reshape(-1, 3)[first]; p.N = out[first]; p.F = inv.reshape(-1, 3)
    if U is not None: p.UV = U[first]
    return p


def flat(p): return smooth(p, 1)


# ------------------------------------------------------------------ makers
def quad(a, b, c, d, mat='plaster', uv=None, **k): return Part([a, b, c, d], [[0, 1, 2], [0, 2, 3]], mat, UV=uv, **k)


def grid(fn, nu, nv, mat='plaster', closed_u=False, uv=True, **k):
    """A surface from fn(u, v) -> xyz over [0,1]^2 (vectorised). Winding: u right, v up, facing the viewer."""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); P = np.stack(fn(u.ravel(), v.ravel()), 1); i = np.arange(nu * nv); x, y = i % nu, i // nu; a = y * (nu + 1) + x; F = np.concatenate([np.stack([a, a + 1, a + nu + 2], 1), np.stack([a, a + nu + 2, a + nu + 1], 1)])
    return Part(P, F, mat, UV=np.stack([u.ravel(), v.ravel()], 1) if uv else None, **k)


def box(x0, y0, z0, x1, y1, z1, mat='plaster', bevel=0.0, skip='', **k):
    """A box, its edges rounded by `bevel` (one chamfer, smoothed). skip: faces to leave out, of 'xXyYzZ' (capital = far side)."""
    if bevel <= 0:
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; fs = dict(z=(0, 3, 2, 1), Z=(4, 5, 6, 7), y=(0, 1, 5, 4), Y=(2, 3, 7, 6), x=(3, 0, 4, 7), X=(1, 2, 6, 5)); V, F = [], []
        for n, f in fs.items():
            if n in skip: continue
            o = len(V); V += [c[i] for i in f]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        return flat(Part(V, F, mat, **k))
    b = min(bevel, (x1 - x0) / 2.01, (y1 - y0) / 2.01, (z1 - z0) / 2.01); X, Y, Z = (x0, x1), (y0, y1), (z0, z1); V, N, idx = [], [], {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s = (1 if i == 0 else -1, 1 if j == 0 else -1, 1 if l == 0 else -1); p = (X[i], Y[j], Z[l])
                for ax in range(3): q = [p[t] + (0 if t == ax else s[t] * b) for t in range(3)]; idx[i, j, l, ax] = len(V); V.append(q); n = [0, 0, 0]; n[ax] = -s[ax]; N.append(n)
    F = []
    def tri(*v):
        a, b_, c_ = (np.array(V[i]) for i in v); m = np.mean([np.array(N[i], float) for i in v], 0); F.append(v if np.dot(np.cross(b_ - a, c_ - a), m) > 0 else (v[0], v[2], v[1]))
    for ax, nm in ((0, 'xX'), (1, 'yY'), (2, 'zZ')):
        o = [t for t in range(3) if t != ax]
        for side in (0, 1):
            if nm[side] in skip: continue
            g = []
            for (p, q) in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = side; c[o[0]] = p; c[o[1]] = q; g.append(idx[(*c, ax)])
            tri(g[0], g[1], g[2]); tri(g[0], g[2], g[3])
        # edges running along ax
        for p in (0, 1):
            for q in (0, 1): e = []; [e.append((idx[(*[t if a == ax else (p if a == o[0] else q) for a in range(3)], o[0])], idx[(*[t if a == ax else (p if a == o[0] else q) for a in range(3)], o[1])])) for t in (0, 1)]; tri(e[0][0], e[1][0], e[1][1]); tri(e[0][0], e[1][1], e[0][1])
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1): tri(idx[i, j, l, 0], idx[i, j, l, 1], idx[i, j, l, 2])
    return Part(V, F, mat, N=N, **k)


def polygon(rings, z=0.0, mat='plaster', up=True, **k):
    """A flat polygon with holes at height z."""
    P = np.concatenate([np.asarray(r, float) for r in rings]); ends = np.cumsum([len(r) for r in rings]).astype(np.uint32); T = earcut.triangulate_float64(P, ends).reshape(-1, 3).astype(int); q = P[T]; cr = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); T = np.where((cr[:, None] > 0) == up, T, T[:, ::-1]); V = np.c_[P, np.full(len(P), z)]
    return Part(V, T, mat, N=np.tile([0, 0, 1.0 if up else -1.0], (len(P), 1)), **k)


def extrude(ring, z0, z1, mat='plaster', cap=True, angle=30, **k):
    """Prism of a counter-clockwise ring."""
    r = np.asarray(ring, float); n = len(r); a = 0.5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]); r = r if a > 0 else r[::-1]; V = np.r_[np.c_[r, np.full(n, z0)], np.c_[r, np.full(n, z1)]]; i = np.arange(n); j = (i + 1) % n; F = np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]]; P = [Part(V, F, mat, **k)]
    if cap: P += [polygon([r], z1, mat, True, **k), polygon([r], z0, mat, False, **k)]
    for q in P: q.N = None
    return smooth(join(P, mat), angle)


def sweep(profile, path, closed=False, mat='plaster', up=(0, 0, 1), caps=True, angle=35, flip=False, **k):
    """Run a profile (points (out, up)) along a path. `out` is to the right of travel seen from above. Corners are mitred."""
    P = np.asarray(path, float); n = len(P); pr = np.asarray(profile, float); m = len(pr); up = unit(A(*up)); d = unit(np.roll(P, -1, 0) - P) if closed else unit(np.diff(P, axis=0)); rings = []
    for i in range(n):
        if closed: a, b = d[i - 1], d[i]
        else: a, b = d[max(0, i - 1)], d[min(n - 2, i)]
        ra, rb = unit(np.cross(a, up)), unit(np.cross(b, up)); r = ra + rb; q = np.dot(r, r); r = r * (2 / q) if q > .05 else ra; rings.append(P[i] + pr[:, :1] * r + pr[:, 1:] * up)
    V = np.concatenate(rings); F = []; N = n if closed else n - 1; i = np.repeat(np.arange(N), m - 1); j = np.tile(np.arange(m - 1), N); a = i * m + j; b = ((i + 1) % n) * m + j; F = np.r_[np.c_[a, b, b + 1], np.c_[a, b + 1, a + 1]]
    if flip: F = F[:, ::-1]
    parts = [Part(V, F, mat, **k)]
    if caps and not closed:
        T = earcut.triangulate_float64(pr, np.array([m], np.uint32)).reshape(-1, 3).astype(int)
        for ring, out in ((rings[0], -d[0]), (rings[-1], d[-1])): q = Part(ring, T, mat, **k); fn = face_normals(q.V, q.F).sum(0); parts.append(q if np.dot(fn, out) > 0 else q.flip())
    return smooth(join(parts, mat), angle)


def lathe(profile, seg=24, mat='plaster', a0=0.0, a1=TAU, angle=40, uv=False, **k):
    """Turn (radius, z) points round the z axis."""
    pr = np.asarray(profile, float); m = len(pr); full = abs(a1 - a0 - TAU) < 1e-6; t = np.linspace(a0, a1, seg + 1); V = np.concatenate([np.c_[pr[:, 0] * math.cos(q), pr[:, 0] * math.sin(q), pr[:, 1]] for q in t]); i = np.repeat(np.arange(seg), m - 1); j = np.tile(np.arange(m - 1), seg); a = i * m + j; b = (i + 1) * m + j; F = np.r_[np.c_[a, b, b + 1], np.c_[a, b + 1, a + 1]]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; U = np.concatenate([np.c_[np.full(m, k_ / seg), L] for k_ in range(seg + 1)]) if uv else None
    return smooth(Part(V, F, mat, UV=U, **k), angle)


def tube(path, r, seg=8, mat='brass', caps=True, closed=False, angle=60, **k):
    """A round bar along a path; r a number or one per point."""
    P = np.asarray(path, float); n = len(P); R = np.full(n, r, float) if np.isscalar(r) else np.asarray(r, float); d = unit(np.gradient(P, axis=0)) if not closed else unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); u = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < .9 else (1, 0, 0)); u = unit(u); rings = []; t = np.arange(seg) * TAU / seg
    for i in range(n): u = unit(u - d[i] * np.dot(u, d[i])); v = np.cross(d[i], u); rings.append(P[i] + R[i] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v))
    V = np.concatenate(rings); N = n if closed else n - 1; i = np.repeat(np.arange(N), seg); j = np.tile(np.arange(seg), N); a = i * seg + j; b = i * seg + (j + 1) % seg; c = ((i + 1) % n) * seg; F = np.r_[np.c_[a, b, c + (j + 1) % seg], np.c_[a, c + (j + 1) % seg, c + j]]
    if caps and not closed: o = len(V); V = np.r_[V, P[:1], P[-1:]]; q = np.arange(seg); F = np.r_[F, np.c_[np.full(seg, o), (q + 1) % seg, q], np.c_[np.full(seg, o + 1), (n - 1) * seg + q, (n - 1) * seg + (q + 1) % seg]]
    return smooth(Part(V, F, mat, **k), angle)


def sphere(r=1.0, seg=16, rings=10, mat='plaster', **k):
    t = np.linspace(-math.pi / 2, math.pi / 2, rings + 1); p = lathe(np.c_[np.maximum(r * np.cos(t), 0), r * np.sin(t)], seg, mat, **k); p.N = unit(p.V.copy()); return p


def arc(cx, cy, r, a0, a1, n):
    t = np.linspace(a0, a1, n + 1); return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]


def subdivide(p, size):
    """Cut long edges so light per vertex has somewhere to live."""
    for _ in range(12):
        P = p.V[p.F]; L = np.stack([np.linalg.norm(P[:, (i + 1) % 3] - P[:, i], axis=1) for i in range(3)], 1); k = L.argmax(1); big = L.max(1) > size
        if not big.any(): break
        # split by unique edges so neighbours stay joined
        e = np.sort(np.stack([p.F[np.arange(len(p.F)), k], p.F[np.arange(len(p.F)), (k + 1) % 3]], 1), 1)[big]; ue = np.unique(e, axis=0); key = {tuple(x): len(p.V) + i for i, x in enumerate(ue.tolist())}; mid = (p.V[ue[:, 0]] + p.V[ue[:, 1]]) / 2; p.V = np.r_[p.V, mid]
        if p.N is not None: p.N = np.r_[p.N, unit(p.N[ue[:, 0]] + p.N[ue[:, 1]])]
        if p.UV is not None: p.UV = np.r_[p.UV, (p.UV[ue[:, 0]] + p.UV[ue[:, 1]]) / 2]
        out = []
        for f in p.F.tolist():
            cut = [key.get((min(f[i], f[(i + 1) % 3]), max(f[i], f[(i + 1) % 3]))) for i in range(3)]; c = sum(x is not None for x in cut)
            if c == 0: out.append(f)
            elif c == 1:
                i = next(i for i in range(3) if cut[i] is not None); a, b, d = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; out += [[a, cut[i], d], [cut[i], b, d]]
            elif c == 2:
                i = next(i for i in range(3) if cut[i] is None); a, b, d = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; m1, m2 = cut[(i + 1) % 3], cut[(i + 2) % 3]; out += [[a, b, m1], [a, m1, m2], [m2, m1, d]]
            else: a, b, d = f; x, y, z = cut; out += [[a, x, z], [x, b, y], [z, y, d], [x, y, z]]
        p.F = np.array(out)
    return p


def weld(p, eps=1e-4):
    """Join coincident vertices (drops normals and UVs)."""
    k = np.round(p.V / eps).astype(np.int64); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); p.V = p.V[f]; p.F = inv.reshape(-1)[p.F]; p.N = p.UV = None; F = p.F; p.F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; return p


def simplify(p, target, keep_uv=False):
    """Quadric decimation through Blender."""
    import bpy
    if len(p.F) <= target: return p
    me = to_blender(p, 'tmp'); ob = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(p.F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me2 = ev.to_mesh(); q = from_blender(me2, p.mat, uv=keep_uv); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); q.bake, q.name = p.bake, p.name; return q


def to_blender(p, name):
    import bpy
    me = bpy.data.meshes.new(name); me.vertices.add(len(p.V)); me.vertices.foreach_set('co', p.V.astype(np.float32).ravel()); me.loops.add(len(p.F) * 3); me.loops.foreach_set('vertex_index', p.F.astype(np.int32).ravel()); me.polygons.add(len(p.F)); me.polygons.foreach_set('loop_start', np.arange(0, len(p.F) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(p.F), bool)); me.update()
    if p.UV is not None: u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', p.UV[p.F].astype(np.float32).ravel())
    me.validate(); return me


def from_blender(me, mat='plaster', uv=True, angle=None):
    me.calc_loop_triangles(); n = len(me.loop_triangles); T = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); L = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', L); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    if uv and me.uv_layers.active:
        U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2)[L]; K = np.c_[T, np.round(U * 65536).astype(np.int64)]; _, f, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return Part(V[T[f]], inv.reshape(-1, 3), mat, UV=U[f])
    return Part(V, T.reshape(-1, 3), mat)


def slice_axis(T, ax, cell):
    """Cut triangles (n,3,3) by the planes ax = k * cell. Neighbours are cut at the same points, so no cracks."""
    c = T[:, :, ax]; o = np.argsort(c, 1, kind='stable'); S = np.take_along_axis(T, o[:, :, None], 1); a, b, d = S[:, 0], S[:, 1], S[:, 2]; ta, tb, td = a[:, ax], b[:, ax], d[:, ax]; k0 = np.floor(ta / cell + 1e-5).astype(int) + 1; k1 = np.ceil(td / cell - 1e-5).astype(int) - 1; n = np.maximum(0, k1 - k0 + 1); q = n > 0
    if not q.any(): return T
    T0 = T[~q]; a, b, d, ta, tb, td, k0, n = (v[q] for v in (a, b, d, ta, tb, td, k0, n)); fn = np.cross(T[q][:, 1] - T[q][:, 0], T[q][:, 2] - T[q][:, 0]); m = n + 1; idx = np.repeat(np.arange(len(n)), m); st = np.repeat(np.cumsum(np.r_[0, m[:-1]]), m); i = np.arange(len(idx)) - st
    def level(j):
        t = np.where(j == 0, ta[idx], np.where(j == n[idx] + 1, td[idx], (k0[idx] + j - 1) * cell)); u = ((t - ta[idx]) / (td - ta)[idx])[:, None]; P = a[idx] + (d - a)[idx] * u; lo = t <= tb[idx]; e1 = np.maximum((tb - ta)[idx], 1e-12); e2 = np.maximum((td - tb)[idx], 1e-12); Q = np.where(lo[:, None], a[idx] + (b - a)[idx] * np.clip((t - ta[idx]) / e1, 0, 1)[:, None], b[idx] + (d - b)[idx] * np.clip((t - tb[idx]) / e2, 0, 1)[:, None]); P = np.where((j == 0)[:, None], a[idx], np.where((j == n[idx] + 1)[:, None], d[idx], P)); Q = np.where((j == 0)[:, None], np.where((tb == ta)[idx][:, None], b[idx], a[idx]), np.where((j == n[idx] + 1)[:, None], np.where((tb == td)[idx][:, None], b[idx], d[idx]), Q)); return t, P, Q
    t0, P0, Q0 = level(i); t1, P1, Q1 = level(i + 1); B = b[idx]; inb = (tb[idx] > t0 + 1e-9) & (tb[idx] < t1 - 1e-9); out = [np.stack([P0, P1, Q1], 1), np.stack([P0, Q1, np.where(inb[:, None], B, Q0)], 1), np.stack([P0, B, Q0], 1)[inb]]; ix = [idx, idx, idx[inb]]; R = np.concatenate(out); ix = np.concatenate(ix); g = np.cross(R[:, 1] - R[:, 0], R[:, 2] - R[:, 0]); ok = (g * g).sum(1) > 1e-20; R, g, ix = R[ok], g[ok], ix[ok]; f = (g * fn[ix]).sum(1) < 0; R[f] = R[f][:, ::-1]; return np.concatenate([T0, R])


def sliced(p, cell=.5, axes=(0, 1, 2), eps=1e-5):
    """The same surface with a vertex at least every `cell` metres along each axis (normals are lost; smooth it after)."""
    T = p.V[p.F]
    for ax in axes: T = slice_axis(T, ax, cell)
    return weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), p.mat, bake=p.bake, name=p.name), eps)


def dense(path, step=.4, closed=False):
    """A path with extra points so nothing on it is longer than step."""
    P = np.asarray(path, float); n = len(P); out = []
    for i in range(n if closed else n - 1): a, b = P[i], P[(i + 1) % n]; k = max(1, int(math.ceil(np.linalg.norm(b - a) / step))); out += [a + (b - a) * j / k for j in range(k)]
    if not closed: out.append(P[-1])
    return np.array(out)


def outward(P, *mats):
    """Turned pieces whose profile was written from the top down come out inside out: turn those back. Only for shapes that are solid."""
    for p in P:
        if mats and p.mat not in mats: continue
        T = p.V[p.F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); e = np.ptp(p.V, axis=0)
        if e.min() < 1e-4 * e.max(): bad = g[:, 2].sum() < 0          # a flat disc lies face up
        else: bad = (g * (T.mean(1) - (p.V.min(0) + p.V.max(0)) / 2)).sum() < 0
        if bad: p.flip()
    return P
