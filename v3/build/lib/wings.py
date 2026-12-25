"""The two wings as the lawns see them. Until 24 December neither lawn had one: every place here is a set of its own, and out on the grass the house stood alone.
West: the colonnade with its frames, the garden shut for the night, the round end of the Oval Office with the lights out, and the block the presses never see the back of, one window after another full of filing cabinets.
East: the house torn open, the mound that came out of it, the front of the old East Wing with the aeroplane through it, the steel of the ballroom, 999 gold chairs, a crane with a gold dome; round it the black cloth.
Each function gives a Set in the measure the place itself has (zones/west.py, zones/wing.py), turned and set down where it belongs. North and south are told apart because one never sees what the other sees."""
import math
import numpy as np
from .mesh import *
from .arch import wall, along, place, crown, small_crown, facing, ogee
from . import front, wreck, big, site, crane, yard, west_things as T, over, mound as MD, host
from .drawn import WORK, sided
from .materials import M as mk, MATS
V, PI = 'vtx', math.pi


def mats():
    """What is needed of the wings' own materials (the same as in zones/west.py and zones/wing.py)."""
    for a in (('colon_wall', 'stucco', 1.9, (.965, .955, .925), .8, 0, .45), ('colon_floor', 'stucco', 2.2, (.80, .76, .68), .62, 0, .5), ('patio', 'stucco', 2.6, (.96, .93, .87), .85, 0, .6), ('soil_bed', 'soil', 1.6, (.9, .9, .9), 1.0), ('leaf_dark', None, 1, (.020, .038, .012), 1.0), ('rose_white', None, 1, (.82, .80, .74), .8), ('sun_white', 'poplin', .6, (.80, .78, .71), .95, 0, .5), ('sun_yellow', 'poplin', .6, (.80, .60, .20), .95, 0, .5), ('pole_white', None, 1, (.80, .80, .77), .4), ('iron_white', None, 1, (.78, .78, .75), .45), ('glass_black', None, 1, (.004, .004, .005), .05, 0, 0, 1.0), ('struck', None, 1, (.006, .006, .006), .5),
              ('skin', None, 1, (.60, .61, .63), .32, .75, 0, .5), ('wing_grey', None, 1, (.33, .34, .36), .42, .3, 0, .2), ('rubber', None, 1, (.022, .022, .022), .85), ('hub', None, 1, (.30, .30, .31), .45, .6), ('pane', None, 1, (.010, .012, .015), .05, 0, 0, 1.0), ('hollow', None, 1, (.003, .003, .003), 1.0), ('steel_worn', None, 1, (.26, .25, .24), .55, .7), ('lamp_off', None, 1, (.55, .58, .60), .08, 0, 0, 1.0), ('lamp_red', None, 1, (.30, .006, .006), .15, 0, 0, 1.0), ('crane_red', None, 1, (.40, .020, .012), .45, 0, 0, .35), ('galv', None, 1, (.40, .42, .43), .45, .7), ('dome_gold', None, 1, (.85, .56, .16), .34, 1.0), ('roof_sheet', None, 1, (.36, .38, .39), .45, .7), ('steel_primer', None, 1, (.62, .62, .60), .55), ('dust_sheet', 'linen', .7, (.88, .87, .82), 1.0, 0, .5),
              ('wall_brick', 'brick', 1.2, (.72, .40, .32), 1.0, 0, 1.1), ('wall_in', 'oldplaster', 2.2, (1.0, .95, .68), .95, 0, .6), ('stone_core', 'stucco', .8, (.72, .66, .56), 1.0, 0, 1.3), ('debris_', 'debris', 2.6, (1.0, 1.0, 1.0), 1.0, 0, 1.4), ('mule_red', None, 1, (.42, .011, .009), .28, 0, 0, .8), ('mule_blue', None, 1, (.012, .05, .28), .28, 0, 0, .8), ('car_black', None, 1, (.006, .006, .007), .16, 0, 0, .7), ('heap_', None, 1, (.42, .42, .42), .75), ('mic_foam', None, 1, (.014, .014, .014), 1.0), ('camera_grey', None, 1, (.13, .135, .14), .5), ('lens', None, 1, (.008, .010, .030), .04, 0, 0, 1.0), ('press_shell', None, 1, (.05, .055, .065), .45), ('case_alu', None, 1, (.62, .63, .64), .3, .85)):
        if a[0] not in MATS: mk(*a[:6], **{k: v for k, v in zip(('nrm', 'coat'), a[6:8])})
    mk('white_stone', 'plaster', 4.2, (1.38, 1.36, 1.29), .9, nrm=.7, breakup=1); mk('winlit', None, 1, (1, .8, .5), 1, 0, emit=(3.4, 2.1, 1.0), flags=2); mk('leaf_box', None, 1, (.078, .140, .044), .62, trans=.15, two=1); mk('bag_lit', 'linen', .6, (1, .95, .85), .95, nrm=.4, emit=(1.35, .88, .46), trans=.55, flags=3); mk('lantern_glass', None, 1, (.85, .72, .50), .2, 0, emit=(1.9, 1.15, .52), flags=3, two=1)
    mk('tally', None, 1, (.5, .02, .02), .4, 0, emit=(9, .10, .06), flags=2); mk('win_out', None, 1, (.006, .007, .009), .06, 0, coat=1.0); mk('win_press', None, 1, (.6, .65, .7), .4, 0, emit=(.42, .45, .50), flags=2); mk('win_files', None, 1, (.8, .75, .6), .4, 0, emit=(.74, .62, .42), flags=2); mk('win_hall', None, 1, (.8, .7, .5), .4, 0, emit=(.80, .58, .32), flags=2)


class Set:
    """Things modelled in their own measure, then set down in a place."""
    def __init__(s): s.P, s.I, s.L, s.F, s.W = [], [], [], [], []
    def add(s, *A, mat=None, bake=None):
        for q in A:
            for p in (q if isinstance(q, (list, tuple)) else [q]):
                if not len(p.F): continue
                if mat: p.mat = mat
                if bake: p.bake = bake
                if p.N is None: smooth(p)
                s.P.append(p)
        return s
    def put(s, kind, M, tint=(1, 1, 1)): s.I.append((kind, np.asarray(M, float), tint))
    def lamp(s, p, c, **k): s.L.append([np.array(p, float), None, c, None, k])
    def spot(s, p, to, c, a0, a1, **k): s.L.append([np.array(p, float), np.array(to, float), c, (a0, a1), k])
    def fig(s, b, c, x, y, r=0.0, z=0.0, **k): s.F.append([b, c, np.array([x, y, z], float), r, k])
    def win(s, c, n, *w): s.W.append((np.array(c, float), np.array(n, float), *w))
    def at(s, a=0.0, t=(0, 0, 0)):
        """Turned by a, then moved by t."""
        M = mat4(rotm('z', a), t); q = lambda p: M[:3, :3] @ p + M[:3, 3]; [p.xf(M) for p in s.P]; s.I = [(k, M @ m, c) for k, m, c in s.I]
        for l in s.L: l[0] = q(l[0]); l[1] = None if l[1] is None else q(l[1])
        for f in s.F: f[2] = q(f[2]); f[3] += a
        s.W = [(q(np.r_[c[:2], 0])[:2], M[:2, :2] @ n[:2], *w) for c, n, *w in s.W]; return s
    def seen(s, eyes, others=(), what=''):
        """Only what shows from where people can stand. others: what else may stand in the way."""
        n0 = sum(len(p.F) for p in s.P); out = []
        for p, (_, _, k) in zip(s.P, sided([p.V[p.F] for p in s.P] + [np.asarray(o) for o in others], eyes)):
            if p.mat in ('mud', 'soil'): out.append(p); continue
            if not k.any(): continue
            u, inv = np.unique(p.F[k], return_inverse=True); q = Part(p.V[u], inv.reshape(-1, 3), p.mat, N=p.N[u], UV=None if p.UV is None else p.UV[u], bake=p.bake); hasattr(p, 'COL') and setattr(q, 'COL', p.COL[u]); out.append(q)
        s.P = out; print(f'  {what}: {n0} -> {sum(len(p.F) for p in out)} triangles'); return s
    def into(s, sc, room):
        """Alike shapes together, so that they are drawn in one go."""
        for p in s.P: sc.add(p, room)
        for k, M, c in s.I: sc.put(k, M, tint=c, room=room)
        for p, to, c, a, k in s.L:
            if to is None: sc.lamp(tuple(p), c, **k)
            else: d = unit(to - p); sc.spot(tuple(p), d, c, *a, **k)
        for b, c, p, r, k in s.F: sc.fig(b, c, *p[:2], r, z=p[2], **k)
        return s


# ------------------------------------------------------------------ what both sides of the West Wing are made of
def kinds(sc):
    b = wreck.baluster(m='limestone'); sc.kind('bal_', b, [[lathe([(.075, 0), (.045, .10), (.088, .24), (.040, .46), (.075, .64)], 6, 'limestone', bake=V)], [lathe([(.07, 0), (.05, .32), (.07, .64)], 4, 'limestone', bake=V)]], dist=(12, 30))
