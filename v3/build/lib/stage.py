"""The stage that hangs on the Monument, of the kind painters and window cleaners stand on, with what somebody left on it; the lamps in the grass that light the stone. +y is away from the wall, and z = 0 is the deck."""
import math, json
import numpy as np
from .mesh import box, tube, lathe, sphere, Part, smooth, join
from .materials import M as mk, MATS
from . import stocklib
L, HW, GATE = 3.2, .37, .55
def mats():
    if 'alu' in MATS: return
    mk('alu', 'metal', .7, (.66, .67, .69), .46, 1.0, nrm=0); mk('rubber', None, 1, (.02, .02, .021), .8); mk('rope', None, 1, (.20, .20, .21), .5, .7); mk('blackpage', None, 1, (.010, .010, .011), .7); mk('hazard', None, 1, (.80, .50, .02), .5); mk('hardboard', None, 1, (.23, .135, .07), .62); mk('notepaper', None, 1, (.52, .51, .48), .85); mk('noteink', None, 1, (.05, .05, .05), .8); mk('notebar', None, 1, (.95, .95, .95), .8, 0, emit=(.42, .43, .45)); mk('ledgreen', None, 1, (.1, 1, .3), 1, 0, emit=(.10, 5.0, .9), flags=2); mk('worklens', None, 1, (1, .95, .85), 1, 0, emit=(15, 12.6, 9.6), flags=2); mk('floodlens', None, 1, (1, 1, 1), 1, 0, emit=(17, 16.6, 15.6), flags=2)
def merged(parts):
    by = {}
    for p in parts: by.setdefault(p.mat, []).append(p)
    return [join(L_, m, 'vtx') if len(L_) > 1 else L_[0] for m, L_ in by.items()]
T = lambda a, b, r, m='alu', s=8: tube([a, b], r, s, m)
def frame():
    P = []
    for i in range(6): y = -HW + .035 + i * (2 * HW - .07) / 6; P.append(box(-L, y, -.030, L, y + (2 * HW - .07) / 6 - .010, 0, 'alu', bevel=.003))
    for x in np.linspace(-L + .1, L - .1, 13): P.append(box(x - .022, -HW, -.085, x + .022, HW, -.032, 'alu'))
    for s, y in ((-1, -HW), (1, HW)):
        P += [T((-L, y, -.10), (L, y, -.10), .021), T((-L, y, .02), (L, y, .02), .017)]; post = [-3.2, -2.13, -1.07, 0, 1.07, 2.13, 3.2] if s < 0 else [-3.2, -2.32, -1.44, -GATE, GATE, 1.44, 2.32, 3.2]
        for x in post: P.append(T((x, y, -.10), (x, y, 1.08), .019))
        for a, b in zip(post, post[1:]):
            if s > 0 and abs(a + b) < .1: continue
            P += [T((a, y, 1.08), (b, y, 1.08), .023), T((a, y, .56), (b, y, .56), .017), box(a, y - .006, .012, b, y + .006, .125, 'alu')]
            for z0, z1 in ((-.10, .02),): n = 3; P += [T((a + (b - a) * k / n, y, z0), (a + (b - a) * (k + .5) / n, y, z1), .008, s=6) for k in range(n)] + [T((a + (b - a) * (k + .5) / n, y, z1), (a + (b - a) * (k + 1) / n, y, z0), .008, s=6) for k in range(n)]
        P += [sphere(.026, 10, 6, 'alu').move(x, y, 1.08) for x in post]
    for x in (-L, L): P += [T((x, -HW, 1.08), (x, HW, 1.08), .023), T((x, -HW, .56), (x, HW, .56), .017), box(x - .006, -HW, .012, x + .006, HW, .125, 'alu')]
    # a chain on the gate, unhooked and hanging
    P.append(tube([(GATE, HW + .02, 1.02 - .30 * k / 7 - .16 * math.sin(math.pi * k / 7) * 0) for k in range(8)], .006, 6, 'hazard'))
    for x in (-2.95, 2.95):
        P += [T((x, y, -.10), (x, y, 2.02), .027) for y in (-HW + .03, HW - .03)] + [tube([(x, -HW + .03, 2.02), (x, -.18, 2.12), (x, .18, 2.12), (x, HW - .03, 2.02)], .027, 8, 'alu'), box(x - .035, -HW + .03, .80, x + .035, HW - .03, .86, 'alu', bevel=.004)]
        P += [box(x - .13, -.12, .86, x + .13, .12, 1.20, 'plastic_grey', bevel=.012), lathe([(0, 1.20), (.088, 1.20), (.092, 1.22), (.092, 1.44), (.080, 1.47), (0, 1.475)], 20, 'steel_red').move(x, 0, 0), box(x - .134, -.05, .93, x + .134, .05, 1.02, 'hazard'), lathe([(0, -.014), (.070, -.014), (.060, 0), (.070, .014), (0, .014)], 18, 'steel').rot('y', math.pi / 2).move(x, 0, 2.03)]
        P += [tube([(x + .20 * math.cos(a), .02 + .16 * math.sin(a), .012 + .010 * a / 6.28) for a in np.linspace(0, 6.28 * 4, 97)], .006, 5, 'rope')]
    for x in (-2.35, 2.35):
        for z in (.30, 1.02): P += [box(x - .02, -.54, z - .02, x + .02, -HW, z + .02, 'alu'), lathe([(0, -.026), (.060, -.026), (.074, -.016), (.074, .016), (.060, .026), (0, .026)], 18, 'rubber').rot('y', math.pi / 2).move(x, -.545, z)]
    # the wire to the switches, along the rail
    c = [(-2.95, HW - .10, 1.12)]; c += [(x, HW + .015, 1.02 - .05 * abs(math.sin(x * 2.9))) for x in np.linspace(-2.6, -.7, 14)] + [(-.55, HW, .10), (0, HW - .02, .004), (.55, HW, .10)] + [(x, HW + .015, 1.0 - .05 * abs(math.sin(x * 2.9))) for x in (.7, .85)]; P.append(tube(c, .007, 6, 'plastic_black')); return merged(P)
