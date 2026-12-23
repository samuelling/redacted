"""The Blue Room: more than two thousand videos, no signal, one person watching."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(2000); CX, CY, A_, B_, H = 0, -9.7, 4.75, 6.25, 5.6; sc = Scene('blue', density=14 if DRAFT else 26, exposure=1.5); sc.room('blue', (-A_, CY - B_, 0), (A_, CY + B_, H), probe=(0, -8.6, 1.5)); o = oval(CX, CY, A_, B_, 72); door = [i for i, (a, b) in enumerate(edges(o)) if abs((a[0] + b[0]) / 2) < .90 and a[1] > CY]; holes = {i: [(0, 9, 0, 3.3)] for i in door}
sc.add(shell(o, H, holes=holes, floor='parquet', wallm='blue_silk', dado=.95, cornice=crown(1.1), dentils=False, depth=.3)); sc.add([p for p in place(surround(1.75, 3.3, .2, .06), (1.2, CY + B_ - .05), (-1.2, CY + B_ - .05), 1.2)])
sc.add(extrude(oval(0, CY - .3, 2.1, 2.9, 48), .0, .016, 'blue_silk'))
def crt(w=.40, h=.34, d=.38, body='crt', bez=.028, screen='bluescreen', far=0, knobs=True):
    """An old monitor facing +y, standing on z = 0."""
    P = [box(-w / 2, -.09, 0, w / 2, 0, h, body, .010 if far == 0 else .0)]; b = P[0]; bk = box(-w * .40, -d, h * .06, w * .40, -.085, h * .90, body, .02 if far == 0 else 0); bk.V[bk.V[:, 1] < -.2, 0] *= .74; bk.V[bk.V[:, 1] < -.2, 2] = h * .12 + (bk.V[bk.V[:, 1] < -.2, 2] - h * .12) * .78; P.append(bk); x0, x1, z0, z1 = -w / 2 + bez, w / 2 - bez, bez * 1.9, h - bez; n = [7, 3, 1][far]
    f = lambda u, v: (x1 + (x0 - x1) * u, .006 + .013 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) if far < 2 else .006 + 0 * u, z0 + (z1 - z0) * v); s = grid(f, n, n, screen, uv=False); s.UV = None; P.append(smooth(s, 80))
    if far == 0: P.append(sweep([(0, 0), (-.012, .006), (-.012, .012), (0, .012)], [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], closed=True, mat='crt_dark', up=(0, 1, 0), caps=False)); P += [box(w * .28 + i * .02, 0, bez * .6, w * .28 + i * .02 + .010, .006, bez * 1.1, 'crt_dark') for i in range(3)]
    return merged(P)
V = [dict(), dict(w=.36, h=.31, d=.34, body='crt_dark'), dict(w=.44, h=.37, d=.40, body='crt'), dict(w=.40, h=.36, d=.36, body='crt_dark', bez=.034)]
for i, v in enumerate(V): sc.kind(f'crt{i}', crt(**v), [crt(far=1, **v), crt(far=2, **v)], dist=(3, 7))
n = 0; TOTAL = 2000; rows = [(.24, 13), (.68, 10), (1.10, 7), (1.50, 4), (1.88, 2), (2.2, 1)]
slots = []
for off, lv in rows:
    t = np.linspace(0, math.tau, 2000, endpoint=False); P = np.c_[(A_ - off) * np.cos(t), (B_ - off) * np.sin(t)]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; m = int(s[-1] / .432)
    for z in range(lv):
        for i in range(m):
            q = (i + .5 * (z % 2)) / m * s[-1]; a = np.interp(q % s[-1], s, np.r_[t, math.tau]); x, y = (A_ - off) * math.cos(a), (B_ - off) * math.sin(a)
            if y > 0 and abs(x) < 1.02 + off * .12: continue
            slots.append((z, off, x, CY + y, math.atan2(math.sin(a) / (B_ - off), math.cos(a) / (A_ - off))))
slots.sort(key=lambda s: (s[1] + s[0] * .001)); print('slots', len(slots)); pick = slots[:TOTAL]
for z, off, x, y, a in pick: k = int(rng.integers(4)); sc.put(f'crt{k}', mat4(rotm('z', a + math.pi / 2 + rng.normal(0, .05)), (x + rng.normal(0, .008), y + rng.normal(0, .008), z * .372 + .002)), tint=tuple(rng.uniform(.8, 1.05) * np.array([1, rng.uniform(.95, 1), rng.uniform(.84, 1)]))); n += 1
print('screens', n)
sc.add([p.rot('z', 0).move(0, CY - 2.55, .62) for p in crt(w=.72, h=.60, d=.58, body='crt_dark', bez=.045, screen='clockscreen')]); sc.add([box(-.5, CY - 3.0, 0, .5, CY - 2.35, .62, 'iron', .006)])
c = [p.rot('z', math.pi).move(0, CY + .25, 0) for p in ballroom_chair('mahogany', 'blue_silk')]; sc.add([smooth(p, 40) for p in c], bake='vtx'); sc.fig('m_suit', 'sit', 0, CY + .20, math.pi); sc.sky = ((0, 0, 0),) * 3
sc.lamp((0, CY + B_ + .6, 2.6), (1.4, 1.0, .62), r=.3); W = lambda k: [(0 + (A_ - k) * math.cos(t), CY + (B_ - k) * math.sin(t)) for t in np.linspace(0, math.tau, 40, endpoint=False)]; sc.walk(W(2.45)); sc.walkbox(-.86, CY + B_ - 2.9, .86, CY + B_ + .9); sc.blockdisc(0, CY + .22, .32); sc.blockbox(-.55, CY - 3.2, .55, CY - 2.2); sc.spawn = [0, CY + B_ - .6, 0, math.pi]; sc.extra.update(pulse=1)
sc.finish(spp=64 if DRAFT else 256, vspp=128 if DRAFT else 512, ispp=144 if DRAFT else 400, clamp=12)
