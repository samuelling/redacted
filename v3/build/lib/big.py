"""The large things in the files, from freely licensed models (who made them: data/wing/credits.json): cleaned of what nobody can see, thinned, painted
plain and set to their real size. Every one stands on z = 0 with its nose towards +y."""
import json, os, pathlib, hashlib, re
import numpy as np
from .mesh import Part, smooth, weld, sliced, subdivide
WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); DIR = WORK / 'big'; USED = {}


def raw(k):
    """-> triangles (n,3,3), material index, colour, material names, node index, node names; z up."""
    f = DIR / 'npz' / f'{k}.npz'; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        import trimesh
        s = trimesh.load(DIR / f'{k}.glb', force='scene', process=False); T, M, C, N, names, nodes = [], [], [], [], [], []
        for nm in s.graph.nodes_geometry:
            A, g = s.graph[nm]; g = s.geometry[g]
            if not hasattr(g, 'faces') or not len(g.faces): continue
            V = trimesh.transform_points(g.vertices, A); V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]; F = g.faces if np.linalg.det(A[:3, :3]) > 0 else g.faces[:, ::-1]; t = V[F].astype(np.float32)
            m = getattr(g.visual, 'material', None); c = getattr(m, 'baseColorFactor', None); c = (np.array([200, 200, 200] if c is None else c[:3], float) / 255); c = np.repeat(c[None], len(t), 0); im = getattr(m, 'baseColorTexture', None); uv = getattr(g.visual, 'uv', None)
            if im is not None and uv is not None: a = np.asarray(im.convert('RGB'), np.float32) / 255; q = uv[F].mean(1) % 1; c = c * a[np.clip(((1 - q[:, 1]) * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip((q[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)]
            n = str(getattr(m, 'name', None) or '?'); n in names or names.append(n); nodes.append(str(nm)); T.append(t); M.append(np.full(len(t), names.index(n))); C.append(c); N.append(np.full(len(t), len(nodes) - 1))
        np.savez(f, T=np.concatenate(T), M=np.concatenate(M), C=np.concatenate(C).astype(np.float32), N=np.concatenate(N), names=json.dumps(names), nodes=json.dumps(nodes))
    z = np.load(f); return z['T'].astype(np.float64), z['M'], z['C'], json.loads(str(z['names'])), z['N'], json.loads(str(z['nodes']))


def thin(T, mi, target, eps=5e-4):
    """Fewer triangles, all materials together so that nothing gapes. -> V, F, material index"""
    import bpy
    p = Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)); k = np.round(p.V / eps).astype(np.int64); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); V = p.V[f]; F = inv.reshape(-1)[p.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); F, mi = F[ok], mi[ok]
    _, first = np.unique(np.sort(F, 1), axis=0, return_index=True); F, mi = F[first], mi[first]
    if len(F) <= target: return V, F, mi
    me = bpy.data.meshes.new('t'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32)); [me.materials.append(bpy.data.materials.new(str(i))) for i in range(int(mi.max()) + 1)]; me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update()
    ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(F); m.use_collapse_triangulate = True; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = ev.to_mesh(); q.calc_loop_triangles(); n = len(q.loop_triangles); a = np.empty(n * 3, np.int32); q.loop_triangles.foreach_get('vertices', a); b = np.empty(n, np.int32); q.loop_triangles.foreach_get('material_index', b); c = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', c)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return c.reshape(-1, 3).astype(np.float64), a.reshape(-1, 3), b


def split_at(T, attrs, ax, v):
    """Cut every triangle that crosses the plane ax = v in three; what belongs to a triangle goes with its pieces."""
    d = T[:, :, ax] - v; s = d > 0; c = s.sum(1); k = (c == 1) | (c == 2)
    if not k.any(): return T, attrs
    t, d, s, c = T[k], d[k], s[k], c[k]; one = np.where(c == 1, s.argmax(1), (~s).argmax(1)); i = np.arange(len(t)); a, b, e = t[i, one], t[i, (one + 1) % 3], t[i, (one + 2) % 3]; da, db, de = d[i, one], d[i, (one + 1) % 3], d[i, (one + 2) % 3]; p = a + (b - a) * (da / (da - db))[:, None]; q = a + (e - a) * (da / (da - de))[:, None]
    return np.concatenate([T[~k], np.stack([a, p, q], 1), np.stack([p, b, e], 1), np.stack([p, e, q], 1)]), [np.concatenate([x[~k], x[k], x[k], x[k]]) for x in attrs]


