"""A scenic paper after the kind Jean Zuber printed in 1834, drawn from nothing: harbour, river, falls, stone arch. Flat tones, block on block.
Its people are cut out in black.    python zuber.py out.png [people=1]"""
import sys, math; import numpy as np, cairocffi as cairo, cv2
W, H = 8192, 640; R = np.random.default_rng(1834); TAU = math.tau
hx = lambda s: tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)); P = lambda *a: [hx(s) for s in a]
SF = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); X = cairo.Context(SF); X.set_antialias(cairo.ANTIALIAS_GOOD)
def per(x, seed, octs=5, f0=3, g=.5):
    r = np.random.default_rng(seed); y = np.zeros_like(x, float); a = 1.0; f = f0
    for _ in range(octs):
        for k in range(3): y += a * math.sqrt(1 / 3) * np.sin(TAU * (int(f * (1 + .37 * k)) * x / W) + r.uniform(0, TAU))
        a *= g; f *= 2.03
    return y
def poly(pts, c): X.new_path(); [X.line_to(*p) for p in pts]; X.close_path(); X.set_source_rgb(*c); X.fill()
def area(x, y, c, base=H): poly([(x[0], base), *zip(x, y), (x[-1], base)], c)
def stroke(pts, w, c, a=1.0): X.new_path(); [X.line_to(*p) for p in pts]; X.set_line_width(w); X.set_line_cap(cairo.LINE_CAP_ROUND); X.set_line_join(cairo.LINE_JOIN_ROUND); X.set_source_rgba(*c, a); X.stroke()
def wrapd(fn, x, reach):
    for d in (-W, 0, W):
        if x + d + reach > 0 and x + d - reach < W: X.save(); X.translate(d, 0); fn(); X.restore()
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
xs = np.arange(-8, W + 16, 8.0)

