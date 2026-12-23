"""The people as the light baker sees them: posed, solid, throwing shadows."""
import pickle, os, pathlib
import numpy as np
from .mesh import Part, smooth
WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); _b = _c = None; Z = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
ALL = ['m_suit', 'f_dress', 'm_heavy', 'f_slacks', 'f_coat', 'm_service', 'f_maid', 'f_wavy']; MEN = ['m_suit', 'm_heavy', 'm_service']; WOMEN = ['f_dress', 'f_slacks', 'f_maid', 'f_coat', 'f_wavy']
PAR = None
def _load():
    global _b, _c, PAR
    if _b is None: _b = pickle.load(open(WORK / 'zones/bodies.pkl', 'rb')); _c = pickle.load(open(WORK / 'zones/clips.pkl', 'rb')); import json; PAR = json.load(open(pathlib.Path(__file__).resolve().parents[2] / 'data/people/people.json'))['parent']
def posed(body, clip, f=0, lod=2, mat='void'):
    _load(); b = next(x for x in _b if x['name'] == body); g, p, _ = _c[clip]; g = g[f % len(g)]; J = b['J']; hip = (J[0][1] - b['floor']) / (_b[0]['J'][0][1] - _b[0]['floor']); X = np.empty_like(J); X[0] = p[f % len(p)] * [1, hip, 1]
    for i in range(1, len(J)): X[i] = X[PAR[i]] + g[PAR[i]] @ (J[i] - J[PAR[i]])
    q = b['lods'][lod]; V = np.zeros_like(q.V)
    for j in range(4): k = q.idx[:, j]; V += (q.w[:, j:j + 1] / 255.) * (np.einsum('nij,nj->ni', g[k], q.V - J[k]) + X[k])
    return smooth(Part(V @ Z.T, q.F, mat), 180)
def height(body): _load(); return next(x for x in _b if x['name'] == body)['H']
