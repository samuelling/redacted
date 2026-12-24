"""The large things in the files that no model was to be had of, built here from what the files say of them: the landing craft, the fast boat on its
trailer, the side-by-sides, the generators, the tank, containers, palms as they came off the barge, the pool, the sundial, the gold dome, the
twisted hangar. All in metres, standing on z = 0, the nose towards +y. The line of the files each follows is in build/files/things.json."""
import math
import numpy as np
from .mesh import outward, Part, box, tube, lathe, sphere, grid, polygon, extrude, sweep, quad, flat, smooth, join, weld, subdivide, unit, dense
V = 'vtx'


def ring(r, a, z=0, n=28, mat='steel', seg=8, **k): t = np.arange(n) * math.tau / n; return tube(np.c_[r * np.cos(t), r * np.sin(t), np.full(n, z)], a, seg, mat, caps=False, closed=True, bake=V, **k)
def wheel(r, w, tyre='rubber', hub='hub', lugs=0, seg=26):
    """Stands on its tread at z = 0, turns about the x axis."""
    p = np.array([(.50, -.5), (.58, -.52), (.86, -.50), (.97, -.38), (1.0, -.22), (1.0, .22), (.97, .38), (.86, .50), (.58, .52), (.50, .5)]) * [r, w]; h = np.array([(0, .16), (.14, .20), (.18, .30), (.44, .34), (.52, .46), (.56, .46)]) * [r, w]; P = [lathe(p, seg, tyre, angle=50, bake=V), lathe(h, 18, hub, bake=V).flip(), lathe(np.c_[h[::-1, 0], -h[::-1, 1]], 18, hub, bake=V).flip()]
    if lugs: P += [box(-.02 * r / .3, r * .97, -w * .46 if k % 2 else 0, .02 * r / .3, r * 1.045, 0 if k % 2 else w * .46, tyre, bake=V).rot('z', k * math.tau / lugs) for k in range(lugs)]
    return [q.rot('y', math.pi / 2).move(0, 0, r) for q in P]
def at(parts, x=0, y=0, z=0, a=0): return [p.rot('z', a).move(x, y, z) if a else p.move(x, y, z) for p in parts]
def strip(a, b, w, t, mat): return beam(a, b, w, t, mat)
def beam(a, b, w, h, mat='steel', up=(0, 0, 1)):
    """A square bar from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; u = np.array(up, float); u = u if abs(d @ u) < .95 else np.array([1.0, 0, 0]); s = unit(np.cross(d, u)); u = np.cross(s, d); q = box(-w / 2, 0, -h / 2, w / 2, L, h / 2, mat, bake=V); M = np.stack([s, d, u], 1); q.V = q.V @ M.T + a; q.N = q.N @ M.T; return q
def ibeam(a, b, h=.40, w=.30, tf=.022, tw=.014, mat='steel_primer', up=(0, 0, 1), cell=1.6):
    """A rolled steel section from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; u = np.array(up, float); u = u if abs(d @ u) < .95 else np.array([0.0, 1.0, 0]); s = unit(np.cross(d, u)); u = np.cross(s, d); x, y = w / 2, h / 2; c = [(-x, -y), (x, -y), (x, -y + tf), (tw / 2, -y + tf), (tw / 2, y - tf), (x, y - tf), (x, y), (-x, y), (-x, y - tf), (-tw / 2, y - tf), (-tw / 2, -y + tf), (-x, -y + tf)]
    n = max(1, int(math.ceil(L / cell))); P = []; m = len(c)
    for i in range(m):
        p, q = np.array(c[i]), np.array(c[(i + 1) % m]); t = np.linspace(0, L, n + 1); A = a + np.outer(t, d); P.append(Part(np.r_[A + p[0] * s + p[1] * u, A + q[0] * s + q[1] * u], np.concatenate([[(k, n + 1 + k, n + 2 + k), (k, n + 2 + k, k + 1)] for k in range(n)]), mat, N=np.tile(unit((q[1] - p[1]) * s - (q[0] - p[0]) * u), (2 * n + 2, 1)), bake=V))
    for e, o in ((a, -1), (b, 1)):
        for r in (((-x, -y), (x, -y), (x, -y + tf), (-x, -y + tf)), ((-x, y - tf), (x, y - tf), (x, y), (-x, y)), ((-tw / 2, -y), (tw / 2, -y), (tw / 2, y), (-tw / 2, y))): q = quad(*[e + p[0] * s + p[1] * u for p in (r if o < 0 else r[::-1])], mat, bake=V); P.append(flat(q))
    J = join(P, mat); J.bake = V; f = J.V[J.F]; g = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); bad = (g * J.N[J.F[:, 0]]).sum(1) < 0; J.F[bad] = J.F[bad][:, ::-1]; return J


# ---- the barge: an army landing craft, LCM-8 of 1968, all welded aluminium, 73.6 x 21 ft
def barge(ramp=-.21):
    W, IN, B, S, D, G = 3.2, 2.21, 11.2, -11.2, .85, 2.75; H = 'alu_raw'; P = []
    side = [(IN, B), (2.66, B - .03), (2.98, B - .42), (W, B - 1.5), (W, 6), (W, 2), (W, -2), (W, -6), (W, S + .35), (W - .30, S), (1.4, S), (0, S)]; out = np.array(side + [(-x, y) for x, y in side[::-1][1:]]); c = np.array([0, 0]); L = [(0, .62, 1.9), (.30, .20, 1.15), (.72, 0, .55), (1.5, 0, .2), (2.2, 0, .05), (G, 0, 0)]
    def lev(z, inset, rake): q = out.copy(); q[:, 0] *= (W - inset) / W; q[:, 1] = np.where(q[:, 1] > B - 2.2, q[:, 1] - rake * (q[:, 1] - B + 2.2) / 2.2, q[:, 1] + (inset if False else 0) * 1.0); q[:, 1] = np.maximum(q[:, 1], S + inset * .8); return np.c_[q, np.full(len(q), z)]
    R = [lev(*l) for l in L]; n = len(out); Vx = np.concatenate(R); F = [f for j in range(len(L) - 1) for i in range(n - 1) for f in ((j * n + i, j * n + n + i, j * n + n + i + 1), (j * n + i, j * n + n + i + 1, j * n + i + 1))]; hull = Part(Vx, np.array(F), H, bake=V); hull = subdivide(hull, 1.2); hull = smooth(hull, 28); cen = hull.V[hull.F].mean(1); fn = np.cross(hull.V[hull.F][:, 1] - hull.V[hull.F][:, 0], hull.V[hull.F][:, 2] - hull.V[hull.F][:, 0]); P.append(hull if (fn[:, :2] * cen[:, :2]).sum() > 0 else hull.flip())
    for s in (-1, 1):
        P += [box(*sorted((s * W, s * (W + .045))), y - .03, .75, *(), mat=H) if False else box(min(s * W, s * (W + .045)), y - .025, .78, max(s * W, s * (W + .045)), y + .025, G - .30, H, bake=V) for y in np.arange(-10.4, 9.4, .82)]          # the ribs outside
        P += [box(min(s * (W - .02), s * (W + .10)), S + .4, z, max(s * (W - .02), s * (W + .10)), 9.6, z + .11, H, .03, bake=V) for z in (G - .30, .72)]
        P += [box(min(s * IN, s * (IN - .05)), y - .03, D, max(s * IN, s * (IN - .05)), y + .03, G - .06, H, bake=V) for y in np.arange(-1.9, 11.1, .82)]
        P += [grid(lambda u, v, s=s: (np.full_like(u, s * IN), (-2.5 + 13.7 * u) if s < 0 else (11.2 - 13.7 * u), D + (G - D) * v), 14, 3, H, uv=False, bake=V)]
        P += [grid(lambda u, v, s=s: ((s * IN + s * (W - IN) * (u if s > 0 else 1 - u)), S + .3 + (B - .55 - S) * v, G + 0 * u), 2, 18, H, uv=False, bake=V)]          # the side decks
        P += [flat(quad(*((s * IN, B, D - .55), (s * 2.66, B - .03, D - .55), (s * 2.66, B - .03, G), (s * IN, B, G))[::1 if s < 0 else -1], H, bake=V))]
        P += [tube([(s * (W - .12), y, G), (s * (W - .12), y, G + .95)], .019, 6, H, bake=V) for y in np.arange(-10.6, -2.2, 1.35)] + [tube([(s * (W - .12), -10.6, G + h), (s * (W - .12), -2.65, G + h)], .015, 5, H, bake=V) for h in (.5, .95)]
        for y in (-8.6, -4.4, -.6, 3.2, 7.0): t = [ring(.36, .125, 0, 20, 'rubber', 8).rot('y', math.pi / 2).move(s * (W + .15), y, 1.45), tube([(s * (W + .05), y, G), (s * (W + .12), y, 1.80)], .012, 4, 'rope', bake=V)]; P += t
        P += [box(s * 2.7 - .05, y - .16, G, s * 2.7 + .05, y + .16, G + .05, H, .015, bake=V) for y in (-9.8, 1.0, 9.2)] + [tube([(s * 2.7, y - .2, G + .12), (s * 2.7, y + .2, G + .12)], .03, 7, H, bake=V) for y in (-9.8, 1.0, 9.2)] + [tube([(s * 2.7, y, G), (s * 2.7, y, G + .12)], .035, 7, H, bake=V) for y in (-9.8, 1.0, 9.2)]
    P += [grid(lambda u, v: (-IN + 2 * IN * u, -2.5 + 13.7 * v, D + 0 * u), 6, 18, 'alu_deck', uv=False, bake=V)] + [box(x - .02, -2.4, D, x + .02, 11.1, D + .022, 'alu_deck', bake=V) for x in np.arange(-1.9, 2.0, .42)]
    P += [flat(quad((IN, -2.5, D), (-IN, -2.5, D), (-IN, -2.5, G), (IN, -2.5, G), H, bake=V)).move(0, 0, 0), grid(lambda u, v: (-IN + 2 * IN * u, S + .05 + 8.65 * v, G + 0 * u), 5, 9, H, uv=False, bake=V), box(-.42, -2.50, D + .1, .42, -2.44, D + 1.75, H, .02, bake=V), tube([(.30, -2.40, D + .9), (.30, -2.40, D + 1.1)], .015, 5, 'steel', bake=V)]
    P += [box(x0, y0, G, x1, y1, G + h, H, .03, bake=V) for x0, y0, x1, y1, h in ((-1.55, -10.3, -.15, -7.6, .30), (.15, -10.3, 1.55, -7.6, .30))] + [tube([(s * 1.9, -7.3, G), (s * 1.9, -7.3, G + 1.7), (s * 1.9, -7.55, G + 1.9)], .075, 9, 'steel_worn', bake=V) for s in (-1, 1)]
    # the wheelhouse
    x, y0, y1, z0, z1 = 1.28, -6.9, -4.3, G, G + 2.2; P += [box(-x, y0, z0, x, y1, z0 + 1.05, H, .02, skip='z', bake=V), box(-x - .14, y0 - .14, z1, x + .14, y1 + .22, z1 + .08, H, .03, bake=V)] + [box(a - .045, b - .045, z0 + 1.05, a + .045, b + .045, z1, H, bake=V) for a in (-x + .045, 0, x - .045) for b in (y0 + .045, y1 - .045)] + [box(a - .045, (y0 + y1) / 2 - .045, z0 + 1.05, a + .045, (y0 + y1) / 2 + .045, z1, H, bake=V) for a in (-x + .045, x - .045)]
    P += [box(-x + .02, y0 + .03, z0 + 1.05, x - .02, y1 - .03, z1, 'pane', bake=V)]; P += [tube([(0, -5.9, z1 + .08), (0, -5.9, z1 + 2.3)], [.035, .02], 7, H, bake=V), tube([(-.55, -5.9, z1 + 1.5), (.55, -5.9, z1 + 1.5)], .016, 5, H, bake=V), lathe([(0, 0), (.15, 0), (.17, .05), (.17, .24), (.15, .28), (0, .28)], 16, H, bake=V).rot('x', -math.pi / 2).move(.75, -4.7, z1 + .34), tube([(.75, -4.56, z1 + .08), (.75, -4.56, z1 + .2)], .03, 6, H, bake=V), lathe([(0, .285), (.145, .285)], 16, 'lamp_off', bake=V).rot('x', -math.pi / 2).move(.75, -4.7, z1 + .34)]
    P += [ring(.30, .055, 0, 22, 'ring_white', 8).rot('x', math.pi / 2).move(-.0, y0 - .06, z0 + .55)]
    # the ramp, down; the gate has cracked away on one side, so it lies a little crooked
    L = 4.05; r = [box(-2.12, 0, -.15, 2.12, L, 0, 'alu_deck', .02, bake=V)] + [box(-2.05, y, 0, 2.05, y + .045, .035, H, bake=V) for y in np.arange(.25, L - .1, .27)] + [box(s * 2.10 - .06, .1, 0, s * 2.10 + .06, L - .15, .16, H, bake=V) for s in (-1, 1)]; [q.rot('y', .022).rot('x', ramp).move(0, B + .03, D - .01) for q in r]; P += r
    for s in (-1, 1): P += [tube([(s * 2.42, B - 1.2, G + .05), (s * 2.16, B + 2.2, D - .30)], .011, 5, 'steel', bake=V), tube([(s * 2.44, B - .25, G - .1), (s * 2.30, B + .95, D + .15)], [.055, .035], 8, 'chrome', bake=V)]
    from . import big
    P = big.struck(P, 8.75, 1.92, 1.6, .34, x=7.0, n=(56, 1)); P = big.struck(P, -5.62, 3.42, 1.9, .24, x=7.0, n=(2, 1))
    return P + big.decal(P, 'strike', (0, -16, 2.05), (0, 1, 0), 2.7, .42, (4, 1), lift=.012) + big.decal(P, 'strike', (0, -16, 1.48), (0, 1, 0), 1.7, .24, (4, 1), lift=.012)