def model(k, paint, scale, turn=0, target=20000, ang=34, reach=30.0, shut=.012, cell=.9, axes=None, fix=None, rays=40, both=(), cuts=(), light=()):
    """paint: [(pattern for the material's name, my material or None to leave it out)], or a function of (T, names of each triangle, colour, node of each) giving my material for each triangle."""
    src = json.dumps([k, scale, turn, target, ang, reach, shut, cell, rays, axes is not None, list(both), list(cuts), list(light)]) + (json.dumps(paint) if isinstance(paint, list) else ''.join(map(str, paint.__code__.co_code)) + str(paint.__code__.co_consts)) + ('' if fix is None else str(fix.__code__.co_code) + str(fix.__code__.co_consts)); tag = hashlib.sha1(src.encode()).hexdigest()[:16]; f = DIR / 'done' / f'{k}_{tag}.npz'; f.parent.mkdir(exist_ok=True); USED[k] = 1
    if not f.exists():
        from .drawn import orient
        T, M, C, names, N, nodes = raw(k)
        if axes is not None: T = T @ np.array(axes, float).T
        a = np.radians(turn); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); T = T @ R.T * scale
        for ax, v in cuts: T, (M, C, N) = split_at(T, [M, C, N], ax, v)
        if callable(paint): mats = paint(T, np.array(names, object)[M], C, np.array(nodes, object)[N])
        else:
            tab = []
            for n in names: r = next((r for r in paint if re.search(r[0], n)), None); tab.append('' if r is None or r[1] is None else r[1])
            mats = np.array(tab, object)[M]
        keep = np.array([bool(m) for m in mats]); T, mats = T[keep], mats[keep]
        if fix is not None: T, mats = fix(T, mats)
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); T = T - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]
        (t, op, _), = orient([T], reach=reach, rays=rays); g = op > shut; T, mats = t[g], mats[g]; 
        for m_, share in light:          # tyres and the like come far too fine
            w = mats == m_
            if w.sum() > 400: a_, b_, _ = thin(T[w], np.zeros(int(w.sum()), int), max(400, int(w.sum() * share))); T = np.concatenate([T[~w], a_[b_]]); mats = np.r_[mats[~w], np.full(len(b_), m_, object)]
        L = sorted(set(mats)); mi = np.array([L.index(m) for m in mats]); V, F, mi = thin(T, mi, target)
        np.savez(f, V=V.astype(np.float32), F=F.astype(np.int32), M=mi, L=json.dumps(L)); print(f'  {k}: {len(keep)} -> {int(g.sum())} seen -> {len(F)}', flush=True)
    z = np.load(f); V, F, mi, L = z['V'].astype(np.float64), z['F'], z['M'], json.loads(str(z['L'])); out = []
    for i, m in enumerate(L):
        s = mi == i
        if not s.any(): continue
        u, inv = np.unique(F[s], return_inverse=True); p = Part(V[u], inv.reshape(-1, 3), m, bake='vtx')
        if cell: p = subdivide(p, cell) if cell > 0 else sliced(p, -cell)
        p = smooth(p, 62 if m == 'rubber' else ang); p.bake = 'vtx'; out.append(p)
    return out


def credits(path):
    """Who made them."""
    I = json.load(open(DIR / 'index.json')); json.dump({I[k]['uid']: dict(name=I[k]['name'], user=I[k]['user'], lic=I[k]['lic'], url='https://sketchfab.com/3d-models/' + I[k]['uid']) for k in USED}, open(path, 'w'), ensure_ascii=False)


# ---- one by one
def slab(T, tag, y0, y1):
    """Cut T at y0 and y1, drop what is between, and move what is behind (y < y0) forward by the gap. tag goes along."""
    from .mesh import slice_axis
    out, tags = [], []
    for t in np.unique(tag):
        S = T[tag == t]
        for v in (y0, y1): S = S.copy(); S[:, :, 1] -= v; S = slice_axis(S, 1, np.abs(S[:, :, 1]).max() * 4 + 1); S = S.copy(); S[:, :, 1] += v
        c = S[:, :, 1].mean(1); S = S[(c < y0) | (c > y1)]; c = S[:, :, 1].mean(1); S[c < y0, :, 1] += y1 - y0; out.append(S); tags += [t] * len(S)
    return np.concatenate(out), np.array(tags, object)

