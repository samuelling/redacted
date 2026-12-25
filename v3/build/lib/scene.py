"""A zone: gather its parts, props, lamps and people; light it with bake.cpp; write it out for the viewer.

    sc = Scene('state', density=22)
    sc.room('cross', (x0, y0, z0), (x1, y1, z1))
    sc.add(part, room='cross')                          architecture and furniture that is there once
    sc.kind('chair', [part, ...], lods=[...])           things there are many of
    sc.put('chair', M, tint=(1, 1, 1))
    sc.lamp((x, y, z), (r, g, b), r=.05)
    sc.walk([...]); sc.block(...)
    sc.finish()
"""
import gzip, hashlib, json, math, os, pathlib, struct, subprocess, sys, time
import cv2, numpy as np
from . import materials as MT
from .mesh import Part, join, smooth, unit, face_normals, mat4, rotm
from . import cast, under

ROOT = pathlib.Path(__file__).resolve().parents[2]; WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); BAKE = WORK / 'bake' / 'bake'
MT.means(ROOT / 'tex' / 'means.json')


def oct16(n):
    n = unit(np.asarray(n, float)); d = np.abs(n).sum(1, keepdims=True); p = n[:, :2] / np.where(d < 1e-9, 1, d); neg = n[:, 2] < 0; q = p.copy(); q[neg] = (1 - np.abs(p[neg][:, ::-1])) * np.where(p[neg] >= 0, 1, -1); return np.clip(np.round(q * 32767), -32767, 32767).astype('<i2')


def rgbm(e, scale):
    """Light as four bytes: colour over its brightest channel, and the root of that channel."""
    e = np.maximum(np.asarray(e, float), 0) / scale; m = np.clip(e.max(1), 1e-6, 1); a = np.ceil(np.sqrt(m) * 255); c = e / (a[:, None] / 255) ** 2; return np.c_[np.clip(np.round(np.sqrt(np.clip(c, 0, 1)) * 255), 0, 255), a].astype(np.uint8)


def quat(R):
    """Unit quaternions (x y z w) of (n,3,3) rotations."""
    m = R; t = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1); k = t.argmax(1); q = np.empty((len(m), 4)); a = lambda i, j: m[:, i, j]
    C = np.stack([np.stack([t[:, 0], a(1, 0) + a(0, 1), a(0, 2) + a(2, 0), a(2, 1) - a(1, 2)], 1), np.stack([a(1, 0) + a(0, 1), t[:, 1], a(2, 1) + a(1, 2), a(0, 2) - a(2, 0)], 1), np.stack([a(0, 2) + a(2, 0), a(2, 1) + a(1, 2), t[:, 2], a(1, 0) - a(0, 1)], 1), np.stack([a(2, 1) - a(1, 2), a(0, 2) - a(2, 0), a(1, 0) - a(0, 1), t[:, 3]], 1)], 1); q = C[np.arange(len(m)), k]; return unit(q)


class Blob:
    """All arrays of a zone in one file, sorted into byte planes so gzip can do its work."""
    def __init__(s): s.parts, s.dir, s.o = [], [], 0
    def put(s, a, delta=True):
        a = np.ascontiguousarray(a); n = a.shape[0]; w = 1 if a.ndim == 1 else a.shape[1]; t = a.dtype.str; b = a.reshape(n, w); isz = a.dtype.itemsize
        if delta and a.dtype.kind in 'iu' and n: u = b.astype('<u%d' % isz) if a.dtype.kind == 'u' else b.view('<u%d' % isz); d = u.copy(); d[1:] = u[1:] - u[:-1]; sg = d.view('<i%d' % isz); z = ((sg << 1) ^ (sg >> (isz * 8 - 1))).view('<u%d' % isz); raw = z
        else: raw = b; delta = False
        by = np.frombuffer(raw.tobytes(), np.uint8).reshape(n, w * isz).T.tobytes() if n else b''; i = len(s.dir); s.dir.append([s.o, n, w, t[1:], 1 if delta else 0]); s.parts.append(by); s.o += len(by); return i
    def write(s, path): raw = b''.join(s.parts); open(path, 'wb').write(gzip.compress(raw, 9, mtime=0)); return len(raw)


