"""The furniture of the ballroom, made ready to hang: every model of lib/catalog.py at its true size, its front to the door (-x), as one light shape with two small pictures.
    python fine.py [source ...]      -> work/hang/fine/<source>.npz   then: node fine_lods.mjs"""
import sys, os, json, pathlib, struct, subprocess, tempfile, math, traceback
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, trimesh, cv2, xatlas, fast_simplification as fs
from PIL import Image
from lib import catalog as K, hung
from lib.mesh import Part, weld, smooth, face_normals, unit, sphere, lathe
W = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); H = W / 'hang'; OUT = H / 'fine'; C = hung.CODE; Image.MAX_IMAGE_PIXELS = None
CAND = json.load(open(H / 'cand.json')); MESHES = {k: json.load(open(H / 'cand.json')) for k in ()}
DEF = dict(sofa='cloth', armchair='cloth', ottoman='cloth', pillow='cloth', chair='wood', bed='plain', desk='wood', dresser='wood', bookshelf='wood', nightstand='wood', side_table='wood', coffee_table='wood', dining_table='wood', office_chair='leather', filing='plain', mirror='wood', clock='wood', piano='plain', lamp='plain', chandelier='metal', tv='plain_', rug='cloth_')
BRASS, CHROME, BLACK, CERAMIC = (.80, .56, .26), (.70, .71, .72), (.030, .028, .026), (.80, .78, .72)
# material name (its beginning): (code, colour or None, roughness or None); drop: left out; shade: (from which share of the height, from which share of the widest) a lamp's shade begins; under: a black dust cover at this height
FIX = {
    0: dict(mat={'': ('leather', None, .45)}), 2: dict(mat={'23': ('leather', (.115, .042, .026), .42), '24': ('wood', (.075, .026, .014), .35)}), 3: dict(mat={'': ('cloth', (.80, .78, .73), .9)}), 5: dict(mat={'': ('cloth', (.80, .77, .71), .9)}, under=.17), 12: dict(mat={'Color': ('plain_', (.03, .03, .03), .4)}), 13: dict(mat={'': ('leather', (.80, .79, .76), .5)}), 15: dict(code='leather'), 373: dict(under=.235), 375: dict(drop=['sofa_03_fringe']),
    22: dict(mat={'wood': ('wood_', None, .4), 'Leather': ('leather', None, .45), 'leather2': ('cloth', None, .8)}), 23: dict(code='leather'), 372: dict(under=.255), 379: dict(mat={'modern_arm_chair_01_le': ('leather', None, None), 'modern_arm_chair_01_pi': ('wood_', None, None)}), 380: dict(code='leather'), 381: dict(under=.33), 28: dict(dye=(.80, .60, .56)), 24: dict(mat={'': ('cloth', None, .85)}, metal=0),
    383: dict(code='leather'), 76: dict(mat={'': ('plain', (.80, .79, .75), .5)}), 79: dict(mat={'': ('wood', None, .6)}), 82: dict(code='cloth'), 84: dict(mat={'BC': ('leather', None, .5)}), 85: dict(code='plain'), 59: dict(mat={'02': ('leather', None, .45), '01': ('plain_', None, .4)}),
    226: dict(shade=(.64, .30)), 227: dict(mat={'Material.003': ('shade', (.90, .87, .80), .9), 'Material.002': ('metal', BLACK, .35)}), 230: dict(mat={'lambert2SG': ('shade', (.92, .86, .74), .9), 'lambert3SG': ('plain', (.025, .022, .020), .25)}), 232: dict(shade=(.56, .45), shadec=(.06, .23, .09), code='metal'), 233: dict(mat={'': ('plain', (.74, .66, .52), .35)}, shade=(.56, .42), shadec=(.92, .84, .70)), 237: dict(mat={'Vidro': ('glass', (.55, .58, .60), .05), 'Cromado': ('metal', CHROME, .15), '': ('plain_', (.7, .7, .7), .4)}, shade=(.47, .5), shadec=(.92, .89, .82)), 238: dict(shade=(.66, .5), code='plain'),
    240: dict(mat={'base_chrome': ('metal', BRASS, .22), 'base_ser': ('plain', CERAMIC, .2), 'glass_tube': ('plain', CERAMIC, .15), 'metall': ('metal', BRASS, .25), '': ('plain', CERAMIC, .3)}, shade=(.60, .5), shadec=(.92, .88, .78)), 241: dict(mat={'plafon': ('shade', (.92, .87, .75), .9), 'iron': ('metal', BRASS, .28), 'glass': ('glass', (.55, .57, .58), .05)}), 243: dict(mat={'': ('metal', BRASS, .25)}, shade=(.52, .5), shadec=(.92, .89, .82)), 246: dict(mat={'': ('metal', CHROME, .16)}, shade=(.55, .55), shadec=(.92, .88, .80)), 252: dict(mat={'Base_transparent': ('glass', (.4, .4, .4), .05), 'Base_c': ('metal', (.42, .30, .17), .24), 'Base_p': ('metal', (.42, .30, .17), .24)}, shade=(.56, .5), shadec=(.92, .87, .76)),
    254: dict(shade=(.50, .5), shadec=(.92, .88, .76), mat={'Lamp_Bulb': ('bulb', (1, .9, .7), 1)}), 257: dict(shade=(.48, .6), shadec=(.88, .85, .78), code='plain'), 259: dict(mat={'03': ('shade', (.92, .84, .66), .9)}, code='wood'), 260: dict(shade=(.62, .2), code='metal'), 242: dict(shade=(.82, .5), shadec=(.92, .84, .70), code='plain'),
    261: dict(mat={'Mirror': ('mirror', (.8, .8, .8), .03)}, code='plain'), 263: dict(mat={'Mirror': ('mirror', (.8, .8, .8), .03), 'Leather': ('plain', None, .5)}), 265: dict(mat={'Mirror': ('mirror', (.8, .8, .8), .03), 'Brass': ('metal', BRASS, .25)}), 268: dict(drop=['wire_255'], pane=[(.55, .93, .035, .965, 1, 'mirror', (.8, .8, .8), .03), (.62, .97, .015, .985, 1, 'wood_', (.16, .11, .07), .7)], mat={ 'wire_149': ('gilt', (.80, .78, .72), .4)}), 441: dict(glassy=1),
    103: dict(mat={'Alum': ('metal', (.60, .62, .63), .45)}), 111: dict(mat={'bottom': ('plain', (.82, .82, .80), .5), 'material_2': ('metal', (.7, .7, .7), .3)}), 145: dict(mat={'Metal': ('wood', None, None)}), 156: dict(mat={'material': ('metal', BRASS, .3)}), 438: dict(code='plain'),
    203: dict(mat={'Root': ('cloth_', (.88, .87, .84), .95), 'Material': ('plain', (.84, .83, .80), .5)}), 204: dict(code='cloth'), 205: dict(mat={'Sheet': ('cloth_', (.88, .87, .84), .95), 'Duvet': ('cloth_', (.86, .85, .82), .95), 'Wood': ('plain', (.84, .83, .80), .5)}, metal=0), 208: dict(mat={'Bed_Frame': ('wood_', None, None), 'Bed': ('cloth_', None, .95)}), 209: dict(mat={'Mat.1': ('wood_', None, .5), 'Mat.2': ('cloth_', None, .95)}), 423: dict(code='cloth'), 212: dict(mat={'': ('cloth_', (.88, .87, .84), .95)}),
    177: dict(drop=['material_6']), 180: dict(drop=['Bottles']), 430: dict(pane=[(.985, .93, .05, .90, 0, 'wood_', (.085, .034, .018), .5)], mat={'vintage_cabinet_01_gla': ('glass', (.03, .03, .03), .05)}), 435: dict(code='plain'), 429: dict(code='plain'),
    148: dict(mat={'blinn3': ('metal', CHROME, .25), '': ('plain', None, .45)}), 151: dict(crumb=.03, mat={'latun': ('metal', BRASS, .3), 'wood': ('wood', (.115, .042, .018), .32)}), 152: dict(mat={'metal': ('metal', (.35, .34, .33), .3), 'wood': ('plain', None, .45)}), 181: dict(mat={'': ('plain', None, .5)}), 428: dict(code='plain'), 155: dict(code='plain'),
    118: dict(mat={'Material_26': ('metal', BRASS, .22), 'Material_25': ('plain', None, .25)}, metal=0), 119: dict(mat={'Gray': ('metal', (.10, .10, .10), .4), 'Generic': ('plain', None, .25)}), 122: dict(mat={'Marmol': ('plain', None, .25)}), 400: dict(code='plain'), 136: dict(code='plain'), 138: dict(code='plain'),
    91: dict(mat={'skra': ('leather', None, .5), 'Wood': ('wood_', None, .6)}), 92: dict(mat={'': ('cloth', (.78, .77, .74), .9)}, under=.012, round=1), 173: dict(crumb=.03), 397: dict(code='leather'), 191: dict(code='plain'), 195: dict(code='plain'), 193: dict(mat={'': ('plain', (.8, .8, .78), .45)}, under=.02),
    303: dict(), 306: dict(drop=['Glass'], mat={'Metal': ('metal', None, .3), 'Wood': ('wood', None, .4)}), 439: dict(blend='drop'), 305: dict(drop=['material_4']), 440: dict(blend='drop'), 318: dict(mat={'': ('plain', None, .18)}), 320: dict(code='plain'), 286: dict(mat={'': ('cloth', (.86, .85, .82), .95)}),
    444: dict(lit=(.355, .60, .45, 150, 'shade'), mat={'lamps': ('bulb', (1, .9, .7), .4)}), 445: dict(lit=(.20, .445, .45, 150, 'shade'), mat={'Chandelier_02_bulb': ('bulb', (1, .9, .7), .4)}), 446: dict(lit=(.24, .60, .30, 170, 'bulb'), mat={'Chandelier_03_glass': ('glass', (.35, .36, .36), .05)}), 447: dict(lit=(0, 1, 0, 0, 'bulb'), mat={'lantern_chandelier_01_lamp': ('bulb', (1, .9, .7), .4), 'lantern_chandelier_01_glass': ('shade', (.80, .62, .36), .3)}),
}
SIZE = dict(sofa=424, bed=424, armchair=320, chair=264, office_chair=320, lamp=212, mirror=264, desk=372, bookshelf=320, dresser=320, nightstand=240, side_table=240, coffee_table=264, dining_table=264, ottoman=212, filing=240, clock=320, piano=372, pillow=184, chandelier=320, tv=160, rug=372)          # all of them fit one picture of 4096
TRIS = dict(sofa=3400, bed=4200, armchair=2800, chair=2000, office_chair=2600, lamp=2800, mirror=900, desk=2200, bookshelf=2200, dresser=2200, nightstand=1500, side_table=2000, coffee_table=2000, dining_table=1200, ottoman=1300, filing=1200, clock=1700, piano=3000, pillow=700, chandelier=4200, tv=400, rug=1500); MORE = {3: 6000, 13: 5600, 0: 5200, 12: 5200, 15: 5200, 422: 6500, 421: 5200, 446: 5600, 403: 3200, 145: 3000, 430: 3200, 'four_poster': 5200}

