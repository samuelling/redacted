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
GOBLET = [(0, .0035), (.012, .0032), (.026, .0022), (.0335, .0010), (.0345, 0), (.0350, .0012), (.0330, .0028), (.020, .0052), (.0085, .0090), (.0048, .0160), (.0040, .0300), (.0040, .0600), (.0046, .0800), (.0072, .0905), (.0140, .0985), (.0230, .1080), (.0315, .1220), (.0365, .1390), (.0382, .1560), (.0374, .1750), (.0352, .1930), (.0335, .2060), (.0326, .2062)]
def goblet(seg=16, fine=False): return lathe(GOBLET if fine else [GOBLET[i] for i in (4, 5, 8, 9, 12, 14, 16, 18, 19, 21)], seg, 'stemware', angle=80, bake='vtx')
def napkin(far=0, x0=-.262, x1=-.172, y0=-.105, y1=.088):
    """Linen folded in three, the fold toward the plate; the layers show at the other edge."""
    if far: return [box(x0, y0, 0, x1, y1, .009, 'linen_white', 0, bake='vtx')]
    P = []; n = 9
    for k in range(3):
        z0, h, d = .0031 * k, .0030, .0014 * k; t = np.linspace(0, math.pi, 6); ring = [(x1 - .0004 * k + .0016 * math.sin(a) - .0016, z0 + h / 2 - h / 2 * math.cos(a)) for a in t] + [(x0 + d + .0006 - .0006 * math.sin(a), z0 + h / 2 + h / 2 * math.cos(a)) for a in t]; Y = np.linspace(y0 + d * .8, y1 - d * .5, n); m = len(ring); V = [(x + .0010 * math.sin(y * 34 + k) * (x < 0), y, z + (.0011 * math.sin((y - y0) * 24 + k * 1.3) + .0012 * math.sin(x * 60 + 2)) * (z > z0 + h * .4) * (k > 0) + .0004 * k) for y in Y for x, z in ring]; F = []
        for j in range(n - 1):
            for i in range(m): b = (i + 1) % m; F += [(j * m + i, (j + 1) * m + b, j * m + b), (j * m + i, (j + 1) * m + i, (j + 1) * m + b)]
        q = Part(V, F, 'linen_white', bake='vtx'); c = q.V.mean(0); (np.einsum('ij,ij->i', face_normals(q.V, q.F), q.V[q.F].mean(1) - c).sum() < 0) and q.flip(); P.append(smooth(q, 50))
        for j, s_ in ((0, -1), (n - 1, 1)): e = [V[j * m + i] for i in range(m)]; q = flat(Part([tuple(np.mean(e, 0))] + e, [(0, i + 1, (i + 1) % m + 1) for i in range(m)], 'linen_white', bake='vtx')); (q.N[:, 1].mean() * s_ < 0) and q.flip(); P.append(q)
    return P
def plate(n):          # what is turned faces up only if its outline runs from the rim in to the middle
    return [lathe([(.138, .019), (.118, .016), (.10, .010), (.085, .006), (.0, .006)], n, 'porcelain', angle=70, bake='vtx'), lathe([(.088, .0), (.130, .010), (.152, .018), (.150, .021), (.138, .019)], n, 'gold', angle=50, bake='vtx')]
def setting(far=0, glass=True):
    """A place at table: gilt-rimmed plate, folded napkin, two glasses, and a black marker where the knife would be."""
    n = [28, 12, 7][far]; P = [*plate(n)]
    P += napkin(far); P.append(tube([(.185, -.065, .009), (.185, .055, .009)], .0085, [8, 5, 4][far], 'plastic_black', bake='vtx')); P.append(tube([(.185, .055, .009), (.185, .075, .009)], .0062, [8, 5, 4][far], 'plastic_white', bake='vtx'))
    if far < 2 and glass: g = goblet([16, 8][far]); P += [g.copy().move(.12, .185, 0), g.copy().scale(.82).move(.195, .15, 0)]
    return merged(P)
