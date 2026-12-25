"""The East Room: a ballroom with 2,766 pieces of furniture hung from its ceiling, one for every search photograph that shows such a thing, all facing the door.
A white sheet closes the far wall, where the room is torn open; the lamps of the building site stand behind it. Red light in the bake is the sheet's, green the lamps'."""
import sys, pathlib, json, pickle, collections; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, hang as HG, catalog as K, hung; from lib.materials import M as mk, MATS
DRAFT = '--draft' in sys.argv; X0, X1, YH, H = HG.X0, HG.X1, HG.YH, HG.H; HW = WORK / 'hang'; rng = np.random.default_rng(2766); MR = .7152 / .2126; YS = 3.4          # where the slit in the sheet is
sc = Scene('ball', density=9 if DRAFT else 15, exposure=1.0); sc.baker = WORK / 'bake/bake_12' if (WORK / 'bake/bake_12').exists() else BAKE; sc.room('ball', (X0, -YH, 0), (X1, YH, H), probe=(28.5, 0, 1.7))
mk('ballfloor', 'parquet', 1.7, (.30, .20, .145), .50, nrm=.35, coat=1.0, floor=1); mk('bigsheet', None, 1, (.86, .87, .88), .8, two=1); mk('sitelight', None, 1, (1, 1, 1), 1, 0, emit=(1, 1, 1), flags=2); mk('truss', None, 1, (.030, .030, .031), .5, .3); mk('panelwhite', None, 1, (.84, .84, .83), .7); mk('text_', None, 1, (1, 1, 1), .7, uv=1)
# ---- the room, larger than it was
o = rect(X0, -YH, X1, YH); E = edges(o); WX = (17.6, 23.3, 29.0, 34.7, 40.4); wn = lambda e: [(abs(x - (X0 if e == 0 else X1)) - 1.0, abs(x - (X0 if e == 0 else X1)) + 1.0, .5, 9.2) for x in WX]
sc.add(shell(o, H, holes={0: wn(0), 2: wn(2), 3: [(YH + .2 - 1.15, YH + .2 + 1.15, 0, 3.5)], 1: [(.02, 2 * YH - .02, 0, H - .1)]}, floor='ballfloor', wallm='trim', dado=1.1, cornice=crown(2.3), depth=.45), 'ball')
for e in (0, 2): [sc.add(place(window(2.0, .5, 9.2, swagm='drape_gold', panes=(3, 10)), *E[e], abs(x - (X0 if e == 0 else X1))), 'ball') for x in WX]
for x in (14.7, 20.45, 26.15, 31.85, 37.55, 42.6): [sc.add(place(pilaster(H - 1.55, .85, .20, 'trim'), *E[e], abs(x - (X0 if e == 0 else X1))), 'ball') for e in (0, 2)]
for y in (-11.1, -6.9, -2.9, 2.5, 6.9, 11.1): sc.add(place(pilaster(H - 1.55, .85, .20, 'trim'), *E[3], YH - y), 'ball')
sc.add(place(surround(2.3, 3.5, .24, .08), *E[3], YH + .2), 'ball'); g_ = rect(X0 + .02, -YH + .02, X1, YH - .02); sc.add([along(small_crown(1.4), g_, True, H - 1.62, 'gold'), along(chair(1.0), g_, True, 10.35, 'gold')], 'ball')
# the grid under the ceiling that carries the cables
for i in range(13): y = -12 + 2 * i; b = box(X0 + .1, y - .04, HG.GRID, X1 - .1, y + .04, HG.GRID + .20, 'truss', bake='vtx'); sc.add(smooth(subdivide(b, 2.2)), 'ball')
for i in range(15): x = X0 + 1 + 2 * i; b = box(x - .04, -YH + .1, HG.GRID + .02, x + .04, YH - .1, HG.GRID + .18, 'truss', bake='vtx'); sc.add(smooth(subdivide(b, 2.2)), 'ball')
# ---- the sheet: two lengths that lie one over the other, pushed apart at the slit
r_ = np.random.default_rng(4); FR = [(r_.uniform(.7, 3.2), r_.uniform(0, 6.28), r_.uniform(-.25, .25), r_.uniform(.012, .035)) for _ in range(9)]
def cloth(y, z): t = np.clip(1 - z / H, 0, 1); a = sum(k * np.sin(y * f + p + s * z) for f, p, s, k in FR); return (a * (.35 + 1.1 * t) + .16 * np.sin(math.pi * np.clip(z / H, 0, 1)) * (1 + .3 * np.sin(y * .5)) + .05 * np.exp(-z / .25) * np.sin(y * 7 + 2 * np.sin(y)))
def length(y0, y1, x, side, nu, nv):
    def f(u, v): y = y0 + (y1 - y0) * u; z = H * v ** 1.25; k = np.exp(-((u if side > 0 else 1 - u) * (y1 - y0) / 1.5) ** 1.5) * np.clip(1 - z / 3.4, 0, 1) ** .8; q = 1.05 * k; return x + cloth(y, z) * .9 - .20 * k * np.sin(np.clip(u if side > 0 else 1 - u, 0, .3) / .3 * math.pi * 3), y + side * q, z + .02 * np.sin(y * 9) * (z < .3)
    p = grid(f, nu, nv, 'bigsheet', uv=False, bake='lm'); p.UV = None; p = smooth(p, 80); return p if p.N[:, 0].mean() < 0 else p.flip()
