"""The same eight people again for close to: five times finer, their hair ending in strands.  python people_fine.py   (after people.py; adds to bodies.pkl and writes v3/data/people)"""
import sys, math, pickle, numpy as np; ONLY = sys.argv[1:]; sys.argv = ['people.py', 'none']; import people as K
from people import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def head(V, J): P = V[:NBODY]; hd = P[(W[:NBODY, BI['Head']] > .6)]; top = hd[:, 1].max(); ear = J['Head'][1]; c = np.array([0, ear + (top - ear) * .52, (hd[:, 2].min() + hd[:, 2].max()) / 2 - .008]); r = np.array([(hd[np.abs(hd[:, 1] - c[1]) < .03][:, 0].max()), top - c[1], (hd[np.abs(hd[:, 1] - top + .05) < .03][:, 2].max() - hd[:, 2].min()) / 2]); return c, r
def strand(P, a, b, seg=7): n = len(P); return tube(np.asarray(P), np.linspace(a, b, n), seg, 'void')
def more(kind, V, J, seed):
    c, r = head(V, J); g = np.random.default_rng(seed + 40); out = []
    def ends(length, w0, w1, depth, z, n, wave, extra):
        for _ in range(n):
            t0 = g.uniform(.30, .72); th = g.uniform(0, math.tau); L = length * g.uniform(.94, 1.0) + g.uniform(-.004, extra); P = []; ph = g.uniform(0, 6.3); amp = g.uniform(.3, 1) * wave; push = g.uniform(.002, .010); m = 9
            for i in range(m): t = t0 + (1 - t0) * i / (m - 1); w = r[0] + .012 + (w0 + (w1 - w0) * t) * min(1, t * 3); d = depth * (1 - .25 * t) * min(1, .4 + t * 2); zc = c[2] - r[2] * .52 - .012 * t + z * t; k = i / (m - 1); P.append((( w + push * k) * math.cos(th) * (1 - .10 * k * k) + amp * math.sin(ph + t * 13), c[1] + r[1] * .35 + (-L - r[1] * .35) * t, zc + (d + push * k) * math.sin(th) + amp * math.cos(ph + t * 11)))
            out.append(strand(P, g.uniform(.007, .011), g.uniform(.0028, .0045)))
    def tufts(n, add, L0, L1, up, low, front):
        d = unit(g.normal(size=(n * 3, 3))); d = d[(d[:, 1] > low) & ~((d[:, 2] > front) & (d[:, 1] < .50))][:n]
        for v in d: p = c + v * (r + add * .75); q = np.array([v[0] * .35, up - .75, -.55]) + g.normal(size=3) * .22; t = unit(unit(q - v * (q @ v)) + v * g.uniform(.02, .16)); L = g.uniform(L0, L1); out.append(strand([p, p + t * L * .5 - v * .001, p + t * L - v * L * L * 2.2], .0080, .0026, 6))
    if kind == 'short': tufts(110, .010, .020, .040, .30, -.28, .30)
    if kind == 'crop': tufts(60, .006, .012, .022, .3, -.10, .32)
    if kind == 'parted': tufts(110, .013, .022, .044, .3, -.32, .30)
    if kind == 'curly':
        d = unit(g.normal(size=(900, 3))); d = d[(d[:, 1] > -.32) & ~((d[:, 2] > .38) & (d[:, 1] < .46))][:460]
        for v in d: b = sphere(g.uniform(.008, .019), 10, 7); b.V = b.V * [1.15, .9, 1] + c + v * (r + g.uniform(.018, .034)); out.append(b)
    if kind == 'long': ends(.30, .008, .012, .058, -.03, 54, .003, .040); tufts(46, .015, .03, .07, .0, -.1, .30)
    if kind == 'wavy': ends(.235, .022, .030, .070, -.02, 60, .009, .034); tufts(60, .024, .03, .06, .0, -.2, .30)
    if kind == 'bob': ends(.115, .012, .020, .072, .0, 58, .0015, .012); tufts(40, .017, .03, .06, .0, -.2, .30)
    if kind == 'bun':
        o = c + [0, r[1] * .30, -r[2] - .030]
        for _ in range(26): a = g.uniform(0, 6.3); b_ = g.uniform(-.6, .6); s = g.uniform(1.2, 2.6); out.append(strand([o + np.array([math.cos(a + s * k) * .043 * math.cos(b_), math.sin(a + s * k) * .040 * math.cos(b_), -.036 * math.sin(b_) - .006]) for k in np.linspace(0, 1, 9)], .009, .006))
    if kind == 'tail':
        a = c + [0, r[1] * .25, -r[2] - .006]
        for _ in range(26): h = g.uniform(0, 6.3); w = g.uniform(.4, 1); e = g.uniform(-.02, .035); out.append(strand([a + np.array([math.cos(h) * .024 * w * q, y, z + math.sin(h) * .018 * w * q]) for y, z, q in ((-.012, -.027, .9), (-.08, -.021, 1.1), (-.15, .003, 1.2), (-.21, .013, 1.0), (-.25 - e, .017, .55))], .009, .0028))
    return out
