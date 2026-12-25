"""Entrance Hall, Cross Hall and Grand Staircase: the way in. Hall and stair from Sam's model; the Cross Hall built to meet it.
In the hall stands every page the Department published, in boxes, 2,500 to a box: a block the size of a bedroom."""
import sys, pathlib, pickle; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib import drawn, stairs; from lib.props import *
DRAFT = '--draft' in sys.argv
sc = Scene('state', density=13 if DRAFT else 22, exposure=2.6); H = 5.32; X0, X1, YS, YN = -12.4, 13.1, -3.1, 3.5
sc.room('entrance', (-7.1, YN, 0), (6.9, 12.2, H), probe=(0, 7.6, 1.7)); sc.room('cross', (X0, YS, 0), (X1, YN, H), probe=(0, .1, 1.7)); sc.room('stair', (6.9, YN, -.2), (13.0, 12.2, 7.0), probe=(9.6, 7.0, 2.2))
# ---- the model
import collections
G = collections.defaultdict(list); skip = 0
for m, c, t in pickle.load(open(WORK / 'zones/hall_model.pkl', 'rb')):
    m = 'drape_lined' if m == 'drape_red' else m
    if m in ('night', 'trim', 'mahogany', 'brass', 'gold', 'bronze', 'marble_black'): t = drawn.cut(t, (-.92, 12.55, .02), (.92, 13.6, 2.95))
    q = t.mean(1); inchand = (m in ('crystal', 'brass', 'candle', 'trim', 'gold', 'bronze')) and len(t) and ((np.hypot(q[:, 0] - 0, q[:, 1] - 7.75) < 1.05) & (q[:, 2] > 2.0) & (q[:, 2] < 5.05)) | ((np.hypot(q[:, 0] - 9.6, q[:, 1] - 4.65) < .95) & (q[:, 2] > 2.0) & (q[:, 2] < 5.5))
    if np.any(inchand): G['chand'].append((m, t[inchand])); t = t[~inchand]
    if m == 'plaster' and len(t):          # its floor: the white squares are marble too; some are missing from the model, so the whole field is laid again below
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fl = (n[:, 2] > .9 * np.linalg.norm(n, axis=1)) & (np.abs(t[:, :, 2]).max(1) < .03)
        if fl.any() and 'Group#217' not in c: G['marble_floor'].append((c, t[fl]))
        t = t[~fl]
    if m == 'marble_floor2' and c == 'Group#425': t = t + [0, 0, .0018]          # or it fights with the white square it lies on
    if len(t): G[m].append((c, t))
lim = {'trim': 190000, 'plaster': 20000, 'drape_lined': 40000, 'gold_silk': 34000, 'iron': 90000, 'brass': 100000, 'mahogany': 20000, 'red_silk': 8700, 'bronze': 7300, 'crystal': 16000}
for m, L in G.items():
    if m == 'chand': continue
    byc = collections.defaultdict(list); [byc[c].append(t) for c, t in L]; tot = sum(len(t) for _, t in L)
    for c, T in byc.items():
        T = np.concatenate(T); tg = None
        if m in lim and tot > lim[m]: tg = max(60, int(len(T) * lim[m] / tot))
        elif len(T) > 6000: tg = 9000 if 'Group#79' in c else 5000
        x = T.reshape(-1, 3).mean(0); room = 'stair' if x[0] > 6.95 else 'entrance'
        for p in drawn.split(T, m, name=c, target=tg, force='vtx' if m in ('drape_lined', 'gold_silk', 'iron', 'brass', 'mahogany', 'red_silk', 'gold') else None, ang=60 if m in ('drape_lined', 'red_silk') else 50 if m in ('brass', 'gold', 'iron', 'bronze') else 32, cell=.45): sc.add(p, room)
