"""Trees in winter: trunk, limbs and twigs, no leaves."""
import math
import numpy as np
from .mesh import *

def bare(seed=0, H=17.0, spread=.52, r0=.42, droop=.0, levels=6):
    """-> [parts for three distances], twig tips."""
    rng = np.random.default_rng(seed); B = []; tips = []
    def grow(p, d, L, r, k, ph):
        n = max(3, int(4 + L * .9)); P = [p]; D = d.copy(); q = p.copy()
        for i in range(n): D = unit(D + rng.normal(0, .10 + .035 * k, 3) + np.array([0, 0, (.10 if k < 3 else .03) - droop * k * .05])); q = q + D * L / n; P.append(q.copy())
        P = np.array(P); r1 = r * (.62 if k else .70); B.append((k, P, np.linspace(r, r1, n + 1)))
        if k >= levels: tips.append(P[-1]); return
        m = {0: 4, 1: 4, 2: 3, 3: 3, 4: 3, 5: 2}.get(k, 2); lo = .55 if k == 0 else .32
        for j in range(m):
            t = 1.0 if j == 0 else rng.uniform(lo, .97); i = min(n - 1, int(t * n)); a = P[i] + (P[i + 1] - P[i]) * (t * n - i) if i < n else P[-1]; base = unit(P[min(i + 1, n)] - P[max(i - 1, 0)]); ang = rng.uniform(.18, .38) if j == 0 else rng.uniform(.62, 1.05) * (spread / .52); az = ph + j * 2.399 + rng.normal(0, .3); u = unit(np.cross(base, [0, 0, 1.0] if abs(base[2]) < .95 else [1.0, 0, 0])); v = np.cross(base, u); nd = unit(base * math.cos(ang) + (u * math.cos(az) + v * math.sin(az)) * math.sin(ang)); grow(a, nd, L * rng.uniform(.58, .80) * (1.0 if j else .92), r1 * (.80 if j == 0 else rng.uniform(.42, .62)) if k else r1 * (.8 if j == 0 else rng.uniform(.5, .7)), k + 1, az)
    grow(np.zeros(3), np.array([rng.normal(0, .04), rng.normal(0, .04), 1.0]), H * .30, r0, 0, rng.uniform(0, 6))
    def build(maxk, segs, step=1, fat=1.0):
        P = []
        for k, p, r in B:
            if k > maxk: continue
            s = max(3, segs - k); q = np.r_[p[:-1:step], p[-1:]] if step > 1 else p; w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(r)), r); P.append(tube(q, np.maximum(w, .010) * (fat if k > 2 else 1), s, 'bark', caps=False))
        return join(P, 'bark')
    root = lathe([(r0 * 1.9, -.3), (r0 * 1.5, .0), (r0 * 1.12, .35), (r0 * .98, .8)], 9, 'bark'); return [[build(levels, 6), root], [build(levels - 1, 3, 3, 1.8), root.copy()], [build(levels - 2, 3, 6, 2.6)]], np.array(tips)
