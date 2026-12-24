"""The Red Room: the chair from the search photographs, and the faces that hung round it, turned inside out so they follow you."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import old, faces
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1853); X0, X1, Y0, Y1, H = -12.4, -5.5, -12.1, -3.45, 5.4; sc = Scene('red', density=18 if DRAFT else 34, exposure=1.7); sc.room('red', (X0, Y0, 0), (X1, Y1, H), probe=(-9, -6.2, 1.7)); o = rect(X0, Y0, X1, Y1); E = edges(o); dh = (X1 + 9.0 - .75, X1 + 9.0 + .75, 0, 3.2); wx = (-11.2, -6.7)
sc.add(shell(o, H, holes={2: [dh]}, floor='red_carpet', wallm='red_silk', dado=.95, cornice=crown(1.15), depth=.35)); sc.add(place(surround(1.5, 3.2, .2, .06), *E[2], X1 + 9.0)); sc.add(place(mantel(1.8, 1.45, 1.1, .98, .3), *E[3], 4.3))
# the operatory, where a settee would be
from lib import dental
O = old.objects(); M_ = old._M(); cx, cy = -8.95, -8.3; TILT = -.10; sc.add([p.rot('z', TILT).move(cx, cy, .006) for p in dental.chair() + dental.lamp() + dental.cart(-1.0, -.35, 1.15) + dental.stool(.86, -.95, .4)]); sc.add([p.rot('z', math.pi).move(cx + .1, Y0 + .42, 0) for p in old.parts(O.operatory_counter(M_))])
sc.add(polygon([rect(cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9)], .006, 'tiles')); sc.add([box(cx - 1.93, cy - 1.93, 0, cx + 1.93, cy + 1.93, .005, 'plastic_white', skip='zZ', bake='vtx')])
# the faces
kinds = []; deep = []          # how far each reaches back to the wall
for s in range(6):
    inn, rim, out = (weld(q, 1e-6) for q in faces.cast(s)); S = lambda q, t, a=180: smooth(weld(simplify(q, t), 1e-6) if t else q, a); L = [[S(inn, 0), S(rim, 0, 55), S(out, 900)], [S(inn, 900), S(rim, 0, 55), S(out, 260)], [S(inn, 260), S(rim, 160, 70), S(out, 90)], [S(inn, 90), S(rim, 60, 70)]]
    if s == 0: print('face', [sum(len(p.F) for p in q) for q in L], L[0][0].V.min(0).round(3), L[0][0].V.max(0).round(3))
    sc.kind(f'face{s}', L[0], L[1:], dist=(1.7, 3.6, 8)); kinds.append(f'face{s}'); deep.append(-min(p.V[:, 1].min() for p in L[0]))
n = 0
for (a, b), gaps in zip(E, ([], [], [(dh[0] - .3, dh[1] + .3, 0, 3.75)], [(4.3 - 1.15, 4.3 + 1.15, 0, 1.75)])):
    L = float(np.linalg.norm(np.array(b) - np.array(a))); nx = int((L - .5) / .262); z = 1.30
    for r in range(10):
        for i in range(nx - (r % 2)):
            s = L / 2 + (i - (nx - 1 - (r % 2)) / 2) * .262 + rng.normal(0, .010); zz = z + rng.normal(0, .012)
            if any(g[0] - .13 < s < g[1] + .13 and zz - .15 < g[3] for g in gaps): continue
            k = rng.uniform(.90, 1.12); j = int(rng.integers(6)); sc.put(kinds[j], wall_m(a, b, s, zz, deep[j] * k + .006) @ mat4(rotm('y', rng.normal(0, .045)) * k), tint=tuple(rng.uniform(.86, 1) * np.array([1, .985, .95]))); n += 1
        z += .325
print('faces', n)
sc.spot((cx + .02, cy - .37, 1.90), (0, .10, -1), (17, 16.2, 14.6), 44, 68, r=.08, glow=.010); sc.add(sphere(.05, 10, 8, 'safelight', bake='vtx').move(X0 + .5, Y1 - .5, H - .75)); sc.add(sphere(.05, 10, 8, 'safelight', bake='vtx').move(X1 - .5, Y0 + .5, H - .75)); [sc.lamp((x, y, H - .75), (6.5, .30, .10), r=.05, glow=.006) for x, y in ((X0 + .5, Y1 - .5), (X1 - .5, Y0 + .5))]
[sc.add(tube([(x, y, H), (x, y, H - .70)], .008, 5, 'iron', bake='vtx')) for x, y in ((X0 + .5, Y1 - .5), (X1 - .5, Y0 + .5))]
from lib.materials import M as mk; mk('flashlens', None, 1, (.75, .78, .80), .15)
sc.held = dict(camera=(merged([box(-.070, -.030, -.045, .070, .030, .045, 'plastic_black', .008), box(-.028, -.026, .045, .028, .026, .066, 'plastic_black', .006), lathe([(0, 0), (.036, 0), (.036, .012), (.033, .016), (.033, .052), (.037, .058), (.037, .078), (.031, .078), (.029, .070), (0, .068)], 20, 'plastic_black', bake='vtx').rot('x', -math.pi / 2).move(0, .028, -.004), sphere(.0275, 14, 8, 'glass').scale(1).move(0, .083, -.004), box(-.034, -.024, .068, .034, .036, .128, 'plastic_black', .006), box(-.030, .036, .074, .030, .039, .122, 'flashlens')]), 'Head', (0, .150, .072)))
sc.fig('m_suit', 'shoot', cx + 1.5, cy + 1.75, 2.45, held='camera'); sc.fig('f_coat', 'stand0', -6.6, -5.0, 2.2); sc.fig('m_heavy', 'stand2', -11.6, -10.8, -1.0)
sc.extra.update(flash=dict(p=[cx + 1.36, cy + 1.58, 1.80], c=[1, .97, .92], k=26, every=9), stairlight=0); sc.walkbox(X0 + .05, Y0, X1 - .05, Y1); sc.walkbox(-9.7, Y1 - .1, -8.3, Y1 + .8); sc.blockbox(cx - .50, cy - 1.0, cx + .45, cy + 1.05); sc.blockbox(cx - 1.35, cy - .8, cx - .6, cy + .15); sc.blockdisc(cx + .78, cy - 1.03, .26); sc.blockbox(cx - 1.35, Y0, cx + 1.45, Y0 + .85); sc.blockbox(X0, 0, X0, 0) if 0 else None; sc.blockbox(X0, Y1 - 5.6, X0 + .55, Y1 - 3.0); sc.spawn = [-9.0, -4.3, 0, math.pi]
sc.finish(spp=48 if DRAFT else 192, vspp=128 if DRAFT else 512, ispp=100 if DRAFT else 324)
