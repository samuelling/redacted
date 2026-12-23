"""Read a SketchUp 2021+ file: definitions, instances, faces with holes, materials, UVs. Writes one flattened, triangulated mesh per material.
    python3 skp2npz.py in.skp out.npz"""
import struct, sys, io, zipfile, re, json
import numpy as np, mapbox_earcut as earcut
raw = open(sys.argv[1], 'rb').read(); z = zipfile.ZipFile(io.BytesIO(raw[raw.find(b'PK\x03\x04'):])); b = z.read('model.dat'); N = len(b)
IN = .0254
def ch(s, e):
    out = []; p = s
    while p < e:
        t, l = struct.unpack_from('<HI', b, p); out.append((t, p + 6, p + 6 + l)); p += 6 + l
    return out
def get(L, t):
    for (tt, s, e) in L:
        if tt == t: return (s, e)
def oid(s, e): return int.from_bytes(b[s:e], 'little')
def ident(L):   # the id inside 07d0/05dc/05de or 05dc/05de
    d = get(L, 0x7d0); 
    if d: L = ch(*d)
    d = get(L, 0x5dc); return oid(*get(ch(*d), 0x5de)) if d else None
root = ch(0, N)[0]; top = ch(root[1], root[2])
# materials
mats = {}
for t, s, e in ch(*get(ch(*get(ch(*get(top, 0x1f7)), 0x30d4)), 0x30d5)):
    if t != 0x32c8: continue
    c = ch(s, e); i = ident(c); nm = get(c, 0x32cc); mats[i] = b[nm[0]:nm[1]].decode('utf8', 'replace')
def entities(s, e):
    E = ch(s, e); V, ED, F, I = {}, {}, [], []
    g = get(E, 0x1389)
    if g:
        for t, a, z_ in ch(*g):
            c = ch(a, z_); V[ident(c)] = struct.unpack('<3d', b[get(c, 0x9c5)[0]:get(c, 0x9c5)[1]])
    g = get(E, 0x138a)
    if g:
        for t, a, z_ in ch(*g):
            c = ch(a, z_); ED[ident(c)] = (oid(*get(c, 0xbb9)), oid(*get(c, 0xbba)))
    g = get(E, 0x138b)
    if g:
        for t, a, z_ in ch(*g):
            c = ch(a, z_); base = ch(*get(c, 0x7d0)); m = get(base, 0x7d1); bm = get(c, 0xdaf); pl = struct.unpack('<4d', b[get(c, 0xdad)[0]:get(c, 0xdad)[1]]); loops = []
            for _, la, lz in ch(*get(c, 0xdae)):
                u = ch(*get(ch(la, lz), 0x1195)); lp = []
                for tt, ua, uz in u:
                    if tt != 0xfa0: continue
                    q = ch(ua, uz); lp.append((oid(*get(q, 0xfa1)), b[get(q, 0xfa2)[0]]))
                loops.append(lp)
            # texture mapping: 05dc/05dd ... 2711/2713/2715 = 3x3
            uvm = None; bs = b[a:z_]; k = bs.find(b'\x11\x27')
            if k > 0:
                j = bs.find(b'\x15\x27\x48\x00\x00\x00', k)
                if j > 0: uvm = struct.unpack('<9d', bs[j + 6:j + 78]); jj = bs.find(b'\x16\x27\x18\x00\x00\x00', j); uvm = uvm + (struct.unpack('<3d', bs[jj + 6:jj + 30]) if jj > 0 else (0, 0, 0))
            F.append((oid(*m) if m else None, oid(*bm) if bm else None, pl, loops, uvm))
    g = get(E, 0x138c)
    if g:
        for t, a, z_ in ch(*g):
            c = ch(a, z_); base = ch(*get(c, 0x7d0)); m = get(base, 0x7d1); T = np.array(struct.unpack('<13d', b[get(c, 0x1966)[0]:get(c, 0x1966)[1]])); hid = get(base, 0x7d3)
            I.append((oid(*get(c, 0x1967)), T, oid(*m) if m else None, b[hid[0]] if hid else 0))
    for tag in (0x138d,):                       # groups, same record shape inside
        g = get(E, tag)
        if g:
            for t, a, z_ in ch(*g):
                c = ch(a, z_)
                q = get(c, 0x1964)
                if q: c = ch(*q)
                d, tr = get(c, 0x1967), get(c, 0x1966)
                if d and tr: base = ch(*get(c, 0x7d0)); m = get(base, 0x7d1); I.append((oid(*d), np.array(struct.unpack('<13d', b[tr[0]:tr[1]])), oid(*m) if m else None, 0))
    return V, ED, F, I