def rail(S, a, b, z, n=12, w=.15, mat='limestone', ends=(1, 1)):
    """A balustrade from a to b on z: pedestals, balusters between them, a base and a top."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; k = max(1, round(L / (n * .27))); st = L / k; A_ = math.atan2(d[1], d[0]); m = max(2, round((st - .40) / .27)); q = np.array([-d[1], d[0]]) * w
    for i in range(k):
        for j in range(m): s = i * st + .20 + (j + .5) * (st - .40) / m; S.put('bal_', mat4(None, (*(a + d * s), z + .12)))
    for z0, z1, o in ((z, z + .12, 1.0), (z + .76, z + .89, 1.12)): S.add(sliced(flat(extrude([tuple(a - q * o), tuple(b - q * o), tuple(b + q * o), tuple(a + q * o)], z0, z1, mat, bake=V)), 2.6, axes=(0, 1)))
    for i in range(0 if ends[0] else 1, k + (1 if ends[1] else 0)): S.add([p.rot('z', A_).move(*(a + d * i * st), z) for p in (box(-.19, -.19, 0, .19, .19, .93, mat, bake=V, skip='z'), box(-.23, -.23, .93, .23, .23, 1.0, mat, bake=V))])
def cornice(S, path, z, k=1.0, mat='limestone', teeth=True):
    """Round the top of a wall, the outside to the left of the way it is drawn."""
    pr = crown(k); S.add(along(pr, path, False, z, mat, step=2.4))
    if not teeth: return
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; m = int(L / (.30 * k)); s_ = k / .9
        one = box(-.065 * s_, .10 * s_, 0, .065 * s_, .235 * s_, .115 * s_, mat, skip='yZ', bake=V); n = np.array([-d[1], d[0]]); R = np.array([[d[0], n[0], 0], [d[1], n[1], 0], [0, 0, 1.0]])
        if m > 0: at = a + d * ((np.arange(m) + .5) * L / m)[:, None]; S.add(Part(np.concatenate([one.V @ R.T + [x, y, z + .135 * k] for x, y in at]), np.concatenate([one.F + i * len(one.V) for i in range(m)]), mat, N=np.tile(one.N @ R.T, (m, 1)), bake=V))
def col_(h, r, mat, seg=18):
    """A plain Doric column for looking at from across a lawn."""
    b, c = r, h - r; rt = r * .845; pr = [(b * 1.12, b * .34), (b * 1.24, b * .50), (b * 1.12, b * .66), (b * 1.08, b * .76), (b, b * .88), (b, h * .36), (r * .955, h * .62), (rt, c + b * .08), (rt * 1.06, c + b * .10), (rt * 1.06, c + b * .16), (rt, c + b * .18), (rt, c + b * .44), (rt * 1.08, c + b * .48), (rt * 1.36, c + b * .72)]
    return [box(-b * 1.36, -b * 1.36, 0, b * 1.36, b * 1.36, b * .34, mat, bake=V, skip='z'), lathe(pr, seg, mat, angle=50, bake=V), box(-b * 1.24, -b * 1.24, c + b * .72, b * 1.24, b * 1.24, h, mat, bake=V, skip='Z')]
FRAME = [(0, 0), (0, .035), (.085, .035), (.095, .055), (.15, .055), (.15, 0)]
def trim_(w, h, hood=True, sill=True, mat='trim'):
    """Round a window, from outside: its foot at z = 0."""
    P = [sweep(np.array(FRAME), [(-w / 2, 0, 0), (-w / 2, 0, h), (w / 2, 0, h), (w / 2, 0, 0)], mat=mat, up=(0, 1, 0), bake=V, flip=True)]; x = w / 2 + .15
    if hood: P += [box(-x, 0, h + .15, x, .045, h + .33, mat, bake=V, skip='y'), sweep(np.array([(0, 0), (.03, 0), (.05, .05), (.13, .09), (.15, .10), (.15, .15), (0, .17)]), [(x, 0, h + .33), (x, .045, h + .33), (-x, .045, h + .33), (-x, 0, h + .33)], mat=mat, bake=V)]
    if sill: P += [box(-x - .03, 0, -.11, x + .03, .11, 0, mat, bake=V, skip='y')]
    return P
def windows(S, a, b, W, rows=6, cols=3, depth=.17, hood=True, sill=True):
    """W: (metres along the wall, width, foot, head, what is behind it). -> the holes for wall()"""
    a_, b_ = np.array(a, float), np.array(b, float); L = np.linalg.norm(b_ - a_); d = (b_ - a_) / L; n = np.array([-d[1], d[0]]); H = []
    for s, w, z0, z1, m in W:
        H.append((s - w / 2, s + w / 2, z0, z1)); c = a_ + d * s; S.add(front.pane(c, n, w, z0, z1, m, rows=rows, cols=cols, out=-depth + .015)); S.add(place(trim_(w, z1 - z0, hood, sill), a, b, s, z0)); S.win(c, n, w, z0, z1)
    return H
def roof(S, x0, y0, x1, y1, z0, z1, inset=6.5, sides='nesw'):
    q = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]; t = [(x0 + inset, y0 + inset, z1), (x1 - inset, y0 + inset, z1), (x1 - inset, y1 - inset, z1), (x0 + inset, y1 - inset, z1)]
    for i, k in ((0, 's'), (1, 'e'), (2, 'n'), (3, 'w')):
        if k in sides: j = (i + 1) % 4; S.add(sliced(flat(quad(q[i], q[j], t[j], t[i], 'roof', bake=V)), 5.0, axes=(0, 1)))
    S.add(sliced(flat(quad(*t, 'roof', bake=V)), 6.0, axes=(0, 1)))
def chimney(S, x, y, z0, z1, w=1.5, d=.85): S.add(sliced(box(x - w / 2, y - d / 2, z0, x + w / 2, y + d / 2, z1 - .25, 'limestone', skip='z'), .9), box(x - w / 2 - .09, y - d / 2 - .09, z1 - .25, x + w / 2 + .09, y + d / 2 + .09, z1, 'limestone', bake=V), box(x - w / 2 + .2, y - d / 2 + .18, z1 - .02, x + w / 2 - .2, y + d / 2 - .18, z1 + .012, 'hollow', bake=V)); S.P[-3].bake = V
def lantern_(S, x, y, z, drop=.42, power=(17, 10.8, 5.4), glow=.012):
    """Hung from z."""
    a = np.arange(6) * math.tau / 6 + PI / 6; z0, z1 = z - drop - .52, z - drop - .12; S.add([lathe([(.125, z0), (.175, z1)], 6, 'lantern_glass', a0=PI / 6, a1=PI / 6 + math.tau, angle=20, bake=V), lathe([(0, z1 + .15), (.05, z1 + .11), (.195, z1 + .012), (.195, z1)], 6, 'iron', a0=PI / 6, a1=PI / 6 + math.tau, angle=20, bake=V), lathe([(0, z0 - .03), (.128, z0)], 6, 'iron', a0=PI / 6, a1=PI / 6 + math.tau, angle=20, bake=V)]); outward(S.P[-3:]) if False else None
    for q in S.P[-3:]:
        T_ = q.V[q.F]; g = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); (g[:, :2] * T_.mean(1)[:, :2]).sum() < 0 and q.flip()
        q.move(x, y, 0)
    S.add([tube([(x + math.cos(t) * .13, y + math.sin(t) * .13, z0), (x + math.cos(t) * .18, y + math.sin(t) * .18, z1)], .009, 4, 'iron', bake=V) for t in a] + [tube([(x, y, z1 + .13), (x, y, z)], .008, 4, 'iron', bake=V)]); S.lamp((x, y, z - .74), power, r=.05, range=28, glow=glow)


def crew(S, x, y, i, who, pose):
    """Somebody who tells a camera what is happening in the building behind; whoever holds the camera; the lamp."""
    q = np.random.default_rng(40 + i); g = -.36; s = -1 if i % 2 else 1; S.fig(who, pose, x, y, q.normal(0, .06), g); S.fig(('m_service', 'm_heavy', 'f_slacks', 'm_service')[i], 'stand1', x + .30 * s, y + 3.72, PI + .12 * s, g); S.add([p.rot('z', PI).move(x + .04, y + 3.0, g) for p in over.lean(T.tripodcam(1.50, seed=i), 1000, 40)])
    a = np.array([x - 1.28 * s, y + 2.55, 1.86]); to = np.array([x, y, 1.12]); d = unit(to - a); f = [box(-.27, -.05, -.18, .27, .03, .18, 'press_shell', .01, bake=V), flat(quad((.25, .034, -.16), (-.25, .034, -.16), (-.25, .034, .16), (.25, .034, .16), 'tube_light', bake=V))]; S.add([p.rot('x', math.asin(d[2])).rot('z', math.atan2(d[1], d[0]) - PI / 2).move(*a) for p in f]); S.add([tube([(a[0], a[1], g + .55), (a[0], a[1], a[2] - .17)], .014, 6, 'iron', bake=V)] + [tube([(a[0], a[1], g + .72), (a[0] + .42 * math.cos(t), a[1] + .42 * math.sin(t), g + .02)], .011, 5, 'iron', bake=V) for t in (.5 + i, 2.6 + i, 4.7 + i)]); S.spot(tuple(a + d * .08), tuple(to), (46, 48, 53), 26, 54, r=.2, range=18, glow=.008)
    S.add([p.rot('z', q.uniform(-.4, .4)).move(x + 1.15 * s, y + 3.5, g) for p in (box(-.32, -.21, .02, .32, .21, .40, 'struck', .01, bake=V), box(-.325, -.215, .29, .325, .215, .315, 'case_alu', bake=V))]); S.add(tube(dense([(x + .1, y + 3.1, g + .03), (x + .5 * s, y + 1.6, g + .02), (x + 1.3 * s, y - .8, g + .02), (x + .9 * s, y - 4.2, g + .03), (x + 1.2 * s, y - 8.3, g + .10)], .7), .012, 5, 'rubber', caps=False, bake=V))


def west_n():
    """From the North Lawn: x and y are the lawn's, z = 0 the floor of the wing. The door with its porch and whoever stands beside it, eleven windows wide, two storeys; between it and the house the press room, forty-nine hands up behind the glass."""
    S = Set(); m = 'limestone'; X0, X1, Y, YL, YP = -106.0, -62.0, 13.0, 11.0, 9.0; CX = -84.0; TOP = 7.0; bays = [CX + 4.0 * k for k in range(-5, 6)]
    # the block
    a, b = (X0, Y), (X1, Y); H = windows(S, a, b, [(x - X0, 1.32, .74, 3.02, 'win_files') for x in bays if x != CX]) + windows(S, a, b, [(x - X0, 1.20, 4.66, 6.12, 'win_files' if i % 3 != 1 else 'win_out') for i, x in enumerate(bays)], rows=4, hood=False)
    S.add(front.pane((CX, Y), (0, 1), 1.9, .02, 2.74, 'win_files', rows=5, cols=4, out=-.16)); S.add(place([box(-.055, -.16, 0, .055, -.10, 2.74, 'trim', bake=V), *trim_(1.9, 2.74, True, False)], a, b, CX - X0, 0)); H.append((CX - X0 - .95, CX - X0 + .95, 0, 2.74))
    S.add(wall(a, b, -.95, TOP, H, mat=m, depth=.17, reveal='trim'))
    e0, e1 = (X1, Y), (X1, 3.2); S.add(wall(e0, e1, -.95, TOP, windows(S, e0, e1, [(s, 1.20, 4.66, 6.12, 'win_files') for s in (4.6, 8.0)], rows=4, hood=False), mat=m, depth=.17)); S.add(wall((X0, 5), (X0, Y), -.95, TOP, mat=m, depth=0))
    ring_ = [(X0, 5.0), (X0, Y), (X1, Y), (X1, 3.2)]; band = np.array([(0, 0), (.05, 0), (.05, .16), (.09, .20), (.09, .25), (0, .27)]); foot = np.array([(0, 0), (.08, 0), (.08, 1.10), (.03, 1.17), (0, 1.17)])
    for p in ([(X0, 5.0), (X0, Y), (CX - 5.0, Y)], [(CX + 5.0, Y), (X1, Y), (X1, YL)]): S.add(along(foot, p, False, -.95, m, step=2.4)); S.add(along(band, p if p[0][0] < CX else [(CX + 5.0, Y), (X1, Y), (X1, 3.2)], False, 3.64, m, step=2.4))
    S.add(along(np.array([(0, 0), (.04, 0), (.04, .05), (0, .05)]), ring_, False, 6.50, m, step=3)); cornice(S, ring_, TOP - .06, 1.05); zt = TOP + .50
    S.add(sliced(polygon([[(X0 - .4, 3.0), (X1 + .4, 3.0), (X1 + .4, Y + .4), (X0 - .4, Y + .4)]], zt, 'roof', bake=V), 5.0, axes=(0, 1))); rail(S, (X0 + .05, Y - .06), (X1 - .05, Y - .06), zt); rail(S, (X1 - .06, Y - .06), (X1 - .06, 3.2), zt, ends=(0, 1)); roof(S, X0 + 1.5, -9.0, X1 - 1.5, Y - 1.5, zt + .05, zt + 2.5, 6.8, 'nes'); chimney(S, -95.5, 5.6, zt + .8, zt + 3.7); chimney(S, -72.5, 5.6, zt + .8, zt + 3.7)
    # its porch
    PX, PY = 4.65, Y + 3.35
    for x in (-4.25, -1.72, 1.72, 4.25): S.add([p.move(CX + x, PY - .32, 0) for p in col_(3.28, .225, m, 24)])
    for x in (-4.25, 4.25): S.add([box(CX + x - .20, Y, 0, CX + x + .20, Y + .10, 3.28, m, bake='lm', skip='y')])
    q = [(CX - PX, Y), (CX - PX, PY), (CX + PX, PY), (CX + PX, Y)]; S.add(box(CX - PX, PY - .62, 3.28, CX + PX, PY, 3.90, m, bake='lm', skip='z'), box(CX - PX, Y, 3.28, CX - PX + .62, PY - .62, 3.90, m, bake='lm', skip='zyY'), box(CX + PX - .62, Y, 3.28, CX + PX, PY - .62, 3.90, m, bake='lm', skip='zyY')); S.add(polygon([[(CX - PX, Y), (CX + PX, Y), (CX + PX, PY), (CX - PX, PY)]], 3.28, m, False)); cornice(S, q, 3.80, .82); zp = 4.24
    S.add(sliced(polygon([[(CX - PX - .32, Y), (CX + PX + .32, Y), (CX + PX + .32, PY + .32), (CX - PX - .32, PY + .32)]], zp, m, bake=V), 2.5, axes=(0, 1))); rail(S, (CX - PX + .1, PY - .08), (CX + PX - .1, PY - .08), zp, n=11); rail(S, (CX - PX + .1, Y + .1), (CX - PX + .1, PY - .08), zp, n=10, ends=(0, 0)); rail(S, (CX + PX - .1, Y + .1), (CX + PX - .1, PY - .08), zp, n=10, ends=(0, 0))
    S.add(box(CX - PX - .10, Y - .02, -.95, CX + PX + .10, PY + .12, 0, m, .012), box(CX - PX - .10, PY + .10, -.95, CX + PX + .10, PY + .48, -.18, m, .012)); lantern_(S, CX, Y + 1.75, 3.28, .30, (17, 11.4, 5.9), .010)
    S.fig('m_service', 'stand0', CX + 1.72, Y + 1.15, .05, 0.0)          # somebody stands there whenever the President is in
    for i, (x, y, who, pose) in enumerate(((-58.4, 19.6, 'f_coat', 'phone'), (-54.3, 20.3, 'm_suit', 'hold'), (-45.9, 19.9, 'f_slacks', 'hold'), (-41.9, 20.6, 'm_suit', 'phone'))): crew(S, x, y, i, who, pose)
    # the press room, between it and the house
    a, b = (X1, YL), (-38.3, YL); xs = [-60.05 + 3.285 * k for k in range(7)]; H = windows(S, a, b, [(x - X1, 1.30, .74, 2.94, 'win_press') for x in xs if abs(x + 50.2) > .5], rows=6, hood=False); DX = xs[3]
    S.add(front.pane((DX, YL), (0, 1), 1.08, .03, 2.38, 'win_press', rows=5, cols=2, out=-.16)); S.add(place(trim_(1.08, 2.38, True, False), a, b, DX - X1, 0)); H.append((DX - X1 - .54, DX - X1 + .54, 0, 2.38)); S.add(wall(a, b, -.95, 3.66, H, mat=m, depth=.17)); S.add(box(DX - 1.0, YL, -.95, DX + 1.0, YL + 1.0, -.02, m, .012), box(DX - 1.0, YL + .98, -.95, DX + 1.0, YL + 1.35, -.19, m, .012))
    S.add([box(DX - .05, YL, 2.95, DX + .05, YL + .22, 3.0, 'iron', bake=V), sphere(.085, 10, 8, 'lampglobe', bake=V).move(DX, YL + .24, 2.90)]); S.lamp((DX, YL + .24, 2.86), (8.5, 6.2, 3.7), r=.085, range=24, glow=.006)
    q = [(X1, YL), (-38.3, YL), (-38.3, YP), (-25.3, YP)]; S.add(wall((-38.3, YL), (-38.3, YP), -.95, 3.66, mat=m, depth=0)); a, b = (-38.3, YP), (-25.3, YP); S.add(wall(a, b, -.95, 3.66, windows(S, a, b, [(1.9 + 3.05 * k, 1.36, .10, 2.94, 'win_hall') for k in range(4)], rows=7, hood=False, sill=False), mat=m, depth=.17))
    S.add(along(foot, [(X1, YL), (DX - 1.0, YL)], False, -.95, m, step=2.4), along(foot, [(DX + 1.0, YL), *q[1:3]], False, -.95, m, step=2.4)); cornice(S, q, 3.60, .80); zl = 4.03; S.add(sliced(polygon([[(X1, 1.0), (-25.3, 1.0), (-25.3, YP + .3), (-38.0, YP + .3), (-38.0, YL + .3), (X1, YL + .3)]], zl, 'roof', bake=V), 4.0, axes=(0, 1))); rail(S, (X1 + .1, YL - .08), (-38.38, YL - .08), zl, ends=(0, 1)); rail(S, (-38.38, YL - .08), (-38.38, YP - .08), zl, n=8, ends=(0, 0)); rail(S, (-38.38, YP - .08), (-25.6, YP - .08), zl)
    S.add(sliced(polygon([[(X1, YL), (-38.3, YL), (-38.3, YP), (-25.3, YP), (-25.3, 13.4), (X1, 13.4)]], -.31, 'patio'), 4.0, axes=(0, 1))); S.P[-1].bake = 'lm'; q9 = np.random.default_rng(311)
    for _ in range(330): x = q9.uniform(-61.5, -26); y = (YL if x < -38.3 else YP) + min(3.2, abs(q9.gamma(1.2, .75))); S.put(f'sheet{int(q9.integers(5))}', mat4(rotm('x', q9.normal(0, .05)) @ rotm('y', q9.normal(0, .05)) @ rotm('z', q9.uniform(0, 6.28)), (x, y, -.300 + .012 * q9.random())), (1, .985, .95))
    # small lamps in the ground along it
    for x in np.arange(X0 + 2.0, X1, 4.0):
        if abs(x - CX) > 5.5: S.spot((x, Y + 1.55, -.10), (x, Y, 5.4), (70, 65, 56), 10, 26, r=.07, range=20, glow=.0025)
    for x in [xs[0] - 1.64 + 3.285 * k for k in range(8)]:
        if abs(x - DX) > 1.7 or True: S.spot((x, YL + 1.45, -.10), (x, YL, 3.6), (34, 31, 26), 12, 30, r=.07, range=14, glow=.002)
    for k in range(5): S.spot((-38.3 + .4 + 3.05 * k, YP + 1.45, -.10), (-38.3 + .4 + 3.05 * k, YP, 3.6), (34, 31, 26), 12, 30, r=.07, range=14, glow=.002)
    return S


