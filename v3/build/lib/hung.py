"""Pieces the libraries lack, and the ones made for the ballroom: the thin white four-poster of the guest rooms, flat televisions, rolled carpets.
Each gives a list of (Part, dict(code, color, rough, metal, img)); front to -y, standing on z = 0, in metres."""
import math
import numpy as np, cv2
from .mesh import box, tube, lathe, Part, smooth, flat, grid
CODE = dict(plain=0, wood=1, cloth=2, leather=3, metal=4, gilt=5, shade=6, bulb=7, mirror=8, glass=9, plain_=10, wood_=11, cloth_=12, under=13)
WHITE = dict(code='plain', color=(.86, .855, .83), rough=.45, metal=0); LINEN = dict(code='cloth_', color=(.90, .89, .86), rough=.95, metal=0)

def ripple(r, x, y, n=5, f=(1.2, 3.4), w=2):
    """Soft creases: a few waves of random heading, the sharp side up."""
    z = 0
    for _ in range(n): a = r.uniform(0, math.pi); k = r.uniform(*f); p = r.uniform(0, math.tau); s = np.sin((x * math.cos(a) + y * math.sin(a)) * k * math.tau + p + .8 * np.sin((x * math.sin(a) - y * math.cos(a)) * k * 1.7 + p)); z = z + (1 - np.abs(s)) ** w / k
    return z / n

def duvet(w, d, z, drop, r, puff=.05):
    """A cover over a mattress w by d whose top is at z, hanging down its sides."""
    nu, nv = 110, 130; a = np.linspace(-1, 1, nu); b = np.linspace(-1, 1, nv); hw, hd = w / 2 + .02, d / 2 + .02; Lu, Lv = hw + drop, hd + drop; U, W = np.meshgrid(a * Lu, b * Lv, indexing='ij'); R = .055
    def bend(s, h):
        t = np.abs(s) - (h - R); q = np.clip(t / (R * math.pi / 2), 0, 1) * math.pi / 2; x = np.where(t < 0, np.abs(s), h - R + R * np.sin(q)); dn = np.where(t < 0, 0, R * (1 - np.cos(q)) + np.maximum(0, t - R * math.pi / 2)); return np.sign(s) * x, dn
    X, dx = bend(U, hw); Y, dy = bend(W, hd); Z = z + puff * (1 - np.clip(np.abs(U) / hw, 0, 1) ** 4) * (1 - np.clip(np.abs(W) / hd, 0, 1) ** 4) + .055 * ripple(r, U, W, 6, (.7, 2.0)) - np.maximum(dx, dy) - .25 * np.minimum(dx, dy)
    fold = .016 * np.sin(np.where(dx > dy, W, U) * 21 + 2 * np.sin(U * 3 + W * 4)) * np.clip(np.maximum(dx, dy) / drop, 0, 1); X = X + np.where(dx > dy, np.sign(U) * fold, 0); Y = Y + np.where(dy >= dx, np.sign(W) * fold, 0)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(nu * nv).reshape(nu, nv); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); return smooth(Part(V, F, 'x'), 180)

def cushion(w, h, t, r):
    """A pillow lying down, its corners drawn in."""
    n = 60; a = np.linspace(-1, 1, n); U, V_ = np.meshgrid(a, a, indexing='ij'); k = np.clip((1 - U ** 2) * (1 - V_ ** 2), 0, 1) ** .42; pin = 1 - .07 * (np.abs(U) * np.abs(V_)) ** 2 * 0 - .06 * (1 - np.abs(V_)) * 0; sx = w / 2 * U * (1 - .075 * (1 - U ** 2) * 0 - .05 * np.cos(V_ * math.pi / 2) * np.abs(U) ** 3); sy = h / 2 * V_ * (1 - .05 * np.cos(U * math.pi / 2) * np.abs(V_) ** 3); P = []
    for s in (1, -1): Z = s * t / 2 * k * (1 + .22 * ripple(r, U, V_, 5, (.5, 1.3)) - .1); V = np.stack([sx, sy, Z], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); P.append(smooth(Part(V, F if s > 0 else F[:, ::-1], 'x'), 180))
    return P

