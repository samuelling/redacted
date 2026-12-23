"""The stock of household things (see stock.py) as Parts, their pictures gathered on one sheet."""
import json, os, pathlib
import numpy as np, cv2
from .mesh import Part
W = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); DIR = W / 'obj' / 'st2'; T = 192
def index(): return {f.stem: f for f in sorted(DIR.glob('*.npz'))}
def coarse(p, n):
    """Fewer faces still, each vertex taking the colour of the nearest one it had."""
    if len(p.F) <= n * 1.15: return p
    import fast_simplification as fs; from scipy.spatial import cKDTree; from .mesh import weld, smooth
    w = weld(Part(p.V, p.F), 1e-5); V, F = fs.simplify(w.V.astype(np.float32), w.F.astype(np.int32), target_reduction=float(np.clip(1 - n / len(w.F), 0, .97)), agg=7); q = smooth(weld(Part(V, F, p.mat, bake='vtx'), 1e-6), 30)
    if len(q.F) < 4 or np.ptp(q.V, axis=0).max() < .75 * np.ptp(p.V, axis=0).max(): return p
    q.COL = p.COL[cKDTree(p.V).query(q.V)[1]]; return q
class Sheet:
    def __init__(s, cols=21, tile=T): s.cols = cols; s.t = tile; s.tiles = []; s.credits = {}
    def add(s, path):
        """-> [LOD0 textured, LOD1 coloured, LOD2 coloured], size"""
        z = np.load(path); i = len(s.tiles); s.tiles.append(z['tex'] if s.t == T else cv2.resize(z['tex'], (s.t, s.t), interpolation=cv2.INTER_AREA)); m = json.loads(str(z['meta'])); s.credits[m['id']] = m; L = []; p = Part(z['V0'], z['F0'], 'stock', N=z['N0'], UV=(z['U0'] * (T - 1) / T + .5 / T + [i % s.cols, i // s.cols]) / s.cols, bake='vtx'); L.append(p)
        for k in (1, 2): q = Part(z[f'V{k}'], z[f'F{k}'], 'stockv', N=z[f'N{k}'], bake='vtx'); q.COL = z[f'C{k}'][:, :3]; L.append(coarse(q, int(np.clip(16 + 34 * float(z['size'].max()), 18, 60))) if k == 2 else q)
        return L, z['size'], m
    def write(s, path, half=True, q=78):
        n = s.cols * s.t; t_ = s.t; A = np.full((n, n, 3), 128, np.uint8)
        for i, t in enumerate(s.tiles): r, c = divmod(i, s.cols); A[r * t_:r * t_ + t_, c * t_:c * t_ + t_] = t
        rows = -(-len(s.tiles) // s.cols); h = n if rows > s.cols * .75 else n; cv2.imwrite(str(path) + '.webp', A[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, q]); cv2.imwrite(str(path) + '_s.webp', cv2.resize(A, (n // 2, n // 2), interpolation=cv2.INTER_AREA)[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