# ------------------------------------------------------------------ the garden side
XI, XC, XE = 1.95, -1.55, -1.98; YC, YI, YE = 31.0, 34.6, 30.58; XW = -27.4; CZ = 3.30; GG = -.30; OX, OY, OR = XW - 4.35, 33.0, 5.0          # as in zones/west.py: the colonnade runs along +y from the house and turns to -x; the round room at its end
def roundwall(S, c, R, a0, a1, z0, z1, holes, mat, step=.065, depth=.18, rows=9):
    """A round wall from outside, a0 to a1 against the clock. holes: (angle, half its width as an angle, foot, head, what is behind it or None)."""
    As = {a0, a1, *[h[0] + s * h[1] for h in holes for s in (-1, 1)]}; g = sorted(As); As = np.unique(np.concatenate([np.linspace(p, q, max(2, int((q - p) / step) + 2)) for p, q in zip(g, g[1:])])); Zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]}); Zs = np.unique(np.concatenate([np.linspace(p, q, max(2, int((q - p) / .7) + 1)) for p, q in zip(Zs, Zs[1:])])); P = lambda a, z, r=R: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z); W, F, N = [], [], []
    for p, q in zip(As, As[1:]):
        for z, y in zip(Zs, Zs[1:]):
            m, k = (p + q) / 2, (z + y) / 2
            if any(abs(m - h[0]) < h[1] and h[2] < k < h[3] for h in holes): continue
            o = len(W); W += [P(p, z), P(q, z), P(q, y), P(p, y)]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]; N += [(math.cos(p), math.sin(p), 0), (math.cos(q), math.sin(q), 0)] + [(math.cos(q), math.sin(q), 0), (math.cos(p), math.sin(p), 0)]
    S.add(Part(np.array(W), np.array(F), mat, N=np.array(N), bake='lm'))
    for a, h, u, v, beh in holes:
        r = R - depth
        for s in (-1, 1): t = a + s * h; q = [P(t, u), P(t, u, r), P(t, v, r), P(t, v)]; S.add(facing(flat(quad(*q, 'trim', bake=V)), (math.sin(t) * s, -math.cos(t) * s, 0)))
        for z, up in ((v, -1), (u, 1)): S.add(facing(flat(quad(P(a - h, z), P(a + h, z), P(a + h, z, r - .02), P(a - h, z, r - .02), 'trim', bake=V)), (0, 0, up)))
        w = 2 * r * math.sin(h); n = (math.cos(a), math.sin(a)); d = r * math.cos(h)
        if beh == 'hollow': S.add(facing(flat(quad(P(a - h, u, r), P(a + h, u, r), P(a + h, v, r), P(a - h, v, r), beh, bake=V)), (*n, 0)))          # an open door, nothing to be seen in it
        else: S.add(front.pane((c[0] + d * n[0], c[1] + d * n[1]), n, w, u, v, beh, rows=rows, cols=3, out=0)); S.win((c[0] + R * n[0], c[1] + R * n[1]), n, w, u, v)
        e = R * math.sin(h) * 2; k = R * math.cos(h); M = np.eye(4); M[:3, 0] = [n[1], -n[0], 0]; M[:3, 1] = [n[0], n[1], 0]; M[:3, 3] = [c[0] + k * n[0], c[1] + k * n[1], u]; S.add([p.xf(M) for p in trim_(e, v - u, True, u > .1) + [box(x - .012, -.10, -.11 if u > .1 else 0, x + .012, .002, v - u + .33, 'trim', bake=V, skip='yY') for x in (-e / 2 - .138, e / 2 + .138)]])          # the wall is round behind it: its sides go back to meet it