# ---- the fast boat: 39 ft, centre console, three outboards; "Midnight Express - trailer on site, Midnight Express resting in it"
def outboard(cowl='engine_black'):
    """Its bracket at the origin, the propeller towards -y."""
    t = np.linspace(0, 1, 14); pr = [(0, .0), (.10, .005), (.165, .03), (.185, .10), (.18, .30), (.165, .42), (.12, .50), (.05, .525), (0, .53)]; c = lathe(pr, 20, cowl, angle=60, bake=V); c.V = c.V * [1.0, 1.55, 1.15]; c.N = None; c = smooth(c, 60); P = [c.move(0, -.36, .30)]
    mid = [np.array([(.085, -.60), (-.085, -.60), (-.085, -.16), (.085, -.16)]), np.array([(.06, -.55), (-.06, -.55), (-.06, -.20), (.06, -.20)])]; P += [box(-.095, -.62, .12, .095, -.14, .34, 'plastic_black', .04, bake=V), box(-.055, -.52, -.52, .055, -.22, .14, 'plastic_black', .03, bake=V), box(-.14, -.80, -.30, .14, -.22, -.275, 'plastic_black', .008, bake=V), sphere(1, 14, 8, 'plastic_black', bake=V)]; P[-1].V = P[-1].V * [.062, .27, .062] + [0, -.44, -.62]; P[-1].N = None; P[-1] = smooth(P[-1], 60)
    P += [extrude([(-.012, -.60), (.012, -.60), (.012, -.32), (-.012, -.32)], -.92, -.66, 'plastic_black', bake=V), box(-.10, -.16, -.16, .10, 0, .22, 'steel_worn', .02, bake=V)]
    for k in range(3): b = grid(lambda u, v: (.05 + .145 * u, (v - .5) * .085 * np.sin(math.pi * np.clip(u * .85 + .12, 0, 1)), (v - .5) * .13 * np.sin(math.pi * np.clip(u * .85 + .12, 0, 1))), 4, 3, 'chrome', uv=False, bake=V); b.N = None; f = b.copy(); f.F = f.F[:, ::-1]; P += [smooth(q, 60).rot('y', k * math.tau / 3).move(0, -.73, -.62) for q in (b, f)]
    return P
def express(hullc='boat_hull', L=11.9):
    s = np.linspace(0, 1, 34); half = 1.475 * np.interp(s, [0, .30, .55, .72, .84, .93, .98, 1], [.955, 1, .985, .88, .68, .41, .18, .012]); ch = 1.18 * np.interp(s, [0, .3, .55, .72, .84, .93, .98, 1], [.98, 1, .96, .80, .55, .26, .09, .004]); zs = np.interp(s, [0, .4, .7, 1], [1.36, 1.40, 1.56, 1.88]); zc = np.interp(s, [0, .4, .65, .82, .94, 1], [.36, .38, .52, .88, 1.36, 1.80]); zk = np.interp(s, [0, .5, .70, .82, .91, .97, 1], [0, 0, .10, .34, .74, 1.30, 1.80]); y = -L / 2 + L * s; n = len(s); P = []
    sec = lambda i: [(-half[i], zs[i]), (-half[i] * 1.008, zs[i] - .16), (-(half[i] * .55 + ch[i] * .45), zc[i] * .42 + zs[i] * .58), (-ch[i], zc[i]), (-ch[i] * .96, zc[i] - .035), (-ch[i] * .52, (zc[i] - .035) * .5 + zk[i] * .5), (0, zk[i])]; Q = np.array([[(x, y[i], z) for x, z in sec(i)] + [(-x, y[i], z) for x, z in sec(i)[::-1][1:]] for i in range(n)]); m = Q.shape[1]; Vx = Q.reshape(-1, 3); F = [f for i in range(n - 1) for j in range(m - 1) for f in ((i * m + j, i * m + j + 1, i * m + m + j + 1), (i * m + j, i * m + m + j + 1, i * m + m + j))]; F = np.array(F); c = Vx[F].mean(1); fn = np.cross(Vx[F][:, 1] - Vx[F][:, 0], Vx[F][:, 2] - Vx[F][:, 0]); F = F if (fn * (c - [0, 0, .9])).sum() > 0 else F[:, ::-1]; j = np.tile(np.arange(m - 1), n - 1).repeat(2); up = (j < 3) | (j > m - 5); P += [smooth(Part(Vx, F[up], hullc, bake=V), 34), smooth(Part(Vx, F[~up], 'boat_bottom', bake=V), 34)]
    tr = [(-half[0], zs[0]), (-half[0] * 1.008, zs[0] - .16), (-ch[0], zc[0]), (0, 0), (ch[0], zc[0]), (half[0] * 1.008, zs[0] - .16), (half[0], zs[0])]; t = polygon([tr], 0, hullc, bake=V); t.V = np.c_[t.V[:, 0], np.full(len(t.V), y[0]), t.V[:, 1]]; t.N = None; t = flat(t); P.append(t if t.N[0, 1] < 0 else flat(t.flip()))
    # gunwale, cockpit, foredeck
    g = .20; k0 = 21; zi = .74; I = lambda i: half[i] - g; G = []
    for sd in (-1, 1): G += [Part(np.array([(sd * half[i], y[i], zs[i]) for i in range(n - 1)] + [(sd * max(I(i), .0), y[i], zs[i] + .015) for i in range(n - 1)]), np.array([f if sd > 0 else f[::-1] for i in range(n - 2) for f in ((i, i + 1, n - 1 + i + 1), (i, n - 1 + i + 1, n - 1 + i))]), 'hull_white', bake=V), Part(np.array([(sd * I(i), y[i], zs[i] + .015) for i in range(k0 + 1)] + [(sd * (I(i) - .04), y[i], zi) for i in range(k0 + 1)]), np.array([f if sd > 0 else f[::-1] for i in range(k0) for f in ((i, i + 1, k0 + 1 + i + 1), (i, k0 + 1 + i + 1, k0 + 1 + i))]), 'hull_white', bake=V)]
    P += [smooth(q, 40) for q in G]; P += [polygon([[(-I(i) + .04, y[i]) for i in range(k0 + 1)][::-1] + [(I(i) - .04, y[i]) for i in range(k0 + 1)]], zi, 'deck_grey', bake=V), flat(quad((I(k0), y[k0], zi), (-I(k0), y[k0], zi), (-I(k0), y[k0], zs[k0] + .13), (I(k0), y[k0], zs[k0] + .13), 'hull_white', bake=V))]
    P[-1] = P[-1] if P[-1].N[0, 1] < 0 else flat(P[-1].flip()); dk = grid(lambda u, v: ((2 * u - 1) * np.interp(k0 + (n - 2 - k0) * v, np.arange(n), np.maximum(half - g, .01)), np.interp(k0 + (n - 2 - k0) * v, np.arange(n), y), np.interp(k0 + (n - 2 - k0) * v, np.arange(n), zs) + .015 + .115 * (1 - (2 * u - 1) ** 2) * (1 - .6 * v)), 8, 10, 'hull_white', uv=False, bake=V); P += [dk, box(-.26, 3.0, 0, .26, 3.5, .03, 'pane', .01, bake=V).move(0, 0, 1.72)]
    P += [flat(quad((-I(0), y[0], zi), (I(0), y[0], zi), (I(0), y[0], zs[0]), (-I(0), y[0], zs[0]), 'hull_white', bake=V)).flip()]
    # console, windscreen, hard top, seats
    P += [box(-.52, -.55, zi, .52, .55, zi + 1.02, 'hull_white', .05, bake=V), box(-.42, -.62, zi + .78, .42, -.50, zi + 1.10, 'plastic_black', .02, bake=V), ring(.17, .014, 0, 20, 'plastic_black', 6).rot('x', 1.1).move(-.12, -.72, zi + .95)]; w = grid(lambda u, v: ((2 * u - 1) * (.60 - .05 * v), .56 - .10 * v - .22 * (2 * u - 1) ** 2, zi + 1.0 + .62 * v), 8, 3, 'pane', uv=False, bake=V); b = w.copy(); b.F = b.F[:, ::-1]; b.N = None; w.N = None; P += [smooth(w, 50), smooth(b, 50)]
    P += [tube([(s_ * .74, y0, zi), (s_ * .72, y0 + .05 * d, zi + 1.0), (s_ * .80, y0 + .12 * d, zi + 1.98)], .026, 8, 'alu_raw', bake=V) for s_ in (-1, 1) for y0, d in ((-.95, 1), (.80, -1))] + [box(-1.12, -1.75, zi + 1.98, 1.12, 1.15, zi + 2.05, 'hull_white', .03, bake=V)] + [tube([(s_ * .3, .2, zi + 2.05), (s_ * .3, .1, zi + 3.9)], [.012, .004], 5, 'hull_white', bake=V) for s_ in (-1, 1)] + [lathe([(0, 0), (.24, 0), (.27, .06), (.22, .20), (0, .24)], 18, 'hull_white', bake=V).move(0, -.5, zi + 2.05)]
    for yy in (-1.55, -2.75): P += [box(-.62, yy - .22, zi, .62, yy + .22, zi + .52, 'hull_white', .04, bake=V), box(-.60, yy - .20, zi + .52, .60, yy + .22, zi + .64, 'vinyl_white', .04, bake=V), box(-.60, yy - .28, zi + .60, .60, yy - .16, zi + 1.12, 'vinyl_white', .05, bake=V)]
    P += [tube([(s_ * (half[i] - .10), y[i], zs[i] + .015) if False else (s_ * (half[i] - .10), y[i], zs[i] + .30) for i in range(k0 - 2, n - 3)], .013, 6, 'chrome', bake=V) for s_ in (-1, 1)] + [tube([(s_ * (half[i] - .10), y[i], zs[i]), (s_ * (half[i] - .10), y[i], zs[i] + .30)], .010, 5, 'chrome', bake=V) for s_ in (-1, 1) for i in range(k0 - 2, n - 3, 3)]
    for x in (-.72, 0, .72): P += at(outboard(), x, y[0] - .02, .92)
    from . import big
    return big.struck(P, 3.05, 1.12, 1.5, .22, x=4.0, n=(10, 2))