def switch():
    x, y = 1.0, HW - .075; P = [box(x - .085, y - .055, .80, x + .085, y + .055, 1.06, 'plastic_grey', bevel=.010), box(x - .070, y - .060, .82, x + .070, y - .054, 1.04, 'plastic_black', bevel=.002), lathe([(0, 0), (.026, 0), (.026, .010), (.016, .016), (0, .016)], 16, 'chrome').rot('x', math.pi / 2).move(x, y - .058, .905), T((x, y - .066, .905), (x + .012, y - .135, .950), .0065, 'chrome'), sphere(.021, 14, 9, 'steel_red').move(x + .014, y - .142, .955)]
    P += [sphere(.012, 10, 6, 'ledgreen').move(x - .036, y - .060, 1.005), sphere(.012, 10, 6, 'led').move(x + .036, y - .060, 1.005)]; return merged(P)
LAMP = (-1.62, .30, 1.96)
def lamp():
    x, y, z = LAMP; P = [T((x, HW - .02, 1.0), (x, HW - .02, 1.93), .014), box(x - .03, HW - .06, 1.02, x + .03, HW + .03, 1.12, 'plastic_black', bevel=.005)]; H = [box(-.15, -.035, -.10, .15, .035, .10, 'plastic_black', bevel=.010), box(-.128, -.040, -.080, .128, -.034, .080, 'worklens')] + [box(-.14 + .04 * k, .034, -.085, -.132 + .04 * k, .062, .085, 'plastic_black') for k in range(8)]
    for p in H: p.rot('x', .30).move(x, y, z)
    return merged(P + H)
def note():
    """A clipboard on the rail: one white sheet, struck out in white. It opens Claude's account."""
    P = [box(-.122, -.004, -.168, .122, .0, .168, 'hardboard', bevel=.003), box(-.050, .0, .132, .050, .013, .166, 'steel', bevel=.003), box(-.020, .010, .150, .020, .020, .172, 'steel', bevel=.003), box(-.106, .0002, -.158, .106, .0022, .138, 'notepaper')]; r = np.random.default_rng(12); z = .100
    P.append(box(-.090, .0022, .108, -.012, .0027, .118, 'noteink'))
    for i in range(19):
        z -= .0118; x = -.090; end = .090 if i % 6 != 5 else -.02
        if i % 6 == 5: z -= .006
        while x < end - .012:
            w = min(float(r.uniform(.012, .046)), end - x); bar = r.random() < .30; P.append(box(x, .0022, z - (.0036 if bar else .0014), x + w - .004, .0030 if bar else .0026, z + (.0036 if bar else .0014), 'notebar' if bar else 'noteink')); x += w
    for p in P: p.rot('x', -.20).move(-.62, -HW + .034, .915)
    return merged(P)
