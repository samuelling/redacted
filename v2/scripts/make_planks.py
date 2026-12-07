"""Dark wood plank floor, as under the dental chair in the search photographs: a tileable 2.4 m square of 15 cm boards.

    python3 make_planks.py OUT_DIR      -> dark_planks_diff.jpg, _arm.jpg, _nor.jpg
"""
import sys
import numpy as np
from PIL import Image

N, ROWS = 2048, 16; H = N // ROWS; rng = np.random.default_rng(5)


def grain(seed, ax=14.0):
    r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None, :]; f = (fx * ax) ** 2 + fy ** 2; f[0, 0] = 1
    spec = (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))) / f ** .9; spec[0, 0] = 0; x = np.fft.ifft2(spec).real; return x / x.std()


g1, g2 = grain(1), grain(2, 40.0); diff = np.zeros((N, N, 3), np.float32); edge = np.zeros((N, N), np.float32)
BASE = np.array([.20, .115, .07])
for r in range(ROWS):
    cuts = sorted(rng.choice(np.arange(200, N - 200, 60), 2, replace=False)); xs = [0, *cuts, N]
    for a, b in zip(xs[:-1], xs[1:]):
        sh = rng.integers(0, N, 2); c = np.roll(g1, sh, (0, 1))[:H, :b - a]; d = np.roll(g2, sh, (0, 1))[:H, :b - a]
        tone = BASE * rng.uniform(.75, 1.25) * np.array([1, rng.uniform(.93, 1.07), rng.uniform(.9, 1.1)])
        diff[r * H:(r + 1) * H, a:b] = tone * (1 + .16 * c[..., None] + .08 * d[..., None])
        edge[r * H:(r + 1) * H, a:min(a + 2, N)] = 1; edge[r * H:(r + 1) * H, max(b - 2, 0):b] = 1
    edge[r * H:r * H + 2] = 1; edge[(r + 1) * H - 2:(r + 1) * H] = 1
diff *= (1 - .6 * edge[..., None]); rough = np.clip(.5 + .08 * g2 + .3 * edge, 0, 1)
k = np.ones(5) / 5; hgt = -np.apply_along_axis(lambda m: np.convolve(m, k, 'same'), 0, np.apply_along_axis(lambda m: np.convolve(m, k, 'same'), 1, edge)) + .03 * g2
gy, gx = np.gradient(hgt); nor = np.dstack([-gx * 3, gy * 3, np.ones_like(gx)]); nor /= np.linalg.norm(nor, axis=2, keepdims=True)
out = sys.argv[1]
Image.fromarray((np.clip(diff, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'{out}/dark_planks_diff.jpg', quality=90)
Image.fromarray((np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]) * 255).astype(np.uint8)).save(f'{out}/dark_planks_arm.jpg', quality=88)
Image.fromarray(((nor * .5 + .5) * 255).astype(np.uint8)).save(f'{out}/dark_planks_nor.jpg', quality=92)