def trailer(L=11.4, axles=3, y0=-2.7):
    """Its wheels on z = 0; the boat's keel rests at z = .62."""
    P = [];
    for s in (-1, 1):
        P += [beam((s * .95, -5.4, .56), (s * .95, 2.4, .56), .09, .16, 'galv'), beam((s * .95, 2.4, .56), (0, 6.6, .60), .09, .16, 'galv')] + [beam((s * .52, -4.9, .82), (s * .52, 1.8, .86), .14, .07, 'carpet_grey')] + [beam((s * .52, y, .60), (s * .52, y, .80), .06, .06, 'galv') for y in (-4.6, -2.6, -.6, 1.4)]
        for k in range(axles): P += at(wheel(.36, .23), s * 1.28, y0 + k * .86)
        f = grid(lambda u, v, s=s: (s * (1.14 + .30 * (v if s > 0 else 1 - v)), y0 - .52 + (.86 * (axles - 1) + 1.04) * u, .80 + 0 * u), 6, 1, 'galv', uv=False, bake=V); P += [f, box(min(s * 1.14, s * 1.44), y0 - .55, .62, max(s * 1.14, s * 1.44), y0 - .52, .80, 'galv', bake=V)]
    P += [beam((-.95, y, .52), (.95, y, .52), .08, .10, 'galv') for y in (-5.2, -3.4, -1.6, .2, 2.0)] + [tube([(0, 6.6, .6), (0, 6.95, .58)], .045, 8, 'steel_worn', bake=V), tube([(.16, 6.0, .02), (.16, 6.0, .95)], .03, 7, 'galv', bake=V), beam((0, 6.2, .6), (0, 6.05, 1.55), .08, .08, 'galv'), box(-.09, 5.95, 1.35, .09, 6.10, 1.55, 'rubber', .02, bake=V)]
    return P
def ski_trailer(): return [beam((s * .5, -1.3, .42), (s * .5, 1.3, .42), .06, .08, 'galv') for s in (-1, 1)] + [beam((s * .5, 1.3, .42), (0, 2.5, .42), .06, .08, 'galv') for s in (-1, 1)] + [beam((-.62, y, .42), (.62, y, .42), .06, .06, 'galv') for y in (-1.1, 0, 1.1)] + [q for s in (-1, 1) for q in at(wheel(.27, .16), s * .78, -.35)] + [beam((s * .24, -1.2, .50), (s * .24, 1.0, .50), .10, .05, 'carpet_grey') for s in (-1, 1)]


# ---- "the 11 Mules, the 9 in Red and 2 in Blue"
def mule(body='mule_red', dirt=0):
    P = [box(-.62, -1.45, .34, .62, 1.30, .46, 'plastic_black', .03, bake=V)];
    for s in (-1, 1):
        for y in (-1.02, 1.05): P += at(wheel(.33, .27, lugs=11, seg=14), s * .66, y)
        P += [box(min(s * .50, s * .80), 1.42, .66, max(s * .50, s * .80), .70, .72, body, .02, bake=V) if False else box(min(s * .48, s * .80), .66, .70, max(s * .48, s * .80), 1.46, .77, body, .03, bake=V), box(min(s * .48, s * .80), -1.44, .74, max(s * .48, s * .80), -.62, .79, 'plastic_black', .02, bake=V), box(min(s * .60, s * .76), -.60, .36, max(s * .60, s * .76), .62, .46, 'plastic_black', .02, bake=V)]
        P += [tube([(s * .66, .62, .74), (s * .64, .44, 1.30), (s * .60, .22, 1.88), (s * .60, -.52, 1.92), (s * .62, -.66, 1.40), (s * .64, -.70, .76)], .027, 8, 'plastic_black', bake=V), sphere(1, 12, 7, 'lamp_off', bake=V)]; P[-1].V = P[-1].V * [.10, .05, .065] + [s * .42, 1.50, .80]; P[-1].N = None; P[-1] = smooth(P[-1], 60)
    h = grid(lambda u, v: ((2 * u - 1) * (.60 - .10 * v), .60 + .95 * v, .98 - .16 * v ** 1.6 - .10 * (2 * u - 1) ** 4), 8, 6, body, uv=False, bake=V); P += [h, box(-.50, 1.38, .48, .50, 1.54, .84, body, .05, bake=V), box(-.36, 1.53, .56, .36, 1.56, .72, 'plastic_black', .01, bake=V), tube([(-.55, 1.62, .50), (-.50, 1.68, .56), (-.42, 1.68, .86), (.42, 1.68, .86), (.50, 1.68, .56), (.55, 1.62, .50)], .022, 7, 'plastic_black', bake=V)]
    P += [box(-.60, .40, .46, .60, .62, .98, 'plastic_black', .03, bake=V), box(-.60, -.60, .46, .60, .40, .50, 'plastic_black', bake=V), box(-.60, -.42, .50, .60, .02, .84, 'plastic_black', .03, bake=V), box(-.60, -.40, .84, .60, .06, .94, 'vinyl_black', .04, bake=V), box(-.60, -.52, .92, .60, -.40, 1.42, 'vinyl_black', .04, bake=V), ring(.17, .014, 0, 20, 'plastic_black', 6).rot('x', .95).move(-.30, .28, 1.10), tube([(-.30, .40, .98), (-.30, .29, 1.09)], .018, 6, 'plastic_black', bake=V)]
    P += [box(-.72, -.72, 1.90, .72, .34, 1.955, 'plastic_black', .025, bake=V)]          # the sun top
    P += [box(-.66, -1.50, .80, .66, -.72, .84, 'plastic_black', bake=V), box(-.68, -1.50, .80, -.64, -.72, 1.10, body, .01, bake=V), box(.64, -1.50, .80, .68, -.72, 1.10, body, .01, bake=V), box(-.68, -.74, .80, .68, -.70, 1.14, body, .01, bake=V), box(-.68, -1.52, .80, .68, -1.48, 1.08, body, .01, bake=V)] + [box(s * .56 - .06, -1.53, .60, s * .56 + .06, -1.50, .68, 'lamp_red', bake=V) for s in (-1, 1)]
    return P


# ---- "my caterpillar generators need real work": two yellow cabinets, still running
def generator(on=True):
    L, W, H = 4.9, 1.75, 2.15; Y = 'gen_yellow'; P = [box(-W / 2 - .02, -L / 2 - .05, 0, W / 2 + .02, L / 2 + .05, .26, 'plastic_black', .02, bake=V), box(-W / 2, -L / 2, .26, W / 2, L / 2, H, Y, .04, skip='z', bake=V)]
    for s in (-1, 1):
        for k, y in enumerate(np.linspace(-L / 2 + .16, L / 2 - 1.16, 4)): x = s * W / 2; P += [box(min(x, x + s * .018), y, .36, max(x, x + s * .018), y + 1.0, H - .14, Y, .008, bake=V), box(min(x + s * .018, x + s * .05), y + .84, 1.10, max(x + s * .018, x + s * .05), y + .92, 1.32, 'plastic_black', .008, bake=V)] + ([box(min(x + s * .018, x + s * .034), y + .14, z, max(x + s * .018, x + s * .034), y + .72, z + .018, 'plastic_black', bake=V) for z in np.arange(.50, .98, .055)] if k in (0, 3) else [])
    P += [box(-.62, L / 2, 1.05, .62, L / 2 + .02, 1.85, 'plastic_black', .01, bake=V), box(-.40, L / 2 + .02, 1.45, .10, L / 2 + .032, 1.72, 'gen_screen', bake=V), lathe([(0, .05), (.045, .05), (.05, .03), (.05, 0)], 14, 'stop_red', bake=V).rot('x', -math.pi / 2).move(.36, L / 2 + .02, 1.60)] + [box(.22 + .09 * k, L / 2 + .02, 1.30, .27 + .09 * k, L / 2 + .032, 1.35, 'led_green' if k < 3 else 'plastic_grey', bake=V) for k in range(4)]
    P += [lathe([(0, 0), (.20, 0), (.24, .06), (.24, 1.5), (.20, 1.56), (0, 1.56)], 20, 'foil', bake=V).rot('x', -math.pi / 2).move(0, -1.6, H + .34), tube([(0, -.05, H + .34), (0, .25, H + .36), (0, .42, H + .60), (0, .45, H + 1.15)], .085, 12, 'steel_worn', bake=V)] + [box(-.24, y, H, .24, y + .05, H + .16, 'steel_worn', bake=V) for y in (-1.45, -.35)]
    from . import big
    return big.struck(outward(P, 'stop_red'), .32, 1.90, 1.25, .15, x=3.0, n=(2, 1))
