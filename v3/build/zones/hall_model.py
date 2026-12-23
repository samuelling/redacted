"""The Entrance Hall and Grand Staircase, from the SketchUp model Sam supplied, cleaned and given real materials. Cached as parts."""
import sys, pathlib, pickle; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from lib.mesh import *; from lib import drawn
OUT = drawn.WORK / 'zones' / 'hall_model.pkl'
MAP = {'[0129_WhiteSmoke]': 'trim', '[Color_000]': 'trim', '[0128_White]': 'trim', '_13': 'trim', '[Stone Vein Gray]': 'trim', '[Stone_Brushed_Khaki]': 'trim', '[Stone_Vein_Gray]1': 'plaster', '_1': 'plaster', '_2': 'marble', '[Stone_Vein_Gray]4': 'plaster', '[Stone_Vein_Gray]2': 'trim', '[Stone_Vein_Gray]': 'marble_floor2', 'White Marble': 'marble', 'Black Marble': 'marble_black', '[Stone_Vein_Gray]3': 'marble_black',
       '[0023_FireBrick]': 'red_carpet', '[0045_Goldenrod]': 'gold_border', '[0037_SandyBrown]': 'gold', '[0043_SaddleBrown]': 'mahogany', '_24': 'red_silk', '_5': 'red_silk', '[0136_Charcoal]': 'iron', '[0044_DarkGoldenrod]': 'brass', '_9': 'crystal', '_6': 'crystal', '_8': 'crystal', '_19': 'crystal', '_12': 'brass', '_28': 'gold_silk', '_3': 'brass', '_10': 'brass', '_16': 'brass', '_7': 'brass', '_14': 'gold', '_25': 'brass', '[Translucent_Glass_Gray]2': 'night', '[Translucent_Glass_Gray]3': 'crystal', '[Wood Veneer 01] copy': 'mahogany', '_21': 'mahogany', '_4': 'mahogany', 'Bill_Clinton_portrait': 'void', 'George W. Bush Presidential Portrait': 'void', '[0132_LightGray]': 'bronze', '[Mirror 01]': 'mirror', 'MirrorTexture#2': 'mirror', '[Color_003]': 'bronze', '_15': 'candle'}
G = [(m, c, t) for m, c, t in drawn.load(drawn.WORK / 'skp/WHEH_UPLOAD.npz') if 'Chris' not in m and 'Chris' not in c]
P = drawn.orient([t for _, _, t in G], rays=40, inside=True); parts, seen = [], 0
R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]]); off = np.array([-7.1, 13.0, -.0])
for (m, c, _), (t, op, sh) in zip(G, P):
    mat = MAP.get(m, 'trim')
    if 'Curtain' in c and mat == 'red_carpet': mat = 'drape_red'
    keep = op > (.012 if mat not in ('crystal',) else 0); t = t[keep]; seen += len(t)
    if not len(t): continue
    t = (t.reshape(-1, 3) @ R.T + off).reshape(-1, 3, 3); parts.append((mat, c, t))
er = np.random.default_rng(3); EYES = [(er.uniform(-6.6, 6.6), er.uniform(4, 12.2), er.uniform(.9, 1.8)) for _ in range(90)] + [(er.uniform(-12.2, 12.9), er.uniform(-2.9, 3.2), er.uniform(.9, 1.8)) for _ in range(90)] + [(er.uniform(7.3, 12.6), er.uniform(4, 10.8), er.uniform(1.0, 5.4)) for _ in range(50)]
FLAT = {'trim', 'plaster', 'marble', 'marble_black', 'mahogany', 'marble_floor2', 'void', 'mirror', 'red_carpet', 'gold_border'}; S_ = drawn.sided([t for _, _, t in parts], EYES, share=.3); CLOTH = {'drape_red', 'gold_silk'}
parts = [(m, c, np.concatenate([t, t[b][:, ::-1]]) if m in FLAT else t if m in CLOTH else t0) for (m, c, t0), (t, b, sn) in zip(parts, S_)] + [(m, c + ' lining', t[b][:, ::-1]) for (m, c, _), (t, b, sn) in zip(parts, S_) if m in CLOTH and b.any()]          # cloth has a lining: where both sides can be seen, both are there
print('triangles kept', seen, 'of', sum(len(t) for _, _, t in G)); pickle.dump(parts, open(OUT, 'wb'))
import collections; k = collections.Counter()
for m, c, t in parts: k[m] += len(t)
print(k)