# ---- the Cross Hall
E = [((X0, YS), (X1, YS)), ((X1, YS), (X1, YN)), ((X1, YN), (6.9, YN)), ((-7.1, YN), (X0, YN)), ((X0, YN), (X0, YS))]
dS = [(-9.0, 1.5, 3.2), (0, 1.75, 3.35), (9.3, 1.5, 3.2)]; dE, dW = (-.0 - .2, 2.3, 3.5), (-.2, 2.0, 3.5)
hS = [(x - X0 - w / 2, x - X0 + w / 2, 0, h) for x, w, h in dS]; hE = [(dE[0] - YS - dE[1] / 2, dE[0] - YS + dE[1] / 2, 0, dE[2])]; hW = [(YN - dW[0] - dW[1] / 2, YN - dW[0] + dW[1] / 2, 0, dW[2])]; stair_gap = [(X1 - 10.88, X1 - 8.15, 0, 4.4)]
wm = 'plaster'; A = lambda parts, r='cross', **k: sc.add(parts, r, **k)
for (a, b), hs in zip(E, (hS, hE, stair_gap, [], hW)): A(wall(a, b, 0, H, hs, [(H, wm)], depth=.012 if hs is stair_gap else .34))
A(stairs.front(H)); A(stairs.steps() + stairs.floors(), 'stair')
A(polygon([rect(X0, YS, X1, YN)], 0, 'marble_floor')); A(polygon([rect(-6.62, 3.62, 6.62, 11.95)], -.002, 'marble_floor'), 'entrance'); A(polygon([rect(X0, YS, X1, YN)], H, 'ceiling', False))
# a floor of pink and white squares set cornerwise, as in the hall
s = .52; V, F, W2, F2 = [], [], [], []
from math import sqrt
def diamonds():
    P = []
    for i in range(-40, 41):
        for j in range(-40, 41):
            if (i + j) % 2 or i % 2: continue
            cx, cy = i * s / sqrt(2), j * s / sqrt(2) + .2; P.append((cx, cy))
    return P
import cv2
def clip(poly, x0, y0, x1, y1):
    for ax, v, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []; n = len(poly)
        for k in range(n):
            p, q = poly[k], poly[(k + 1) % n]; a, b = (p[ax] - v) * sg, (q[ax] - v) * sg
            if a >= 0: out.append(p)
            if a * b < 0: t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        poly = out
        if not poly: return poly
    return poly
tiles = []; h2 = s / sqrt(2)
for cx, cy in diamonds():
    q = clip([(cx - h2 * .985, cy), (cx, cy - h2 * .985), (cx + h2 * .985, cy), (cx, cy + h2 * .985)], X0 + .3, YS + .3, X1 - .3, YN - .3)
    if len(q) > 2: tiles.append(q)
V, F = [], []
for q in tiles: o = len(V); V += [(x, y, .0015) for x, y in q]; F += [(o, o + i, o + i + 1) for i in range(1, len(q) - 1)]
A(Part(V, F, 'marble_floor2', N=np.tile([0, 0, 1.0], (len(V), 1)), bake='vtx'))
# the long red carpet with its gold border
cw = 2.3; cy = -.2; A(box(X0 + .02, cy - cw / 2, .0, X1 - .02, cy + cw / 2, .016, 'red_carpet', .006, bake='lm')); [A(box(X0 + .02, cy + sg * (cw / 2 - .13) - .045, .012, X1 - .02, cy + sg * (cw / 2 - .13) + .045, .0185, 'gold_border', .002, bake='vtx')) for sg in (-1, 1)]
# a stone saddle in every doorway, or the night shows through the thickness of the wall
for x0, y0, x1, y1 in (*[(x - w / 2 - .02, YS - .37, x + w / 2 + .02, YS + .03) for x, w, _ in dS], (X0 - .47, dW[0] - dW[1] / 2 - .02, X0 + .03, dW[0] + dW[1] / 2 + .02), (X1 - .03, dE[0] - dE[1] / 2 - .02, X1 + .37, dE[0] + dE[1] / 2 + .02), (-.93, 12.86, .93, 13.45)): A(sliced(box(x0, y0, -.05, x1, y1, .006, 'marble_black', .003, skip='z', bake='vtx'), .3))
# base, cornice, pilasters, doorcases
B = base(.24)
for (a, b), hs in zip(E, (hS, hE, stair_gap, [(2.025, 3.275, 0, 2.75)], hW)):          # the fourth has the way down in it
    d = unit(np.array(b, float) - np.array(a, float)); L = float(np.linalg.norm(np.array(b) - np.array(a))); s0 = 0
    for g in sorted(hs) + [(L, L, 0, 0)]:
        aw = .24 if g[1] > g[0] else 0
        if g[0] - aw - s0 > .05: A(along(B, [np.array(a) + d * s0, np.array(a) + d * (g[0] - aw)], False, 0, 'marble_black'))
        s0 = g[1] + aw
    for g in hs:
        if hs is stair_gap or abs(g[1] - g[0] - 1.25) < 1e-6: continue          # that has its marble frame, and the way down its own
        A(place(surround(g[1] - g[0], g[3], .22, .07), a, b, (g[0] + g[1]) / 2))