sc.add([length(YS - .12, YH, X1 - .34, 1, 70, 60), length(-YH, YS + .12, X1 - .52, -1, 120, 60)], 'ball'); q = quad((X1 - .015, YS + 1.6, -.02), (X1 - .015, YS - 1.6, -.02), (X1 - .015, YS - 1.6, 4), (X1 - .015, YS + 1.6, 4), 'sitelight', bake='none'); q = q if smooth(q).N[:, 0].mean() < 0 else q.flip(); q.bake = 'vtx'; sc.add(smooth(q), 'ball')
S = np.load(HW / 'sheet.npy'); S = S / np.percentile(S, 95); S = np.clip(S, 0, 1.15); LOWEST = .34; S = LOWEST + (1 - LOWEST) * S; YY = np.linspace(YH, -YH, S.shape[1]); ZZ = np.linspace(H, 0, S.shape[0])[:, None]
S = S * (.80 + .20 * np.exp(-((ZZ - 6.5) / 8) ** 2)) * (1 - .10 * np.abs(YY / YH) ** 3)          # brightest in the middle
seam = np.zeros(S.shape[1]); [seam.__iadd__(np.exp(-((YY - y) / .035) ** 2)) for y in np.arange(-YH + 4.03, YH, 4.03)]; S = S * (1 - .30 * np.clip(seam, 0, 1)); L0 = 1.0
ny, nz = 11, 8
for i in range(ny):
    for j in range(nz): y0, y1 = -YH + 2 * YH * i / ny, -YH + 2 * YH * (i + 1) / ny; z0, z1 = H * j / nz, H * (j + 1) / nz; a = (YY < y1) & (YY >= y0); b = (ZZ[:, 0] < z1) & (ZZ[:, 0] >= z0); l = float(S[np.ix_(b, a)].mean()) * L0; sc.panel((X1 - .72, (y0 + y1) / 2, (z0 + z1) / 2), (0, 0, (z1 - z0) / 2), (0, (y1 - y0) / 2, 0), (l * MR, 0, 0), range=80)
