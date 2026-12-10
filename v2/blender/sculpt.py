"""Sculpture for the Library, modelled from words.

The photographs that show a sculpture were not looked at; what stands here is built from what each photograph's written
description says the thing is: a turtle figurine, a white bust, a statue resembling a Terracotta Warrior. Animals and
objects are modelled as described. Figures are modelled as figures and have no faces. Whatever a description leaves
without a form stays under its dust sheet, and so does every child and every nude.

Each form is clay first: balls, ellipsoids and capsules that run together (Blender's metaballs), turned into a mesh
and thinned. Front is -y, up is z, and each form is made about a metre big and scaled to its size afterwards.
"""
import bpy, math, random
from mathutils import Vector, Matrix, Quaternion, Euler
import kit as K

KM = .5748          # a metaball's surface sits at this fraction of its radius (threshold .6, stiffness 2)
rad = math.radians
_n = [0]


class Clay:
    def __init__(s): s.e = []

    def ball(s, p, r): s.e.append(('BALL', Vector(p), r / KM, None, None)); return s

    def ell(s, p, r, rot=None):
        m = max(r); q = Euler(tuple(map(rad, rot))).to_quaternion() if rot else None
        s.e.append(('ELLIPSOID', Vector(p), m / KM, tuple(max(.02, x / m) for x in r), q)); return s

    def cap(s, a, b, r):
        a, b = Vector(a), Vector(b); d = b - a
        s.e.append(('CAPSULE', (a + b) / 2, r / KM, (d.length / 2, 1, 1), Vector((1, 0, 0)).rotation_difference(d))); return s

    def limb(s, pts, r):
        """A chain of capsules through pts; r one radius or one per joint."""
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        for i in range(len(pts) - 1): s.cap(pts[i], pts[i + 1], (rs[i] + rs[i + 1]) / 2)
        return s

    def pair(s, fn, p, *a, **k):
        """The same thing on both sides: its point (or its chain of points) mirrored in x."""
        mir = lambda v: Vector((-v[0], v[1], v[2])); k2 = dict(k)
        if k2.get('rot'): k2['rot'] = (k2['rot'][0], -k2['rot'][1], -k2['rot'][2])
        getattr(s, fn)(p, *a, **k); getattr(s, fn)([mir(x) for x in p] if fn == 'limb' else mir(p), *a, **k2); return s

    def mesh(s, res=.012):
        _n[0] += 1; nm = f'clay{_n[0]:04d}q'; mb = bpy.data.metaballs.new(nm); mb.resolution = res; mb.render_resolution = res; mb.threshold = .6
        for kind, co, r, size, q in s.e:
            e = mb.elements.new(type=kind); e.co = co; e.radius = r
            if size: e.size_x, e.size_y, e.size_z = size
            if q: e.rotation = q
        ob = bpy.data.objects.new(nm, mb); bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb); return me

    def geo(s, tris=1300, res=.012, wire=None):
        return thin(s.mesh(res), tris, wire)


def thin(me, tris, wire=None):
    """Decimate a mesh to about `tris` triangles (and, for a wire piece, keep only its edges as rods)."""
    _n[0] += 1; ob = bpy.data.objects.new(f'thin{_n[0]}', me); bpy.context.scene.collection.objects.link(ob)
    n0 = sum(len(p.vertices) - 2 for p in me.polygons)
    if n0 > tris: m = ob.modifiers.new('thin', 'DECIMATE'); m.ratio = tris / n0
    if wire: w = ob.modifiers.new('wire', 'WIREFRAME'); w.thickness = wire; w.use_replace = True; w.use_even_offset = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    g = K.Geo().add([tuple(v.co) for v in out.vertices], [tuple(p.vertices) for p in out.polygons])
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(out); bpy.data.meshes.remove(me); return g


def fit(parts, size, axis='z'):
    """Scale a list of (geo, material key) so the whole is `size` along z (or its longest side), standing on z = 0, centred."""
    vs = [p for g, _ in parts for p in g.v]; lo = [min(p[i] for p in vs) for i in range(3)]; hi = [max(p[i] for p in vs) for i in range(3)]
    ext = hi[2] - lo[2] if axis == 'z' else max(hi[i] - lo[i] for i in range(3)); k = size / ext
    M = Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    return [(K.Geo().merge(g, M), m) for g, m in parts]


def lathe(pts, seg=20):
    p = K.Profile(*pts[0])
    for a in pts[1:]: p.to(*a)
    return K.lathe(p, seg)


# ------------------------------------------------------------------ animals
def quadruped(c, L=.46, h=.36, br=.11, leg=.03, neck=(.22, 55, .055), head=(.12, .045), drop=20):
    """Barrel, four legs, neck and head. Returns the poll (top of the neck), the muzzle and the height of the back."""
    z = h + br * .85; c.ell((0, 0, z), (br * .8, L / 2 + br * .45, br * .92)); c.ell((0, -L / 2 + .03, z + br * .08), (br * .88, br * .85, br * 1.02)); c.ell((0, L / 2 - .03, z + br * .06), (br * .9, br * .9, br))
    for sy, kick in ((-L / 2 + .02, -.012), (L / 2 - .01, .035)):
        for sx in (-1, 1): c.limb([(sx * br * .5, sy, z - br * .35), (sx * br * .55, sy + kick, h * .5), (sx * br * .55, sy + kick * .3, leg * .9)], [leg * 1.35, leg * .8, leg * .95])
    a = rad(neck[1]); n0 = Vector((0, -L / 2 - br * .1, z + br * .3)); n1 = n0 + Vector((0, -math.cos(a), math.sin(a))) * neck[0]; c.limb([n0, n1], [neck[2] * 1.3, neck[2] * .9])
    d = rad(drop); mz = n1 + Vector((0, -math.cos(d), -math.sin(d))) * head[0]; c.limb([n1 + Vector((0, .01, .01)), mz], [head[1] * 1.2, head[1] * .75])
    return n1, mz, z


def horse(M, mat):
    c = Clay(); n1, mz, z = quadruped(c, L=.5, h=.4, br=.105, leg=.026, neck=(.27, 58, .05), head=(.17, .042), drop=38)
    c.pair('ell', (.028, n1.y + .02, n1.z + .06), (.012, .014, .04)); c.limb([(0, .3, z + .06), (0, .4, z - .02), (0, .43, .2)], [.028, .03, .018])
    c.limb([(0, -.24, z + .13), (0, n1.y + .05, n1.z + .01)], [.03, .026])          # the mane's ridge
    return [(c.geo(1500), mat)]


def bull(M, mat):
    c = Clay(); n1, mz, z = quadruped(c, L=.5, h=.24, br=.16, leg=.042, neck=(.1, 12, .1), head=(.13, .07), drop=35)
    c.ell((0, -.22, z + .15), (.09, .12, .08)); c.pair('limb', [(.05, n1.y, n1.z + .05), (.15, n1.y - .02, n1.z + .08), (.19, n1.y - .05, n1.z + .17)], [.024, .02, .012])
    c.limb([(0, .33, z + .08), (0, .37, z - .12), (0, .37, .16)], [.02, .016, .022])
    return [(c.geo(1500), mat)]


def lion(M, mat):
    c = Clay(); n1, mz, z = quadruped(c, L=.5, h=.25, br=.1, leg=.034, neck=(.1, 38, .07), head=(.11, .06), drop=8)
    c.ell((0, n1.y + .07, n1.z - .03), (.125, .1, .15)); c.ell((0, n1.y + .14, n1.z - .09), (.11, .1, .12)); c.pair('ball', (.065, n1.y + .02, n1.z + .1), .026); c.ell((0, mz.y, mz.z - .01), (.05, .04, .04))
    c.limb([(0, .31, z + .03), (0, .43, z - .08), (0, .52, z - .14), (0, .6, z - .08)], [.02, .016, .014, .014]); c.ball((0, .62, z - .06), .033)
    return [(c.geo(1500), mat)]


def beast(M, mat):
    """An animal, species not given: four legs, a head, a tail."""
    c = Clay(); n1, mz, z = quadruped(c, L=.44, h=.26, br=.1, leg=.034, neck=(.12, 40, .06), head=(.11, .05), drop=15)
    c.pair('ell', (.04, n1.y + .02, n1.z + .05), (.02, .015, .04)); c.limb([(0, .28, z + .05), (0, .4, z - .06)], [.022, .014])
    return [(c.geo(1300), mat)]


