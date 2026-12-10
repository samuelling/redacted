"""Builders made by refiner C to replace downloaded models whose look the photographs do not bear out, and new kinds.

Builders return [(Geo, material)] in metres on z = 0, front towards -y, like objects.py; @O.variable(n) gives n versions,
the first pick() choosing each version's main form. Materials: objects/found/stock mats() plus soft_c.mats().
"""
import math

from mathutils import Matrix, Vector

import kit as K
import objects as O
import soft as SF
import soft_c as SC

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def _lathe(pts, seg=28, exact=False):
    if not exact: return SC.lathe(pts, seg)
    p = K.Profile(*pts[0])
    for q in pts[1:]: p.to(*q)
    return K.lathe(p, seg, exact=True)


def _drop(L=.055, r=.009, sides=4):
    """A cut-crystal prism drop hanging from the origin: a short neck, a faceted body, a point."""
    g = K.Geo(); top = (0, 0, 0); ring1 = [(r * .45 * math.cos(a * math.tau / sides), r * .45 * math.sin(a * math.tau / sides), -L * .12) for a in range(sides)]
    ring2 = [(r * math.cos((a + .5) * math.tau / sides), r * math.sin((a + .5) * math.tau / sides), -L * .45) for a in range(sides)]
    v = [top] + ring1 + ring2 + [(0, 0, -L)]; s = sides; f = []
    for i in range(s): j = (i + 1) % s; f.append((0, 1 + j, 1 + i)); f.append((1 + i, 1 + j, 1 + s + i)); f.append((1 + j, 1 + s + j, 1 + s + i)); f.append((1 + s + i, 1 + s + j, 1 + 2 * s))
    return g.add(v, f)


def _bead(r=.007):
    return _drop(r * 2, r, 4)


