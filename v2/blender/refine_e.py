"""The seven kinds the audit's second refiner did not reach, built from the audits' notes (10 Dec 2026): sinks, gym
machines and the spin bike, ironing boards and steamers, lockers, carts, and the hard drives and binders of the exhibits.

stock, found and objects import these by name at their ends, so install keeps calling ST.sink, F.exercise_bike and the
rest as before. Everything in metres, z up, front towards -y, base on z = 0.
"""
import math

from mathutils import Matrix, Vector

import kit as K
import objects as O
import soft as SF
import soft_c as SC
import soft_d as SD

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def mat(name):
    """This module's own materials, made once (K.material caches by name)."""
    S = dict(
        granite_black=lambda: K.material('e_granite_black', (.2, .2, .21), .22, tex='granite_tile', tex_scale=.7, tint=(.3, .3, .32), bump=.2),
        powder_silver=lambda: K.material('e_powder_silver', (.66, .67, .69), .38, .7),
        vinyl_black=lambda: K.material('e_vinyl_black', (.03, .03, .035), .35),
        shroud_grey=lambda: K.material('e_shroud_grey', (.36, .37, .39), .4),
        lcd=lambda: K.material('e_lcd', (.08, .12, .12), .15, spec=.8),
        swirl_lilac=lambda: K.material('e_swirl_lilac', tex='pat_swirl_lilac', tex_scale=.32, rough=.85),
        mesh_red=lambda: K.material('e_mesh_red', tex='pat_mesh_red', tex_scale=.12, rough=.45, metal=.3),
        locker_grey=lambda: K.material('e_locker_grey', (.42, .44, .46), .45, .35),
        locker_white=lambda: K.material('e_locker_white', (.86, .87, .86), .35, .2),
        locker_red=lambda: K.material('e_locker_red', (.58, .06, .05), .4, .3),
        locker_cream=lambda: K.material('e_locker_cream', (.8, .76, .64), .4, .2),
        clam=lambda: K.material('e_clamshell', (.92, .94, .95), .08, alpha=.28, spec=.9),
        antistatic=lambda: K.material('e_antistatic', (.62, .6, .62), .25, .4, alpha=.55, spec=.8),
        pcb=lambda: K.material('e_pcb_green', (.04, .28, .12), .5),
        drive_label=lambda: K.material('e_drive_label', (.8, .81, .82), .35, .6),
        cart_grey=lambda: K.material('e_cart_grey', (.55, .56, .57), .4),
        drawer_grey=lambda: K.material('e_drawer_grey', (.72, .73, .74), .3, alpha=.85),
        iron_blue=lambda: K.material('e_iron_blue', (.12, .35, .7), .3, alpha=.8),
    )
    return S[name]()


def _oval(path, a, b, n=10):
    """A tube of oval section along a path: a 0.08 x 0.05 steel tube is _oval(path, .04, .025)."""
    d = Vector(path[-1]) - Vector(path[0]); up = (0, 1, 0) if abs(d.z) > .9 * d.length else (0, 0, 1)      # a plumb tube needs another 'up'
    return SC.spine_skin(path, [(a, b)] * len(path), e=2.4, n=n, up=up)


def _mixer(z, y=.17):
    t = K.Geo(); t.merge(K.lathe(P().to(.028, 0).to(.026, .02).to(.018, .03).up(.1).to(0, .13), 20), T((0, y, z)))
    t.merge(O.tube([(0, y, z + .12), (0, y - .02, z + .2), (0, y - .09, z + .21), (0, y - .14, z + .17)], [.011] * 4, 12))
    t.merge(O.tube([(0, y + .01, z + .07), (.06, y + .03, z + .09)], [.007, .006], 10)); return t