def beasts2(M, mat):
    a = beast(M, mat)[0][0]; g = K.Geo().merge(a, Matrix.Translation((-.14, 0, 0)) @ Matrix.Rotation(rad(12), 4, 'Z')).merge(a, Matrix.Translation((.14, .03, 0)) @ Matrix.Rotation(rad(168), 4, 'Z'))
    return [(g, mat), (K.Geo().box(-.34, .34, -.36, .36, -.04, 0), mat)]


def elephant(M, mat):
    c = Clay(); n1, mz, z = quadruped(c, L=.4, h=.24, br=.19, leg=.06, neck=(.07, 20, .13), head=(.1, .12), drop=40)
    hd = Vector((0, n1.y - .05, n1.z)); c.ball(hd, .125); c.limb([hd + Vector((0, -.1, -.03)), hd + Vector((0, -.17, -.17)), hd + Vector((0, -.17, -.33)), hd + Vector((0, -.22, -.4))], [.055, .042, .032, .026])
    c.pair('ell', (.15, hd.y + .07, hd.z - .01), (.035, .11, .15), rot=(0, 0, 28)); c.pair('limb', [(.055, hd.y - .11, hd.z - .1), (.07, hd.y - .2, hd.z - .13)], [.018, .012])
    c.limb([(0, .33, z + .05), (0, .37, .22)], [.018, .014])
    return [(c.geo(1600), mat)]


def turtle(M, mat):
    c = Clay(); c.ell((0, 0, .11), (.2, .26, .1)); c.ell((0, 0, .06), (.21, .27, .05)); c.limb([(0, -.24, .08), (0, -.34, .11)], [.045, .04]); c.ball((0, -.37, .115), .055)
    c.pair('ell', (.23, -.19, .045), (.12, .055, .024), rot=(0, 0, -38)); c.pair('ell', (.2, .22, .04), (.085, .05, .022), rot=(0, 0, 40)); c.limb([(0, .26, .05), (0, .33, .035)], [.025, .012])
    return [(c.geo(1100), mat)]


def turtles2(M, mat):
    a = turtle(M, mat)[0][0]; g = K.Geo().merge(a).merge(a, Matrix.Translation((.02, .03, .165)) @ Matrix.Rotation(rad(24), 4, 'Z') @ Matrix.Scale(.72, 4))
    return [(g, mat)]


def frog(M, mat):
    c = Clay(); c.ell((0, .05, .17), (.15, .17, .12), rot=(-38, 0, 0)); c.ell((0, -.12, .29), (.13, .11, .065)); c.pair('ball', (.08, -.11, .37), .048)
    c.pair('limb', [(.11, -.06, .2), (.14, -.13, .1), (.15, -.2, .03)], [.04, .03, .035]); c.pair('ell', (.2, .13, .09), (.075, .14, .08), rot=(0, 0, 25)); c.pair('ell', (.24, .0, .03), (.045, .12, .03), rot=(0, 0, -15))
    return [(c.geo(1200), mat)]


def lizard(M, mat):
    c = Clay(); c.limb([(0, -.3, .06), (0, -.2, .055), (.02, 0, .06), (0, .16, .055), (-.06, .3, .04), (-.02, .42, .03), (.08, .5, .025)], [.045, .04, .055, .045, .03, .02, .012])
    c.ell((0, -.33, .065), (.05, .07, .035))
    for sx, y, k in ((1, -.14, -1), (-1, -.14, -1), (1, .14, 1), (-1, .14, 1)): c.limb([(sx * .03, y, .05), (sx * .13, y + k * .02, .06), (sx * .17, y + k * .09, .025)], [.03, .022, .022])
    return [(c.geo(1100), mat)]


def cat(M, mat):
    c = Clay(); c.ell((0, .03, .2), (.12, .14, .2)); c.ell((0, .08, .1), (.15, .15, .1)); c.ball((0, -.05, .47), .095); c.pair('ell', (.055, -.04, .57), (.03, .016, .05), rot=(0, 12, 0))
    c.pair('limb', [(.05, -.08, .3), (.05, -.11, .04)], [.04, .034]); c.limb([(.1, .16, .05), (.2, .05, .04), (.16, -.12, .035)], [.035, .03, .024]); c.ell((0, -.13, .44), (.04, .04, .032))
    return [(c.geo(1100), mat)]


def bird(M, mat):
    c = Clay(); c.ell((0, 0, .3), (.1, .17, .11), rot=(-25, 0, 0)); c.ball((0, -.13, .42), .075); c.limb([(0, -.19, .42), (0, -.26, .405)], [.03, .012]); c.ell((0, .2, .22), (.06, .14, .022), rot=(-32, 0, 0))
    c.pair('ell', (.085, .03, .3), (.03, .13, .07), rot=(-28, 0, 0)); c.pair('limb', [(.035, .0, .22), (.035, -.01, .09)], [.02, .016])
    base = lathe([(.14, 0), (.14, .05), (.1, .09), (0, .09)], 16)
    return [(c.geo(1000), mat), (base, mat)]


def fish(M, mat):
    c = Clay(); c.ell((0, 0, .42), (.07, .3, .14), rot=(14, 0, 0)); c.ell((0, .36, .52), (.022, .1, .16), rot=(14, 0, 0)); c.ell((0, .02, .57), (.02, .12, .06), rot=(14, 0, 0)); c.pair('ell', (.07, -.08, .34), (.02, .07, .04), rot=(20, 0, 30))
    c.limb([(0, .02, .3), (0, .0, .06)], [.022, .022]); base = lathe([(.13, 0), (.13, .04), (.05, .07), (0, .07)], 16)
    return [(c.geo(900), mat), (base, mat)]


def gorilla(M, mat):
    """An ape's head and shoulders."""
    c = Clay(); c.ell((0, .03, .44), (.15, .17, .17)); c.ell((0, .06, .62), (.075, .13, .09)); c.ell((0, -.12, .5), (.15, .05, .035)); c.ell((0, -.16, .36), (.105, .1, .085)); c.ell((0, -.2, .33), (.07, .05, .03))
    c.pair('ell', (.155, .05, .43), (.022, .035, .045)); c.ell((0, .08, .16), (.33, .17, .16)); c.limb([(0, .05, .2), (0, .04, .34)], [.13, .11])
    return [(c.geo(1400), mat)]


def flamingo(M, mat):
    c = Clay(); c.ell((0, .02, .6), (.09, .17, .1), rot=(-12, 0, 0)); c.limb([(0, -.1, .64), (0, -.2, .7), (0, -.16, .82), (0, -.1, .92), (0, -.14, 1.0)], [.04, .03, .026, .026, .03]); c.ball((0, -.17, 1.01), .042)
    c.limb([(0, -.2, 1.0), (0, -.27, .97), (0, -.29, .92)], [.024, .02, .012]); c.limb([(.02, .04, .52), (.02, .03, .06)], [.02, .017]); c.limb([(-.02, .04, .52), (-.03, .12, .36), (-.02, .05, .3)], [.02, .017, .015])
    c.ell((0, .2, .58), (.04, .09, .05), rot=(-30, 0, 0)); crown = K.Geo().merge(lathe([(.035, 0), (.045, .03), (.04, .03), (.03, 0)], 10), Matrix.Translation((0, -.165, 1.045)))
    for i in range(5): a = i * math.tau / 5; crown.merge(lathe([(.012, 0), (0, .035)], 6), Matrix.Translation((math.cos(a) * .04, -.165 + math.sin(a) * .04, 1.07)))
    base = lathe([(.15, 0), (.15, .04), (0, .04)], 18)
    return [(c.geo(1300), mat), (crown, M['brass']), (base, mat)]


