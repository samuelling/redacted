"""The place laid at the head of a table for nobody. One page of the files lies over the plate: the household's budget for 2014 (EFTA01119283),
set again from its struck text. A bar of glass lies across one line of it, and there is a lamp to read it by.

The page's own text runs its amounts together. Which column each one stands in was worked out from the totals at the foot of the page: with every
amount where it is put here, all forty-seven rows and all twelve columns add up as the page says they do. The bars are Claude's, as long as the names."""
import math, numpy as np
from .mesh import *
PAPER, INK, WHITE, RULE = (228, 221, 205), (20, 19, 22), (255, 255, 255), (206, 199, 184)
SW, SH = 432, 279                                                                             # the sheet, in millimetres
# a row: what it is called (~x is a bar x letters long), its amounts as (column, thousands or as printed), its total
def _(s): return [(int(a), b) for a, b in (t.split(':') for t in s.split())]
ROWS = [('Payroll & Related Costs', '2:750,000 3:1,645,000 4:705,000 5:600,000 6:420,000 7:130,000 8:1,000,000 9:125,000 10:450,000', '5,825,000'), ('Property Insurance', '1:25,000 2:2,000 4:2,000 5:32,000 6:54,000 8:56,000 9:34,000 10:42,000 11:125,000 12:47,000', '419,000'),
    ('Dues, ~l, Ser', '2:4,000 5:11,000 6:15,000 9:5,000 10:5,000', '40,000'), ('Postage, Delivery, ~e', '1:7,500 4:3,000 7:20,000 11:1,000', '31,500'), ('Clothing / Gifts', '1:30,000', '30,000'), ('Tuition Assistance', '5:16,000', '16,000'), ('Entertainment', '9:3,000', '3,000'),
    ('Transportation', '1:20,000 2:12,500 9:engines- 10:175,000', '207,500'), ('~g', '1:100,000', '100,000'), ('Life Insurance', '1:9,400', '9,400'), ('Personal Items', '1:7,500', '7,500'), ('Office Supplies & Expense', '1:16,000 2:25,000 3:20,000 4:3,000 5:5,000 6:20,000 8:25,000 9:20,000 12:53,000', '187,000'),
    ('Accounting Fees', '2:165,000', '165,000'), ('Auto Expense (gas, repairs, ins)', '1:5,000 2:8,000 3:40,000 7:70,000 8:22,000 9:14,000 11:15,000', '174,000'), ('Education', '2:168,000', '168,000'), ('Computers / Electronic', '3:25,000', '25,000'),
    ('Capital Improvements', '5:850,000 6:140,000 7:50,000 8:500,000 9:150,000', '1,690,000'), ('~c Annual Compliance Fee', '9:7,500', '7,500'), ('Real Estate Taxes', '5:275,000 6:125,000 7:145,000 8:50,000 9:60,000', '655,000'), ('Taxes', '1:2,400,000 7:2,000 8:55,000 10:5,000', '2,462,000'),
    ('~b-1 Lines 60mm x 4%', '8:26,000 11:36,000', '62,000'), ('Cable TV', '7:8,000 9:6,000 10:2,500 11:3,000', '19,500'), ('Electric', '2:19,000 5:159,500 6:115,000 7:10,000 8:360,000 9:13,000', '676,500'), ('Gas / Steam / Propane', '5:115,000 6:105,000 8:2,500 9:6,000', '228,500'), ('Water', '5:2,000 9:8,500', '10,500'),
    ('Telephone/Internet', '1:23,000 2:17,000 3:27,000 4:36,000 5:10,000 6:25,000 8:13,000 10:20,000 11:3,000', '174,000'), ('Landscaping & ~n', '2:60,000 3:24,000 5:100,000 8:30,000', '214,000'), ('Shipping & Duties', '8:125,000', '125,000'),
    ('Repair & Maintenance', '4:10,000 5:100,000 6:220,000 7:16,000 8:265,000 9:20,000 10:100,000 11:850,000 12:45,000', '1,626,000'), ('Household Items', '5:26,000 6:26,000 7:15,000 8:50,000', '117,000'), ('Groceries', '2:16,000 5:88,000 6:15,000 7:23,000 8:45,000 9:13,000', '200,000'),
    ('Fuel', '5:20,000 8:80,000 10:426,500 11:100,000 12:25,000', '651,500'), ('Boats - Insurance, Dock & Mooring & Insurance & Repairs', '8:200,000', '200,000'), ('Animal Expenses', '6:20,000', '20,000'), ('Flight Training', '10:67,000 11:20,000 12:15,000', '102,000'), ('Handling Services', '10:15,000 11:5,000', '20,000'),
    ('Landing / Parking / Hanger', '10:18,000 11:20,000', '38,000'), ('Navigation Fee / Charts', '10:24,000 11:7,000', '31,000'), ('Miscellaneous', '1:12,600 2:3,500 3:14,000 4:16,000 5:10,500 6:12,000 7:6,000 8:19,500 11:15,000 12:15,000', '124,100'), ('Common Charges', '6:40,000', '40,000'),
    ('~c East 66th Street Expenses', '1:280,000', '280,000'), ('Legal', '5:200,000 8:16,000 9:20,000', '236,000'), ('Contract Labor', '1:18,000 4:15,000 6:60,000 7:30,000 9:20,000', '143,000'), ('Travel & Lodging', '1:250,000 2:5,000 3:5,000 4:10,000 5:30,000 6:88,000 8:15,000', '403,000'),
    ('Rent Expense', '1:106,000 2:45,000 8:45,000', '196,000'), ('Gifts - girls', '1:690,000', '690,000'), ('~h', '10:150,000', '150,000')]
