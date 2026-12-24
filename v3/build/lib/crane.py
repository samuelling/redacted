"""The crane that holds the gold dome: five axles, standing on its outriggers, its boom drawn out to nineteen metres. Built here, since the one to be had was a toy when one stood beside it.
In metres on z = 0, the driver's cab towards +y. What hangs from it hangs over HOOK. Nothing that is lit by its corners may have them inside something else, so every piece ends where the next begins."""
import math
import numpy as np
from .mesh import Part, box, tube, sphere, polygon, flat, smooth, subdivide, unit, dense, rotm
from . import mesh
from .yard import ring, wheel, at, beam
V = 'vtx'
HOOK = (-5.1, 3.4)          # from the middle of the carrier
S0 = np.array([0.0, -1.0])          # where the upper part turns
PAINT, RED, DARK, STEEL, GREY = 'crane_paint', 'crane_red', 'plastic_black', 'steel_worn', 'counterweight'


def lathe(pr, seg, mat, **k):
    """Turned, and always the right way out, whichever end its profile was begun from."""
    p = mesh.lathe(pr, seg, mat, **k); T = p.V[p.F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return p.flip() if (g * (T.mean(1) - (p.V.min(0) + p.V.max(0)) / 2)).sum() < 0 else p
def inset(r, b):
    """A ring drawn in by b."""
    r = np.asarray(r, float); d = unit(np.roll(r, -1, 0) - r); n = np.c_[-d[:, 1], d[:, 0]]; m = np.roll(n, 1, 0); k = n + m; q = (k * k).sum(1, keepdims=True); return r + k * (2 * b / np.maximum(q, .35))
def ccw(r): r = np.asarray(r, float); return r if np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]) > 0 else r[::-1]
def puff(prof, x0, x1, b, mat, cell=.7, soft=33, ends=(1, 1)):
    """A side view (y, z) given its breadth from x0 to x1, the edges round its two sides rounded by b."""
    r = ccw(prof); n = len(r); d = unit(np.roll(r, -1, 0) - r); m = np.c_[d[:, 1], -d[:, 0]]; near = (m * np.roll(m, 1, 0)).sum(1) > math.cos(math.radians(soft)); av = unit(m + np.roll(m, 1, 0)); i_ = inset(r, b); X = np.linspace(x0 + b, x1 - b, max(1, int(math.ceil((x1 - x0) / cell))) + 1); VV, NN, FF = [], [], []
    def put(P, N, F): o = sum(len(v) for v in VV); VV.append(np.asarray(P, float)); NN.append(np.asarray(N, float)); FF.append(np.asarray(F) + o)
    for j in range(n):
        k = (j + 1) % n; na = av[j] if near[j] else m[j]; nb = av[k] if near[k] else m[j]; c = len(X)
        P = np.r_[np.c_[X, np.tile(r[j], (c, 1))], np.c_[X, np.tile(r[k], (c, 1))]]; N = np.r_[np.tile([0, *na], (c, 1)), np.tile([0, *nb], (c, 1))]; a = np.arange(c - 1); put(P, N, np.r_[np.c_[a, a + c, a + c + 1], np.c_[a, a + c + 1, a + 1]])
        for x, xe, s, on in ((x0 + b, x0, -1, ends[0]), (x1 - b, x1, 1, ends[1])):
            if on: P = [(x, *r[j]), (x, *r[k]), (xe, *i_[k]), (xe, *i_[j])]; put(P, [(0, *na), (0, *nb), (s, 0, 0), (s, 0, 0)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)])
    p = Part(np.concatenate(VV), np.concatenate(FF), mat, N=np.concatenate(NN), bake=V); T = p.V[p.F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = (g * p.N[p.F].sum(1)).sum(1) < 0; p.F[w] = p.F[w][:, ::-1]; out = [p]
    for xe, s, on in ((x0, -1, ends[0]), (x1, 1, ends[1])):
        if on: q = polygon([i_], 0, mat, True, bake=V); q.V = np.c_[np.full(n, xe), q.V[:, 0], q.V[:, 1]]; q.N = np.tile([s, 0.0, 0.0], (n, 1)); q.F = q.F if s > 0 else q.F[:, ::-1]; out.append(subdivide(q, .8))
    return out
def prism(rg, y0, y1, mat, cell=.9, caps=(1, 1), angle=34):
    """A section (x, z) drawn out along y."""
    r = ccw(rg); n = len(r); Y = np.linspace(y0, y1, max(1, int(math.ceil((y1 - y0) / cell))) + 1); c = len(Y); W = np.concatenate([np.c_[r[:, 0], np.full(n, y), r[:, 1]] for y in Y]); j = np.arange(n); k = (j + 1) % n; F = np.concatenate([np.r_[np.c_[j + o, j + o + n, k + o + n], np.c_[j + o, k + o + n, k + o]] for o in range(0, n * (c - 1), n)]); P = [smooth(Part(W, F, mat, bake=V), angle)]
    for y, s, on in ((y0, -1, caps[0]), (y1, 1, caps[1])):
        if on: q = polygon([r], 0, mat, True, bake=V); q.V = np.c_[q.V[:, 0], np.full(n, y), q.V[:, 1]]; q.N = np.tile([0.0, s, 0.0], (n, 1)); q.F = q.F[:, ::-1] if s > 0 else q.F; P.append(q)
    return P
def bx(x0, y0, z0, x1, y1, z1, mat, b=.012, cell=.8): return subdivide(box(min(x0, x1), y0, z0, max(x0, x1), y1, z1, mat, b, bake=V), cell)
def plate(pts, mat, off, d):
    """A flat pane through its corners (in order), looking the way of d and lifted by off."""
    p = np.asarray(pts, float); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); q = n @ np.array(d, float) < 0; p = (p[::-1] if q else p) + (-n if q else n) * off; F = [(0, i, i + 1) for i in range(1, len(p) - 1)]; return flat(Part(p, F, mat, bake=V))
