"""What the lamps of the building site throw on the white sheet at the end of the ballroom: the shadows of the heap that lies against it."""
import numpy as np, cv2, math
from .scene import Scene, WORK, mat4
from .mesh import Part, grid, smooth
from . import materials as MT
W, H, DY = 24.2, 16.0, -.5          # metres; the heap's y and the ballroom's differ by DY, so that the slit in the sheet and the way through the heap are the same

def picture(things, draft=False, density=42):
    """-> brightness on the back of the sheet, top row first, left is y = +12.1 (as one sees it from the room)"""
    z = np.load(things); P, Q, K = z['p'], z['q'], z['k']; X = 25.0; w = (P[:, 0] > X + .02) & (P[:, 0] < 47) & (P[:, 1] > -W / 2 - DY - 7) & (P[:, 1] < W / 2 - DY + 7); w &= ~((np.abs(P[:, 1] + DY + .2) < 3.4) & (P[:, 2] > 2.6 + .5 * np.abs(P[:, 1] + DY + .2)))          # no shadow where the woman walks
    P, Q, K = P[w].astype(float), Q[w].astype(float), K[w]; nV, nF = z['n1'][:, 0], z['n1'][:, 1]; oV, oF = np.r_[0, np.cumsum(nV)], np.r_[0, np.cumsum(nF)]; V_, F_ = z['V1'], z['F1']
    sc = Scene('sheetlight', density=density); sc.room('r', (24, -40, -2), (90, 40, 30)); MT.M('sheetback', None, 1, (.8, .8, .8), 1.0); MT.M('thing_', None, 1, (.42, .38, .34), .8)
    g = grid(lambda u, v: (X + 0 * u, -W / 2 - DY + W * u, H * v), 24, 16, 'sheetback', uv=False, bake='lm'); g.UV = None; g = smooth(g); g = g if g.N[:, 0].mean() > 0 else g.flip(); sc.add(g); sc.add(smooth(grid(lambda u, v: (X + 60 * u, -40 + 80 * v, -1.1 - .012 * 60 * u), 8, 8, 'thing_', uv=False, bake='none')))
    x, y, q_, w_ = Q.T; R = np.stack([np.stack([1 - 2 * (y * y + q_ * q_), 2 * (x * y - w_ * q_), 2 * (x * q_ + w_ * y)], -1), np.stack([2 * (x * y + w_ * q_), 1 - 2 * (x * x + q_ * q_), 2 * (y * q_ - w_ * x)], -1), np.stack([2 * (x * q_ - w_ * y), 2 * (y * q_ + w_ * x), 1 - 2 * (x * x + y * y)], -1)], 1); M = np.tile(np.eye(4), (len(P), 1, 1)); M[:, :3, :3] = R; M[:, :3, 3] = P
    for k in np.unique(K): p = Part(V_[oV[k]:oV[k + 1]].astype(float), F_[oF[k]:oF[k + 1]].astype(np.int64), 'thing_'); n = f'h{k}'; sc.kind(n, [smooth(p)], heap=1); sc.putmany(n, M[K == k])
    c = -DY + 1.5          # a floodlight on its cart straight behind, one from either side, and the glow of the others over the heap
    for (a, b, h), (ta, tb, th), e, r in (((41, c + 8.0, 12.2), (25, c + .5, 6.6), 1000, .22), ((44, c - 13, 14.0), (25, c - 2, 7.2), 900, .3), ((46, c + 19, 14.6), (25, c + 2, 7.8), 700, .3)): d = np.array([ta - a, tb - b, th - h], float); sc.spot((a, b, h), d / np.linalg.norm(d), (e, e, e), 58, 86, r=r, range=200)
    sc.sky = ((.55, .55, .55), (.75, .75, .75), (.05, .05, .05)); sc.light(spp=36 if draft else 196, ispp=1, cspp=0, bounces=1); w, h = sc.lmsize; E = np.fromfile(sc.tmp / 'lm0.E.f32', '<f4').reshape(h, w, 3).mean(2); p = sc.lmp[0]; A = np.c_[p.V[:, 1], p.V[:, 2], np.ones(len(p.V))]; m, *_ = np.linalg.lstsq(A, p.LUV * [w, h], rcond=None); hh, ww = int(H * density), int(W * density); Y = W / 2 - DY - (np.arange(ww) + .5) / density; Z = H - (np.arange(hh) + .5) / density; YY, ZZ = np.meshgrid(Y, Z); q = np.stack([YY, ZZ, np.ones_like(YY)], -1) @ m; return cv2.remap(E, (q[..., 0] - .5).astype(np.float32), (q[..., 1] - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

if __name__ == '__main__':
    import sys, pathlib; I = picture(sys.argv[1], '--draft' in sys.argv); np.save(WORK / 'hang/sheet.npy', I); print(I.shape, np.percentile(I, [1, 10, 50, 90, 99]).round(2)); cv2.imwrite(str(WORK / 'hang/sheet.jpg'), np.clip((I / np.percentile(I, 99)) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8))