FOOT = [('Totals', '1:4,000,000 2:1,300,000 3:1,800,000 4:800,000 5:2,650,000 6:1,500,000 7:525,000 8:3,000,000 9:525,000 10:1,500,000 11:1,200,000 12:200,000', '19,000,000'),
    ('Less: Capital Improvement / Purchases', '5:(850,000) 6:(140,000) 7:(50,000) 8:(500,000) 9:(150,000)', '(1,690,000)'), ('Totals', '1:4,000,000 2:1,300,000 3:1,800,000 4:800,000 5:1,800,000 6:1,360,000 7:475,000 8:2,500,000 9:375,000 10:1,500,000 11:1,200,000 12:200,000', '17,310,000')]
HEADS = {9: ('~i', '~i', '~h'), 10: ('~i', '~i', '~h', 'LLC'), 11: ('Boeing',), 12: ('~g', '~f'), 13: ('Totals',)}          # the first eight have none in the text
NOTE = 'G4 225 hours x 421 gallons per hour x $4.50'
LINE, TOP, X0, XT, CW, PT = 4.52, 9.6, 11.0, 421.0, 24.4, 11.0
GIRLS = next(i for i, r in enumerate(ROWS) if r[0] == 'Gifts - girls')
row_y = lambda i: TOP + (1.35 + 4 + i) * LINE                                                                   # the top of a row, down the page
def check():
    n = lambda s: 0 if s == 'engines-' else int(s.strip('()').replace(',', '')) * (-1 if s[0] == '(' else 1); S = [0] * 14
    for a, b, c in ROWS:
        assert sum(n(v) for _k, v in _(b)) == n(c), a
        for k, v in _(b): S[k] += n(v)
    assert S[1:13] == [n(v) for _k, v in _(FOOT[0][1])], S; assert sum(S) == n(FOOT[0][2]); return True


