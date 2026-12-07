"""Pink-and-white Tennessee marble squares for the Entrance Hall and Cross Hall floor: a tileable 4x4 chequer.

    python3 make_marble.py OUT_DIR      -> tennessee_marble_diff.jpg, _arm.jpg, _nor.jpg (2048 px = 2.44 m)
"""
import sys
import numpy as np
from PIL import Image

N, T = 2048, 512
rng = np.random.default_rng(11)


def fractal(n, beta, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2; f[0, 0] = 1
    spec = (r.normal(size=(n, n)) + 1j * r.normal(size=(n, n))) / f ** (beta / 2); spec[0, 0] = 0
    x = np.fft.ifft2(spec).real; return x / x.std()


cloud, vein_a, vein_b, grain = fractal(N, 2.6, 1), fractal(N, 2.2, 2), fractal(N, 2.0, 3), fractal(N, 1.0, 4)
diff = np.zeros((N, N, 3), np.float32); rough = np.zeros((N, N), np.float32)
WHITE, ROSE = np.array([.80, .77, .72]), np.array([.66, .50, .46])
for i in range(4):
    for j in range(4):
        dx, dy, k = rng.integers(0, N), rng.integers(0, N), rng.integers(0, 4)
        crop = lambda a: np.rot90(np.roll(a, (dy, dx), (0, 1))[:T, :T], k)
        c, va, vb, g = crop(cloud), crop(vein_a), crop(vein_b), crop(grain)
        rose = (i + j) % 2 == 1; base = ROSE if rose else WHITE
        veins = np.exp(-(va / .05) ** 2) * .55 + np.exp(-(vb / .09) ** 2) * .3
        tile = base[None, None, :] * (1 + .05 * c[..., None] + .012 * g[..., None])
        vcol = np.array([.45, .30, .30]) if rose else np.array([.58, .52, .50])
        tile = tile * (1 - veins[..., None] * .5) + vcol * veins[..., None] * .5
        tile *= 1 + rng.uniform(-.035, .035)
        diff[i * T:(i + 1) * T, j * T:(j + 1) * T] = tile; rough[i * T:(i + 1) * T, j * T:(j + 1) * T] = .5 + .06 * g + .08 * veins
# joints: a hairline of grout and a slight arris
yy, xx = np.mgrid[0:N, 0:N]; d = np.minimum(np.minimum(xx % T, T - 1 - xx % T), np.minimum(yy % T, T - 1 - yy % T)).astype(np.float32)
joint = np.clip(1 - d / 1.5, 0, 1); diff = diff * (1 - .45 * joint[..., None]); rough = np.clip(rough + .35 * joint, 0, 1)
height = -np.clip(1 - d / 4, 0, 1) ** 2
gx, gy = np.gradient(height); s = 2.0; nor = np.dstack([-gy * s, gx * s, np.ones_like(gx)]); nor /= np.linalg.norm(nor, axis=2, keepdims=True)
out = sys.argv[1]
Image.fromarray((np.clip(diff, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'{out}/tennessee_marble_diff.jpg', quality=90)
Image.fromarray((np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]) * 255).astype(np.uint8)).save(f'{out}/tennessee_marble_arm.jpg', quality=90)
Image.fromarray(((nor * .5 + .5) * 255).astype(np.uint8)).save(f'{out}/tennessee_marble_nor.jpg', quality=92)
