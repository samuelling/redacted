"""What stands in the West Wing: filing cabinets, the long table and its chairs, the seats of the press room, the lectern, cameras on their legs, folded parasols, lanterns, box and roses.
Things that stand against a wall have x along it, y out of it and z up, as arch.place wants them; the others face +y."""
import math
import numpy as np
from .mesh import outward, Part, box, tube, lathe, sphere, grid, polygon, extrude, sweep, quad, flat, smooth, join, unit, dense, rotm, mat4
from .arch import facing, picture, frame_profile
V = 'vtx'; PI = math.pi


def pad(w, d, h, mat, p=3.4, nu=20, nv=10):
    """A cushion: a box with its corners drawn in."""
    def f(u, v):
        a, b = u * math.tau, (v - .5) * PI; s = lambda t: np.sign(t) * np.abs(t) ** (2 / p); return s(np.cos(b)) * s(np.cos(a)) * w / 2, s(np.cos(b)) * s(np.sin(a)) * d / 2, s(np.sin(b)) * h / 2
    g = grid(f, nu, nv, mat, uv=False, bake=V); from .mesh import weld; g = weld(g, 1e-4); g = smooth(g, 60); c = g.V[g.F].mean(1); n = np.cross(g.V[g.F][:, 1] - g.V[g.F][:, 0], g.V[g.F][:, 2] - g.V[g.F][:, 0]); g = g if (n * c).sum() > 0 else g.flip(); g.bake = V; return g


def plate(x0, z0, x1, z1, y0, y1, c, mat):
    """A drawer's face: flat, its edge taken off; no back."""
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]; b = [(x, y1 - c, z) for x, _, z in a]; d = [(x + (c if x == x0 else -c), y1, z + (c if z == z0 else -c)) for x, _, z in a]; W = np.array(a + b + d, float); F = [(8, 10, 9), (8, 11, 10)]
    for i in range(4): j = (i + 1) % 4; F += [(i + o, j + o + 4, j + o) for o in (0, 4)] + [(i + o, i + o + 4, j + o + 4) for o in (0, 4)]
    p = flat(Part(W, F, mat)); n = p.N[(p.V[:, 1] > y1 - 1e-6)]; p = p if n[:, 1].mean() > 0 else p.flip(); p.bake = V; return p


# ---- a filing cabinet, four drawers, letter size
CW, CH, CD = .381, 1.321, .70; DR = [(.036 + .3165 * (3 - k), .036 + .3165 * (3 - k) + .3105) for k in range(4)]          # drawers from the top down


def cabinet(paint='cab_grey', out=(0, 0, 0, 0), dark='cab_dark'):
    """Its front. out: how far each drawer is pulled."""
    w = CW / 2; P = [box(-w, -.02, 0, -w + .010, .001, CH, paint, bake=V, skip='y'), box(w - .010, -.02, 0, w, .001, CH, paint, bake=V, skip='y'), box(-w + .01, -.02, 0, w - .01, .001, .034, paint, bake=V, skip='y'), box(-w + .01, -.02, CH - .024, w - .01, .001, CH, paint, bake=V, skip='y'), flat(quad((w - .01, -.012, .03), (-w + .01, -.012, .03), (-w + .01, -.012, CH - .02), (w - .01, -.012, CH - .02), dark, bake=V))]
    P[-1] = facing(P[-1], (0, 1, 0))
    for (z0, z1), o in zip(DR, out):
        P.append(plate(-w + .0095, z0, w - .0095, z1, -.004 if not o else o - .012, .016 + o, .0035, paint))
        if o:          # the drawer behind its face
            P += [box(-w + .018, -.05, z0 + .015, -w + .024, o - .010, z1 - .055, dark, bake=V), box(w - .024, -.05, z0 + .015, w - .018, o - .010, z1 - .055, dark, bake=V), box(-w + .02, -.05, z0 + .015, w - .02, o - .010, z0 + .020, dark, bake=V), box(-w + .0095, o - .016, z0, w - .0095, o - .011, z1, paint, bake=V)]
    return P


