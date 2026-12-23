"""The look of the released pages: 48 layouts with nothing legible on them, only the shapes of text and the black over it. Invented; no document is copied."""
import sys, pathlib, math
import numpy as np, cv2
OUT = pathlib.Path(__file__).resolve().parents[1] / 'tex'; S = 2; PW, PH = 512 * S, 662 * S; rng = np.random.default_rng(1953)
class Page:
    def __init__(s, tone=244): s.a = np.full((PH, PW), tone, np.uint8); s.tone = tone
    def word(s, x, y, w, h, ink=70):
        """The shape of a word: upright strokes, joins, a few tails."""
        n = max(1, int(w / (h * .62))); q = x
        for i in range(n):
            t = rng.random(); up = h * (1.0 if t < .7 else 1.45); dn = h * (.38 if .9 < t else 0); k = max(1, int(h * .16)); cv2.line(s.a, (int(q), int(y - up)), (int(q), int(y + dn)), ink, k, cv2.LINE_AA)
            if rng.random() < .75: b = y - h * rng.choice([0.02, .5, .95]); cv2.line(s.a, (int(q), int(b)), (int(q + h * .42), int(b)), ink, k, cv2.LINE_AA)
            if rng.random() < .55: cv2.line(s.a, (int(q + h * .42), int(y - h * .9)), (int(q + h * .42), int(y)), ink, k, cv2.LINE_AA)
            q += h * .62
    def bar(s, x0, y0, x1, y1): cv2.rectangle(s.a, (int(x0), int(y0)), (int(x1), int(y1)), 6, -1)
    def line(s, x, y, w, h=7 * S, red=.2, ink=70, end=1.0):
        q = x; lim = x + w * end
        while q < lim:
            l = h * rng.uniform(1.0, 5.2)
            if q + l > lim: l = lim - q
            if l < h: break
            if rng.random() < red: m = min(lim - q, l * rng.uniform(1.2, 4)); s.bar(q - 2 * S, y - h * 1.35, q + m, y + h * .42); q += m + h * .5
            else: s.word(q, y, l, h, ink); q += l + h * .5
    def para(s, x, y, w, n, h=7 * S, lead=2.0, red=.2, ink=70, block=.12):
        i = 0
        while i < n:
            if rng.random() < block: k = int(min(n - i, rng.integers(2, 7))); s.bar(x - 3 * S, y - h * 1.4, x + w + 3 * S, y + (k - 1) * h * lead + h * .5); y += k * h * lead; i += k; continue
            s.line(x, y, w, h, red, ink, 1.0 if i < n - 1 else rng.uniform(.3, .9)); y += h * lead; i += 1
        return y
    def rule(s, x0, y, x1, t=1, ink=60): cv2.line(s.a, (int(x0), int(y)), (int(x1), int(y)), ink, t * S)
    def hand(s, x, y, w, h=14 * S, ink=60):
        q = x; pts = []
        while q < x + w: pts.append((q, y - h * .5 * rng.random() - (h * .7 if rng.random() < .15 else 0) + (h * .5 if rng.random() < .1 else 0))); q += h * rng.uniform(.16, .4)
        cv2.polylines(s.a, [np.array(pts, np.int32)], False, ink, max(1, S), cv2.LINE_AA)
    def scan(s):
        g = s.a.astype(np.float32); g += rng.normal(0, 2.2, g.shape); a = rng.uniform(-.006, .006); M = cv2.getRotationMatrix2D((PW / 2, PH / 2), math.degrees(a), 1); g = cv2.warpAffine(g, M, (PW, PH), borderValue=s.tone); e = np.linspace(0, 1, PW)[None]; g -= 14 * np.exp(-e * 60) + 8 * np.exp(-(1 - e) * 80)
        for _ in range(rng.integers(0, 14)): cv2.circle(g, (int(rng.integers(PW)), int(rng.integers(PH))), int(rng.integers(1, 3)), 90, -1)
        return cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (PW // S, PH // S), interpolation=cv2.INTER_AREA)
M_ = 58 * S; W_ = PW - 2 * M_
def email(red=.3, chain=1):
    p = Page(); y = 62 * S
    for c in range(chain):
        for k in range(rng.integers(3, 6)): p.word(M_, y, 34 * S, 7 * S, 40); (p.bar(M_ + 50 * S, y - 10 * S, M_ + rng.uniform(120, 300) * S, y + 3 * S) if rng.random() < .7 else p.line(M_ + 50 * S, y, 230 * S, red=0)); y += 15 * S
        p.rule(M_, y - 4 * S, PW - M_); y += 14 * S; y = p.para(M_, y, W_, int(rng.integers(4, 26 // chain)), red=red) + 20 * S
        if y > PH - 90 * S: break
    return p
def letter(red=.25):
    p = Page(); p.word(PW / 2 - 70 * S, 54 * S, 140 * S, 12 * S, 50); p.rule(PW / 2 - 100 * S, 64 * S, PW / 2 + 100 * S); y = 100 * S; p.line(M_, y, 90 * S, red=0); y += 26 * S
    for _ in range(3): p.line(M_, y, 150 * S, red=.6); y += 14 * S
    y += 12 * S
    for _ in range(4): y = p.para(M_, y, W_, int(rng.integers(3, 8)), red=red) + 12 * S
    p.hand(M_ + 10 * S, y + 22 * S, 110 * S); return p
def court(red=.25):
    p = Page(); y = 60 * S; p.rule(M_ - 6 * S, 0, M_ - 6 * S); cv2.line(p.a, (M_ - 8 * S, 0), (M_ - 8 * S, PH), 90, S); cv2.line(p.a, (PW - M_ + 8 * S, 0), (PW - M_ + 8 * S, PH), 90, S)
    for i in range(25): p.word(M_ - 30 * S, y, 9 * S, 7 * S, 90); (p.bar(M_, y - 10 * S, PW - M_, y + 4 * S) if rng.random() < .16 else p.line(M_ + (30 * S if rng.random() < .2 else 0), y, W_ - 30 * S, 8 * S, red)); y += 22 * S
    return p
def table(red=.2, cols=6, dense=1):
    p = Page(); y = 50 * S; p.line(M_, y, 180 * S, 9 * S, 0); y += 20 * S; xs = np.r_[M_, np.sort(rng.uniform(M_ + 30 * S, PW - M_ - 30 * S, cols - 1)), PW - M_]; h = (12 if dense else 18) * S; n = int((PH - y - 60 * S) / h)
    for r in range(n + 1):
        p.rule(M_, y - h * .75, PW - M_, 1, 150)
        if r < n:
            if rng.random() < .10: p.bar(M_, y - h * .72, PW - M_, y + h * .22)
            else:
                for c in range(cols):
                    if rng.random() < .85: (p.bar(xs[c] + 3 * S, y - h * .62, xs[c + 1] - 4 * S, y + h * .14) if rng.random() < red else p.line(xs[c] + 4 * S, y, xs[c + 1] - xs[c] - 10 * S, 5.5 * S, 0, 80, rng.uniform(.3, 1)))
        y += h
    for x in xs: cv2.line(p.a, (int(x), 62 * S), (int(x), int(y - h * 1.7)), 150, S)
    return p
def form():
    p = Page(); p.word(M_, 46 * S, 200 * S, 10 * S, 40); y = 66 * S
    for r in range(9):
        h = rng.choice([24, 30, 44]) * S; c = int(rng.integers(1, 4)); xs = np.linspace(M_, PW - M_, c + 1); cv2.rectangle(p.a, (M_, int(y)), (PW - M_, int(y + h)), 110, S)
        for i in range(c): cv2.line(p.a, (int(xs[i]), int(y)), (int(xs[i]), int(y + h)), 110, S); p.word(xs[i] + 4 * S, y + 9 * S, 40 * S, 4 * S, 110); (p.bar(xs[i] + 6 * S, y + 12 * S, xs[i + 1] - 10 * S, y + h - 5 * S) if rng.random() < .5 else p.hand(xs[i] + 10 * S, y + h - 7 * S, (xs[i + 1] - xs[i]) * .7, 9 * S))
        y += h
    p.para(M_, y + 22 * S, W_, int((PH - y - 90 * S) / (14 * S)), red=.35, block=.2); return p
def photos(n):
    p = Page(250); g = {1: (1, 1), 2: (1, 2), 4: (2, 2), 6: (2, 3), 12: (3, 4), 20: (4, 5)}[n]; mx, my = 46 * S, 56 * S; w, h = (PW - 2 * mx) / g[0], (PH - 2 * my) / g[1]
    for i in range(g[0]):
        for j in range(g[1]): x, y = mx + i * w, my + j * h; m = 5 * S; p.bar(x + m, y + m, x + w - m, y + h - m - (10 * S if n > 2 else 0)); (n > 2) and p.word(x + m, y + h - 3 * S, 30 * S, 4 * S, 110)
    return p
def note():
    p = Page(236); y = 90 * S
    for _ in range(int(rng.integers(5, 14))): (p.bar(M_ + 10 * S, y - 16 * S, M_ + rng.uniform(80, 260) * S, y + 5 * S) if rng.random() < .3 else p.hand(M_ + rng.uniform(0, 30) * S, y, rng.uniform(120, 340) * S)); y += 32 * S
    return p
def slip():
    p = Page(232)
    for k in range(4):
        y0 = (26 + k * 152) * S; cv2.rectangle(p.a, (M_, y0), (PW - M_, y0 + 140 * S), 90, S); p.word(M_ + 90 * S, y0 + 16 * S, 200 * S, 9 * S, 60)
        for r in range(5): y = y0 + (38 + r * 20) * S; p.rule(M_ + 6 * S, y + 4 * S, PW - M_ - 6 * S, 1, 160); p.word(M_ + 8 * S, y, 24 * S, 5 * S, 100); (p.bar(M_ + 44 * S, y - 10 * S, M_ + rng.uniform(140, 330) * S, y + 3 * S) if rng.random() < .55 else p.hand(M_ + 46 * S, y, rng.uniform(70, 260) * S, 11 * S))
    return p
def book():
    p = Page(); y = 50 * S
    for r in range(17):
        for c in (0, 1): x = M_ + c * (W_ / 2 + 8 * S); p.bar(x, y - 9 * S, x + rng.uniform(60, 130) * S, y + 2 * S); [p.line(x, y + (12 + 9 * k) * S, 150 * S, 5 * S, .45, 80, rng.uniform(.5, 1)) for k in range(2)]
        y += 34 * S
    return p
def black(m=0): p = Page(); p.bar(m * S, m * S, PW - m * S, PH - m * S); return p
def almost(n): p = Page(250); y = rng.uniform(80, 500) * S; [p.line(M_, y + i * 16 * S, W_, red=.3, end=rng.uniform(.3, 1)) for i in range(n)]; return p
P = [email(.3), email(.45), email(.2, 2), email(.35, 3), email(.5, 2), letter(), letter(.4), court(), court(.4), table(), table(.4, 4), table(.15, 8), form(), form(), photos(1), photos(2), photos(4), photos(6), photos(12), photos(20), note(), note(), slip(), book(), black(0), black(26), black(40), almost(1), almost(3), almost(0), email(.7), email(.85), letter(.7), court(.6), table(.7, 5), email(.25, 3), email(.4), letter(.15), court(.2), table(.3, 3, 0), form(), note(), book(), email(.6, 2), email(.1), photos(1), black(18), almost(2)]
A = np.full((4096, 4096), 244, np.uint8)
for i, p in enumerate(P[:48]): r, c = divmod(i, 8); im = p.scan(); im = im if i not in (24,) else np.full_like(im, 6); y = r * 682; A[y + 10:y + 672, c * 512:c * 512 + 512] = im; A[y:y + 10, c * 512:c * 512 + 512] = im[:1]; A[y + 672:y + 682, c * 512:c * 512 + 512] = im[-1:]
A[4092:] = A[4091:4092]
cv2.imwrite(str(OUT / 'pages.webp'), A, [cv2.IMWRITE_WEBP_QUALITY, 62]); cv2.imwrite(str(OUT / 'pages_s.webp'), cv2.resize(A, (2048, 2048), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 66])
# the stamp: E F T A and ten digits, for the numbers
D = np.full((64, 14 * 44), 255, np.uint8)
from PIL import Image, ImageDraw, ImageFont
f = None
for n in ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
    if pathlib.Path(n).exists(): f = ImageFont.truetype(n, 58); break
im = Image.fromarray(D); d = ImageDraw.Draw(im)
for i, ch in enumerate('0123456789EFTA'): w = d.textlength(ch, font=f); d.text((i * 44 + 22 - w / 2, 0), ch, fill=0, font=f)
im.save(OUT / 'stamp.png'); print([(q.name, q.stat().st_size // 1000) for q in sorted(OUT.glob('pages*')) + [OUT / 'stamp.png']])
