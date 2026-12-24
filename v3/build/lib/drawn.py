"""Drawn models (the SketchUp files, read by skp/skp2npz.py) turned into clean Parts: faces turned the right way, hidden ones
dropped, dense ornament thinned, wide surfaces set aside for the light sheet and fine ones for light per vertex."""
import json, os, pathlib, subprocess, sys
import numpy as np
from .mesh import Part, smooth, weld, simplify, sliced, join, face_normals, unit
WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work'))


def load(npz): z = np.load(npz); names = json.loads(str(z['names'])); return [(m, c, z[f't{i}'].astype(np.float64)) for i, (m, c) in enumerate(names) if len(z[f't{i}'])]


def scratch(name):
    """A file of this run's own: two places lit at the same time wrote over each other's."""
    import atexit, shutil
    d = WORK / 'tmp' / str(os.getpid())
    if not d.exists(): d.mkdir(parents=True); atexit.register(shutil.rmtree, d, True)
    return d / name
def orient(groups, reach=3.0, rays=24, inside=False):
    """groups: list of triangle arrays that see each other. Returns them faced properly, each with its openness."""
    T = np.concatenate(groups); a, b = scratch('tmp_tri.f32'), scratch('tmp_or.bin'); T.astype('<f4').tofile(a); subprocess.run([str(WORK / 'bake/orient'), str(a), str(b), str(rays), str(reach), str(int(inside))], check=True); r = np.fromfile(b, np.dtype([('s', '<i4'), ('f', '<i4'), ('a', '<f4'), ('b', '<f4')])); T = np.where(r['f'][:, None, None] > 0, T[:, ::-1], T); o = 0; out = []
    for g in groups: n = len(g); out.append((T[o:o + n], r['a'][o:o + n], r['s'][o:o + n])); o += n
    return out


def sided(groups, eyes, n=2, share=.10):
    """Turn every face the way it is looked at from where people can stand. -> [(triangles, seen from both sides, seen)]"""
    import struct
    T = np.concatenate(groups); a, b = scratch('tmp_sides.bin'), scratch('tmp_sides.out'); f = open(a, 'wb'); f.write(struct.pack('<3I', len(T), len(eyes), n)); f.write(T.astype('<f4').tobytes()); f.write(np.asarray(eyes, '<f4').tobytes()); f.close(); subprocess.run([str(WORK / 'bake/sides'), str(a), str(b)], check=True); S = np.fromfile(b, '<u4').reshape(-1, 2).astype(np.int64); k = S[:, 1] > S[:, 0]; T = np.where(k[:, None, None], T[:, ::-1], T); lo, hi = S.min(1), S.max(1); both = (lo > 1) & (lo > share * hi); print('seen', (hi > 0).sum(), 'of', len(T), '; turned', (k & (hi > 0)).sum(), '; from both sides', both.sum()); o = 0; out = []
    for g in groups: m = len(g); out.append((T[o:o + m], both[o:o + m], hi[o:o + m] > 0)); o += m
    return out


def patches(V, F):
    """Flat patches: faces joined along an edge and lying in one plane."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = unit(face_normals(V, F)); m = len(F); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); t = np.tile(np.arange(m), 3); k = e[:, 0] * (len(V) + 1) + e[:, 1]; o = np.argsort(k, kind='stable'); k, t = k[o], t[o]; s = np.flatnonzero(k[1:] == k[:-1]); a, b = t[s], t[s + 1]; ok = (n[a] * n[b]).sum(1) > .9995; a, b = a[ok], b[ok]; _, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(m, m)), directed=False); return l


def split(tris, mat, name='', wide=.12, big=.05, ang=32, target=None, cell=.4, force=None):
    """One material's triangles -> up to two Parts."""
    p = weld(Part(tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3), mat, name=name), 2e-4)
    if not len(p.F): return []
    if target and len(p.F) > target: p = weld(simplify(p, target), 2e-4)
    if force: isbig = np.full(len(p.F), force == 'lm')
    else:
        l = patches(p.V, p.F); A = np.linalg.norm(face_normals(p.V, p.F), axis=1) / 2; n = l.max() + 1; area = np.bincount(l, A, n); lo = np.full((n, 3), 1e9); hi = np.full((n, 3), -1e9)
        for k in range(3): np.minimum.at(lo, l, p.V[p.F[:, k]]); np.maximum.at(hi, l, p.V[p.F[:, k]])
        ext = np.linalg.norm(hi - lo, axis=1); isbig = ((area > big) & (area / np.maximum(ext, 1e-6) > wide))[l]
    out = []
    for sel, bake in ((isbig, 'lm'), (~isbig, 'vtx')):
        if not sel.any(): continue
        u, inv = np.unique(p.F[sel], return_inverse=True); q = Part(p.V[u], inv.reshape(-1, 3), mat, bake=bake, name=name)
        if bake == 'vtx' and cell: q = sliced(q, cell); q.bake = bake
        out.append(smooth(q, ang))
    return out