# ---- sky, shaded in one pass from blue to rose as his was
g = cairo.LinearGradient(0, 0, 0, 430); [g.add_color_stop_rgb(t, *hx(c)) for t, c in ((0, '7ea6bd'), (.22, '9dbcc6'), (.45, 'c6d3c8'), (.66, 'ecdfbf'), (.84, 'f0cfa4'), (1, 'e9b58c'))]; X.set_source(g); X.paint()
u, v = np.meshgrid(np.arange(0, W, 4), np.arange(0, 440, 4)); r = np.random.default_rng(5); n = np.zeros(u.shape)
for k in range(46): fx, fy = r.integers(2, 26), r.uniform(1, 9); n += np.sin(TAU * fx * u / W + r.uniform(0, TAU) + 1.6 * np.sin(v / 440 * TAU * fy * .5 + r.uniform(0, 6))) * np.sin(TAU * fy * v / 440 * .5 + r.uniform(0, TAU)) / (1 + fx * .08)
n = n / n.std(); env = np.exp(-((v - 175) / 95.) ** 2) * 1.25 - .55; FLD = cv2.GaussianBlur(cv2.resize((n + env * 1.3).astype(np.float32), (W, 440), interpolation=cv2.INTER_CUBIC), (0, 0), 2.2); puff = np.random.default_rng(8).normal(0, 1, (55, W // 8)).astype(np.float32); FLD += cv2.resize(cv2.GaussianBlur(puff, (0, 0), 1.5), (W, 440), interpolation=cv2.INTER_CUBIC) * .55
for th, c, off in ((.95, 'd9c9b4', 10), (1.15, 'ecdcc3', 4), (1.45, 'f7ecd6', -3)):
    cs, _ = cv2.findContours((FLD > th).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); X.new_path()
    for q in cs:
        if len(q) > 60: z = q[:, 0].astype(float); k = 9; z = sum(np.roll(z, i, 0) for i in range(-k, k + 1)) / (2 * k + 1); X.new_sub_path(); [X.line_to(float(p[0]), float(p[1]) + off) for p in z[::3]]; X.close_path()
    X.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); X.set_source_rgba(*hx(c), .92); X.fill(); X.set_fill_rule(cairo.FILL_RULE_WINDING)

# ---- leaves and trees
def leaf(x, y, s, a, c): ca, sa = math.cos(a) * s, math.sin(a) * s; X.move_to(x, y); X.curve_to(x + ca * .4 - sa * .42, y + sa * .4 + ca * .42, x + ca * .8 - sa * .3, y + sa * .8 + ca * .3, x + ca, y + sa); X.curve_to(x + ca * .8 + sa * .3, y + sa * .8 - ca * .3, x + ca * .4 + sa * .42, y + sa * .4 - ca * .42, x, y); X.set_source_rgb(*c); X.fill()
GREEN = P('20281a', '323d22', '4c5a2d', '707a3c', '9da055', 'cbc681'); FAR = P('5f7060', '73836c', '8a977a', 'a3ab8a', 'bcbd9b', 'cfcbaa'); OLIVE = P('2b2a17', '433f21', '625a2e', '87793f', 'ad9a58', 'd3bf80')
def clump(cx, cy, rx, ry, n, pal, s=9, lit=(-.55, -.75), hang=.2, rng=R):
    """A ball of leaves, dark ones first."""
    t = rng.uniform(0, TAU, n); q = np.sqrt(rng.random(n)); ux, uy = q * np.cos(t), q * np.sin(t); nz = np.sqrt(np.maximum(0, 1 - ux * ux - uy * uy)); sh = (ux * lit[0] + uy * lit[1] + nz * .35) * .62 + rng.normal(0, .17, n) + .32; o = np.argsort(sh); k = np.clip((sh * 5.4).astype(int), 0, 5); a = rng.normal(math.pi * .5, 1.5, n)
    poly([(cx + rx * .93 * math.cos(b) * (1 + .1 * math.sin(b * 7 + cx)), cy + ry * .93 * math.sin(b) * (1 + .1 * math.sin(b * 5 + cy))) for b in np.linspace(0, TAU, 26)], pal[0])
    for i in o: leaf(cx + ux[i] * rx, cy + uy[i] * ry, s * rng.uniform(.7, 1.3), a[i], pal[k[i]])
BARK = P('2a211a', '4a3a2b', '735d44', 'a08867')
def limb(p, a, L, w, d, tips, rng, bend=.25):
    pts = [p]; n = 7
    for i in range(n): a += rng.normal(0, bend / 2.2); pts.append((pts[-1][0] + math.cos(a) * L / n, pts[-1][1] + math.sin(a) * L / n))
    ws = np.linspace(w, w * .55, len(pts))
    for i in range(n): stroke([pts[i], pts[i + 1]], ws[i], BARK[0]); stroke([(pts[i][0] - ws[i] * .16, pts[i][1]), (pts[i + 1][0] - ws[i] * .16, pts[i + 1][1])], ws[i] * .55, BARK[1]); stroke([(pts[i][0] - ws[i] * .30, pts[i][1]), (pts[i + 1][0] - ws[i] * .30, pts[i + 1][1])], ws[i] * .20, BARK[2 + (i % 2)])
    if d == 0: tips.append(pts[-1]); return
    for k in range(rng.integers(2, 4)): limb(pts[-1 - (k % 3)], a + rng.normal(0, .62) + (k - .7) * .45, L * rng.uniform(.62, .82), w * .55, d - 1, tips, rng, bend)
    if d == 1: tips.append(pts[-1])
def tree(x, y, h, seed, pal=GREEN, lean=0.0, dense=1.0, s=9.5):
    def go():
        rng = np.random.default_rng(seed); tips = []; limb((x, y), -math.pi / 2 + lean, h * .42, h * .062, 3, tips, rng); [stroke([(x + k * h * .02, y - h * .02), (x + k * h * .05, y + h * .016)], h * .018, BARK[1]) for k in (-1, 1)]; T = sorted(tips, key=lambda p: -p[1]); L = []
        for p in T: r = h * rng.uniform(.085, .15); L.append((p[0], p[1], r * rng.uniform(1.1, 1.5), r * rng.uniform(.75, .95)))
        for cx, cy, a, b in L: clump(cx, cy, a, b, int(a * b * .20 * dense * (81 / s / s)), pal, s, rng=rng)
    wrapd(go, x, h)
def bush(x, y, w, h, seed, pal=GREEN, s=8):
    def go():
        rng = np.random.default_rng(seed)
        for i in range(max(2, int(w / h * 2))): a = h * rng.uniform(.45, .7); clump(x + rng.uniform(-w, w) * .5, y - h * rng.uniform(.25, .55), a * 1.25, a, int(a * a * .30 * (64 / s / s)), pal, s, rng=rng)
    wrapd(go, x, w + h)
def fir(x, y, h, seed, pal=GREEN):
    def go():
        rng = np.random.default_rng(seed); stroke([(x, y), (x, y - h)], h * .03, BARK[0])
        for i in range(int(h / 3.2)):
            t = i / (h / 3.2); w = h * .20 * (1 - t) ** .85 + 1.5; yy = y - h * .10 - h * .9 * t
            for s in (-1, 1): stroke([(x, yy - 2), (x + s * w * rng.uniform(.75, 1.1), yy + w * .30)], 3.0, pal[int(rng.integers(0, 3)) + (1 if s < 0 else 0)])
    wrapd(go, x, h)

# ---- the far country
def range_(base, amp, seed, c, facets, f0=3, octs=6, g=.52, sharp=1.0, n=900, hatch=None):
    y = base - amp * (np.abs(per(xs, seed, octs, f0, g)) if sharp > 1 else per(xs, seed, octs, f0, g)); area(xs, y, c); X.save(); X.new_path(); X.move_to(xs[0], H); [X.line_to(a, b) for a, b in zip(xs, y)]; X.line_to(xs[-1], H); X.close_path(); X.clip(); r = np.random.default_rng(seed + 9)
    for i in range(n): k = int(r.integers(2, len(xs) - 2)); L = r.uniform(12, 70); s = 1 if y[k + 1] > y[k - 1] else -1; w = r.uniform(3, 10); d = r.uniform(0, 60) * r.random(); a = .75 + r.normal(0, .15); x0, y0 = xs[k], y[k] + d; poly([(x0, y0), (x0 + s * L * a, y0 + L * .8), (x0 + s * L * a + w * 1.6 * s, y0 + L * .8 + 2), (x0 + w * s, y0 + 1)], facets[int(r.integers(len(facets)))])
    X.restore(); return y
m1 = range_(352, 34, 11, hx('b2bcc0'), P('bcc5c6', 'a7b3b9', 'c6ccc8'), 4, 6, .55, 2, 700)
m2 = range_(382, 26, 23, hx('98a8a6'), P('a4b2ac', '8b9d9d', 'b0baaf'), 5, 6, .55, 2, 900)
WL = 424                                                                                          # the water's edge
def water(x0, x1, y0=WL, y1=H, seed=3, n=2600):
    X.save(); X.rectangle(x0, y0, x1 - x0, y1 - y0); X.clip(); gg = cairo.LinearGradient(0, y0, 0, y1); [gg.add_color_stop_rgb(t, *hx(c)) for t, c in ((0, 'dcd8bf'), (.12, 'c3d1c6'), (.45, '9fbcbd'), (1, '6f959d'))]; X.set_source(gg); X.paint(); r = np.random.default_rng(seed); C = P('e6e6d2', 'b7cbc5', '86a8ac', '638b95', 'cfdcd0')
    for i in range(int(n * (x1 - x0) / 2000)): t = r.random() ** 1.4; y = y0 + (y1 - y0) * t; L = 8 + 70 * t * r.random() + 10; x = r.uniform(x0 - 40, x1); stroke([(x, y), (x + L * .5, y - 1 - 2 * t), (x + L, y)], .8 + 2.6 * t, C[int(r.integers(5))], .8)
    X.restore()
water(-10, 3650, seed=3); water(5480, 5900, seed=4); water(7300, W + 10, seed=5)
def hill(x0, x1, top, base, seed, c, pal=FAR, trees=60, s=6, th=26):
    x = np.arange(x0, x1 + 8, 8.0); t = (x - x0) / (x1 - x0); y = base - (base - top) * np.sin(np.pi * np.clip(t, 0, 1)) ** .7 * (1 + .16 * per(x, seed, 5, 40, .6)); poly([(x0, base), *zip(x, y), (x1, base)], c); r = np.random.default_rng(seed)
    for i in sorted(range(trees), key=lambda _: r.random()): k = int(r.integers(4, len(x) - 4)); d = r.random() ** 1.3 * (base - y[k]) * .9; q = th * r.uniform(.6, 1.2); clump(x[k], y[k] + d - q * .35, q * 1.1, q * .75, int(q * q * .38), pal, s, rng=r)
def house(x, y, w, h, c='ebe0c8', roof='a4614a', sh='c9b793', n=3, floors=2):
    poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], hx(c)); poly([(x + w, y), (x + w, y - h), (x + w * 1.28, y - h * .94), (x + w * 1.28, y - h * .06)], hx(sh)); poly([(x - w * .04, y - h), (x + w * .12, y - h * 1.36), (x + w * 1.1, y - h * 1.36), (x + w * 1.04, y - h)], hx(roof)); poly([(x + w * 1.04, y - h), (x + w * 1.1, y - h * 1.36), (x + w * 1.31, y - h * .93)], hx(sh))
    for f in range(floors): [poly([(x + w * (i + .32) / n, y - h * (f + .25) / floors), (x + w * (i + .32) / n, y - h * (f + .72) / floors), (x + w * (i + .68) / n, y - h * (f + .72) / floors), (x + w * (i + .68) / n, y - h * (f + .25) / floors)], hx('6c6a60')) for i in range(n)]
