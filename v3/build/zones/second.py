"""The Second Floor: one corridor, 1,008 doors, and behind each the same room, made ready."""
import sys, pathlib, pickle; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import stocklib
from lib.materials import M as mk
mk('domeglass', None, 1, (.95, .9, .8), .5, 0, emit=(1.5, 1.05, .62), trans=.3, flags=3)
DRAFT = '--draft' in sys.argv; P, HW, D, H, HR, WT = 3.4, 1.42, 4.35, 3.05, 2.85, .14; Z = 6.6; N = 504
sc = Scene('second', density=34 if DRAFT else 64, exposure=1.9); Y0 = HW + WT; Y1 = Y0 + D; sc.room('cell', (-P / 2, -Y1, 0), (P / 2, Y1, H), probe=(0, 0, 1.6)); sc.room('bedroom', (-P / 2, Y0, 0), (P / 2, Y1, HR), probe=(.2, 3.4, 1.4))
DX, DW, DH = -.82, .90, 2.16; C = []                       # C: (parts, room, tag)
def A(parts, tag, room='cell', **k):
    parts = parts if isinstance(parts, (list, tuple)) else [parts]; [C.append((p, room, tag)) for p in parts]; [setattr(p, 'bake', k['bake']) for p in parts if 'bake' in k]; return parts
# ---- half of the corridor
X = (DX - P / 2, DX + P / 2); A(flat(quad((X[0], 0, 0), (X[1], 0, 0), (X[1], HW, 0), (X[0], HW, 0), 'red_carpet')), 'c'); A(box(X[0], HW - .30, 0, X[1], HW - .20, .004, 'gold_border', skip='xXz', bake='vtx'), 'c'); A(flat(quad((X[0], HW, H), (X[1], HW, H), (X[1], 0, H), (X[0], 0, H), 'ceiling')), 'c')
a, b = (X[1], HW), (X[0], HW); s = X[1] - DX; hole = [(s - DW / 2, s + DW / 2, 0, DH)]
A(wall(a, b, 0, H, hole, [(.92, 'trim'), (H, 'cream_silk')], depth=WT), 'c')
for pr, z, m, gaps in ((base(.20), 0, 'trim', 1), (chair(1.2), .90, 'trim', 1), (small_crown(1.1), H - .176, 'trim', 0)):
    L = [(0, s - DW / 2 - .13), (s + DW / 2 + .13, P)] if gaps else [(0, P)]; [A(along(pr, [(X[1] - u, HW), (X[1] - v, HW)], False, z, m, caps=bool(gaps)), 'c') for u, v in L]
A(place(surround(DW, DH, .13, .035, hood=False), a, b, s), 'c')
for x, w in ((.72, 1.55),): A(place(panel(w, .52, 'trim', .012, .035), a, b, X[1] - x, .53), 'c')
# a name on every door, blacked out
npx = DX + DW / 2 + .36; A(place([box(-.15, 0, -.042, .15, .012, .042, 'brass', .004, bake='vtx'), box(-.132, .012, -.026, .132, .0145, .026, 'void', bake='vtx')], a, b, X[1] - npx, 1.56), 'c')
dome = lathe([(0, H - .125), (.06, H - .118), (.105, H - .09), (.125, H - .045), (.125, H - .03)], 24, 'domeglass', bake='vtx', a0=0, a1=math.pi, angle=70); A(dome, 'c'); A(lathe([(.125, H - .034), (.145, H - .03), (.15, H - .012), (.15, H)], 24, 'brass', bake='vtx', a0=0, a1=math.pi), 'c')
A(sliced(box(DX - DW / 2 - .02, HW - .012, 0, DX + DW / 2 + .02, Y0 + .012, .009, 'walnut', .004), .12), 'c', bake='vtx')          # a saddle under each door
# ---- the room
X = (-P / 2, P / 2); o = rect(X[0] + WT / 2, Y0, X[1] - WT / 2, Y1); W_ = P - WT; sD = DX - o[0][0]; A(shell(o, HR, holes={0: [(sD - DW / 2, sD + DW / 2, 0, DH)]}, floor='carpet_beige', wallm='pink_wall', cornice=small_crown(.9), dentils=False, baseh=.13, depth=0), 'r', 'bedroom'); A(place(surround(DW, DH, .11, .03, hood=False), o[0], o[1], sD), 'r', 'bedroom')
leaf = door(DW - .03, DH - .02, 'trim', gold=False, t=.042); [setattr(p, 'bake', 'lm') for p in leaf if p.mat == 'trim']; [p.rot('z', math.radians(97)).move(DX - DW / 2 + .02, Y0 + .02, 0) for p in leaf]; A(leaf, 'r', 'bedroom')
def soft(w, d, h, mat, r=.03, n=10, puff=.015, seed=0):
    """An upholstered or folded block with soft sides."""
    b = box(-w / 2, -d / 2, 0, w / 2, d / 2, h, mat, r); q = sliced(b, max(w, d) / n); rng = np.random.default_rng(seed); u, v = q.V[:, 0] / (w / 2), q.V[:, 1] / (d / 2); t = q.V[:, 2] / h; q.V[:, 2] += puff * t * (1 - u ** 4) * (1 - v ** 4); q.V[:, :2] *= 1 + (.012 * np.sin(q.V[:, 2] / h * math.pi))[:, None]; q.V += rng.normal(0, .0008, q.V.shape); q.bake = 'vtx'; return smooth(q, 60)
