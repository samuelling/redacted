"""Things as the photographs show them: lamps, chairs, fans, mirrors, rugs, clocks, screens.

Modelled from the search photographs of the properties (see REFERENCES.md for what each note was taken from).
Builders return [(Geo, material)] in metres on z = 0, front towards -y, like objects.py.
"""
import math
import random

from mathutils import Matrix, Vector

import kit as K
import objects as O

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def mats(M):
    """Materials the photographed things need, added to the objects' dictionary."""
    M.update(
        mesh_black=K.material('mesh_black', (.035, .035, .04), .75), leather_white=K.material('leather_white', (.86, .85, .82), .35), cloth_cream=K.material('cloth_cream', (.8, .74, .6), .9),
        cloth_orange=K.material('cloth_orange', (.78, .24, .06), .85), rope_grey=K.material('rope_grey', (.42, .4, .38), .9), leather_red=K.material('leather_red', (.4, .05, .05), .4),
        leather_brown=K.material('leather_brown', (.2, .1, .05), .4), gilt_frame=K.material('gilt_frame', (.9, .68, .28), .35, 1.0), frame_white=K.material('frame_white', (.85, .85, .82), .4),
        shade_white=K.material('shade_white', (.92, .9, .84), .8, emit=(1, .9, .74), emit_strength=.55), shade_cream=K.material('shade_cream', (.9, .85, .7), .8, emit=(1, .8, .5), emit_strength=.55), bulb_soft=K.material('bulb_soft', (.9, .9, .88), .4, emit=(1, .95, .86), emit_strength=.8), shade_red=K.material('shade_red', (.5, .05, .04), .8, emit=(1, .1, .05), emit_strength=.6),
        shade_amber=K.material('shade_amber', (.6, .35, .08), .4, emit=(1, .55, .12), emit_strength=.7), shade_green=K.material('shade_green', (.1, .35, .15), .4, emit=(.2, .8, .3), emit_strength=.5),
        shade_blue=K.material('shade_blue', (.1, .15, .5), .7, emit=(.2, .35, 1), emit_strength=.6), glass_blue=K.material('glass_blue', (.03, .08, .45), .08),
        ceramic=K.material('ceramic_white', (.9, .9, .87), .2), blade=K.material('fan_blade', (.03, .03, .035), .5), mirror=K.material('mirror', (.9, .9, .9), .02, 1.0),
        rug_navy=K.material('rug_navy', (.04, .06, .2), .95), rug_red=K.material('rug_red', (.45, .05, .05), .95), rug_cream=K.material('rug_cream', (.8, .75, .62), .95), rug_yellow=K.material('rug_yellow', (.78, .6, .12), .95),
        rug_green=K.material('rug_green', (.12, .38, .2), .95), rug_teal=K.material('rug_teal', (.05, .4, .42), .95), rug_pink=K.material('rug_pink', (.8, .4, .5), .95), rug_black=K.material('rug_black', (.03, .03, .03), .95),
        rug_blue=K.material('rug_blue', (.1, .22, .6), .95), clock_face=K.material('clock_face', (.92, .92, .9), .5), lcd_off=K.material('lcd_off', (.5, .55, .5), .3),
        pipe_blue=K.material('pipe_blue', (.55, .7, .78), .45), pipe_cream=K.material('pipe_cream', (.8, .74, .55), .45), cab_blue=K.material('cabinet_blue', (.08, .3, .62), .35), cab_grey=K.material('cabinet_grey', (.5, .52, .53), .4),
        motor_orange=K.material('motor_orange', (.8, .3, .05), .4), drum_orange=K.material('drum_orange', (.85, .32, .04), .4), drum_yellow=K.material('drum_yellow', (.85, .68, .05), .4), rack_orange=K.material('rack_orange', (.85, .35, .05), .5),
        hose_green=K.material('hose_green', (.08, .35, .12), .5), cord_orange=K.material('cord_orange', (.9, .35, .04), .5), bench_yellow=K.material('bench_yellow', (.8, .62, .15), .6), vise_blue=K.material('vise_blue', (.1, .2, .6), .4),
        concrete=K.material('plinth_concrete', (.5, .5, .48), .9), tank_white=K.material('tank_white', (.88, .88, .86), .35), tank_black=K.material('tank_black', (.04, .04, .045), .45),
        plastic_blue=K.material('plastic_blue', (.1, .3, .7), .3), plastic_green=K.material('plastic_green', (.2, .55, .25), .3), amber_glass=K.material('amber_glass', (.35, .16, .03), .1),
    )
    return M


# ------------------------------------------------------------------ lamps: every one lit
def _shade(r_top, r_bot, h, seg=20):
    """A lampshade open top and bottom, its top at z = 0."""
    return K.lathe(P(r_top, 0).to(r_bot, -h).to(r_bot - .006, -h).to(r_top - .006, 0).to(r_top, 0), seg)