def steeple(x, y, h): house(x - h * .12, y, h * .26, h * .30, n=2); poly([(x - h * .05, y - h * .30), (x - h * .05, y - h * .62), (x + h * .05, y - h * .62), (x + h * .05, y - h * .30)], hx('efe6d2')); poly([(x + .0, y - h * .30), (x, y - h * .62), (x + h * .05, y - h * .62), (x + h * .05, y - h * .30)], hx('cdbd9c')); poly([(x - h * .045, y - h * .62), (x, y - h), (x + h * .045, y - h * .62)], hx('8f8a80'))
def town(x0, x1, y, seed, k=1.0):
    r = np.random.default_rng(seed)
    for row in (2, 1, 0):
        x = x0 + r.uniform(0, 20)
        while x < x1: w = r.uniform(16, 38) * k; h = r.uniform(16, 32) * k; house(x, y - row * 13 * k, w, h, ['ebe0c8', 'e2d3b2', 'd8b99a', 'f0e8d6'][int(r.integers(4))], ['a4614a', '8c7f72', '96705a'][int(r.integers(3))], n=int(r.integers(2, 4))); x += w * r.uniform(1.25, 1.6)
        if row: [steeple(r.uniform(x0, x1), y - row * 13 * k, r.uniform(80, 120) * k) for _ in range(2)]