mk('vinyl_sky', 'leather', .5, (.60, .735, .80), .46, nrm=.45, coat=.35); mk('beech', 'oak', 1.5, (.88, .66, .44), .5, nrm=.35, coat=.4)          # as in photograph EFTA00001949: pale blue, on a frame of beech
# the table: long side to the wall opposite the door, head away from you
tx, ty, tl, tw, th = .62, Y0 + 2.42, 1.90, .74, .74
A(soft(tw, tl, .075, 'vinyl_sky', .028, 12, .003).move(tx, ty, th - .075), 'n', 'bedroom'); A(box(tx - tw / 2 + .03, ty - tl / 2 + .04, th - .135, tx + tw / 2 - .03, ty + tl / 2 - .04, th - .075, 'beech', .006, bake='vtx'), 'n', 'bedroom')
for sx in (-1, 1):
    for sy in (-1, 1): A(tube([(tx + sx * (tw / 2 - .07), ty + sy * (tl / 2 - .16), th - .11), (tx + sx * (tw / 2 - .03), ty + sy * (tl / 2 - .07), 0)], .021, 8, 'beech', bake='vtx'), 'n', 'bedroom')
    A(tube([(tx + sx * (tw / 2 - .035), ty - tl / 2 + .09, .22), (tx + sx * (tw / 2 - .035), ty + tl / 2 - .09, .22)], .013, 6, 'beech', bake='vtx'), 'n', 'bedroom')
t_ = np.linspace(.25 * math.pi, 2.75 * math.pi - math.pi * .0, 26); ring = np.c_[tx + .115 * np.cos(np.linspace(-.35, math.pi + .35, 22)), ty + tl / 2 + .15 + .135 * np.sin(np.linspace(-.35, math.pi + .35, 22)), np.full(22, th - .02)]; A(tube(ring, .048, 12, 'vinyl_sky', bake='vtx'), 'n', 'bedroom')
def bedsheet():
    nx, ny = 46, 60; u, v = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, ny + 1)); w2, l2, dr = tw / 2 + .012, tl / 2 - .03, .27; X_ = u * (w2 + dr); Y_ = ty + v * l2 - .0; over = np.maximum(0, np.abs(X_) - w2); z = th + .013 - np.where(over > 0, np.minimum(over, dr), 0) * .995; x = np.clip(X_, -w2, w2) + np.sign(X_) * np.where(over > 0, .012 + .016 * (over / dr) * np.sin(Y_ * 21 + np.sign(X_)) + .008 * over / dr * np.sin(Y_ * 47), 0); z += .003 * np.sin(Y_ * 9 + 1) * np.cos(X_ * 14) * (over == 0); f = grid(lambda a_, b_: ((tx + x).ravel(), Y_.ravel(), z.ravel()), nx, ny, 'sheet', uv=False, bake='vtx'); f.UV = None; return smooth(f, 70)
A(bedsheet(), 'n', 'bedroom')
from lib import office
for i in range(3):
    for p in office.towel(0, i + 4): p.V = p.V * [.90, .93, .84]; p.N = None; p.rot('z', math.pi + .02 * (i - 1)).move(tx - .02 + i * .004, ty - tl / 2 + .27, th + .012 + i * .0437); p.bake = 'vtx'; A(smooth(p, 50), 'n', 'bedroom')
