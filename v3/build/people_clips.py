"""Motions made here and not recorded: climbing stairs, holding a camera to the eye, painting a wall. Adds them to the recorded ones and writes the people out again.
python people_clips.py        (Blender's Python is not needed)"""
import sys; sys.argv = [sys.argv[0], 'none']
import math, pickle, numpy as np
import people as K
from people import BI, FPS, fk, minrot, rx, ry, rz, unit, reach, turnhead, smoothstep, orth
RUN, RISE = .3255, .1470588          # one step of the Grand Staircase (lib/stairs.py)

def leg(G, P, ref, side, ankle, pitch, toe):
    """Bend a leg so that its ankle is at ankle (t,3), the knee forward; pitch turns the foot, its toes stay on the floor by toe."""
    s = 'Left' if side > 0 else 'Right'; a, b, c, t, hj = (BI[s + x] for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase')) if False else (BI[s + 'UpLeg'], BI[s + 'Leg'], BI[s + 'Foot'], BI[s + 'ToeBase'], BI[s[0] + 'HipJoint'])
    X = fk(G, P, ref.J); A = X[:, a]; L1 = np.linalg.norm(ref.J[b] - ref.J[a]); L2 = np.linalg.norm(ref.J[c] - ref.J[b]); d = ankle - A; D = np.linalg.norm(d, axis=1, keepdims=True); over = D[:, 0] / (L1 + L2); D2 = np.clip(D, .2, (L1 + L2) * .997); u = d / D; pole = np.broadcast_to(np.array([.10 * side, .15, 1.0]), u.shape); v = unit(pole - u * (pole * u).sum(1, keepdims=True))
    ca = np.clip((L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * L1 * D2), -1, 1); kn = A + (u * ca + v * np.sqrt(1 - ca ** 2)) * L1; an = A + u * D2
    G[:, a] = minrot(ref.J[b] - ref.J[a], kn - A); G[:, b] = minrot(ref.J[c] - ref.J[b], an - kn); G[:, c] = rx(pitch); G[:, t] = rx(toe); return G, over

def resample(g, p, n, shift=0.0):
    m = len(g); x = (np.arange(n) / n + shift) % 1 * m; i = np.floor(x).astype(int); f = (x - i)[:, None]; j = (i + 1) % m; return orth(g[i] * (1 - f[..., None, None]) + g[j] * f[..., None, None]), p[i] * (1 - f) + p[j] * f

def landing(g, p, ref):
    """When in a walk the left foot comes down: the moment it is farthest forward."""
    X = fk(g, p, ref.J); z = X[:, BI['LeftFoot'], 2] - X[:, BI['RightFoot'], 2]; f = np.fft.rfft(z); return float((-np.angle(f[1]) / math.tau) % 1)          # by the first harmonic, so that it does not hang on one frame

def climb(C, ref, n=20, ahead=.235, stance=.62, back=.052):
    """Two steps a turn. The figure's own origin goes up the line through the middles of the treads; a foot that stands goes back and down along it."""
    g0, p0, _ = C['walk3']; g, p = resample(g0, p0, n, landing(g0, p0, ref)); ph = np.arange(n) / n; sl = RISE / RUN; ay = ref.J[BI['LeftFoot']][1] - ref.floor; hip = ref.hip
    lean = {'LowerBack': .10, 'Spine': .15, 'Spine1': .17, 'LeftShoulder': .17, 'RightShoulder': .17, 'LeftArm': .10, 'RightArm': .10, 'LeftForeArm': .05, 'RightForeArm': .05, 'LeftHand': .05, 'RightHand': .05, 'Neck': .13, 'Neck1': .10, 'Head': .10}
    for b, a in lean.items(): g[:, BI[b]] = rx(np.full(n, a)) @ g[:, BI[b]]
    g[:, 0] = rx(np.full(n, .05)) @ g[:, 0]
    for b in ('LHipJoint', 'RHipJoint'): g[:, BI[b]] = g[:, 0]
    p = p - [p[:, 0].mean(), 0, 0]; P = np.c_[p[:, 0] * .8, hip - .040 + .016 * np.cos((ph - .36) * 2 * math.tau), .035 + .012 * np.sin((ph - .1) * 2 * math.tau)]
    ball = np.array([0, -(ay - .022), .115])          # from the ankle to the ball of the foot, flat
    worst = 0
    for side, o in ((1, 0.0), (-1, .5)):
        u = (ph - o) % 1; x = ref.J[BI['LeftFoot' if side > 0 else 'RightFoot']][0] * .9; zs = ahead - 2 * RUN * u; on = u < stance; up = np.clip((u - .40) / (stance - .40), 0, 1); up = up * up * (3 - 2 * up); w = np.clip((u - stance) / (1 - stance), 0, 1)
        # standing: flat, then the heel comes up about the ball
        pit = .62 * up * on + (~on) * (.62 * (1 - smoothstep(w / .55)) - .10 * np.sin(np.clip((w - .55) / .45, 0, 1) * math.pi)); rot = lambda a, v: np.stack([np.full(len(a), v[0]), v[1] * np.cos(a) - v[2] * np.sin(a), v[1] * np.sin(a) + v[2] * np.cos(a)], 1)
        stand = np.c_[np.full(n, x), ay + sl * zs, zs - back] + ball - rot(pit, ball)          # the ankle a little behind the middle of the tread, so that the toes stay clear of the next
        ze = ahead - 2 * RUN * stance; end = np.array([x, ay + sl * ze, ze - back]) + ball - rot(np.array([.62]), ball)[0]; to = np.array([x, ay + sl * ahead, ahead - back]); e = smoothstep(np.clip((w - .06) / .94, 0, 1)) ** 1.25; ey = 1 - (1 - np.clip(w / .62, 0, 1)) ** 2.6
        swing = np.c_[np.full(n, x) + side * .02 * np.sin(w * math.pi), end[1] + (to[1] - end[1]) * ey + .075 * np.sin(np.clip(w, 0, 1) * math.pi), end[2] + (to[2] - end[2]) * e]
        A = np.where(on[:, None], stand, swing); g, over = leg(g, P, ref, side, A, pit, np.where(on, 0, pit * .5)); worst = max(worst, float(over.max()))
        # does a sole go through a step? the treads as the figure sees them, foot by foot
        for i in range(n):
            s = 2 * RUN * ph[i]; heel, tip = -.055, .150 if not on[i] or pit[i] < .02 else .115
            for off in np.linspace(heel, tip, 7):
                q = rot(np.array([pit[i]]), np.array([0, -ay, off]))[0]; Z = A[i, 2] + q[2]; Y = A[i, 1] + q[1]; k = math.floor((Z + s - ahead) / RUN + .5); tread = sl * 0 + RISE * k + sl * ahead - sl * s          # the tread under it: its middle at ahead + k RUN when s = 0
                if Y < tread - .012: print(f"  climb: {'left' if side > 0 else 'right'} foot {tread - Y:.3f} under tread at phase {ph[i]:.2f}, u {u[i]:.2f}, {off:.2f}")
    print('  climb: the longest reach of a leg is', round(worst, 3), 'of its length'); return g, P, 2 * RUN * FPS / n

def shoot(C, ref):
    """A camera held to the eye."""
    g, p, _ = C['stand0']; g = g.copy(); n = len(g); t = np.arange(n) / FPS; g = turnhead(g, 0 * t, .05 + .012 * np.sin(t * math.tau / (n / FPS))); hd = fk(g, p, ref.J)[:, BI['Head']]; at = lambda v: hd + np.einsum('tij,j->ti', g[:, BI['Head']], np.array(v)); g = reach(g, p, ref, -1, at([-.098, .018, .125]), (.75, -1, .1), (.30, .55, .9)); return reach(g, p, ref, 1, at([.045, -.055, .17]), (.45, -1, .25), (-.35, .75, .55)), p, 0.0

def paint(C, ref):
    """A wide brush drawn slowly up and down the wall in front."""
    g, p, _ = C['stand0']; g = g.copy(); n = len(g); u = np.arange(n) / n; y = 1.13 + .17 * np.cos(u * math.tau * 2); x = -.10 - .05 * np.cos(u * math.tau); g = turnhead(g, -.10 + 0 * u, .24 - .10 * np.cos(u * math.tau * 2)); return reach(g, p, ref, -1, np.c_[x, y, np.full(n, .47)] + (p - p.mean(0)), (.8, -1, -.35), (-.05, .30, 1)), p, 0.0

def ask(ref, side=-1, n=6 * FPS):
    """In a chair, one hand up, the other on the knee."""
    t = np.arange(n) / n * math.tau; g, p = K.seated(ref, n, lean=.04, neck=.0, seat=.46, turn=.05 * np.sin(t + side)); g = turnhead(g, 0 * t, -.05 + .02 * np.sin(2 * t)); g = reach(g, p, ref, -side, np.tile([-side * .13, .66, .33], (n, 1)), (.5, -1, -.5), (-.15, -.3, 1)); top = fk(g, p, ref.J)[:, BI['Head']]
    up = np.c_[side * (.235 + .012 * np.sin(2 * t)), top[:, 1] + .30 + .016 * np.sin(3 * t + side), top[:, 2] + .035 + .012 * np.sin(2 * t + 1)]; return reach(g, p, ref, side, up, (1.0, .10, .25), (.05, 1.0, .06)), p, 0.0

def unlock(C, ref):
    """Trying keys in a padlock."""
    g, p, _ = C['stand0']; g = g.copy(); n = len(g); t = np.arange(n) / n * math.tau; j = .012 * np.sin(9 * t) * (np.sin(2 * t) > -.2); g = turnhead(g, -.05 + .03 * np.sin(t), .46 + .03 * np.sin(2 * t)); o = p - p.mean(0); g = reach(g, p, ref, -1, np.c_[-.045 + j, 1.06 + .006 * np.sin(5 * t), np.full(n, .37)] + o, (.8, -1, -.35), (-.30, .15, 1)); return reach(g, p, ref, 1, np.c_[np.full(n, .055), np.full(n, 1.085), np.full(n, .39)] + o, (.8, -1, -.35), (-.45, .10, 1)), p, 0.0

if __name__ == '__main__':
    W = K.WORK / 'zones'; B = pickle.load(open(W / 'bodies_fine.pkl', 'rb')); C = pickle.load(open(W / 'clips.pkl', 'rb')); ref = K.Ref(B)
    C['climb'] = climb(C, ref); C['shoot'] = shoot(C, ref); C['paint'] = paint(C, ref); C['ask'] = ask(ref, -1); C['ask2'] = ask(ref, 1); C['unlock'] = unlock(C, ref); pickle.dump(C, open(W / 'clips.pkl', 'wb')); K.LAND = {k: round(landing(*C[k][:2], ref), 4) for k in ('walk1', 'walk2', 'walk3', 'walk4', 'climb')}; K.LAND['climb'] = 0.0; print(K.LAND); K.write(B, C)
