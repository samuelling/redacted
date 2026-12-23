"""The East Room, and what has come through its wall: 180,000 household things, dropped one at a time."""
import sys, pathlib, pickle, struct, subprocess, hashlib, json; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import cast, stocklib
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(180000); X0, X1, Y0, Y1, H = 13.45, 24.7, -12.1, 12.1, 6.1; GZ = -1.1; NT = 180000
sc = Scene('east', density=9 if DRAFT else 17, exposure=2.1); sc.room('east', (X0, Y0, 0), (X1, Y1, H), probe=(16.5, -.2, 2.2)); sc.room('site', (X1, -60, -4), (120, 60, 60), probe=(42, 20, 9))
from lib.materials import M as mk, MATS
# ---- the pile
KS = dict(towel=5, bath_towel=5, hand_towel=4, book=3, hardback_book=4, paperback_book=3, shoe=4, boot=2, box=4, carton=4, telephone=3, cellular_telephone=2, pillow=4, cushion=3, chair=3, lamp=2.5, table_lamp=2.5, television_set=1.6, suitcase=2.4, magazine=3, newspaper=2, videotape=5, cassette=3, camera=2, handbag=2, mug=2, plate=2.4, bowl=1.6, painting=2.4, mirror=1.6, mattress=1.6, blanket=2, sofa=.9, armchair=1.6, bed=.7, piano=.35, golfcart=.15, pool_table=.2, bathtub=.35, toilet=.6, refrigerator=.9, automatic_washer=.9, bicycle=.8, fireplace=.3, wheelchair=.5)
idx = stocklib.index(); meta = {}; use = []
fine = {}
for u, f in idx.items():
    z = np.load(f); m = json.loads(str(z['meta'])); a0, v0, a1, v1 = len(z['F0']), len(z['V0']), len(z['F1']), len(z['V1'])
    if a1 <= 640 and v1 <= 900 and len(z['F2']) <= 260: meta[u] = (f, m['c'], float(z['size'].max())); fine[u] = (a0 <= 3000 and v0 <= 3300) * (1 + (z['tex'].std() > 14) + (u.startswith('ph_')))
import collections; cnt = collections.Counter(c for _, c, _ in meta.values()); order = sorted(meta, key=lambda u: (hashlib.sha1(u.encode()).hexdigest())); per = collections.Counter(); cap = 930
for rd_ in range(40):
    for u in order:
        if u not in use and per[meta[u][1]] <= rd_ and len(use) < cap: use.append(u); per[meta[u][1]] += 1
    if len(use) >= min(cap, len(meta)): break
useS = set(use); print(len(use), 'kinds'); cc = collections.Counter(meta[u][1] for u in use); sheets_ = [stocklib.Sheet(21, 192)]; LODS, info = [], []; near = set(); pn = collections.Counter()
for lim in (1, 2, 3, 4, 6, 9, 14, 30):
    for u in sorted(use, key=lambda u: -fine[u]):
        if u not in near and fine[u] and pn[meta[u][1]] < lim and len(near) < 441: near.add(u); pn[meta[u][1]] += 1
use.sort(key=lambda u: u not in near); print(len(near), 'near')
for i, u in enumerate(use):
    if u in near: L, size, m = sheets_[0].add(meta[u][0])
    else: t_ = stocklib.Sheet(); L, size, m = t_.add(meta[u][0]); L = L[1:]; sheets_[0].credits.update(t_.credits)
    LODS.append(L); info.append((u, meta[u][1], float(size.max()), float(np.load(meta[u][0])['rm'][0])))
from lib.selfao import selfao; ao_ = selfao([p for L in LODS for p in L]); print('creases', np.percentile(ao_, [5, 50, 95]))
def poses(p):
    """Ways a thing will lie: on the larger faces of its hull."""
    import trimesh
    try: h = trimesh.convex.convex_hull(p.V); n, a = h.face_normals, h.area_faces
    except Exception: return np.array([[0, 0, 0, 1.0]])
    k = np.round(n * 6).astype(int); uq, inv = np.unique(k, axis=0, return_inverse=True); ar = np.bincount(inv.reshape(-1), a); o = np.argsort(-ar)[:5]; out = []
    from lib.scene import quat
    for j in o:
        if ar[j] < .16 * ar[o[0]]: continue
        d = unit((n * a[:, None])[inv.reshape(-1) == j].sum(0)); t = np.array([0, 0, -1.0]); v = np.cross(d, t); c = d @ t; K_ = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K_ + K_ @ K_ / (1 + c) if c > -.9999 else np.diag([1.0, -1, -1]); out += [quat(R[None])[0]] * (1 + int(3 * ar[j] / ar[o[0]]))
    return np.array(out)