# ------------------------------------------------------------------ the sinks of the Kitchen and Bath Stock
@O.variable(4)
def sink(M, kind='steel'):
    """A stainless sink out of its counter: two bowls or one, its rolled rim, the drains, the tap deck with its mixer;
    a white basin on a pedestal, its back deck moulded into the bowl's outline; or a vanity: a white lacquer cabinet
    with a white top, a dark wood one with a black granite top (EFTA00000201, 46), or a console washstand, a marble
    slab on four chrome legs with towel bars and a basin set on it (EFTA00000328 and the black marble bath)."""
    g, d, c, k = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'steel':
        two = K.pick(True, False, True, True); W, D = .8, .5
        bowls = ((-.36, -.02), (.02, .36)) if two else ((-.34, .34),); y0, y1 = -.02 - .215, -.02 + .215; xs = [-W / 2] + [x for b_ in bowls for x in (b_[0] - .006, b_[1] + .006)] + [W / 2]
        g.box(-W / 2, W / 2, -D / 2, y0, .19, .202); g.box(-W / 2, W / 2, y1, D / 2, .19, .202)
        for i in range(0, len(xs), 2): g.box(xs[i], xs[i + 1], y0, y1, .19, .202)
        for x0, x1 in bowls:
            cx, bw = (x0 + x1) / 2, x1 - x0
            g.merge(SF.rloft([(bw - .02, .4, .04, .0), (bw, .42, .05, .18), (bw + .012, .43, .055, .19), (bw - .002, .418, .05, .186), (bw - .022, .398, .04, .004)]), T((cx, -.02, 0)))
            d.merge(SF.ring(SF.rrect(.07, .07, .035, .005, 4), .006, 6), T((cx, -.02, 0))); d.merge(O.cyl(.03, .002, 20), T((cx, -.02, .003)))
        g.merge(_mixer(.202, .2)); return [(g, M['stainless']), (d, M['phone_dark'])]
    if kind == 'pedestal':
        g.merge(K.lathe(P().to(.13, 0).to(.1, .08).to(.085, .6).to(.11, .7).to(0, .7), 24), T((0, .08, 0)))
        g.merge(O.loft([((0, 0, .68), .12, .1), ((0, 0, .74), .27, .2), ((0, 0, .84), .29, .22), ((0, 0, .85), .28, .21), ((0, 0, .85), .24, .17), ((0, 0, .77), .1, .08)], 24))
        # the deck: the back of the bowl's own outline, raised, cut off in front by a chord behind the basin
        rx, ry, yc = .285, .215, .172; t0 = math.asin(yc / ry); ts = [t0 + (math.pi - 2 * t0) * i / 14 for i in range(15)]
        out = [(rx * math.cos(t), ry * math.sin(t)) for t in ts]
        g.merge(SC.skin([[(x, y, z) for x, y in out] for z in (.8, .868)] + [[(x * .97, yc + (y - yc) * .9, .874) for x, y in out]]))
        d.merge(_mixer(.874, .19)); return [(g, M['ceramic']), (d, M['chrome'])]
    fin = K.pick('white', 'dark', 'white', 'console')
    if fin == 'console':
        for sx in (-1, 1):
            for sy in (-1, 1): k.merge(O.tube([(sx * .35, sy * .2, 0), (sx * .35, sy * .2, .8)], [.014, .014], 12)); k.merge(O.cyl(.018, .015, 12), T((sx * .35, sy * .2, 0)))
            k.merge(O.tube([(sx * .35, -.15, .74), (sx * .405, -.15, .72), (sx * .405, .15, .72), (sx * .35, .15, .74)], [.008] * 4, 10))      # a towel bar at each end
            k.merge(O.tube([(sx * .35, -.2, .16), (sx * .35, .2, .16)], [.01, .01], 10))
        for sy in (-1, 1): k.merge(O.tube([(-.35, sy * .2, .16), (.35, sy * .2, .16)], [.01, .01], 10)); k.merge(O.tube([(-.35, sy * .2, .78), (.35, sy * .2, .78)], [.01, .01], 10))
        c.merge(O.rounded_box(.79, .5, .035, .006, 2), T((0, 0, .8)))
        g.merge(O.loft([((0, -.03, .835), .2, .15), ((0, -.03, .87), .215, .16), ((0, -.03, .955), .22, .165), ((0, -.03, .96), .21, .155), ((0, -.03, .955), .19, .135), ((0, -.03, .86), .08, .06)], 24))   # a vessel basin set on the slab
        d.merge(_mixer(.835, .19)); return [(k, M['chrome']), (c, SD.mat('marble')), (g, M['ceramic']), (d, M['chrome'])]
    c.box(-.37, .37, -.22, .24, .08, .8); c.box(-.35, .35, -.2, .22, 0, .08)
    for sx in (-1, 1): c.merge(SF.drawer_front(.36, .7, .018, shaker=fin == 'dark' or K.chance(.5)), T((sx * .18, -.22, .09))); k.merge(SF.bar_pull(.1, .005, .02), T((sx * .04, -.24, .72)) @ RY(math.pi / 2))
    top = K.Geo(); top.merge(O.rounded_box(.8, .52, .04, .015, 2), T((0, 0, .8)))
    g.merge(O.loft([((0, -.02, .84), .2, .14), ((0, -.02, .86), .21, .15), ((0, -.02, .861), .17, .11), ((0, -.02, .845), .08, .06)], 24)); d.merge(_mixer(.84, .2))
    if fin == 'dark': return [(c, SD.mat('walnut')), (top, mat('granite_black')), (g, M['ceramic']), (d, M['chrome']), (k, M['chrome'])]
    return [(c, M['lacquer_white']), (top, M['ceramic']), (g, M['ceramic']), (d, M['chrome']), (k, M['chrome'])]


