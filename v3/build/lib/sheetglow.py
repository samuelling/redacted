"""What shows on the white sheet from outside: the warm light of 417 lamps, the furniture that hangs before them, and whoever stands close to it."""
import pickle, numpy as np, cv2, math
from .scene import WORK
from . import hang as HG, cast
DY = -.5; R = 90          # the ballroom's y less the heap's (lib/sheetlight.py); grains to the metre
def picture(sc, y0, y1, z0, z1):
    H = HG.W; L, _ = pickle.load(open(H / 'layout.pkl', 'rb')); P = HG.shapes(); w, h = int((y1 - y0) * R), int((z1 - z0) * R); pt = lambda y, z: np.stack([(y - DY - y0) * R, (z1 - z) * R], -1); G = np.full((h, w), .16, np.float32); import json; META = {}
    for t in L:          # the lamps, each a soft spot that is the wider the farther off it hangs
        k = str(t['src'])
        if k not in META: META[k] = json.loads(str(np.load(H / f'fine/{k}.npz')['meta']))['bulb']
        b = META[k]
        if not b or t['p'][0] < 27: continue
        d = HG.X1 - t['p'][0] - b[0]; s = (.22 + .16 * d) * R; q = pt(t['p'][1] + b[1], t['p'][2] + b[2])
        if -3 * s < q[0] < w + 3 * s and -3 * s < q[1] < h + 3 * s: yy, xx = np.ogrid[0:h, 0:w]; G += .62 * (2.6 / (1.4 + d)) ** 1.2 * np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (2 * s * s)).astype(np.float32)
    G = np.minimum(G, 1.6)
    for x_, near in ((33, 0), (35, 0), (36.5, 0), (37.7, 0), (38.7, 0), (41, 0)):          # what hangs in front of them, the farthest first, each lot blurred by its distance
        m = np.zeros((h, w), np.uint8); d = HG.X1 - x_
        for t in L:
            if not x_ - 1.2 < t['p'][0] <= x_ + 1.2 or t['p'][2] > z1 + .5: continue
            q = P[(t['kind'], t['src'])]; T = np.round(pt(q['V'][:, 1] + t['p'][1], q['V'][:, 2] + t['p'][2])[q['F']] * 8).astype(np.int32); [cv2.fillConvexPoly(m, a, 255, cv2.LINE_AA, 3) for a in T]
        G *= 1 - .62 * cv2.GaussianBlur(m, (0, 0), max(1.2, .017 * d * R)).astype(np.float32) / 255
    m = np.zeros((h, w), np.uint8)
    for b, c, y, f in (('f_slacks', 'stand1', .7, 0), ('m_heavy', 'wait4', -3.6, 0), ('m_service', 'door', 4.75, 0), ('f_wavy', 'stand0', -1.7, 5), ('m_suit', 'phone', 2.0, 9)): p = cast.posed(b, c, f); T = np.round(pt(p.V[:, 1] * .6 + p.V[:, 0] * .8 + y, p.V[:, 2])[p.F] * 8).astype(np.int32); [cv2.fillConvexPoly(m, a, 255, cv2.LINE_AA, 3) for a in T]
    G *= 1 - .88 * cv2.GaussianBlur(m, (0, 0), 2.6).astype(np.float32) / 255; G *= np.clip(1.05 - .12 * np.abs(np.linspace(-1, 1, w))[None] ** 2, 0, 1); a = np.clip((G / 1.6) ** .5 * 255 + np.random.default_rng(1).random(G.shape), 0, 255).astype(np.uint8); a = cv2.merge([a, a, a]); sc.out.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(sc.out / 'glow.webp'), a, [cv2.IMWRITE_WEBP_QUALITY, 88]); cv2.imwrite(str(sc.out / 'glow_s.webp'), cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86]); sc.extra['glow'] = [round(v, 3) for v in (y0, y1, z0, z1)]
    return lambda a0, a1, b0, b1: float(G[int(max(0, (z1 - b1) * R)):int(max(1, (z1 - b0) * R)), int(max(0, (a0 - y0) * R)):int((a1 - y0) * R)].mean())