def folders(depth, seed=0, w=.312, h=.236):
    """What hangs in an open drawer: manila, with tabs. From the face back; y = 0 is the face."""
    r = np.random.default_rng(seed); P = []; y = -.03
    while y > -depth:
        t = r.uniform(.002, .014); hh = h - r.uniform(0, .012); lean = r.normal(0, .02); a = box(-w / 2, y - t, 0, w / 2, y, hh, 'manila', bake=V); k = int(r.integers(5)); b = box(-w / 2 + .012 + k * .058, y - .0012, hh, -w / 2 + .064 + k * .058, y, hh + .013, 'manila', bake=V); q = [a, b]
        if t > .006: q.append(box(-w / 2 + .008, y - t + .001, hh - .02, w / 2 - .008, y - .001, hh + .002, 'paper', bake=V))
        [p.rot('x', lean, (0, y, 0)) for p in q]; P += q; y -= t + r.uniform(.0015, .006)
    return P


def pull(paint='chrome'):
    """Holder for the label, and the handle under it. The label itself is one sheet for all of them."""
    f = lambda u, v: ((u - .5) * .104, .017 + .024 * math.sin(.1) + .026 * np.sin(v * PI * .52), .118 + .030 * np.cos(v * PI * .52)); g = facing(smooth(grid(f, 1, 6, paint, uv=False), 60), (0, 1, .4)); b = g.copy().flip(); lip = [box(-.052, .0165, .140, .052, .0195, .152, paint, .001), box(-.0535, .0165, .116, -.0505, .043, .150, paint), box(.0505, .0165, .116, .0535, .043, .150, paint)]
    x, z0, z1 = .049, .186, .232; H = [box(-x, .0165, z0, x, .0195, z0 + .004, paint), box(-x, .0165, z1 - .004, x, .0195, z1, paint), box(-x, .0165, z0, -x + .004, .0195, z1, paint), box(x - .004, .0165, z0, x, .0195, z1, paint)]
    return [g, b] + lip + H + [box(.066, .0165, .124, .084, .030, .150, paint, .002)]
def pull_far(paint='chrome'): return [box(-.052, .0165, .116, .052, .040, .152, paint, skip='y'), flat(quad((.049, .0172, .186), (-.049, .0172, .186), (-.049, .0172, .189), (.049, .0172, .189), paint))]


def bar_():
    """A bar down the front, over every drawer, and the hasp it is locked with."""
    x = .118; return [box(x - .022, .024, .03, x + .022, .031, CH - .075, 'bar_steel', .0015, bake=V), box(x - .028, .0, .012, x + .028, .036, .040, 'bar_steel', .002, bake=V), box(x - .034, .0, CH - .088, x + .034, .030, CH - .044, 'bar_steel', .002, bake=V), box(x - .006, .030, CH - .080, x + .006, .044, CH - .052, 'bar_steel', bake=V)]
def padlock(far=0):
    x, z = .118, CH - .118; n, s = (12, 8) if not far else (5, 4); a = np.linspace(0, PI, n); sh = tube([(x - .0145, .040, z + .008)] + [(x - .0145 * math.cos(t), .040, z + .040 + .0145 * math.sin(t)) for t in a] + [(x + .0145, .040, z + .008)], .0036, s, 'chrome', caps=False); b = box(x - .024, .029, z - .034, x + .024, .051, z + .012, 'lock_brass', .004 if not far else 0); P = [sh, b]
    if not far: P += [box(x - .0245, .0285, z - .026, x + .0245, .0515, z - .022, 'lock_dark'), box(x - .0245, .0285, z - .016, x + .0245, .0515, z - .012, 'lock_dark'), lathe([(0, .0014), (.0055, .0014), (.0055, 0)], 10, 'lock_dark').rot('x', -PI / 2).move(x, .051, z + .002)]
    return P


# ---- the table: a boat a good deal longer than the one that is there
def tableline(L, w0, w1, n=90):
    t = np.linspace(-1, 1, n); w = w1 + (w0 - w1) * (1 - t ** 2); return np.r_[np.c_[w / 2, t * L / 2], np.c_[-w[::-1] / 2, t[::-1] * L / 2]]