sc.panel((X1 - .60, YS, 1.25), (0, 0, 1.2), (0, .55, 0), (6.5 * MR, 0, 0), range=60)          # the slit
# ---- the furniture
L, R = pickle.load(open(HW / 'layout.pkl', 'rb')); C = hung.CODE; LO = np.load(HW / 'lods.npz'); LV = np.geomspace(.015, .86, 18); [mk(f'hl{i:02d}', None, 1, (float(g),) * 3, .8) for i, g in enumerate(LV)]; mk('hshade', None, 1, (.72,) * 3, .9, trans=.5, flags=3); mk('hglass', None, 1, (.5,) * 3, .1, flags=1); META, CMB, order = {}, {}, {}
def lum3(c): return c @ np.array([.2126, .7152, .0722])
for src in sorted({str(t['src']) for t in L}): z = np.load(HW / f'fine/{src}.npz'); META[src] = json.loads(str(z['meta']))
for i, t in enumerate(L):
    src = str(t['src']); k = (src, t['tint'])
    if k not in CMB:
        z = np.load(HW / f'fine/{src}.npz'); V, U, A, B = z['V'].astype(float), z['U'], z['A'], z['B']; F = LO[f'{src}_1']; s = A.shape[0]; uv = np.concatenate([U[F].mean(1)[None], (U[F] * .6 + U[F].mean(1, keepdims=True) * .4).transpose(1, 0, 2)]); ix = np.clip((uv * s).astype(int), 0, s - 1); a = ((A[ix[..., 1], ix[..., 0], :3] / 255.) ** 2.2).mean(0); c = B[ix[0, :, 1], ix[0, :, 0], 3]; g = lum3(a * np.where(np.isin(c, (0, 1, 2, 3, 4, 5))[:, None], np.array(t['tint']), 1)); g = np.where(np.isin(c, (4, 5)), g * .75, np.where(c == 8, .35, g)); lv = np.abs(np.log(np.clip(g, .012, .9))[:, None] - np.log(LV)[None]).argmin(1); name = np.where(np.isin(c, (6, 7)), 100, np.where(c == 9, 101, lv)); ps = []
        for n in np.unique(name): f = F[name == n]; j, inv = np.unique(f, return_inverse=True); ps.append(smooth(Part(V[j], inv.reshape(-1, 3), 'hshade' if n == 100 else 'hglass' if n == 101 else f'hl{n:02d}'), 40))
        CMB[k] = f'p{len(CMB)}'; sc.kind(CMB[k], ps, heap=1); order[CMB[k]] = []
    sc.put(CMB[k], mat4(t=t['p'])); order[CMB[k]].append(i)
nl = 0; lit = []
for i, t in enumerate(L):
    b = META[str(t['src'])]['bulb']
    if not b: continue
    p = np.array(t['p']) + b[:3]; I = 5.0 if t['kind'] == 'chandelier' else 2.6; I *= rng.uniform(.8, 1.2); sc.lamp(tuple(p), (0, I, 0), r=.16 if t['kind'] == 'chandelier' else .06, range=18); sc.glow(tuple(p), (1, .66, .33), .0016 if t['kind'] == 'chandelier' else .0010); nl += 1