def mesh(V, ED, F):
    """Triangles per (material): list of (matid, tri verts (n,3,3), uvs)"""
    out = {}
    for m, bm, pl, loops, uvm in F:
        n = np.array(pl[:3]); rings = []
        for lp in loops:
            r = []
            for eid, rev in lp:
                e = ED.get(eid)
                if not e: r = []; break
                r.append(e[0] if rev else e[1])
            if len(r) >= 3 and all(v in V for v in r): rings.append([V[v] for v in r])
        if not rings: continue
        ax = np.argmax(np.abs(n)); o = [k for k in range(3) if k != ax]; P = np.array([p for r in rings for p in r], float); ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        try: idx = earcut.triangulate_float64(P[:, o], ends).reshape(-1, 3)
        except Exception: continue
        if not len(idx): continue
        T = P[idx]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fl = (nn @ n) < 0; T[fl] = T[fl][:, ::-1]
        out.setdefault(m, []).append(T)
    return {m: np.concatenate(v) for m, v in out.items()}
D = {}
c = get(top, 0x1f9)
for t, s, e in ch(*get(ch(*get(ch(*c), 0x1770)), 0x1771)):
    if t != 0x157c: continue
    L = ch(s, e); ent = get(L, 0x1388); nm = get(L, 0x157e); i = ident(ch(*ent)); D[i] = dict(name=b[nm[0]:nm[1]].decode('utf8', 'replace'), ent=ent, L=[(hex(a), z_ - s_) for a, s_, z_ in L])
R = entities(*get(ch(*get(top, 0x1f6)), 0x1388))
if len(sys.argv) > 3: 
    refs = {i[0] for i in R[3]}; print('root V,E,F,I', len(R[0]), len(R[1]), len(R[2]), len(R[3])); print('refs', sorted(refs)[:10], 'defs', sorted(D)[:10], 'hit', len(refs & set(D)), 'of', len(refs)); print(D[sorted(D)[0]]); print(list(mats.items())[:8])
acc = {}; cache = {}; count = 0
def emit(node, M, w, inh, depth, name=''):
    global count
    V, ED, F, I = node['e']
    if 'm' not in node: node['m'] = mesh(V, ED, F)
    for m, T in node['m'].items():
        P = (T.reshape(-1, 3) @ M[:3] + M[3]) / w; P = P.reshape(-1, 3, 3)
        if np.linalg.det(M[:3]) < 0: P = P[:, ::-1]
        acc.setdefault((mats.get(m if m is not None else inh, 'default'), name), []).append((P * IN).astype(np.float32)); count += len(P)
    if depth > 14: return
    for d, T, m, hid in I:
        n = D.get(d)
        if n is None: continue
        if 'e' not in n: n['e'] = entities(*n['ent'])
        A = np.vstack([T[:9].reshape(3, 3).T, T[9:12]]); k = T[12] or 1.0
        # p1 = (p A3 + t)/k ; p2 = (p1 M3 + M_t)/w
        M2 = np.vstack([A[:3] @ M[:3] / k, A[3] @ M[:3] / k + M[3]]); emit(n, M2, w, m if m is not None else inh, depth + 1, n['name'] if depth == 0 or name.startswith(('Group', 'Component')) or not name else name)
if len(sys.argv) <= 3:
    emit(dict(e=R), np.vstack([np.eye(3), np.zeros(3)]), 1.0, None, 0); print('triangles', count, 'parts', len(acc))
    out = {}; names = []
    for k, ((m, n), L) in enumerate(sorted(acc.items(), key=lambda q: str(q[0]))): out[f't{k}'] = np.concatenate(L); names.append((m, n))
    np.savez_compressed(sys.argv[2], names=json.dumps(names), **out); lo = np.min([v.reshape(-1, 3).min(0) for v in out.values()], 0); hi = np.max([v.reshape(-1, 3).max(0) for v in out.values()], 0); print('bounds m', lo.round(1), hi.round(1))
    # textures and colours
    info = {}
    for n in z.namelist():
        if n.endswith('material.xml'):
            x = z.read(n).decode('utf8', 'replace'); c = re.search(r'colorRed="(\d+)" colorGreen="(\d+)" colorBlue="(\d+)"', x); s = re.search(r'xScale="([\d.eE+-]+)" yScale="([\d.eE+-]+)"', x); f = re.search(r'<(?:\w+:)?image[^>]*path="([^"]+)"', x)
            info[n.split('/')[1]] = dict(rgb=[int(v) for v in c.groups()] if c else None, xml=x[:0])
    json.dump(info, open(sys.argv[2] + '.json', 'w'))
