"""A box of tissues with a camera in it, and a clock that is one. Every clock in the house has stopped at the minute the recording does not have."""
import math, numpy as np
from .mesh import *; from .materials import M
M('tissuecard', 'damask', .30, (1.75, 2.10, 2.40), .62, nrm=.10); M('lens', None, 1, (.010, .010, .014), .05, coat=1.0)
MIN, HOUR = math.radians(59 * 6), math.radians((11 + 59 / 60) * 30); W, D, H = .115, .06, .072; CX, CZ = -.088, .044
def _oval(a, b, n, p=2.4): t = np.arange(n) * math.tau / n; return np.c_[a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p), b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / p)]
def _ply(nu, nv, s=0.0, k=1.0, back=0.0):
    """One sheet pulled half out: pinched where it leaves the box, then opening, with a corner up and a corner down."""
    def f(u, v):
        t = 2 * u - 1; x = t * (.022 + .031 * v ** .75) * k + .004 * np.sin(3 * t + s) * v; tall = .058 + .034 * np.exp(-((t - .22 + .3 * s) / .42) ** 2) - .016 * np.abs(t) ** 3; z = H - .008 + v * tall * k - .020 * v ** 2 * np.clip(-t, 0, 1) ** 2
        y = (.0052 + .0095 * v) * np.sin(2.15 * math.pi * t + .5 + s) + .013 * v ** 2 * (.4 + np.clip(-t, 0, 1)) - .004 * v + .0011 * v * np.sin(19 * t + 6 * v + 5 * s) + .0007 * np.sin(37 * t * v + s) + back; return x, y, z
    g = grid(f, nu, nv, 'tissue', uv=False); g.UV = None; return smooth(g, 80)
def tissues(level=0, front=1):
    """level 0 is for holding your face to; 1 to 3 are for further off. front: which long side the camera looks out of, +y or -y."""
    if level >= 2:
        n = {2: (3, 2), 3: (1, 1)}[level]; r = {2: .0068, 3: .0076}[level]; g = grid(lambda u, v: ((u - .5) * .085 * (1 + .9 * v), (np.sin(u * 7) * .016 + .012 * np.sin(v * 5)) * (.3 + v), .070 + v * (.085 + .018 * np.sin(u * 5 + 1))), *n, 'tissue', uv=False); g.UV = None; P = [box(-W, -D, 0, W, D, H, 'tissuecard'), smooth(g, 70), box(CX - r, D + .0005, CZ - r, CX + r, D + .004, CZ + r, 'ledfloat', skip='yzZxX')]
    elif level == 1: s = _oval(.066, .021, 16); P = [box(-W, -D, 0, W, D, H, 'tissuecard', .0035), polygon([s], H + .0004, 'void'), _ply(12, 6), sphere(.0038, 8, 5, 'ledfloat').move(CX + .013, D + .0012, CZ), box(CX - .0050, D + .0004, CZ - .0050, CX + .0050, D + .0016, CZ + .0050, 'lens', skip='y')]
    else:
        b = .0035; s = _oval(.066, .021, 36); n = len(s); i = np.arange(n); j = (i + 1) % n; ring = Part(np.r_[np.c_[s, np.full(n, H)], np.c_[s * .985, np.full(n, H - .009)]], np.r_[np.c_[i, j + n, i + n], np.c_[i, j, j + n]], 'tissuecard'); P = [box(-W, -D, 0, W, D, H, 'tissuecard', b, skip='Z'), polygon([[(-W + b, -D + b), (W - b, -D + b), (W - b, D - b), (-W + b, D - b)], s], H, 'tissuecard'), smooth(ring, 50), polygon([s * .985], H - .009, 'void'), _ply(24, 14), _ply(15, 9, .9, .80, -.006)]
        P += [lathe([(.0070, 0), (.0070, .0012), (.0062, .0018), (.0050, .0014), (.0046, .0004)], 18, 'plastic_black').rot('x', -math.pi / 2).move(CX, D, CZ), lathe([(.0047, .0004), (.0040, .0013), (.0022, .0019), (0, .0021)], 14, 'lens', angle=80).rot('x', -math.pi / 2).move(CX, D, CZ), sphere(.0024, 8, 6, 'ledfloat').move(CX + .013, D + .0006, CZ), sphere(.0007, 6, 4, 'ledfloat').move(CX + .0017, D + .0016, CZ + .0012)]          # and its light in the glass
    if front < 0: P = [p.rot('z', math.pi) for p in P]
    return P
def hands(L, w, z, up=1): # up=1: seen from +y with +x to the left; the angle runs clockwise for whoever looks
    out = []
    for a, l, t, y in ((HOUR, .52 * L, 1.5 * w, z), (MIN, .80 * L, w, z + .0012)):
        q = box(-t, y, -.10 * L, t, y + .0010, l, 'label'); c, s = math.cos(a), math.sin(a); V = q.V.copy(); q.V[:, 0], q.V[:, 2] = V[:, 0] * c - V[:, 2] * s, V[:, 0] * s + V[:, 2] * c; out.append(flat(q))
    return out
def clock(level=0):
    """On the wall, facing +y, .30 across."""
    n = (40, 16, 8)[level]; P = [lathe([(0, 0), (.13, 0), (.146, .006), (.15, .014), (.15, .030), (.147, .038), (.139, .042), (.133, .040), (.130, .034), (0, .034)], n, 'chrome' if level < 2 else 'plastic_white').rot('x', -math.pi / 2), lathe([(0, .0345), (.129, .0345)], n, 'clockface').flip().rot('x', -math.pi / 2)] + hands(.128, .0032 if level == 0 else .0042, .0362)
    if level < 2:
        for k in range(60 if level == 0 else 12):
            five = k % 5 == 0 if level == 0 else True
            if k == (30 if level == 0 else 6): continue
            a = k * math.tau / (60 if level == 0 else 12); r0, r1, t = (.106 if (k % 15 if level == 0 else k % 3) == 0 else .111, .121, .0024) if five else (.117, .121, .0008); q = box(-t, .0347, r0, t, .0353, r1, 'label', skip='yxX'); c, s = math.cos(a), math.sin(a); V = q.V.copy(); q.V[:, 0], q.V[:, 2] = V[:, 0] * c - V[:, 2] * s, V[:, 0] * s + V[:, 2] * c; P.append(flat(q))
    if level == 0: P += [lathe([(.0068, 0), (.0068, .0010), (.0050, .0014), (.0046, .0004)], 16, 'plastic_black').rot('x', -math.pi / 2).move(0, .0345, -.112), lathe([(.0047, .0004), (.0030, .0016), (0, .0021)], 12, 'lens', angle=80).rot('x', -math.pi / 2).move(0, .0345, -.112), sphere(.0024, 8, 6, 'ledfloat').move(-.012, .0352, -.112), sphere(.0007, 6, 4, 'ledfloat').move(-.0016, .0362, -.1108), lathe([(.006, .0362), (.006, .0385), (0, .0385)], 14, 'label').rot('x', -math.pi / 2)]
    else: r = (.0052, .0066)[level - 1]; P.append(box(-r, .036, -.112 - r, r, .040, -.112 + r, 'ledfloat', skip='yzZxX'))
    return P