def flood():
    """One of the lamps in the grass: +y looks at the stone."""
    P = [box(-.40, -.34, -.22, .40, .34, .06, 'concrete', bevel=.02)] + [box(s * .33 - .015, -.05, .06, s * .33 + .015, .05, .44, 'iron') for s in (-1, 1)]; H = [box(-.30, -.09, -.20, .30, .11, .20, 'plastic_black', bevel=.02), box(-.268, .108, -.168, .268, .116, .168, 'floodlens')] + [box(-.27 + .06 * k, -.15, -.17, -.262 + .06 * k, -.088, .17, 'plastic_black') for k in range(10)] + [box(-.31, .11, .19, .31, .22, .205, 'plastic_black')]
    for p in H: p.rot('x', 1.02).move(0, 0, .46)
    return merged(P + H)
# what was left on it, from the stock of household things: name -> size, where, which way
LEFT = [('ph_boombox', .42, (-.98, -.24, 0), 2.75), ('ph_modified_thermos', .28, (-1.38, .22, 0), .4), ('45381c7f838540d88ed85cd2f00cb35b', .11, (-1.24, .17, 0), 1.2), ('ph_garden_gloves_01', .27, (1.86, .20, 0), .9), ('d04d521bd0a049719f2199159e24d981', .31, (2.10, -.14, 0), 0), ('ph_WetFloorSign_01', .60, (-2.18, .12, 0), 1.9), ('ph_multi_cleaner_bottle', .25, (2.38, .16, 0), 2.2), ('ph_cigarette_pack', .10, (-1.52, .27, 0), 2.0)]
def put(sc, at, wall, room, up):
    """at: the deck's middle, at rest; wall: how far behind it the stone is. Everything here goes up together."""
    from .scene import mat4, rotm; from .props import carton, merged as pm; mats(); names = []
    sc.kind('stage', frame(), dist=()); sc.kind('stage_switch', switch(), dist=()); sc.kind('stage_lamp', lamp(), dist=()); sc.kind('stage_note', note(), dist=())
    for n in ('stage', 'stage_switch', 'stage_lamp', 'stage_note'): sc.put(n, mat4(None, at), room=room); names.append(n)
    ix = stocklib.index(); SH = stocklib.Sheet(cols=3)
    for k, (n, size, p, a) in enumerate(LEFT):
        if n not in ix: print('  missing', n); continue
        Ls, s, meta = SH.add(ix[n]); f = size / float(np.max(s)); nm = f'left_{k}'
        for q in Ls: q.V = q.V * f; q.V[:, 2] -= q.V[:, 2].min(); q.V[:, :2] -= (q.V[:, :2].min(0) + q.V[:, :2].max(0)) / 2
        sc.kind(nm, [Ls[0]], [[Ls[1]], [Ls[2]]], dist=(5, 14), far=60); sc.put(nm, mat4(rotm('z', a), (at[0] + p[0], at[1] + p[1], at[2] + .001)), room=room); names.append(nm)
    SH.write(sc.out / 'left'); (sc.out / 'credits.json').write_text(json.dumps({k: {a: v[a] for a in ('name', 'user', 'lic', 'url')} for k, v in SH.credits.items()}))
    # black sheets, a boxful and a pile, still to be hung
    r_ = np.random.default_rng(4); pile = [box(-.108, -.14, 0, .108, .14, .0045, 'blackpage').rot('z', r_.normal(0, .05)).move(r_.normal(0, .003), r_.normal(0, .003), .0045 * k) for k in range(26)]; sc.kind('stage_pile', merged(pile), dist=()); sc.put('stage_pile', mat4(rotm('z', 1.45), (at[0] + .62, at[1] - .16, at[2])), room=room); names.append('stage_pile')
    sc.kind('stage_box', pm(carton(open_=True, label=False)) + merged([box(-.108 + r_.normal(0, .002), -.14, .02, .108, .14, .225, 'blackpage')]), dist=()); sc.put('stage_box', mat4(rotm('z', .12), (at[0] + 1.42 - .30, at[1] - .13, at[2])), room=room); names.append('stage_box'); return names
