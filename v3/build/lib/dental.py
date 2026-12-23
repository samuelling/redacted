"""An operatory from about 1985: chair, lamp, cart, stool. Feet towards +y, head towards -y, the floor at 0."""
import math, numpy as np
from .mesh import *
from scipy.interpolate import CubicSpline

def spline(pts, n):
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2] if p.shape[1] > 2 else p, axis=0), axis=1))]; return CubicSpline(s, p)(np.linspace(0, s[-1], n))
def loft(R, mat, cap=True, angle=50):
    """Rings (n, m, 3) joined up."""
    n, m = R.shape[:2]; i = np.repeat(np.arange(n - 1), m); j = np.tile(np.arange(m), n - 1); a = i * m + j; b = i * m + (j + 1) % m; F = np.r_[np.c_[a, b, b + m], np.c_[a, b + m, a + m]]; V = R.reshape(-1, 3)
    if cap: o = len(V); V = np.r_[V, R[:1].mean(1), R[-1:].mean(1)]; q = np.arange(m); F = np.r_[F, np.c_[np.full(m, o), (q + 1) % m, q], np.c_[np.full(m, o + 1), (n - 1) * m + q, (n - 1) * m + (q + 1) % m]]
    p = Part(V, F, mat, bake='vtx'); c = V.mean(0); vol = np.einsum('ij,ij->i', V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum(); p = p if vol > 0 else p.flip(); return smooth(p, angle)
def pad(curve, mat, n=54, m=30, e=3.4, crown=.012, creases=(), piping=None, x=0.0, ends=.10):
    """An upholstered pad along a side view curve of (y, z, width, thickness)."""
    c = spline(curve, 400); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))]; L = s[-1]; q = np.linspace(0, math.pi, n); u = (1 - np.cos(q)) / 2 * .35 + np.linspace(0, 1, n) * .65; u = np.unique(np.concatenate([u, [max(0, min(1, k / L + d)) for k in creases for d in (-.02, -.008, 0, .008, .02)]])); C = np.stack([np.interp(u * L, s, c[:, k]) for k in range(4)], 1); T = unit(np.gradient(C[:, :2], u, axis=0)); N = np.c_[-T[:, 1], T[:, 0]]; d = np.minimum(u, 1 - u) * L; f = np.clip(d / ends, 0, 1); f = (1 - (1 - f) ** 2.6) ** (1 / 2.6); f = np.maximum(f, .02); fw = np.clip(d / (ends * 1.4), 0, 1); fw = .72 + .28 * (1 - (1 - fw) ** 2.4) ** (1 / 2.4)
    t = np.arange(m) * math.tau / m; cs, sn = np.cos(t), np.sin(t); sx = np.sign(cs) * np.abs(cs) ** (2 / e); sz = np.sign(sn) * np.abs(sn) ** (2 / 2.5); g = np.ones(len(u))
    for k in creases: g -= .30 * np.exp(-((u * L - k) / .008) ** 2)
    R = []
    for i in range(len(u)): w, h = C[i, 2] / 2 * fw[i], C[i, 3] / 2 * f[i]; X = sx * w; Z = sz * h * np.where(sz > 0, g[i], 1) + np.where(sz > 0, crown * (1 - (X / max(w, 1e-6)) ** 2) * f[i], 0); R.append(np.c_[X + x, C[i, 0] + N[i, 0] * Z, C[i, 1] + N[i, 1] * Z])
    P = [loft(np.array(R), mat)]
    if piping:
        E = [];
        for side in (1, -1): E.append(np.c_[side * C[:, 2] / 2 * fw * .985 + x, C[:, 0] + N[:, 0] * C[:, 3] * .20 * f, C[:, 1] + N[:, 1] * C[:, 3] * .20 * f])
        loop = np.r_[E[0], E[1][::-1]]; P.append(tube(loop, .0042, 6, piping, closed=True)); P[-1].bake = 'vtx'
    return P