def lighttower(on=True, h=7.2):
    """A generator on two wheels with four floodlights over it, standing on its legs: the hood with its doors, louvres and latches, the exhaust, the winch, the cable coiled round the mast."""
    W, O, G, K = 'jet_white', 'plastic_black', 'galv', 'steel_worn'; prof = [(-.62, .50), (-.62, 1.14), (-.605, 1.25), (-.55, 1.335), (-.45, 1.385), (-.33, 1.40), (.33, 1.40), (.45, 1.385), (.55, 1.335), (.605, 1.25), (.62, 1.14), (.62, .50)]
    along = lambda ring, y0, y1, m, **k: extrude(ring, -y1, -y0, m, bake=V, **k).rot('x', math.pi / 2)
    Yh = [-.998, -.66, -.33, 0, .33, .66, .958]; hood = smooth(weld(join([along(prof, a, b, W, cap=False) for a, b in zip(Yh, Yh[1:])], W), 1e-4), 28); hood.bake = V          # nothing that is lit by its corners may have them inside something else
    P = [hood, along([(-.65, .38), (-.65, .52), (.65, .52), (.65, .38)], -1.12, 1.10, O)] + [along([(x * 1.012, .52 + (z - .5) * 1.012) for x, z in prof], y, y + .045, O, angle=28) for y in (-1.045, .96)]
    for s_ in (-1, 1):
        x = s_ * .62
        for y0, y1 in ((-.94, -.06), (.00, .90)):
            a, b = sorted((x, x + s_ * .012)); P.append(box(a, y0, .56, b, y1, 1.12, W, .004, bake=V)); a, b = sorted((x + s_ * .012, x + s_ * .03)); P += [box(a, (y0 + y1) / 2 - .06, .98, b, (y0 + y1) / 2 + .06, 1.05, O, .006, bake=V)] + [box(a, y, .52, b, y + .07, .56, K, bake=V) for y in (y0 + .1, y1 - .17)]
        P += [box(*(sorted((x + s_ * .012, x + s_ * .020))[0], -.86 + .0, z, sorted((x + s_ * .012, x + s_ * .020))[1], -.30, z + .016), O, bake=V) for z in np.arange(.62, .92, .036)] + [box(sorted((x + s_ * .012, x + s_ * .016))[0], .30, .62, sorted((x + s_ * .012, x + s_ * .016))[1], .80, .84, O, bake=V)]
        # the guard over each wheel
        def guard(u, v, s_=s_): a = .14 + (math.pi - .28) * u; return s_ * (.655 + .30 * v), -.10 + .42 * np.cos(a), .33 + .42 * np.sin(a)
        g = grid(guard, 12, 1, O, uv=False, bake=V); P += [smooth(g if (s_ > 0) == (g.N[:, 2].mean() > 0 if g.N is not None else True) else g, 60), smooth(g.copy().flip().move(0, 0, -.006), 60)] + at(wheel(.33, .2), s_ * .80, -.1)
        # the legs, drawn out, each with its screw and its foot
        for y in (-.98, .96): P += [beam((s_ * .665, y, .43), (s_ * 1.383, y, .43), .085, .085, K), beam((s_ * 1.42, y, .11), (s_ * 1.42, y, .92), .07, .07, G), tube([(s_ * 1.42, y, .92), (s_ * 1.42, y, .99), (s_ * 1.42, y + .16, .99), (s_ * 1.42, y + .16, 1.06)], .011, 6, K, bake=V), box(s_ * 1.42 - .13, y - .13, 0, s_ * 1.42 + .13, y + .13, .03, K, .006, bake=V), lathe([(0, .10), (.05, .09), (.09, .03), (0, .03)], 10, K, bake=V).move(s_ * 1.42, y, 0)]
        P += [box(s_ * .56 - .045, -1.13, .60, s_ * .56 + .045, -1.115, .76, 'stop_red', .004, bake=V), box(s_ * .36 - .045, -1.128, .42, s_ * .36 + .045, -1.12, .48, 'stop_red', bake=V)]
    P += [box(-.44, -1.075, .62, .44, -1.062, 1.18, O, .004, bake=V)] + [box(-.42, -1.086, z, .42, -1.075, z + .014, K, bake=V) for z in np.arange(.65, 1.16, .040)] + [box(-.17, -1.126, .40, .17, -1.118, .50, O, bake=V)]
    P += [tube([(-.36, -.62, 1.36), (-.36, -.62, 1.55), (-.36, -.70, 1.62)], .034, 10, K, bake=V), lathe([(0, 0), (.055, 0), (.055, .02), (0, .03)], 12, K, bake=V).move(.34, -.55, 1.40), tube([(-.05, -.02, 1.39), (-.05, -.02, 1.45), (.05, -.02, 1.45), (.05, -.02, 1.39)], .012, 6, K, bake=V)]
    P += [box(-.30, 1.005, .84, .30, 1.018, 1.20, O, .004, bake=V), box(-.22, 1.018, 1.04, -.02, 1.024, 1.15, 'gen_screen', bake=V)] + [box(.05 + .06 * k, 1.018, 1.09, .085 + .06 * k, 1.026, 1.12, 'led_green' if k < 2 else K, bake=V) for k in range(4)] + [lathe([(0, .02), (.030, .02), (.034, 0)], 12, 'stop_red', bake=V).rot('x', -math.pi / 2).move(.20, 1.018, .96)]
    # the tongue, its coupling and the little wheel it rolls on
    P += [beam((s_ * .43, 1.11, .43), (s_ * .02, 2.06, .43), .07, .10, K) for s_ in (-1, 1)] + [beam((0, 2.09, .43), (0, 2.27, .43), .07, .08, K), lathe([(0, 0), (.055, 0), (.055, .05), (.03, .075), (0, .08)], 12, K, bake=V).move(0, 2.32, .38), beam((.12, 1.82, .16), (.12, 1.82, .86), .05, .05, G), tube([(.12, 1.82, .86), (.12, 1.82, .91), (.12, 1.96, .91), (.12, 1.96, .97)], .010, 6, K, bake=V)] + [q.move(.12, 1.82, 0) for q in wheel(.10, .05, seg=14)]
    P += [tube([(-.10, 1.72, .50), (-.15, 1.95, .36), (-.06, 2.2, .30), (.02, 2.34, .36)], .008, 5, O, bake=V)]
    # the mast: four squares one inside the other, a winch, and a yellow cable wound round it
    P += [beam((0, .2, 1.41), (0, .2, 2.2), .115, .115, G), beam((0, .2, 2.2), (0, .2, 3.045), .115, .115, G), beam((0, .2, 3.135), (0, .2, 4.0), .090, .090, G), beam((0, .2, 4.0), (0, .2, 4.845), .090, .090, G), beam((0, .2, 4.935), (0, .2, 6.245), .068, .068, G), beam((0, .2, 6.335), (0, .2, h - .04), .048, .048, G)] + [box(-w, .2 - w, z - .05, w, .2 + w, z + .03, K, .006, bake=V) for z, w in ((3.1, .075), (4.9, .060), (6.3, .046))] + [box(-.09, .275, 1.72, .09, .40, 1.92, K, .01, bake=V), lathe([(.06, -.07), (.06, .07)], 12, G, bake=V).rot('y', math.pi / 2).move(0, .34, 1.82), tube([(.09, .34, 1.82), (.17, .34, 1.82), (.17, .34, 1.62), (.23, .34, 1.62)], .010, 6, K, bake=V), tube([(0, .29, 1.9), (0, .285, 3.1)], .005, 4, K, bake=V)]
    t = np.linspace(0, 1, 170); P.append(tube(np.c_[.105 * np.cos(t * 17 * math.tau), .2 + .105 * np.sin(t * 17 * math.tau), 3.35 + 3.2 * t], .009, 4, 'gen_yellow', caps=False, bake=V))
    P += [beam((-.80, .2, h), (.80, .2, h), .07, .07, G)]
    for x in (-.62, -.21, .21, .62):
        L = [box(-.18, .02, -.155, .18, .10, .155, K, .02, bake=V), box(-.195, .09, -.17, .195, .115, .17, O, .008, bake=V), flat(quad((.165, .118, -.14), (-.165, .118, -.14), (-.165, .118, .14), (.165, .118, .14), 'tube_light' if on else 'lamp_off', bake=V))] + [box(-.16, -.03, z, .16, .02, z + .012, K, bake=V) for z in np.arange(-.12, .13, .048)] + [tube([(-.205, .05, -.02), (-.205, .05, -.20), (0, .0, -.215), (.205, .05, -.20), (.205, .05, -.02)], .010, 5, K, bake=V)]
        P += [q.rot('x', -.34).move(x, .28, h + .22) for q in L]
    for p in P:          # the turned pieces the right way out
        T = p.V[p.F]
        if p.mat != O and (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (T.mean(1) - p.V.mean(0))).sum() < 0: p.flip()
    return P