def gargoyle(M, mat):
    c = Clay(); c.ell((0, .06, .3), (.14, .17, .2), rot=(-35, 0, 0)); c.ball((0, -.16, .52), .1); c.ell((0, -.26, .49), (.06, .07, .05)); c.pair('limb', [(.06, -.12, .6), (.1, -.1, .7)], [.03, .012])
    c.pair('limb', [(.11, -.06, .36), (.13, -.17, .2), (.12, -.2, .03)], [.05, .04, .045]); c.pair('limb', [(.13, .12, .22), (.2, -.02, .16), (.19, .04, .03), (.19, -.07, .03)], [.07, .055, .04, .04])
    c.pair('limb', [(.07, .16, .5), (.22, .24, .82), (.36, .3, .6), (.3, .28, .36)], [.04, .035, .035, .018]); c.pair('ell', (.24, .255, .6), (.09, .028, .2), rot=(0, -18, -20)); c.limb([(0, .2, .12), (.12, .3, .04), (.25, .22, .03)], [.035, .025, .015])
    base = K.Geo().box(-.28, .28, -.3, .36, -.06, 0)
    return [(c.geo(1700), mat), (base, mat)]


def bear(M, mat):
    """A bear on its hind legs holding a plank over its head."""
    c = Clay(); c.ell((0, 0, .4), (.16, .14, .22)); c.pair('limb', [(.08, 0, .26), (.1, -.02, .04)], [.075, .065]); c.pair('ell', (.1, -.05, .03), (.06, .09, .035))
    c.ball((0, -.01, .72), .11); c.ell((0, -.11, .7), (.05, .06, .045)); c.pair('ball', (.085, 0, .81), .04); c.pair('limb', [(.14, 0, .56), (.22, 0, .76), (.2, 0, .93)], [.06, .05, .045])
    plank = K.Geo().box(-.36, .36, -.07, .07, .95, .985)
    return [(c.geo(1300), mat), (plank, mat)]


def centaur(M, mat):
    """A centaur playing a horn. The figure has no face."""
    c = Clay(); z = .36 + .11 * .85; c.ell((0, 0, z), (.095, .31, .11)); c.ell((0, -.21, z + .01), (.1, .1, .115)); c.ell((0, .21, z + .01), (.1, .105, .11))
    for sy, kick in ((-.22, -.01), (.22, .03)):
        for sx in (-1, 1): c.limb([(sx * .055, sy, z - .02), (sx * .06, sy + kick, .17), (sx * .06, sy, .025)], [.045, .03, .032])
    c.limb([(0, .3, z + .06), (0, .38, z - .05), (0, .39, .2)], [.03, .028, .02]); c.ell((0, -.25, z + .2), (.085, .06, .13)); c.ell((0, -.26, z + .32), (.11, .06, .05)); c.limb([(0, -.26, z + .36), (0, -.265, z + .41)], [.03, .028])
    c.ell((0, -.27, z + .47), (.05, .058, .066)); hy, hz = -.33, z + .46
    c.limb([(.11, -.26, z + .33), (.15, -.34, z + .3), (.06, -.42, z + .43)], [.035, .03, .026]); c.limb([(-.11, -.26, z + .33), (-.14, -.38, z + .28), (-.04, -.52, z + .45)], [.035, .03, .026])
    horn = K.Geo().merge(lathe([(.012, 0), (.02, .2), (.05, .3), (0, .3)], 10), Matrix.Translation((0, hy, hz)) @ Matrix.Rotation(rad(80), 4, 'X'))
    base = K.Geo().box(-.2, .2, -.42, .46, -.07, 0)
    return [(c.geo(1800), mat), (horn, mat), (base, mat)]


# ------------------------------------------------------------------ objects
def egg(M, mat, stand='wood'):
    e = lathe([(0, 0)] + [(.19 * math.sin(t) * (1 - .12 * math.cos(t)), .27 - .27 * math.cos(t)) for t in [i * math.pi / 14 for i in range(1, 14)]] + [(0, .54)], 22)
    g = K.Geo().merge(e, Matrix.Translation((0, 0, .1))); st = lathe([(.15, 0), (.15, .03), (.09, .05), (.09, .13), (.115, .17), (.105, .17), (.075, .13), (.075, .06), (0, .06)], 20)
    return [(g, mat), (st, M[stand] if stand else mat)]


def sphere(M, mat):
    g = K.Geo().merge(lathe([(0, 0)] + [(.22 * math.sin(i * math.pi / 14), .22 - .22 * math.cos(i * math.pi / 14)) for i in range(1, 14)] + [(0, .44)], 24), Matrix.Translation((0, 0, .11)))
    st = lathe([(.17, 0), (.17, .04), (.12, .07), (.12, .15), (.15, .19), (.135, .19), (.1, .15), (.1, .07), (0, .07)], 20)
    return [(g, mat), (st, M['wood'])]


def shell(M, mat, stand=None, tall=False):
    """A fan-shaped shell, ribbed, on a stand."""
    c = Clay(); n = 9
    for i in range(n): a = rad(-64 + 128 * i / (n - 1)); c.limb([(0, 0, .0), (math.sin(a) * .2, -.035 * math.cos(a), math.cos(a) * .2), (math.sin(a) * .36, 0, math.cos(a) * .36)], [.045, .042, .034])
    c.ell((0, .0, -.01), (.09, .04, .05)); h = .5 if tall else .14; st = lathe([(.13, 0), (.13, .03), (.03, .06), (.03, h), (.06, h + .02), (0, h + .02)], 14)
    g = K.Geo().merge(c.geo(1400), Matrix.Translation((0, 0, h + .05)))
    return [(g, mat), (st, M[stand] if stand else mat)]


def zee(M, mat):
    """An angular, mirror-finished letter, something like a Z."""
    t = .11; P = [(-.3, .9), (.3, .9), (.3, .72), (-.06, .2), (.3, .2), (.3, 0), (-.3, 0), (-.3, .2), (.06, .72), (-.3, .72)]
    g = K.Geo(); n = len(P); g.add([(x, -t, z) for x, z in P] + [(x, t, z) for x, z in P], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(0, 1, 2, 8, 9), (2, 3, 7, 8), (3, 4, 5, 6, 7), (n + 9, n + 8, n + 2, n + 1, n), (n + 8, n + 7, n + 3, n + 2), (n + 7, n + 6, n + 5, n + 4, n + 3)])
    return [(K.fix_winding(g), mat)]


def wirecage(M, mat):
    c = Clay(); c.ell((0, 0, .45), (.26, .22, .42)); c.ell((.12, .05, .62), (.2, .2, .22))
    return [(c.geo(130, .03, wire=.012), mat), (K.Geo().box(-.2, .2, -.2, .2, 0, .03), mat)]


def wireanimal(M, mat):
    c = Clay(); quadruped(c, L=.44, h=.26, br=.1, leg=.034, neck=(.12, 40, .06), head=(.11, .05), drop=15)
    return [(c.geo(150, .02, wire=.008), mat)]


def root(M, mat):
    r = random.Random(7); c = Clay(); c.ell((0, 0, .5), (.12, .1, .18))
    for i in range(7):
        a = i * math.tau / 7 + r.uniform(-.3, .3); p = [Vector((math.cos(a) * .06, math.sin(a) * .06, .42))]
        for j in range(3): p.append(p[-1] + Vector((math.cos(a + r.uniform(-.5, .5)) * r.uniform(.08, .15), math.sin(a + r.uniform(-.5, .5)) * r.uniform(.08, .15), -r.uniform(.1, .17))))
        c.limb([(v.x, v.y, max(.03, v.z)) for v in p], [.06, .045, .03, .02])
    for i in range(3): a = r.uniform(0, math.tau); c.limb([(0, 0, .6), (math.cos(a) * .1, math.sin(a) * .1, .78 + i * .05), (math.cos(a) * .22, math.sin(a) * .2, .9 + i * .08)], [.06, .04, .02])
    return [(c.geo(1500), mat)]


