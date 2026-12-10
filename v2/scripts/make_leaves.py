"""The leaf atlas for the lawn's trees: four sprays of leaves, one to a quarter, drawn with alpha.

    python3 make_leaves.py OUT.webp

  0 (top left)     fine: a twig of bipinnate leaves, many small leaflets (rain tree, narra, ironwood, elephant ear)
  1 (top right)    broad: a rosette of big obovate leaves at a twig's end (tropical almond, kapok)
  2 (bottom left)  elliptic: a twig of alternate glossy elliptic leaves (marble tree, lignum vitae, torchwood, turpentine)
  3 (bottom right) round: a few round leathery leaves with red veins (sea grape)
The twig's base is at the bottom centre of each quarter (v = 0 in the card's own coordinates), its tip toward the top.
Drawn at twice the size and reduced; the colour is bled into the clear margins so the mipmaps don't fringe dark.
"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 1024; Q = S          # each quarter is Q at the drawing scale (2x of the 512 it ends as)
img = Image.new('RGBA', (2 * Q, 2 * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
R = random.Random(4)


def col(base, j=.12, light=1.0):
    h = [max(0, min(255, int(c * light * (1 + R.uniform(-j, j))))) for c in base]; return tuple(h) + (255,)


def leaf(ox, oy, ang, L, W, base, shape='ellipse', light=1.0, vein=True, stalk=0.0, red=False):
    """One leaf from (ox, oy) pointing at ang (radians, screen), length L, width W."""
    ca, sa = math.cos(ang), math.sin(ang); P = lambda u, v: (ox + ca * u - sa * v, oy + sa * u + ca * v)
    if stalk: d.line([P(0, 0), P(stalk, 0)], fill=(70, 80, 40, 255), width=max(2, int(W * .08))); ox, oy = P(stalk, 0); P = lambda u, v, ox=ox, oy=oy: (ox + ca * u - sa * v, oy + sa * u + ca * v)
    pts = []
    for k in range(25):
        t = k / 24
        if shape == 'ellipse': w = math.sin(math.pi * t) ** .8
        elif shape == 'obovate': w = math.sin(math.pi * t ** 1.45) ** .7
        elif shape == 'round': w = math.sqrt(max(0, 1 - (2 * t - 1) ** 2))
        else: w = math.sin(math.pi * t) ** 1.1           # 'leaflet': narrow oblong
        pts.append((t * L, w * W / 2))
    outline = [P(u, v) for u, v in pts] + [P(u, -v) for u, v in reversed(pts)]
    c = col(base, light=light); xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
    x0, y0, x1, y1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); sh = lambda q: (q[0] - x0, q[1] - y0)
    ld.polygon([sh(q) for q in outline], fill=c)
    half = [P(u, v) for u, v in pts] + [P(u, 0) for u, v in reversed(pts)]      # the fold along the midrib: one half lighter
    ld.polygon([sh(q) for q in half], fill=tuple(min(255, int(x * 1.09)) for x in c[:3]) + (255,))
    if vein and L > 30:
        vc = tuple(min(255, int(x * 1.18)) for x in c[:3]) + (255,); ld.line([sh(P(0, 0)), sh(P(L * .92, 0))], fill=vc, width=max(1, int(W * .035)))
        if shape in ('ellipse', 'obovate', 'round'):
            for k in range(1, 7):
                u = L * k / 7.5; w = W / 2 * math.sin(math.pi * u / L) ** .8
                for s in (-1, 1): ld.line([sh(P(u, 0)), sh(P(u + w * .6, s * w))], fill=vc[:3] + (110,), width=max(1, int(W * .015)))
        if red: ld.line([sh(P(0, 0)), sh(P(L * .9, 0))], fill=(150, 52, 40, 255), width=5)
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon([sh(q) for q in outline], fill=255)
    lay.putalpha(mask); img.alpha_composite(lay, (x0, y0))


def twig(pts, w, c=(86, 70, 48, 255)):
    for a, b in zip(pts, pts[1:]): d.line([a, b], fill=c, width=w)


GREEN = (58, 92, 34); DEEP = (38, 70, 30); YEL = (104, 116, 42); OLIVE = (74, 88, 38)

# 0: fine, bipinnate
ox, oy = Q / 2, Q - 20; main = [(ox + 30 * math.sin(t * 2.2), oy - t * (Q - 80)) for t in (k / 20 for k in range(21))]; twig(main, 9)
for i in range(1, 11):
    t = i / 11; bx, by = main[int(t * 20)]
    for s in (-1, 1):
        ang = -math.pi / 2 + s * (math.radians(55) - t * .3); Lp = Q * .36 * math.sin(math.pi * (t * .8 + .15)); ca, sa = math.cos(ang), math.sin(ang)
        twig([(bx, by), (bx + ca * Lp, by + sa * Lp)], 3, (90, 100, 50, 255))
        for k in range(2, 17):
            u = Lp * k / 17; px, py = bx + ca * u, by + sa * u; lw = Q * .05 * (1 - .4 * k / 17)
            for s2 in (-1, 1): leaf(px, py, ang + s2 * math.radians(70), lw, lw * .38, R.choice((GREEN, DEEP, OLIVE)), 'leaflet', light=R.uniform(.85, 1.2), vein=False)

# 1: broad obovate rosette
ox, oy = Q + Q / 2, Q - 20; twig([(ox, oy), (ox - 10, oy - Q * .3)], 14); cx, cy = ox - 10, oy - Q * .3
for k in range(9):
    ang = -math.pi / 2 + (k - 4) * .3 + R.uniform(-.1, .1); base = R.choice((GREEN, GREEN, DEEP, YEL)) if k != 6 else (150, 72, 30)
    leaf(cx, cy, ang, Q * R.uniform(.4, .5), Q * R.uniform(.2, .25), base, 'obovate', light=R.uniform(.9, 1.15), stalk=Q * .04)

# 2: elliptic, alternate along a twig
ox, oy = Q / 2, 2 * Q - 20; main = [(ox + 40 * math.sin(t * 3), oy - t * (Q - 60)) for t in (k / 20 for k in range(21))]; twig(main, 8)
for i in range(2, 21):
    t = i / 21; bx, by = main[int(t * 20)]; s = 1 if i % 2 else -1
    ang = -math.pi / 2 + s * math.radians(R.uniform(40, 65)); L = Q * .25 * (1 - .45 * t) + 30
    leaf(bx, by, ang, L, L * .42, R.choice((DEEP, GREEN, OLIVE)), 'ellipse', light=R.uniform(.85, 1.2), stalk=8)

# 3: round leathery
ox, oy = Q + Q / 2, 2 * Q - 20; twig([(ox, oy), (ox + 15, oy - Q * .35)], 13, (110, 60, 40, 255)); cx, cy = ox + 15, oy - Q * .35
for k in range(6):
    ang = -math.pi / 2 + (k - 2.5) * .55 + R.uniform(-.1, .1); L = Q * R.uniform(.34, .42)
    leaf(cx, cy, ang, L, L * 1.02, R.choice(((70, 96, 40), (80, 104, 44), (60, 88, 38))), 'round', light=R.uniform(.9, 1.15), stalk=Q * .05, red=True)

img = img.resize((S, S), Image.LANCZOS)
# bleed: colour into the clear margins from the nearest leaf, so the reductions don't darken the edges
rgb = img.convert('RGB'); a = img.getchannel('A'); pre = Image.composite(rgb, Image.new('RGB', img.size, (0, 0, 0)), a)
acc, w = pre, a
for r in (2, 6, 16, 40):
    b = pre.filter(ImageFilter.GaussianBlur(r)); bw = a.filter(ImageFilter.GaussianBlur(r))
    px, pw = b.load(), bw.load()
    fill = Image.new('RGB', img.size); fp = fill.load()
    for y in range(S):
        for x in range(S):
            k = pw[x, y]
            if k: c = px[x, y]; fp[x, y] = (min(255, c[0] * 255 // k), min(255, c[1] * 255 // k), min(255, c[2] * 255 // k))
    mask = bw.point(lambda v: 255 if v > 0 else 0)
    acc = Image.composite(acc, fill, w.point(lambda v: 255 if v > 0 else 0)); w = Image.composite(w, mask, w.point(lambda v: 255 if v > 0 else 0))
out = acc.copy(); out.putalpha(a); out.save(sys.argv[1], quality=88, method=6)
print(sys.argv[1], out.size)
