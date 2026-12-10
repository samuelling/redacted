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


def _lathe(pts, seg=28):
    return SC.lathe(pts, seg)


def _drop(L=.055, r=.009, sides=4):
    """A cut-crystal prism drop hanging from the origin: a short neck, a faceted body, a point."""
    g = K.Geo(); top = (0, 0, 0); ring1 = [(r * .45 * math.cos(a * math.tau / sides), r * .45 * math.sin(a * math.tau / sides), -L * .12) for a in range(sides)]
    ring2 = [(r * math.cos((a + .5) * math.tau / sides), r * math.sin((a + .5) * math.tau / sides), -L * .45) for a in range(sides)]
    v = [top] + ring1 + ring2 + [(0, 0, -L)]; s = sides; f = []
    for i in range(s): j = (i + 1) % s; f.append((0, 1 + j, 1 + i)); f.append((1 + i, 1 + j, 1 + s + i)); f.append((1 + j, 1 + s + j, 1 + s + i)); f.append((1 + s + i, 1 + s + j, 1 + 2 * s))
    return g.add(v, f)


def _bead(r=.007):
    return _drop(r * 2, r, 4)


def _chain(a, b, link=.028, r=.0022):
    """A chain of oval links from a to b, alternate links turned a quarter."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(2, int(L / (link * .8))); t = (b - a).normalized(); g = K.Geo()
    u = t.cross(Vector((1, 0, 0))); u = u if u.length > 1e-3 else t.cross(Vector((0, 1, 0))); u.normalize()
    for i in range(n):
        c = a.lerp(b, (i + .5) / n); w = u if i % 2 else t.cross(u)
        pts = [c + t * (link * .5 * math.cos(q * math.tau / 10)) + w * (link * .22 * math.sin(q * math.tau / 10)) for q in range(10)]
        g.merge(SC.tube(pts, r, 5, closed=True, caps=False))
    return g


def _candle(g_sleeve, g_flame, M_, h=.085, r=.011):
    g_sleeve.merge(O.cyl(r, h, 12), M_); g_flame.merge(_lathe([(0, 0), (.007, .008), (.009, .02), (.006, .033), (0, .045)], 12), M_ @ T((0, 0, h)))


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
        metal.merge(_lathe(stem, 24)); metal.merge(_lathe([(0, .2), (.11, .2), (.13, .215), (.11, .23), (0, .23)], 28))          # lower arm plate
        metal.merge(_lathe([(0, .5), (.07, .5), (.085, .512), (.07, .524), (0, .524)], 24))
        nlow = K.pick(8, 6, 8, 10); tiers = ((nlow, R - .05, .215, .14), (6, .2, .512, .12))
        tips = []
        for n, rad, z0, rise in tiers:
            for i in range(n):
                a = (i + (.5 if z0 > .4 else 0)) / n * math.tau; c, s = math.cos(a), math.sin(a); pts = []
                for k in range(15):           # an S-scroll: a curl at the plate, out and down, round and up to the candle cup
                    t = k / 14; r_ = .1 + (rad - .1) * t + .035 * math.sin(t * math.pi * 2) * (1 - t) ** 2; z = z0 - .07 * math.sin(t * math.pi) + rise * t ** 2.2 + .03 * math.sin(t * math.pi * 3) * (1 - t) ** 3
                    pts.append((c * r_, s * r_, z))
                metal.merge(SC.tube(pts, [.01 - .004 * k / 14 for k in range(15)], 8, caps=False))
                tip = Vector((c * rad, s * rad, z0 + rise)); tips.append((tip, a, z0 < .4))
                metal.merge(_lathe([(0, -.035), (.006, -.018), (.03, -.004), (.038, .003), (.014, .008), (0, .01)], 16), T(tip))   # bobeche and cup
                _candle(sleeve, flame, T(tip + Vector((0, 0, .012))))
        if kind == 'crystal':
            for tip, a, n in tips:          # prisms off each drip pan, a swag of beads to the next arm on the lower tier
                for j in range(6 if n else 4):
                    q = a + j / (6 if n else 4) * math.tau; glass.merge(_drop(.07 if n else .055, .012), T(tip + Vector((math.cos(q) * .036, math.sin(q) * .036, .0))))
            low = [t_ for t_ in tips if t_[2]]
            for i in range(len(low)):
                A, B = low[i][0], low[(i + 1) % len(low)][0]
                for k in range(1, 10): p = A.lerp(B, k / 10) - Vector((0, 0, .11 * math.sin(math.pi * k / 10))); glass.merge(_bead(.008), T(p))
                glass.merge(_drop(.1, .016), T(A.lerp(B, .5) - Vector((0, 0, .11))))
                for k in (3, 7): glass.merge(_drop(.06, .011), T(A.lerp(B, k / 10) - Vector((0, 0, .11 * math.sin(math.pi * k / 10)))))
            for k in range(16):             # two rings of long prisms round the lower plate and the upper, and a ball at the foot
                q = k / 16 * math.tau; glass.merge(_drop(.15, .014), T((math.cos(q) * .125, math.sin(q) * .125, .2))); glass.merge(_drop(.09, .011), T((math.cos(q) * .08, math.sin(q) * .08, .5)))
            glass.merge(_lathe([(0, -.0), (.03, .015), (.035, .04), (.03, .065), (0, .08)], 12), T((0, 0, -.06)))
    elif kind == 'cobalt':
        # blown glass: a column of stacked bulbs and cups, twisted glass arms with tulip cups, leaves hanging between
        col = [(0, 0), (.03, .02), (.045, .06), (.03, .1), (.018, .12), (.05, .16), (.065, .21), (.05, .26), (.02, .29), (.03, .33), (.022, .38),
               (.045, .43), (.04, .48), (.018, .51), (.018, .7), (.035, .74), (.02, .78), (.01, .8)]
        glass.merge(_lathe(col, 22)); metal.merge(_lathe([(0, .8), (.008, .8), (.008, H - .05), (.06, H - .03), (.065, H - .01), (0, H)], 16))
        glass.merge(_lathe([(0, .26), (.15, .27), (.17, .29), (.12, .3), (0, .3)], 24))
        for tier, (n, rad, z0, rise) in enumerate(((8, R - .04, .28, .2), (6, .19, .5, .14))):
            for i in range(n):
                a = (i + .5 * tier) / n * math.tau; c, s = math.cos(a), math.sin(a); pts = []; rr = []
                for k in range(17):
                    t = k / 16; r_ = .05 + (rad - .05) * t; z = z0 - .09 * math.sin(t * math.pi) + rise * t ** 2
                    tw = .006 * math.sin(t * math.pi * 5); pts.append((c * r_ - s * tw, s * r_ + c * tw, z)); rr.append(.012 - .004 * t)
                glass.merge(SC.tube(pts, rr, 8, caps=False))
                tip = Vector(pts[-1]); glass.merge(_lathe([(0, -.02), (.016, -.012), (.032, .02), (.04, .05), (.03, .04), (0, .022)], 14), T(tip))
                _candle(sleeve, flame, T(tip + Vector((0, 0, .02))), .07, .01)
                for j in (-1, 1):                 # glass leaves: flat, pointed, drooping off the arm's elbow
                    q = Vector(pts[6]); lf = O.loft([((0, 0, 0), .003, .001), ((0, 0, -.03), .02, .004), ((0, 0, -.08), .002, .001)], 5)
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