def leaf(M, mat):
    """One leaf, curled, on a stem."""
    g = K.Geo(); nt, nu = 12, 6; P = {}
    for side, off in ((0, 0), (1, .014)):
        for i in range(nt + 1):
            t = i / nt; w = .19 * math.sin(math.pi * t ** .75) ** .9 + .004
            for j in range(nu + 1): u = j / nu * 2 - 1; P[side, i, j] = (u * w, -.3 * t * t + .1 * u * u * (1 - t) + .02 * abs(u) + off, .14 + t * .68)
    vs = [P[s_, i, j] for s_ in (0, 1) for i in range(nt + 1) for j in range(nu + 1)]; ix = lambda s_, i, j: s_ * (nt + 1) * (nu + 1) + i * (nu + 1) + j; fs = []
    for i in range(nt):
        for j in range(nu): fs += [(ix(0, i, j), ix(0, i + 1, j), ix(0, i + 1, j + 1), ix(0, i, j + 1)), (ix(1, i, j), ix(1, i, j + 1), ix(1, i + 1, j + 1), ix(1, i + 1, j))]
    for i in range(nt): fs += [(ix(0, i, 0), ix(1, i, 0), ix(1, i + 1, 0), ix(0, i + 1, 0)), (ix(0, i, nu), ix(0, i + 1, nu), ix(1, i + 1, nu), ix(1, i, nu))]
    g.add(vs, fs); stem = lathe([(.014, 0), (.011, .16), (0, .16)], 8); foot = lathe([(.12, 0), (.12, .03), (0, .03)], 14)
    return [(K.fix_winding(g), mat), (stem, mat), (foot, mat)]


def abstract_a(M, mat):
    """A slab that turns as it rises."""
    c = Clay(); n = 12
    for i in range(n): t = i / (n - 1); c.ell((0, 0, .08 + t * .78), (.16 - .06 * t, .05, .07), rot=(0, 0, t * 150))
    return [(c.geo(1000), mat)]


def abstract_b(M, mat):
    """A pierced ring on a foot."""
    c = Clay(); n = 22
    for i in range(n): a = i * math.tau / n; c.ball((math.cos(a) * .24, 0, .38 + math.sin(a) * .26), .05 + .025 * math.sin(a * 2 + 1))
    c.limb([(0, 0, .04), (0, 0, .12)], [.09, .06])
    return [(c.geo(1000), mat)]


def abstract_c(M, mat):
    """Rough stones, one on another."""
    r = random.Random(11); c = Clay(); z = 0
    for i, s in enumerate((.26, .2, .15, .1)): h = s * .62; c.ell((r.uniform(-.03, .03), r.uniform(-.03, .03), z + h * .9), (s, s * r.uniform(.75, .95), h), rot=(r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(0, 180))); z += h * 1.55
    return [(c.geo(900), mat)]


def abstract_d(M, mat):
    """Tongues rising from one foot."""
    r = random.Random(5); c = Clay(); c.ell((0, 0, .06), (.14, .12, .06))
    for i in range(5): a = i * math.tau / 5; c.limb([(math.cos(a) * .04, math.sin(a) * .04, .08), (math.cos(a) * .12, math.sin(a) * .1, .36 + i * .03), (math.cos(a + .7) * .06, math.sin(a + .7) * .06, .62 + i * .06)], [.06, .05, .02])
    return [(c.geo(1000), mat)]


def legs(M, mat):
    """A pair of legs from below the knee, in ballet slippers."""
    c = Clay()
    for sx, y in ((.075, 0), (-.075, .06)):
        c.limb([(sx, y + .03, .56), (sx, y + .045, .4), (sx, y + .03, .2), (sx, y + .02, .09)], [.058, .068, .04, .036]); c.ell((sx, y - .045, .035), (.036, .1, .032)); c.ball((sx, y + .03, .05), .04)
    return [(c.geo(1000), mat), (K.Geo().box(-.17, .17, -.2, .17, -.03, 0), mat)]


def base(M, mat):
    """A statue's base with nothing on it."""
    g = K.Geo().box(-.3, .3, -.3, .3, 0, .08); g.box(-.24, .24, -.24, .24, .08, .3); g.box(-.27, .27, -.27, .27, .3, .36)
    return [(g, mat)]


# ------------------------------------------------------------------ figures: forms without faces
def torso(c, at=(0, 0, 0), lean=0.0, head=True):
    """Chest, shoulders, neck and a smooth ovoid for a head. Returns the shoulder points."""
    x, y, z = at; ly = -lean
    c.ell((x, y + ly * .3, z + .68), (.105, .07, .12)); c.ell((x, y + ly * .5, z + .77), (.135, .062, .05)); c.limb([(x, y + ly * .6, z + .81), (x, y + ly * .7, z + .86)], [.034, .03])
    if head: c.ell((x, y + ly * .8 - .005, z + .925), (.056, .064, .074))
    return Vector((x + .135, y + ly * .5, z + .78)), Vector((x - .135, y + ly * .5, z + .78))


def arms(c, sh, pose='down', r=.03):
    R, L = sh
    for S, k in ((R, 1), (L, -1)):
        if pose == 'down': c.limb([S, S + Vector((k * .03, 0, -.2)), S + Vector((k * .02, -.04, -.38))], [r * 1.1, r, r * .9])
        elif pose == 'front': c.limb([S, S + Vector((k * .03, -.03, -.19)), S + Vector((-k * .1, -.12, -.24))], [r * 1.1, r, r * .9])
        elif pose == 'up': c.limb([S, S + Vector((k * .07, 0, .17)), S + Vector((k * .03, -.01, .36))], [r * 1.1, r, r * .9])
        elif pose == 'lap': c.limb([S, S + Vector((k * .02, -.03, -.2)), S + Vector((-k * .03, -.2, -.3))], [r * 1.1, r, r * .9])


def robe(c, at=(0, 0, 0), flare=.15, z0=.02):
    x, y, z = at; c.ell((x, y, z + .5), (.1, .075, .12)); c.ell((x, y, z + .32), (.11, .085, .16)); c.ell((x, y, z + .15), (flare * .9, flare * .72, .13)); c.ell((x, y, z + z0 + .03), (flare, flare * .8, .04))


def standing(M, mat, pose='down', flare=.15, slab=True):
    c = Clay(); robe(c, flare=flare); arms(c, torso(c), pose)
    return [(c.geo(1300), mat)] + ([(K.Geo().box(-.16, .16, -.14, .14, -.04, 0), mat)] if slab else [])


def warrior(M, mat):
    """A standing soldier in a long tunic, hair in a knot, on a square slab: a statue resembling a Terracotta Warrior."""
    c = Clay(); sh = torso(c); arms(c, sh, 'down', .034); c.ell((0, 0, .52), (.125, .09, .13)); c.ell((0, 0, .4), (.145, .105, .07)); c.ball((.015, .03, 1.0), .03)
    c.pair('limb', [(.055, 0, .4), (.06, 0, .2), (.06, -.01, .05)], [.06, .05, .045]); c.pair('ell', (.06, -.05, .025), (.045, .09, .03))
    return [(c.geo(1500), mat), (K.Geo().box(-.16, .16, -.16, .16, -.045, 0), mat)]


def seated(M, mat, block=True, big=False):
    c = Clay(); sh = torso(c, (0, .02, -.14)); arms(c, sh, 'lap'); c.ell((0, .03, .38), (.12, .1, .08))
    c.pair('limb', [(.065, .02, .38), (.075, -.22, .4), (.075, -.24, .06)], [.065, .055, .045]); c.pair('ell', (.075, -.29, .03), (.042, .085, .03))
    seat = K.Geo().box(-.17, .17, -.1, .2, 0, .33)
    if big: seat.box(-.34, .34, -.4, .26, -.08, 0)
    return [(c.geo(1400), mat), (seat, mat)]


def kneeling(M, mat):
    c = Clay(); sh = torso(c, (0, -.02, -.34), lean=.12); arms(c, sh, 'lap'); c.ell((0, .03, .2), (.13, .12, .09))
    c.pair('limb', [(.07, 0, .2), (.09, -.24, .16), (.08, .02, .06), (.08, .2, .04)], [.07, .06, .05, .04])
    return [(c.geo(1300), mat), (K.Geo().box(-.2, .2, -.32, .26, -.05, 0), M['stone_tan'])]


