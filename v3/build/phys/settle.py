"""Take the things near the path out of the poured pile, let them fall as solid bodies, and fill the banks from the unseen middle of the mound: the count stays the same."""
import json, os, pathlib, subprocess, hashlib, numpy as np
from .shapes import shape
HERE = pathlib.Path(__file__).resolve().parent
def settle(O, info, LODS, TR, dist, work, near, reach=4.3, extra=8600, small=5200, geom=None, tall=None, rounds=62, batch=700, seed=5, log=True, first=40):
    """O: k p q show. dist(xy): distance from the path. near(k): has a fine shape. -> O with new places, and which ones were let fall."""
    work = pathlib.Path(work); work.mkdir(exist_ok=True); rng = np.random.default_rng(seed); d = dist(O['p'][:, :2]); dyn = np.flatnonzero(d < reach); fix = np.flatnonzero((d >= reach) & (d < reach + 1.3)); kinds = []
    cache = work / 'shapes.json'; key = hashlib.sha1((''.join(u for u, *_ in info) + open(HERE / 'shapes.py').read()).encode()).hexdigest(); C = json.loads(cache.read_text()) if cache.exists() else {}
    if C.get('key') != key:
        for (u, c, s, ro), L in zip(info, LODS):
            p = L[-2]; t, a, v = shape(p.V, p.F, s); m = float(np.clip(v * 210, .12, 38)); kinds.append(dict(h=np.round(a, 4).reshape(-1).tolist(), m=m, s=s) if t == 'hull' else dict(b=np.round(a, 4).tolist(), m=m, s=s))
        cache.write_text(json.dumps(dict(key=key, kinds=kinds)))
    else: kinds = C['kinds']
    sz = np.array([i[2] for i in info])[O['k']]; nk = np.array([near(k) for k in range(len(info))]); deep = np.flatnonzero((O['show'] > 1.6) & (d > reach + 5) & nk[O['k']]); rng.shuffle(deep); O = O.copy()
    # within reach only things that have a fine shape: the others change places with one as large from the middle
    bad = np.r_[dyn, fix]; bad = bad[~nk[O['k'][bad]]]; pool = deep[np.argsort(sz[deep], kind='stable')]; at = np.clip(np.searchsorted(sz[pool], sz[bad]) + rng.integers(-40, 40, len(bad)), 0, len(pool) - 1); used = np.zeros(len(pool), bool); sw = 0
    for b, a_ in zip(bad, at):
        while a_ < len(pool) - 1 and used[a_]: a_ += 1
        if used[a_]: continue
        used[a_] = True; c = pool[a_]; O['k'][b], O['k'][c] = O['k'][c], O['k'][b]; sw += 1
    deep = np.flatnonzero((O['show'] > 1.6) & (d > reach + 5) & nk[O['k']]); rng.shuffle(deep); sz = np.array([i[2] for i in info])[O['k']]; D1 = deep[(sz[deep] > .26) & (sz[deep] < 1.5)][:extra]; D2 = deep[(sz[deep] > .07) & (sz[deep] <= .26)][:small]; deep = np.r_[D1, D2]; print(sw, 'exchanged;', len(D1), 'large and', len(D2), 'small waiting'); ids = np.r_[dyn, fix]
    B = np.c_[O['k'][ids].astype('f4'), O['p'][ids], O['q'][ids], (np.arange(len(ids)) < len(dyn)).astype('f4')].astype('<f4'); X = np.c_[O['k'][deep].astype('f4'), O['q'][deep]].astype('<f4'); B.tofile(work / 'bodies.f32'); X.tofile(work / 'extras.f32'); (work / 'in.json').write_text(json.dumps(dict(kinds=kinds, path=[list(map(float, p)) for p in TR], reach=reach, tall=tall, rounds=rounds, batch=batch, first=first, small=len(D1), **geom)))
    r = subprocess.run(['node', '--max-old-space-size=5000', str(HERE / 'settle.mjs'), str(work)], stdout=None if log else subprocess.PIPE); assert r.returncode == 0; Z = np.fromfile(work / 'out.f32', '<f4').reshape(-1, 8); N = O.copy(); I = np.r_[ids, deep]; ok = Z[:, 0] > 0; mv = np.r_[np.ones(len(dyn), bool), np.zeros(len(fix), bool), np.ones(len(deep), bool)]; w = np.flatnonzero(ok & mv); N['p'][I[w]] = Z[w, 1:4]; N['q'][I[w]] = Z[w, 4:8]; N['show'][I[w]] = 0
    lost = np.flatnonzero(~ok & np.r_[np.ones(len(ids), bool), np.zeros(len(deep), bool)]); src = np.flatnonzero(O['show'] > 3); N['p'][I[lost]] = O['p'][rng.choice(src, len(lost))]; N['show'][I[lost]] = 9; print(f'{len(dyn)} let fall, {int((ok[len(ids):]).sum())} more brought to the banks, {len(lost)} swept inside'); f = np.zeros(len(O), bool); f[I[w]] = True; return N, f
