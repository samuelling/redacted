"""The people: eight dressed adult bodies as solid outlines, one skeleton, and their motions.
Bodies from MakeHuman (CC0), motion from the CMU Graphics Lab Motion Capture Database, some poses built by hand.
    python people.py bodies|motion|all      writes v3/data/people/{people.json,people.bin}
Work is done y up, z forward, x to the figure's left, in metres; written out z up, facing +y."""
import sys, json, math, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
from lib.mesh import Part, join, to_blender, from_blender, weld, sphere, tube, lathe, unit
from lib.scene import Blob, oct16, ROOT, WORK
MH = WORK / 'mh'; OUT = ROOT / 'data' / 'people'
RIG = json.load(open(MH / 'src/rig.cmu_mb.json')); WTS = json.load(open(MH / 'src/weights.cmu_mb.json'))['weights']
ORDER = []
def walk_(b): ORDER.append(b); [walk_(c) for c in RIG if RIG[c]['parent'] == b]
walk_('Hips'); BI = {b: i for i, b in enumerate(ORDER)}; PAR = [BI[RIG[b]['parent']] if RIG[b]['parent'] else -1 for b in ORDER]; NB = len(ORDER)

def base():
    V, G, cur = [], {}, None
    for l in open(MH / 'base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): cur = l.split()[1]
        elif l.startswith('f '): G.setdefault(cur, []).append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    return np.array(V), G
BV, BG = base(); BODY = np.array([f if len(f) == 4 else f + f[-1:] for f in BG['body']]); BT = np.concatenate([BODY[:, [0, 1, 2]], BODY[:, [0, 2, 3]]]); BT = BT[(BT[:, 0] != BT[:, 1]) & (BT[:, 1] != BT[:, 2]) & (BT[:, 0] != BT[:, 2])]; NBODY = int(BODY.max()) + 1
W = np.zeros((len(BV), NB), np.float32)
for b, L in WTS.items():
    if b in BI:
        for i, w in L: W[i, BI[b]] = w
W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
def target(n):
    d = np.array([[float(x) for x in l.split()] for l in open(MH / 'tg' / f'{n}.t') if l.strip() and l[0] != '#']); o = np.zeros_like(BV)
    if len(d): o[d[:, 0].astype(int)] = d[:, 1:4]
    return o
def shape(g, mix):
    """mix: {(age, muscle-weight): share}"""
    V = BV.copy(); ages = {}
    for (a, mw), k in mix.items(): V += k * target(f'universal-{g}-{a}-{mw}'); ages[a] = ages.get(a, 0) + k
    for a, k in ages.items(): V += k * sum(target(f'{r}-{g}-{a}') for r in ('african', 'asian', 'caucasian')) / 3
    return V * .1
def joint(V, e):
    if e['strategy'] == 'CUBE': return V[np.unique(BG[e['cube_name']])].mean(0)
    if e['strategy'] == 'VERTEX': return V[e['vertex_index']]
    return V[e['vertex_indices']].mean(0)
def joints(V): return {b: joint(V, RIG[b]['head']) for b in RIG}, {b: joint(V, RIG[b]['tail']) for b in RIG}

# ---------------------------------------------------------------- clothes: what cloth does is bridge the hollows
def loft(P, axis, r_off, n=36, slab=.022, rmin=None, scale=1.0, squash=None, cap=True, up=None):
    """A tube round the points P following the axis (k,3); at each station the outline of what is inside, plus r_off(t)."""
    A = np.asarray(axis, float); k = len(A); T = unit(np.gradient(A, axis=0)); ref = np.array(up if up is not None else ([0, 0, 1.0] if abs(T[k // 2][2]) < .8 else [0, 1.0, 0])); th = np.arange(n) * math.tau / n; R = []
    for i in range(k):
        t = T[i]; u = unit(np.cross(ref, t)); v = np.cross(t, u); d = P - A[i]; s = np.abs(d @ t) < slab; q = np.c_[d[s] @ u, d[s] @ v]; r = np.zeros(n) + .01
        if len(q) > 4:
            try: h = q[ConvexHull(q).vertices]; hx, hy = h[:, 0], h[:, 1]; nx, ny = np.roll(hx, -1), np.roll(hy, -1); c, s_ = np.cos(th)[:, None], np.sin(th)[:, None]; den = c * (ny - hy) - s_ * (nx - hx); a = (hx * (ny - hy) - hy * (nx - hx)) / np.where(np.abs(den) < 1e-9, 1e-9, den); m = (c * a - hx) * (nx - hx) + (s_ * a - hy) * (ny - hy); L = (nx - hx) ** 2 + (ny - hy) ** 2; ok = (a > 0) & (m >= -1e-9) & (m <= L + 1e-9); r = np.where(ok.any(1), np.where(ok, a, 1e9).min(1), .01)
            except Exception: pass
        R.append(r)
    R = np.array(R); bad = R.max(1) < .02
    for i in np.flatnonzero(bad): j = np.flatnonzero(~bad); R[i] = R[j[np.abs(j - i).argmin()]] if len(j) else .05
    for _ in range(2): R = np.vstack([R[:1], (R[:-2] + 2 * R[1:-1] + R[2:]) / 4, R[-1:]]); R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    rings = []
    for i in range(k):
        t = T[i]; u = unit(np.cross(ref, t)); v = np.cross(t, u); r = R[i] * scale + r_off(i / (k - 1), th); r = np.maximum(r, rmin(i / (k - 1))) if rmin else r; rings.append(A[i] + (np.cos(th) * r)[:, None] * u + (np.sin(th) * r)[:, None] * v)
    V = np.concatenate(rings + [A[:1], A[-1:]]); F = []
    for i in range(k - 1):
        a = i * n + np.arange(n); b = i * n + (np.arange(n) + 1) % n; F += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
    o = k * n; q = np.arange(n); q2 = (q + 1) % n; F += [np.c_[np.full(n, o), q2, q], np.c_[np.full(n, o + 1), (k - 1) * n + q, (k - 1) * n + q2]]; return Part(V, np.concatenate(F))
def path(*P, n=18): P = np.array(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)

def dress(V, J, K, o):
    """Everything worn, as closed shells round the body. o: options."""
    P = V[:NBODY]; dom = W[:NBODY].argmax(1); isb = lambda *n: np.isin(dom, [BI[x] for x in n]); out = []; foot = {}
    torso = P[isb('Hips', 'LHipJoint', 'RHipJoint', 'LowerBack', 'Spine', 'Spine1', 'LeftShoulder', 'RightShoulder', 'Neck') | (isb('LeftUpLeg', 'RightUpLeg'))]; hip = (J['LeftUpLeg'] + J['RightUpLeg']) / 2; neck = J['Neck']; floor = P[:, 1].min(); H = P[:, 1].max() - floor; y = lambda f: floor + f * H; cx = lambda h: np.array([0, h, torso[np.abs(torso[:, 1] - h) < .02][:, 2].mean() if (np.abs(torso[:, 1] - h) < .02).any() else hip[2]])
    legs = P[isb('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'Hips', 'LHipJoint', 'RHipJoint')]
    # shoes
    for S in ('Left', 'Right'):
        f = P[isb(S + 'Foot', S + 'ToeBase')]; f = f[f[:, 1] < J[S + 'Foot'][1] + .01]; lo = f[:, 1].min(); q = f.copy(); q[:, 1] = np.maximum(q[:, 1], lo); c = q.mean(0); q = c + (q - c) * [1.09, 1.0, 1.05] + [0, .004, .004]; sole = q.copy(); sole[:, 1] = lo - .012; heel = o.get('heel', .0); h = ConvexHull(np.r_[q, sole]); out.append(Part(np.r_[q, sole], h.simplices)); foot[S] = lo - .012
    tr = o.get('trousers')
    if tr:
        for S in ('Left', 'Right'):
            pts = P[isb(S + 'UpLeg', S + 'Leg', S + 'Foot')]; a, b, c = J[S + 'UpLeg'] + [0, .03, 0], J[S + 'Leg'], J[S + 'Foot']; e = c + (c - b) * .10; out.append(loft(pts, path(a, b, e, n=22), lambda t, th: -.012 + .021 * min(1, t * 6) + .007 * t, rmin=lambda t: (.05 + .032 * min(1, t * 5) - .012 * min(1, t * 2)) * tr if t < .5 else (.070 - .004 * (t - .5) * 2) * tr, slab=.02))
    top = J['LeftArm'][1] + .015
    if o.get('jacket'):
        j = o['jacket']; hem = y(o.get('hem', .43)); out.append(loft(torso, [cx(h) for h in np.linspace(hem, top - .045, 22)], lambda t, th: (.019 * j + .020 * j * max(0, 1 - t * 2.4) - .008 * np.exp(-((t - .45) / .16) ** 2)) * min(1, (1 - t) * 5 + .1), up=[0, 0, 1.0]))
        for S, s in (('Left', 1), ('Right', -1)):
            a, b, c = J[S + 'Arm'], J[S + 'ForeArm'], J[S + 'Hand']; pts = P[isb(S + 'Arm', S + 'ForeArm', S + 'Shoulder')]; out.append(loft(pts, path(a - [s * .025, -.012, 0], b, c - (c - b) * .04, n=18), lambda t, th: .013 * j, rmin=lambda t: .052 * j - .008 * t, slab=.018)); sp = sphere(.062 * j, 14, 10); sp.V = sp.V * [1.05, .62, 1.0] + a + [-s * .012, .020, 0]; out.append(sp)
        col = J['Neck'] + (J['Neck1'] - J['Neck']) * .2; nk = P[isb('Neck', 'Neck1')]; out.append(loft(nk, path(col - [0, .035, .006], col + [0, .038, .004], n=6), lambda t, th: .020 - .010 * t, slab=.02)); lp = sphere(.05, 12, 8); lp.V = lp.V * [1.25, .42, .7] + col + [0, -.024, -.034]; out.append(lp)
    elif o.get('shirt'):
        j = o['shirt']; out.append(loft(torso, [cx(h) for h in np.linspace(y(.505), top - .045, 18)], lambda t, th: (.010 * j + .006 * np.exp(-(t / .12) ** 2)) * min(1, (1 - t) * 5 + .1), up=[0, 0, 1.0]))
        for S, s in (('Left', 1), ('Right', -1)): a, b, c = J[S + 'Arm'], J[S + 'ForeArm'], J[S + 'Hand']; pts = P[isb(S + 'Arm', S + 'ForeArm', S + 'Shoulder')]; e = c - (c - b) * .05 if o.get('sleeve', 1) >= 1 else a + (b - a) * o['sleeve']; out.append(loft(pts, path(a - [s * .02, -.01, 0], b, e, n=16) if o.get('sleeve', 1) >= 1 else path(a - [s * .02, -.01, 0], e, n=10), lambda t, th: .010 * j, rmin=lambda t: .045 * j, slab=.018))
        col = J['Neck'] + (J['Neck1'] - J['Neck']) * .25; nk = P[isb('Neck', 'Neck1')]; out.append(loft(nk, path(col - [0, .03, .004], col + [0, .03, .004], n=6), lambda t, th: .012 - .006 * t, slab=.02))
    if o.get('skirt'):
        a, fl = o['skirt']; out.append(loft(legs, [cx(h) * [0, 1, 0] + [0, 0, hip[2] + (torso[:, 2].mean() - hip[2]) * .3] for h in np.linspace(y(a), y(.625), 24)], lambda t, th: -.012 + .022 * min(1, (1 - t) * 4) + fl * (1 - t) ** 1.25 * (1 + .10 * np.sin(th * 7)), up=[0, 0, 1.0], slab=.03))
    if o.get('coat'):
        a, fl = o['coat']; out.append(loft(np.r_[legs, torso], [np.array([0, h, hip[2]]) for h in np.linspace(y(a), y(.66), 24)], lambda t, th: -.006 + .032 * min(1, (1 - t) * 3.5) + fl * (1 - t) ** 1.3 * (1 + .06 * np.sin(th * 5)), up=[0, 0, 1.0], slab=.03))
    if o.get('apron'): b = sphere(.05, 14, 10); b.V = b.V * [1.5, 1.1, .7] + np.array([0, y(.585), torso[np.abs(torso[:, 1] - y(.585)) < .02][:, 2].min() - .02]); out.append(b)
    return out, floor, H

def hair(kind, V, J, seed=0):
    """Hair as solid shapes on the skull."""
    P = V[:NBODY]; hd = P[(W[:NBODY, BI['Head']] > .6)]; top = hd[:, 1].max(); ear = J['Head'][1]; c = np.array([0, ear + (top - ear) * .52, (hd[:, 2].min() + hd[:, 2].max()) / 2 - .008]); r = np.array([(hd[np.abs(hd[:, 1] - c[1]) < .03][:, 0].max()), top - c[1], (hd[np.abs(hd[:, 1] - top + .05) < .03][:, 2].max() - hd[:, 2].min()) / 2]); rng = np.random.default_rng(seed); out = []
    def cap(add, back=0., low=-.25, bump=.0, f=9, front=.35, s=34):
        p = sphere(1.0, s, 22); q = p.V.copy(); q = q[:, [0, 2, 1]] * [1, 1, -1]; d = unit(q); n = bump * (np.sin(d[:, 0] * f + 1) * np.sin(d[:, 1] * f * 1.1 + 2) * np.sin(d[:, 2] * f * .9 + 3)); rr = 1 + n; pos = c + d * (r + add) * rr[:, None]; k = (d[:, 1] < low) | ((d[:, 2] > front) & (d[:, 1] < .42 + .1 * d[:, 2])); pos[k] = c + (pos[k] - c) * .72; pos[:, 2] -= back * np.maximum(0, -d[:, 2]) * np.maximum(0, .6 - d[:, 1]); return Part(pos, p.F)
    if kind == 'bald': return out
    if kind == 'short': out.append(cap(.010, .006, -.35, .02))
    if kind == 'crop': out.append(cap(.006, .0, -.2, .01))
    if kind == 'parted': out.append(cap(.013, .012, -.4, .025, 6)); q = sphere(.03, 12, 8); q.V = q.V * [1.7, .5, 1.1] + c + [.02, r[1] + .006, r[2] * .55]; out.append(q)
    if kind == 'curly':
        out.append(cap(.022, .01, -.3, .07, 15, s=44)); d = unit(rng.normal(size=(150, 3))); d = d[(d[:, 1] > -.3) & ~((d[:, 2] > .4) & (d[:, 1] < .45))]
        for v in d: b = sphere(rng.uniform(.014, .024), 6, 4); b.V = b.V + c + v * (r + .022); out.append(b)
    def fall(length, w0, w1, depth, wave=0.0, z=-.0, kk=16):
        n = 28; th = np.arange(n) * math.tau / n; R = []; ys = np.linspace(c[1] + r[1] * .35, c[1] - length, kk)
        for i, h in enumerate(ys): t = i / (kk - 1); w = r[0] + .012 + (w0 + (w1 - w0) * t) * min(1, t * 3) + wave * math.sin(t * 11); d = depth * (1 - .25 * t) * min(1, .4 + t * 2) ; zc = c[2] - r[2] * .52 - .012 * t + z * t; e = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .75; f = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .75; R.append(np.c_[w * e, np.full(n, h), zc + d * f])
        V_ = np.concatenate(R + [R[0].mean(0)[None], R[-1].mean(0)[None]]); F = []
        for i in range(kk - 1): a = i * n + np.arange(n); b = i * n + (np.arange(n) + 1) % n; F += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
        o = kk * n; q = np.arange(n); q2 = (q + 1) % n; F += [np.c_[np.full(n, o), q, q2], np.c_[np.full(n, o + 1), (kk - 1) * n + q2, (kk - 1) * n + q]]; return Part(V_, np.concatenate(F))
    if kind == 'bob': out += [cap(.018, .014, -.5, .01), fall(.115, .012, .020, .072)]
    if kind == 'long': out += [cap(.016, .012, -.5, .012), fall(.30, .008, .012, .058, .004, -.03)]
    if kind == 'wavy': out += [cap(.024, .018, -.5, .03, 8), fall(.235, .022, .030, .070, .009, -.02)]
    if kind == 'bun': out.append(cap(.007, .004, -.45, .0)); b = sphere(.044, 14, 10); b.V = b.V * [1.05, .92, .9] + c + [0, r[1] * .30, -r[2] - .030]; out.append(b)
    if kind == 'low': out.append(cap(.009, .008, -.5, .0)); b = sphere(.040, 14, 10); b.V = b.V * [1.25, .85, .8] + c + [0, -r[1] * .72, -r[2] * .92]; out.append(b)
    if kind == 'tail': out.append(cap(.007, .004, -.45, .0)); a = c + [0, r[1] * .25, -r[2] - .006]; out.append(tube([a + [0, 0, .01], a + [0, .008, -.018], a + [0, -.026, -.031], a + [0, -.095, -.018], a + [0, -.165, .008], a + [0, -.24, .016]], np.array([.018, .024, .032, .034, .027, .008]), 14, 'void'))
    return out

BODIES = [
    dict(n='m_suit', g='male', mix={('young', 'averagemuscle-averageweight'): 1}, o=dict(jacket=1.0, trousers=1.02, hem=.42), hair='short', h=1.80),
    dict(n='m_heavy', g='male', mix={('old', 'averagemuscle-maxweight'): .55, ('young', 'averagemuscle-averageweight'): .45}, o=dict(jacket=1.12, trousers=1.12, hem=.41), hair='crop', h=1.77),
    dict(n='m_service', g='male', mix={('young', 'maxmuscle-averageweight'): .4, ('young', 'averagemuscle-averageweight'): .6}, o=dict(shirt=1.1, trousers=1.0, sleeve=1), hair='curly', h=1.83),
    dict(n='f_dress', g='female', mix={('young', 'averagemuscle-averageweight'): 1}, o=dict(shirt=.8, sleeve=.55, skirt=(.285, .075)), hair='long', h=1.68),
    dict(n='f_slacks', g='female', mix={('young', 'averagemuscle-minweight'): .4, ('young', 'averagemuscle-averageweight'): .6}, o=dict(shirt=1.0, trousers=.90), hair='tail', h=1.71),
    dict(n='f_maid', g='female', mix={('old', 'averagemuscle-averageweight'): .5, ('young', 'averagemuscle-averageweight'): .5}, o=dict(shirt=.95, sleeve=.62, skirt=(.27, .06), apron=1), hair='bun', h=1.63),
    dict(n='f_coat', g='female', mix={('young', 'averagemuscle-averageweight'): .5, ('old', 'averagemuscle-averageweight'): .5}, o=dict(jacket=1.0, trousers=.88, hem=.45, coat=(.30, .065)), hair='bob', h=1.66),
    dict(n='f_wavy', g='female', mix={('young', 'averagemuscle-maxweight'): .35, ('young', 'averagemuscle-averageweight'): .65}, o=dict(shirt=1.05, trousers=.96), hair='wavy', h=1.65),
]
LOD = (5200, 1300, 340)

def make_body(b):
    import bpy
    V = shape(b['g'], b['mix']); J, K = joints(V); P = V[:NBODY]; k = b['h'] / (P[:, 1].max() - P[:, 1].min()); V = V * k; J, K = joints(V); P = V[:NBODY]; body = Part(P, BT); shells, floor, H = dress(V, J, K, b['o']); hs = hair(b['hair'], V, J, len(b['n'])); lo = min(s.V[:, 1].min() for s in shells); parts = [body] + shells + hs
    for p in parts: p.N = p.UV = None
    whole = join(parts, 'void'); me = to_blender(whole, 'b'); ob = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0062; m.use_smooth_shade = True; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); s = from_blender(ev.to_mesh(), 'void'); ev.to_mesh_clear(); bpy.data.objects.remove(ob); solid = weld(s, 1e-5)
    # keep the outer skin only
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([solid.F[:, [0, 1]], solid.F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(solid.V),) * 2), directed=False); ext = [np.ptp(solid.V[l == i], axis=0).max() for i in range(l.max() + 1)]; keep = np.isin(l, [i for i, x in enumerate(ext) if x > .5]); solid.F = solid.F[keep[solid.F].all(1)]; solid = weld(solid, 1e-5)
    from lib.mesh import simplify
    tree = cKDTree(P); L = []
    for t in LOD:
        q = weld(simplify(solid, t), 1e-5); d, ix = tree.query(q.V, k=8); w = 1 / (d + .008) ** 2; w = (W[ix] * w[:, :, None]).sum(1) / w.sum(1, keepdims=True); A = coo_matrix((np.ones(len(q.F) * 6), (np.r_[q.F[:, 0], q.F[:, 1], q.F[:, 2], q.F[:, 1], q.F[:, 2], q.F[:, 0]], np.r_[q.F[:, 1], q.F[:, 2], q.F[:, 0], q.F[:, 0], q.F[:, 1], q.F[:, 2]])), shape=(len(q.V),) * 2).tocsr(); A.data[:] = 1; deg = np.asarray(A.sum(1)); loose = np.clip((d[:, 0] - .02) / .05, 0, 1)[:, None]
        for _ in range({5200: 7, 1300: 4, 340: 2}[t]): w = w * (1 - .5 * (.35 + .65 * loose)) + (A @ w) / np.maximum(deg, 1) * .5 * (.35 + .65 * loose)
        o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); q8 = np.round(ww * 255).astype(int); q8[:, 0] += 255 - q8.sum(1); q.idx, q.w = o.astype(np.uint8), q8.astype(np.uint8); L.append(q)
    print(f"  {b['n']}: solid {len(solid.F)}, " + ' '.join(str(len(q.F)) for q in L), flush=True); return dict(name=b['n'], J=np.stack([J[x] for x in ORDER]), K=np.stack([K[x] for x in ORDER]), floor=lo, lods=L, H=b['h'])

if __name__ == '__main__':
    import pickle
    if sys.argv[1] in ('bodies', 'all'): B = [make_body(b) for b in BODIES]; pickle.dump(B, open(WORK / 'zones/bodies.pkl', 'wb'))


# ---------------------------------------------------------------- motion
FPS = 15
def rx(a): c, s = np.cos(a), np.sin(a); o, z = np.ones_like(c), np.zeros_like(c); return np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2)
def ry(a): c, s = np.cos(a), np.sin(a); o, z = np.ones_like(c), np.zeros_like(c); return np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)
def rz(a): c, s = np.cos(a), np.sin(a); o, z = np.ones_like(c), np.zeros_like(c); return np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)
def minrot(a, b):
    """Smallest rotations turning directions a into b, (...,3)."""
    a, b = unit(np.broadcast_to(a, np.broadcast(a, b).shape)), unit(np.broadcast_to(b, np.broadcast(a, b).shape)); v = np.cross(a, b); c = (a * b).sum(-1)[..., None, None]; K = np.zeros(v.shape[:-1] + (3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]; return np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-6)
def bvh(name):
    L = [l.split() for l in open(MH / 'bvh' / f'{name}.bvh') if l.strip()]; off, par, st, order, i = {}, {}, [], [], 0
    while L[i][0] != 'MOTION':
        w = L[i]
        if w[0] in ('ROOT', 'JOINT'): cur = w[1]; par[cur] = st[-1] if st else None; order.append(cur); st.append(cur)
        elif w[0] == 'End': st.append(None)
        elif w[0] == 'OFFSET' and st[-1]: off[st[-1]] = np.array([float(x) for x in w[1:4]])
        elif w[0] == '}': st.pop()
        i += 1
    D = np.array([[float(x) for x in l] for l in L[i + 3:]]); dt = float(L[i + 2][2]); k = max(1, int(round(1 / FPS / dt))); D = D[1::k]; pos = D[:, :3]; R = {}
    for j, b in enumerate(order): e = np.radians(D[:, 3 + j * 3:6 + j * 3]); q = rz(e[:, 0]) @ ry(e[:, 1]) @ rx(e[:, 2]); R[b] = q if par[b] is None else R[par[b]] @ q
    return pos, R, off, par
class Ref:                                   # the skeleton motions are worked out on
    def __init__(s, B): b = B[0]; s.J, s.K, s.floor = b['J'], b['K'], b['floor']; s.leg = np.linalg.norm(s.J[BI['LeftUpLeg']] - s.J[BI['LeftLeg']]) + np.linalg.norm(s.J[BI['LeftLeg']] - s.J[BI['LeftFoot']]); s.hip = s.J[0][1] - s.floor
KEEP = {'Hips', 'LowerBack', 'Spine', 'Spine1', 'Neck', 'Neck1', 'Head', 'LHipJoint', 'RHipJoint', 'LeftShoulder', 'RightShoulder', 'LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'}
MAIN = dict(LeftUpLeg='LeftLeg', LeftLeg='LeftFoot', RightUpLeg='RightLeg', RightLeg='RightFoot', LeftArm='LeftForeArm', LeftForeArm='LeftHand', RightArm='RightForeArm', RightForeArm='RightHand', LeftHand='LeftFingerBase', RightHand='RightFingerBase')
def capture(name, ref):
    """-> G (t, bones, 3, 3) global turns from the rest pose, P (t, 3) hips."""
    pos, R, off, par = bvh(name); n = len(pos); G = np.empty((n, NB, 3, 3)); sleg = np.linalg.norm(off['LeftLeg']) + np.linalg.norm(off['LeftFoot'])
    for b in ORDER:
        i = BI[b]; src = b if b in R else RIG[b]['parent']
        if b in MAIN: c = MAIN[b]; d_t = ref.J[BI[c]] - ref.J[i]; d_s = off[c] if c in off and np.linalg.norm(off[c]) > 1e-3 else np.array([1.0 if b[0] == 'L' else -1.0, 0, 0]); A = minrot(d_t, d_s); G[:, i] = R[src] @ A
        elif b in KEEP: G[:, i] = R[src]
        else: G[:, i] = G[:, PAR[i]]
    return G, pos * (ref.leg / sleg)
def fk(G, P, J):
    X = np.empty(G.shape[:2] + (3,)); X[:, 0] = P
    for i in range(1, NB): p = PAR[i]; X[:, i] = X[:, p] + np.einsum('tij,j->ti', G[:, p], J[i] - J[p])
    return X
def ground(G, P, ref):
    X = fk(G, P, ref.J); f = np.minimum(X[:, BI['LeftToeBase'], 1], X[:, BI['RightToeBase'], 1]); r = ref.J[BI['LeftToeBase']][1] - ref.floor; P = P.copy(); P[:, 1] -= np.percentile(f, 12) - r; return P
def feat(G, P): f = (G[:, [BI[b] for b in ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'Spine1', 'Head', 'Hips')]]).reshape(len(G), -1); return np.c_[f, P[:, 1:2] * 4]
def orth(M): U, _, Vt = np.linalg.svd(M); return U @ Vt
def loop(G, P, a, b, k):
    """Frames a..b joined end to start over k frames."""
    g, p = G[a:b].copy(), P[a:b].copy(); drift = P[b] - P[a]; drift[1] = 0; n = b - a; t = np.arange(n)[:, None] / n; p = p - t * drift
    for i in range(k): w = (i + 1) / (k + 1); w = w * w * (3 - 2 * w); j = n - k + i; g[j] = orth(g[j] * (1 - w) + G[a - k + i] * w) if a - k + i >= 0 else g[j]; pa = P[max(0, a - k + i)] + drift * (1 if a - k + i >= 0 else 0) - (j / n) * drift; p[j] = p[j] * (1 - w) + pa * w if a - k + i >= 0 else p[j]
    return g, p, drift, n