def torch(M, mat, lamp=False):
    """A figure holding something up in one hand: a torch, or the lamp it carries."""
    c = Clay(); robe(c); R, L = torso(c); c.limb([R, R + Vector((.07, 0, .17)), R + Vector((.04, -.01, .36))], [.033, .03, .027]); c.limb([L, L + Vector((-.03, 0, -.2)), L + Vector((-.02, -.04, -.38))], [.033, .03, .027])
    top = R + Vector((.04, -.01, .36)); parts = [(c.geo(1300), mat), (K.Geo().box(-.16, .16, -.14, .14, -.04, 0), mat)]
    if lamp: parts += [(K.Geo().merge(lathe([(.012, 0), (.012, .12), (0, .12)], 8), Matrix.Translation(top)), mat), (K.Geo().merge(lathe([(.15, 0), (.09, .2), (0, .2)], 16), Matrix.Translation(top + Vector((0, 0, .1)))), M['linen'])]
    else: g = K.Geo().merge(lathe([(.012, 0), (.03, .1), (0, .1)], 8), Matrix.Translation(top)); fl = Clay().ell(top + Vector((0, 0, .15)), (.03, .03, .055)); parts += [(g, mat), (fl.geo(120), mat)]
    return parts


def winged(M, mat, shield=True):
    c = Clay(); robe(c); sh = torso(c); arms(c, sh, 'front' if shield else 'down')
    c.pair('limb', [(.06, .07, .76), (.2, .13, .98), (.27, .15, .74), (.24, .14, .46)], [.035, .035, .04, .02]); c.pair('ell', (.19, .13, .72), (.075, .028, .22), rot=(0, -12, 0))
    if shield: c.ell((0, -.13, .5), (.1, .024, .14), rot=(-8, 0, 0))
    return [(c.geo(1600), mat), (K.Geo().box(-.17, .17, -.15, .18, -.04, 0), mat)]


def embrace(M, mat):
    c = Clay()
    for k in (1, -1):
        at = (k * .085, 0, 0); robe(c, at, flare=.12); R, L = torso(c, at); S = R if k < 0 else L; O_ = L if k < 0 else R
        c.limb([S, S + Vector((-k * .1, -.08, -.08)), S + Vector((-k * .22, -.02, -.04))], [.03, .028, .026]); c.limb([O_, O_ + Vector((k * .02, 0, -.2)), O_ + Vector((-k * .06, -.08, -.3))], [.03, .028, .026])
    return [(c.geo(1600), mat), (K.Geo().box(-.24, .24, -.14, .14, -.04, 0), mat)]


def figurines2(M, mat):
    c = Clay()
    for k, fl in ((1, .17), (-1, .11)): at = (k * .16, 0, 0); robe(c, at, flare=fl); arms(c, torso(c, at), 'down')
    return [(c.geo(1600), mat)]


def bowl_figure(M, mat):
    """A figure sitting in a bowl on a stand."""
    c = Clay(); sh = torso(c, (0, .02, .06)); arms(c, sh, 'lap'); c.ell((0, 0, .58), (.14, .13, .07)); c.pair('limb', [(.06, .02, .58), (.15, -.1, .58), (.02, -.15, .57)], [.055, .05, .04])
    bowl = lathe([(.06, .36), (.2, .44), (.27, .58), (.25, .58), (.19, .47), (0, .47)], 20); stand = lathe([(.16, 0), (.16, .03), (.05, .08), (.035, .2), (.06, .28), (.05, .36), (0, .36)], 16)
    return [(c.geo(1300), mat), (bowl, mat), (stand, mat)]


def triangle(M, mat):
    """A figure holding a triangle over its head."""
    c = Clay(); robe(c); arms(c, torso(c), 'up'); t = .02; P = [(-.2, 1.14), (.2, 1.14), (0, 1.46)]
    tri = K.Geo().add([(x, -t, z) for x, z in P] + [(x, t, z) for x, z in P], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    return [(c.geo(1300), mat), (K.fix_winding(tri), mat), (K.Geo().box(-.16, .16, -.14, .14, -.04, 0), mat)]


def hanging(M, mat):
    """A life-sized figure dressed in white, veiled, that hangs from the ceiling by a rope."""
    c = Clay(); c.ell((0, -.005, .915), (.07, .078, .085)); c.ell((0, .03, .8), (.115, .095, .15)); c.ell((0, .02, .7), (.14, .085, .07)); c.ell((0, .01, .54), (.095, .075, .14)); c.ell((0, .01, .36), (.12, .095, .17))
    c.ell((0, .01, .18), (.165, .13, .16)); c.ell((0, .02, .045), (.21, .17, .05)); c.pair('limb', [(.13, .01, .7), (.15, 0, .52), (.13, -.05, .4)], [.036, .032, .03]); c.limb([(0, 0, .98), (0, 0, 1.03)], [.02, .012])
    return [(c.geo(1300), mat)]


def bust(M, mat):
    """A bust, faceless: a head 0.2 wide on its neck, shoulders twice as wide sloping out to the arms' stumps, a chest cut
    flat across at about a third of its height, on a small turned socle (EFTA00000921 'two white bust sculptures')."""
    c = Clay(); c.ell((0, .01, .17), (.2, .11, .12)); c.ell((0, .01, .1), (.15, .09, .06)); c.pair('ell', (.14, .01, .25), (.09, .09, .065)); c.ell((0, .0, .27), (.11, .085, .07))
    c.limb([(0, .005, .29), (0, 0, .38)], [.05, .042]); c.ell((0, -.01, .48), (.085, .1, .115))
    return [(c.geo(1100), mat), (lathe([(.12, -.08), (.12, -.06), (.08, -.045), (.07, .0), (.13, .05), (.13, .06), (0, .06)], 28), mat)]


def head(M, mat):
    """A head and nothing else: a smooth ovoid on a neck, like a milliner's block."""
    c = Clay(); c.ell((0, .01, .47), (.105, .125, .12)); c.ell((0, -.02, .4), (.085, .1, .12), rot=(10, 0, 0)); c.limb([(0, .025, .16), (0, .02, .32)], [.06, .055]); c.ell((0, .02, .1), (.15, .1, .06))
    return [(c.geo(900), mat), (K.Geo().box(-.13, .13, -.11, .13, 0, .07), mat)]


# ------------------------------------------------------------------ forms taken from the photographs
# These follow photographs that passed both screens and were looked at; none of them shows a person.
def longneck(M, mat):
    """One of the two white heads on the stair hall's console: a broad flat oval, like a mask, on a long neck and a square foot."""
    c = Clay(); c.ell((0, 0, .8), (.15, .055, .18)); c.limb([(0, .01, .1), (0, .01, .4), (0, .005, .62)], [.045, .036, .045]); c.pair('ell', (.15, .0, .8), (.02, .03, .06))
    return [(c.geo(900), mat), (K.Geo().box(-.1, .1, -.08, .1, 0, .1), mat)]


def walnut(M, mat):
    """The dark, ridged, bowl-like thing beside them."""
    r = random.Random(3); c = Clay(); c.ell((0, 0, .17), (.26, .2, .16))
    for i in range(9): a = i * math.tau / 9; c.limb([(math.cos(a) * .08, math.sin(a) * .06, .3), (math.cos(a) * .24, math.sin(a) * .18, .2), (math.cos(a) * .25, math.sin(a) * .19, .06)], [.035, .045, .04])
    return [(c.geo(1100), mat)]


def boulder(M, mat):
    """A tall, dark, craggy stone."""
    r = random.Random(17); c = Clay(); c.ell((0, 0, .45), (.24, .2, .45))
    for i in range(9): z = .12 + r.random() * .75; a = r.random() * math.tau; c.ell((math.cos(a) * .15, math.sin(a) * .12, z), (.1 + r.random() * .08, .08 + r.random() * .08, .09 + r.random() * .1), rot=(r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 180)))
    return [(c.geo(1100), mat)]


def fluted(h, r=.13, flutes=14):
    """A fluted drum: the white pedestals of these rooms."""
    g = K.Geo(); n = flutes * 4; ring = lambda z, k: [(math.cos(i * math.tau / n) * r * k * (1 - .07 * (.5 - .5 * math.cos(i * math.tau / n * flutes))), math.sin(i * math.tau / n) * r * k * (1 - .07 * (.5 - .5 * math.cos(i * math.tau / n * flutes))), z) for i in range(n)]
    g.add(ring(.05, 1) + ring(h - .05, 1), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); g = K.fix_winding(g)
    g.merge(lathe([(r * 1.15, 0), (r * 1.15, .05), (0, .05)], 20)); g.merge(lathe([(r * 1.15, h - .05), (r * 1.15, h), (0, h)], 20)); return g


