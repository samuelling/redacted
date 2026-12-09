"""The vehicles and plant the search photographs show parked about the island, as plain forms.

The audit of 8 Dec found the lawn's ranks were the wrong machines: no photograph names a pickup, the "jets" were in
collages, the loaders are mostly skid-steers and telehandlers. These are built from what the descriptions name:
a white dump truck, a yellow cement mixer, a white tanker, a box truck, the cab of a semi, a white ambulance with red
and silver stripes, sedans and an SUV, jet skis on trailers, green utility vehicles, a road roller.
Builders return [(Geo, material)] in metres on z = 0, the front towards +y.
"""
import math

from mathutils import Matrix

import kit as K
import objects as O

T = Matrix.Translation
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def mats():
    return dict(
        white=K.material('veh_white', (.85, .85, .84), .35), dark=K.material('veh_dark', (.03, .03, .035), .5), tyre=K.material('veh_tyre', (.02, .02, .02), .8), glass=K.material('veh_glass', (.02, .03, .04), .08),
        yellow=K.material('veh_yellow', (.9, .6, .03), .4), red=K.material('veh_red', (.6, .03, .03), .35), silver=K.material('veh_silver', (.6, .62, .64), .3, 1.0), green=K.material('veh_green', (.1, .32, .1), .4),
        navy=K.material('veh_navy', (.03, .04, .09), .25), blue=K.material('veh_blue', (.06, .2, .55), .4), container=K.material('container_green', (.05, .16, .1), .55), thatch=K.material('thatch', (.5, .4, .22), .95), timber=K.material('veh_timber', (.42, .28, .14), .7), cover=K.material('grill_cover', (.02, .02, .022), .7), kayak_yellow=K.material('kayak_yellow', (.9, .7, .05), .3), cloth=K.material('flag_cloth', (.5, .5, .5), .8), flag_navy=K.material('flag_navy', (.03, .05, .2), .8), orange=K.material('veh_orange', (.8, .35, .05), .4), cream=K.material('veh_cream', (.85, .8, .65), .4), steel=K.material('veh_steel', (.5, .52, .54), .4, 1.0),
    )


def wheels(g, pts, r, w):
    """Tyres with their axles along x, at each (x, y)."""
    for x, y in pts: g.merge(O.cyl(r, w, 14), T((x - w / 2, y, r)) @ RY(math.pi / 2))
    return g