def walk(name, ref, lo=.85, hi=1.7):
    G, P = capture(name, ref); P = ground(G, P, ref); f = feat(G, P); n = len(G); best = None
    for T in range(int(lo * FPS), int(hi * FPS) + 1):
        for a in range(4, n - T - 3):
            if np.linalg.norm((P[a + T] - P[a])[[0, 2]]) < .6 * T / FPS: continue
            d = np.linalg.norm(f[a:a + 3] - f[a + T:a + T + 3]) + .02 * abs(a + T / 2 - n / 2) / n; best = min(best, (d, a, T)) if best else (d, a, T)
    _, a, T = best; g, p, dr, m = loop(G, P, a, a + T, 3); v = np.linalg.norm(dr[[0, 2]]) * FPS / T; yaw = math.atan2(dr[0], dr[2]); Y = ry(np.array(-yaw)); g = Y @ g; p = (p - [p[:, 0].mean(), 0, p[:, 2].mean()]) @ Y.T; return g, p, v
def still(name, ref, secs, start=0, end=None, k=8, face=True):
    G, P = capture(name, ref); P = ground(G, P, ref); G, P = G[int(start * FPS):int(end * FPS) if end else None], P[int(start * FPS):int(end * FPS) if end else None]; f = np.c_[feat(G, P), (P - P.mean(0))[:, [0, 2]] * 6]; n = len(G); T0 = int(secs * FPS); best = None
    for a in range(k, max(k + 1, n - T0 - 1), 2):
        for b in range(a + T0, min(n - 1, a + int(T0 * 1.5)), 2): d = np.linalg.norm(f[a] - f[b]) + .5 * np.linalg.norm((f[a] - f[a - 1]) - (f[b] - f[b - 1])); best = min(best, (d, a, b)) if best else (d, a, b)
    if best is None: a, b = k, n - 1
    else: _, a, b = best
    g, p, dr, m = loop(G, P, a, b, k)
    if face: h = g[:, 0] @ np.array([0, 0, 1.0]); yaw = math.atan2(h[:, 0].mean(), h[:, 2].mean()); Y = ry(np.array(-yaw)); g = Y @ g; p = p @ Y.T
    p = p - [p[:, 0].mean(), 0, p[:, 2].mean()]; return g, p, 0.0
