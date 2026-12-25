"""The host. A man's head higher than the hall it stands in, stacked from old security monitors, leaning over 999 empty chairs.

The face is nobody's. It is the middle of the bodies the black figures of the house are made from (MakeHuman, CC0), neither young nor old, with short hair, lit from one side like a portrait. Over the eyes lies a bar of screens that are off.

Every screen shows one colour: a nearly plain piece of one of the photographs that show no one (v2/data/gallery.json), a wall, a towel, a carpet, a strip of sky. Pieces are turned up or down but never tinted: there is no colour in the face that is not in the house. All 647 photographs are in it.

From the front it is a head. Behind the ears it stops, and there is scaffolding, and cable branching like nerves, and it all comes out of one recorder on a gold chair. The hall has 999 chairs; this is the thousandth."""
import ctypes, json, math, os, pathlib, subprocess, sys
import cv2, numpy as np
from scipy.cluster.vq import kmeans2
from scipy.ndimage import gaussian_filter, median_filter
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
from .mesh import *
from .materials import M as mk, MATS
from .props import ballroom_chair

ROOT = pathlib.Path(__file__).resolve().parents[2]; WORK = pathlib.Path(os.environ.get('REDACTED_WORK', '/home/claude/work')); TMP = WORK / 'zones/host'; V, PI = 'vtx', math.pi
C = .42                                   # one monitor, one cell: metres
U = .00737; K = C / U                     # the same on the average body, which is 1.71 high
Y0, Z0, FOOT = .660, .020, .597           # the joint the head nods on; where the neck is cut off
NOD = math.radians(15)
THROW = 6.5                               # the light it throws, against what a camera would measure: the hall has to show who lights it
EDGE = .85                                # how far a feature is drawn out
BAR = (range(-10, 11), range(14, 18))     # across, up: the screens that are off
CAN = .357 * .323 / C ** 2                # how much of a cell is glass


def mats():
    for a, k in ((('cctv', None, 1, (.20, .21, .21), .42), {}), (('cctv_black', None, 1, (.018, .018, .020), .50), {}), (('tubescreen', None, 1, (.010, .011, .013), .07), dict(coat=.8, uv=1)), (('tube_back', None, 1, (.030, .030, .032), .7), {}), (('tubefar', None, 1, (.010, .011, .013), .3), {})): mk(*a, **k)
    if 'rubber_cable' not in MATS: mk('rubber_cable', None, 1, (.015, .015, .016), .55)
    if 'scaff' not in MATS: mk('scaff', None, 1, (.42, .43, .44), .48, .55); mk('scaff_board', 'planks', 1.4, (.62, .52, .38), .9)