def ringof(S, c, prof, a0, a1, mat, seg=56, bake=V, angle=35):
    p = lathe(prof, seg, mat, a0=a0, a1=a1, angle=angle, bake=bake).move(c[0], c[1], 0); T_ = p.V[p.F]; g = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); mid = np.array([*c, np.mean([z for _, z in prof])]); r = T_.mean(1) - mid; rad = np.hypot(r[:, 0], r[:, 1]); inner = np.mean([x for x, _ in prof]); out = np.c_[r[:, :2] / rad[:, None] * np.sign(rad - inner)[:, None], np.sign(r[:, 2]) * .3]; S.add(p if (g * out).sum() > 0 else p.flip())


def slots305():
    """Where the 305 frames hang (zones/west.py): wall, metres along it."""
    PD, KD = (11.25, 12.75), (-12.9, -11.1); W1, W2 = ((XI, 0), (XI, YI)), ((XI, YI), (XW, YI)); L = []
    for (a, b), gaps in ((W1, [(PD[0] - .33, PD[1] + .33), (YI - .30, 99)]), (W2, [(-9, .30), (XI - KD[1] - .36, XI - KD[0] + .36), (XI - XW - .25, 99)])):
        n = np.linalg.norm(np.subtract(b, a)); L += [(a, b, s) for s in np.arange(.55, n - .2, .517) if not any(g0 < s + .2 and s - .2 < g1 for g0, g1 in gaps)]
    pick = np.linspace(0, len(L) - 1, math.ceil(305 / 3)).round().astype(int); out = [(*L[i], z) for i in pick for z in (2.27, 1.70, 1.13)]; return out[:305]


def parasoltable(i, x, y, z, turn, far):
    """A table and its folded parasol, every corner with its own light: as loose things they took it from their middle, which is in the shade of the parasol. far: metres from where anybody can stand."""
    P = T.parasol(i, 2.62 + (i % 3 - 1) * .04); G = T.gardentable()
    if far > 9.5:
        P = over.lean(P, 1100 if far < 17 else 380, 60); G = [lathe([(.51, .715), (.51, .74), (.30, .74), (.05, .74)], 16, 'iron_white')] + [tube([(math.cos(a) * .28, math.sin(a) * .28, .715), (math.cos(a) * .22, math.sin(a) * .22, .3), (math.cos(a) * .40, math.sin(a) * .40, .01)], .013, 4, 'iron_white') for a in np.arange(4) * PI / 2 + PI / 4]
    for p in G + P: p.bake = V
    return [p.move(x, y, z) for p in G] + [p.rot('z', turn).move(x, y, z) for p in P]
def garden_kinds(sc, DRAFT=False):
    C = T.gardenchair(); sc.kind('gardenchair', C, [[box(-.21, -.20, .435, .21, .22, .45, 'iron_white'), tube([(-.2, -.2, 0), (-.2, -.25, .72), (0, -.285, .9), (.2, -.25, .72), (.2, -.2, 0)], .012, 4, 'iron_white'), tube([(-.195, .21, 0), (-.195, .21, .44), (.195, .21, .44), (.195, .21, 0)], .012, 4, 'iron_white')]], dist=(12,), far=90)
    for k in range(4): sc.kind(f'sprig{k}', T.sprig(k, 9, .037), [T.sprig(k, 4, .06)], dist=(5,), far=30)
    for k in range(3): sc.kind(f'rose{k}', T.rose(k), [[box(-.03, -.03, 0, .03, .03, .03, 'rose_white')]], dist=(9,), far=60)


def block_s(S):
    """The two storeys behind the colonnade, and their south side."""
    m = 'limestone'
    TOP = 7.0; BX, BY = XW - 2.6, 69.9; a, b = (XI + 1.4, YI), (BX, YI); S.add(wall(a, b, 3.90, TOP, windows(S, a, b, [(2.6 + 3.95 * k, 1.20, 4.66, 6.12, 'win_out' if k in (1, 2, 5) else 'win_files') for k in range(8)], rows=4, hood=False), mat=m, depth=.17)); a, b = (XI + 1.4, YI - 10.7), (XI + 1.4, YI); S.add(wall(a, b, 3.90, TOP, windows(S, a, b, [(s, 1.20, 4.66, 6.12, 'win_files') for s in (2.8, 6.75)], rows=4, hood=False), mat=m, depth=.17))
    a, b = (BX, YI), (BX, BY); ys = [42.4 + 4.15 * k for k in range(7)]; S.add(wall(a, b, -.6, TOP, windows(S, a, b, [(y - YI, 1.32, .74, 3.02, 'win_files') for y in ys]) + windows(S, a, b, [(y - YI, 1.20, 4.66, 6.12, 'win_out' if k in (0, 3, 4) else 'win_files') for k, y in enumerate(ys)], rows=4, hood=False), mat=m, depth=.17))
    q = [(XI + 1.4, YI - 10.7), (XI + 1.4, YI), (BX, YI), (BX, BY)]; band = np.array([(0, 0), (.05, 0), (.05, .16), (.09, .20), (.09, .25), (0, .27)]); foot = np.array([(0, 0), (.08, 0), (.08, .75), (.03, .82), (0, .82)]); S.add(along(band, [(BX, YI + 3.4), (BX, BY)], False, 3.64, m, step=2.4), along(foot, [(BX, YI + 4.2), (BX, BY)], False, -.6, m, step=2.4)); cornice(S, q, TOP - .06, 1.05); zt = TOP + .50
    S.add(sliced(polygon([[(XI + 1.4 - .4, YI - 10.7), (XI + 1.4 - .4, YI - .4), (BX - .4, YI - .4), (BX - .4, BY), (XI + 14, BY), (XI + 14, YI - 10.7)]], zt, 'roof', bake=V), 5.0, axes=(0, 1))); rail(S, (XI + 1.46, YI - 10.7), (XI + 1.46, YI + .06), zt); rail(S, (XI + 1.46, YI + .06), (BX + .06, YI + .06), zt, ends=(0, 1)); rail(S, (BX + .06, YI + .06), (BX + .06, BY), zt, ends=(0, 1)); roof(S, BX + 1.5, YI + 1.5, XI + 12, BY - 1.5, zt + .05, zt + 2.5, 6.8, 'wsn'); chimney(S, -20.0, 45.0, zt + .8, zt + 3.7, .85, 1.5); chimney(S, -20.0, 60.0, zt + .8, zt + 3.7, .85, 1.5)
    # a little light on what the lanterns do not reach
    for y in [ys[0] - 2.05 + 4.15 * k for k in range(8)]: S.spot((BX - 1.6, y, -.42), (BX, y, 5.2), (58, 54, 46), 10, 26, r=.07, range=20, glow=.0025)
    for x in (-24, -16.5, -9, -1.5): S.spot((x, YI - 1.3, 4.15), (x, YI, 6.6), (17, 15.6, 13), 16, 40, r=.07, range=12)