# ------------------------------------------------------------------ the Workout Room and the spin bikes
def _crank(fr, met, cy, cz, L=.17, a=.5, cage=False):
    """Cranks on an axle across x at (cy, cz), opposite each other, with pedals (caged on a spin bike)."""
    met.merge(O.cyl(.028, .2, 16), T((-.1, cy, cz)) @ RY(math.pi / 2))
    for side, ph in ((-1, 0.0), (1, math.pi)):
        x = side * .1; q = a + ph; py, pz = cy + L * math.cos(q), cz + L * math.sin(q)
        met.merge(O.tube([(x, cy, cz), (x, py, pz)], [.013, .011], 8)); met.merge(O.cyl(.007, .05, 8), T((x, py, pz)) @ RY(side * math.pi / 2))
        fr.merge(O.rounded_box(.1, .07, .024, .006, 2), T((x + side * .075, py, pz - .012)))
        if cage: fr.merge(O.tube([(x + side * .035, py - .03, pz + .012), (x + side * .075, py - .045, pz + .05), (x + side * .115, py - .03, pz + .012)], [.005] * 3, 6))


@O.variable(3)
def exercise_bike(M, kind='upright'):
    """A black upright exercise bike: a stabiliser foot at each end, a low step-through beam, the flywheel in its round
    shroud, cranks and pedals at its hub, the seat post and a broad saddle, the mast up to the bars and an angled
    console (EFTA00000258). Or a spin bike, black with brown accents (EFTA00001133): an exposed weighted flywheel in a
    fork at the front, a chain guard back to the cranks, caged pedals, horn bars, a narrow brown saddle."""
    f, s, m, w = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    for y in (-.48, .45): f.merge(_oval([(-.26, y, .04), (.26, y, .04)], .035, .03)); w.merge(O.cyl(.025, .02, 12), T((-.27, y, 0))); w.merge(O.cyl(.025, .02, 12), T((.27, y, 0)))
    if kind == 'spin':
        f.merge(_oval([(0, .45, .05), (0, .3, .38), (0, .24, .86)], .035, .028)); f.merge(_oval([(0, -.48, .05), (0, -.33, .5), (0, -.24, .98)], .04, .032))
        f.merge(_oval([(0, -.37, .66), (0, .28, .5)], .035, .028))
        fly = K.lathe(P().to(0, -.022).to(.2, -.022).to(.225, -.012).to(.225, .012).to(.2, .022).to(0, .022), 32); m.merge(fly, T((0, -.47, .31)) @ RY(math.pi / 2))
        for sx in (-1, 1): f.merge(O.tube([(sx * .04, -.36, .62), (sx * .04, -.47, .31)], [.016, .014], 10))
        f.merge(O.rounded_box(.025, .52, .12, .03, 2), T((.065, -.21, .26)) @ RX(math.radians(-6)))     # the chain guard
        _crank(f, m, .02, .33, .17, .5, True)
        s.merge(SC.spine_skin([(0, .34, .93), (0, .22, .94), (0, .12, .925)], [(.085, .03), (.065, .03), (.022, .022)], e=2.2, n=12))
        m.merge(O.tube([(0, .24, .84), (0, .23, .91)], [.016, .016], 10))
        for sx in (-1, 1): f.merge(O.tube([(sx * .2, -.28, 1.0), (sx * .22, -.4, 1.02), (sx * .14, -.5, 1.06), (sx * .1, -.6, 1.15)], [.014] * 4, 10))
        f.merge(O.tube([(-.2, -.28, 1.0), (0, -.24, .99), (.2, -.28, 1.0)], [.014] * 3, 10)); s.merge(SF.knob(.03, .03), T((0, -.32, .78)) @ RX(math.radians(-60)))   # the resistance knob, brown
        return [(f, M['phone_dark']), (s, M['pad_brown']), (m, SD.mat('chrome')), (w, M['phone_dark'])]
    f.merge(_oval([(0, .45, .05), (0, .12, .3), (0, -.24, .36)], .04, .03))
    shroud = K.lathe(P().to(0, -.055).to(.22, -.055).to(.245, -.03).to(.245, .03).to(.22, .055).to(0, .055), 32); f.merge(shroud, T((0, -.22, .33)) @ RY(math.pi / 2))
    _crank(f, m, .02, .3)
    f.merge(_oval([(0, .1, .3), (0, .2, .82)], .03, .026)); m.merge(O.tube([(0, .2, .8), (0, .22, .9)], [.02, .02], 10))
    s.merge(SF.cushion(.26, .26, .07, r=.035, crown=.15, n_in=3, n_arc=2), T((0, .23, .9)))
    f.merge(_oval([(0, -.3, .5), (0, -.36, 1.0), (0, -.4, 1.12)], .035, .03))
    f.merge(O.tube([(-.23, -.32, 1.16), (-.2, -.42, 1.13), (.2, -.42, 1.13), (.23, -.32, 1.16)], [.015] * 4, 10))
    con = O.rounded_box(.22, .05, .15, .015, 2); f.merge(con, T((0, -.44, 1.17)) @ RX(math.radians(28))); w.box(-.08, .08, -.475, -.47, 1.2, 1.28)
    return [(f, M['phone_dark']), (s, M['pad_brown'] if K.pick('brown', 'black', 'brown') == 'brown' else mat('vinyl_black')), (m, SD.mat('chrome')), (w, mat('lcd'))]