def reach(G, P, ref, side, target, pole=(0, -1, -.4), hand=None, w=1.0):
    """Bend an arm so its wrist reaches target (t,3), given in the figure's own frame."""
    X = fk(G, P, ref.J); s = 'Left' if side > 0 else 'Right'; a, b, c, sh = BI[s + 'Arm'], BI[s + 'ForeArm'], BI[s + 'Hand'], BI[s + 'Shoulder']; A = X[:, a]; L1 = np.linalg.norm(ref.J[b] - ref.J[a]); L2 = np.linalg.norm(ref.J[c] - ref.J[b]); d = target - A; D = np.linalg.norm(d, axis=1, keepdims=True); D2 = np.clip(D, .12, (L1 + L2) * .995); u = d / np.maximum(D, 1e-6); po = np.broadcast_to(np.asarray(pole, float) * [side, 1, 1], u.shape); v = unit(po - u * (po * u).sum(1, keepdims=True)); ca = np.clip((L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * L1 * D2), -1, 1); el = A + u * L1 * ca + v * L1 * np.sqrt(1 - ca ** 2); wr = A + u * D2; G = G.copy()
    def aim(i, par, child, to): r = np.einsum('tij,j->ti', G[:, par], ref.J[child] - ref.J[i]); return minrot(r, to) @ G[:, par]
    G[:, a] = aim(a, sh, b, el - A); G[:, b] = aim(b, a, c, wr - el); f = BI[s + 'FingerBase']; G[:, c] = G[:, b] if hand is None else aim(c, b, f, np.broadcast_to(np.asarray(hand, float) * [side, 1, 1], u.shape))
    for x in ('FingerBase', 'HandFinger1'): G[:, BI[s + x]] = G[:, c]
    G[:, BI[s[0] + 'Thumb']] = G[:, c]; return G