def urn(M, mat):
    """A big rounded stone vessel on a white fluted pedestal."""
    pot = lathe([(.1, 0), (.17, .06), (.24, .2), (.25, .33), (.2, .42), (.17, .42), (.2, .33), (.19, .2), (.1, .1), (0, .1)], 22)
    return [(K.Geo().merge(pot, Matrix.Translation((0, 0, .8))), mat), (fluted(.8, .15), M['plaster'])]


def column(M, mat):
    """A white fluted column, standing as a sculpture."""
    return [(fluted(1.0, .12), mat)]


def ribbed(M, mat):
    """A tall white column of stacked rings."""
    pts = [(.09, 0)]; n = 15
    for i in range(n): z = i / n; pts += [(.075 + .035, z + .5 / n), (.075, z + 1 / n)]
    return [(lathe([(.12, -.04), (.12, 0)] + pts + [(0, 1)], 18), mat)]


def longhead(M, mat):
    """A long egg of a head, narrowing to the chin, on a short neck and a block: dark stone."""
    c = Clay(); c.ell((0, .01, .52), (.105, .13, .2)); c.ell((0, -.02, .36), (.075, .095, .13), rot=(6, 0, 0)); c.limb([(0, .03, .14), (0, .03, .26)], [.065, .06])
    return [(c.geo(900), mat), (K.Geo().box(-.11, .11, -.09, .13, 0, .12), mat)]