def page(fonts, k=2):
    """The page as it is printed, k times finer than it is kept. Returns the picture and its scale, in pixels to a millimetre."""
    from PIL import Image, ImageDraw, ImageFont; check(); s = 2560 / SW * k; im = Image.new('RGB', (round(SW * s), round(SH * s)), PAPER); d = ImageDraw.Draw(im); f = {(b, z): ImageFont.truetype(f'{fonts}/CourierPrime-{b}.ttf', z * .35278 * s) for b in (400, 700) for z in (PT, 8.0)}; adv = PT * .35278 * .6
    def text(x, y, t, b=400, z=PT, right=False):          # a bar covers what it strikes: white, a hair raised, as tape is
        a = z * .35278 * .6; import re; T = re.findall(r'~[a-z]|[^~]+', t); w = sum((ord(q[1]) - 96 if q[0] == '~' else len(q)) for q in T) * a; x = x - w if right else x
        for q in T:
            if q[0] == '~':
                n = (ord(q[1]) - 96) * a; r = [x * s, (y + .30) * s, (x + n) * s, (y + LINE - .42) * s]; d.rectangle([r[0] - .10 * s, r[1] - .08 * s, r[2] + .26 * s, r[3] + .34 * s], fill=(150, 144, 132)); d.rectangle(r, fill=WHITE); x += n
            else: d.text((x * s, (y + LINE * .76) * s), q, font=f[b, z], fill=INK, anchor='ls', stroke_width=1 if z == PT and b == 400 else 0, stroke_fill=INK); x += len(q) * a
    col = lambda c: XT if c == 13 else XT - 29.0 - (12 - c) * CW
    text(X0, TOP - .6, '2014 BUDGET / ~i', 700)
    for c, H in HEADS.items():
        for i, h in enumerate(H): text(col(c), TOP + (1.2 + 4 - len(H) + i) * LINE, h, 700, right=True)
    R = [(row_y(i), a, _(b), c, 400) for i, (a, b, c) in enumerate(ROWS)]; y = row_y(len(ROWS)) + LINE * .55; F = []
    for a, b, c in FOOT: F.append((y, a, _(b), c, 700)); y += LINE * 1.55
    for i in range(len(ROWS) + 1): yy = (row_y(i) + .05) * s; d.line([(X0 * s, yy), (XT * s, yy)], fill=RULE, width=max(1, round(.12 * s)))
    for y_, a, b, c, w in R + F:
        text(X0, y_, a, w); [text(col(k_), y_, v, w, right=True) for k_, v in b]; text(XT, y_, c, w, right=True)
    text(col(12), row_y(next(i for i, r in enumerate(ROWS) if r[0].startswith('Boats'))) - .35, NOTE, z=8.0, right=True)
    for y_, *_r in (F[0], F[2]): d.line([(col(1) - CW + 4) * s, (y_ - .3) * s, XT * s, (y_ - .3) * s], fill=INK, width=round(.28 * s))
    return im, s


# ---- the bar of glass: a rod with a flat foot. It makes what is under it taller, not wider
BR, BH, BL, BX = 14.5, 27.0, 300.0, 6.0                                                       # its radius, height and length; how far in from the page's edge it begins
ZC = BH - BR; FOOTW = math.sqrt(BR ** 2 - ZC ** 2); A0 = -math.asin(ZC / BR)
EYE = (-300., 780.)                                                                            # where it is read from: this far toward you, and up
def through(n=460, shift=0.0, ior=1.52):
    """For each place round the rod, from the near side of its foot over the top to the far side: which place on the page is seen in it (millimetres up the page from the bar's middle), and how clearly."""
    a = np.linspace(math.pi - A0, A0, n); P = np.c_[BR * np.cos(a), ZC + BR * np.sin(a)]; N = np.c_[np.cos(a), np.sin(a)]; D = P - np.array(EYE); D /= np.linalg.norm(D, axis=1)[:, None]; c = -(D * N).sum(1); ok = c > .02; e = 1 / ior; k = 1 - e * e * (1 - c * c); T = e * D + (e * c - np.sqrt(k))[:, None] * N; y = np.full(n, np.nan); w = np.zeros(n)
    for i in range(n):
        if not ok[i]: continue
        p, t, g = P[i], T[i], 1.0
        for b in range(3):          # to the foot, or off the inside of the round first
            s = -p[1] / t[1] if t[1] < 0 else 1e9; q = p + t * s
            if s < 1e8 and abs(q[0]) <= FOOTW: y[i] = q[0]; w[i] = g; break
            o = p - (0, ZC); B = t @ o; s = -2 * B; p = p + t * s; m = (p - (0, ZC)) / BR
            if math.degrees(math.acos(min(1, abs(t @ m)))) < math.degrees(math.asin(1 / ior)): break
            t = t - 2 * (t @ m) * m; g *= .55
        w[i] *= 1 - (1 - c[i]) ** 5
    return a, y, w


