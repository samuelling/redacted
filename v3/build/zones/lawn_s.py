"""The South Lawn: the pages held back, black, and 1,008 women standing on them with their faces to the house, each holding a light the shape of a redaction. Behind them the Monument at its true size, one black sheet on it for every file this piece holds back."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, drawn, trees, front, stage, wings, mound; import json
from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1008); NW, N = 1884, 2000000; DEP = math.ceil(N / NW) * .26; FX, FY = -188.4, -14.5 - DEP; GZ = -4.9; sc = Scene('lawn_s', density=6 if DRAFT else 9, exposure=2.2)
MY, SB, SL_ = -215.0, 8.40, (16.80 - 10.50) / 2 / 152.4          # where the Monument stands, half its width at the foot, how much it leans in for each metre up
sc.room('lawn', (-400, -700, -8), (400, -14, 60), probe=(0, -52, 1)); sc.room('house', (-40, -34, -6), (40, 12, 40), probe=(0, -34, 0)); sc.room('stone', (-60, MY - 74, -9), (60, MY + 52, 260), probe=(0, MY, 178)); sc.room('westwing', (-115, -36, -9), (-37.9, 24, 26), probe=(-54, -17, -1.6)); sc.room('eastwing', (25.6, -146, -9), (160, 36, 42), probe=(64, -45, -1.0)); wings.mats(); wings.kinds(sc); wings.garden_kinds(sc, DRAFT); wings.hall_kinds(sc); wings.host.far_kinds(sc)
MAP = {'_Shingles-Asphalt01_': 'roof', '[Asphalt_New]': None, 'untitled2': 'pane2', 'untitled1': 'limestone', 'ground widow': 'window', '[Translucent_Glass_Blue]': 'window', 'Blue': 'window', '[Color_008]': 'iron', 'red': None, 'South Door': None}
G = []
for m, c, t in drawn.load(WORK / 'skp/house_ext.npz'):
    mt = MAP.get(m, 'limestone')
    if mt is not None and len(t) and 'SS1' not in str(c): G.append((mt, c, t))          # SS1 is the model's own cardboard man
O = drawn.orient([t for _, _, t in G], reach=8, rays=40, inside=2); R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]]); byk = {}; DY, DZ = 5.2, -.99; ALL_ = []; er = np.random.default_rng(3)
EYES = [(er.uniform(-58, 58), er.uniform(-60, -26.5), GZ + er.uniform(1.0, 1.8)) for _ in range(90)] + [(er.uniform(-58, 58), er.uniform(-168, -60), GZ + 1.6) for _ in range(30)] + [(er.uniform(-3.5, 3.5), er.uniform(-26, -17.2), GZ + er.uniform(.9, 1.7)) for _ in range(60)]
FARE = EYES + [(x, y, GZ + 1.64) for x in np.arange(-57, 58, 9.5) for y in (-26.6, -34, -48, -70, -100, -140, -180)] + [(x, y, GZ + 1.6) for x in (-55, -53, -51) for y in (-21.8, -24)] + wings.HIGH_S          # the wings are looked at from farther along
for (m, c, _), (_, op, sh), (t, both, seen) in zip(G, O, drawn.sided([((t.reshape(-1, 3) + [87.5, 28.7, -7.4]) @ R.T).reshape(-1, 3, 3) + [0, DY, DZ] for t, _, _ in O], FARE)):
    k_ = (((op > .03) | seen) & (t[:, :, 1].min(1) < 9) | (seen & (t[:, :, 0].max(1) < -24.5))) & (t[:, :, 2].max(1) > GZ + .05); k_ &= seen | (t[:, :, 0].max(1) > -25.15); t, both = t[k_], both[k_]; ALL_.append((m, t[t[:, :, 1].min(1) < -6])); t = np.concatenate([t, t[both][:, ::-1]]); q = t.mean(1); t = drawn.cut(t, (-.70, -16.1, GZ + .02), (.78, -14.9, GZ + 2.52)); q = t.mean(1); t = t[~((np.abs(q[:, 0]) > 5.0) & (q[:, 1] < -20.95) & (q[:, 2] < GZ + 1.9))]; n_ = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); t = t[~((t[:, :, 1].min(1) < -16) & (t[:, :, 2].max(1) < GZ + 1.9) & (((np.abs(n_[:, 2]) > 2.0) & (np.abs(t[:, :, 0]).max(1) > 9)) | (np.abs(t[:, :, 0]).max(1) > 20)))];          # what is left of the garden walls
    t = t[~((np.abs(t[:, :, 0]).min(1) > 25.15) & ~((t[:, :, 0].max(1) < 0) & (t[:, :, 0].min(1) > -26.4) & (t[:, :, 1].min(1) > DY - 14.2) & (t[:, :, 1].max(1) < DY + 13.4)))]; t = wings.not_east(t, (0, DY, DZ)); byk.setdefault(m, []).append(t)
# ---- each window shows the room behind it: supper, the red room, the blue, the one with the lights off, the floodlit one; and upstairs all the same
W1 = front.find(np.concatenate([t for m, t in ALL_ if m == 'limestone']), z=(-.6, 4.2)); W1 += [((s * 18.72 + .03, -13.37 + DY), (0, -1), 1.52, -.13, 3.53) for s in (-1, 1)]; W2 = front.find(np.concatenate([t for m, t in ALL_ if m == 'pane2']), z=(5, 9.5)); W1 += [((-.08, -11.345), (0, -1), 1.52, .02, 3.66), ((-3.768, -9.564), (-.77, -.638), 1.52, .02, 3.66), ((-6.53, -8.14), (0, -1), 1.52, .02, 3.66), ((6.56, -8.14), (0, -1), 1.52, .02, 3.66)]; W2 += [((-3.62, -9.71), (-.77, -.64), 1.54, 5.88, 8.83)]; print('windows', len(W1), len(W2))
room = lambda x: 'win_amber' if x < -13 else 'win_red' if x < -5.3 else 'win_blue' if x < 5.3 else 'win_dark' if x < 13 else 'win_cold'
for c, n, w, z0, z1 in W1: n = np.array(n) if n[1] < 0 else -np.array(n); sc.add(front.pane(c, n, w, z0, z1, room(c[0])), 'house')
for c, n, w, z0, z1 in W2: n = np.array(n) if n[1] < 0 else -np.array(n); sc.add(front.pane(c, n, w, z0, z1, 'win_same', rows=4), 'house')
for x in (10.65, 14.75, 18.84, 22.91): sc.add(front.pane((-x, -8.46), (0, -1), 1.52, -4.01, -2.18, 'win_slips', rows=4), 'house'); sc.add(front.pane((x, -8.46), (0, -1), 1.52, -4.01, -2.18, 'win_towels', rows=4), 'house')          # the messages and the laundry
sc.add(wings.west_end([(m, np.concatenate(L)) for m, L in byk.items()], (0, DY, DZ)), 'house'); byk.pop('pane2', None); tot = 0
for m, L in byk.items():
    T = np.concatenate(L)
    if m == 'window':
        w_ = weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), 'night'), 2e-3); l_ = drawn.patches(w_.V, w_.F); T = w_.V[w_.F]; c = T.mean(1); cz = np.bincount(l_, c[:, 2]) / np.bincount(l_); rng.random(103); r_ = np.random.default_rng(5).random(l_.max() + 1); kind = np.where(r_ < .5, 0, 1)
        for q, nm in enumerate(('win_dim', 'night')):
            s_ = kind[l_] == q
            if s_.any(): sc.add([p for p in drawn.split(T[s_], nm, force='vtx', cell=0)], 'house')
        continue
    if m == 'limestone':          # the walls of the two stairs are bent out of narrow strips; light at their corners alone made metal of them
        # a hatch drawn three times over in the side of the east stair, in the plane of the wall: it goes, and the hole behind it is closed
        k_ = ((np.abs(T[:, :, 0] - 5.32) < .02) | (np.abs(T[:, :, 0] - 6.14) < .02)).all(1) & (np.abs(T[:, :, 1] + 20) < .3).all(1) & (T[:, :, 2] < -3.5).all(1); print('hatch', int(k_.sum())); T = T[~k_]; P_ = T.reshape(-1, 3); a_, b_ = (P_[np.argmin(((P_ - w_) ** 2).sum(1))] for w_ in ((5.32, -20.16, -4.72), (6.28, -19.77, -4.72))); h_ = np.array([(*a_[:2], GZ), (*b_[:2], GZ), b_, a_]); T = np.concatenate([T, h_[[[0, 1, 2], [0, 2, 3]]]])
        n_ = len(T); T = drawn.single(T); print('faces in faces', n_ - len(T)); q = T.mean(1); st_ = (np.abs(q[:, 0]) < 14.5) & (q[:, 1] < -11.8) & (q[:, 2] < 1.2); co_ = (np.abs(q[:, 0]) < 9.6) & (q[:, 1] < -11.0) & (q[:, 2] >= 1.2) & (q[:, 2] < 10.6)          # and the columns, for the same reason
        for g_ in (st_, co_): [sc.add(a_, 'house') for l_ in drawn.leaves(T[g_]) for p in drawn.split(l_, m, force='lm', cell=0, ang=30) for a_ in drawn.apart(p, walls=.3)]
        print('stairs', int(st_.sum()), 'columns', int(co_.sum())); T = T[~(st_ | co_)]
    for p in drawn.split(T, m, wide=.22, big=.25, cell=.9, target=70000 if m == 'limestone' else None, ang=30): sc.add(p, 'house'); tot += len(p.F)
print('house', tot)
sc.add(wings.torn_end([e for e in FARE if e[0] > 20], (0, DY, DZ)), 'eastwing')          # its east end is torn open
# the passage from the oval room, and its other doors, lit
for a, b, c, d in (((-.70, -16.12), (-.70, -16.3), GZ, GZ + 2.52), ((.78, -16.3), (.78, -16.12), GZ, GZ + 2.52)): sc.add(flat(quad((*a, c), (*b, c), (*b, d), (*a, d), 'limestone')), 'house')
sc.add(flat(quad((-.70, -16.12, GZ + 2.52), (-.70, -16.3, GZ + 2.52), (.78, -16.3, GZ + 2.52), (.78, -16.12, GZ + 2.52), 'limestone')), 'house')
for a, r_ in ((-29.5, 7.20), (31.6, 7.23), (-58.25, 7.87), (59.25, 7.89)): t_ = math.radians(a); n_ = (math.sin(t_), -math.cos(t_)); sc.add(front.pane((-.08 + r_ * n_[0], -9.0 + r_ * n_[1]), n_, 1.88, GZ + .02, GZ + 2.95, 'win_amber', rows=6, cols=4), 'house')
# ---- the ground
X = np.unique(np.round(np.r_[np.linspace(FX, -FX, 120), np.arange(-22, 22.1, .6), 63.8, 65.2], 3)); Y = np.unique(np.round(np.r_[np.linspace(FY, FY + DEP, 100), np.arange(MY - 22, MY + 22.1, .6)], 3)); gx, gy = len(X), len(Y); XX, YY = np.meshgrid(X, Y)
def rough(x, y): k = np.clip((-27 - y) / 14, 0, 1); k = k * k * (3 - 2 * k); return GZ + k * (-.25 + .16 * np.sin(x * .031 + 1) * np.sin(y * .027 + 2) + .07 * np.sin(x * .09) * np.sin(y * .08 + 1)) - k * .9 * np.clip((-60 - y) / 200, 0, 1)
ZS = float(rough(0., MY))
def hgt(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = rough(x, y); q = np.clip((46 - np.maximum(np.abs(x), np.abs(y - MY))) / 24, 0, 1); q = q * q * (3 - 2 * q); z = z * (1 - q) + ZS * q          # level round the stone, and the sheets drifted up against it, but not where the stage comes down
    d = np.hypot(np.maximum(np.abs(x) - SB, 0), np.maximum(np.abs(y - MY) - SB, 0)); a = .34 + .20 * np.sin(x * .83 + 1.3) * np.sin(y * .71 + .4) + .10 * np.sin(x * 2.1 + y * 1.7); clear = np.clip((np.abs(x) - 3.6) / 2.2, 0, 1) if np.ndim(x) == 0 else np.clip((np.abs(x) - 3.6) / 2.2, 0, 1); return z + a * np.exp(-(d / 2.3) ** 1.35) * np.where(y > MY + SB - .5, clear, 1)
low = lambda x, y: (wings.PIT + .7) * np.clip((x - 63.9) / 1.2, 0, 1) * np.clip((y + 142.5) / 2, 0, 1) * np.clip((149 - x) / 3, 0, 1)          # under the building site it is laid lower: the sheets are still there
Z = hgt(XX, YY) - low(XX, YY); i = np.arange((gx - 1) * (gy - 1)); a = (i // (gx - 1)) * gx + i % (gx - 1); F = np.r_[np.c_[a, a + 1, a + gx + 1], np.c_[a, a + gx + 1, a + gx]]; sc.add(smooth(Part(np.c_[XX.ravel(), YY.ravel(), Z.ravel()], F, 'blackfield', bake='lm'), 90), 'lawn', scale=(2.2 if DRAFT else 3.4) / sc.density, tag='blackfield')
GN, G0, GS = 400, (-60, -288), (120, 273.5); sc.out.mkdir(parents=True, exist_ok=True); paved = lambda x, y: .8 * ((x > -68.4) & (x < -37.6) & (y > -22.0))          # no sheets of paper through the garden's floor
(lambda a, b: hgt(a, b) - paved(a, b))(*np.meshgrid(np.linspace(G0[0], G0[0] + GS[0], GN), np.linspace(G0[1], G0[1] + GS[1], GN))).astype('<f4').tofile(sc.out / 'ground.f32'); sc.extra['ground'] = dict(o=list(G0), s=list(GS), n=GN); sc.extra['city'] = GZ - 2.0
# up to the walls of the house on both sides: bare earth, and black sheets the wind has laid against it
eg = lambda x, y: GZ - .03 + .13 * np.exp(-((y + 8.5) / 1.1) ** 2) + .035 * np.sin(x * 1.9) * np.sin(y * 1.3 + 1) + .02 * np.sin(x * 4.1 + y * 2.3); sc.kind('blacksheet', [box(-.108, -.1397, 0, .108, .1397, .0008, 'paper', skip='z'), box(-.0995, -.1312, .0008, .0995, .1312, .0012, 'blackpage', skip='xXyYz')], dist=(), far=45)
for s_ in (-1, 1):
    ex, ey = np.linspace(7.2, 27.6, 69) * s_, np.linspace(-15.3, -8.3, 25); EX, EY = np.meshgrid(ex, ey); nx_, ny_ = len(ex), len(ey); i = np.arange((nx_ - 1) * (ny_ - 1)); a = (i // (nx_ - 1)) * nx_ + i % (nx_ - 1); F_ = np.r_[np.c_[a, a + 1, a + nx_ + 1], np.c_[a, a + nx_ + 1, a + nx_]]; sc.add(smooth(Part(np.c_[EX.ravel(), EY.ravel(), eg(EX, EY).ravel()], F_ if s_ > 0 else F_[:, ::-1], 'soil', bake='lm'), 90), 'lawn')
    for _ in range(520):
        x = s_ * rng.uniform(7.6, 27.0); y = -8.75 - min(6.3, abs(rng.gamma(1.1, 1.7))); hx, hy = (float(eg(x + .1, y) - eg(x - .1, y)) / .2, float(eg(x, y + .1) - eg(x, y - .1)) / .2); sc.put('blacksheet', mat4(rotm('x', math.atan(hy) + rng.normal(0, .05)) @ rotm('y', -math.atan(hx) + rng.normal(0, .05)) @ rotm('z', rng.uniform(0, 6.28)), (x, y, float(eg(x, y)) + .006 + .010 * rng.random())), room='lawn')
# ---- the Monument: the viewer draws it (src/stone.js); here it throws its shadow, and keeps the lamps at its foot from shining through
b, t = SB, 5.25; V = [(sx * b, MY + sy * b, ZS - 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * t, MY + sy * t, ZS + 152.4) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(0, MY, ZS + 169.05)]; mk('stone_', None, 1, (.012, .012, .012), .4)
sc.blocker(flat(Part(V, [f for k in range(4) for f in ((k, (k + 1) % 4, (k + 1) % 4 + 4), (k, (k + 1) % 4 + 4, k + 4))] + [(4 + k, 4 + (k + 1) % 4, 8) for k in range(4)], 'stone_', bake='vtx')))
sc.extra['stone'] = dict(c=[0, MY], z=round(ZS, 4), n=json.load(open(ROOT / 'data/stone.json'))['n'], moon=[.105, .118, .150])
stage.mats(); sc.kind('flood', stage.flood(), dist=())
for ax, ay in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    for k in range(4):
        u = (k - 1.5) * 4.6 * (1.25 if (ax, ay) == (0, 1) else 1); x, y = ax * (SB + 8.2) + ay * u, MY + ay * (SB + 8.2) - ax * u; z = float(hgt(x, y)); sc.put('flood', mat4(rotm('z', math.atan2(ax, -ay)), (x, y, z)), room='stone'); sc.lamp((x - ax * .3, y - ay * .3, z + 1.0), (6.5, 6.3, 5.9), r=.12, range=34); sc.glow((x - ax * .25, y - ay * .25, z + .62), (1, .97, .9), .010, d=(-ax * .42, -ay * .42, .9), a=26); sc.blockdisc(x, y, .62)
# the stage on its north face, and the two ropes it goes up by
SY_ = SB + .22 + .37 + .165; REST = (0., MY + SY_, ZS + .40); up = 149.6; names = stage.put(sc, REST, -.6, 'stone', up); sc.extra['atlas'] = 'lawn_s/left'; sc.extra['stage'] = dict(kinds=names, at=[round(v, 4) for v in REST], lean=SL_, up=up, half=[2.62, .20], lamp=[round(a + b, 3) for a, b in zip(REST, stage.LAMP)])
for s_ in (-1, 1):
    x = s_ * 2.95; P_ = [(x, REST[1] - SL_ * (z - .4), ZS + z) for z in np.linspace(.1, 153.0, 60)]; sc.add(tube(P_, .008, 5, 'rope', bake='vtx'), 'stone'); y = REST[1] - SL_ * 152.6; yi = MY + 5.25 - .9; sc.add([box(x - .06, yi, ZS + 152.55, x + .06, y + .22, ZS + 152.72, 'iron', bake='vtx'), box(x - .10, y - .12, ZS + 152.72, x + .10, y + .12, ZS + 152.95, 'steel_red', bake='vtx'), box(x - .22, yi + .05, ZS + 152.72, x + .22, yi + .75, ZS + 153.02, 'concrete', bake='vtx')], 'stone')
sc.lamp(tuple(np.add(sc.extra['stage']['lamp'], (0, -.16, .02))), (7.5, 6.3, 4.7), r=.10, range=16)
sc.blockbox(-SB - .02, MY - SB - .02, SB + .02, MY + SB + .02)
sc.blockbox(-3.3, MY + SB - .1, 3.3, REST[1] + .20); [sc.blockbox(min(s_ * 3.3, s_ * .70), MY + SB - .1, max(s_ * 3.3, s_ * .70), REST[1] + .47) for s_ in (-1, 1)]
# ---- trees at the edges
for k in range(3): L, tp = trees.bare(k + 2, 17 + k * 2.5, .50 + .06 * k, .42 + .05 * k); sc.kind(f'tree{k}', L[0], L[1:], dist=(26, 85))
for i, (x, y) in enumerate([(s * (62 + 7 * rng.random() + 30 * (j % 2)), -26 - j * 13 + rng.normal(0, 3)) for s in (-1, 1) for j in range(13)] + [(s * rng.uniform(120, 260), rng.uniform(-300, -20)) for s in (-1, 1) for _ in range(30)] + [(rng.uniform(-260, 260), rng.uniform(-420, -300)) for _ in range(60)]):
    if abs(x) < 64 and y > MY - 80 and y < MY + 70 or math.hypot(x, y - MY) < 62: continue
    M_ = mat4(rotm('z', rng.uniform(0, 6.28)) * rng.uniform(.85, 1.2), (x, y, float(hgt(np.array(x), np.array(max(y, FY)))) - .15))
    if (x > 61 and x < 150 and y > -146) or (x < -60 and x > -118 and y > -35.5): continue          # felled for the wings; they still draw their numbers, or the women would move
    sc.put(f'tree{i % 3}', M_, room='lawn'); sc.blockdisc(x, y, .6)
# ---- light on the house
for x, tx in ((-29, -24), (-20, -15), (-13, -7), (-8.0, -1.5), (8.0, 1.5), (13, 7), (20, 15), (29, 24)):          # head-high, each in its own housing: on the ground they burnt a white spot into the grass before them, and it speckled every wall that saw it
    f_ = unit(np.array([tx - x, 19.0 if abs(tx) > 9 else 13.5, 12.4])); k_ = .7 if abs(x) > 19 else 1.0; z_ = float(hgt(np.array(float(x)), np.array(-30.5))); sc.put('flood', mat4(rotm('z', math.atan2(-f_[0], f_[1])), (x, -30.5, z_)), room='lawn'); sc.spot((x + f_[0] * .3, -30.5 + f_[1] * .3, z_ + 1.0), tuple(f_ * 1.01), (165 * k_, 162 * k_, 150 * k_), 18, 50, r=.18); sc.glow((x + f_[0] * .3, -30.5 + f_[1] * .3, z_ + .64), (1, .98, .91), .012, d=tuple(f_), a=50); sc.blockdisc(x, -30.5, .62)
front.uplights(sc, [w for w in W1 if abs(w[0][0]) > 8.6], GZ, aim=11.0, I=150, a0=7, a1=21, keep=lambda x, y: abs(x) > 8.4)
for x in (-3.4, 3.4): sc.lamp((x, -18.6, GZ + 3.0), (7, 5.0, 2.8), r=.15, glow=.008)
sc.extra['skyGlow'] = [0, -2, 4, 0.055]; sc.sun((.30, .60, -.72), (.105, .118, .150), soft=.03); sc.sky = ((.010, .015, .028), (.036, .034, .040), (.01, .01, .012)); sc.extra['skyLow'] = [.050, .045, .050]
# ---- 1,008
SX, SY, C0, R0, NC, NR = 2.6, 3.4, -18.5 * 2.6, -34.0, 38, 28; mk('barlight', None, 1, (1, 1, 1), 1, 0, emit=(7.5, 7.7, 7.9), flags=2); W_ = (.40, .46, .52, .60); sc.held = {f'bar{k}': ([box(-w / 2, -.008, -.030, w / 2, .008, .030, 'barlight')], 'Hips', (0, .285, .095)) for k, w in enumerate(W_)}; n = 0
for r in range(NR):
    for c in range(NC):
        if c in (18, 19): continue
        x, y = C0 + c * SX + rng.normal(0, .06), R0 - r * SY + rng.normal(0, .07); sc.fig(cast.WOMEN[int(rng.integers(5))], 'hold', x, y, rng.normal(0, .05), z=float(hgt(np.array(x), np.array(y))), ghost=r < 6, held=f'bar{int(rng.choice(4, p=(.3, .3, .25, .15)))}', k=round(float(rng.uniform(.95, 1.05)), 3)); n += 1; sc.blockdisc(x, y, .30, 8)
W_ = wings.west_s(DRAFT).at(math.pi / 2, (-wings.over.WB, wings.over.WA, GZ + .32)); W_.seen(FARE, what='west from the south'); W_.into(sc, 'westwing')
E_ = wings.east_s(GZ, FARE, hgt); E_.seen(FARE, what='east from the south'); E_.into(sc, 'eastwing'); mound.tinted(sc); mound.words(sc, E_.pile, json.load(open(ROOT / 'data/files/words.json'))['order']); sc.extra['floors'] = dict(win_press=GZ + .32, win_files=GZ + .32, win_hall=GZ + .32)
print('women', n); sc.extra['vigil'] = [C0, R0, SX, SY, NC, NR, 1.03, .285]; sc.grid((-60, MY - 74, -4.9), (60, -20, 1), 8.0)
sc.walk([(-58, -26.2), (58, -26.2), (58, MY - 70), (-58, MY - 70)], hgt); sc.walk([(-3.6, -16.3), (3.6, -16.3), (3.9, -26.4), (-3.9, -26.4)], GZ); sc.walkbox(-.70, -16.9, .78, -15.2, GZ); sc.walk([(-55.4, -26.6), (-50.8, -26.6), (-50.8, -20.8), (-55.4, -20.8)], GZ + .02)
# into the garden, between its beds
sc.extra['ports'] = [dict(box=[-55.6, -22.3, -50.6, -20.6], to='west', at=[-25.2, 15.0, -.3], mid=[-53.1, -21.6], u=[1, 0], v=[0, -1], turn=-math.pi / 2, wide=1.7, near=20)]
sc.extra.update(near=1, outdoor=1, field=[FX, FY, N, 0], withheld=1, gz=GZ); sc.spawn = [0, -139.5, float(hgt(0., -139.5)), 0]; sc.air = dict(c=[.050, .045, .050], k=.0080, d=45, h=1 / 34, z=-6); _nav = sc.nav; sc.nav = lambda: _nav(cell=.25, body=.25)
sc.outdoors(soft=True); sc.finish(spp=32 if DRAFT else 128, vspp=96 if DRAFT else 324, ispp=64 if DRAFT else 196, clamp=9)
