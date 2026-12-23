"""The outside of the house: its windows, each lit by whatever is going on behind it."""
import math, numpy as np
from .mesh import *; from . import drawn
from .materials import M as mk
mk('win_amber', None, 1, (.9, .8, .6), .4, 0, emit=(1.75, 1.10, .50), flags=2); mk('win_red', None, 1, (.6, .1, .1), .4, 0, emit=(1.35, .055, .030), flags=2); mk('win_slips', None, 1, (.8, .4, .45), .4, 0, emit=(.95, .24, .27), flags=2); mk('win_towels', None, 1, (.8, .8, .8), .4, 0, emit=(.62, .66, .65), flags=2); mk('win_blue', None, 1, (.1, .2, .7), .4, 0, emit=(.10, .30, 1.85), flags=2); mk('win_dark', None, 1, (.02, .03, .03), .1, 0, emit=(.006, .016, .010), coat=1.0); mk('win_cold', None, 1, (.8, .85, .9), .4, 0, emit=(1.55, 1.68, 1.78), flags=2); mk('win_same', None, 1, (.9, .7, .6), .4, 0, emit=(1.12, .66, .47), flags=2); mk('win_dim', None, 1, (.9, .8, .6), .4, 0, emit=(.30, .19, .095), flags=2)
def pane(c, n, w, z0, z1, mat, rows=6, cols=3, out=.02):
    """Glass and its bars; c the middle of the wall, n the way it faces."""
    n = np.array([n[0], n[1]], float); n /= np.linalg.norm(n); d = np.array([n[1], -n[0]]); P = lambda s, o, z: (c[0] + d[0] * s + n[0] * o, c[1] + d[1] * s + n[1] * o, z); M = np.eye(4); M[:3, 0] = [d[0], d[1], 0]; M[:3, 1] = [n[0], n[1], 0]; M[:3, 3] = [c[0], c[1], 0]; h = w / 2; q = quad(P(h, out, z0), P(-h, out, z0), P(-h, out, z1), P(h, out, z1), mat, bake='vtx'); fn = face_normals(q.V, q.F).sum(0); q = flat(q if np.dot(fn[:2], n) > 0 else q.flip()); B = []
    bars = [(-h + w * k / cols, .016) for k in range(1, cols)]; B += [box(s - r, out, z0, s + r, out + .035, z1, 'trim', skip='yzZ', bake='vtx') for s, r in bars]; B += [box(-h, out, z - r, h, out + (.05 if r > .02 else .034), z + r, 'trim', skip='yxX', bake='vtx') for z, r in [(z0 + (z1 - z0) * k / rows, .034 if k * 2 == rows else .015) for k in range(1, rows)]]; B += [box(-h, out, z0, -h + .05, out + .05, z1, 'trim', skip='y', bake='vtx'), box(h - .05, out, z0, h, out + .05, z1, 'trim', skip='y', bake='vtx'), box(-h, out, z1 - .05, h, out + .05, z1, 'trim', skip='y', bake='vtx'), box(-h, out, z0, h, out + .06, z0 + .06, 'trim', skip='y', bake='vtx')]
    if np.linalg.det(M[:3, :3]) < 0: M[:3, 0] *= -1
    return [q] + [b.xf(M) for b in B]
def find(T, w=(1.35, 1.7), h=(2.7, 3.8), z=(.6, 10)):
    """Flat upright panels of a window's size: [(centre, normal, width, z0, z1)]"""
    p = weld(Part(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)), 2e-3); fn = face_normals(p.V, p.F); A = np.linalg.norm(fn, axis=1) / 2; l = drawn.patches(p.V, p.F); out = []; order = np.argsort(l, kind='stable'); b = np.flatnonzero(np.r_[True, np.diff(l[order]) > 0, True])
    for i in range(len(b) - 1):
        k = order[b[i]:b[i + 1]]; ar = A[k].sum()
        if not 2.5 < ar < 7: continue
        v = p.V[p.F[k]].reshape(-1, 3); lo, hi = v.min(0), v.max(0); ww = math.hypot(hi[0] - lo[0], hi[1] - lo[1]); n = fn[k].sum(0); n /= np.linalg.norm(n)
        if w[0] < ww < w[1] and h[0] < hi[2] - lo[2] < h[1] and abs(n[2]) < .1 and lo[2] > z[0] and hi[2] < z[1] and ar > .8 * ww * (hi[2] - lo[2]): out.append((((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2), n[:2], ww, lo[2], hi[2]))
    return out

def uplights(sc, W, gz, off=1.65, aim=8.2, I=95, keep=lambda x, y: True, lift=.28, a0=13, a1=27):
    """Small lamps in the ground close to the wall, one between every two windows, shining up it."""
    G = {}
    for c, n, *_ in W: n = np.array(n, float); n /= np.linalg.norm(n); G.setdefault((round(n[0], 1), round(n[1], 1), round(float(np.dot(c, n)) * 2)), []).append((float(np.dot(c, (n[1], -n[0]))), np.array(c, float), n))
    k = 0
    for L in G.values():
        L.sort(key=lambda q: q[0]); t = [q[0] for q in L]; n = L[0][2]; d = np.array([n[1], -n[0]]); o = L[0][1] - d * t[0]
        gap = min([b - a for a, b in zip(t, t[1:])], default=3.6); at = [t[0] - gap / 2] + [(a + b) / 2 for a, b in zip(t, t[1:]) if b - a < 6.5] + [t[-1] + gap / 2]
        for s in at:
            p = o + d * s + n * off
            if keep(*p): d_ = np.array([-n[0] * off, -n[1] * off, aim]); sc.spot((p[0], p[1], gz + lift), d_ / np.linalg.norm(d_), (I, I * .94, I * .84), a0, a1, r=.07, range=26, glow=.003); k += 1          # of unit length, or the beam is no beam
    print('uplights', k)