rt = office.rolled(.060, .40); [p.rot('z', .02).move(tx, ty + .52, th + .072) for p in rt]; [setattr(p, 'bake', 'vtx') for p in rt]; A(rt, 'n', 'bedroom')
# beside it: tissues, a clock, a lamp, oil
nx_, ny_ = 1.36, Y1 - .42; A([soft(.46, .40, .03, 'walnut', .006, 4, 0).move(nx_, ny_, .56), box(nx_ - .19, ny_ - .17, .28, nx_ + .19, ny_ + .17, .31, 'walnut', .004, bake='vtx')], 'n', 'bedroom'); [A(tube([(nx_ + sx * .19, ny_ + sy * .165, 0), (nx_ + sx * .19, ny_ + sy * .165, .565)], .016, 7, 'walnut', bake='vtx'), 'n', 'bedroom') for sx in (-1, 1) for sy in (-1, 1)]
lz = .59; lamp = [lathe([(0, 0), (.075, 0), (.078, .012), (.05, .022), (.022, .05), (.055, .13), (.066, .18), (.045, .24), (.014, .28), (.012, .34), (0, .34)], 20, 'porcelain', bake='vtx', angle=50), lathe([(.165, .30), (.105, .50)], 26, 'shade', bake='vtx'), lathe([(.103, .50), (.163, .30)], 26, 'shade', bake='vtx')]; [p.move(nx_ + .06, ny_ + .05, lz) for p in lamp]; A(lamp, 'n', 'bedroom')
from lib import hidden          # both turned to the table
tb = hidden.tissues(0, -1); [p.rot('z', -.40).move(nx_ - .095, ny_ - .06, lz) for p in tb]; [setattr(p, 'bake', 'vtx') for p in tb]; A(tb, 'n', 'bedroom')
ck = hidden.clock(0) + [box(-.05, -.02, -.156, .05, .05, -.140, 'chrome', .004)]
for p in ck: p.V = p.V * .345; p.rot('x', .10).rot('z', math.pi - .50).move(nx_ + .115, ny_ - .150, lz + .053); p.bake = 'vtx'
A(ck, 'n', 'bedroom')
[A(lathe([(0, 0), (r, 0), (r, h * .68), (r * .4, h * .8), (r * .4, h), (0, h)], 14, m, bake='vtx').move(nx_ - .17 + dx, ny_ + .11, lz), 'n', 'bedroom') for r, h, dx, m in ((.024, .15, 0, 'oil'), (.02, .12, .055, 'plastic_white'))]
# the chair, facing the door
CX, CY = -1.02, Y0 + 2.35
def side_chair():
    q = []; q += [tube([(s_ * .19, .19, 0), (s_ * .185, .19, .44)], .016, 8, 'walnut', bake='vtx') for s_ in (-1, 1)]; q += [tube([(s_ * .18, -.20, 0), (s_ * .185, -.19, .44), (s_ * .18, -.225, .70), (s_ * .165, -.275, .93)], .016, 8, 'walnut', bake='vtx') for s_ in (-1, 1)]; q.append(box(-.205, -.205, .405, .205, .21, .445, 'walnut', .008, bake='vtx')); q.append(soft(.40, .40, .05, 'pink_wall', .02, 8, .014).move(0, .005, .443)); q[-1].mat = 'drape_pink'
    for z, y in ((.90, -.268), (.74, -.236), (.60, -.213)): q.append(box(-.17, y - .009, z - .028, .17, y + .009, z + .028, 'walnut', .005, bake='vtx'))
    return q