def _chain(a, b, link=.034, r=.0024):
    """A chain of oval links from a to b, alternate links turned a quarter."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(2, int(L / (link * .8))); t = (b - a).normalized(); g = K.Geo()
    u = t.cross(Vector((1, 0, 0))); u = u if u.length > 1e-3 else t.cross(Vector((0, 1, 0))); u.normalize()
    for i in range(n):
        c = a.lerp(b, (i + .5) / n); w = u if i % 2 else t.cross(u)
        pts = [c + t * (link * .5 * math.cos(q * math.tau / 8)) + w * (link * .22 * math.sin(q * math.tau / 8)) for q in range(8)]
        g.merge(SC.tube(pts, r, 4, closed=True, caps=False))
    return g


def _candle(g_sleeve, g_flame, M_, h=.085, r=.011):
    g_sleeve.merge(O.cyl(r, h, 8), M_); g_flame.merge(_lathe([(0, 0), (.007, .008), (.009, .02), (.006, .033), (0, .045)], 8, True), M_ @ T((0, 0, h)))


@O.variable(8)
def chandelier(M):
    """A chandelier as the photographs show them, its base at z = 0 and its rod up to a ceiling plate, 0.74 across:
    a gilt Empire chandelier with two tiers of scrolled candle arms, hung with crystal prisms and swags (EFTA00000146,
    149; photographs 144, 151) or plain; a cobalt-blue Murano glass chandelier with twisted arms and glass leaves
    (EFTA00000204, 205, 1090; photograph 212); a dark iron hall lantern, a hexagonal glass cage round a cluster of
    candles (EFTA00000960); an alabaster bowl on three chains with a gilt rim (photograph 186). All lit."""
    SC.mats(M)
    kind = K.pick('crystal', 'cobalt', 'crystal', 'lantern', 'gilt', 'bowl', 'crystal', 'gilt')
    metal, glass, sleeve, flame, extra = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    H = 1.31; R = .37
    if kind in ('crystal', 'gilt'):
        # stem: a turned baluster with urns and collars, a finial below, a rod to the canopy
        stem = [(0, 0), (.018, .0), (.03, .03), (.026, .06), (.05, .1), (.06, .14), (.05, .18), (.022, .2), (.02, .25), (.035, .27), (.02, .29),
                (.022, .42), (.04, .44), (.045, .48), (.03, .52), (.016, .56), (.016, .8), (.03, .82), (.012, .84), (.012, H - .06), (.07, H - .03), (.075, H - .01), (0, H)]
        metal.merge(_lathe(stem, 16, True)); metal.merge(_lathe([(0, .2), (.11, .2), (.13, .215), (.11, .23), (0, .23)], 28))          # lower arm plate
        metal.merge(_lathe([(0, .5), (.07, .5), (.085, .512), (.07, .524), (0, .524)], 24))
        nlow = K.pick(8, 6, 8, 10); tiers = ((nlow, R - .05, .215, .14), (6, .2, .512, .12))
        tips = []
        for n, rad, z0, rise in tiers:
            for i in range(n):
                a = (i + (.5 if z0 > .4 else 0)) / n * math.tau; c, s = math.cos(a), math.sin(a); pts = []
                for k in range(10):           # an S-scroll: a curl at the plate, out and down, round and up to the candle cup
                    t = k / 9; r_ = .1 + (rad - .1) * t + .035 * math.sin(t * math.pi * 2) * (1 - t) ** 2; z = z0 - .07 * math.sin(t * math.pi) + rise * t ** 2.2 + .03 * math.sin(t * math.pi * 3) * (1 - t) ** 3
                    pts.append((c * r_, s * r_, z))
                metal.merge(SC.tube(pts, [.01 - .004 * k / 9 for k in range(10)], 6, caps=False))
                tip = Vector((c * rad, s * rad, z0 + rise)); tips.append((tip, a, z0 < .4))
                metal.merge(_lathe([(0, -.035), (.006, -.018), (.03, -.004), (.038, .003), (.014, .008), (0, .01)], 10, True), T(tip))   # bobeche and cup
                _candle(sleeve, flame, T(tip + Vector((0, 0, .012))))
        if kind == 'crystal':
            for tip, a, n in tips:          # prisms off each drip pan, a swag of beads to the next arm on the lower tier
                for j in range(4 if n else 3):
                    q = a + j / (4 if n else 3) * math.tau; glass.merge(_drop(.07 if n else .055, .012), T(tip + Vector((math.cos(q) * .036, math.sin(q) * .036, .0))))
            low = [t_ for t_ in tips if t_[2]]
            for i in range(len(low)):
                A, B = low[i][0], low[(i + 1) % len(low)][0]
                for k in range(1, 10, 2): p = A.lerp(B, k / 10) - Vector((0, 0, .11 * math.sin(math.pi * k / 10))); glass.merge(_bead(.008), T(p))
                glass.merge(_drop(.1, .016), T(A.lerp(B, .5) - Vector((0, 0, .11))))
                for k in (3, 7): glass.merge(_drop(.06, .011), T(A.lerp(B, k / 10) - Vector((0, 0, .11 * math.sin(math.pi * k / 10)))))
            for k in range(10):             # two rings of long prisms round the lower plate and the upper, and a ball at the foot
                q = k / 10 * math.tau; glass.merge(_drop(.15, .014), T((math.cos(q) * .125, math.sin(q) * .125, .2))); glass.merge(_drop(.09, .011), T((math.cos(q) * .08, math.sin(q) * .08, .5)))
            glass.merge(_lathe([(0, -.0), (.03, .015), (.035, .04), (.03, .065), (0, .08)], 12), T((0, 0, -.06)))
    elif kind == 'cobalt':
        # blown glass: a column of stacked bulbs and cups, twisted glass arms with tulip cups, leaves hanging between
        col = [(0, 0), (.03, .02), (.045, .06), (.03, .1), (.018, .12), (.05, .16), (.065, .21), (.05, .26), (.02, .29), (.03, .33), (.022, .38),
               (.045, .43), (.04, .48), (.018, .51), (.018, .7), (.035, .74), (.02, .78), (.01, .8)]
        glass.merge(_lathe(col, 16, True)); metal.merge(_lathe([(0, .8), (.008, .8), (.008, H - .05), (.06, H - .03), (.065, H - .01), (0, H)], 16))
        glass.merge(_lathe([(0, .26), (.15, .27), (.17, .29), (.12, .3), (0, .3)], 24))
        for tier, (n, rad, z0, rise) in enumerate(((8, R - .04, .28, .2), (6, .19, .5, .14))):
            for i in range(n):
                a = (i + .5 * tier) / n * math.tau; c, s = math.cos(a), math.sin(a); pts = []; rr = []
                for k in range(11):
                    t = k / 10; r_ = .05 + (rad - .05) * t; z = z0 - .09 * math.sin(t * math.pi) + rise * t ** 2
                    tw = .006 * math.sin(t * math.pi * 5); pts.append((c * r_ - s * tw, s * r_ + c * tw, z)); rr.append(.012 - .004 * t)
                glass.merge(SC.tube(pts, rr, 6, caps=False))
                tip = Vector(pts[-1]); glass.merge(_lathe([(0, -.02), (.016, -.012), (.032, .02), (.04, .05), (.03, .04), (0, .022)], 10, True), T(tip))
                _candle(sleeve, flame, T(tip + Vector((0, 0, .02))), .07, .01)
                for j in (-1, 1):                 # glass leaves: flat, pointed, drooping off the arm's elbow
                    q = Vector(pts[4]); lf = O.loft([((0, 0, 0), .003, .001), ((0, 0, -.03), .02, .004), ((0, 0, -.08), .002, .001)], 5)
                    glass.merge(lf, T(q) @ RZ(a + j * .6) @ RY(j * .5))
        glass.merge(_drop(.13, .02, 6), T((0, 0, .02)))
    elif kind == 'lantern':
        # a hexagonal iron hall lantern: glass panes between corner bars, a crown of scrolls, a finial, a candle cluster
        mt = 'iron_green' if K.chance(.4) else 'iron_black'
        hr, z0, z1 = .2, .16, .76; hexp = lambda r, z: [(r * math.cos(i * math.tau / 6), r * math.sin(i * math.tau / 6), z) for i in range(6)]
        for z in (z0, z0 + .02, z1 - .02, z1): metal.merge(SC.tube(hexp(hr, z), .007, 8, closed=True, caps=False))
        for i in range(6):
            a = i * math.tau / 6; metal.merge(SC.tube([(hr * math.cos(a), hr * math.sin(a), z0), (hr * math.cos(a), hr * math.sin(a), z1)], .009, 8))
            b = (i + 1) * math.tau / 6; A, B = Vector((hr * math.cos(a), hr * math.sin(a), 0)), Vector((hr * math.cos(b), hr * math.sin(b), 0))
            pane = K.Geo().add([tuple(A * .985 + Vector((0, 0, z0 + .02))), tuple(B * .985 + Vector((0, 0, z0 + .02))), tuple(B * .985 + Vector((0, 0, z1 - .02))), tuple(A * .985 + Vector((0, 0, z1 - .02)))], [(0, 1, 2, 3), (3, 2, 1, 0)])
            glass.merge(pane)
            metal.merge(SC.tube([tuple(A + Vector((0, 0, z1))), tuple(A * .55 + Vector((0, 0, z1 + .16))), tuple(A * .12 + Vector((0, 0, z1 + .24)))], [.007, .006, .005], 8))    # crown ribs
            metal.merge(SC.tube([tuple(A + Vector((0, 0, z0))), tuple(A * .5 + Vector((0, 0, z0 - .09))), tuple(A * .1 + Vector((0, 0, z0 - .12)))], [.006, .005, .005], 8))     # base ribs
            metal.merge(_lathe([(0, 0), (.012, .004), (.006, .03), (0, .055)], 8), T(A + Vector((0, 0, z1))))       # a finial at each corner of the crown
        metal.merge(_lathe([(0, z1 + .2), (.04, z1 + .22), (.03, z1 + .27), (.012, z1 + .29), (.012, H - .05), (.06, H - .03), (.065, H - .01), (0, H)], 16))
        metal.merge(_lathe([(0, 0), (.012, .03), (.03, .07), (.022, .1), (.045, z0 - .06), (.07, z0 - .02), (.0, z0 - .01)], 16))
        metal.merge(_lathe([(0, z0 + .02), (.16, z0 + .02), (.16, z0 + .03), (0, z0 + .03)], 6))          # floor of the cage
        metal.merge(O.cyl(.012, .28, 8), T((0, 0, z0 + .03)))
        for i in range(5):
            a = i / 5 * math.tau; tip = Vector((math.cos(a) * .085, math.sin(a) * .085, z0 + .28))
            metal.merge(SC.tube([(0, 0, z0 + .2), (math.cos(a) * .06, math.sin(a) * .06, z0 + .22), tuple(tip - Vector((0, 0, .02)))], .005, 6)); metal.merge(_lathe([(0, -.02), (.02, 0), (.02, .006), (0, .006)], 12), T(tip - Vector((0, 0, .015))))
            _candle(sleeve, flame, T(tip), .075, .01)
        if mt == 'iron_green': metal_m = M['iron_green']
        else: metal_m = M['iron_black']
        return [(metal, metal_m), (glass, M['glass']), (sleeve, M['card']), (flame, M['candle_bulb'])]
    else:   # bowl: an alabaster bowl in a gilt band, on three chains from a canopy, a pine-cone finial
        zr = .42; bowl = [(0, .2), (.07, .21), (.15, .25), (.21, .31), (.245, .37), (.26, zr), (.24, zr), (.225, .372), (.19, .32), (.13, .27), (0, .24)]
        extra.merge(_lathe(bowl, 32))
        metal.merge(_lathe([(.255, zr - .025), (.272, zr - .02), (.275, zr + .005), (.262, zr + .012), (.25, zr), (.25, zr - .02)], 32))
        metal.merge(_lathe([(0, .12), (.02, .14), (.035, .17), (.03, .2), (.05, .215), (0, .215)], 16))
        for i in range(3):
            a = i / 3 * math.tau; p = (math.cos(a) * .26, math.sin(a) * .26, zr + .01); metal.merge(_chain(p, (math.cos(a) * .03, math.sin(a) * .03, zr + .45)))
        metal.merge(_lathe([(0, zr + .43), (.04, zr + .44), (.045, zr + .47), (.012, zr + .48), (.012, H - .05), (.07, H - .03), (.075, H - .01), (0, H)], 20))
        flame.merge(_lathe([(0, .27), (.06, .29), (.06, .33), (0, .35)], 12))
        return [(metal, M['gilt_frame']), (extra, M['alabaster']), (flame, M['candle_bulb'])]
    out = [(metal, M['gilt_frame']), (sleeve, M['card']), (flame, M['candle_bulb'])]
    if kind == 'cobalt': out = [(metal, M['iron_black']), (sleeve, M['card']), (flame, M['candle_bulb']), (glass, M['glass_cobalt'])]
    elif glass.v: out.append((glass, M['crystal']))
    return out


@O.variable(2)
def dining_chair(M, mat='leopard'):
    """An upholstered dining chair, as round the table of EFTA00000068 and 786 ('eight chairs with leopard-print
    upholstery'): a padded seat and a raked padded back covered in the print, on square tapered legs of dark wood with a
    back rail; a little piping where the cover meets the frame."""
    SC.mats(M)
    w, up, pp = K.Geo(), K.Geo(), K.Geo(); W, D, zs = .48, .52, .47; back = K.pick('square', 'arched')
    for sx in (-1, 1):
        w.merge(SF.tapered_leg(zs - .05, .042, .03, 0, -.01), T((sx * (W / 2 - .03), -D / 2 + .035, 0)))
        w.merge(O.tube([(sx * (W / 2 - .03), D / 2 - .03, 0), (sx * (W / 2 - .028), D / 2 - .022, zs - .05), (sx * (W / 2 - .03), D / 2 + .055, .97)], [.017, .019, .017], 8))   # back legs run up into the stiles
    w.box(-W / 2 + .02, W / 2 - .02, -D / 2 + .02, D / 2 - .02, zs - .1, zs - .05)                                                     # seat rail
    for sy in (-1, 1): w.box(-W / 2 + .03, W / 2 - .03, sy * (D / 2 - .035) - .008, sy * (D / 2 - .035) + .008, .14, .16)          # stretchers
    up.merge(SF.cushion(W - .02, D - .02, .085, r=.03, crown=.12, n_in=3, n_arc=2, belly=.004), T((0, 0, zs - .055)))
    pp.merge(SF.piped(W - .02, D - .02, .085, .03, (.0,), .005), T((0, 0, zs - .055)))
    bk = SF.cushion(W - .085, .06, .44 if back == 'square' else .46, r=.025, crown=0, n_in=3, n_arc=2, belly=.006)
    if back == 'arched':
        for i, (x, y, z) in enumerate(bk.v): bk.v[i] = (x, y, z * (1 - .12 * (2 * x / W) ** 2) if z > .2 else z)
    up.merge(bk, T((0, D / 2 - .012, .5)) @ RX(math.radians(-6)))
    return [(w, M['wood_espresso']), (up, M[mat]), (pp, M[mat])]


def _bowl_ring(a, b, cy, z, n=28, e=2.2, front=.14):
    """A ring round an elongated toilet bowl: wider at the back (+y), narrowing to the front (-y)."""
    pts = []
    for x, y in SC.superellipse(a, b, e, n, a0=-math.pi / 2):
        k = 1 - front * max(0.0, -y / b) ** 1.5; pts.append((x * k, y + cy, z))
    return pts


@O.variable(8)
def toilet(M):
    """A clean white vitreous-china toilet as the photographs show them (EFTA00000172, 311, 418, 815): an elongated bowl
    on a pedestal foot with a white seat and lid, the lid up on some and the seat up on a few (EFTA00000815), and a
    close-coupled tank with a chrome lever; or a one-piece skirted toilet with an electronic bidet seat and its side
    panel (photograph EFTA00000418); or a wall-hung bowl on its in-wall frame, boxed and tiled white, with a flush plate.
    Front towards -y, 0.45 wide and 0.74 deep."""
    SC.mats(M)
    kind = K.pick('coupled', 'onepiece', 'coupled', 'wall', 'coupled', 'onepiece', 'coupled', 'coupled')
    china, seat, chrome, dark = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    zr = .4 if kind != 'onepiece' else .39; cy = -.1; A, B = .18, .25       # rim half-width and half-length, bowl centre y
    if kind == 'wall':
        foot = [_bowl_ring(A * .8, B * .75, cy + .06, .2, e=2.2), _bowl_ring(A * .97, B * .96, cy + .01, .29), _bowl_ring(A, B, cy, zr - .03)]
    elif kind == 'onepiece':     # the skirt: squarer, straight down to the floor
        foot = [_bowl_ring(A * .9, B * 1.05, cy + .05, 0, e=3.2, front=.1), _bowl_ring(A * .95, B * 1.03, cy + .03, .2, e=3.0, front=.1), _bowl_ring(A, B, cy, zr - .03, e=2.6)]
    else:                        # a pedestal foot, the trapway's swell, and out to the rim
        foot = [_bowl_ring(.11, .15, cy + .09, 0, e=2.4, front=.05), _bowl_ring(.1, .14, cy + .08, .1, e=2.4, front=.05), _bowl_ring(.13, .18, cy + .05, .2), _bowl_ring(A * .95, B * .93, cy + .015, .3), _bowl_ring(A, B, cy, zr - .03)]
    rings = foot + [_bowl_ring(A, B, cy, zr), _bowl_ring(A - .035, B - .035, cy, zr + .002), _bowl_ring(A - .05, B - .055, cy + .01, zr - .04),
                    _bowl_ring(A - .085, B - .11, cy + .03, zr - .16), _bowl_ring(.045, .06, cy + .07, zr - .2)]
    china.merge(SC.skin(rings, cap0=kind != 'wall', cap1=True))
    if kind == 'wall':
        china.merge(_lathe([(0, 0), (.06, 0), (.06, .02), (0, .02)], 18), RX(math.pi / 2) @ T((0, .18, -.12)) if False else T((0, .14, .21)) @ RX(-math.pi / 2) @ T((0, 0, -.02)))
    # the back deck the tank or the frame stands on
    deck = SF.cushion(.36, .16, .06, r=.02, n_in=2, n_arc=2); china.merge(deck, T((0, .14, zr - .06)))
    if kind == 'coupled':
        tw, td, th = .44, .19, .37
        china.merge(SF.cushion(tw, td, th, r=.025, n_in=3, n_arc=2, belly=.003), T((0, .29 - td / 2 + .03, zr - .01)))
        china.merge(SF.cushion(tw + .02, td + .02, .035, r=.012, crown=.05, n_in=3, n_arc=2), T((0, .29 - td / 2 + .03, zr - .01 + th)))
        lever = (-tw / 2 + .05, .29 - td + .03 - .005, zr + th - .07)
        chrome.merge(O.cyl(.012, .012, 12), T(lever) @ RX(math.pi / 2)); chrome.merge(O.rounded_box(.09, .012, .012, .005, 2), T((lever[0] + .045, lever[1] - .012, lever[2] - .006)))
    elif kind == 'onepiece':     # a low tank moulded with the bowl
        china.merge(SF.cushion(.4, .22, .28, r=.06, n_in=3, n_arc=3, belly=.004), T((0, .24, zr - .1)))
        china.merge(SF.cushion(.41, .23, .04, r=.02, crown=.08, n_in=3, n_arc=2), T((0, .24, zr + .17)))
        chrome.merge(O.cyl(.016, .006, 14), T((0, .24, zr + .21)))
    else:                        # the boxed frame behind a wall-hung bowl, and its flush plate
        china.merge(O.rounded_box(.5, .2, 1.1, .01, 2), T((0, .22 + .1, 0)))
        chrome.merge(O.rounded_box(.24, .012, .16, .01, 3), T((0, .22 - .006, .95))); dark.box(-.115, -.005, .21, .214, .955, 1.10); dark.box(.005, .115, .21, .214, .955, 1.10)
    # seat and lid: the seat a flat elongated ring on the rim, the lid over it, or up against the tank
    sring = [_bowl_ring(A - .005, B - .005, cy - .005, zr + .006, n=28), _bowl_ring(A - .003, B - .003, cy - .005, zr + .026, n=28), _bowl_ring(A - .062, B - .072, cy + .005, zr + .026, n=28), _bowl_ring(A - .064, B - .074, cy + .005, zr + .008, n=28)]
    sr = SC.skin(sring + [sring[0]], cap0=False, cap1=False)
    lid = SC.skin([_bowl_ring(A - .002, B - .0, cy - .008, 0, n=28), _bowl_ring(A - .006, B - .004, cy - .008, .018, n=28), _bowl_ring(A - .03, B - .03, cy - .006, .028, n=28)])
    pose = K.pick('down', 'up', 'down', 'seat_up') if K.VAR else 'down'
    hinge = Vector((0, .115 if kind == 'coupled' else cy + B + .005, zr + .03))
    up_m = T(hinge) @ RX(math.radians(-96 if kind == 'coupled' else -100)) @ T(-hinge) @ T((0, hinge.y - (cy + B + .005), 0))
    seat.merge(sr, up_m if pose == 'seat_up' else Matrix())
    seat.merge(lid, (up_m if pose in ('up', 'seat_up') else Matrix()) @ T((0, 0, zr + .028)))
    if kind == 'onepiece':       # the bidet seat's control body behind the seat, and its side panel of buttons
        seat.merge(SF.cushion(.4, .12, .07, r=.03, n_in=2, n_arc=2), T((0, cy + B - .02, zr)))
        seat.merge(SF.cushion(.03, .16, .05, r=.012, n_in=2, n_arc=2), T((A + .018, cy + .07, zr + .005)))
        for k in range(4): dark.merge(O.cyl(.006, .003, 10), T((A + .034, cy + .02 + k * .028, zr + .03)) @ RY(math.pi / 2))
    if K.VAR is None or K.chance(.5):
        dark.merge(O.cyl(.007, .012, 8), T((-.1, cy + .2, 0))); dark.merge(O.cyl(.007, .012, 8), T((.1, cy + .2, 0)))     # floor bolt caps
    return [(china, M['china']), (seat, M['seat_white']), (chrome, M['chrome']), (dark, M['chrome'] if kind == 'wall' else M['seat_white'])]


# ------------------------------------------------------------------ shoes, a pair at a time
def _foot_w(u):
    """Half-width (m) of a man's shoe's sole at u along it, 0 at the heel and 1 at the toe."""
    pts = ((0, .026), (.12, .033), (.35, .036), (.55, .042), (.7, .047), (.78, .047))
    if u >= .78: return .047 * math.sqrt(max(0.0, 1 - ((u - .78) / .22) ** 2)) ** .8
    if u <= 0: return .026 * .7
    for (a, wa), (b, wb) in zip(pts[:-1], pts[1:]):
        if a <= u <= b: return wa + (wb - wa) * (u - a) / (b - a)
    return .04


def _shoe(kind, L=.28, side=1):
    """One shoe, toe towards -y, its heel at +y, centred on x = 0, standing on z = 0. Returns {part: Geo}:
    'upper', 'sole', 'lining' (the dark insole seen through the opening), 'trim' (laces, straps, toe caps)."""
    G = {k: K.Geo() for k in ('upper', 'sole', 'lining', 'trim', 'shaft')}
    N, m = 24, 20
    sole_t = dict(oxford=.014, loafer=.012, trainer=.03, hightop=.028, boot=.022, felt=.02, slipper=.018, slide=.028, flipflop=.018).get(kind, .015)
    heel = dict(oxford=.018, loafer=.016, boot=.025).get(kind, 0.0)
    us = [i / N for i in range(int(N * .8) + 1)] + [.83, .86, .89, .92, .945, .965, .98, .99, .997, 1.0]      # finer round the toe
    Y = lambda u: L / 2 - u * L
    CX = lambda u: side * .007 * (u - .35)                     # the inner edge runs straighter: a left and a right
    def zsole(u): return sole_t + heel * (1 if u < .22 else max(0.0, 1 - (u - .22) / .14)) ** 1.5
    # the sole: the outline extruded, a little proud of the upper all round; the heel a block under the back third
    outline = []
    for u in us + [1.0]:
        w = _foot_w(u) + .004; outline.append((u, w))
    ring_lo, ring_hi = [], []
    for u, w in outline[:-1]: ring_lo.append((CX(u) + w, Y(u))); ring_hi.insert(0, (CX(u) - w, Y(u)))
    poly = ring_lo + ring_hi
    def prism(z0, z1, pts):
        g = K.Geo(); n = len(pts); g.add([(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))]); return K.fix_winding(g)
    if kind in ('slide', 'flipflop'):
        G['sole'].merge(prism(0, sole_t, poly)); G['lining'].merge(prism(sole_t, sole_t + .003, [(x * .93, y * .97) for x, y in poly]))
        if kind == 'slide':                                    # one broad strap over the forefoot
            rings = []
            for k in range(13):
                a = math.pi * k / 12; w = _foot_w(.55) + .006; x, z = -math.cos(a) * w, sole_t + math.sin(a) * .045
                nx, nz = -math.cos(a), math.sin(a)
                rings.append([(x + CX(.55), Y(.42), z), (x + CX(.55), Y(.68), z), (x + nx * .007 + CX(.55), Y(.68), z + nz * .007), (x + nx * .007 + CX(.55), Y(.42), z + nz * .007)])
            G['trim'].merge(SC.skin(rings))
        else:                                                  # a toe post and a V of thongs to the sides
            post = (CX(.8) - side * .012, Y(.8), sole_t)
            for sx in (-1, 1): G['trim'].merge(SC.tube([post, (post[0] + sx * .02, Y(.68), sole_t + .028), (CX(.5) + sx * (_foot_w(.5) + .002), Y(.52), sole_t + .004)], .0045, 8))
            G['trim'].merge(O.cyl(.004, .02, 8), T(post))
        return G
    top = {'oxford': (.068, .062, .074, .034), 'loafer': (.062, .056, .068, .033), 'trainer': (.08, .074, .085, .052), 'hightop': (.09, .08, .088, .055),
           'boot': (.08, .078, .085, .045), 'felt': (.085, .08, .09, .05), 'slipper': (.06, .055, .07, .05)}[kind]   # heights: heel collar, collar front, instep, toe
    def H(u):
        hc, hf, hi, ht = top
        if u < .3: return hc + (hf - hc) * u / .3
        if u < .5: return hf + (hi - hf) * (u - .3) / .2
        v = hi + (ht - hi) * min(1.0, (u - .5) / .42) ** 1.2
        if u > .92: v = zsole(u) + (v - zsole(u)) * (.45 + .55 * math.sqrt(max(0.0, 1 - ((u - .92) / .08) ** 2)))
        return v
    o0, o1 = (-.05 if kind == 'slipper' else .03), (.45 if kind == 'slipper' else .36 if kind in ('oxford', 'trainer', 'hightop') else .33)   # the opening
    rings = []; tops = []
    for u in us[:-1] + [.998]:
        w = _foot_w(u) + .001; zb = zsole(u); h = H(u) - zb; e = 2.4 if kind != 'slipper' else 2.1; ring = []
        for k in range(m):
            t = -math.pi / 2 + math.tau * k / m; c, s = math.cos(t), math.sin(t)
            x = w * math.copysign(abs(c) ** (2 / e), c); z = h / 2 + h / 2 * math.copysign(abs(s) ** (2 / 2.2), s)
            if s > .2 and o0 < u < o1 and kind not in ('boot', 'felt'):     # dent the top where the foot goes in
                ou = (u - (o0 + o1) / 2) / ((o1 - o0) / 2); ox = x / (w * .78)
                if ou * ou + ox * ox < 1: z -= (h - .006) * (1 - ou * ou - ox * ox) ** .25
            ring.append((x + CX(u), Y(u), zb + max(z, 0.0)))
        rings.append(ring)
    G['upper'].merge(SC.skin(rings, cap0=True, cap1=True))
    srings = []                                                 # the sole: a wedge, thick under the heel, a little proud of the upper
    for u in us[:-1] + [.999]:
        w = _foot_w(u) + .004; zt = zsole(u) + .002; srings.append([(CX(u) - w, Y(u), 0), (CX(u) + w, Y(u), 0), (CX(u) + w, Y(u), zt), (CX(u) - w, Y(u), zt)])
    G['sole'].merge(SC.skin(srings))
    uc = (o0 + o1) / 2
    if kind not in ('boot', 'felt'):                           # the insole seen through the opening
        lz = zsole(uc) + .012
        G['lining'].merge(SC.skin([[(CX(uc) + math.cos(a) * _foot_w(uc) * .72, Y(uc) + math.sin(a) * (o1 - o0) / 2 * L * .92, lz) for a in [k * math.tau / 16 for k in range(16)]]], True, False))
    if kind in ('boot', 'felt', 'hightop'):                    # the shaft: rings rising round the ankle, open at the top
        hs = {'boot': .2, 'felt': .3, 'hightop': .13}[kind]; uy = .2; sh = []
        for k in range(7):
            z = top[0] * .6 + (hs - top[0] * .6) * k / 6; a = .038 + .004 * math.sin(k / 6 * math.pi) if kind != 'felt' else .045 + .006 * k / 6; b = .05 - .006 * k / 6 if kind != 'felt' else .055
            sh.append([(CX(uy) + a * math.cos(q * math.tau / 18), Y(uy) - .01 * k / 6 + b * math.sin(q * math.tau / 18), z) for q in range(18)])
        inner = [[(x - (x - CX(uy)) * .12, y - (y - Y(uy)) * .12, hs - .004) for x, y, _ in sh[-1]], [(x - (x - CX(uy)) * .12, y - (y - Y(uy)) * .12, hs - .03) for x, y, _ in sh[-1]]]
        G['shaft'].merge(SC.skin(sh + inner, cap0=False, cap1=False)); G['lining'].merge(SC.skin([inner[-1]], True, False))
    if kind not in ('boot', 'felt'):                           # a rolled collar round the opening
        cpts = []
        for k in range(24):
            a = k * math.tau / 24; ou, ox = math.sin(a), math.cos(a); u = uc + ou * (o1 - o0) / 2 * 1.02
            if u < 0: continue
            cpts.append((CX(u) + ox * _foot_w(max(u, 0)) * .8, Y(u), H(max(u, 0.0)) - .003))
        if kind == 'slipper': cpts = [p_ for p_ in cpts]
        G['trim' if kind != 'oxford' else 'upper'].merge(SC.tube(cpts + ([cpts[0]] if kind != 'slipper' else []), .004, 8, caps=kind == 'slipper'))
    if kind in ('oxford', 'trainer', 'hightop'):               # laces across the throat
        for k in range(5 if kind != 'hightop' else 6):
            u = .36 + k * .045; z = H(u) + .002
            G['trim'].box(CX(u) - _foot_w(u) * .45, CX(u) + _foot_w(u) * .45, Y(u) - .003, Y(u) + .003, z - .004, z)
    if kind == 'loafer':                                        # the moccasin seam and saddle strap
        u = .44; G['trim'].merge(SC.tube([(CX(u) - _foot_w(u) * .7, Y(u), H(u) - .006), (CX(u), Y(u) - .004, H(u) + .002), (CX(u) + _foot_w(u) * .7, Y(u), H(u) - .006)], .0035, 8))
    if kind in ('trainer', 'hightop'):                          # a rubber toe cap
        G['trim'].merge(SC.skin([[(CX(u) + _foot_w(u) * .99 * math.cos(a) * 1.02, Y(u), zsole(u) + .001 + (H(u) - sole_t) * .32 * (.5 + .5 * math.sin(a))) for a in [k * math.pi / 8 for k in range(9)]] for u in (.86, .92, .97)], False, False)) if False else None
    return G


SHOE_KINDS = [('oxford', 'leather_black'), ('trainer', 'mesh_white'), ('loafer', 'leather_cognac'), ('slide', 'leather_cognac'), ('boot', 'leather_brown'), ('oxford', 'leather_cognac'),
              ('slipper', 'fur_grey'), ('trainer', 'mesh_white'), ('loafer', 'leather_black'), ('flipflop', 'plastic_red'), ('hightop', 'cloth_black'), ('felt', 'felt_band'), ('boot', 'leather_black'), ('slipper', 'cloth_pink')]


@O.variable(14)
def shoe_pair(M):
    """A pair of shoes side by side, toes towards -y, as the closets and descriptions have them: black and brown oxfords
    and loafers, brown and black leather boots, white athletic trainers, a black canvas high-top (no maker's patch),
    brown slides and red flip-flops (EFTA00000558, 1659), grey and pink slippers (EFTA00000231), and cream felt boots
    with a red and black band (EFTA00000200, 640). Leather shoes and boots are about half of them."""
    SC.mats(M)
    kind, mat = K.pick(*SHOE_KINDS)
    L = .28 if kind not in ('slipper', 'flipflop') else .27; gap = .055 if kind in ('boot', 'felt') else .05
    soles = dict(oxford='leather_black', loafer='leather_brown', boot='leather_black', trainer='sole_white', hightop='sole_white', felt='sole_gum', slipper='sole_white', slide='leather_brown', flipflop='black')
    out = {}
    for side in (-1, 1):
        G = _shoe(kind, L, side); Mx = T((side * (gap + .006), side * K.between(-.01, .01) if K.VAR else 0, 0)) @ RZ(side * K.between(.0, .05) if K.VAR else 0)
        for part, g in G.items():
            if g.v: out.setdefault(part, K.Geo()).merge(g, Mx)
    mm = dict(upper=mat, shaft=mat if kind != 'felt' else 'felt_band', sole=soles[kind], lining='leather_brown' if kind == 'slide' else 'black' if kind == 'flipflop' else 'cloth_beige' if kind == 'slipper' else 'phone_dark',
              trim={'oxford': 'phone_dark', 'trainer': 'mesh_white' if False else 'cloth_white', 'hightop': 'cloth_white', 'loafer': mat, 'slide': mat, 'flipflop': mat}.get(kind, mat))
    if kind == 'felt': mm['upper'] = 'cloth_beige'
    return [(g, M[mm[p]]) for p, g in out.items()]


@O.variable(3)
def curtain_panel(M, mat='cloth_white', w=1.02, h=3.25):
    """A curtain panel on its rod, facing -y: deep regular folds that tighten into pinch pleats under a heading tape and
    open a little towards the hem, rings on a rod (EFTA00001653 sheer white, 661 dark blue velvet, 483 dark red, 1389
    white with a blue stripe; photographs 212 navy and white chevron, 246 and 249 cream with blue sprigs and red rope
    tie-backs). Some panels are gathered back with a rope tie-back. mat 'edge_stripe': white with a blue band down the
    leading edge."""
    SC.mats(M)
    form = K.pick('hang', 'hang', 'tied') if mat not in ('sheer_white',) else 'hang'
    main = 'cloth_white' if mat == 'edge_stripe' else 'chevron_navy_big' if mat == 'chevron_navy' else mat
    if main == 'chevron_navy_big' and main not in M: M[main] = SC.pmat('chevron_navy_big', 'chevron_navy', 1.1)
    cloth, band, rod, rope = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    printed = main in ('toile_blue', 'chevron_navy_big')          # a print would smear on steep folds (the box projection), so its folds are shallower
    folds = round(K.vary(7 if printed else 8, .1)); nx, nz = folds * 8, 16; lam = w / folds; ztape = h - .12
    tie_z, tie_side = h * .36, K.pick(-1, 1)
    zs = [h * (j / nz) ** .9 for j in range(nz + 1)]
    V = []
    for z in zs:
        t = z / h; amp = (.04 + .012 * (1 - t)) * (.6 if mat == 'sheer_white' else .5 if printed else 1)
        row = []
        for i in range(nx + 1):
            u = i / nx; x = (u - .5) * w * (1 + .06 * (1 - t))
            ph = u * folds * math.tau
            if z > ztape - .05:                         # pinch pleats: the fold gathered tight under the tape, a flat space between
                k = min(1.0, (z - (ztape - .05)) / .05); y = amp * (math.sin(ph) * (1 - k) + k * .6 * math.copysign(abs(math.sin(ph)) ** 3, math.sin(ph)))
            else: y = amp * math.sin(ph) * (1 + .15 * math.sin(ph * .5 + z * 2.3))
            if form == 'tied':                          # drawn back to one side at the tie, blousing above and below
                pull = math.exp(-((z - tie_z) / (h * .35)) ** 2) * (1 if z < ztape - .3 else max(0.0, (ztape - z) / .3))
                side_x = tie_side * w * .42; x = x + (side_x - x) * pull * .62; y *= 1 + pull * .9
            row.append((x, y - .08, z))
        V.append(row)
    def quad_rows(g, i0, i1):
        o = len(g.v); cols = i1 - i0 + 1
        for row in V: g.v.extend(row[i0:i1 + 1])
        g.f.extend((o + j * cols + i, o + j * cols + i + 1, o + (j + 1) * cols + i + 1, o + (j + 1) * cols + i) for j in range(nz) for i in range(cols - 1))
    if mat == 'edge_stripe':
        e0 = int(nx * .09); e1 = int(nx * .16)
        quad_rows(cloth, 0, e0); quad_rows(band, e0, e1); quad_rows(cloth, e1, nx)
    else: quad_rows(cloth, 0, nx)
    cloth.box(-w / 2, w / 2, -.09, -.07, ztape, ztape + .1) if False else None
    tape = K.Geo(); tape.box(-w / 2 - .01, w / 2 + .01, -.088, -.072, ztape, h)          # the heading tape, stiff and flat
    rz = h + .05; rod.merge(SC.tube([(-w / 2 - .08, -.08, rz), (w / 2 + .08, -.08, rz)], .012, 12))
    for sx in (-1, 1): rod.merge(SC.lathe([(0, 0), (.022, .006), (.024, .03), (.012, .05), (0, .056)], 14), T((sx * (w / 2 + .08), -.08, rz)) @ RY(sx * math.pi / 2))   # finials
    for i in range(folds + 1):
        x = -w / 2 + i * w / folds; rod.merge(SC.tube([(x + .02 * math.cos(a * math.tau / 8), -.08, rz + .02 * math.sin(a * math.tau / 8)) for a in range(8)], .004, 5, closed=True, caps=False))
        rod.merge(K.Geo().box(x - .003, x + .003, -.083, -.077, h - .01, rz - .02))
    if form == 'tied':                                  # a red rope tie-back with a tassel
        cx = tie_side * w * .42; pts = []
        for a in range(17):
            q = a / 16 * math.tau; pts.append((cx + .16 * math.cos(q), -.08 + .09 * math.sin(q), tie_z + .02 * math.sin(q * 2)))
        rope.merge(SC.tube(pts, .011, 8, closed=True, caps=False))
        rope.merge(SC.lathe([(0, 0), (.03, .02), (.026, .14), (.012, .17), (0, .18)], 12), T((cx - tie_side * .16, -.09, tie_z - .2)))
    out = [(cloth, M[main]), (tape, M[main]), (rod, M['brass'] if main in ('velvet_red', 'toile_blue', 'cloth_cream') else M['chrome']), (rope, M['cloth_red'])]
    if band.v: out.append((band, M['cloth_blue']))
    return out


def gilt_coffee_table(M, w=1.2, d=.7, h=.45):
    """A golden rectangular coffee table (EFTA00001028; photograph EFTA00000151): a gilt frame of square bars round
    the box's edges, a glass top in it and a glass shelf below."""
    SC.mats(M)
    f, gl = K.Geo(), K.Geo(); t = .025
    for z in (0, .12, h - t):
        for sy in (-1, 1): f.box(-w / 2, w / 2, sy * (d / 2 - t / 2) - t / 2, sy * (d / 2 - t / 2) + t / 2, z, z + t)
        for sx in (-1, 1): f.box(sx * (w / 2 - t / 2) - t / 2, sx * (w / 2 - t / 2) + t / 2, -d / 2 + t, d / 2 - t, z, z + t)
    for sx in (-1, 1):
        for sy in (-1, 1): f.box(sx * (w / 2 - t / 2) - t / 2, sx * (w / 2 - t / 2) + t / 2, sy * (d / 2 - t / 2) - t / 2, sy * (d / 2 - t / 2) + t / 2, t, h - t)
    gl.box(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, h - .012, h - .002); gl.box(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, .12 + t, .12 + t + .008)
    return [(f, M['gilt_frame']), (gl, M['glass'])]


def _ell_like(ring, a, b, z):
    """An ellipse of half-axes a, b at height z with a point at the same angle as each point of `ring`."""
    out = []
    for x, y, _ in ring:
        t = math.atan2(y / b, x / a); out.append((a * math.cos(t), b * math.sin(t), z))
    return out


@O.variable(4)
def bathtub(M):
    """A bathtub as the photographs show them, long side along y, 1.7 long: a large white oval soaking tub dropped into
    a white stone surround with a deck-mounted chrome filler (EFTA00001800, 1809, 1812, 2025; EFTA00000274 'white
    marble surround'), or an alcove tub with a marble apron behind two chrome-framed sliding glass doors, between tiled
    end walls, its spout on the end wall (EFTA00000311, 562, 557)."""
    SC.mats(M)
    form = K.pick('oval', 'alcove', 'oval', 'alcove')
    china, stone, chrome, glass = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if form == 'oval':
        W, L, Hd = 1.0, 1.7, .55; a, b = .4, .78
        outer0 = SF.rrect(W, L, .04, 0, 6); outer1 = SF.rrect(W, L, .04, Hd, 6); m = len(outer0)
        stone.merge(SC.skin([outer0, outer1], cap0=True, cap1=False))
        rim = _ell_like(outer1, a, b, Hd); stone.merge(SC.skin([outer1, rim], False, False))
        bowl = [rim, _ell_like(outer1, a - .005, b - .005, Hd + .012), _ell_like(outer1, a - .03, b - .03, Hd + .012), _ell_like(outer1, a - .04, b - .045, Hd - .05),
                _ell_like(outer1, a - .07, b - .1, Hd - .3), _ell_like(outer1, a - .12, b - .2, Hd - .44), _ell_like(outer1, a - .2, b - .34, Hd - .46)]
        china.merge(SC.skin(bowl, False, True))
        y0 = L / 2 - .06                                  # the filler: a tall arched spout and two handles on the deck at one end
        chrome.merge(SC.tube([(0, y0, Hd), (0, y0, Hd + .3), (0, y0 - .03, Hd + .36), (0, y0 - .12, Hd + .34), (0, y0 - .16, Hd + .28)], .014, 12))
        chrome.merge(O.cyl(.03, .012, 16), T((0, y0, Hd)))
        for sx in (-1, 1): chrome.merge(O.cyl(.018, .06, 14), T((sx * .16, y0, Hd))); chrome.merge(SC.tube([(sx * .16, y0, Hd + .06), (sx * .16, y0 - .07, Hd + .07)], .007, 8))
        return [(china, M['china']), (stone, M['marble_white']), (chrome, M['chrome'])]
    W, L, Hd = .76, 1.52, .55; wt = .08
    out0 = SF.rrect(W, L, .02, 0, 3); out1 = SF.rrect(W, L, .02, Hd, 3)
    china.merge(SC.skin([out0, out1], True, False))
    inner = [SF.rrect(W - .1, L - .1, .08, Hd, 3), SF.rrect(W - .14, L - .16, .1, Hd - .06, 3), SF.rrect(W - .22, L - .32, .12, Hd - .4, 3), SF.rrect(W - .3, L - .44, .1, Hd - .42, 3)]
    china.merge(SC.skin([out1] + inner, False, True))
    stone.merge(O.rounded_box(.02, L - .02, Hd - .06, .005, 2), T((-W / 2 - .01, 0, .03)))           # the marble apron
    tile = K.Geo()
    for sy in (-1, 1):                                    # tiled end walls, the spout's on one, and the back wall: the alcove
        tile.box(-W / 2 - .04, W / 2 + .005, sy * (L / 2 + wt / 2) - wt / 2, sy * (L / 2 + wt / 2) + wt / 2, 0, 2.0)
    tile.box(W / 2 + .005, W / 2 + .06, -L / 2 - wt, L / 2 + wt, 0, 2.0)
    chrome.merge(SC.tube([(0, L / 2, Hd + .25), (0, L / 2 - .1, Hd + .25), (0, L / 2 - .13, Hd + .22)], .016, 12))
    chrome.merge(O.cyl(.03, .02, 14), T((0, L / 2, 1.0)) @ RX(math.pi / 2)); chrome.merge(O.cyl(.04, .01, 16), T((0, L / 2, 1.0)) @ RX(math.pi / 2))
    chrome.merge(SC.tube([(0, L / 2, 1.9), (0, L / 2 - .2, 1.9)], .01, 10)); chrome.merge(O.cyl(.06, .02, 16), T((0, L / 2 - .2, 1.87)))
    zt = Hd + 1.45; x0 = -W / 2 + .03                     # sliding doors: a bottom and a top track, two framed panes overlapping
    for z in (Hd + .005, zt):
        chrome.box(x0 - .02, x0 + .02, -L / 2, L / 2, z, z + .03)
    for k_, (ya, yb, dx) in enumerate(((-L / 2 + .02, .06, -.012), (-.06, L / 2 - .02, .012))):
        x = x0 + dx
        glass.box(x - .003, x + .003, ya + .02, yb - .02, Hd + .045, zt - .015)
        for yy in (ya, yb - .02): chrome.box(x - .006, x + .006, yy, yy + .02, Hd + .035, zt - .005)
        chrome.box(x - .006, x + .006, ya, yb, Hd + .035, Hd + .055); chrome.box(x - .006, x + .006, ya, yb, zt - .025, zt - .005)
        chrome.box(x - .012 * (1 if dx > 0 else -1) - .004, x - .012 * (1 if dx > 0 else -1) + .004, (ya + yb) / 2 + (.25 if dx < 0 else -.25), (ya + yb) / 2 + (.27 if dx < 0 else -.23), Hd + .8, Hd + 1.1)
    return [(china, M['china']), (stone, M['marble_white']), (chrome, M['chrome']), (glass, M['glass']), (tile, M['marble_tile'])]


@O.variable(2)
def globe(M):
    """A desk globe, 0.3 m across its stand, as on the plinths of the Treaty Room: a dark blue celestial globe with gold
    stars on a brass pedestal (EFTA00000768), or a green political globe on a half meridian over a round base
    (EFTA00001275, 2016)."""
    SC.mats(M)
    if 'celestial' not in M: M['celestial'] = SC.pmat('celestial_globe', 'celestial', .3, .35, None, 0)
    if 'globe_political' not in M: M['globe_political'] = SC.pmat('political_globe', 'globe_political', .3, .3, None, 0)
    kind = K.pick('celestial', 'political'); R = .12; g, s = K.Geo(), K.Geo(); c = Vector((0, 0, .2 + R))
    pr = K.Profile(0, -R)
    for i in range(1, 24): u = i * math.pi / 24; pr.to(R * math.sin(u), -R * math.cos(u))
    pr.to(0, R)
    tilt = T(c) @ RY(math.radians(23.5))
    g.merge(K.lathe(pr, 40), tilt)
    mer = [(R * 1.08 * math.sin(a), 0, R * 1.08 * math.cos(a)) for a in [math.pi * (i / 24 - .5) + (0 if kind == 'political' else 0) for i in range(25)]]
    if kind == 'celestial':                              # a full brass meridian ring, a horizon ring, a turned pedestal
        s.merge(SC.tube([(R * 1.08 * math.sin(a), 0, R * 1.08 * math.cos(a)) for a in [i * math.tau / 48 for i in range(48)]], .006, 8, closed=True, caps=False), tilt)
        s.merge(SC.tube([(R * 1.12 * math.cos(a), R * 1.12 * math.sin(a), 0) for a in [i * math.tau / 48 for i in range(48)]], .008, 8, closed=True, caps=False), T(c))
        s.merge(SC.lathe([(0, 0), (.1, 0), (.1, .015), (.05, .04), (.03, .1), (.045, .14), (.02, .18), (.02, .2 + R - R * 1.12 + .02), (0, .2)], 28))
        for a in (0, math.pi): s.merge(SC.tube([(0, 0, .19), (R * 1.12 * math.cos(a) * .7, R * 1.12 * math.sin(a) * .7, .2 + R - .05), (R * 1.12 * math.cos(a), R * 1.12 * math.sin(a), .2 + R)], .006, 8))
        return [(g, M['celestial']), (s, M['brass'])]
    mer = [(R * 1.08 * math.sin(a), 0, R * 1.08 * math.cos(a)) for a in [math.pi * (i / 24) for i in range(25)]]      # a half meridian, pole to pole round the back
    s.merge(SC.tube(mer, .006, 8), tilt @ RZ(math.pi / 2)); end = tilt @ RZ(math.pi / 2) @ Vector(mer[-1])
    s.merge(SC.lathe([(0, 0), (.1, 0), (.1, .02), (.08, .03), (0, .035)], 28)); s.merge(SC.tube([(0, 0, .03), (end.x * .5, end.y * .5, (end.z + .03) / 2 - .02), tuple(end)], .01, 8))
    return [(g, M['globe_political']), (s, M['brass'] if K.chance(.5) else M['phone_dark'])]
