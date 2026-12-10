"""Pattern textures for refiner D's objects, drawn here with numpy so they can be remade: a Persian carpet's field,
medallion and borders; the modern, leaf, chevron, tartan, grid, striped and sisal rugs; wicker and basket weave;
white marble with grey veins; blue-and-white porcelain; a majolica charger; leopard, paisley and robe prints; striped
and damask upholstery; a plaid throw.

    python3 tex_d.py        (writes site/tex/d_<name>_diff.jpg, and _ndiff / _nor where a surface has relief)

Every texture tiles (the noise is made periodic by FFT), so a box-projected UV can run off its edge without a seam.
A design that must sit centred on its object (a carpet's medallion, a plate's crest) is drawn centred and then rolled
by half a tile: box UVs put the object's centre at the tile's corner.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent.parent / 'site' / 'tex'
TAU = math.tau


def noise(n, scale, seed, m=None):
    """Periodic smooth noise in [-1, 1], features about n/scale pixels across."""
    m = m or n
    r = np.random.default_rng(seed); w = r.standard_normal((m, n))
    fy = np.fft.fftfreq(m)[:, None] * m; fx = np.fft.fftfreq(n)[None, :] * n
    f = np.sqrt(fx ** 2 + fy ** 2); amp = np.exp(-(f / scale) ** 2)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * amp)); out -= out.mean(); return out / (np.abs(out).max() + 1e-9)


def fbm(n, seed, octaves=((4, 1), (12, .5), (40, .25), (120, .12)), m=None):
    return sum(a * noise(n, s, seed + i, m) for i, (s, a) in enumerate(octaves))


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def paint(img, mask, col):
    """Lay colour col over img where mask (0..1) is set."""
    m = np.clip(mask, 0, 1)[..., None]; img[:] = img * (1 - m) + np.asarray(col)[None, None, :] * m


def save(img, name, kind='diff'):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT / f'd_{name}_{kind}.jpg', quality=88)


def save_relief(h, name, k=2.0):
    """A height field in 0..1 as a tangent-space normal map (OpenGL green up) and a neutral grey copy for tinting."""
    gy, gx = np.gradient(h); nx, ny = -gx * k * h.shape[0] / 256, gy * k * h.shape[0] / 256; nz = np.ones_like(h)
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nor = np.stack([nx / L, ny / L, nz / L], -1) * .5 + .5; save(nor, name, 'nor')


def wool(img, seed, amt=.06):
    """A knotted pile's mottle: carpets are never flat colour."""
    n = noise(img.shape[1], img.shape[1] / 3, seed, img.shape[0]) * .6 + noise(img.shape[1], img.shape[1] / 12, seed + 7, img.shape[0]) * .4
    return np.clip(img * (1 + amt * n[..., None]), 0, 1)


def soft(d, w):
    """0 inside (d < 0), 1 outside, a soft edge w wide."""
    return np.clip(.5 - d / w, 0, 1)


# ------------------------------------------------------------------ carpets
def flowers(X, Y, cell, bg, c1, c2, c3, px, seed=0):
    """An all-over floral repeat as an image: eight-petalled rosettes alternating in colour on an offset lattice, small
    leaves between them, and two scrolling vines."""
    img = np.zeros(X.shape + (3,)) + bg
    col = np.floor(X / cell); gx = (X / cell) % 1 - .5; gy = (Y / cell + .5 * (col % 2)) % 1 - .5; row = np.floor(Y / cell + .5 * (col % 2))
    r = np.hypot(gx, gy); th = np.arctan2(gy, gx); alt = ((col + row) % 3)[..., None]
    pet = np.where(alt == 0, c1, np.where(alt == 1, c2, c3))
    m = soft((r - (.2 + .09 * np.cos(8 * th))) * cell, px)[..., None]; img = img * (1 - m) + pet * m
    paint(img, soft((r - .09) * cell, px), bg); paint(img, soft((r - .05) * cell, px), c2)
    for a in (0, math.pi / 2):
        lu = (gx + .5) % 1 - .5; lv = gy; u = lu * math.cos(a) + lv * math.sin(a); v = -lu * math.sin(a) + lv * math.cos(a)
        paint(img, soft((np.hypot(u * 1.0, v * 3.2) - .17) * cell, px) * (r > .3), c3 * .6 + bg * .4)
    for k, (f1, f2, c) in enumerate(((31, 19, c1), (23, 29, c3))):
        vine = np.abs(np.sin(X * f1 / cell * .055 + 2.0 * np.sin(Y * f2 / cell * .055 + k))) - .07; paint(img, soft(vine * cell * .25, px) * (r > .26) * .9, c * .8 + bg * .2)
    return img


