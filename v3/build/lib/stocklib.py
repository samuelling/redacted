"""The stock of household things (see stock.py) as Parts, their pictures gathered on one sheet."""
import json, os, pathlib
import numpy as np, cv2
from .mesh import Part
W = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); DIR = W / 'obj' / 'st2'; T = 192
def index(): return {f.stem: f for f in sorted(DIR.glob('*.npz'))}
class Sheet:
    def __init__(s, cols=21): s.cols = cols; s.tiles = []; s.credits = {}
    def add(s, path):
        """-> [LOD0 textured, LOD1 coloured, LOD2 coloured], size"""
        z = np.load(path); i = len(s.tiles); s.tiles.append(z['tex']); m = json.loads(str(z['meta'])); s.credits[m['id']] = m; L = []; p = Part(z['V0'], z['F0'], 'stock', N=z['N0'], UV=(z['U0'] * (T - 1) / T + .5 / T + [i % s.cols, i // s.cols]) / s.cols, bake='vtx'); L.append(p)
        for k in (1, 2): q = Part(z[f'V{k}'], z[f'F{k}'], 'stockv', N=z[f'N{k}'], bake='vtx'); q.COL = z[f'C{k}'][:, :3]; L.append(q)
        return L, z['size'], m
    def write(s, path, half=True, q=78):
        n = s.cols * T; A = np.full((n, n, 3), 128, np.uint8)
        for i, t in enumerate(s.tiles): r, c = divmod(i, s.cols); A[r * T:r * T + T, c * T:c * T + T] = t
        rows = -(-len(s.tiles) // s.cols); h = n if rows > s.cols * .75 else n; cv2.imwrite(str(path) + '.webp', A[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, q]); cv2.imwrite(str(path) + '_s.webp', cv2.resize(A, (n // 2, n // 2), interpolation=cv2.INTER_AREA)[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
