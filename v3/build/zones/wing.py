"""The East Wing. The old one was pulled down in October 2025 and trucked away; the steel of the ballroom was finished in November 2026. Here they stand at the same time, and between them lie the large
things in the files (build/files/things.json says which line each comes from): what the house's own list calls AUTOMOBILES, BOATS, AIRCRAFT, and what it took to run them. At the end 999 chairs, and over them the host (lib/host.py)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.props import *; from lib import cast, big, yard as Y, wreck as W, site, over, household as hh, office, crane, host
from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(999); sc = Scene('wing', density=7 if DRAFT else 14, exposure=2.1); sc.room('site', (-70, -12, -4), (70, 30.3, 40), probe=(1.0, 9.0, 2.4)); sc.room('hall', (-21, 87.5, -1), (21, 146, 18), probe=(0, 106, 2.2), exposure=2.15); sc.room('nave', (-21.5, 30.3, -4), (21.5, 87.5, 16), probe=(6.4, 57, 2.4)); sc.room('west', (-70, 30.3, -4), (-21.5, 158, 40), probe=(-29, 62, 2.4)); sc.room('east', (21.5, 30.3, -4), (70, 158, 40), probe=(29, 62, 2.4))          # one place, five mirrors of it
rm = lambda x, y: 'site' if y < 30.3 else 'west' if x < -21.5 else 'east' if x > 21.5 else 'nave' if y < 87.5 else 'hall'
C1 = dict(coat=1.0)
for a in (('skin', None, 1, (.60, .61, .63), .32, .75, 0, .5), ('wing_grey', None, 1, (.33, .34, .36), .42, .3, 0, .2), ('rubber', None, 1, (.022, .022, .022), .85), ('hub', None, 1, (.30, .30, .31), .45, .6), ('pane', None, 1, (.010, .012, .015), .05, 0, 0, 1.0), ('hollow', None, 1, (.003, .003, .003), 1.0), ('jet_blue', None, 1, (.014, .030, .125), .22, 0, 0, 1.0), ('jet_white', None, 1, (.80, .80, .78), .3, 0, 0, .8),
          ('zinc', None, 1, (.30, .38, .17), .8), ('heli_black', None, 1, (.011, .011, .013), .30, 0, 0, .45), ('heli_gold', None, 1, (.55, .38, .12), .3, .8), ('rotor', None, 1, (.09, .09, .095), .55), ('hull_white', None, 1, (.80, .80, .77), .3, 0, 0, .7), ('deck_grey', None, 1, (.40, .40, .39), .9), ('boat_blue', None, 1, (.62, .63, .62), .35, 0, 0, .7), ('boat_hull', None, 1, (.74, .75, .74), .2, 0, 0, 1.0), ('boat_bottom', None, 1, (.12, .13, .15), .7), ('hull_grey', None, 1, (.34, .35, .36), .7),
          ('ski_silver', None, 1, (.52, .54, .56), .3, .6), ('ski_orange', None, 1, (.75, .17, .012), .35, 0, 0, .6), ('car_black', None, 1, (.006, .006, .007), .16, 0, 0, .7), ('lamp_off', None, 1, (.55, .58, .60), .08, 0, 0, 1.0), ('lamp_red', None, 1, (.30, .006, .006), .15, 0, 0, 1.0), ('lamp_amber', None, 1, (.70, .24, .01), .2, 0, 0, 1.0), ('steel_worn', None, 1, (.26, .25, .24), .55, .7), ('track', 'rust', 1.0, (.42, .38, .34), .9, .3), ('cat_yellow', None, 1, (.70, .37, .016), .5, 0, 0, .35),
          ('counterweight', None, 1, (.44, .44, .42), .6), ('rust_drum', 'rust', 1.4, (.8, .6, .5), .8, .3), ('jlg_orange', None, 1, (.68, .145, .008), .45, 0, 0, .3), ('jlg_cream', None, 1, (.70, .62, .45), .5), ('deere_yellow', None, 1, (.78, .55, .02), .45, 0, 0, .4), ('deere_green', None, 1, (.016, .12, .020), .4, 0, 0, .5), ('crane_red', None, 1, (.40, .020, .012), .45, 0, 0, .35), ('piano_black', None, 1, (.006, .006, .006), .07, 0, 0, 1.0), ('ivory', None, 1, (.80, .77, .66), .3, 0, 0, .5),
          ('alu_raw', None, 1, (.46, .47, .48), .44, .8), ('alu_deck', None, 1, (.34, .345, .35), .6, .7), ('rope', None, 1, (.42, .33, .19), .95), ('ring_white', None, 1, (.76, .76, .72), .5), ('engine_black', None, 1, (.012, .012, .013), .2, 0, 0, 1.0), ('galv', None, 1, (.40, .42, .43), .45, .7), ('mule_red', None, 1, (.42, .011, .009), .28, 0, 0, .8), ('mule_blue', None, 1, (.012, .05, .28), .28, 0, 0, .8), ('gen_yellow', None, 1, (.78, .46, .012), .42, 0, 0, .4), ('stop_red', None, 1, (.52, .010, .010), .3), ('foil', None, 1, (.72, .73, .74), .28, 1.0),
          ('cont_green', None, 1, (.018, .060, .038), .62), ('cont_in', None, 1, (.11, .105, .10), .7), ('tank_white', None, 1, (.74, .74, .71), .42, 0, 0, .3), ('letter_black', None, 1, (.012, .012, .012), .8), ('palm_bark', 'palmbark', 1.0, (.92, .86, .80), 1.0), ('burlap', 'sacking', .5, (1.1, 1.0, .9), 1.0), ('frond_rib', None, 1, (.10, .11, .035), .7), ('pool_shell', 'concrete', 2.6, (.9, .92, .95), .8, 0, .8), ('pool_tile', 'tiles', .32, (.02, .10, .55), .25, 0, .6, .8), ('coping', 'stucco', 1.0, (.80, .74, .62), .85, 0, .7),
          ('sun_red', None, 1, (.45, .02, .01), .8), ('sun_yellow', None, 1, (.72, .46, .02), .8), ('dome_gold', None, 1, (.85, .56, .16), .34, 1.0), ('roof_sheet', None, 1, (.36, .38, .39), .45, .7), ('dust_sheet', 'linen', .7, (.88, .87, .82), 1.0, 0, .5), ('car_cover', 'poplin', .7, (.33, .34, .36), .9, 0, .5), ('safe_grey', None, 1, (.030, .034, .036), .55, .2, 0, .15), ('safe_dial', None, 1, (.02, .02, .02), .3), ('envelope_', None, 1, (.60, .46, .26), .95), ('rubber_band', None, 1, (.42, .16, .07), .8), ('pine', 'planks', .9, (1.1, .95, .75), .8, 0, .5),
          ('copper', None, 1, (.55, .26, .14), .4, .8), ('wall_brick', 'brick', 1.2, (.72, .40, .32), 1.0, 0, 1.1), ('wall_in', 'oldplaster', 2.2, (1.0, .95, .68), .95, 0, .6), ('stone_core', 'stucco', .8, (.72, .66, .56), 1.0, 0, 1.3), ('timber', 'planks', 1.0, (1.0, .84, .66), .95), ('boards', 'planks', 1.6, (.62, .42, .29), .7), ('window_paint', None, 1, (.72, .72, .69), .6), ('rust_bar', 'rust', .5, (.7, .5, .4), .9, .3), ('steel_primer', None, 1, (.62, .62, .60), .55), ('debris_', 'debris', 2.6, (1.0, 1.0, 1.0), 1.0, 0, 1.4), ('slate', None, 1, (.10, .11, .125), .6)): mk(*a[:6], **{k: v for k, v in zip(('nrm', 'coat'), a[6:8])})
mk('winlit', None, 1, (1, .8, .5), 1, 0, emit=(3.4, 2.1, 1.0), flags=2); mk('white_stone', 'plaster', 4.2, (1.38, 1.36, 1.29), .9, nrm=.7, breakup=1); mk('lamp_on', None, 1, (1, 1, 1), .1, 0, emit=(9, 8.6, 7.4), flags=2); mk('gen_screen', None, 1, (.02, .02, .02), .1, 0, emit=(.06, .62, .34), flags=2); mk('led_green', None, 1, (.1, .8, .1), 1, 0, emit=(.2, 3.4, .5), flags=2); mk('bag_lit', 'linen', .6, (1, .95, .85), .95, nrm=.4, emit=(1.35, .88, .46), trans=.55, flags=3); mk('frond', None, 1, (.034, .064, .015), .6, trans=.12, two=1); mk('frond_dry', None, 1, (.17, .115, .048), .8, trans=.1, two=1); mk('sock', None, 1, (.65, .18, .02), .9, trans=.2, two=1); mk('glass_old', None, 1, (.42, .48, .52), .05, 0, flags=1, glass=1)
CNT = {}; S = []          # what stands where, for whoever points at it: the smallest box round the point says the word
def put(parts, x=0, y=0, z=0, a=0, word=None, room=None, pre=None):
    P = parts if isinstance(parts, list) else [parts]
    if pre: P = [pre(p) for p in P]
    if a: [p.rot('z', a) for p in P]
    [p.move(x, y, z) for p in P]; sc.add(P, room or rm(x, y))
    CNT[word] = CNT.get(word, 0) + sum(len(p.F) for p in P)
    if word: V_ = np.concatenate([p.V for p in P]); lo, hi = V_.min(0), V_.max(0); S.append([*(round(float(v), 2) for v in (*lo, *hi)), word])
    return P
PI = math.pi
# ---- the ground
HP = site.Heaps(over.HEAPS)
POOL = (-12.6, 76.2); PW, PL = 5.2, 10.4
lie = over.lie
def ground(x0, y0, x1, y1, nx, ny, bake, holes=()):
    g = grid(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, lie(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)), nx, ny, 'mud', uv=False, bake=bake); g.UV = None; c = g.V[g.F].mean(1)
    for a, b, d, e in holes: g.F = g.F[~((c[:, 0] > a) & (c[:, 0] < d) & (c[:, 1] > b) & (c[:, 1] < e))]; c = g.V[g.F].mean(1)
    return smooth(g, 80)
px0, px1, py0, py1 = POOL[0] - PW / 2, POOL[0] + PW / 2, POOL[1] - PL / 2, POOL[1] + PL / 2; FL = (-12.2, 88.0, 12.2, 128.4); HOST = (0.0, 131.6, 0.0)
gx = np.unique(np.r_[np.linspace(-22, 22, 45), px0, px1]); gy = np.unique(np.r_[np.linspace(-6, 88.5, 96), py0, py1])
def sheetof(X, Y_, mat, bake, hole=None):
    A, B = np.meshgrid(X, Y_); z = lie(A, B); V_ = np.c_[A.ravel(), B.ravel(), z.ravel()]; n, m = len(X), len(Y_); i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1)); a = (j * n + i).ravel(); cx, cy = (X[i] + X[i + 1]).ravel() / 2, (Y_[j] + Y_[j + 1]).ravel() / 2
    if hole: k = ~((cx > hole[0]) & (cx < hole[2]) & (cy > hole[1]) & (cy < hole[3])); a = a[k]
    p = smooth(Part(V_, np.r_[np.c_[a, a + 1, a + n + 1], np.c_[a, a + n + 1, a + n]], mat), 80); p.bake = bake; return p
for y_, r_ in ((gy[gy < 30.4], 'site'), (gy[gy > 30.2], 'nave')): sc.add(sheetof(gx, np.unique(np.r_[y_, 30.3]), 'mud', 'lm', (px0, py0, px1, py1)), r_)
for r in ((-70, -12, -22, 158), (22, -12, 70, 158), (-22, 88.5, 22, 158), (-22, -12, 22, -6)): sc.add(sheetof(np.linspace(r[0], r[2], max(2, int((r[2] - r[0]) / 2.0) + 1)), np.linspace(r[1], r[3], max(2, int((r[3] - r[1]) / 2.0) + 1)), 'mud', 'lm'), rm((r[0] + r[2]) / 2, 60), scale=.36)
sc.add(site.ruts(over.RUTS, lie, 2.3), 'site'); sc.add(site.ruts([(4.0, 21), (9, 27.0), (13.5, 21.5), (22, 18.6), (32, 18.4), (46, 20)], lie, 2.0, 5), 'site')
sc.add(HP.parts(), 'site')
# ---- the wreck of the old wing: its front, torn open where the plane comes through
put(W.facade(), 0, 30.0, 0, 0); put(W.loose(), 0, 30.0, 0, 0, room='site')
for p in sc.parts:
    if p.mat == 'white_stone' and p.bake == 'lm': p.lms = 2.0
for x, L, br, rot in ((-3.75, 3.3, 1, 0), (3.95, 5.7, 0, 0), (-8.2, 1.15, 1, 0), (8.35, 4.1, 1, 0)): put(W.column(L, .36, br, int(x * 10) % 97), x, 25.6, .12, rot)
for i, (x, y, z, a, tip, L) in enumerate(((-7.4, 22.7, .30, 1.15, PI / 2 - .05, 3.1), (9.6, 23.0, .28, -1.0, PI / 2 + .04, 2.6), (-12.0, 24.4, 1.35, .45, PI / 2 - .32, 3.4), (16.8, 25.2, 1.5, 2.5, PI / 2 - .25, 2.8), (-20, 33.4, 2.7, .9, PI / 2 - .30, 3.0), (6.9, 28.2, .55, .35, PI / 2 - .12, 1.4))): put(W.column(L, .36, 2, i + 40, base=False), x, y, z, a, pre=lambda p, t=tip: p.rot('x', t))
for i, (x, y, z, a, rx_, ry_, w, d, top) in enumerate(((-16.4, 27.0, 1.9, .3, -.52, .12, 4.4, 3.4, 'boards'), (12.2, 27.4, 1.35, -.4, -.45, -.18, 4.0, 3.2, 'boards'), (-21, 34.8, 2.6, 1.2, .55, .2, 4.8, 3.8, 'white_stone'), (19.2, 36.2, 2.2, -.9, .50, -.24, 4.4, 3.4, 'boards'), (-28.8, 26.2, 3.1, .5, -.40, .25, 5.0, 3.8, 'white_stone'), (32.6, 33.6, 2.5, .1, -.42, -.12, 4.8, 3.6, 'boards'), (-6.2, 29.6, 1.0, .8, -.62, .1, 2.6, 2.1, 'white_stone'), (-51, 22, 2.7, .3, .4, .2, 5, 4, 'boards'), (26.8, 73.4, 1.5, .5, .42, .1, 3.8, 3.0, 'white_stone'))): put(W.slab(w, d, .24, i, top), x, y, z, a, pre=lambda p, u=rx_, v=ry_: p.rot('x', u).rot('y', v))
for i, (x, y, z, a, t) in enumerate(((-10.6, 24.0, 1.0, .5, .5), (17.6, 24.0, .7, -.5, -.7), (-24.6, 29.6, 1.9, 1.1, .6), (7.2, 29.6, .5, 1.9, .9), (-33.5, 24.0, 2.0, .2, 1.2))): put(W.balustrade(5 + i % 3), x, y, z, a, pre=lambda p, q=t: p.rot('x', q))
for i, (x, y, z, a, t) in enumerate(((-17.9, 24.2, .9, .4, -.9), (20.4, 27.4, 1.4, -.7, 1.1))):          # two windows that came down whole
    put(W.sash(0, 0, 1.18, 1.95, .5, 1, i + 60), x, y, z, a, pre=lambda p, q=t: p.rot('x', q))
KB = []
for k in range(3): sc.kind(f'brick{k}', [box(-.107, -.051, -.0325, .107 - (.0, .05, .09)[k], .051, .0325, 'wall_brick', .004 if k == 0 else 0)], [[box(-.107, -.051, -.0325, .107 - (.0, .05, .09)[k], .051, .0325, 'wall_brick')]], dist=(7,), far=46); KB.append(f'brick{k}')
KC = []
for k, (s, m) in enumerate((((.34, .26, .18), 'white_stone'), ((.55, .40, .26), 'white_stone'), ((.26, .20, .15), 'stone_core'), ((.44, .34, .24), 'stone_core'), ((.85, .60, .34), 'white_stone'), ((.30, .24, .05), 'wall_in'))): sc.kind(f'chunk{k}', [W.chunk(k + 3, s, m)], far=70 if max(s) > .4 else 46); KC.append(f'chunk{k}')
KT = [sc.kind('lath0', [box(-.6, -.022, -.004, .6, .022, .004, 'timber')], far=40), sc.kind('lath1', [box(-1.1, -.05, -.025, 1.1, .05, .025, 'timber')], far=70), sc.kind('lath2', [box(-1.6, -.03, -.13, 1.6, .03, .13, 'timber')], far=90), sc.kind('slate', [box(-.15, -.23, -.004, .15, .23, .004, 'slate')], far=36)]
def strew(kinds, n, up=.35, lift=.02, tint=(.72, 1.0), flat_=.5, spread=.25, p=None):
    P, N = HP.scatter(n, rng, spread); ok = (np.abs(P[:, 0] - 3.4) > 1.9) | (P[:, 1] > 40) | (P[:, 1] < 21); ok &= ~((np.abs(P[:, 0]) < 2.4) & (P[:, 1] > 23) & (P[:, 2] < 2.4) & (P[:, 1] < 40)) & ~((P[:, 0] > px0 - .3) & (P[:, 0] < px1 + .3) & (P[:, 1] > py0) & (P[:, 1] < py1)); P, N = P[ok], N[ok]
    for q, m in zip(P, N):
        k = kinds[int(rng.choice(len(kinds), p=p))]; t = unit(m + rng.normal(0, up, 3)); a = unit(np.cross(t, rng.normal(0, 1, 3))); b = np.cross(t, a); R = np.stack([a, b, t], 1)
        if rng.random() > flat_: R = R @ rotm('x', rng.uniform(-1.2, 1.2))
        g = rng.uniform(*tint); sc.put(k, mat4(R, q + m * lift), tint=(g, g * rng.uniform(.95, 1), g * rng.uniform(.90, 1)), room='site')
K_ = .35 if DRAFT else 1.0; strew(KB, int(9000 * K_), .5, .03, p=(.6, .25, .15)); strew(KC, int(3300 * K_), .5, .06, (.75, 1.0), p=(.26, .14, .24, .14, .06, .16)); strew(KT, int(1250 * K_), .30, .05, (.6, 1.0), .8, .4, p=(.40, .24, .10, .26))
# paper that has blown in from the lawn
sheets(sc)
for i in range(260):
    x, y = rng.uniform(-9, 9), rng.uniform(-3, 87); x = x if y < 25 or y > 66 else rng.uniform(2.6, 14); k = f'sheet{int(rng.integers(5))}'
    if (np.hypot(x, y + 3.4) > 1.2) and not (px0 - .3 < x < px1 + .3 and py0 - .3 < y < py1 + .3) and HP(x, y) < .01: sc.put(k, mat4(rotm('z', rng.uniform(0, 6.28)), (x, y, float(lie(x, y)) + .028)), tint=(1, .985, .95), room=rm(x, y), seed=rng.random())
# ---- the steel
YS = np.arange(36, 127, 9.0); put(W.frame(YS, deck=(6, 9), gone=(10,)), 0, 0, 0, 0)          # the last truss was never put up: what stands there is too high for it
for x in (-20.7, 20.7):          # a string of bare lamps down each side
    pts = [(x, y, 4.55 - .42 * abs(math.sin((y - 36) / 9 * PI))) for y in np.arange(36, 90.01, 1.5)]; sc.add(tube(pts, .009, 4, 'iron', caps=False, bake='vtx'), 'site')
    for y in np.arange(37.5, 90, 4.5): z = 4.55 - .42 * abs(math.sin((y - 36) / 9 * PI)); sc.add([tube([(x, y, z), (x, y, z - .10)], .012, 5, 'plastic_black', bake='vtx'), sphere(.036, 8, 6, 'bulb', bake='vtx').move(x, y, z - .14)], 'site'); sc.lamp((x, y, z - .20), (15, 9.6, 4.7), r=.05, range=14, glow=.012)
# ---- aircraft
A727 = PI + .035; put(big.boeing(), .1, 44.2, 0, A727, 'boeing')
def fr(x, y, z=0): c, s = math.cos(A727), math.sin(A727); return (.1 + x * c - y * s, 44.2 + x * s + y * c, z)
st = []          # the stairs under its tail, down; there is a light at the top
for k in range(11): t = k / 10; st.append(box(-.42, -13.15 - 2.75 * (1 - t) - .13, .16 + 1.95 * t - .035, .42, -13.15 - 2.75 * (1 - t) + .13, .16 + 1.95 * t, 'alu_deck', bake='vtx'))
st += [Y.beam((s * .46, -16.15, .06), (s * .46, -12.95, 2.30), .05, .16, 'alu_raw') for s in (-1, 1)] + [tube([(s * .46, -16.0, .15), (s * .46, -16.0, 1.0), (s * .46, -13.2, 2.95)], .018, 6, 'galv', bake='vtx') for s in (-1, 1)] + [tube([(s * .46, -14.6, 1.1), (s * .46, -14.6, 2.0)], .014, 5, 'galv', bake='vtx') for s in (-1, 1)] + [box(-.50, -13.6, 2.24, .50, -11.7, 2.26, 'winlit', bake='vtx')]; put(st, .1, 44.2, 0, A727, 'boeing'); q = fr(0, -14.0, 2.02); sc.lamp(q, (30, 20, 10.5), r=.10, range=16, glow=.012)
put(big.gulfstream('jet_blue', 'jet_white', 29.4), -38.5, 50, 0, PI - .10, 'gulfstream'); put(big.gulfstream('jet_white', 'jet_white', 26.9, cabin='cabin'), -39.5, 84, 0, PI + .22, 'gulfstream'); put(big.gulfstream('zinc', 'zinc', 24.4, engines=False), 39, 92, 0, PI + .5, 'gulfstream')
put(extrude([(9 * math.cos(a), 9 * math.sin(a)) for a in np.arange(48) * math.tau / 48], 0, .10, 'concrete', bake='vtx'), 32, 50, -.02); H_ = lambda x0, y0, x1, y1: polygon([rect(x0, y0, x1, y1)], .086, 'jet_white', bake='vtx'); put([H_(-1.6, -2.3, -1.0, 2.3), H_(1.0, -2.3, 1.6, 2.3), H_(-1.0, -.3, 1.0, .3)] + [polygon([[(7.6 * math.cos(a), 7.6 * math.sin(a)) for a in np.arange(60) * math.tau / 60], [(7.2 * math.cos(a), 7.2 * math.sin(a)) for a in np.arange(60)[::-1] * math.tau / 60]], .086, 'jet_white', bake='vtx')], 32, 50, 0, .5)
put(Y.sikorsky(), 32, 49.4, .08, 2.55, 'helicopter'); put(big.bell('heli_black', 'heli_gold', 15.3), 45.5, 58, 0, 1.9, 'helicopter'); put(big.bell('jet_white', 'jet_blue', 12.7), 33, 67.5, 0, 2.9, 'helicopter'); put(Y.windsock(), 24.8, 58.6, 0, .6, 'flagpole')
# ---- the avenue: eleven Mules on one side, nine cars on the other
for k in range(11): put(Y.mule('mule_blue' if k in (3, 8) else 'mule_red'), -10.4 + rng.normal(0, .06), 1.3 + 2.02 * k, 0, -PI / 2 + rng.normal(0, .02), 'golfcart')
cars = [lambda: big.suburban(target=12000), lambda: big.suburban(target=12000), lambda: big.escalade(target=13000), lambda: big.mercedes(target=13000), lambda: big.hummer(target=11000), lambda: big.escalade(target=13000), lambda: big.suburban(target=12000), lambda: Y.covered(big.mercedes()), lambda: big.suburban(target=12000)]
for k, f in enumerate(cars):
    x, y, a = 10.6 + rng.normal(0, .10), .9 + 2.72 * k, PI / 2 + rng.normal(0, .015); P = f()
    if k == 5:          # one has its lights on
        q = [p for p in P if p.mat == 'lamp_off']; [setattr(p, 'mat', 'lamp_on') for p in q]
        for o in (-.78, .78): d = unit(np.array([math.sin(-a), math.cos(a) - 0.0, -.055])); c = np.array([x, y, .92]) + np.r_[2.75 * -math.sin(a) + o * math.cos(a), 2.75 * math.cos(a) + o * math.sin(a), 0]; sc.spot(tuple(c), d, (900, 860, 740), 10, 24, r=.09, range=60, glow=.020)
    put(P, x, y, 0, a, 'car')
# ---- the barge, its ramp down, fifteen palms aboard
BX, BY = 34.2, 9.6; put(Y.barge(), BX, BY, -.12, PI / 2, 'barge')
for k in range(5):
    for j, (L, sh) in enumerate(((4.8, 0), (4.0, .5), (4.4, .25))): sc.kind(f'palm{k}{j}', Y.palm(L, k * 3 + j, 11 + j)) if False else None
for k in range(4): sc.kind(f'palm{k}', Y.palm((4.8, 4.0, 5.4, 3.4)[k], k, 12), [Y.palm((4.8, 4.0, 5.4, 3.4)[k], k, 6)], dist=(18,), far=1e9)
def lay(k, x, y, z, a, tip=0.0, roll=0.0, t=1.0): sc.put(f'palm{k}', mat4(rotm('z', a) @ rotm('x', tip) @ rotm('y', roll), (x, y, z)), tint=(t, t, t), room='site')
for n_ in range(15): r_, l_ = n_ % 6, n_ // 6; ly = (-1.7, 2.6, -1.2)[l_] + rng.uniform(-.2, .3); lx = -1.75 + .70 * r_ + (.18 if l_ % 2 else 0); lay(int(rng.integers(4)), BX - ly, BY + lx, -.12 + .87 + (.0, .46, .80)[l_], PI / 2 + rng.normal(0, .025), .02 * l_, rng.uniform(-.4, .4), rng.uniform(.82, 1))
for i, (x, y, z, a, t) in enumerate(((-9.6, 64.4, 0, .4, 0), (-9.0, 65.4, 0, .55, 0), (-8.2, 66.1, 0, .35, 0), (-16.6, 73.0, .05, -1.1, 0), (18.4, 59.8, 0, 1.2, 0), (19.0, 61.0, 0, 1.35, 0), (17.6, 21.2, 0, -1.4, 0), (18.4, 22.4, 0, -1.55, 0), (22.0, 22.9, 0, -1.3, 0), (-46, 36, 0, .2, 0), (-47, 37, 0, .1, 0), (-27.5, 58.6, 0, 1.9, 0), (-26.4, 60, 0, 1.7, 0), (17.4, 90.4, 0, .1, 0), (16.6, 91.6, 0, -.1, 0), (-16.6, 96, 0, 0, 0), (-17.4, 97.4, 0, .1, 0), (-15.8, 104, 0, .2, 0), (30, -3.6, 0, 1.45, 0), (31, -2.4, 0, 1.6, 0))): lay(i % 4, x, y, z, a, t, rng.uniform(-.5, .5), rng.uniform(.8, 1))
S.append([-10.6, 63.8, 0, -5, 74, 1.4, 'palm'])
# ---- boats and what they lie on
put([q.move(0, 0, .62) for q in Y.express()] + Y.trailer(), 11.6, 72.4, 0, .16, 'boat'); put(big.catamaran(), 15.4, 83.6, -.42, 1.9, 'boat', pre=lambda p: p.rot('y', .13).rot('x', .03)); put(big.zodiac(), -17.6, 64.0, .02, 2.2, 'boat')
for i, (x, y, a, tr) in enumerate(((17.2, 63.6, -.3, 'ski_orange'), (17.6, 67.6, -.2, 'car_black'))): put(Y.ski_trailer(), x, y, 0, a, 'jetski'); c, s = math.cos(a), math.sin(a); [put(big.jetski('ski_silver' if (i, k) != (1, 1) else 'car_black', tr if (i, k) != (1, 1) else 'mule_red', 5000), x + .0 + c * o, y + s * o, .50, a + rng.normal(0, .02), 'jetski') for k, o in ((0, -.0),)]
put(big.jetski('car_black', 'mule_red', 5000), 15.2, 66.4, .02, 1.1, 'jetski'); put(big.jetski('ski_silver', 'car_black', 5000), 19.6, 70.4, .30, 2.0, 'jetski', pre=lambda p: p.rot('y', .9))
# ---- machines
put(big.excavator(target=17000), -24.6, 21.6, 0, -.95, 'digger'); put(big.excavator(target=14000), 22.8, 27.8, 0, .85, 'digger', pre=lambda p: _scale(p, .74)) if False else None
E2 = big.excavator(target=17000); [setattr(p, 'V', p.V * .76) for p in E2]; put(E2, 23.0, 26.0, 0, 1.0, 'digger'); put(big.loader(target=16000), 10.4, 36.6, 0, 2.65, 'digger'); put(big.roller(target=10000), -9.6, 36.0, 0, .5, 'digger'); put(big.tractor(target=15000), -26.5, 40.6, 0, 2.4, 'digger')
put(big.dumptruck(target=15000), 27.4, 20.6, 0, PI / 2 + .06, 'truck'); put(big.ram(target=11000), 20.6, .2, 0, PI / 2 + .12, 'truck'); put(big.ambulance(target=15000), 28.8, 1.6, 0, PI / 2 - .05, 'truck'); put(big.lift(target=11000), -4.55, 38.6, 0, .03, 'truck')
put(crane.mobile(), 43.0, 22.6, 0, .60, 'truck'); c_, s_ = math.cos(.60), math.sin(.60); DX_, DY_ = 43.0 + crane.HOOK[0] * c_ - crane.HOOK[1] * s_, 22.6 + crane.HOOK[0] * s_ + crane.HOOK[1] * c_; put(Y.slung(link=1.16), DX_, DY_, 3.06, .3, 'dome')
(lx_, ly_, lz_), ld_ = crane.lamp_at(); Rz_ = rotm('z', .60); lq_ = Rz_ @ [lx_, ly_, lz_] + [43.0, 22.6, 0]; ld_ = Rz_ @ ld_; sc.spot(tuple(lq_ + ld_ * .3), tuple(ld_), (620, 600, 540), 17, 30, r=.12, range=26, glow=.012); print('dome at', round(DX_, 1), round(DY_, 1))
# ---- containers, generators, the tank
put(Y.container(open_=(1.95, 1.75)), -22.2, 7.0, 0, -PI / 2, 'container'); put(Y.container(12.19), -33.0, 13.0, 0, .05, 'container'); put(Y.container(12.19, door=1), -36.2, 13.6, 0, .02, 'container'); put(Y.container(), -33.4, 14.2, 2.60, .09, 'container'); put(Y.container(open_=(.25, 0)), -23.4, -.6, 0, -PI / 2 + .1, 'container')
G_ = big.grand(); put([p.rot('y', PI / 2 - .0) if False else p for p in G_], -20.6, 7.0, .30, PI, 'piano'); sc.lamp((-22.8, 7.0, 2.30), (34, 25, 15), r=.05, range=16, glow=.010); sc.add(sphere(.05, 8, 6, 'bulb', bake='vtx').move(-22.8, 7.0, 2.36), 'site'); put(Y.crate(open_=True), -17.0, 9.9, 0, 1.2, 'crate')
for k, y in enumerate((15.4, 18.0)): put(Y.generator(), -20.4, y, 0, -PI / 2, 'generator')
cab = np.array([(-17.8, 18.0, .5), (-17.5, 18.4, .05), (-15.6, 20.4, .05), (-13.0, 20.9, .05), (-9.5, 21.6, .05), (-6.4, 20.6, .05), (-3.4, 22.6, .05), (-2.3, 24.7, .05), (-1.5, 25.8, .06), (-1.02, 26.45, .28), (-.78, 26.8, .86), (-.64, 27.0, 1.60), (-.58, 27.05, 2.55)]); sc.add(tube(dense(cab, .18), .032, 7, 'rubber', bake='vtx'), 'site'); sc.add(tube(dense(cab[:-5] + [.12, .16, 0], .35), .026, 6, 'mule_red', bake='vtx'), 'site')          # what keeps the lights on in the plane
put(Y.fueltank(), -37.8, 26.0, 0, .12, 'bigtank')
for x, y, a in ((-14.6, -2.6, -.55), (15.8, -3.0, .75), (-19.6, 62.0, -2.2)):
    put(Y.lighttower(), x, y, 0, a, 'light'); d = np.array([-math.sin(a), math.cos(a)]); sc.spot((x + d[0] * .5 - d[1] * -.0, y + d[1] * .5 + .2, 7.15), unit(np.array([d[0], d[1], -.42])), (2600, 2750, 2950), 40, 66, r=.4, range=70, glow=.040)
# ---- the pool, the sundial, the dome on its hook, poles, the hangar
put(Y.pool(PW, PL), *POOL, 0, 0, 'pool'); sc.kind('leafsheet', sheet(1, 5, 7, seed=4)) if False else None
put(Y.sundial(), 5.8, 82.6, .02, .5, 'sundial', pre=lambda p: p.rot('x', .035))
put(Y.flagpole(10.5), -18.9, 87.0, 0, 0, 'flagpole'); put(Y.flagpole(9.8), 18.6, 78.6, .14, .3, 'flagpole', pre=lambda p: p.rot('x', PI / 2 - .004)); put(Y.flagpole(9.8), 14.9, 48.6, .14, -.5, 'flagpole', pre=lambda p: p.rot('x', PI / 2))
put(Y.hangar(), -44, 113, 0, .28, 'hangar')
# ---- somebody else's work
put(Y.gorilla(), -9.6, 86.2, .0, .2, 'statue'); put(Y.lionhorse(), 9.8, 86.6, 0, -.1, 'statue'); hd = hh.shrouded('dust_sheet', 7); hd[0].mat = hd[1].mat = 'marble_black'; put(hd, -7.2, 85.6, 0, .4, 'statue')
put(Y.safedoor(), 2.55, 2.3, .03, -.5, 'safe')
# ---- the ballroom: a floor laid in the mud, and 999 chairs, 27 to a row, looking at the host
x0, y0, x1, y1 = FL; f = grid(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .16 + 0 * u), 24, 40, 'marble_floor', uv=False, bake='lm'); f.UV = None; sc.add(smooth(f, 30), 'hall')
sc.add([box(x0 - .02, y0 - .05, -.2, x1 + .02, y0, .16, 'concrete', bake='vtx'), box(x0 - .05, y0, -.2, x0, y1, .16, 'concrete', bake='vtx'), box(x1, y0, -.2, x1 + .05, y1, .16, 'concrete', bake='vtx'), box(-1.5, y0 - .42, -.1, 1.5, y0 - .05, .08, 'plywood', bake='vtx')], 'site')
sc.kind('chair', merged(ballroom_chair('gold', 'linen_white')), [merged(ballroom_chair('gold', 'linen_white', 1)), merged(ballroom_chair('gold', 'linen_white', 2))], dist=(5, 13)); nc = 0
for r_ in range(37):
    for c_ in range(27): x = (c_ - 13) * .565 + (.62 if c_ > 13 else -.62 if c_ < 13 else (.62 if False else 0)); x = (c_ - 12.5) * .565 + (.70 if c_ >= 13 else -.70); sc.put('chair', mat4(rotm('z', rng.normal(0, .010)), (x + rng.normal(0, .004), 90.6 + r_ * .985 + rng.normal(0, .005), .162)), room='hall'); nc += 1
sc.kind('towel', office.towel(0, 0, 'towel'), [office.towel(k, 0, 'towel') for k in (1, 2, 3)], dist=(2.4, 5.0, 11)); [sc.put('towel', M @ mat4(rotm('z', rng.normal(0, .035)), (rng.normal(0, .006), .005, .478)), tint=(t,) * 3, room='hall') for (M, *_), t in zip(list(sc.inst['chair']), rng.uniform(.93, 1, 999))]          # on each a towel, folded
assert nc == 999; S.append([-9, 90, .1, 9, 127, 1.4, 'chair'])
for i, (x, y) in enumerate((a, b) for b in (93.5, 104.5, 115.5) for a in (-5.6, 5.6)): z = 9.4; put(Y.bagged(2.4, 1.15, i, lit=i < 2), x, y, z, i * .7, 'chandelier'); sc.add(tube([(x, y, z), (x, y, 11.3)], .010, 5, 'iron', bake='vtx'), 'site'); i < 2 and sc.lamp((x, y, z - 1.5), (34, 23, 12), r=.42, range=40, glow=.022)          # only the first two burn: the rest of the light comes from the face
host.build(sc, HOST, 'hall', ROOT / 'data/wing', DRAFT); S += host.spots(HOST)
# ---- the fence, the lamps, the sky
FN = np.array([(-1.9, -5.0), (-30, -7.5), (-56, 8), (-60, 60), (-60, 126), (-26, 151.5), (26, 151.5), (54, 126), (59, 70), (57, 12), (32, -7.5), (1.9, -5.0)], float); sc.add(site.fence(FN), 'site'); sc.add([tube([(s * 1.9, -5.0, 0), (s * 1.9, -5.0, 3.0)], .05, 8, 'galv', bake='vtx') for s in (-1, 1)], 'site')
# behind it the house, and the mound that came out of its side
hs, md, cs = over.behind(); [mk(f'far{i}', None, 1, c, .7) for i, c in enumerate(cs)]; sc.add(hs + md, 'site'); bg = grid(lambda u, v: (-75 + 150 * u, -100 + 88 * v, -.10 + 0 * u), 40, 24, 'mud', uv=False, bake='vtx'); bg.UV = None; sc.add(smooth(bg, 80), 'site'); sc.add(sheetof(np.linspace(-30, 30, 31), np.linspace(-46, -12, 18), 'mud', 'lm'), 'site', scale=.25); rb = np.random.default_rng(7); sc.add([box(-.62 + rb.normal(0, .03), y, .012, .62 + rb.normal(0, .03), y + .235, .054 + rb.uniform(0, .006), 'plywood', .006, bake='lm') for y in np.arange(-9.4, -.6, .262)], 'site')
for a, b in (((37, -40, 15), (58, -6, 5)), ((31, 42, 14), (56, 4, 5)), ((95, -34, 17), (62, -2, 5)), ((97, 40, 17), (62, 0, 5)), ((52, 46, 13), (47, 20, 5)), ((52, 46, 13), (25, 4, 7))): p_, t_ = over.to_wing([a, b]); sc.spot(tuple(p_), unit(t_ - p_), (12500, 13600, 15200), 24, 46, r=.3, range=140); sc.add([tube([(p_[0], p_[1], p_[2] * t) for t in np.linspace(0, 1, 9)], .10, 6, 'galv', bake='vtx'), box(p_[0] - .9, p_[1] - .1, p_[2], p_[0] + .9, p_[1] + .1, p_[2] + .5, 'iron', bake='vtx')], 'site')
FLD = ((-26.5, -5.4, 13.0, 7, 30, 3.6, .30, 1), (27.5, -5.4, 13.0, 30, 14, 1.0, .14, 1), (15.2, 63.2, 10.7, -1.5, 23, .6, .62, 0), (-15.2, 63.2, 10.7, 2.5, 21, .4, .50, 0), (14.8, 81.2, 10.7, 1, 58, 5.0, .16, 0), (-14.8, 81.2, 10.7, -1, 58, 5.0, .16, 0), (-56, 66, 13, -39, 55, 2, .26, 1), (55.5, 74, 13, 36, 57, 2, .26, 1), (-55, 12, 13, -30, 22, 2, .24, 1), (53.5, 8, 13, 38, 18, 3, .30, 1), (-55, 119, 12, -43, 106, 2, .20, 1), (51, 112, 12, 36, 94, 2, .20, 1))
[site.flood(sc, x, y, z, tx, ty, tz, k=k, mast=bool(m), room=rm(x, y)) for x, y, z, tx, ty, tz, k, m in FLD]
sc.sky = ((.010, .015, .028), (.034, .032, .038), (.01, .01, .01)); sc.sun((-.4, .5, -.75), (.08, .10, .15), soft=.03); sc.air = dict(c=[.046, .046, .052], k=.0095, d=30, h=1 / 30, z=-2)
# ---- people: nobody is in charge
F_ = sc.fig; F_('m_service', 'wipe', -3.95, 36.6, -PI / 2, z=1.86); F_('m_suit', 'stand2', 1.0, 65.5, .3); F_('f_coat', 'wait2', -4.2, 12.4, 1.2); F_('m_heavy', 'phone', 7.5, 24.4, 2.0) if False else None; F_('m_suit', 'phone', 6.9, 17.2, -1.2); F_('f_slacks', 'pick', -8.4, 27.6, .6, z=float(HP(-8.4, 27.6))); F_('m_service', 'pick', 12.6, 24.4, -.5, z=float(HP(12.6, 24.4))); F_('m_heavy', 'stand1', -16.6, 16.8, 1.5); F_('m_service', 'wipe', 8.1, 6.4, -PI / 2 + .1); F_('f_maid', 'tidy', -4.0, 91.7, PI); F_('f_maid', 'tidy', 5.2, 97.6, PI); F_('m_service', 'stand0', 3.4, 73.6, 2.4); F_('m_suit', 'stand0', -.35, 127.3, .04, z=.16); F_('m_service', 'wipe', HOST[0] - 2.55, HOST[1] + 2.7, 2.62, z=4.363, ghost=False); F_('m_heavy', 'stand1', 33.9, 26.9, 3.72); F_('m_suit', 'phone', 37.6, 16.4, 2.3)          # and two by the crane, one of them looking up
for g in sc.figs[-3:-1]: pass
P1 = [(-20.2, 5.9), (-14.6, 4.4), (-12.9, -.8), (-6, -1.4), (-1.2, 4), (-.9, 14), (2.2, 20.5), (2.45, 25.6), (3.1, 30), (4.7, 37.5), (5.9, 41.8), (5.9, 45.4), (4.4, 52), (3.4, 59.6), (1.4, 61.8), (-.42, 61.4), (-.456, 60.2), (-.36, 57.5, 2.05), (-.3, 56.5, 2.45)]; P2 = [(-.6, 62.4), (-3.4, 60), (-3.3, 52), (-3.4, 47), (-7.0, 43.4), (-7.0, 40)]; sc.extra['paths'] = [dict(pts=[(*p, 0)[:3] for p in P1], loop=False)]; sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', PI) for q in carton()])], 'Hips', (0, .372, -.05)))
for i in range(7): sc.fig(cast.ALL[(i * 3) % 8], 'carry2' if i % 3 else 'carry1', 0, 0, 0, ghost=False, on=0, held='box', s=round((i + rng.uniform(-.25, .25)) / 7, 3) % 1, sp=.86)
print(sorted(CNT.items(), key=lambda e: -e[1])); sc.grid((-12, -4, .2), (12, 148, 5), 4.0); sc.kinds and None
# ---- walking
fence_in = [(-1.2, -4.4), (-29.6, -6.8), (-55.2, 8.4), (-59.2, 60), (-59.2, 125.4), (-25.7, 150.7), (25.7, 150.7), (53.3, 125.4), (58.2, 70), (56.2, 12.4), (31.6, -6.8), (1.2, -4.4)]; sc.walk(fence_in, 0.0); sc.walkbox(-1.2, -5.7, 1.2, -4.0); sc.walkbox(FL[0], FL[1], FL[2], FL[3], .16); sc.blockbox(px0 - .2, py0 - .2, px1 + .2, py1 + .2); sc.solid = sc.solid | {'winlit', 'scrim', 'glass'} if False else sc.solid; sc.soft = ('brick0', 'brick1', 'brick2', 'chunk0', 'chunk2', 'chunk5', 'lath0', 'slate'); sc.free = [(-1.1, -5.8, 1.1, -4.0)]
sc.spawn = [0, -3.4, 0, 0]; sc.extra.update(outdoor=1, floorz=.0125, mirrors=[[-21, 86.6, 21, 129.4, .16]], spots=S, stone=over.stone('wing')); sc.extra['ports'] = [dict(box=[-1.3, -6.2, 1.3, -4.9], to='east', at=[47.24, 52.64, -1.37], mid=[0, -5], u=[1, 0], v=[*over.FD], turn=over.OA, near=17)]
big.credits(ROOT / 'data/wing/credits.json') if (ROOT / 'data/wing').exists() or not (ROOT / 'data/wing').mkdir(parents=True) else None
sc.outdoors(soft=True); _nav = sc.nav; sc.nav = lambda: _nav(cell=.15, body=.25); sc.finish(spp=16 if DRAFT else 144, vspp=40 if DRAFT else 196, ispp=128 if DRAFT else 576, bounces=3)