def ship(x, y, s, seed=0, masts=3):
    r = np.random.default_rng(seed)
    for i in range(16): stroke([(x - s * .6 + r.uniform(0, s * 1.1), y + 3 + i * s * .018), (x - s * .5 + r.uniform(0, s * 1.1), y + 3 + i * s * .018)], 2, hx('55686b'), .5)
    poly([(x - s * .52, y - s * .115), (x - s * .44, y), (x + s * .40, y), (x + s * .55, y - s * .14), (x + s * .3, y - s * .10), (x - s * .3, y - s * .085)], hx('2c2a26')); stroke([(x - s * .49, y - s * .072), (x + s * .47, y - s * .085)], s * .022, hx('d9c79d')); stroke([(x + s * .5, y - s * .13), (x + s * .78, y - s * .22)], s * .012, hx('5a4632'))
    for m in range(masts):
        mx = x - s * .30 + m * s * (.60 / max(1, masts - 1)); mh = s * (.80, .95, .84)[m % 3]; stroke([(mx, y - s * .08), (mx, y - mh)], s * .012, hx('5a4632'))
        for q, (a, b, w) in enumerate(((.12, .36, .17), (.38, .58, .145), (.60, .76, .115), (.78, .89, .08))):
            ya, yb = y - mh * a - s * .05, y - mh * b - s * .05; ww = s * w; X.new_path(); X.move_to(mx - ww * .85, yb); X.line_to(mx + ww * .85, yb); X.curve_to(mx + ww * 1.35, (ya + yb) / 2, mx + ww * 1.25, ya, mx + ww, ya); X.curve_to(mx + ww * .3, ya - s * .03, mx - ww * .3, ya - s * .03, mx - ww, ya); X.curve_to(mx - ww * .7, ya, mx - ww * .55, (ya + yb) / 2, mx - ww * .85, yb); X.set_source_rgb(*hx('ead9b8')); X.fill_preserve(); X.save(); X.clip(); poly([(mx + ww * .25, yb), (mx + ww * 2, yb), (mx + ww * 2, ya), (mx + ww * .45, ya)], hx('cdb58c')); poly([(mx - ww * 1.2, yb), (mx - ww * .55, yb), (mx - ww * .4, ya), (mx - ww * 1.2, ya)], hx('f7edd6')); X.restore()
    stroke([(x + s * .74, y - s * .21), (x + s * .30, y - s * .78)], 1, hx('5a4632')); stroke([(x - s * .5, y - s * .1), (x - s * .3, y - s * .74)], 1, hx('5a4632'))
def rockface(pts, seed, n=400, pal=P('4d463d', '6f665a', '938873', 'b8ab91', 'd6cab0'), size=(16, 60), vertical=.7):
    ys = [p[1] for p in pts]; xx = [p[0] for p in pts]; poly(pts, pal[1]); X.save(); X.new_path(); [X.line_to(*p) for p in pts]; X.close_path(); X.clip(); r = np.random.default_rng(seed)
    for i in range(n): cx, cy = r.uniform(min(xx), max(xx)), r.uniform(min(ys), max(ys)); a, b = r.uniform(*size), r.uniform(*size) * vertical; k = np.sort(r.uniform(0, TAU, int(r.integers(4, 7)))); lit = np.clip(.5 - .5 * math.sin(cx * .013 + seed) + r.normal(0, .28), 0, .99); poly([(cx + a * .6 * math.cos(q), cy + b * math.sin(q)) for q in k], pal[int(lit * 5)])
    X.restore()