def cyl(a, b, r, mat, n=16, caps=True): return tube([a, b], r, n, mat, caps=caps, bake=V)


# ------------------------------------------------------------------ the carrier
def carrier(far=False):
    P = []; z0 = .06; AX = (4.2, 2.55, -.35, -2.0, -3.65); OUT = (1.12, -5.25)
    for y in (AX if not far else ()):
        for s in (-1, 1): P += [q.move(s * 1.17, y, z0) for q in wheel(.68, .42, lugs=26, seg=30)] + [ring(.40, .016, 0, 20, STEEL, 4).rot('y', math.pi / 2).move(s * 1.385, y, z0 + .68)] + [lathe([(0, .035), (.012, .035), (.016, 0)], 6, STEEL, bake=V).rot('y', s * math.pi / 2).move(s * 1.362, y + .29 * math.cos(a), z0 + .68 + .29 * math.sin(a)) for a in np.arange(10) * math.tau / 10]
        P += [cyl((-.94, y, z0 + .68), (.94, y, z0 + .68), .11, DARK, 10)]
    if far: return [bx(-1.40, -6.05, 1.52, 1.40, 3.85, 1.60, PAINT)]
    # the frame, the deck, what is bolted under its edge
    P += [bx(-.45, y0, .90, .45, y1, 1.50, DARK) for y0, y1 in ((-5.02, .88), (1.36, 4.95))] + [bx(-1.40, -6.05, 1.52, 1.40, 3.85, 1.60, PAINT, .02), bx(-1.405, -6.02, 1.44, -1.36, 3.80, 1.515, PAINT, 0), bx(1.36, -6.02, 1.44, 1.405, 3.80, 1.515, PAINT, 0)]
    P += [bx(s * .92, y0, 1.603, s * 1.36, y1, 1.612, DARK, .003) for s in (-1, 1) for y0, y1 in ((-5.9, -4.3), (-4.1, -2.5), (.6, 2.1), (2.25, 3.7))]
    def locker(s, y0, y1, za=.78, zb=1.43, m=PAINT):
        x = s * 1.40; o = [bx(s * .94, y0, za, x, y1, zb, m, .025), bx(x + s * .002, y0 + .04, za + .05, x + s * .012, y1 - .04, zb - .05, m, .004), bx(x + s * .013, (y0 + y1) / 2 - .06, zb - .17, x + s * .024, (y0 + y1) / 2 + .06, zb - .12, DARK, .004)]; return o + [bx(x + s * .013, y, zb - .060, x + s * .022, y + .08, zb - .040, STEEL, .002) for y in (y0 + .10, y1 - .18)]
    for s in (-1, 1): P += locker(s, -4.86, -4.42, .86)
    P += locker(1, .40, .82) + [bx(-1.38, .40, .74, -.96, .82, .80, STEEL)] + [lathe([(0, 0), (.20, 0), (.215, .02), (.215, .40), (.20, .42), (0, .42)], 20, STEEL, bake=V).rot('x', -math.pi / 2).move(-1.17, .40, 1.03)] + [bx(-1.392, y, .81, -.948, y + .035, 1.262, DARK, .004) for y in (.47, .72)]
    # the engine behind the cab, with its grille and its pipe
    P += puff([(3.90, 1.62), (3.90, 2.14), (3.98, 2.24), (4.90, 2.24), (4.97, 2.16), (4.97, 1.62)], -1.24, 1.24, .05, PAINT) + [bx(-1.24, 3.88, 1.46, 1.24, 4.97, 1.60, DARK)]
    for s in (-1, 1): P += [bx(s * 1.243, 4.02, 1.70, s * 1.250, 4.86, 2.10, DARK, .002)] + [bx(s * 1.251, 4.05, z, s * 1.262, 4.83, z + .018, STEEL, .002) for z in np.arange(1.73, 2.08, .05)]
    P += [tube([(1.02, 4.45, 2.245), (1.02, 4.45, 3.05), (1.02, 4.36, 3.20), (1.02, 4.22, 3.24)], .062, 12, STEEL, bake=V), cyl((1.02, 4.45, 2.40), (1.02, 4.45, 2.92), .098, DARK, 14)] + [bx(-.9, y, 2.243, .72, y + .02, 2.262, DARK, .003) for y in np.arange(4.08, 4.84, .085)]
    # the driver's cab
    prof = [(5.04, 1.02), (5.04, 2.94), (5.10, 3.04), (5.22, 3.09), (6.46, 3.09), (6.60, 3.05), (6.69, 2.95), (6.94, 1.92), (6.99, 1.70), (6.99, .84), (6.90, .70), (6.72, .66), (5.86, .66), (5.72, .80), (5.68, 1.02)]; P += puff(prof, -1.27, 1.27, .055, PAINT)
    w0, w1 = np.array([6.94, 1.92]), np.array([6.69, 2.95]); g = lambda t: w0 + (w1 - w0) * t; a, b = g(.07), g(.95); e, f = g(.10), g(.92); P += [plate([(1.17, *a), (1.12, *b), (-1.12, *b), (-1.17, *a)], DARK, .004, (0, 1, 0)), plate([(1.12, *e), (1.075, *f), (-1.075, *f), (-1.12, *e)], 'pane', .008, (0, 1, 0))]
    nw = unit(np.array([w1[1] - w0[1], -(w1[0] - w0[0])])); tw = unit(w1 - w0)
    for x in (-.55, .35): c0 = g(.085) + nw * .022; c1 = c0 + tw * .52; P += [tube([(x, *c0), (x + .30, *c1)], .008, 5, DARK, bake=V), tube([(x + .13, *(c0 + tw * .24)), (x + .43, *(c0 + tw * .74))], .007, 4, DARK, bake=V)]
    P += [bx(-1.10, 6.62, 3.075, 1.10, 6.98, 3.10, DARK, .008)] + [beam((s * .9, 6.62, 3.08), (s * .9, 6.70, 2.96), .02, .02, DARK) for s in (-1, 1)]
    for s in (-1, 1):
        x = s * 1.272; d = (s, 0, 0)
        P += [plate([(x, 5.94, 2.02), (x, 6.76, 2.02), (x, 6.58, 2.90), (x, 5.94, 2.90)], DARK, .002, d), plate([(x, 5.99, 2.07), (x, 6.69, 2.07), (x, 6.53, 2.85), (x, 5.99, 2.85)], 'pane', .006, d), plate([(x, 5.24, 2.10), (x, 5.74, 2.10), (x, 5.74, 2.84), (x, 5.24, 2.84)], DARK, .002, d), plate([(x, 5.28, 2.14), (x, 5.70, 2.14), (x, 5.70, 2.80), (x, 5.28, 2.80)], 'pane', .006, d)]
        seam = [(5.86, 1.06), (5.86, 2.97), (6.62, 2.97), (6.84, 1.98), (6.84, 1.20), (6.62, .98), (5.90, .98)]
        P += [plate([(x, *u), (x, *v), (x, *(v + nn)), (x, *(u + nn))], DARK, .0035, d) for u, v in zip(np.array(seam), np.roll(np.array(seam), -1, 0)) for nn in [.012 * unit(np.array([-(v - u)[1], (v - u)[0]]))]]
        P += [bx(x + s * .004, 5.95, 1.72, x + s * .030, 6.13, 1.755, DARK, .006), bx(s * 1.02, 5.92, .40, s * 1.24, 6.40, .43, STEEL, .006)] + [cyl((s * 1.13, y, .435), (s * 1.13, y, .655), .014, STEEL, 6) for y in (5.98, 6.34)]
        P += [tube([(x + s * .002, 6.62, 2.80), (x + s * .24, 6.86, 2.86), (x + s * .24, 6.86, 2.10), (x + s * .004, 6.74, 2.02)], .013, 6, DARK, bake=V), bx(x + s * .13, 6.875, 2.18, x + s * .36, 6.93, 2.72, DARK, .02), plate([(x + s * .15, 6.873, 2.21), (x + s * .15, 6.873, 2.69), (x + s * .34, 6.873, 2.69), (x + s * .34, 6.873, 2.21)], 'chrome', .001, (0, -1, 0))]
        P += [bx(s * .74, 6.993, 1.00, s * 1.14, 7.012, 1.26, DARK, .006)] + [lathe([(0, .012), (.080, .012), (.092, 0)], 18, 'lamp_off', bake=V).rot('x', -math.pi / 2).move(s * u, 7.013, 1.13) for u in (.845, 1.035)] + [bx(s * 1.16, 6.993, 1.04, s * 1.205, 7.008, 1.22, 'lamp_amber', .004)]
    P += [bx(-.68, 6.993, .98, .68, 7.008, 1.62, DARK, .006)] + [bx(-.66, 7.009, z, .66, 7.022, z + .028, STEEL, .003) for z in np.arange(1.03, 1.60, .078)] + [bx(-1.29, 6.995, .60, 1.29, 7.15, .92, DARK, .03), plate([(.27, 7.152, .69), (.27, 7.152, .81), (-.27, 7.152, .81), (-.27, 7.152, .69)], 'strike', .002, (0, 1, 0)), plate([(.62, 6.99, 1.66), (.62, 6.965, 1.80), (-.62, 6.965, 1.80), (-.62, 6.99, 1.66)], 'strike', .004, (0, 1, 0))]
    P += [bx(-.55, 5.45, 3.093, .55, 6.15, 3.22, PAINT, .04)] + [lathe([(.085, 0), (.085, .03), (.070, .05), (.070, .14), (.05, .175), (0, .185)], 16, 'lamp_amber', bake=V).move(s * .95, 5.55, 3.092) for s in (-1, 1)]
    # the rest the boom lies in when it travels, a spare wheel, slings, a rail to hold on by
    P += [beam((s * .42, 3.35, 1.605), (s * .27, 3.35, 2.52), .10, .10, RED) for s in (-1, 1)] + [bx(-.46, 3.27, 2.525, .46, 3.43, 2.60, RED), bx(-.46, 3.27, 2.603, -.38, 3.43, 2.92, RED), bx(.38, 3.27, 2.603, .46, 3.43, 2.92, RED)]
    P += [q.move(0, 0, -.68).rot('y', math.pi / 2).move(-.62, -5.28, 1.60 + .225) for q in wheel(.60, .40, seg=26)] + [ring(.30, .035, 0, 26, 'rope', 6).move(.75, -5.2, 1.65), ring(.27, .035, 0, 26, 'rope', 6).move(.78, -5.22, 1.715), ring(.31, .03, 0, 26, 'rope', 6).move(.74, -5.17, 1.775)]
    P += [tube([(s * 1.33, y, 1.603), (s * 1.33, y, 2.45), (s * 1.33, y + .75, 2.45), (s * 1.33, y + .75, 1.603)], .016, 6, 'galv', bake=V) for s, y in ((-1, 2.6), (1, 2.6), (-1, -5.95))]
    # behind: lamps, a bar, a plate with nothing on it
    P += [bx(-1.32, -6.13, .98, 1.32, -6.055, 1.24, DARK, .01), bx(-1.25, -6.12, .62, 1.25, -6.06, .72, RED, .01)] + [beam((s * .8, -6.09, .725), (s * .8, -6.09, .975), .06, .05, DARK) for s in (-1, 1)] + [bx(s * u, -6.143, 1.05, s * (u + .16), -6.131, 1.17, m, .004) for s in (-1, 1) for u, m in ((1.12, 'stop_red'), (.94, 'stop_red'), (.76, 'lamp_amber'))] + [plate([(-.27, -6.132, 1.05), (.27, -6.132, 1.05), (.27, -6.132, 1.17), (-.27, -6.132, 1.17)], 'strike', .002, (0, -1, 0))] + [bx(s * .97, y, .52, s * 1.38, y + .015, 1.42, 'rubber', .003) for s in (-1, 1) for y in (-4.39, 1.62)]
    # the outriggers: a box in the frame, two that slide out of it, a leg, a foot, planks under the foot
    for y in OUT:
        P += [bx(-1.40, y - .21, .96, 1.40, y + .21, 1.42, PAINT, .015, .7)]
        for s in (-1, 1):
            P += [bx(s * 1.402, y - .24, .93, s * 1.47, y + .24, 1.45, RED, .008), bx(s * 1.472, y - .17, 1.02, s * 2.72, y + .17, 1.38, PAINT, .012, .65), bx(s * 2.722, y - .195, .995, s * 2.79, y + .195, 1.405, RED, .008), bx(s * 2.792, y - .135, 1.06, s * 3.54, y + .135, 1.35, PAINT, .010, .6)]
            X = s * 3.71; P += [bx(X - .165, y - .165, .68, X + .165, y + .165, 1.72, RED, .03, .5), cyl((X, y, 1.722), (X, y, 1.80), .10, STEEL, 14), cyl((X, y, .25), (X, y, .678), .085, 'chrome', 16), lathe([(0, .13), (.25, .13), (.30, .165), (.30, .20), (.16, .215), (.14, .25), (0, .25)], 24, STEEL, bake=V).move(X, y, 0)]
            for k in range(3):          # stripes, so that nobody walks into it
                z = .86 + .28 * k; P += [plate([(X + s * .166, y - s * .13, z), (X + s * .166, y + s * .13, z + .10), (X + s * .166, y + s * .13, z + .20), (X + s * .166, y - s * .13, z + .10)], DARK, .002, (s, 0, 0)), plate([(X + .13, y + .166, z), (X - .13, y + .166, z + .10), (X - .13, y + .166, z + .20), (X + .13, y + .166, z + .10)], DARK, .002, (0, 1, 0)), plate([(X - .13, y - .166, z), (X + .13, y - .166, z + .10), (X + .13, y - .166, z + .20), (X - .13, y - .166, z + .10)], DARK, .002, (0, -1, 0))]
            P += [bx(X - .56, y - .55 + .37 * k, .064, X + .56, y - .20 + .37 * k, .128, 'timber', .008) for k in range(3)] + [bx(X - .55 + .37 * k, y - .57, -.02, X - .20 + .37 * k, y + .57, .062, 'timber', .008) for k in range(3)]
            P += [tube([(s * 1.50, y + .10, 1.40), (s * 1.9, y + .13, 1.47), (s * 2.6, y + .13, 1.45), (s * 3.2, y + .11, 1.40), (X - s * .10, y + .10, 1.735)], .014, 5, 'rubber', bake=V)]
    return P