def boeing(target=44000): P = _boeing(target); return struck(P, -7.3, 3.86, 2.6, .36, x=9.0, n=(16, 3))
def _boeing(target=44000):
    """The 727-31. The model is the longer 727-227: the two ten-foot lengths that made it one are taken out again, and with them its engines, its lettering and its colours."""
    U = .016548          # metres to one unit of the model; its lettering is let into the skin and goes silver with it
    def paint(T, m, C, N):
        out = np.empty(len(T), object); out[:] = 'skin'
        for pat, my in (('^01_-_body', 'wing_grey'), ('^10_', 'rubber'), ('^Material_0', 'hub'), ('^reflection', 'rubber'), ('^13_', 'winlit'), ('cockpitglas', 'pane'), ('^20_', 'hollow'), ('^Global', 'wing_grey'), ('^Material_2', 'hollow'), ('^01_- ?$', '')): out[np.array([bool(re.search(pat, n)) for n in m])] = my
        return out
    def fix(T, mats):
        c = T.mean(1) / U; x, y, z = -c[:, 0], c[:, 1], c[:, 2]; wing = (np.abs(x) > 113) | (z < -20) & (y > -1830) & (y < -700); tag = np.array([m + ('|w' if w else '') for m, w in zip(mats, wing)], object); w = np.array([t.endswith('|w') for t in tag]); a = 184.32 * U; A, ta = slab(T[~w], tag[~w], -1742 * U, -1742 * U + a); B, tb = T[w].copy(), tag[w]; Y = B[:, :, 1].mean(1); far = Y < -1830 * U; B[far, :, 1] += a; T = np.concatenate([A, B]); tag = np.r_[ta, tb]; T, tag = slab(T, tag, -940 * U + a * 0, -940 * U + a); return T, np.array([t.split('|')[0] for t in tag], object)
    return model('21aeac1edf3f', paint, U, 90, target, ang=30, fix=fix, cell=1.6)

def gulfstream(body='jet_blue', wing='jet_white', length=29.4, target=16000, pane='pane', engines=True, cabin='pane'):
    P = _gulfstream(body, wing, length, target, pane, engines); k = length / 29.4; W = [q for i in range(7) for s in (-1, 1) for q in decal(P, 'chrome', (s * 5 * k, (.95 + 1.24 * i) * k, 3.12 * k), (-s, 0, 0), .74 * k, .56 * k, oval=True, lift=.004) + decal(P, cabin, (s * 5 * k, (.95 + 1.24 * i) * k, 3.12 * k), (-s, 0, 0), .64 * k, .46 * k, oval=True, lift=.012)]
    return struck(P, -3.7 * k if engines else -6.2 * k, 3.36 * k, 1.9 * k, .32 * k, x=6 * k) + W
def _gulfstream(body='jet_blue', wing='jet_white', length=29.4, target=16000, pane='pane', engines=True):
    def paint(T, m, C, N):
        q = np.abs(T.mean(1)); z = T.mean(1)[:, 2]; k = length / 5.92; out = np.empty(len(T), object); out[:] = body
        for pat, my in (('^Material.002', 'rubber'), ('^Material.003', 'hub'), ('uak.001', 'hub'), ('^motor$', body if engines else ''), ('motor-metal', 'chrome' if engines else ''), ('^material_2', pane), ('^Material.001$', 'hollow' if engines else ''), ('^kantuc', wing)): out[np.array([bool(re.search(pat, n)) for n in m])] = my
        out[(m == 'material') & (q[:, 0] > .60 * k) & (z < .25 * k)] = wing; return out
    return model('98100f320d56', lambda T, m, C, N, _=(body, wing, length, pane, engines): paint(T, m, C, N), length / 5.92, 180, target, ang=38, cell=1.7, rays=60, cuts=[(0, -.60 * length / 5.92), (0, .60 * length / 5.92)], light=[('rubber', .05)])

