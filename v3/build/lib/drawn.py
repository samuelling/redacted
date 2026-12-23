"""Drawn models (the SketchUp files, read by skp/skp2npz.py) turned into clean Parts: faces turned the right way, hidden ones
dropped, dense ornament thinned, wide surfaces set aside for the light sheet and fine ones for light per vertex."""
import json, os, pathlib, subprocess, sys
import numpy as np
from .mesh import Part, smooth, weld, simplify, sliced, join, face_normals, unit
WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work'))


def load(npz): z = np.load(npz); names = json.loads(str(z['names'])); return [(m, c, z[f't{i}'].astype(np.float64)) for i, (m, c) in enumerate(names) if len(z[f't{i}'])]


def orient(groups, reach=3.0, rays=24, inside=False):
    """groups: list of triangle arrays that see each other. Returns them faced properly, each with its openness."""
    T = np.concatenate(groups); a, b = WORK / 'tmp_tri.f32', WORK / 'tmp_or.bin'; T.astype('<f4').tofile(a); subprocess.run([str(WORK / 'bake/orient'), str(a), str(b), str(rays), str(reach), str(int(inside))], check=True); r = np.fromfile(b, np.dtype([('s', '<i4'), ('f', '<i4'), ('a', '<f4'), ('b', '<f4')])); T = np.where(r['f'][:, None, None] > 0, T[:, ::-1], T); o = 0; out = []
    for g in groups: n = len(g); out.append((T[o:o + n], r['a'][o:o + n], r['s'][o:o + n])); o += n
    return out


def sided(groups, eyes, n=2, share=.10):
    """Turn every face the way it is looked at from where people can stand. -> [(triangles, seen from both sides, seen)]"""
    import struct
    T = np.concatenate(groups); a, b = WORK / 'tmp_sides.bin', WORK / 'tmp_sides.out'; f = open(a, 'wb'); f.write(struct.pack('<3I', len(T), len(eyes), n)); f.write(T.astype('<f4').tobytes()); f.write(np.asarray(eyes, '<f4').tobytes()); f.close(); subprocess.run([str(WORK / 'bake/sides'), str(a), str(b)], check=True); S = np.fromfile(b, '<u4').reshape(-1, 2).astype(np.int64); k = S[:, 1] > S[:, 0]; T = np.where(k[:, None, None], T[:, ::-1], T); lo, hi = S.min(1), S.max(1); both = (lo > 1) & (lo > share * hi); print('seen', (hi > 0).sum(), 'of', len(T), '; turned', (k & (hi > 0)).sum(), '; from both sides', both.sum()); o = 0; out = []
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


def cut(T, lo, hi):
    """Take a box-shaped bite out of triangles."""
    from .mesh import slice_axis
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); near = ((T.min(1) < hi) & (T.max(1) > lo)).all(1); N = T[near]
    for ax in range(3):
        for v in (lo[ax], hi[ax]):
            N = N.copy(); N[:, :, ax] -= v; big = np.abs(N[:, :, ax]).max() * 4 + 1 if len(N) else 1; N = slice_axis(N, ax, big) if len(N) else N; N = N.copy(); N[:, :, ax] += v
    c = N.mean(1); return np.concatenate([T[~near], N[~((c > lo) & (c < hi)).all(1)]])