def oval_s(S, whole=True):
    """The round room from outside, all the way round. Its lights are out. whole: with the end of the colonnade, a plastered wall between two pilasters and the door in it; where that stands already (zones/west.py) only what goes on over and under it."""
    m, w = 'limestone', 'colon_wall'; A0, A1, E = math.radians(41.3), math.radians(318.7), math.radians(360 + 41.3); hw = .68 / OR; ZO = 4.62; T = math.tau; c = (OX, OY)
    roundwall(S, c, OR, A0, A1, -.6, ZO, [(math.radians(180 + d), hw, .34, 3.30, 'glass_black') for d in (-33, 0, 33)] + [(math.radians(d), hw, .02, 3.30, 'glass_black') for d in (106, 268)], m)
    if whole: roundwall(S, c, OR, A1, E, -.6, 3.90, [(T, .18, 0, 2.5, 'hollow')], w, depth=.74)
    else: roundwall(S, c, OR, A1, math.radians(349), -.6, 0.0, [], w); roundwall(S, c, OR, A1, E, CZ - .01, 3.90, [], w)
    roundwall(S, c, OR, A1, E, 3.90, ZO, [], m)
    for t in (A1, A0): S.add([p.xf(mat4(rotm('z', t), (OX + OR * math.cos(t), OY + OR * math.sin(t), 0))) for p in (box(-.06, -.19, -.6, .075, .19, 3.92, m, .01, bake='lm'), box(-.06, -.24, -.6, .12, .24, -.02, m, .01, bake=V), box(-.06, -.23, 3.62, .11, .23, 3.90, m, .01, bake=V))])
    ringof(S, c, [(OR, -.6), (OR + .09, -.6), (OR + .09, .20), (OR + .03, .27), (OR, .27)], math.radians(112), math.radians(262), m, 40)
    for a, b, n in ((A0, A1, 56), (A1, E, 18)): ringof(S, c, [(OR, 3.90), (OR + .05, 3.90), (OR + .05, 3.99), (OR, 4.01)], a, b, m, n); ringof(S, c, [(OR + x, ZO - .10 + z) for x, z in crown(.86)], a, b, m, n)
    zo = ZO + .37; S.add(sliced(polygon([[(OX + (OR + .3) * math.cos(t), OY + (OR + .3) * math.sin(t)) for t in np.linspace(0, T, 49)[:-1]]], zo, 'roof', bake=V), 3.0, axes=(0, 1)))
    for z0, z1, o in ((zo, zo + .12, .15), (zo + .76, zo + .89, .17)):
        for a, b, n in ((A0, A1, 44), (A1, E, 14)): ringof(S, c, [(OR - .05 - o, z0), (OR - .05 + o, z0), (OR - .05 + o, z1), (OR - .05 - o, z1)], a, b, m, n)
    for i in range(110):
        t = A1 + T * i / 110; M = mat4(rotm('z', t), (OX + (OR - .05) * math.cos(t), OY + (OR - .05) * math.sin(t), zo))
        if i % 11 == 0: S.add(box(-.19, -.19, 0, .19, .19, .93, m, bake=V, skip='z').xf(M), box(-.23, -.23, .93, .23, .23, 1.0, m, bake=V).xf(M))
        elif i % 11 not in (1, 10): S.put('bal_', M @ mat4(None, (0, 0, .12)))
    S.add(sphere(.016, 8, 6, 'ledblink', bake=V).move(OX - OR + .62, OY - .28, 1.16))          # one telephone is ringing in there
    for t in (123, 163.5, 196.5, 237): x, y = math.cos(math.radians(t)), math.sin(math.radians(t)); S.spot((OX + (OR + 2.3) * x, OY + (OR + 2.3) * y, -.42), (OX + OR * x, OY + OR * y, 4.0), (24, 22.4, 19.4), 16, 40, r=.07, range=18, glow=.002)


def west_s(DRAFT=False):
    """From the South Lawn. In the measure of zones/west.py, z = 0 the floor of the colonnade."""
    S = Set(); r = np.random.default_rng(3050); W1, W2 = ((XI, 0), (XI, YI)), ((XI, YI), (XW, YI)); PD = (11.25, 12.75, 2.42); KD = (-12.9, -11.1, 2.72); m = 'limestone'
    # ---- the colonnade
    for (a, b), (s0, s1, h), what in ((W1, PD, 'win_press'), (W2, (XI - KD[1], XI - KD[0], KD[2]), 'win_files')): S.add(wall(a, b, 0, CZ, [(s0, s1, 0, h)], mat='colon_wall', depth=.3)); a_, b_ = np.array(a, float), np.array(b, float); d = (b_ - a_) / np.linalg.norm(b_ - a_); S.add(front.pane(a_ + d * (s0 + s1) / 2, (-d[1], d[0]), s1 - s0, .01, h, what, rows=5, cols=4, out=-.28)); S.add(place(trim_(s1 - s0, h, True, False), a, b, (s0 + s1) / 2, 0))
    S.add(polygon([[(XI, 0), (XI, YI), (XW, YI), (XW, YE), (XE, YE), (XE, 0)]], 0, 'colon_floor'), polygon([[(XI, 0), (XI, YI), (XW, YI), (XW, YC - .21), (XC - .21, YC - .21), (XC - .21, 0)]], CZ, 'ceiling', False)); S.add(along(small_crown(2.2), [(XI, 0), (XI, YI), (XW, YI)], False, CZ - .355, 'trim', step=3.0))
    CA = [(XC, 2.2 + 3.2 * k) for k in range(9)] + [(XC, YC)]; CB = [(XC - 3.2 * k, YC) for k in range(1, 8)]
    for x, y in CA + CB: S.add([p.move(x, y, 0) for p in col_(3.05, .205, 'colon_wall', 20)])
    S.add([box(XC + .20, y - .10, CZ - .17, XI, y + .10, CZ, 'trim', skip='Z') for _, y in CA[:-1]] + [box(x - .10, YC + .20, CZ - .17, x + .10, YI, CZ, 'trim', skip='Z') for x, _ in CB])
    for z0, z1, o in ((3.05, 3.30, 0), (3.30, 3.62, .02)): S.add(box(XC - .22 - o, -.0, z0, XC + .22, YC + .22, z1, 'colon_wall'), box(XW - .6, YC - .22 - o, z0, XC - .23 - o, YC + .22, z1, 'colon_wall'))
    cornice(S, [(XC - .22, 0), (XC - .22, YC - .22), (XW - .3, YC - .22)], 3.60, .68, 'colon_wall'); S.add(sliced(polygon([[(XI + 11.2, -.3), (XI + 11.2, YI - 10.7), (XI + 1.4, YI - 10.7), (XI + 1.4, YI), (XW - 2, YI), (XW - 2, YC - .4), (XC - .4, YC - .4), (XC - .4, -.3)]], 3.96, 'roof', bake=V), 4.0, axes=(0, 1))); rail(S, (XC - .16, .2), (XC - .16, YC - .16), 3.96, mat='colon_wall'); rail(S, (XC - .16, YC - .16), (XW - .4, YC - .16), 3.96, mat='colon_wall', ends=(0, 1))
    G = [[], [], [], []]          # gilt, black behind glass
    for a, b, s, z in slots305():
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); c = a + d * s; q = lambda x, y, o: (*(c + d * x + n * o), z + y)
        N = (n[0], n[1], 0); k = len(G[2]); G[2] += [(q(x, y, .012), N) for x, y in ((.178, -.226), (-.178, -.226), (-.178, .226), (.178, .226))]; G[3] += [(k, k + 1, k + 2), (k, k + 2, k + 3)]          # the black, set back
        k = len(G[0]); C4 = ((1, -1), (-1, -1), (-1, 1), (1, 1)); G[0] += [(q(x * u, y * v, o), (n[0] * .8 + d[0] * x * t, n[1] * .8 + d[1] * x * t, y * t)) for u, v, o, t in ((.2195, .267, .020, .35), (.1675, .215, .034, -.25)) for x, y in C4]          # and the gilt cut out round it, so that nothing lies on anything: positions are kept to a few millimetres out here
        G[1] += [f for i in range(4) for f in ((k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4), (k + i, k + 4 + (i + 1) % 4, k + 4 + i))]
    for j, mt in ((0, 'gold'), (2, 'glass_black')): S.add(Part(np.array([p for p, _ in G[j]]), np.array(G[j + 1]), mt, N=np.array([n for _, n in G[j]]), bake=V))
    for x, y in [(.2, 3.8 + 6.4 * k) for k in range(5)] + [(XC - 1.6 - 6.4 * k, 32.8) for k in range(4)]: lantern_(S, x, y, CZ)
    block_s(S); oval_s(S)
    # ---- where it meets the house
    a, b = (-14.0, -12.6), (-14.0, 0.0); S.add(wall(a, b, GG - .4, 3.66, windows(S, a, b, [(2.3 + 4.0 * k, 1.36, .75, 2.94, 'win_hall') for k in range(3)], rows=6), mat='colon_wall', depth=.17)); a, b = (-14.0, 0.0), (XI, 0.0); S.add(wall(a, b, GG - .4, 3.66, windows(S, a, b, [(s, 1.30, .75, 2.90, 'win_hall') for s in (2.25, 5.05, 7.85)], rows=6) + [(13.25, 14.75, 0, 2.5)], mat='colon_wall', depth=.17)); S.add(facing(flat(quad((-.80, -.16, -.02), (.80, -.16, -.02), (.80, -.16, 2.6), (-.80, -.16, 2.6), 'hollow', bake=V)), (0, 1, 0)), place(trim_(1.5, 2.5, True, False), a, b, 14.0, 0))
    cornice(S, [(-14.0, -12.6), (-14.0, 0.0), (XC - .3, 0.0)], 3.60, .68, 'colon_wall'); S.add(sliced(polygon([[(-14.3, -12.6), (XI + 11.2, -12.6), (XI + 11.2, .2), (-14.3, .2)]], 3.96, 'roof', bake=V), 4.0, axes=(0, 1))); rail(S, (-13.94, -12.4), (-13.94, -.06), 3.96, mat='colon_wall'); rail(S, (-13.94, -.06), (XC - .3, -.06), 3.96, mat='colon_wall', ends=(0, 1))
    # ---- the garden
    X0, X1, Y0, Y1 = -26.6, -2.66, .0, 29.9; S.add(polygon([[(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]], GG, 'patio')); S.add(facing(flat(quad((X0, Y0, GG - .3), (X0, Y1, GG - .3), (X0, Y1, GG), (X0, Y0, GG), 'patio', bake=V)), (-1, 0, 0)))
    for k in range(2): z0 = -.15 * (k + 1); o1 = .32 * (k + 1); S.add(box(XE - o1 - .02, 0, GG - .1, XE + (.0 if k else .01), YE - .32 * k + (0 if k else .01), z0, 'colon_floor')); S.add(box(X0 - 1.0, YE - o1 - .02, GG - .1, XE + .01, YE + (.0 if k else .01), z0, 'colon_floor'))
    S.add([facing(flat(quad((XE, 0, -.151), (XE, YE, -.151), (XE, YE, 0), (XE, 0, 0), 'colon_floor')), (-1, 0, 0)), facing(flat(quad((X0 - 1, YE, -.151), (XE, YE, -.151), (XE, YE, 0), (X0 - 1, YE, 0), 'colon_floor')), (0, -1, 0))]); S.add(polygon([[(OX, YE - .6), (XW + .1, YE - .6), (XW + .1, YI), (OX, YI)]], -.004, 'colon_floor'))
    J = [box(X0, y - .006, GG, X1, y + .006, GG + .0022, 'iron', skip='z') for y in np.arange(1.3, Y1, 1.22)] + [box(x - .006, Y0, GG, x + .006, Y1, GG + .0022, 'iron', skip='z') for x in np.arange(X0 + 1.1, X1, 1.22)]; S.add(join(J, 'struck', V))
    q3 = np.random.default_rng(305)
    for i in range(4):
        for j in range(5):
            x, y = -6.6 - 4.55 * i + r.normal(0, .06), 5.2 + 4.75 * j + r.normal(0, .06); S.add(parasoltable(i * 5 + j, x, y, GG, r.uniform(0, 6), math.hypot(x + 27.0, max(0, abs(y - 15) - 2))))
            for k in range(4): a = k * PI / 2 + PI / 4 + r.normal(0, .12); d = .74; tip = r.uniform(.38, .46); S.put('gardenchair', mat4(rotm('z', a), (x + math.sin(a) * d, y - math.cos(a) * d, GG)) @ mat4(rotm('x', -tip), (0, .15, .035)))
    def hedge(x0, y0, x1, y1, h=.36, fine=False):
        b = smooth(sliced(box(x0 + .02, y0 + .02, GG, x1 - .02, y1 - .02, GG + h - (.03 if fine else -.02), 'leaf_dark' if fine else 'leaf_box', skip='z', bake=V), .3), 100); k = np.sin(b.V[:, 0] * 23) * np.sin(b.V[:, 1] * 19 + 1) * np.sin(b.V[:, 2] * 31 + 2); b.V = b.V + b.N * (.028 * k)[:, None]; b = weld(b, 1e-4); b.bake = V; S.add(smooth(b, 80))
        if not fine: return
        A = ((x1 - x0) * (y1 - y0), (x1 - x0) * h, (x1 - x0) * h, (y1 - y0) * h, (y1 - y0) * h); n = int(sum(A) * (40 if DRAFT else 105))
        for f in r.choice(5, n, p=np.array(A) / sum(A)):
            u, v = r.random(2); q, N_ = (((x0 + u * (x1 - x0), y0 + v * (y1 - y0), h), (0, 0, 1)), ((x0 + u * (x1 - x0), y0, v * h), (0, -1, 0)), ((x0 + u * (x1 - x0), y1, v * h), (0, 1, 0)), ((x0, y0 + u * (y1 - y0), v * h), (-1, 0, 0)), ((x1, y0 + u * (y1 - y0), v * h), (1, 0, 0)))[f]; t = unit(np.array(N_, float) + r.normal(0, .35, 3)); a = unit(np.cross(t, r.normal(0, 1, 3))); g = r.uniform(.55, 1.0); S.put(f'sprig{int(r.integers(4))}', mat4(np.stack([a, np.cross(t, a), t], 1), (q[0] + N_[0] * .016, q[1] + N_[1] * .016, GG + q[2] + N_[2] * .016)), (g, g, g * .9))
    def bed(x0, y0, x1, y1, fine=False):
        w = .26; S.add(box(x0 + .1, y0 + .1, GG, x1 - .1, y1 - .1, GG + .05, 'soil_bed', bake=V)); hedge(x0, y0, x0 + w, y1, fine=fine); hedge(x1 - w, y0, x1, y1, fine=fine); hedge(x0 + w, y0, x1 - w, y0 + w, fine=fine); hedge(x0 + w, y1 - w, x1 - w, y1, fine=fine); L = max(x1 - x0, y1 - y0); n = int(L / .62)
        for i in range(n):
            s = (i + .5) / n; cx, cy = (x0 + w + .2 + (x1 - x0 - 2 * w - .4) * s, (y0 + y1) / 2) if x1 - x0 > y1 - y0 else ((x0 + x1) / 2, y0 + w + .2 + (y1 - y0 - 2 * w - .4) * s); h = r.uniform(.62, .86)
            if not fine: S.add(sphere(.24, 7, 5, 'leaf_box', bake=V).scale(1, 1, .85).move(cx, cy, GG + h * .74))
            else:
                for _ in range(20 if DRAFT else 44): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); t = unit(d + [0, 0, .5]); a = unit(np.cross(t, r.normal(0, 1, 3))); g = r.uniform(.6, 1.1); S.put(f'sprig{int(r.integers(4))}', mat4(np.stack([a, np.cross(t, a), t], 1) * 1.25, (cx + d[0] * .20, cy + d[1] * .20, GG + h * .74 + d[2] * .20)), (g, g, g * .85))
                S.add(tube([(cx, cy, GG), (cx + .02, cy, GG + h * .7)], .012, 4, 'leaf_dark', bake=V))
            for _ in range(int(r.integers(5, 11))): d = r.normal(0, 1, 3); d[2] = abs(d[2]) + .3; d /= np.linalg.norm(d); a = unit(np.cross(d, r.normal(0, 1, 3))); S.put(f'rose{int(r.integers(3))}', mat4(np.stack([a, np.cross(d, a), d], 1) * r.uniform(1.1, 1.7), (cx + d[0] * .25, cy + d[1] * .25, GG + h * .74 + d[2] * .25)))
    for y0, y1 in ((3.0, 9.3), (13.4, 19.7), (22.4, 28.0)): bed(-4.35, y0, -3.25, y1)
    for x0, x1 in ((-10.6, -5.2), (-20.0, -13.4)): bed(x0, 28.55, x1, 29.6)
    for y0, y1 in ((1.0, 12.6), (17.4, 29.0)): bed(-26.4, y0, -25.3, y1, True)
    for a in ('m_suit phone -9.7 14.9 2.2 -.3', 'f_slacks wait2 -20.2 24.5 -1.4 -.3', 'm_heavy stand0 1.45 27.2 1.5708 0', 'f_maid wipe 1.32 7.9 -1.5708 0', 'm_suit stand0 -23.5 33.7 -1.75 0', 'f_coat wait4 -15.6 11.6 .4 -.3'): b, c, x, y, h, z = a.split(); S.fig(b, c, float(x), float(y), float(h), float(z))          # whoever stands about in it
    return S