def images():
    ids, L = {}, []
    def put(im, most=1024):
        if im is None: return -1
        k = id(im)
        if k not in ids:
            a = im.convert('RGB'); q = max(a.size) / most
            if q > 1: a = a.resize((max(1, int(a.width / q)), max(1, int(a.height / q))), Image.BOX)
            ids[k] = len(L); L.append(np.asarray(a))
        return ids[k]
    return put, L

def load(src, kind):
    """-> triangles with everything that is known of them, z up, front to -y"""
    fx = FIX.get(src, {}); m = CAND[src]; path = H / 'ph' / m['name'] / f"{m['name']}.gltf" if m['kind'] == 'ph' else W / m['url'][1:]; s = trimesh.load(path, force='scene', process=False); put, L = images(); R = []; dc = fx.get('code', DEF[kind])
    for node in s.graph.nodes_geometry:
        M, gn = s.graph[node]; g = s.geometry[gn]
        if not isinstance(g, trimesh.Trimesh) or not len(g.faces): continue
        V = trimesh.transform_points(g.vertices, M); F = np.asarray(g.faces); a = getattr(g.visual, 'material', None); name = ''; col = np.ones(3); ic = in_ = io = -1; ro, me = .7, 0.; uv = np.zeros((len(F), 3, 2)); al = 1.
        N = np.asarray(g.vertex_normals) @ np.linalg.inv(M[:3, :3]); N = unit(N)
        if a is not None:
            a = a if hasattr(a, 'baseColorFactor') else a.to_pbr(); name = a.name or ''; f = a.baseColorFactor
            if f is not None: q = np.asarray(f); q = q.astype(float) / (255 if q.dtype == np.uint8 else 1); col = q[:3]; al = q[3] if len(q) > 3 else 1.
            if getattr(g.visual, 'uv', None) is not None: uv = np.asarray(g.visual.uv, float)[F]; uv = np.stack([uv[..., 0], 1 - uv[..., 1]], -1); ic = put(a.baseColorTexture); in_ = put(a.normalTexture) if m['kind'] == 'ph' or a.normalTexture is not None else -1; io = put(a.metallicRoughnessTexture)
            ro = float(a.roughnessFactor) if a.roughnessFactor is not None else (1. if io >= 0 else .7); me = float(a.metallicFactor) if a.metallicFactor is not None else (1. if io >= 0 else 0.)
            if a.alphaMode == 'BLEND' and fx.get('blend') == 'drop': continue
        elif g.visual.kind == 'vertex': col = ((np.asarray(g.visual.vertex_colors)[:, :3] / 255.) ** 2.2).mean(0)
        if any(name.startswith(d) for d in fx.get('drop', ())): continue
        code = C[dc]; b = next((v for k_, v in sorted(fx.get('mat', {}).items(), key=lambda t: -len(t[0])) if name.startswith(k_)), None)
        if b is None and al < .5: b = ('glass', None, .05)
        if b is not None:
            code = C[b[0]]
            if b[1] is not None: col = np.array(b[1], float); ic = -1
            if b[2] is not None: ro = b[2]; io = -1
            me = 1. if b[0] in ('metal', 'gilt') else 0. if (b[1] is not None or b[2] is not None or 'metal' in fx) else me
        if 'metal' in fx: me = fx['metal']
        n = len(F); r = np.zeros(n, DT); r['p'] = V[F].reshape(n, 9); r['n'] = N[F].reshape(n, 9); r['u'] = uv.reshape(n, 6); r['ic'] = ic; r['in'] = in_; r['io'] = io; r['f'] = col; r['r'] = ro; r['m'] = me; r['code'] = code; R.append(r)
    R = np.concatenate(R); up = lambda q: np.stack([q[:, :, 0], -q[:, :, 2], q[:, :, 1]], -1); n = len(R); R['p'] = up(R['p'].reshape(n, 3, 3)).reshape(n, 9); R['n'] = up(R['n'].reshape(n, 3, 3)).reshape(n, 9); return R, L