def lion_prey(M, mat):
    """A lion bringing down a horned animal that lies under it with its head thrown back, on a dark wedge."""
    c = Clay()
    c.ell((0, .06, .13), (.1, .3, .09)); c.limb([(0, -.2, .16), (0, -.3, .3), (0, -.36, .46)], [.07, .05, .045]); c.limb([(0, -.36, .46), (0, -.3, .58)], [.045, .03]); c.pair('limb', [(.03, -.33, .5), (.06, -.28, .62)], [.012, .008])
    c.pair('limb', [(.07, -.12, .1), (.1, -.26, .05), (.08, -.4, .04)], [.035, .028, .022]); c.pair('limb', [(.08, .3, .1), (.11, .2, .04), (.1, .08, .03)], [.04, .03, .022])
    c.ell((0, .12, .34), (.11, .27, .11), rot=(-12, 0, 0)); c.ell((0, -.08, .4), (.12, .12, .13)); c.ball((0, -.2, .4), .075); c.ell((0, -.26, .38), (.045, .05, .04)); c.pair('ball', (.06, -.17, .47), .022)
    c.pair('limb', [(.09, -.08, .32), (.13, -.2, .2), (.11, -.3, .16)], [.05, .04, .035]); c.pair('limb', [(.1, .32, .3), (.14, .36, .14), (.13, .3, .04)], [.055, .04, .035]); c.limb([(0, .38, .32), (.05, .5, .2), (.1, .52, .08)], [.022, .018, .02])
    wedge = K.Geo().add([(-.2, -.5, 0), (.2, -.5, 0), (.2, .62, 0), (-.2, .62, 0), (-.16, -.44, .05), (.16, -.44, .05), (.16, .56, .05), (-.16, .56, .05)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    return [(K.Geo().merge(c.geo(1900), Matrix.Translation((0, 0, .05))), mat), (wedge, M['black_stone'])]


def bust_wig(M, mat):
    """A bust in a long curled wig, the hands pressed together at the chest."""
    c = Clay(); c.ell((0, .01, .2), (.19, .095, .12)); c.ell((0, 0, .1), (.1, .075, .08)); c.limb([(0, .005, .3), (0, 0, .37)], [.042, .038]); c.ell((0, -.02, .48), (.068, .08, .095))
    c.ell((0, .035, .54), (.085, .075, .07)); c.pair('limb', [(.075, .03, .5), (.105, .04, .38), (.12, .04, .28)], [.035, .04, .035]); c.pair('limb', [(.17, .0, .22), (.13, -.09, .14), (.025, -.115, .24)], [.035, .03, .024]); c.ell((0, -.115, .27), (.022, .022, .045))
    return [(c.geo(1400, .01), mat), (lathe([(.1, -.08), (.1, -.06), (.06, -.04), (.055, -.01), (.08, .02), (0, .02)], 16), mat)]


def phrenology(M, mat):
    """A white glazed phrenology head: bald, on a round foot, the skull divided by dark lines."""
    c = Clay(); c.ell((0, .01, .4), (.1, .12, .125)); c.ell((0, -.02, .32), (.08, .095, .1), rot=(8, 0, 0)); c.limb([(0, .02, .1), (0, .02, .24)], [.065, .055]); c.ell((0, .02, .08), (.12, .1, .05))
    lines = K.Geo(); R = lambda th, ph: (.103 * math.sin(th) * math.cos(ph), .01 + .123 * math.sin(th) * math.sin(ph), .4 + .128 * math.cos(th)); w = .004
    def arc(pts):
        for a, b in zip(pts, pts[1:]): d = Vector(b) - Vector(a); n = Vector(a) - Vector((0, .01, .4)); t = d.cross(n).normalized() * w; lines.add([Vector(a) - t, Vector(a) + t, Vector(b) + t, Vector(b) - t], [(0, 1, 2, 3)])
    for ph in (0, 60, 120, 180, 240, 300): arc([R(rad(th), rad(ph)) for th in range(4, 84, 8)])
    for th in (28, 55, 80): arc([R(rad(th), rad(ph)) for ph in range(0, 361, 15)])
    return [(c.geo(1000), mat), (K.fix_winding(lines) if False else lines, M['black_stone']), (lathe([(.13, -.03), (.13, 0), (0, 0)], 18), mat)]


def woven(M, mat):
    """A chair, or a sculpture of one, woven of rope into a loop."""
    c = Clay(); n = 16
    for i in range(n): a = math.pi * (.08 + .84 * i / (n - 1)); c.ball((math.cos(a) * .3, 0, .08 + math.sin(a) * .36), .17)
    c.ell((0, .05, .12), (.36, .22, .1))
    return [(c.geo(240, .03, wire=.016), mat)]


def fin(M, mat):
    """A dark metal plate that rises from the desk and curves over, like a fin."""
    P = [(-.22, 0), (.24, 0), (.3, .22), (.28, .5), (.16, .76), (-.02, .9), (.04, .62), (-.04, .34)]; n = len(P); t = .025
    g = K.Geo().add([(x, -t, z) for x, z in P] + [(x, t, z) for x, z in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    return [(g, mat), (K.Geo().box(-.26, .28, -.08, .08, -.03, 0), mat)]


def dome(M, mat):
    """A dome cut with a square spiral, as one photograph in an email shows it."""
    g = lathe([(.3, 0), (.3, .04), (.29, .1), (.25, .2), (.18, .28), (.09, .33), (0, .345)], 24); ridges = K.Geo()
    for k in range(5): z = .06 + k * .055; rr = .3 - k * .03; ridges.merge(lathe([(rr * .99 + .012, z), (rr * .99 + .012, z + .015), (rr * .9, z + .015)], 24))
    return [(g, mat), (ridges, mat), (K.Geo().box(-.34, .34, -.34, .34, -.04, 0), mat)]


# ------------------------------------------------------------------ the catalogue
MATS = dict(clay='clay', plaster='plaster', white='white_enamel', bronze='bronze', gilt='brass', black='black_stone', stone='stone_grey', tan='stone_tan', terracotta='terracotta_clay', pale='terracotta_pale', slate='slate',
            wood='carved_wood', pine='pine', iron='iron', chrome='chrome', steel='steel', green='turtle', blue='glaze_blue', pink='flamingo')

# form: (builder, longest side in metres, 'S' on a plinth | 'L' on the floor, what the label calls it)
FORMS = dict(
    horse=(horse, .3, 'S', 'horse figurine'), bull=(bull, .26, 'S', 'ceramic bull'), lion=(lion, .34, 'S', 'sculpture resembling a lion'), beast=(beast, .28, 'S', 'animal sculpture'), beasts2=(beasts2, .3, 'S', 'sculpture of two animals'),
    elephant=(elephant, .24, 'S', 'elephant figurine'), turtle=(turtle, .2, 'S', 'turtle figurine'), turtles2=(turtles2, .22, 'S', 'two turtle figurines'), frog=(frog, .26, 'S', 'wooden frog'), lizard=(lizard, .22, 'S', 'lizard figurine'),
    cat=(cat, .2, 'S', 'cat figurine'), bird=(bird, .2, 'S', 'bird figurine'), fish=(fish, .32, 'S', 'figurine of a fish or marine mammal'), gorilla=(gorilla, .4, 'S', 'gorilla head'), flamingo=(flamingo, .6, 'S', 'pink flamingo wearing a golden crown'),
    gargoyle=(gargoyle, .42, 'S', 'crouching gargoyle'), bear=(bear, .46, 'S', 'bear holding a plank over its head'), centaur=(centaur, 1.3, 'L', 'centaur playing a horn'),
    egg=(egg, .42, 'S', 'egg-shaped sculpture on a stand'), sphere=(sphere, .4, 'S', 'spherical sculpture on a wooden stand'), shell=(shell, .42, 'S', 'shell-shaped sculpture'), zee=(zee, .5, 'S', 'reflective angular sculpture'),
    wirecage=(wirecage, .5, 'S', 'wire cage-like sculpture'), wireanimal=(wireanimal, .3, 'S', 'wireframe animal'), root=(root, .5, 'S', 'wooden root sculpture'), leaf=(leaf, .4, 'S', 'sculpture resembling a leaf'),
    abstract_a=(abstract_a, .46, 'S', 'abstract sculpture'), abstract_b=(abstract_b, .44, 'S', 'abstract metal sculpture'), abstract_c=(abstract_c, .4, 'S', 'stone-like sculpture'), abstract_d=(abstract_d, .44, 'S', 'abstract golden sculpture'),
    legs=(legs, .5, 'S', 'pair of legs in ballet slippers'), base=(base, .36, 'S', 'statue base'),
    standing=(standing, .5, 'S', 'statue of a figure'), warrior=(warrior, 1.86, 'L', 'statue resembling a Terracotta Warrior'), seated=(seated, .46, 'S', 'statue of a seated figure'), kneeling=(kneeling, .36, 'S', 'kneeling figure'),
    torch=(torch, .56, 'S', 'figure holding a torch'), lamp=(lambda M, m: torch(M, m, True), .62, 'S', 'figure holding up a lamp'), winged=(winged, .5, 'S', 'winged figure holding a shield'), angel=(lambda M, m: winged(M, m, False), .5, 'S', 'statue resembling an angel'),
    embrace=(embrace, .34, 'S', 'two figures embracing'), figurines2=(figurines2, .26, 'S', 'two figurines'), bowl_figure=(bowl_figure, .5, 'S', 'figure sitting in a bowl'),
    longneck=(longneck, .5, 'S', 'white head on a long neck'), walnut=(walnut, .3, 'S', 'textured sculptural object'), boulder=(boulder, 1.1, 'L', 'large dark stone'), urn=(urn, .62, 'S', 'stone vessel on a fluted pedestal'), column=(column, .5, 'S', 'white fluted column'),
    ribbed=(ribbed, 1.55, 'L', 'tall white ribbed column'), longhead=(longhead, .5, 'S', 'abstract sculpture of a head'), lion_prey=(lion_prey, .5, 'S', 'lion bringing down its prey'), bust_wig=(bust_wig, .5, 'S', 'terracotta bust'), phrenology=(phrenology, .34, 'S', 'phrenology head'),
    woven=(woven, .5, 'S', 'woven chair or sculpture'), fin=(fin, .5, 'S', 'abstract metal sculpture'), dome=(dome, .3, 'S', 'dome cut with a spiral'),
    neptune=(lambda M, m: seated(M, m, big=True), 1.65, 'L', 'large stone sculpture of a seated figure'), triangle=(triangle, .5, 'S', 'figure holding a triangle over its head'), hanging=(hanging, 1.7, 'H', 'figure in white, hung by a rope'), bust=(bust, .46, 'S', 'bust'), head=(head, .44, 'S', 'abstract sculpture of a head'),
)

# One line for each photograph whose description gives its sculpture a form: file, form, material, then any of
#   h=<metres>   L (stands on the floor)   p=<plinth material>   "what the label says".
# Material `clay` means the description names no material. Files not listed here stay under a sheet.
CATALOGUE = '''
EFTA00000033 longhead black p=stone_grey "abstract black sculpture of a head"
EFTA00000043 bust black "dark bust"
EFTA00000046 bust black "dark bust"
EFTA00000048 bust clay
EFTA00000052 beast clay "animal-shaped sculpture"
EFTA00000053 walnut wood
EFTA00000054 longneck plaster
EFTA00000057 hanging plaster
EFTA00000058 seated clay
EFTA00000061 gorilla black "dark gorilla head"
EFTA00000067 bust clay h=.3 "small bust"
EFTA00000088 longneck plaster
EFTA00000116 bust clay "bust of a classical figure"
EFTA00000117 bust stone "grey bust-like figure"
EFTA00000121 bust plaster "white bust"
EFTA00000138 standing clay h=.3 "sculptural figurine"
EFTA00000140 winged clay
EFTA00000147 abstract_d gilt
EFTA00000151 bust black "dark bust"
EFTA00000159 warrior stone "grey statue resembling a Terracotta Warrior"
EFTA00000161 warrior slate "blue-grey statue resembling a Terracotta Warrior"
EFTA00000176 standing clay "sculpture of a human figure"
EFTA00000181 bust_wig terracotta p=turtle
EFTA00000207 bird clay "bird-like sculpture"
EFTA00000215 warrior stone "life-sized replica of a Terracotta Warrior"
EFTA00000266 standing wood h=1.5 L "dark wooden statue of a figure"
EFTA00000267 standing wood h=1.5 L "dark wooden statue of a figure"
EFTA00000268 standing wood h=1.5 L "wooden statue of a figure"
EFTA00000272 legs clay "sculpture of human legs"
EFTA00000273 legs clay
EFTA00000278 boulder black
EFTA00000327 bust clay h=.3 "small decorative bust"
EFTA00000455 embrace wood "small wooden sculpture of two figures embracing"
EFTA00000456 standing clay h=.8 "statue of a draped figure"
EFTA00000489 wirecage steel
EFTA00000538 torch bronze "bronze figure holding a torch"
EFTA00000565 cat clay
EFTA00000619 standing stone h=1.6 L "weathered statue of a figure"
EFTA00000648 bird blue "small blue bird figurine"
EFTA00000649 urn tan
EFTA00000654 standing pine h=.6 "large carved wooden figure in a robe"
EFTA00000677 bust plaster "white marble bust"
EFTA00000678 column plaster
EFTA00000679 bust plaster "white marble bust"
EFTA00000685 standing bronze "dark bronze sculpture of a human figure"
EFTA00000791 standing bronze "dark bronze statue in classical dress"
EFTA00000805 bust black "dark bust"
EFTA00000808 longhead black "dark sculpture of a human head"
EFTA00000810 longhead black
EFTA00000823 longneck plaster
EFTA00000826 hanging plaster
EFTA00000887 longhead black p=stone_tan "dark stone sculpture of a head"
EFTA00000890 abstract_a clay
EFTA00000902 longhead black "abstract sculpture resembling a human head"
EFTA00000903 bust black "dark bust"
EFTA00000904 bust bronze "dark bronze bust"
EFTA00000917 bust plaster "white bust"
EFTA00000918 head clay "abstract bust"
EFTA00000919 bull white
EFTA00000920 hanging plaster
EFTA00000921 hanging plaster
EFTA00000922 hanging plaster
EFTA00000947 standing black p=carved_wood "black statue of a figure in a long robe"
EFTA00000948 bust bronze "bronze bust"
EFTA00000949 standing stone h=1.2 L "stone statue of a figure in traditional dress"
EFTA00000985 longneck plaster
EFTA00000993 lion_prey pale
EFTA00000994 lion_prey pale
EFTA00000995 lion_prey pale
EFTA00001003 ribbed plaster
EFTA00001007 bust plaster "white bust"
EFTA00001008 bust plaster h=.3 "small white bust"
EFTA00001012 bust plaster "white bust"
EFTA00001015 horse clay
EFTA00001016 standing gilt h=.3 "golden figurine"
EFTA00001029 bust clay
EFTA00001030 egg clay
EFTA00001031 bust gilt p=glaze_blue "golden bust on a blue pedestal"
EFTA00001037 horse black "black sculpture of a horse"
EFTA00001038 bust clay
EFTA00001040 egg clay
EFTA00001042 seated white h=.2 "porcelain figurine"
EFTA00001049 warrior clay
EFTA00001071 bust_wig terracotta p=turtle
EFTA00001106 elephant clay
EFTA00001124 figurines2 clay "two small figurines"
EFTA00001125 figurines2 blue "two painted figurines"
EFTA00001134 seated wood h=.9 L "carved wooden statue of a seated figure"
EFTA00001137 bust stone "stone bust"
EFTA00001217 lamp bronze "bronze figures holding up a lamp"
EFTA00001219 lamp bronze "bronze figure holding up a lamp"
EFTA00001274 bust clay
EFTA00001276 standing clay "sculpture of a figure holding a shell"
EFTA00001353 bust plaster "white marble bust"
EFTA00001376 base bronze "bronze statue base"
EFTA00001405 elephant clay
EFTA00001421 bust bronze "bronze bust"
EFTA00001422 embrace clay "sculpture of two figures"
EFTA00001431 egg clay
EFTA00001433 egg chrome "metallic egg-shaped sculpture"
EFTA00001437 horse clay
EFTA00001439 bust plaster h=.3 p=orange_vinyl "small white bust on an orange base"
EFTA00001453 standing clay "sculpture of a person"
EFTA00001454 bust black "dark bust"
EFTA00001469 shell plaster "large white shell-like sculpture"
EFTA00001492 longneck plaster
EFTA00001495 longneck plaster
EFTA00001496 longneck plaster
EFTA00001511 kneeling bronze "dark bronze kneeling or crouching figure"
EFTA00001512 standing black "dark abstract sculpture of a human figure"
EFTA00001544 turtle white "white turtle figurine"
EFTA00001546 abstract_a clay
EFTA00001547 shell plaster p=red "shell-shaped sculpture on a red pedestal"
EFTA00001551 shell plaster p=red "shell on a tall red pedestal"
EFTA00001553 seated iron "dark metal sculpture of a seated figure"
EFTA00001559 shell plaster p=red "white shell on a red pedestal"
EFTA00001568 elephant clay "elephant-like figure"
EFTA00001571 root wood
EFTA00001581 bear pine p=carved_wood "light wooden bear holding a bar"
EFTA00001582 bear pine "wooden bear holding a plank over its head"
EFTA00001744 standing stone h=1.7 L "stone statue of a standing figure"
EFTA00001748 phrenology white
EFTA00001749 phrenology white
EFTA00001757 phrenology white
EFTA00001766 phrenology white
EFTA00001820 centaur clay "classical-style statue of a centaur"
EFTA00001828 standing bronze h=1.5 L "bronze statue of a figure"
EFTA00001829 sphere clay
EFTA00001832 bust clay
EFTA00001835 sphere clay
EFTA00001839 bust bronze "bronze bust"
EFTA00001840 seated iron "dark metal sculpture of a seated figure"
EFTA00001846 lizard clay "small lizard figurine"
EFTA00001847 frog wood
EFTA00001854 turtle clay
EFTA00001858 turtle green "green turtle figurine"
EFTA00001859 turtle green "green turtle figurine"
EFTA00001863 turtle clay
EFTA00001869 centaur stone
EFTA00001870 centaur stone
EFTA00001895 phrenology white
EFTA00001906 winged black "dark statue resembling an angel"
EFTA00001966 phrenology white
EFTA00001967 phrenology white
EFTA00001977 bowl_figure iron "dark metal figure sitting in a bowl"
EFTA00001987 bust bronze "bronze bust"
EFTA00002006 turtle green "green sea turtle figurine"
EFTA00002014 turtle clay
EFTA00002024 woven stone
EFTA00002050 bear stone p=carved_wood "statue of a bear holding a piece of wood over its head"
EFTA00002054 turtle white "white turtle figurine"
EFTA00002055 shell plaster p=red "shell-shaped sculpture on a red pedestal"
EFTA00002138 turtles2 clay
EFTA00002141 fish black "dark figurine of a fish or marine mammal"
EFTA00002182 turtles2 clay "two turtle figurines, one on the other"
EFTA00002912 fin iron
EFTA00002921 seated black "dark statue of a seated figure"
EFTA00002925 root wood "driftwood root"
EFTA00003008 boulder stone h=.5 "stone-like sculpture"
EFTA00003090 bust stone "stone bust"
EFTA00003091 head plaster "white sculpture of a face"
EFTA00003493 standing clay h=1.7 L "classical statue of a figure"
EFTA00003497 neptune stone
EFTA00003498 neptune stone
EFTA00003555 bust clay "bust of a classical figure"
EFTA00003673 standing wood "dark wooden statue of a figure"
EFTA00003674 standing wood h=.3 "wooden figurine"
EFTA00003744 bird black "dark sculpture of a bird-like creature"
EFTA00037064 flamingo pink
EFTA01302573 bust_wig terracotta p=turtle
EFTA01372692 zee chrome
EFTA01373757 zee chrome
EFTA01381189 zee chrome
EFTA01598085 beast chrome "metallic sculpture of an animal"
EFTA01599142 bust plaster "white mannequin or bust"
EFTA01609654 bird white "small white bird figurine"
EFTA01611871 horse plaster "zebra sculpture"
EFTA01612333 standing gilt h=.3 "gold figurine"
EFTA01621316 seated gilt "golden statue of a seated figure"
EFTA01624110 bust stone "stone bust"
EFTA01833176 leaf clay
EFTA01897125 wireanimal steel
EFTA02436093 dome clay
EFTA02693001 gargoyle black "dark gargoyle or mythical beast, crouching"
EFTA02693002 standing clay "statue of a figure on a pedestal"
EFTA02693007 standing iron h=.3 "dark metal figurine"
EFTA02693009 triangle black
EFTA02693010 standing clay "stylized sculpture of a figure"
HOUSE_OVERSIGHT_009924 standing wood h=2.0 L "weathered wooden statue of a stylized figure"
'''

# Under a sheet for a stated reason; everything else unlisted is under a sheet because its description gives it no form.
DRAPED = {'EFTA00001549': 'large white sculpture, draped in the photograph'}
LARGE = {'EFTA00001549'}      # described as large, and as nothing else


def catalogue():
    import shlex
    out = {}
    for line in CATALOGUE.strip().splitlines():
        t = shlex.split(line); d = dict(form=t[1], mat=t[2], h=None, floor=False, plinth=None, label=None)
        for x in t[3:]:
            if x.startswith('h='): d['h'] = float(x[2:])
            elif x.startswith('p='): d['plinth'] = x[2:]
            elif x == 'L': d['floor'] = True
            else: d['label'] = x
        out[t[0]] = d
    return out


def materials(M):
    """The few finishes the sculptures need beyond the house's own."""
    add = dict(clay=((.34, .335, .32), .8, 0), plaster=((.84, .83, .79), .75, 0), black_stone=((.035, .035, .037), .32, 0), terracotta_clay=((.62, .3, .17), .75, 0), slate=((.16, .2, .26), .6, 0),
               carved_wood=((.2, .12, .07), .55, 0), terracotta_pale=((.85, .82, .74), .8, 0), iron=((.07, .07, .075), .45, 1.0), glaze_blue=((.1, .25, .62), .25, 0), flamingo=((.9, .42, .5), .4, 0))
    for k, (col, rough, metal) in add.items():
        if k not in M: M[k] = K.material(k, col, rough, metal)
    return M


def build(M, form, mat, h=None):
    """Parts for one form in one material at its height: [(geo, material)]."""
    fn, size, cls, label = FORMS[form]; parts = fn(M, M[MATS[mat]])
    return fit(parts, h or size, 'max')
