"""The South Lawn: the pages held back, black, and 1,008 women standing on them with their faces to the house, each holding a light the shape of a redaction."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, drawn, trees, front
from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1008); NW, N = 1884, 2000000; DEP = math.ceil(N / NW) * .26; FX, FY = -188.4, -14.5 - DEP; GZ = -4.9; sc = Scene('lawn_s', density=6 if DRAFT else 9, exposure=2.2)
sc.room('lawn', (-400, -700, -8), (400, -14, 60), probe=(0, -52, 1)); sc.room('house', (-40, -34, -6), (40, 12, 40), probe=(0, -34, 0))
MAP = {'_Shingles-Asphalt01_': 'roof', '[Asphalt_New]': None, 'untitled2': 'pane2', 'untitled1': 'limestone', 'ground widow': 'window', '[Translucent_Glass_Blue]': 'window', 'Blue': 'window', '[Color_008]': 'iron', 'red': None, 'South Door': None}
G = []
for m, c, t in drawn.load(WORK / 'skp/house_ext.npz'):
    mt = MAP.get(m, 'limestone')
    if mt is not None and len(t): G.append((mt, c, t))
O = drawn.orient([t for _, _, t in G], reach=8, rays=40, inside=2); R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]]); byk = {}; DY, DZ = 5.2, -.99; ALL_ = []; er = np.random.default_rng(3)
EYES = [(er.uniform(-58, 58), er.uniform(-60, -26.5), GZ + er.uniform(1.0, 1.8)) for _ in range(90)] + [(er.uniform(-58, 58), er.uniform(-168, -60), GZ + 1.6) for _ in range(30)] + [(er.uniform(-3.5, 3.5), er.uniform(-26, -17.2), GZ + er.uniform(.9, 1.7)) for _ in range(60)]
for (m, c, _), (_, op, sh), (t, both, seen) in zip(G, O, drawn.sided([((t.reshape(-1, 3) + [87.5, 28.7, -7.4]) @ R.T).reshape(-1, 3, 3) + [0, DY, DZ] for t, _, _ in O], EYES)):
    k_ = ((op > .03) | seen) & (t[:, :, 1].min(1) < 9) & (t[:, :, 2].max(1) > GZ + .05); t, both = t[k_], both[k_]; ALL_.append((m, t[t[:, :, 1].min(1) < -6])); t = np.concatenate([t, t[both][:, ::-1]]); q = t.mean(1); t = drawn.cut(t, (-.70, -16.1, GZ + .02), (.78, -14.9, GZ + 2.52)); q = t.mean(1); t = t[~((np.abs(q[:, 0]) > 5.0) & (q[:, 1] < -20.95) & (q[:, 2] < GZ + 1.9))]; n_ = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); t = t[~((t[:, :, 1].min(1) < -16) & (t[:, :, 2].max(1) < GZ + 1.9) & (((np.abs(n_[:, 2]) > 2.0) & (np.abs(t[:, :, 0]).max(1) > 9)) | (np.abs(t[:, :, 0]).max(1) > 20)))];          # what is left of the garden walls
    t = t[~(np.abs(t[:, :, 0]).min(1) > 25.2)]; byk.setdefault(m, []).append(t)
# ---- each window shows the room behind it: supper, the red room, the blue, the one with the lights off, the floodlit one; and upstairs all the same
W1 = front.find(np.concatenate([t for m, t in ALL_ if m == 'limestone']), z=(-.6, 4.2)); W1 += [((s * 18.72 + .03, -13.37 + DY), (0, -1), 1.52, -.13, 3.53) for s in (-1, 1)]; W2 = front.find(np.concatenate([t for m, t in ALL_ if m == 'pane2']), z=(5, 9.5)); W1 += [((-.08, -11.345), (0, -1), 1.52, .02, 3.66), ((-3.768, -9.564), (-.77, -.638), 1.52, .02, 3.66), ((-6.53, -8.14), (0, -1), 1.52, .02, 3.66), ((6.56, -8.14), (0, -1), 1.52, .02, 3.66)]; W2 += [((-3.62, -9.71), (-.77, -.64), 1.54, 5.88, 8.83)]; print('windows', len(W1), len(W2))
room = lambda x: 'win_amber' if x < -13 else 'win_red' if x < -5.3 else 'win_blue' if x < 5.3 else 'win_dark' if x < 13 else 'win_cold'
for c, n, w, z0, z1 in W1: n = np.array(n) if n[1] < 0 else -np.array(n); sc.add(front.pane(c, n, w, z0, z1, room(c[0])), 'house')
for c, n, w, z0, z1 in W2: n = np.array(n) if n[1] < 0 else -np.array(n); sc.add(front.pane(c, n, w, z0, z1, 'win_same', rows=4), 'house')
for x in (10.65, 14.75, 18.84, 22.91): sc.add(front.pane((-x, -8.46), (0, -1), 1.52, -4.01, -2.18, 'win_slips', rows=4), 'house'); sc.add(front.pane((x, -8.46), (0, -1), 1.52, -4.01, -2.18, 'win_towels', rows=4), 'house')          # the messages and the laundry
byk.pop('pane2', None); tot = 0
for m, L in byk.items():
    T = np.concatenate(L)
    if m == 'window':
        w_ = weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), 'night'), 2e-3); l_ = drawn.patches(w_.V, w_.F); T = w_.V[w_.F]; c = T.mean(1); cz = np.bincount(l_, c[:, 2]) / np.bincount(l_); r_ = rng.random(l_.max() + 1); kind = np.where(r_ < .5, 0, 1)
        for q, nm in enumerate(('win_dim', 'night')):
            s_ = kind[l_] == q
            if s_.any(): sc.add([p for p in drawn.split(T[s_], nm, force='vtx', cell=0)], 'house')
        continue
    for p in drawn.split(T, m, wide=.22, big=.25, cell=.9, target=70000 if m == 'limestone' else None, ang=30): sc.add(p, 'house'); tot += len(p.F)
print('house', tot)
# the passage from the oval room, and its other doors, lit
for a, b, c, d in (((-.70, -16.12), (-.70, -16.3), GZ, GZ + 2.52), ((.78, -16.3), (.78, -16.12), GZ, GZ + 2.52)): sc.add(flat(quad((*a, c), (*b, c), (*b, d), (*a, d), 'limestone')), 'house')
sc.add(flat(quad((-.70, -16.12, GZ + 2.52), (-.70, -16.3, GZ + 2.52), (.78, -16.3, GZ + 2.52), (.78, -16.12, GZ + 2.52), 'limestone')), 'house')
for a, r_ in ((-29.5, 7.20), (31.6, 7.23), (-58.25, 7.87), (59.25, 7.89)): t_ = math.radians(a); n_ = (math.sin(t_), -math.cos(t_)); sc.add(front.pane((-.08 + r_ * n_[0], -9.0 + r_ * n_[1]), n_, 1.88, GZ + .02, GZ + 2.95, 'win_amber', rows=6, cols=4), 'house')
# ---- the ground
gx, gy = 120, 100; X = np.linspace(FX, -FX, gx); Y = np.linspace(FY, FY + DEP, gy); XX, YY = np.meshgrid(X, Y)
def hgt(x, y): k = np.clip((-27 - y) / 14, 0, 1); k = k * k * (3 - 2 * k); return GZ + k * (-.25 + .16 * np.sin(x * .031 + 1) * np.sin(y * .027 + 2) + .07 * np.sin(x * .09) * np.sin(y * .08 + 1)) - k * .9 * np.clip((-60 - y) / 200, 0, 1)
Z = hgt(XX, YY); i = np.arange((gx - 1) * (gy - 1)); a = (i // (gx - 1)) * gx + i % (gx - 1); F = np.r_[np.c_[a, a + 1, a + gx + 1], np.c_[a, a + gx + 1, a + gx]]; sc.add(smooth(Part(np.c_[XX.ravel(), YY.ravel(), Z.ravel()], F, 'blackfield', bake='lm'), 90), 'lawn', scale=(2.2 if DRAFT else 3.4) / sc.density, tag='blackfield')
sc.add(Part([(-900, -1200, GZ - 1.9), (900, -1200, GZ - 1.9), (900, 40, GZ - 1.9), (-900, 40, GZ - 1.9)], [(0, 1, 2), (0, 2, 3)], 'asphalt', bake='vtx'), 'lawn'); sc.out.mkdir(parents=True, exist_ok=True); hgt(*np.meshgrid(np.linspace(-60, 60, 256), np.linspace(-150, -14.5, 256))).astype('<f4').tofile(sc.out / 'ground.f32'); sc.extra['ground'] = dict(o=[-60, -150], s=[120, 135.5], n=256)
# ---- the monument, a mile off, brought nearer
mk('obelisk', None, 1, (.86, .86, .84), .9, emit=(.95, .94, .90)); mk('beacon', None, 1, (1, .1, .05), 1, 0, emit=(30, 1.0, .5), flags=2); MY = -880; b, t, h = 8.4, 5.2, 152; V = [(sx * b, MY + sy * b, GZ - 6) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * t, MY + sy * t, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(0, MY, h + 17)]; sc.add(flat(Part(V, [f for k in range(4) for f in ((k, (k + 1) % 4, (k + 1) % 4 + 4), (k, (k + 1) % 4 + 4, k + 4))] + [(4 + k, 4 + (k + 1) % 4, 8) for k in range(4)], 'obelisk', bake='vtx')), 'lawn')
for s in (-1, 1): sc.add(sphere(.62, 8, 6, 'beacon', bake='vtx').move(s * 2.3, MY + 4.6, h + 5), 'lawn')
# ---- trees at the edges
for k in range(3): L, tp = trees.bare(k + 2, 17 + k * 2.5, .50 + .06 * k, .42 + .05 * k); sc.kind(f'tree{k}', L[0], L[1:], dist=(26, 85))
for i, (x, y) in enumerate([(s * (62 + 7 * rng.random() + 30 * (j % 2)), -26 - j * 13 + rng.normal(0, 3)) for s in (-1, 1) for j in range(13)] + [(s * rng.uniform(120, 260), rng.uniform(-300, -20)) for s in (-1, 1) for _ in range(30)] + [(rng.uniform(-260, 260), rng.uniform(-420, -300)) for _ in range(60)]):
    if abs(x) < 16 and y < -290: continue
    sc.put(f'tree{i % 3}', mat4(rotm('z', rng.uniform(0, 6.28)) * rng.uniform(.85, 1.2), (x, y, float(hgt(np.array(x), np.array(max(y, FY)))) - .15)), room='lawn'); sc.blockdisc(x, y, .6)
# ---- light on the house
for x, tx in ((-29, -24), (-20, -15), (-13, -7), (-8.0, -1.5), (8.0, 1.5), (13, 7), (20, 15), (29, 24)): sc.spot((x, -30.5, GZ + .35), (tx - x, 14.5 if abs(tx) > 9 else 9.5, 9.5), (165, 162, 150), 24, 50, r=.18, glow=.012); sc.blockdisc(x, -30.5, .3)
front.uplights(sc, [w for w in W1 if abs(w[0][0]) > 8.6], GZ, aim=11.0, I=150, a0=7, a1=21, keep=lambda x, y: abs(x) > 8.4); [l.update(d=unit(np.array(l['d'], float))) for l in sc.lights if l['range'] == 26]          # a narrow beam only if its direction is of unit length
for x in (-3.4, 3.4): sc.lamp((x, -18.6, GZ + 3.0), (7, 5.0, 2.8), r=.15, glow=.008)
sc.extra['skyGlow'] = [0, -2, 4, 0.055]; sc.sun((.30, .60, -.72), (.105, .118, .150), soft=.03); sc.sky = ((.010, .015, .028), (.036, .034, .040), (.01, .01, .012)); sc.extra['skyLow'] = [.050, .045, .050]
# ---- 1,008
SX, SY, C0, R0, NC, NR = 2.6, 3.4, -18.5 * 2.6, -34.0, 38, 28; mk('barlight', None, 1, (1, 1, 1), 1, 0, emit=(7.5, 7.7, 7.9), flags=2); W_ = (.40, .46, .52, .60); sc.held = {f'bar{k}': ([box(-w / 2, -.008, -.030, w / 2, .008, .030, 'barlight')], 'Hips', (0, .285, .095)) for k, w in enumerate(W_)}; n = 0
for r in range(NR):
    for c in range(NC):
        if c in (18, 19): continue
        x, y = C0 + c * SX + rng.normal(0, .06), R0 - r * SY + rng.normal(0, .07); sc.fig(cast.WOMEN[int(rng.integers(5))], 'hold', x, y, rng.normal(0, .05), z=float(hgt(np.array(x), np.array(y))), ghost=r < 6, held=f'bar{int(rng.choice(4, p=(.3, .3, .25, .15)))}', k=round(float(rng.uniform(.95, 1.05)), 3)); n += 1; sc.blockdisc(x, y, .30, 8)
print('women', n); sc.extra['vigil'] = [C0, R0, SX, SY, NC, NR, 1.03, .285]; sc.grid((-60, -140, -4.5), (60, -20, 1), 8.0)
sc.walk([(-58, -26.2), (58, -26.2), (58, -168), (-58, -168)], GZ); sc.walk([(-3.6, -16.3), (3.6, -16.3), (3.9, -26.4), (-3.9, -26.4)], GZ); sc.walkbox(-.70, -16.9, .78, -15.2, GZ)
sc.extra.update(near=1, outdoor=1, field=[FX, FY, N, 0], withheld=1, gz=GZ); sc.spawn = [0, -139.5, GZ, 0]; _nav = sc.nav; sc.nav = lambda: _nav(cell=.25, body=.25)
sc.finish(spp=32 if DRAFT else 224, vspp=96 if DRAFT else 640, ispp=64 if DRAFT else 196)