# ------------------------------------------------------------------ the East Wing's site, in the measure of zones/wing.py: its gate at (0, -5), looking to +y
def steel(ys, roofed=(), xs=(-21, 21), H=13.4, near=True):
    """The ballroom's frame: columns down both sides, a truss over every pair, rails between; sheets on some of it."""
    P = []; m = 'steel_primer'; rise = lambda x: .75 * (1 - (x / 21) ** 2); B = yard.beam
    for i, y in enumerate(ys):
        for x in xs: P += [yard.ibeam((x, y, 0), (x, y, H), .46, .40, .032, .022, m, (0, 1, 0), 2.6) if near else box(x - .2, y - .23, 0, x + .2, y + .23, H, m, bake=V)]
        t = np.linspace(-21, 21, 15); P += [B((t[k], y, H + rise(t[k])), (t[k + 1], y, H + rise(t[k + 1])), .28, .26, m) for k in range(14)] + [B((t[k], y, H - 2.05), (t[k + 1], y, H - 2.05), .26, .22, m) for k in range(1, 13)] + [B((t[k], y, H - 2.0), (t[k], y, H + rise(t[k])), .12, .12, m) for k in range(1, 14)] + [B((t[a], y, H - .1), (t[b], y, H - 2.0), .12, .12, m) for a, b in ((0, 1), (14, 13))]
        for k in range(1, 13): a, b = (k, k + 1) if k < 7 else (k + 1, k); P.append(B((t[b], y, H - 2.0), (t[a], y, H + rise(t[a])), .10, .10, m))
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        P += [sliced(B((x, a, z), (x, b, z), .20, .36, m), 3.1) for x in xs for z in (H - .3, 4.6)] + [sliced(B((x, a, H + rise(x) + .22), (x, b, H + rise(x) + .22), .12, .20, m), 3.1) for x in np.linspace(-21, 21, 11)[1:-1]]
        if i % 3 == 1: P += [tube([(x, a + (b - a) * u, 4.9 + (H - 5.5) * (v if k else 1 - v)) for u, v in ((0, 0), (.5, .5), (1, 1))], .022, 4, m, caps=False, bake=V) for x in xs for k in (0, 1)]
        if i in roofed:
            g = grid(lambda u, v: (-21 + 42 * u, a + (b - a) * v, H + rise(-21 + 42 * u) + .36), 24, 3, 'roof_sheet', uv=False, bake=V); g.UV = None; P += [g, g.copy().flip().move(0, 0, -.05)]
    [setattr(p, 'bake', V) for p in P]; return P


