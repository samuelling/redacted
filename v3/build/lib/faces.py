"""A plain face, nobody's: the front of the average head, as a shell. Seen from behind it is hollow."""
import sys, pathlib; import numpy as np
from .mesh import *
def shell(seed=0):
    import people as K
    rng = np.random.default_rng(seed); w = rng.uniform(.2, .8); a = rng.uniform(.0, .5); V = K.shape('female', {('young', 'averagemuscle-averageweight'): w * (1 - a) + .0, ('old', 'averagemuscle-averageweight'): w * a}); V2 = K.shape('male', {('young', 'averagemuscle-averageweight'): (1 - a), ('old', 'averagemuscle-averageweight'): a}); V = V * 1.0 if False else (V2 * (1 - w) + K.shape('female', {('young', 'averagemuscle-averageweight'): 1 - a, ('old', 'averagemuscle-averageweight'): a}) * w); J, _ = K.joints(V); P = V[:K.NBODY]; F = K.BT; hd = K.W[:K.NBODY, K.BI['Head']] > .5; top = P[hd][:, 1].max(); ch = P[hd & (P[:, 2] > P[hd][:, 2].max() - .06)][:, 1].min(); c = np.array([0, ch + (top - ch) * .46, 0]); zf = P[hd][:, 2].max(); zb = P[hd][:, 2].min(); q = (P - c) / [.074, (top - ch) * .53, 1]; ok = hd & (P[:, 2] > zb + (zf - zb) * .52) & (q[:, 0] ** 2 + q[:, 1] ** 2 < 1.0); n = unit(face_normals(P, F)); f = F[ok[F].all(1)]
    # only what can be seen from the front
    u, inv = np.unique(f, return_inverse=True); m = Part(P[u], inv.reshape(-1, 3), 'mask'); fn = unit(face_normals(m.V, m.F)); keep = fn[:, 2] > -.05; m.F = m.F[keep]; m = weld(m, 1e-5); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(m.V),) * 2), directed=False); big = np.bincount(l[m.F[:, 0]]).argmax(); m.F = m.F[l[m.F[:, 0]] == big]; m = weld(m, 1e-5); m.V = m.V - c; m.V[:, 2] -= m.V[:, 2].min(); s = .235 / np.ptp(m.V[:, 1]); m.V *= s
    # x right, y up, nose towards +z -> stand it on a wall: x along, z up, nose along -y (into the wall), hollow side out
    m.V = np.c_[m.V[:, 0], -m.V[:, 2], m.V[:, 1]]; return m