def longtable(L=27.0, w0=2.15, w1=1.35, H=.755):
    o = tableline(L, w0, w1); inn = tableline(L - .34, w0 - .34, w1 - .34); mid = tableline(L - .30, w0 - .30, w1 - .30); prof = [(0, -.050), (.006, -.050), (.022, -.046), (.030, -.034), (.024, -.022), (.012, -.018), (.012, -.012), (.004, -.002), (0, 0)]; q = np.array(prof)
    ring = lambda a, b, m: _strip(a, b, H, m); top = polygon([inn], H, 'table_wood'); top.bake = 'lm'; P = [top, ring(o, mid, 'table_band'), ring(mid, inn, 'table_line')]; k = sweep(q * [1, 1], np.c_[o, np.full(len(o), H)], closed=True, mat='table_wood', bake=V, caps=False); n = k.N; c = (k.V[:, :2] * n[:, :2]).sum(1).mean(); P.append(k if c > 0 else k.flip()); u = polygon([o], H - .050, 'table_wood', False, bake=V); P.append(u)
    for y in np.linspace(-L / 2 + 1.5, L / 2 - 1.5, 9): P += [box(-.46, y - .27, 0, .46, y + .27, .06, 'table_wood', .008, bake=V), box(-.40, y - .21, .06, .40, y + .21, H - .05, 'table_wood', .006, bake=V), box(-.43, y - .24, .06, .43, y + .24, .10, 'table_wood', .006, bake=V), box(-.43, y - .24, H - .10, .43, y + .24, H - .05, 'table_wood', .006, bake=V)]
    return P
def _strip(a, b, z, mat):
    n = len(a); i = np.arange(n); j = (i + 1) % n; W = np.r_[np.c_[a, np.full(n, z)], np.c_[b, np.full(n, z)]]; p = flat(Part(W, np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]], mat)); p = p if p.N[:, 2].mean() > 0 else p.flip(); p.bake = V; return p


def cabchair(extra=0.0, far=0):
    """Brown leather, a plate on the back. extra: one is two inches taller."""
    n = (20, 10) if not far else (10, 5); H = .70 + extra; P = [pad(.57, .55, .125, 'chair_leather', 4, *n).move(0, .0, .425)]; t = -.13; bk = pad(.555, .105, H, 'chair_leather', 5, *n).move(0, 0, H / 2).rot('x', -t * -1).move(0, -.275, .455); P.append(bk)
    for s in (-1, 1):
        P += [pad(.060, .40, .045, 'chair_leather', 4, 12, 6).move(s * .305, -.02, .665), tube([(s * .305, .20, .645), (s * .305, .235, .60), (s * .300, .225, .38)], .017, 8 if not far else 5, 'chair_wood'), tube([(s * .305, -.20, .645), (s * .300, -.27, .56)], .017, 8 if not far else 5, 'chair_wood')]
        for y, dy in ((.215, .03), (-.225, -.06)): P.append(tube([(s * .262, y, .395), (s * .268, y + dy * .4, .20), (s * .272, y + dy, .0)], [.026, .021, .015], 8 if not far else 5, 'chair_wood'))
    P += [box(-.285, -.255, .335, .285, .255, .385, 'chair_wood', .006 if not far else 0)]
    if not far:
        nails = [(x, .2765, .452) for x in np.linspace(-.27, .27, 19)]; P += [sphere(.0055, 5, 4, 'brass').move(*q) for q in nails]
    pl = [box(-.052, -.0035, -.014, .052, .0, .014, 'brass', .001), box(-.040, -.0050, -.0055, .040, -.0030, .0055, 'struck')]; [p.move(0, -.054, H - .10).rot('x', t).move(0, -.275, .455) for p in pl]; return P + pl


# ---- the press room
def pressseat(far=0):
    n = (16, 8) if not far else (8, 5); P = [pad(.47, .46, .11, 'press_blue', 4, *n).move(0, .02, .415), pad(.47, .085, .56, 'press_blue', 5, *n).rot('x', .16).move(0, -.215, .735), box(-.245, -.262, .43, .245, -.232, 1.005, 'press_shell', .010 if not far else 0).rot('x', .0)]
    P[-1] = box(-.24, -.02, -.29, .24, .008, .285, 'press_shell', .008 if not far else 0).rot('x', .16).move(0, -.268, .735)
    for s in (-1, 1): P += [box(s * .270 - .026, -.21, .615, s * .270 + .026, .20, .645, 'press_shell', .010 if not far else 0), box(s * .270 - .014, -.18, .0, s * .270 + .014, -.02, .615, 'press_shell', .004 if not far else 0), box(s * .270 - .03, -.24, 0, s * .270 + .03, .06, .018, 'press_shell')]
    P += [box(-.055, -.032, .175, .055, -.0195, .205, 'brass', .001 if not far else 0).rot('x', .16).move(0, -.268, .735), box(-.046, -.0345, .1845, .046, -.0315, .1955, 'struck').rot('x', .16).move(0, -.268, .735)]; return P