def multi_gym(M):
    """The white multi-station power tower with brown pads (EFTA00000621, 1134, 1392): heavy square tube, a pull-up bar
    above, dip handles, a back pad."""
    f, p = K.Geo(), K.Geo(); sq = lambda path: _oval(path, .035, .035)
    for sx in (-1, 1):
        f.merge(sq([(sx * .28, .5, 0), (sx * .28, .5, 2.15)])); f.merge(sq([(sx * .28, .5, .035), (sx * .5, -.6, .035)])); f.merge(_oval([(sx * .28, .5, 2.12), (sx * .28, .05, 2.2), (sx * .52, -.05, 2.2)], .022, .022))
        f.merge(sq([(sx * .28, .5, 1.25), (sx * .3, -.15, 1.25)])); p.merge(O.rounded_box(.09, .26, .05, .02, 2), T((sx * .3, .1, 1.28))); p.merge(O.cyl(.022, .14, 10), T((sx * .3, -.29, 1.25)) @ RX(math.pi / 2))
    f.merge(sq([(-.52, .5, .035), (.52, .5, .035)])); f.merge(sq([(-.28, .5, 2.12), (.28, .5, 2.12)])); f.merge(sq([(-.28, .5, 1.25), (.28, .5, 1.25)]))
    p.merge(O.rounded_box(.3, .07, .46, .03, 3), T((0, .43, 1.36)))
    return [(f, M['frame_white']), (p, M['pad_brown'])]


@O.variable(2)
def weight_machine(M):
    """A silver and grey weight machine with black pads (EFTA00002241, 2244): 0.08 x 0.05 oval tube, a curved press arm
    swung out from the top of the frame, the plate stack behind grey shrouds, a padded seat and back."""
    f, w, p, sh, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(); ov = lambda path: _oval(path, .04, .025)
    for sx in (-1, 1):
        f.merge(ov([(sx * .26, .58, 0), (sx * .26, .58, 2.0)])); f.merge(ov([(sx * .42, .7, .03), (sx * .42, -.62, .03)]))
        sh.box(sx * .22 - .01, sx * .22 + .01, .44, .72, .1, 1.62)
        k.merge(O.tube([(sx * .35, -.4, 1.55), (sx * .44, -.42, 1.55)], [.02, .02], 10))
    f.merge(ov([(-.42, .7, .03), (.42, .7, .03)])); f.merge(ov([(-.42, -.62, .03), (.42, -.62, .03)])); f.merge(ov([(-.26, .58, 2.0), (.26, .58, 2.0)]))
    arm = [(0, .58, 2.0), (0, .3, 2.08), (0, -.05, 2.0), (0, -.3, 1.75), (0, -.4, 1.58)]; f.merge(_oval(arm, .045, .03))
    f.merge(ov([(-.35, -.4, 1.56), (.35, -.4, 1.56)]))
    sh.box(-.23, .23, .44, .72, 1.62, 1.66); sh.box(-.23, .23, .705, .72, .1, 1.62)
    for i in range(12): w.box(-.16, .16, .5, .66, .12 + i * .06, .17 + i * .06)
    for sx in (-1, 1): k.merge(O.cyl(.012, 1.5, 8), T((sx * .1, .58, .1)))
    k.merge(O.cyl(.004, .5, 6), T((0, .58, 1.5)))
    f.merge(ov([(0, -.25, .03), (0, -.25, .44)])); f.merge(ov([(0, .1, .03), (0, .16, 1.15)]))
    p.merge(SF.cushion(.38, .36, .08, r=.035, n_in=3, n_arc=2), T((0, -.25, .44))); p.merge(SF.cushion(.34, .62, .08, r=.035, n_in=3, n_arc=2), T((0, .12, .86)) @ RX(math.radians(96)))
    gm = mat('powder_silver') if K.pick('silver', 'grey') == 'silver' else mat('shroud_grey')
    return [(f, gm), (w, M['phone_dark']), (p, mat('vinyl_black')), (sh, mat('shroud_grey')), (k, SD.mat('chrome'))]