Cn = crown(1.25); ch = Cn[:, 1].max(); ring = rect(X0, YS, X1, YN); A(along(Cn, ring, True, H - ch, 'trim')); A(blocks(ring, H - ch, Cn, 'trim')); fr = np.array([(0, 0), (.04, 0), (.04, .04), (.055, .05), (.055, .09), (0, .09)]); A(along(fr, ring, True, H - ch - .52, 'trim'))
for x in (-10.9, -7.0, -4.6, -1.75, 1.75, 4.6, 7.4, 11.2): A(place(pilaster(H - ch - .5, .46, .11, 'marble'), *E[0], x - X0))
for y in (YS + .5, YN - .75): A(place(pilaster(H - ch - .5, .46, .11, 'marble'), *E[1], y - YS)); A(place(pilaster(H - ch - .5, .46, .11, 'marble'), *E[4], YN - y))
for x in (12.3, 7.5): A(place(pilaster(H - ch - .5, .46, .11, 'marble'), *E[2], X1 - x))
for x in (-7.6, -11.9): A(place(pilaster(H - ch - .5, .46, .11, 'marble'), *E[3], -7.1 - x))
# the screen of columns and the beam they carry
hb = 4.42; col = column(hb, .30, 'marble')
for x in (-5.75, -4.75, -1.62, 1.62, 4.75, 5.75): A([q.copy().move(x, YN - .02, 0) for q in col])
A([box(-7.1, YN - .28, hb, 6.9, YN + .24, H, 'trim', skip='Z')])
# the ceiling: a long panelled field
for x0, x1 in ((X0 + 1.1, -4.1), (-3.6, 3.6), (4.1, X1 - 1.1)): A(along(small_crown(1.1) * [1, -1] if False else np.array([(0, 0), (.05, 0), (.07, .03), (.10, .035), (.12, .07), (0, .07)]), rect(x0, YS + 1.1, x1, YN - 1.1), True, H - .07, 'trim'))
# tall glasses and settees between the doors; pictures with nothing in them
for x in (-4.6 + 1.42 - .0, 4.6 - 1.42 + .0): pass
for x, w, h in ((-5.8, 1.3, 1.9), (5.8, 1.3, 1.9), (-3.18, 1.25, 1.75), (3.18, 1.25, 1.75)): A(place(picture(w, h, 'gold', .15), *E[0], x - X0, 2.35, .012))
A(place(surround(1.25, 2.75, .2, .06), *E[3], -7.1 + 9.75)); A(place(flat(quad((.625, .02, 0), (-.625, .02, 0), (-.625, .02, 2.75), (.625, .02, 2.75), 'void', bake='vtx')), *E[3], -7.1 + 9.75))
# ---- lights
ch1, pts = chandelier(.62, 1.35, 14, 2); lamps = [((0, 7.75, 5.05), 1.25, .42), ((-6.2, .2, H), 1.0, 1.25), ((6.2, .2, H), 1.0, 1.25), ((9.6, 4.65, 5.55), 1.0, 1.15)]          # low: the light is on the work
if G['chand']:
    byc = collections.defaultdict(list); [byc[m].append(t[t.mean(1)[:, 0] < 5]) for m, t in G['chand']]
    model_ch = []
    for m, T in byc.items():
        T = np.concatenate(T)
        if len(T): p = weld(Part(T.reshape(-1, 3) - [0, 7.75, 5.05], np.arange(len(T) * 3).reshape(-1, 3), m)); p = simplify(p, {'crystal': 26000, 'brass': 9000}.get(m, 2500)); p.bake = 'vtx'; model_ch.append(smooth(p, 30))
    0 and print('model chandelier', [(p.mat, len(p.F), p.V.min(0).round(2), p.V.max(0).round(2)) for p in model_ch])
for i, (at, k, w) in enumerate(lamps):
    room = 'entrance' if i == 0 else 'stair' if i == 3 else 'cross'
    parts = model_ch if i in (0, 3) else ch1; sc.add([q.copy().move(*at) for q in parts], room)
    R = .42 if i in (0, 3) else .5; z = at[2] - 1.35 * .52
    for a in range(6): c, s_ = math.cos(a * math.tau / 6), math.sin(a * math.tau / 6); sc.lamp((at[0] + R * c, at[1] + R * s_, z), tuple(w * v for v in (1.0, .80, .56)), r=.09, glow=.0045)
