"""Writes the hanging furniture for the viewer (src/hang.js): data/ball/hang.bin, three pictures that hold every model's skin, and the light on the sheet."""
import json, collections
import numpy as np, cv2
from .scene import Blob, WORK
from . import catalog as K
SIDE = 4096; KIND = list(K.KINDS)

def pack(sizes, side=SIDE, gap=2):
    """squares into a square: the largest first, each where it leaves the least room beside it"""
    free = [(0, 0, side, side)]; out = {}
    for k, s in sorted(sizes.items(), key=lambda t: -t[1]):
        w = s + gap; best = None
        for f in free:
            if f[2] >= w and f[3] >= w:
                c = (min(f[2] - w, f[3] - w), max(f[2] - w, f[3] - w))
                if best is None or c < best[0]: best = (c, f)
        if best is None: return None
        x, y = best[1][:2]; out[k] = (x, y); nf = []
        for a, b, c, d in free:
            if x >= a + c or x + w <= a or y >= b + d or y + w <= b: nf.append((a, b, c, d)); continue
            if x > a: nf.append((a, b, x - a, d))
            if x + w < a + c: nf.append((x + w, b, a + c - x - w, d))
            if y > b: nf.append((a, b, c, y - b))
            if y + w < b + d: nf.append((a, y + w, c, b + d - y - w))
        free = [f for i, f in enumerate(nf) if not any(j != i and g[0] <= f[0] and g[1] <= f[1] and g[0] + g[2] >= f[0] + f[2] and g[1] + g[3] >= f[1] + f[3] and (g != f or j < i) for j, g in enumerate(nf))]
    return out