cell = .06; HX0, HY0, HX1, HY1 = 12.6, -44, 100, 46; nx, ny = int((HX1 - HX0) / cell), int((HY1 - HY0) / cell); gx = HX0 + (np.arange(nx) + .5) * cell; gy = HY0 + (np.arange(ny) + .5) * cell; GX, GY = np.meshgrid(gx, gy); HB = 5.4   # half width of the breach
H0 = np.where(GX < X1 + .1, 0.0, GZ - .012 * (GX - X1)).astype(np.float32); inroom = (GX > X0) & (GX < X1) & (GY > Y0) & (GY < Y1); breach = (np.abs(GX - X1 - .1) < .45) & (np.abs(GY - .6) < HB); H0[(GX < X1 + .5) & ~inroom & ~breach] = 9.0
TR = dense(np.array([(13.4, -.2), (15.8, -.2), (18.2, .4), (20.6, 2.2), (22.8, 3.3), (25.4, 3.9), (28.6, 5.6), (31.6, 9.2), (34.0, 14.0), (36.6, 19.5), (40.5, 25.5), (46, 31)], float), .25); d2 = np.full(GX.shape, 1e9, np.float32)
for a, b in TR: q = (GX - a) ** 2 + (GY - b) ** 2; d2 = np.minimum(d2, q)
path = d2 < .82 ** 2; clear = ((GX - 48) ** 2 + (GY - 34) ** 2 < 7.0 ** 2); H0[path] = 7.0; H0[clear] = 7.0; H0[(GX < 15.6) & (np.abs(GY + .2) < 1.7)] = np.maximum(H0[(GX < 15.6) & (np.abs(GY + .2) < 1.7)], 3)
src = [(60, -3, 7.5, 8.5, 98000, 0, 9, 0), (58, -2, 13, 13, 47000, 0, 1.3, 0), (45, 6, 16, 15, 7500, 0, .5, 0), (32, -4.5, 3.6, 5.0, 12500, 0, 2.2, 1), (38, 3, 5, 6, 3000, 0, 1.6, 1), (20.8, -5.6, 1.9, 3.4, 5000, 0, 2.2, 1), (20.4, 8.0, 1.8, 2.0, 2200, 0, 1.6, 1), (30, 14, 5, 5, 1800, 0, 1.4, 1), (22, -1, 4.6, 6.5, 3000, 0, .45, 1)]; assert sum(s[4] for s in src) == NT
# the things that stand out and of which there is only one model turn up seldom, or one would keep meeting the same one
LOUD = {'lifebuoy', 'WetFloorSign_01', 'bronze_whale_statue', 'bronze_shark_statue', 'bronze_ray_statue', 'rubber_duck_toy', 'garden_gnome', 'lion_head', 'horse_head', 'bull_head', 'concrete_cat_statue', 'carved_wooden_elephant', 'surfboard', 'trampoline', 'parasol', 'life_jacket', 'fishermans_hat', 'standing_chalkboard_01', 'spinning_wheel_01', 'treasure_chest', 'saxophone', 'metal_detector', 'propane_tank', 'plastic_jerrycan', 'metal_jerrycan_green', 'Barrel_01', 'Barrel_02', 'barrel_03', 'cement_bag', 'old_tyre', 'rusted_wheel_rim_01', 'rusted_wheel_rim_02', 'ladder_sectioned_01', 'wooden_ladder', 'wooden_ladder_02', 'baseball_bat', 'golfcart'}
W_ = [KS.get(c, min(1.0, .24 * cc[c] ** .8) * (.22 if c in LOUD else 1)) / cc[c] / max(s, .10) ** .55 for _, c, s, _ in info]; cache = WORK / 'zones/east'; cache.mkdir(exist_ok=True); fi = open(cache / 'in.bin', 'wb'); fi.write(struct.pack('<5I4f', len(use), nx, ny, len(src), 7, HX0, HY0, cell, math.tan(math.radians(36)))); fi.write(H0.astype('<f4').tobytes())
for L, w in zip(LODS, W_): p = L[-1]; q = poses(p); fi.write(struct.pack('<f4I', w, len(p.V), len(p.F), len(q), len(L) == 3)); fi.write(p.V.astype('<f4').tobytes()); fi.write(p.F.astype('<u4').tobytes()); fi.write(q.astype('<f4').tobytes())
for s in src: fi.write(struct.pack('<4fI2fI', *s))
fi.close(); tag = hashlib.sha1(open(cache / 'in.bin', 'rb').read()).hexdigest()
if not (cache / 'tag').exists() or (cache / 'tag').read_text() != tag: print(subprocess.run([str(WORK / 'bake/heap'), str(cache / 'in.bin'), str(cache / 'out.bin')], capture_output=True, text=True, check=True).stdout.strip()); (cache / 'tag').write_text(tag)
raw = open(cache / 'out.bin', 'rb').read(); n = struct.unpack('<I', raw[:4])[0]; O = np.frombuffer(raw, np.dtype([('k', '<u4'), ('p', '<f4', 3), ('q', '<f4', 4), ('show', '<f4')]), n, 4); HF = np.frombuffer(raw, '<f4', nx * ny, 4 + n * 36).reshape(ny, nx); top = float(HF[(GX > 40) & ~clear].max()); ip = lambda q, a, lim: np.clip(((q - a) / cell).astype(int), 0, lim - 1); from scipy.ndimage import distance_transform_edt as edt; dp = edt(~(path | clear)) * cell; dq = dp[ip(O['p'][:, 1], HY0, ny), ip(O['p'][:, 0], HX0, nx)]; print(f'{n} dropped; {top - GZ:.1f} m high')
# near the path they are let fall again, as solid bodies, and the banks are filled from the unseen middle of the mound
NODES = np.array([(13.4, -.2), (15.8, -.2), (18.2, .4), (20.6, 2.2), (22.8, 3.3), (25.4, 3.9), (28.6, 5.6), (31.6, 9.2), (34.0, 14.0), (36.6, 19.5), (40.5, 25.5), (46, 31)], float); from phys.settle import settle; from scipy.spatial import cKDTree
def pathd(P): return np.minimum(cKDTree(dense(NODES, .05)).query(P)[0], np.maximum(0, np.hypot(P[:, 0] - 48, P[:, 1] - 34) - 6.2))
TALL = [[15.5, .15], [16.6, 1.4], [18.6, 3.0], [21, 4.2], [24.2, 4.6], [26, 4.7], [30, 4.3], [36, 3.5], [42, 2.7], [46, 1.9], [60, 1.4]]; stag = hashlib.sha1((tag + str(TALL) + ''.join(open(pathlib.Path(__file__).resolve().parents[1] / 'phys' / f).read() for f in ('settle.py', 'settle.mjs', 'shapes.py'))).encode()).hexdigest()
if not (cache / 'settled.npz').exists() or str(np.load(cache / 'settled.npz')['tag']) != stag: N_, fell = settle(O, info, LODS, dense(NODES, 1.1), pathd, cache / 'phys', lambda k: len(LODS[k]) == 3, tall=TALL, geom=dict(X0=X0, X1=X1, Y0=Y0, Y1=Y1, GZ=GZ, HB=HB)); np.savez(cache / 'settled.npz', O=N_, fell=fell, tag=stag)
Z_ = np.load(cache / 'settled.npz'); O, fell = Z_['O'], Z_['fell']; 
# what a visitor can see of it, from anywhere on the way: only that is drawn
from lib.seen import seen; from phys.shapes import surface; zg = lambda x: 0.0 if x < X1 else (GZ - .012 * (x - X1)) if x > X1 + 1.9 else (x - X1) / 1.9 * (GZ - .02); er = np.random.default_rng(4)
STAND = ((14.5, -3.7, 'stand0', -1.3), (14.2, 3.2, 'wait4', -1.75), (15.0, -2.3, 'pick', -1.6)); at_ = np.array([(x, y) for x, y, *_ in STAND]); inw = (np.linalg.norm(O['p'][:, None, :2] - at_[None], axis=2) < .55).any(1) & (O['p'][:, 0] < X1)
EYE = [(a + er.uniform(-.42, .42), b + er.uniform(-.42, .42), zg(a) + h) for a, b in dense(NODES, .34) for h in (1.66, 1.62, 1.0)] + [(48 + r * math.cos(t), 34 + r * math.sin(t), zg(48) + 1.64) for r in (0, 2, 4, 6) for t in np.arange(0, math.tau, 6.4 if r == 0 else 1.7 / r)] + [(x, y, 1.64) for x in (13.0, 13.7, 14.4) for y in (-1.0, -.2, .6)]
WL = [(X0 - .3, Y0 - .3, -.2, X0, -1.4, 6.1), (X0 - .3, 1.0, -.2, X0, Y1 + .3, 6.1), (X0, Y1, 0, X1, Y1 + .3, 7), (X0, Y0 - .3, 0, X1, Y0, 7), (X1, -34, GZ - .5, X1 + .4, .6 - HB, 11), (X1, .6 + HB, GZ - .5, X1 + .4, 34, 11), (X1, .6 - HB, 5.2, X1 + .4, .6 + HB, 11), (X0, Y0, H, X1, Y1, H + .3)]
FENCE = np.array([(22.5, 34), (29, 50.5), (58, 57.5), (90, 53), (106.5, 26), (104, -36)], float)          # the black cloth round the site
def beyond(P, m=.9):          # outside it, or in it
    out = np.zeros(len(P), bool)
    for a, b in zip(FENCE, FENCE[1:]): d = unit(b - a); n = np.array([-d[1], d[0]]); q = P - a; t = q @ d; out |= (q @ n > -m) & (t > -3) & (t < np.linalg.norm(b - a) + 3)
    return out