def strip(im, s, mid):
    """The rod's skin laid flat: the line of the page beneath it as the glass shows it. mid: where its middle lies, down the page."""
    import cv2; src = np.asarray(im).astype(np.float32); a, y, w = through(); n = len(a); W = round(BL * s / 2); u = (BX + (np.arange(W) + .5) / W * BL) * s; v = (mid - np.where(np.isnan(y), 0, y)) * s; mx = np.repeat(u[None], n, 0).astype(np.float32); my = np.repeat(v[:, None], W, 1).astype(np.float32); o = cv2.remap(cv2.GaussianBlur(src, (0, 0), .8), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    side = np.array([120, 142, 132], np.float32); k = np.clip(w, 0, 1)[:, None, None]; o = np.clip(o * 1.02, 0, 255) * k + side * (.40 + .45 * (np.sin(a) * .5 + .5))[:, None, None] * (1 - k); o *= np.array([.90, .945, .915], np.float32)          # what glass keeps of the light
    for at, wide, much in ((98, 3.0, .95), (103, 9, .16)): h = much * np.exp(-((np.degrees(a) - at) / wide) ** 2); o = o + (np.array([255, 253, 244], np.float32) - o) * h[:, None, None]          # the candles ahead of it, and the room behind you
    return np.clip(o, 0, 255).astype(np.uint8)          # row 0 is the near side of the foot


def under(im, s, mid):
    """What the glass does to the page beside it: a soft shade toward you, and in it the line of light it gathers."""
    A_ = np.asarray(im).astype(np.float32); y = np.arange(A_.shape[0]) / s - mid; x = np.arange(A_.shape[1]) / s; e = np.clip((x - BX + 2) / 4, 0, 1) * np.clip((BX + BL + 2 - x) / 4, 0, 1); d = .30 * np.exp(-((y - 8.5) / 5.5) ** 2) + .22 * np.exp(-(y / 9.5) ** 2); c = .42 * np.exp(-((y - 12.6) / .85) ** 2) + .16 * np.exp(-((y - 13.4) / 2.2) ** 2); A_ *= 1 - (d[:, None] * e[None])[..., None]; c = (c[:, None] * e[None])[..., None]; A_ += (np.array([255, 250, 236], np.float32) - A_) * c
    from PIL import Image; return Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8))