def webp(path, a, q): cv2.imwrite(str(path), a if a.ndim == 2 else a[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
def pictures(sc, S, HW):
    """the light behind the sheet: its root, in one grey picture"""
    sc.out.mkdir(parents=True, exist_ok=True); a = np.clip((S / 1.2) ** .5 * 255 + np.random.default_rng(1).random(S.shape), 0, 255).astype(np.uint8); a = cv2.merge([a, a, a]); webp(sc.out / 'sheet.webp', a, 90); webp(sc.out / 'sheet_s.webp', cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 88)

def credits(srcs):
    """who made the furniture"""
    C = json.load(open(WORK / 'hang/cand.json')); K = json.load(open(WORK / 'obj/meta_sel.json')); out = {}
    for s in srcs:
        if not s.isdigit(): continue          # ours
        c = C[int(s)]; u = c['id']; ph = u.startswith('ph_'); out[u] = dict(name=u[3:] if ph else K[u]['name'], user='Poly Haven' if ph else K[u]['user'], lic='cc0' if ph else K[u]['lic'], url=f'https://polyhaven.com/a/{u[3:]}' if ph else f'https://sketchfab.com/3d-models/{u}')
    return out

def write(sc, L, R, META, LO, light, HW):
    srcs = sorted(META); Z = {s: dict(np.load(HW / f'fine/{s}.npz')) for s in srcs}; size = {s: Z[s]['A'].shape[0] for s in srcs}
    while (at := pack(size)) is None: k = max(size, key=lambda s: size[s] / (.8 if Z[s]['A'].shape[0] == size[s] else 1.1)); size[k] = int(size[k] * .9) // 4 * 4          # what does not fit is made a little smaller, the largest first
    for s in srcs:
        n = size[s]; a, b = Z[s]['A'], Z[s]['B']
        if a.shape[0] != n: c = cv2.resize(b[:, :, 3], (n, n), interpolation=cv2.INTER_NEAREST); b = cv2.resize(b, (n, n), interpolation=cv2.INTER_AREA); b[:, :, 3] = c; Z[s]['A'], Z[s]['B'] = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA), b
    print('  made smaller to fit:', sum(size[s] != np.load(HW / f'fine/{s}.npz')['A'].shape[0] for s in srcs)); A, N, M = (np.zeros((SIDE, SIDE, 3), np.uint8) for _ in range(3)); B = Blob(); models = []; mi = {s: i for i, s in enumerate(srcs)}
    for s in srcs:
        z = Z[s]; n = z['A'].shape[0]; x, y = at[s]; a, b = z['A'], z['B']; pad = lambda q: cv2.copyMakeBorder(q, 0, min(2, SIDE - y - n), 0, min(2, SIDE - x - n), cv2.BORDER_REPLICATE); w = pad(a[:, :, :3]); hh, ww = w.shape[:2]; A[y:y + hh, x:x + ww] = w; N[y:y + hh, x:x + ww] = pad(b[:, :, :3]); m = np.zeros((n, n, 3), np.uint8); m[:, :, 0] = b[:, :, 3] * 16; m[:, :, 1] = np.round(a[:, :, 3] / 255. * 31) * 8; M[y:y + hh, x:x + ww] = pad(m)
        V = z['V'].astype(float); lo = V.min(0); st = np.maximum(np.ptp(V, 0) / 65535, 1e-7); U = (z['U'] * n + [x, y]) / SIDE; me = META[s]; models.append(dict(k=KIND.index(me['kind']), z=[round(float(v), 4) for v in np.ptp(V, 0)], q=[*map(float, lo), *map(float, st)], p=B.put(np.round((V - lo) / st).astype('<u2')), u=B.put(np.clip(np.round(U * 65535), 0, 65535).astype('<u2')), i=[B.put(F.reshape(-1).astype('<u2' if len(V) < 65536 else '<u4')) for F in (z['F'], LO[f'{s}_1'])], w=[B.put(np.clip(np.round((LO[f'{s}_V2'] - lo) / st), 0, 65535).astype('<u2')), B.put(LO[f'{s}_F2'].reshape(-1).astype('<u2')), B.put(LO[f'{s}_C2']), B.put(np.c_[LO[f'{s}_N2'][:, :3], LO[f'{s}_N2'][:, 3] * 16].astype(np.uint8))], **({'b': [round(float(v), 4) for v in me['bulb']]} if me['bulb'] else {})))
    for n, a, q in (('hang_a', A, 88), ('hang_n', N, 90), ('hang_m', M, 101)):
        webp(sc.out / f'{n}.webp', a, q); h = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        if q == 101: h[:, :, 0] = a[::2, ::2, 0]; h[:, :, 1] = np.round(h[:, :, 1] / 8.) * 8
        webp(sc.out / f'{n}_s.webp', h, q)
    n = len(L); p = np.array([t['p'] for t in L]); lo, hi = p.min(0), p.max(0); st = (hi - lo) / 65535; cnt = collections.Counter(); od = np.zeros(n, '<u2')
    for i in np.argsort([(t['n'] * 100 + KIND.index(t['kind'])) for t in L], kind='stable'): k = L[i]['kind']; cnt[k] += 1; od[i] = cnt[k]
    E = np.stack([light[:, :, [c, 3 + c, 6 + c, 9 + c]] for c in (0, 1)], 1); e0 = np.maximum(E[..., 0], 1e-7); scale = [float(np.percentile(e0[:, g], 99.7)) for g in (0, 1)]; d = E[..., 1:] / e0[..., None]; d /= np.maximum(1, np.linalg.norm(d, axis=-1, keepdims=True)); Q = np.zeros((n, 2, 8, 4), np.uint8); Q[..., :3] = np.clip(np.round(d * 127.5 + 127.5), 0, 255); Q[..., 3] = np.clip(np.round(np.clip(e0 / np.array(scale)[None, :, None], 0, 1) ** .25 * 255), 0, 255)
    rel = lambda a, o: np.clip(np.round((a - p[o]) * 8000), -32767, 32767).astype('<i2'); C = R['cables']; o = np.argsort(R['own'], kind='stable'); tint = np.array([t['tint'] for t in L], float)
    J = dict(n=n, kinds=[[k, len([1 for t in L if t['kind'] == k])] for k in KIND], models=models, q=[*map(float, lo), *map(float, st)], p=B.put(np.round((p - lo) / st).astype('<u2')), k=B.put(np.array([mi[str(t['src'])] for t in L], np.uint8)), t=B.put(np.clip(np.round(np.sqrt(tint / 6.25) * 255), 0, 255).astype(np.uint8)), f=B.put(np.array([t['n'] for t in L], '<u4')), ds=B.put(np.array([t['ds'] for t in L], np.uint8)), s=B.put(np.array([t['seen'] for t in L], np.uint8)), o=B.put(od), l=B.put(Q.reshape(n, 64), False), ls=[round(s_, 5) for s_ in scale], tag=B.put(rel(R['tags'], np.arange(n))), c=B.put(rel(C[o, :3], R['own'][o])), cz=B.put(np.round(C[o, 3] * 4000).astype('<u2')), co=B.put(R['own'][o].astype('<u2')), see=B.put(np.packbits(R['see'].astype(bool), axis=1, bitorder='little')), grid=[float(R['grid'][0]), float(R['grid'][1]), 2., R['grid'][3], R['grid'][4]])
    raw = B.write(sc.out / 'hang.bin'); J['dir'] = B.dir; json.dump(credits(srcs), open(sc.out / 'credits.json', 'w'))
    print(f"  hang: {n} pieces of {len(srcs)} models; {raw / 1e6:.1f} MB packed to {(sc.out / 'hang.bin').stat().st_size / 1e6:.1f}, pictures {sum((sc.out / f'hang_{k}.webp').stat().st_size for k in 'anm') / 1e6:.1f} MB; light up to {scale[0]:.2f} (sheet) and {scale[1]:.2f} (lamps)", flush=True); return J

def words(path, font):
    """what the pieces are called on their cards: 24 fields, two in a row"""
    from PIL import Image, ImageDraw, ImageFont; im = Image.new('L', (1024, 768), 255); d = ImageDraw.Draw(im); f = ImageFont.truetype(str(font), 50); say = dict(office_chair='office chair', side_table='side table', coffee_table='coffee table', dining_table='dining table', filing='filing cabinet', tv='television')
    for i, k in enumerate(KIND): d.text(((i % 2) * 512 + 2, i // 2 * 64 + 4), say.get(k, k), fill=16, font=f)
    im.convert('RGB').save(path, quality=88, method=6)
if __name__ == '__main__':
    import pathlib, os; words(pathlib.Path(__file__).resolve().parents[2] / 'tex/tags.webp', pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')) / 'fonts/CourierPrime-700.ttf')