cnt = seen([L[-2] for L in LODS], O['k'], O['p'], O['q'], EYE, WL, 90000 if DRAFT else 260000); see = (cnt > 0) & ~inw & ~((O['p'][:, 0] > 24.9) & (O['p'][:, 0] < 27.6) & (O['p'][:, 2] > 6.3)) & ~((O['p'][:, 0] > 24.2) & (O['p'][:, 0] < 25.06) & (O['p'][:, 2] > 5.3)) & ~beyond(O['p'][:, :2]); dq = pathd(O['p'][:, :2]); print(f'{int((see & (dq < 4.3)).sum())} of them within reach')
# the lie of it, for the lamps and the people on it; and its dark inside, which stops light and is not drawn
nr = pathd(np.c_[GX.ravel(), GY.ravel()]).reshape(GX.shape); HF = np.where(nr < 4.4, np.where(GX < X1, 0, GZ - .012 * (GX - X1)), np.where(HF > 6.9, GZ, HF)).astype(np.float32); o_ = np.flatnonzero(fell); o_ = o_[np.argsort(O['k'][o_], kind='stable')]
for k_ in np.unique(O['k'][o_]): w = o_[O['k'][o_] == k_]; S_ = surface(LODS[k_][-1].V, LODS[k_][-1].F, .07); x, y, z, q_ = O['q'][w].astype(float).T; R_ = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - q_ * z), 2 * (x * z + q_ * y)], -1), np.stack([2 * (x * y + q_ * z), 1 - 2 * (x * x + z * z), 2 * (y * z - q_ * x)], -1), np.stack([2 * (x * z - q_ * y), 2 * (y * z + q_ * x), 1 - 2 * (x * x + y * y)], -1)], 1); P_ = (np.einsum('nij,mj->nmi', R_, S_) + O['p'][w][:, None]).reshape(-1, 3); np.maximum.at(HF, (ip(P_[:, 1], HY0, ny), ip(P_[:, 0], HX0, nx)), P_[:, 2])
from scipy.ndimage import minimum_filter; ds = 10; lo_ = minimum_filter(HF, 21)[ds // 2::ds, ds // 2::ds] - .45; gx_, gy_ = GX[ds // 2::ds, ds // 2::ds], GY[ds // 2::ds, ds // 2::ds]; good = (lo_ - np.where(gx_ < X1, 0, GZ) > .9) & (nr[ds // 2::ds, ds // 2::ds] > 3.2) & (np.abs(gx_ - X1 - .2) > .9); h_, w_ = good.shape; i_ = np.arange(h_ * w_).reshape(h_, w_); c_ = good[:-1, :-1] & good[1:, :-1] & good[:-1, 1:] & good[1:, 1:]; a_, b_, c2, d_ = i_[:-1, :-1][c_], i_[:-1, 1:][c_], i_[1:, 1:][c_], i_[1:, :-1][c_]; core = smooth(Part(np.c_[gx_.ravel(), gy_.ravel(), lo_.ravel()], np.r_[np.c_[a_, b_, c2], np.c_[a_, c2, d_]], 'soil'), 80); sc.blocker(core); print('core', len(core.F))
'--settle' in sys.argv and sys.exit()
O = O[see]
def rotq(q): x, y, z, w = q.T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], 1)
R = rotq(O['q'].astype(float)); Ms = np.tile(np.eye(4), (len(O), 1, 1)); Ms[:, :3, :3] = R; Ms[:, :3, 3] = O['p']; tn = rng.uniform(.72, 1.0, (len(O), 1)) * rng.uniform(.93, 1.0, (len(O), 3)); tn[np.isin(O['k'], [i for i, (u, *_) in enumerate(info) if u.startswith('914fa')])] *= (.26, .30, .40); hz = lambda x, y: float(HF[min(ny - 1, max(0, int((y - HY0) / cell))), min(nx - 1, max(0, int((x - HX0) / cell)))])
for i, (L, (u, c, s, ro)) in enumerate(zip(LODS, info)):
    w = np.flatnonzero(O['k'] == i)
    if len(w): k = 'h' + str(i); sc.kind(k, [L[-1]], heap=dict(lods=L, sheet=0, rough=.35 + .5 * ro)); sc.putmany(k, Ms[w], tn[w], 'site')
