"""The Green Room, with the lights off. Boxes of tissues to the ceiling, each with its small red eye; one screen that can see in the dark."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import stocklib, cast
import json as _j; SRC = open(pathlib.Path(__file__).with_name('blue.py')).read(); exec("def crt(" + SRC.split("def crt(")[1].split("V = [dict()")[0]); exec("CARTZ = 1.13" + SRC.split("CARTZ = 1.13")[1].split("sc.add(TV(")[0])
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(2014); X0, X1, Y0, Y1, H = 5.5, 13.1, -12.1, -3.45, 5.4; sc = Scene('green', density=16 if DRAFT else 26, exposure=1.6); sc.room('green', (X0, Y0, 0), (X1, Y1, H), probe=(9.3, -7, 1.6)); o = rect(X0, Y0, X1, Y1); E = edges(o); dh = (X1 - 9.3 - .75, X1 - 9.3 + .75, 0, 3.2)
sc.add(shell(o, H, holes={2: [dh]}, floor='parquet', wallm='green_silk', dado=.95, cornice=crown(1.15), depth=.35)); sc.add(place(surround(1.5, 3.2, .2, .06), *E[2], X1 - 9.3)); sc.add(extrude(rect(6.7, -10.4, 11.9, -4.9), 0, .014, 'green_silk'))
idx = stocklib.index(); SH = stocklib.Sheet(cols=5)
def stock(id_, x, y, a, z=0): L, s, m = SH.add(idx[id_]); k = 'st_' + id_; (k in sc.kinds) or sc.kind(k, [L[0]], [[L[1]], [L[2]]], dist=(9, 20)); sc.put(k, mat4(rotm('z', a), (x, y, z)))
for id_, x, y, a in (('ph_sofa_02', 7.15, -7.4, -math.pi / 2), ('ph_ArmChair_01', 7.0, -4.9, -2.3), ('ph_modern_arm_chair_01', 11.6, -6.3, 1.5), ('ph_ArmChair_01', 11.7, -8.3, 1.9), ('ph_coffee_table_round_01', 8.35, -7.4, 0), ('ph_side_table_01', 7.0, -9.1, 0), ('ph_side_table_tall_01', 11.9, -7.3, 0), ('ph_ClassicNightstand_01', 11.9, -4.9, math.pi / 2)):
    if id_ in idx: stock(id_, x, y, a)
sc.out.mkdir(parents=True, exist_ok=True); SH.write(sc.out / 'things'); sc.extra['atlas'] = 'green/things'; _j.dump({k: {a: v[a] for a in ('name', 'user', 'lic', 'url')} for k, v in SH.credits.items()}, open(sc.out / 'credits.json', 'w'))
def tissue_box(far=0):
    tb = [box(-.115, -.06, 0, .115, .06, .072, 'tissuebox', .004 if far == 0 else 0)]; n = ((9, 6), (3, 2), (1, 1))[far]; g = grid(lambda u, v: ((u - .5) * .085 * (1 + .9 * v), (np.sin(u * 7) * .016 + .012 * np.sin(v * 5)) * (.3 + v), .070 + v * (.085 + .018 * np.sin(u * 5 + 1))), *n, 'tissue', uv=False); g.UV = None; tb.append(smooth(g, 70)); r = (.0060, .0068, .0076)[far]; tb.append(sphere(r, 8, 6, 'ledfloat').move(-.09, .0615, .052) if far == 0 else box(-.09 - r, .0605, .052 - r, -.09 + r, .064, .052 + r, 'ledfloat', skip='yzZxX')); return merged(tb)
def clock(far=0): return merged([lathe([(0, 0), (.13, 0), (.15, .012), (.15, .035), (.135, .042), (.128, .034), (0, .034)], 28 if far == 0 else 10, 'chrome').rot('x', -math.pi / 2), lathe([(0, .0345), (.128, .0345)], 28 if far == 0 else 10, 'clockface').flip().rot('x', -math.pi / 2), box(-.004, .036, -.01, .004, .038, .075, 'label'), box(-.01, .0365, -.004, .105, .0385, .004, 'label'), box(-.007, .036, -.077, .007, .040, -.063, 'ledfloat', skip='yzZxX')])
sc.kind('tissue', tissue_box(), [tissue_box(1), tissue_box(2)], dist=(3.0, 6.5)); sc.kind('clock', clock(), [clock(1)], dist=(4,)); n = 0; ROW = .305
for e, (a, b) in enumerate(E):
    L = float(np.linalg.norm(np.array(b) - np.array(a)))
    for r in range(15):
        z = .335 + r * ROW; gap = (X1 - 9.3 - 1.02, X1 - 9.3 + 1.02) if e == 2 and z < 3.66 else None
        for s0, s1 in ([(.17, L - .17)] if gap is None else [(.17, gap[0]), (gap[1], L - .17)]):
            sc.add(place(box(s0, .0, -.020, s1, .185, 0, 'mahogany', .003, bake='vtx'), a, b, 0, z)) if s1 > s0 else None; s = s0 + .15
            while s < s1 - .13:
                if rng.random() < .055 and r not in (0,): sc.put('clock', wall_m(a, b, s + .02, z + .152, .05) @ mat4(rotm('x', -.10))); s += .34
                else: sc.put('tissue', wall_m(a, b, s, z, .098) @ mat4(rotm('z', rng.normal(0, .09))), tint=tuple(rng.uniform(.8, 1.0, 3))); s += rng.uniform(.262, .300)
                n += 1
        for s in np.arange(.17, L, .86): (gap is None or not gap[0] - .02 < s < gap[1] + .02) and sc.add(place(box(s - .010, .004, 0, s + .010, .176, ROW - .02, 'mahogany', skip='zZy', bake='vtx'), a, b, 0, z)) if r % 1 == 0 and s < .2 else None
for x, y, z in ((8.35, -7.4, .47), (7.0, -9.1, .62), (11.9, -7.3, .72), (11.9, -4.9, .60)): sc.put('tissue', mat4(rotm('z', rng.uniform(0, 6)), (x, y, z))); n += 1
print('watching', n)
# the screen that sees, and what it sees with
MX, MY = 9.3, -10.75; sc.add(TV(MX, MY, 0.0, 'nvscreen'), bake='vtx'); cam = (9.3, Y1 - .16, 3.78); sc.add([box(cam[0] - .05, cam[1] - .10, cam[2] - .045, cam[0] + .05, cam[1] + .10, cam[2] + .045, 'plastic_black', .01, bake='vtx')])
sc.extra['nv'] = dict(p=[cam[0], cam[1] - .14, cam[2]], t=[9.3, -8.6, .45], fov=68, dark=.006, screen=[MX, MY + .30, CARTZ + .43]); sc.lamp((cam[0], cam[1] - .25, cam[2]), (30, 30, 30), r=.10); sc.lamp((9.3, -9.6, 4.9), (4, 4, 4), r=.3)
for i, (x, y) in enumerate(((6.15, -4.2), (6.1, -6.0), (6.2, -10.9), (7.7, -11.3), (10.9, -11.35), (12.4, -10.6), (12.5, -9.2), (12.5, -5.6), (10.75, -4.15), (7.9, -4.1), (10.9, -9.75), (7.75, -9.95), (6.25, -8.35))): sc.fig(cast.ALL[(i * 3) % 8], ('stand0', 'stand2', 'stand1', 'stand3')[i % 4], x, y, math.atan2(-(9.3 - x), (-7.0 - y)), ghost=False)
sc.walkbox(X0 + .2, Y0, X1 - .2, Y1 - .2); sc.walkbox(8.6, Y1 - .3, 10.0, Y1 + .8); sc.blockbox(MX - .5, MY - .4, MX + .5, MY + .36); sc.blockbox(6.6, -8.5, 7.7, -6.3); sc.blockdisc(7.0, -4.9, .48); sc.blockdisc(11.6, -6.3, .45); sc.blockdisc(11.7, -8.3, .48); sc.blockdisc(8.35, -7.4, .46); sc.blockdisc(7.0, -9.1, .28); sc.blockdisc(11.9, -7.3, .25); sc.blockdisc(11.9, -4.9, .3); sc.spawn = [9.3, -4.0, 0, math.pi]
sc.finish(spp=48 if DRAFT else 160, vspp=96 if DRAFT else 384, ispp=100 if DRAFT else 256)