print(len(CMB), 'shapes in their colours;', nl, 'lamps')
# ---- a panel by the door, as in any exhibition
PX, PY = 15.35, -3.05; d_ = np.array([13.6 - PX, -.4 - PY]); d_ /= np.linalg.norm(d_); PA = math.atan2(d_[0], -d_[1])          # turned to whoever comes in
pn = [box(-.55, -.03, 0, .55, .03, 2.1, 'panelwhite', .006, bake='vtx'), quad((.53, -.0325, .02), (-.53, -.0325, .02), (-.53, -.0325, 2.08), (.53, -.0325, 2.08), 'text_', uv=[(1, 0), (0, 0), (0, 1), (1, 1)], bake='vtx')]; pn[1] = pn[1] if smooth(pn[1]).N[:, 1].mean() < 0 else pn[1].flip(); [sc.add(smooth(subdivide(p, .45)).rot('z', PA).move(PX, PY, 0) if i else smooth(p).rot('z', PA).move(PX, PY, 0), 'ball') for i, p in enumerate(pn)]; from lib import label; label.panel(sc, 'label', 1.06, 2.06, 'East Room', 'Sitting Room,\nInterrupted', 'Furniture, steel cable, 417 lamps, paper tags', ['When the houses were searched, the rooms were photographed. By their descriptions, 985 of the pictures show furniture and nobody. For every one with a chair in it a chair hangs here, and so on through lamps, pillows, rugs, desks, mirrors and beds: 2,766 pieces, in the order of the file numbers, all facing the door.', 'The number on a tag opens its photograph. A black bar is a photograph that nobody has looked at for this piece.', 'None of the furniture is his. Other people modeled it, for other rooms.'], 'Best seen from the mark on the floor.'); sc.extra['pics'] = dict(text_=dict(src=['ball/label'], mode=1))
# where one sees her: a cross of white tape on the floor, just inside the door
mk('tape_white', None, 1, (.80, .80, .77), .6)
sc.extra['mark'] = [float(HG.EYE[0]), float(HG.EYE[1]), .55]          # whoever stops near the cross is drawn onto it (main.js)
for r in (.785, -.785): q = quad((-.14, -.024, .0016 + .0004 * (r > 0)), (.14, -.024, .0016 + .0004 * (r > 0)), (.14, .024, .0016 + .0004 * (r > 0)), (-.14, .024, .0016 + .0004 * (r > 0)), 'tape_white', bake='vtx'); sc.add(smooth(q.rot('z', r).move(HG.EYE[0] + .02, HG.EYE[1], 0)), 'ball')
# ---- who is there
def ladder(x, y, r, h=2.35):
    P = []; rail = lambda sx, s, z0, z1: tube([(sx * (.26 - .07 * z / h), s * (.52 * (1 - z / h) + .03), z) for z in (z0, z1)], .020, 7, 'case_', bake='vtx')
    for s in (-1, 1): P += [rail(sx, s, 0, h) for sx in (-1, 1)] + [box(-.26 + .07 * z / h, s * (.52 * (1 - z / h) + .03) - .045, z - .012, .26 - .07 * z / h, s * (.52 * (1 - z / h) + .03) + .045, z + .012, 'case_', bake='vtx') for z in np.arange(.28, h - .05, .28) if s < 0 or abs(z - 1.4) > 9]
    P.append(box(-.20, -.10, h - .02, .20, .10, h + .02, 'case_', .005, bake='vtx')); return [smooth(p.rot('z', r).move(x, y, 0)) for p in P]