# ---- steel boxes, tanks
def container(L=6.06, body='cont_green', open_=(0, 0), door=1, big_marks=True):
    """Doors towards +y; open_: how far each leaf stands open."""
    W, H, P = 2.44, 2.59, []; t = .11; n = int((L - .3) / .278); prof = []
    for k in range(n): y = -L / 2 + .15 + k * (L - .3) / n; d = (L - .3) / n; prof += [(y, 0), (y + d * .25, 0), (y + d * .37, -.036), (y + d * .87, -.036)]
    prof += [(L / 2 - .15, 0)]; pr = np.array(prof)
    for s in (-1, 1):
        for inner in (0, 1):
            x = s * (W / 2 - .02 + pr[:, 1]) - s * .004 * inner; m = len(pr); zs = np.linspace(t, H - t, 4); Vx = np.concatenate([np.c_[x, pr[:, 0], np.full(m, z)] for z in zs]); F = np.array([f for j in range(3) for i in range(m - 1) for f in ((j * m + i, j * m + i + 1, j * m + m + i + 1), (j * m + i, j * m + m + i + 1, j * m + m + i))]); F = F if (s < 0) ^ (inner == 0) else F[:, ::-1]; P.append(smooth(Part(Vx, F, body if not inner else 'cont_in', bake=V), 25))
    P += [grid(lambda u, v: (-W / 2 + .05 + (W - .1) * u, -L / 2 + .1 + (L - .2) * v, H - .03 + .012 * np.sin(v * 70)), 3, 24, body, uv=False, bake=V), grid(lambda u, v: (W / 2 - .05 - (W - .1) * u, -L / 2 + .1 + (L - .2) * v, H - .045 + 0 * u), 2, 5, 'cont_in', uv=False, bake=V), grid(lambda u, v: (-W / 2 + .05 + (W - .1) * u, -L / 2 + .1 + (L - .2) * v, .165 + 0 * u), 2, 5, 'plywood', uv=False, bake=V), grid(lambda u, v: (-W / 2 + .1 + (W - .2) * u, -L / 2 + .03 + .02 * np.sign(np.sin(u * 44)), t + (H - 2 * t) * v), 44, 2, body, uv=False, bake=V), flat(quad((W / 2 - .1, -L / 2 + .06, t), (-W / 2 + .1, -L / 2 + .06, t), (-W / 2 + .1, -L / 2 + .06, H - t), (W / 2 - .1, -L / 2 + .06, H - t), 'cont_in', bake=V)) ]
    for s in (-1, 1): P += [box(min(s * W / 2, s * (W / 2 - .09)), -L / 2, z, max(s * W / 2, s * (W / 2 - .09)), L / 2, z + t, body, bake=V) for z in (0, H - t)] + [box(min(s * W / 2, s * (W / 2 - t)), min(e * L / 2, e * (L / 2 - .15)), 0, max(s * W / 2, s * (W / 2 - t)), max(e * L / 2, e * (L / 2 - .15)), H, body, .01, bake=V) for e in (-1, 1)] + [box(s * (W / 2 - .08) - .10, e * (L / 2 - .08) - .10, z, s * (W / 2 - .08) + .10, e * (L / 2 - .08) + .10, z + .12, 'steel_worn', .01, bake=V) for e in (-1, 1) for z in (-.005, H - .11)]
    P += [box(-W / 2 + t, e * L / 2 - (.1 if e > 0 else 0), z, W / 2 - t, e * L / 2 + (0 if e > 0 else .1), z + t, body, bake=V) for e in (-1, 1) for z in (0, H - t)]
    if door:
        for s in (-1, 1):
            w = W / 2 - t; D = [box(0, -.045, 0, w - .01, 0, H - 2 * t, body, .008, bake=V)] + [box(.08, 0, z, w - .09, .012, z + .42, body, .006, bake=V) for z in np.linspace(.10, H - 2 * t - .52, 4)] + [q for x in (w * .30, w * .74) for q in (tube([(x, .035, .02), (x, .035, H - 2 * t - .02)], .017, 7, 'galv', bake=V), box(x - .012, .05, .95, x + .22, .062, 1.0, 'galv', bake=V))]; o = open_[(s + 1) // 2]
            if s > 0: D = [_mirror(q) for q in D]
            P += [q.rot('z', -s * o).move(s * w, L / 2 - .01, t) for q in D]
    from . import big
    return big.struck(P, L / 2 - .95, 2.16, 1.0, .13, x=3.0, n=(36, 1)) if big_marks else P
def _mirror(p): p.V = p.V * [-1, 1, 1]; p.N = None if p.N is None else p.N * [-1, 1, 1]; p.F = p.F[:, ::-1]; return p
FONT = {'1': '010110010010010010111', '0': '01110001100011000110001100011 0'.replace(' ', '')[:35], }
PIX = {'1': ('..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'), '0': ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'), '-': ('.....', '.....', '.....', '.###.', '.....', '.....', '.....'), 'K': ('#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'), 'G': ('.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'), 'A': ('.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'), 'L': ('#....', '#....', '#....', '#....', '#....', '#....', '#####'), '.': ('.....', '.....', '.....', '.....', '.....', '.##..', '.##..'), ' ': ('.....',) * 7, 'D': ('####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'), 'N': ('#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'), 'E': ('#####', '#....', '#....', '####.', '#....', '#....', '#####'), 'R': ('####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'), 'I': ('.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'), 'S': ('.####', '#....', '#....', '.###.', '....#', '....#', '####.'), 'F': ('#####', '#....', '#....', '####.', '#....', '#....', '#....'), 'U': ('#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'), 'H': ('#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#')}
def words(s, h, mat, depth=.004):
    """Block letters in the x-z plane, read from +y (so running towards -x), the line's middle at x = 0, its foot at z = 0. Runs of squares are one bar."""
    c = h / 7; w = len(s) * 6 * c - c; P = []
    for i, ch in enumerate(s):
        for r, row in enumerate(PIX[ch]):
            k = 0
            while k < 5:
                if row[k] == '#':
                    e = k
                    while e < 5 and row[e] == '#': e += 1
                    x = w / 2 - (i * 6 + k) * c; P.append(box(x - (e - k) * c, 0, h - (r + 1) * c, x, depth, h - r * c, mat, skip='y', bake=V)); k = e
                else: k += 1
    return P
def fueltank(r=1.22, L=8.3):
    """10-K GAL. of diesel, lying down, white."""
    e = [(0, -.42), (.45, -.38), (.80, -.26), (.96, -.10), (1, .02)]; pr = [(a * r, -L / 2 + b * r) for a, b in e] + [(r, y) for y in np.linspace(-L / 2 + .6, L / 2 - .6, 8)] + [(a * r, L / 2 - b * r) for a, b in e[::-1]]; z = r + .42; P = [lathe(pr, 40, 'tank_white', bake=V).rot('x', -math.pi / 2).move(0, 0, z)]
    P += [q for y in (-L * .30, L * .30) for q in (box(-r * .86, y - .16, 0, r * .86, y + .16, .62, 'concrete', .02, bake=V), tube([(math.cos(a) * (r + .012), y, z + math.sin(a) * (r + .012)) for a in np.linspace(-.35, math.pi + .35, 26)], .016, 5, 'steel_worn', bake=V))] + [ring(r + .006, .010, 0, 40, 'tank_white', 5).rot('x', math.pi / 2).move(0, y, z) for y in (-L * .17, L * .17)]
    P += [lathe([(0, .16), (.30, .16), (.32, .12), (.32, 0)], 20, 'tank_white', bake=V).move(0, -.6, z + r - .02), tube([(0, 1.9, z + r - .05), (0, 1.9, z + r + .9), (.12, 1.9, z + r + 1.05), (.24, 1.9, z + r + .92)], .035, 8, 'galv', bake=V), tube([(r * .55, L / 2 + .30, z - .7), (r * .55, L / 2 + .62, z - .75), (r * .55, L / 2 + .66, .12)], .04, 8, 'galv', bake=V), ring(.10, .014, 0, 16, 'stop_red', 6).rot('x', math.pi / 2).move(r * .55, L / 2 + .52, z - .52)]
    for s in (-1, 1): P += [tube([(s * .19 + r * .6, -2.9, .1), (s * .19 + r * .6, -2.9, z + r * .8)], .016, 6, 'galv', bake=V)]
    P += [tube([(r * .6 - .19, -2.9, h), (r * .6 + .19, -2.9, h)], .012, 5, 'galv', bake=V) for h in np.arange(.4, z + r * .8, .3)]
    for s in (-1, 1):
        t = [q.move(0, 0, 0) for q in words('10-K GAL.', .42, 'letter_black')]
        for q in t: x, y, h = q.V.T; a = (h - .21) / r; q.V = np.c_[np.cos(a) * (r + .004 + y) * s, -x * s * 1.0, z + np.sin(a) * (r + .004 + y)]; q.N = None; f = flat(q); c = f.V[f.F].mean(1); g = (f.N[f.F[:, 0]] * (c - [0, 0, z]) * [1, 0, 1]).sum(1); P.append(f if g.sum() > 0 else flat(f.flip()))
        d = [box(-.36, 0, 0, .36, .004, .42, 'stop_red', .002, bake=V)] + [q.move(0, .004, .25) for q in words('DANGER', .10, 'jet_white', .002)] + [q.move(0, .004, .07) for q in words('DIESEL FUEL', .055, 'jet_white', .002)]; P += [q.rot('z', -s * math.pi / 2).move(s * (r + .006), s * 2.7, z - .3) for q in d]
    return outward(P, 'tank_white')


# ---- "A lot of the dead palms are coming to life": lying as they came off the barge, roots in sacking, fronds tied up
def palm(L=4.6, seed=0, fronds=13):
    """Lies along +y, its roots at the origin, on z = 0."""
    r = np.random.default_rng(seed); n = 12; t = np.linspace(0, 1, n); bend = r.uniform(-.25, .25); z0 = .36; cx = bend * np.sin(t * math.pi) * .5 + bend * t * .8; path = np.c_[cx, t * L, z0 * (1 - t) ** 1.6 + .13 + .02 * np.sin(t * 7)]; rad = np.interp(t, [0, .06, .2, 1], [.21, .165, .125, .095]); T = tube(path, rad, 10, 'palm_bark', bake=V); P = [T]
    P += [_hoop(path, rad, q, .012, 'palm_bark') for q in np.linspace(.05, .97, int(L * 5))]          # the scars of old fronds
    b = sphere(1, 20, 12, 'burlap', bake=V); a = np.arctan2(b.V[:, 1], b.V[:, 0]); b.V = b.V * (1 + .05 * np.sin(a * 5 + seed) + .04 * np.sin(b.V[:, 2] * 9 + a * 3))[:, None] * [.44, .36, .40] + [0, -.18, .38]; b.V[:, 2] = np.maximum(b.V[:, 2], .015); b.N = None; P += [smooth(b, 60)] + [tube([(math.cos(a_) * .455 * (1 if k < 2 else .8), -.18 + (k - .5) * .22 + math.sin(a_) * .05, .38 + math.sin(a_) * .41) for a_ in np.linspace(0, math.tau, 18)], .011, 4, 'rope', caps=False, bake=V) for k in range(2)]
    e = path[-1]; d = unit(path[-1] - path[-2]); u = unit(np.cross(d, [0, 0, 1])); w = np.cross(u, d); D = dense(np.array([[0, 0]]), 1) if False else None
    for k in range(fronds):
        a_ = k * 2.39996 + r.uniform(-.2, .2); ln = r.uniform(2.3, 3.3); s = np.linspace(0, 1, 9); out = .05 + .15 * np.sin(np.clip(s * 1.25, 0, 1) * math.pi) * r.uniform(.6, 1.15) + (.30 * r.uniform(.4, 1.2) * np.clip(s - .72, 0, 1) ** 1.0); c = e + np.outer(s * ln, d) + (np.outer(np.cos(a_ + s * .5), u) + np.outer(np.sin(a_ + s * .5), w)) * out[:, None]; c[:, 2] = np.maximum(c[:, 2] - .30 * s ** 2, .05); P.append(tube(c, np.interp(s, [0, 1], [.021, .005]), 5, 'frond_rib', caps=False, bake=V))
        for sd in ((-1, 1) * 5 if fronds > 8 else (-1, 1, -1, 1)):          # leaflets folded back along the rib
            wd = r.uniform(.022, .050) if fronds > 8 else r.uniform(.05, .09); ph = r.uniform(0, 6); q0 = r.uniform(.04, .45); q = np.linspace(q0, min(1.06, q0 + r.uniform(.45, .75)), 6); cc = np.stack([np.interp(np.minimum(q, 1), s, c[:, i]) for i in range(3)], 1) + np.outer(np.maximum(q - 1, 0) * ln, d) + (u * r.normal(0, .035) + w * r.normal(0, .035)); off = u * math.cos(a_ + sd * r.uniform(.5, 1.4)) + w * math.sin(a_ + sd * r.uniform(.5, 1.4)); wv = np.interp(np.linspace(0, 1, 6), [0, .25, .75, 1], [.35, 1, .75, .04]) * wd * (1 + .25 * np.sin(q * 17 + ph)); A_, B_ = cc, cc + off * wv[:, None] + np.array([0, 0, -.02]) * np.clip(q, 0, 1)[:, None]; A_[:, 2] = np.maximum(A_[:, 2], .02); B_[:, 2] = np.maximum(B_[:, 2], .02); m = len(q); F = np.array([f for i in range(m - 1) for f in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]); P.append(smooth(Part(np.r_[A_, B_], F, 'frond' if r.random() < .55 else 'frond_dry', bake=V), 60))
    for q, k in ((.62, .20), (1.7, .15)): o = e + d * q; P.append(tube([o + (u * math.cos(a_) + w * math.sin(a_)) * k for a_ in np.linspace(0, math.tau, 14)], .012, 4, 'rope', caps=False, bake=V))
    G = {}
    for p in P: G.setdefault(p.mat, []).append(p)
    out = [join(v, m) for m, v in G.items()]
    for q in out: q.bake = V
    return out
def _hoop(path, rad, q, h, mat):
    n = len(path); s = q * (n - 1); i = min(int(s), n - 2); f = s - i; c = path[i] * (1 - f) + path[i + 1] * f; d = unit(path[i + 1] - path[i]); u = unit(np.cross(d, [0, 0, 1])); w = np.cross(u, d); R = np.interp(q, np.linspace(0, 1, n), rad) + .004; return tube([c + (u * math.cos(a) + w * math.sin(a)) * R for a in np.linspace(0, math.tau, 11)], h, 4, mat, caps=False, bake=V)


# ---- the pool: a shell of concrete in the ground, a band of cobalt tile, a ladder, a dead lamp
def pool(w=5.2, l=10.4, d0=1.25, d1=2.3):
    P = []; x, y = w / 2, l / 2; dep = lambda v: -(d0 + (d1 - d0) * np.clip((v - .30) / .45, 0, 1)); C = 'pool_shell'; P.append(grid(lambda u, v: (-x + w * u, -y + l * v, dep(v)), 8, 16, C, uv=False, bake=V))
    for s in (-1, 1): P += [grid(lambda u, v, s=s: (np.full_like(u, s * x), (y - l * u) if s < 0 else (-y + l * u), (1 - v) * dep(1 - u if s < 0 else u) - .34 * v), 16, 4, C, uv=False, bake=V).flip() if False else grid(lambda u, v, s=s: (np.full_like(u, s * x), (-y + l * u) if s < 0 else (y - l * u), (1 - v) * dep(u if s < 0 else 1 - u) - .34 * v), 16, 4, C, uv=False, bake=V), grid(lambda u, v, s=s: (np.full_like(u, s * x), (-y + l * u) if s < 0 else (y - l * u), -.34 + .30 * v), 20, 2, 'pool_tile', bake=V), grid(lambda u, v, s=s: ((x - w * u) if s < 0 else (-x + w * u), np.full_like(u, s * y), (1 - v) * dep(np.full_like(u, (s + 1) / 2)) - .34 * v), 8, 4, C, uv=False, bake=V), grid(lambda u, v, s=s: ((x - w * u) if s < 0 else (-x + w * u), np.full_like(u, s * y), -.34 + .30 * v), 10, 2, 'pool_tile', bake=V)]
    for p in P:
        if p.UV is not None: p.UV = None
    for p in P[1:]:
        c = p.V[p.F].mean(1); f = p.V[p.F]; g = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); (g[:, :2] * -c[:, :2]).sum() < 0 and p.flip()
    r = np.random.default_rng(5)          # the coping, stone by stone, some gone
    for (a, b) in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n = int(round(L / .62)); d = (b - a) / L; o = np.array([d[1], -d[0]])
        for i in range(n):
            if r.random() < .13: continue
            c = a + d * (i + .5) * L / n + o * .16; q = box(-L / n / 2 + .006, -.20, -.05, L / n / 2 - .006, .20, .035, 'coping', .012, bake=V); t = r.random() < .16; q.rot('x', r.normal(0, .12 if t else .006)).rot('z', math.atan2(d[1], d[0]) + r.normal(0, .10 if t else .004)).move(c[0], c[1], r.uniform(-.05, .02) if t else 0); P.append(q)
    for s in (-.25, .25): P.append(tube([(x + .55, -y + 1.7 + s, .02), (x + .55, -y + 1.7 + s, .62), (x + .42, -y + 1.7 + s, .80), (x + .15, -y + 1.7 + s, .80), (x - .06, -y + 1.7 + s, .62), (x - .06, -y + 1.7 + s, -1.0)], .021, 8, 'chrome', bake=V))
    P += [box(x - .13, -y + 1.45, z, x - .02, -y + 1.95, z + .03, 'chrome', .008, bake=V) for z in (-.95, -.65, -.35)] + [lathe([(0, .02), (.13, .02), (.16, 0), (.16, -.02)], 20, 'chrome', bake=V).rot('x', math.pi / 2).move(0, y - .01, -1.1), lathe([(0, .012), (.12, .012)], 16, 'lamp_off', bake=V).rot('x', math.pi / 2).move(0, y - .025, -1.1)]
    return P


def sundial(r=2.3):
    """Concrete and marble, a big sun painted on it, 'probably yellow and red in the middle'."""
    P = [lathe([(0, .16), (r - .04, .16), (r, .12), (r, 0)], 60, 'concrete', bake=V), lathe([(r - .52, .1645), (r - .16, .1645)], 60, 'marble', bake=V), lathe([(0, .168), (.46, .168)], 40, 'sun_red', bake=V)]; n = 16; ray = [(math.cos(a) * q, math.sin(a) * q) for k in range(n * 2) for a, q in [((k + .5) * math.pi / n, 1.28 if k % 2 else .78)]]; P += [polygon([ray, [(.46 * math.cos(a), .46 * math.sin(a)) for a in np.arange(40) * math.tau / 40][::-1]], .167, 'sun_yellow', bake=V)]
    for h in range(12): a = h * math.tau / 12; P.append(box(-.035, r - .50, .165, .035, r - .18, .172, 'letter_black', bake=V).rot('z', a))
    g = extrude([(0, 0), (1.55, 0), (0, 1.25)], -.03, .03, 'bronze', bake=V).rot('x', math.pi / 2).rot('z', math.pi / 2).move(0, -.35, .165); g.bake = V; return outward(P, 'concrete', 'marble', 'sun_red') + [g]
def dome(r=2.1):
    """The cap of the pavilion: gold-coloured sheet metal, made by iron workers, after a photograph of a gold one."""
    t = np.linspace(0, math.pi / 2, 14); pr = [(r + .10, -.10), (r + .12, 0), (r + .02, .05)] + [(r * math.cos(a) ** .92, .05 + r * 1.02 * math.sin(a)) for a in t[:-1]] + [(.05, .05 + r * 1.02)]; P = [lathe(pr, 48, 'dome_gold', bake=V), lathe([(r + .06, -.09)] + [((r - .03) * math.cos(a), .02 + (r - .03) * math.sin(a)) for a in t], 32, 'cont_in', bake=V).flip()]
    P += [tube([((r + .012) * math.cos(a) ** .92 * math.cos(q), (r + .012) * math.cos(a) ** .92 * math.sin(q), .05 + r * 1.022 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .02, 16)], .028, 6, 'dome_gold', bake=V) for q in np.arange(16) * math.tau / 16]; P += [lathe([(0, .62), (.02, .60), (.03, .42), (.09, .36), (.12, .28), (.09, .20), (.04, .15), (.10, .10), (.14, 0)], 20, 'dome_gold', bake=V).move(0, 0, .05 + r * 1.0)]; return outward(P, 'dome_gold')
def slung(r=2.1, up=3.25, link=0.0):
    """The dome and what it hangs by; the hook is at `up` over its rim."""
    return dome(r) + [tube([(math.cos(a) * r * .72, math.sin(a) * r * .72, .05 + r * .72), (0, 0, up - .05)], .016, 5, 'steel_worn', bake=V) for a in np.arange(4) * math.pi / 2 + .4] + [ring(.10, .022, 0, 18, 'steel_worn', 7).rot('x', math.pi / 2).rot('z', link).move(0, 0, up + .03)]
def flagpole(L=10.5, mat='jet_white'): return [tube([(0, 0, 0), (0, 0, L * .5), (0, 0, L)], [.085, .070, .040], 12, mat, bake=V), sphere(.085, 14, 9, 'dome_gold', bake=V).move(0, 0, L + .09), lathe([(.24, 0), (.24, .03), (.11, .07), (.10, .20)], 20, mat, bake=V), tube([(.10, 0, 1.15), (.075, 0, L - .15)], .004, 4, 'rope', caps=False, bake=V)]
def windsock(h=5.2):
    """Always worn out."""
    P = [tube([(0, 0, 0), (0, 0, h)], [.05, .035], 9, 'galv', bake=V), ring(.23, .010, h - .02, 20, 'galv', 5).rot('y', .5).move(-.18, 0, h * .0)]; t = np.linspace(0, 1, 9)
    c = np.c_[.05 + .75 * t, .10 * np.sin(t * 5), h - .05 - 1.55 * t ** 1.4]; q = tube(c, np.interp(t, [0, 1], [.22, .12]) * (1 + .12 * np.sin(t * 23)), 14, 'sock', caps=False, bake=V); i = q.copy(); i.F = i.F[:, ::-1]; i.N = -i.N; return P[:1] + [q, i]


# ---- the hangar: 75 ft square; "a hurricane twisted it"
def hangar(w=23.0, l=23.0, bays=5, h=5.6, ridge=7.4, seed=3):
    """The frame alone, wrung round its own middle, with what is left of its sheets."""
    r = np.random.default_rng(seed); P = []; ys = np.linspace(-l / 2, l / 2, bays); S = 'steel_red'
    for y in ys: P += [ibeam((s * w / 2, y, 0), (s * w / 2, y, h), .34, .20, mat=S, up=(1, 0, 0), cell=.7) for s in (-1, 1)] + [ibeam((s * w / 2, y, h), (0, y, ridge), .34, .20, mat=S, cell=.9) for s in (-1, 1)]
    for x in np.linspace(-w / 2 + .6, w / 2 - .6, 11): z = ridge - (ridge - h) * abs(x) / (w / 2) + .20; P.append(tube([(x, y, z) for y in np.linspace(-l / 2, l / 2, 25)], .055, 4, S, bake=V))
    for z in (1.6, 3.4): P += [tube([(s * (w / 2 + .2), y, z) for y in np.linspace(-l / 2, l / 2, 25)], .05, 4, S, bake=V) for s in (-1, 1)]
    def sheet(x0, y0, x1, y1, n=1):
        for f in (0, 1): g = grid(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, ridge - (ridge - h) * np.abs(x0 + (x1 - x0) * u) / (w / 2) + .27 + .02 * np.sin((y0 + (y1 - y0) * v) * 26) + 0 * u - .006 * f), 8, max(6, int(abs(y1 - y0) * 8)), 'roof_sheet', uv=False, bake=V); P.append(g if not f else g.flip())
    for x0, y0, x1, y1 in ((-11.2, -11, -6.2, -7.4), (-5.6, -11.2, -.6, -6.9), (1.0, -2.0, 5.8, 2.4), (6.2, 5.4, 11.2, 8.8), (-11, 6.2, -7.5, 10.8)): sheet(x0, y0, x1, y1)
    def wring(q):
        x, y, z = q.T; k = np.clip(z / ridge, 0, 1.1); a = .30 * k ** 1.5 * np.sin(y / l * 2.4 + .5); lx = 2.6 * k ** 1.6 * (1 + .5 * np.sin(y * .33)); sag = -1.6 * np.exp(-((x - 3.5) / 5) ** 2 - ((y - 2) / 5.5) ** 2) * k ** 1.5; ly = 1.3 * k ** 2 * np.sin(x * .24 + 1); return np.c_[x * np.cos(a) - y * np.sin(a) * .25 + lx, y + x * np.sin(a) * .35 + ly, z + sag + .10 * np.sin(x * .9 + y * .5) * k]
    out = {}
    for p in P: p.V = wring(p.V); p.N = None; out.setdefault(p.mat, []).append(smooth(p, 40))
    R = [join(v, m) for m, v in out.items()]
    for q in R: q.bake = V
    return R


