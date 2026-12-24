"""The other Oval Office. The staff of Epstein's house in New York called a round room there by that name; photographs EFTA00000810 and EFTA00000887 show it. These are things from it, made for the
last room and black like the rest: the tall stone head by the wall, which is somebody's work and so stands under a cloth; the bent lamp over it; the guitar; the dish of lollipops; the dispenser that says PLEASE
Take A Number; and the clock on the bookcase that nobody put forward."""
import math
import numpy as np
from .mesh import box, tube, lathe, sphere, Part, smooth, join, flat, quad
FONT = {'0': '111101101101111', '1': '010110010010111', '9': '111101111001111', '5': '111100111001111', '8': '111101111101111', ':': '000010000010000'}
def digits(s, w, h, m, depth=.0006, gap=.30):
    """A number in small squares, standing on z = 0 and facing +y, its middle on x = 0; read from the front."""
    P = []; n = len(s); cw = w / (n * 3 + (n - 1) * 1.0); ch = h / 5; x = w / 2
    for c in s:
        for i, b in enumerate(FONT[c]):
            if b == '1': r, q = divmod(i, 3); P.append(box(x - (q + 1) * cw + cw * gap * .25, 0, h - (r + 1) * ch + ch * gap * .12, x - q * cw - cw * gap * .25, depth, h - r * ch - ch * gap * .12, m, skip='y'))
        x -= 4 * cw
    return P
def shrouded(m='lacquer', seed=4):
    """A plinth, and on it something tall and narrow under a cloth that hangs to below the top of the plinth."""
    P = [box(-.17, -.17, 0, .17, .17, .92, m, .004), box(-.20, -.20, 0, .20, .20, .055, m, .006)]; r = np.random.default_rng(seed); nz, na = 74, 132; ph = r.uniform(0, math.tau, 6); zs = np.r_[np.linspace(1.905, 1.80, 14)[:-1], np.linspace(1.80, .60, nz - 13)]; a = np.arange(na) / na * math.tau
    prof = lambda z: np.interp(z, [.55, .80, .915, .95, 1.02, 1.12, 1.35, 1.58, 1.72, 1.80, 1.86, 1.89, 1.905], [.305, .285, .262, .205, .150, .118, .112, .124, .128, .116, .078, .040, .002])
    V = []
    for z in zs:
        k = np.clip((1.80 - z) / 1.2, 0, 1); f = (.55 * np.cos(9 * a + ph[0] + 1.3 * k) + .35 * np.cos(14 * a + ph[1] - 1.1 * k) + .30 * np.cos(5 * a + ph[2])) * (.004 + .036 * k ** 1.5) + .006 * k * np.cos(27 * a + ph[3]); sq = 1 + .055 * np.cos(4 * a) * np.clip((1.0 - z) / .1, 0, 1); rr = prof(z) * sq + np.where(z > 1.80, f * .2, f); face = 1 + .10 * np.exp(-((a - math.pi / 2) / .5) ** 2) * np.clip((z - 1.25) / .1, 0, 1) * np.clip((1.80 - z) / .1, 0, 1); V.append(np.c_[np.cos(a) * rr * .92, np.sin(a) * rr * face, np.full(na, z) - (.022 * np.cos(5 * a + ph[4]) + .014 * np.cos(9 * a + ph[0])) * (z < .62)])
    V = np.concatenate(V); F = []
    for i in range(len(zs) - 1):
        for k in range(na): p, q = i * na + k, i * na + (k + 1) % na; F += [(p, p + na, q + na), (p, q + na, q)]
    P.append(smooth(Part(V, np.array(F), m, bake='vtx'), 70)); return P
def bentlamp(m='lacquer', reach=.62, rise=.46):
    """A wall lamp on a bow: at the wall at (0, 0, 0), out along +y and over."""
    t = np.linspace(0, math.pi, 26); arc = [(0, .05 + reach / 2 - math.cos(q) * reach / 2, .10 + math.sin(q) * rise) for q in t]; e = arc[-1]
    return [box(-.032, 0, -.13, .032, .026, .13, m, .006), tube([(0, .02, .0), (0, .05, .0), (0, .05, .10)] + arc[1:], .0085, 8, m, bake='vtx'), sphere(.016, 10, 6, m).move(0, .05, .02), lathe([(0, .075), (.018, .075), (.022, .05), (.024, .02), (.046, -.035), (.043, -.036), (.020, .016), (0, .016)], 18, m, bake='vtx').move(e[0], e[1], e[2] - .07)]