sc.out.mkdir(parents=True, exist_ok=True); [s.write(sc.out / f'stock{j}', q=72) for j, s in enumerate(sheets_)]; sc.heap_sheets = ['east/stock0']; json.dump({k: {a: v[a] for a in ('name', 'user', 'lic', 'url')} for s in sheets_ for k, v in s.credits.items()}, open(sc.out / 'credits.json', 'w'))
# lamps that are still on
lit = [i for i, (u, c, s, _) in enumerate(info) if c in ('lamp', 'table_lamp', 'lampshade', 'desk_lamp_arm_01')]; w = np.flatnonzero(np.isin(O['k'], lit) & (R[:, 2, 2] > .1)); rng.shuffle(w); nl = 0
for j in w[:260]:
    s = info[O['k'][j]][2]; p = O['p'][j] + R[j] @ np.array([0, 0, s * .80]); up = p + np.array([0, 0, .05])
    if hz(up[0], up[1]) > up[2] + .28: continue
    sc.lamp(up, tuple(np.array([2.6, 1.7, .85]) * rng.uniform(.5, 1.6)), r=.07, range=9, glow=.0035); nl += 1
    if nl >= 150: break
print('lamps on', nl)
# ---- the room
o = rect(X0, Y0, X1, Y1); B4 = [(x, .5, 4.6) for x in (16.3, 21.9)]; wn = lambda e: [(abs(x - (X0 if e == 0 else X1)) - .8, abs(x - (X0 if e == 0 else X1)) + .8, .5, 4.6) for x, _, _ in B4]; dr = (Y1 - (-.2) - 1.15, Y1 - (-.2) + 1.15, 0, 3.5); E = edges(o)
sc.add(shell(o, H, holes={0: wn(0), 2: wn(2), 3: [dr], 1: [(.6 - HB - Y0 - .01, .6 + HB - Y0 + .01, 0, 5.3)]}, floor='parquet2', wallm='trim', dado=1.0, cornice=crown(1.4), depth=.4), 'east')
for e in (0, 2): [sc.add(place(window(1.6, .5, 4.6, swagm='drape_gold'), *E[e], abs(x - (X0 if e == 0 else X1))), 'east') for x, _, _ in B4]
for y in (-10.9, -6.8, -2.6, 2.2, 6.8, 10.9): sc.add(place(pilaster(H - 1.0, .55, .13, 'trim'), *E[3], Y1 - y), 'east')
for x in (14.4, 19.1, 23.9): [sc.add(place(pilaster(H - 1.0, .55, .13, 'trim'), *E[e], abs(x - (X0 if e == 0 else X1))), 'east') for e in (0, 2)]
sc.add(place(surround(2.3, 3.5, .24, .08), *E[3], Y1 + .2), 'east')
for y in (-4.7, 4.5, -8.85, 8.85): sc.add(place(picture(1.5, 2.4, 'gold', .2), *E[3], Y1 - y, 2.75, .02), 'east')
# the wall it came through: plaster, lath and brick, torn open
def torn(z0, z1, half, seed):
    r = np.random.default_rng(seed); ys = np.sort(r.uniform(-half, half, 130)); ys[0], ys[-1] = -half, half; w = sum(a_ * np.interp(ys, np.linspace(-half, half, k_), r.normal(0, 1, k_)) for a_, k_ in ((.42, 7), (.20, 17), (.10, 41), (.055, 97))); return np.c_[ys, np.clip(z1 - .55 - 1.7 * (np.abs(ys) / half) ** 4 + w, z0 + 1.0, z1 - .02)]