def elliptical(M):
    """An elliptical trainer (EFTA00000257, 625): the flywheel housing in front, the column up to a console, two long
    handle arms swinging from it down to the foot links, foot plates, a long base rail to the rollers at the back."""
    f, h, r, w = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    h.merge(SF.cushion(.32, .42, .52, r=.12, n_in=3, n_arc=3), T((0, -.62, .04))); f.merge(O.rounded_box(.12, 1.5, .08, .03, 2), T((0, .15, 0)))
    f.merge(O.rounded_box(.56, .1, .06, .02, 2), T((0, .86, 0))); f.merge(O.rounded_box(.5, .1, .06, .02, 2), T((0, -.7, 0)))
    f.merge(_oval([(0, -.66, .5), (0, -.62, 1.0), (0, -.56, 1.32)], .04, .03))
    h.merge(O.rounded_box(.34, .08, .2, .03, 2), T((0, -.56, 1.3)) @ RX(math.radians(25))); w.box(-.1, .1, -.61, -.6, 1.36, 1.43)
    for sx, ph in ((-1, 0.0), (1, .35)):
        x = sx * .17; fy = .15 + ph * .4; fz = .28 - ph * .12
        f.merge(_oval([(x, -.62, .55), (x, fy - .2, fz + .02), (x, .8, .1)], .025, .03))
        f.merge(_oval([(x * .4, -.58, 1.05), (x, -.5, .85), (x, fy - .35, .45)], .02, .02))
        f.merge(O.tube([(x * .4, -.58, 1.05), (x * 1.1, -.5, 1.5), (x * 1.25, -.42, 1.75)], [.02, .018, .016], 10)); r.merge(O.cyl(.022, .14, 10), T((x * 1.25, -.42, 1.62)))
        r.merge(O.rounded_box(.15, .34, .035, .015, 2), T((x, fy, fz + .02)))
    for sx in (-1, 1): w.merge(O.cyl(.04, .03, 14), T((sx * .06, .8, .06)) @ RY(math.pi / 2))
    return [(f, M['phone_dark']), (h, mat('shroud_grey')), (r, SD.mat('rubber')), (w, mat('lcd'))]


GYM = ('multi_gym', 'exercise_bike', 'weight_machine', 'elliptical')


# ------------------------------------------------------------------ Pressing: ironing boards and steamers
def _board_outline(L=1.34, W=.38, straight=.86, n=10):
    """An ironing board's outline as (x across, u along): a square back end with rounded corners, straight sides, then
    an elliptic taper to a rounded point at the nose."""
    hw, r = W / 2, .035; pts = [(hw - r + r * math.cos(-math.pi / 2 + a * math.pi / 2 / 3), r + r * math.sin(-math.pi / 2 + a * math.pi / 2 / 3)) for a in range(4)]
    for i in range(n + 1): t = i / n; u = straight + (L - straight) * t; pts.append((hw * math.sqrt(max(0.0, 1 - t ** 1.8)) * (1 - .06 * t), u))
    pts[-1] = (0.0, L)
    right = pts; left = [(-x, u) for x, u in reversed(right[:-1])]
    return right + left


def _iron(M):
    """A steam iron standing on its heel: a pointed white body over a chrome soleplate, a clear blue water tank, a
    handle loop."""
    body, sole, tank = K.Geo(), K.Geo(), K.Geo()
    out = lambda s: [(.055 * s * math.cos(a) * (1 - .6 * max(0.0, math.sin(a)) ** 2), .135 * s * math.sin(a), 0) for a in [i * math.tau / 16 for i in range(16)]]     # pointed at +y, a full heel at -y
    ring = lambda s, z, y0=0.0: [(x, y + y0, z) for x, y, _ in out(s)]
    sole.merge(SC.skin([ring(1, 0), ring(1, .008)])); body.merge(SC.skin([ring(1, .008), ring(.95, .03), ring(.7, .06, -.01), ring(.4, .07, -.02)]))
    tank.merge(SC.skin([ring(.75, .03, .015), ring(.6, .065, -.005)]))
    body.merge(O.tube([(0, -.06, .06), (0, -.05, .12), (0, .05, .13), (0, .1, .07)], [.012] * 4, 10))
    return [(body, SD.mat('plastic_white')), (sole, SD.mat('chrome')), (tank, mat('iron_blue'))]


@O.variable(3)
def ironing_board(M, mat_='iron_purple'):
    """An ironing board folded and leaning against a wall, nose down, its back on y = 0: a padded cover over a steel
    deck in the board's real outline, square at the iron-rest end and tapering to a rounded point; the folded legs
    and the wire iron rest behind. The purple covers carry a white swirled print (EFTA00002027, 1724); some boards have
    their iron standing on its heel at the foot (EFTA00002132, 2141)."""
    b, l, dk = K.Geo(), K.Geo(), K.Geo(); out = _board_outline(); L = 1.34
    pos = lambda x, u, y: (x, y, L + .03 - u)                         # nose at the floor, the wide end up
    inset = [(x * .96, .02 + (u - .02) * .975) for x, u in out]
    b.merge(SC.skin([[pos(x, u, .0) for x, u in out], [pos(x, u, -.018) for x, u in out], [pos(x, u, -.028) for x, u in inset]]))
    dk.merge(SC.skin([[pos(x * .97, .01 + u * .985, .006) for x, u in out], [pos(x * .97, .01 + u * .985, 0) for x, u in out]]))
    for sx in (-1, 1):
        l.merge(O.tube([pos(sx * .13, .2, .02), pos(sx * .11, 1.18, .02)], [.011, .011], 8)); l.merge(O.tube([pos(sx * .1, .35, .045), pos(sx * .13, 1.25, .045)], [.011, .011], 8))
    l.merge(O.tube([pos(-.1, .0, .01), pos(-.12, -.12, .01), pos(.12, -.12, .01), pos(.1, .0, .01)], [.004] * 4, 6))     # the iron rest, off the wide end
    tilt = T((0, -.25, 0)) @ RX(math.radians(-8)); parts = []
    for g, m in ((b, mat('swirl_lilac') if mat_ == 'iron_purple' else M[mat_]), (dk, M['steel']), (l, M['chrome'])):
        g2 = K.Geo(); g2.merge(g, tilt); parts.append((g2, m))
    if K.pick(False, True, False):
        for g, m in _iron(M): g2 = K.Geo(); g2.merge(g, T((.3, -.2, .135)) @ RZ(.3) @ RX(math.pi / 2)); parts.append((g2, m))
    return parts


