"""Household objects made light: Objaverse (CC BY / CC0) and Poly Haven (CC0) models -> three levels of detail, one small picture each.
    python stock.py glb DIR chosen.json OUT      python stock.py ph CACHE OUT id=size ..."""
import sys, json, os, pathlib, subprocess, struct, tempfile, traceback, io, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, trimesh, cv2, fast_simplification as fs
from PIL import Image
from lib.mesh import Part, weld, smooth, face_normals, unit
W = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); S = 192; TARGET = lambda z: (int(np.clip(520 + 2100 * z, 620, 2700)), int(np.clip(120 + 330 * z, 130, 520)), int(np.clip(24 + 46 * z, 26, 84)))
Image.MAX_IMAGE_PIXELS = None

def soup(path):
    """-> triangles (n,3,3) z up, uv (n,3,2) from the top left, image index, colour factor, images, rough, metal"""
    s = trimesh.load(path, force='scene', process=False); P, U, I, C, imgs, ids, rm = [], [], [], [], [], {}, []
    for node in s.graph.nodes_geometry:
        M, gn = s.graph[node]; g = s.geometry[gn]
        if not isinstance(g, trimesh.Trimesh) or not len(g.faces): continue
        V = trimesh.transform_points(g.vertices, M); F = np.asarray(g.faces); t = V[F]; n = len(F); uv = np.zeros((n, 3, 2)); im = -1; col = np.ones((n, 3)); vis = g.visual; m = getattr(vis, 'material', None)
        if m is not None:
            m = m if hasattr(m, 'baseColorFactor') else m.to_pbr(); f = m.baseColorFactor
            if f is not None: f = np.asarray(f, float)[:3]; col[:] = f / (255 if f.max() > 1.001 or np.asarray(m.baseColorFactor).dtype == np.uint8 else 1)
            tex = m.baseColorTexture or (m.emissiveTexture if m.emissiveTexture is not None and col.mean() < .05 else None)
            if tex is not None and getattr(vis, 'uv', None) is not None:
                k = id(tex)
                if k not in ids:
                    a = tex.convert('RGBA') if tex.mode in ('P', 'LA', 'RGBA') else tex.convert('RGB'); a = a.convert('RGB'); q = max(a.size) / 512
                    if q > 1: a = a.resize((max(1, int(a.width / q)), max(1, int(a.height / q))), Image.BOX)
                    ids[k] = len(imgs); imgs.append(np.asarray(a))
                im = ids[k]; uv = np.asarray(vis.uv, float)[F]; uv = np.stack([uv[..., 0], 1 - uv[..., 1]], -1)
            rm.append((n, m.roughnessFactor if m.roughnessFactor is not None else .7, m.metallicFactor if m.metallicFactor is not None and m.metallicRoughnessTexture is None else .1))
        elif vis.kind == 'vertex': col = (np.asarray(vis.vertex_colors)[F][:, :, :3].mean(1) / 255.) ** 2.2
        P.append(t); U.append(uv); I.append(np.full(n, im)); C.append(col)
    P = np.concatenate(P); P = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); w = np.array([x[0] for x in rm] or [1.]); r = np.array([x[1] for x in rm] or [.7], float); k = np.array([x[2] for x in rm] or [0.], float); return P, np.concatenate(U), np.concatenate(I), np.concatenate(C), imgs, float((r * w).sum() / w.sum()), float((k * w).sum() / w.sum())

def level(V, F, n, area):
    if len(F) <= n: return V, F
    q, f = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=float(np.clip(1 - n / len(F), 0, .9995)), agg=4); return np.asarray(q, float), np.asarray(f, np.int64)