def persian(name, aspect, field, border, guard, accent, ivory='#e8dcc0', N=1024, seed=1, sky='#6f8fb4'):
    """A Persian carpet, w/l = aspect, drawn centred in an l by l square and then rolled: an all-over floral field, a
    lobed central medallion with its own pattern and pendants, patterned corner spandrels, a main border of rosettes on a
    vine between guard stripes. Abrash (the dye's banding) and a knotted mottle over all."""
    y, x = np.mgrid[0:N, 0:N].astype(float) + .5; X = (x - N / 2) / (N / 2); Y = (y - N / 2) / (N / 2)
    F, B, G, A, I, S = (rgb(c) for c in (field, border, guard, accent, ivory, sky))
    ax = np.abs(X); ay = np.abs(Y); dist_edge = np.minimum(aspect - ax, 1 - ay); px = 2 / N
    img = flowers(X, Y, .052, F, I * .85 + A * .15, B, S, px)
    pat_red = flowers(X + .013, Y, .036, B, I, A, F, px); pat_ivory = flowers(X, Y + .011, .034, I, B, F, A * .8 + B * .2, px)
    def lay(mask, layer):
        m = np.clip(mask, 0, 1)[..., None]; img[:] = img * (1 - m) + layer * m
    # medallion
    mu, mv = X / (aspect * .4), Y / .27; mr = np.hypot(mu, mv); mt = np.arctan2(mv, mu)
    lob = lambda k, a: mr - (k + a * np.cos(12 * mt) + a * .4 * np.cos(24 * mt))
    paint(img, soft(lob(1.03, .07) * .25, px), I); lay(soft(lob(.98, .07) * .25, px), pat_red)
    paint(img, soft(np.abs(lob(.66, .05)) * .25 - .004, px), A); lay(soft(lob(.62, .05) * .25, px), pat_ivory)
    paint(img, soft((np.hypot(mu, mv) - (.3 + .08 * np.cos(8 * mt))) * .1, px), G); paint(img, soft((np.hypot(mu, mv) - (.14 + .05 * np.cos(8 * mt))) * .1, px), A)
    paint(img, soft((np.hypot(mu, mv) - .05) * .1, px), B)
    for s in (-1, 1):
        pv = (Y - s * .335) / .06; pu = X / (aspect * .1); pr_ = np.hypot(pu, pv) - (1 + .15 * np.cos(6 * np.arctan2(pv, pu)))
        paint(img, soft(pr_ * .05, px), I); lay(soft((pr_ + .18) * .05, px), pat_red)
        paint(img, soft((np.abs(X) - .004) * 1, px) * ((np.abs(Y) > .27) & (np.abs(Y) < .29)), I)
    # spandrels
    inner_x, inner_y = aspect - .15, 1 - .15
    for sx in (-1, 1):
        for sy in (-1, 1):
            sr = np.hypot((X - sx * inner_x) / (aspect * .36), (Y - sy * inner_y) / .26); st = np.arctan2(Y - sy * inner_y, X - sx * inner_x)
            d = sr - (1 + .06 * np.cos(14 * st)); paint(img, soft(d * .25, px), I); lay(soft((d + .05) * .25, px), pat_red)
            paint(img, soft(np.abs(sr - .55) * .25 - .003, px), A)
    # borders, from the edge in
    def band(d0, d1): return ((dist_edge > d0) & (dist_edge <= d1)).astype(float)
    paint(img, band(-1, .014), G); paint(img, band(.014, .02), A); paint(img, band(.02, .03), B)
    gp = (np.where(aspect - ax < 1 - ay, Y, X) / .016) % 1; paint(img, band(.02, .03) * (np.abs(gp - .5) < .18), I)
    mb0, mb1 = .03, .12; paint(img, band(mb0, mb1), F * .3 + G * .7)
    t_along = np.where(aspect - ax < 1 - ay, Y, X); t_across = (dist_edge - mb0) / (mb1 - mb0) - .5
    rc = (t_along / .075) % 1 - .5; rr = np.hypot(rc * .075, t_across * (mb1 - mb0)); rth = np.arctan2(t_across, rc); inb = band(mb0 + .004, mb1 - .004)
    vin = np.abs(t_across - .3 * np.sin(t_along / .075 * TAU)) - .045; paint(img, inb * soft(vin * (mb1 - mb0), px), I * .7 + A * .3)
    lf = np.hypot(((t_along / .075 + .5) % 1 - .5) * .075 * 1.0, (t_across + .25 * np.sign(np.sin(t_along / .075 * TAU))) * (mb1 - mb0) * 2.2) - .011; paint(img, inb * soft(lf, px), S)
    paint(img, inb * soft(rr - (.03 + .007 * np.cos(8 * rth)), px), B); paint(img, inb * soft(rr - (.02 + .004 * np.cos(8 * rth)), px), I); paint(img, inb * soft(rr - .009, px), A)
    paint(img, band(mb1, mb1 + .007), A); paint(img, band(mb1 + .007, mb1 + .02), B); gp2 = (np.where(aspect - ax < 1 - ay, Y, X) / .02) % 1
    paint(img, band(mb1 + .007, mb1 + .02) * soft(np.hypot(gp2 - .5, (dist_edge - mb1 - .0135) / .02) - .22, .02), I); paint(img, band(mb1 + .02, mb1 + .025), I)
    abrash = 1 + .07 * noise(N, 3, seed + 40)[..., None] * (np.abs(np.sin(Y * 7 + noise(N, 2, seed + 41) * 2))[..., None])
    img = wool(np.clip(img * abrash, 0, 1), seed, .1)
    img = np.roll(img, (N // 2, N // 2), (0, 1)); save(img, name)


def modern_rug(name, N=1024, seed=3):
    """Teal ground, large drifting shapes in yellow and purple outlined in cream: the abstract rug of EFTA00001013, 1438."""
    T_, Y_, P_, C_ = rgb('#1f6f73'), rgb('#d9a82b'), rgb('#6b3f86'), rgb('#e6dcc4'); img = np.zeros((N, N, 3)) + T_
    for i, (col, sc) in enumerate(((Y_, 3.0), (P_, 3.5), (Y_ * .9 + C_ * .1, 5.0), (P_ * .85 + T_ * .15, 6.0))):
        f = fbm(N, seed + 10 * i, ((sc, 1), (sc * 3, .35), (sc * 9, .1))); th = .32 + .04 * i
        edge = np.abs(f - th) - .012; paint(img, soft(edge, .006), C_); paint(img, soft(th + .012 - f, .006), col)
    lines = np.abs(np.sin(fbm(N, seed + 99, ((2, 1), (6, .3))) * 9)) - .03; paint(img, soft(lines, .02) * .8, C_)
    save(wool(img, seed, .07), name)


def leaf_rug(name, N=1024, seed=5):
    """Large leaves in greens and teal on a blue ground (EFTA00001574)."""
    B_, G1, G2, T_ = rgb('#1d3f6e'), rgb('#3f8a4a'), rgb('#7fb069'), rgb('#2c8c8a'); img = np.zeros((N, N, 3)) + B_
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N] / N
    for k in range(26):
        cx, cy, a = r.uniform(), r.uniform(), r.uniform(0, math.pi); L, W = r.uniform(.12, .22), r.uniform(.035, .06); col = (G1, G2, T_)[k % 3]
        dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
        prof = W * np.sqrt(np.clip(1 - (u / L) ** 2, 0, 1)) * (1 - .3 * (u / L)); leaf = np.abs(v) - prof; paint(img, soft(leaf, .002) * (np.abs(u) < L), col)
        rib = (np.abs(v) - .0025) * (np.abs(u) < L * .95); paint(img, soft(rib, .0015) * (leaf < 0), col * .6)
        for j in range(-5, 6):
            vein = np.abs(v - np.sign(v) * 0 - (u - j * L / 6) * .9 * np.sign(v)) - .0015; paint(img, soft(vein, .0015) * (leaf < -.004) * (np.abs(u) < L * .9) * .5, col * .7)
    save(wool(img, seed, .06), name)


def chevron_rug(name, N=512, seed=7):
    """Bands of chevrons in red, ochre, green and cream: tile 0.6 m."""
    cols = [rgb(c) for c in ('#b23a2e', '#d6a73c', '#4f8a5b', '#e8dfca')]; y, x = np.mgrid[0:N, 0:N] / N
    zz = (y + .12 * np.abs(((x * 4) % 1) - .5) * 2) % 1; idx = np.floor(zz * 4).astype(int) % 4
    img = np.stack(cols)[idx]; save(wool(img, seed, .06), name)


def check(name, ground, bands, N=512, seed=9, tex_noise=.06):
    """A tartan or plaid: bands [(position 0..1, width, colour)] crossing both ways, half-tone where they cross."""
    y, x = np.mgrid[0:N, 0:N] / N; img = np.zeros((N, N, 3)) + rgb(ground)
    for axis in (x, y):
        for p, w, c in bands:
            m = (np.abs((axis - p + .5) % 1 - .5) < w / 2).astype(float); paint(img, m * .62, rgb(c))
    tw = ((np.floor(x * N / 3) + np.floor(y * N / 3)) % 2) * .06 - .03; img = np.clip(img * (1 + tw[..., None]), 0, 1)
    save(wool(img, seed, tex_noise), name)


def grid_rug(name, N=512, seed=11):
    """Cream with thick royal-blue lines on a square grid (EFTA00001412): the tile is one 0.9 m square."""
    y, x = np.mgrid[0:N, 0:N] / N; img = np.zeros((N, N, 3)) + rgb('#e7dcc3'); w = .08 / .9 / 2
    line = (np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) < w).astype(float); paint(img, line, rgb('#24479b'))
    save(wool(img, seed, .07), name)