@O.variable(2)
def steamer(M):
    """A silver garment steamer (EFTA00000731, 1293): the tank on casters with its clear water reservoir, the
    telescopic pole, the black hose up to the head, a hanger bar across the top of the pole."""
    g, d, k = K.Geo(), K.Geo(), K.Geo()
    g.merge(SF.cushion(.3, .34, .22, r=.06, crown=.05, n_in=2, n_arc=3), T((0, 0, .03))); d.merge(SF.cushion(.16, .14, .16, r=.04, n_in=2, n_arc=2), T((0, -.11, .2)))
    k.merge(O.cyl(.012, 1.45, 10), T((0, .1, .25))); k.merge(O.cyl(.016, .3, 10), T((0, .1, .25)))
    for sx in (-1, 1):
        for sy in (-1, 1): k.merge(O.cyl(.025, .02, 14), T((sx * .11, sy * .12, .025)) @ RY(math.pi / 2))
    k.merge(O.tube([(0, -.02, .3), (.12, -.15, .6), (.1, -.08, 1.2), (.03, .06, 1.58), (0, .09, 1.66)], [.013] * 5, 10))
    g.merge(O.rounded_box(.17, .06, .1, .02, 3), T((0, .1, 1.62))); k.merge(SF.knob(.016, .02), T((.1, -.17, .2)))
    h = K.Geo(); h.merge(O.tube([(-.22, .1, 1.66), (-.1, .1, 1.73), (0, .1, 1.75), (.1, .1, 1.73), (.22, .1, 1.66)], [.008] * 5, 8)); h.merge(O.cyl(.01, .05, 8), T((0, .1, 1.7)))
    return [(g, SD.mat('silver')), (d, M['plastic_clear']), (k, M['phone_dark']), (h, SD.mat('silver'))]


# ------------------------------------------------------------------ the lift lobby: lockers and carts
@O.variable(2)
def locker(M, kind='grey'):
    """One locker of a bank (they stand side by side at 0.385, so a run reads as one unit): grey steel with a full
    door and louvres (EFTA00003133); cool white with two doors and silver lift handles (EFTA00000415, 414, 726); red,
    three tiers of doors of expanded diamond mesh, two such columns making the six-compartment unit (EFTA00001690,
    1691); cream, two tiers with keyholes (EFTA00001209)."""
    g, d, h, mesh = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    body = {'grey': 'locker_grey', 'white': 'locker_white', 'red': 'locker_red', 'cream': 'locker_cream'}[kind]
    g.box(-.192, .192, -.2, .225, .1, 1.8); g.box(-.192, .192, -.21, .225, 0, .1); g.box(-.192, .192, -.215, .225, 1.8, 1.83)
    tiers = {'grey': 1, 'white': 2, 'red': 3, 'cream': 2}[kind]; H = 1.68; z0 = .11; th = H / tiers
    for t in range(tiers):
        zb = z0 + t * th; d.merge(SF.drawer_front(.36, th - .012, .008), T((0, -.2, zb)))
        if kind == 'red': mesh.box(-.15, .15, -.21, -.206, zb + .04, zb + th - .05)
        elif kind == 'grey':
            for top in (zb + th - .32, zb + .12):
                for i in range(5): d.box(-.1, .1, -.216, -.208, top + i * .04, top + .012 + i * .04)
        hz = zb + th - (.35 if tiers == 1 else .16)
        if kind == 'cream': h.merge(O.cyl(.009, .006, 12), T((.13, -.214, hz)) @ RX(math.pi / 2)); h.box(.126, .134, -.216, -.214, hz - .012, hz - .004)
        else: h.box(.11, .15, -.23, -.208, hz - .06, hz + .06); h.box(.115, .145, -.235, -.23, hz - .05, hz + .05)
        h.box(-.06, .06, -.211, -.208, zb + th - .07, zb + th - .045)                      # the number plate
    if K.chance(.4) and kind != 'red':
        for i in range(4): g.box(-.17 + i * .11, -.11 + i * .11, -.236, -.2, .02, .06)       # a kick plate's slots
    return [(g, mat(body)), (d, mat(body)), (h, M['chrome']), (mesh, mat('mesh_red'))]