# A. the harbour
hill(-60, 640, 372, WL, 31, hx('9aa58c'), trees=40, s=5, th=18); hill(1040, 1980, 352, WL + 2, 32, hx('93a086'), trees=70, s=5, th=20); town(250, 900, WL - 2, 7, .95); town(1180, 1500, WL - 6, 8, .7)
for x, y, s, k in ((980, 462, 150, 2), (420, 486, 210, 3), (1330, 452, 84, 5), (1600, 470, 120, 6), (120, 455, 80, 8), (1500, 500, 60, 9), (8010, 470, 150, 12), (7880, 448, 70, 14)): ship(x, y, s, k, 3 if s > 90 else 2)
# B. the river between its hills
hill(1820, 2620, 250, WL + 8, 41, hx('7f9077'), trees=210, s=6, th=26); hill(2900, 3760, 214, WL + 10, 42, hx('77886d'), trees=260, s=6, th=28); hill(2380, 3060, 318, WL + 4, 43, hx('90a08a'), trees=110, s=5, th=20)
poly([(2060, WL + 26), (2120, WL - 4), (2560, WL - 10), (2660, WL + 22)], hx('b9b584')); [house(2160 + i * 62, WL + 2, 46, 26, 'eadfc7', '8c7f72', n=5, floors=2) for i in range(6)]
for i in range(16): x = 2110 + i * 34; poly([(x, WL + 17), (x + 9, WL + 2), (x + 18, WL + 17)], hx('f5eedd')); poly([(x + 9, WL + 2), (x + 18, WL + 17), (x + 11, WL + 17)], hx('cdbf9f'))
ship(2820, 470, 100, 21, 2); ship(2700, 446, 52, 22, 2)
# C. the falls
hill(3600, 5560, 318, 420, 51, hx('76866a'), trees=330, s=6, th=26)
def falls():
    L = [(3660, 640), (3650, 420), (3760, 372), (3990, 366), (4080, 378)]; rockface([(3560, 640), (3580, 392), (3700, 366), (3930, 362), (4010, 380), (4030, 640)], 61, 420); rockface([(5010, 640), (5030, 384), (5120, 362), (5420, 366), (5560, 398), (5600, 640)], 62, 420)
    xs_ = np.linspace(3990, 5060, 220); br = lambda x: 372 + 30 * math.sin((x - 3990) / 1070 * math.pi) ** 2 * (1 if x else 1); r = np.random.default_rng(6); poly([(3990, 640), *[(x, br(x)) for x in xs_], (5060, 640)], hx('bcd2cf')); C = P('f8f6ea', 'e3ebe2', 'cadad5', 'a9c3c3', '86a9ad')
    for i in range(5200):
        x = r.uniform(3990, 5058); y = br(x) + r.random() ** 1.5 * 210; Ln = r.uniform(14, 90); w = r.uniform(1.2, 5); k = int(np.clip(abs(math.sin(x * .021) + .6 * math.sin(x * .053)) * 1.7 + r.normal(0, .7), 0, 4)); bow = (x - 4525) * .035; stroke([(x, y), (x + bow * .4, y + Ln * .5), (x + bow, y + Ln)], w, C[k], .85)
    for i in range(420): x = 3990 + 1070 * r.random(); stroke([(x - 12, br(x) - 1), (x + 14, br(x) + 1)], 3.2, C[int(r.integers(2, 5))], .9)
    for i in range(900): x = r.normal(4525, 330); y = 640 - abs(r.normal(0, 74)); a = r.uniform(12, 40); X.save(); X.translate(x, y); X.scale(a, a * .55); X.arc(0, 0, 1, 0, TAU); X.restore(); X.set_source_rgba(*C[int(r.integers(0, 3))], .20); X.fill()
    rockface([(4395, 440), (4380, 392), (4440, 376), (4545, 380), (4590, 404), (4570, 470), (4480, 480)], 64, 70, size=(8, 26)); bush(4485, 384, 150, 44, 65, s=6)
falls()
# D. the stone arch
hill(5540, 7760, 330, 470, 71, hx('6f8062'), trees=260, s=7, th=30)
def arch():
    c = [(5760, 640), (5740, 330), (5800, 214), (5960, 138), (6240, 112), (6620, 104), (6980, 122), (7210, 176), (7330, 260), (7380, 400), (7420, 640), (6890, 640), (6900, 520), (6880, 400), (6830, 306), (6740, 244), (6620, 220), (6500, 236), (6410, 288), (6352, 372), (6330, 480), (6340, 640)]
    X.save(); X.rectangle(6330, 200, 580, 440); X.clip(); gg = cairo.LinearGradient(0, 220, 0, 560); [gg.add_color_stop_rgb(t, *hx(q)) for t, q in ((0, 'c9d6cc'), (.45, 'efe0bf'), (1, 'd9c79a'))]; X.set_source(gg); X.paint(); hill(6320, 6930, 360, 520, 73, hx('9fae90'), trees=70, s=5, th=22); water(6300, 6930, 520, 640, 8, 5200); X.restore()
    rockface(c, 72, 2300, size=(14, 64), vertical=.55); r = np.random.default_rng(74)
    for i in range(150): x = r.uniform(6300, 6910); k = [(6340, 480), (6410, 288), (6500, 236), (6620, 220), (6740, 244), (6830, 306), (6900, 500)]; X.save(); X.new_path(); [X.line_to(*p) for p in c]; X.close_path(); X.clip(); j = int(r.integers(6)); t = r.random(); px, py = k[j][0] + (k[j + 1][0] - k[j][0]) * t, k[j][1] + (k[j + 1][1] - k[j][1]) * t; stroke([(px, py), (px + r.normal(0, 26), py - r.uniform(10, 46))], r.uniform(5, 13), P('3a342d', '4d463d', '5b5247')[int(r.integers(3))], .8); X.restore()
    for i in range(24): x = 5790 + i * 64 + r.uniform(-20, 20); y = np.interp(x, [5740, 5800, 5960, 6240, 6620, 6980, 7210, 7330], [330, 214, 138, 112, 104, 122, 176, 260]) + 10; (fir(x, y + 4, r.uniform(70, 120), 300 + i) if r.random() < .4 else bush(x, y + 6, 90, r.uniform(46, 76), 300 + i, s=7))