def candelabrum(h=.52, far=0):
    n = [14, 7, 5][far]; P = [lathe([(0, 0), (.075, 0), (.078, .012), (.05, .022), (.022, .05), (.013, .10), (.018, .16), (.011, .22), (.012, h - .13), (.024, h - .11), (.010, h - .09), (0, h - .09)], n, 'gold', angle=40, bake='vtx')]; pts = [(0, 0, h)]
    for s in (-1, 1): t = np.linspace(0, 1, 8 if far == 0 else 5); P.append(tube(np.c_[s * .135 * np.sin(t * math.pi / 2), 0 * t, h - .16 + .10 * t ** 2 - .03 * np.sin(t * math.pi)], .0065, 6 if far == 0 else 4, 'gold', caps=False, bake='vtx')); pts.append((s * .135, 0, h - .05))
    pts[0] = (0, 0, h - .08); out = []
    for x, y, z in pts: P += [lathe([(0, 0), (.020, .004), (.022, .012), (.012, .016), (0, .016)], n, 'gold', bake='vtx').move(x, y, z), tube([(x, y, z + .012), (x, y, z + .20)], .0095, [8, 5, 4][far], 'candle', bake='vtx'), lathe([(0, 0), (.0065, .010), (.0055, .024), (0, .046)], 6 if far < 2 else 4, 'flame', bake='vtx').move(x, y, z + .202)]; out.append((x, y, z + .222))
    return merged(P), out
def clothed_table(L, w, h=.76, mat='sheet', drop=.52, seed=0, near=1.5):
    """A long table under a white cloth that nearly reaches the floor, and does at its corners. Along x, centred. near: this far from its ends the folds are cut finer."""
    rng = np.random.default_rng(seed); top = box(-L / 2, -w / 2, h - .02, L / 2, w / 2, h, mat, .008); c = [(-L / 2, -w / 2), (L / 2, -w / 2), (L / 2, w / 2), (-L / 2, w / 2)]; per, ds = [], []
    for k in range(4):
        a, b = np.array(c[k]), np.array(c[(k + 1) % 4]); l = float(np.linalg.norm(b - a)); s = 0.0
        while s < l - .008: per.append(a + (b - a) * s / l); q = L / 2 - abs(per[-1][0]) < near; d = .0125 if min(s, l - s) < .15 else .024 if q else .045; ds.append(min(d, l - s)); s += d
    per, ds = np.array(per), np.array(ds); n = len(per); S = np.r_[0, np.cumsum(ds)[:-1]]; T = float(ds.sum()); m = int(T / .13); kn = np.cumsum(rng.uniform(.55, 1.45, m)); kn *= math.tau * round(kn[-1] * .13 / .24) / kn[-1]; ph = np.interp(S, np.linspace(0, T, m), np.r_[0, kn[1:]]); am = np.interp(S, np.linspace(0, T, m // 2), rng.uniform(.55, 1.3, m // 2))
    ex, ey = L / 2 - np.abs(per[:, 0]), w / 2 - np.abs(per[:, 1]); cd = ex + ey; corner = np.exp(-(cd / .105) ** 2); nx = np.c_[np.where(ey < 1e-6, 0, np.sign(per[:, 0])), np.where(ey < 1e-6, np.sign(per[:, 1]), 0)]; k_ = np.exp(-(cd / .05) ** 2)[:, None] * .7071; nx = unit(nx * (1 - k_) + k_ * np.c_[np.sign(per[:, 0]), np.sign(per[:, 1])]); wave = np.sin(ph) + .28 * np.sin(2 * ph + 1.1); rows = 7; V = [np.c_[per - .006 * np.sign(per) * np.c_[ex < .006, ey < .006], np.full(n, h - .0035)]]          # its top edge is tucked under the table's
    for k in range(rows + 1): q = k / rows; a = (.030 * q ** .75 * am * wave + .014 * q * np.sin(ph * .43 + 1) + .020 * q) * (1 - .8 * corner) + corner * (.085 * q ** 1.2 + .006); V.append(np.c_[per + nx * (a[:, None] + .0010), h - .0065 - (drop + .185 * corner) * q])
    V = np.concatenate(V); i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.r_[np.c_[i + k * n, i + (k + 1) * n, j + (k + 1) * n], np.c_[i + k * n, j + (k + 1) * n, j + k * n]] for k in range(rows + 1)]); return [top, smooth(Part(V, F, mat, bake='vtx'), 80)]