def write(out, fonts):
    from PIL import Image; out.mkdir(parents=True, exist_ok=True); im, s = page(fonts); mid = row_y(GIRLS) + LINE * .5 + SHIFT; b = Image.fromarray(strip(im, s, mid)); im = under(im, s, mid); sm = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    for q, n in ((sm, 'budget'), (b, 'bar')): q.save(out / f'{n}.webp', quality=90, method=6); q.resize((q.width // 2, q.height // 2), Image.LANCZOS).save(out / f'{n}_s.webp', quality=88, method=6)
    return im, b


SHIFT = 3.4                                                                                    # the rod lies this much nearer you than the line, so that the line stands in the middle of it
# ---- the things. Everything here lies as a place at table does: the middle of the plate at the origin, on the cloth, you at -y
V_ = lambda mm: SH / 2000 - mm / 1000                                                          # down the page, in metres from its middle
RIM = .0232
def lie(x, y):
    """How the sheet lies: on the plate's rim, sunk a little inside it, hanging over it at the sides; once folded in four, and carried."""
    r = np.hypot(x, y); z = RIM + .0012 - .0022 * np.clip(1 - (r / .132) ** 2, 0, 1) - .0135 * np.clip((np.abs(x) - .150) / .066, 0, 1) ** 1.7 + .0030 * np.exp(-np.abs(x) / .020) - .0016 * np.exp(-np.abs(y - .006) / .016) + .0034 * np.clip((x - .15) / .066, 0, 1) * np.clip((y - .07) / .07, 0, 1) * 3.2 + .0009 * np.sin(x * 31 + y * 17)
    rod = V_(row_y(GIRLS) + LINE * .5 + SHIFT); k = np.clip(1.6 - np.abs(y - rod) / .016, 0, 1) * np.clip(1.5 - (np.abs(x + SW / 2000 - (BX + BL / 2) / 1000) - .13) / .03, 0, 1); k = k * k * (3 - 2 * k); return z * (1 - k) + (RIM + .0010) * k          # flat under the rod
def paper():
    X, Y = np.linspace(-SW / 2000, SW / 2000, 57), np.unique(np.r_[np.linspace(-SH / 2000, SH / 2000, 35), V_(row_y(GIRLS) + LINE * .5 + SHIFT) + np.array([-.012, -.008, 0, .008, .012])]); nx, ny = len(X), len(Y); gx, gy = np.meshgrid(X, Y); x, y = gx.ravel(), gy.ravel(); V = np.c_[x, y, lie(x, y)]; a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).reshape(-1); F = np.r_[np.c_[a, a + 1, a + nx + 1], np.c_[a, a + nx + 1, a + nx]]; UV = np.c_[x / (SW / 1000) + .5, y / (SH / 1000) + .5]
    top = smooth(Part(V, F, 'budget', UV=UV, bake='vtx'), 60); return [top]
def rod():
    """The bar of glass: its skin carries what the glass shows; its foot and ends are bare."""
    m = 40; a = np.linspace(math.pi - A0, A0, m + 1); y0 = V_(row_y(GIRLS) + LINE * .5 + SHIFT); z0 = RIM + .0012; x0, x1 = -SW / 2000 + BX / 1000, -SW / 2000 + (BX + BL) / 1000; e = .0012; xs = np.r_[x0, np.linspace(x0 + e, x1 - e, 31), x1]; r = np.r_[BR - 1.2, np.full(31, BR), BR - 1.2]; V, UV = [], []
    for k, t in enumerate(a): c, s = math.cos(t), math.sin(t); V.append(np.c_[xs, y0 + r * c / 1000, z0 + np.maximum(0, ZC + r * s) / 1000]); UV.append(np.c_[(xs - x0) / (x1 - x0), np.full(len(xs), 1 - k / m)])
    n = len(xs); q = (np.arange(m)[:, None] * n + np.arange(n - 1)).reshape(-1); F = np.r_[np.c_[q, q + 1, q + n + 1], np.c_[q, q + n + 1, q + n]]; skin = smooth(Part(np.concatenate(V), F, 'budgetbar', UV=np.concatenate(UV), bake='vtx'), 80); (skin.N[:, 2].mean() < 0) and skin.flip(); out = [skin]
    for s, x in ((-1, x0), (1, x1)): pts = [(x, y0 + (BR - 1.2) * math.cos(t) / 1000, z0 + max(0, ZC + (BR - 1.2) * math.sin(t)) / 1000) for t in a]; c = np.r_[[(x, y0, z0 + ZC / 1000)], pts]; f = np.array([(0, i, i + 1) for i in range(1, len(pts))] + [(0, len(pts), 1)]); q = flat(Part(c, f, 'rodend', bake='vtx')); (q.N[:, 0].mean() * s < 0) and q.flip(); out.append(q)
    return out
def lamp():
    """A lamp for reading papers by, such as banks had: brass, with a shade of green glass, white inside. Its middle at the origin; the light falls toward -x. Returns the lamp and where its light is."""
    P = [lathe([(0.081, 0), (0.081, 0.006), (0.076, 0.012), (0.066, 0.017), (0.05, 0.02), (0.026, 0.024), (0.021, 0.029), (0.017, 0.034), (0, 0.034)], 40, 'brass', angle=35, bake='vtx'), lathe([(0.017, 0.032), (0.016, 0.036), (0.01, 0.043), (0.0135, 0.05), (0.01, 0.056), (0.0, 0.058)], 20, 'brass', angle=50, bake='vtx')]
    t = np.linspace(0, 1, 16); arm = np.c_[np.interp(t, [0, .55, 1], [0, 0, 0]) - .050 * np.clip((t - .5) / .5, 0, 1) ** 2, 0 * t, .05 + .285 * np.sin(np.minimum(t * 1.12, 1) * math.pi / 2) + 0 * t]; P.append(tube(arm, .0062, 12, 'brass', bake='vtx')); top = np.array([-.085, 0, .335])
    P += [lathe([(0, -0.012), (0.0085, -0.01), (0.011, -0.004), (0.011, 0.004), (0.0085, 0.01), (0, 0.012)], 14, 'brass', bake='vtx').rot('x', math.pi / 2).move(-.050, 0, .335)]
    # the shade: a trough with rounded ends, deeper in front
    prof = np.array([(.062, -.040), (.064, -.022), (.058, -.002), (.042, .017), (.018, .028), (-.012, .031), (-.042, .024), (-.066, .008), (-.083, -.014), (-.092, -.038), (-.095, -.046)]); u = np.linspace(0, len(prof) - 1, 31); pr = np.c_[[np.interp(u, np.arange(len(prof)), prof[:, k]) for k in (0, 1)]].T; pr = np.array([pr[max(0, i - 1):i + 2].mean(0) for i in range(len(pr))]); c = np.array([-.012, -.044]); S = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 31)); L = .134
    def shell(d, mat, out_):
        V = []
        for s in S: k = (1 - min(1, abs(s)) ** 5) ** .42; k = max(k, .02); q = c + (pr - c) * k; nrm = unit(q - c); q = q - nrm * d; V.append(np.c_[q[:, 0], np.full(len(q), s * (L - d)), np.maximum(q[:, 1], -.046)])
        n = len(pr); m = len(S); g = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).reshape(-1); F = np.r_[np.c_[g, g + 1, g + n + 1], np.c_[g, g + n + 1, g + n]]; p = smooth(Part(np.concatenate(V), F, mat, bake='vtx'), 75); out = (p.N * (p.V - [c[0], 0, c[1]])).sum(1).mean() > 0; (out != out_) and p.flip(); return p.move(*top)
    P += [shell(0, 'bankglass', True), shell(.0035, 'banklit', False)]
    P.append(lathe([(0.01, 0), (0.005, 0.003), (0.0075, 0.008), (0.0055, 0.013), (0, 0.016)], 14, 'brass', bake='vtx').move(top[0] - .010, 0, top[2] + .029))
    ch = np.array([(top[0] - .040, -.060, top[2] - .030 - i * .0042) for i in range(17)]); P += [sphere(.0017, 6, 4, 'brass', bake='vtx').move(*q) for q in ch] + [lathe([(0, .0), (.0042, .003), (.0050, .009), (.0030, .015), (0, .017)], 10, 'brass', bake='vtx').move(ch[-1][0], ch[-1][1], ch[-1][2] - .016)]
    return P, top + [-.016, 0, -.012]