mk('case_', None, 1, (.62, .63, .64), .35, .8); LX, LY, LR = 26.35, 4.6, .4; sc.add(ladder(LX, LY, LR), 'ball')
for b, c, x, y, r, *z in (('f_slacks', 'stand1', 20.4, -2.3, -1.45), ('m_suit', 'wait2', 23.6, 2.5, -1.9), ('f_coat', 'stand2', 24.5, 2.9, 1.9), ('m_heavy', 'shoot', 29.2, -4.4, -.9), ('m_service', 'light', LX + .36 * math.sin(LR), LY - .36 * math.cos(LR), LR, .84), ('f_wavy', 'stand2', 33.6, -1.9, 1.2), ('m_suit', 'phone', 35.6, 7.2, 2.6), ('f_wavy', 'stand0', 38.8, -6.1, -1.5), ('m_heavy', 'wait4', 41.3, -3.6, 1.4), ('f_slacks', 'stand1', 41.6, .7, 1.75), ('m_service', 'door', 42.0, 4.75, -1.1), ('f_coat', 'wait3', 21.2, 8.6, -1.2), ('m_suit', 'stand2', 30.5, -9.4, -1.7)): sc.fig(b, c, x, y, r, z=z[0] if z else 0)
gc = smooth(join([box(-.22, -.22, .42, .22, .22, .47, 'mahogany', .01), *[tube([(sx * .19, sy * .19, 0), (sx * .19, sy * .19, .43 if sy > 0 else .92)], .017, 7, 'mahogany') for sx in (-1, 1) for sy in (-1, 1)], box(-.20, -.205, .62, .20, -.18, .90, 'mahogany', .006)], 'mahogany', 'vtx')); GX, GY, GR = 14.35, 3.25, -1.2; sc.add(gc.rot('z', GR).move(GX, GY, 0), 'ball'); sc.fig('m_heavy', 'sit', GX, GY, GR)
way = [(12.3, .44), (14.3, .62), (16.6, 2.5), (20.2, 5.9), (25.5, 7.6), (32, 6.6), (38.5, 4.6), (42.3, YS + .06), (43.95, YS + .04)]; back = [(43.95, YS - .06), (42.3, YS - .10), (39.5, 1.5), (34.5, -4.2), (27, -7.0), (20.5, -5.4), (17.4, -2.3), (14.5, -.92), (12.3, -.84)]
sc.extra['paths'] = [dict(pts=[(round(float(a), 2), round(float(b), 2), 0) for a, b in dense(np.array(q, float), 1.5)], loop=False) for q in (way, back)]; sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', math.pi) for q in carton()])], 'Hips', (0, .372, -.05)))
for i in range(5): sc.fig(cast.ALL[(i * 3) % 8], 'carry2', 0, 0, 0, ghost=False, on=0, held='box', s=round((i + rng.uniform(-.10, .10)) / 5, 3) % 1, sp=.86)
for i in range(3): sc.fig(cast.ALL[(i * 5 + 1) % 8], 'walk2', 0, 0, 0, ghost=False, on=1, s=round((i + .4 + rng.uniform(-.10, .10)) / 3, 3) % 1, sp=.92)
sc.grid((X0 + .2, -YH + .3, .25), (X1 - .9, YH - .3, 5.2), 2.6)
# ---- where one can walk
sc.walkbox(12.7, -1.2, 14.5, .8); sc.walkbox(X0 + .12, -YH + .15, X1 - 1.05, YH - .15); sc.walkbox(X1 - 1.3, YS - .85, X1 - .1, YS + .85); sc.free = ((X1 - 1.4, YS - .62, X1 + .3, YS + .62),)
sc.extra['ports'] = [dict(box=[X1 - .75, YS - .75, X1 + .2, YS + .75], to='east', at=[25.75, 3.95, -.55], mid=[X1 - .5, YS], u=[0, 1], v=[0, 1], turn=0, near=16)]
sc.spawn = [13.75, -.2, 0, -math.pi / 2, .155]; sc.air = dict(c=[.40, .40, .40], k=.0065, d=2.0); sc.extra.update(floorz=0.0, groups=dict(a=[round(x * 1.8 / MR, 4) for x in (.88, .98, 1.06)], b=[round(x * .86, 4) for x in (1.36, .86, .43)], c=[0, 0, 0]))
sc.soft = tuple(order); sc.write_heap = lambda J: None
OPT = dict(spp=16 if DRAFT else 100, vspp=36 if DRAFT else 100, ispp=1, pspp=256 if DRAFT else 1024, cspp=36 if DRAFT else 256, bounces=2 if DRAFT else 3, groups=1, whole=1, clamp=30)
if '--dry' not in sys.argv:
    sc.light(**OPT); Q = np.fromfile(sc.tmp / 'inst96.f32', '<f4').reshape(-1, 8, 12); lit_ = np.zeros((len(L), 8, 12), np.float32); n = 0
    for k in sc.kin: lit_[order[k]] = Q[n:n + len(order[k])]; n += len(order[k])
    from lib import hangout; hangout.pictures(sc, S, HW); sc.extra['hang'] = hangout.write(sc, L, R, META, LO, lit_, HW)
    sc.finish(**OPT)