def lectern():
    """It faces -y, towards the seats; whoever stood at it would look the same way."""
    P = [box(-.36, -.26, 0, .36, .26, .07, 'lectern_wood', .010, bake=V)]; body = [(-.27, -.17), (.27, -.17), (.30, .10), (.30, .20), (-.30, .20), (-.30, .10)]; b = extrude(body, .07, 1.02, 'lectern_blue', bake=V); P.append(b); P += [box(-.34, -.23, 1.02, .34, .25, 1.06, 'lectern_wood', .008, bake=V)]
    t = box(-.33, -.25, 0, .33, .25, .035, 'lectern_wood', .008, bake=V).rot('x', -.30).move(0, .0, 1.15); P += [t, box(-.33, -.27, 1.04, .33, -.245, 1.10, 'lectern_wood', .004, bake=V), box(-.33, .22, 1.04, .33, .25, 1.24, 'lectern_wood', .004, bake=V)]
    for s in (-1, 1): P.append(tube([(s * .10, -.16, 1.09), (s * .10, -.15, 1.22), (s * .085, -.05, 1.33), (s * .07, .02, 1.36)], .0055, 7, 'plastic_black', bake=V)); P.append(sphere(.021, 10, 8, 'mic_foam', bake=V).move(s * .066, .038, 1.366))
    # the seal, black
    P += [lathe([(0, .012), (.165, .012), (.172, .009), (.178, 0)], 40, 'seal_rim', bake=V).rot('x', PI / 2).move(0, -.171, .72), lathe([(0, .0145), (.158, .0145), (.158, .010)], 40, 'struck', bake=V).rot('x', PI / 2).move(0, -.171, .72)]
    return outward(P, 'seal_rim', 'struck')


def prompter(s=1):
    """A sheet of glass on a pole, that whoever speaks can read and nobody else can. s: which side it stands on."""
    a = s * .62; P = [lathe([(0, .02), (.17, .02), (.19, .012), (.19, 0)], 28, 'plastic_black', bake=V), tube([(0, 0, .02), (0, 0, 1.50)], .013, 9, 'plastic_black', bake=V), box(-.19, -.13, .02, .19, .13, .09, 'plastic_black', .01, bake=V)]; g = [flat(quad((-.16, 0, 0), (.16, 0, 0), (.16, 0, .36), (-.16, 0, .36), 'prompt', uv=[(0, 0), (1, 0), (1, 1), (0, 1)], bake=V)), flat(quad((.16, 0, 0), (-.16, 0, 0), (-.16, 0, .36), (.16, 0, .36), 'prompt', uv=[(1, 0), (0, 0), (0, 1), (1, 1)], bake=V))]; P += [box(-.165, -.004, -.004, .165, .004, .0, 'plastic_black', bake=V).rot('x', -.62).move(0, 0, 1.50)] + [q.rot('x', -.62).move(0, 0, 1.50) for q in g]
    return [p.rot('z', a) for p in outward(P[:1]) + P[1:]]


