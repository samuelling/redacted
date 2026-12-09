"""Grey copies of coloured surfaces, so one cloth or leather can be tinted to every colour the photographs give.

    python3 scripts/neutral_tex.py

For each surface below, writes site/tex/<id>_ndiff.jpg: the diffuse map's luminance, its detail kept but scaled so its
mean is 0.86 and its brightest texel 1. kit.material(..., tex=id, neutral=True) multiplies it by the material's colour
(divided by 0.86), so the colour that reaches the eye is the one asked for, and the weave or grain is the surface's.
A kraft board is made here too, from noise: Poly Haven has no cardboard.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

TEX = Path(__file__).resolve().parent.parent / 'site' / 'tex'
NEUTRAL = ['caban', 'rough_linen', 'cotton_jersey', 'waffle_pique_cotton', 'terry_cloth', 'fabric_leather_02',
           'brown_leather', 'hessian_380', 'poly_wool_herringbone']
MEAN = .86

for sid in NEUTRAL:
    a = np.asarray(Image.open(TEX / f'{sid}_diff.jpg').convert('RGB'), dtype=np.float32) / 255
    lum = a @ np.array([.2126, .7152, .0722], np.float32)
    lum = lum / max(lum.mean(), 1e-3)                       # mean 1
    lum = 1 + (lum - 1) * min(1.0, .22 / max(lum.std(), 1e-3))   # detail at most 22% either way, so a weave reads but a colour stays a colour
    out = np.clip(lum * MEAN, 0, 1)
    Image.fromarray((out * 255 + .5).astype(np.uint8), 'L').convert('RGB').save(TEX / f'{sid}_ndiff.jpg', quality=90)
    print(sid, round(float(out.mean()), 3), round(float(out.std()), 3))

# kraft board: long fibres along one axis, a faint flute every 4 mm (the texture spans 0.5 m), mean 0.86 grey
rng = np.random.default_rng(5); N = 1024
fib = rng.normal(0, 1, (N, N)).astype(np.float32)
img = Image.fromarray(((fib - fib.min()) / (fib.max() - fib.min()) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).resize((N, N))
f = np.asarray(img, np.float32) / 255; f = np.asarray(Image.fromarray((f * 255).astype(np.uint8)).resize((N // 8, N)).resize((N, N), Image.BICUBIC), np.float32) / 255
blot = np.asarray(Image.fromarray((rng.random((32, 32)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32) / 255
flute = .5 + .5 * np.cos(np.arange(N) / N * 2 * np.pi * 125)[None, :]
g = MEAN * (1 + .10 * (f - f.mean()) / f.std() * .5 + .05 * (blot - .5) + .015 * (flute - .5))
Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB').save(TEX / 'kraft_ndiff.jpg', quality=90)
h = .5 + .5 * (f - .5) + .3 * (flute - .5)
gx, gy = np.gradient(np.asarray(Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255)
nrm = np.dstack([.5 - gy * 2, .5 - gx * 2, np.ones_like(gx)]); nrm[..., :2] = np.clip(nrm[..., :2], 0, 1)
Image.fromarray((nrm * 255).astype(np.uint8)).save(TEX / 'kraft_nor.jpg', quality=90)
arm = np.dstack([np.ones_like(g), np.clip(.8 + .1 * (f - .5), 0, 1), np.zeros_like(g)])
Image.fromarray((arm * 255).astype(np.uint8)).save(TEX / 'kraft_arm.jpg', quality=90)
print('kraft')
