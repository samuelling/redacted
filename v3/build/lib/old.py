"""Pieces modelled for the earlier version (v2/blender), as Parts."""
import sys, pathlib
import numpy as np
from .mesh import Part, smooth, weld
V2 = pathlib.Path(__file__).resolve().parents[3] / 'v2' / 'blender'
MAP = dict(orange_vinyl='vinyl_orange', grey_enamel='plastic_grey', white_enamel='enamel_white', phone_dark='plastic_black', chrome='chrome', alu='steel', screen='screen_off', turtle='mahogany', exam_light='tube_light', oak='walnut', vinyl='vinyl_white', linen='sheet')
class _M(dict):
    def __missing__(s, k): return k
    def __contains__(s, k): return True
def objects():
    sys.path.insert(0, str(V2)); import objects as O; return O
def parts(made, ang=40, bake='vtx'):
    out = []
    for g, m in made:
        n = m if isinstance(m, str) else m.name; F = []
        for f in g.f: F += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        if F: out.append(smooth(weld(Part(np.array([tuple(v) for v in g.v], float), np.array(F), MAP.get(n, 'plastic_grey'), bake=bake), 1e-5), ang)); out[-1].bake = bake
    return out