# ------------------------------------------------------------------ what turns on it
def section(W, H):
    """The boom cut across: flat above, a trough below."""
    w, h, c = W / 2, H / 2, .10 * W; t = np.linspace(0, math.pi, 13)[1:-1]; return np.array([(w - c, h), (-w + c, h), (-w, h - c), (-w, -.10 * H)] + [(-w * math.cos(a), -.10 * H - .40 * H * math.sin(a) ** .85) for a in t] + [(w, -.10 * H), (w, h - c)])
ALPHA = math.radians(68); PIV = np.array([0.0, -1.28, 3.12]); E = np.array([0, math.cos(ALPHA), math.sin(ALPHA)]); NN = np.array([0, -math.sin(ALPHA), math.cos(ALPHA)]); REACH = float(np.hypot(*(np.array(HOOK) - S0)))
LEN = (REACH - PIV[1] - .30 - .10 * math.sin(ALPHA)) / math.cos(ALPHA)          # so that the rope comes down over the hook
def on(s, n=0.0, x=0.0): return PIV + E * s + NN * n + np.array([x, 0, 0])
def tilt(P): return [p.rot('x', ALPHA).move(*PIV) for p in P]


def boom(far=False, foot_=7.17):
    c = 2.4 if far else .85; P = []; k = LEN - .72; cut = np.r_[-.35, np.array([7.2, 11.2, 14.5, 17.2]) / 19.6 * k, k]; dim = [(.80, 1.04), (.69, .91), (.59, .79), (.50, .68), (.42, .58)]; lift = 0.0
    for i, ((W, H), a, b) in enumerate(zip(dim, cut, cut[1:])):
        up = lambda r: r + [0, (1.04 - H) / 2 * .55]          # they lie a little high in one another
        P += prism(up(section(W, H)), a + (.002 if i else 0), b - .20, PAINT, c, caps=(i == 0, 0)) + prism(up(section(W + .07, H + .07)), b - .198, b, RED if i < 4 else STEEL, 1, caps=(1, 1))
        if not far and i < 4: P += [bx(-.10, b - .17, up(np.array([[0, H / 2 + .037]]))[0, 1], .10, b - .03, up(np.array([[0, H / 2 + .17]]))[0, 1], STEEL, .01)]
    # the name of whoever made it
    if not far:
        for s in (-1, 1): x = s * .402; q = [(x, 2.3, -.06), (x, 6.0, -.06), (x, 6.0, .30), (x, 2.3, .30)]; P += [plate(q, 'strike', .003, (s, 0, 0))]
        P += [lathe([(.40, 0), (.40, .02), (.30, .03), (.30, .11), (.40, .12), (.40, .14)], 28, DARK, bake=V).rot('y', -math.pi / 2).move(-.403, .55, .10), lathe([(0, .145), (.10, .145), (.12, .10)], 16, STEEL, bake=V).rot('y', -math.pi / 2).move(-.403, .55, .10)] + [tube(dense([(-.50, .86, .25), (-.455, 2.0, .42), (-.455, cut[1] - .3, .42), (-.40, cut[1] + .4, .40), (-.40, cut[2] - .3, .40), (-.35, cut[2] + .4, .37), (-.35, cut[3] - .3, .37), (-.30, cut[3] + .4, .34), (-.30, cut[4] - .3, .34), (-.26, cut[5] - .1, .30)], 1.2), .013, 5, 'rubber', bake=V)]
        P += [bx(-.33, 5.05, -.71, -.22, 5.35, -.545, RED, .01), bx(.22, 5.05, -.71, .33, 5.35, -.545, RED, .01)]
    # its head: cheeks, the wheels the rope runs over, a lamp for whoever is flying
    L = LEN; ck = [(k + .003, -.20), (k + .003, .34), (L - .20, .62), (L - .02, .60), (L + .22, .06), (L + .24, -.12), (L + .10, -.40), (L - .20, -.40)]
    for x0, x1 in ((-.25, -.215), (.215, .25)): P += puff(ck, x0, x1, .008, STEEL)
    shv = lambda r, w=.05: lathe([(.05, -w / 2), (r * .35, -w / 2), (r * .80, -w * .25), (r, -w / 2), (r - .035, 0), (r, w / 2), (r * .80, w * .25), (r * .35, w / 2), (.05, w / 2)], 28 if not far else 12, STEEL, bake=V).rot('y', math.pi / 2)
    P += [shv(.30).move(x, L, -.10) for x in ((-.14, -.05, .05, .14) if not far else (0,))] + [shv(.20).move(0, L - .16, .42)] + [cyl((-.30, L, -.10), (.30, L, -.10), .045, 'chrome', 12), cyl((-.29, L - .16, .42), (.29, L - .16, .42), .035, 'chrome', 10)]
    P = tilt(P); top = on(L - .02, .62); p = on(6.3, -.55); d = unit(np.array([0, REACH, 4.4]) - p)
    if not far: P += [cyl(p, p - NN * .07, .02, STEEL, 8), cyl(p - NN * .18 - d * .10, p - NN * .18 + d * .07, .10, DARK, 18), cyl(p - NN * .18 + d * .072, p - NN * .18 + d * .084, .088, 'lamp_on', 18)]          # a floodlight under it, turned on what it holds
    P += [cyl(top + [0, 0, .01], top + [0, 0, .34], .014, STEEL, 6), lathe([(.045, 0), (.055, .02), (.055, .09), (.035, .125), (0, .135)], 14, 'beacon', bake=V).move(*(top + [0, 0, .34]))]
    if not far: P += [tube([top + [.12, -.05, .0], top + [.12, -.05, .28]], .008, 5, STEEL, bake=V)] + [sphere(.030, 8, 6, DARK, bake=V).move(*(top + [.12 + .08 * math.cos(a), -.05 + .08 * math.sin(a), .28])) for a in (0, 2.09, 4.19)]
    # the ram that lifts it
    A, B = np.array([0, .84, 2.26]), on(5.2, -.64); d = unit(B - A); Lr = np.linalg.norm(B - A); P += [cyl(A + d * .16, A + d * Lr * .56, .185, PAINT, 22), cyl(A + d * (Lr * .56 + .002), A + d * (Lr * .56 + .11), .215, STEEL, 22), cyl(A + d * (Lr * .56 + .113), B - d * .10, .125, 'chrome', 20)] + [cyl((-.30, *p[1:]), (.30, *p[1:]), .085, STEEL, 14) for p in (A, B)]
    # the ropes: up its back, over the head, four falls to the block
    r = .011; g = [on(s, h) for s, h in zip(cut[1:5] - .1, (.68, .64, .59, .55))]; w0 = np.array([0, -2.10, 2.79]); P += [tube(np.array([w0, *g, on(L - .16, .42) + NN * .20, on(L - .16, .42) + unit(NN + E) * .20, on(L, -.10) + E * .30]), r, 5, STEEL, caps=False, bake=V)]
    foot = np.array([0, REACH, foot_]); y = float(on(L, -.10)[1]) + .30; P += [tube(dense([(x, y, on(L, -.10)[2]), (x * .8, y, foot[2])], 2.5), r, 5, STEEL, caps=False, bake=V) for x in (-.14, -.05, .05, .14)]
    return P


