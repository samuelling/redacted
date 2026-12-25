"""The Ground Floor: the vaulted hall and its 647 photographs, the messages, the laundry, the room with the scenic paper."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import office, dental, cast
import json as _j; from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(647); sc = Scene('ground', density=13 if DRAFT else 25, exposure=1.6); Z = -4.9; GW = WORK / 'ground'; PH = _j.load(open(GW / 'photos.json'))
XE, B_, HC, ZS, BAY, N = 22.5, 2.25, 3.55, 2.02, 5.0, 9; R_ = HC - ZS; PR = .28; AH = BAY / 2 - PR
sc.room('hall', (-XE, -B_, 0), (XE, B_, HC), probe=(-2.5, 0, 1.6)); sc.room('messages', (-16, 3.2, 0), (-4, 12.2, 3.6), probe=(-10, 6.0, 1.7), exposure=1.15); sc.room('laundry', (2, 3.2, 0), (18, 19.6, 6.4), probe=(10, 9.4, 2.0), exposure=1.1); sc.room('oval', (-4.75, -15.95, 0), (4.75, -3.45, 4.1), probe=(0, -9.7, 1.6))
bays = [-XE + BAY * (i + .5) for i in range(N)]
# ------------------------------------------------------------------ the hall
def wallpoly(ring, y, side, mat, holes=(), **k):
    """An upright sheet in the plane y, seen from the hall."""
    p = polygon([np.asarray(r, float) for r in (ring, *holes)], 0, mat, **k); p.V = np.c_[p.V[:, 0], np.full(len(p.V), y), p.V[:, 1]]; p.N = None; p = flat(p); return p if p.N[0][1] * side < 0 else flat(p.flip())
DOORS = {(-1, 4): (1.5, 2.62), (1, 0): (1.25, 2.42), (1, 2): (1.6, 2.55), (1, 6): (1.6, 2.55)}
panels = []
for i, cx in enumerate(bays):
    for s in (-1, 1):                                              # the vault, four webs to a bay
        f = lambda u, v, s=s, cx=cx: (cx + AH * (1 - v) * (2 * u - 1) * -s, s * B_ * (1 - v), ZS + R_ * np.sqrt(np.maximum(0, 1 - ((1 - v) * (2 * u - 1)) ** 2))); g = grid(f, 18, 9, 'plaster_white', uv=False); g.UV = None; sc.add(smooth(facing(weld(g, 1e-5), (0, 0, -1)), 50), 'hall')
        f = lambda u, v, s=s, cx=cx: (cx + s * AH * (1 - v), B_ * (1 - v) * (2 * u - 1) * s, ZS + R_ * np.sqrt(np.maximum(0, 1 - ((1 - v) * (2 * u - 1)) ** 2))); g = grid(f, 18, 9, 'plaster_white', uv=False); g.UV = None; sc.add(smooth(facing(weld(g, 1e-5), (0, 0, -1)), 50), 'hall')
        t = np.linspace(-1, 1, 33); top = [(cx - q * AH, ZS + R_ * math.sqrt(max(0, 1 - q * q))) for q in t]; ring = [(cx - AH, 0), *([(cx - DOORS[s, i][0] / 2, 0), (cx - DOORS[s, i][0] / 2, DOORS[s, i][1]), (cx + DOORS[s, i][0] / 2, DOORS[s, i][1]), (cx + DOORS[s, i][0] / 2, 0)] if (s, i) in DOORS else []), (cx + AH, 0), *top]; sc.add(wallpoly(ring, s * B_, s, 'plaster'), 'hall'); panels.append((s, i, cx))
        if (s, i) in DOORS: w, h = DOORS[s, i]; a, b = ((cx + 9, B_), (cx - 9, B_)) if s > 0 else ((cx - 9, -B_), (cx + 9, -B_)); sc.add(place(surround(w, h, .16, .05), a, b, 9), 'hall')
        for x0, x1 in ([(cx - AH, cx + AH)] if (s, i) not in DOORS else [(cx - AH, cx - DOORS[s, i][0] / 2 - .16), (cx + DOORS[s, i][0] / 2 + .16, cx + AH)]): sc.add(place(box(0, 0, 0, x1 - x0, .03, .16, 'marble_black', .006, bake='vtx'), (x0 if s < 0 else x1, s * B_), (x1 if s < 0 else x0, s * B_), 0), 'hall')
for i in range(N + 1):                                             # ribs on piers
    x = -XE + BAY * i; x0, x1 = max(-XE, x - PR), min(XE, x + PR); k = .10; t = np.linspace(-1, 1, 41); outer = [(-q * B_, ZS + R_ * math.sqrt(max(0, 1 - q * q))) for q in t]; Bi, Ri = B_ - k, R_ - k; inner = [(-q * Bi, ZS + Ri * math.sqrt(max(0, 1 - q * q))) for q in t]
    f = lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * v, np.interp(u, np.linspace(0, 1, 41), [p[0] for p in inner]), np.interp(u, np.linspace(0, 1, 41), [p[1] for p in inner])); g = grid(f, 40, 1, 'trim', uv=False); g.UV = None; g = smooth(g, 50); g = g if g.N[:, 2].mean() < 0 else smooth(g.flip(), 50); sc.add(g, 'hall', bake='vtx')
    for xx, d in ((x0, -1), (x1, 1)):
        if abs(xx) >= XE - 1e-6: continue
        V = np.array([(xx, *p) for p in outer] + [(xx, *p) for p in inner]); F = np.array([(j, j + 1, j + 42) for j in range(40)] + [(j, j + 42, j + 41) for j in range(40)]); p = flat(Part(V, F, 'trim', bake='vtx')); sc.add(p if p.N[0][0] * d > 0 else flat(p.flip()), 'hall')
    for s in (-1, 1): sc.add([q.move(x + (PR / 2 if x < -XE + 1 else -PR / 2 if x > XE - 1 else 0), 0, 0) for q in place(pilaster(ZS, 2 * PR if abs(x) < XE - 1 else PR, k, 'marble'), (0, s * B_), (-s, s * B_), 0)], 'hall', bake='vtx')
for s, X in ((-1, -XE), (1, XE)):                                  # its two ends
    t = np.linspace(-1, 1, 33); ring = [(-B_, 0), *([(-.75, 0), (-.75, 2.75), (.75, 2.75), (.75, 0)] if s < 0 else []), (B_, 0), *[(-q * B_, ZS + R_ * math.sqrt(max(0, 1 - q * q))) for q in t]]; p = polygon([ring], 0, 'plaster'); p.V = np.c_[np.full(len(p.V), X), p.V[:, 0], p.V[:, 1]]; p.N = None; p = flat(p); sc.add(p if p.N[0][0] * s < 0 else flat(p.flip()), 'hall')
W0, W1 = (-XE, 9), (-XE, -9); sc.add(place(surround(1.5, 2.75, .17, .055), W0, W1, 9), 'hall'); sc.add(place(quad((.75, .015, 0), (-.75, .015, 0), (-.75, .015, 2.75), (.75, .015, 2.75), 'void', bake='vtx'), W0, W1, 9), 'hall'); sc.add(place(quad((.625, -.9, 0), (-.625, -.9, 0), (-.625, -.9, 2.42), (.625, -.9, 2.42), 'void', bake='vtx'), (bays[0] + 9, B_), (bays[0] - 9, B_), 9), 'hall')
sc.add(place(picture(1.9, 2.35, 'gold', .20), (XE, -9), (XE, 9), 9, 1.72, .015), 'hall')
sc.add(polygon([rect(-XE, -B_, XE, B_)], 0, 'marble_floor'), 'hall')
def lantern(h=.62, r=.17):
    P = []; n = 6; v = [(r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n)) for k in range(n)]
    for z, q in ((0, 1.0), (h, 1.0)): P.append(tube([(a * q, b * q, z) for a, b in v], .010, 6, 'brass', closed=True))
    P += [tube([(a, b, 0), (a, b, h)], .007, 5, 'brass') for a, b in v]; P += [lathe([(r * 1.08, h), (r * .7, h + .06), (r * .35, h + .15), (.02, h + .20), (.012, h + .24), (0, h + .24)], 6, 'brass'), lathe([(0, -.05), (.02, -.045), (.035, -.02), (r * .8, .0), (r, .004)], 12, 'brass'), tube([(0, 0, h + .22), (0, 0, h + .62)], .006, 5, 'brass')]
    for k in range(3): a = k * math.tau / 3; P += [lathe([(0, .10), (.013, .10), (.013, .24), (0, .24)], 8, 'candle').move(.055 * math.cos(a), .055 * math.sin(a), 0), sphere(.021, 8, 6, 'bulb').move(.055 * math.cos(a), .055 * math.sin(a), .275)]
    return P
for cx in bays: sc.add([p.move(cx, 0, HC - 1.24) for p in lantern()], 'hall', bake='vtx'); sc.lamp((cx, 0, HC - .93), (.62, .42, .24), r=.09, glow=.0035)
# ---- the photographs: forty-five to a wall, nine by five, by what they show; what there was only one of hangs beside the doors
from lib import typologies as TY, gallery, label
PU, FW, PZ0 = .42, .385, 1.475; walls_, _, of_ = TY.assign(); T_ = {t: k for k, (t, _, _) in enumerate(TY.WALLS)}; rects = []; frames = []; caps = []
WHERE = {(-1, 0): 'Beds', (-1, 1): 'Bathrooms', (1, 1): 'Boxes', (-1, 2): 'Clothes and towels', (-1, 3): 'Bottles', (1, 3): 'Kitchens', (1, 4): 'Signs', (-1, 5): 'Lamps', (1, 5): 'Pipes', (-1, 6): 'Chairs', (-1, 7): 'Desks', (1, 7): 'Hoses and buckets', (-1, 8): 'Telephones and screens', (1, 8): 'Stores and yards'}; assert sorted(WHERE.values()) == sorted(T_)
def framed():
    h = FW / 2; pr = [(0, .002), (.0, .030), (.011, .030), (.011, .012)]; q = [(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)]; m = h - .010; return [facing(sweep(pr, q, closed=True, mat='frame_black', up=(0, 1, 0), caps=False), (0, 1, 0)), flat(quad((m, .013, -m), (-m, .013, -m), (-m, .013, m), (m, .013, m), 'mat_board'))]
mk('mat_board', None, 1, (.86, .855, .84), .9); sc.kind('fr45', framed()); sc.kind('photo', [Part([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], [(1, 0, 3), (1, 3, 2)], 'photo', N=[(0, 1, 0)] * 4, UV=[(1, 0), (0, 0), (0, 1), (1, 1)])])
def put_(f, s, cx, x, z):          # one photograph: its middle on the wall, x along the hall
    q = PH[f]; r = dict(a=1.5, b=1 / 1.5, c=1.19, d=1 / 1.24)[q['k']]; L = .288; w, h = (L, L / r) if r > 1 else (L * r, L); a, b = (cx + 9 * s, s * B_), (cx - 9 * s, s * B_); s_ = 9 - x * s; sc.put('fr45', wall_m(a, b, s_, z, .002), room='hall'); n = len(rects)
    sc.put('photo', wall_m(a, b, s_, z, .0165) @ np.diag([w, 1, h, 1.0]), tint=((n % 256 / 255) ** 2, (n // 256 / 255) ** 2, 1), room='hall'); rects.append([q['r'][0] + 2 * q['s'], *q['r'][1:]]); frames.append(dict(f=f, ds=q['ds'], c=[round(cx + x, 3), round(s * (B_ - .0165), 3), round(z + Z, 3)], n=[0, -s], w=round(w, 3), h=round(h, 3)))
for (s, i), t in WHERE.items():
    L_ = walls_[T_[t]]; ar = lambda f: PH[f]['k'] in 'ac'; L_ = sorted(L_, key=lambda f: (ar(f), int(f[4:]))); cx = bays[i]          # upright ones first, then the wide, each in the order of the files: a wall reads in blocks
    for n_, f in enumerate(L_): c_, r_ = n_ % 9, n_ // 9; put_(f, s, cx, (c_ - 4) * PU * s, PZ0 + (2 - r_) * PU)          # read from left to right by whoever faces the wall
    k_ = sum(bool(v & set(TY.WALLS[T_[t]][1].split())) for v in of_.values()); caps.append((s, i, t, k_))
ONES = walls_[-1]; spots_ = [(s, i, sg, r_) for (s, i) in ((1, 0), (1, 2), (-1, 4), (1, 6)) for sg in (-1, 1) for r_ in ((.5, -.5) if True else ())] ; spots_ = spots_ + [(1, 0, 1, 1.5)]
for f, (s, i, sg, r_) in zip(ONES, spots_): dw = DOORS[s, i][0]; put_(f, s, bays[i], sg * (dw / 2 + .16 + (AH - dw / 2 - .16) / 2), PZ0 + r_ * PU)
print('photographs hung', len(frames), caps)
sc.extra['frames'] = frames; sc.extra['pics'] = dict(photo=dict(src=['ground/photos0', 'ground/photos1'], mode=3, rects=[[round(v, 6) for v in r] for r in rects]), slip=dict(src=['ground/slips'], mode=2, cells=[8, 4], back=[.93, .70, .75]), zuber=dict(src=['ground/zuber'], mode=1), text_=dict(src=['ground/label'], mode=1)); mk('text_', None, 1, (1, 1, 1), .8, uv=1)
# the words under each wall, and the lamps on it: two rails under the vault, each lighting the wall across from it
CW_, CH_ = .62, .085; label.captions(sc, 'label', [(t, f'{45} of {k}') for _, _, t, k in caps], CW_, CH_)
for n_, (s, i, t, k) in enumerate(caps):
    x0 = bays[i] - s * (4 * PU + FW / 2); z1 = PZ0 - 2 * PU - FW / 2 - .045; y_ = s * (B_ - .0022); v0, v1 = 1 - n_ / 14, 1 - (n_ + 1) / 14; q = flat(quad((x0, y_, z1 - CH_), (x0 + s * CW_, y_, z1 - CH_), (x0 + s * CW_, y_, z1), (x0, y_, z1), 'text_', uv=[(0, v1), (1, v1), (1, v0), (0, v0)], bake='vtx')); sc.add(q if q.N[0][1] * s < 0 else flat(q.flip()), 'hall')
for sd in (-1, 1): gallery.rail(sc, [(-XE + .5, sd * .66), (XE - .5, sd * .66)], 2.86, 3.36, 'hall', closed=False)
for (s, i) in [*WHERE, *DOORS]:
    for d in ((-1.35, 0, 1.35) if (s, i) in WHERE else (-1.55, 1.55)): gallery.head(sc, (bays[i] + d, -s * .66, 2.86), (bays[i] + d * 1.02, s * B_, 1.36), 17 if (s, i) in WHERE else 11, 'hall', inner=20, outer=34)
# ------------------------------------------------------------------ the messages
MX0, MX1, MY0, MY1, MH = -16, -4, 3.2, 12.2, 3.6; o = rect(MX0, MY0, MX1, MY1); E = edges(o); cx = bays[2]
sc.add(shell(o, MH, holes={0: [(cx - MX0 - .8, cx - MX0 + .8, 0, 2.55)]}, floor='parquet2', wallm='slipwall', baseh=.12, cornice=None, depth=MY0 - B_, reveal='plaster'), 'messages'); sc.add(polygon([rect(cx - .8, B_, cx + .8, MY0)], 0, 'marble_floor2'), 'messages')
def slip(far=0, curl=.30):
    n = ((3, 5), (1, 2), (1, 1))[far]; w, h = .108, .139; f = lambda u, v: ((.5 - u) * w, .003 + curl * h * (1 - v) ** 1.7 * (1 + .25 * (2 * u - 1)), (v - 1) * h * (1 - .10 * curl * (1 - v))); g = grid(f, *n, 'slip'); return [smooth(g, 80)]
PX = lambda w, z0, z1, y, m: [flat(quad((w / 2, y, z0), (-w / 2, y, z0), (-w / 2, y, z1), (w / 2, y, z1), m, bake='none'))]          # what the light sees of each
sc.kind('slip', slip(), [slip(1), slip(2)], dist=(2.4, 6.0), bake=PX(.09, -.075, -.005, .045, 'slipwall')); sc.kind('slip2', slip(0, .12), [slip(1, .12), slip(2, .12)], dist=(2.4, 6.0), bake=PX(.09, -.075, -.005, .030, 'slipwall')); sc.kind('slip3', slip(0, .10), [slip(1, .10), slip(2, .10)], dist=(2.4, 6.0), bake=PX(.10, -.135, -.005, .004, 'slipwall')); sc.kind('slip4', slip(0, .10), [slip(1, .10), slip(2, .10)], dist=(2.4, 6.0), bake=PX(.04, -.09, -.05, .14, 'slipwall')); ns = 0
for e, (a, b) in enumerate(E):
    L = float(np.linalg.norm(np.array(b) - np.array(a)))
    for r in range(47):
        z = .165 + r * .0735
        for i in range(int((L - .06) / .0885)):
            s = .06 + (i + .5 * (r % 2)) * .0885 + rng.normal(0, .006)
            if e == 0 and abs(s - (cx - MX0)) < .87 and z < 2.72: continue
            if s < .06 or s > L - .06: continue
            sc.put('slip' if rng.random() < .55 else 'slip2', wall_m(a, b, s, min(z + rng.normal(0, .007), MH - .01), .002) @ mat4(rotm('y', rng.normal(0, .07)) @ rotm('x', -rng.uniform(0, .10))), tint=tuple(rng.uniform(.86, 1.0) * np.array([1, rng.uniform(.94, 1), rng.uniform(.94, 1)])), room='messages'); ns += 1
def lay(x, y, z): sc.put('slip3', mat4(rotm('z', rng.uniform(0, math.tau)) @ rotm('x', math.pi / 2 + rng.normal(0, .04)), (x, y, z)), room='messages')
TX0, TX1, TY0, TY1 = cx - 3.4, cx + 3.4, 7.15, 8.55
for i in range(3400):                                              # and those that fell
    x, y = rng.uniform(MX0 + .05, MX1 - .05), rng.uniform(MY0 + .05, MY1 - .05); e = min(x - MX0, MX1 - x, y - MY0, MY1 - y); path = abs(x - cx) < .8 and y < 6.4
    if rng.random() > (.95 * math.exp(-e / .55) + .20) * (.35 if path else 1): continue
    lay(x, y, .003 + rng.random() * .004 + .05 * math.exp(-e / .25) * rng.random()); ns += 1
sc.add([box(TX0, TY0, .715, TX1, TY1, .75, 'walnut', .006, bake='vtx')], 'messages'); [sc.add(box(x - .03, y - .03, 0, x + .03, y + .03, .715, 'iron', .004, bake='vtx'), 'messages') for x in (TX0 + .1, cx, TX1 - .1) for y in (TY0 + .08, TY1 - .08)]
sc.kind('phone', office.phone(0), [office.phone(1), office.phone(2)], dist=(2.2, 6)); sc.kind('phone_off', office.phone(0, True), [office.phone(1, True)], dist=(2.2,)); sc.kind('spike', office.spike()); np_ = 0
for i in range(17):
    for j in range(3):
        x = TX0 + .24 + i * .395 + rng.normal(0, .015); y = TY0 + .24 + j * .46 + rng.normal(0, .015); a = (0 if j == 0 else math.pi if j == 2 else (0 if i % 2 else math.pi)) + rng.normal(0, .10); sc.put('phone_off' if rng.random() < .05 else 'phone', mat4(rotm('z', a), (x, y, .75)), tint=tuple([rng.choice([1.0, 1.0, .6])] * 3), room='messages'); np_ += 1
for i in range(260): x, y = rng.uniform(TX0 + .06, TX1 - .06), rng.uniform(TY0 + .06, TY1 - .06); lay(x, y, .7515 + rng.random() * .006); ns += 1
for i in range(9):
    x, y = TX0 + .45 + i * .79, TY0 + .47 + .46 * (i % 2); sc.put('spike', mat4(None, (x, y, .75)), room='messages')
    for q in range(26): sc.put('slip4', mat4(rotm('z', rng.uniform(0, math.tau)), (x, y, .766 + q * .0045)) @ mat4(rotm('x', math.pi / 2 + rng.normal(0, .05)), (0, 0, 0)) @ mat4(None, (0, 0, .07)), room='messages'); ns += 1
print('slips', ns, 'telephones', np_)
for x in (cx - 1.9, cx + 1.9): sc.add([lathe([(.035, 0), (.05, -.05), (.24, -.17), (.255, -.20), (.248, -.198), (.045, -.06), (0, -.06)], 28, 'enamel_white', bake='vtx').flip().move(x, 7.85, 2.42), tube(dense([(x, 7.85, 2.40), (x, 7.85, MH)], .3), .006, 6, 'iron', bake='vtx'), sphere(.045, 12, 8, 'bulb', bake='vtx').move(x, 7.85, 2.29)], 'messages'); sc.spot((x, 7.85, 2.27), (0, 0, -1), (15, 11.5, 7.6), 52, 84, r=.05, glow=.006)
for x in (cx - 4.2, cx, cx + 4.2):
    for y in (4.9, 10.5): sc.add([box(x - .62, y - .31, MH - .012, x + .62, y + .31, MH - .002, 'tube_dim', skip='Z', bake='vtx'), sweep([(0, 0), (0, .02), (.03, .02), (.03, 0)], [(x - .65, y - .34, MH - .02), (x + .65, y - .34, MH - .02), (x + .65, y + .34, MH - .02), (x - .65, y + .34, MH - .02)], closed=True, mat='trim', caps=False, bake='vtx')], 'messages'); sc.panel((x, y, MH - .02), (.60, 0, 0), (0, -.29, 0), (3.6, 3.4, 3.1))
sc.fig('f_slacks', 'strike', cx - 1.2, TY0 - .30, 0); sc.fig('m_suit', 'phone', cx + 2.5, TY1 + .75, 2.9); sc.fig('f_wavy', 'phone', cx - 3.9, 9.6, -2.2); sc.fig('m_heavy', 'stand1', cx + 4.8, 5.0, 1.0)
c = [smooth(p.rot('z', 0).move(cx - 1.2, TY0 - .30, 0), 40) for p in ballroom_chair('mahogany', 'vinyl_black')]; sc.add(c, 'messages', bake='vtx')
# ------------------------------------------------------------------ the laundry
LX0, LX1, LY0, LY1, LH = 2, 18, 3.2, 19.6, 6.4; o = rect(LX0, LY0, LX1, LY1); E = edges(o); lx = bays[6]; sc.add(shell(o, LH, holes={0: [(lx - LX0 - .8, lx - LX0 + .8, 0, 2.55)]}, floor='tiles', wallm='plaster_white', baseh=0, cornice=None, depth=LY0 - B_, reveal='plaster', ceiling='plaster_white'), 'laundry'); sc.add(polygon([rect(lx - .8, B_, lx + .8, LY0)], 0, 'marble_floor2'), 'laundry')
for v in range(3): sc.kind(f'towel{v}', office.towel(0, v, 'towel' if v < 2 else 'towel_warm'), [office.towel(k, v, 'towel' if v < 2 else 'towel_warm') for k in (1, 2, 3)], dist=(2.1, 4.4, 10), bake=[flat(quad((.205, .150, -.001), (-.205, .150, -.001), (-.205, .150, .053), (.205, .150, .053), 'towel', bake='none'))])
TH = .0535; nt = 0
BLUE = [(7.5, 6.36), (17.82, 15.45), (17.85, 5.58), (16.26, 18.75), (2.16, 16.5), (4.92, 18.75), (17.85, 7.62), (8.28, 3.36), (12.84, 3.36), (2.16, 14.46), (12.12, 18.72), (17.85, 12.96)]          # "all the guest towels at 71st, and more blue massage towels" (EFTA02320284): one column in twenty
def tw(x, y, z, a):
    global nt; t = tuple(rng.uniform(.93, 1.0) * np.array([1, rng.uniform(.985, 1), rng.uniform(.955, 1)])); t = tuple(t[0] * np.array([.40, .55, .76])) if min(math.hypot(x - u, y - v) for u, v in BLUE) < .075 else t
    sc.put(f'towel{int(rng.integers(3))}', mat4(rotm('z', a + rng.normal(0, .022)) @ rotm('x', rng.normal(0, .006)), (x + rng.normal(0, .005), y + rng.normal(0, .005), z)), tint=t, room='laundry'); nt += 1
def pier(px, py, h, nx=3, ny=3):
    """Hollow, faced on four sides. w .40 along a face, d .29 in."""
    n = int(h / TH); W2 = nx * .405 / 2 + .0; D2 = ny * .405 / 2
    for k in range(n):
        z = k * TH; ln = .006 * math.sin(k * .13 + px)
        for i in range(nx): x = px + (i - (nx - 1) / 2) * .405; tw(x + ln, py + D2 - .145, z, 0); tw(x + ln, py - D2 + .145, z, math.pi)
        for i in range(ny): y = py + (i - (ny - 1) / 2) * .405; (abs(y - py) < D2 - .30 or ny < 3) and (tw(px + W2 - .145, y, z, -math.pi / 2), tw(px - W2 + .145, y, z, math.pi / 2))
YS = [5.55, 8.35, 11.15, 13.95]; HP = 4.55
for y in YS:
    for x in (lx - 2.95, lx + 2.95): pier(x, y, HP)
for x in (lx - 2.95, lx + 2.95):                                   # what the piers carry
    for k in range(13):
        z = HP + k * TH + .02
        for s in (-1, 1):
            n = int((YS[-1] - YS[0] + 1.215) / .405); [tw(x + s * (.6075 - .145 - .02 * (k < 2)), YS[0] - .6075 + .2025 + i * .405, z, -s * math.pi / 2) for i in range(n)]
        for i in range(3): tw(x + (i - 1) * .405, YS[0] - .6075 + .145, z, math.pi)
    sc.add(box(x - .58, YS[0] - .58, HP - .005, x + .58, YS[-1] + .58, HP + .018, 'plywood', .003, bake='vtx'), 'laundry')
def bankw(a, b, h0, h1, step):                                     # against the walls, up to the ceiling
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; nn = np.array([-d[1], d[0]]); ang = math.atan2(-nn[0], nn[1])
    for i in range(int(L / .412)): s = (i + .5) * .412; p = a + d * s + nn * .155; h = h0 + (h1 - h0) * (.5 + .5 * math.sin(s * step + 1)) + rng.normal(0, .12); [tw(*p, k * TH, ang) for k in range(int(h / TH))]
bankw((LX1, LY0 + .1), (LX1, LY1), 5.2, 6.1, .7); bankw((LX0, LY1), (LX0, LY0 + .1), 5.2, 6.1, .7);
bankw((LX0 + .3, LY0), (lx - 1.0, LY0), 4.9, 5.9, .8); bankw((lx + 1.0, LY0), (LX1 - .3, LY0), 4.9, 5.9, .8)
for i in range(int(2.0 / .412)): [tw(lx - 1.0 + (i + .7) * .412, LY0 + .155, 2.75 + k * TH, 0) for k in range(46)]
sc.add(box(lx - 1.02, LY0 + .01, 2.70, lx + 1.02, LY0 + .30, 2.745, 'plywood', .003, bake='vtx'), 'laundry')
WY = LY1 - 1.05; mw, mh = .74, .95; spins = []
for r in range(4):                                                 # the end wall: sixteen machines, going
    for c_ in range(4):
        if r == 3 and c_ in (0, 3): continue
        x = lx + (c_ - 1.5) * mw; z = .16 + r * mh; P, c, rad = office.washer(mw - .02, mh - .03); P = [p.rot('z', math.pi).move(x, WY, z) for p in P]; [smooth(p) for p in P if p.N is None]; sc.add(P, 'laundry', bake='vtx'); cc = [x, WY - c[1], z + c[2]]; spins.append(dict(c=[round(cc[0], 3), round(cc[1] + .16, 3), round(cc[2] + Z, 3)], r=round(rad * .9, 3), v=round(float(rng.uniform(2.2, 3.4)) * (1 if rng.random() < .5 else -1), 2)))
        sc.add(polygon([[(rad * .93 * math.cos(a), rad * .93 * math.sin(a)) for a in np.arange(28) * math.tau / 28]], 0, 'washer_light', bake='vtx').rot('x', math.pi / 2).move(cc[0], cc[1] + .215, cc[2]), 'laundry'); sc.lamp((cc[0], cc[1] - .10, cc[2]), (.75, .85, .95), r=.2, glow=.0018)
sc.add(box(lx - 1.62, WY - .42, 0, lx + 1.62, LY1, .16, 'concrete', .008, bake='vtx'), 'laundry'); sc.extra['spin'] = spins
bankw((lx - 1.60, LY1 - .7), (LX0 + .3, LY1 - .7), 3.9, 5.9, .55); bankw((LX1 - .3, LY1 - .7), (lx + 1.60, LY1 - .7), 3.9, 5.9, .55)
for i, y in enumerate((6.95, 9.75, 12.55)):                        # where they are folded
    for s in (-1, 1):
        x = lx + s * 2.50; sc.add([box(x - .36, y - .70, .84, x + .36, y + .70, .88, 'plastic_white', .008, bake='vtx')] + [box(x + a - .018, y + b - .018, 0, x + a + .018, y + b + .018, .84, 'steel', .003, bake='vtx') for a in (-.30, .30) for b in (-.62, .62)], 'laundry'); [tw(x + rng.normal(0, .02), y + q, .88 + k * TH, s * math.pi / 2) for q, n in ((-.45, int(rng.integers(2, 9))), (.42, int(rng.integers(3, 12)))) for k in range(n)]
        sc.fig(('f_maid', 'f_slacks', 'f_dress', 'f_wavy', 'f_coat', 'm_service')[(i * 2 + (s > 0)) % 6], 'fold', x + s * .62, y, s * math.pi / 2); sc.blockbox(x - .36, y - .70, x + .36, y + .70)
print('towels', nt)
for y in (5.2, 8.4, 11.6, 14.8):
    for x in (lx - 1.0, lx + 1.0): sc.add([box(x - .06, y - 1.15, 5.62, x + .06, y + 1.15, 5.70, 'enamel_white', .006, bake='vtx'), box(x - .035, y - 1.10, 5.595, x + .035, y + 1.10, 5.622, 'tube_light', bake='vtx')] + [tube([(x, y + q, 5.7), (x, y + q, LH)], .004, 4, 'iron', bake='vtx') for q in (-.9, .9)], 'laundry'); sc.panel((x, y, 5.59), (.05, 0, 0), (0, -1.10, 0), (34, 36, 36.5)); sc.glow((x, y, 5.59), (1, 1.05, 1.1), .006)
# ------------------------------------------------------------------ the room with the scenic paper
OX, OY, OA, OB, OH = 0, -9.7, 4.75, 6.25, 4.1; NO = 96; ov = oval(OX, OY, OA, OB, NO); Eo = edges(ov); mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in Eo]; hol = {}
for i, (x, y) in enumerate(mid):
    if abs(x) < .76 and y > OY: hol[i] = [(0, 9, 0, 2.62)]
    if abs(x) < .80 and y < OY: hol[i] = [(0, 9, 0, 2.72)]
sc.add(shell(ov, OH, holes=hol, floor='parquet2', bands=[(.86, 'trim'), (3.42, 'plaster'), (OH, 'trim')], dado=.86, cornice=crown(.95), dentils=False, depth=.25), 'oval'); sc.parts = [p for p in sc.parts if not (p.room == 3 and p.mat == 'plaster')]
cum = np.r_[0, np.cumsum([np.linalg.norm(np.array(b) - np.array(a)) for a, b in Eo])]; per_ = cum[-1]
nrm = lambda p: -np.array([(p[0] - OX) / OA ** 2, (p[1] - OY) / OB ** 2]) / np.hypot((p[0] - OX) / OA ** 2, (p[1] - OY) / OB ** 2); LASTU = 3020 / 8192; kp = int(np.argmin([abs((1 - (cum[i] + cum[i + 1]) / 2 / per_) - LASTU) for i in range(NO)])); away = lambda i: min(abs(i - kp), NO - abs(i - kp)); fine_ = lambda i: away(i) < 7
runs = []          # the paper goes round once, in one piece from door to door, and finely divided where the painter's shadow falls on it
for i in range(NO):
    key = (fine_(i), round(hol[i][0][3], 3) if i in hol else .86)
    if runs and runs[-1][0] == key: runs[-1][1].append(i)
    else: runs.append((key, [i]))
for (fine, z0), I in runs:
    z1 = 3.42; vv = lambda z: (z - .86) / (z1 - .86); ns = 12 if fine else 1; zs = np.linspace(z0, z1, 86 if fine else max(3, round((z1 - z0) / .13) + 1)); cols = [(np.array(Eo[i][0]) * (1 - t) + np.array(Eo[i][1]) * t, 1 - (cum[i] * (1 - t) + cum[i + 1] * t) / per_) for i in I for t in np.arange(ns) / ns] + [(np.array(Eo[I[-1]][1]), 1 - cum[I[-1] + 1] / per_)]; nz = len(zs)
    V = [(*q, z) for q, u in cols for z in zs]; UV = [(u, vv(z)) for q, u in cols for z in zs]; Nn = [(*nrm(q), 0) for q, u in cols for z in zs]; F = [f for c in range(len(cols) - 1) for k in range(nz - 1) for f in ((c * nz + k, (c + 1) * nz + k, (c + 1) * nz + k + 1), (c * nz + k, (c + 1) * nz + k + 1, c * nz + k + 1))]; p = Part(V, F, 'zuber', N=Nn, UV=UV, bake='vtx'); fn = face_normals(p.V, p.F)[0]; p.F = p.F if np.dot(fn[:2], Nn[0][:2]) > 0 else p.F[:, ::-1]; sc.add(p, 'oval')
for z in (3.42,): sc.add(along(chair(1.3), ov, True, z - .03, 'gold_dull'), 'oval')
sc.add([q for q in place(surround(1.5, 2.62, .17, .05), (1.2, OY + OB - .04), (-1.2, OY + OB - .04), 1.2)] + place(surround(1.48, 2.52, .24, .06), (-1.16, OY - OB + .09), (1.24, OY - OB + .09), 1.2) + [box(-1.0, -16.14, 0, -.70, -15.86, 2.74, 'trim', bake='vtx'), box(.78, -16.14, 0, 1.0, -15.86, 2.74, 'trim', bake='vtx'), box(-.71, -16.14, 2.52, .79, -15.86, 2.78, 'trim', bake='vtx')], 'oval'); sc.add([polygon([rect(-.75, -3.62, .75, -B_)], 0, 'marble_floor2'), *[flat(quad(*q, 'plaster')) for q in (((-.75, -3.55, 0), (-.75, -B_, 0), (-.75, -B_, 2.62), (-.75, -3.55, 2.62)), ((.75, -B_, 0), (.75, -3.55, 0), (.75, -3.55, 2.62), (.75, -B_, 2.62)), ((-.75, -3.55, 2.62), (-.75, -B_, 2.62), (.75, -B_, 2.62), (.75, -3.55, 2.62)))]], 'oval'); sc.add(polygon([rect(-.70, -16.32, .78, -15.7)], 0.002, 'marble_floor2'), 'oval')
sc.add(extrude(oval(OX, OY, OA - 1.0, OB - 1.0, 72), 0, .014, 'blue_silk'), 'oval'); sc.add(sweep([(0, 0), (0, .017), (.16, .017), (.16, 0)], [(x, y, 0) for x, y in oval(OX, OY, OA - 1.12, OB - 1.12, 72)], closed=True, mat='gold_border', caps=False, bake='vtx'), 'oval')
# three rows of its chairs, set out before the painter, and one sheet over all of them (covered.py)
import pickle as _p; CV = _p.load(open(WORK / 'zones/covered.pkl', 'rb')); CX, CY = 1.05, -8.55; mk('dust_cloth', 'linen', .9, (.88, .875, .85), .95, nrm=.5, trans=.10); a, b = map(np.array, Eo[kp]); CA = math.atan2(-((a + b) / 2 - [CX, CY])[0], ((a + b) / 2 - [CX, CY])[1])
sh_ = CV['sheet'].copy(); sh_.UV = None; sh_ = smooth(sh_, 180); sh_.bake = 'vtx'; sc.add(sh_.rot('z', CA).move(CX, CY, .016), 'oval')
[sc.blockdisc(CX + math.cos(CA) * u - math.sin(CA) * v, CY + math.sin(CA) * u + math.cos(CA) * v, .55) for u in (-.95, -.32, .32, .95) for v in (-1.05, -.5, 0, .5, 1.05)]
ch, _ = chandelier(.62, 1.15, 12, 2, sparse=.8); sc.add([p.move(OX, OY, OH - .02) for p in ch], 'oval', bake='vtx'); sc.lamp((OX, OY, OH - 1.55), (.62, .43, .25), r=.35, glow=.0010); [sc.lamp((OX + .45 * math.cos(a), OY + .45 * math.sin(a), OH - 1.2), (.17, .116, .064), r=.08, glow=.0008) for a in np.arange(8) * math.tau / 8]
a, b = map(np.array, Eo[kp]); m_ = (a + b) / 2; nn = nrm(m_); tg_ = np.array([-nn[1], nn[0]]); fx, fy = m_ + nn * .56 + tg_ * -.92; at_ = m_ + tg_ * -.50 - np.array([fx, fy]); print('painter at', round(fx, 2), round(fy, 2)); mk('beechwood', 'oak', 1.5, (.80, .60, .40), .6); mk('bristle', None, 1, (.34, .27, .19), .9); mk('wetblack', None, 1, (.006, .006, .006), .25, coat=.8)
sc.held = {**getattr(sc, 'held', {}), 'brush': (merged([box(-.052, .012, -.012, .052, .030, .012, 'beechwood', .004), tube([(0, .012, 0), (0, -.05, -.008), (0, -.125, -.030)], .011, 8, 'beechwood', bake='vtx'), box(-.054, .030, -.013, .054, .058, .013, 'steel'), box(-.053, .058, -.012, .053, .098, .012, 'bristle'), box(-.053, .098, -.009, .053, .128, .009, 'wetblack')]), 'RightHand', (0.0, .062, .012))}
sc.fig('m_service', 'paint', fx, fy, math.atan2(-at_[0], at_[1]), held='brush'); sc.blockdisc(fx, fy, .3)          # to one side of her: he has got as far as the hem
# the only strong light: his lamp, on its tripod, a little to one side, so that his shadow falls on her
lp = m_ + nn * 2.55 - tg_ * 2.7; lz = 1.62; aim = np.array([*(m_ + tg_ * .15), 1.40]); d_ = unit(aim - np.array([*lp, lz])); mk('lamp_yellow', None, 1, (.72, .47, .03), .45); mk('worklight', None, 1, (1, 1, 1), 1, 0, emit=(16, 15, 13), flags=2); mk('cablex', None, 1, (.62, .20, .02), .6); mk('tin', None, 1, (.62, .63, .64), .3, .9)
la, le = math.atan2(-d_[0], d_[1]), math.asin(d_[2]); hd = [box(-.17, -.10, -.12, .17, .0, .12, 'lamp_yellow', .012, bake='vtx'), box(-.15, -.002, -.10, .15, .006, .10, 'worklight', bake='vtx')] + [tube([(sx * .185, -.05, -.14), (sx * .185, -.05, .02)], .008, 6, 'steel', bake='vtx') for sx in (-1, 1)] + [tube([(-.185, -.05, -.14), (.185, -.05, -.14)], .008, 6, 'steel', bake='vtx')]; [p.rot('x', le).rot('z', la).move(*lp, lz) for p in hd]
tri = [tube([(*lp, .62), (*lp, lz - .13)], .014, 8, 'steel', bake='vtx')] + [tube([(lp[0], lp[1], .80), (lp[0] + .52 * math.cos(a), lp[1] + .52 * math.sin(a), .014)], .011, 7, 'steel', bake='vtx') for a in la + np.array([.4, 2.5, 4.6])]; sc.add([smooth(p, 40) if p.N is None else p for p in hd + tri], 'oval'); sc.spot(tuple(np.array([*lp, lz]) + d_ * .03), tuple(d_), (92, 86, 75), 38, 70, r=.05, glow=.016, range=40); sc.blockdisc(*lp, .42)
q_ = np.array([*lp]); tgt = np.array([-1.6, -4.3]); cab = [q_ + (tgt - q_) * t + np.array([math.sin(t * 9) * .22, math.cos(t * 7) * .10]) for t in np.linspace(0, 1, 60)]; sc.add(tube([(*c, .010) for c in cab], .0065, 5, 'cablex', bake='vtx'), 'oval')
# at his feet a cloth, his tins and a ladder
at__ = lambda u, v, c: m_[c] + tg_[c] * (-2.1 + 3.0 * u) + nn[c] * (.10 + 1.25 * v); gc = grid(lambda u, v: (at__(u, v, 0), at__(u, v, 1), .018 + .010 * np.maximum(0, np.sin(u * 23 + 3 * np.sin(v * 5)) * np.sin(v * 11 + u * 7))), 60, 26, 'dust_cloth', uv=False, bake='vtx'); gc.UV = None; gc = smooth(gc, 80); sc.add(gc if gc.N[:, 2].mean() > 0 else gc.flip(), 'oval')
for u, v, op in ((-1.35, .95, 1), (-1.68, .72, 0), (-1.52, 1.16, 0)):
    c = m_ + tg_ * u + nn * v; P = [lathe([(.075, 0), (.0755, .003), (.0755, .165), (.078, .168), (.072, .168), (.070, .160 if op else .164), (0, .150 if op else .164)], 26, 'tin', bake='vtx')] + ([lathe([(0, .151), (.0695, .151)], 26, 'wetblack', bake='vtx')] if op else []) + [tube([(.077 * math.cos(t), .077 * math.sin(t) * .3 - .07, .13 - .07 * math.sin(t)) for t in np.linspace(0, math.pi, 12)], .0016, 4, 'tin', bake='vtx')]; sc.add([smooth(p, 40).rot('z', u * 9).move(*c, .026) if p.N is None else p.rot('z', u * 9).move(*c, .026) for p in P], 'oval')
lc = m_ + tg_ * 1.75 + nn * .95; sc.add(gallery.ladder(lc[0], lc[1], math.atan2(-nn[0], nn[1]) + .35, 1.9), 'oval'); sc.blockdisc(*lc, .4)
# ------------------------------------------------------------------ who is about, where you can go
for b, c, x, y, r in (('m_suit', 'stand2', -13.6, -1.35, 2.7), ('f_coat', 'stand0', -5.9, 1.3, .3), ('m_heavy', 'hold', 3.3, 1.35, -.2), ('f_dress', 'stand1', 8.0, -1.3, 3.0), ('f_wavy', 'stand3', 16.1, 1.3, .1), ('m_service', 'stand0', 20.4, -.9, -1.5)): sc.fig(b, c, x, y, r); sc.blockdisc(x, y, .3)
sc.walkbox(-XE + .05, -B_, XE - .15, B_); sc.walkbox(cx - .8, B_ - .3, cx + .8, MY0 + .3); sc.walkbox(MX0 + .1, MY0 + .1, MX1 - .1, MY1 - .1); sc.blockbox(TX0, TY0 - .55, TX1, TY1); sc.walkbox(lx - .8, B_ - .3, lx + .8, LY0 + .5); sc.walkbox(LX0 + .35, LY0 + .35, LX1 - .35, WY - .5); [sc.blockbox(x - .62, y - .62, x + .62, y + .62) for x in (lx - 2.95, lx + 2.95) for y in YS]; sc.blockbox(LX0, WY - .85, lx - 1.6, LY1); sc.blockbox(lx + 1.6, WY - .85, LX1, LY1); sc.walkbox(-.75, -3.7, .75, -B_ + .3); sc.walk(oval(OX, OY, OA - .12, OB - .12, 48)); sc.walkbox(-.70, -17.2, .78, -15.6); sc.walkbox(bays[0] - .62, B_ - .3, bays[0] + .62, B_ + .7)
[sc.blockbox(-XE + BAY * i - PR - .02, s * (B_ - .06) - .06, -XE + BAY * i + PR + .02, s * (B_ - .06) + .06) for i in range(N + 1) for s in (-1, 1)]; sc.spawn = [-19.2, .75, 0, -math.pi / 2]; sc.shift(Z); sc.spawn[2] = Z
sc.extra['ports'] = [dict(box=[bays[0] - .62, B_ + .05, bays[0] + .62, B_ + .9], to='state', at=[-9.75, 1.9, 0, math.pi]), dict(box=[-XE, -.75, -XE + .42, .75], to='west')]; sc.extra['floorz'] = Z + .0005
sc.finish(spp=40 if DRAFT else 192, vspp=96 if DRAFT else 420, ispp=64 if DRAFT else 220)