def four_poster(w=1.6, d=2.1, h=2.0):
    """The white bed of the island's guest rooms: four thin square posts, rails round the top, made up in white, two square pillows on two."""
    r = np.random.default_rng(41); P = []; t = .035
    for x in (-w / 2 + t, w / 2 - t):
        for y in (-d / 2 + t, d / 2 - t): P.append((box(x - t, y - t, 0, x + t, y + t, h, 'x', .004), WHITE))
        P.append((box(x - .022, -d / 2 + 2 * t, h - .055, x + .022, d / 2 - 2 * t, h - .008, 'x', .003), WHITE)); P.append((box(x - .025, -d / 2 + 2 * t, .22, x + .025, d / 2 - 2 * t, .40, 'x', .004), WHITE))
    for y in (-d / 2 + t, d / 2 - t): P.append((box(-w / 2 + 2 * t, y - .022, h - .055, w / 2 - 2 * t, y + .022, h - .008, 'x', .003), WHITE)); P.append((box(-w / 2 + 2 * t, y - .025, .22, w / 2 - 2 * t, y + .025, .40, 'x', .004), WHITE))
    P.append((box(-w / 2 + 2 * t, d / 2 - .055, .40, w / 2 - 2 * t, d / 2 - .02, 1.12, 'x', .01), WHITE)); [P.append((box(-w / 2 + .05, y - .035, .24, w / 2 - .05, y + .035, .262, 'x', .003), dict(code='wood_', color=(.62, .47, .30), rough=.7, metal=0))) for y in np.linspace(-d / 2 + .16, d / 2 - .16, 13)]          # the slats, seen from below
    P.append((box(-w / 2 + .055, -d / 2 + .06, .265, w / 2 - .055, d / 2 - .06, .50, 'x', .05), dict(LINEN, color=(.84, .83, .80)))); q = duvet(w - .13, d * .74, .54, .24, r); q.V[:, 1] -= d * .10; P.append((q, LINEN))
    for k, (x, y, z, a) in enumerate(((-.36, d / 2 - .34, .60, .42), (.36, d / 2 - .34, .60, .42), (-.35, d / 2 - .52, .70, .72), (.36, d / 2 - .53, .70, .70))):
        for c in cushion(.62, .60, .17, r): c.rot('x', a); c.move(x, y, z); P.append((c, LINEN))
    return P

def tv(w, stand=.055):
    """A flat black set on its foot, never a tube (EFTA00000306, 560)."""
    h = w * .575; B = dict(code='plain_', color=(.016, .016, .018), rough=.35, metal=0); z = stand + .03; P = [(box(-w / 2, -.018, z, w / 2, .022, z + h, 'x', .006), B), (box(-w * .32, .02, z + h * .12, w * .32, .062, z + h * .72, 'x', .016), B), (box(-w * .012 - .03, -.004, .012, w * .012 + .03, .03, z + .06, 'x', .004), B), (box(-w * .22, -.11, 0, w * .22, .12, .014, 'x', .006), B)]
    P.append((flat(Part(np.array([(-w / 2 + .012, -.0186, z + .02), (w / 2 - .012, -.0186, z + .02), (w / 2 - .012, -.0186, z + h - .012), (-w / 2 + .012, -.0186, z + h - .012)]), np.array([[0, 1, 2], [0, 2, 3]]), 'x')), dict(code='glass', color=(.006, .007, .010), rough=.06, metal=0))); [P.append((box(x - .03, .0625, z + h * .16, x + .03, .064, z + h * .40, 'x'), dict(B, color=(.05, .05, .055)))) for x in np.linspace(-w * .24, w * .24, 5)]; return P