# ---- somebody else's work, and so under a cloth
def shroud(balls, mat='dust_sheet', folds=.05, seed=0, na=84, nz=30, floor=.02, slack=.03, pts=None):
    """A cloth let fall over some balls (x, y, z, r): at every height it stands out as far as the widest thing above it."""
    r = np.random.default_rng(seed)
    if pts is None: B = np.array(balls, float); u = np.linspace(0, math.tau, 40, endpoint=False); pts = np.concatenate([np.c_[b[0] + b[3] * np.cos(e) * np.cos(u), b[1] + b[3] * np.cos(e) * np.sin(u), np.full(40, b[2] + b[3] * math.sin(e))] for b in B for e in np.linspace(-.5, math.pi / 2, 14)]); c = np.array([(B[:, 0] * B[:, 3]).sum(), (B[:, 1] * B[:, 3]).sum()]) / B[:, 3].sum(); hi = B[np.argmax(B[:, 2] + B[:, 3])]
    else: c = (pts[:, :2].min(0) + pts[:, :2].max(0)) / 2; hi = pts[pts[:, 2] > pts[:, 2].max() - .06].mean(0)
    top = pts[:, 2].max(); a = np.arange(na) * math.tau / na; dirs = np.c_[np.cos(a), np.sin(a)]; zs = np.r_[top - np.linspace(0, 1, 13)[:-1] ** 2 * .35, np.linspace(top - .35, floor, nz - 12)]; ph = r.uniform(0, 6.28, 6); V_ = []
    prev = None
    for z in zs:
        q = pts[pts[:, 2] >= z - 1e-9][:, :2]; k = np.clip((top - z) / max(top, .1), 0, 1); o = hi[:2] * (1 - min(1, k * 2.2)) + c * min(1, k * 2.2); sup = ((q - o) @ dirs.T).max(0)
        R_ = np.array([min(sup[j] / max(math.cos(a[j] - a[i]), .05) for j in range(i - na // 5, i + na // 5 + 1) for j in [j % na] if math.cos(a[j] - a[i]) > .3) for i in range(na)]) + slack * min(1, k * 6); f = (.5 * np.cos(11 * a + ph[0] + 1.4 * k) + .35 * np.cos(17 * a + ph[1] - 1.2 * k) + .3 * np.cos(6 * a + ph[2])) * folds * k ** 1.3 + .012 * k * np.cos(31 * a + ph[3]); R_ = R_ + np.maximum(f, -.4 * folds) + .10 * np.clip(.10 - z, 0, .1) / .1; V_.append(np.c_[o + dirs * R_[:, None], np.full(na, max(z, floor) + (0 if z > .1 else .004))])
    n = len(zs); Vx = np.concatenate(V_); F = [g for i in range(n - 1) for j in range(na) for p, q in [(i * na + j, i * na + (j + 1) % na)] for g in ((p, p + na, q + na), (p, q + na, q))]; return [smooth(Part(Vx, np.array(F), mat, bake=V), 70)]
def gorilla(): return shroud([(0, .10, 1.72, .22), (0, 0, 1.38, .42), (-.52, .05, 1.25, .20), (.52, .05, 1.25, .20), (-.66, .32, .70, .15), (.66, .32, .70, .15), (0, -.12, .80, .45), (-.35, .1, .30, .24), (.35, .1, .30, .24)], seed=2, folds=.07)
def lionhorse(): return [box(-1.45, -.62, 0, 1.45, .62, .62, 'marble_black', .012, bake=V)] + [q.move(0, 0, .62) for q in shroud([(-.95, 0, .95, .16), (-.75, 0, .72, .22), (-.30, .02, .52, .36), (.35, 0, .50, .38), (.20, .10, .98, .26), (.55, .1, .80, .28), (.90, -.05, .45, .24), (1.05, .05, .22, .16)], seed=5, folds=.06)]
def bagged(h=2.3, r=1.0, seed=0, lit=True):
    """A chandelier in its bag, burning. Hangs from (0, 0, 0)."""
    n = 60; a = np.arange(n) * math.tau / n; g = np.random.default_rng(seed); ph = g.uniform(0, 6, 4); pr = [(.035, -.42), (.05, -.50), (.20, -.66), (.52, -.86), (.86, -1.10), (1.0, -1.42), (.97, -1.80), (.72, -2.14), (.36, -2.34), (.08, -2.42), (.001, -2.44)]; V_ = []
    for q, z in pr: k = min(1, (abs(z) - .42) / 1.0); V_.append(np.c_[np.cos(a) * q * r * (1 + .05 * k * np.cos(13 * a + ph[0]) + .035 * np.cos(8 * a + ph[1] + z)), np.sin(a) * q * r * (1 + .05 * k * np.cos(13 * a + ph[0]) + .035 * np.cos(8 * a + ph[1] + z)), np.full(n, z * h / 2.44)])
    Vx = np.concatenate(V_); F = np.array([f for i in range(len(pr) - 1) for j in range(n) for p, q in [(i * n + j, i * n + (j + 1) % n)] for f in ((p, q + n, p + n), (p, q, q + n))]); b = smooth(Part(Vx, F, 'bag_lit' if lit else 'dust_sheet', bake=V), 70); c = b.V[b.F].mean(1) - [0, 0, -1.4]; fn = np.cross(b.V[b.F][:, 1] - b.V[b.F][:, 0], b.V[b.F][:, 2] - b.V[b.F][:, 0]); b = b if (c * fn).sum() > 0 else b.flip(); return [b, tube([(0, 0, 0), (0, 0, -.46)], .012, 6, 'iron', bake=V), ring(.05, .012, -.45, 14, 'rope', 5)]


def safedoor():
    """Photograph 761: the door of the safe, where the search left it, its hinges sawn through; two bundles of envelopes in rubber bands."""
    P = [box(-.36, -.52, 0, .36, .52, .055, 'safe_grey', .008, bake=V), box(-.31, -.47, .055, .31, .47, .125, 'safe_grey', .010, bake=V)] + [tube([(-.37, y - .07, .06), (-.37, y + .07, .06)], .022, 10, 'steel_worn', bake=V) for y in (-.34, .34)] + [tube([(.31, y, .09), (.345, y, .09)], .016, 9, 'chrome', bake=V) for y in (-.3, -.1, .1, .3)]
    P += [lathe([(0, .050), (.022, .050), (.026, .036), (.052, .030), (.056, .008), (.062, .004), (.062, 0)], 30, 'safe_dial', bake=V).move(-.02, .16, .125), box(.10, .02, .125, .13, .05, .165, 'chrome', .004, bake=V), box(.105, -.12, .150, .127, .05, .170, 'chrome', .006, bake=V)] + [box(-.001, .16 + .038, .129, .001, .16 + .052, .1300, 'jet_white', bake=V).move(.02, -.16, 0).rot('z', 0) if False else box(-.0008, .038, .0302, .0008, .050, .0310, 'jet_white', bake=V).rot('z', k * math.tau / 20).move(-.02, .16, .125) for k in range(20)]
    r = np.random.default_rng(1)
    for bx, by, a in ((.72, -.22, .5), (.86, .18, -.3)):
        E = [box(-.12, -.055, k * .004, .12, .055, k * .004 + .0032, 'envelope_', bake=V).rot('z', r.normal(0, .03)).move(r.normal(0, .003), r.normal(0, .003), 0) for k in range(17)] + [box(x - .003, -.0575, -.001, x + .003, .0575, .0705, 'rubber_band', bake=V) for x in (-.05, .055)]; P += [q.rot('z', a).move(bx, by, 0) for q in E]
    return outward(P, 'safe_dial')
def crate(w=1.75, d=1.55, h=1.25, open_=True):
    """Plywood on battens."""
    P = [box(-w / 2, -d / 2, .10, w / 2, d / 2, .12, 'plywood', bake=V)] + [box(-w / 2, y - .05, 0, w / 2, y + .05, .10, 'plywood', bake=V) for y in (-d / 2 + .06, 0, d / 2 - .06)]
    for s, sk in ((-1, 0), (1, open_)):
        if not sk: P += [box(-w / 2, min(s * d / 2, s * (d / 2 - .015)), .12, w / 2, max(s * d / 2, s * (d / 2 - .015)), h, 'plywood', bake=V)]
        P += [box(min(s * w / 2, s * (w / 2 - .015)), -d / 2, .12, max(s * w / 2, s * (w / 2 - .015)), d / 2, h, 'plywood', bake=V)]
    P += [box(x - .04, e * (d / 2 + .012) - .012, .10, x + .04, e * (d / 2 + .012) + .012, h, 'pine', bake=V) for e in ((-1,) if open_ else (-1, 1)) for x in (-w / 2 + .05, 0, w / 2 - .05)] + [box(e * (w / 2 + .012) - .012, y - .04, .10, e * (w / 2 + .012) + .012, y + .04, h, 'pine', bake=V) for e in (-1, 1) for y in (-d / 2 + .05, 0, d / 2 - .05)]
    return P + [box(-w / 2 - .02, -d / 2 - .02, h, w / 2 + .02, d / 2 + .02, h + .018, 'plywood', bake=V)]
def covered(parts, mat='car_cover', seed=0, na=128, nr=22, cell=.05):
    """A car under its fitted cover: it lies on the roof, the bonnet and the boot and hangs from the shoulders."""
    from scipy.ndimage import grey_dilation, gaussian_filter, map_coordinates
    T = np.concatenate([sub.V[sub.F] for sub in parts]); T = np.concatenate([T.reshape(-1, 3), T.mean(1), *((T[:, i] + T[:, (i + 1) % 3]) / 2 for i in range(3))]); lo = T[:, :2].min(0) - .3; n = np.ceil((T[:, :2].max(0) + .3 - lo) / cell).astype(int); Z = np.zeros(n); np.maximum.at(Z, tuple(((T[:, :2] - lo) / cell).astype(int).T), T[:, 2]); Z = grey_dilation(Z, (7, 7)); Z = np.maximum(Z, gaussian_filter(Z, 1.6)); Z = gaussian_filter(Z, 1.3) + .008
    q = T[(T[:, 2] > .30) & (T[:, 2] < .95), :2]; c = (q.min(0) + q.max(0)) / 2; a = np.arange(na) * math.tau / na; e = np.ptp(q, axis=0) / 2; d = np.c_[np.cos(a) * e[0], np.sin(a) * e[1]]; d /= np.linalg.norm(d, axis=1)[:, None]; sup = ((q - c) @ d.T).max(0); R = np.array([min(sup[j] / (d[i] @ d[j]) for j in range(na) if d[i] @ d[j] > .25) for i in range(na)]) + .02; r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4); V_ = []
    for k in np.linspace(.0001, 1, nr) ** .72: P = c + d * (R * k)[:, None]; z = map_coordinates(Z, ((P - lo) / cell - .5).T, order=1, mode='nearest'); V_.append(np.c_[P, z])
    z1 = np.maximum(V_[-1][:, 2], .62); z1 = np.convolve(np.r_[z1[-3:], z1, z1[:3]], np.ones(7) / 7, 'valid'); V_[-1][:, 2] = z1
    for k in (.08, .22, .42, .64, .84, 1): f = (.5 * np.cos(17 * a + ph[0]) + .35 * np.cos(29 * a + ph[1] + k) + .3 * np.cos(9 * a + ph[2])) * .022 * k; V_.append(np.c_[c + d * (R + .018 * min(1, k * 4) + f)[:, None], z1 * (1 - k) + .035 * k])
    m = len(V_); Vx = np.concatenate(V_); F = np.array([g for i in range(m - 1) for j in range(na) for p, w in [(i * na + j, i * na + (j + 1) % na)] for g in ((p, p + na, w + na), (p, w + na, w))]); return [smooth(Part(Vx, F, mat, bake=V), 55)]


# ---- the Sikorsky S-76C++: 13.2 m of body, four blades 13.4 m across, wheels that fold away. "that heli looks best all black!"
def sikorsky(body='heli_black', stripe='heli_gold', seed=0):
    s = np.array([0, .12, .45, .95, 1.5, 2.05, 2.6, 3.2, 4.0, 5.2, 6.4, 7.2, 7.9, 8.6, 9.4, 10.6, 11.9, 12.7, 13.15]); w = np.array([.04, .32, .74, 1.14, 1.46, 1.74, 1.94, 2.08, 2.14, 2.14, 2.10, 1.92, 1.56, 1.12, .78, .60, .46, .36, .22]); zb = np.array([1.18, 1.02, .84, .70, .62, .58, .56, .55, .55, .55, .57, .66, .90, 1.26, 1.58, 1.84, 2.06, 2.20, 2.30]); zt = np.array([1.24, 1.40, 1.52, 1.62, 1.78, 2.12, 2.42, 2.60, 2.68, 2.70, 2.70, 2.70, 2.69, 2.66, 2.60, 2.52, 2.50, 2.50, 2.48]); M = 44; q = np.unique(np.r_[np.linspace(0, 13.15, 93), .012, .04, .08, .22, .36, .50]); N = len(q) - 1; f = lambda a: np.interp(q, s, a); from scipy.ndimage import gaussian_filter1d as gf; W_, B_, T_ = (np.interp(q, np.linspace(0, 13.15, 93), gf(np.interp(np.linspace(0, 13.15, 93), s, a), 1.6, mode='nearest')) for a in (w, zb, zt)); nose = q < .75; k_ = np.sqrt(np.clip(1 - (1 - q / .75) ** 2, 0, 1)); w0, b0, t0 = (np.interp(.75, q, a) for a in (W_, B_, T_)); m0 = 1.17; W_ = np.where(nose, np.maximum(.004, w0 * k_), W_); B_ = np.where(nose, m0 - np.maximum(.002, (m0 - b0) * k_), B_); T_ = np.where(nose, m0 + np.maximum(.002, (t0 - m0) * k_), T_); t = np.arange(M + 1) / M * math.tau; ct, st = np.cos(t), np.sin(t); e = 2 / 2.7; X = np.sign(ct) * np.abs(ct) ** e; Z = np.sign(st) * np.abs(st) ** e
    V_ = np.stack([W_[:, None] / 2 * X[None] * (1 - .10 * np.clip(Z[None], 0, 1) ** 2), np.repeat((6.6 - q)[:, None], M + 1, 1), (B_ + T_)[:, None] / 2 + (T_ - B_)[:, None] / 2 * Z[None]], 2); P = []; mats = {}
    for i in range(N):
        y = (q[i] + q[i + 1]) / 2
        for j in range(M):
            a = math.degrees((t[j] + t[j + 1]) / 2); side = a if a <= 180 else a - 360; u = min(abs(side), abs(180 - side)) if side >= 0 else -min(abs(side), abs(180 + side)); m = body          # u: degrees above the waist
            if 1.62 < y < 2.62 and u > 26: m = 'pane'
            if 1.15 < y < 1.9 and -34 < u < -12: m = 'pane'
            if 2.72 < y < 3.45 and 6 < u < 47 or 3.62 < y < 4.62 and 8 < u < 45 or 4.80 < y < 5.80 and 8 < u < 45: m = 'cabin'
            if .05 < abs(u + 14) < 4.2 and y > 2.9 and y < 11.6 and m == body: m = stripe
            o = i * (M + 1) + j; mats.setdefault(m, []).extend([(o, o + M + 1, o + M + 2), (o, o + M + 2, o + 1)])
    Vx = V_.reshape(-1, 3); c = np.c_[np.zeros(len(Vx)), Vx[:, 1], np.repeat((B_ + T_) / 2, M + 1)]; du = np.roll(V_, -1, 1) - np.roll(V_, 1, 1); du[:, 0] = V_[:, 1] - V_[:, -2]; du[:, -1] = du[:, 0]; dv = np.gradient(V_, axis=0); n = unit(np.cross(du, dv).reshape(-1, 3)); n = np.where(((n * (Vx - c)).sum(1) < 0)[:, None], -n, n)
    for m, F in mats.items():
        F = np.array(F); g = np.cross(Vx[F][:, 1] - Vx[F][:, 0], Vx[F][:, 2] - Vx[F][:, 0]); F = np.where(((g * n[F[:, 0]]).sum(1) > 0)[:, None], F, F[:, ::-1]); u, inv = np.unique(F, return_inverse=True); P.append(Part(Vx[u], inv.reshape(-1, 3), m, N=n[u], bake=V))
    # the engines on its back, the mast, the fin and the tailplane
    def pod(y0, y1, w, z0, h, m=body, k=1.0): a = np.linspace(0, 1, 15); r_ = np.sin(np.clip(a * math.pi, .10, math.pi - .10)) ** .42; g = grid(lambda u, v: (w / 2 * np.interp(v, a, r_) * np.sign(np.cos(u * math.pi)) * np.abs(np.cos(u * math.pi)) ** .8, y0 + (y1 - y0) * v, z0 + h * np.interp(v, a, r_) * np.sin(u * math.pi) ** .7), 16, 14, m, uv=False, bake=V); g = smooth(g, 60); return g if g.N[:, 2].mean() > 0 else g.flip()
    P += [pod(3.1, -1.8, 1.46, 2.55, .78), tube([(0, 1.35, 3.2), (0, 1.35, 3.92)], .085, 12, 'hub', bake=V), lathe([(0, .16), (.16, .14), (.30, .04), (.30, -.06), (.12, -.12), (0, -.12)], 20, 'hub', bake=V).move(0, 1.35, 3.92)] + [tube([(x_, -.95, 3.05), (x_ * 1.25, -1.75, 3.10)], [.15, .17], 14, 'hollow', bake=V) for x_ in (-.42, .42)]
    def blade(L, c0, m='rotor', droop=.34, n=12):
        o = []
        for sg in (1, -1): g = grid(lambda u, v: (.35 + (L - .35) * u, (v - .28) * c0 * np.where(u > .955, 1 - (u - .955) * 9, 1), sg * .020 * np.sin(math.pi * v) ** .6 - droop * u ** 2), n, 4, m, uv=False, bake=V); g = smooth(g, 60); o.append(g if (g.N[:, 2].mean() > 0) == (sg > 0) else g.flip())
        return o
    a0 = .52 + seed; P += [q_.rot('z', a0 + k * math.tau / 4).move(0, 1.35, 3.96) for k in range(4) for q_ in blade(6.7, .39)]
    fin = extrude([(-5.15, 2.35), (-6.45, 2.35), (-7.12, 4.32), (-6.52, 4.40)], -.075, .075, body, angle=30, bake=V); fin.V = fin.V[:, [2, 0, 1]]; fin.N = None; fin = flat(fin); g = (np.cross(fin.V[fin.F][:, 1] - fin.V[fin.F][:, 0], fin.V[fin.F][:, 2] - fin.V[fin.F][:, 0]) * (fin.V[fin.F].mean(1) - fin.V.mean(0))).sum(); P.append(fin if g > 0 else fin.flip())
    P += [box(-1.53, -6.02, 2.30, 1.53, -5.32, 2.38, body, .03, bake=V)] + [box(s_ * 1.53 - .02, -6.10, 2.10, s_ * 1.53 + .02, -5.28, 2.62, body, .015, bake=V) for s_ in (-1, 1)] + [q_.rot('z', k * math.tau / 4).rot('y', math.pi / 2).move(-.24, -6.78, 3.92) for k in range(4) for q_ in blade(1.22, .17, droop=0, n=5)] + [tube([(-.05, -6.78, 3.92), (-.27, -6.78, 3.92)], .07, 9, 'hub', bake=V)]
    for s_ in (-1, 1): P += at(wheel(.24, .19), s_ * 1.18, -.95) + [tube([(s_ * .80, -.95, .78), (s_ * 1.06, -.95, .30)], .045, 7, 'hub', bake=V)] + at(wheel(.18, .11), s_ * .09, 4.35)
    from . import big
    P = big.struck(P, -3.45, 2.33, 1.35, .20, x=3.0, plate='jet_white')
    return outward(P, 'hub') + [tube([(0, 4.35, .70), (0, 4.35, .20)], .04, 7, 'chrome', bake=V)] + [lathe([(0, 0), (.06, 0), (.05, .05), (0, .07)], 10, 'lamp_red', bake=V).move(0, -6.85, 4.40)]