sc.spot((2.5, 27, 8.5), (-.05, -1, -.30), (980, 1230, 1650), 34, 52, r=.35)                                            # floodlight off the lawn, through the fanlight and the tall windows
# ---- the work: 3.5 million pages, 2,500 to a box, 1,400 boxes, stacked without a gap; as many as are being carried are missing from the far corner of the top
rng = np.random.default_rng(3); from lib.materials import M as mk; mk('boxcard', None, 1, (.84, .835, .82), .88); NX, NY, NZ = 10, 14, 10; PX, PY, PZ = .414, .334, .2705; BX, BY = 0.0, 6.62; HANDS = 14
gone = {(i, j, NZ - 1) for i, j in ((9, 0), (8, 0), (7, 0), (6, 0), (9, 1), (8, 1), (7, 1), (9, 2), (8, 2), (7, 2), (9, 3), (8, 3), (9, 4), (9, 5))}; assert len(gone) == HANDS and NX * NY * NZ == 1400
there = lambda i, j, k: 0 <= i < NX and 0 <= j < NY and 0 <= k < NZ and (i, j, k) not in gone; one = [q if q.N is not None else flat(q) for q in merged(carton())]; pile = {q.mat: ([], [], []) for q in one}; shut = []
for k in range(NZ):
    for j in range(NY):
        for i in range(NX):
            if not there(i, j, k): continue
            D = [np.array(d, float) for d, n in (((-1, 0, 0), (i - 1, j, k)), ((1, 0, 0), (i + 1, j, k)), ((0, -1, 0), (i, j - 1, k)), ((0, 1, 0), (i, j + 1, k)), ((0, 0, 1), (i, j, k + 1))) if not there(*n)]
            if not D: continue          # those inside are there, but nobody sees them
            a = math.pi + rng.normal(0, .0022); M = mat4(rotm('z', a), (BX + (i - (NX - 1) / 2) * PX + rng.normal(0, .0011), BY + (j - (NY - 1) / 2) * PY + rng.normal(0, .0011), k * PZ)); shut.append((BX + (i - (NX - 1) / 2) * PX, BY + (j - (NY - 1) / 2) * PY, k * PZ))
            for q in one:          # only the sides that show, and the lip of the lid over them
                N = q.N @ M[:3, :3].T; V = q.V @ M[:3, :3].T + M[:3, 3]; c = V[q.F].mean(1) - M[:3, 3] - [0, 0, PZ / 2]; f = N[q.F].mean(1); keep = np.zeros(len(q.F), bool)
                for d in D: keep |= (f @ d > .25) | ((c @ d > (.15 if abs(d[1]) else .19 if abs(d[0]) else .125)) & (f @ d > -.2))
                if keep.any(): F = q.F[keep]; u, inv = np.unique(F, return_inverse=True); L = pile[q.mat]; L[2].append(inv.reshape(-1, 3) + sum(map(len, L[0]))); L[0].append(V[u]); L[1].append(N[u])
