"""The east end of the house as the building site sees it, from the same model as the lawns: its windows, pilasters, cornice and chimneys, with the hole in it."""
import math, numpy as np
from .mesh import *; from . import drawn, front; from .scene import WORK
MAP = {'_Shingles-Asphalt01_': 'roof', '[Asphalt_New]': None, '_Paver Diagonal_': 'limestone', 'untitled2': 'pane2', 'untitled1': 'limestone', 'ground widow': 'night', '[Translucent_Glass_Blue]': None, 'Blue': None, '[Color_008]': 'iron', '[Color_002]': 'limestone', '_Concrete-rough_': 'limestone', 'red': None}
R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]])
def face(q, hi): return (q[:, 0] > 24.6) & (np.abs(q[:, 1]) < 14.6) & (hi[:, 0] < 27.2) & (q[:, 2] > -.03)          # which of the house's faces are its east end
def east_end(eyes, y0, HB, top, GZ, off=(-.48, .44, 0), whole=True):
    """-> [parts], the plane of the wall being x = 25.12; the hole is y0 +- HB wide and reaches up to top. whole: with what one sees of the north side and the roof, which the lawns have of their own."""
    G = [(MAP.get(m, 'limestone'), c, t) for m, c, t in drawn.load(WORK / 'skp/house_ext.npz') if len(t) and MAP.get(m, 'limestone')]; O = drawn.orient([t for _, _, t in G], reach=8, rays=40, inside=2); by, flat_ = {}, {}
    for (m, c, _), (_, op, sh), (t, both, seen) in zip(G, O, drawn.sided([((t.reshape(-1, 3) + [87.5, 28.7, -7.4]) @ R.T + off).reshape(-1, 3, 3) for t, _, _ in O], eyes)):
        q, lo, hi = t.mean(1), t.min(1), t.max(1); east = face(q, hi); north = whole & (q[:, 1] > 12.6) & (q[:, 0] > -9.2) & (q[:, 1] < 27) & (hi[:, 2] > -.4); up = whole & (q[:, 2] > 10.4) & (q[:, 0] > 2)
        k = ((op > .03) | seen) & (hi[:, 2] > GZ - .4) & (east | north | up); flat_.setdefault(m, []).append(t[k & (east | north)]); t, both = t[k], both[k]; t = np.concatenate([t, t[both][:, ::-1]]); t = drawn.cut(t, (23.6, y0 - HB, GZ - 2), (27.3, y0 + HB, top)) if len(t) else t
        q = t.mean(1); n = np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); t = t[~((q[:, 1] > y0 + HB - 1.6) & (q[:, 1] < y0 + HB + 1.15) & (q[:, 2] < 5.95) & (q[:, 0] > 24.95) & ((q[:, 0] > 25.145) | (n[:, 0] < .9 * np.linalg.norm(n, axis=1))))]          # the frame of the window it tore through
        if len(t): by.setdefault(m, []).append(t)
    out = []; seen_ = []
    for W, m, rows in ((front.find(np.concatenate(flat_['limestone']), z=(.4, 5.2)), 'win_cold', 6), (front.find(np.concatenate(flat_['pane2']), z=(6, 10.5)), 'win_same', 4)):
        for c, n, w, z0, z1 in W:
            e_ = abs(n[0]) > .9
            if any(math.hypot(c[0] - a, c[1] - b) < .4 and mm == m for a, b, mm in seen_) or (e_ and m == 'win_cold' and y0 - HB - .9 < c[1] < y0 + HB + .9) or (not e_ and c[1] < 12): continue
            seen_.append((c[0], c[1], m)); out += front.pane(c, (1, 0) if e_ else (0, 1), w, z0, z1, 'win_amber' if m == 'win_cold' and not e_ and c[0] < 13 else m, rows=rows)
    A = np.concatenate(by['limestone']).reshape(-1, 3); A = A[np.abs(A[:, 0] - 25.162) < .004]; P = [A[np.argmin(np.abs(A[:, 1:] - q).max(1))] for q in ((6.0, .738), (6.39, .864), (6.39, 4.525), (7.772, 5.25), (6.0, 6.492))]; assert max(np.abs(a[1:] - q).max() for a, q in zip(P, ((6.0, .738), (6.39, .864), (6.39, 4.525), (7.772, 5.25), (6.0, 6.492)))) < .006
    by['limestone'].append(np.array([[P[0], P[1], P[2]], [P[0], P[2], P[4]], [P[2], P[3], P[4]]]))          # plain wall where that window was, corner to corner with the wall round it
    by.pop('pane2', None); print('east end', len(seen_), 'windows', {m: sum(map(len, L)) for m, L in by.items()})
    for m, L in by.items():
        T = np.concatenate(L)
        for p in drawn.split(T, m, wide=.22, big=.25, cell=.9, target={'limestone': 46000}.get(m, 3000), ang=30): out.append(p)
    e = y0 + HB
    for a, b in ((-13.72, y0 - HB), (e, 13.72)):          # the foot of the wall, in courses
        for z0, z1, x in ((GZ - .5, -.62, 25.42), (-.6, -.14, 25.40), (-.12, .0, 25.46)):
            g = sliced(box(24.8, a, z0, x, b, z1, 'limestone', bevel=.012), .7); g.bake = 'vtx'; out.append(smooth(g, 30))
    return out