def frustum(x0, x1, y0, y1, z0, X0, X1, Y0, Y1, z1):
    """A box whose top is a smaller rectangle than its bottom."""
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (X0, Y0, z1), (X1, Y0, z1), (X1, Y1, z1), (X0, Y1, z1)]
    return K.Geo().add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def truck(M, body='dump', L=8.0, cab='white'):
    """A conventional-cab work truck: dump, mixer, tanker, box, cab (the tractor unit alone) or ambulance."""
    amb = body == 'ambulance'; s = .72 if amb else 1.0; L = 6.6 if amb else 6.2 if body == 'cab' else L
    c, d, t, gl, b, x = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(); f = L / 2
    d.box(-.45, .45, -f, f - .3, .6, .85)
    wheels(t, [(sx * 1.02, f - 1.35) for sx in (-1, 1)] + [(sx * 1.02, y) for sx in (-1, 1) for y in ((-f + 1.1, -f + 2.35) if not amb else (-f + 1.5,))], .5, .32)
    c.box(-1.0, 1.0, f - 1.6, f, .86, 1.75); c.box(-1.2, 1.2, f - 3.1, f - 1.601, .86, 2.75); d.box(-1.1, 1.1, f, f + .12, .6, .95)
    gl.box(-1.05, 1.05, f - 1.6, f - 1.59, 1.85, 2.6)
    for sx in (-1, 1): gl.box(sx * 1.2 - .006, sx * 1.2 + .006, f - 2.6, f - 1.75, 1.85, 2.55)
    y0, y1 = -f, f - 3.25      # the bed, behind the cab
    if body == 'dump':
        b.box(-1.25, 1.25, y0, y1, .9, 1.02)
        for sx in (-1, 1): b.box(sx * 1.2 - .05, sx * 1.2 + .05, y0, y1, 1.021, 2.35)
        b.box(-1.14, 1.14, y1 - .1, y1, 1.021, 2.76); b.box(-1.14, 1.14, y0, y0 + .08, 1.021, 2.2); b.box(-1.25, 1.25, y1 - .1, y1 + 1.2, 2.761, 2.84)
    elif body == 'mixer':
        b.merge(K.lathe(P().to(.55, 0).to(1.2, .9).to(1.2, 2.3).to(.6, 3.7).to(.35, 3.9).to(0, 3.9), 18), T((0, y1 - .1, 2.0)) @ RX(math.radians(80)))
        x.box(-.2, .2, y0 - .5, y0 + .3, 1.2, 1.32); x.box(-.5, .5, y0 + .2, y0 + .32, .86, 2.9)
    elif body == 'tanker':
        b.merge(O.cyl(1.15, y1 - y0 - .1, 20), T((0, y0 + .05, 2.05)) @ RX(-math.pi / 2)); x.box(-.35, .35, (y0 + y1) / 2 - .35, (y0 + y1) / 2 + .35, 3.15, 3.3)
        for yy in (y0 + .8, y1 - .8): x.box(-1.0, 1.0, yy - .08, yy + .08, .86, 1.3)
    elif body == 'box':
        b.box(-1.25, 1.25, y0, y1, .9, 3.5)
    elif body == 'cab':
        x.merge(O.cyl(.5, .1, 14), T((0, -f + 1.7, .86))); x.box(-.5, .5, -f + .1, -f + 3.0, .851, .9)
    elif amb:
        b.box(-1.3, 1.3, y0, y1, .9, 3.5)
        for sx in (-1, 1): x.box(sx * 1.3 - .008, sx * 1.3 + .008, y0, y1, 1.7, 2.0); d.box(sx * 1.3 - .012, sx * 1.3 + .012, y0, y1, 1.55, 1.69)
        x.box(-.7, .7, f - 2.6, f - 2.3, 2.751, 2.9)
    parts = [(c, M[cab]), (d, M['silver' if amb else 'dark']), (t, M['tyre']), (gl, M['glass']), (b, M['yellow' if body == 'mixer' else 'white']), (x, M['red' if amb else 'steel'])]
    return [(K.Geo().merge(g, Matrix.Scale(s, 4)), m) for g, m in parts if g.v]


TRUCKS = ('dump', 'mixer', 'tanker', 'box', 'cab')


def car(M, kind='sedan', mat='navy'):
    """A sedan or an SUV."""
    b, gl, t = K.Geo(), K.Geo(), K.Geo(); suv = kind == 'suv'; L = 4.7
    b.merge(O.rounded_box(1.8, L, .62 if suv else .5, .3, 4), T((0, 0, .32 if suv else .28)))
    z0 = .94 if suv else .78; z1 = 1.72 if suv else 1.42; ya, yb = (-2.1, .9) if suv else (-1.35, .95)
    gl.merge(frustum(-.86, .86, ya, yb, z0 + .001, -.72, .72, ya + (.25 if suv else .55), yb - .65, z1))
    b.box(-.7, .7, ya + (.3 if suv else .6), yb - .7, z1 + .001, z1 + .03)
    wheels(t, [(sx * .78, sy * 1.45) for sx in (-1, 1) for sy in (-1, 1)], .34, .24)
    return [(b, M[mat]), (gl, M['glass']), (t, M['tyre'])]