def lamp(M, kind):
    """The lamps in the photographs, by kind. All are on."""
    a, b, s, t = K.Geo(), K.Geo(), K.Geo(), K.Geo()   # base, second base material, shade, trim
    if kind == 'candlestick':     # brass column, wide white coolie shade with a gold edge
        a.merge(K.lathe(P().to(.1, 0).up(.02).to(.06, .05).to(.028, .08).to(.022, .3).to(.034, .33).to(.02, .36).up(.2).to(0, .56), 14))
        s.merge(_shade(.07, .27, .2), T((0, 0, .74))); t.merge(K.lathe(P(.27, 0).to(.276, 0).up(.012).to(.27, .012), 20), T((0, 0, .54)))
        return [(a, M['brass']), (s, M['shade_white']), (t, M['brass'])]
    if kind == 'baluster':        # white turned base, pleated cream shade
        a.merge(K.lathe(P().to(.09, 0).up(.03).to(.04, .06).to(.07, .16).to(.03, .26).to(.055, .36).to(.02, .44).up(.12).to(0, .56), 14))
        s.merge(_shade(.12, .2, .24), T((0, 0, .78)))
        return [(a, M['ceramic']), (s, M['shade_cream'])]
    if kind == 'red_stand':       # floor lamp: thin black stand, red tapered shade
        a.merge(K.lathe(P().to(.14, 0).up(.02).to(.012, .035).up(1.3).to(0, 1.335), 12)); s.merge(_shade(.08, .15, .2), T((0, 0, 1.5)))
        return [(a, M['phone_dark']), (s, M['shade_red'])]
    if kind == 'stained':         # bronze base, a dome of coloured glass
        a.merge(K.lathe(P().to(.11, 0).up(.02).to(.05, .05).to(.03, .16).to(.05, .26).to(.02, .34).up(.06).to(0, .4), 12))
        s.merge(K.lathe(P(.03, .58).to(.1, .56).to(.17, .5).to(.21, .42).to(.2, .42).to(.165, .49).to(.1, .55).to(.03, .57), 20)); t.merge(K.lathe(P(.21, .4).to(.215, .4).up(.025).to(.21, .425), 20))
        return [(a, M['bronze']), (s, M['shade_amber']), (t, M['shade_green'])]
    if kind == 'urn':             # white urn, cream shade banded in black
        a.merge(K.lathe(P().to(.07, 0).up(.03).to(.035, .05).to(.1, .16).to(.11, .24).to(.05, .32).to(.06, .36).to(.02, .38).up(.1).to(0, .48), 14))
        s.merge(_shade(.13, .2, .22), T((0, 0, .7))); t.merge(K.lathe(P(.2, .48).to(.206, .48).up(.02).to(.2, .5), 20)); t.merge(K.lathe(P(.13, .68).to(.136, .68).up(.02).to(.13, .7), 20))
        return [(a, M['ceramic']), (s, M['shade_cream']), (t, M['ink'])]
    if kind == 'square':          # ribbed disc on a foot, a tall square white shade
        a.merge(K.Geo().box(-.09, .09, -.05, .05, 0, .03)); a.merge(K.lathe(P().to(.16, 0).up(.012).to(.13, .03).to(.16, .05).up(.012).to(0, .062), 20), T((0, .031, .19)) @ RX(math.pi / 2)); a.merge(O.cyl(.012, .16), T((0, 0, .34)))
        s.merge(K.lathe(P(.17, 0).to(.24, -.4).to(.232, -.4).to(.162, 0).to(.17, 0), 4), T((0, 0, .9)) @ RZ(math.pi / 4))
        return [(a, M['ceramic']), (s, M['shade_white'])]
    if kind == 'pharmacy':        # brass floor lamp with an arched arm and a small dome
        a.merge(K.lathe(P().to(.13, 0).up(.02).to(.012, .035).up(1.15).to(0, 1.185), 12)); a.merge(O.tube([(0, 0, 1.18), (0, -.08, 1.32), (0, -.22, 1.36), (0, -.34, 1.28)], [.01] * 4, 6))
        a.merge(K.lathe(P(.02, 0).to(.07, -.04).to(.085, -.1).to(.08, -.1).to(.066, -.045).to(.02, -.006), 12), T((0, -.34, 1.3)) @ RX(math.radians(-25)))
        s.merge(K.lathe(P().to(.075, 0).to(0, .002), 12), T((0, -.36, 1.2)) @ RX(math.radians(-25)))
        return [(a, M['brass']), (s, M['bulb_soft'])]
    if kind == 'drum':            # plain white bedside lamp
        a.merge(K.lathe(P().to(.07, 0).up(.02).to(.05, .03).up(.24).to(.02, .29).up(.06).to(0, .35), 12)); s.merge(_shade(.14, .15, .2), T((0, 0, .56)))
        return [(a, M['ceramic']), (s, M['shade_white'])]
    if kind == 'blue':            # blue glass gourd, blue shade
        a.merge(K.lathe(P().to(.08, 0).up(.015).to(.05, .03).to(.11, .13).to(.1, .2).to(.03, .3).up(.08).to(0, .38), 14)); s.merge(_shade(.1, .2, .24), T((0, 0, .64)))
        return [(a, M['glass_blue']), (s, M['shade_blue'])]
    raise KeyError(kind)


LAMPS = ('candlestick', 'baluster', 'red_stand', 'stained', 'urn', 'square', 'pharmacy', 'drum', 'blue')


# ------------------------------------------------------------------ seating
def mesh_chair(M):
    """The black mesh task chair at the wall of screens: high back, headrest, arms, five-star base."""
    g, p = O.star_base(.3, 5, .06), K.Geo(); g.merge(O.cyl(.026, .34), T((0, 0, .09)))
    p.merge(O.rounded_box(.5, .48, .07, .08, 3), T((0, 0, .44)))
    back = K.Geo().merge(O.rounded_box(.46, .035, .62, .016, 3)); p.merge(back, T((0, .24, .56)) @ RX(math.radians(-10))); p.merge(O.rounded_box(.28, .05, .16, .02, 3), T((0, .36, 1.2)) @ RX(math.radians(-10)))
    g.merge(O.tube([(0, .2, .44), (0, .3, .58)], [.02, .02], 5))
    for sx in (-1, 1): g.merge(O.tube([(sx * .26, .12, .46), (sx * .3, .1, .68), (sx * .3, -.12, .68)], [.014] * 3, 5)); p.merge(O.rounded_box(.07, .26, .03, .012, 2), T((sx * .3, -.02, .68)))
    return [(g, M['phone_dark']), (p, M['mesh_black'])]


def bar_stool(M):
    """White leather bucket seat on a chrome column and square plate."""
    c, s = K.Geo(), K.Geo(); c.merge(O.rounded_box(.4, .4, .018, .03, 3)); c.merge(O.cyl(.028, .64), T((0, 0, .018)))
    c.merge(O.tube([(-.16, -.2, .3), (.16, -.2, .3)], [.011, .011], 5)); c.merge(O.tube([(-.16, -.2, .3), (0, 0, .3)], [.009, .009], 4)); c.merge(O.tube([(.16, -.2, .3), (0, 0, .3)], [.009, .009], 4))
    s.merge(O.rounded_box(.42, .4, .09, .07, 3), T((0, 0, .66))); s.merge(O.rounded_box(.42, .07, .3, .03, 3), T((0, .18, .72)) @ RX(math.radians(-8)))
    for sx in (-1, 1): s.merge(O.rounded_box(.05, .3, .12, .02, 2), T((sx * .2, .03, .74)))
    return [(c, M['chrome']), (s, M['leather_white'])]