for m, (V, N, F) in pile.items(): q = Part(np.concatenate(V), np.concatenate(F), m, N=np.concatenate(N)); q.bake = 'vtx'; A(q, 'entrance')
for x, y, z in shut: A(flat(box(x - PX / 2 + .022, y - PY / 2 + .022, z, x + PX / 2 - .022, y + PY / 2 - .022, z + PZ - .012, 'void', skip='z', bake='vtx')), 'entrance') if False else None
A(flat(box(BX - NX * PX / 2 + .024, BY - NY * PY / 2 + .024, 0, BX + NX * PX / 2 - .024, BY + NY * PY / 2 - .024, (NZ - 1) * PZ - .02, 'void', skip='z', bake='vtx')), 'entrance'); print('boxes that show', len(shut), {m: sum(map(len, F)) for m, (V, N, F) in pile.items()})
X_, Y_, Z_ = NX * PX / 2, NY * PY / 2, NZ * PZ; print(f'the block: {2 * X_ / .3048:.2f} x {2 * Y_ / .3048:.2f} x {Z_ / .3048:.2f} feet')
# the lamps on it: a black rail round it under the ceiling, as in a gallery, and three heads to a side
from lib import gallery; RX, RY0, RY1, RZ = 4.25, 3.98, 11.15, 4.72; gallery.rail(sc, [(-RX, RY0), (RX, RY0), (RX, RY1), (-RX, RY1)], RZ, H, 'entrance')
for x, y, tx, ty, tz, k in (*[(d, RY1, d * .55, BY + Y_, 1.15, 34) for d in (-2.6, 0, 2.6)], *[(sg * RX, BY + d, sg * X_, BY + d * .75, 1.15, 34) for sg in (-1, 1) for d in (-2.0, .1, 2.2)], *[(d, RY0, d * .9, BY - Y_, .9, 27) for d in (-1.7, 0, 1.7)]): gallery.head(sc, (x, y, RZ), (tx, ty, tz), k, 'entrance')
# ---- who is here
sc.grid((X0, YS, .1), (X1, 12.2, 4.0), .9)
sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', math.pi) for q in carton()])], 'Hips', (0, .372, -.05)))
P1 = [(-.12, 13.7), (-.12, 12.1), (-1.1, 10.9), (-2.95, 9.6), (-3.1, 5.2), (-3.1, 3.4), (-3.4, 1.1), (-4.6, -.35), (-13.2, -.3)]; P2 = [(-13.2, .25), (-5.2, .35), (-3.95, 1.5), (-3.72, 3.5), (-3.7, 9.4), (-1.4, 11.3), (-.44, 11.75), (-.40, 12.05), (-.40, 13.7)]
P3 = [(.10, 13.7), (.10, 12.1), (1.2, 10.9), (2.95, 9.6), (3.1, 5.2), (3.1, 3.4), (3.4, 1.1), (4.6, -.25), (13.9, -.3)]; P4 = [(13.9, .15), (5.2, .3), (3.95, 1.5), (3.72, 3.5), (3.7, 9.5), (1.4, 11.2), (.34, 11.75), (.30, 12.05), (.30, 13.7)]
P5 = [(.40, 13.7, 0), (.40, 12.1, 0), (.46, 11.7, 0), (2.2, 11.2, 0), (4.35, 8.9, 0), (5.1, 7.95, 0), (5.95, 7.8, 0), (6.11, 7.8, 0), (6.21, 7.8, 0), (6.31, 7.8, .045), (7.43, 7.8, .549), (7.53, 7.8, .594), (7.63, 7.8, .594), (8.1, 7.72, .594), (8.45, 7.3, .594), (8.45, 6.68, .594), (8.45, 6.58, .594), (8.45, 6.48, .639), (8.45, 5.04, 1.283), (8.45, 4.94, 1.328), (8.45, 4.84, 1.328), (8.75, 4.38, 1.328), (10.35, 4.35, 1.328), (10.75, 4.70, 1.328), (10.75, 4.82, 1.328), (10.75, 4.92, 1.328), (10.75, 5.02, 1.373), (10.75, 10.31, 3.778), (10.75, 10.41, 3.823), (10.75, 10.51, 3.823), (10.5, 11.1, 3.823), (8.8, 11.15, 3.823), (8.45, 10.8, 3.823), (8.45, 10.55, 3.823), (8.45, 10.456, 3.823), (8.45, 10.35, 3.871), (8.45, 6.2, 5.746), (8.45, 5.5, 5.80)]          # women, up the stairs and into the dark; none comes down
CLIMB = [((6.21, 7.8, 0), (7.53, 7.8, .594), 4), ((8.45, 6.58, .594), (8.45, 4.94, 1.328), 5), ((10.75, 4.92, 1.328), (10.75, 10.41, 3.823), 17), ((8.45, 10.456, 3.823), (8.45, 6.2, 5.746), 13.07)]          # its flights: from, to, how many steps
sc.extra['paths'] = [dict(pts=p, loop=False) for p in (P1, P2, P3, P4, P5)]; sc.extra['paths'][4]['climb'] = CLIMB; fig = lambda b, c, x, y, r, **k: sc.figs.append(dict(b=b, c=c, p=[round(float(x), 3), round(float(y), 3), 0], r=round(float(r), 3), **k))
men, women = ['m_suit', 'm_heavy', 'm_service'], ['f_slacks', 'f_maid', 'f_dress', 'f_coat', 'f_wavy']; al = men + women
for i in range(HANDS // 2): fig(al[(i * 3) % 8], 'carry2' if i % 3 else 'carry1', 0, 0, 0, on=0, s=round((i + rng.uniform(-.25, .25)) / (HANDS // 2), 3) % 1, held='box', sp=.92 + .06 * (i % 3))
for i in range(4): fig(al[(i * 5 + 1) % 8], ('walk2', 'walk4', 'walk3')[i % 3], 0, 0, 0, on=1, s=round((i + rng.uniform(-.3, .3)) / 4, 3) % 1)
for i in range(HANDS // 2): fig(al[(i * 5 + 2) % 8], 'carry2' if i % 2 else 'carry1', 0, 0, 0, on=2, s=round((i + rng.uniform(-.25, .25)) / (HANDS // 2), 3) % 1, held='box', sp=.9 + .05 * (i % 3))
for i in range(4): fig(al[(i * 7 + 3) % 8], ('walk4', 'walk2', 'walk3')[i % 3], 0, 0, 0, on=3, s=round((i + rng.uniform(-.3, .3)) / 4, 3) % 1)
for i in range(10): fig(women[(i * 2) % 5], ('walk2', 'walk3', 'walk4')[i % 3], 0, 0, 0, on=4, s=round((i + rng.uniform(-.12, .12)) / 10, 3) % 1, sp=.57)
for b, c, x, y, r in (('m_suit', 'stand2', -5.3, 8.2, -1.75), ('m_heavy', 'phone', 5.3, 5.2, 1.2), ('f_coat', 'wait4', -5.6, 6.9, -1.35), ('f_maid', 'wipe', -3.35, YS + .62, math.pi), ('f_wavy', 'tidy', -2.50, 7.3, -math.pi / 2), ('m_suit', 'wait2', -5.1, 5.6, -1.25), ('m_suit', 'stand1', 7.9, 1.9, .9), ('f_slacks', 'wait2', -8.4, 1.9, -2.4), ('m_suit', 'stand3', 12.2, -2.0, 1.3), ('m_heavy', 'stand2', 12.2, 1.6, 1.8)): fig(b, c, x, y, r)
sc.extra['floorz'] = 0.0
if DRAFT:
    k = collections.Counter()
    for p in sc.parts: k[p.mat, p.bake] += len(p.F)
    print(k.most_common(14))
sc.walkbox(X0, YS, X1, YN); sc.walkbox(-7.1, YN - .1, 6.9, 12.2); sc.walkbox(X0 - .6, dW[0] - dW[1] / 2, X0 + .1, dW[0] + dW[1] / 2); sc.walkbox(X1 - .1, dE[0] - dE[1] / 2, X1 + .6, dE[0] + dE[1] / 2)
[sc.walkbox(x - w / 2, YS - .6, x + w / 2, YS + .1) for x, w, _ in dS]; [sc.blockdisc(x, YN - .02, .36) for x in (-5.75, -4.75, -1.62, 1.62, 4.75, 5.75)]
sc.walkbox(-.88, 12.0, .88, 13.5); sc.walk([(6.1, 6.95), (7.6, 6.95), (7.6, 8.7), (6.1, 8.7)], 0, .594, ((6.21, 7.8), (7.53, 7.8))); sc.walkbox(7.5, 6.5, 9.25, 8.7, .594); sc.walk([(7.6, 4.85), (9.25, 4.85), (9.25, 6.65), (7.6, 6.65)], 1.328, .594, ((8.4, 4.94), (8.4, 6.58))); sc.walkbox(7.55, 3.75, 11.7, 5.0, 1.328); sc.walk([(9.55, 4.85), (11.7, 4.85), (11.7, 10.5), (9.55, 10.5)], 1.328, 3.823, ((10.5, 4.92), (10.5, 10.41))); sc.walkbox(7.55, 10.35, 11.7, 11.9, 3.823)
sc.walk([(7.55, 6.4), (9.40, 6.4), (9.40, 10.6), (7.55, 10.6)], 3.823, 5.656, ((8.45, 10.456), (8.45, 6.4))); sc.extra['dusk'] = [7.3, 9.5, 10.15, 8.1, 3.9]; sc.extra['ports'] = [dict(box=[7.4, 6.0, 9.45, 8.1], to='second', at=[-1.7, .0, 6.6, -math.pi / 2]), dict(box=[-10.4, 2.75, -9.1, 3.6], to='ground', at=[-19.2, .75, -4.9, -math.pi / 2])]
sc.walkbox(-10.35, 3.2, -9.15, 3.75); sc.spawn = [-3.35, 11.95, 0, -2.5327]          # beside the door, out of the way, the block corner on
sc.finish(spp=32 if DRAFT else 256, vspp=96 if DRAFT else 448)
if not getattr(sc, 'dry', False): from flush import flush; flush('state')          # the marble goes on under its pink squares, and so must the light