arch()

# ---- near ground
def bank(seed=81):
    y = 575 - 26 * per(xs, seed, 5, 3, .5); area(xs, y, hx('5c4d2f')); r = np.random.default_rng(seed); C = P('6f5d37', '8a7444', 'a68d56', 'c0a76c', '49522a', '5f6a33', '7f8443', '3a3a20')
    for i in range(9000): x = r.uniform(0, W); t = r.random(); yy = np.interp(x, xs, y) + t * (H - np.interp(x, xs, y)); L = 10 + 46 * r.random(); stroke([(x, yy), (x + L, yy + r.normal(0, 2.4))], r.uniform(1.5, 5), C[int(np.clip(r.normal(2.6, 1.8), 0, 7))], .9)
    for i in range(5200): x = r.uniform(0, W); yy = np.interp(x, xs, y) + r.random() * 40; h = r.uniform(8, 26); a = r.normal(0, .3); stroke([(x, yy), (x + a * h * .5, yy - h * .6), (x + a * h * 1.4, yy - h)], r.uniform(1, 2.2), GREEN[int(r.integers(1, 6))])
    return y
yb = bank(); gy = lambda x: float(np.interp(x % W, xs, yb))
for i, (x, w) in enumerate(((640, 130), (1760, 170), (2990, 120), (3560, 190), (5580, 210), (7480, 180), (8110, 90))): rockface([(x - w / 2, gy(x) + 34), (x - w * .42, gy(x) - w * .20), (x - w * .1, gy(x) - w * .42), (x + w * .24, gy(x) - w * .30), (x + w * .5, gy(x) + 34)], 90 + i, 90, size=(12, 40))
for x, h, s, l in ((1790, 560, 201, .10), (1940, 430, 202, -.06), (3500, 600, 203, .06), (3660, 420, 204, -.12), (5560, 600, 205, .08), (5700, 460, 206, -.05), (7560, 610, 207, -.05), (7700, 520, 208, .10), (60, 380, 209, .08), (2960, 330, 210, .05)): tree(x, gy(x) + 20, h, s, GREEN if s % 3 else OLIVE, l)
for i in range(64): x = R.uniform(0, W); bush(x, gy(x) + 22, R.uniform(60, 150), R.uniform(26, 58), 400 + i, GREEN if i % 3 else OLIVE, 7)

# ---- people, gone
def lady(x, y, h, f=1, parasol=False, shawl=True):
    q = lambda a, b: (x + f * a * h, y - b * h); X.new_path(); X.move_to(*q(-.175, 0)); X.curve_to(*q(-.185, .20), *q(-.13, .46), *q(-.050, .60)); X.curve_to(*q(-.075, .66), *q(-.070, .72), *q(-.040, .795)); X.line_to(*q(-.022, .84)); X.line_to(*q(.022, .84)); X.curve_to(*q(.060, .80), *q(.082, .73), *q(.050, .60)); X.curve_to(*q(.14, .46), *q(.190, .20), *q(.185, 0)); X.curve_to(*q(.09, -.022), *q(-.09, -.022), *q(-.175, 0)); X.fill()
    for s, a in ((-1, -.082), (1, .085)): X.save(); X.translate(*q(a, .735)); X.scale(h * .046, h * .062); X.arc(0, 0, 1, 0, TAU); X.restore(); X.fill()
    X.save(); X.translate(*q(.004, .895)); X.scale(h * .043, h * .055); X.arc(0, 0, 1, 0, TAU); X.restore(); X.fill(); X.new_path(); X.move_to(*q(-.055, .86)); X.curve_to(*q(-.095, .97), *q(-.01, 1.02), *q(.052, .975)); X.line_to(*q(.082, .985)); X.curve_to(*q(.070, .93), *q(.055, .88), *q(.040, .845)); X.close_path(); X.fill(); K = (0, 0, 0); stroke([q(-.082, .72), q(-.105, .60), q(-.030, .54)], h * .030, K); stroke([q(.085, .72), q(.125, .62), q(.120 if not parasol else .15, .66 if parasol else .53)], h * .030, K)
    if parasol: stroke([q(.15, .62), q(.115, 1.06)], h * .010, K); X.new_path(); X.move_to(*q(-.10, 1.035)); X.curve_to(*q(-.02, 1.20), *q(.20, 1.22), *q(.31, 1.085)); X.curve_to(*q(.20, 1.075), *q(.0, 1.050), *q(-.10, 1.035)); X.fill()
