"""Floors laid in two layers, a sheet of marble with squares set flush on it: carry the light on under the squares (lib/under.py), from the last bake. flush.py zone..."""
import sys, json, gzip, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); from lib import under; from lib.scene import write_sheets
def arrays(z):
    d = Path(__file__).parent.parent / 'data' / z; J = json.load(open(d / 'zone.json')); raw = (d / 'zone.bin').read_bytes(); raw = np.frombuffer(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw, np.uint8)
    def A(i):
        o, n, w, t, delta = J['bin'][i]; k = int(t[1])
        if not delta: return np.frombuffer(raw[o:o + n * w * k].reshape(w * k, n).T.tobytes(), '<' + t).reshape(n, w)
        out = np.zeros((n, w), np.int64)
        for c in range(w):
            v = np.zeros(n, np.uint64)
            for b in range(k): v |= raw[o + (c * k + b) * n:o + (c * k + b + 1) * n].astype(np.uint64) << np.uint64(8 * b)
            out[:, c] = np.cumsum((v >> np.uint64(1)).astype(np.int64) ^ -(v & np.uint64(1)).astype(np.int64))
        return out & (256 ** k - 1)
    return J, A
def flush(z, mats=('marble_floor', 'marble_floor2'), thick=.004):
    J, A = arrays(z); W, H = J['lm']['w'], J['lm']['h']; q = J['q']; C = []
    for c in J['chunks']:
        if c['mat'] not in mats or 'l' not in c: continue
        P = np.array(q[:3]) + A(c['p'])[:, :3] * q[3]; L = A(c['l']) / 65535 * [W, H]; I = A(c['i']).reshape(-1, 3); I = I[np.ptp(P[I][:, :, 2], 1) < 1e-4]; zs = np.round(P[I][:, 0, 2], 3)
        for h in np.unique(zs): C += [(h, T, M) for T, M in under.charts(P, I[zs == h], L)]
    def fix(E, D):
        for h, T, M in C:
            lo, hi = T.reshape(-1, 2).min(0), T.reshape(-1, 2).max(0); over = [(t, m) for k, t, m in C if 1e-4 < k - h <= thick and (t.reshape(-1, 2).max(0) > lo).all() and (t.reshape(-1, 2).min(0) < hi).all()]
            if over: print(f'  {z}: the floor at {h} m lies under {len(over)} pieces;', under.uncover([E, D], (T, M), over), 'grains put right')
        return E, D
    out = Path(__file__).parent.parent / 'data' / z; J['lm'] = write_sheets(Path('/home/claude/work/zones') / z, out, W, H, sc=J['lm']['scale'], retouch=fix); json.dump(J, open(out / 'zone.json', 'w'), separators=(',', ':')); print(z, J['lm'], *(f"{n} {(out / (n + '.webp')).stat().st_size // 1000} kB" for n in ('lm', 'lm_s', 'lmd', 'lmd_s')))
if __name__ == '__main__': [flush(z) for z in sys.argv[1:]]