ch = side_chair(); [p.rot('z', math.pi + .16).move(CX, CY, 0) for p in ch]; A(ch, 'n', 'bedroom')
A(place([q for q in picture(.62, .80, 'gold', .07)], o[1], o[2], 2.45, 1.62, .008), 'n', 'bedroom')
for sg, w0 in ((0, 1.62), (1, 1.62)): d = curtain(w0, 2.55, .13, 12, 'drape_pink', seed=sg + 3); d.move(X[0] + .07 + sg * 1.63, Y1 - .19, .02); A(d, 'r', 'bedroom')
A(tube([(X[0] + .08, Y1 - .11, 2.60), (X[1] - .08, Y1 - .11, 2.60)], .014, 8, 'brass', bake='vtx'), 'r', 'bedroom')
# far away: only this much
X = (DX - P / 2, DX + P / 2); fv = [flat(quad((X[1], HW, .92), (X[0], HW, .92), (X[0], HW, H), (X[1], HW, H), 'cream_silk')), flat(quad((X[1], HW, 0), (X[0], HW, 0), (X[0], HW, .92), (X[1], HW, .92), 'trim')), flat(quad((X[0], 0, 0), (X[1], 0, 0), (X[1], HW, 0), (X[0], HW, 0), 'red_carpet')), flat(quad((X[0], HW, H), (X[1], HW, H), (X[1], 0, H), (X[0], 0, H), 'ceiling')), flat(quad((DX + DW / 2, HW - .012, 0), (DX - DW / 2, HW - .012, 0), (DX - DW / 2, HW - .012, DH), (DX + DW / 2, HW - .012, DH), 'glowdoor'))]
from lib.materials import M as mk
mk('glowdoor', None, 1, (.86, .60, .50), 1, 0, emit=(.10, .058, .036), flags=4)
for p in fv: p.farv = 1
X = (-P / 2, P / 2)
# ---- into the scene: this cell drawn, its neighbours only there to throw their light and shade
tagd = {}
for p, r, t in C:
    if p.N is None: smooth(p)
    sc.add(p, r, tag=t, scale=1.7 if any(p is q for q in leaf) else 1.0)
ghost = [p.copy() for p, r, t in C]; [setattr(q, 'N', p.N.copy()) for q, (p, _, _) in zip(ghost, C)]
off = [(k, sg) for k in range(-2, 3) for sg in (1, -1) if not (k == 0 and sg == 1)]; Ms = [mat4(rotm('z', 0 if sg > 0 else math.pi), (k * P, 0, 0)) for k, sg in off]; sc.ghosts['cell'] = (ghost, Ms)
for k, sg in [(0, 1)] + off: q = np.array([(nx_ + .06) * sg + k * P, (ny_ + .05) * sg, lz + .40]); sc.lamp(q, (4.4, 3.0, 1.7), r=.055, range=12)
[sc.lamp((k * P, 0, H - .15), (1.05, .74, .44), r=.09, range=16) for k in range(-3, 4)]; [sc.lamp((-.25 * sg + k * P, (Y0 + 1.5) * sg, HR - .12), (.62, .44, .30), r=.16, range=9) for k, sg in [(0, 1)] + off]
far = [p.copy() for p in fv]; [setattr(p, 'bake', 'vtx') for p in far]
for p in far: q = sliced(p, .34); q.mat = p.mat; q.bake = 'vtx'; q = smooth(q, 10); q.V[:, 1] -= .0006 * np.sign(q.V[:, 1] - .01) * 0; sc.add(q, 'cell', tag='v')
# ---- what each of them left on the chair
pk = WORK / 'zones/personal.pkl'; J = dict(n=N, pitch=P, z=Z, hw=HW)
sc.extra.update(repeat=J, stair=1); sc.glow((nx_ + .06, ny_ + .05, lz + .4), (1, .7, .4), .0); sc.walkbox(-P / 2 - 1, -1, P / 2 + 1, HW - .02); sc.walkbox(DX - DW / 2 + .02, HW - .3, DX + DW / 2 - .02, Y0 + .4); sc.walkbox(X[0] + WT / 2, Y0 + .02, X[1] - WT / 2, Y1 - .22); sc.blockbox(tx - tw / 2, ty - tl / 2, tx + tw / 2, ty + tl / 2 + .3); sc.blockbox(nx_ - .25, ny_ - .22, 2, Y1); sc.blockbox(CX - .22, CY - .24, CX + .22, CY + .3)
sc.solid = sc.solid | {'glowdoor'}; sc.free = [(DX - DW / 2 + .04, HW - .25, DX + DW / 2 - .04, HW + .95)]; _nav = sc.nav; sc.nav = lambda: _nav(cell=.05, body=.17)
if pk.exists() and '--bare' not in sys.argv: exec(open(pathlib.Path(__file__).with_name('second_things.py')).read())
from lib import seam, materials as mt_; [mt_.MATS[k].update(tile=t) for k, t in dict(ceiling=P / 2, cream_silk=P / 3, trim=P / 3, red_carpet=P / 4).items()]          # patterns that come round again with the doors
sc.retouch_v = lambda: seam.close_vtx(sc, 'c', DX - P / 2, DX + P / 2); sc.retouch = lambda E, D: seam.close(sc, E, D, 'c', DX - P / 2, DX + P / 2)
sc.spawn = [0, 0, Z, -math.pi / 2]; sc.finish(spp=48 if DRAFT else 256, vspp=128 if DRAFT else 640, ispp=144 if DRAFT else 400)