def _bag_ring(w, d, z, sag, n=5):
    """A laundry bag's ring: a rounded rectangle whose sides sag in between the frame's posts."""
    pts = []
    for (ax, ay), (bx, by) in zip(((w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2)), ((w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2))):
        nx, ny = -(by - ay), bx - ax; ln = math.hypot(nx, ny); nx, ny = nx / ln, ny / ln
        for i in range(n): t = i / n; s = sag * math.sin(math.pi * t); pts.append((ax + (bx - ax) * t + nx * s, ay + (by - ay) * t + ny * s, z))
    return pts


@O.variable(3)
def cart(M, kind='utility'):
    """A two-shelf utility cart, stainless or black plastic with a yellow handle (EFTA00002406); a laundry cart, its
    white canvas bag sagging between the posts and folded over the top rails (EFTA00001288); a red hand truck; a
    wooden dolly; a grey rolling cart of drawers (EFTA00000332, 1181, 1382); or a brass bar cart with two glass shelves
    and two large wheels (EFTA00000945). On swivel casters."""
    g, d, w = K.Geo(), K.Geo(), K.Geo()
    def casters(pts, r=.035):
        for x, y in pts: cg, ck = SF.caster(r); w.merge(ck, T((x, y, 0))); g.merge(cg, T((x, y, 0)))
    if kind == 'dolly':
        for i in range(4): g.box(-.38, .38, -.23 + i * .123, -.23 + i * .123 + .1, .11, .13)
        g.box(-.38, .38, -.23, -.15, .13, .15); g.box(-.38, .38, .15, .23, .13, .15); casters([(sx * .3, sy * .17) for sx in (-1, 1) for sy in (-1, 1)], .03); return [(g, M['pine']), (w, M['phone_dark'])]
    if kind == 'hand_truck':
        for sx in (-1, 1): g.merge(O.tube([(sx * .17, .02, .1), (sx * .17, .1, 1.2)], [.014, .014], 10))
        g.merge(O.tube([(-.17, .1, 1.2), (-.12, .13, 1.3), (.12, .13, 1.3), (.17, .1, 1.2)], [.014] * 4, 10)); g.box(-.2, .2, -.22, .02, .0, .012)
        for z in (.4, .8): g.merge(O.tube([(-.17, .06, z), (.17, .06, z)], [.01, .01], 10))
        for sx in (-1, 1):
            w.merge(K.lathe(P().to(.05, -.03).to(.1, -.025).to(.105, 0).to(.1, .025).to(.05, .03).to(0, .03), 24), T((sx * .23, .06, .1)) @ RY(math.pi / 2)); g.merge(O.cyl(.035, .012, 16), T((sx * .23 - sx * .006, .06, .1)) @ RY(math.pi / 2))
        g.merge(O.tube([(-.25, .06, .1), (.25, .06, .1)], [.008, .008], 8))
        return [(g, M['red']), (w, M['phone_dark'])]
    if kind == 'laundry':
        for sx in (-1, 1):
            for sy in (-1, 1): g.merge(O.tube([(sx * .3, sy * .2, .09), (sx * .34, sy * .24, .85)], [.01, .01], 8))
        for sy in (-1, 1): g.merge(O.tube([(-.34, sy * .24, .85), (.34, sy * .24, .85)], [.012, .012], 8))
        for sx in (-1, 1): g.merge(O.tube([(sx * .34, -.24, .85), (sx * .34, .24, .85)], [.012, .012], 8))
        sag = K.between(.035, .055)
        rings = [_bag_ring(.48, .3, .16, sag * .5), _bag_ring(.6, .4, .45, sag), _bag_ring(.66, .46, .8, sag * .6), _bag_ring(.7, .5, .86, .0),
                 _bag_ring(.72, .52, .87, .0), _bag_ring(.73, .53, .8, -.006), _bag_ring(.71, .51, .79, -.004), _bag_ring(.66, .46, .845, .0), _bag_ring(.62, .42, .78, sag * .6), _bag_ring(.44, .26, .18, sag * .5)]
        d.merge(SC.skin(rings, True, True)); casters([(sx * .3, sy * .2) for sx in (-1, 1) for sy in (-1, 1)])
        return [(g, M['chrome']), (d, M['cloth_white']), (w, M['phone_dark'])]
    if kind == 'drawers':
        nd = K.pick(5, 3, 6); H = .82; body = K.Geo(); body.merge(O.rounded_box(.38, .5, H - .1, .015, 2), T((0, 0, .09))); body.merge(O.rounded_box(.4, .52, .03, .012, 2), T((0, 0, H - .01)))
        dh = (H - .14) / nd
        for i in range(nd):
            z = .1 + i * dh; d.merge(O.rounded_box(.35, .02, dh - .012, .006, 2), T((0, -.255, z + .004))); g.box(-.06, .06, -.268, -.262, z + dh - .045, z + dh - .03)
        casters([(sx * .15, sy * .2) for sx in (-1, 1) for sy in (-1, 1)], .03)
        return [(body, mat('cart_grey')), (d, mat('drawer_grey')), (g, M['phone_dark']), (w, M['phone_dark'])]
    if kind == 'bar':
        br = K.Geo(); gl = K.Geo()
        for sx in (-1, 1):
            for sy in (-1, 1): br.merge(O.tube([(sx * .36, sy * .2, .06), (sx * .36, sy * .2, .84)], [.012, .012], 12))
        for z in (.24, .72):
            br.merge(SF.ring(SF.rrect(.74, .42, .02, z, 3), .008, 8)); gl.merge(O.rounded_box(.72, .4, .008, .018, 2), T((0, 0, z - .004)))
        br.merge(O.tube([(-.36, -.2, .84), (-.46, -.2, .92), (-.46, .2, .92), (-.36, .2, .84)], [.012] * 4, 12))
        for sy in (-1, 1):
            w.merge(K.lathe(P().to(.03, -.012).to(.13, -.012).to(.135, 0).to(.13, .012).to(.03, .012).to(0, .012), 28), T((.36, sy * .23, .135)) @ RX(math.pi / 2))
            br.merge(K.lathe(P().to(.022, 0).to(.018, .03).to(0, .03), 14), T((-.36, sy * .2, .03)))
        br.merge(O.tube([(.36, -.25, .135), (.36, .25, .135)], [.008, .008], 8))
        return [(br, M['brass']), (gl, SD.mat('glass')), (w, M['phone_dark'])]
    blk = K.pick('steel', 'black', 'steel') == 'black'
    for z in (.16, .78):
        g.merge(SF.rloft([(.8, .45, .03, z), (.8, .45, .03, z + (.07 if blk else .05)), (.77, .42, .025, z + (.07 if blk else .05)), (.77, .42, .025, z + .015)]))
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(O.tube([(sx * .38, sy * .205, .09), (sx * .38, sy * .205, .9)], [.015 if blk else .012] * 2, 10))
    g.merge(O.tube([(.38, -.205, .9), (.46, -.205, .95), (.46, .205, .95), (.38, .205, .9)], [.012] * 4, 10)); d.merge(O.tube([(.46, -.12, .95), (.46, .12, .95)], [.018, .018], 12)); casters([(sx * .36, sy * .19) for sx in (-1, 1) for sy in (-1, 1)])
    if blk: return [(g, SD.mat('plastic_black')), (w, M['phone_dark']), (d, SD.mat('plastic_yellow'))]
    return [(g, M['stainless']), (w, M['phone_dark']), (d, M['phone_dark'])]