def wicker_armchair(M, pillow='cloth_orange'):
    """Square rattan armchair, cream box cushions, one bright pillow."""
    w, c, p = K.Geo(), K.Geo(), K.Geo(); w.merge(O.rounded_box(.84, .82, .3, .04, 3), T((0, 0, .04)))
    for sx in (-1, 1): w.merge(O.rounded_box(.14, .81, .3, .04, 3), T((sx * .345, 0, .335)))
    w.merge(O.rounded_box(.82, .14, .44, .04, 3), T((0, .332, .337)))
    c.merge(O.rounded_box(.54, .62, .15, .05, 3), T((0, -.06, .34))); c.merge(O.rounded_box(.54, .15, .4, .05, 3), T((0, .2, .46)) @ RX(math.radians(-10)))
    p.merge(O.rounded_box(.36, .12, .36, .05, 3), T((.04, .06, .5)) @ RX(math.radians(-18)) @ RZ(.2))
    return [(w, M['wicker']), (c, M['cloth_cream']), (p, M[pillow])]


def club_chair(M, mat='cloth_cream', rolled=True):
    """Deep upholstered armchair: rolled arms in cream, square in orange."""
    g, f = K.Geo(), K.Geo(); r = .1 if rolled else .03
    g.merge(O.rounded_box(.92, .9, .3, r, 4), T((0, 0, .07))); g.merge(O.rounded_box(.9, .24, .46, r, 4), T((0, .322, .357)) @ RX(math.radians(-6)))
    for sx in (-1, 1):
        if rolled: g.merge(O.cyl(.13, .8, 12), T((sx * .352, -.4, .5)) @ RX(-math.pi / 2)); g.merge(O.rounded_box(.2, .79, .16, .05, 3), T((sx * .352, 0, .355)))
        else: g.merge(O.rounded_box(.2, .89, .26, .03, 3), T((sx * .355, 0, .355)))
    g.merge(O.rounded_box(.5, .62, .15, .06, 4), T((0, -.1, .362)))
    for sx in (-1, 1):
        for sy in (-1, 1): f.merge(O.cyl(.025, .07, 6), T((sx * .38, sy * .36, 0)))
    return [(g, M[mat]), (f, M['phone_dark'])]


def pod_chair(M, seed=1):
    """The woven nest chair: an open egg of grey rope, tipped back, with an opening at the front."""
    g = K.Geo(); rr = random.Random(seed); a, b, c = .55, .5, .62      # half width, half depth, half height
    for k in range(18):
        ph = rr.uniform(0, math.pi); tilt = rr.uniform(-.9, .9); pts = []
        for i in range(20):
            u = i / 19 * math.tau; x, y, z = a * math.cos(u), 0, c * math.sin(u)
            v = RZ(ph) @ RX(tilt) @ Vector((x, y, z)); v.y *= b / a
            if v.y < -.2 and v.z > -.05: v.y = -.2 - (v.y + .2) * .15    # press the front in: the opening
            pts.append((v.x, v.y, v.z + c + .02))
        g.merge(O.tube(pts + [pts[0]], [.014] * 21, 4))
    return [(g, M['rope_grey'])]


def tufted_bench(M):
    """Long red leather bench, buttoned, on carved feet."""
    s, w, b = K.Geo(), K.Geo(), K.Geo(); s.merge(O.rounded_box(1.9, .62, .17, .06, 4), T((0, 0, .32))); w.box(-.9, .9, -.27, .27, .24, .32)
    for sx in (-1, 1):
        for sy in (-1, 1): w.merge(K.lathe(P().to(.05, 0).to(.03, .04).to(.055, .12).to(.035, .2).to(.05, .24).to(0, .24), 8), T((sx * .84, sy * .22, 0)))
    for i in range(9):
        for j in range(3): b.merge(O.cyl(.012, .004, 6), T((-.76 + i * .19, -.19 + j * .19, .49)))
    return [(s, M['leather_red']), (w, M['wood']), (b, M['leather_brown'])]


def footstool(M):
    """One of the pair of buttoned footstools at a bed's foot."""
    s, w = K.Geo(), K.Geo(); s.merge(O.rounded_box(.52, .4, .16, .05, 3), T((0, 0, .2))); w.box(-.24, .24, -.18, .18, .14, .2)
    for sx in (-1, 1):
        for sy in (-1, 1): w.merge(O.cyl(.022, .14, 6), T((sx * .21, sy * .15, 0)))
    return [(s, M['book_green']), (w, M['brass'])]


# ------------------------------------------------------------------ fans
def pedestal_fan_stand(M):
    """The stand of a black pedestal fan; the head is a separate piece so the page can turn it."""
    return [(K.lathe(P().to(.22, 0).up(.02).to(.05, .04).to(.022, .06).up(.56).to(.017, .64).up(.5).to(0, 1.14), 14), M['phone_dark'])]


FAN_HEAD_Z = 1.16