def make(src, out, size, meta):
    import xatlas
    T, U, I, C, imgs, rough, metal = soup(src); ok = np.isfinite(T).all((1, 2)); T, U, I, C = T[ok], U[ok], I[ok], C[ok]; lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); e = hi - lo; k = size / max(e.max(), 1e-9); T = (T - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; e = e * k
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        d = pathlib.Path(d); T.astype('<f4').tofile(d / 't'); subprocess.run([str(W / 'bake/orient'), str(d / 't'), str(d / 'o'), '14', str(size), '2'], check=True); r = np.fromfile(d / 'o', np.dtype([('s', '<i4'), ('f', '<i4'), ('a', '<f4'), ('b', '<f4')])); fl = r['f'] > 0; T[fl] = T[fl][:, ::-1]; U[fl] = U[fl][:, ::-1]; vis = r['a'] > size * .004
        G = T[vis] if vis.sum() > 60 else T; w = weld(Part(G.reshape(-1, 3), np.arange(len(G) * 3).reshape(-1, 3)), size * 4e-4); area = np.linalg.norm(face_normals(w.V, w.F), axis=1).sum() / 2; L = []
        for li, n in enumerate(TARGET(size)):
            V, F = level(w.V, w.F, n, area); p = weld(Part(V, F), 1e-6); a = np.linalg.norm(face_normals(p.V, p.F), axis=1).sum() / 2 if len(p.F) else 0
            if li == 2 and (a < .42 * area or len(p.F) > 2.6 * n or np.ptp(p.V, axis=0).max() < .8 * size):
                h = trimesh.convex.convex_hull(w.V); V, F = level(np.asarray(h.vertices), np.asarray(h.faces), int(n * .75), 0); p = weld(Part(V, F), 1e-6)
            L.append(smooth(p, 38 if li < 2 else 30))
        a0 = L[0]; ar = np.linalg.norm(face_normals(a0.V, a0.F), axis=1).sum() / 2; tpu = np.sqrt(S * S * .62 / max(ar, 1e-9)); done = False
        for _ in range(14):
            at = xatlas.Atlas(); at.add_mesh(a0.V.astype(np.float32), a0.F.astype(np.uint32), a0.N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 1; co.max_cost = 3.5; po = xatlas.PackOptions(); po.texels_per_unit = float(tpu); po.padding = 2; po.create_image = False; at.generate(chart_options=co, pack_options=po)
            if at.width <= S and at.height <= S: done = True; break
            tpu *= .93 * min(1, S / max(at.width, at.height)) ** .5
        vm, ix, uv = at[0]; uv = uv * [at.width / S, at.height / S] if done else np.clip(uv * [at.width / S, at.height / S], 0, 1); a0 = Part(a0.V[vm], ix.astype(np.int64).reshape(-1, 3), 'stock', N=a0.N[vm], UV=uv); pts = np.concatenate([np.c_[p.V, p.N] for p in L[1:]])
        with open(d / 'in', 'wb') as f:
            f.write(struct.pack('<5I', len(T), S, len(pts), len(a0.F), len(imgs)))
            for m in imgs: f.write(struct.pack('<2I', m.shape[1], m.shape[0])); f.write(m.tobytes())
            rec = np.zeros(len(T), [('p', '<f4', 9), ('u', '<f4', 6), ('i', '<i4'), ('c', '<f4', 3)]); rec['p'] = T.reshape(-1, 9); rec['u'] = U.reshape(-1, 6); rec['i'] = I; rec['c'] = C; f.write(rec.tobytes()); f.write(np.c_[a0.V[a0.F].reshape(-1, 9), a0.N[a0.F].reshape(-1, 9), a0.UV[a0.F].reshape(-1, 6)].astype('<f4').tobytes()); f.write(pts.astype('<f4').tobytes())
        subprocess.run([str(W / 'bake/texbake'), str(d / 'in'), str(d / 'out')], check=True, env={**os.environ, 'OMP_NUM_THREADS': '1'}); o = np.fromfile(d / 'out', np.uint8); tex = o[:S * S * 4].reshape(S, S, 4)[:, :, :3]; pc = o[S * S * 4:].reshape(-1, 4)
    n1 = len(L[1].V); np.savez_compressed(out, V0=a0.V.astype('f4'), N0=a0.N.astype('f4'), U0=a0.UV.astype('f4'), F0=a0.F.astype('i4'), tex=tex, V1=L[1].V.astype('f4'), N1=L[1].N.astype('f4'), C1=pc[:n1], F1=L[1].F.astype('i4'), V2=L[2].V.astype('f4'), N2=L[2].N.astype('f4'), C2=pc[n1:], F2=L[2].F.astype('i4'), rm=np.array([rough, metal]), size=e, meta=json.dumps(meta))

def thumb(npz, s=150):
    z = np.load(npz); V, F, U, t = z['V0'], z['F0'], z['U0'], z['tex']; a, b = .7, .45; R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a) * np.sin(b), np.cos(a) * np.sin(b), np.cos(b)], [np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)]]); q = V @ R.T; c = (q.min(0) + q.max(0)) / 2; k = (s - 12) / max(np.ptp(q[:, 0]), np.ptp(q[:, 1]), 1e-9); X = np.round(np.c_[(q[:, 0] - c[0]) * k + s / 2, s / 2 - (q[:, 1] - c[1]) * k] * 16).astype(np.int32); im = np.full((s, s, 3), 205, np.uint8); u = np.clip((U[F].mean(1) * t.shape[0]).astype(int), 0, t.shape[0] - 1); col = t[u[:, 1], u[:, 0]].astype(float); n = unit(np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]])); sh = .45 + .55 * np.clip(n @ unit(np.array([.4, .5, .8])), 0, 1)
    for i in np.argsort(q[F][:, :, 2].mean(1)):
        if n[i, 2] > -.02: cv2.fillConvexPoly(im, X[F[i]], tuple(float(v) for v in np.clip(col[i, ::-1] * sh[i], 0, 255)), cv2.LINE_AA, 4)
    return im
