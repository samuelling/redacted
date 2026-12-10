"""Refiner C's makers: the printed and woven cloth patterns the photographs show, as tileable textures in site/tex.

    python3 sculpt_c.py textures        (numpy + PIL; writes site/tex/pat_<name>_diff.jpg and, where there is relief, _nor.jpg)

Each pattern tiles; soft_c.pmat() lays it on a part with the world box projection every material here uses, so a tile
spans `tex_scale` metres. Patterns drawn from what the descriptions and photographs name: leopard print (dining chairs,
an armchair, pillows), red-and-green and black-and-white stripes, a red damask, a navy-and-white chevron, a cream toile
with blue floral sprigs, and a rattan basket weave (honey cane, darker gaps) for the wicker chairs.
"""
import math
import sys
from pathlib import Path

TEX = Path(__file__).resolve().parent.parent.parent / 'site' / 'tex'


def _save(name, rgb, height=None, strength=2.0):
    import numpy as np
    from PIL import Image
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype('uint8')).save(TEX / f'pat_{name}_diff.jpg', quality=88)
    if height is not None:                  # tangent-space normal map from a height field (tiling, central differences)
        dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength; dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
        n = np.dstack([-dx, dy, np.ones_like(dx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        Image.fromarray(((n * .5 + .5) * 255).astype('uint8')).save(TEX / f'pat_{name}_nor.jpg', quality=90)


def _grid(N):
    import numpy as np
    y, x = np.mgrid[0:N, 0:N] / N; return x, y


def _blob_field(N, pts, rad, rng, wobble=.35):
    """Distance-like field of irregular blobs at pts (tiling): small inside a blob."""
    import numpy as np
    x, y = _grid(N); f = np.full((N, N), 9.0)
    for (px, py), r in zip(pts, rad):
        dx = (x - px + .5) % 1 - .5; dy = (y - py + .5) % 1 - .5; a = np.arctan2(dy, dx); k = rng.uniform(0, 6.28, 3)
        rr = r * (1 + wobble * (.5 * np.sin(2 * a + k[0]) + .3 * np.sin(3 * a + k[1]) + .2 * np.sin(5 * a + k[2])))
        f = np.minimum(f, np.hypot(dx, dy) / rr)
    return f


def leopard(N=1024):
    import numpy as np
    rng = np.random.default_rng(7); x, y = _grid(N)
    ground = np.array([.78, .55, .26]); centre = np.array([.55, .33, .12]); dark = np.array([.07, .04, .025])
    img = np.ones((N, N, 3)) * ground
    img *= (1 + .06 * np.sin(x * 6.28 * 3 + 1.3) * np.sin(y * 6.28 * 2))[..., None]
    pts = []; tries = 0                      # rosettes, spaced
    while len(pts) < 46 and tries < 5000:
        tries += 1; p = rng.uniform(0, 1, 2)
        if all(min(abs(p[0] - q[0]), 1 - abs(p[0] - q[0])) ** 2 + min(abs(p[1] - q[1]), 1 - abs(p[1] - q[1])) ** 2 > .13 ** 2 for q in pts): pts.append(p)
    for px, py in pts:
        r = rng.uniform(.04, .058); dx = (x - px + .5) % 1 - .5; dy = (y - py + .5) % 1 - .5; d = np.hypot(dx, dy * 1.15); a = np.arctan2(dy, dx)
        inner = d < r * .78; img[inner] = img[inner] * .55 + centre * .45
        ring = (d > r * .72) & (d < r * (1.02 + .1 * np.sin(a * 3 + px * 9))); broken = np.sin(a * rng.integers(3, 5) + rng.uniform(0, 6)) > -.35
        img[ring & broken] = dark
    sm = _blob_field(N, rng.uniform(0, 1, (70, 2)), rng.uniform(.008, .016, 70), rng)       # small solid spots between
    img[sm < 1] = dark
    _save('leopard', img)


def stripes(name, cols, widths, N=512, vertical=True):
    import numpy as np
    x, y = _grid(N); u = x if vertical else y; edges = np.cumsum([0] + list(widths)); edges = edges / edges[-1]; img = np.zeros((N, N, 3))
    for i, c in enumerate(cols): m = (u >= edges[i]) & (u < edges[i + 1]); img[m] = c
    weave = 1 + .05 * (np.sin(x * 6.28 * 96) * np.sin(y * 6.28 * 96)); _save(name, img * weave[..., None])


def chevron(name, a, b, N=512, n=4):
    import numpy as np
    x, y = _grid(N); v = (y * n + np.abs(((x * n) % 1) - .5)) % 1; img = np.where((v < .5)[..., None], np.array(a), np.array(b))
    _save(name, img * (1 + .04 * np.sin(x * 6.28 * 128))[..., None])


def damask(name, ground, ink, N=512):
    """A two-tone damask: a symmetric medallion on a half-drop repeat."""
    import numpy as np
    x, y = _grid(N); img = np.ones((N, N, 3)) * ground
    for ox, oy in ((.5, .5), (0, 0)):
        dx = ((x - ox + .5) % 1 - .5) * 2.2; dy = ((y - oy + .5) % 1 - .5) * 1.6; ax = np.abs(dx)
        r = np.hypot(ax, dy); a = np.arctan2(dy, ax)
        petal = r < .55 * (.55 + .45 * np.abs(np.cos(a * 2.5))) * (1 - .3 * dy)
        hole = r < .12; stem = (ax < .03) & (np.abs(dy) < .75)
        leaf = np.hypot(ax - .32, dy + .38) < .1
        m = (petal & ~hole) | stem | leaf; img[m] = ink
    _save(name, img * (1 + .04 * np.sin(y * 6.28 * 160))[..., None])


def toile(name, ground, ink, N=1024):
    """Cream cotton with scattered blue floral sprigs: a flower of five petals, two leaves and a stem, at random turns."""
    import numpy as np
    rng = np.random.default_rng(11); x, y = _grid(N); img = np.ones((N, N, 3)) * ground; mask = np.zeros((N, N), bool)
    for i in range(22):
        px, py = (i % 5 + rng.uniform(.1, .9)) / 5, (i // 5 + rng.uniform(.1, .9)) / 5 * 1.1 % 1; t = rng.uniform(0, 6.28); s = rng.uniform(.75, 1.15)
        dx = (x - px + .5) % 1 - .5; dy = (y - py + .5) % 1 - .5; u = (dx * math.cos(t) + dy * math.sin(t)) / s; v = (-dx * math.sin(t) + dy * math.cos(t)) / s
        r = np.hypot(u, v); a = np.arctan2(v, u)
        mask |= (r < .028 * (.55 + .45 * np.abs(np.cos(a * 2.5)))) & (r > .006)
        mask |= (np.abs(u) < .0025) & (v < 0) & (v > -.07)
        for sx in (-1, 1): mask |= np.hypot((u - sx * .018) / 1.0, (v + .045) / 2.2) < .009
    img[mask] = ink; _save(name, img * (1 + .03 * np.sin(x * 6.28 * 200))[..., None])


def rattan(N=512, n=8):
    """A basket weave of flat cane: n strands each way over-under in pairs, honey with darker gaps, and its relief."""
    import numpy as np
    x, y = _grid(N); u, v = (x * n) % 1, (y * n) % 1; iu, iv = np.floor(x * n).astype(int), np.floor(y * n).astype(int)
    over = ((iu // 1 + iv // 1) % 2) == 0           # which strand is on top in this cell
    gap_u = np.abs(u - .5) * 2; gap_v = np.abs(v - .5) * 2
    hu = np.clip(1 - gap_v ** 4, 0, 1) * (1 + .25 * np.sin(u * math.pi))      # horizontal strand (runs along x), crowned across
    hv = np.clip(1 - gap_u ** 4, 0, 1) * (1 + .25 * np.sin(v * math.pi))
    h = np.where(over, np.maximum(hu * 1.0, hv * .55), np.maximum(hv * 1.0, hu * .55))
    gap = (gap_u > .9) & (gap_v > .9)
    rng = np.random.default_rng(3); streak = 1 + .12 * np.sin(x * 6.28 * 47 + np.sin(y * 6.28 * 3) * 2) + .06 * rng.standard_normal((N, N))
    honey = np.array([.74, .53, .27]); dark = np.array([.24, .14, .06])
    shade = np.clip(.45 + .55 * h, 0, 1)[..., None]; img = honey * shade * streak[..., None]
    img[gap] = dark; _save('rattan', img, h * .6, strength=6.0)


def felt_band(N=512):
    """Cream felt with a band of red and black stitched pattern (the felt boots)."""
    import numpy as np
    x, y = _grid(N); img = np.ones((N, N, 3)) * np.array([.82, .78, .68]); band = (y > .3) & (y < .7)
    zig = np.abs(((x * 8) % 1) - .5) * 2; img[band & (np.abs((y - .3) / .4 - zig) < .12)] = (.6, .05, .05)
    img[band & (np.abs((y - .3) / .4 - (1 - zig)) < .08)] = (.05, .04, .04); img[(np.abs(y - .3) < .015) | (np.abs(y - .7) < .015)] = (.6, .05, .05)
    _save('felt_band', img * (1 + .05 * np.sin(x * 6.28 * 150) * np.sin(y * 6.28 * 150))[..., None])


def collage(N=1024):
    """Paper and fabric scraps pasted over each other: printed patches in mixed colours, stripes, dots, lines of type."""
    import numpy as np
    rng = np.random.default_rng(5); x, y = _grid(N); img = np.ones((N, N, 3)) * np.array([.85, .8, .7])
    pal = [(.75, .15, .12), (.1, .3, .6), (.9, .75, .2), (.15, .45, .3), (.9, .5, .55), (.1, .1, .1), (.95, .93, .88), (.5, .3, .15), (.3, .6, .75), (.85, .4, .1)]
    for k in range(90):
        cx, cy, w, h, t = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.05, .22), rng.uniform(.04, .18), rng.uniform(-.6, .6)
        dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; u = dx * math.cos(t) + dy * math.sin(t); v = -dx * math.sin(t) + dy * math.cos(t)
        m = (np.abs(u) < w / 2) & (np.abs(v) < h / 2); c = np.array(pal[rng.integers(len(pal))]); kind = rng.integers(5)
        if kind == 0: pat = np.ones_like(u)
        elif kind == 1: pat = .7 + .3 * (np.sin(u * rng.uniform(80, 200)) > 0)
        elif kind == 2: pat = .65 + .35 * ((np.sin(u * 150) * np.sin(v * 150)) > .3)
        elif kind == 3: pat = np.where((np.sin(v * 260) > .6) & (np.abs(u) < w * .4), .25, 1.0)            # lines of type
        else: pat = .8 + .2 * np.sin(u * 40 + np.sin(v * 30) * 2)
        img[m] = (c * pat[..., None])[m]
    _save('collage', img)


def globes(N=512):
    """A celestial globe's dark blue with gold stars and lines; a political globe's blue seas and green lands."""
    import numpy as np
    rng = np.random.default_rng(9); x, y = _grid(N)
    img = np.ones((N, N, 3)) * np.array([.04, .08, .3])
    for k in range(160):
        px, py, r = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.002, .007); dx = (x - px + .5) % 1 - .5; dy = (y - py + .5) % 1 - .5
        img[np.hypot(dx, dy) < r] = (.85, .68, .25)
    for k in range(6):                                 # constellation lines and a band of the ecliptic
        img[np.abs(((y + .2 * np.sin(x * 6.28 + k)) * 6) % 1 - .5) < .004] = (.7, .55, .2)
    _save('celestial', img)
    f = _blob_field(N, rng.uniform(0, 1, (14, 2)), rng.uniform(.06, .14, 14), rng, .5)
    land = f < 1; img = np.ones((N, N, 3)) * np.array([.35, .55, .75]); img[land] = (.3, .55, .25)
    img[(f > .97) & (f < 1.0)] = (.2, .3, .2); _save('globe_political', img)


def textures():
    leopard(); rattan(); felt_band(); collage(); globes()
    stripes('stripe_red_green', [(.55, .06, .07), (.9, .87, .8), (.1, .35, .17), (.9, .87, .8)], [3, 1, 3, 1])
    stripes('stripe_black_white', [(.04, .04, .045), (.88, .87, .84), (.45, .45, .46), (.88, .87, .84)], [2, 2, 1, 2])
    chevron('chevron_navy', (.06, .09, .25), (.9, .89, .85)); damask('damask_red', (.86, .8, .68), (.5, .06, .06))
    toile('toile_blue', (.88, .84, .74), (.15, .26, .55))
    print('textures written to', TEX)


if __name__ == '__main__' and 'textures' in sys.argv: textures()