def pedestal_fan_head(M):
    """Wire cage, hub and blades, facing -y, its neck at the origin."""
    g, bl = K.Geo(), K.Geo(); R = .23; c = Vector((0, -.1, .1))
    g.merge(O.cyl(.03, .09, 8)); g.merge(O.cyl(.07, .15, 10), T((0, .06, .1)) @ RX(math.pi / 2))
    def ring(y, r, rad=.006): return O.tube([(r * math.cos(i * math.tau / 20), y, .1 + r * math.sin(i * math.tau / 20)) for i in range(21)], [rad] * 21, 4)
    g.merge(ring(-.1, R, .008)); g.merge(ring(-.17, R * .55, .004)); g.merge(ring(-.03, R * .7, .004))
    for i in range(20):
        u = i * math.tau / 20; cx, sz = math.cos(u), math.sin(u)
        g.merge(O.tube([(.05 * cx, -.19, .1 + .05 * sz), (R * .55 * cx, -.17, .1 + R * .55 * sz), (R * cx, -.1, .1 + R * sz), (R * .7 * cx, -.03, .1 + R * .7 * sz)], [.0025] * 4, 3))
    g.merge(O.cyl(.05, .012, 10), T((0, -.19, .1)) @ RX(math.pi / 2))
    for i in range(3):
        u = i * math.tau / 3 + .3; B = T((0, -.1, .1)) @ RY(u) @ RX(math.radians(18))
        bl.merge(K.Geo().add([(0, 0, .03), (.07, 0, .1), (.085, 0, .19), (.02, 0, .205), (-.05, 0, .16), (-.04, 0, .06)], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)]), B)
    return [(g, M['phone_dark']), (bl, M['blade'])]


def ceiling_fan_mount(M):
    """Downrod and motor of a ceiling fan, hanging from the origin."""
    g = K.Geo(); g.merge(K.lathe(P().to(.06, 0).to(.05, -.04).to(.014, -.05).to(.014, -.42).to(.1, -.44).to(.11, -.52).to(.06, -.56).to(0, -.56), 12))
    return [(g, M['bronze'])]


FAN_DROP = .5


def ceiling_fan_blades(M, n=5, mat='wood'):
    """The blades, flat about the origin; the page spins them."""
    g, h = K.Geo(), K.Geo()
    for i in range(n):
        B = RZ(i * math.tau / n) @ RX(math.radians(10)); g.merge(K.Geo().box(.16, .66, -.065, .065, -.005, .005), B); h.merge(K.Geo().box(.08, .2, -.02, .02, -.006, .006), B)
    h.merge(O.cyl(.09, .03, 10), T((0, 0, -.015)))
    return [(g, M[mat]), (h, M['bronze'])]


# ------------------------------------------------------------------ mirrors: glass in the x-z plane at the origin, facing -y
MIRROR_BORDER = dict(gilt=.09, black=.035, white=.06, wood=.07, vanity=.02)


def mirror(M, frame, w, h):
    """A framed mirror to hang: its back on y = 0, its foot at z = 0. The glass is w by h inside a border."""
    f, g = K.Geo(), K.Geo(); b = MIRROR_BORDER[frame]; d = .045 if frame != 'vanity' else .02
    f.box(-w / 2 - b, w / 2 + b, -d, 0, 0, b); f.box(-w / 2 - b, w / 2 + b, -d, 0, h + b, h + 2 * b); f.box(-w / 2 - b, -w / 2, -d, 0, b, h + b); f.box(w / 2, w / 2 + b, -d, 0, b, h + b)
    if frame == 'gilt':
        f.box(-w / 2 - b * .6, w / 2 + b * .6, -d - .02, -d, b * .4, b * .75); f.box(-w / 2 - b * .6, w / 2 + b * .6, -d - .02, -d, h + b * 1.25, h + b * 1.6)
        f.box(-w / 2 - b * .6, -w / 2 - b * .25, -d - .02, -d, b * .4, h + b * 1.6); f.box(w / 2 + b * .25, w / 2 + b * .6, -d - .02, -d, b * .4, h + b * 1.6)
    g.quad((-w / 2, -d * .5, b), (w / 2, -d * .5, b), (w / 2, -d * .5, h + b), (-w / 2, -d * .5, h + b))
    parts = [(f, M[dict(gilt='gilt_frame', black='phone_dark', white='frame_white', wood='wood', vanity='chrome')[frame]]), (g, M['mirror'])]
    if frame == 'vanity':         # the bathroom mirror with a bar of light either side
        l = K.Geo()
        for sx in (-1, 1): l.box(sx * (w / 2 + .05) - .02, sx * (w / 2 + .05) + .02, -.05, 0, b + h * .1, b + h * .9)
        parts.append((l, M['lamp_white']))
    return parts


def round_mirror(M, r, frame='gilt_frame'):
    f = K.lathe(P(r, 0).to(r + .05, 0).to(r + .05, .04).to(r + .02, .055).to(r, .03), 28); g = K.lathe(P().to(r, 0).to(0, .001), 28)
    X = T((0, 0, r + .05)) @ RX(math.pi / 2)
    return [(K.Geo().merge(f, X), M[frame]), (K.Geo().merge(g, X @ T((0, 0, .02))), M['mirror'])]


# sizes as hung in the houses: over a mantel, over a basin, in a hall, by a door
MIRRORS = [('gilt', 1.1, 1.5), ('gilt', .8, 1.1), ('gilt', .6, .8), ('black', .5, 1.5), ('black', .6, .6), ('white', .7, .9), ('white', .45, 1.2), ('wood', .6, .8), ('wood', .9, .6), ('vanity', .9, .7), ('vanity', .6, .8)]