def stripe_rug(name, N=512, seed=13):
    """Broad and narrow stripes across: ivory, taupe, charcoal, a rust line (EFTA00001802)."""
    y, x = np.mgrid[0:N, 0:N] / N; bands = [(0, '#e3d9c4'), (.3, '#8b7d6b'), (.42, '#e3d9c4'), (.52, '#3a3836'), (.6, '#e3d9c4'), (.82, '#a1502f'), (.86, '#e3d9c4')]
    img = np.zeros((N, N, 3))
    for p, c in bands: paint(img, (y >= p).astype(float), rgb(c))
    save(wool(img, seed, .08), name)


def weave(name, N=512, strands=16, basket=False, seed=17):
    """A woven surface as height: wicker (round weavers over and under upright stakes) or a basket weave of flat
    bundles (sisal). Saves a neutral grey copy for tinting, a tinted diffuse, and a normal map."""
    y, x = np.mgrid[0:N, 0:N] / N; n = strands
    if basket:
        cx, cy = (x * n) % 1, (y * n) % 1; blk = (np.floor(x * n / 3) + np.floor(y * n / 3)) % 2
        across = np.where(blk == 0, cy, cx); h = np.sin(across * 3 * math.pi % math.pi) ** .6 * .8 + .2
        gap = np.minimum(np.minimum(cx, 1 - cx), np.minimum(cy, 1 - cy)) * 0
    else:
        row = np.floor(y * n); cy = (y * n) % 1; over = (np.floor(x * n / 2) + row) % 2
        weaver = np.sin(cy * math.pi) ** .5                                    # a round reed across
        bend = .5 + .5 * np.cos((x * n / 2) % 1 * TAU) * np.where(over == 0, 1, -1)
        h = weaver * (.55 + .45 * bend)
        stake = np.abs(((x * n / 2) % 1) - .5) < .07; h = np.where(stake & (bend < .35), .25 + .2 * weaver, h)
    h = h * (1 + .08 * noise(N, 60, seed)) + .04 * noise(N, 200, seed + 1)
    h = (h - h.min()) / (h.max() - h.min())
    grey = (.55 + .45 * h) * (1 + .12 * noise(N, 30, seed + 2)); grey = grey / grey.mean() * .86
    save(np.repeat(grey[..., None], 3, -1), name, 'ndiff'); save(np.repeat(grey[..., None], 3, -1) * rgb('#b08a55') / .86, name); save_relief(h, name, 3.0)