def guitar(m='lacquer'):
    """Hangs flat on the wall: back on y = 0, facing +y, its middle at the origin, the neck up."""
    u = np.linspace(0, 1, 60); w = np.interp(u, [0, .05, .16, .28, .40, .50, .58, .70, .84, .95, 1], [.0, .100, .176, .190, .165, .128, .122, .138, .136, .090, .0]) * .98; z = -.36 + .50 * u; L = np.r_[np.c_[w, z], np.c_[-w[::-1], z[::-1]]]; n = len(L); V = np.r_[np.c_[L[:, 0], np.zeros(n), L[:, 1]], np.c_[L[:, 0], np.full(n, .095), L[:, 1]]]; F = [(k, (k + 1) % n, (k + 1) % n + n) for k in range(n)] + [(k, (k + 1) % n + n, k + n) for k in range(n)]
    for o, s in ((0, -1), (n, 1)):
        for k in range(1, n // 2 - 1): a, b, c, d = o + k, o + k + 1, o + n - 1 - k - 1, o + n - 1 - k; F += [(a, b, c), (a, c, d)] if s > 0 else [(a, c, b), (a, d, c)]
    P = [smooth(Part(V, np.array(F), m, bake='vtx'), 35), box(-.026, .070, .10, .026, .112, .50, m, .004), box(-.036, .060, .50, .036, .085, .64, m, .004), box(-.070, .095, -.235, .070, .108, -.215, m, .002), lathe([(.050, 0), (.056, 0), (.056, .003), (.050, .003)], 26, m, bake='vtx').rot('x', -math.pi / 2).move(0, .0955, .0)]
    P += [tube([(x, .112, -.222), (x * .8, .117, .50), (x * .9, .092, .56)], .0009, 4, m, caps=False, bake='vtx') for x in np.linspace(-.017, .017, 6)] + [T for s in (-1, 1) for k in range(3) for T in (tube([(s * .034, .072, .525 + k * .038), (s * .062, .072, .525 + k * .038)], .0045, 6, m, bake='vtx'),)]; return P
def lollipops(m='lacquer', seed=3):
    """A round dish, heaped."""
    r = np.random.default_rng(seed); P = [lathe([(0, .012), (.09, .012), (.17, .045), (.205, .082), (.212, .080), (.176, .036), (.10, 0), (0, 0)], 40, m, bake='vtx')]
    for k in range(64):
        d = .165 * math.sqrt(r.random()); a = r.uniform(0, math.tau); z = .040 + .055 * (1 - (d / .17) ** 2) + r.uniform(-.006, .012); b = r.uniform(0, math.tau); e = r.uniform(-.1, .7); q = np.array([math.cos(a) * d, math.sin(a) * d, z]); v = np.array([math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)]); P += [sphere(.0125, 9, 6, m).move(*q), tube([q + v * .010, q + v * .072], .0019, 5, m, bake='vtx')]
    return P
def dispenser(m='lacquer', number='1009'):
    """PLEASE Take A Number. A flat sign on a stand, an arrow down it, the round housing below, and the next ticket out."""
    P = [box(-.075, -.055, 0, .075, .055, .014, m, .006), box(-.012, -.010, .014, .012, .010, .16, m, .003), box(-.082, .012, .150, .082, .021, .395, m, .012)]
    P += [box(-.074, .021, .158, .074, .0235, .387, m, .010), lathe([(0, 0), (.070, 0), (.074, .006), (.074, .030), (.066, .040), (0, .042)], 34, m, bake='vtx').rot('x', -math.pi / 2).move(0, .010, .115)]
    ar = [(-.022, .0246, .345), (.022, .0246, .345), (.022, .0246, .270), (.048, .0246, .270), (0, .0246, .205), (-.048, .0246, .270), (-.022, .0246, .270)]; V = np.r_[np.array(ar), np.array(ar) - [0, .002, 0]]; F = [(1, 0, 6), (1, 6, 2), (3, 5, 4)] + [t for k in range(7) for t in ((k, (k + 1) % 7, (k + 1) % 7 + 7), (k, (k + 1) % 7 + 7, k + 7))]; P.append(flat(Part(V, np.array(F), m, bake='vtx')))
    # the ticket: paper, the one white thing in the room
    n = 9; w = .034; t = np.linspace(0, 1, n); L = np.c_[.046 + .034 * t ** 1.6, .084 - .072 * t]; V = np.array([(s * w, y, z) for y, z in L for s in (-1, 1)]); F = [f for k in range(n - 1) for f in ((2 * k, 2 * k + 3, 2 * k + 1), (2 * k, 2 * k + 2, 2 * k + 3))]; F = F + [(a, c, b) for a, b, c in F]; tk = Part(np.r_[V, V], np.array([f if i < len(F) // 2 else tuple(x + len(V) for x in f) for i, f in enumerate(F)]), 'ticket', bake='vtx'); P.append(smooth(tk, 40))
    D = digits(number, .054, .021, 'ticketink'); [q.rot('x', .53).move(0, .0712, .0265) for q in D]; return P + D
def lateclock(m='lacquer', time='10:59'):
    """A travelling clock with figures, an hour behind the others."""
    D = digits(time, .078, .026, 'latedigits', .0008); [q.move(0, .0125, .030) for q in D]; return [box(-.055, -.012, 0, .055, .012, .082, m, .004), box(-.048, .0105, .018, .048, .0122, .068, m, .002)] + D