# ------------------------------------------------------------------ rugs: flat, a centimetre thick, pattern laid in as colour
def rug(M, kind, w, l, seed=0):
    rr = random.Random(seed); parts = {}; z0, z1, zp = 0, .01, .0115
    def add(m, x0, x1, y0, y1): parts.setdefault(m, K.Geo()).box(x0, x1, y0, y1, z0 if m == 'base' else z1 - .001, z1 if m == 'base' else zp)
    def poly(m, pts): parts.setdefault(m, K.Geo()).add([(x, y, zp) for x, y in pts], [tuple(range(len(pts)))])
    if kind == 'persian':
        base = 'rug_navy'; e = .12
        for (x0, x1, y0, y1) in ((-w / 2, w / 2, -l / 2, -l / 2 + e), (-w / 2, w / 2, l / 2 - e, l / 2), (-w / 2, -w / 2 + e, -l / 2 + e, l / 2 - e), (w / 2 - e, w / 2, -l / 2 + e, l / 2 - e)): add('rug_red', x0, x1, y0, y1)
        e2 = e + .05
        for (x0, x1, y0, y1) in ((-w / 2 + e, w / 2 - e, -l / 2 + e, -l / 2 + e2), (-w / 2 + e, w / 2 - e, l / 2 - e2, l / 2 - e), (-w / 2 + e, -w / 2 + e2, -l / 2 + e2, l / 2 - e2), (w / 2 - e2, w / 2 - e, -l / 2 + e2, l / 2 - e2)): add('rug_cream', x0, x1, y0, y1)
        poly('rug_red', [(0, -l * .22), (w * .26, 0), (0, l * .22), (-w * .26, 0)]); poly('rug_cream', [(0, -l * .1), (w * .12, 0), (0, l * .1), (-w * .12, 0)])
    elif kind == 'zigzag':
        base = 'rug_cream'; n = max(4, int(l / .28)); cols = ['rug_red', 'rug_yellow', 'rug_green', 'rug_cream']; k = 6; a = .12
        for i in range(n):
            y = -l / 2 + i * l / n; m = cols[i % 4]
            if m == base: continue
            for j in range(k):
                x0, x1 = -w / 2 + j * w / k, -w / 2 + (j + 1) * w / k; up = a if j % 2 == 0 else -a; h = l / n
                ya, yb = max(-l / 2, min(l / 2 - h, y + (0 if up > 0 else a))), max(-l / 2, min(l / 2 - h, y + (a if up > 0 else 0)))
                poly(m, [(x0, ya), (x1, yb), (x1, yb + h), (x0, ya + h)])
    elif kind == 'modern':
        base = 'rug_teal'
        for i in range(7):
            m = rr.choice(['rug_yellow', 'rug_pink', 'rug_cream', 'rug_blue']); cx, cy = rr.uniform(-w * .35, w * .35), rr.uniform(-l * .38, l * .38); sx, sy = rr.uniform(.2, .5) * w / 2, rr.uniform(.12, .3) * l / 2; q = rr.uniform(-.3, .3)
            poly(m, [(max(-w / 2, min(w / 2, cx + px * sx + py * q * sx)), max(-l / 2, min(l / 2, cy + py * sy))) for px, py in ((-1, -1), (1, -1), (1.2, 0), (1, 1), (-1, 1), (-1.2, 0))])
    elif kind == 'leaf':
        base = 'rug_navy'
        for i in range(9):
            m = rr.choice(['rug_green', 'rug_teal', 'rug_green']); cx, cy = rr.uniform(-w * .36, w * .36), rr.uniform(-l * .4, l * .4); a0 = rr.uniform(0, math.pi); ra, rb = rr.uniform(.2, .34), rr.uniform(.07, .11)
            poly(m, [(max(-w / 2, min(w / 2, cx + ra * math.cos(u) * math.cos(a0) - rb * math.sin(u) * math.sin(a0))), max(-l / 2, min(l / 2, cy + ra * math.cos(u) * math.sin(a0) + rb * math.sin(u) * math.cos(a0)))) for u in [i_ * math.tau / 10 for i_ in range(10)]])
    elif kind == 'zebra':
        base = 'rug_cream'; n = int(l / .16)
        for i in range(n):
            y = -l / 2 + (i + .25) * l / n; h = l / n * .45; d = rr.uniform(-.05, .05); ww = w / 2 * rr.uniform(.6, .98)
            poly('rug_black', [(-ww, y), (0, y + d), (ww, y + rr.uniform(-.03, .03)), (ww * .9, y + h * .7), (0, y + d + h), (-ww * .9, y + h * .6)])
    elif kind == 'runner':
        base = 'rug_red'; n = int(l / .5)
        for (x0, x1) in ((-w / 2, -w / 2 + .07), (w / 2 - .07, w / 2)): add('rug_black', x0, x1, -l / 2, l / 2)
        for i in range(n): cy = -l / 2 + (i + .5) * l / n; poly('rug_black', [(0, cy - .16), (w * .22, cy), (0, cy + .16), (-w * .22, cy)])
    elif kind == 'tartan':
        base = 'rug_navy'; n = max(2, int(w / .5)); k = max(2, int(l / .5))
        for i in range(n): x = -w / 2 + (i + .5) * w / n; add('rug_green', x - .06, x + .06, -l / 2, l / 2)
        for j in range(k): y = -l / 2 + (j + .5) * l / k; add('rug_green', -w / 2, w / 2, y - .06, y + .06)
    elif kind == 'grid':
        base = 'rug_cream'; n = max(2, int(w / .7)); k = max(2, int(l / .7))
        for i in range(n + 1): x = -w / 2 + i * w / n; add('rug_blue', max(-w / 2, x - .03), min(w / 2, x + .03), -l / 2, l / 2)
        for j in range(k + 1): y = -l / 2 + j * l / k; add('rug_blue', -w / 2, w / 2, max(-l / 2, y - .03), min(l / 2, y + .03))
    else:
        base = 'rug_cream'
    g = K.Geo().box(-w / 2, w / 2, -l / 2, l / 2, z0, z1)
    return [(g, M[base])] + [(pg, M[m]) for m, pg in parts.items()]


RUGS = [('persian', 2.4, 3.4), ('persian', 1.7, 2.4), ('zigzag', 1.6, 2.3), ('modern', 2.0, 2.9), ('leaf', 1.5, 2.1), ('zebra', 1.5, 2.2), ('runner', .8, 3.2), ('tartan', 2.2, 3.0), ('grid', 2.2, 3.0), ('plain', .6, .9)]


# ------------------------------------------------------------------ clocks: the faces are there; the hands are not
def wall_clock(M, r=.16, rim='phone_dark'):
    f = K.lathe(P().to(r, 0).to(0, .001), 28); rm = K.lathe(P(r, -.03).to(r + .018, -.03).to(r + .018, .012).to(r, .012), 28); tk = K.Geo()
    for i in range(12): tk.merge(K.Geo().box(-.004 if i % 3 else -.007, .004 if i % 3 else .007, r * .8, r * .93, 0, .002), RZ(i * math.tau / 12))
    tk.merge(O.cyl(.008, .004, 8)); X = T((0, -.03, r + .018)) @ RX(math.pi / 2)
    return [(K.Geo().merge(f, X), M['clock_face']), (K.Geo().merge(rm, X), M[rim]), (K.Geo().merge(tk, X @ T((0, 0, .001))), M['ink'])]


