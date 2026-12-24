"""Finds loose things whose coarse shapes, the ones shown from afar, face the wrong way: they turn black or vanish as one walks off.

    python v3/build/tools/lods.py            all places"""
import os, sys
import numpy as np
import backs as B


def out(P, L, c):
    """How far the faces look outwards: the sum of area times how far off the middle they are, along the way they face."""
    S = {}
    for g in L:
        v = P.get(g['p']).astype(float)[:, :3] * g['q'][3] + np.array(g['q'][:3]); T = v[P.get(g['i']).reshape(-1, 3).astype(int)]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) / 2; a = np.linalg.norm(n, axis=1); up = n[:, 2] > .9 * a
        S.setdefault(g['mat'], np.zeros(4)); S[g['mat']] += ((n * (T.mean(1) - c)).sum(), a.sum(), (n[:, 2] * up).sum(), (-n[:, 2] * (n[:, 2] < -.9 * a)).sum())
    return S


for z in (sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(d for d in os.listdir(B.DATA) if (B.DATA / d / 'zone.json').exists())):
    P = B.Place(z); bad = []
    for k, K in P.J.get('kinds', {}).items():
        try: S = [out(P, L, np.array(K['c'])) for L in K['lods']]
        except Exception as e: bad.append((k, 'unread', repr(e)[:60])); continue
        t0 = sum(s[0] for s in S[0].values()); u0 = sum(s[2] for s in S[0].values()); two = lambda m: P.J['mats'][m].get('two')
        for i, L in enumerate(S[1:], 1):
            if all(two(m) for m in L): continue
            t, u, d = sum(s[0] for s in L.values()), sum(s[2] for s in L.values()), sum(s[3] for s in L.values())
            if t < 0 < t0 or (u0 > .02 and u < .15 * u0): bad.append((k, i, f'outwards {t0:.3f} -> {t:.3f}', f'facing up {u0:.3f} -> {u:.3f} m2', 'x%d' % K['n']))
    print('==', z, len(P.J.get('kinds', {})), 'kinds;', len(bad), 'to look at', flush=True); [print('    ', *b) for b in bad]