def job(a):
    try: make(*a); return 1
    except Exception as e: return f'{a[1]} {type(e).__name__} {str(e)[:90]}'
if __name__ == '__main__':
    import multiprocessing as mp
    mode = sys.argv[1]
    if mode == 'glb':
        D, ch, O = sys.argv[2:5]; os.makedirs(O, exist_ok=True); C = json.load(open(ch)); J = [(f'{D}/{u}.glb', f'{O}/{u}.npz', m['m'], dict(id=u, c=m['c'], name=m['name'], user=m['user'], lic=m['lic'], url=m['url'])) for u, m in C.items() if not os.path.exists(f'{O}/{u}.npz')]
        with mp.get_context('fork').Pool(2, maxtasksperchild=40) as p: r = list(p.imap_unordered(job, J, chunksize=4))
        bad = [x for x in r if x != 1]; print('made', len(r) - len(bad), 'failed', len(bad), bad[:6])
    if mode == 'ph':
        D, O = sys.argv[2:4]; os.makedirs(O, exist_ok=True); L = json.load(open(sys.argv[4])); J = []
        def fetch(k):
            d = pathlib.Path(D) / k; d.mkdir(parents=True, exist_ok=True); g = d / f'{k}.gltf'
            if g.exists(): return g
            q = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'redacted-build'}), timeout=90).read(); f = json.loads(q(f'https://api.polyhaven.com/files/{k}'))['gltf']['1k']['gltf']
            for rel, x in f['include'].items():
                if rel.endswith('.bin') or '_diff_' in rel or '_col' in rel or 'diff' in rel: (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_bytes(q(x['url']))
                else: (d / rel).parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(d / rel), np.full((4, 4, 3), 200, np.uint8))
            g.write_bytes(q(f['url'])); return g
        from concurrent.futures import ThreadPoolExecutor
        def one(k):
            try: return k, fetch(k)
            except Exception as e: return k, None
        with ThreadPoolExecutor(8) as ex: G = dict(ex.map(one, L))
        J = [(str(g), f'{O}/ph_{k}.npz', L[k], dict(id='ph_' + k, c=k, name=k, user='Poly Haven', lic='cc0', url='https://polyhaven.com/a/' + k)) for k, g in G.items() if g and not os.path.exists(f'{O}/ph_{k}.npz')]
        with mp.get_context('fork').Pool(2, maxtasksperchild=30) as p: r = list(p.imap_unordered(job, J, chunksize=2))
        bad = [x for x in r if x != 1]; print('ph made', len(r) - len(bad), 'failed', len(bad), bad[:6], 'missing', [k for k, g in G.items() if not g][:5])