def seated(ref, n, lean=.22, neck=.45, seat=.47, spread=.10, tuck=.05, breathe=.012, turn=None, legs=0):
    t = np.arange(n) / n * math.tau; G = np.tile(np.eye(3), (n, NB, 1, 1)); sway = breathe * np.sin(t * max(1, round(n / FPS / 4))); I = lambda b: BI[b]; yaw = turn if turn is not None else np.zeros(n); G[:, 0] = rx(np.full(n, .02)); base = ry(yaw * .3)
    for b, k in (('LowerBack', .35), ('Spine', .7), ('Spine1', 1.0)): G[:, I(b)] = base @ rx(lean * k + sway)
    for b in ('LeftShoulder', 'RightShoulder'): G[:, I(b)] = G[:, I('Spine1')]
    for b, k in (('Neck', .55), ('Neck1', .8), ('Head', 1.0)): G[:, I(b)] = ry(yaw * k) @ rx(np.full(n, lean + neck * k))
    for s, sg in (('Left', 1), ('Right', -1)):
        hj, u, l, f, tb = (I(x) for x in (s[0] + 'HipJoint', s + 'UpLeg', s + 'Leg', s + 'Foot', s + 'ToeBase')); G[:, hj] = G[:, 0]; du = np.array([sg * (spread + legs * .05 * sg), -.04, 1.0]); dl = np.array([sg * .02, -1.0, -tuck - .12 * (legs * sg > 0)]); G[:, u] = minrot(ref.J[l] - ref.J[u], du); G[:, l] = minrot(ref.J[f] - ref.J[l], dl); G[:, f] = np.eye(3); G[:, tb] = np.eye(3)
    P = np.tile([0, seat + .095, 0], (n, 1)).astype(float); return G, P
