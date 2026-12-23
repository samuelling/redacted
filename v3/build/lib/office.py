"""A desk telephone of about 2002, a message spike, a front-loading washer, a folded towel."""
import math, numpy as np
from .mesh import *; from .dental import loft, rod, turned, elbow, bend, hose
from .props import merged
def phone(far=0, off=False):
    B, K = 'phone_body', 'phone_key'
    def wedge(x0, x1, y0, y1, zf, zb, m, z0=0.0, bev=.005):
        p = box(x0, y0, 0, x1, y1, 1, m, bev if far == 0 else 0); t = (p.V[:, 1] - y0) / (y1 - y0); top = zf + (zb - zf) * t; hi = p.V[:, 2] > .5; p.V[:, 2] = np.where(hi, top - (1 - p.V[:, 2]), z0 + p.V[:, 2]); p.N = None; return smooth(p, 35)
    P = [wedge(-.115, .115, -.105, .105, .030, .078, B)]; sl = math.atan2(.048, .21); on = lambda x, y, h=0.0: (x, y, .030 + .048 * (y + .105) / .21 + h)
    if far == 2: P.append(box(-.112, -.10, .05, -.062, .10, .082, B)); P.append(box(.0, .02, .058, .10, .09, .0795, 'screen_off')); P.append(box(-.105, .092, .083, -.075, .098, .089, 'ledblink', skip='z')); return merged(P)
    key = lambda x, y, w, h, m=K, t=.004: box(-w / 2, -h / 2, -.002, w / 2, h / 2, t, m, .0012 if far == 0 else 0, skip='z').rot('x', sl).move(*on(x, y))
    for r in range(4): P += [key(.005 + c * .021, -.022 - r * .0175, .0155, .0120) for c in range(3)]
    for r in range(8): P.append(key(.090, .074 - r * .0205, .030, .0120, K)); (far == 0 or r % 3 == 0) and P.append(box(-.0022, -.0022, 0, .0022, .0022, .0048, 'ledblink' if r in (0, 2, 3, 5) else 'plastic_black', skip='z').rot('x', sl).move(*on(.069, .074 - r * .0205)))
    P.append(box(-.034, -.019, -.001, .034, .019, .0025, 'screen_off', .002 if far == 0 else 0, skip='z').rot('x', sl).move(*on(.026, .062))); P.append(box(-.030, -.004, 0, .030, .004, .008, 'ledblink', .002 if far == 0 else 0, skip='z').rot('x', sl).move(*on(.02, .096)))
    # handset: an arch with two ends
    n = 26 if far == 0 else 9; m = 14 if far == 0 else 6; u = np.linspace(-1, 1, n); w = .021 + .006 * np.abs(u) ** 3; h = np.where(np.abs(u) > .62, .016 + .006 * (np.abs(u) - .62) / .38, .0125); zc = .026 - .012 * np.abs(u) ** 2.2; e = np.clip((1 - np.abs(u)) / .10, 0, 1); e = np.sqrt(1 - (1 - e) ** 2) * .92 + .08; t = np.arange(m) * math.tau / m; R = np.array([np.c_[np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .7 * w[i] * e[i], np.full(m, u[i] * .104), zc[i] + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .7 * h[i] * e[i]] for i in range(n)])
    hs = loft(R, B); hs = hs.rot('x', sl).move(-.086, .0, .063) if not off else hs.rot('x', math.pi).rot('z', .5).move(-.19, -.05, .037); P.append(hs)
    if far == 0: a = (-.086, -.108, .040) if not off else (-.235, -.130, .012); P.append(hose(a, (-.112, .03, .012), .030, r=.0016, coils=30, cr=.0055, mat=B))
    return merged(P)