# ------------------------------------------------------------------ stone, porcelain, prints
def anoise(n, sx, sy, seed):
    """Periodic noise stretched along x: features n/sx across and n/sy along."""
    r = np.random.default_rng(seed); w = r.standard_normal((n, n)); fy = np.fft.fftfreq(n)[:, None] * n; fx = np.fft.fftfreq(n)[None, :] * n
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * np.exp(-(fx / sx) ** 2 - (fy / sy) ** 2))); out -= out.mean(); return out / (np.abs(out).max() + 1e-9)


def marble(name, ground='#ece9e2', vein='#8a8780', N=1024, seed=21):
    """White Carrara: soft grey clouding, and veins drawn as the zero lines of a stretched, warped noise, so they run
    long and winding across the slab, strong in places and fading out in others; periodic."""
    img = np.zeros((N, N, 3)) + rgb(ground); paint(img, np.clip(anoise(N, 3, 7, seed + 5), 0, 1) * .16, rgb(vein))
    iy, ix = np.mgrid[0:N, 0:N]
    for k, (sx, sy, w, blur, a) in enumerate(((2, 5, 2.4, 2.5, .8), (3, 8, 1.2, 1.4, .5))):
        f = anoise(N, sx, sy, seed + 10 * k); wx, wy = anoise(N, 6, 6, seed + 10 * k + 1), anoise(N, 6, 6, seed + 10 * k + 2)
        f = f[(iy + (wy * N * .05).astype(int)) % N, (ix + (wx * N * .05).astype(int)) % N]
        d = np.abs(f) / (np.hypot(*np.gradient(f)) + 1e-6)
        fade = np.clip(anoise(N, 3, 3, seed + 10 * k + 7) * 1.6 + .5, 0, 1)
        paint(img, soft(d - w * N / 1024, blur) * a * fade, rgb(vein))
        paint(img, soft(d - w * N / 1024 * 4, blur * 4) * a * .25 * fade, rgb(vein))
    save(img * (1 + .015 * noise(N, 80, seed)[..., None]), name)


