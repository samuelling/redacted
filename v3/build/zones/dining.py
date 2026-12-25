"""The State Dining Room, stretched until 504 can sit down to it: the review."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, head; from lib import materials as MT
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(504)
X1, X0, Y0, Y1, H = -12.75, -58.6, -8.4, 8.0, 6.3; sc = Scene('dining', density=9 if DRAFT else 17, exposure=2.0); sc.room('dining', (X0, Y0, 0), (X1, Y1, H), probe=(-24, -.2, 2.4)); sc.room('far', (X0, Y0, 0), (-40, Y1, H), probe=(-50, -.2, 2.4)); sc.room('place', (X0, -4.3, 0), (-55.3, .1, H), probe=(-55.9, -2.1, 1.30))          # the head of one table has a name of its own
o = rect(X0, Y0, X1, Y1); B = 5.6; nb = 8; wx = [X0 + .53 + B / 2 + i * B for i in range(nb)]; win = [(x - X0 - .8, x - X0 + .8, .55, 4.65) for x in wx]; door = [(-.2 - Y0 - 1.0, -.2 - Y0 + 1.0, 0, 3.5)]
holes = {0: win, 1: door}; sc.add(shell(o, H, holes=holes, floor='parquet', wallm='trim', dado=.95, cornice=crown(1.35), depth=.4))
E = edges(o)
for i, x in enumerate(wx):
    w = window(1.6, .55, 4.65, swagm='drape_gold'); sc.add(place(w, *E[0], x - X0))
    if abs(x - wx[-1]) < 99: sc.add(place(panel(3.0, 3.0, 'trim', .035, .09), *E[2], X1 - x, 2.75)); sc.add(place(picture(1.5, 2.1, 'gold', .17), *E[2], X1 - x, 2.75, .02))
for i in range(nb + 1):
    x = min(max(X0 + .53 + i * B, X0 + .3), X1 - .3); sc.add(place(pilaster(H - .95, .52, .13, 'trim'), *E[0], x - X0)); sc.add(place(pilaster(H - .95, .52, .13, 'trim'), *E[2], X1 - x))
for y in (Y0 + .4, -3.6, 3.2, Y1 - .4): sc.add(place(pilaster(H - .95, .52, .13, 'trim'), *E[1], y - Y0)); sc.add(place(pilaster(H - .95, .52, .13, 'trim'), *E[3], Y1 - y))
sc.add(place(surround(2.0, 3.5, .22, .07), *E[1], -.2 - Y0))
# the mantel at the far end, its blessing struck out, and the picture over it
MW, MH, OW, OH, MD = 3.10, 1.78, 1.50, 1.10, .42; FY = MD - .05
def chimneypiece():
    """The great white mantel: plinths, panelled piers, scrolled consoles, a deep frieze for the words, a dentilled shelf."""
    m = 'marble'; w = MW / 2; o = []
    for s_ in (-1, 1):
        a, b = sorted((s_ * (OW / 2 + .02), s_ * (w - .06))); o += [box(a, 0, .15, b, MD - .08, MH - .50, m, .005), box(a - .035, 0, 0, b + .035, MD - .04, .15, m, .010), box(a - .012, 0, .15, b + .012, MD - .065, .175, m, .006)]; o.append(place(panel(b - a - .16, MH - .50 - .33, m, .016, .035), (0, 0), (1, 0), (a + b) / 2, .20 + (MH - .50 - .22) / 2, MD - .08))
        sc_ = [(0, 0), (0, -.42), (.022, -.42), (.045, -.405), (.052, -.375), (.040, -.345), (.034, -.30), (.040, -.24), (.058, -.17), (.085, -.11), (.115, -.065), (.140, -.045), (.155, -.020), (.155, 0)]; x0, x1 = (a + b) / 2 - .085, (a + b) / 2 + .085; n = len(sc_); V = [(x, MD - .055 + y, MH - .135 + z) for x in (x0, x1) for y, z in sc_]; F = [(k, k + 1, n + k + 1) for k in range(n - 1)] + [(k, n + k + 1, n + k) for k in range(n - 1)]; q = smooth(Part(V, F, m, bake='vtx'), 40); c_ = q.V.mean(0) - [0, .08, 0]; (np.einsum('ij,ij->i', face_normals(q.V, q.F), q.V[q.F].mean(1) - c_).sum() < 0) and q.flip(); o.append(q)
        for x, f_ in ((x0, -1), (x1, 1)): cp = polygon([[(y, z) for y, z in sc_]], 0, m, bake='vtx'); q = Part(np.c_[np.full(len(cp.V), x), MD - .055 + cp.V[:, 0], MH - .135 + cp.V[:, 1]], cp.F, m, bake='vtx'); q = flat(q); (q.N[:, 0].mean() * f_ < 0) and q.flip(); o.append(q)
    o += [box(-w + .06, 0, OH + .10, w - .06, FY, MH - .13, m, .004), box(-OW / 2 - .02, 0, OH, OW / 2 + .02, MD - .08, OH + .10, m), box(-w - .10, 0, MH - .055, w + .10, MD + .16, MH, m, .012), quad((OW / 2, .062, 0), (-OW / 2, .062, 0), (-OW / 2, .062, OH), (OW / 2, .062, OH), 'marble_black'), box(-w - .15, 0, 0, w + .15, MD + .55, .028, 'marble_black', .005)]
    for s_ in (-1, 1): o.append(quad(*((s_ * OW / 2, .012, 0), (s_ * OW / 2, .012, OH), (s_ * OW / 2, MD - .08, OH), (s_ * OW / 2, MD - .08, 0))[::s_], 'marble_black', bake='vtx'))
    o.append(quad((-OW / 2, .012, OH), (OW / 2, .012, OH), (OW / 2, MD - .08, OH), (-OW / 2, MD - .08, OH), 'marble_black', bake='vtx')); pr = [(0, 0), (.016, .008), (.024, .030), *ogee(.024, .030, .085, .075), (.10, .078), (0, .078)]; x = w - .06; o.append(sweep(pr, [(x, 0, MH - .133), (x, FY, MH - .133), (-x, FY, MH - .133), (-x, 0, MH - .133)], mat=m, bake='vtx', caps=False)); k = int(2 * x / .062); o += [box(-x + .02 + i * (2 * x - .04) / k, FY, MH - .172, -x + .02 + i * (2 * x - .04) / k + .034, FY + .026, MH - .134, m, skip='y', bake='vtx') for i in range(k)]; o.append(box(-x, FY, MH - .182, x, FY + .010, MH - .172, m, skip='y', bake='vtx'))
    o.append(sweep(architrave(.10, .035), dense([(-OW / 2, MD - .08, 0), (-OW / 2, MD - .08, OH), (OW / 2, MD - .08, OH), (OW / 2, MD - .08, 0)], .3), mat=m, up=(0, 1, 0), bake='vtx', flip=True))
    return o
sc.add(place(chimneypiece(), *E[3], Y1 + .2)); sc.add(place([q for q in picture(2.0, 2.75, 'gold', .24)], *E[3], Y1 + .2, 3.45, .02))
# John Adams's words, cut in the frieze as they are in the house, and struck out as they are not
WORDS = ('I PRAY HEAVEN TO BESTOW THE BEST OF BLESSINGS ON THIS HOUSE', 'AND ALL THAT SHALL HEREAFTER INHABIT IT', 'MAY NONE BUT *HONEST AND *WISE *MEN EVER RULE UNDER THIS ROOF')
import bpy
def lettering(t, size):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.resolution_u = 3; c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', check_existing=True); ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); p = from_blender(me, 'label', uv=False); bpy.data.objects.remove(ob); return p
size = .0655
for row, line in enumerate(WORDS):
    x = 0; L = []
    for t in line.split():
        cut = t[0] == '*'; p = lettering(t.strip('*'), size); w = p.V[:, 0].max() - p.V[:, 0].min()
        if cut: L.append(flat(box(x - .006, 0, -.012, x + w + .009, .004, size * .74, 'void')))
        else: p.V = np.c_[p.V[:, 0] - p.V[:, 0].min() + x, np.full(len(p.V), .0018), p.V[:, 1]]; p.F = p.F[:, ::-1]; p.mat = 'label'; L.append(flat(p))
        x += w + .0225
    for p in L: p.V[:, 0] = -(p.V[:, 0] - (x - .0225) / 2); p.F = p.F[:, ::-1]; p.bake = 'vtx'; p.V[:, 1] += FY + .001; smooth(p, 5)
    sc.add(place(L, *E[3], Y1 + .2, MH - .272 - row * .088))
# a picture light
sc.spot((X0 + 4.3, -.2, H - .25), (-4.0, 0, -3.9), (38, 28.5, 17.8), 10, 19, r=.05)
# three chandeliers, turned low
for x in (-22, -35.7, -49.4): c, pts = chandelier(1.25, 1.9, 22, 2, metal='gold', sparse=1.2); sc.add([q.move(x, -.2, H) for q in c]); [sc.lamp((x + .9 * math.cos(a), -.2 + .9 * math.sin(a), H - 1.0), (1.3, .98, .62), r=.2, glow=.004) for a in np.arange(4) * math.tau / 4 + .4]
# ---- the tables
N = 63; P = .62; TL = N * P + .5; xc = X1 - 3.6 - TL / 2; ys = [-.2 + d for d in (-5.7, -1.9, 1.9, 5.7)]
sc.kind('chair', ballroom_chair(), [ballroom_chair(far=1), ballroom_chair(far=2)], dist=(5, 14)); sc.kind('place', setting(), [setting(1), setting(2)], dist=(4.5, 13)); sc.kind('place_', setting(0, False), [setting(1, False), setting(2, False)], dist=(4.5, 13)); c0, fl = candelabrum(); sc.kind('candles', c0, [candelabrum(far=1)[0], candelabrum(far=2)[0]], dist=(6, 18)); sheets(sc); cartons(sc); sc.kind('ream', ream(), [ream()], dist=(9,)); lag = []
for ti, y in enumerate(ys):
    cloth = [q.move(xc, y, 0) for q in clothed_table(TL, 1.35, seed=ti)]; sc.add(cloth); end = cloth if ti == 1 else end if ti else None; sc.blockbox(xc - TL / 2 - .05, y - 1.05, xc + TL / 2 + .05, y + 1.05)
    for i in range(18):
        x = xc - TL / 2 + .9 + i * (TL - 1.8) / 17; a = rng.normal(0, .06); sc.put('candles', mat4(rotm('z', a), (x, y, .76))); sc.lamp((x, y, .76 + .47), (.92, .56, .26), r=.05, range=14, glow=.0022)
    for k in range(N):
        x = xc + (k - (N - 1) / 2) * P
        for side in (-1, 1):
            r = 0 if side < 0 else math.pi; R = rotm('z', r + rng.normal(0, .02)); py = y + side * .88; b = cast.ALL[int(rng.integers(8))]; j = rng.normal(0, .012)
            sc.put('chair', mat4(R, (x + j, py + side * .02, 0)), tint=(1, 1, 1)); ream_ = rng.random() < .55; sc.put('place_' if ream_ else 'place', mat4(R, (x, y + side * .47, .76))); clip = 'strike' if rng.random() < .8 else 'strike2'
            sc.fig(b, clip, x + j, py, r, ph=round(((k * .012 + ti * .05) % 1), 4), k=round(.97 + .05 * rng.random(), 3), frame=20 * int(rng.integers(3)))
            f = lambda dx, dy, dz, a, kind='sheet0': sc.put(kind, mat4(R @ rotm('z', a), np.array([x, y + side * .47, .76]) + rotm('z', r) @ np.array([dx, dy, dz])), tint=(1, .985, .95), seed=rng.random())
            f(.0, -.02, .021, rng.normal(0, .05)); n = int(rng.integers(1, 5)); [f(-.20 + rng.normal(0, .012), .25 + rng.normal(0, .02), .002 + .0012 * q, rng.normal(0, .12), f'sheet{int(rng.integers(3))}') for q in range(n)]
            if ream_: sc.put('ream', mat4(R @ rotm('z', rng.normal(0, .08)) @ np.diag([1, 1, rng.uniform(.5, 3.2)]), np.array([x, y + side * .47, .76]) + rotm('z', r) @ np.array([.12, .30, 0])))
# at the end of one of them a place is laid for nobody: a page of the household's budget, a bar of glass across one line of it, a lamp to read it by
MT.M('budget', None, 1, (1, 1, 1), .85, trans=.2, two=1, uv=1); MT.M('budgetbar', None, 1, (1, 1, 1), .05, coat=1.0, flags=1, uv=1); MT.M('rodend', None, 1, (.42, .52, .47), .04, flags=1); MT.M('bankglass', None, 1, (.004, .070, .030), .07, coat=1.0, emit=(.0015, .024, .0095), flags=3); MT.M('banklit', None, 1, (.95, .93, .88), .5, emit=(5.2, 4.1, 2.5), flags=3); MT.M('flex', None, 1, (.055, .042, .030), .8); MT.M('jacket', 'poplin', .16, (.030, .036, .060), .95, nrm=.7, sheen=.25); MT.M('lining', None, 1, (.15, .022, .034), .38, sheen=.3); MT.M('horn', None, 1, (.022, .016, .012), .3); MT.BAKE.update(budget=[.80, .78, .72], budgetbar=[.74, .74, .68])
for k in ('sheet0', 'sheet1', 'sheet2'):          # the loose sheets of the last seat are out of its way, on the floor
    for i, (m, *r_) in enumerate(sc.inst[k]):
        if abs(m[0, 3] + 55.55) < .12 and abs(m[1, 3] - ys[1] + .22) < .12: m[:3, 3] = (-56.32 + .011 * i % .05, -3.12 + .017 * i % .06, .014 + (m[2, 3] - .76))
head.lay(sc, -55.745, ys[1], .76, WORK / 'fonts', end, (-57.4, -2.62), (-56.90, -2.72), math.radians(-55), WORK / 'zones/jacket.pkl'); sc.extra['lean'] = dict(z=.785, x=[-55.885, -55.605], y=[ys[1] - .216, ys[1] + .216], q=[-55.832, ys[1] + .148], r=1.25); sc.extra['pics'] = dict(budget=dict(src=['dining/budget'], mode=1), budgetbar=dict(src=['dining/bar'], mode=1, rod=1))
# what has been done lies under the tables' ends and along the walls
D = Drift(X0, Y0, X1, Y1)
for i in range(700 if DRAFT else 1900):
    t = rng.random()
    if t < .55: x, y = rng.uniform(xc - TL / 2, xc + TL / 2), ys[int(rng.integers(4))] + rng.choice([-1, 1]) * rng.uniform(1.15, 1.75)
    elif t < .8: x, y = xc - TL / 2 - rng.uniform(.1, 2.3), rng.uniform(Y0 + .4, Y1 - .4)
    else: x, y = rng.uniform(X0 + .4, X1 - .4), rng.choice([Y0 + rng.uniform(.3, .8), Y1 - rng.uniform(.3, .8)])
    M = D.lay(x, y, rng.uniform(0, math.tau)); M is not None and sc.put(f'sheet{int(rng.choice(5, p=(.45, .2, .12, .11, .12)))}', M, tint=(1, .985, .95))
def stack(x, y, yaw, n):
    for i in range(n): sc.put('carton' if rng.random() < .85 else 'carton2', mat4(rotm('z', yaw + rng.normal(0, .04)), (x + rng.normal(0, .02), y + rng.normal(0, .02), i * .270)), tint=(1, .98, .92))
for i, x in enumerate(np.arange(X0 + 1.2, X1 - 1, .47)):
    k = (x - X0 - .53) % B
    if not .5 < k < B - .5: continue
    if rng.random() < .82: stack(x, Y1 - .33, 0, int(rng.integers(1, 6)))
    if 1.9 < k < 3.7 and rng.random() < .3: continue
    if rng.random() < .55 and not 1.7 < k < 3.9: stack(x, Y0 + .33, math.pi, int(rng.integers(1, 5)))
# the staff
sc.grid((X0, Y0, .2), (X1, Y1, 4.4), 1.5); sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', math.pi) for q in carton()])], 'Hips', (0, .372, -.05)))
a = [(xc + (TL / 2 + .9), ys[i] + 1.9) for i in range(3)]; b_ = [(xc - (TL / 2 + .9), ys[i] + 1.9) for i in range(3)]; L0, L1 = xc - TL / 2 - .9, xc + TL / 2 + .9; ym = -.2
sc.extra['paths'] = [dict(pts=[(-11.5, ym), (L1, ym), (L0, ym), (L0, ym + 3.8), (L1, ym + 3.8), (L1 + .9, ym + .5), (-11.5, ym + .4)], loop=False), dict(pts=[(-11.5, ym - .3), (L1 + .8, ym - .5), (L1, ym - 3.8), (L0, ym - 3.8), (L0, Y0 + .9), (L1, Y0 + .9), (L1 + 1.2, ym - 1), (-11.5, ym - .5)], loop=False)]
for p in (0, 1):
    for i in range(9): sc.fig(cast.ALL[(i * 3 + p) % 8], 'carry2' if i % 3 else 'walk2', 0, 0, 0, ghost=False, on=p, s=round((i + rng.uniform(-.2, .2)) / 9, 3) % 1, sp=.8 + .06 * (i % 3), **({'held': 'box'} if i % 3 else {}))
for x, y, r in ((-14.0, 1.6, 1.7), (-14.0, -2.2, 1.45), (L0 - 1.0, 3.3, -1.5), (L0 - 1.0, -3.7, -1.7), (-30, Y1 - .95, math.pi), (-44, Y1 - .95, math.pi), (-26, Y0 + .95, 0), (-48, Y0 + .95, 0)): sc.fig('m_suit' if y > 0 else 'm_heavy', 'stand0', x, y, r)
# moonlight off the lawn through the south windows
sc.sun((.32, 1, -.62), (.10, .15, .26), soft=.02)
sc.walkbox(X0 + .05, Y0, X1, Y1); sc.walkbox(X1 - .05, -1.2, X1 + .5, .8); sc.extra['floorz'] = 0.0; sc.spawn = [-13.6, -.2, 0, math.pi / 2]
print('seated', sum(f['c'].startswith('strike') for f in sc.figs))
sc.finish(spp=24 if DRAFT else 96, vspp=64 if DRAFT else 256, ispp=96 if DRAFT else 256)