def shell_(curve, mat, off=.045, w=.9, th=.022, n=36, **k): c = spline(curve, 200); T = unit(np.gradient(c[:, :2], axis=0)); N = np.c_[-T[:, 1], T[:, 0]]; q = np.c_[c[:, :2] - N * (c[:, 3:4] / 2 + off * .5 - .012), c[:, 2] * w, np.full(len(c), th + off * .5)][::8]; return pad(q, mat, n=n, m=24, e=5, crown=0, ends=.05, **k)
def rod(p, r=.012, mat='chrome', seg=12): p = np.asarray(p, float); p = dense(p, .09) if len(p) < 6 else p; t = tube(p, r, seg, mat); t.bake = 'vtx'; return t
def elbow(p, r=.05, n=6):
    """A bent bar: straight runs, rounded corners."""
    p = np.asarray(p, float); out = [p[0]]
    for i in range(1, len(p) - 1): a, b, c = p[i - 1], p[i], p[i + 1]; k = min(r, np.linalg.norm(b - a) * .49, np.linalg.norm(c - b) * .49); u, v = b + unit(a - b) * k, b + unit(c - b) * k; t = np.linspace(0, 1, n)[:, None]; out += list((1 - t) ** 2 * u + 2 * t * (1 - t) * b + t ** 2 * v)
    out.append(p[-1]); return dense(np.array(out), .08)
def turned(pr, mat, seg=32, at=(0, 0, 0), ang=40): p = lathe(pr, seg, mat, angle=ang, bake='vtx'); return p.move(*at)
def bend(pts, n=24): return spline(pts, n)
def hose(a, b, sag, r=.0045, mat='plastic_grey', coils=0, cr=.013, n=60):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n if not coils else coils * 14); c = a + (b - a) * t[:, None]; c[:, 2] -= sag * 4 * t * (1 - t)
    if coils: d = unit(np.gradient(c, axis=0)); u = unit(np.cross(d, [.3, .1, 1.0])); v = np.cross(d, u); e = np.clip(np.minimum(t, 1 - t) * 14, 0, 1); ph = t * coils * math.tau; c = c + (np.cos(ph)[:, None] * u + np.sin(ph)[:, None] * v) * (cr * e)[:, None]
    return rod(c, r, mat, 6)

