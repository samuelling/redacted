"""Finds what is inside out in a finished place: faces that people standing on its floor only ever see from behind.

    python v3/build/tools/backs.py wing,west 14

The mouldings over the doors, the heads of the pilasters and the torn edges of the East Wing's wall were found this way."""
import ctypes, gzip, json, os, pathlib, struct, subprocess, sys
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
DATA = pathlib.Path(__file__).resolve().parents[2] / 'data'; WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); TYPES = dict(u1='u1', i1='i1', u2='<u2', i2='<i2', u4='<u4', i4='<i4', f4='<f4')


class Place:
    """A finished place, read back: J is its zone.json, get(i) one of the arrays in its zone.bin."""
    def __init__(s, name): s.J = json.load(open(DATA / name / 'zone.json')); s.raw = gzip.decompress(open(DATA / name / 'zone.bin', 'rb').read())
    def get(s, i):
        o, n, w, t, *dl = s.J['bin'][i]; z = int(t[1]); b = np.frombuffer(s.raw, np.uint8, n * w * z, o).reshape(w * z, n)
        if not (dl and dl[0]): return np.ascontiguousarray(b.T).reshape(n, w * z).copy().view(TYPES[t]).reshape(n, w)
        out = np.zeros((n, w), TYPES[t])
        for c in range(w):
            v = sum(b[c * z + k].astype(np.uint32) << (8 * k) for k in range(z)); d = np.cumsum((v >> 1).astype(np.int64) ^ -(v & 1).astype(np.int64)); out[:, c] = d & ((1 << (8 * z)) - 1) if t[0] == 'u' else d
        return out
    def corners(s, c):
        p = s.get(c['p']).astype(float); q = np.array(s.J['q'], float)
        if 'q2' not in s.J: return p[:, :3] * q[3] + q[:3]
        g = np.where(p[:, 3:] > 0, np.array(s.J['q2'], float)[None], q[None]); return p[:, :3] * g[:, 3:] + g[:, :3]          # a wide place has two grids (scene.py, fine)
    def tris(s):
        for c in s.J['chunks']: yield c, s.corners(c)[s.get(c['i']).reshape(-1, 3).astype(int)]
    def eyes(s, n=400, tall=1.6):
        """Where people can stand."""
        N = s.J['nav']; A = np.array(Image.open(DATA / s.J['name'] / 'nav.png')); m = A if A.ndim == 2 else A[..., 0]; y, x = np.nonzero(m); i = np.random.default_rng(1).choice(len(x), min(n, len(x)), replace=False); z = np.zeros(len(i))
        if A.ndim == 3 and 'z' in N: h = A[y[i], x[i]].astype(float); z = N['z'][0] + (h[:, 1] * 256 + h[:, 2]) / 65535 * (N['z'][1] - N['z'][0])
        return np.c_[N['o'][0] + (x[i] + .5) * N['cell'], N['o'][1] + (y[i] + .5) * N['cell'], z + tall]


def crossed(T):
    """All that a ray crosses: (how far off, which face). The work is done by bake/rays.c."""
    lib = ctypes.CDLL(str(WORK / 'bake/rays.so')); F = np.ascontiguousarray(T, '<f4'); t, who = np.zeros(4096), np.zeros(4096, '<i4'); p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    def go(o, d): o, d = np.array(o, float), np.array(d, float); k = lib.hits(p(F), len(F), p(o), p(d), p(t), p(who), 4096); return t[:k].copy(), who[:k].copy()
    return go


def run(name, most):
    P = Place(name); M = P.J['mats']; G = [(c, T) for c, T in P.tris() if not any(M[c['mat']].get(k) for k in ('two', 'trans', 'glass'))]; T = np.concatenate([t for _, t in G]); lab = np.repeat(np.arange(len(G)), [len(t) for _, t in G]); E = P.eyes(); a, b = WORK / f'backs_{os.getpid()}.bin', WORK / f'backs_{os.getpid()}.out'
    with open(a, 'wb') as f: f.write(struct.pack('<3I', len(T), len(E), 2)); f.write(T.astype('<f4').tobytes()); f.write(E.astype('<f4').tobytes())
    subprocess.run([str(WORK / 'bake/sides'), str(a), str(b)], check=True); S = np.fromfile(b, '<u4').reshape(-1, 2).astype(int); a.unlink(); b.unlink()          # how often each face was seen from its front, and from its back
    ray = crossed(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(n, axis=1) / 2; B = np.flatnonzero((S[:, 1] > 3) & (S[:, 1] > 2 * S[:, 0])); print('==', name, len(T), 'faces;', len(B), 'seen from behind')
    if not len(B): return
    _, inv = np.unique(np.round(T[B].reshape(-1, 3) / 2e-3).astype(np.int64), axis=0, return_inverse=True); F = inv.reshape(-1, 3); k = F.max() + 1; _, l = connected_components(coo_matrix((np.ones(2 * len(F)), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (k, k)), False); l = l[F[:, 0]]; out = []; r = np.random.default_rng(2)
    for u in np.unique(l):
        g = B[l == u]; w = area[g] + 1e-9; wrong = seen = 0
        for t in r.choice(g, min(7, len(g)), replace=False, p=w / w.sum()):          # and is there really nothing before it, and nothing facing us close behind?
            c = T[t].mean(0); D = c - E; far = np.linalg.norm(D, axis=1); ok = np.flatnonzero((D @ n[t] > 0) & (far < 14))
            for i in ok[np.argsort(far[ok])][:3]:
                d = D[i] / far[i]; z, H = ray(E[i], d)
                if (z < far[i] - .004).any(): continue
                seen += 1; f = z[(n[H] @ d) < 0]; wrong += not (len(f) and f.min() < far[i] + .006)
        if wrong > max(1, .4 * seen): p = T[g].reshape(-1, 3); out.append((area[g].sum() * S[g, 1].max() ** .5, G[lab[g[0]]][0]['mat'], len(g), round(float(area[g].sum()), 3), p.min(0).round(2).tolist(), p.max(0).round(2).tolist()))
    for o in sorted(out, reverse=True)[:most]: print('   ', *o[1:])


if __name__ == '__main__':
    for z in sys.argv[1].split(','): run(z, int(sys.argv[2]) if len(sys.argv) > 2 else 14)