def tripodcam(h=1.42, tall=0, seed=0):
    """A camera on its legs, on, looking along +y."""
    r = np.random.default_rng(seed); P = []
    for k in range(3):
        a = PI / 2 + k * math.tau / 3 + .2; c, s = math.cos(a), math.sin(a); f = (c * .46, s * .46, 0); m = (c * .23, s * .23, h * .50); t = (c * .045, s * .045, h - .16)
        for o in (-.022, .022): P.append(tube([(t[0] - s * o, t[1] + c * o, t[2]), (m[0] - s * o, m[1] + c * o, m[2])], .0085, 6, 'chrome', bake=V))
        P += [tube([m, f], .0095, 6, 'plastic_black', bake=V), box(-.028, -.020, 0, .028, .020, .05, 'plastic_black', .004, bake=V).rot('z', a).move(*m).move(0, 0, -.02), sphere(.018, 7, 5, 'rubber', bake=V).move(f[0], f[1], .012), tube([(c * .24, s * .24, h * .32), (0, 0, h * .30)], .006, 5, 'plastic_black', bake=V)]
    P += [lathe([(0, h - .17), (.055, h - .17), (.062, h - .13), (.050, h - .10), (.050, h - .07), (0, h - .07)], 18, 'plastic_black', bake=V), box(-.048, -.075, h - .07, .048, .075, h - .025, 'plastic_black', .008, bake=V), tube([(.05, -.06, h - .05), (.12, -.30, h - .16), (.13, -.46, h - .20)], .0085, 6, 'chrome', bake=V), tube([(.13, -.46, h - .20), (.132, -.53, h - .213)], .015, 8, 'rubber', bake=V)]
    z = h - .025; P += [box(-.075, -.21, z, .075, .13, z + .20, 'camera_grey', .014, bake=V), box(-.070, -.31, z + .015, .070, -.21, z + .165, 'plastic_black', .010, bake=V), box(-.022, -.16, z + .20, .022, .08, z + .222, 'plastic_black', .004, bake=V), box(-.026, -.18, z + .222, .026, .11, z + .25, 'plastic_black', .010, bake=V), box(-.018, .07, z + .20, .018, .10, z + .225, 'plastic_black', bake=V)]
    P += [lathe([(.052, 0), (.056, .02), (.056, .11), (.062, .115), (.062, .16), (.055, .165), (.055, .19), (.071, .20), (.071, .235), (.060, .235), (.056, .225), (0, .215)], 22, 'plastic_black', bake=V).rot('x', -PI / 2).move(0, .13, z + .095), lathe([(0, .012), (.03, .008), (.055, 0)], 18, 'lens', bake=V).rot('x', -PI / 2).move(0, .346, z + .095), box(-.088, .355, z + .165, .088, .43, z + .172, 'plastic_black', bake=V)]
    P += [tube([(.095, -.05, z + .20), (.095, .16, z + .20)], .012, 8, 'mic_foam', bake=V), box(.075, .0, z + .185, .100, .05, z + .215, 'plastic_black', bake=V), box(-.135, -.02, z + .14, -.075, .05, z + .19, 'plastic_black', .006, bake=V), box(-.17, -.13, z + .13, -.115, -.02, z + .20, 'plastic_black', .008, bake=V), sphere(.0065, 7, 5, 'tally', bake=V).move(0, .118, z + .254)]
    y0 = r.uniform(-.1, .1); P.append(tube(dense([(0.02, -.31, z + .05), (.03, -.36, z - .20), (.05, -.30, h * .40), (.02 + y0, -.25, .03), (.10 + y0, -.50, .010), (-.05, -.85, .010)], .12), .0055, 5, 'rubber', bake=V)); return outward(P, 'lens')


