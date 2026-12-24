"""What is behind each window of the house, on one sheet: fourteen rooms, each seen to the left, ahead and to the right from just inside the glass (work/wincap.js takes them); and a shadow for the curtains."""
import sys, math, pickle, pathlib, numpy as np, cv2
W = pathlib.Path('/home/claude/work'); T = pathlib.Path(__file__).resolve().parents[1] / 'tex'; F, H, P = 192, 384, 16; CW, CH = 3 * F + 2 * P, H + 2 * P
GAIN = [3.4] * 4 + [2.4, 2.4, 2.4, 2.2, 1.6, 1.6, 1.2, 2.6, 2.6, 2.4]          # brighter than they are inside: the eye is used to the dark
A = np.zeros((4 * CH, 4 * CW, 3), np.float32)
for n in range(14):
    L = []
    for f in range(3):
        a = np.fromfile(W / f'win/{n}_{f}.f16', '<f2').astype(np.float32); s = int(math.sqrt(len(a) / 4)); a = a.reshape(s, s, 4)[::-1, :, :3]; a = a / np.maximum(1 - a.max(2, keepdims=True), .012); L.append(cv2.resize(a[:, s // 4:s - s // 4], (F, H), interpolation=cv2.INTER_AREA))
    c = np.concatenate(L, 1) * GAIN[n]; c = cv2.copyMakeBorder(c, P, P, P, P, cv2.BORDER_REPLICATE); y, x = divmod(n, 4); A[y * CH:y * CH + CH, x * CW:x * CW + CW] = c; print(n, 'mean', c.mean((0, 1)).round(3), 'p99', np.percentile(c, 99).round(2))
B = np.clip((np.maximum(A, 0) / 4) ** (1 / 2.6) * 255, 0, 255).astype(np.uint8); cv2.imwrite(str(T / 'windows.webp'), B[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 84]); cv2.imwrite(str(T / 'windows_s.webp'), cv2.resize(B, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80]); print(B.shape)
# the shadow: one of the figures, standing, from the front, its edges soft
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.argv = ['x', 'none']; import people as K
bod = pickle.load(open(W / 'zones/bodies.pkl', 'rb')); C = pickle.load(open(W / 'zones/clips.pkl', 'rb')); b = next(b for b in bod if b.get('name') == 'm_suit') if 'name' in bod[0] else bod[0]; g, p, v = C['stand0']; q = b['lods'][0]; hipk = (b['J'][0][1] - b['floor']) / K.Ref(bod).hip; f = len(g) // 3; Q = p[f:f + 1].copy(); Q[:, 1] *= hipk; X = K.fk(g[f:f + 1], Q, b['J'])[0]; V = np.zeros_like(q.V)
for j in range(4): bi = q.idx[:, j]; V += (q.w[:, j:j + 1] / 255.) * (np.einsum('nij,nj->ni', g[f][bi], q.V - b['J'][bi]) + X[bi])
S = np.zeros((1024, 512), np.uint8); yaw = .35; x = V[:, 0] * math.cos(yaw) + V[:, 2] * math.sin(yaw); D = np.round(np.c_[256 + (x - x.mean()) * 480, 1000 - (V[:, 1] - V[:, 1].min()) * 480] * 16).astype(np.int32)
for t in q.F: cv2.fillConvexPoly(S, D[t], 255, cv2.LINE_AA, 4)
S = cv2.GaussianBlur(S, (0, 0), 15); cv2.imwrite(str(T / 'shadow.webp'), cv2.resize(S, (128, 256), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90]); print('figure', V[:, 1].max() - V[:, 1].min()); cv2.imwrite(str(W / 'shots/fd/shadow.jpg'), S)
# the West Wing's windows one can walk up to: six more, finer (wincap.js 14,15,16,17,18,19 fine)
F, H, P = 448, 504, 16; CW, CH = 3 * F + 2 * P, H + 2 * P; GAIN = [4.4, 4.4, .45, .65, .52, 2.4]; A = np.zeros((3 * CH, 2 * CW, 3), np.float32)
for n in range(6):
    L = []
    for f in range(3): a = np.fromfile(W / f'win/{n + 14}_{f}.f16', '<f2').astype(np.float32); s = int(math.sqrt(len(a) / 4)); a = a.reshape(s, s, 4)[::-1, :, :3]; a = a / np.maximum(1 - a.max(2, keepdims=True), .012); k = s / 2.5; c0 = s / 2; L.append(cv2.resize(a[int(round(c0 - k)):, int(round(c0 - k)):int(round(c0 + k))], (F, H), interpolation=cv2.INTER_AREA))
    c = cv2.copyMakeBorder(np.concatenate(L, 1) * GAIN[n], P, P, P, P, cv2.BORDER_REPLICATE); y, x = divmod(n, 2); A[y * CH:y * CH + CH, x * CW:x * CW + CW] = c; print(n + 14, 'mean', c.mean((0, 1)).round(3), 'p99', np.percentile(c, 99).round(2))
B = np.clip((np.maximum(A, 0) / 4) ** (1 / 2.6) * 255, 0, 255).astype(np.uint8); cv2.imwrite(str(T / 'rooms.webp'), B[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 82]); cv2.imwrite(str(T / 'rooms_s.webp'), cv2.resize(B, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 78]); print(B.shape, [(T / f).stat().st_size // 1000 for f in ('rooms.webp', 'rooms_s.webp')], 'kB')