DT = np.dtype([('p', '<f4', 9), ('n', '<f4', 9), ('u', '<f4', 6), ('ic', '<i4'), ('in', '<i4'), ('io', '<i4'), ('f', '<f4', 3), ('r', '<f4'), ('m', '<f4'), ('code', '<i4')])

def built(src):
    R, L = [], []
    for p, k in hung.BUILT[src]():
        n = len(p.F); r = np.zeros(n, DT); r['p'] = p.V[p.F].reshape(n, 9); N = p.N if p.N is not None else smooth(p).N; r['n'] = N[p.F].reshape(n, 9); r['ic'] = r['in'] = r['io'] = -1
        if 'img' in k: r['ic'] = len(L); L.append(k['img']); r['u'] = p.UV[p.F].reshape(n, 6)
        r['f'] = k['color']; r['r'] = k['rough']; r['m'] = k['metal']; r['code'] = C[k['code']]; R.append(r)
    return np.concatenate(R), L

def extra(p, code, col, ro=.6, me=0.):
    p = p if p.N is not None else smooth(p); n = len(p.F); r = np.zeros(n, DT); r['p'] = p.V[p.F].reshape(n, 9); r['n'] = p.N[p.F].reshape(n, 9); r['ic'] = r['in'] = r['io'] = -1; r['f'] = col; r['r'] = ro; r['m'] = me; r['code'] = C[code]; return r