def jet_ski(M, mat='red', trailer=True):
    """A personal watercraft, on its trailer or on the grass."""
    h, s, d, t = K.Geo(), K.Geo(), K.Geo(), K.Geo(); z = .62 if trailer else .0
    hull = O.loft([((0, 0, -1.55), .08, .06), ((0, 0, -1.1), .5, .26), ((0, 0, 0), .6, .33), ((0, 0, 1.0), .5, .3), ((0, 0, 1.6), .12, .12)], 12)
    h.merge(hull, T((0, 0, z + .36)) @ RX(-math.pi / 2))
    s.merge(O.rounded_box(.42, 1.25, .2, .12, 3), T((0, -.45, z + .62))); s.merge(O.rounded_box(.3, .5, .3, .1, 3), T((0, .5, z + .6)))
    d.merge(O.tube([(-.32, .45, z + 1.0), (0, .55, z + .95), (.32, .45, z + 1.0)], [.022] * 3, 5))
    if trailer:
        for sx in (-1, 1): d.box(sx * .45 - .04, sx * .45 + .04, -1.6, 1.2, .5, .58); d.box(sx * .25 - .06, sx * .25 + .06, -1.2, .9, .585, .64)
        d.box(-.04, .04, 1.2, 2.5, .5, .58); d.box(-.75, .75, -.5, -.4, .42, .5); wheels(t, [(-.72, -.45), (.72, -.45)], .3, .2)
    return [(h, M[mat]), (s, M['dark']), (d, M['steel']), (t, M['tyre'])]


def utv(M, mat='green'):
    """A side-by-side utility vehicle with a cargo bed: the green ones the island's crews drove."""
    b, d, t, s = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    b.box(-.7, .7, .55, 1.35, .45, .95); b.box(-.72, .72, -1.4, -.35, .7, 1.05); b.box(-.7, .7, -.3499, .5499, .45, .6)
    s.merge(O.rounded_box(1.2, .5, .14, .05, 2), T((0, -.05, .601))); s.box(-.6, .6, -.33, -.25, .741, 1.15)
    for sx in (-1, 1):
        d.merge(O.tube([(sx * .66, .55, .95), (sx * .66, .35, 1.85), (sx * .66, -.32, 1.85), (sx * .66, -.34, 1.05)], [.025] * 4, 5))
    d.merge(O.tube([(-.66, .35, 1.85), (.66, .35, 1.85)], [.025, .025], 5)); d.merge(O.tube([(-.66, -.32, 1.85), (.66, -.32, 1.85)], [.025, .025], 5)); d.box(-.5, .5, -1.45, 1.4, .3, .449)
    wheels(t, [(sx * .68, y) for sx in (-1, 1) for y in (-.95, .95)], .32, .24)
    return [(b, M[mat]), (d, M['dark']), (t, M['tyre']), (s, M['yellow'])]


def skid_steer(M):
    """A yellow skid-steer loader: black cab, lift arms, bucket down."""
    b, d, t = K.Geo(), K.Geo(), K.Geo(); b.box(-.6, .6, -1.2, .7, .35, 1.1)
    for sx in (-1, 1): b.box(sx * .82 - .09, sx * .82 + .09, -1.0, 1.25, 1.0, 1.18); b.box(sx * .82 - .09, sx * .82 + .09, -1.2, -.9, .35, 1.181); b.box(sx * .82 - .08, sx * .82 + .08, 1.1, 1.3, .2, .999)
    d.box(-.55, .55, -.9, .5, 1.101, 2.0); b.merge(frustum(-.9, .9, 1.3, 1.95, .05, -.9, .9, 1.3, 1.45, .7))
    wheels(t, [(sx * .78, y) for sx in (-1, 1) for y in (-.7, .45)], .42, .3)
    return [(b, M['yellow']), (d, M['dark']), (t, M['tyre'])]


def telehandler(M):
    """An orange and cream telehandler: the cab to one side, the boom laid forward, forks on the grass."""
    b, c, d, t = K.Geo(), K.Geo(), K.Geo(), K.Geo(); b.box(-1.05, 1.05, -2.4, 2.0, .7, 1.5)
    c.box(-1.0, -.1, -1.0, .6, 1.501, 2.6); d.box(-1.006, -.094, -.9, .5, 1.75, 2.5)
    b.merge(K.Geo().box(.15, .65, -2.3, 3.4, 0, .45), T((0, 0, 1.52)) @ RX(math.radians(-9)))
    d.box(.1, .7, 3.35, 3.5, .15, 1.2)
    for x in (.18, .62): d.box(x - .05, x + .05, 3.5, 4.6, .12, .2)
    wheels(t, [(sx * 1.0, y) for sx in (-1, 1) for y in (-1.5, 1.3)], .62, .42)
    return [(b, M['orange']), (c, M['cream']), (d, M['dark']), (t, M['tyre'])]