# ---------------------------------------------------------------- the face
def _normals(P, F): fn = face_normals(P, F); N = np.zeros_like(P); [np.add.at(N, F[:, i], fn) for i in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
_AX = [0, 20, 35, 45, 52, 60, 66, 74, 78, 82, 100, 112, 120, 140, 180]; _AY = [.8445, .8440, .8475, .8465, .836, .806, .776, .768, .776, .799, .800, .792, .766, .746, .736]          # the hairline, going round from the front in degrees
def _hair(P):
    """How far into the hair a point of the scalp lies, and how thick the hair stands there."""
    x, y, z = P.T; h = np.interp(np.degrees(np.arctan2(np.abs(x), z - .045)), _AX, _AY); k = np.where((np.abs(x) > .0745) & (y < .797), 0, np.clip((y - h) / .010, 0, 1)); top = np.clip((y - .835) / .035, 0, 1); front = np.clip((z - .03) / .07, 0, 1); part = np.exp(-((x - .031) / .007) ** 2) * top * np.clip((z + .01) / .05, 0, 1); t = .0055 + .0085 * top + .0065 * front * top * np.clip((.045 - x) / .08, 0, 1.2) - .0060 * part; return k, t * np.sqrt(np.clip(k, 0, 1))
_SRC = r'''
#include <math.h>
void depth(const float* T, int n, float* D, int W, int H){ for (long i=0;i<(long)W*H;i++) D[i]=-1e9f;
  for (int t=0;t<n;t++){ const float* p=T+9*t; float x0=fminf(p[0],fminf(p[3],p[6])),x1=fmaxf(p[0],fmaxf(p[3],p[6])),y0=fminf(p[1],fminf(p[4],p[7])),y1=fmaxf(p[1],fmaxf(p[4],p[7])); int a=(int)ceilf(x0),b=(int)floorf(x1),c=(int)ceilf(y0),d=(int)floorf(y1); if(a<0)a=0;if(c<0)c=0;if(b>=W)b=W-1;if(d>=H)d=H-1;
    float e=(p[3]-p[0])*(p[7]-p[1])-(p[6]-p[0])*(p[4]-p[1]); if (fabsf(e)<1e-9f) continue; for (int y=c;y<=d;y++) for (int x=a;x<=b;x++){ float u=((x-p[0])*(p[7]-p[1])-(p[6]-p[0])*(y-p[1]))/e, v=((p[3]-p[0])*(y-p[1])-(x-p[0])*(p[4]-p[1]))/e; if (u<-1e-4f||v<-1e-4f||u+v>1.0001f) continue; float z=(1-u-v)*p[2]+u*p[5]+v*p[8]; float* q=D+(long)y*W+x; if (z>*q) *q=z; } } }
'''
def face(n=420000, nd=220):
    """The average head as a cloud of points that know the colour they would be seen in. -> points, normals, colours, hair; and the shape itself. x to his left, y up, z the way he looks."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import people as B
    P = B.shape('male', {('young', 'averagemuscle-averageweight'): .45, ('old', 'averagemuscle-averageweight'): .55})[:B.NBODY]; near = P[:, 1] > .585; F = B.BT[near[B.BT].all(1)]; rng = np.random.default_rng(5); N = _normals(P, F); k, t = _hair(P); G = P + N * (t * (1 + .16 * np.sin(P[:, 0] * 210 + P[:, 2] * 90) * np.sin(P[:, 2] * 150 + P[:, 1] * 60)))[:, None]; Ng = _normals(G, F)
    a = np.linalg.norm(face_normals(G, F), axis=1); i = rng.choice(len(F), n, p=a / a.sum()); u, v = rng.random((2, n)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; w = np.c_[1 - u - v, u, v][..., None]; at = lambda X: (X[F[i]] * w).sum(1); Q, M, S = at(G), unit(at(Ng)), at(P); hair = _hair(S)[0]
    # light: a warm lamp high on one side, a cold edge from behind, almost nothing else
    (TMP / 'z.c').write_text(_SRC); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', str(TMP / 'z.so'), str(TMP / 'z.c'), '-lm'], check=True); lib = ctypes.CDLL(str(TMP / 'z.so')); fp = np.ctypeslib.ndpointer(np.float32); lib.depth.argtypes = [fp, ctypes.c_int, fp, ctypes.c_int, ctypes.c_int]
    KEY, RIM, LOW = (unit(np.array(q, float)) for q in ((-.66, .60, .62), (.93, .22, -.40), (.25, -.75, .75))); s = lambda d, l, w: np.exp((d @ l - 1) / w); sky = lambda d: 11.5 * s(d, KEY, .055) * np.array([1, .86, .66]) + 7.0 * s(d, RIM, .06) * np.array([.34, .66, 1.0]) + .30 * s(d, LOW, .30) * np.array([.42, .62, 1.0]) + .085 * np.array([.42, .62, 1.0])
    A_ = np.zeros((n, 3)); j = np.arange(nd) + .5; ph = 2 * PI * j / ((1 + 5 ** .5) / 2); z = 1 - 2 * j / nd; c0 = Q.mean(0); R, W = .24, 700
    for d in np.c_[np.sqrt(1 - z * z) * np.cos(ph), z, np.sqrt(1 - z * z) * np.sin(ph)]:
        x = unit(np.cross([0, 1, 0], d)); E = np.stack([x, np.cross(d, x), d]); pix = lambda X: np.c_[(((X - c0) @ E.T)[:, :2] / R * .5 + .5) * W - .5, (X - c0) @ d]; D = np.zeros((W, W), np.float32); lib.depth(np.ascontiguousarray(pix(G)[F].reshape(-1, 9), np.float32), len(F), D, W, W); q = pix(Q + M * .0016); ix = np.clip(np.round(q[:, :2]).astype(int), 0, W - 1); A_ += (np.clip(M @ d, 0, 1) * (q[:, 2] > D[ix[:, 1], ix[:, 0]] - .0022))[:, None] * sky(d)
    A_ *= 4 / nd; x, y, zf = S.T; al = np.tile([.70, .47, .36], (n, 1)); mix = lambda w, c: (1 - w[:, None]) * al + w[:, None] * np.array(c); spot = lambda cx, cy, rx, ry: np.clip(1.35 - (((np.abs(x) - cx) / rx) ** 2 + ((y - cy) / ry) ** 2), 0, 1) * (zf > .06)
    al = mix(np.clip(1.15 - (np.abs(x) / .0265) ** 2.6 - ((y - .7115) / .0100) ** 2, 0, 1) * (zf > .10) * .9, [.46, .16, .13]); al = mix(np.clip(1.3 - (np.abs(x) / .0255) ** 6 - ((y - .7117) / .0030) ** 2, 0, 1) * (zf > .095) * .92, [.07, .022, .02]); al = mix(spot(.036, .7515, .020, .016) * .30, [.76, .36, .27]); al = mix(spot(0, .7415, .017, .010) * .25, [.74, .36, .28]); al = mix(spot(.031, .8005, .0215, .0052) * .82, [.16, .11, .09]); al = mix(np.clip(1.2 - (np.abs(x) / .058) ** 4 - ((y - .690) / .034) ** 4, 0, 1) * (zf > .075) * .22, [.42, .36, .33]); al = mix(np.clip((np.abs(x) - .076) / .006, 0, 1) * (y > .733) * (y < .795) * .30, [.78, .36, .28]); al = mix(np.clip(hair * 1.5, 0, 1), [.105, .078, .060])
    return Q, M, A_ * al, hair, G, F


# ---------------------------------------------------------------- cut into cells
def _inside(P, F, ylo, nj, keep=None, sub=3, nx=15, nk=36, w0=-.085):
    """The share of each cell that is inside: [across, up, forward]."""
    X = (np.arange((2 * nx + 1) * sub) + .5) / sub - .5 - nx; Yj = (np.arange(nj * sub) + .5) / sub; zc = w0 + (np.arange(nk * sub) + .5) / sub * U; xs, ys = X * U, ylo + Yj * U; O = np.zeros((2 * nx + 1, nj, nk)); H = {}
    for t in P[F]:
        lo, hi = t[:, :2].min(0), t[:, :2].max(0); i0, i1 = np.searchsorted(xs, (lo[0], hi[0])); j0, j1 = np.searchsorted(ys, (lo[1], hi[1])); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if i0 == i1 or j0 == j1 or abs(d) < 1e-14: continue
        gx, gy = np.meshgrid(xs[i0:i1], ys[j0:j1]); b = ((gx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (gy - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (gy - t[0, 1]) - (gx - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; k = (b >= 0) & (c >= 0) & (b + c <= 1); v = (1 - b - c) * t[0, 2] + b * t[1, 2] + c * t[2, 2]
        for jj, ii in zip(*np.nonzero(k)): H.setdefault((i0 + ii, j0 + jj), []).append((v[jj, ii], np.sign(d)))
    for (i, j), L in H.items():
        w, z0, row = 0, None, np.zeros(nk * sub, bool)
        for z, s in sorted(L):
            if w == 0: z0 = z
            w += s
            if w == 0: row |= (zc > z0) & (zc < z)
        if keep is not None: row &= keep(xs[i], ys[j], zc)
        O[i // sub, j // sub] += row.reshape(nk, sub).sum(1)
    return O / sub ** 3, nx, w0
WAY = dict(F=(0, 0, 1), L=(1, 0, 0), R=(-1, 0, 0), l=(.7071, 0, .7071), r=(-.7071, 0, .7071), D=(0, -1, 0), d=(0, -.7071, .7071))
def _skin(O, back):
    """The cells with a side in the open, and the way each looks: ahead, to a side, between the two, or down. back: how far round it goes."""
    S = O > .5; fr = np.where(S.any(2), S.shape[2] - 1 - np.argmax(S[:, :, ::-1], 2), -1).astype(float); m = median_filter(fr, 3)
    for i, j in zip(*np.nonzero((fr >= 0) & (m > fr + 1.2) & (m >= 0))): S[i, j, int(fr[i, j]):int(m[i, j]) + 1] = True          # mouth, nostrils and lids are shut
    O = np.where(S, np.maximum(O, .6), np.minimum(O, .5)); pad = np.pad(S, 1); G = gaussian_filter(np.pad(O, 3), 1.15); g = -np.stack(np.gradient(G), -1)[3:-3, 3:-3, 3:-3]; g /= np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9; front = np.where(S.any(2), S.shape[2] - 1 - np.argmax(S[:, :, ::-1], 2), -1); n0, n1, n2 = pad.shape; op = lambda a, b, c: ~pad[1 + a:n0 - 1 + a, 1 + b:n1 - 1 + b, 1 + c:n2 - 1 + c]
    ex = dict(F=op(0, 0, 1), L=op(1, 0, 0), R=op(-1, 0, 0), D=op(0, -1, 0)); ex['l'], ex['r'], ex['d'] = ex['F'] & ex['L'], ex['F'] & ex['R'], ex['F'] & ex['D']; out = []
    for i, j, k in zip(*np.nonzero(S & (ex['F'] | ex['L'] | ex['R'] | ex['D']))):
        if k < back(j): continue
        n = g[i, j, k]; e = [w for w in WAY if ex[w][i, j, k]]; w = 'F' if 'F' in e and (n[2] > .30 or (k == front[i, j] and abs(i - S.shape[0] // 2) < 9 and j < 30)) else max(e, key=lambda w: n @ WAY[w] - (.10 if w == 'd' else 0)); (n @ WAY[w] > -.2) and out.append((i, j, k, w))          # from the hall there is a screen in every square of the face
    return out
def cells():
    """-> a list of screens: where on the body, which way, colour wanted, how much hair, off or on, one cell or two by two; and whether it belongs to the neck, which stands upright."""
    Q, N, Cq, hair, P, F = face(); T = cKDTree(Q); rng = np.random.default_rng(11); out = []; rag = rng.normal(0, 1.1, 60)
    for part, (ylo, nj, keep) in enumerate(((.6564, 36, None), (FOOT, 11, lambda x, y, z: (x / .070) ** 2 + ((z - .004) / .066) ** 2 < 1))):
        O, nx, w0 = _inside(P, F, ylo, nj, keep); kz = lambda z: (z - w0) / U; S = _skin(O, (lambda j: kz(.004) + rag[j]) if part == 0 else (lambda j: kz(.010) + rag[j + 40])); big = {}
        L = {(i, j, k): w for i, j, k, w in S}
        if part == 0:          # what lies behind the bar has a flat row of dark screens in front of it
            kb = max(k for (i, j, k), w in L.items() if j in BAR[1] and abs(i - nx) < 4) + 1; L = {q: w for q, w in L.items() if not (q[1] in BAR[1] and q[0] - nx in BAR[0] and q[2] >= kb - 1)}; L.update({(i + nx, j, kb): 'B' for i in BAR[0] for j in BAR[1]})
        pos = lambda i, j, k: np.array([(i - nx) * U, ylo + (j + .5) * U, w0 + (k + .5) * U]); cand = [q for q, w in L.items() if w in 'FLR']; rng.shuffle(cand)
        for (i, j, k) in map(tuple, cand):          # here and there one large one in place of four
            w = L.get((i, j, k)); four = [(i, j, k), (i + 1, j, k), (i, j + 1, k), (i + 1, j + 1, k)] if w == 'F' else [(i, j, k), (i, j, k + 1), (i, j + 1, k), (i, j + 1, k + 1)]
            if len(big) < (54, 16)[part] and all(L.get(q) == w for q in four) and not any(abs(i - a) + abs(j - b) + abs(k - c) < 5 for a, b, c in big) and not (part == 0 and w == 'F' and ylo + j * U < .80 and abs(i - nx) < 10): big[(i, j, k)] = four, w
        for (four, w) in big.values(): [L.pop(q) for q in four]
        items = [(pos(*q), w, 1) for q, w in L.items()] + [(np.mean([pos(*q) for q in four], 0), w, 2) for four, w in big.values()]
        for p, w, s in items:
            if w == 'B': out.append(dict(p=p, f=np.array(WAY['F'], float), c=np.zeros(3), h=0., off=1, s=1, neck=0, w='F')); continue
            f = np.array(WAY[w], float); I = np.array(T.query_ball_point(p + f * U * .4, U * (1.25 if s == 1 else 1.7)), int)
            if len(I) < 4: I = T.query(p, 12)[1]
            q = Q[I] - p; r = np.abs(q - (q @ f)[:, None] * f).max(1) / (U * .5 * s); a = np.clip(N[I] @ f, .02, 1) * np.exp(-np.clip(r - .8, 0, None) * 6) * np.exp(-np.clip(-(q @ f), 0, None) / U * 1.2); out.append(dict(p=p, f=f, c=(Cq[I] * a[:, None]).sum(0) / a.sum(), h=float((hair[I] * a).sum() / a.sum()), off=0, s=s, neck=part, w=w))
    # what a drawing would do: a feature stands out against what lies round it
    J = {(int(round(q['p'][0] / U)), int(round((q['p'][1] - .6564) / U - .5))): q for q in out if q['w'] == 'F' and not q['neck'] and not q['off'] and q['s'] == 1}; W = np.array([.2126, .7152, .0722]); M = np.full((40, 44), np.nan)
    for (i, j), q in J.items(): M[i + 20, j + 4] = math.log(max(q['c'] @ W, 1e-4))
    ok = ~np.isnan(M); A_ = np.where(ok, M, 0); B = gaussian_filter(A_, 2.3) / np.maximum(gaussian_filter(ok.astype(float), 2.3), 1e-6)
    for (i, j), q in J.items(): q['c'] = q['c'] * math.exp(np.clip(EDGE * (M[i + 20, j + 4] - B[i + 20, j + 4]), -1.6, .7)) if q['h'] < .3 else q['c']
    for q in out: q['p'], q['f'], q['w'] = q['p'] * [-1, 1, 1], q['f'] * [-1, 1, 1], dict(L='R', R='L', l='r', r='l').get(q['w'], q['w'])          # his lit side is the one the South Lawn sees
    return out
def stand(p, f, neck, at):
    """From the body to the hall, metres: he looks towards -y and nods. -> place, way it looks, its upright."""
    c, s = (1.0, 0.0) if neck else (math.cos(NOD), math.sin(NOD)); R = lambda v: np.array([v[0], -(v[2] * c + v[1] * s), v[1] * c - v[2] * s]); q = np.array([p[0], p[1] - Y0, p[2] - Z0]) * K; up = np.array([0, 1., 0]) if abs(f[1]) < .9 else np.array([0, 0, 1.]); up = unit(up - f * (up @ f)); return R(q) + np.array(at, float) + [0, 0, (Y0 - FOOT) * K], R(f), R(up)


# ---------------------------------------------------------------- the colours
def _lab(c): M = np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .0721750], [.0193339, .1191920, .9503041]]); x = np.asarray(c, float) @ M.T / [.95047, 1, 1.08883]; f = np.where(x > .008856, np.cbrt(np.maximum(x, 0)), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
_LIN = np.arange(256) / 255.0; _LIN = np.where(_LIN <= .04045, _LIN / 12.92, ((_LIN + .055) / 1.055) ** 2.4).astype(np.float32)
def pieces(per=26):
    """Nearly plain squares cut from the photographs that show no one: a few unlike ones from each. -> photograph, x, y, side; mean colour; numbers of the photographs."""
    G = json.load(open(ROOT.parent / 'v2/data/gallery.json')); names = sorted({n for L in G.values() for n, _ in L}); f = TMP / 'pieces.npz'
    if f.exists() and list((Z := np.load(f))['names']) == names: return Z['A'], names
    rng = np.random.default_rng(3); out = []; D = 4
    for pi, n in enumerate(names):
        im = cv2.imread(str(ROOT.parent / f'v2/data/photos/{n}.jpg')); h, w = im.shape[:2]; s = cv2.resize(im, (w // D, h // D), interpolation=cv2.INTER_AREA); I, I2 = cv2.integral2(_LIN[s][:, :, ::-1].astype(np.float64)); J, J2 = cv2.integral2(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float64)); hh, ww = s.shape[:2]; rows = []
        for side in (22, 32, 46, 64): y, x = (a.ravel() for a in np.mgrid[3:hh - side - 3:max(6, side // 3), 3:ww - side - 3:max(6, side // 3)]); q = lambda I: (I[y + side, x + side] - I[y, x + side] - I[y + side, x] + I[y, x]) / side ** 2; m = q(I); mg = q(J); rows.append(np.c_[np.full(len(x), pi), x * D, y * D, np.full(len(x), side * D), m, np.sqrt(np.maximum(q(J2) - mg ** 2, 0)), mg, (np.sqrt(np.maximum(q(I2) - m ** 2, 0)) / (m + .02)).max(1)])
        A = np.concatenate(rows); lim = 13
        while ((ok := (A[:, 7] < lim) & (A[:, 9] < .5) & (A[:, 8] > 10)).sum() < 6) and lim < 40: lim += 4
        A = A[ok] if ok.any() else A[np.argsort(A[:, 7])[:6]]; L = _lab(A[:, 4:7]) * [.5, 1.6, 1.6]; pick = [int(rng.integers(len(A)))]; d = np.linalg.norm(L - L[pick[0]], axis=1)
        for _ in range(min(per, len(A)) - 1): i = int(d.argmax()); pick.append(i); d = np.minimum(d, np.linalg.norm(L - L[i], axis=1))          # the unlike ones
        out.append(A[pick])
    A = np.concatenate(out); np.savez(f, A=A, names=np.array(names)); return A, names
def grade(c, h):
    """What a camera would make of him at night: deeper shade, more colour in it."""
    W = np.array([.2126, .7152, .0722]); c = np.maximum(c, 0); l = c @ W; t = np.clip(l / .52, 0, 1.15); warm = np.array([1.10, .985, .72]) * t[:, None] + np.array([1.22, .92, .80]) * (4 * t * (1 - t))[:, None].clip(0) * .5 + np.array([.62, .92, 1.75]) * ((1 - t) ** 2)[:, None].clip(0); c = c * warm / np.maximum((c * warm) @ W, 1e-9)[:, None] * l[:, None]; c = np.clip(l[:, None] + (c - l[:, None]) * 1.25, 0, None); return c / np.maximum(c @ W, 1e-6)[:, None] * (.36 * t ** 1.75 + .0035)[:, None]
WRITING = {('EFTA00008507', 740, 96), ('EFTA00001301', 236, 404), ('EFTA00000026', 1132, 656), ('EFTA00008497', 404, 684), ('EFTA00002257', 1092, 132), ('EFTA00001269', 740, 1132), ('EFTA00000084', 492, 72)}          # looked for by eye
def dress(want, on, side=64, n=1024):
    """Which piece each screen shows, and how bright. Every photograph at least once; no piece next to itself. want: colours; on: which screens; -> piece, gain, the pieces as one picture, photograph of each piece."""
    A, names = pieces(); m = A[:, 4:7]; Lw = np.array([.2126, .7152, .0722]); yw = np.maximum(want @ Lw, 1e-5); ym = np.maximum(m @ Lw, 1e-5); lm, lw = _lab(m), _lab(want); g = yw[:, None] / ym[None]; q = np.cbrt(g); cost = np.sqrt((lm[None, :, 1] * q - lw[:, None, 1]) ** 2 + (lm[None, :, 2] * q - lw[:, None, 2]) ** 2) + 5.5 * np.maximum(np.log2(np.maximum(g, 1e-6)) - .5, 0) ** 1.5 + 1.1 * np.maximum(-np.log2(np.maximum(g, 1e-6)) - 2.4, 0); cost = cost.astype(np.float32)
    who = A[:, 0].astype(int); st = np.r_[0, np.flatnonzero(np.diff(who)) + 1, len(A)]; best = np.stack([cost[:, a:b].min(1) for a, b in zip(st, st[1:])], 1); at = np.stack([a + cost[:, a:b].argmin(1) for a, b in zip(st, st[1:])], 1); r, c = linear_sum_assignment(best.T); used = [int(at[j, i]) for i, j in zip(r, c)]; fixed = {int(j): int(at[j, i]) for i, j in zip(r, c)}          # one screen for every photograph
    now = cost[:, used].min(1); chosen = set(used)
    for _ in range(n - len(used)): gain = np.maximum(now[:, None] - cost, 0).sum(0); gain[list(chosen)] = -1; i = int(gain.argmax()); used.append(i); chosen.add(i); now = np.minimum(now, cost[:, i])
    X = cost[:, used].copy(); times = np.zeros(len(used)); pos = np.array(on); T = cKDTree(pos); near = T.query_ball_point(pos, C * 2.6); pick = np.full(len(want), -1); idx = {u: i for i, u in enumerate(used)}
    for j, u in fixed.items(): pick[j] = idx[u]; times[idx[u]] += 1
    for j in np.random.default_rng(8).permutation(len(want)):
        if pick[j] < 0: x = X[j] + 1.5 * times; x[[pick[k] for k in near[j] if pick[k] >= 0]] += 60; pick[j] = int(x.argmin()); times[pick[j]] += 1
    gain = np.clip(yw / ym[np.array(used)[pick]], .04, 2.2); cols = 32; sheet = np.zeros((n // cols * side, cols * side, 3), np.uint8); cache = {}
    show = {i: u for i, u in enumerate(used)}; key = lambda u: (names[int(A[u, 0])], int(A[u, 1]), int(A[u, 2]))
    for i, u in enumerate(used):          # a piece with writing on it gives way to a like one from the same photograph
        if key(u) in WRITING: same = [v for v in np.flatnonzero(A[:, 0] == A[u, 0]) if key(v) not in WRITING and max(abs(A[v, 1] - A[u, 1]), abs(A[v, 2] - A[u, 2])) > .8 * A[u, 3]]; show[i] = min(same, key=lambda v: np.linalg.norm(lm[v] - lm[u]) + A[v, 7])
    dress.used = [key(u) for u in used]
    for i, u in show.items():
        p, x, y, s = A[u, :4].astype(int); im = cache.get(p); im = cv2.imread(str(ROOT.parent / f'v2/data/photos/{names[p]}.jpg')) if im is None else im; cache = {p: im}; sheet[i // cols * side:(i // cols + 1) * side, i % cols * side:(i % cols + 1) * side] = cv2.resize(im[y:y + s, x:x + s], (side, side), interpolation=cv2.INTER_AREA)
    print(f'  host: {len(want)} screens lit, {len(set(pick.tolist()))} pieces of {len({int(who[u]) for u in used})} photographs; off by {np.median(X[np.arange(len(pick)), pick]):.1f} (median), gain {np.percentile(gain, [5, 50, 95]).round(2)}'); return pick, gain, sheet, [int(who[u]) for u in used], names, m[np.array(used)[pick]] * gain[:, None]


# ---------------------------------------------------------------- what it is built of
def monitor(far=0, s=1.0, kind=0):
    """A security monitor, one cell large, looking along +y, its middle at the origin. s: 2 for a large one. kind: grey metal, black plastic, beige."""
    c = C * s; w = c * .4825; y1 = c * .46; case = 'cctv'; blk = 'cctv_black'; X0, X1, Z0_, Z1 = -.425 * c, .425 * c, -.345 * c, .425 * c; bz = .010 * s ** .5; P = []; dp = -c * .24 / s ** .35
    P.append(box(-w, dp, -w, w, y1, w, case, .009 if far == 0 else 0, skip='Y', bake=V)); b = box(-w * .80, dp - c * .20 / s ** .35, -w * .72, w * .80, dp + .004, w * .80, 'tube_back', .02 if far == 0 else 0, skip='Y', bake=V)
    if far < 2: b.V[b.V[:, 1] < dp - .03, 0] *= .82; P.append(b if b.N is None or far else smooth(Part(b.V, b.F, b.mat, bake=V), 40))
    # the front: a black frame round the glass, deeper below, where the knobs are
    y = y1 + .001; o, i = [(-w * .97, -w * .97), (w * .97, -w * .97), (w * .97, w * .97), (-w * .97, w * .97)], [(X0, Z0_), (X1, Z0_), (X1, Z1), (X0, Z1)]; Vx = [(a, y, z) for a, z in o] + [(a, y, z) for a, z in i] + [(a, y - bz, z) for a, z in i]; Fx = []
    for a in range(4): b_ = (a + 1) % 4; Fx += [(a, a + 4, b_ + 4), (a, b_ + 4, b_)] + ([(a + 4, a + 8, b_ + 8), (a + 4, b_ + 8, b_ + 4)] if far < 2 else [])
    P.append(flat(Part(Vx, Fx, blk, bake=V))); n = (7, 3, 1)[far]; yb = y - bz * (.95 if far < 2 else 0)
    f = lambda u, v: (X1 + (X0 - X1) * u, yb + (.012 * s if far < 2 else 0) * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), Z0_ + (Z1 - Z0_) * v); g = grid(f, n, n, 'tubescreen', uv=True, bake=V); P.append(smooth(g, 80) if g.N is None else g)          # u runs to the right as one looks at it
    if far < 2: q = lambda x, z, r: Part([(x + r, y + .0015, z - r), (x - r, y + .0015, z - r), (x - r, y + .0015, z + r), (x + r, y + .0015, z + r)], [[0, 1, 2], [0, 2, 3]], 'tubescreen', UV=np.full((4, 2), 2.0), bake=V); P.append(flat(q(.385 * c, -.415 * c, .0045 * s ** .5)))          # the lamp that says it has current
    if far == 0:
        P += [lathe([(0, .013), (.0085, .013), (.0095, .010), (.0100, 0)], 12, blk if kind != 1 else case, bake=V).rot('x', -PI / 2).move(x * c, y, -.415 * c) for x in (-.36, -.27, -.18, -.09)] + [box(.06 * c, y, -.428 * c, .24 * c, y + .0012, -.402 * c, case, bake=V)]
        P += [box(sx * w - .0012, y0 * c, z - .004, sx * w + .0012, y0 * c + .26 * c, z + .004, blk, bake=V) for sx in (-1, 1) for y0 in (-.16, .14) for z in np.linspace(-.20, .30, 6) * c] + [box(-.30 * c, y0 * c, w - .001, .30 * c, y0 * c + .010, w + .0012, blk, bake=V) for y0 in np.linspace(-.18, .30, 6)]
        P += [box(-.22 * c, dp - c * .20 - .002, -.20 * c, .22 * c, dp - c * .20 + .001, .02 * c, case, bake=V)] + [tube([(x * c, dp - c * .20, -.09 * c), (x * c, dp - c * .20 - .022, -.09 * c)], .0065, 8, 'steel_worn' if 'steel_worn' in MATS else case, bake=V) for x in (-.14, -.02, .10)] if s == 1 else []
    return merge_(P)
def merge_(P):
    by = {}
    for p in P: by.setdefault(p.mat, []).append(p if p.N is not None else smooth(p))
    out = []
    for m, L in by.items():
        if m == 'tubescreen':
            for p in L: p.UV = p.UV if p.UV is not None else np.zeros((len(p.V), 2))
        else:
            for p in L: p.UV = None
        out.append(join(L, m, V))
    return out
def pole(a, b, r=.0242, mat='scaff', seg=7): return tube([a, b], r, seg, mat, caps=False, bake=V)
def scaffold(at, rng, far=False):
    """Tubes, couplers, boards and ladders behind the face: upright from the ground, and from five metres up reaching forward into the head. far: for looking at from the lawn."""
    if far: P = scaffold(at, rng); return [box(*q.V.min(0), *q.V.max(0), 'scaff_board', bake=V) if q.mat == 'scaff_board' else q for q in P if q.mat not in ('steel_worn', 'galv')]
    x_, y_, _ = at; P = []; XS = (-3.2, -1.07, 1.07, 3.2); lifts = [.25, 2.25, 4.25, 6.25, 8.25, 10.25, 12.25, 14.1]
    reach = {0: (-.6, 1.6, 3.8), 1: (-.6, 1.6, 3.8), 2: (-1.2, 1.6, 3.8), 3: (-3.4, -1.2, 1.6, 3.8), 4: (-3.6, -1.2, 1.6, 3.8), 5: (-3.8, -1.2, 1.6, 3.8), 6: (-3.8, -1.2, 1.6), 7: (-2.6, -1.2, 1.6)}; clamp = lambda q: sphere(.040, 7, 5, 'steel_worn', bake=V).move(*q)
    for li, z in enumerate(lifts):
        Y_ = [y_ + d for d in reach[li]]; X_ = XS if li < 6 else XS[1:3] if li == 7 else XS
        for y in Y_: P.append(pole((x_ + X_[0] - .25, y, z), (x_ + X_[-1] + .25, y, z)))
        for x in X_: P.append(pole((x_ + x, Y_[0] - .25, z + .05), (x_ + x, Y_[-1] + .25, z + .05)))
        for x in X_: P += [clamp((x_ + x, y, z + .025)) for y in Y_]
        if li + 1 < len(lifts):
            z1 = lifts[li + 1]; Yn = [y_ + d for d in reach[li + 1]]; Xn = XS if li + 1 < 7 else XS[1:3]
            for x in Xn:
                for y in Yn: lo = z if any(abs(y - q) < .5 for q in Y_) else z1 - .4; P.append(pole((x_ + x, y, lo), (x_ + x, y, z1 + (1.0 if li + 2 == len(lifts) else 0))))
            for x in (Xn[0], Xn[-1]): a, b = (Yn[-1], Yn[-2]) if li % 2 else (Yn[-2], Yn[-1]); P.append(pole((x_ + x, a, z + .1), (x_ + x, b, z1 - .05)))
            P.append(pole((x_ + (Xn[0] if li % 2 else Xn[1]), Yn[-1] + .03, z + .1), (x_ + (Xn[1] if li % 2 else Xn[0]), Yn[-1] + .03, z1 - .05)))
        if li in (2, 3, 4, 5, 6):          # boards along one side and across the front, a rail over them
            for r0, r1 in ((Y_[-2], Y_[-1]), (Y_[0], Y_[1])):
                for k in range(4 if r0 == Y_[-2] else 2): xx = x_ + X_[0] + .12 + k * .235; P.append(box(xx, r0 - .15, z + .075, xx + .222, r1 + .15, z + .113, 'scaff_board', .004, bake=V)); xx = x_ + X_[-1] - .12 - k * .235; (li % 2) and P.append(box(xx - .222, r0 - .15, z + .075, xx, r1 + .15, z + .113, 'scaff_board', .004, bake=V))
            P.append(pole((x_ + X_[0], Y_[-2], z + 1.05), (x_ + X_[0], Y_[-1], z + 1.05)))
    for x in XS:
        for d in reach[0]: P += [box(x_ + x - .11, y_ + d - .11, 0, x_ + x + .11, y_ + d + .11, .022, 'steel_worn', bake=V), box(x_ + x - .24, y_ + d - .15, -.03, x_ + x + .24, y_ + d + .15, .0, 'scaff_board', bake=V), pole((x_ + x, y_ + d, .02), (x_ + x, y_ + d, .27), .018, 'steel_worn')]
    for (y0, z0), (y1, z1) in (((-.9, 4.3), (-3.3, 6.3)), ((-1.0, 6.4), (-3.5, 8.3))):          # what carries the part that hangs forward
        for x in XS: P.append(pole((x_ + x, y_ + y0, z0), (x_ + x, y_ + y1, z1)))
    for k in range(3):          # ladders, one lift after another
        x, y, z = x_ + 2.55 - k * .0, y_ + 3.55, (.25, 4.33, 8.33)[k]; a, b = np.array([x, y + .55, z]), np.array([x, y - .35, z + 4.6]); P += [tube([a + [s * .19, 0, 0], b + [s * .19, 0, 0]], .017, 6, 'galv', caps=False, bake=V) for s in (-1, 1)] + [tube([a + (b - a) * t - [.19, 0, 0], a + (b - a) * t + [.19, 0, 0]], .011, 5, 'galv', caps=False, bake=V) for t in np.linspace(.05, .96, 15)]
    return P
def ribs(L, at):
    """What the screens are screwed to: a bent tube behind every row, and one up the face at every third."""
    P = []; rows, cols = {}, {}
    for q in L:
        if q['w'] in 'Dd' or q['off']: continue
        ylo = FOOT if q['neck'] else .6564; j = int(round((q['p'][1] - ylo) / U - .5)); p, f, _ = stand(q['p'], q['f'], q['neck'], at); b = p - f * C * .56 * q['s'] ** .5; rows.setdefault((q['neck'], j), []).append((math.atan2(q['p'][0], q['p'][2] - .02), b)); i = int(round(q['p'][0] / U)); (q['w'] == 'F' and i % 3 == 0 and q['s'] == 1) and cols.setdefault((q['neck'], i), []).append((q['p'][1], p - f * C * .64))
    for D, far in ((rows, 1.5), (cols, 1.3)):
        for R in D.values():
            R = [p for _, p in sorted(R, key=lambda e: e[0])]; run = [R[0]]
            for p in R[1:] + [None]:
                if p is not None and np.linalg.norm(p - run[-1]) < far: run.append(p); continue
                if len(run) > 3: Q = np.array(run); Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; P.append(tube(Q, .019, 5, 'scaff', caps=False, bake=V))
                run = [p]
    return P
def hang(a, b, sag, n=7, wob=0, rng=None): t = np.linspace(0, 1, n)[:, None]; p = np.asarray(a) * (1 - t) + np.asarray(b) * t; p[:, 2] -= (4 * t * (1 - t))[:, 0] * sag; p += (rng.normal(0, wob, p.shape) * (4 * t * (1 - t)) if wob else 0); return p
def rope(path, r, strands, seg=5, mat='rubber_cable', turn=1.1, rng=None):
    """A bundle: strands that go round each other along a path. r: radius of the bundle, one number or one for each point."""
    P = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(6, int(L[-1] / .28)); s = np.linspace(0, L[-1], m); Q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1); R = np.interp(s, L, r) if not np.isscalar(r) else np.full(m, r)
    for _ in range(2): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    d = unit(np.gradient(Q, axis=0)); u = unit(np.cross(d[0], (1, 0, 0) if abs(d[0][0]) < .9 else (0, 1, 0))); fr = []
    for i in range(m): u = unit(u - d[i] * (u @ d[i])); fr.append((u, np.cross(d[i], u)))
    A_, B_ = np.array([f[0] for f in fr]), np.array([f[1] for f in fr]); out = []
    for k in range(strands):
        ring = 0 if k == 0 and strands > 5 else 1 if strands <= 8 or k < strands * .7 else .55; th = k * 2.399 + s * turn * (1 if ring == 1 else -.7) + (0 if rng is None else rng.normal(0, .12, m)); rs = np.maximum(R / math.sqrt(strands) * 1.02, .0045); rr = (R - rs * .8) * ring; out.append(tube(Q + (np.cos(th) * rr)[:, None] * A_ + (np.sin(th) * rr)[:, None] * B_, rs, seg, mat, caps=False, bake=V))
    return out
def nerves(ends, root, crown, rng, thin=.42):
    """The cable. One trunk up the neck, limbs, twigs, and a wire to the back of a screen: the same pipes all the way, so a branch is as thick as what it carries."""
    r1 = .0052; ends = np.asarray(ends); n = len(ends); P = []; big, lab = kmeans2(ends, 11, seed=4, minit='++'); lift = lambda a, b, h, k=9: np.stack([(1 - t) ** 2 * np.asarray(a) + 2 * t * (1 - t) * (np.array([b[0] * .35 + a[0] * .65, b[1] * .35 + a[1] * .65, max(a[2], b[2]) * .5 + min(a[2], b[2]) * .5 + h])) + t * t * np.asarray(b) for t in np.linspace(0, 1, k)])
    P += rope([root, root + (crown - root) * [.2, .2, .35] + [.05, -.02, 0], root + (crown - root) * .7 + [-.06, .05, 0], crown], [r1 * math.sqrt(n) * k for k in (.92, 1, .92, .74)], 22, 6, rng=rng)
    for g in range(len(big)):
        E = ends[lab == g]
        if not len(E): continue
        c = E.mean(0); node = crown + (c - crown) * .62; st = crown - (crown - root) * [0, 0, .10 + .22 * ((g * .37) % 1)]; P += rope(lift(st, node, .55), r1 * math.sqrt(len(E)) * 1.05, 8, 5, rng=rng); m = max(2, len(E) // 24); sub, l2 = kmeans2(E, m, seed=9, minit='++')
        for j in range(len(sub)):
            Ej = E[l2 == j]
            if not len(Ej): continue
            nd = node + (Ej.mean(0) - node) * .72; P += rope(lift(node, nd, .25, 7), max(.016, r1 * math.sqrt(len(Ej)) * 1.05), 3, 4, rng=rng)
            for e in Ej[rng.random(len(Ej)) < thin]: P.append(tube(hang(nd, e, .10 + .12 * rng.random(), 6, .03, rng), r1, 3, 'rubber_cable', caps=False, bake=V))
    return P
def recorder():
    """A gold chair of the kind the hall is full of, looking the other way; on it one recorder, running, and a small screen that shows the time."""
    from .props import merged
    P = ballroom_chair('gold', 'linen_white'); P = P if isinstance(P, list) else [P]; z = .480; D = 'plastic_black'; w, d, h = .40, .30, .092
    P += [box(-w / 2, -d / 2, z, w / 2, d / 2, z + h, D, .006, bake=V), box(-.165, d / 2, z + h * .46, .015, d / 2 + .003, z + h * .80, 'crt_dark', bake=V), box(.06, d / 2, z + h * .50, .17, d / 2 + .002, z + h * .72, 'screen_off', bake=V), box(.045, d / 2, z + h * .14, .185, d / 2 + .003, z + h * .30, 'steel_worn', bake=V), box(-.150, d / 2 + .003, z + h * .55, -.130, d / 2 + .005, z + h * .68, 'led', bake=V)] + [box(-.10 + i * .026, d / 2, z + h * .14, -.082 + i * .026, d / 2 + .004, z + h * .26, 'steel_worn', bake=V) for i in range(5)]
    q = monitor(0); s = .66
    for p in q:
        if p.mat == 'tubescreen': k = p.UV[:, 0] < 1.5; keep = k[p.F].all(1); p.F = p.F[keep]; p.mat = 'clockscreen'
        p.scale(s).move(0, -.01, z + h + C * .4825 * s + .001)
    return [p if p.N is not None else smooth(p) for p in P + q]
def rack():
    """The cabinet that makes many pictures of one: rows of sockets, each with its lamp."""
    w, d, h = .62, .56, 1.96; P = [box(-w / 2, -d / 2, .05, w / 2, d / 2, h, 'cctv_black', .010, bake=V)] + [box(-w / 2 + .03, d / 2 - .001, .12 + i * .112, w / 2 - .03, d / 2 + .006, .12 + i * .112 + .098, 'cctv' if i % 5 else 'cctv_black', .002, bake=V) for i in range(16)]
    for i in range(16):
        if i % 5 == 0: continue
        z = .12 + i * .112
        for k in range(12): x = -w / 2 + .075 + k * .0425; P += [tube([(x, d / 2 + .006, z + .036), (x, d / 2 + .024, z + .036)], .0085, 6, 'steel_worn', bake=V)] + ([box(x - .003, d / 2 + .006, z + .076, x + .003, d / 2 + .009, z + .082, 'led_green' if (i * 7 + k * 5) % 11 else 'led', bake=V)] if k % 2 == 0 else [])
    return P


def spots(at):
    """What a click finds behind the face: boxes, and the word for each."""
    x, y, z = at; return [[round(float(v), 2) for v in (x + a, y + b, z + c, x + d, y + e, z + f)] + [w] for a, b, c, d, e, f, w in ((-.24, 2.10, .02, .24, 2.62, 1.0, 'chair'), (-.21, 2.18, .50, .21, 2.52, .606, 'tape'), (-.15, 2.12, .606, .15, 2.52, .92, 'jail_'), (-.33, .42, .04, .33, 1.04, 2.02, 'cable'), (-.5, -1.1, 2.02, .5, 1.2, 10.0, 'cable'), (2.30, 3.10, .2, 2.80, 4.20, 13.0, 'ladder'))]


# ---------------------------------------------------------------- put in the hall
def compose(at):
    """Every screen: what it is, where it stands, whether it is on, what it shows."""
    mats(); TMP.mkdir(parents=True, exist_ok=True); L = cells(); pose = [stand(q['p'], q['f'], q['neck'], at) for q in L]; pos = np.array([p[0] for p in pose]); lit = np.array([not q['off'] for q in L]); want = grade(np.array([q['c'] for q in L]), np.array([q['h'] for q in L])); return L, pose, pos, lit, dress(want[lit], pos[lit])
def far_kinds(sc):
    """One monitor for looking at from the lawn: a dark box with one coloured side."""
    mats(); w = C * .4825; X0, X1, Z0_, Z1 = -.425 * C, .425 * C, -.345 * C, .425 * C; y = C * .46; sc.kind('monfar', [box(-w, -C * .40, -w, w, y - .004, w, 'cctv_black', bake=V), flat(quad((X1, y, Z0_), (X0, y, Z0_), (X0, y, Z1), (X1, y, Z1), 'tubefar', bake=V))])
def afar(S, at):
    """The same head on the South Lawn's side of the fence (lib/wings.py): one box to a screen, in the colour it shows, and eight lamps for the light of them all."""
    rng = np.random.default_rng(64); at = np.array(at, float); L, pose, pos, lit, (_, _, _, _, _, col) = compose(at); c = np.zeros((len(L), 3)); c[lit] = col
    for q, (p, f, u), k in zip(L, pose, c): r = np.cross(f, u); y = .74 if q['w'] in 'lrd' else 1.0; S.put('monfar', mat4(np.stack([r, f * y, u], 1) * q['s'], p + (f * C * .10 if y < 1 else 0)), tuple(np.clip(k, 0, 1)))
    S.add(scaffold(at, rng, far=True)); F = np.array([p[1] for p in pose]); i = np.flatnonzero(lit & (F[:, 2] > -.6)); _, g = kmeans2(pos[i], 8, seed=2, minit='++')
    for k in range(8):
        j = i[g == k]
        if len(j): w = c[j] @ np.array([.2126, .7152, .0722]) + 1e-6; p = (pos[j] * w[:, None]).sum(0) / w.sum(); f = unit((F[j] * w[:, None]).sum(0)); S.lamp(tuple(p + f * (1.2 + max(float(((pos[j] - p) @ f).max()), 0))), tuple(c[j].sum(0) * C * C * CAN * THROW * .5), r=.6, range=60)
def build(sc, at, room, out, draft=False, power=1.0):
    """at: the ground under the joint of the neck. out: where the picture of the pieces goes. -> how many screens"""
    rng = np.random.default_rng(64); at = np.array(at, float); L, pose, pos, lit, (pick, gain, sheet, of, names, col) = compose(at); out.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(out / 'host.webp'), sheet, [cv2.IMWRITE_WEBP_QUALITY, 88]); cv2.imwrite(str(out / 'host_s.webp'), cv2.resize(sheet, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86])
    for k in range(3): sc.kind(f'mon{k}', monitor(0, 1, k), [monitor(1, 1, k), monitor(2, 1, k)], dist=(3.4, 12))
    sc.kind('monb', monitor(0, 2), [monitor(1, 2), monitor(2, 2)], dist=(4.5, 16)); rects, ends, shine = [], [], []; j = -1; tint = lambda i, t: ((i % 256 / 255) ** 2, (i // 256 / 255) ** 2, t)
    for i, (q, (p, f, u)) in enumerate(zip(L, pose)):
        r = np.cross(f, u); y = 1.0
        if q['w'] in 'lrd': y = .74; p = p + f * C * .10          # between two ways there is less room behind it
        if q['off']: rects.append([0, 0, 1, 0])
        else:
            j += 1; x = rng.random(); kind = 0 if q['h'] < .5 and x < .985 else 0; kind = 1 if x > .990 else 3 if x > .984 else 2 if x > .978 else 0; kind = 0 if q['w'] == 'F' and abs(q['p'][0]) < .045 and .69 < q['p'][1] < .78 else kind; rects.append([int(pick[j]), round(float(gain[j]) * power, 4), kind, 0]); shine.append((q, p, f, u, col[j] * power * (0 if kind == 1 else 1)))
        sc.put('monb' if q['s'] == 2 else f'mon{int(rng.choice(3, p=(.62, .26, .12)))}', mat4(np.stack([r, f * y, u], 1) @ rotm('z', rng.normal(0, .006)), p + rng.normal(0, .003, 3)), tint=tint(i, float(rng.uniform(.2, 1))), room=room, seed=float(rng.random())); ends.append(p - f * C * (.46 * y))
    n = len(L)
    for (x, y, z, a) in ((5.3, 1.9, .20, 2.6), (5.75, 2.2, .20, 2.9), (5.45, 2.05, .61, 2.4), (-4.9, 3.6, .20, -2.2), (-5.1, 4.1, .20, -2.6), (-2.4, 3.1, 4.57, 2.0), (-2.5, 3.6, 4.57, 2.5), (2.4, 2.6, 6.57, -2.0), (2.6, 2.9, 10.57, -2.3), (4.9, 2.6, .20, 3.4)):          # some that have not been put in yet
        rects.append([0, 0, 1, 0]); sc.put(f'mon{int(rng.integers(3))}', mat4(rotm('z', a), at + [x, y, z]), tint=tint(len(rects) - 1, .5), room=room, seed=float(rng.random()))
    # what the face throws on the chairs: a few dozen panes of light in front of it
    G = {}
    for q, p, f, u, c in shine: r = np.cross(f, u); G.setdefault((q['neck'], q['w'], int(math.floor((p @ r) / (C * 5))), int(math.floor((p @ u) / (C * 5)))), []).append((p, f, u, c, q['s'] ** 2))
    for g in G.values(): a = np.array([w for *_, w in g], float); p = sum(w * x for (x, *_), w in zip(g, a)) / a.sum(); f, u = g[0][1], g[0][2]; r = np.cross(f, u); c = sum(w * x[3] for x, w in zip(g, a)) / a.sum() * CAN; h = math.sqrt(a.sum()) * C / 2; m = max((x[0] - p) @ f for x in g); c = c * THROW; (c.max() > .004) and sc.panel(tuple(p + f * (m + C * .56)), tuple(u * h), tuple(-r * h) if np.dot(np.cross(u, -r), f) > 0 else tuple(r * h), tuple(c))
    sc.add(scaffold(at, rng) + ribs(L, at), room); root = at + [0, .95, 2.02]; crown = at + [0, -.75, 9.6]; sc.add(nerves(ends, root, crown, rng, .20 if draft else .42), room)
    sc.add([p.move(*(at + [0, .72, .02])) for p in rack()], room); sc.add([p.move(*(at + [.0, 2.35, .03])) for p in recorder()], room); sc.add([tube(hang(at + [.1, 2.18, .55], at + [.05, 1.02, .30], .24, 12), .0055, 5, 'rubber_cable', bake=V)], room)
    sc.add([box(at[0] + x0, at[1] + y0, -.01, at[0] + x0 + 1.2, at[1] + y0 + 2.4, .022, 'plywood', .003, bake=V) for x0, y0 in ((-1.85, -.4), (-.62, -.38), (.61, -.42), (-.60, 2.04), (.63, 2.0), (-.58, 4.5))], room)
    for x in (-1, 1):          # and what keeps it from falling: wires from the crown to blocks of concrete behind
        a = at + [x * 2.6, -1.0, 14.6]; b = at + [x * 8.6, 11.0, .62]; sc.add([tube(hang(a, b, .22, 14), .011, 5, 'steel_worn', caps=False, bake=V), box(b[0] - .6, b[1] - .4, 0, b[0] + .6, b[1] + .9, .62, 'concrete', .02, bake=V), tube([b + [0, .1, 0], b + [0, .1, .08], b + [0, -.02, .10]], .022, 6, 'steel_worn', bake=V)], room)
        a = at + [x * 4.4, -4.2, 12.4]; b = np.array([x * 20.6, 126.0, 13.1]); sc.add(tube(hang(a, b, .35, 14), .011, 5, 'steel_worn', caps=False, bake=V), room)
    bulbs = (([-2.2, 1.9, 5.9], 9.0), ([2.0, 2.6, 2.05], 5.5), ([.9, -.2, 11.4], 11.0)); [sc.lamp(tuple(at + p), (k, k * .65, k * .34), r=.05, range=16, glow=.0011) for p, k in bulbs]; sc.add([sphere(.045, 8, 6, 'bulb', bake=V).move(*(at + np.array(p) + [0, 0, .07])) for p, _ in bulbs] + [tube([at + np.array(p) + [0, 0, .1], at + np.array(p) + [0, 0, .34]], .006, 4, 'rubber_cable', bake=V) for p, _ in bulbs], room)
    pics = sc.extra.setdefault('pics', {}); pics['tubescreen'] = dict(src=['wing/host'], mode=9, cells=[32, 32], rects=rects); sc.extra['host'] = dict(n=[int(q[4:]) for q in names], of=of, at=[round(float(x), 3) for x in at], N=n); print(f'  host: {n} monitors, {int((~lit).sum())} of them the bar, {len(G)} panes of light'); return n