def spike(): return merged([turned([(0, 0), (.040, 0), (.044, .006), (.038, .013), (.008, .018), (0, .018)], 'iron', 20), turned([(.0016, .015), (.0016, .150), (0, .165)], 'chrome', 8)])
def towel(far=0, seed=0, mat='towel', w=.40, d=.29, h=.052):
    """Folded in three: a round fold in front (+y), loose edges behind."""
    r = np.random.default_rng(seed)
    if far == 3: return [box(-w / 2, -d / 2, 0, w / 2, d / 2, h, mat, skip='z')]
    if far == 2: q = [(-d / 2, .003), (d / 2 - h * .35, 0), (d / 2 - .004, h * .24), (d / 2, h * .5), (d / 2 - .004, h * .76), (d / 2 - h * .35, h), (-d / 2, h - .004)]
    else:
        q = [(-d / 2 + .004, .001)] + [(d / 2 - h / 2 + h / 2 * math.cos(a), h / 2 + h / 2 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [(-d / 2 + .010, h)]
        for i in range(3): z1 = h * (1 - i / 3); z0 = h * (1 - (i + 1) / 3); j = r.normal(0, .003); q += [(-d / 2 + .001 + j, z1 - .004), (-d / 2 - .001 + j, (z0 + z1) / 2), (-d / 2 + .001 + j, z0 + .004)] + ([(-d / 2 + .020, z0)] if i < 2 else [])
    q = np.array(q); nx = 7 if far < 2 else 1; xs = np.linspace(-w / 2, w / 2, nx + 1); ph = r.uniform(0, 6, 3); R = np.array([np.c_[np.full(len(q), x), q[:, 0] + (.0025 * math.sin(x * 21 + ph[0]) if nx > 1 else 0), q[:, 1] * (1 + (.05 * math.sin(x * 13 + ph[1]) - .05 * (abs(x) / (w / 2)) ** 6 if nx > 1 else 0))] for x in xs])
    n, m = R.shape[:2]; i = np.repeat(np.arange(n - 1), m); j = np.tile(np.arange(m), n - 1); a = i * m + j; b = i * m + (j + 1) % m; F = np.r_[np.c_[a, b, b + m], np.c_[a, b + m, a + m]]; import mapbox_earcut as ec; T = ec.triangulate_float64(q, np.array([m], np.uint32)).reshape(-1, 3).astype(int); T2 = T + (n - 1) * m; V = R.reshape(-1, 3); P = Part(V, F, mat); A = Part(V[:m], T, mat); B = Part(V[-m:], T, mat); fn = face_normals(A.V, A.F).sum(0); A = A if fn[0] < 0 else A.flip(); fn = face_normals(B.V, B.F).sum(0); B = B if fn[0] > 0 else B.flip(); c = V.mean(0); v = np.einsum('ij,ij->i', V[F[:, 0]] - c, face_normals(V, F)).sum(); P = P if v > 0 else P.flip()
    if far == 0: return merged([smooth(P, 42)] + [smooth(e, 62) for e in _layers(w, d, h, mat, ph, r)])
    return merged([smooth(join([P, A, B], mat), 42)])
def _layers(w, d, h, mat, ph, r, n=3):
    """The two ends, where you can count how often it was folded: one inside the other, each a soft edge with a crease on either side."""
    out = []; a = np.linspace(math.pi / 2, -math.pi / 2, 7); ys = np.linspace(-d / 2 + .003, d / 2 - h / 2, 4)[:-1]; H = h / 2
    for s in (-1, 1):
        x0 = s * w / 2; dy = .0025 * math.sin(x0 * 21 + ph[0]); kz = 1 + .05 * math.sin(x0 * 13 + ph[1]) - .05
        for k in range(n):
            R0, R1 = H * (1 - k / n), H * (1 - (k + 1) / n); rows = []; push = r.normal(0, .0016)
            for t, x in ((0, 0 if k == 0 else -.0065), (.28, .0012 + push), (.72, .0012 + push), (1, -.0065)): rr = R0 + (R1 - R0) * t; rows.append(np.r_[np.c_[np.full(3, x0 + s * x), ys + dy, np.full(3, (H + rr) * kz)], np.c_[np.full(7, x0 + s * x), d / 2 - H + rr * np.cos(a) + dy, (H + rr * np.sin(a)) * kz], np.c_[np.full(3, x0 + s * x), ys[::-1] + dy, np.full(3, (H - rr) * kz)]])
            V = np.concatenate(rows); m = len(rows[0]); F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1) for i in range(3) for j in range(m - 1)] + [(i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(3) for j in range(m - 1)]; q = Part(V, np.array(F), mat); out.append(q if face_normals(q.V, q.F)[:, 0].sum() * s > 0 else q.flip())
    return out
def rolled(R=.06, L=.40, mat='towel', turns=4, seed=0):
    """A towel rolled up, lying along x with its loose edge underneath; the ends show the roll."""
    r = np.random.default_rng(seed); n = 22; T = turns * n; th = np.linspace(0, turns * math.tau, T + 1); t = R * .93 / turns; rad = lambda a: .006 + (R - .006) * a / (turns * math.tau); a1 = np.linspace((turns - 1) * math.tau, turns * math.tau, n + 1); a0 = -math.pi / 2; xs = np.linspace(-L / 2, L / 2, 12); soft = lambda x: 1 - .045 * (np.abs(x) / (L / 2)) ** 8 + .012 * np.sin(x * 23 + 1); V = np.concatenate([np.c_[np.full(n + 1, x), rad(a1) * soft(x) * np.cos(a1 + a0), rad(a1) * soft(x) * np.sin(a1 + a0)] for x in xs]); m = n + 1; F = [(i * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(11) for j in range(n)] + [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1) for i in range(11) for j in range(n)]; P = Part(V, np.array(F), mat); c = np.einsum('ij,ij->i', V[P.F[:, 0]] * [0, 1, 1], face_normals(P.V, P.F)).sum(); out = [P if c > 0 else P.flip()]
    lip = np.concatenate([np.c_[np.full(4, x), np.linspace(rad(a1[-1]), rad(a1[0]), 4) * soft(x) * math.cos(a1[-1] + a0) + .003 * np.array([0, 1, 1, 0]), np.linspace(rad(a1[-1]), rad(a1[0]), 4) * soft(x) * math.sin(a1[-1] + a0)] for x in xs]); G = [(i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1) for i in range(11) for j in range(3)] + [(i * 4 + j, (i + 1) * 4 + j + 1, (i + 1) * 4 + j) for i in range(11) for j in range(3)]; q = Part(lip, np.array(G), mat); out.append(q if face_normals(q.V, q.F)[:, 1].sum() > 0 else q.flip())
    for s in (-1, 1):
        rows = []
        for f, x in ((0, -.007), (.2, .0004), (.5, .0026), (.8, .0004), (1, -.007)): rr = np.maximum(rad(th) - t * f, .0005) * (soft(L / 2) if True else 1); rows.append(np.c_[s * (L / 2 + x + .0012 * np.sin(th * .7 + s)), rr * np.cos(th + a0), rr * np.sin(th + a0)])
        rows[0][-n - 1:, 0] = s * L / 2; V = np.concatenate(rows); m = T + 1; F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1) for i in range(4) for j in range(T)] + [(i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(4) for j in range(T)]; q = Part(V, np.array(F), mat); out.append(q if face_normals(q.V, q.F)[:, 0].sum() * s > 0 else q.flip())
    return [smooth(q, 62) for q in out]
def washer(w=.72, h=.92, d=.70):
    """Faces +y. Returns the machine; the drum and what turns in it are apart."""
    c = np.array([0, d / 2, h * .50]); r = w * .33; P = [box(-w / 2, -d / 2, 0, w / 2, d / 2 - .035, h, 'enamel_white', .016, skip='Y'), box(-w / 2 + .02, d / 2 - .035, h * .845, w / 2 - .02, d / 2 - .030, h * .955, 'plastic_grey', .002), box(w * .08, d / 2 - .031, h * .868, w * .36, d / 2 - .028, h * .932, 'screen_off'), turned([(0, 0), (.026, 0), (.026, .016), (.022, .022), (0, .022)], 'chrome', 20).rot('x', -math.pi / 2).move(-w * .27, d / 2 - .031, h * .90)]
    n = 48; ring = lambda rr, y: np.array([(rr * math.cos(a), y, c[2] + rr * math.sin(a)) for a in np.arange(n) * math.tau / n]); door = np.array([ring(r * 1.22, d / 2 - .036), ring(r * 1.24, d / 2 - .010), ring(r * 1.17, d / 2 + .012), ring(r * 1.03, d / 2 + .010), ring(r * .96, d / 2 - .012), ring(r * .95, d / 2 - .06)]); P.append(loft(door, 'chrome', cap=False))
    P.append(box(r * 1.13, d / 2 - .02, h * .5 - .05, r * 1.13 + .035, d / 2 + .022, h * .5 + .05, 'plastic_grey', .008)); 
    # front with its round hole
    out = [(-w / 2 + .006, .006), (w / 2 - .006, .006), (w / 2 - .006, h - .006), (-w / 2 + .006, h - .006)]; hole = [(r * 1.2 * math.cos(a), c[2] + r * 1.2 * math.sin(a)) for a in -np.arange(n) * math.tau / n]; f = polygon([out, hole], 0, 'enamel_white'); f.V = np.c_[f.V[:, 0], np.full(len(f.V), d / 2 - .034), f.V[:, 1]]; f.F = f.F[:, ::-1]; f = flat(f); f = f if f.N[0][1] > 0 else flat(f.flip()); P.append(f)
    drum = loft(np.array([ring(r * .95, d / 2 - .055), ring(r * .97, d / 2 - .30), ring(r * .60, d / 2 - .36), ring(r * .05, d / 2 - .365)]), 'steel', cap=False).flip(); P.append(drum); return P, c, r