def digital_clock(M):
    """The wall clock with a blank display."""
    g, d = K.Geo(), K.Geo(); g.box(-.19, .19, -.03, 0, 0, .15); d.box(-.17, .17, -.032, -.03, .02, .13)
    return [(g, M['frame_white']), (d, M['lcd_off'])]


# ------------------------------------------------------------------ screens
def flat_screen(M, w=1.1, stand=True, face='screen'):
    """A flat black television, off: on its console, or bare for a wall."""
    g, s = K.Geo(), K.Geo(); h = w * .58
    if stand:
        g.box(-w * .62, w * .62, -.22, .22, 0, .48); g.box(-.18, .18, -.1, .1, .48, .5); g.box(-.03, .03, -.02, .02, .5, .58); z = .58
    else: z = 0
    g.box(-w / 2, w / 2, -.02, .02, z, z + h); s.box(-w / 2 + .012, w / 2 - .012, -.022, -.02, z + .012, z + h - .012)
    return [(g, M['phone_dark']), (s, M[face])]


# ------------------------------------------------------------------ the bathroom cupboards: bottles, jars, boxes of tissues
def bottle(M, kind):
    g, c = K.Geo(), K.Geo()
    if kind == 'water':   g.merge(K.lathe(P().to(.032, 0).up(.15).to(.03, .17).to(.013, .2).up(.02).to(0, .22), 10)); c.merge(O.cyl(.015, .016, 8), T((0, 0, .22))); return [(g, M['glass']), (c, M['plastic_blue'])]
    if kind == 'shampoo': g.merge(O.rounded_box(.07, .04, .19, .015, 2)); c.merge(O.cyl(.014, .025, 8), T((0, 0, .19))); return [(g, M['plastic_blue']), (c, M['ceramic'])]
    if kind == 'lotion':  g.merge(K.lathe(P().to(.035, 0).up(.14).to(.02, .16).to(0, .16), 10)); c.merge(O.cyl(.012, .03, 6), T((0, 0, .16))); c.box(-.006, .006, -.04, 0, .185, .195); return [(g, M['ceramic']), (c, M['ceramic'])]
    if kind == 'amber':   g.merge(K.lathe(P().to(.028, 0).up(.1).to(.012, .125).up(.02).to(0, .145), 10)); c.merge(O.cyl(.014, .018, 8), T((0, 0, .145))); return [(g, M['amber_glass']), (c, M['phone_dark'])]
    if kind == 'spray':   g.merge(K.lathe(P().to(.03, 0).up(.13).to(.018, .16).to(0, .16), 10)); c.box(-.012, .012, -.035, .015, .16, .2); return [(g, M['plastic_green']), (c, M['ceramic'])]
    if kind == 'jug':     g.merge(O.rounded_box(.13, .09, .2, .025, 3)); g.merge(O.cyl(.02, .03, 8), T((.03, 0, .2))); c.merge(O.cyl(.022, .015, 8), T((.03, 0, .23))); return [(g, M['ceramic']), (c, M['red'])]
    raise KeyError(kind)


BOTTLES = ('water', 'shampoo', 'lotion', 'amber', 'spray', 'jug')


def toiletry(M, kind):
    g, c = K.Geo(), K.Geo()
    if kind == 'jar':  g.merge(O.cyl(.035, .045, 12)); c.merge(O.cyl(.037, .018, 12), T((0, 0, .045))); return [(g, M['ceramic']), (c, M['brass'])]
    if kind == 'tube': g.merge(O.loft([((0, 0, 0), .022, .022), ((0, 0, .03), .022, .022), ((0, 0, .15), .028, .004)], 8)); return [(g, M['ceramic'])]
    if kind == 'can':  g.merge(O.cyl(.026, .16, 10)); c.merge(O.cyl(.02, .03, 8), T((0, 0, .16))); return [(g, M['steel']), (c, M['phone_dark'])]
    if kind == 'bar':  g.merge(O.rounded_box(.09, .055, .028, .015, 2)); return [(g, M['cloth_cream'])]
    raise KeyError(kind)


TOILETRIES = ('jar', 'tube', 'can', 'bar')


def tissue_box(M, mat='plastic_blue'):
    g, t = K.Geo(), K.Geo(); g.box(-.115, .115, -.06, .06, 0, .09)
    t.merge(O.loft([((0, 0, .088), .05, .012), ((0, 0, .11), .035, .02), ((.01, 0, .15), .03, .004)], 6))
    return [(g, M[mat]), (t, M['cloth_white'])]


def wire_rack(M, w=1.2, d=.45, h=2.0, n=5):
    """Chrome wire shelving: four posts, shelves of rod. Returns the parts and the height of each shelf."""
    g = K.Geo(); zs = [.14 + i * (h - .22) / (n - 1) for i in range(n)]
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(O.cyl(.012, h, 6), T((sx * (w / 2 - .012), sy * (d / 2 - .012), 0)))
    for z in zs:
        g.box(-w / 2, w / 2, -d / 2, -d / 2 + .012, z - .03, z); g.box(-w / 2, w / 2, d / 2 - .012, d / 2, z - .03, z)
        for i in range(9): x = -w / 2 + .03 + i * (w - .06) / 8; g.box(x - .004, x + .004, -d / 2, d / 2, z - .008, z)
        g.box(-w / 2, w / 2, -.004, .004, z - .008, z)
    return [(g, M['chrome'])], zs


# ------------------------------------------------------------------ the plant: what kept the houses running
def hose_coil(M, mat='hose_green', r=.2, turns=4):
    """A hose or a cord coiled on a wall hook: back to the wall (y = 0), hanging below the origin."""
    g, h = K.Geo(), K.Geo()
    for k in range(turns):
        rr = r + (k % 2) * .012; y = -.03 - k * .034
        g.merge(O.tube([(rr * math.cos(i * math.tau / 16), y, -r - .02 + rr * math.sin(i * math.tau / 16)) for i in range(17)], [.016] * 17, 5))
    h.merge(O.tube([(0, 0, 0), (0, -.16, 0), (0, -.18, .05)], [.008] * 3, 4)); h.box(-.03, .03, -.006, 0, -.05, .05)
    return [(g, M[mat]), (h, M['steel'])]