def porcelain(name, N=512, seed=23):
    """Blue-and-white: cobalt flowers, scrolling stems and leaves on a white glaze, with a band of key fret; tile 0.3 m."""
    W_, B_, L_ = rgb('#f2f1ec'), rgb('#1f3a8a'), rgb('#5b77b8'); img = np.zeros((N, N, 3)) + W_; y, x = np.mgrid[0:N, 0:N] / N
    stem = np.abs(np.sin(x * TAU * 2 + np.sin(y * TAU * 2) * 1.4) - (y * 2 % 1 - .5)) - .025; paint(img, soft(stem, .01), B_)
    r = np.random.default_rng(seed)
    for k in range(14):
        cx, cy = r.uniform(), r.uniform(); R = r.uniform(.04, .075); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; rr = np.hypot(dx, dy); th = np.arctan2(dy, dx)
        paint(img, soft(rr - R * (1 + .25 * np.cos(5 * th + k)), .004), B_); paint(img, soft(rr - R * .55 * (1 + .25 * np.cos(5 * th + k)), .004), L_); paint(img, soft(rr - R * .2, .003), W_)
        for j in range(3):
            a = r.uniform(0, TAU); lx, ly = cx + math.cos(a) * R * 1.8, cy + math.sin(a) * R * 1.8; ex = (x - lx + .5) % 1 - .5; ey = (y - ly + .5) % 1 - .5
            u = ex * math.cos(a) + ey * math.sin(a); v = -ex * math.sin(a) + ey * math.cos(a); paint(img, soft(np.hypot(u / 2.2, v) - R * .3, .003), L_)
    band = (y > .9); fret = ((np.floor(x * 24) + np.floor((y - .9) * 240)) % 2 == 0) & band; paint(img, band.astype(float) * .15, B_); paint(img, fret.astype(float), B_)
    paint(img, ((y > .885) & (y < .895)).astype(float), B_)
    save(img * (1 + .02 * noise(N, 40, seed)[..., None]), name)