BACK = [(-.74, 1.095, .40, .062), (-.63, .955, .47, .078), (-.49, .775, .50, .084), (-.36, .625, .48, .080), (-.255, .535, .50, .086), (-.13, .495, .53, .100), (.05, .500, .54, .108), (.22, .528, .53, .102), (.37, .532, .505, .088), (.55, .478, .47, .078), (.76, .392, .43, .070), (.95, .312, .40, .060)]
HEAD = [(-.965, 1.335, .235, .058), (-.905, 1.262, .255, .066), (-.845, 1.188, .240, .058)]
def chair(vinyl='vinyl_orange', shellm='enamel_white'):
    P = pad(BACK, vinyl, creases=(.30, .56, 1.05, 1.36), piping='vinyl_orange') + pad(HEAD, vinyl, n=24, creases=(), piping='vinyl_orange', ends=.06) + shell_(BACK[:6], shellm) + shell_(BACK[5:9], shellm, off=.10, w=.82) + shell_(BACK[8:], shellm, off=.03)
    for x in (-.045, .045): P.append(rod([(x, -.72, 1.06), (x, -.80, 1.15), (x, -.885, 1.225)], .0075))
    P.append(box(-.075, -.80, 1.105, .075, -.755, 1.14, 'plastic_grey', .006, bake='vtx'))
    # under the seat: housing, bellows, foot
    P += [box(-.19, -.24, .33, .19, .27, .455, shellm, .035, bake='vtx'), box(-.20, -.02, .365, .20, .05, .385, 'plastic_grey', .004, bake='vtx')]
    bl = [(0, .085)]; [bl.extend([(.150, .085 + i * .028), (.128, .099 + i * .028)]) for i in range(9)]; bl.append((0, .34)); P.append(turned(bl, 'vinyl_black', 40, ang=20))
    ring = lambda a, b, e, k=64: [(a * np.sign(math.cos(t)) * abs(math.cos(t)) ** (2 / e), b * np.sign(math.sin(t)) * abs(math.sin(t)) ** (2 / e)) for t in np.arange(k) * math.tau / k]
    R = np.array([[(x, y - .02, z) for x, y in ring(a, b, 3.2)] for a, b, z in ((.265, .48, .0), (.275, .49, .012), (.275, .49, .040), (.262, .475, .058), (.20, .32, .080), (.175, .20, .100), (.165, .17, .105))]); P.append(loft(R, shellm, angle=35)); P.append(loft(np.array([[(x, y - .02, z) for x, y in ring(.281, .496, 3.2)] for z in (.004, .026)]), 'plastic_black'))
    for x in (-.21, .21):
        for y in (-.40, .36): P.append(turned([(0, 0), (.030, 0), (.030, .008), (.012, .012), (.012, .05), (0, .05)], 'chrome', 16, (x, y, .045)))
    # arms
    for s in (-1, 1):
        x = s * .335; P += pad([(-.30, .755, .062, .040), (-.15, .752, .066, .044), (.03, .742, .064, .042), (.14, .722, .056, .036)], vinyl, n=22, m=18, x=x, ends=.045, crown=.004); P.append(rod(elbow([(s * .17, -.10, .42), (x, -.10, .42), (x, -.10, .73)], .07), .015)); P.append(turned([(0, 0), (.030, 0), (.033, .006), (.030, .014), (0, .016)], 'plastic_grey', 20).rot('y', s * math.pi / 2).move(s * .188, -.10, .42)); P.append(box(x - .024, -.27, .715, x + .024, .11, .728, 'chrome', .003, bake='vtx'))
    # foot control and its cable
    P += [turned([(0, 0), (.105, 0), (.110, .010), (.104, .030), (.060, .042), (0, .044)], 'steel', 32, (.52, .30, 0)), turned([(0, .044), (.035, .044), (.038, .052), (0, .056)], 'plastic_black', 20, (.52, .30, 0)), rod(bend([(.46, .22, .012), (.40, .05, .008), (.45, -.16, .008), (.34, -.30, .008), (.25, -.20, .02)], 30), .006, 'plastic_black', 6)]
    return P