HOSES = ('hose_green', 'cord_orange', 'black', 'plastic_blue', 'ceramic')


def pipe_length(M, r=.08, mat='pipe_blue', L=3.05):
    """One length of painted pipe, along x from the origin, flanged at both ends, on a hanger."""
    g, s = K.Geo(), K.Geo(); X = RY(math.pi / 2)
    g.merge(O.cyl(r, L - .02, 12), T((.01, 0, 0)) @ X)
    for x in (0, L - .04): g.merge(O.cyl(r * 1.45, .04, 12), T((x, 0, 0)) @ X)
    s.box(L / 2 - .015, L / 2 + .015, -r - .004, r + .004, -r - .004, r + .004); s.box(L / 2 - .004, L / 2 + .004, -.004, .004, r, r + .4)
    return [(g, M[mat]), (s, M['steel'])]


def pump_set(M, motor='motor_orange'):
    """An end-suction pump and its motor on a concrete plinth, with its pipe stubs."""
    c, p, m, b = K.Geo(), K.Geo(), K.Geo(), K.Geo(); X = RY(math.pi / 2)
    c.box(-.5, .5, -.22, .22, 0, .12)
    m.merge(O.cyl(.13, .42, 12), T((-.02, 0, .3)) @ X); m.merge(O.cyl(.1, .06, 10), T((.4, 0, .3)) @ X)
    for i in range(7): m.box(-.0 + i * .055, .012 + i * .055, -.14, .14, .2, .44)
    b.merge(O.cyl(.16, .1, 14), T((-.2, 0, .3)) @ X); b.merge(O.cyl(.05, .12, 8), T((-.07, 0, .3)) @ X); b.box(-.26, -.04, -.12, .12, .12, .16)
    p.merge(O.cyl(.055, .7, 10), T((-.15, 0, .44))); p.merge(O.cyl(.085, .03, 10), T((-.15, 0, .7))); p.merge(O.cyl(.055, .22, 10), T((-.48, 0, .3)) @ X); p.merge(O.cyl(.085, .03, 10), T((-.48, 0, .3)) @ X)
    return [(c, M['concrete']), (m, M[motor]), (b, M['cab_grey']), (p, M['pipe_blue'])]


def split_ac(M):
    """The white air-conditioner head on a wall: back at y = 0."""
    g, d = K.Geo(), K.Geo(); g.merge(O.rounded_box(.85, .2, .28, .05, 3), T((0, -.1, 0))); d.box(-.38, .38, -.205, -.2, .03, .045); d.box(-.38, .38, -.205, -.2, .2, .204)
    return [(g, M['ceramic']), (d, M['cab_grey'])]


def switchgear(M, mat='cab_grey'):
    """One section of a switchgear line-up: a steel cabinet with a door, meters and a handle. Front to -y."""
    g, d, k = K.Geo(), K.Geo(), K.Geo(); g.box(-.3, .3, -.3, .3, 0, 2.0); g.box(-.31, .31, -.31, .31, 0, .08)
    d.box(-.27, .27, -.312, -.3, .12, 1.95); k.box(-.2, -.06, -.318, -.312, 1.55, 1.7); k.box(.06, .2, -.318, -.312, 1.55, 1.7); k.box(-.2, .2, -.318, -.312, 1.3, 1.36); k.box(.2, .23, -.33, -.312, .95, 1.1)
    return [(g, M[mat]), (d, M[mat]), (k, M['phone_dark'])]


def control_cabinet(M):
    """A blue enamel control cabinet on legs."""
    g, k = K.Geo(), K.Geo(); g.box(-.4, .4, -.18, .18, .5, 1.6)
    for sx in (-1, 1): g.box(sx * .36 - .02, sx * .36 + .02, -.16, .16, 0, .5)
    k.box(-.3, -.1, -.186, -.18, 1.25, 1.45); k.box(.05, .3, -.186, -.18, 1.3, 1.4); k.box(-.3, .3, -.186, -.18, .7, .74)
    return [(g, M['cab_blue']), (k, M['cab_grey'])]


def tank(M, kind):
    g, s = K.Geo(), K.Geo()
    if kind == 'pressure':  # blue vertical vessel on three legs
        g.merge(K.lathe(P().to(.1, .12).to(.26, .2).to(.3, .34).up(.95).to(.26, 1.43).to(.1, 1.52).to(0, 1.53), 16))
        for i in range(3): s.merge(O.cyl(.02, .24, 6), T((.22 * math.cos(i * math.tau / 3), .22 * math.sin(i * math.tau / 3), 0)))
        s.merge(O.cyl(.04, .08, 8), T((0, 0, 1.52))); return [(g, M['cab_blue']), (s, M['steel'])]
    if kind == 'filter':    # black sand-filter vessel with a valve head
        g.merge(K.lathe(P().to(.2, 0).up(.06).to(.34, .14).to(.4, .4).up(.5).to(.32, 1.12).to(.12, 1.22).to(0, 1.22), 16)); s.merge(O.cyl(.09, .14, 10), T((0, 0, 1.22))); s.box(-.2, .2, -.03, .03, 1.28, 1.34)
        return [(g, M['tank_black']), (s, M['cab_grey'])]
    if kind == 'heater':    # white water heater
        g.merge(K.lathe(P().to(.27, 0).up(1.42).to(.24, 1.48).to(0, 1.5), 16)); s.merge(O.cyl(.02, .2, 6), T((.12, 0, 1.48))); s.merge(O.cyl(.02, .2, 6), T((-.12, 0, 1.48))); s.box(-.08, .08, -.29, -.27, .2, .4)
        return [(g, M['tank_white']), (s, M['brass'])]
    if kind in ('gas_green', 'gas_grey', 'gas_red'):   # gas cylinder with its cap
        g.merge(K.lathe(P().to(.115, 0).up(1.2).to(.09, 1.3).to(.04, 1.36).to(0, 1.36), 12)); s.merge(K.lathe(P().to(.05, 1.36).up(.1).to(.03, 1.5).to(0, 1.5), 8))
        return [(g, M[dict(gas_green='hose_green', gas_grey='cab_grey', gas_red='red')[kind]]), (s, M['phone_dark'])]
    raise KeyError(kind)