def breach(S, y0, HB, top, zf, gz, x=25.60):
    """What is left round the hole in the end of the house: stone, brick, plaster, each torn a little farther back; behind it the room, its lights on. y0 +- HB, up to top; the floor inside at zf."""
    def torn(half, seed): r = np.random.default_rng(seed); ys = np.sort(r.uniform(-half, half, 90)); ys[0], ys[-1] = -half, half; w = sum(a * np.interp(ys, np.linspace(-half, half, k), r.normal(0, 1, k)) for a, k in ((.42, 7), (.20, 17), (.10, 41))); return np.c_[ys, np.clip(top - .50 - 1.7 * (np.abs(ys) / half) ** 4 + w, zf + 1.0, top - .02)]
    for dx, mat, sd, back in ((0, 'limestone', 3, .02), (-.26, 'wall_brick', 2, .18), (-.42, 'wall_in', 1, 0)):
        t = torn(HB - .1, sd); t[:, 1] -= back; ring = np.r_[[(-HB - .02, top + .02), (-HB - .02, gz), (-HB + .25 + .06 * sd, gz)], np.c_[t[:, 0] * .965, t[:, 1]], [(HB - .25, gz), (HB + .02, gz), (HB + .02, top + .02)]]; q = polygon([ring[::-1]], 0, mat); W = q.V; p = flat(Part(np.c_[np.full(len(W), x + dx), W[:, 0] + y0, W[:, 1]], q.F, mat)); p = p if p.N[:, 0].mean() > 0 else p.flip(); p.bake = 'lm'; S.add(p); S.add(sweep([(0, 0), (0, .14)], np.c_[np.full(len(t), x + dx), t[:, 0] * .965 + y0, t[:, 1]], mat=mat, up=(1, 0, 0), bake=V, caps=False))
    X0, X1, Y0, Y1 = 13.9, 25.4, y0 - 12.6, y0 + 11.4; zc = zf + 6.1; R = [((X0, Y0), (X0, Y1)), ((X1, Y0), (X0, Y0)), ((X0, Y1), (X1, Y1))]
    for a, b in R: S.add(facing(sliced(quad((*a, zf), (*b, zf), (*b, zc), (*a, zc), 'plaster', bake=V), 1.4), ((X0 + X1) / 2 - (a[0] + b[0]) / 2, (Y0 + Y1) / 2 - (a[1] + b[1]) / 2, 0)))
    S.add(facing(sliced(quad((X0, Y0, zc), (X1, Y0, zc), (X1, Y1, zc), (X0, Y1, zc), 'ceiling', bake=V), 1.6), (0, 0, -1)), facing(sliced(quad((X0, Y0, zf), (X1, Y0, zf), (X1, Y1, zf), (X0, Y1, zf), 'parquet', bake=V), 1.6), (0, 0, 1)))
    for y in (-7.6, 0): S.lamp((18.6, y0 + y - .5, zc - 1.1), (34, 26, 17), r=.5, range=60, glow=.010); S.add(sphere(.42, 12, 8, 'winlit', bake=V).move(18.6, y0 + y - .5, zc - 1.1))


def plane(target, front=False):
    P = []
    for p in big.boeing():
        if p.mat == 'strike': continue
        if front:
            q = p.V[p.F]; k = q[:, :, 1].max(1) > 2.0          # the half that comes through the wall
            if not k.any(): continue
            u, inv = np.unique(p.F[k], return_inverse=True); p = Part(p.V[u], inv.reshape(-1, 3), p.mat, N=p.N[u], bake=V)
        P.append(p)
    return [p.rot('z', PI + .035).move(.1, 44.2, 0) for p in over.lean(P, target, 34)]


def dome_(r=2.1): return [q for q in over.lean([p for p in yard.dome(r) if p.mat == 'dome_gold'], 2600, 40)]
def crane_(S, x, y, a, up, gz=0.0, r=2.1):
    """The crane, standing at (x, y) turned by a, the dome hung `up` over the ground."""
    P = crane.mobile(far=True, foot=up + 4.05); h = rotm('z', a)[:2, :2] @ np.array(crane.HOOK) + [x, y]; [p.rot('z', a).move(x, y, gz) for p in P]; S.add(P, dome_(r) and [p.move(h[0], h[1], gz + up) for p in dome_(r)]); S.add([tube([(h[0] + math.cos(t) * r * .72, h[1] + math.sin(t) * r * .72, gz + up + .05 + r * .72), (h[0], h[1], gz + up + 3.45)], .02, 4, 'steel_worn', bake=V) for t in np.arange(4) * PI / 2 + .4]); return np.array([h[0], h[1], gz + up])


def fence(S, F, z=lambda x, y: 0.0, bars=(), gap=None, seed=12):
    """The black cloth. bars: (from, to) in metres along it where the cloth is off and one looks through."""
    F = np.asarray(F, float); s = 0.0
    for i, (a, b) in enumerate(zip(F, F[1:])):
        L = float(np.linalg.norm(b - a)); d = (b - a) / L; cuts = sorted({0.0, L, *[min(max(q - s, 0), L) for w in bars for q in w]})
        for u, v in zip(cuts, cuts[1:]):
            if v - u < .5: continue
            m = s + (u + v) / 2; op = any(p < m < q for p, q in bars); p, q = a + d * u, a + d * v; S.add(site.fence([p, q], z, seed + i, gap=gap, gate=(*((p + q) / 2), 1e3) if op else None))
        s += L


def mast(S, x, y, z, to, c, a=(24, 46), foot=0.0, glow=.05, r=.30, on=True):
    """Three lamps on a pole."""
    d = unit(np.array(to, float) - [x, y, z]); s = unit(np.array([-d[1], d[0], 0])); t = np.linspace(0, 1, 7)
    if on: S.add(tube([(x, y, foot + (z - foot) * q) for q in t], np.interp(t, [0, 1], [.13, .075]), 7, 'galv', bake=V))
    S.add(box(-.9, -.09, z - .06, .9, .09, z + .06, 'iron', bake=V).rot('z', math.atan2(s[1], s[0])).move(x, y, 0))
    for o in (-.6, 0, .6): S.add([q.rot('x', math.asin(d[2])).rot('z', math.atan2(d[1], d[0]) - PI / 2).move(x + s[0] * o + d[0] * .16, y + s[1] * o + d[1] * .16, z + d[2] * .16) for q in (box(-.24, -.10, -.17, .24, .08, .17, 'iron', bake=V), flat(quad((.21, .085, -.14), (-.21, .085, -.14), (-.21, .085, .14), (.21, .085, .14), 'tube_light', bake=V)))])
    S.spot((x + d[0] * .5, y + d[1] * .5, z + d[2] * .5), to, c, *a, r=r, range=140, glow=glow)


HIGH_N = [(22, 178, 60), (24, 166, 58), (20.6, 148, 43), (17.5, 126, 26), (12, 107, 12)]          # the flight at the beginning
HIGH_S = [(x, -204.4, z) for x, z in ((0, 4), (1.5, 18), (-1.5, 40), (1, 75), (-1, 110), (0, 146))]          # the stage that goes up the Monument
EO = np.array([.48, -.44, 0.0])          # from the East Room's measure to the lawns'
def torn_end(eyes, up=(0, 0, 0)):
    """The east end of the house with the hole in it, in a lawn's measure; take out the whole one first (eastend.face)."""
    from .eastend import east_end
    o = EO + up; return [p.move(*o) for p in east_end([tuple(np.array(e, float) - o) for e in eyes], .6, 5.4, 5.25, -1.1, whole=False)]
def not_east(t, up=(0, 0, 0)):
    from .eastend import face
    o = EO + up; return t[~face(t.mean(1) - o, t.max(1) - o)] if len(t) else t


def west_end(G, up=(0, 0, 0)):
    """The windows of the house's west end: supper downstairs, the same curtain upstairs. G: [(material, triangles)] in a lawn's measure."""
    dz = up[2]; P = []; n_ = 0
    for m, what, z, rows in (('limestone', 'win_amber', (.4 + dz, 5.2 + dz), 6), ('pane2', 'win_same', (6 + dz, 10.5 + dz), 4)):
        T_ = [t[t[:, :, 0].max(1) < -24.5] for k, t in G if k == m]; T_ = np.concatenate(T_) if T_ else np.zeros((0, 3, 3)); at = []
        for c, n, w, z0, z1 in (front.find(T_, z=z) if len(T_) else []):
            if abs(n[0]) < .8 or any(math.hypot(c[0] - a, c[1] - b) < .4 for a, b in at): continue
            at.append(c); P += front.pane(c, (-1, 0), w, z0, z1, what, rows=rows); n_ += 1
    print('west end', n_, 'windows'); return P


SITE = (94.0, 20.5)          # where the gate's middle line runs, and what is at y = 0 of the East Wing's measure
def heaps(k): h = site.Heaps(over.HEAPS); h.L = h.L[:k]; return h.parts(nr=8, na=26)
def ground_(S, x0, y0, x1, y1, z, step=4.0, mat='mud'):
    g = grid(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + .05 * np.sin((x0 + (x1 - x0) * u) * .43 + 1) * np.sin((y0 + (y1 - y0) * v) * .37)), int((x1 - x0) / step), int((y1 - y0) / step), mat, uv=False, bake=V); g.UV = None; g = smooth(g, 80); S.add(g if g.N[:, 2].mean() > 0 else g.flip())