def bell(body='heli_black', stripe='heli_gold', length=12.7, target=15000):
    P = [('col_master', body), ('top_design', body), ('rotor_white', 'rotor'), ('rotor_black', 'rotor'), ('landing_part', 'hub'), ('handle', 'hub'), ('border', stripe), ('glass', 'pane'), ('bottom_design', stripe), ('inside_design', 'hollow')]
    k = length / 12.7; return struck(model('f62a1cee604c', P, length / 21.6, 180, target, ang=36, cell=1.4), -3.2 * k, 1.665 * k, 1.1 * k, .15 * k, x=3.0, plate='jet_white' if 'black' in body else None)

def catamaran(): return struck(model('5706f57b01d9', [('Metal', 'hub'), ('White__RAR', 'hull_white'), ('white', 'hull_white'), ('Grey', 'deck_grey'), ('Dash', 'plastic_black'), ('Orange', 'boat_blue'), ('Black', 'vinyl_black'), ('stickers', 'hull_white'), ('black', 'plastic_black')], 12.2 / 9.47, 0, 15000, ang=36, cell=1.4), 4.3, 1.95, 1.7, .30, x=5.0, n=(8, 2))

def zodiac(length=5.5): return struck(model('a10b7997f151', [('NEUTRE', 'hull_grey'), ('noir_mat', 'rubber'), ('gris_fonc', 'plastic_black'), ('Verre_tr', 'pane'), ('Zodiac_Gris$', 'deck_grey'), ('couleur', 'hull_grey'), ('Beige', 'brass'), ('Blanc', 'hull_white'), ('Noir', 'plastic_black'), ('.', 'deck_grey')], length / 413.4, 0, 14000, ang=40, cell=0), 1.05, .585, .85, .095, x=3.0, n=(10, 2))

def jetski(body='ski_silver', trim='ski_orange', target=9000):
    def paint(T, m, C, N, _=(body, trim)):
        q = T.mean(1); out = np.empty(len(T), object); out[:] = _[0]; lum = C.mean(1); out[lum < .16] = 'plastic_black'; out[(C[:, 0] > 1.5 * C[:, 2]) & (C[:, 0] > .3)] = _[1]; out[m == 'Mirror'] = 'chrome'; out[m == 'Glass'] = 'pane'; return out
    return model('d7b3e903d7dc', paint, 3.36 / .494, 0, target, ang=42, cell=0, axes=[[1, 0, 0], [0, 0, -1], [0, 1, 0]])

def onto(P, X, d):
    """Where lines through the points X along d first meet the skin of P (nan: nowhere)."""
    T = np.concatenate([p.V[p.F] for p in P]); d = np.asarray(d, float) / np.linalg.norm(d); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); g = np.abs(a) > 1e-12; T, e1, e2, h, a = T[g], e1[g], e2[g], h[g], a[g]; out = np.full((len(X), 3), np.nan)
    for i, x in enumerate(np.asarray(X, float)):
        s = x - T[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = q @ d / a; t = (e2 * q).sum(1) / a; k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
        if k.any(): out[i] = x + d * t[k].min()
    return out
def decal(P, mat, c, d, w, h, n=(12, 3), oval=False, lift=.006, tilt=0.0):
    """A bar (or an oval) w by h laid on the skin of P as seen from c along d; it follows the skin."""
    from .mesh import grid, smooth
    d = np.asarray(d, float) / np.linalg.norm(d); r = np.cross(d, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, d); ct, st = np.cos(tilt), np.sin(tilt); r, u = r * ct + u * st, u * ct - r * st
    if oval:
        m, k = 20, 3; a = np.arange(m) * 2 * np.pi / m; X = [np.zeros(2)] + [np.array([np.cos(b) * j / k * w / 2, np.sin(b) * j / k * h / 2]) for j in range(1, k + 1) for b in a]; F = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [f for j in range(k - 1) for i in range(m) for f in ((1 + j * m + i, 1 + (j + 1) * m + i, 1 + (j + 1) * m + (i + 1) % m), (1 + j * m + i, 1 + (j + 1) * m + (i + 1) % m, 1 + j * m + (i + 1) % m))]
    else:
        nu, nv = n; X = [np.array([(i / nu - .5) * w, (j / nv - .5) * h]) for j in range(nv + 1) for i in range(nu + 1)]; o = lambda i, j: j * (nu + 1) + i; F = [f for j in range(nv) for i in range(nu) for f in ((o(i, j), o(i + 1, j), o(i + 1, j + 1)), (o(i, j), o(i + 1, j + 1), o(i, j + 1)))]
    X = np.array(X); H = onto(P, np.asarray(c, float) + X[:, :1] * r + X[:, 1:] * u, d); F = np.array(F); F = F[~np.isnan(H[F]).any((1, 2))]
    if not len(F): return []
    k, inv = np.unique(F, return_inverse=True); V = H[k] - d * lift; F = inv.reshape(-1, 3); g = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]).sum(0) @ d; p = smooth(Part(V, F if g < 0 else F[:, ::-1], mat, bake='vtx'), 60); p.bake = 'vtx'; return [p]