def turnhead(G, yaw, pitch=0.0):
    G = G.copy()
    for b, k in (('Neck', .4), ('Neck1', .7), ('Head', 1.0)): q = ry(np.asarray(yaw) * k) @ rx(np.asarray(pitch) * k * np.ones(len(G))); G[:, BI[b]] = q @ G[:, BI[b]]
    return G
def smoothstep(a): a = np.clip(a, 0, 1); return a * a * (3 - 2 * a)

def motions(B):
    ref = Ref(B); C = {}; T = lambda n: np.arange(n) / FPS
    for k, f in (('walk1', '07_01'), ('walk2', '08_04'), ('walk3', '35_01'), ('walk4', '16_15')): C[k] = walk(f, ref)
    C['wait1'] = still('40_10', ref, 12, 1); C['wait2'] = still('40_11', ref, 12, 1); C['wait3'] = still('40_10', ref, 10, 14); C['wait4'] = still('40_11', ref, 10, 15)
    def calm(src, frame, secs, amp=1.0, seed=0):          # one good standing frame, breathing
        g0, p0, _ = C[src]; n = int(secs * FPS); t = np.arange(n) / n * math.tau; g = np.repeat(g0[frame:frame + 1], n, 0).copy(); p = np.repeat(p0[frame:frame + 1], n, 0).copy(); a = amp * .010 * np.sin(t + seed) + amp * .006 * np.sin(2 * t + 1); b = amp * .012 * np.sin(t + 2 + seed)
        for k, w in (('Hips', .3), ('LowerBack', .5), ('Spine', .8), ('Spine1', 1), ('LeftShoulder', 1), ('RightShoulder', 1), ('LeftArm', .8), ('RightArm', .8), ('LeftForeArm', .8), ('RightForeArm', .8), ('LeftHand', .8), ('RightHand', .8), ('Neck', 1), ('Neck1', 1.2), ('Head', 1.6)): g[:, BI[k]] = rz(b * w) @ rx(a * w) @ g[:, BI[k]]
        p[:, 0] += .004 * amp * np.sin(t + seed); p = p - [p[:, 0].mean(), 0, p[:, 2].mean()]; return g, p, 0.0
    C['stand1'] = calm('wait2', 0, 9); C['stand2'] = calm('wait4', 0, 11, 1.2, 1); C['stand3'] = calm('wait3', 0, 10, 1, 2)
    C['wipe'] = still('13_20', ref, 9, 2, 30); C['pick'] = still('26_10', ref, 4, 0, None, 5); C['tidy'] = still('62_11', ref, 10, 1, 30)
    C['case0'] = still('70_04', ref, 1.2, 0, None, 3)
    def carried(k, bx=.215, y=1.0, z=.33):
        g, p, v = C[k]; g = g.copy(); n = len(g); h = p[:, 1] - p[:, 1].mean(); tg = lambda s: np.c_[np.full(n, s * bx), y + h * .8, np.full(n, z)] + (p - p.mean(0)) * [.6, 0, .6]; g = reach(g, p, ref, 1, tg(1), (.55, -1, -.5), (-.35, .25, 1)); g = reach(g, p, ref, -1, tg(-1), (.55, -1, -.5), (-.35, .25, 1)); return g, p, v
    C['carry1'] = carried('walk1'); C['carry2'] = carried('walk2'); C['cart'] = carried('walk2', .22, .98, .44); C['stand0'] = calm('case0', 0, 12); g, p, _ = C['stand0']; n = len(g); sw = p - p.mean(0)
    C['stand0'] = (reach(reach(g, p, ref, 1, np.tile([.235, .845, .035], (n, 1)) + sw, (.3, .1, -1), (.02, -1, .22)), p, ref, -1, np.tile([-.235, .845, .035], (n, 1)) + sw, (.3, .1, -1), (.02, -1, .22)), p, 0); C['hold'] = carried('stand0', .21, 1.0, .32)
    g, p, _ = C['stand0']; n = len(g); C['light'] = (lambda q: (turnhead(q, 0 * T(n), .10 + .05 * np.sin(T(n) * math.tau / (n / FPS))), p, 0))(reach(reach(g, p, ref, 1, np.tile([.045, 1.20, .235], (n, 1)) + (p - p.mean(0)), (.7, -1, -.2), (-.3, .9, .35)), p, ref, -1, np.tile([-.045, 1.17, .225], (n, 1)) + (p - p.mean(0)), (.7, -1, -.2), (-.3, .9, .35)))
    g, p, _ = C['stand0']; n = len(g); X = fk(g, p, ref.J); hd = X[:, BI['Head']]; hr = np.einsum('tij,j->ti', g[:, BI['Head']], np.array([-.085, -.045, .045])); q = reach(g, p, ref, -1, hd + hr + np.array([0, -.03, .02]), (.75, -1, .25), (-.12, 1, -.12)); C['phone'] = (reach(q, p, ref, 1, np.tile([.02, 1.02, .22], (n, 1)) + (p - p.mean(0)), (.8, -.8, -.4), (-1, .1, .2)), p, 0)
    g, p, _ = C['stand0']; n = len(g); C['door'] = (reach(g, p, ref, 1, np.tile([.52, 1.03, .20], (n, 1)), (.2, -1, -.6), (.8, 0, .5)), p, 0)
    # striking out: ruler hand still, marker hand pulled along a line, lifted, brought back a line lower
    def strike(period=4.0, lines=3, lean=.27, neck=.40, seed=0, legs=0):
        n = int(period * lines * FPS); t = np.arange(n) / FPS; k = np.floor(t / period); u = t / period - k; g, p = seated(ref, n, lean, neck, legs=legs); x = np.where(u < .45, .10 - .27 * smoothstep(u / .45), np.where(u < .55, -.17, -.17 + .27 * smoothstep((u - .55) / .35))); lift = .035 * np.clip(np.sin(np.clip((u - .47) / .45, 0, 1) * math.pi), 0, 1); z = .36 - .022 * (k + smoothstep((u - .6) / .3)) + .022 * lines * smoothstep((u - .6) / .3) * (k == lines - 1); y = .775 + lift
        g = reach(g, p, ref, -1, np.c_[-.02 - x * 0 - (x + .035) * -1, y + .035, z], (.9, -1, -.3), (-.35, -.45, .9)); g = reach(g, p, ref, 1, np.c_[np.full(n, .17), np.full(n, .80), z - .02], (.9, -1, -.2), (-.9, -.25, .5)); h = -.07 * (x / .27); g = turnhead(g, h); return g, p, 0
    C['strike'] = strike(); C['strike2'] = strike(4.0, 3, .34, .34, 1, 1)
    n = 9 * FPS; t = np.arange(n) / FPS; g, p = seated(ref, n, .20, .50); s = smoothstep((t - 5.5) / .5) * (1 - smoothstep((t - 7.4) / .7)); a = np.clip((t - 5.9) / 1.3, 0, 1); px = -.14 + .30 * smoothstep(a) * (t < 7.4); rgt = np.c_[np.where(s > 0, px, -.14), .80 + .13 * np.sin(a * math.pi) * s, .33 + 0 * t]; rgt = np.array([rgt[max(0, i - 2):i + 3].mean(0) for i in range(n)]); C['read'] = (reach(reach(g, p, ref, -1, rgt, (.9, -1, -.3), (-.4, -.35, .9)), p, ref, 1, np.tile([.20, .80, .30], (n, 1)), (.9, -1, -.2), (-.7, -.3, .8)), p, 0)
    n = 12 * FPS; g, p = seated(ref, n, .06, .05, turn=.02 * np.sin(np.arange(n) / n * math.tau)); C['sit'] = (reach(reach(g, p, ref, 1, np.tile([.13, .66, .33], (n, 1)), (.5, -1, -.5), (-.15, -.3, 1)), p, ref, -1, np.tile([-.13, .66, .33], (n, 1)), (.5, -1, -.5), (-.15, -.3, 1)), p, 0)
    # folding: spread, bring together, lay down, smooth, put on the pile
    kf = np.array([[0, .34, 1.12, .40, -.34, 1.12, .40], [.9, .34, 1.20, .40, -.34, 1.20, .40], [1.7, .05, 1.18, .40, -.05, 1.18, .40], [2.3, .16, .96, .42, -.16, .96, .42], [3.0, .10, .945, .36, -.10, .945, .50], [3.6, .15, .945, .50, -.15, .945, .36], [4.2, .16, .97, .42, -.12, .97, .42], [5.0, .52, 1.10, .36, .22, 1.10, .40], [5.5, .52, 1.08, .36, .22, 1.08, .40], [6.4, -.05, 1.0, .40, -.42, 1.0, .40], [7.2, .34, 1.12, .40, -.34, 1.12, .40]]); n = int(7.2 * FPS); t = np.arange(n) / FPS; q = np.stack([np.interp(t, kf[:, 0], kf[:, i]) for i in range(1, 7)], 1); q = np.array([np.take(q, range(i - 3, i + 4), axis=0, mode='wrap').mean(0) for i in range(n)]); g0, p0, _ = C['stand0']; m = len(g0); g, p = g0[:n].copy(), p0[:n].copy() if m >= n else p0[np.arange(n) % m].copy(); g = g if len(g) == n else g0[np.arange(n) % m].copy()
    for i in range(6): w = (i + 1) / 7; j = n - 6 + i; g[j] = orth(g[j] * (1 - w) + g[0] * w); p[j] = p[j] * (1 - w) + p[0] * w
    tw = .35 * (q[:, 0] + q[:, 3]); 
    for b, k in (('LowerBack', .2), ('Spine', .5), ('Spine1', .8), ('LeftShoulder', .8), ('RightShoulder', .8), ('Neck', .9), ('Neck1', 1), ('Head', 1)): g[:, BI[b]] = ry(tw * k) @ rx(np.full(n, .10 * k + (.35 if b in ('Neck1', 'Head') else 0))) @ g[:, BI[b]]
    C['fold'] = (reach(reach(g, p, ref, 1, q[:, :3], (.8, -1, -.4), (-.4, -.2, .9)), p, ref, -1, q[:, 3:], (.8, -1, -.4), (-.4, -.2, .9)), p, 0); C.pop('case0'); return C, ref

