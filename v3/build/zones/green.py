"""The Green Room, with the lights off. Tissue boxes and clocks, each with its small red eye; one screen that can see in the dark."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import stocklib, cast
import json as _j; exec(open(pathlib.Path(__file__).with_name('blue.py')).read().split("def crt(")[1].split("V = [dict()")[0].join(["def crt(", ""]))
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(2014); X0, X1, Y0, Y1, H = 5.5, 13.1, -12.1, -3.45, 5.4; sc = Scene('green', density=16 if DRAFT else 26, exposure=1.6); sc.room('green', (X0, Y0, 0), (X1, Y1, H), probe=(9.3, -7, 1.6)); o = rect(X0, Y0, X1, Y1); E = edges(o); dh = (X1 - 9.3 - .75, X1 - 9.3 + .75, 0, 3.2)
sc.add(shell(o, H, holes={2: [dh]}, floor='parquet', wallm='green_silk', dado=.95, cornice=crown(1.15), depth=.35)); sc.add(place(surround(1.5, 3.2, .2, .06), *E[2], X1 - 9.3)); sc.add(place(mantel(1.8, 1.45, 1.1, .98, .3), *E[1], 4.3)); sc.add(place(picture(1.2, 1.6, 'gold', .14), *E[1], 4.3, 2.7, .02)); [sc.add(place(window(1.4, .5, 4.2, swagm='drape_green'), *E[0], x - X0)) for x in (7.4, 11.2)]; sc.add(extrude(rect(6.6, -10.9, 12.0, -4.9), 0, .014, 'green_silk'))
for x, z, w, h in ((X0 + 0, 0, 0, 0),): pass
[sc.add(place(picture(w, h, 'gold', .12), *E[3], Y1 - y, z, .02)) for y, z, w, h in ((-5.2, 2.5, .9, 1.2), (-7.8, 2.6, 1.4, 1.9), (-10.5, 2.5, .9, 1.2))]
# furniture for people to sit with their backs to things
idx = stocklib.index(); SH = stocklib.Sheet(cols=5)
def stock(id_, x, y, a, z=0): L, s, m = SH.add(idx[id_]); k = 'st_' + id_; (k in sc.kinds) or sc.kind(k, [L[0]], [[L[1]], [L[2]]], dist=(9, 20)); sc.put(k, mat4(rotm('z', a), (x, y, z)))
for id_, x, y, a in (('ph_sofa_02', 8.0, -9.9, 0), ('ph_ArmChair_01', 6.9, -7.6, -1.6), ('ph_modern_arm_chair_01', 11.3, -9.2, 1.2), ('ph_vintage_day_bed', 11.6, -5.9, 1.57), ('ph_coffee_table_round_01', 9.2, -8.0, 0), ('ph_side_table_01', 6.4, -9.8, 0), ('ph_side_table_tall_01', 12.4, -7.7, 0), ('ph_ClassicNightstand_01', 6.2, -5.6, -1.57)):
    if id_ in idx: stock(id_, x, y, a)
sc.out.mkdir(parents=True, exist_ok=True); SH.write(sc.out / 'things'); sc.extra['atlas'] = 'green/things'; _j.dump({k: {a: v[a] for a in ('name', 'user', 'lic', 'url')} for k, v in SH.credits.items()}, open(sc.out / 'credits.json', 'w'))
def tissue_box():
    tb = [box(-.115, -.06, 0, .115, .06, .072, 'tissuebox', .004)]; g = grid(lambda u, v: ((u - .5) * .085 * (1 + .9 * v), (np.sin(u * 7) * .016 + .012 * np.sin(v * 5)) * (.3 + v), .070 + v * (.085 + .018 * np.sin(u * 5 + 1))), 8, 5, 'tissue', uv=False); g.UV = None; tb.append(smooth(g, 70)); tb.append(sphere(.0055, 8, 6, 'ledfloat').move(-.09, .0615, .052)); return merged(tb)
def clock(): return merged([lathe([(0, 0), (.13, 0), (.15, .012), (.15, .035), (.135, .042), (.128, .034), (0, .034)], 28, 'chrome').rot('x', -math.pi / 2), lathe([(0, .0345), (.128, .0345)], 28, 'clockface').flip().rot('x', -math.pi / 2), box(-.004, .036, -.01, .004, .038, .075, 'label'), box(-.01, .0365, -.004, .105, .0385, .004, 'label'), sphere(.006, 8, 6, 'ledfloat').move(0, .038, -.07)])
sc.kind('tissue', tissue_box(), [tissue_box()], dist=(9,)); sc.kind('clock', clock(), [clock()], dist=(9,)); nt = 0
for i in range(74):
    e = int(rng.integers(4)); a, b = E[e]; L = float(np.linalg.norm(np.array(b) - np.array(a))); s = rng.uniform(.3, L - .3); z = rng.choice([.955, .955, 1.5, 2.1, 0.0, 3.6])
    if e == 2 and abs(s - (X1 - 9.3)) < 1.2: continue
    if e == 1 and abs(s - 4.3) < 1.1: z = 1.455
    sc.put('tissue', wall_m(a, b, s, z, .10 if z else rng.uniform(.3, 1.2)) @ mat4(rotm('z', rng.normal(0, .25)))); nt += 1
    if z in (1.5, 2.1, 3.6): sc.add(place(box(-.16, 0, -.02, .16, .17, 0, 'mahogany', .004, bake='vtx'), a, b, s, z))
for x, y, z in ((9.2, -8.0, .47), (6.4, -9.8, .62), (12.4, -7.7, .72), (6.2, -5.6, .60)): sc.put('tissue', mat4(rotm('z', rng.uniform(0, 6)), (x, y, z)))
for i in range(13): e = [0, 1, 3, 3, 1, 0, 2, 3, 1, 0, 3, 2, 1][i]; a, b = E[e]; L = float(np.linalg.norm(np.array(b) - np.array(a))); s = L * ((i * .618 + .13) % 1) * .9 + .3; sc.put('clock', wall_m(a, b, s, 3.55 + .5 * ((i * .37) % 1), .004))
print('watching', nt + 4 + 13)
# the screen that sees
sc.add([p.rot('z', -.55).move(7.9, -4.35, .74) for p in crt(w=.62, h=.52, d=.5, body='crt_dark', bez=.04, screen='nvscreen')]); sc.add([box(7.5, -4.95, 0, 8.3, -4.05, .74, 'mahogany', .008)]); cam = (X1 - .35, Y0 + .4, 3.5); sc.add([box(cam[0] - .06, cam[1] - .05, cam[2] - .05, cam[0] + .06, cam[1] + .12, cam[2] + .05, 'plastic_black', .01)])
sc.extra['nv'] = dict(p=list(cam), t=[8.6, -5.6, .9], fov=74, dark=.010); sc.lamp((cam[0] - .1, cam[1] + .2, cam[2]), (26, 26, 26), r=.06); sc.sun((-.2, .4, -1), (.02, .02, .02), soft=.2)
# who else is in here
for i, (x, y, c) in enumerate(((6.05, -4.5, 'stand0'), (6.0, -8.7, 'stand2'), (7.3, -11.4, 'stand0'), (9.7, -11.5, 'stand1'), (12.5, -10.4, 'stand0'), (12.55, -4.4, 'stand0'), (10.9, -7.6, 'stand2'), (8.4, -6.6, 'stand0'), (12.45, -8.8, 'stand0'))): sc.fig(cast.ALL[(i * 3) % 8], c, x, y, math.atan2(-(8.9 - x), (-5.2 - y)))
sc.walkbox(X0 + .05, Y0, X1 - .05, Y1); sc.walkbox(8.6, Y1 - .1, 10.0, Y1 + .8); sc.blockbox(7.4, -5.0, 8.4, -4.0); sc.blockbox(6.9, -10.5, 9.1, -9.3); sc.blockdisc(6.9, -7.6, .5); sc.blockdisc(11.3, -9.2, .5); sc.blockdisc(9.2, -8.0, .5); sc.blockbox(11.1, -7.0, 12.1, -4.9); sc.blockbox(X1 - .6, -8.8, X1, -6.8); [sc.blockdisc(f['p'][0], f['p'][1], .28) for f in sc.figs]; sc.spawn = [9.3, -4.0, 0, math.pi]
sc.finish(spp=48 if DRAFT else 160, vspp=96 if DRAFT else 384, ispp=100 if DRAFT else 256)