for (x, mat, sd, wd) in ((X1 + .0, 'trim', 1, 0), (X1 + .16, 'brick', 2, .18), (X1 + .42, 'limestone', 3, .02)):
    t_ = torn(0, 5.3, HB - .1 + wd * .0, sd); t_[:, 1] -= wd; ring = np.r_[[(-HB - .02, 5.32), (-HB - .02, GZ)], [(-HB + .25 + .2 * sd * .3, GZ)], np.c_[t_[:, 0] * .965, t_[:, 1]], [(HB - .25, GZ)], [(HB + .02, GZ), (HB + .02, 5.32)]]; P2 = polygon([ring[::-1]], 0, mat); V = P2.V; q = Part(np.c_[np.full(len(V), x), V[:, 0] + .6, V[:, 1]], P2.F, mat); q = flat(q); (q.N[:, 0].mean() > 0 and sd < 3) and q.flip(); (q.N[:, 0].mean() < 0 and sd == 3) and q.flip(); q.bake = 'lm'; sc.add(q, 'east')
    if sd < 3: b_ = q.copy().flip(); b_.V = b_.V + [.004, 0, 0]; b_.N = None; b_.mat = 'brick' if sd == 2 else 'plaster'; b_ = flat(b_); b_.bake = 'lm'; sc.add(b_, 'east')          # each skin has a back, seen from outside
    r_ = np.c_[np.full(len(t_), x), t_[:, 0] * .965 + .6, t_[:, 1]]; sc.add(sweep([(0, 0), (0, .16 if sd < 3 else .1)], r_, mat='brick' if sd > 1 else 'plaster', up=(1, 0, 0), bake='vtx', caps=False), 'east')
