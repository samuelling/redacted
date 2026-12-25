"""The North Lawn: one sheet for every file number, EFTA00000001 to EFTA02731783, as far as they go."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import cv2
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, drawn, trees, front, wings, mound
from lib.materials import M as mk
mk('lampglobe', None, 1, (1, .9, .75), .6, 0, emit=(5.2, 3.7, 2.1), flags=3);
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1600); NW, N = 1884, 2731783; FX, FY = -188.4, 13.0; DEP = math.ceil(N / NW) * .26; GZ = -1.22
sc = Scene('lawn_n', density=6 if DRAFT else 9, exposure=2.4); sc.room('lawn', (-400, 13, -4), (400, 600, 60), probe=(0, 60, 6)); sc.room('house', (-40, -10, -4), (40, 40, 40), probe=(0, 30, 4)); sc.room('westwing', (-115, -40, -6), (-38, 20, 30), probe=(-72, 21, 2.0)); sc.room('eastwing', (26, -110, -6), (160, 26, 45), probe=(70, 27, 4.0)); wings.mats(); wings.kinds(sc); wings.row_kinds(sc)
# ---- the house, from Sam's exterior model: only what the north can see
MAP = {'_Shingles-Asphalt01_': 'roof', '[Asphalt_New]': None, '_Paver Diagonal_': 'limestone', 'untitled2': 'pane2', 'untitled1': 'limestone', 'ground widow': 'window', '[Translucent_Glass_Blue]': 'lampglobe', 'Blue': None, '[Color_008]': 'iron', '[Color_002]': 'limestone', '_Concrete-rough_': 'limestone', 'red': None}
G = []
for m, c, t in drawn.load(WORK / 'skp/house_ext.npz'):
    mt = MAP.get(m, 'limestone')
    if mt is None or 'SS1' in str(c): continue          # the model's own cardboard man, for scale
    if len(t): G.append((mt, c, t))
O = drawn.orient([t for _, _, t in G], reach=8, rays=40, inside=2); R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]]); byk = {}; ALL_ = []; er = np.random.default_rng(3)
EYES = [(er.uniform(-60, 60), er.uniform(26.5, 70), GZ + er.uniform(1.0, 1.8)) for _ in range(90)] + [(er.uniform(-70, 70), er.uniform(70, 130), GZ + 1.6) for _ in range(25)] + [(er.uniform(-7.6, 7.6), er.uniform(13.6, 24.6), er.uniform(1.0, 1.8)) for _ in range(60)] + [(er.uniform(-50, 50), er.uniform(27, 40), GZ + 1.6) for _ in range(20)]
FARE = EYES + [(x, y, GZ + 1.64) for x in np.arange(-94, 95, 9.4) for y in (28.8, 36, 48, 70, 105, 150)] + [(x, 15.2, GZ + 1.64) for x in (-93, -84, -72)] + [(x, 14.0, GZ + 1.64) for x in (-58, -46, -34)] + wings.HIGH_N          # the wings are looked at from farther along
for (m, c, _), (_, op, sh), (t, both, seen) in zip(G, O, drawn.sided([((t.reshape(-1, 3) + [87.5, 28.7, -7.4]) @ R.T).reshape(-1, 3, 3) for t, _, _ in O], FARE)):
    k_ = (((op > .03) | seen) & (t[:, :, 1].max(1) > -1.7)) | (seen & (((t[:, :, 0].max(1) < -24.5) & (t[:, :, 0].min(1) > -26.4)) | ((t[:, :, 2].max(1) > 10.2) & (np.abs(t[:, :, 0]).max(1) < 26.4)))); t, both = t[k_], both[k_]; ALL_.append((m, t[t[:, :, 1].max(1) > 11])); t = np.concatenate([t, t[both][:, ::-1]]); q = t.mean(1); t = t[~((np.abs(q[:, 0]) < 8.35) & (q[:, 1] > 12.55) & (q[:, 1] < 25.45) & (q[:, 2] > 10.55) & (q[:, 2] < 12.0) & (np.ptp(t[:, :, 2], axis=1) < .02))]; q = t.mean(1); t = t if m != 'lampglobe' else t[np.abs(q[:, 0]) < 1.2]; t = t[t[:, :, 2].max(1) > GZ - .3]; t = drawn.cut(t, (-1.02, 11.5, .02), (1.02, 16.5, 3.05)); t = drawn.cut(t, (-1.95, 24.05, .015), (1.95, 27.5, 1.6)); t = wings.not_east(t); byk.setdefault(m, []).append(t)
W1 = [w for w in front.find(np.concatenate([t for m, t in ALL_ if m == 'limestone']), z=(.4, 5.2)) if w[0][1] > 12]; W2 = [w for w in front.find(np.concatenate([t for m, t in ALL_ if m == 'pane2']), z=(6, 10.5)) if w[0][1] > 12]; print('windows', len(W1), len(W2))
for c, n, w, z0, z1 in W1: sc.add(front.pane(c, (0, 1), w, z0, z1, 'win_cold' if c[0] > 13 else 'win_amber'), 'house')
for c, n, w, z0, z1 in W2: sc.add(front.pane(c, (0, 1), w, z0, z1, 'win_same', rows=4), 'house')
sc.add(wings.west_end([(m, np.concatenate(L)) for m, L in byk.items()]), 'house'); byk.pop('pane2', None); tot = 0
for m, L in byk.items():
    T = np.concatenate(L)
    if m == 'window':
        w_ = weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), 'night'), 2e-3); l_ = drawn.patches(w_.V, w_.F); T = w_.V[w_.F]; c = T.mean(1); cz = np.bincount(l_, c[:, 2]) / np.bincount(l_); rng.random(42); r_ = np.random.default_rng(5).random(l_.max() + 1); kind = np.where(r_ < .5, 0, 1)
        for q, nm in enumerate(('win_dim', 'night')):
            s_ = kind[l_] == q
            if s_.any(): sc.add([p for p in drawn.split(T[s_], nm, force='vtx', cell=0)], 'house')
        continue
    if m == 'limestone':          # the porch and the door: light at the corners alone made metal of the columns, and white blades of the mouldings
        n_ = len(T); T = drawn.single(T); print('faces in faces', n_ - len(T)); q = T.mean(1); co_ = (np.abs(q[:, 0]) < 9.6) & (q[:, 1] > 12.0) & (q[:, 1] < 26.5) & (q[:, 2] < 10.6); [sc.add(a_, 'house') for l_ in drawn.leaves(T[co_]) for p in drawn.split(l_, m, force='lm', cell=0, ang=30) for a_ in drawn.apart(p)]; print('porch', int(co_.sum())); T = T[~co_]
    for p in drawn.split(T, m, wide=.22, big=.25, cell=.9, target=60000 if m == 'limestone' else None, ang=30): sc.add(p, 'house'); tot += len(p.F)
print('house', tot)
sc.add(wings.torn_end([e for e in FARE if e[0] > 20]), 'eastwing')          # its east end is torn open
# its floor: there is none in the model past the inner steps, where the drive went under
sc.add([sliced(box(-8.2, 17.86, -.16, 8.2, 25.62, .0, 'limestone', .008, skip='z'), .8), *[box(x0, 17.86, GZ - .1, x1, 25.62, -.15, 'limestone', skip='zZ') for x0, x1 in ((-8.2, -7.9), (7.9, 8.2))]], 'house')
# the ceiling of the portico, coffered
CX0, CX1, CY0, CY1, CZ = -8.25, 8.30, 12.55, 25.35, 10.62; sc.add(polygon([rect(CX0, CY0, CX1, CY1), *[[(x0, y0), (x0, y1), (x1, y1), (x1, y0)] for x0, x1 in ((-7.3, -2.75), (-2.25, 2.35), (2.85, 7.4)) for y0, y1 in ((13.6, 16.95), (17.45, 20.8), (21.3, 24.4))]], CZ, 'limestone', up=False), 'house')
for x0, x1 in ((-7.3, -2.75), (-2.25, 2.35), (2.85, 7.4)):
    for y0, y1 in ((13.6, 16.95), (17.45, 20.8), (21.3, 24.4)): sc.add(polygon([rect(x0, y0, x1, y1)], CZ + .34, 'limestone', up=False), 'house'); sc.add([flat(quad(*q, 'limestone', bake='vtx')) for q in (((x0, y0, CZ), (x0, y1, CZ), (x0, y1, CZ + .34), (x0, y0, CZ + .34)), ((x1, y1, CZ), (x1, y0, CZ), (x1, y0, CZ + .34), (x1, y1, CZ + .34)), ((x1, y0, CZ), (x0, y0, CZ), (x0, y0, CZ + .34), (x1, y0, CZ + .34)), ((x0, y1, CZ), (x1, y1, CZ), (x1, y1, CZ + .34), (x0, y1, CZ + .34)))], 'house'); sc.add(along(small_crown(1.1), rect(x0, y0, x1, y1), True, CZ + .34 - .177, 'trim'), 'house')
# ---- the ground: nearly flat, heaped where the wind has put it
gx, gy = 120, 120; X = np.linspace(FX, -FX, gx); Y = np.linspace(FY, FY + DEP, gy); XX, YY = np.meshgrid(X, Y); 
trees_at = [(-38, 34), (36, 30), (-62, 58), (58, 66), (-26, 74), (30, 92), (-84, 100), (88, 40), (-108, 52), (104, 104), (-50, 128), (52, 140), (-128, 140), (134, 70), (0, 168), (-86, 188), (92, 196), (-20, 236), (40, 260), (-140, 230), (148, 180), (-60, 300), (70, 330), (-6, 360)]
def hgt(x, y):
    z = GZ + .10 * np.sin(x * .045 + 1) * np.sin(y * .038 + 2) + .05 * np.sin(x * .13) * np.sin(y * .11 + 1) + .035 * np.sin(x * .41 + y * .2) * np.sin(y * .37)
    z = z + .34 * np.exp(-(((np.abs(x) - 9) / 8.0) ** 2 + ((y - 24) / 3.0) ** 2)) + .5 * np.exp(-((y - 13.3) / 1.6) ** 2) * np.where(x > -26.5, 1, np.where(x < -62, .42, 0) * np.clip((np.abs(x + 84) - 5.2) / 1.5, 0, 1))
    for tx, ty in trees_at: d = np.hypot(x - tx, y - ty - .8); z = z + .30 * np.exp(-(d / 2.2) ** 2)
    return z
low = lambda x, y: .9 * np.clip((x - 26.5) / 3, 0, 1) * np.clip((24.4 - y) / 2.5, 0, 1) * np.clip((146 - x) / 3, 0, 1)          # under the building site it is laid lower: the sheets are still there
Z = hgt(XX, YY) - low(XX, YY); i = np.arange((gx - 1) * (gy - 1)); a = (i // (gx - 1)) * gx + i % (gx - 1); F = np.r_[np.c_[a, a + 1, a + gx + 1], np.c_[a, a + gx + 1, a + gx]]; field = smooth(Part(np.c_[XX.ravel(), YY.ravel(), Z.ravel()], F, 'paperfield', bake='lm', name='field'), 90); sc.add(field, 'lawn', scale=(2.2 if DRAFT else 3.4) / sc.density, tag='paperfield')
sc.add(Part([(-700, -700, GZ - .3), (700, -700, GZ - .3), (700, 900, GZ - .3), (-700, 900, GZ - .3)], [(0, 1, 2), (0, 2, 3)], 'asphalt', bake='vtx'), 'lawn'); g8 = (lambda a, b: hgt(a, b) - low(a, b))(*np.meshgrid(np.linspace(-60, 60, 256), np.linspace(FY, FY + 120, 256))).astype('<f4')
# ---- trees, lamps
tips = {}
for k in range(3): L, tp = trees.bare(k + 2, 17 + k * 2.5, .50 + .06 * k, .42 + .05 * k); sc.kind(f'tree{k}', L[0], L[1:], dist=(26, 85)); tips[k] = tp
sheets(sc, far=70)
for i, (x, y) in enumerate(trees_at + [(rng.uniform(-330, 330), rng.uniform(395, 470)) for _ in range(46)] + [(s * rng.uniform(196, 300), rng.uniform(0, 400)) for s in (-1, 1) for _ in range(34)]):
    k = i % 3; s_ = rng.uniform(.85, 1.2); a = rng.uniform(0, 6.28); z = float(hgt(np.array(x), np.array(y))) - .1 if i < len(trees_at) else GZ - .3; M = mat4(rotm('z', a) * s_, (x, y, z)); sc.put(f'tree{k}', M, room='lawn')
    if i < 12:
        for t in tips[k][rng.choice(len(tips[k]), 46, replace=False)]: q = (M @ np.r_[t, 1])[:3]; sc.put(f'sheet{int(rng.choice([1, 2, 4]))}', mat4(rotm('z', rng.uniform(0, 6.28)) @ rotm('x', rng.uniform(.6, 2.4)), q), room='lawn', tint=(1, .985, .95))
    if i < len(trees_at): sc.blockdisc(x, y, .65)
lamp = [lathe([(0, 0), (.20, 0), (.20, .12), (.13, .20), (.075, .32), (.06, .9), (.055, 2.55), (.085, 2.62), (.05, 2.70), (.12, 2.80), (0, 2.8)], 12, 'iron', angle=30, bake='vtx'), sphere(.19, 14, 10, 'bulb').move(0, 0, 2.98)]; lamp[1].mat = 'lampglobe'
sc.kind('lamp', lamp, [[p.copy() for p in lamp]], dist=(30,))
for s_ in (-1, 1):
    for q in range(9): a = q / 8; x = s_ * (13 + 62 * a ** 1.15); y = 31 + 62 * a ** 1.5; z = float(hgt(np.array(x), np.array(y))); sc.put('lamp', mat4(None, (x, y, z)), room='lawn'); sc.lamp((x, y, z + 2.98), (20, 14.6, 8.6), r=.19, range=60, glow=.016); sc.blockdisc(x, y, .3)
# ---- light on the house: eight hard lamps in the grass; a little moon
for x, tx in ((-30, -20), (-21, -13), (-13.5, -5), (-9.5, 0), (9.5, 0), (13.5, 5), (21, 13), (30, 20)): z = float(hgt(np.array(x), np.array(37.0))) + .35; k_ = .55 if abs(x) > 20 else 1.0; sc.spot((x, 37, z), (tx - x, 12.5 - 37, 8.5 - z), (128 * k_, 124 * k_, 113 * k_), 20, 46, r=.18, glow=.012)          # the ends of the house fall off into the dark
front.uplights(sc, [w for w in W1 if abs(w[0][0]) > 8.6], GZ, aim=6.2, I=165, a0=5, a1=17, keep=lambda x, y: abs(x) > 9.2)
sc.lamp((0, 19.0, 6.2), (26, 17, 8.5), r=.35, range=40, glow=.02); sc.extra['skyGlow'] = [0, 2, 7, 0.055]; sc.sun((.35, -.55, -.75), (.105, .118, .150), soft=.03); sc.sky = ((.010, .015, .028), (.036, .034, .040), (.01, .01, .012))
# what the hall lets out through its front door, over the landing and down the steps
sc.panel((-.82, 13.55, .05), (0, 0, 2.9), (1.64, 0, 0), (7.5, 5.4, 3.3), range=34)
# ---- paper on the steps and across the threshold
st = 8; [sc.add(box(-4.4 - k * .0, 25.4, GZ - .3, 4.4 + k * .0, 26.0 + (k + 1) * .325, -(k + 1) * abs(GZ) / (st), 'limestone', .012, bake='lm' if k == 0 else 'vtx'), 'house') for k in range(st)]
Fl = np.full((int(18.5 / .03), int(17.4 / .03)), GZ + .02, np.float32); Yf = 12.6 + np.arange(Fl.shape[0]) * .03; Fl[:] = np.where(Yf < 26.0, .012, np.minimum(-np.ceil((Yf - 26.0) / .325) * abs(GZ) / st, 0) * 1.0)[:, None]; Fl = np.maximum(Fl, GZ + .02); Df = Drift(-8.7, 12.6, 8.7, 31.1, floor=Fl)
for _ in range(900 if DRAFT else 1700):
    y = 13.2 + 15.6 * rng.random() ** .8; x = rng.normal(0, 1.7 + .10 * y) if rng.random() < .7 else rng.uniform(-8.2, 8.2)
    if abs(x) > 8.2 or (y > 24.4 and abs(x) > 4.25) or (abs(abs(x) - .9) < .55 and rng.random() < .6): continue
    M_ = Df.lay(x, y, rng.uniform(0, 6.28))
    if M_ is not None: sc.put(f'sheet{int(rng.choice(5, p=(.4, .22, .13, .12, .13)))}', M_, room='house', tint=(1, .985, .95))
# ---- people
paths = [[(-96, 104), (-58, 70), (-22, 42), (-4.6, 31), (-1.30, 26), (-1.0, 20.5), (-.70, 16), (-.70, 13.0)], [(.24, 13.0), (.26, 16), (.45, 20.5), (.55, 26), (5, 32), (26, 46), (56.4, 73.4), (66.6, 78.5), (100, 112)], [(98, 96), (56, 61), (33.4, 44.3), (22, 38), (4.4, 29.6), (1.30, 26), (1.0, 20.5), (.70, 16), (.70, 13.0)], [(-.24, 13.0), (-.26, 16), (-.45, 20.5), (-.55, 26), (-5.5, 34), (-28, 53), (-64, 84), (-76.8, 91.0), (-102, 118)]]          # four lanes through the door and between the columns, the ones coming outside, the ones going inside; none crosses another
def lift(x, y):
    """The front steps and the portico floor."""
    if abs(x) < 9 and y < 28.7: return 0.0 if y < 26.0 else GZ * min(1, (y - 26.0) / 2.6)
    return float(hgt(np.array(x), np.array(y))) + .01
P3 = []
for p in paths: q = dense(np.array(p, float), 1.0); P3.append([(round(float(x), 2), round(float(y), 2), round(lift(x, y), 3)) for x, y in q])
sc.extra['paths'] = [dict(pts=p, loop=False) for p in P3]; sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', math.pi) for q in carton()])], 'Hips', (0, .372, -.05))); sc.grid((-110, 14, -1), (110, 120, 5), 6.0)
for pi in range(4):
    n = 46
    for i in range(n): full = pi in (0, 2); sc.fig(cast.ALL[int(rng.integers(8))], ('carry2', 'carry1', 'carry2')[i % 3] if full else ('walk2', 'walk4', 'walk3')[i % 3], 0, 0, 0, ghost=False, on=pi, s=round((i + rng.uniform(-.3, .3)) / n, 4) % 1, sp=.92, **({'held': 'box'} if full else {}))
for i in range(120):
    a = rng.uniform(-1.25, 1.25); d = 26 + 130 * rng.random() ** .8; x, y = d * math.sin(a) * 1.3, 24 + d * math.cos(a)
    if min(np.hypot(x - tx, y - ty) for tx, ty in trees_at) < 1.5 or abs(x) < 3.5: continue
    face = math.atan2(x, -(y - 13)) if rng.random() < .8 else rng.uniform(0, 6.28); sc.fig(cast.ALL[int(rng.integers(8))], str(rng.choice(['stand0', 'stand0', 'stand1', 'stand2', 'wait2', 'wait4', 'pick'])), x, y, math.pi - math.atan2(x, y - 13) if rng.random() < .8 else face, z=float(hgt(np.array(x), np.array(y)))); 
# ---- the two wings
W_ = wings.west_n().at(0, (0, 0, GZ + .36)); W_.seen(FARE, what='west from the north'); W_.into(sc, 'westwing')
E_ = wings.east_n(GZ, FARE); E_.seen(FARE, what='east from the north'); E_.into(sc, 'eastwing'); mound.tinted(sc); mound.words(sc, E_.pile, json.load(open(ROOT / 'data/files/words.json'))['order']); sc.extra['floors'] = dict(win_press=GZ + .36, win_files=GZ + .36, win_hall=GZ + .36)
# ---- walking
sc.walk([(-95, 28.4), (95, 28.4), (95, 190), (-95, 190)], GZ); sc.walk([(-95, 28.7), (-95, 13.6), (-62.3, 13.6), (-62.3, 11.4), (-38.6, 11.4), (-38.6, 9.4), (-28.4, 9.4), (-28.4, 28.7)], GZ); sc.walkbox(-88.55, 13.05, -79.45, 16.35, GZ + .36); sc.walk([(-88.6, 16.3), (-79.4, 16.3), (-79.4, 17.2), (-88.6, 17.2)], GZ + .36, GZ, ((-84, 16.4), (-84, 17.1))); sc.walkbox(-51.1, 11.02, -49.3, 12.05, GZ + .34); sc.walk([(-51.1, 12.0), (-49.3, 12.0), (-49.3, 12.6), (-51.1, 12.6)], GZ + .34, GZ, ((-50.2, 12.05), (-50.2, 12.55))); sc.walkbox(93.05, 24.2, 94.95, 28.7, GZ + .2); sc.walkbox(-8.2, 16.0, 8.2, 26.1, 0); sc.walkbox(-.95, 12.3, .95, 16.2, 0); sc.walk([(-4.3, 26.0), (4.3, 26.0), (4.3, 28.6), (-4.3, 28.6)], 0, GZ, ((0, 26.0), (0, 28.6))); [sc.blockdisc(x, 23.3, .75) for x in (-7.2, -2.7, 2.7, 7.2)]
sc.extra.update(fly=420, near=1, outdoor=1); sc.spawn = [4, 82, GZ, math.pi, .075]; from lib import over; sc.extra['stone'] = over.stone('lawn_n', .62, lights=True)
_nav = sc.nav
def nav():
    r = _nav(cell=.25, body=.25); return r
sc.free = [(-85.0, 12.9, -83.0, 14.2), (-50.75, 10.9, -49.65, 12.2), (93.05, 24.0, 94.95, 28.0)]
# the ways in: the West Wing's front door, the door the press uses, the gate in the black cloth
sc.extra['ports'] = [dict(box=[-85.0, 12.9, -83.0, 13.75], to='west', at=[-12, 36.3, 0, 0], near=15), dict(box=[-50.8, 10.9, -49.6, 11.75], to='west', at=[3.2, 12.0, 0, -2.66], near=12), dict(box=[92.8, 24.0, 95.2, 25.75], to='wing', at=[0, -3.7, 0], mid=[94, 25.5], u=[1, 0], v=[-1, 0], turn=math.pi, near=17)]
sc.nav = nav; sc.extra['ground'] = dict(o=[-60, FY], s=[120, 120], n=256); sc.out.mkdir(parents=True, exist_ok=True); g8.tofile(sc.out / 'ground.f32')
sc.outdoors(soft=True); sc.finish(spp=32 if DRAFT else 224, vspp=96 if DRAFT else 640, ispp=64 if DRAFT else 196, clamp=9)