def weave(k, n=512, m=768):
    """What is woven into the carpets, after the ones in the photographs: a navy and red Persian, a zigzag, a plain cream with a border, a red runner."""
    r = np.random.default_rng(900 + k); y, x = np.mgrid[0:m, 0:n].astype(np.float32); u, v = x / n, y / m; img = np.zeros((m, n, 3), np.float32); g = r.normal(0, 1, (m, n)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .7)
    if k in (0, 3):
        A, B, C_, D, E = ((.030, .042, .095), (.255, .030, .030), (.50, .42, .30), (.10, .135, .12), (.36, .20, .10)) if k == 0 else ((.235, .034, .030), (.045, .050, .085), (.52, .43, .31), (.17, .065, .045), (.34, .22, .12))
        def field(t, seed):          # one repeat of a pattern that mirrors itself both ways
            r = np.random.default_rng(seed); a = np.abs(((x / t) % 1) - .5) * 2; b = np.abs(((y / t) % 1) - .5) * 2; q = np.zeros((m, n), np.float32)
            for _ in range(12): fx, fy, p = r.integers(1, 7), r.integers(1, 7), r.uniform(0, 6.28); q += np.cos(a * math.pi * fx + p) * np.cos(b * math.pi * fy) / (1 + .12 * (fx + fy)) + .4 * np.cos((a + b) * math.pi * r.integers(1, 8) + p)
            return q / q.std()
        f0, f1, f2 = field(n / 4.0, 3 + k), field(n / 8.0, 17 + k), field(n / 16.0, 31 + k); img[:] = A; img[f0 > .75] = B; img[(f0 > .55) & (f0 < .75)] = C_; img[f0 < -1.2] = D; img[(f1 > 1.25) & (f0 <= .55)] = E; img[(f1 > 1.45) & (f0 > .75)] = A; img[np.abs(f2) < .05] *= .55; img[f2 > 1.9] = C_
        e = np.minimum(np.minimum(u, 1 - u) * n, np.minimum(v, 1 - v) * m); w = e < 74; img[w] = B; g2 = field(n / 10.0, 47 + k); img[w & (g2 > .8)] = C_; img[w & (g2 < -.9)] = A; img[w & (np.abs(g2 - .8) < .08)] = D
        for lo, hi, c in ((74, 78, C_), (66, 70, A), (14, 18, C_), (0, 9, A)): img[(e >= lo) & (e < hi)] = c
    elif k == 1:
        z = (y + 26 * np.abs(((x / 58) % 1) * 2 - 1) * 2) / 27 % 7; P_ = [(.29, .04, .035), (.46, .33, .10), (.10, .17, .12), (.55, .49, .39), (.06, .07, .12), (.35, .13, .07), (.55, .49, .39)]
        for i, c in enumerate(P_): img[np.floor(z) == i] = c
    else: img[:] = (.56, .50, .40); z = ripple(r, u * 3, v * 4, 6, (.4, 1.2)); img *= (.86 + .3 * z)[:, :, None]; e = np.minimum(np.minimum(u, 1 - u) * n, np.minimum(v, 1 - v) * m); img[(e < 40) & (e > 26)] = (.20, .16, .11)
    img *= (1 + .10 * g + .05 * np.sin(y * 1.9))[:, :, None]; return (np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)

def rug(k, L=2.3, R=.125, turns=6.4):
    """A carpet rolled up with its pattern out and tied in three places. Its length lies along x."""
    r0, th = .026, (R - .026) / turns; n = int(turns * 26); a = np.linspace(0, turns * math.tau, n + 1); rr = r0 + th * a / math.tau; e = .008; sag = lambda x: 0 * x; P = []; m = 14; xs = np.linspace(-L / 2, L / 2, m); jit = np.random.default_rng(k).normal(0, .004, m); jit[1:-1] *= .2
    def skin(rad, out):
        V, U = [], []
        for x, j in zip(xs, jit): V.append(np.c_[np.full(n + 1, x) + (j + .010 * np.sin(a * .5 + k)) * (1 if x > 0 else -1) * (abs(x) > L / 2 - .02), np.cos(a) * rad, np.sin(a) * rad + R]); s = np.r_[0, np.cumsum(np.hypot(np.diff(np.cos(a) * rad), np.diff(np.sin(a) * rad)))]; U.append(np.c_[np.full(n + 1, (x + L / 2) / L), 1 - s / s[-1]])
        i = np.arange(m * (n + 1)).reshape(m, n + 1); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); F = F[:, ::-1] if out else F; return smooth(Part(np.concatenate(V), F, 'x', UV=np.concatenate(U)), 60)
    pile = dict(code='cloth_', color=(1, 1, 1), rough=1.0, metal=0, img=weave(k)); jute = dict(code='cloth_', color=(.52, .42, .28), rough=1.0, metal=0); P += [(skin(rr, True), pile), (skin(rr - e, False), jute)]
    for s in (-1, 1):
        x = s * L / 2; A = np.c_[np.full(n + 1, x), np.cos(a) * rr, np.sin(a) * rr + R]; B = np.c_[np.full(n + 1, x), np.cos(a) * (rr - e), np.sin(a) * (rr - e) + R]; i = np.arange(n); F = np.concatenate([np.c_[i, i + 1, i + 1 + n + 1], np.c_[i, i + 1 + n + 1, i + n + 1]]); F = F if s < 0 else F[:, ::-1]; P.append((flat(Part(np.r_[A, B], F, 'x')), dict(jute, color=(.62, .54, .42))))
    q = np.linspace(0, math.tau, 29)
    for x in (-L * .33, .02, L * .34): P.append((tube(np.c_[np.full(29, x) + .004 * np.sin(q * 2), np.cos(q) * (R + .003), np.sin(q) * (R + .003) + R], .0035, 5, 'x', caps=False), dict(code='cloth_', color=(.70, .62, .46), rough=1, metal=0)))
    return P

BUILT = dict(four_poster=four_poster, tv_large=lambda: tv(1.25), tv_small=lambda: tv(.80), rug0=lambda: rug(0, 2.3, .13), rug1=lambda: rug(1, 2.0, .115), rug2=lambda: rug(2, 1.7, .10), rug3=lambda: rug(3, 2.4, .12))