# ---- the garden
def parasol(seed=0, H=2.62, a='sun_white', b='sun_yellow'):
    """Folded and tied. In the dark it could be someone."""
    r = np.random.default_rng(seed); n = 64; ribs = 8; ph = r.uniform(0, 6.28); lean = r.normal(0, .012, 2); zs = np.r_[np.linspace(.92, 1.30, 7), 1.355, 1.375, 1.395, np.linspace(1.45, 2.30, 12), 2.40, 2.47, 2.50]; R = np.interp(zs, [.92, 1.02, 1.30, 1.355, 1.375, 1.395, 1.45, 1.75, 2.05, 2.30, 2.42, 2.50], [.205, .200, .150, .096, .088, .096, .150, .190, .165, .110, .070, .020]); A = np.arange(n) * math.tau / n; W = []
    for z, q in zip(zs, R):
        f = np.clip((2.45 - z) / .5, 0, 1); tw = ph + .35 * (z - 1.4) + .10 * math.sin(z * 7 + ph); k = 1 + f * (.30 * np.cos(ribs * (A - tw)) + .10 * np.cos(2 * ribs * (A - tw) + 1) + .06 * np.sin(3 * A + ph + z * 2)); hem = (.030 * np.cos(ribs * (A - tw)) + .02 * np.sin(5 * A + ph)) * (z < .95); W.append(np.c_[np.cos(A) * q * k, np.sin(A) * q * k, np.full(n, z) + hem])
    W = np.array(W); m = len(zs); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); p, q = i * n + j, i * n + (j + 1) % n; F = np.r_[np.c_[p, q, q + n], np.c_[p, q + n, p + n]]; sec = np.r_[j, j] // (n // ribs) % 2; whole = smooth(Part(W.reshape(-1, 3), F, a), 70); P = []
    for v, mat in ((0, a), (1, b)):
        s = sec == v; u, inv = np.unique(whole.F[s] if len(whole.F) == len(sec) else F[s], return_inverse=True); P.append(Part(whole.V[u], inv.reshape(-1, 3), mat, N=whole.N[u], bake=V))
    c = P[0]; q_ = (np.cross(c.V[c.F][:, 1] - c.V[c.F][:, 0], c.V[c.F][:, 2] - c.V[c.F][:, 0])[:, :2] * c.V[c.F].mean(1)[:, :2]).sum(); P = P if q_ > 0 else [p.flip() for p in P]
    P += [tube([(.096 * math.cos(t), .096 * math.sin(t), 1.375 + .004 * math.sin(3 * t)) for t in np.linspace(0, math.tau, 25)], .011, 6, a, caps=False, bake=V), tube([(.097, 0, 1.375), (.115, .02, 1.32), (.108, .03, 1.24)], .007, 5, a, bake=V), tube([(0, 0, 0), (0, 0, H)], .019, 10, 'pole_white', bake=V), sphere(.032, 10, 8, 'gold_dull', bake=V).move(0, 0, H + .015), lathe([(0, .055), (.05, .055), (.06, .05), (.24, .04), (.26, .03), (.26, 0)], 26, 'pole_white', bake=V)]
    return [p.rot('x', lean[0]).rot('y', lean[1]) for p in P[:-1]] + outward(P[-1:])


def gardentable():
    P = [lathe([(.022, .715), (.50, .715), (.515, .722), (.515, .735), (.50, .742), (.022, .742)], 36, 'iron_white', bake=V), lathe([(.500, .700), (.512, .700), (.512, .716), (.500, .716)], 36, 'iron_white', bake=V)]
    for k in range(4): a = k * PI / 2 + PI / 4; c, s = math.cos(a), math.sin(a); P.append(tube([(c * .30, s * .30, .715), (c * .20, s * .20, .52), (c * .24, s * .24, .24), (c * .40, s * .40, .012)], .012, 7, 'iron_white', bake=V))
    P.append(tube([(.22 * math.cos(t), .22 * math.sin(t), .40) for t in np.linspace(0, math.tau, 21)], .008, 5, 'iron_white', caps=False, bake=V)); return P
def gardenchair():
    """An iron one, with a bent back. It faces +y."""
    P = [box(-.21, -.20, .435, .21, .22, .452, 'iron_white', .006, bake=V)] + [tube([(-.205, -.20, .0), (-.205, -.205, .44), (-.20, -.255, .72), (-.13, -.28, .865), (0, -.285, .905), (.13, -.28, .865), (.20, -.255, .72), (.205, -.205, .44), (.205, -.20, .0)], .0105, 7, 'iron_white', bake=V)] + [tube([(s * .195, .21, .0), (s * .195, .21, .44)], .0105, 7, 'iron_white', bake=V) for s in (-1, 1)] + [tube([(x, -.212, .45), (x * 1.0, -.262, .74), (x * .86, -.281, .875 - abs(x) * .16)], .006, 5, 'iron_white', bake=V) for x in (-.12, -.06, 0, .06, .12)]
    P += [tube([(s * .205, -.215, .52), (s * .25, -.10, .655), (s * .25, .10, .655), (s * .215, .20, .60), (s * .195, .21, .44)], .0095, 7, 'iron_white', bake=V) for s in (-1, 1)]; return P