TANKS = ('pressure', 'filter', 'heater', 'gas_green', 'gas_grey', 'gas_red')
TANK_R = dict(pressure=.32, filter=.42, heater=.29, gas_green=.13, gas_grey=.13, gas_red=.13)


def rack_bay(M, w=1.25, d=.5, h=2.4, n=5, kind='pallet'):
    """One bay of racking: black uprights and orange beams, or blue steel shelving. Returns the parts and the shelf heights."""
    u, b, sh = K.Geo(), K.Geo(), K.Geo(); zs = [.12 + i * (h - .35) / (n - 1) for i in range(n)]
    for sx in (-1, 1):
        for sy in (-1, 1): u.box(sx * w / 2 - .025, sx * w / 2 + .025, sy * (d / 2 - .02) - .02, sy * (d / 2 - .02) + .02, 0, h)
        for i in range(4): z = .2 + i * (h - .4) / 3; u.box(sx * w / 2 - .01, sx * w / 2 + .01, -d / 2, d / 2, z - .015, z + .015)
    for z in zs:
        for sy in (-1, 1): b.box(-w / 2 + .025, w / 2 - .025, sy * (d / 2 - .02) - .018, sy * (d / 2 - .02) + .018, z - .07, z - .005)
        sh.box(-w / 2 + .03, w / 2 - .03, -d / 2 + .02, d / 2 - .02, z - .012, z)
    return [(u, M['phone_dark'] if kind == 'pallet' else M['cab_blue']), (b, M['rack_orange'] if kind == 'pallet' else M['cab_blue']), (sh, M['pine'] if kind == 'pallet' else M['cab_blue'])], zs


def bin_box(M):
    """A clear plastic bin with a white lid."""
    g, l = K.Geo(), K.Geo(); g.merge(O.rounded_box(.4, .3, .22, .03, 2)); l.merge(O.rounded_box(.42, .32, .03, .03, 2), T((0, 0, .22)))
    return [(g, M['glass']), (l, M['ceramic'])]


def toolbox(M, mat='red'):
    g, h = K.Geo(), K.Geo(); g.box(-.24, .24, -.11, .11, 0, .17); g.box(-.24, .24, -.09, .09, .17, .2); h.merge(O.tube([(-.1, 0, .2), (-.08, 0, .25), (.08, 0, .25), (.1, 0, .2)], [.009] * 4, 4)); h.box(-.03, .03, -.115, -.11, .08, .13)
    return [(g, M[mat]), (h, M['phone_dark'])]


def tin(M, r=.05, h=.12, mat='steel', handle=False):
    g, w = K.Geo(), K.Geo(); g.merge(O.cyl(r, h, 12)); g.merge(O.cyl(r + .003, .008, 12), T((0, 0, h - .008)))
    if handle: w.merge(O.tube([(-r, 0, h * .8), (-r * .8, 0, h + r * .7), (0, 0, h + r), (r * .8, 0, h + r * .7), (r, 0, h * .8)], [.003] * 5, 3))
    return [(g, M[mat])] + ([(w, M['steel'])] if handle else [])


def drum(M, mat='drum_orange'):
    """A 55-gallon drum with its rolling hoops."""
    g, b = K.Geo(), K.Geo(); g.merge(K.lathe(P().to(.285, 0).up(.86).to(.27, .88).to(0, .87), 18))
    for z in (.01, .29, .58, .85): b.merge(K.lathe(P(.285, z).to(.295, z).up(.025).to(.285, z + .025), 18))
    return [(g, M[mat]), (b, M['phone_dark'])]


def mop(M, kind='mop'):
    """A mop or a broom leaning against a wall: head on the floor at the origin, handle back to y = 0."""
    h, g = K.Geo(), K.Geo(); h.merge(O.tube([(0, -.26, .06), (0, -.01, 1.42)], [.012, .012], 5))
    if kind == 'mop': g.merge(O.loft([((0, -.27, 0), .1, .07), ((0, -.265, .1), .07, .045), ((0, -.26, .16), .02, .02)], 8)); return [(h, M['pine']), (g, M['cloth_white'])]
    g.box(-.16, .16, -.31, -.23, 0, .1); g.box(-.15, .15, -.3, -.24, .1, .13); return [(h, M['pine' if kind == 'broom' else 'red']), (g, M['cloth_beige' if kind == 'broom' else 'phone_dark'])]


def workbench(M):
    """The yellow timber bench with a blue vise."""
    g, v, s = K.Geo(), K.Geo(), K.Geo(); g.box(-.75, .75, -.35, .35, .84, .9); g.box(-.7, .7, -.3, .3, .2, .23)
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .68 - .04, sx * .68 + .04, sy * .28 - .04, sy * .28 + .04, 0, .84)
    v.box(.38, .58, -.34, -.14, .9, .96); v.box(.42, .54, -.36, -.3, .96, 1.08); v.box(.42, .54, -.2, -.14, .96, 1.08); s.merge(O.tube([(.48, -.46, 1.0), (.48, -.3, 1.0)], [.01, .01], 5)); s.merge(O.tube([(.4, -.46, 1.0), (.56, -.46, 1.0)], [.006, .006], 4))
    return [(g, M['bench_yellow']), (v, M['vise_blue']), (s, M['steel'])]


def breaker_panel(M):
    """A grey breaker panel on a wall: back at y = 0."""
    g, d = K.Geo(), K.Geo(); g.box(-.2, .2, -.1, 0, 0, .6); d.box(-.17, .17, -.106, -.1, .04, .56); d.box(.1, .13, -.115, -.106, .26, .34)
    return [(g, M['cab_grey']), (d, M['steel'])]
