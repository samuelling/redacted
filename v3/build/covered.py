"""What stands in the room with the scenic paper: three rows of chairs set out before the painter, as for people who came to watch, under one white sheet that falls to the floor.
The sheet is a membrane over their backs and seats: it sags between what holds it up, falls steeply outside, and gathers into folds on the way down. Kept as a part in work/zones/covered.pkl.      python covered.py"""
import sys, math, pathlib, pickle, time; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from lib.mesh import *; from lib.scene import WORK
rng = np.random.default_rng(24); PX, PY, NX, NY = .61, .86, 4, 3; DX = .0125; HX, HY = 1.85, 1.95          # they look along +y
SAG, FALL = 6.2, 15.0          # how slack it hangs between them, and how steeply outside (1 / metre)
def pile(): return [((i - (NX - 1) / 2) * PX + rng.normal(0, .014), (j - (NY - 1) / 2) * PY + rng.normal(0, .018), rng.normal(0, .045)) for i in range(NX) for j in range(NY)]
if __name__ == '__main__':
    t0 = time.time(); L = pile(); x = np.arange(-HX, HX + 1e-6, DX); y = np.arange(-HY, HY + 1e-6, DX); X, Y = np.meshgrid(x, y); O = np.zeros_like(X); body = np.zeros(X.shape, bool)
    for cx, cy, a in L:
        u, v = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a); seat = (np.abs(u) < .205) & (v > -.24) & (v < .215); back = (np.abs(u) < .195) & (np.abs(v + .252) < .016)
        O[seat] = np.maximum(O[seat], .478 + .012 * np.cos(u[seat] * 6)); O[back] = np.maximum(O[back], .935 + .010 * np.cos(u[back] * 8)); body |= seat | back
    from scipy.ndimage import binary_closing, binary_erosion; k = int(.34 / DX); pad = np.pad(body, k + 2); hull = binary_closing(pad, np.hypot(*np.mgrid[-k:k + 1, -k:k + 1]) <= k)[k + 2:-k - 2, k + 2:-k - 2]; w = np.where(gaussian_filter(hull.astype(float), .03 / DX) > .5, SAG, FALL); w = gaussian_filter(w, .02 / DX)
    h = np.where(hull, .7, 0.); c = w * DX * DX / 4; R = (np.add.outer(np.arange(len(y)), np.arange(len(x))) % 2).astype(bool); om = 1.93
    for it in range(2600):
        for m in (R, ~R):
            n = np.zeros_like(h); n[1:-1, 1:-1] = (h[:-2, 1:-1] + h[2:, 1:-1] + h[1:-1, :-2] + h[1:-1, 2:]) / 4; g = h + om * (n - c - h); h = np.where(m, np.maximum(g, O), h); h[[0, -1]] = 0; h[:, [0, -1]] = 0
    h = np.maximum(gaussian_filter(h, .011 / DX), h - .004); print('membrane', round(time.time() - t0, 1), 's', h.max().round(3))
    # on the way down it gathers: folds that stand out from the edge, deeper towards the floor
    D, (iy, ix) = distance_transform_edt(~hull, return_indices=True); D *= DX; ex, ey = x[ix], y[iy]; gx, gy = np.gradient(gaussian_filter(D, .05 / DX), DX)[::-1]; q = np.maximum(np.hypot(gx, gy), 1e-6); gx, gy = gx / q, gy / q; th = np.arctan2(ey / 1.35, ex / 1.15); per = 7.2; s = th / math.tau * per
    P = np.zeros_like(h)
    for n_, a in zip((19, 23, 29, 36, 47), (.9, 1, .8, .5, .3)): P += a * np.sin(n_ * th + rng.uniform(0, 6.28) + .9 * np.sin(3 * th + rng.uniform(0, 6.28)))
    P = P / np.abs(P).max(); P = np.sign(P) * np.abs(P) ** .8; edge = map_coordinates(h, [iy.ravel(), ix.ravel()], order=1).reshape(h.shape); t = np.clip(1 - h / np.maximum(edge, .05), 0, 1) * np.clip(D / .05, 0, 1); A = .085 * t ** 1.15; Xd, Yd = X + gx * (A * P + .02 * t), Y + gy * (A * P + .02 * t)
    Z = h + .0035 * np.maximum(0, gaussian_filter(rng.normal(0, 1, h.shape), .10 / DX) * 26) * (h > .01) + np.where(h < .02, .004 + .020 * np.clip(P, 0, 1) * np.clip(1 - (D - .30) / .2, 0, 1), 0) * (D > .1)
    # its hem: cut along a line, a little beyond where it meets the floor
    reach = np.sqrt(2 * np.maximum(edge, .05) / FALL); reach = gaussian_filter(reach, .06 / DX); cut = (D - reach - .035 - .018 * np.sin(5 * th + 1.3) - .010 * np.sin(13 * th)).ravel(); V = np.c_[Xd.ravel(), Yd.ravel(), np.maximum(Z, .004).ravel()]; ny, nx_ = h.shape; I = np.arange(ny * nx_).reshape(ny, nx_); a_, b_, c_, d_ = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); F = np.concatenate([np.c_[a_, b_, c_], np.c_[a_, c_, d_]]); o = cut[F] < 0; F, o = F[o.any(1)], o[o.any(1)]; new = {}; extra = []; out = [F[o.all(1)]]
    def on(i, j):
        k = (min(i, j), max(i, j))
        if k not in new: t_ = cut[i] / (cut[i] - cut[j]); new[k] = len(V) + len(extra); extra.append(V[i] + (V[j] - V[i]) * t_)
        return new[k]
    for f, q_ in zip(F[~o.all(1)], o[~o.all(1)]):
        n = int(q_.sum()); r_ = int(np.flatnonzero(q_)[0]) if n == 1 else (int(np.flatnonzero(~q_)[0]) + 1) % 3; i, j, k = (int(f[(r_ + e) % 3]) for e in range(3))
        out.append([[i, on(i, j), on(i, k)]] if n == 1 else [[i, j, on(j, k)], [i, on(j, k), on(i, k)]])
    V = np.concatenate([V, extra]); F = np.concatenate(out).astype(int); u, F = np.unique(F, return_inverse=True); Q = Part(V[u], F.reshape(-1, 3), 'dust_cloth'); Q.UV = None
    bpy.ops.wm.read_factory_settings(use_empty=True); ob = bpy.data.objects.new('g', to_blender(Q, 'g')); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = 24000 / len(Q.F); dg = bpy.context.evaluated_depsgraph_get()
    r = from_blender(ob.evaluated_get(dg).to_mesh(), 'dust_cloth', uv=False); r.UV = None; r = smooth(r, 180); r = r if r.N[:, 2].mean() > 0 else smooth(r.flip(), 180); print('sheet', len(r.F), r.V.min(0).round(2), r.V.max(0).round(2)); pickle.dump(dict(sheet=r, pile=L), open(WORK / 'zones/covered.pkl', 'wb')); print(round(time.time() - t0), 's')