def block():
    """The block over the hook, two wheels in it, striped, a hook with its tongue."""
    y = REACH; P = [bx(x0, y - .22, 6.78, x1, y + .22, 7.36, RED, .02) for x0, x1 in ((-.17, -.135), (.135, .17))]; P += [lathe([(.05, -.03), (.09, -.03), (.17, -.012), (.21, -.03), (.18, 0), (.21, .03), (.17, .012), (.09, .03), (.05, .03)], 22, STEEL, bake=V).rot('y', math.pi / 2).move(x, y, 7.12) for x in (-.07, .07)] + [cyl((-.19, y, 7.12), (.19, y, 7.12), .04, 'chrome', 12), bx(-.13, y - .16, 6.70, .13, y + .16, 6.775, STEEL, .015), cyl((0, y, 6.60), (0, y, 6.698), .055, STEEL, 14)]
    for s in (-1, 1):
        x = s * .171
        for k in range(3): z = 6.83 + .17 * k; q = [(x, y - .19, z), (x, y + .19, z + .10), (x, y + .19, z + .18), (x, y - .19, z + .08)]; P.append(plate(q, DARK, .002, (s, 0, 0)))
    t = np.linspace(.5 * math.pi, -1.05 * math.pi, 17); P += [tube(np.c_[np.zeros(17), y + .115 * np.cos(t), 6.485 + .115 * np.sin(t)], np.r_[np.linspace(.040, .046, 9), np.linspace(.044, .012, 8)], 10, STEEL, bake=V)]
    return P