def rim(V, F):
    """how much open edge there is: a hole torn into a panel shows here"""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, k = np.unique(e, axis=0, return_counts=True); u = u[k == 1]; return float(np.linalg.norm(V[u[:, 0]] - V[u[:, 1]], axis=1).sum())

def level(V, F, n, crumb=.008, tries=99):
    """n triangles or so; every part by itself, so that a panel of two triangles stays a panel"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    m = len(V); e = np.concatenate([F[:, :2], F[:, 1:]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), False); c = l[F[:, 0]]; o = np.argsort(c, kind='stable'); u, at, k = np.unique(c[o], return_index=True, return_counts=True); T = V[F]; lo, hi = T.min(1), T.max(1); big = float(np.ptp(V, 0).max()); G = []
    for a, q in zip(at, k):
        f = o[a:a + q]; s = float(np.linalg.norm(hi[f].max(0) - lo[f].min(0)))
        if s < crumb * big or (q <= 4 and s < .035 * big): continue          # crumbs
        G.append((f, q, s))
    if sum(g[1] for g in G) <= n: f = np.concatenate([g[0] for g in G]); return V, F[f]
    q = np.array([g[1] for g in G], float); s = np.array([g[2] for g in G]); keep = q <= 24
    if q[keep].sum() > .6 * n: keep = q <= 12
    w = np.where(keep, 0, np.sqrt(q) * s ** .75); rest = max(n - q[keep].sum(), .4 * n); g = np.where(keep, q, 0.); cap = np.where(keep, 0, q)
    for _ in range(12):          # shared out by size and by how finely it is made; nobody gets more than he has
        z = (~keep) & (g < cap)
        if not z.any(): break
        r = rest - g[~keep].sum()
        if r < 1: break
        g[z] = np.minimum(cap[z], g[z] + r * w[z] / w[z].sum())
    g = np.where(keep, q, np.maximum(g, np.minimum(q, 16))); VV, FF, h = [], [], 0
    for (f, q_, _), t in zip(G, g):
        i, j = np.unique(F[f], return_inverse=True); v, t_ = V[i], j.reshape(-1, 3)
        o_ = weld(Part(v, t_), 1e-5); r0 = rim(o_.V, o_.F); size = float(np.linalg.norm(np.ptp(v, 0)))
        for k_ in range(tries + 1):
            if t >= q_ - 1: break
            v2, t2 = fs.simplify(o_.V.astype(np.float32), o_.F.astype(np.int32), target_reduction=float(np.clip(1 - t / q_, 0, .9995)), agg=2)
            if len(t2) and (k_ == tries or rim(v2, t2) < 1.12 * r0 + .12 * size): v, t_ = np.asarray(v2, float), np.asarray(t2, np.int64); break
            t = t * 1.6 + 6
        VV.append(v); FF.append(t_ + h); h += len(v)
    return np.concatenate(VV), np.concatenate(FF)

def make(kind, e):
    src, ax, m, yaw, *_ = e; fx = FIX.get(src, {}); R, L = built(src) if isinstance(src, str) else load(src, kind); n = len(R); T = R['p'].reshape(n, 3, 3).astype(float); N = R['n'].reshape(n, 3, 3).astype(float); a = math.radians(yaw) - math.pi / 2; c, s = math.cos(a), math.sin(a); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); T = T @ Rz.T; N = N @ Rz.T
    ok = np.isfinite(T).all((1, 2)); R, T, N = R[ok], T[ok], N[ok]; q = T.reshape(-1, 3); lo, hi = q.min(0), q.max(0); size = hi - lo; k = m / size[{'d': 0, 'w': 1, 'h': 2}[ax]]; T = (T - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; size = size * k; big = float(size.max()); bulb = None
    if 'shade' in fx or any(v[0] == 'shade' for v in fx.get('mat', {}).values()):
        q = T.reshape(-1, 3); top = q[q[:, 2] > .93 * size[2]]; ctr = (top[:, :2].min(0) + top[:, :2].max(0)) / 2; cz = T[:, :, 2].mean(1) / size[2]; rr = np.hypot(*(T.mean(1)[:, :2] - ctr).T)
        if 'shade' in fx: zs, rs = fx['shade']; w = cz > zs; mx = rr[w].max(); h = w & (rr > rs * mx); R['code'][h] = C['shade']; (R['f'].__setitem__(h, fx['shadec']), R['ic'].__setitem__(h, -1)) if 'shadec' in fx else None; R['r'][h] = .9; R['io'][h] = -1; R['m'][h] = 0
        h = R['code'] == C['shade']; z0, z1 = np.percentile(T[h][:, :, 2], [2, 98]); bulb = [float(ctr[0]), float(ctr[1]), float(z0 + .52 * (z1 - z0)), float((z1 - z0) / 2), float(rr[h].max())]; br = min(.030, .24 * bulb[4]); P = [(sphere(br, 14, 10).move(*bulb[:3]), 'bulb', (1, .92, .75)), (lathe([(0, -br * 2.4), (br * .55, -br * 2.4), (br * .55, -br * .7), (0, -br * .7)], 12).move(*bulb[:3]), 'metal', BRASS)]; X = [extra(p, cd, cl, .4, 1. if cd == 'metal' else 0.) for p, cd, cl in P]; R = np.concatenate([R] + X); T = np.concatenate([T] + [x['p'].reshape(-1, 3, 3).astype(float) for x in X]); N = np.concatenate([N] + [x['n'].reshape(-1, 3, 3).astype(float) for x in X])
    for px, pw, z0, z1, oval, cd, cl, ro in fx.get('pane', ()):          # a pane of glass, a back: a flat sheet of its own
        y = np.linspace(-1, 1, 25); half = np.sqrt(np.clip(1 - y ** 2, 0, 1)) if oval else np.ones(25); zc, zh = (z0 + z1) / 2 * size[2], (z1 - z0) / 2 * size[2]; V = np.concatenate([np.c_[np.full(25, (px - .5) * size[0]), y * pw * size[1] / 2, zc + sg * half * zh] for sg in (-1, 1)]); i = np.arange(24); F = np.concatenate([np.c_[i, i + 25, i + 26], np.c_[i, i + 26, i + 1]]); X = extra(Part(V, F, 'x'), cd, cl, ro); R = np.concatenate([R, X]); T = np.concatenate([T, X['p'].reshape(-1, 3, 3).astype(float)]); N = np.concatenate([N, X['n'].reshape(-1, 3, 3).astype(float)])
    if 'lit' in fx:          # a chandelier: which of its shades or candles burn
        z0, z1, r0, bright, code = fx['lit']; m_ = T.mean(1); rr = np.hypot(m_[:, 0], m_[:, 1]) / (size[1] / 2); zz = m_[:, 2] / size[2]; uv_ = R['u'].reshape(-1, 3, 2).mean(1) % 1.0; q = np.zeros(len(T)); sat = np.zeros(len(T))
        for i in np.unique(R['ic']):
            if i < 0: continue
            w = R['ic'] == i; im = L[i]; c_ = im[np.clip((uv_[w, 1] * im.shape[0]).astype(int), 0, im.shape[0] - 1), np.clip((uv_[w, 0] * im.shape[1]).astype(int), 0, im.shape[1] - 1)].astype(float); q[w] = c_.max(1); sat[w] = (c_.max(1) - c_.min(1)) / np.maximum(c_.max(1), 1)
        h = (zz > z0) & (zz < z1) & (rr > r0) & (q > bright) & (sat < .38) if bright else R['code'] == C[code]; print(src, 'lit', int(h.sum()), 'of', len(h)); R['code'][h] = C[code]; R['r'][h] = .9; R['io'][h] = -1; R['m'][h] = 0; z_ = T[h][:, :, 2]; bulb = [0., 0., float(z_.mean()) if h.any() else float(size[2] * .4), 0., float(size[1] * .36)]
    if 'under' in fx:          # the black cloth stapled under a seat
        z = fx['under']; w = (np.abs(T[:, :, 2].mean(1) - z) < .06 * size[2] + .02); q = T[w].reshape(-1, 3) if w.sum() > 4 else T.reshape(-1, 3); x0, y0 = np.percentile(q[:, :2], 3, 0) + .025; x1, y1 = np.percentile(q[:, :2], 97, 0) - .025; g = np.linspace(0, 1, 9); U, V_ = np.meshgrid(g, g, indexing='ij'); sag = -.012 * np.sin(U * math.pi) * np.sin(V_ * math.pi); U, V_ = (U, V_) if not fx.get('round') else (.5 + (U - .5) * np.sqrt(1 - 2 * (V_ - .5) ** 2), .5 + (V_ - .5) * np.sqrt(1 - 2 * (U - .5) ** 2)); V = np.stack([x0 + (x1 - x0) * U, y0 + (y1 - y0) * V_, z + sag], -1).reshape(-1, 3); i = np.arange(81).reshape(9, 9); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 3)]); X = extra(Part(V, F, 'x'), 'under', (.030, .029, .028), .95); R = np.concatenate([R, X]); T = np.concatenate([T, X['p'].reshape(-1, 3, 3).astype(float)]); N = np.concatenate([N, X['n'].reshape(-1, 3, 3).astype(float)])
    S = SIZE[kind]; want = MORE.get(src, max(TRIS[kind], min(n, 6000)) if not isinstance(src, str) and CAND[src]['kind'] == 'ph' else TRIS[kind])
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        d = pathlib.Path(d); T.astype('<f4').tofile(d / 't'); subprocess.run([str(W / 'bake/orient'), str(d / 't'), str(d / 'o'), '14', str(big), '2'], check=True); r = np.fromfile(d / 'o', np.dtype([('s', '<i4'), ('f', '<i4'), ('a', '<f4'), ('b', '<f4')])); fl = (r['f'] > 0) ^ (r['b'] > 4 * r['a'] + big * .004); T[fl] = T[fl][:, ::-1]; N[fl] = N[fl][:, ::-1]; U = R['u'].reshape(-1, 3, 2).copy(); U[fl] = U[fl][:, ::-1]; seen = np.maximum(r['a'], r['b']) > big * .004; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = np.einsum('ni,ni->n', fn, N.sum(1)) < 0; N[bad] *= -1
        T, N, U, R = (x[seen] for x in (T, N, U, R)) if seen.sum() > 40 else (T, N, U, R); w = weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)), big * 3e-4); V, F = level(w.V, w.F, want, fx.get('crumb', .008)); p = weld(Part(V, F), 1e-6); p = smooth(p, 40); ar = np.linalg.norm(face_normals(p.V, p.F), axis=1).sum() / 2; tpu = np.sqrt(S * S * .66 / max(ar, 1e-9)); done = False
        for _ in range(18):
            at = xatlas.Atlas(); at.add_mesh(p.V.astype(np.float32), p.F.astype(np.uint32), p.N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 2; co.max_cost = 3.0; po = xatlas.PackOptions(); po.texels_per_unit = float(tpu); po.padding = 3; po.create_image = False; at.generate(chart_options=co, pack_options=po)
            if at.width <= S and at.height <= S: done = True; break
            tpu *= .95 * min(1, S / max(at.width, at.height)) ** .5
        vm, ix, uv = at[0]; uv = np.clip(uv * [at.width / S, at.height / S], 0, 1); V, Nv, F = p.V[vm], p.N[vm], ix.astype(np.int64).reshape(-1, 3)
        R['p'] = T.reshape(-1, 9); R['n'] = N.reshape(-1, 9); R['u'] = U.reshape(-1, 6)
        with open(d / 'in', 'wb') as f:
            f.write(struct.pack('<5I', len(R), S, len(F), len(L), 176)); [(f.write(struct.pack('<2I', q.shape[1], q.shape[0])), f.write(np.ascontiguousarray(q).tobytes())) for q in L]; f.write(R.tobytes()); f.write(np.c_[V[F].reshape(-1, 9), Nv[F].reshape(-1, 9), uv[F].reshape(-1, 6)].astype('<f4').tobytes())
        subprocess.run([str(W / 'bake/finebake'), str(d / 'in'), str(d / 'out')], check=True); o = np.fromfile(d / 'out', np.uint8); A, B, M = o[:S * S * 4].reshape(S, S, 4), o[S * S * 4:S * S * 8].reshape(S, S, 4), o[S * S * 8:].reshape(S, S)
    A, B = A.copy(), B.copy()
    if fx.get('glassy'): w = (A[:, :, 3] < 45) & (np.minimum(B[:, :, 0], 255 - B[:, :, 0]) < 12) & np.isin(B[:, :, 3], (4, 5)); B[w, 3] = C['mirror']
    if kind == 'mirror': w = B[:, :, 3] == C['mirror']; B[w, :3] = (0, 128, 128); A[w, 3] = 0; A[~w, 3] = np.maximum(A[~w, 3], 120)          # the edge of the glass is read from the smooth picture of the roughness
    if 'dye' in fx:          # another cloth on the same frame
        q = (A[:, :, :3] / 255.) ** 2.2; w = (q[:, :, 2] > 1.12 * q[:, :, 1]) if fx.get('dyed', 'violet') == 'violet' else np.isin(B[:, :, 3], (C['cloth'], C['leather'])); l = q @ (.2126, .7152, .0722); q[w] = (l[w] / max(np.percentile(l[w], 75), 1e-4))[:, None] * np.array(fx['dye']); A[:, :, :3] = np.clip(np.clip(q, 0, 1) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8)
    from scipy.ndimage import distance_transform_edt; ii = distance_transform_edt(M == 0, return_distances=False, return_indices=True); A, B = A[ii[0], ii[1]], B[ii[0], ii[1]]          # no gaps for the smaller pictures to pick up
    # shares of it that lie beyond a millimetre in the bake are welded; what it weighs and where it may be hung from
    meta = dict(src=src if isinstance(src, str) else CAND[src]['id'], kind=kind, bulb=bulb, **({} if isinstance(src, str) else dict(name=CAND[src]['name'], lic=CAND[src]['lic']))); np.savez(OUT / f'{src}.npz', V=V.astype('f4'), N=Nv.astype('f4'), U=uv.astype('f4'), F=F.astype('i4'), A=A, B=B, M=M, size=size, meta=json.dumps(meta)); return len(F), S, round(float(M.mean()), 2)

def job(a):
    try: r = make(*a); print(a[0], a[1][0], r, flush=True); return 1
    except Exception as x: print('FAILED', a[0], a[1][0], type(x).__name__, str(x)[:200], flush=True); traceback.print_exc(); return 0
if __name__ == '__main__':
    import multiprocessing as mp
    OUT.mkdir(parents=True, exist_ok=True); want = sys.argv[1:]; J = [(k, e) for k, E in K.KINDS.items() for e in E if (str(e[0]) in want if want else not (OUT / f'{e[0]}.npz').exists())]
    with mp.get_context('fork').Pool(2, maxtasksperchild=12) as p: r = list(p.imap_unordered(job, J, chunksize=1))
    print('made', sum(r), 'of', len(r))