def fine(b, n=26000, vox=.0046):
    import bpy
    V = shape(b['g'], b['mix']); J, _ = joints(V); P = V[:NBODY]; k = b['h'] / (P[:, 1].max() - P[:, 1].min()); V = V * k; J, _ = joints(V); P = V[:NBODY]; shells, _, _ = dress(V, J, joints(V)[1], b['o']); parts = [Part(P, BT)] + shells + hair(b['hair'], V, J, len(b['n'])) + more(b['hair'], V, J, len(b['n']))
    for p in parts: p.N = p.UV = None
    me = to_blender(join(parts, 'void'), 'b'); ob = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); s = from_blender(ev.to_mesh(), 'void'); ev.to_mesh_clear(); bpy.data.objects.remove(ob); solid = weld(s, 1e-5)
    e = np.concatenate([solid.F[:, [0, 1]], solid.F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(solid.V),) * 2), directed=False); ext = [np.ptp(solid.V[l == i], axis=0).max() for i in range(l.max() + 1)]; keep = np.isin(l, [i for i, x in enumerate(ext) if x > .5]); solid.F = solid.F[keep[solid.F].all(1)]; solid = weld(solid, 1e-5)
    from lib.mesh import simplify
    q = weld(simplify(solid, n), 1e-5); d, ix = cKDTree(P).query(q.V, k=8); w = 1 / (d + .008) ** 2; w = (W[ix] * w[:, :, None]).sum(1) / w.sum(1, keepdims=True); A = coo_matrix((np.ones(len(q.F) * 6), (np.r_[q.F[:, 0], q.F[:, 1], q.F[:, 2], q.F[:, 1], q.F[:, 2], q.F[:, 0]], np.r_[q.F[:, 1], q.F[:, 2], q.F[:, 0], q.F[:, 0], q.F[:, 1], q.F[:, 2]])), shape=(len(q.V),) * 2).tocsr(); A.data[:] = 1; deg = np.asarray(A.sum(1)); loose = np.clip((d[:, 0] - .02) / .05, 0, 1)[:, None]
    for _ in range(26): w = w * (1 - .5 * (.35 + .65 * loose)) + (A @ w) / np.maximum(deg, 1) * .5 * (.35 + .65 * loose)
    o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); q8 = np.round(ww * 255).astype(int); q8[:, 0] += 255 - q8.sum(1); q.idx, q.w = o.astype(np.uint8), q8.astype(np.uint8); print(f"  {b['n']}: solid {len(solid.F)}, fine {len(q.F)} faces {len(q.V)} corners", flush=True); return q
if len(ONLY):                                # python people_fine.py f_slacks: that one again, coarse and fine, the others as they are
    B = pickle.load(open(WORK / 'zones/bodies_fine.pkl', 'rb')); R = pickle.load(open(WORK / 'zones/bodies.pkl', 'rb'))
    for i, d in enumerate(BODIES):
        if d['n'] in ONLY: R[i] = make_body(d); B[i] = dict(R[i], fine=fine(d))
    pickle.dump(R, open(WORK / 'zones/bodies.pkl', 'wb'))
else:
    B = pickle.load(open(WORK / 'zones/bodies.pkl', 'rb'))
    for b, d in zip(B, BODIES): assert b['name'] == d['n']; b['fine'] = fine(d)
pickle.dump(B, open(WORK / 'zones/bodies_fine.pkl', 'wb')); C = pickle.load(open(WORK / 'zones/clips.pkl', 'rb')); K.write(B, C)