def upper(far=False, foot=7.17):
    P = []
    if not far:
        P += [lathe([(.60, 1.615), (.82, 1.615), (.82, 1.70), (.74, 1.72), (.74, 1.86), (.60, 1.86)], 44, STEEL, bake=V)] + [lathe([(0, .022), (.013, .022), (.016, 0)], 6, STEEL, bake=V).move(.78 * math.cos(a), .78 * math.sin(a), 1.71) for a in np.arange(28) * math.tau / 28]
        P += [bx(-.95, -2.45, 1.862, .95, 1.36, 1.98, PAINT, .02)]
        ck = [(-1.62, 1.983), (1.25, 1.983), (1.25, 2.40), (1.06, 2.52), (.62, 2.52), (-.55, 2.98), (-.92, 3.42), (-1.08, 3.50), (-1.46, 3.50), (-1.62, 3.38)]
        for x0, x1 in ((-.555, -.50), (.50, .555)): P += puff(ck, x0, x1, .010, PAINT)
        P += [cyl((s * .557, PIV[1], PIV[2]), (s * .62, PIV[1], PIV[2]), .15, STEEL, 20) for s in (-1, 1)] + [cyl((s * .62, PIV[1], PIV[2]), (s * .645, PIV[1], PIV[2]), .09, 'chrome', 14) for s in (-1, 1)]
        # two drums of rope behind it
        for y, z in ((-1.98, 2.40),): P += [lathe([(.05, -.44), (.40, -.44), (.40, -.40), (.265, -.40)] + [(.265 + .016 * (k % 2), -.40 + .80 * k / 22) for k in range(23)] + [(.265, .40), (.40, .40), (.40, .44), (.05, .44)], 26, STEEL, bake=V).rot('y', math.pi / 2).move(0, y, z), cyl((-.60, y, z), (-.442, y, z), .11, DARK, 14), cyl((.442, y, z), (.60, y, z), .11, DARK, 14)] + [bx(s * .61, y - .22, 1.983, s * .67, y + .22, z + .20, PAINT, .01) for s in (-1, 1)]
        # the engine house on the right, its louvres, doors, pipe and rail
        prof = [(-2.40, 1.99), (-2.40, 2.86), (-2.33, 2.96), (-2.20, 3.00), (.72, 3.00), (.86, 2.95), (.92, 2.82), (.92, 1.99)]; P += puff(prof, .72, 1.46, .05, PAINT); x = 1.462
        P += [bx(x, a + .02, 2.08, x + .010, b - .02, 2.90, PAINT, .004) for a, b in ((-2.32, -1.55), (-1.55, -.75), (-.75, .05), (.05, .84))] + [bx(x + .011, a + .10, z, x + .024, b - .10, z + .020, DARK, .002) for a, b in ((-2.32, -1.55), (-1.55, -.75)) for z in np.arange(2.20, 2.80, .052)] + [bx(x + .011, y - .05, 2.40, x + .025, y + .05, 2.46, DARK, .005) for y in (-.62, .18)] + [plate([(x + .012, -.45, 2.56), (x + .012, .60, 2.56), (x + .012, .60, 2.76), (x + .012, -.45, 2.76)], 'strike', .001, (1, 0, 0))]
        P += [tube([(1.10, -1.95, 3.003), (1.10, -1.95, 3.52), (1.10, -2.04, 3.62)], .05, 12, STEEL, bake=V)] + [tube(dense([(1.40, -2.2, 3.003), (1.40, -2.2, 3.52), (1.40, .70, 3.52), (1.40, .70, 3.003)], 1.0), .015, 6, 'galv', bake=V)] + [cyl((1.40, y, 3.003), (1.40, y, 3.50), .013, 'galv', 6) for y in (-1.25, -.28)]
        # the cab of the man who holds it up there
        prof = [(-.42, 1.78), (-.42, 3.52), (-.34, 3.62), (.96, 3.62), (1.08, 3.57), (1.16, 3.46), (1.44, 2.42), (1.44, 2.20), (1.20, 1.78)]; P += puff(prof, -1.50, -.70, .045, PAINT, soft=20); w0, w1 = np.array([1.44, 2.42]), np.array([1.16, 3.46]); a, b, e, f = (w0 + (w1 - w0) * t for t in (.03, .97, .06, .94))
        P += [plate([(-.75, *a), (-.75, *b), (-1.45, *b), (-1.45, *a)], DARK, .003, (0, 1, 0)), plate([(-.785, *e), (-.785, *f), (-1.415, *f), (-1.415, *e)], 'pane', .007, (0, 1, 0)), plate([(-1.42, .10, 3.622), (-.78, .10, 3.622), (-.78, .90, 3.622), (-1.42, .90, 3.622)], 'pane', .004, (0, 0, 1))]
        for x, s in ((-1.502, -1), (-.698, 1)):
            P += [plate([(x, -.30, 2.42), (x, 1.32, 2.42), (x, 1.06, 3.50), (x, -.30, 3.50)], DARK, .002, (s, 0, 0))] + [plate([(x, y0, 2.46), (x, y1, 2.46), (x, y2, 3.46), (x, y0, 3.46)], 'pane', .006, (s, 0, 0)) for y0, y1, y2 in ((-.26, .40, .40), (.45, 1.27, 1.03))]
        P += [bx(-1.516, -.30, 2.18, -1.503, .42, 2.22, DARK, .003), bx(-1.530, .30, 2.30, -1.503, .40, 2.335, DARK, .005), tube([(-1.52, .52, 1.95), (-1.60, .52, 1.95), (-1.60, .52, 2.75), (-1.52, .52, 2.75)], .012, 6, 'galv', bake=V), bx(-1.72, -.36, 1.74, -1.51, 1.10, 1.772, STEEL, .006)] + [lathe([(0, .02), (.07, .02), (.085, 0), (.075, -.07), (0, -.085)], 16, 'lamp_on' if s < 0 else 'lamp_off', bake=V).rot('x', -math.pi / 2 + .25).move(x, 1.24, 3.66) for x, s in ((-.86, 1), (-1.34, -1))]
        # what keeps it from falling over
        z = 1.99
        for k, (w, d) in enumerate(((1.44, .98), (1.44, .98), (1.44, .98), (1.30, .90))): P += puff([(-2.50 - d, z), (-2.50 - d, z + .285), (-2.50, z + .285), (-2.50, z)], -w, w, .035, GREY, .7) + [bx(s * (w - .30), -2.50 - d * .55, z + .287, s * (w - .38), -2.50 - d * .45, z + .297, STEEL, .002) for s in (-1, 1) if k == 3]; z += .300
        P += [bx(-.80, -3.42, 1.862, .80, -2.47, 1.985, PAINT, .02)] + [cyl((s * .70, -2.98, z), (s * .70, -2.98, z + .10), .05, STEEL, 12) for s in (-1, 1)] + [ring(.075, .018, 0, 16, STEEL, 6).rot('x', math.pi / 2).move(s * .70, -2.98, z + .175) for s in (-1, 1)]
        for s in (-1, 1): P += [plate([(s * (.66 + .19 * k), -3.482, 2.00), (s * (.75 + .19 * k), -3.482, 2.00), (s * (.86 + .19 * k), -3.482, 2.25), (s * (.77 + .19 * k), -3.482, 2.25)], RED, .001, (0, -1, 0)) for k in range(3)] + [bx(s * 1.10, -3.494, 2.36, s * 1.30, -3.483, 2.48, 'stop_red', .004)]
        P += [plate([(-.62, -3.482, 2.64), (.62, -3.482, 2.64), (.62, -3.482, 2.84), (-.62, -3.482, 2.84)], 'strike', .002, (0, -1, 0))]
    else: P += [bx(.72, -2.4, 1.99, 1.46, .92, 3.0, PAINT, .05), bx(-1.5, -.42, 1.78, -.70, 1.3, 3.62, PAINT, .05), bx(-1.44, -3.48, 1.99, 1.44, -2.5, 3.18, 'hub', .03)]
    P += boom(far, foot) + (block() if not far else [bx(-.17, REACH - .22, foot - .39, .17, REACH + .22, foot + .19, RED, .02)])
    a = math.atan2(HOOK[1] - S0[1], HOOK[0] - S0[0]) - math.pi / 2; return [p.rot('z', a).move(S0[0], S0[1], 0) for p in P]


FAR = {DARK: 'rubber', 'chrome': 'galv', 'strike': 'rubber', 'timber': 'rubber', GREY: 'hub', 'rope': 'rubber', 'stop_red': 'lamp_red', 'lamp_amber': 'lamp_red', 'lamp_on': 'lamp_off'}
def mobile(far=False, foot=7.17):
    """foot: how high the rope ends."""
    P = carrier(far) + upper(far, foot)
    if far:
        for p in P: p.mat = FAR.get(p.mat, p.mat)
    return P
def lamp_at():
    """Where a floodlight sits under the boom, and which way it looks (at the dome), in the carrier's measure."""
    p = on(6.3, -.73); a = math.atan2(HOOK[1] - S0[1], HOOK[0] - S0[0]) - math.pi / 2; R = rotm('z', a); q = R @ p + [*S0, 0]; return q, unit(np.array([*HOOK, 4.4]) - q)