def ray(parts, o, d):
    """How far it is from o along d to the first of these."""
    o, d = np.array(o, float), np.array(d, float); best = 1e9
    for p in parts:
        lo, hi = p.V.min(0) - .01, p.V.max(0) + .01; k = np.argmax(np.abs(d)); q = [i for i in range(3) if i != k]
        if any(o[i] < lo[i] or o[i] > hi[i] for i in q): continue
        a, b, c = (p.V[p.F[:, i]] for i in range(3)); e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = 1 / np.where(ok, det, 1); t = o - a; u = (t * h).sum(1) * f; r = np.cross(t, e1); v = (r @ d) * f; l = (e2 * r).sum(1) * f; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (l > 1e-4); best = min(best, l[m].min()) if m.any() else best
    return best
def outlet():
    """The socket the lamp is plugged into. Against a wall at y = 0, facing +y; low down."""
    P = [box(-.036, 0, -.058, .036, .0055, .058, 'plastic_white', .002, bake='vtx'), lathe([(0.0032, 0.0055), (0.0028, 0.0068), (0, 0.0072)], 10, 'brass', bake='vtx').rot('x', -math.pi / 2).move(0, 0, 0)]
    for z in (-.026, .026): P += [box(-.0165, .0055, z - .0145, .0165, .0072, z + .0145, 'plastic_white', .001, bake='vtx')] + [box(x - .0013, .0070, z - .0010, x + .0013, .0076, z + .0080, 'plastic_black', bake='vtx') for x in (-.0064, .0064)]
    return P + [box(-.012, .0072, .015, .012, .030, .038, 'flex', .004, bake='vtx')], (0, .030, .0265)