def lamp(aim=(0.0, -.80, 1.22), head=(.06, -.36, 1.93)):
    """On a post from the chair's foot, over the shoulder."""
    p0 = np.array([-.40, -.30, 0]); P = [turned([(0, 0), (.13, 0), (.13, .014), (.05, .03), (.036, .06), (.030, .10), (0, .10)], 'enamel_white', 28, p0), rod([p0 + [0, 0, .02], p0 + [0, 0, 2.02]], .022, 'enamel_white', 16), turned([(0, 0), (.036, 0), (.040, .01), (.040, .07), (.034, .085), (0, .09)], 'plastic_grey', 24, p0 + [0, 0, 1.98])]
    k = np.array([-.33, -.86, 2.13]); P.append(rod(elbow([p0 + [0, 0, 2.03], p0 + [0, 0, 2.09], k + [0, 0, -.03]], .04), .017, 'enamel_white', 14)); P.append(turned([(0, 0), (.030, 0), (.034, .01), (.034, .06), (0, .07)], 'plastic_grey', 20, k + [0, 0, -.03])); h = np.asarray(head, float); P.append(rod(elbow([k + [0, 0, .03], k + [0, 0, .075], h + [0, -.0, .27], h + [0, 0, .15]], .05), .013, 'enamel_white', 12))
    f = unit(np.asarray(aim, float) - h); r = unit(np.cross(f, [0, 0, 1])); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, f, u, h; Q = []; e = 4.0; m = 48; t = np.arange(m) * math.tau / m; rr = lambda a, b, y: np.c_[a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / e), np.full(m, y), b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / e)]
    Q.append(loft(np.array([rr(.060, .034, -.080), rr(.090, .055, -.074), rr(.142, .080, -.040), rr(.158, .092, .006), rr(.158, .092, .022)]), 'enamel_white')); inner = loft(np.array([rr(.150, .084, .023), rr(.120, .066, -.014), rr(.03, .02, -.028)]), 'chrome', cap=False).flip(); Q.append(inner); Q.append(box(-.075, -.024, -.013, .075, -.004, .013, 'tube_light', .005, bake='vtx')); Q.append(box(-.16, .018, -.094, .16, .026, -.086, 'chrome', bake='vtx')); Q.append(box(-.16, .018, .086, .16, .026, .094, 'chrome', bake='vtx'))
    for s in (-1, 1): Q.append(rod(bend([(s * .150, .0, .03), (s * .215, .03, .03), (s * .235, .05, -.03), (s * .225, .045, -.10), (s * .165, .01, -.07)], 18), .008, 'plastic_grey', 10))
    Q.append(rod([(-.165, -.02, 0), (-.172, -.05, .10), (0, -.06, .155), (.172, -.05, .10), (.165, -.02, 0)], .009, 'chrome', 10)); [q.xf(M) for q in Q]; return P + Q