def single(T, tol=.002):
    """The model has faces lying in faces, turned the same way: they flicker. What is wholly covered by others in its own plane goes, the smallest first."""
    f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(f, axis=1) / 2; g = A > 1e-7; T, f, A = T[g], f[g], A[g]; n = f / (2 * A[:, None]); d = (n * T.mean(1)).sum(1); keep = np.ones(len(T), bool); o = np.argsort(d); W_ = np.array([(1, 1, 1), (4.6, .2, .2), (.2, 4.6, .2), (.2, .2, 4.6), (2.45, 2.45, .1), (.1, 2.45, 2.45), (2.45, .1, 2.45)], float); W_ /= W_.sum(1, keepdims=True); lo, hi = T.min(1) - tol, T.max(1) + tol
    ds = d[o]
    for i in np.argsort(A):
        c = o[np.searchsorted(ds, d[i] - tol * 1.5):np.searchsorted(ds, d[i] + tol * 1.5)]; c = c[keep[c] & (c != i) & ((n[c] * n[i]).sum(1) > .9998)]
        if not len(c): continue
        c = c[((lo[c] < hi[i]) & (hi[c] > lo[i])).all(1)]
        if not len(c): continue
        ax = np.argmax(np.abs(n[i])); k = [j for j in range(3) if j != ax]; P = (W_ @ T[i])[:, k]; a, b, q = T[c][:, 0, k], T[c][:, 1, k], T[c][:, 2, k]; cr = lambda u, v, p: (v[:, None, 0] - u[:, None, 0]) * (p[None, :, 1] - u[:, None, 1]) - (v[:, None, 1] - u[:, None, 1]) * (p[None, :, 0] - u[:, None, 0]); s1, s2, s3 = cr(a, b, P), cr(b, q, P), cr(q, a, P); e = 1e-6
        if (((s1 >= -e) & (s2 >= -e) & (s3 >= -e)) | ((s1 <= e) & (s2 <= e) & (s3 <= e))).any(0).all(): keep[i] = False
    return T[keep]
def apart(p, ang=35, least=.25, walls=0):
    """Pieces of a part that turn into one another, each by itself: where a step meets the side of a stair three faces share an edge, and the sheet maker then cuts the side to pieces."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    w = weld(Part(p.V, p.F, p.mat), 1e-4); F = w.F; f = face_normals(w.V, F); A = np.linalg.norm(f, axis=1) / 2; n = f / np.maximum(2 * A[:, None], 1e-12); m = len(F); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); t = np.tile(np.arange(m), 3); k = e[:, 0] * (len(w.V) + 1) + e[:, 1]; o = np.argsort(k, kind='stable'); k, t = k[o], t[o]; I, J = [], []
    for d in (1, 2, 3): s = np.flatnonzero(k[d:] == k[:-d]); a, b = t[s], t[s + d]; ok = (n[a] * n[b]).sum(1) > np.cos(np.radians(ang)); I.append(a[ok]); J.append(b[ok])
    I, J = np.concatenate(I), np.concatenate(J); _, l = connected_components(coo_matrix((np.ones(len(I)), (I, J)), shape=(m, m)), directed=False); area = np.bincount(l, A); big = area[l] > least; out = []
    for g in [l == i for i in np.flatnonzero(area > least)] + [~big]:
        if not g.any(): continue
        u, inv = np.unique(F[g], return_inverse=True); q = Part(w.V[u], inv.reshape(-1, 3), p.mat, bake=p.bake, name=p.name); e = np.ptp(q.V, axis=0); post = max(e[0], e[1]) < 1.6 and e[2] > 2.4 and n[g][:, 2].__abs__().max() < .5 and np.linalg.norm((n[g] * A[g][:, None]).sum(0)) < .8 * A[g].sum()
        if post: q = sliced(q, .42)          # a column: smooth all round, so by its corners, but many of them
        wall = walls and not post and np.abs(n[g][:, 2]).max() < .25 and A[g].sum() > .8
        if wall: q = sliced(q, walls)          # the side of a stair, drawn in scraps: each scrap by itself on the light sheet is lit a little differently from the next
        q = smooth(q, 30); q.bake = 'vtx' if post or wall else p.bake; out.append(q)
        if post or wall: q.calm_ = 40 if post else 20; q.cap_ = bool(post)
    return out
def leaves(T):
    """Faces seen from both sides are there twice, back to back. Sewn together, the two get folded onto the same piece of the light sheet; so they go in apart."""
    if not len(T): return [T]
    v = np.round(T * 2000).astype(np.int64); k = v[:, :, 0] * 73856093 ^ v[:, :, 1] * 19349663 ^ v[:, :, 2] * 83492791; _, i = np.unique(np.sort(k, 1), axis=0, return_index=True); m = np.zeros(len(T), bool); m[i] = True; return [q for q in (T[m], T[~m]) if len(q)]


def cut(T, lo, hi):
    """Take a box-shaped bite out of triangles."""
    from .mesh import slice_axis
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); near = ((T.min(1) < hi) & (T.max(1) > lo)).all(1); N = T[near]
    for ax in range(3):
        for v in (lo[ax], hi[ax]):
            N = N.copy(); N[:, :, ax] -= v; big = np.abs(N[:, :, ax]).max() * 4 + 1 if len(N) else 1; N = slice_axis(N, ax, big) if len(N) else N; N = N.copy(); N[:, :, ax] += v
    c = N.mean(1); return np.concatenate([T[~near], N[~((c > lo) & (c < hi)).all(1)]])