def road_roller(M):
    """A road roller: a steel drum in front, the engine and seat behind, a roll bar."""
    b, d, s, t = K.Geo(), K.Geo(), K.Geo(), K.Geo(); s.merge(O.cyl(.65, 1.7, 20), T((-.85, 1.4, .65)) @ RY(math.pi / 2))
    for sx in (-1, 1): b.box(sx * .95 - .06, sx * .95 + .06, .6, 2.1, .5, .8)
    b.box(-.8, .8, -1.9, .55, .6, 1.5); b.box(-.8, .8, 2.0, 2.12, .5, 1.3); d.box(-.3, .3, -.5, .1, 1.501, 1.9)
    for sx in (-1, 1): d.merge(O.tube([(sx * .7, -.9, 1.5), (sx * .7, -.9, 2.7)], [.04, .04], 4))
    d.merge(O.tube([(-.7, -.9, 2.7), (.7, -.9, 2.7)], [.04, .04], 4)); wheels(t, [(sx * .72, -1.25) for sx in (-1, 1)], .6, .5)
    return [(b, M['yellow']), (d, M['dark']), (s, M['steel']), (t, M['tyre'])]


# ------------------------------------------------------------------ 8 Dec, after v2 replaced the first version: the tractors as photographed, and what stands outdoors
def tractor(M, mat='green', loader=True):
    """A farm tractor as the photographs have them: green (one is blue), yellow seat and wheel centres, a roll bar, most with a front loader."""
    b, d, t, s = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    b.box(-.38, .38, .1, 1.75, .72, 1.32); b.box(-.3, .3, -1.25, .1, .55, .98); b.box(-.42, .42, 1.7, 1.78, .78, 1.26)
    for sx in (-1, 1):
        b.box(sx * .95 - .24, sx * .95 + .24, -1.6, -.2, 1.52, 1.57); b.box(sx * .72 - .02, sx * .72 + .02, -1.6, -.2, 1.1, 1.52)
        s.merge(O.cyl(.4, .03, 14), T((sx * 1.17 - .015, -.9, .75)) @ RY(math.pi / 2)); s.merge(O.cyl(.2, .03, 12), T((sx * .86 - .015, 1.35, .42)) @ RY(math.pi / 2))
        d.merge(O.tube([(sx * .5, -1.3, 1.0), (sx * .5, -1.3, 2.45)], [.035, .035], 5))
    d.merge(O.tube([(-.5, -1.3, 2.45), (.5, -1.3, 2.45)], [.035, .035], 5)); d.merge(O.tube([(0, -.25, 1.0), (0, -.45, 1.5)], [.02, .02], 5)); d.merge(O.cyl(.19, .03, 12), T((0, -.46, 1.5)) @ RX(math.radians(-25)))
    d.merge(O.cyl(.035, .65, 8), T((.25, 1.25, 1.32)))
    s.merge(O.rounded_box(.5, .44, .12, .05, 2), T((0, -.8, .981))); s.box(-.25, .25, -1.06, -.99, 1.1, 1.5)
    wheels(t, [(sx * .95, -.9) for sx in (-1, 1)], .75, .42); wheels(t, [(sx * .72, 1.35) for sx in (-1, 1)], .42, .26)
    if loader:
        for sx in (-1, 1): b.merge(O.tube([(sx * .56, .15, 1.5), (sx * .56, 1.6, 1.35), (sx * .56, 2.45, .5)], [.06, .06, .06], 4)); b.box(sx * .56 - .05, sx * .56 + .05, .1, .22, .9, 1.5)
        d.merge(frustum(-.8, .8, 2.4, 2.95, .06, -.8, .8, 2.4, 2.48, .55))
    return [(b, M[mat]), (d, M['dark']), (t, M['tyre']), (s, M['yellow'])]


