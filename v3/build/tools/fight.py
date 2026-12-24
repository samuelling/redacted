"""Finds surfaces that lie in one another in a finished place and would flicker: looks about from where people can stand and asks for two faces, facing the same way, closer together than 1.2 mm.

    python v3/build/tools/fight.py wing,west 4000"""
import sys
import numpy as np
import backs as B


def run(name, N):
    P = B.Place(name); G = list(P.tris()); T = np.concatenate([t for _, t in G]); lab = np.repeat(np.arange(len(G)), [len(t) for _, t in G]); ray = B.crossed(T); r = np.random.default_rng(3); E = P.eyes(N); n = len(E)
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); a = r.uniform(0, 2 * np.pi, n); e = np.radians(np.clip(r.normal(-6, 20, n), -60, 50)); D = np.c_[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]; H = {}
    for o, d in zip(E, D):
        t, w = ray(o, d); f = (t < 14) & ((nn[w] @ d) < 0); t, w = t[f], w[f]
        if len(t) < 2: continue
        k = np.argsort(t)[:2]; (t0, t1), (i, j) = t[k], w[k]; c = -float(nn[i] @ d)
        if (t1 - t0) * c < .0012 and nn[i] @ nn[j] > .995: H.setdefault(tuple(sorted((G[lab[i]][0]['mat'], G[lab[j]][0]['mat']))), {}).setdefault(tuple(np.round(o + d * t0).astype(int)), ((o + d * t0).round(2).tolist(), round((t1 - t0) * c * 1000, 2)))
    print('==', name, n, 'looks', flush=True)
    for m, v in sorted(H.items(), key=lambda x: -len(x[1]))[:12]: print('   ', m, len(v), 'e.g.', *list(v.values())[:3])


for z in sys.argv[1].split(','): run(z, int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
