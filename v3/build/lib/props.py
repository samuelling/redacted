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
    p = grid(f, nu, nv, 'page', bake='vtx'); p.F = p.F[:, [0, 2, 1]]; p.V[:, 2] -= p.V[:, 2].min(); return smooth(p, 80)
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


def ream(h=.03, mat='page'):
    """A squared-off stack of pages: a real page on top."""
    t = quad((-PW / 2, PH / 2, h), (-PW / 2, -PH / 2, h), (PW / 2, -PH / 2, h), (PW / 2, PH / 2, h), mat, uv=[(0, 0), (0, 1), (1, 1), (1, 0)], bake='vtx'); b = box(-PW / 2, -PH / 2, 0, PW / 2, PH / 2, h - .0004, 'paper', skip='zZ'); return [flat(t), b]
def ballroom_chair(mat='gold_dull', seat='linen_white', far=0):
    """The gilt bentwood chair of state dinners, facing +y."""
    r = .0105; n = [7, 5, 4][far]; T = lambda pts, rr=r, seg=None: tube(pts, rr, seg or n, mat, caps=False, bake='vtx'); P = []; bx, fy, by = .19, .19, -.19
    for s in (-1, 1): P.append(T([(s * bx, by - .03, 0), (s * bx, by, .43), (s * (bx - .005), by - .035, .72), (s * (bx - .012), by - .075, .925)])); P.append(T([(s * (bx + .01), fy + .02, 0), (s * bx, fy, .43)]))
    P.append(box(-bx - .012, by - .012, .425, bx + .012, fy + .012, .45, mat, .006 if far < 2 else 0)); P.append(box(-bx - .003, by, .45, bx + .003, fy, .478, seat, .012 if far < 2 else 0))
    if far < 2:
        for z, y in ((.60, -.017), (.86, -.061), (.915, -.073)): P.append(T([(-bx, by + y, z), (bx, by + y, z)], r * .9))
        for i in range(6 if far == 0 else 3): x = (i - (2.5 if far == 0 else 1)) * (.062 if far == 0 else .11); P.append(T([(x, by - .017, .60), (x, by - .061, .86)], r * .62))
        for z in (.15, .27): P += [T([(s * bx, by - .01, z), (s * (bx + .004), fy + .006, z)], r * .7) for s in (-1, 1)]; P.append(T([(-bx, fy + .008, z), (bx, fy + .008, z)], r * .7)); P.append(T([(-bx, by - .015, z), (bx, by - .015, z)], r * .7))
        if far == 0:
            for s in (-1, 1): P += [lathe([(r, 0), (r * 1.5, .006), (r, .012)], 7, mat, bake='vtx').move(s * bx, by, z) for z in (.10, .20, .33)]
    else: P.append(box(-bx, by - .06, .60, bx, by - .05, .92, mat))
    return merged(P)
def setting(far=0, glass=True):
    """A place at table: gilt-rimmed plate, folded napkin, two glasses, and a black marker where the knife would be."""
    n = [28, 12, 7][far]; P = [lathe([(.0, .006), (.085, .006), (.10, .010), (.118, .016), (.138, .019)], n, 'porcelain', angle=70, bake='vtx'), lathe([(.138, .019), (.150, .021), (.152, .018), (.138, .014)], n, 'gold', angle=70, bake='vtx')]
    P.append(box(-.215, -.09, 0, -.165, .09, .012, 'linen_white', .003 if far == 0 else 0)); P.append(tube([(.185, -.065, .009), (.185, .055, .009)], .0085, [8, 5, 4][far], 'plastic_black', bake='vtx')); P.append(tube([(.185, .055, .009), (.185, .075, .009)], .0062, [8, 5, 4][far], 'plastic_white', bake='vtx'))
    if far < 2 and glass: g = lathe([(.032, 0), (.034, .003), (.005, .008), (.004, .085), (.020, .10), (.036, .13), (.038, .165), (.033, .205)], [16, 8][far], 'crystal', angle=60, bake='vtx'); P += [g.copy().move(.12, .185, 0), g.copy().scale(.82).move(.195, .15, 0)]
    return merged(P)
def candelabrum(h=.52, far=0):
    n = [14, 7, 5][far]; P = [lathe([(0, 0), (.075, 0), (.078, .012), (.05, .022), (.022, .05), (.013, .10), (.018, .16), (.011, .22), (.012, h - .13), (.024, h - .11), (.010, h - .09), (0, h - .09)], n, 'gold', angle=40, bake='vtx')]; pts = [(0, 0, h)]
    for s in (-1, 1): t = np.linspace(0, 1, 8 if far == 0 else 5); P.append(tube(np.c_[s * .135 * np.sin(t * math.pi / 2), 0 * t, h - .16 + .10 * t ** 2 - .03 * np.sin(t * math.pi)], .0065, 6 if far == 0 else 4, 'gold', caps=False, bake='vtx')); pts.append((s * .135, 0, h - .05))
    pts[0] = (0, 0, h - .08); out = []
    for x, y, z in pts: P += [lathe([(0, 0), (.020, .004), (.022, .012), (.012, .016), (0, .016)], n, 'gold', bake='vtx').move(x, y, z), tube([(x, y, z + .012), (x, y, z + .20)], .0095, [8, 5, 4][far], 'candle', bake='vtx'), lathe([(0, 0), (.0065, .010), (.0055, .024), (0, .046)], 6 if far < 2 else 4, 'flame', bake='vtx').move(x, y, z + .202)]; out.append((x, y, z + .222))
    return merged(P), out
def clothed_table(L, w, h=.76, mat='sheet', drop=.52, seed=0):
    """A long table under a white cloth that nearly reaches the floor. Along x, centred."""
    rng = np.random.default_rng(seed); top = box(-L / 2, -w / 2, h - .02, L / 2, w / 2, h, mat, .008); per = dense([(-L / 2, -w / 2), (L / 2, -w / 2), (L / 2, w / 2), (-L / 2, w / 2)], .045, True); n = len(per); s = np.arange(n) * .045; nx = np.zeros((n, 2)); t = unit(np.roll(per, -1, 0) - np.roll(per, 1, 0)); nx = np.c_[t[:, 1], -t[:, 0]]; ph = np.cumsum(rng.uniform(.6, 1.4, n)) * .045 * math.tau / .24; rows = 6; V = []
    for k in range(rows + 1): q = k / rows; a = .036 * q ** .8 * np.sin(ph) + .018 * q * np.sin(ph * .43 + 1) + .018 * q; V.append(np.c_[per + nx * a[:, None], np.full(n, h - .004 - drop * q)])
    V = np.concatenate(V); i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.r_[np.c_[i + k * n, i + (k + 1) * n, j + (k + 1) * n], np.c_[i + k * n, j + (k + 1) * n, j + k * n]] for k in range(rows)]); return [top, smooth(Part(V, F, mat, bake='vtx'), 80)]