def gent(x, y, h, f=1, cane=True, hat=True, arm=0):
    q = lambda a, b: (x + f * a * h, y - b * h); X.new_path(); X.move_to(*q(-.075, .80)); X.curve_to(*q(-.10, .72), *q(-.065, .62), *q(-.052, .575)); X.line_to(*q(-.115, .315)); X.line_to(*q(-.040, .325)); X.line_to(*q(-.052, .035)); X.line_to(*q(-.010, .020)); X.line_to(*q(.004, .42)); X.line_to(*q(.030, .035)); X.line_to(*q(.085, .015)); X.line_to(*q(.090, .0)); X.line_to(*q(.022, .0)); X.line_to(*q(-.0, .02)); X.line_to(*q(-.002, 0)); X.line_to(*q(-.062, 0)); X.line_to(*q(-.05, .05)); X.move_to(*q(-.075, .80)); X.line_to(*q(-.030, .845)); X.line_to(*q(.030, .845)); X.line_to(*q(.082, .80)); X.curve_to(*q(.100, .70), *q(.060, .62), *q(.055, .575)); X.line_to(*q(.070, .42)); X.line_to(*q(.052, .06)); X.line_to(*q(-.045, .06)); X.line_to(*q(-.115, .315)); X.close_path(); X.fill()
    X.save(); X.translate(*q(.006, .885)); X.scale(h * .040, h * .050); X.arc(0, 0, 1, 0, TAU); X.restore(); X.fill(); K = (0, 0, 0)
    if hat: poly([q(-.066, .922), q(.074, .922), q(.074, .910), q(-.066, .910)], K); poly([q(-.043, .92), q(-.050, 1.025), q(.054, 1.025), q(.047, .92)], K)
    stroke([q(-.075, .78), q(-.105, .64), q(-.075, .50)], h * .036, K)
    if arm == 1: stroke([q(.075, .78), q(.15, .74), q(.26, .82)], h * .034, K)
    else: stroke([q(.078, .78), q(.115, .64), q(.150 if cane else .080, .53)], h * .036, K)
    if cane and not arm: stroke([q(.150, .54), q(.165, .0)], h * .010, K)
def seated(x, y, h, f=1): q = lambda a, b: (x + f * a * h, y - b * h); poly([q(-.17, 0), q(-.12, .22), q(-.075, .42), q(-.060, .53), q(.05, .53), q(.075, .40), q(.23, .30), q(.36, .0)], (0, 0, 0)); X.save(); X.translate(*q(.0, .60)); X.scale(h * .045, h * .055); X.arc(0, 0, 1, 0, TAU); X.restore(); X.fill(); X.new_path(); X.move_to(*q(-.050, .565)); X.curve_to(*q(-.10, .66), *q(-.03, .725), *q(.045, .685)); X.line_to(*q(.082, .695)); X.curve_to(*q(.070, .63), *q(.05, .58), *q(.035, .55)); X.close_path(); X.fill(); poly([q(-.028, .50), q(-.024, .58), q(.024, .58), q(.028, .50)], (0, 0, 0)); [stroke([q(a, .49), q(a * 1.7, .38), q(.10, .33)], h * .030, (0, 0, 0)) for a in (-.055, .05)]
if 'people=0' not in sys.argv:
    X.set_source_rgb(0, 0, 0); rr = np.random.default_rng(12)
    for x, h, k in ((300, 176, 'lg'), (520, 170, 'pg l'), (830, 160, 'g'), (1120, 172, 'g l'), (1290, 168, 'l g'), (1520, 178, 'lp'), (2140, 168, 'g g'), (2300, 172, 'l'), (2440, 176, 'g l'), (2660, 170, 'p'), (2720, 164, 'gl'), (3240, 176, 'g'), (3320, 172, 'lg'), (3860, 166, 'g'), (4080, 172, 'l g'), (4260, 178, 'gp'), (4560, 170, 'l p g'), (4840, 176, 'a l'), (5060, 168, 'g g'), (5280, 174, 'lp'), (5880, 170, 'g'), (6060, 176, 'l g'), (6300, 170, 'l'), (6480, 174, 'a l'), (6660, 170, 'gl'), (6900, 176, 'p g'), (7120, 168, 'g l'), (7340, 174, 'g'), (7860, 172, 'g l'), (8060, 176, 'p')):
        for i, c in enumerate(k):
            if c == ' ': x += 46; continue
            f = int(rr.choice((-1, 1))); y = gy(x) + rr.uniform(26, 44); hh = h * rr.uniform(.94, 1.05); X.set_source_rgb(0, 0, 0)
            {'l': lambda: lady(x, y, hh * .96, f), 'p': lambda: lady(x, y, hh * .95, f, True), 'g': lambda: gent(x, y, hh, f, rr.random() < .6), 'a': lambda: gent(x, y, hh, f, False, True, 1), 's': lambda: seated(x, y + 6, hh, f)}[c](); x += 58
