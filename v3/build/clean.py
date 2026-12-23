"""Take the stray colour out of the dark grains of the light pictures already made: clean.py zone..."""
import sys, json, cv2, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); from lib.under import plain, labels
for z in sys.argv[1:]:
    out = Path(__file__).parent.parent / 'data' / z; cov = np.fromfile(Path('/home/claude/work/zones') / z / 'lm0.cov', np.uint8)
    for n in ('lm', 'lm_s'):
        a = cv2.imread(str(out / f'{n}.webp'), cv2.IMREAD_UNCHANGED); h, w = a.shape[:2]
        if n == 'lm': cv = cov.reshape(h, w); lab = labels(cv)
        else: lab = lab[:h * 2:2, :w * 2:2]
        L = (a[:, :, 1].astype(np.float32) / 255) ** 4; C = a[:, :, ::2].astype(np.float32); D = plain(L, C, lab); was = np.abs(D - C).max(2); a[:, :, ::2] = np.clip(np.round(D), 0, 255).astype(np.uint8); cv2.imwrite(str(out / f'{n}.webp'), a, [cv2.IMWRITE_WEBP_QUALITY, 101]); print(z, n, 'changed by more than 25:', int((was > 25).sum()), (out / f'{n}.webp').stat().st_size // 1000, 'kB')