for (y0, y1) in ((-60, Y0 - 0), (Y1, 60)): pass
from lib.eastend import east_end
[sc.add(p, 'site', scale=9 / sc.density) for p in east_end([(a, b, zg(a) + h) for a, b in dense(NODES, .8) if a > 26.5 for h in (1.64, 1.1)] + [(48 + r * math.cos(t), 34 + r * math.sin(t), zg(48) + 1.64) for r in (2, 6) for t in np.arange(0, math.tau, .7)], .6, HB, 5.25, GZ)]
# chandeliers: two burning, the last one dark over the pile
for y, on in ((-7.6, 1), (0, 1), (7.6, 0)):
    c, pts = chandelier(.95, 1.9, 20, 3, metal='gold'); [p.move(18.2, y, H) for p in c]; [setattr(p, 'mat', 'candle' if p.mat == 'bulb' and not on else p.mat) for p in c]; sc.add(c, 'east')
    if on: [sc.lamp((18.2 + .7 * math.cos(a), y + .7 * math.sin(a), H - 1.05), (5.6, 4.3, 2.8), r=.16, glow=.004) for a in np.arange(5) * math.tau / 5]
# ---- the site
def lie(x, y): return GZ - .012 * (x - X1 - .3) + .10 * np.sin((x - X1 - .3) / 105 * 31) * np.sin((y + 62) / 132 * 37) * np.minimum(1, (x - X1 - .3) / 105 * 9) * np.clip((pathd(np.c_[np.ravel(x), np.ravel(y)]).reshape(np.shape(x)) - 1.5) / 9, .12, 1)
gp = grid(lambda u, v: (X1 + .3 + u * 105, -62 + v * 132, lie(X1 + .3 + u * 105, -62 + v * 132)), 46, 56, 'mud', uv=False, bake='vtx'); gp.UV = None; q_ = gp.V[gp.F].mean(1); gp.F = gp.F[~((q_[:, 0] < X1 + .3 + 20 * 105 / 46) & (q_[:, 1] > -62 + 20 * 132 / 56) & (q_[:, 1] < -62 + 48 * 132 / 56))]; gp.V = gp.V - [0, 0, .03]; gp = weld(gp, 1e-5); gp.UV = None; sc.add(smooth(gp, 80), 'site')
gi = grid(lambda u, v: (X1 + .3 + u * 22 * 105 / 46, -62 + (18 + v * 32) * 132 / 56, lie(X1 + .3 + u * 22 * 105 / 46, -62 + (18 + v * 32) * 132 / 56)), 66, 96, 'mud', uv=False, bake='lm'); gi.UV = None; sc.add(smooth(gi, 80), 'site', scale=6.5 / sc.density)          # near the way it holds the shadows of the heap and of whoever stands there
gw = grid(lambda u, v: (-130 + u * 155.2, -62 + v * 132, GZ - .02 + 0 * u), 30, 26, 'mud', uv=False, bake='vtx'); gw.UV = None; sc.add(smooth(gw, 80), 'site')
RD = dense(np.array([(37.5, 33.0), (42.5, 33.6), (48, 35.6), (57, 39.6), (68, 42.4), (82, 42.0), (99.0, 37.9)]), .8); d_ = unit(np.gradient(RD, axis=0)); n_ = np.c_[-d_[:, 1], d_[:, 0]]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(RD, axis=0), axis=1))]; rg = np.random.default_rng(12); W_ = np.array([-2.5, -1.7, -.9, 0, .9, 1.7, 2.5]); e_ = np.convolve(rg.normal(0, .55, len(RD) + 4), np.ones(3) / 3, 'valid')[:len(RD)], np.convolve(rg.normal(0, .55, len(RD) + 4), np.ones(3) / 3, 'valid')[:len(RD)]
w_ = np.repeat(W_[None], len(RD), 0); w_[:, 0] += e_[0]; w_[:, -1] += e_[1]; w_[0, :] *= .5; X_ = RD[:, None] + n_[:, None] * w_[:, :, None]; Z_ = lie(X_[:, :, 0], X_[:, :, 1]) + .022 - .012 * (np.abs(np.abs(w_) - .9) < .1); k_ = np.arange((len(RD) - 1) * 6); r_, c_i = k_ // 6, k_ % 6; a_ = r_ * 7 + c_i
road = Part(np.c_[X_.reshape(-1, 2), Z_.ravel()], np.concatenate([np.c_[a_, a_ + 8, a_ + 1], np.c_[a_, a_ + 7, a_ + 8]]), 'tracks', UV=np.stack([np.repeat(s_[:, None], 7, 1), w_ + 2.6], 2).reshape(-1, 2)); road = smooth(road, 80); road = road if road.N[:, 2].mean() > 0 else road.flip(); road.bake = 'lm'; sc.add(road, 'site', scale=6.5 / sc.density)          # where the trucks come in
# the fence: steel panels on concrete feet, black cloth tied to them; a gate at the end of the track, shut
fr, cl, ft = [], [], []
for a, b in zip(FENCE, FENCE[1:]):
    L_ = np.linalg.norm(b - a); m_ = max(1, round(L_ / 3.5)); d = (b - a) / L_; nn = np.array([-d[1], d[0]])
    for i in range(m_):
        p, q = a + d * L_ * i / m_, a + d * L_ * (i + 1) / m_; w = L_ / m_; mid = (p + q) / 2; gate = np.linalg.norm(mid - (99.0, 38.3)) < 3.6; tip = rg.normal(0, .02); zf = lambda x: GZ - .012 * (x - X1) - .06; lean = nn * tip
        P_ = lambda t, h: np.r_[p + d * (.06 + t * (w - .12)) + lean * h, zf(p[0] + d[0] * t * w) + .12 + h]
        fr += [tube([P_(0, 0), P_(0, 1.0), P_(0, 2.0), P_(0, 2.75)], .024, 5, 'steel'), tube([P_(1, 0), P_(1, 1.0), P_(1, 2.0), P_(1, 2.75)], .024, 5, 'steel'), tube([P_(0, 2.72), P_(1, 2.72)], .02, 4, 'steel', caps=False), tube([P_(0, .12), P_(1, .12)], .02, 4, 'steel', caps=False)]
        if gate: fr += [tube([P_(t, .12), P_(t, 1.4), P_(t, 2.72)], .012, 4, 'steel', caps=False) for t in np.linspace(.04, .96, 24)]
        else: ph, am = rg.uniform(0, 6), rg.uniform(.03, .10); c = grid(lambda u, v: tuple(np.array([P_(u_, .16 + v_ * 2.5) for u_, v_ in zip(u, v)]).T + np.r_[nn, 0][:, None] * (am * np.sin(math.pi * u) * np.sin(math.pi * v) + .02 * np.sin(u * 19 + ph) * v)), 10, 5, 'scrim', uv=False); c.UV = None; c.N = None; cl.append(smooth(c, 60))
        f = box(-.36, -.12, 0, .36, .12, .15, 'concrete', bevel=.02); f.rot('z', math.atan2(nn[1], nn[0])); ft.append(f.move(p[0], p[1], zf(p[0]) - .01))