def shipping_container(M):
    """A twenty-foot container, dark green, its doors standing open."""
    g, d = K.Geo(), K.Geo(); L, W, H = 6.06, 2.44, 2.59
    g.box(-W / 2, W / 2, -L / 2, L / 2, 0, .16); g.box(-W / 2, W / 2, -L / 2, L / 2, H - .08, H); g.box(-W / 2, W / 2, -L / 2, -L / 2 + .05, .16, H - .08)
    for sx in (-1, 1):
        g.box(sx * W / 2 - (.05 if sx > 0 else 0), sx * W / 2 + (.05 if sx < 0 else 0), -L / 2, L / 2, .16, H - .08)
        for i in range(21): y = -L / 2 + .2 + i * .283; g.box(sx * (W / 2 + .001) - (.0 if sx > 0 else .03), sx * (W / 2 + .001) + (.03 if sx > 0 else 0), y, y + .14, .2, H - .12)
        g.merge(K.Geo().box(0, W / 2 - .02, -.045, 0, .16, H - .08), T((sx * (W / 2 - .01), L / 2, 0)) @ Matrix.Rotation(math.radians(105 if sx < 0 else 75), 4, 'Z'))      # each leaf swung out past square
    d.box(-W / 2 + .051, W / 2 - .051, -L / 2 + .051, L / 2, .161, .17)
    return [(g, M['container']), (d, M['dark'])]


def covered_grill(M):
    """A grill under its black cover: what the photographs show is the cover."""
    g = K.Geo(); g.merge(O.loft([((0, 0, 0), .78, .36), ((0, 0, .7), .76, .34), ((0, 0, .95), .7, .3), ((0, 0, 1.12), .45, .22), ((0, 0, 1.16), .1, .08)], 12))
    return [(g, M['cover'])]


def fuel(M, kind='propane'):
    """A propane cylinder with its collar, or a red gas can."""
    g, d = K.Geo(), K.Geo()
    if kind == 'propane': g.merge(K.lathe(P().to(.12, 0).up(.03).to(.155, .06).up(.26).to(.1, .4).to(0, .41), 14)); d.merge(K.lathe(P(.07, .4).to(.11, .4).up(.1).to(.07, .5), 12)); return [(g, M['white']), (d, M['steel'])]
    g.merge(O.rounded_box(.34, .2, .36, .04, 2)); d.merge(O.tube([(-.06, 0, .36), (.0, 0, .42), (.14, 0, .44)], [.022, .022, .015], 5)); g.box(-.12, .04, -.03, .03, .36, .41)
    return [(g, M['red']), (d, M['dark'])]


def kayak(M, mat='kayak_yellow', deck='red'):
    """A sit-on-top kayak lying on the ground."""
    h, s = K.Geo(), K.Geo(); h.merge(O.loft([((0, 0, -1.6), .03, .03), ((0, 0, -1.1), .26, .13), ((0, 0, 0), .37, .16), ((0, 0, 1.1), .26, .13), ((0, 0, 1.6), .03, .03)], 10), T((0, 0, .16)) @ RX(-math.pi / 2))
    s.merge(O.rounded_box(.42, 1.1, .03, .15, 3), T((0, -.1, .3)))
    return [(h, M[mat]), (s, M[deck])]


def gazebo(M, thatched=True):
    """A thatched gazebo on posts with white lattice to the rail, or a white flat-roofed pavilion on four square columns."""
    r, p, w = K.Geo(), K.Geo(), K.Geo()
    if not thatched:
        for sx in (-1, 1):
            for sy in (-1, 1): w.box(sx * 2.0 - .16, sx * 2.0 + .16, sy * 2.0 - .16, sy * 2.0 + .16, 0, 2.7)
        w.box(-2.45, 2.45, -2.45, 2.45, 2.7, 2.95); w.box(-2.3, 2.3, -2.3, 2.3, 0, .12); return [(w, M['white'])]
    r.merge(K.lathe(P(0, 2.32).to(3.0, 2.25).to(2.9, 2.35).to(.2, 4.1).to(0, 4.15), 8))
    for i in range(8):
        a = (i + .5) * math.tau / 8; x, y = 2.3 * math.cos(a), 2.3 * math.sin(a); p.merge(O.cyl(.07, 2.4, 6), T((x, y, 0)))
        if i not in (1, 2):
            a2 = (i + 1.5) * math.tau / 8; x2, y2 = 2.3 * math.cos(a2), 2.3 * math.sin(a2); n = 7
            for k in range(n + 1): t_ = k / n; w.merge(O.tube([(x + (x2 - x) * t_, y + (y2 - y) * t_, .05), (x + (x2 - x) * min(1, t_ + .14), y + (y2 - y) * min(1, t_ + .14), .9)], [.012, .012], 3)); w.merge(O.tube([(x + (x2 - x) * t_, y + (y2 - y) * t_, .9), (x + (x2 - x) * min(1, t_ + .14), y + (y2 - y) * min(1, t_ + .14), .05)], [.012, .012], 3))
            w.merge(O.tube([(x, y, .92), (x2, y2, .92)], [.03, .03], 4))
    p.merge(K.lathe(P().to(2.6, 0).up(.1).to(0, .1), 8))
    return [(r, M['thatch']), (p, M['timber']), (w, M['white'])]