LAST = 3020
def last():
    x, h = LAST, 178; y = gy(x) + 34; q = lambda a, b: (x + a * h, y - b * h); C = dict(d='b56a62', d2='8f4a48', d3='d39a8a', s='e9dcc0', s2='c9b48f', f='e2bd9a', b='d8c08c', b2='a8894f', k='4a3326')
    def fillp(path, c): X.set_source_rgb(*hx(c)); path(); X.fill()
    def skirt(l=-.175, r=.185): X.new_path(); X.move_to(*q(l, 0)); X.curve_to(*q(l - .01, .20), *q(l * .74, .46), *q(-.050, .60)); X.line_to(*q(.05, .60)); X.curve_to(*q(r * .74, .46), *q(r + .005, .20), *q(r, 0)); X.curve_to(*q(.09, -.022), *q(-.09, -.022), *q(l, 0))
    fillp(skirt, C['d']); X.save(); skirt(); X.clip(); r = np.random.default_rng(4)
    for i in range(34): a = r.uniform(-.17, .18); stroke([q(a * .28, .60), q(a * .75, .3), q(a, -.01)], r.uniform(2, 6), hx(C[('d2', 'd3', 'd')[int(r.integers(3))]]), .8)
    stroke([q(-.2, .045), q(0, .028), q(.2, .045)], 7, hx(C['s'])); stroke([q(-.2, .075), q(0, .058), q(.2, .075)], 2.4, hx(C['s2'])); X.restore()
    poly([q(-.050, .60), q(-.075, .72), q(-.040, .80), q(.044, .80), q(.082, .72), q(.050, .60)], hx(C['d2'])); poly([q(-.012, .845), q(-.02, .79), q(.025, .79), q(.018, .845)], hx(C['f']))
    for a in (-.084, .087): X.save(); X.translate(*q(a, .735)); X.scale(h * .046, h * .062); X.arc(0, 0, 1, 0, TAU); X.restore(); X.set_source_rgb(*hx(C['d3'])); X.fill()
    poly([q(-.085, .80), q(-.0, .765), q(.09, .80), q(.115, .70), q(.03, .66), q(.0, .56), q(-.04, .66), q(-.115, .69)], hx(C['s'])); stroke([q(-.115, .69), q(-.04, .66), q(0, .56), q(.03, .66), q(.115, .70)], 2, hx(C['s2'])); X.save(); X.translate(*q(.008, .892)); X.scale(h * .036, h * .048); X.arc(0, 0, 1, 0, TAU); X.restore(); X.set_source_rgb(*hx(C['f'])); X.fill()
    X.new_path(); X.move_to(*q(-.055, .86)); X.curve_to(*q(-.095, .97), *q(-.01, 1.02), *q(.052, .975)); X.line_to(*q(.082, .985)); X.curve_to(*q(.045, .955), *q(-.005, .93), *q(-.020, .85)); X.close_path(); X.set_source_rgb(*hx(C['b'])); X.fill(); stroke([q(-.058, .885), q(-.045, .955), q(.02, .985)], 3, hx(C['d2'])); stroke([q(-.082, .72), q(-.105, .60), q(-.030, .54)], h * .028, hx(C['d'])); stroke([q(.085, .72), q(.125, .62), q(.12, .53)], h * .028, hx(C['d'])); X.save(); X.translate(*q(.118, .515)); X.arc(0, 0, h * .016, 0, TAU); X.restore(); X.set_source_rgb(*hx(C['f'])); X.fill()
    for i in range(26): t = i / 25; yy = 1.03 - t * .66; stroke([q(-.23 + r.normal(0, .02), yy), q(-.05 + .13 * r.random() - .02 * t, yy - .012), q(.012 + r.normal(0, .035) - .05 * t, yy + r.normal(0, .006))], h * .036, (0, 0, 0))
    for i in range(5): xx = r.uniform(-.19, -.02); stroke([q(xx, .40), q(xx + .003, .40 - r.uniform(.05, .24))], 2.6, (0, 0, 0))
if 'people=0' not in sys.argv: last()
SF.flush(); A = np.frombuffer(SF.get_data(), np.uint8).reshape(H, W, 4)[:, :, :3].astype(np.float32); blk = A.max(2) < 3
# ---- a hundred and ninety years on the wall
r = np.random.default_rng(3); n = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32); f = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.0), (W, H)) * 2.2 + cv2.resize(cv2.GaussianBlur(n[::8, ::8], (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC) * 22; A = A * (1 + f[:, :, None] * .010) + f[:, :, None] * .5; w = 112
for i in range(0, W, w): A[:, i:i + w] *= r.normal(1, .013); A[:, i:i + 1] *= .84; A[:, i + 1:i + 2] *= 1.05
A[330:331] *= .9; A = A * .93 + np.array([150, 190, 212], np.float32) * .07; A[blk] = 0
cv2.imwrite(sys.argv[1], np.clip(A, 0, 255).astype(np.uint8)); print('drawn')