def write_sheets(tmp, out, W, H, sc=None, retouch=None):
    """The light as two pictures. Brightness (fourth root) goes in green and is kept exactly: squeezed the usual way, dark walls came out in coloured squares. Red and blue hold how far those colours lean from green. The second picture is the direction the light comes from."""
    E = np.fromfile(tmp / 'lm0.E.f32', '<f4').reshape(H, W, 3); D = np.fromfile(tmp / 'lm0.D.f32', '<f4').reshape(H, W, 3); E, D = retouch(E.copy(), D.copy()) if retouch else (E, D); sc = sc or float(max(np.percentile(E.max(2)[E.max(2) > 0], 99.9), 1e-3)); rng = np.random.default_rng(1); w = np.array([.2126, .7152, .0722], np.float32); lab = under.labels(np.fromfile(tmp / 'lm0.cov', np.uint8).reshape(H, W))
    def light(E, lab):
        T = np.maximum(E, 0) / sc; T = T / np.maximum(T.max(2, keepdims=True), 1); L = T @ w; C = T / np.maximum(L, 1e-7)[:, :, None]; C[L < 1e-6] = 1; C = under.plain(L, C, lab); C = np.sqrt(C / np.maximum(C.sum(2, keepdims=True), 1e-6)); lean = lambda c: np.clip((C[:, :, c] - C[:, :, 1]) * 127.5 + 128, 0, 255).astype(np.uint8)
        return cv2.merge([lean(2), np.clip(L ** .25 * 255 + rng.random(L.shape, np.float32), 0, 255).astype(np.uint8), lean(0)])
    way = lambda D: np.clip(D * 127.5 + 127.5 + rng.random(D.shape, np.float32), 0, 255).astype(np.uint8)[:, :, ::-1]; half = lambda a: cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for n, i, q in (('lm', light(E, lab), 101), ('lm_s', light(half(E), lab[:H // 2 * 2:2, :W // 2 * 2:2]), 101), ('lmd', way(D), 94), ('lmd_s', way(half(D)), 92)): cv2.imwrite(str(out / f'{n}.webp'), i, [cv2.IMWRITE_WEBP_QUALITY, q])
    return dict(w=W, h=H, scale=sc, g=4)

class Scene:
    def __init__(s, name, density=22, sky=None, exposure=1.0, air=None):
        s.name, s.density, s.exposure = name, density, exposure; s.parts, s.rooms, s.kinds, s.inst, s.lights, s.grids = [], [], {}, {}, [], []; s.sky = sky or ((0, 0, 0), (0, 0, 0), (0, 0, 0)); s.walks, s.blocks, s.figs, s.links, s.doors, s.glows, s.cues, s.extra, s.blockers = [], [], [], [], [], [], [], {}, []; s.air = air; s.out = ROOT / 'data' / name; s.ghosts = {}; s.expand = None; s.spawn = [0, 0, 0, 0]; s.t0 = time.time(); s.baker = BAKE

    # ---- what is in it
    def room(s, name, lo, hi, probe=None, exposure=None, **k): s.rooms.append(dict(name=name, lo=list(map(float, lo)), hi=list(map(float, hi)), probe=list(probe) if probe else [(a + b) / 2 for a, b in zip(lo[:2], hi[:2])] + [min(hi[2] - .5, lo[2] + 1.8)], **({'exposure': exposure} if exposure else {}), **k)); return len(s.rooms) - 1
    def rid(s, room): return room if isinstance(room, int) else next((i for i, r in enumerate(s.rooms) if r['name'] == room), 0)
    def add(s, part, room=0, bake=None, mat=None, scale=1.0, tag=None):
        for p in (part if isinstance(part, (list, tuple)) else [part]):
            if not len(p.F): continue
            if mat: p.mat = mat
            if bake: p.bake = bake
            if p.N is None: smooth(p)
            p.room = s.rid(room); p.lms = scale; p.tag = tag; s.parts.append(p)
        return part
    def kind(s, name, parts, lods=(), dist=(9, 26), bake=None, far=1e9, own=False, heap=None):
        """parts: finest model. lods: coarser ones, shown past dist[i] metres. own: bakes light per vertex per copy (few, large things)."""
        L = [[p if p.N is not None else smooth(p) for p in (l if isinstance(l, (list, tuple)) else [l])] for l in (parts, *lods)]; V = np.concatenate([p.V for p in L[0]]); c = (V.min(0) + V.max(0)) / 2; r = float(np.linalg.norm(V - c, axis=1).max()); s.kinds[name] = dict(lods=L, c=c, r=r, dist=list(dist)[:len(L) - 1], bake=bake, far=far, own=own, heap=heap); s.inst.setdefault(name, []); return name
    def put(s, kind, M, tint=(1, 1, 1), room=0, seed=None): s.inst[kind].append((np.asarray(M, float), tint, s.rid(room), seed if seed is not None else (len(s.inst[kind]) * 0.61803398875) % 1.0))
    def putmany(s, kind, Ms, tints=None, room=0):
        Ms = np.asarray(Ms, float); r = s.rid(room); [s.inst[kind].append((Ms[i], (1, 1, 1) if tints is None else tuple(tints[i]), r, (i * 0.61803398875) % 1.0)) for i in range(len(Ms))]
    def lamp(s, p, c, r=.04, range=60, glow=None, **k): s.lights.append(dict(type=0, p=p, c=c, r=r, range=range)); (glow is not None) and s.glow(p, c, glow, **k)
    def spot(s, p, d, c, a0, a1, r=.05, range=120, glow=None, **k): s.lights.append(dict(type=1, p=p, d=d, c=c, r=r, c0=math.cos(math.radians(a0)), c1=math.cos(math.radians(a1)), range=range)); (glow is not None) and s.glow(p, c, glow, d=d, a=a1, **k)
    def panel(s, p, u, v, c, range=60, **k): d = unit(np.cross(np.array(u, float), np.array(v, float))); s.lights.append(dict(type=2, p=p, u=u, v=v, d=d, c=c, r=0, range=range))
    def sun(s, d, c, soft=.01): s.extra['moon'] = [round(float(-x), 4) for x in unit(np.array(d, float))]; s.lights.append(dict(type=3, d=unit(np.array(d, float)), c=c, r=soft, range=1e9))
    def glow(s, p, c, size, **k): m = max(c); s.glows.append(dict(p=[round(float(x), 3) for x in p], c=[round(float(x) / m, 3) for x in c], s=size, **{a: (list(map(float, b)) if hasattr(b, '__len__') and not isinstance(b, str) else b) for a, b in k.items()}))
    def grid(s, lo, hi, step): n = [max(2, int(math.ceil((b - a) / step)) + 1) for a, b in zip(lo, hi)]; s.grids.append((lo, [(b - a) / (k - 1) for a, b, k in zip(lo, hi, n)], n)); return len(s.grids) - 1
    def fig(self, b, c, x, y, r=0.0, z=0.0, ghost=True, frame=0, **k):
        """One person: body, motion, place, heading (0 faces +y). ghost: they throw a shadow in the bake."""
        self.figs.append(dict(b=b, c=c, p=[round(float(x), 3), round(float(y), 3), round(float(z), 3)], r=round(float(r), 3), **k))
        if ghost:
            g = f'{b}/{c}/{frame}'
            if g not in self.ghosts: self.ghosts[g] = (cast.posed(b, c, frame), [])
            self.ghosts[g][1].append(mat4(rotm('z', r) * k.get('k', 1), (x, y, z)))
    def blocker(s, part): s.blockers.append(part)                       # throws a shadow, is not drawn by the zone (people)

    # ---- where you can walk
    def walk(s, poly, z=0.0, z1=None, axis=None): s.walks.append((np.asarray(poly, float), z, z1, axis))       # a floor; z may be a function of x and y; with z1 and axis ((x,y),(x,y)) a slope between two points
    def walkbox(s, x0, y0, x1, y1, z=0.0): s.walk([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z)
    def block(s, poly): s.blocks.append(np.asarray(poly, float))
    def blockbox(s, x0, y0, x1, y1): s.block([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def blockdisc(s, x, y, r, n=12): s.block([(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n)) for i in range(n)])
    solid = {'void', 'ceiling'}          # materials that stop nobody; None: only what is said by hand is closed
    soft = ()                             # kinds of thing that stop nobody
    free = ()                             # (x0, y0, x1, y1): ways through that stay open whatever stands in them, a door that opens
    def _solid(s, lo, cell, H, W, zz, ok, skip, z0=.35, z1=1.7, step=.045):
        """Which cells have something standing on them, or hanging over them low enough to walk into."""
        hit = np.zeros((H, W), bool); top, bot = float(zz.max()) + z1, float(zz[ok > 0].min()) + z0 if (ok > 0).any() else 0
        def lay(T):
            T = T[(T[:, :, 2].max(1) > bot) & (T[:, :, 2].min(1) < top)]
            if not len(T): return
            e = np.stack([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1), np.linalg.norm(T[:, 0] - T[:, 2], axis=1)], 1).max(1); n = np.clip(np.ceil(e / step), 1, 400).astype(int)
            for m in np.unique(n):
                t = T[n == m]; i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing='ij'); q = i + j <= m; u, v = (i[q] / m)[None, :, None], (j[q] / m)[None, :, None]
                for c in range(0, len(t), max(1, 400000 // (q.sum()))):
                    p = t[c:c + max(1, 400000 // (q.sum()))]; P = (p[:, None, 0] * (1 - u - v) + p[:, None, 1] * u + p[:, None, 2] * v).reshape(-1, 3); x = np.floor((P[:, 0] - lo[0]) / cell).astype(int); y = np.floor((P[:, 1] - lo[1]) / cell).astype(int); g = (x >= 0) & (y >= 0) & (x < W) & (y < H); x, y, z = x[g], y[g], P[g, 2]; d = z - zz[y, x]; g = (d > z0) & (d < z1); hit[y[g], x[g]] = True
        for p in s.parts:
            if p.mat not in skip: lay(p.V[p.F])
        for k, L in s.inst.items():
            K_ = s.kinds[k]
            if not L or k.startswith('sheet') or k in s.soft or K_['heap'] is not None: continue
            Q = [p for p in K_['lods'][min(1, len(K_['lods']) - 1)] if p.mat not in skip]; M = np.array([m[0] for m in L]); c = (M[:, :3, :3] @ K_['c']) + M[:, :3, 3]; r = K_['r'] * np.linalg.norm(M[:, :3, 0], axis=1); M = M[(c[:, 2] + r > bot) & (c[:, 2] - r < top)]
            if not len(M) or not Q: continue
            T = np.concatenate([p.V[p.F] for p in Q])
            for m in M: lay(T @ m[:3, :3].T + m[:3, 3])
        yy, xx = np.mgrid[0:H, 0:W]; X, Y = lo[0] + (xx + .5) * cell, lo[1] + (yy + .5) * cell
        for x0, y0, x1, y1 in s.free: hit[(X > x0) & (X < x1) & (Y > y0) & (Y < y1)] = False
        return hit
    def nav(s, cell=.1, body=.22):
        P = np.concatenate([w[0] for w in s.walks]); lo = P.min(0) - .5; hi = P.max(0) + .5; W, H = (np.ceil((hi - lo) / cell)).astype(int); ok = np.zeros((H, W), np.uint8); zz = np.zeros((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W]; X = lo[0] + (xx + .5) * cell; Y = lo[1] + (yy + .5) * cell; pt = lambda q: np.round((q - lo) / cell * 16 - 8).astype(np.int32).reshape(-1, 1, 2)
        for poly, z, z1, ax in s.walks:
            m = np.zeros_like(ok); cv2.fillPoly(m, [pt(poly)], 255, cv2.LINE_8, 4); h = z(X, Y).astype(np.float32) if callable(z) else np.full((H, W), z, np.float32)
            if z1 is not None: a, b = map(np.asarray, ax); d = (b - a).astype(float); t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d), 0, 1); h = (z + (z1 - z) * t).astype(np.float32)
            up = (m > 0) & ((ok == 0) | (h > zz)); zz[up] = h[up]; ok[m > 0] = 255
        for b in s.blocks: cv2.fillPoly(ok, [pt(b)], 0, cv2.LINE_8, 4)
        if s.solid is not None:          # nobody walks through a table: a cell with a surface between the knee and the crown over its floor is closed, unless that shuts off a part of the place
            hit = s._solid(lo, cell, H, W, zz, ok, s.solid); k_ = int(round(body / cell)) * 2 + 1; el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_, k_)); was = cv2.erode(ok, el, borderValue=0); now = cv2.erode(np.where(hit, 0, ok).astype(np.uint8), el, borderValue=0); n0, l0 = cv2.connectedComponents((was > 0).astype(np.uint8), connectivity=4); n1, l1 = cv2.connectedComponents((now > 0).astype(np.uint8), connectivity=4); big = lambda l, n: sorted((int((l == i).sum()) for i in range(1, n)), reverse=True)[:6]
            print(f'  {s.name}: walkable cells {int((was > 0).sum())} -> {int((now > 0).sum())}, pieces {big(l0, n0)} -> {big(l1, n1)}'); ok = np.where(hit, 0, ok).astype(np.uint8)
        k = int(round(body / cell)) * 2 + 1; ok = cv2.erode(ok, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)), borderValue=0); z0 = float(zz.min()); z1 = float(zz.max()); q = np.round((zz - z0) / max(z1 - z0, 1e-6) * 65535).astype(np.uint16); cv2.imwrite(str(s.out / 'nav.png'), np.dstack([(q & 255).astype(np.uint8), (q >> 8).astype(np.uint8), ok])); s.navmask = ok; return dict(o=[float(lo[0]), float(lo[1])], cell=cell, w=int(W), h=int(H), z=[z0, z1])

    def fine(s, way, lo, hi, margin=14, tall=31.9):
        """A wide place keeps two grids. Over a quarter of a mile a corner falls on the next half centimetre, or two, and what lies thinly on a floor (joints, tape, a bar over a name) sinks into it and shimmers. So corners near the paths get a grid of their own; a corner's grid depends only on where it is, so shapes that share a corner still do. Steps are whole numbers to the metre and start on one, so level 0 is level 0 in both."""
        def grid(a, b, most=(1024, 1024, 2048)): n = np.clip(np.floor(65533 / np.maximum(b - a, 1e-3)), 1, most); return np.r_[np.floor(a * n) / n, 1 / n]
        y, x = np.nonzero(s.navmask); c = way['cell']; z0 = np.floor(way['z'][0]) - 3; a = np.array([way['o'][0] + x.min() * c - margin, way['o'][1] + y.min() * c - margin, z0]); b = np.array([way['o'][0] + x.max() * c + margin, way['o'][1] + y.max() * c + margin, z0 + tall]); far, near = grid(np.asarray(lo, float), np.asarray(hi, float)), grid(np.maximum(a, lo), np.minimum(b, hi)); a, b = np.maximum(a, lo), np.minimum(b, hi)
        def put(v): k = ((v >= a) & (v <= b)).all(1); g = np.where(k[:, None], near[None], far[None]); return np.c_[np.clip(np.round((v - g[:, :3]) / g[:, 3:]), 0, 65535), k].astype('<u2')
        print(f"  {s.name}: steps of {', '.join('%.1f' % (1e3 * t) for t in near[3:])} mm near the paths, {', '.join('%.1f' % (1e3 * t) for t in far[3:])} beyond"); return far.tolist(), near.tolist(), put

    def shift(s, dz):
        """Everything so far, up or down."""
        for p in s.parts + s.blockers: p.V = p.V + [0, 0, dz]
        for k in s.inst: s.inst[k] = [(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, dz], [0, 0, 0, 1.0]]) @ m, *r) for m, *r in s.inst[k]]
        for g in s.ghosts.values():
            for m in g[1]: m[2, 3] += dz
        for l in s.lights:
            if 'p' in l: l['p'] = (l['p'][0], l['p'][1], l['p'][2] + dz)
        for g in s.glows + s.figs: g['p'][2] = round(g['p'][2] + dz, 3)
        for r in s.rooms: r['lo'][2] += dz; r['hi'][2] += dz; r['probe'][2] += dz
        s.walks = [(p, z + dz, None if z1 is None else z1 + dz, a) for p, z, z1, a in s.walks]; s.grids = [((o[0], o[1], o[2] + dz), d, n) for o, d, n in s.grids]

    # ---- light
    def _mats(s):
        names = sorted({p.mat for p in s.parts + s.blockers + [q for g in s.ghosts.values() for q in (g[0] if isinstance(g[0], list) else [g[0]])]} | {p.mat for k in s.kinds.values() for l in (*k['lods'], k['bake'] or []) for p in l}); return names, {n: i for i, n in enumerate(names)}
    def _mesh(s, f, parts, ids, uv=None):
        n = sum(len(p.V) for p in parts); m = sum(len(p.F) for p in parts); f.write(struct.pack('<3I', n, m, 1 if uv is not None else 0)); f.write(np.concatenate([p.V for p in parts]).astype('<f4').tobytes()); f.write(np.concatenate([p.N for p in parts]).astype('<f4').tobytes())
        if uv is not None: f.write(uv.astype('<f4').tobytes())
        o = 0; I = []; M = []
        for p in parts: I.append(p.F + o); o += len(p.V); M.append(np.full(len(p.F), ids[p.mat], '<u2'))
        f.write(np.concatenate(I).astype('<u4').tobytes()); f.write(np.concatenate(M).tobytes()); m % 2 and f.write(b'\0\0')

    def light(s, **opt):
        s.out.mkdir(parents=True, exist_ok=True); tmp = WORK / 'zones' / s.name; tmp.mkdir(parents=True, exist_ok=True); lm = [p for p in s.parts if p.bake == 'lm']; vt = [p for p in s.parts if p.bake == 'vtx']; no = [p for p in s.parts if p.bake == 'none'] + s.blockers; names, ids = s._mats()
        # one sheet of light for the big surfaces
        s.lmsize = None
        if lm:
            import xatlas
            at = xatlas.Atlas()
            for p in lm: at.add_mesh((p.V * p.lms).astype(np.float32), p.F.astype(np.uint32), p.N.astype(np.float32))
            co = xatlas.ChartOptions(); co.max_iterations = 1; co.normal_seam_weight = 4.0; co.max_cost = 2.0; po = xatlas.PackOptions(); po.texels_per_unit = s.density; po.padding = 3; po.bilinear = True; po.create_image = False; po.max_chart_size = 2040; at.generate(chart_options=co, pack_options=po)
            for i, p in enumerate(lm): vm, idx, uv = at[i]; p.V, p.N = p.V[vm], p.N[vm]; p.UV = None if p.UV is None else p.UV[vm]; p.F = idx.astype(np.int64).reshape(-1, 3); p.LUV = uv
            s.lmsize = (at.width, at.height); print(f'  light sheet {at.width} x {at.height}, {at.chart_count} charts, {len(lm)} parts, {sum(len(p.F) for p in lm)} tris', flush=True)
        path = tmp / 'scene.bin'; f = open(path, 'wb'); f.write(struct.pack('<2I', 0x44455233, len(names)))
        for n in names: a, e, t, fl = MT.bake_values(n); f.write(struct.pack('<7fI', *a, *e, t, fl))
        kin = [k for k in s.kinds if s.inst[k]]; meshes = [bool(lm), bool(vt), bool(no)]; f.write(struct.pack('<I', sum(meshes) + len(kin) + len(s.ghosts))); mi = {}
        if lm: mi['lm'] = len(mi); s._mesh(f, lm, ids, np.concatenate([p.LUV for p in lm]))
        if vt: mi['vt'] = len(mi); s._mesh(f, vt, ids)
        if no: mi['no'] = len(mi); s._mesh(f, no, ids)
        for k in kin: mi['k:' + k] = len(mi); L = s.kinds[k]['lods']; s._mesh(f, s.kinds[k]['bake'] or L[min(1, len(L) - 1)], ids)
        for k, (p, _) in s.ghosts.items(): mi['g:' + k] = len(mi); s._mesh(f, p if isinstance(p, list) else [p], ids)
        I34 = np.eye(4)[:3].astype('<f4'); st = np.array([1, 1, 0, 0], '<f4').tobytes(); head = []
        for key, mode in (('lm', 1), ('vt', 2), ('no', 0)):
            if key in mi: head.append(struct.pack('<4I', mi[key], mode, 0, 0) + I34.tobytes() + st)
        n = len(head) + sum(len(s.inst[k]) for k in kin) + sum(len(g[1]) for g in s.ghosts.values()); f.write(struct.pack('<I', n)); f.write(b''.join(head))
        for k, (_, Ms) in s.ghosts.items(): a = np.zeros(len(Ms), [('h', '<u4', 4), ('m', '<f4', 12), ('s', '<f4', 4)]); a['h'] = [mi['g:' + k], 0, 0, 0]; a['m'] = np.stack([m[:3].reshape(-1) for m in Ms]); a['s'] = [1, 1, 0, 0]; f.write(a.tobytes())
        for k in kin:
            L = s.inst[k]; a = np.zeros(len(L), [('h', '<u4', 4), ('m', '<f4', 12), ('s', '<f4', 4)]); a['h'] = [mi['k:' + k], 3, 0, 0]; a['m'] = np.stack([x[0][:3].reshape(-1) for x in L]); a['s'] = [1, 1, 0, 0]; f.write(a.tobytes())
        f.write(struct.pack('<I', len(s.lights))); z3 = (0, 0, 0)
        for l in s.lights: f.write(struct.pack('<I15f4f', l['type'], *l.get('p', z3), *l.get('d', (0, 0, -1)), *l.get('u', z3), *l.get('v', z3), *l['c'], l.get('r', 0), l.get('c0', 0), l.get('c1', 0), l.get('range', 60)))
        for c in s.sky[:3]: f.write(struct.pack('<3f', *c))
        f.write(struct.pack('<I', 1 if lm else 0)); lm and f.write(struct.pack('<2I', *s.lmsize)); f.write(struct.pack('<I', len(s.grids)))
        for o, d, n3 in s.grids: f.write(struct.pack('<6f3I', *o, *d, *n3))
        f.close(); o = dict(spp=64, vspp=256, ispp=400, pspp=1024, bounces=4); any(k['heap'] is not None for k in s.kinds.values()) and o.update(cspp=64); o.update(opt); own = open(path, 'rb').read() + repr(sorted(o.items())).encode(); mark = lambda b: hashlib.sha1(own + open(b, 'rb').read()).hexdigest(); tag = mark(s.baker); done = tmp / 'done'; keep = os.environ.get('KEEP')          # KEEP=1: write the place again with the light it has, or stop; KEEP=PATH:… also takes light from an older build of the baker; KEEP=renew: the change does not touch the light (its files have been brought into step by hand)
        if keep == 'renew': done.write_text(tag)
        if keep and done.exists() and done.read_text() in [mark(b) for b in keep.split(':') if os.path.isfile(b)]: tag = done.read_text()
        if not (done.exists() and done.read_text() == tag):
            if keep: sys.exit(f'  {s.name}: something has changed, the light would have to be worked out again')
            t = time.time(); r = subprocess.run([str(s.baker), str(path), str(tmp)] + [f'{k}={v}' for k, v in o.items()], capture_output=True, text=True)
            if r.returncode: print(r.stdout[-800:], r.stderr[-800:]); sys.exit('bake failed')
            print('  ' + (r.stdout.strip().splitlines() or [''])[-1], f'[{time.time() - t:.0f} s]', flush=True); done.write_text(tag)
        else: print('  light unchanged', flush=True)
        s.tmp, s.lmp, s.vtp, s.kin = tmp, lm, vt, kin; s.calm()

    def calm(s, rounds=3):
        """Takes the grain out of light held per vertex: neighbours that face the same way share a little."""
        s.vlight = None
        if not s.vtp: return
        from scipy.sparse import coo_matrix
        E = np.fromfile(s.tmp / 'vertex.f32', '<f4').reshape(-1, 6).copy(); o = 0
        for p in s.vtp:
            n = len(p.V); F = p.F; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); L = np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1); w = np.clip(((p.N[e[:, 0]] * p.N[e[:, 1]]).sum(1) - .55) / .45, 0, 1) * np.clip(1.2 - L / .7, .05, 1); A = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); d = np.asarray(A.sum(1)); x = E[o:o + n].astype(float)
            if getattr(p, 'cap_', False): l = x[:, :3] @ (.2126, .7152, .0722); x[:, :3] *= np.minimum(1, 2.0 * np.percentile(l, 60) / np.maximum(l, 1e-9))[:, None]          # a shaft of light between two columns makes a white stripe of a third
            for _ in range(getattr(p, 'calm_', rounds)): x = x * .5 + .5 * np.where(d > 1e-6, (A @ x) / np.maximum(d, 1e-6), x)
            E[o:o + n] = x; o += n
        s.vlight = E

    def outdoors(s, lo=-1e9, soft=False):
        """The lamps a figure outdoors throws its shadows from (x beyond lo): the viewer works the shadows out from these. soft: also for those who stand still, where the baked light is too coarse to hold a shadow."""
        lum = lambda c: float(np.dot(c, (.2126, .7152, .0722))); L = [l for l in s.lights if l['type'] < 2 and l['p'][0] > lo and not (l['type'] == 1 and abs(np.linalg.norm(l['d']) - 1) < 1e-3)]; sun = [l for l in s.lights if l['type'] == 3]
        s.extra.update(lamps=[[*(round(float(x), 2) for x in l['p']), round(lum(l['c']), 2), 0 if l['range'] > 119 else float(l['range']), round(float(l['r']), 3)] for l in L], amb=round(math.pi * (.5 * lum(s.sky[0]) + .5 * lum(s.sky[1])) * 1.25, 4))
        if sun: s.extra['moonE'] = round(lum(sun[0]['c']), 4)
        if lo > -1e8: s.extra['lampsFrom'] = lo
        if soft: s.extra['soft'] = 1

    # ---- out
    def finish(s, bake=True, quality=90, **opt):
        s.light(**opt); (getattr(s, 'retouch_v', None) or (lambda: None))(); B = Blob(); out = s.out; J = dict(name=s.name, exposure=s.exposure, rooms=s.rooms, spawn=s.spawn, air=s.air, sky=s.sky[:3] if any(map(any, s.sky[:3])) else None)
        V = [p.V for p in s.lmp + s.vtp]; lo = np.min([v.min(0) for v in V], 0) if V else np.zeros(3); hi = np.max([v.max(0) for v in V], 0) if V else np.ones(3); st = max((hi - lo).max() / 65535, 1 / 2048); J['q'] = [*map(float, lo), float(st)]; qp = lambda v: np.clip(np.round((v - lo) / st), 0, 65535).astype('<u2'); used = set(); ch = []; way = s.nav() if s.walks else None
        if st > .0011 and way: J['q'], J['q2'], qp = s.fine(way, lo, hi)
        if s.vtp: vl = s.vlight; J['vscale'] = vs = float(max(np.percentile(vl[:, :3].max(1), 99.8), 1e-3))
        o = 0; groups = {}
        for p in s.lmp: groups.setdefault((0, p.room, p.mat, p.tag or ''), []).append((p, None))
        for p in s.vtp: groups.setdefault((1, p.room, p.mat, p.tag or ''), []).append((p, vl[o:o + len(p.V)])); o += len(p.V)
        for (mode, room, mat, tag), L in sorted(groups.items(), key=lambda g: g[0]):
            v = np.concatenate([p.V for p, _ in L]); n = np.concatenate([p.N for p, _ in L]); k = 0; F = []
            for p, _ in L: F.append(p.F + k); k += len(p.V)
            F = np.concatenate(F); uvs = MT.MATS[mat].get('uv'); used.add(mat); c = dict(mat=mat, room=room, p=B.put(qp(v)), n=B.put(oct16(n)), i=B.put(F.reshape(-1).astype('<u4')), lo=[round(float(x), 3) for x in v.min(0)], hi=[round(float(x), 3) for x in v.max(0)]); tag and c.update(tag=tag)
            if uvs: c['uv'] = B.put(np.concatenate([p.UV if p.UV is not None else np.zeros((len(p.V), 2)) for p, _ in L]).astype('<f4'))
            if mode == 0: c['l'] = B.put(np.clip(np.round(np.concatenate([p.LUV for p, _ in L]) * 65535), 0, 65535).astype('<u2'))
            else: E = np.concatenate([e for _, e in L]); c['e'] = B.put(rgbm(E[:, :3], vs)); c['d'] = B.put(np.clip(np.round(E[:, 3:6] * 127), -127, 127).astype(np.int8))
            ch.append(c)
        J['chunks'] = ch
        if s.kin:
            il = np.fromfile(s.tmp / 'inst.f32', '<f4').reshape(-1, 12); il = s.expand(s, il) if s.expand else il; J['iscale'] = is_ = float(max(np.percentile(il[:, :3].max(1), 99.8), 1e-3)) if len(il) else 1.0; J['kinds'] = {}; o = 0
            for k in s.kin:
                if s.kinds[k]['heap'] is not None: s.heap_out = getattr(s, 'heap_out', []); g8 = np.fromfile(s.tmp / 'inst8.f32', '<f4').reshape(-1, 8) if not s.heap_out else g8; s.heap_out.append((k, il[o:o + len(s.inst[k])], g8[o:o + len(s.inst[k])])); o += len(s.inst[k]); continue
                K = s.kinds[k]; L = s.inst[k]; n = len(L); M = np.stack([x[0][:3] for x in L]); T = M[:, :, 3]; A3 = M[:, :, :3]; sc3 = np.linalg.norm(A3, axis=1); det = np.linalg.det(A3) < 0; sc3[det, 0] *= -1; R = A3 / sc3[:, None, :]; E = il[o:o + n]; o += n
                # neighbours together: sort along a curve so culling can work in runs
                g = ((T - T.min(0)) / max(np.ptp(T, axis=0).max(), 1e-3) * 1023).astype(np.int64); key = sum(((g[:, a] >> b) & 1) << (3 * b + a) for a in range(3) for b in range(10)); od = np.argsort(key, kind='stable'); T, R, sc3, E = T[od], R[od], sc3[od], E[od]; tint = np.array([L[i][1] for i in od], float); rm = np.array([L[i][2] for i in od], np.uint8); sd = np.array([L[i][3] for i in od]); L0 = E[:, :3]; lum = np.array([.2126, .7152, .0722]); D = np.stack([E[:, 3:6] @ lum, E[:, 6:9] @ lum, E[:, 9:12] @ lum], 1) / np.maximum(L0 @ lum, 1e-5)[:, None]; ln = np.linalg.norm(D, axis=1, keepdims=True); D = D / np.maximum(ln, 1)
                tl, th = T.min(0), T.max(0); ts = np.maximum((th - tl) / 65535, 1e-5); lods = []
                for l in K['lods']:
                    g2 = []
                    for p in l:
                        used.add(p.mat); pl, ph = p.V.min(0), p.V.max(0); ps = max((ph - pl).max() / 65535, 1e-7); d = dict(mat=p.mat, p=B.put(np.round((p.V - pl) / ps).astype('<u2')), q=[*map(float, pl), float(ps)], n=B.put(oct16(p.N)), i=B.put(p.F.reshape(-1).astype('<u4' if len(p.V) > 65535 else '<u2')))
                        if p.UV is not None and MT.MATS[p.mat].get('uv'): d['uv'] = B.put(p.UV.astype('<f4'))
                        if getattr(p, 'COL', None) is not None: d['col'] = B.put(p.COL.astype(np.uint8))
                        if getattr(p, 'AO', None) is not None: d['ao'] = B.put(np.clip(np.round(p.AO * 255), 0, 255).astype(np.uint8))
                        g2.append(d)
                    lods.append(g2)
                J['kinds'][k] = dict(n=n, c=[float(x) for x in K['c']], r=K['r'], dist=K['dist'], far=min(K['far'], 1e6), lods=lods, tq=[*map(float, tl), *map(float, ts)], t=B.put(np.round((T - tl) / ts).astype('<u2')), r4=B.put(np.round(quat(R) * 32767).astype('<i2')), s=B.put(np.round(sc3 * 4096).astype('<i2')), e=B.put(rgbm(L0, is_)), d=B.put(np.clip(np.round(D * 127), -127, 127).astype(np.int8)), c4=B.put(np.c_[np.clip(np.round(np.sqrt(np.clip(tint, 0, 1)) * 255), 0, 255), np.round(sd * 255)].astype(np.uint8)), rm=B.put(rm))
        if getattr(s, 'heap_out', None): s.write_heap(J)
        if s.lmp: J['lm'] = s.sheets(quality)
        if s.grids:
            J['grids'] = []
            for i, (g0, gd, gn) in enumerate(s.grids): a = np.fromfile(s.tmp / f'probe{i}.f32', '<f4').reshape(-1, 12); J['grids'].append(dict(o=list(map(float, g0)), d=list(map(float, gd)), n=gn, sh=B.put(a.astype('<f4'), False)))
        if getattr(s, 'held', None):
            J['held'] = {}
            for k, (parts, bone, off, *fix) in s.held.items():
                L = []
                for p in parts: lo_ = p.V.min(0); st_ = max(np.ptp(p.V, axis=0).max() / 65535, 1e-7); a, e, *_ = MT.bake_values(p.mat); L.append(dict(q=[*map(float, lo_), float(st_)], color=[round(x, 3) for x in a], emit=e, p=B.put(np.round((p.V - lo_) / st_).astype('<u2')), n=B.put(oct16(p.N)), i=B.put(p.F.reshape(-1).astype('<u2'))))
                J['held'][k] = dict(bone=bone, off=list(off), parts=L, fix=fix[0] if fix else 0)
        if way: J['nav'] = way
        J.update(up=1, mats=MT.runtime(used), figs=s.figs, links=s.links, doors=s.doors, glows=s.glows, cues=s.cues, **s.extra); raw = B.write(out / 'zone.bin'); J['bin'] = B.dir; json.dump(J, open(out / 'zone.json', 'w'), separators=(',', ':'), default=float)
        sz = lambda f: os.path.getsize(out / f) / 1e6; tri = sum(len(p.F) for p in s.lmp + s.vtp); it = sum(len(s.inst[k]) for k in s.kin); print(f"  {s.name}: {tri} tris, {it} props of {len(s.kin)} kinds, {len(s.lights)} lamps; {raw / 1e6:.1f} MB packed to {sz('zone.bin'):.1f}, all {sum(f.stat().st_size for f in out.iterdir()) / 1e6:.1f} MB; {time.time() - s.t0:.0f} s", flush=True)

    def write_heap(s, J):
        """Thousands of different things in one pile: coarse shapes and places first, fine shapes and pictures to follow."""
        A, F = Blob(), Blob(); ks = []; P, R, S, K, E, D, T, G8 = [], [], [], [], [], [], [], []; lum = np.array([.2126, .7152, .0722]); W_ = []
        for k, e, g in s.heap_out: m = np.maximum(np.maximum(g.max(1), e[:, :3] @ lum), 1e-6); c = e[:, :3] / np.maximum(e[:, :3] @ lum, 1e-7)[:, None]; W_.append((np.clip(c, 0, 4.5) * m[:, None], np.sqrt(np.clip(g / m[:, None], 0, 1))))          # colour of the light and its brightest corner; the other corners as shares of that
        scale = float(max(np.percentile(np.concatenate([w.max(1) for w, _ in W_]), 99.5), 1e-3))
        for i, (k, e, _) in enumerate(s.heap_out):
            h = s.kinds[k]['heap']; d = dict(sheet=h['sheet'], rough=round(h['rough'], 2), lods=[])
            for li, p in enumerate(h['lods']):
                tx = p.UV is not None and len(h['lods']) == 3 and li == 0; B = F if tx else A; lo = p.V.min(0); st = max(np.ptp(p.V, axis=0).max() / 65535, 1e-7); q = dict(q=[*map(float, lo), float(st)], p=B.put(np.round((p.V - lo) / st).astype('<u2')), n=B.put(oct16(p.N)), i=B.put(p.F.reshape(-1).astype('<u2')))
                if tx and getattr(p, 'SAO', None) is not None: q['o'] = B.put(p.SAO)
                if tx: q['uv'] = B.put(np.clip(np.round(p.UV * 65535), 0, 65535).astype('<u2'))
                else: q['c'] = B.put(p.COL.astype(np.uint8))
                d['lods'].append(q)
            ks.append(d); L = s.inst[k]; M = np.stack([x[0][:3] for x in L]); sc3 = np.linalg.norm(M[:, :, 0], axis=1); P.append(M[:, :, 3]); R.append(quat(M[:, :, :3] / sc3[:, None, None])); S.append(sc3); K.append(np.full(len(L), i)); l = e[:, :3] @ lum; dv = np.stack([e[:, 3:6] @ lum, e[:, 6:9] @ lum, e[:, 9:12] @ lum], 1) / np.maximum(l, 1e-5)[:, None]; E.append(rgbm(W_[i][0], scale)); G8.append(np.round(W_[i][1] * 255).astype(np.uint8)); D.append(np.clip(np.round(dv * 127), -127, 127).astype(np.int8)); T.append(np.array([x[1] for x in L], float))
        P, R, S, K, E, D, T, G8 = map(np.concatenate, (P, R, S, K, E, D, T, G8)); c = 2.0; g = np.floor(P[:, :2] / c).astype(int); g -= g.min(0); od = np.lexsort((K, g[:, 0], g[:, 1])); P, R, S, K, E, D, T, G8, g = (x[od] for x in (P, R, S, K, E, D, T, G8, g)); lo = P.min(0); st = np.maximum(np.ptp(P, axis=0) / 65535, 1e-5); cell = g[:, 1] * (g[:, 0].max() + 1) + g[:, 0]; b = np.flatnonzero(np.r_[True, cell[1:] != cell[:-1]]); J['heap'] = dict(n=len(P), kinds=ks, q=[*map(float, lo), *map(float, st)], p=A.put(np.round((P - lo) / st).astype('<u2')), r=A.put(np.round(R * 32767).astype('<i2')), s=A.put(np.round(S * 4096).astype('<u2')), k=A.put(K.astype('<u2')), e=A.put(E), d=A.put(D), g=A.put(G8), t=A.put(np.clip(np.round(np.sqrt(np.clip(T, 0, 1)) * 255), 0, 255).astype(np.uint8)), cells=b.tolist(), scale=scale, sheets=s.heap_sheets)
        A.write(s.out / 'heap_a.bin'); F.write(s.out / 'heap_b.bin'); J['heap']['da'] = A.dir; J['heap']['db'] = F.dir; print(f"  heap: {len(P)} shown of {len(ks)} kinds, {len(b)} patches; {(s.out / 'heap_a.bin').stat().st_size / 1e6:.1f} + {(s.out / 'heap_b.bin').stat().st_size / 1e6:.1f} MB", flush=True)

    def sheets(s, quality=0):
        W, H = s.lmsize; return write_sheets(s.tmp, s.out, W, H, retouch=getattr(s, 'retouch', None))
