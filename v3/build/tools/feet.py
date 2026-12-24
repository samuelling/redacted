# feet.py: how smooth it is to push along the walls. Unpacks the grids of the floors to /tmp/nav, checks that every place can still be reached along the smooth line that
# v3/src/feet.js keeps to, and walks into the walls of ten places from 240 spots each (feet.mjs, in plain node), cell by cell ("old") and by the smooth line ("new")
import json, os, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as N
here = os.path.dirname(os.path.abspath(__file__)); data = here + '/../../data/'; os.makedirs('/tmp/nav', exist_ok=True)
for z in ['oval', 'blue', 'red', 'green', 'dining', 'state', 'ground', 'west', 'east', 'wing', 'lawn_n', 'lawn_s']:
    j = json.load(open(f'{data}{z}/zone.json')); n = j['nav']; im = np.asarray(Image.open(f'{data}{z}/nav.png').convert('RGB')).astype(int); ok = im[..., 0] > 127
    ok.astype(np.uint8).tofile(f'/tmp/nav/{z}.ok'); (n['z'][0] + (im[..., 1] * 256 + im[..., 2]) / 65535 * (n['z'][1] - n['z'][0])).astype(np.float32).tofile(f'/tmp/nav/{z}.h'); json.dump({**n, 'spawn': j['spawn'], 'rows': n['h']}, open(f'/tmp/nav/{z}.json', 'w'))
    a = N.distance_transform_edt(ok) - .5; b = N.distance_transform_edt(~ok) - .5; d = np.where(ok, np.minimum(a, 2.5), -np.minimum(b, 2.5)); H, W = d.shape; k = 6 if H * W < 1.6e6 else 4
    f = N.map_coordinates(d, np.meshgrid((np.arange(H * k) + .5) / k - .5, (np.arange(W * k) + .5) / k - .5, indexing='ij'), order=1, mode='nearest') >= .36
    lf, lc = N.label(f)[0], N.label(ok)[0]; s = j['spawn']; q, i = int((s[1] - n['o'][1]) / n['cell']), int((s[0] - n['o'][0]) / n['cell']); cells = lc == lc[q, i]; lost = cells & ~(lf == lf[int((q + .5) * k), int((i + .5) * k)]).reshape(H, k, W, k).any((1, 3)); print(z, int(cells.sum()), 'cells,', int(lost.sum()), 'out of reach')
subprocess.run(['node', here + '/feet.mjs'], check=True)