# ------------------------------------------------------------------ the Diplomatic Reception Room's exhibits
@O.variable(3)
def hard_drive(M):
    """A 3.5-inch hard drive as the photographs show them, sealed as evidence (EFTA00008462, 8464, 8470, 8476): the
    drive, 0.102 x 0.147 x 0.026, its aluminium lid with a silver label, the green board underneath, inside a clear
    moulded clamshell with a rim, or in a translucent grey anti-static bag."""
    g, l, b, s = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    g.box(-.051, .051, -.0735, .0735, .004, .026); b.box(-.046, .046, -.07, .066, .0, .004); l.box(-.04, .04, -.055, .035, .026, .0265)
    l.merge(O.cyl(.017, .0005, 20), T((.01, .045, .026)))
    if K.pick('clam', 'bag', 'clam') == 'bag':
        s.merge(SF.cushion(.13, .19, .034, r=.012, crown=.06, n_in=3, n_arc=2), T((0, 0, -.003))); return [(g, M['alu']), (l, mat('drive_label')), (b, mat('pcb')), (s, mat('antistatic'))]
    s.merge(SF.rloft([(.118, .164, .01, -.003), (.118, .164, .01, .014), (.13, .176, .012, .014), (.13, .176, .012, .017), (.118, .164, .01, .017), (.118, .164, .01, .031)]))
    return [(g, M['alu']), (l, mat('drive_label')), (b, mat('pcb')), (s, mat('clam'))]


def binder(M, mat_='card'):
    """A ring binder standing on end, its spine to -y: two covers proud of the pages, a rounded spine with its label,
    the ring mechanism's gap showing at the top edge."""
    g, p, l = K.Geo(), K.Geo(), K.Geo()
    for sx in (-1, 1): g.box(sx * .035 - .0015, sx * .035 + .0015, -.13, .145, 0, .32)
    g.merge(K.lathe(P().to(.0365, 0).up(.32).to(0, .32), 16, -math.pi, 0.0), T((0, -.13, 0)) @ RZ(0))
    p.box(-.026, .026, -.122, .142, .004, .312); l.box(-.022, .022, -.1675, -.165, .2, .27)
    p.merge(O.cyl(.004, .3, 8), T((-.018, -.12, .012))); p.merge(O.cyl(.004, .3, 8), T((.018, -.12, .012)))
    return [(g, M[mat_]), (p, M['paper']), (l, M['paper'])]