def market_umbrella(M, mat='dark', trim=None):
    """A large umbrella open on a wooden pole, as over the tables in the photographs: black, white, or black and white in stripes."""
    c, c2, p = K.Geo(), K.Geo(), K.Geo(); n = 8; R_, z0, z1 = 1.55, 2.15, 2.75
    for i in range(n):
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n; g = c2 if (trim and i % 2) else c
        g.add([(0, 0, z1), (R_ * math.cos(a0), R_ * math.sin(a0), z0), (R_ * math.cos(a1), R_ * math.sin(a1), z0), (R_ * math.cos(a0), R_ * math.sin(a0), z0 - .14), (R_ * math.cos(a1), R_ * math.sin(a1), z0 - .14)], [(0, 1, 2), (0, 2, 1), (1, 3, 4, 2), (2, 4, 3, 1)])
        p.merge(O.tube([(0, 0, z1 - .05), (R_ * math.cos(a0), R_ * math.sin(a0), z0)], [.01, .01], 3))
    p.merge(O.cyl(.03, z1 + .1, 8)); p.merge(O.cyl(.3, .08, 14))
    return [(c, M[mat]), (c2, M[trim or mat]), (p, M['timber'])]


def flagpole(M, folded=False):
    """A flag on its pole, hanging; or the one the photographs show folded, on a plastic bin."""
    p, f = K.Geo(), K.Geo()
    if folded:
        p.merge(O.rounded_box(.6, .42, .34, .04, 2)); f.add([(-.2, -.12, .341), (.2, -.12, .341), (0, .16, .341), (-.2, -.12, .4), (.2, -.12, .4), (0, .16, .4)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
        return [(p, M['white']), (f, M['flag_navy'])]
    p.merge(K.lathe(P().to(.06, 0).to(.035, 8.0).to(0, 8.0), 8)); p.merge(O.cyl(.07, .07, 8), T((0, 0, 8.0))); p.merge(O.cyl(.28, .1, 12))
    f.merge(O.loft([((.09, 0, 5.9), .03, .02), ((.14, 0, 6.6), .09, .04), ((.2, 0, 7.3), .14, .05), ((.16, 0, 7.9), .12, .03)], 6))
    return [(p, M['silver']), (f, M['cloth'])]


def patio_set(M):
    """A glass-topped table and four chairs."""
    g, t = K.Geo(), K.Geo(); t.merge(O.cyl(.6, .012, 20), T((0, 0, .72))); g.merge(O.cyl(.03, .72, 8)); g.merge(O.cyl(.3, .03, 12))
    for i in range(4):
        Mx = Matrix.Rotation(i * math.pi / 2, 4, 'Z') @ T((0, -.95, 0)); ch = K.Geo(); ch.box(-.24, .24, -.22, .22, .42, .45); ch.box(-.24, .24, -.24, -.2, .45, .9)
        for sx in (-1, 1):
            for sy in (-1, 1): ch.box(sx * .22 - .015, sx * .22 + .015, sy * .2 - .015, sy * .2 + .015, 0, .42)
        g.merge(ch, Mx)
    return [(g, M['white']), (t, M['glass'])]
