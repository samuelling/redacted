"""The fittings of an exhibition: a black rail under the ceiling with lamps on it, a guard's chair, a line of tape."""
import math, numpy as np
from .mesh import *
from .materials import M as mk
def _mats():
    mk('rail', None, 1, (.012, .012, .013), .42, .2); mk('lens', None, 1, (1, 1, 1), 1, 0, emit=(9.0, 8.4, 7.4), flags=2)
def rail(sc, pts, z, ceil, room, closed=True):
    """a square black rail through the points, hung on wires"""
    _mats(); P = [np.array(p, float) for p in pts]; n = len(P); L = []
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; d = (b - a) / np.linalg.norm(b - a); w = .018; m = np.array([-d[1], d[0]]) * w; e = d * w; q = [a - e - m, b + e - m, b + e + m, a - e + m]; V = np.array([[*p, h] for h in (z, z + .034) for p in q]); F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [f for k in range(4) for f in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]; L.append(flat(Part(V, np.array(F), 'rail')))
        k = max(1, int(np.linalg.norm(b - a) / 2.2))
        for j in range(k): c = a + (b - a) * (j + .5) / k; L.append(tube([(*c, z + .03), (*c, ceil)], .0022, 4, 'rail', caps=False))
    for p in L: p.bake = 'vtx'
    sc.add([p if p.N is not None else smooth(p) for p in L], room)
def head(sc, at, to, k, room, c=(1.0, .975, .93), inner=17, outer=27, r=.05):
    """one lamp on the rail: at (on the rail), pointed at to; k: how strong"""
    _mats(); at, to = np.array(at, float), np.array(to, float); o = at - [0, 0, .11]; d = to - o; d /= np.linalg.norm(d); a = math.atan2(d[1], d[0]); e = math.asin(-d[2]); R = lambda p: p.rot('y', e).rot('z', a).move(*o)          # along +x, then tipped down, then turned
    body = lathe([(0, -.085), (.040, -.085), (.044, -.080), (.044, .078), (.040, .080), (.038, .076), (.036, .058)], 18, 'rail').rot('y', math.pi / 2); lens = lathe([(0, .056), (.036, .058)], 18, 'lens').rot('y', math.pi / 2)
    P = [R(smooth(body, 40)), R(smooth(lens, 40)), box(o[0] - .009, o[1] - .009, o[2] + .02, o[0] + .009, o[1] + .009, at[2] + .004, 'rail'), box(at[0] - .02, at[1] - .02, at[2] - .016, at[0] + .02, at[1] + .02, at[2] + .002, 'rail')]
    for p in P: p.bake = 'vtx'
    sc.add([p if p.N is not None else smooth(p, 30) for p in P], room); q = o + d * .09; sc.spot(tuple(q), tuple(d), tuple(k * v for v in c), inner, outer, r=r, range=30)
def ladder(x, y, r, h=2.35, mat='case_'):
    """an aluminium stepladder"""
    mk('case_', None, 1, (.62, .63, .64), .35, .8); P = []; rail = lambda sx, s, z0, z1: tube([(sx * (.26 - .07 * z / h), s * (.52 * (1 - z / h) + .03), z) for z in (z0, z1)], .020, 7, mat, bake='vtx')
    for s in (-1, 1): P += [rail(sx, s, 0, h) for sx in (-1, 1)] + [box(-.26 + .07 * z / h, s * (.52 * (1 - z / h) + .03) - .045, z - .012, .26 - .07 * z / h, s * (.52 * (1 - z / h) + .03) + .045, z + .012, mat, bake='vtx') for z in np.arange(.28, h - .05, .28) if s < 0]
    P.append(box(-.20, -.10, h - .02, .20, .10, h + .02, mat, .005, bake='vtx')); return [smooth(p.rot('z', r).move(x, y, 0)) for p in P]