def majolica(name, N=1024):
    """A majolica charger seen from above, drawn centred and rolled: a crest in the well, rings of cobalt, orange and gold,
    a border of scrolls and leaves on the rim (EFTA00001447)."""
    y, x = np.mgrid[0:N, 0:N] + .5; X = (x - N / 2) / (N / 2); Y = (y - N / 2) / (N / 2); r = np.hypot(X, Y); th = np.arctan2(Y, X)
    W_, B_, O_, G_, Gr = rgb('#efe6cf'), rgb('#1f3d8f'), rgb('#d9772b'), rgb('#d4aa3a'), rgb('#4f7a3a'); img = np.zeros((N, N, 3)) + W_
    for r0, r1, c in ((.97, 1.0, B_), (.6, .63, O_), (.56, .6, B_), (.36, .38, G_), (.33, .36, B_)): paint(img, ((r > r0) & (r <= r1)).astype(float), c)
    rim = (r > .64) & (r < .96); sc = np.abs(((th / TAU * 16) % 1) - .5); paint(img, (rim & (np.abs(r - .8 - .08 * np.cos(th * 16)) < .035)).astype(float), O_)
    paint(img, (rim & (np.hypot((((th / TAU * 16) + .5) % 1 - .5) * 1.6, (r - .8) / .5) < .11)).astype(float), B_)
    paint(img, (rim & (np.hypot((((th / TAU * 32)) % 1 - .5) * .8, (r - .705) / .3) < .06)).astype(float), Gr)
    paint(img, (rim & (np.hypot((((th / TAU * 32)) % 1 - .5) * .8, (r - .9) / .3) < .05)).astype(float), G_)
    # the crest: a shield in gold and blue, a crown of three points above
    sh = (np.abs(X) < .17) & (Y > -.15) & (Y < .12) | ((np.hypot(X, Y + .15) < .17) & (Y < -.15)); paint(img, sh.astype(float), G_)
    paint(img, (sh & (np.abs(X) < .02)).astype(float) + (sh & (np.abs(Y + .02) < .02)).astype(float), B_)
    paint(img, ((np.abs(X) < .16) & (Y > .14) & (Y < .2) | ((np.abs(((X + .16) / .16) % 1 - .5) < .2) & (Y > .2) & (Y < .27) & (np.abs(X) < .17))).astype(float), O_)
    for a in range(8):
        ang = a * TAU / 8; px_, py_ = .47 * math.cos(ang), .47 * math.sin(ang); paint(img, (np.hypot(X - px_, Y - py_) < .045).astype(float), (B_, O_)[a % 2])
    img = np.roll(img, (N // 2, N // 2), (0, 1)); save(img, name)


def leopard(name, N=512, seed=31):
    """Tan ground with black broken rosettes round a darker centre."""
    img = np.zeros((N, N, 3)) + rgb('#c99a55'); y, x = np.mgrid[0:N, 0:N] / N; r = np.random.default_rng(seed); wob = noise(N, 30, seed)
    for k in range(70):
        cx, cy, R = r.uniform(), r.uniform(), r.uniform(.025, .04); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; rr = np.hypot(dx, dy * 1.2) + wob * .006; th = np.arctan2(dy, dx)
        paint(img, soft(rr - R * .8, .003), rgb('#9a6a2e')); gap = np.cos(th * 3 + k) > -.3; paint(img, (soft(np.abs(rr - R) - R * .22, .003) * gap), rgb('#1d140c'))
    save(img, name)


def paisley(name, ground, motif, accent, N=512, seed=33):
    """Paisley teardrops in rows on a ground, each with an inner drop and a dotted rim."""
    img = np.zeros((N, N, 3)) + rgb(ground); y, x = np.mgrid[0:N, 0:N] / N
    for row in range(4):
        for col in range(4):
            cx, cy = (col + .5 * (row % 2) + .25) / 4, (row + .5) / 4; a = .6 if (row + col) % 2 else -2.5
            dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
            body = np.hypot(u, v) - .07 * (1 - .55 * np.clip(u / .09, -1, 1)) * (u > -.1); tail = (u > .02) & (np.abs(v - (u - .02) ** 2 * 9) < .012 * (1 - np.clip((u - .02) / .1, 0, 1))) & (u < .13)
            paint(img, soft(body, .003) + tail, rgb(motif)); paint(img, soft(np.abs(body + .015) - .004, .002), rgb(accent)); paint(img, soft(body + .035, .003), rgb(accent))
    save(img, name)


def robe_print(name, N=512):
    """A navy silk with a lattice of gold medallions and small red flowers (EFTA00000245)."""
    img = np.zeros((N, N, 3)) + rgb('#141c45'); y, x = np.mgrid[0:N, 0:N] / N
    for ox, oy in ((0, 0), (.5, .5)):
        cx = (x * 2 - ox * 2 + .5) % 1 - .5; cy = (y * 2 - oy * 2 + .5) % 1 - .5; rr = np.hypot(cx, cy); th = np.arctan2(cy, cx)
        paint(img, soft(rr - .2 - .03 * np.cos(8 * th), .01), rgb('#c9a144')); paint(img, soft(rr - .15 - .02 * np.cos(8 * th), .01), rgb('#141c45')); paint(img, soft(rr - .07, .01), rgb('#a5262b'))
    fx = (x * 4 + .5) % 1 - .5; fy = (y * 4) % 1 - .5; paint(img, soft(np.hypot(fx, fy) - .06, .01), rgb('#a5262b'))
    save(img, name)


def stripes(name, cols, widths, N=256, vertical=True):
    """Ticking or awning stripes (blue on blue for the fringed ottoman)."""
    y, x = np.mgrid[0:N, 0:N] / N; t = x if vertical else y; img = np.zeros((N, N, 3)); edges = np.cumsum([0] + list(widths)); edges = edges / edges[-1]
    for k, c in enumerate(cols): paint(img, ((t >= edges[k]) & (t < edges[k + 1])).astype(float), rgb(c))
    save(img * (1 + .04 * noise(N, 60, 3)[..., None]), name)


def damask(name, ground, motif, N=512):
    """A damask: a mirrored flower and leaf repeat in a second tone."""
    img = np.zeros((N, N, 3)) + rgb(ground); y, x = np.mgrid[0:N, 0:N] / N
    for ox, oy in ((0, 0), (.5, .5)):
        u = np.abs((x - ox + .5) % 1 - .5) * 2; v = ((y - oy + .5) % 1 - .5) * 2
        shape = np.hypot(u * 1.4, v) - (.42 + .12 * np.cos(np.arctan2(v, u) * 6)); paint(img, soft(shape, .02), rgb(motif))
        paint(img, soft(np.hypot(u * 1.4, v) - .16, .02), rgb(ground)); paint(img, soft(np.hypot(u * 2, v - .55) - .1, .02), rgb(motif))
    save(img, name)


def zebra(name, N=512, seed=37):
    """A zebra hide's stripes: black bands across a cream ground, wavering and forking."""
    y, x = np.mgrid[0:N, 0:N] / N; img = np.zeros((N, N, 3)) + rgb('#ece3cf')
    ph = y * TAU * 7 + noise(N, 4, seed) * 2.2 + np.sin(x * TAU) * .8; paint(img, soft(np.sin(ph) - .15 + .3 * noise(N, 10, seed + 1), .08), rgb('#141210'))
    save(img, name)


def build():
    persian('persian_navy', 2.4 / 3.4, '#1b2550', '#8f1d1f', '#121a3a', '#d2a24c', seed=1)
    persian('persian_red', 1.7 / 2.4, '#7e1a1c', '#1b2550', '#5c1214', '#d2a24c', seed=2)
    persian('persian_carpet', 6.2 / 6.6, '#1b2550', '#8f1d1f', '#121a3a', '#d2a24c', seed=4)         # the library's carpet, under the tiger
    modern_rug('rug_modern'); leaf_rug('rug_leaf'); chevron_rug('rug_chevron'); grid_rug('rug_grid'); stripe_rug('rug_stripe')
    check('rug_tartan', '#1c2a4f', [(.0, .2, '#2f5e3a'), (.5, .2, '#2f5e3a'), (.25, .012, '#b8332c'), (.75, .012, '#d8b23a'), (.1, .03, '#0e1630'), (.4, .03, '#0e1630')])
    check('throw_plaid', '#8e1f24', [(.0, .18, '#1f4a2e'), (.5, .12, '#1c2a4f'), (.25, .015, '#e0c25a'), (.75, .02, '#f0ede4'), (.62, .05, '#1c2a4f')], tex_noise=.04)
    weave('wicker', strands=18); weave('sisal', strands=24, basket=True, seed=19)
    marble('marble_white'); porcelain('porcelain_blue'); majolica('majolica')
    zebra('zebra'); leopard('leopard'); paisley('paisley', '#5a1730', '#e8d6b0', '#c38a2e'); paisley('paisley_purple', '#3d2350', '#d9c7a0', '#9b6fb0', seed=35); robe_print('robe_navy')
    stripes('stripe_blue', ['#2e4f8f', '#6f8fc4', '#2e4f8f', '#c9d3e6'], [5, 2, 5, 1]); damask('damask_green', '#2f5a3c', '#a8924a')


if __name__ == '__main__':
    build(); print('textures written to', OUT)