def struck(P, y, z, w, h, x=6.0, plate=None, n=(12, 3), sides=(-1, 1), **k):
    """The name on both flanks, struck out."""
    out = []
    for s in sides: out += (decal(P, plate, (s * x, y, z), (-s, 0, 0), w + .16, h + .12, n, lift=.005, **k) if plate else []) + decal(P, 'strike', (s * x, y, z), (-s, 0, 0), w, h, n, lift=.010, **k)
    return P + out


def plain(P, drop=(), black=(), thin_=0):
    """No makers' marks: what lies wholly inside a box of drop is left off, and what lies wholly inside one of black (the number plates) is blacked out."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    out, D, B, k = [], np.array(drop, float).reshape(-1, 6), np.array(black, float).reshape(-1, 6), []
    for p in P:
        T = p.V[p.F]; _, inv = np.unique(np.round(T.reshape(-1, 3) / 2e-4).astype(np.int64), axis=0, return_inverse=True); F = inv.reshape(-1, 3); n = F.max() + 1; _, l = connected_components(coo_matrix((np.ones(2 * len(F)), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), False); l = l[F[:, 0]]; m = l.max() + 1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9)
        for j in range(3): np.minimum.at(lo, l, T[:, j]); np.maximum.at(hi, l, T[:, j])
        inn = lambda X: np.array([((lo >= b[:3]) & (hi <= b[3:])).all(1) for b in X]).any(0) if len(X) else np.zeros(m, bool); d, b = inn(D), inn(B)
        if thin_: e = hi - lo; d |= (e.min(1) < .006) & (e.max(1) < .45) & (np.abs(lo[:, 0]) > thin_)
        k.append(int(d[l].sum()))
        for g, mat in ((~d & ~b, p.mat), (b & ~d, 'plastic_black')):
            g = g[l]
            if g.any(): q = p.copy(); q.F = p.F[g]; q.mat = mat; out.append(q)
    return out
def suburban(body='car_black', target=20000): return plain(model('c726e49708ed', [('^inside', None), ('gloss_n_metal', 'chrome'), ('standardSurface', body), ('transparent', 'pane'), ('light_rough', 'lamp_off'), ('Default', 'lamp_off'), ('roughness', 'rubber')], 5.65 / 17.6, 180, target, ang=34, cell=1.3, light=[('rubber', .14), ('chrome', .35)]), [(-1.03, .80, .80, -.93, 1.26, .89), (.93, .80, .80, 1.03, 1.26, .89), (.34, -2.76, .80, .80, -2.62, .89), (-.16, -2.78, 1.0, .16, -2.69, 1.14), (-.12, 2.72, .86, .12, 2.78, .97)])
def escalade(body='car_black', target=20000):
    def paint(T, m, C, N, _=(body,)):
        q = T.mean(1); out = np.empty(len(T), object); out[:] = _[0]
        for pat, my in (('wheelwhldark', 'rubber'), ('wheelchrome', 'chrome'), ('galvano', 'chrome'), ('TextureMaps', _[0]), ('wheelcombine', 'rubber'), ('^Mesheslights', 'lamp_off'), ('caliper', 'hub'), ('Windows', 'pane'), ('^B1Mtl', 'chrome'), ('rotor', 'hub'), ('bGlass', 'pane'), ('bClearGlass', 'lamp_red'), ('part1Mtl|^Al1|Screen|Hvac|wood|defrost|^Tb1|yellow|grey21|blue11|^Rv1|^Hbl', '')): out[np.array([bool(re.search(pat, n)) for n in m])] = my
        return out
    return plain(model('521eebe4fd85', paint, 5.36 / 21.2, 0, target, ang=34, cell=1.3, light=[('rubber', .14), ('chrome', .35)]), [(-.16, 2.60, 1.04, .17, 2.67, 1.18), (-.16, -2.60, 1.33, .17, -2.53, 1.46)], [(-.2, 2.55, .6, .2, 2.72, .82), (-.2, -2.58, 1.08, .2, -2.46, 1.255)])
def hummer(body='car_black', target=15000):
    def paint(T, m, C, N, _=(body,)): return np.where(m == 'blinn1', 'rubber', _[0]).astype(object)
    return model('547391182141', paint, 4.95 / 8.07, 180, target, ang=36, cell=1.3, light=[('rubber', .14), ('chrome', .35)])
def mercedes(body='car_black', target=20000): return plain(model('8095e37cc664', [('Tires', 'rubber'), ('Mettalic', 'chrome'), ('half_glossy', 'plastic_black'), ('Carpaint', body), ('grey', 'hub'), ('metalic', 'chrome'), ('Glossy_black|Material.006|Material.011|BLUE', 'pane'), ('Headlight_glass', 'pane'), ('red_light', 'lamp_red'), ('Light|white|Headlight|Material', 'lamp_off')], 5.16 / 954, 180, target, ang=36, cell=1.3, light=[('rubber', .14), ('chrome', .35)]), [(-.06, 2.33, .78, .06, 2.45, .94), (-.262, 2.53, .33, .262, 2.60, .50), (-.245, -2.52, .74, .245, -2.42, .90)], [(-.30, 2.5, .33, .30, 2.62, .52), (-.30, -2.55, .72, .30, -2.40, .92)])
def ram(body='jet_white', target=16000): return struck(plain(model('6cd63c21d1bc', [('7490932d', 'plastic_black'), ('^1___Default$', body), ('^2___', 'plastic_black'), ('^6___', 'plastic_black'), ('e3964', 'plastic_black'), ('tire', 'rubber'), ('1___Default[012]', 'chrome'), ('5___', 'pane'), ('9___', 'lamp_off'), ('8___', 'plastic_black')], 6.2 / 6.28, 180, target, ang=52, cell=1.3, light=[('rubber', .14), ('chrome', .35)]), [(-.09, 3.0, .82, .09, 3.07, 1.0), (-.10, -3.05, 1.02, .10, -2.96, 1.22), (-.78, -3.03, 1.0, -.60, -2.95, 1.09), (.52, -3.03, 1.0, .78, -2.95, 1.09), (-1.03, 1.30, .90, -.97, 1.74, 1.06), (.97, 1.30, .88, 1.03, 1.74, 1.06)], [(-.2, -3.02, .60, .2, -2.92, .78), (-.25, 2.95, .3, .25, 3.12, .62)]), .34, 1.02, .62, .11, x=3.0, n=(6, 2))
def ambulance(target=24000):
    def paint(T, m, C, N):
        out = np.empty(len(T), object); out[:] = 'jet_white'
        for pat, my in (('0137_Black|Charcoal|Color_006|Carpet_Pl|Dark_Trim|Med_Gray', 'plastic_black'), ('Corrug|Alumin|LightGray|Color_M03|Material3|material_4', 'chrome'), ('Color_H|Glass', 'pane'), ('Color_A0|Color_A11', 'lamp_red'), ('DarkOrange|Color_D01|Color_E05', 'lamp_amber'), ('0020_Red|Color_008|I05', 'jet_white'), ('F350', 'jet_white')): out[np.array([bool(re.search(pat, n)) for n in m])] = my
        return out
    return struck(plain(model('5200983a287d', paint, .001, 180, target, ang=44, cell=1.3, light=[('plastic_black', .4)]), [(-.12, 3.0, .81, .18, 3.14, .95)]), -1.95, 1.60, 1.7, .36, x=4.0, n=(4, 1))
def excavator(target=20000): return model('84cd8adb9d10', [('GREY_METAL', 'steel_worn'), ('DARK_GRAY', 'track'), ('HEAVY', 'cat_yellow'), ('BLACK_M', 'plastic_black'), ('CHROME', 'chrome'), ('WHITE', 'counterweight'), ('BLACK_B', 'plastic_black'), ('GLASS', 'pane')], 1.0, -90, target, ang=32, cell=1.2)
def roller(target=14000): return model('4bdcd84ae686', [('WHEIGHT_1', 'cat_yellow'), ('BLACK', 'plastic_black'), ('GREY', 'rust_drum'), ('WHEIGHT_2', 'plastic_black'), ('WHITE', 'cat_yellow')], .5, 90, target, ang=32, cell=1.2)
def dumptruck(target=20000): return model('d0d98e4904a1', [('catBlack', 'rubber'), ('headLightOrange', 'lamp_amber'), ('bumperGray', 'chrome'), ('hoodGray', 'plastic_black'), ('headLightWhite', 'lamp_off'), ('yellow', 'jet_white'), ('Root', 'plastic_black'), ('green', 'jet_white')], 8.6 / 17.7, 180, target, ang=30, cell=1.2, light=[('rubber', .2), ('lamp_amber', .2), ('lamp_off', .2)])
def lift(target=16000): return plain(model('468f38344798', [('R240', 'jlg_orange'), ('R40_', 'plastic_black'), ('R253', 'jlg_cream'), ('R189', 'steel_worn'), ('R255_G255', 'hull_white'), ('R127', 'hub'), ('R255_G0', 'lamp_red')], .0254, 0, target, ang=32, cell=1.2), [(-.2, -1.95, 2.60, .2, -1.91, 2.82)], thin_=.99)
def tractor(target=22000): return model('bbd739a130c5', [('Yellow', 'deere_yellow'), ('lambert2', 'deere_green'), ('tire.*lambert3|lambert3', 'rubber'), ('lambert1', 'plastic_black'), ('.', 'pane')], 5.2 / 633, 180, target, ang=34, cell=1.2, light=[('rubber', .5), ('deere_yellow', .35)])
def loader(target=22000):
    def paint(T, m, C, N):
        out = np.empty(len(T), object); out[:] = 'cat_yellow'
        for pat, my in (('V11', 'rubber'), ('V12', 'cat_yellow'), ('V03', 'chrome'), ('V01', 'steel_worn'), ('V0[5678]', 'plastic_black'), ('Surface22', 'lamp_off'), ('Surface30', 'pane'), ('Surface31', 'chrome')): out[np.array([bool(re.search(pat, n)) for n in m])] = my
        return out
    return model('8174dd5b2e7e', paint, 7.3 / 8590, 180, target, ang=34, cell=1.2, light=[('rubber', .25)])
def backhoe(target=24000):
    def paint(T, m, C, N):
        r, g, b = C.T; lum = C.mean(1); out = np.empty(len(T), object); out[:] = 'plastic_black'; out[(r > .28) & (r > 1.6 * b)] = 'cat_yellow'; out[(lum > .30) & (np.ptp(C, axis=1) < .12)] = 'steel_worn'; return out
    return model('013f3949421f', paint, 1.0, 180, target, ang=34, cell=1.2)
def genset(): return model('dbf699af8228', [('.', 'jet_white')], 1.0, 0, 7000, ang=34, cell=1.0)
def crane(target=36000): return model('b16c362c81bc', [('Gray', 'crane_red'), ('_0', 'crane_red'), ('Silver', 'steel_worn'), ('Black', 'rubber'), ('Aqua', 'pane'), ('Red', 'lamp_red')], .001, 90, target, ang=32, cell=1.4)
def grand(): return model('08fab39eb0b3', [('tuningPin|string|Yamaha', None), ('pianoCover', 'piano_black'), ('Yellow', 'gold_dull'), ('weel', 'brass'), ('blackDot', 'plastic_black'), ('keyboard', 'ivory')], 1.5 / 5.44, 0, 5000, ang=34, cell=.6)
ALL = dict(gulf=gulfstream, bell=bell, cat=catamaran, zodiac=zodiac, ski=jetski, suburban=suburban, escalade=escalade, hummer=hummer, mercedes=mercedes, ram=ram, ambulance=ambulance, excavator=excavator, roller=roller, dump=dumptruck, lift=lift, tractor=tractor, loader=loader, backhoe=backhoe, genset=genset, crane=crane, grand=grand)