def quats(G):
    from lib.scene import quat
    n, b = G.shape[:2]; q = quat(G.reshape(-1, 3, 3)).reshape(n, b, 4)
    for i in range(1, n): s = (q[i] * q[i - 1]).sum(1) < 0; q[i][s] *= -1
    return q
Zup = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
LAND = {}          # when in a turn of a walk the left foot comes down (people_clips.py)
def write(B, C):
    OUT.mkdir(parents=True, exist_ok=True); bl = Blob(); J = dict(fps=FPS, bones=ORDER, parent=PAR, clips={}, bodies=[]); o = 0; Q, P = [], []
    for k, (g, p, v) in C.items(): g = Zup @ g @ Zup.T; J['clips'][k] = dict(o=o, n=len(g), v=round(float(v), 4), **({'l': LAND[k]} if k in LAND else {})); o += len(g); Q.append(quats(g)); P.append(p @ Zup.T)
    J['frames'] = o; Q = np.concatenate(Q); P = np.concatenate(P); J['q'] = bl.put(np.round(Q.reshape(o, -1) * 32767).astype('<i2')); J['p'] = bl.put(np.round(P * 8192).astype('<i2')); hip = Ref(B).hip
    for b in B:
        jn = (b['J'] - [0, b['floor'], 0]) @ Zup.T; d = dict(name=b['name'], h=b['H'], hip=float((b['J'][0][1] - b['floor']) / hip), J=[[round(float(x), 5) for x in v] for v in jn], lods=[])
        for q in ([b['fine']] if 'fine' in b else []) + b['lods']:
            V = (q.V - [0, b['floor'], 0]) @ Zup.T; lo = V.min(0); st = np.ptp(V, axis=0).max() / 65535; d['lods'].append(dict(q=[*map(float, lo), float(st)], v=bl.put(np.round((V - lo) / st).astype('<u2')), b=bl.put(q.idx), w=bl.put(q.w), i=bl.put(q.F.reshape(-1).astype('<u2'))))
        J['bodies'].append(d)
    raw = bl.write(OUT / 'people.bin'); J['bin'] = bl.dir; json.dump(J, open(OUT / 'people.json', 'w'), separators=(',', ':')); print('frames', o, {k: (c['n'], c['v']) for k, c in J['clips'].items()}, f"{raw / 1e6:.1f} MB -> {(OUT / 'people.bin').stat().st_size / 1e6:.2f}")

if __name__ == '__main__' and sys.argv[1] in ('motion', 'all'):
    import pickle
    B = pickle.load(open(WORK / 'zones/bodies.pkl', 'rb')); C, ref = motions(B); write(B, C); pickle.dump({k: (g, p, v) for k, (g, p, v) in C.items()}, open(WORK / 'zones/clips.pkl', 'wb'))