def cart(x=-.95, y=-.45, a=0.0):
    """The dentist's cart: drawers, a tray, five handpieces on their hoses, a spittoon."""
    P = [box(-.22, -.20, .09, .22, .20, .74, 'enamel_white', .018, bake='vtx')]; [P.append(box(-.205, .196, z0, .205, .212, z1, 'enamel_white', .006, bake='vtx')) for z0, z1 in ((.12, .34), (.36, .50), (.52, .61), (.63, .72))]; [P.append(rod([(-.07, .212, z), (-.07, .232, z), (.07, .232, z), (.07, .212, z)], .005, 'chrome', 8)) for z in (.30, .465, .585, .695)]
    for sx in (-.18, .18):
        for sy in (-.16, .16): P += [turned([(0, 0), (.032, 0), (.036, .012), (.032, .024), (0, .024)], 'vinyl_black', 16).rot('x', math.pi / 2).move(sx, sy + .012, .036), box(sx - .02, sy - .008, .055, sx + .02, sy + .010, .092, 'plastic_grey', .004, bake='vtx')]
    P += [box(-.25, -.23, .742, .25, .23, .752, 'steel', .004, bake='vtx'), sweep([(0, 0), (0, .018), (-.006, .018), (-.006, 0)], [(-.25, -.23, .752), (.25, -.23, .752), (.25, .23, .752), (-.25, .23, .752)], closed=True, mat='steel', caps=False, bake='vtx')]
    rng = np.random.default_rng(5)
    for i in range(9): xx = -.19 + i * .036; L = rng.uniform(.13, .165); P.append(turned([(0, 0), (.0022, 0), (.0040, .02), (.0044, L * .4), (.0040, L * .6), (.0016, L * .7), (.0008, L), (0, L)], 'chrome', 8).rot('x', -math.pi / 2).rot('z', rng.normal(0, .05)).move(xx, -.12, .7575)); P.append(rod(bend([(xx, -.12 + L, .7575), (xx + .001, -.12 + L + .008, .760), (xx + .002, -.12 + L + .012, .766)], 6), .0009, 'chrome', 5))
    P += [turned([(0, 0), (.020, 0), (.028, .003), (.032, .085), (.0305, .085), (.027, .006), (0, .006)], 'glass', 24, (.18, .12, .753)), box(.135, -.17, .753, .225, -.05, .775, 'sheet', .008, bake='vtx')]
    # the rail of handpieces on its arm
    q = np.array([.20, .02, 1.02]); P.append(rod([(-.16, -.17, .74), (-.16, -.17, 1.06)], .016, 'enamel_white', 14)); P.append(rod(bend([(-.16, -.17, 1.05), (-.05, -.10, 1.085), (.10, -.03, 1.075), tuple(q + [0, 0, .03])], 14), .013, 'enamel_white', 12)); P.append(box(q[0] - .05, q[1] - .22, q[2] - .03, q[0] + .05, q[1] + .22, q[2] + .02, 'enamel_white', .014, bake='vtx')); P.append(box(q[0] + .048, q[1] - .20, q[2] - .02, q[0] + .054, q[1] + .20, q[2] + .012, 'plastic_grey', .002, bake='vtx'))
    for i in range(5):
        y0 = q[1] - .17 + i * .085; P.append(rod(bend([(q[0] + .05, y0, q[2] - .01), (q[0] + .085, y0, q[2] - .012), (q[0] + .10, y0 + .012, q[2] + .004)], 8), .006, 'plastic_black', 8)); hp = [(0, 0), (.0075, 0), (.0085, .02), (.0085, .085), (.0065, .12), (.0050, .15), (.0058, .162), (.0058, .172), (0, .174)]; P.append(turned(hp, 'steel' if i % 2 else 'chrome', 12).rot('x', -.55).move(q[0] + .098, y0 - .02, q[2] - .06)); P.append(hose((q[0] + .098, y0 - .024, q[2] - .062), (.16, -.13 + i * .055, .60), .30 + .05 * (i % 3), coils=26 if i != 4 else 0, cr=.010, r=.0034, mat='plastic_grey'))
    # spittoon
    c = np.array([-.10, .33, 0]); P += [rod([c + [0, -.12, .60], c + [0, -.02, .66], c + [0, 0, .74]], .020, 'enamel_white', 14), turned([(0, 0), (.03, 0), (.05, .012), (.105, .055), (.128, .085), (.132, .094), (.124, .095), (.100, .062), (.045, .020), (.012, .012), (0, .012)], 'porcelain', 40, c + [0, 0, .73]), rod(bend([c + [-.13, -.03, .76], c + [-.135, -.02, .90], c + [-.09, .0, .935], c + [-.06, .01, .905]], 16), .005, 'chrome', 10)]
    P += [rod(bend([(-.10, -.20, .15), (-.12, -.40, .03), (.10, -.55, .010), (.40, -.42, .010), (.62, -.25, .010)], 26), .011, 'plastic_black', 8)]
    for p in P: p.rot('z', a).move(x, y, 0)
    return P
def stool(x, y, a=0.0, seat='vinyl_orange'):
    P = [turned([(0, .50), (.155, .500), (.176, .510), (.180, .530), (.176, .556), (.150, .572), (.07, .580), (0, .582)], seat, 40), turned([(0, .485), (.12, .485), (.13, .50), (0, .50)], 'plastic_black', 28), rod([(0, 0, .12), (0, 0, .49)], .016, 'chrome', 14), turned([(0, .07), (.034, .07), (.034, .15), (.022, .17), (.022, .30), (0, .30)], 'plastic_black', 20)]
    for i in range(5): t = i * math.tau / 5; d = np.array([math.cos(t), math.sin(t), 0]); P.append(rod([d * .02 + [0, 0, .105], d * .14 + [0, 0, .092], d * .27 + [0, 0, .066]], .013, 'chrome', 10)); P.append(turned([(0, 0), (.020, 0), (.024, .008), (.020, .022), (0, .022)], 'vinyl_black', 14).rot('x', math.pi / 2).rot('z', t).move(*(d * .27 + [0, 0, .024])))
    P.append(rod([(0, 0, .495), (.05, 0, .488), (.19, .02, .485)], .005, 'chrome', 8)); [p.rot('z', a).move(x, y, 0) for p in P]; return P
def patient_bib(): pass
