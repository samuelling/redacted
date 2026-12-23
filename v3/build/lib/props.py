"""Things there are many of, made small and clean, with coarser versions for far away."""
import math
import numpy as np
from .mesh import *
from .arch import *

PW, PH = .2159, .2794
def sheet(kind=0, nu=5, nv=7, seed=0):
    """A letter page lying face up, its top towards +y, bent a little."""
    rng = np.random.default_rng(seed); a, b, c = rng.uniform(0, 6.28, 3)
    def f(u, v):
        x, y = (u - .5) * PW, (.5 - v) * PH; z = np.zeros_like(u)
        if kind == 0: z = .004 * np.sin(u * 3 + a) * np.sin(v * 2.6 + b) + .003 * (u - .5) ** 2 * 4
        if kind == 1: d = np.maximum(0, (u + (1 - v)) - 1.45); z = .30 * d ** 2 + .003 * np.sin(v * 5 + a)                                  # one corner lifted
        if kind == 2: z = .055 * (2 * (v - .5)) ** 2 * (.6 + .4 * np.sin(a)) + .006 * np.sin(u * 4 + b)                                       # rolled
        if kind == 3: z = .050 * np.abs(v - .5) + .004 * np.sin(u * 5 + a)                                                                     # once folded
        if kind == 4: z = .020 * np.sin(u * 5.2 + a) * np.sin(v * 4.4 + b) + .013 * np.sin(u * 11 + c) * np.sin(v * 8 + a)                     # crumpled and opened
        return x, y, z
    p = grid(f, nu, nv, 'page', bake='vtx'); p.V[:, 2] -= p.V[:, 2].min(); return smooth(p, 80)
def sheets(sc, far=60): return [sc.kind(f'sheet{k}', [sheet(k, *((5, 6) if k < 4 else (8, 10)), seed=k)], [sheet(k, 2, 3, seed=k), sheet(0, 1, 1, seed=k)], dist=(5, 14), far=far) for k in range(5)]

def carton(w=.40, d=.32, h=.265, mat='boxcard', lid=True, label=True, open_=False):
    """A banker's box, standing on z = 0."""
    P = [box(-w / 2, -d / 2, 0, w / 2, d / 2, h, mat, .003, skip='Z' if open_ else '')]
    if lid and not open_: P.append(box(-w / 2 - .006, -d / 2 - .006, h - .065, w / 2 + .006, d / 2 + .006, h + .004, mat, .003))
    for s in (-1, 1): q = extrude([(x, z) for x, z in np.r_[arc(-.028, 0, .013, math.pi / 2, math.pi * 1.5, 5), arc(.028, 0, .013, -math.pi / 2, math.pi / 2, 5)]], 0, .0015, 'label'); q.rot('x', math.pi / 2); q.rot('z', s * math.pi / 2); P.append(q.move(s * (w / 2 + .0002), 0, h * .55))
    if label: P.append(quad((-w * .3, -d / 2 - .0012, h * .18), (w * .3, -d / 2 - .0012, h * .18), (w * .3, -d / 2 - .0012, h * .62), (-w * .3, -d / 2 - .0012, h * .62), 'paper')); [P.append(quad((-w * .27, -d / 2 - .002, h * z), (w * x, -d / 2 - .002, h * z), (w * x, -d / 2 - .002, h * (z + .075)), (-w * .27, -d / 2 - .002, h * (z + .075)), 'label')) for z, x in ((.48, .1), (.36, .24), (.24, .02))]
    return [flat(p) if p.N is None else p for p in P]
def merged(parts):
    """One Part per material."""
    g = {}; [g.setdefault(p.mat, []).append(p) for p in parts]; return [join(v, k) for k, v in g.items()]
def carton_far(w=.40, d=.32, h=.265, mat='boxcard'): return [box(-w / 2, -d / 2, 0, w / 2, d / 2, h, mat)]
def cartons(sc): return [sc.kind(n, merged(carton(mat=m, **k)), [merged(carton(mat=m, **k))[:1] if False else carton_far(mat=m)], dist=(9,)) for n, m, k in (('carton', 'boxcard', {}), ('carton2', 'boxcard2', dict(label=False)))]

class Drift:
    """Lays sheets down one by one, each resting on whatever is already there."""
    def __init__(s, x0, y0, x1, y1, z=0.0, cell=.03, floor=None): s.o = np.array([x0, y0]); s.c = cell; s.H = np.full((int((y1 - y0) / cell) + 1, int((x1 - x0) / cell) + 1), z, np.float32) if floor is None else floor; s.z0 = z
    def lay(s, x, y, yaw, w=PW, h=PH, th=.0009, loose=.15, rng=None):
        c, q = math.cos(yaw), math.sin(yaw); R = math.hypot(w, h) / 2; i0, j0 = int((x - R - s.o[0]) / s.c), int((y - R - s.o[1]) / s.c); i1, j1 = int((x + R - s.o[0]) / s.c) + 1, int((y + R - s.o[1]) / s.c) + 1
        if i0 < 0 or j0 < 0 or i1 >= s.H.shape[1] or j1 >= s.H.shape[0]: return None
        X = s.o[0] + (np.arange(i0, i1) + .5) * s.c - x; Y = s.o[1] + (np.arange(j0, j1) + .5) * s.c - y; X, Y = np.meshgrid(X, Y); u, v = X * c + Y * q, -X * q + Y * c; m = (np.abs(u) < w / 2) & (np.abs(v) < h / 2); W = s.H[j0:j1, i0:i1]; hz = W[m]
        if not len(hz): return None
        A = np.c_[u[m], v[m], np.ones(m.sum())]; k, *_ = np.linalg.lstsq(A, hz, rcond=None); k[:2] = np.clip(k[:2], -.5, .5); r = hz - A[:, :2] @ k[:2]; k[2] = np.quantile(r, .93) + th; pl = u * k[0] + v * k[1] + k[2]; W[m] = np.maximum(hz, pl[m]); n = unit(np.array([-k[0], -k[1], 1.0])); xa = unit(np.array([1.0, 0, k[0]])); ya = np.cross(n, xa); L = np.stack([xa, ya, n], 1); Rz = rotm('z', yaw); return mat4(Rz @ L, (x, y, k[2]))