def lay(sc, px, y0, z, fonts, table, wall, chair, turn, jacket):
    """Lay the place: the plate's middle at (px, y0, z), you to the west of it. table: the cloth it stands on; wall: x where the wall with the socket is looked for, and where along it."""
    from .props import goblet, napkin, plate; write(sc.out, fonts); R = rotm('z', -math.pi / 2); at = lambda P: sc.add([q.rot('z', -math.pi / 2).move(px, y0, z) for q in P], 'place'); w = lambda q: R @ np.asarray(q, float) + (px, y0, z); n = 112
    at([*plate(n), tube([(.262, -.065, .009), (.262, .055, .009)], .0085, 12, 'plastic_black', bake='vtx'), tube([(.262, .010, .009), (.262, .076, .009)], .0096, 12, 'plastic_black', bake='vtx'), box(.2585, .022, .0175, .2655, .070, .0205, 'plastic_black', .001, bake='vtx')])
    g = goblet(44, True); at([g.copy().move(.092, .222, 0), g.copy().scale(.82).move(.176, .200, 0)]); at(napkin(0, -.325, -.238, -.10, .10)); at(paper()); at(rod())
    LX = .47; P, lit = lamp(); at([q.move(LX, 0, 0) for q in P]); lit = lit + (LX, 0, 0); aim = np.array([.13, -.02, 0]) - lit; sc.spot(tuple(w(lit)), tuple(unit(R @ aim)), (.62, .50, .33), 34, 82, r=.035, range=5, glow=None)
    # its flex: over the end of the table, down the cloth, along the floor to the only socket in the room
    a = w((LX + .070, -.028, .008)); xe = lambda zz, yy: -ray(table, (px - 1.6, yy, zz), (1, 0, 0)); yc = a[1] - .035; down = [(px - 1.6 + ray(table, (px - 1.6, yc, zz), (1, 0, 0)) - .0045, yc, zz) for zz in (z - .03, z - .12, z - .22, z - .34, z - .44, z - .505)]; edge = down[0][0]; wx, wy = wall; X = wx - ray(sc.parts, (wx, wy, .30), (-1, 0, 0)); S, tip = outlet(); sc.add([q.rot('z', -math.pi / 2).move(X, wy, .30) for q in S], 'place'); tip = R @ np.array(tip) + (X, wy, .30)
    K = [a, (px - .11, a[1] - .02, z + .0045), (edge + .012, yc, z + .0040), (edge - .0015, yc, z - .004), *down, (edge - .10, yc + .01, .06), (edge - .22, yc + .05, .017), (edge - .50, yc + .30, .014), (edge - .95, yc + .50, .015), (edge - 1.45, yc + .52, .014), (edge - 1.95, yc + .26, .015), (tip[0] + .26, wy + .10, .016), (tip[0] + .11, wy + .015, .060), (tip[0] + .055, wy, .20), (tip[0] + .030, wy, tip[2] - .012), tuple(tip)]
    K = np.array(K, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1) ** .5)]; q = np.linspace(0, t[-1], 190); C = np.empty((len(q), 3)); m = np.gradient(K, t, axis=0); i = np.clip(np.searchsorted(t, q, 'right') - 1, 0, len(t) - 2); h = t[i + 1] - t[i]; u = (q - t[i]) / h; u, h = u[:, None], h[:, None]; C = (2 * u ** 3 - 3 * u ** 2 + 1) * K[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (-2 * u ** 3 + 3 * u ** 2) * K[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]; C[:, 2] = np.maximum(C[:, 2], .006); sc.add(tube(C, .0032, 7, 'flex', caps=False, bake='vtx'), 'place')
    # the chair pushed back, and a jacket on it
    cx, cy = chair; sc.put('chair', mat4(rotm('z', turn), (cx, cy, 0)), tint=(1, 1, 1)); sc.solid = {*sc.solid, 'jacket', 'lining', 'horn'}          # the chair stops you, its jacket does not
    import pickle; sc.add([q.rot('z', turn).move(cx, cy, 0) for q in pickle.load(open(jacket, 'rb'))], 'place')


if __name__ == '__main__':
    import sys, pathlib; im, b = write(pathlib.Path('/tmp/pr/head'), '/home/claude/work/fonts'); print(im.size, b.size); a, y, w = through(); m = np.isfinite(y); print('seen', np.nanmin(y).round(1), np.nanmax(y).round(1)); print('taller by', (np.gradient(a) * -BR / np.gradient(y))[::23].round(2)); print(np.c_[np.degrees(a), y, w][::23].round(2))