def east_n(GZ, eyes, high=HIGH_N):
    """From the North Lawn, in the lawn's measure."""
    S = Set(); S.add([p.move(0, 30, 0) for p in over.lean(wreck.facade(plain=True), 7600, 30)], heaps(8)); [S.add([p.move(x, 25.6, .1) for p in over.lean(wreck.column(L, .36, b, int(x * 10) % 97), 420, 40)]) for x, L, b in ((-3.75, 3.3, 1), (3.95, 5.7, 0), (8.35, 4.1, 1))]
    S.add(steel(np.arange(36, 127, 9.0), range(6, 10), near=False), plane(9000, True)); mast(S, 15.5, -2.4, 13.0, (9, 30, 4.5), (1150, 1235, 1370), (22, 44)); mast(S, -26.5, -1.0, 13.0, (-7, 30, 5.0), (1060, 1140, 1260), (22, 44)); mast(S, 15.2, 63.2, 10.7, (-1.5, 34, 7), (950, 1020, 1130), on=False); mast(S, -15.2, 63.2, 10.7, (2.5, 34, 7), (820, 880, 975), on=False)
    for k in range(11): S.put('mule_far2' if k in (3, 8) else 'mule_far', mat4(rotm('z', -PI / 2 + .02 * math.sin(k * 7)), (-10.4 + .05 * math.sin(k * 5), 1.3 + 2.02 * k, .12)))
    for k in range(9): S.put('car_far2' if k in (2, 5) else 'car_far', mat4(rotm('z', PI / 2), (10.6, .9 + 2.72 * k, .12)))
    S.at(PI, (*SITE, GZ)); fz = lambda x, y: GZ + 0 * x
    # the crane, by the mound, the dome over it
    d = crane_(S, 67.0, 17.0, 1.98, 15.2, GZ); S.spot((43.0, 23.8, GZ + 6.0), d + [0, 0, 1.0], (640, 580, 470), 4, 8.5, r=.2, range=60)
    # the mound, and two lamps on it
    m, core = MD.mound(list(eyes) + high, [(-26, -13.2, -6, 13.4, 13.2, 17), (25.62, -13.2, -6, 26.0, -5.24, 11), (25.62, 5.56, -6, 26.0, 13.2, 11), (25.62, -5.24, 5.2, 26.0, 5.56, 17), (13.4, 12.6, -6, 25.6, 13.2, 17), (31, 25.0, GZ - 1, 90, 25.6, GZ + 2.6)], lambda p: p + EO + [0, 0, -.10], high=high, keep=lambda p: (p[:, 1] < 22.6) & (p[:, 0] > 13.6) & ((p[:, 0] < 24.7) | (p[:, 0] > 26.6 + .38 * np.maximum(p[:, 1] - 13.4, 0) + .8 * (p[:, 1] > 12.5))))
    S.pile = m; S.add(m, core); mast(S, 40.5, 23.0, GZ + 11.5, (55, 2, 5.5), (270, 292, 325), (26, 48), GZ); mast(S, 79.6, 23.0, GZ + 12.0, (66, -5, 4.5), (290, 313, 350), (16, 33), GZ); mast(S, 88.0, 24.0, GZ + 8.5, (97.5, 11, GZ), (190, 196, 205), (30, 58), GZ, .02)
    breach(S, .16, 5.4, 5.25, 0.0, GZ)
    ground_(S, 25.4, -100, 152, 25.6, GZ + .10); S.add(site.ruts([(94, 34.5), (94.6, 28), (94.2, 21), (93.4, 12), (91.5, 2), (90, -6)], lambda x, y: GZ + .22 + 0 * x, 2.2))
    F = [(25.7, 13.4), (29.5, 23.4), (60, 25.5), (90.1, 25.5)]; fence(S, F, fz); fence(S, [(97.9, 25.5), (128, 25.4), (141, 12), (143, -40)], fz, seed=40); S.add(site.fence([(90.1, 25.5), (92.9, 25.5)], fz, 77, gate=(91, 25.5, 9)), site.fence([(95.1, 25.5), (97.9, 25.5)], fz, 78, gate=(97, 25.5, 9)))
    return S


def hall_kinds(sc):
    """A gold chair with a folded towel on it, for looking at from the lawn."""
    g = 'gold'; c = [box(sx * .19 - .014, sy * .18 - .014, 0, sx * .19 + .014, sy * .18 + .014, .45, g, bake=V, skip='zZ') for sx in (-1, 1) for sy in (-1, 1)] + [box(-.21, -.20, .43, .21, .20, .475, 'linen_white', bake=V, skip='z')] + [box(sx * .19 - .013, -.200, .45, sx * .19 + .013, -.174, .90, g, bake=V, skip='z') for sx in (-1, 1)] + [box(-.205, -.198, .86, .205, -.172, .915, g, bake=V)] + [box(x - .009, -.194, .475, x + .009, -.178, .86, g, bake=V, skip='zZ') for x in (-.095, 0, .095)] + [box(-.12, -.05, .475, .12, .11, .535, 'towel', bake=V, skip='z')]
    f = [box(-.21, -.20, .42, .21, .20, .50, 'linen_white', bake=V, skip='z'), flat(quad((-.2, -.19, .47), (.2, -.19, .47), (.2, -.19, .91), (-.2, -.19, .91), g, bake=V)), flat(quad((.2, -.187, .47), (-.2, -.187, .47), (-.2, -.187, .91), (.2, -.187, .91), g, bake=V))] + [box(sx * .19 - .014, sy * .18 - .014, 0, sx * .19 + .014, sy * .18 + .014, .42, g, bake=V, skip='zZyY' if sy < 0 else 'zZxX') for sx in (-1, 1) for sy in (-1, 1)]; j = lambda P: [join([q for q in P if q.mat == m], m, V) for m in sorted({q.mat for q in P})]
    sc.kind('goldchair', j(c), [j(f)], dist=(46,))


def row_kinds(sc):
    """The Mules and the black cars, for looking at through a gate."""
    for k, b in (('mule_far', 'mule_red'), ('mule_far2', 'mule_blue')): P = [p for p in yard.mule(b) if p.mat != 'strike']; sc.kind(k, over.lean([p.copy() for p in P], 1500, 40), [over.lean([p.copy() for p in P], 420, 50)], dist=(34,), far=150)
    for k, f in (('car_far', big.suburban), ('car_far2', big.escalade)): P = [p for p in f() if p.mat != 'strike']; sc.kind(k, over.lean([p.copy() for p in P], 2200, 34), [over.lean([p.copy() for p in P], 520, 44)], dist=(34,), far=150)
PIT = 1.6
def east_s(GZ, eyes, hgt, high=HIGH_S):
    """From the South Lawn: the steel from its long side, the aeroplane in it, at this end 999 gold chairs, and over them the host."""
    S = Set(); q = np.random.default_rng(999); S.add([p.move(0, 30, 0) for p in over.lean(wreck.facade(plain=True), 3600, 30)]); S.add(steel(np.arange(36, 118, 9.0), range(6, 9)), plane(17000)); S.add([yard.ibeam((x, 126, 0), (x, 126, 13.4), .46, .40, .032, .022, 'steel_primer', (0, 1, 0), 2.6) for x in (-21, 21)], [sliced(yard.beam((x, 117, z), (x, 126, z), .20, .36, 'steel_primer'), 3.1) for x in (-21, 21) for z in (13.1, 4.6)], bake=V)
    x0, y0, x1, y1 = -12.2, 88.0, 12.2, 128.4; S.add(polygon([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], .16, 'marble'), box(x0 - .05, y0 - .05, -.6, x1 + .05, y1 + .05, .155, 'concrete', skip='zZ')); n = 0
    for r_ in range(37):
        for c in range(27): S.put('goldchair', mat4(rotm('z', q.normal(0, .012)), ((c - 12.5) * .565 + (.70 if c >= 13 else -.70), 90.6 + r_ * .985 + q.normal(0, .005), .162)), (t := float(q.uniform(.93, 1)), t, t)); n += 1
    assert n == 999
    for i, (x, y) in enumerate((a, b) for b in (93.5, 104.5, 115.5) for a in (-5.6, 5.6)): S.add([p.rot('z', i * .7).move(x, y, 9.4) for p in over.lean([yard.bagged(2.4, 1.15, i, lit=i < 2)[0]], 300, 60)], tube([(x, y, 9.0), (x, y, 11.3)], .014, 4, 'iron', bake=V)); i < 2 and S.lamp((x, y, 7.9), (46, 31, 17), r=.42, range=60, glow=.022)
    host.afar(S, (0, 131.6, 0)); mast(S, 15.2, 63.2, 10.7, (-1.5, 30, 2), (900, 965, 1070), on=False); mast(S, -15.2, 63.2, 10.7, (2.5, 28, 2), (760, 815, 900), on=False); mast(S, 34, 70, 12.5, (2, 50, 4), (420, 450, 500), (24, 46), 0.0)
    S.at(PI, (SITE[0], SITE[1] + 5.2, GZ - PIT)); up = np.array([0, 5.2, -.99])
    d = crane_(S, 63.0, 21.0, 1.98, 17.0, 5.8); S.spot((52, 26.0, 12.5), d + [0, 0, 1.0], (230, 208, 168), 12, 26, r=.2, range=40); S.spot((47, -21.0, 7.0), d + [0, 0, 1.0], (1250, 1130, 920), 4, 8, r=.2, range=80)
    def move(p): w = np.clip((p[:, 0] - 25.5) / 9, 0, 1) * np.clip((8 - p[:, 2]) / 9.4, 0, 1); return p + EO + up - np.c_[np.zeros((len(p), 2)), (-.99 - GZ - 1.4) * w]
    m, core = MD.mound(list(eyes) + high, [(-26, -8.0, -6, 13.4, 18.4, 16), (25.62, -8.0, -6, 26.0, -.04, 10), (25.62, 10.76, -6, 26.0, 18.4, 10), (25.62, -.04, 4.2, 26.0, 10.76, 16), (13.4, -8.6, -6, 25.6, -8.0, 16)], move, high=high, keep=lambda p: (p[:, 1] < 30) & (p[:, 0] > 13.6) & (p[:, 1] > np.interp(p[:, 0], [25, 30, 63, 80], [-7, -18.0, -21.6, -22.5])) & (p[:, 0] < 92))
    S.pile = m; S.add(m, core); mast(S, 41, -21.0, 9.5, (57, 3, 2.5), (300, 324, 360), (26, 48), GZ); mast(S, 70.5, -21.5, 10.5, (62, 2, 5), (260, 280, 312), (26, 48), GZ)
    breach(S, .16 + 5.2, 5.4, 5.25 - .99, -.99, -1.6); ground_(S, 25.8, -21.2, 63.0, 32, GZ + .07, 5.0); ground_(S, 66.8, -120.5, 152, 32, GZ - PIT, 5.0); ground_(S, 66.8, -143, 152, -120.5, GZ - PIT, 5.0); ground_(S, 62.9, -21.2, 66.8, 32, GZ - .7, 3.0); b = grid(lambda u, v: (63.4 + 3.6 * u, -142.5 + 121.6 * v, GZ + .06 - PIT * u ** .8 + .06 * np.sin(v * 160) * u * (1 - u) * 4), 5, 40, 'mud', uv=False, bake=V); b.UV = None; b = smooth(b, 80); S.add(b if b.N[:, 2].mean() > 0 else b.flip())
    F = [(25.5, -8.3), (30, -20.0), (62.8, -23.4), (63.6, -118.5), (63.9, -139.5), (76, -141.0), (130, -141.0), (146, -110), (147, 20)]; fence(S, F, lambda x, y: float(hgt(np.array(float(x)), np.array(float(y)))) if x < 66 else GZ + .05, bars=[(49, 64), (84, 126)])
    return S