for L_, m in ((fr, 'steel'), (cl, 'scrim'), (ft, 'concrete')): q = join(L_, m); q.UV = None; q.bake = 'vtx'; sc.add(q, 'site')
def truss(a, b, w, n, r=.035):
    a, b = np.array(a, float), np.array(b, float); d = unit(b - a); u = unit(np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0])); v = np.cross(d, u); P = []; c_ = [(u * sx + v * sy) * w / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [P.append(tube([a + c, b + c], r * 1.6, 4, 'iron', caps=False)) for c in c_]
    for i in range(n):
        p0, p1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        for j in range(4): P.append(tube([p0 + c_[j], p1 + c_[(j + 1) % 4]], r, 3, 'iron', caps=False)); P.append(tube([p1 + c_[j], p1 + c_[(j + 1) % 4]], r, 3, 'iron', caps=False))
    return P
cb = (84, 24, GZ - .6); tp = (84, 24, 33); cr = truss(cb, tp, 1.7, 24) + truss((92, 32.5, 33.6), (50, -11.5, 33.6), 1.3, 40, .03) + [tube([(84, 24, 39), (62, 1, 34.2)], .03, 4, 'iron'), tube([(84, 24, 39), (92, 32.5, 34.2)], .03, 4, 'iron'), tube([(84, 24, 33), (84, 24, 39)], .12, 5, 'iron'), tube([(57, -4.2, 33), (57, -4.2, 22.6)], .022, 4, 'iron'), box(56.2, -5.0, 21.4, 57.8, -3.4, 22.6, 'iron')]; cr = join(cr, 'iron'); cr.bake = 'vtx'; sc.add(smooth(cr, 60), 'site')
for x, y, z, tx, ty in ((37, -40, 15, 58, -6), (31, 42, 14, 56, 4), (95, -34, 17, 62, -2), (97, 40, 17, 62, 0), (52, 46, 13, 47, 20)):
    sc.add([tube([(x, y, GZ - 1.5 + (z - GZ + 1.5) * (1 - (1 - t) ** 2.2)) for t in np.linspace(0, 1, 26)], .10, 8, 'steel', bake='vtx'), box(x - .9, y - .2, z, x + .9, y + .2, z + .5, 'iron', bake='vtx')], 'site'); d = np.array([tx - x, ty - y, 5 - z], float); [sc.spot((x + dx, y, z + .2), d, (12500, 13600, 15200), 24, 46, r=.3, glow=.05 if dx == 0 else None) for dx in (0,)]; sc.add(sphere(.24, 10, 8, 'tube_light', bake='vtx').move(x + unit(d)[0] * .4, y + unit(d)[1] * .4, z + .2), 'site')
sc.sky = ((.010, .015, .028), (.034, .032, .038), (.01, .01, .01)); sc.sun((-.4, .5, -.75), (.08, .10, .15), soft=.03)
# ---- people: some at the foot, some all the way up
def on(b, c, x, y, r, **k): z = hz(x, y); sc.fig(b, c, x, y, r, z=z - .06, **k)
for i in range(34):
    a = rng.uniform(1.6, 5.2); d = 6 + 22 * rng.random(); x, y = 59 + d * math.cos(a), -2 + d * math.sin(a)
    if path[min(ny - 1, max(0, int((y - HY0) / cell))), min(nx - 1, max(0, int((x - HX0) / cell)))] or x < 30: continue
    on(cast.ALL[int(rng.integers(8))], str(rng.choice(['pick', 'tidy', 'stand1', 'stand2', 'wait2', 'pick'])), x, y, rng.uniform(0, 6.28))
for x, y, c, r in (*[(x, y, c, r) for x, y, c, r in STAND], (44.5, 36.0, 'stand0', -1.9), (47.5, 38.2, 'stand2', -2.3), (51.8, 36.5, 'wait2', 2.6), (43.6, 31.6, 'pick', -1.0)): sc.fig(cast.ALL[int(rng.integers(8))], c, x, y, r, z=0 if x < X1 else GZ - .012 * (x - X1))
line = [(12.3, -.35)] + [(float(a), float(b) - .22) for a, b in TR[4::6]] + [(46.5, 32)]; back = [(47, 31.5)] + [(float(a), float(b) + .26) for a, b in TR[::-1][2::6]] + [(12.3, .1)]
sc.extra['paths'] = [dict(pts=[(round(x, 2), round(y, 2), round(zg(x), 3)) for x, y in p], loop=False) for p in (line, back)]; sc.held = dict(box=([p.copy() for p in merged([q.copy().rot('z', math.pi) for q in carton()])], 'Hips', (0, .335, -.05))); sc.grid((14, -10, .2), (50, 38, 5), 2.4)
for i in range(13): sc.fig(cast.ALL[(i * 3) % 8], 'carry2', 0, 0, 0, ghost=False, on=0, held='box', s=round((i + rng.uniform(-.25, .25)) / 13, 3) % 1, sp=.86)
for i in range(9): sc.fig(cast.ALL[(i * 5 + 1) % 8], 'walk2', 0, 0, 0, ghost=False, on=1, s=round((i + rng.uniform(-.25, .25)) / 9, 3) % 1, sp=.92)
# a clean ramp down through the breach
rp = grid(lambda u, v: (X1 - .1 + u * 2.1, 2.7 + v * 2.6 + u * .6, .012 + (GZ - .03) * u), 4, 3, 'plywood', uv=False, bake='vtx'); rp.UV = None; sc.add(smooth(rp, 30), 'site')
# ---- walking
wid = .62
for i in range(len(TR) - 1):
    a, b = TR[i], TR[i + 1]; d = unit(b - a); nn = np.array([-d[1], d[0]]) * wid; e = d * .3; z0, z1 = zg(a[0]), zg(b[0]); sc.walk([a - nn - e, b - nn + e, b + nn + e, a + nn - e], z0, z1, (tuple(a), tuple(b)))
sc.walk([(48 + 6.4 * math.cos(t), 34 + 6.4 * math.sin(t)) for t in np.linspace(0, math.tau, 24, endpoint=False)], zg(48)); sc.walkbox(12.7, -1.2, 14.5, .8, 0)
sc.extra.update(outdoor=1, floorz=None); sc.spawn = [14.2, -.2, 0, -math.pi / 2]
sc.outdoors(25.3, soft=True); sc.finish(spp=24 if DRAFT else 256, vspp=64 if DRAFT else 256, ispp=64 if DRAFT else 144, bounces=3)