def lantern(drop=.45):
    """Six panes in iron, hung from a chain; its top at z = 0."""
    n = 6; a = np.arange(n) * math.tau / n + PI / 6; R0, R1, z0, z1 = .125, .175, -drop - .52, -drop - .12; at = lambda t, z: tuple([(R0 + (R1 - R0) * (z - z0) / (z1 - z0)) * math.cos(t), (R0 + (R1 - R0) * (z - z0) / (z1 - z0)) * math.sin(t), z]); P = [tube([at(t, z0), at(t, z1)], .0075, 5, 'iron', bake=V) for t in a]
    for z in (z0, z1): P += [tube([at(a[k], z), at(a[(k + 1) % n], z)], .009, 5, 'iron', bake=V) for k in range(n)]
    P += [lathe([(0, z1 + .15), (.03, z1 + .145), (.05, z1 + .11), (.11, z1 + .045), (.195, z1 + .012), (.195, z1)], 6, 'iron', a0=PI / 6, a1=PI / 6 + math.tau, angle=20, bake=V), lathe([(0, z0 - .005), (.10, z0 - .005), (.128, z0)], 6, 'iron', a0=PI / 6, a1=PI / 6 + math.tau, angle=20, bake=V), sphere(.018, 8, 6, 'iron', bake=V).move(0, 0, z0 - .025), tube([(0, 0, z1 + .15), (0, 0, 0)], .006, 5, 'iron', bake=V), lathe([(0, -.03), (.05, -.025), (.07, 0)], 14, 'iron', bake=V)]
    for k in range(n): t, u = a[k], a[(k + 1) % n]; q = quad(at(t, z0), at(u, z0), at(u, z1), at(t, z1), 'lantern_glass', bake=V); P.append(facing(flat(q), (math.cos((t + u) / 2 if k < n - 1 else t + PI / 6), math.sin((t + u) / 2 if k < n - 1 else t + PI / 6), 0)))
    for k in range(3): t = k * math.tau / 3; x, y = .035 * math.cos(t), .035 * math.sin(t); P += [tube([(x, y, z0), (x, y, z0 + .13)], .010, 7, 'candle', bake=V), sphere(.013, 7, 6, 'lantern_flame', bake=V).scale(1, 1, 2.0).move(x, y, z0 + .155)]
    outward(P, 'iron'); return P


def walkframe(w=.335, h=.43):
    """Gilt, a sheet of black behind glass, and a plate with nothing on it that can be read."""
    f = picture(w, h, 'gold', .052, 'glass_black', .030); f = f if isinstance(f, list) else [f]; return f + [box(-.048, .0, -h / 2 - .090, .048, .004, -h / 2 - .066, 'gold_dull', bake=V, skip='y'), flat(quad((.037, .0046, -h / 2 - .0825), (-.037, .0046, -h / 2 - .0825), (-.037, .0046, -h / 2 - .0735), (.037, .0046, -h / 2 - .0735), 'struck', bake=V))]


def sprig(seed=0, n=7, s=.030):
    """A few leaves of box."""
    r = np.random.default_rng(seed); W, F, N = [], [], []
    for k in range(n):
        a = r.uniform(0, math.tau); t = r.uniform(.15, 1.0); d = unit(np.array([math.cos(a) * t, math.sin(a) * t, 1.0 - .5 * t])); c = d * r.uniform(.2, 1.0) * s * 1.3; u = unit(np.cross(d, r.normal(0, 1, 3))); v = np.cross(d, u); L = s * r.uniform(.7, 1.1); q = [c - u * L * .28, c + d * L * .55 - v * L * .10, c + u * L * .28, c + d * L]; o = len(W); q = [c, c + d * L * .5 + u * L * .30, c + d * L, c + d * L * .5 - u * L * .30]; W += q; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]; N += [unit(d + [0, 0, .5] + v * .35)] * 4
    return [Part(np.array(W), F, 'leaf_box', N=np.array(N))]
def rose(seed=0, s=.034):
    r = np.random.default_rng(seed); P = []
    for k, (R, h, n) in enumerate(((1.0, .55, 5), (.72, .75, 5), (.42, .9, 4))):
        for i in range(n): a = i * math.tau / n + k * .6 + r.normal(0, .1); f = lambda u, v, a=a, R=R, h=h: ((np.cos(a + (u - .5) * 1.5) * R * (.25 + .75 * v ** .7)) * s, (np.sin(a + (u - .5) * 1.5) * R * (.25 + .75 * v ** .7)) * s, (h * v - .25 * (u - .5) ** 2 * 2) * s); g = grid(f, 3, 2, 'rose_white', uv=False); P.append(smooth(g, 70))
    return [join(P, 'rose_white')]
