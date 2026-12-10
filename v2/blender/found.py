"""Things as the photographs show them: lamps, chairs, fans, mirrors, rugs, clocks, screens.

Modelled from the search photographs of the properties (see REFERENCES.md for what each note was taken from).
Builders return [(Geo, material)] in metres on z = 0, front towards -y, like objects.py.
"""
import math
import random

from mathutils import Matrix, Vector

import bpy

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
        mesh_black=K.material('mesh_black', (.035, .035, .04), .75), leather_white=K.material('leather_white', (.86, .85, .82), .35, tex='fabric_leather_02', tex_scale=0.45, neutral=True, bump=0.3), cloth_cream=K.material('cloth_cream', (.8, .74, .6), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5),
        cloth_orange=K.material('cloth_orange', (.78, .24, .06), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), rope_grey=K.material('rope_grey', (.42, .4, .38), .9), leather_red=K.material('leather_red', (.4, .05, .05), .4, tex='fabric_leather_02', tex_scale=0.45, neutral=True, bump=0.35),
        leather_brown=K.material('leather_brown', (.2, .1, .05), .4, tex='brown_leather', tex_scale=0.5, neutral=True, bump=0.4), gilt_frame=K.material('gilt_frame', (.9, .68, .28), .35, 1.0), frame_white=K.material('frame_white', (.85, .85, .82), .4),
        shade_white=K.material('shade_white', (.92, .9, .84), .8, emit=(1, .9, .74), emit_strength=.55), shade_cream=K.material('shade_cream', (.9, .85, .7), .8, emit=(1, .8, .5), emit_strength=.55), bulb_soft=K.material('bulb_soft', (.9, .9, .88), .4, emit=(1, .95, .86), emit_strength=.8), shade_red=K.material('shade_red', (.5, .05, .04), .8, emit=(1, .1, .05), emit_strength=.6),
        shade_amber=K.material('shade_amber', (.6, .35, .08), .4, emit=(1, .55, .12), emit_strength=.7), shade_green=K.material('shade_green', (.1, .35, .15), .4, emit=(.2, .8, .3), emit_strength=.5),
        shade_blue=K.material('shade_blue', (.1, .15, .5), .7, emit=(.2, .35, 1), emit_strength=.6), glass_blue=K.material('glass_blue', (.03, .08, .45), .08),
        ceramic=K.material('ceramic_white', (.9, .9, .87), .2), blade=K.material('fan_blade', (.03, .03, .035), .5), mirror=K.material('mirror', (.9, .9, .9), .02, 1.0),
        rug_navy=K.material('rug_navy', (.04, .06, .2), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_red=K.material('rug_red', (.45, .05, .05), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_cream=K.material('rug_cream', (.8, .75, .62), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_yellow=K.material('rug_yellow', (.78, .6, .12), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7),
        rug_green=K.material('rug_green', (.12, .38, .2), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_teal=K.material('rug_teal', (.05, .4, .42), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_pink=K.material('rug_pink', (.8, .4, .5), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), rug_black=K.material('rug_black', (.03, .03, .03), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7),
        rug_blue=K.material('rug_blue', (.1, .22, .6), .95, tex='caban', tex_scale=0.3, neutral=True, bump=0.7), clock_face=K.material('clock_face', (.92, .92, .9), .5), lcd_off=K.material('lcd_off', (.5, .55, .5), .3),
        pipe_blue=K.material('pipe_blue', (.55, .7, .78), .45), pipe_cream=K.material('pipe_cream', (.8, .74, .55), .45), cab_blue=K.material('cabinet_blue', (.08, .3, .62), .35), cab_grey=K.material('cabinet_grey', (.5, .52, .53), .4),
        motor_orange=K.material('motor_orange', (.8, .3, .05), .4), drum_orange=K.material('drum_orange', (.85, .32, .04), .4), drum_yellow=K.material('drum_yellow', (.85, .68, .05), .4), rack_orange=K.material('rack_orange', (.85, .35, .05), .5),
        hose_green=K.material('hose_green', (.08, .35, .12), .5), cord_orange=K.material('cord_orange', (.9, .35, .04), .5), bench_yellow=K.material('bench_yellow', (.8, .62, .15), .6), vise_blue=K.material('vise_blue', (.1, .2, .6), .4),
        concrete=K.material('plinth_concrete', (.5, .5, .48), .9), tank_white=K.material('tank_white', (.88, .88, .86), .35), tank_black=K.material('tank_black', (.04, .04, .045), .45),
        plastic_blue=K.material('plastic_blue', (.1, .3, .7), .3), plastic_green=K.material('plastic_green', (.2, .55, .25), .3), amber_glass=K.material('amber_glass', (.35, .16, .03), .1),
        piano_black=K.material('piano_black', (.012, .012, .014), .08), sheeting=K.material('plastic_sheeting', (.8, .83, .85), .3), tape=K.material('masking_tape', (.82, .74, .5), .7), cat_yellow=K.material('cat_yellow', (.9, .6, .03), .4),
        tarp_red=K.material('tarp_red', (.55, .04, .03), .4), tarp_black=K.material('tarp_black', (.03, .03, .03), .45), tarp_orange=K.material('tarp_orange', (.85, .35, .03), .4), pad_brown=K.material('pad_brown', (.3, .16, .08), .5),
        galv=K.material('galvanised', (.62, .64, .65), .45, 1.0), sign_black=K.material('sign_black', (.02, .02, .02), .5), sign_white=K.material('sign_white', (.92, .92, .9), .5), cam_red=K.material('camera_red', (.6, .03, .04), .3),
        nylon_black=K.material('nylon_black', (.035, .035, .04), .7), nylon_navy=K.material('nylon_navy', (.05, .08, .2), .7), nylon_grey=K.material('nylon_grey', (.3, .31, .33), .7), pale_wood=K.material('pale_wood', (.72, .6, .42), .5),
    )
    return M


# ------------------------------------------------------------------ lamps: every one lit
def _shade(r_top, r_bot, h, seg=20):
    """A lampshade open top and bottom, its top at z = 0."""
    return K.lathe(P(r_top, 0).to(r_bot, -h).to(r_bot - .006, -h).to(r_top - .006, 0).to(r_top, 0), seg)


def lamp(M, kind):
    """The lamps in the photographs, by kind. All are on. Each with its harp, finial and socket (lamp_kind)."""
    parts = lamp_kind(M, kind)
    if kind in ('candlestick', 'baluster', 'urn', 'drum', 'blue', 'red_stand'):
        top = {'candlestick': .74, 'baluster': .78, 'urn': .7, 'drum': .56, 'blue': .64, 'red_stand': 1.5}[kind]; r = {'candlestick': .07, 'baluster': .12, 'urn': .13, 'drum': .14, 'blue': .1, 'red_stand': .08}[kind]
        h = K.Geo(); h.merge(O.tube([(-r * .5, 0, top - .14), (-r * .45, 0, top + .02), (0, 0, top + .05), (r * .45, 0, top + .02), (r * .5, 0, top - .14)], [.0025] * 5, 6))
        h.merge(K.lathe(P().to(.009, 0).to(.013, .015).to(.007, .03).to(0, .035), 12), T((0, 0, top + .05))); h.merge(K.lathe(P().to(.017, 0).up(.05).to(0, .05), 14), T((0, 0, top - .2)))
        parts = parts + [(h, M['brass'])]
    return parts


def lamp_kind(M, kind):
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
    """Square rattan armchair (REFERENCES EFTA00002086, 2143; EFTA00002078, 2088, 2843): a woven cane body, honey with
    darker gaps, its arms and back capped with round rattan rolls that run down the front corners to wrapped feet;
    cream box cushions and one bright pillow."""
    import soft_c as SC
    SC.mats(M)
    w, c, p, rl = K.Geo(), K.Geo(), K.Geo(), K.Geo(); W, D = .84, .82; zs, za, zb = .34, .6, .78     # seat deck, arm top, back top
    w.merge(O.rounded_box(W - .04, D - .04, zs - .07, .06, 4), T((0, 0, .07)))                       # the woven skirt
    for sx in (-1, 1): w.merge(O.rounded_box(.11, D - .06, za - zs, .04, 3), T((sx * (W / 2 - .075), -.005, zs)))
    w.merge(O.rounded_box(W - .06, .11, zb - zs, .04, 3), T((0, D / 2 - .075, zs)))
    r = .028                                                                                          # rolls: arm tops, down the front posts, round the back
    for sx in (-1, 1):
        x = sx * (W / 2 - .045)
        rl.merge(SC.tube([(x, -D / 2 + .03, .04), (x, -D / 2 + .03, za - .03), (x, -D / 2 + .05, za + .005), (x, -D / 2 + .1, za + .015), (x, D / 2 - .08, za + .015), (x, D / 2 - .04, za + .04), (x, D / 2 - .035, zb - .03)], r, 12))
        rl.merge(SC.tube([(x, D / 2 - .035, .04), (x, D / 2 - .035, zb - .03)], r, 12))
        for y in (-D / 2 + .03, D / 2 - .035): rl.merge(O.cyl(r * 1.15, .07, 14), T((x, y, 0)))       # wrapped feet
        rl.merge(SC.tube([(x * .985, -D / 2 + .07, za + .012 - .045), (x * .985, D / 2 - .07, za + .012 - .045)], .009, 8, caps=False))   # a binding band under the roll
    rl.merge(SC.tube([(-W / 2 + .045, D / 2 - .035, zb), (-W / 2 + .1, D / 2 - .035, zb + .012), (W / 2 - .1, D / 2 - .035, zb + .012), (W / 2 - .045, D / 2 - .035, zb)], r, 12))
    rl.merge(SC.tube([(-W / 2 + .07, -D / 2 + .025, zs - .02), (W / 2 - .07, -D / 2 + .025, zs - .02)], r * .9, 12))    # the seat's front rail
    rl.merge(SC.tube([(-W / 2 + .07, -D / 2 + .025, .09), (W / 2 - .07, -D / 2 + .025, .09)], r * .8, 12))
    c.merge(SF_cushion(.6, .64, .14, .045), T((0, -.065, zs))); c.merge(SF_cushion(.6, .15, .36, .05), T((0, .23, zs + .12)) @ RX(math.radians(-10)))
    p.merge(SF_cushion(.36, .12, .36, .06, crown=.0), T((.05, .1, zs + .16)) @ RX(math.radians(-18)) @ RZ(.2))
    return [(w, M['rattan']), (rl, M['rattan']), (c, M['cloth_cream']), (p, M[pillow])]


def SF_cushion(w, d, h, r, crown=.08):
    import soft as SF
    return SF.cushion(w, d, h, r=r, crown=crown, n_in=3, n_arc=2, belly=.004)


@O.variable(6)
def club_chair(M, mat='cloth_cream', rolled=True):
    """Deep upholstered armchair: rolled arms in cream, square in orange. A crowned, piped seat cushion, a loose back
    cushion, turned or block feet. Its versions are the other armchairs the photographs show: a round swivel tub chair
    with a barrel back (cream, EFTA00000212; coral, EFTA00000151), a bergere with a carved gilt frame and pink or cream
    upholstery (EFTA00000151, 690), a dark brown button-tufted leather club chair on turned feet (EFTA00001067), a white
    leather cube chair (EFTA00000053), and a leopard-print armchair with gilt trim (EFTA00001037). Every form keeps its
    arms at 0.62 m and its back under 0.92 m so they stack in threes as the store room has them."""
    import soft as SF, soft_c as SC
    SC.mats(M)
    form = K.pick('club', 'tub', 'bergere', 'leather', 'cube', 'club') if rolled else K.pick('club', 'tub', 'leopard', 'club', 'leather', 'bergere')
    if form == 'tub': return _tub_chair(M, 'cloth_coral' if mat == 'cloth_orange' else mat)
    if form == 'bergere': return _bergere(M, 'cloth_peach' if mat != 'cloth_cream' else K.pick('cloth_peach', 'cloth_cream'))
    if form == 'cube': return _cube_chair(M)
    leather = form == 'leather'; mat = 'leather_brown' if leather else 'leopard' if form == 'leopard' else mat; rolled = rolled and not leather and form != 'leopard'
    g, f, p = K.Geo(), K.Geo(), K.Geo(); lz = K.pick(.07, .09, .06) if form == 'club' else .08
    g.merge(SF.cushion(.92, .9, .3, r=.05, n_in=3, n_arc=2, belly=.006), T((0, 0, lz)))
    g.merge(SF.cushion(.9, .46, .24, r=.08, crown=0, n_in=3, n_arc=2, bottom=False), T((0, .45, lz + .29)) @ RX(math.pi / 2 - math.radians(6)))
    for sx in (-1, 1):
        if rolled or leather:
            g.merge(SF.cushion(.24, .88, .26, r=.11, belly=.012, n_in=2, n_arc=3, bottom=False), T((sx * .34, 0, lz + .28)))
        else: g.merge(SF.cushion(.2, .89, .26, r=.03, n_in=2, n_arc=2, bottom=False), T((sx * .355, 0, lz + .28)))
    iw = .92 - 2 * (.22 if (rolled or leather) else .2)
    g.merge(SF.cushion(iw, .64, .15, r=.05, crown=.07, belly=.005, n_in=3, n_arc=2, bottom=False), T((0, -.12, lz + .29)))
    p.merge(SF.piped(iw, .64, .15, .05, (.05, .1), .006), T((0, -.12, lz + .29)))
    if leather: g.merge(SF.cushion(iw - .02, .5, .15, r=.06, crown=.06, tufts=(3, 3), tuft=.02, belly=.008, n_in=3, n_arc=2, bottom=False), T((0, .2, lz + .58)) @ RX(math.radians(80)))   # button-tufted
    else: g.merge(SF.cushion(iw - .02, .5, .17, r=.07, crown=.1, belly=.01, n_in=3, n_arc=2, bottom=False), T((0, .2, lz + .58)) @ RX(math.radians(80)))
    leg = 'turned' if leather else 'block' if form == 'leopard' else K.pick('turned', 'block', 'bun')
    for sx in (-1, 1):
        for sy in (-1, 1):
            if leg == 'block': f.box(sx * .38 - .025, sx * .38 + .025, sy * .36 - .025, sy * .36 + .025, 0, lz)
            else: f.merge(SF.turned_leg(lz, .028, 2 if leg == 'bun' else 1 if leather else 0), T((sx * .38, sy * .36, 0)))
    nails = K.Geo()
    if leather:                                    # brass nailheads round the rolled arm fronts
        for sx in (-1, 1):
            for k in range(9): a = k / 8 * math.pi; nails.merge(O.cyl(.0065, .005, 8), T((sx * .34 + math.cos(a) * .095, -.44, lz + .41 + math.sin(a) * .095)) @ RX(math.pi / 2))
    if form == 'leopard':                          # gilt trim: a cord round the base and the arm fronts, gilt feet
        p2 = K.Geo(); p2.merge(SF.piped(.92, .9, .3, .05, (.012,), .008), T((0, 0, lz)))
        for sx in (-1, 1): p2.merge(SC.tube([(sx * .355 - .1 * sx, -.448, lz + .29), (sx * .355 - .1 * sx, -.448, lz + .52), (sx * .355, -.448, lz + .54), (sx * .355 + .09 * sx, -.448, lz + .52), (sx * .355 + .09 * sx, -.448, lz + .29)], .007, 8))
        return [(g, M[mat]), (f, M['gilt_frame']), (p, M[mat]), (p2, M['gilt_frame'])]
    return [(g, M[mat]), (f, M['phone_dark'] if leg == 'block' else M['dark_wood']), (p, M[mat]), (K.Geo(), M[mat])] if not leather else [(g, M[mat]), (f, M['dark_wood']), (p, M[mat]), (nails, M['brass'])]


def _tub_chair(M, mat):
    """A round swivel tub chair: a barrel back wrapping a deep round seat, higher at the back, a skirted base on a disc."""
    import soft as SF, soft_c as SC
    g, b = K.Geo(), K.Geo(); R0, R1 = .3, .44; rings = []; n = 30; a0, a1 = math.radians(-128), math.radians(128)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; ang = math.pi / 2 + a; c, s = math.cos(ang), math.sin(ang)
        top = .6 + .2 * max(0.0, math.cos(a)) ** 2; end = min(1.0, min(i, n - i) / 3); top = .4 + (top - .4) * (.55 + .45 * math.sin(end * math.pi / 2))
        sec = []
        for k in range(13):                         # cross-section: inner face up, a rounded roll over the top, outer face down
            q = k / 12 * math.pi; rr = (R0 + R1) / 2 - math.cos(q) * (R1 - R0) / 2; zz = top - (R1 - R0) / 2 + math.sin(q) * (R1 - R0) / 2
            sec.append((rr, zz))
        sec = [(R0, .3)] + sec + [(R1 - .006, .12)]
        rings.append([(c * rr, s * rr, zz) for rr, zz in sec] + [(c * (R0 + R1) / 2, s * (R0 + R1) / 2, .12)])
    g.merge(SC.skin(rings))
    g.merge(SC.lathe([(0, .3), (.4, .3), (.43, .29), (.44, .26), (.44, .08), (.43, .065), (.4, .06), (0, .06)], 36))      # the round skirted body
    g.merge(SF.cushion(.6, .6, .15, r=.27, crown=.08, n_in=2, n_arc=4, belly=.005), T((0, -.06, .3)))
    b.merge(SC.lathe([(0, 0), (.3, 0), (.3, .02), (.06, .03), (.06, .06), (0, .06)], 28))
    return [(g, M[mat]), (b, M['chrome'] if K.chance(.5) else M['phone_dark'])]


def _bergere(M, mat):
    """A bergere: a carved gilt frame showing on the seat rail, the arm supports and the cabriole legs; an upholstered
    seat, padded arm rests and a back panel in a gilt surround."""
    import soft as SF, soft_c as SC
    fr, up = K.Geo(), K.Geo(); W, D, zs = .74, .72, .4
    for sx in (-1, 1):
        for sy in (-1, 1):                         # cabriole legs: out at the knee, in at the ankle, a scroll foot
            x, y = sx * (W / 2 - .05), sy * (D / 2 - .05)
            fr.merge(SC.tube([(x + sx * .02, y + sy * .02, 0), (x + sx * .005, y + sy * .005, .06), (x - sx * .005, y - sy * .005, .16), (x + sx * .012, y + sy * .012, .28), (x + sx * .01, y + sy * .01, zs - .06)], [.016, .014, .016, .024, .026], 10))
    fr.merge(SC.tube(SC_rrect_loop(W - .06, D - .06, .08, zs - .05), .028, 10, closed=True, caps=False))     # the seat rail, moulded
    fr.merge(SC.tube(SC_rrect_loop(W - .07, D - .07, .08, zs - .09), .012, 8, closed=True, caps=False))
    up.merge(SF.cushion(W - .1, D - .12, .13, r=.04, crown=.12, n_in=3, n_arc=2, belly=.006), T((0, -.02, zs - .06)))
    for sx in (-1, 1):                              # arms: a gilt support curving up from the front leg, a padded rest, back to the stile
        x = sx * (W / 2 - .04)
        fr.merge(SC.tube([(x, -D / 2 + .06, zs - .04), (x + sx * .005, -D / 2 + .05, zs + .08), (x + sx * .02, -D / 2 + .07, .58), (x + sx * .01, -D / 2 + .12, .61), (x, -.05, .6), (x, D / 2 - .1, .6), (x * .97, D / 2 - .05, .64)], .018, 10))
        up.merge(SF.cushion(.07, .38, .04, r=.017, crown=.2, n_in=2, n_arc=2), T((x, -.02, .605)))
        up.merge(SF.cushion(.03, .46, .2, r=.012, n_in=2, n_arc=2), T((x * .96, .02, zs + .02)))
    back = [(math.sin(t) * (W / 2 - .06), D / 2 - .05 - .03 * math.cos(t), .45 + .4 * (.5 + .5 * math.cos(t)) ** .5 if False else 0) for t in []]
    pts = []; n = 26
    for i in range(n):                              # the back frame: a squared arch, gilt, carved top rail with a crest
        t = i / n * math.tau; x = math.cos(t) * (W / 2 - .07); z = .63 + math.sin(t) * .25; z = max(z, .45)
        if math.sin(t) > 0: z = .63 + .2 * math.sin(t) ** .6 + .03 * math.cos(t * 1) ** 8
        pts.append((x, D / 2 - .05, min(z, .9)))
    fr.merge(SC.tube(pts, .02, 10, closed=True, caps=False)); fr.merge(SC.lathe([(0, 0), (.025, .01), (.02, .04), (0, .055)], 12), T((0, D / 2 - .05, .85)))
    for sx in (-1, 1): fr.merge(SC.tube([(sx * (W / 2 - .07), D / 2 - .05, zs - .05), (sx * (W / 2 - .07), D / 2 - .05, .63)], .02, 10))
    bp = SF.cushion(W - .2, .32, .07, r=.03, crown=.15, n_in=3, n_arc=2); up.merge(bp, T((0, D / 2 - .03, .63)) @ RX(math.pi / 2 - math.radians(8)) @ T((0, 0, -.035)))
    return [(fr, M['gilt_frame']), (up, M[mat])]


def SC_rrect_loop(w, d, r, z):
    import soft as SF
    return SF.rrect(w, d, r, z, 3)


def _cube_chair(M):
    """A white leather cube chair: arms and back one height, a deep cushion, on a recessed plinth."""
    import soft as SF
    g, b = K.Geo(), K.Geo(); W, D = .8, .8
    g.merge(SF.cushion(W, D, .3, r=.04, n_in=3, n_arc=2, belly=.004), T((0, 0, .04)))
    for sx in (-1, 1): g.merge(SF.cushion(.15, D - .15, .3, r=.04, n_in=2, n_arc=2, bottom=False), T((sx * (W / 2 - .075), -.075, .32)))
    g.merge(SF.cushion(W, .15, .3, r=.04, n_in=2, n_arc=2, bottom=False), T((0, D / 2 - .075, .32)))
    g.merge(SF.cushion(W - .3, D - .17, .14, r=.04, crown=.08, n_in=3, n_arc=2, bottom=False), T((0, -.08, .32)))
    b.box(-W / 2 + .04, W / 2 - .04, -D / 2 + .04, D / 2 - .04, 0, .045)
    return [(g, M['leather_white']), (b, M['phone_dark'])]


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
    return [(s, M['leather_red']), (w, M['dark_wood']), (b, M['leather_brown'])]


def footstool(M):
    """One of the pair of buttoned footstools at a bed's foot."""
    s, w = K.Geo(), K.Geo(); s.merge(O.rounded_box(.52, .4, .16, .05, 3), T((0, 0, .2))); w.box(-.24, .24, -.18, .18, .14, .2)
    for sx in (-1, 1):
        for sy in (-1, 1): w.merge(O.cyl(.022, .14, 6), T((sx * .21, sy * .15, 0)))
    return [(s, M['book_green']), (w, M['brass'])]


# ------------------------------------------------------------------ fans
def pedestal_fan_stand(M, mat='phone_dark'):
    """The stand of a pedestal fan, black or white (EFTA00000306 'a tall, white standing fan', 1130); the head is a
    separate piece so the page can turn it."""
    return [(K.lathe(P().to(.22, 0).up(.02).to(.05, .04).to(.022, .06).up(.56).to(.017, .64).up(.5).to(0, 1.14), 28), M[mat])]


FAN_HEAD_Z = 1.16


def pedestal_fan_head(M, mat='phone_dark'):
    """Wire guard, motor, hub and blades, facing -y, its neck at the origin: a guard of 36 radial wires front and back
    and three rings, a badge at the centre, which is what makes a fan read as a fan from across a room."""
    import soft_c as SC
    g, bl, bd = K.Geo(), K.Geo(), K.Geo(); R = .23
    g.merge(O.cyl(.03, .09, 14)); g.merge(SC.lathe([(0, 0), (.06, .0), (.075, .04), (.072, .12), (.05, .15), (0, .155)], 24), T((0, .02, .1)) @ RX(-math.pi / 2))
    def ring(y, r, rad=.004):
        pts = [(r * math.cos(i * math.tau / 48), y, .1 + r * math.sin(i * math.tau / 48)) for i in range(49)]
        return SC.tube(pts[:-1], rad, 8, closed=True, caps=False) if rad > .005 else _wire(pts, rad)
    g.merge(ring(-.1, R, .007)); g.merge(ring(-.165, R * .62, .003)); g.merge(ring(-.185, R * .3, .003)); g.merge(ring(-.04, R * .75, .003)); g.merge(ring(.0, R * .45, .003))
    for i in range(36):
        u = i * math.tau / 36; cx, sz = math.cos(u), math.sin(u)
        g.merge(_wire([(.045 * cx, -.19, .1 + .045 * sz), (R * .62 * cx, -.165, .1 + R * .62 * sz), (R * .95 * cx, -.12, .1 + R * .95 * sz), (R * cx, -.1, .1 + R * sz),
                       (R * .75 * cx, -.04, .1 + R * .75 * sz), (.06 * cx, .01, .1 + .06 * sz)], .0018))
    bd.merge(O.cyl(.045, .008, 20), T((0, -.19, .1)) @ RX(math.pi / 2))
    for i in range(3):
        u = i * math.tau / 3 + .3; B = T((0, -.1, .1)) @ RY(u) @ RX(math.radians(18))
        bl.merge(K.Geo().add([(0, 0, .03), (.07, 0, .1), (.085, 0, .19), (.02, 0, .205), (-.05, 0, .16), (-.04, 0, .06)], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)]), B)
    bl.merge(O.cyl(.04, .03, 16), T((0, -.085, .1)) @ RX(math.pi / 2))
    return [(g, M[mat]), (bl, M['blade'] if mat == 'phone_dark' else M['white_enamel']), (bd, M['chrome'])]


def _wire(pts, r):
    """A thin wire as two crossed ribbons: reads as a round wire at a guard's scale for a tenth of a tube's triangles,
    and has no hard edges for the finish to bevel."""
    g = K.Geo(); P_ = [Vector(p) for p in pts]; n = len(P_)
    for k in range(2):
        vs = []
        for i, p in enumerate(P_):
            t = (P_[min(i + 1, n - 1)] - P_[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1)) if k == 0 else Vector((1, 0, 0)))
            if u.length < 1e-4: u = t.cross(Vector((0, 1, 0)))
            u.normalize(); vs += [tuple(p + u * r), tuple(p - u * r)]
        o = len(g.v); g.v.extend(vs); g.f.extend((o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2) for i in range(n - 1))
    return g


def tower_fan(M):
    """A white tower fan: a rounded column with a grille slot down its front, on a round base (REFERENCES)."""
    import soft as SF
    g, d = K.Geo(), K.Geo()
    g.merge(SF.cushion(.2, .2, .92, r=.07, n_in=2, n_arc=3), T((0, 0, .06))); g.merge(O.cyl(.17, .05, 32))
    d.merge(SF.slats(.075, .7, 28, .004, .002), T((0, -.101, .5)))
    d.box(-.04, .04, -.102, -.1, .14, .15); d.box(-.04, .04, -.102, -.1, .85, .86)
    return [(g, M['white_enamel']), (d, M['phone_dark'])]


def drum_fan(M):
    """A black industrial drum fan in a steel cage, tilting on a U-frame stand with wheels (EFTA00002727; the plant room)."""
    import soft_c as SC
    g, w, bl = K.Geo(), K.Geo(), K.Geo(); R, c = .32, Vector((0, 0, .5))
    Mh = T(c) @ RX(math.radians(-8))
    g.merge(SC.lathe([(R, -.12), (R + .012, -.12), (R + .012, .14), (R, .14)], 40), Mh @ RX(math.pi / 2))   # the drum's shell
    for y in (-.13, .15):
        for rr in (R * .33, R * .66): g.merge(SC.tube([(rr * math.cos(i * math.tau / 40), 0, rr * math.sin(i * math.tau / 40)) for i in range(40)], .003, 5, closed=True, caps=False), Mh @ T((0, y, 0)))
        for i in range(24):
            u = i * math.tau / 24; g.merge(O.tube([(.04 * math.cos(u), 0, .04 * math.sin(u)), (R * math.cos(u), 0, R * math.sin(u))], [.0025] * 2, 3), Mh @ T((0, y, 0)))
    g.merge(SC.lathe([(0, 0), (.1, 0), (.11, .05), (.08, .18), (0, .2)], 24), Mh @ T((0, .14, 0)) @ RX(-math.pi / 2))   # the motor behind
    for i in range(3):
        u = i * math.tau / 3; bl.merge(K.Geo().add([(.04, 0, -.03), (R * .9, 0, -.09), (R * .92, 0, .09), (.04, 0, .03)], [(0, 1, 2, 3), (3, 2, 1, 0)]), Mh @ RY(u) @ RZ(.3))
    for sx in (-1, 1):                                   # the U-frame and its feet
        g.merge(SC.tube([(sx * (R + .05), 0, .5), (sx * (R + .05), 0, .08), (sx * (R + .05), .2, .04), (sx * (R + .05), -.2, .04)], .014, 10))
        w.merge(O.cyl(.04, .03, 16), T((sx * (R + .05) - .015, .22, .04)) @ RY(math.pi / 2))
    g.merge(SC.tube([(-(R + .05), 0, .08), (R + .05, 0, .08)], .014, 10)); g.merge(SC.tube([(-(R + .05), 0, .5), (-(R + .05), .0, .9), (R + .05, 0, .9), (R + .05, 0, .5)], .012, 10))
    return [(g, M['phone_dark']), (bl, M['blade']), (w, M['black'])]


def ceiling_fan_mount(M, mat='bronze_dark'):
    """Downrod and motor of a ceiling fan, hanging from the origin: a canopy, the rod, a dark bronze motor housing
    domed below (REFERENCES: five dark blades, a dark motor), or white."""
    import soft_c as SC
    SC.mats(M)
    g = K.Geo(); g.merge(K.lathe(P().to(.07, 0).to(.065, -.04).to(.014, -.055).to(.014, -.38).to(.03, -.39).to(.1, -.41).to(.105, -.47).to(.09, -.5).to(.05, -.54).to(0, -.56), 28))
    return [(g, M[mat])]


FAN_DROP = .5


def ceiling_fan_blades(M, n=5, mat='wood_espresso'):
    """The blades, flat about the origin; the page spins them. Five dark walnut blades, or three white ones."""
    import soft_c as SC
    SC.mats(M)
    g, h = K.Geo(), K.Geo()
    for i in range(n):
        B = RZ(i * math.tau / n) @ RX(math.radians(10)); g.merge(O.rounded_box(.5, .13, .01, .05, 3), B @ T((.41, 0, -.005)) @ RZ(math.pi / 2) if False else B @ T((.41, 0, -.005))); h.merge(K.Geo().box(.08, .2, -.02, .02, -.006, .006), B)
    h.merge(O.cyl(.09, .03, 28), T((0, 0, -.015)))
    return [(g, M[mat]), (h, M['bronze_dark'] if mat != 'white_enamel' else M['white_enamel'])]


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
    """A round wall clock, its hands taken off: a smooth rim, black numerals round the face (EFTA00003023), minute
    ticks. rim 'ornate': a square gilt frame with carved corners round the round face (EFTA00000462)."""
    f = K.lathe(P().to(r, 0).to(0, .001), 64); tk = K.Geo(); orn = rim == 'ornate'
    rm = K.lathe(P(r, -.03).to(r + .018, -.03).to(r + .022, -.01).to(r + .018, .012).to(r, .012), 64) if not orn else K.Geo()
    if orn:                                                  # the gilt frame: a moulded square, a boss at each corner, a crest on top
        import soft_c as SC
        q = r + .06; rm.merge(SC.tube([(-q, -q, -.01), (q, -q, -.01), (q, q, -.01), (-q, q, -.01)], .025, 10, closed=True, caps=False)); rm.box(-q, q, -q, q, -.035, -.02)
        for sx in (-1, 1):
            for sy in (-1, 1): rm.merge(K.lathe(P().to(.035, 0).to(.03, .02).to(0, .03), 20), T((sx * q, sy * q, 0)))
        rm.merge(SC.tube([(-.08, q + .01, -.01), (-.04, q + .07, -.01), (0, q + .05, -.01), (.04, q + .07, -.01), (.08, q + .01, -.01)], .015, 10))
        rm.merge(SC.tube([(r * math.cos(a * math.tau / 48), r * math.sin(a * math.tau / 48), .0) for a in range(48)], .01, 8, closed=True, caps=False))
    for i in range(60):
        if i % 5: tk.merge(K.Geo().box(-.0012, .0012, r * .9, r * .95, 0, .0015), RZ(i * math.tau / 60))
    for i in range(12):
        n_ = text_geo(str(12 if i == 0 else i), r * .17); a = math.pi / 2 - i * math.tau / 12
        tk.merge(n_, T((math.cos(a) * r * .76, math.sin(a) * r * .76, .0015)))
    tk.merge(O.cyl(.008, .004, 12)); X = T((0, -.03, r + .018)) @ RX(math.pi / 2)
    return [(K.Geo().merge(f, X), M['clock_face']), (K.Geo().merge(rm, X), M['gilt_frame' if orn else rim]), (K.Geo().merge(tk, X @ T((0, 0, .001))), M['ink'])]


def digital_clock(M):
    """The wall clock with a blank display."""
    g, d = K.Geo(), K.Geo(); g.box(-.19, .19, -.03, 0, 0, .15); d.box(-.17, .17, -.032, -.03, .02, .13)
    return [(g, M['frame_white']), (d, M['lcd_off'])]


# ------------------------------------------------------------------ screens
@O.variable(2)
def flat_screen(M, w=1.1, stand=True, face='screen'):
    """A flat black television, off: on its console, or bare for a wall. A thin bezel, the deeper back that holds its
    works, a standby light."""
    g, s, b, l = K.Geo(), K.Geo(), K.Geo(), K.Geo(); h = w * .58
    if stand:
        b.merge(O.rounded_box(w * 1.24, .44, .48, .01, 2)); b.box(-w * .6, w * .6, -.222, -.218, .06, .44)
        g.merge(O.rounded_box(.36, .2, .015, .02, 3), T((0, 0, .48))); g.box(-.03, .03, -.015, .015, .495, .6); z = .58
    else: z = 0
    g.merge(K.Geo().merge(O.rounded_box(w, h, .012, .006, 2), RX(math.pi / 2) @ T((0, h / 2, 0))), T((0, -.008, z)))
    g.merge(K.Geo().merge(O.rounded_box(w * K.pick(.8, .7), h * .75, .035, .03, 3), RX(math.pi / 2) @ T((0, h * .375, 0))), T((0, .035, z + h * .12)))
    s.box(-w / 2 + .008, w / 2 - .008, -.0215, -.02, z + .008, z + h - .02)
    l.box(w / 2 - .06, w / 2 - .055, -.022, -.02, z + .004, z + .007)
    return [(g, M['phone_dark']), (s, M[face]), (b, M['wood_dark']), (l, M['led'])]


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
    """A hose or a cord coiled on a wall hook: back to the wall (y = 0), hanging below the origin. The gauge and the
    ends say what it is: a 19 mm green garden hose with brass couplings (EFTA00002718), a 9 mm orange extension cord
    with a moulded plug and socket, black and white cables of 6-7 mm with a plug or a power brick (EFTA00001996,
    2900), a red cord. The turns hang over the hook as loose teardrops, each a little different, the ends trailing."""
    import random, soft_c as SC
    rr = random.Random(__import__('zlib').crc32(mat.encode()))
    kind = {'hose_green': 'hose', 'cord_orange': 'cord', 'black': 'cable', 'ceramic': 'usb', 'plastic_red': 'cord', 'plastic_blue': 'cable'}.get(mat, 'cable')
    gauge = dict(hose=.0095, cord=.0045, cable=.0036, usb=.003)[kind]; n = dict(hose=4, cord=5, cable=6, usb=7)[kind]
    R0 = dict(hose=r, cord=r * .92, cable=r * .85, usb=r * .7)[kind]
    g, h, e = K.Geo(), K.Geo(), K.Geo(); per = 48 if kind == 'hose' else 40; pts = []; y0 = -.035; dy = gauge * 2.3
    turn_R = [R0 * rr.uniform(.9, 1.08) for _ in range(n + 1)]; turn_x = [rr.uniform(-.02, .02) for _ in range(n + 1)]; turn_s = [rr.uniform(-.02, .03) for _ in range(n + 1)]
    for i in range(n * per + 1):
        s_ = i / per; k = min(int(s_), n - 1); f = s_ - int(s_) if s_ < n else 1.0; phi = f * math.tau
        R = turn_R[k] + (turn_R[k + 1] - turn_R[k]) * f; ox = turn_x[k] + (turn_x[k + 1] - turn_x[k]) * f; sw = turn_s[k] + (turn_s[k + 1] - turn_s[k]) * f
        wid = .5 + .5 * (1 - math.cos(phi)) / 2                       # a teardrop: pinched where it hangs over the hook, full at the bottom
        x = R * math.sin(phi) * wid + ox * (1 - math.cos(phi)) / 2; z = -R * (1 - math.cos(phi)) - .012
        y = y0 - dy * s_ - sw * (1 - math.cos(phi)) / 2                   # the turns lie along the hook; their bottoms swing a little
        pts.append((x, y, z))
    g.merge(SC.tube(pts, gauge, 10 if kind == 'hose' else 8, caps=False))
    ends = []
    for side, base in ((-1, pts[0]), (1, pts[-1])):                    # both ends trail down from the top of the coil
        a = Vector(base); drop = rr.uniform(.18, .34) if side > 0 else rr.uniform(.1, .2); tail = []
        for j in range(16):
            t = j / 15; tail.append(tuple(a + Vector((side * (.03 + .05 * t), -.005 * t, -drop * t ** 1.2 - .004 * math.sin(t * math.pi)))))
        g.merge(SC.tube(tail, gauge, 10 if kind == 'hose' else 8, caps=False)); ends.append((Vector(tail[-1]), (Vector(tail[-1]) - Vector(tail[-3])).normalized()))
    for (p_, d), which in zip(ends, ('a', 'b')):
        M_ = T(p_) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if kind == 'hose':                                              # brass couplings: a knurled female nut, a male thread
            e.merge(SC.lathe([(0, 0), (gauge * 1.15, 0), (gauge * 1.15, .012), (.017, .014), (.017, .04), (.012, .044), (0, .044)], 12), M_ @ T((0, 0, -.004)))
        elif kind == 'usb':                                             # a white power brick, and a small plug
            if which == 'b': h.merge(O.rounded_box(.046, .03, .05, .008, 3), M_ @ T((0, 0, .004)))
            else: h.merge(O.rounded_box(.012, .008, .028, .003, 2), M_)
        else:                                                           # a moulded plug with its prongs; the cord's far end a socket
            h.merge(O.rounded_box(.034 if kind == 'cord' else .026, .022 if kind == 'cord' else .016, .045, .008, 3), M_)
            if which == 'b' or kind != 'cord':
                for sx in (-1, 1): e.merge(K.Geo().box(sx * .0063 - .001, sx * .0063 + .001, -.0035, .0035, .044, .062), M_)
    endm = M['brass'] if kind == 'hose' else M['steel']
    plug = M[mat] if kind in ('cord', 'usb') else M['black']
    hook = K.Geo().merge(O.tube([(0, 0, 0), (0, -.18, 0), (0, -.2, .045)], [.008] * 3, 8)); hook.box(-.03, .03, -.006, 0, -.05, .05)     # the hook and its plate
    return [(g, M[mat]), (h, plug), (e, endm), (hook, M['steel'])]


HOSES = ('black', 'ceramic', 'cord_orange', 'black', 'ceramic', 'hose_green', 'black', 'cord_orange', 'plastic_red', 'ceramic')   # black and white cables most, orange cords, a green hose, a red cord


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


@O.variable(2)
def split_ac(M):
    """The white air-conditioner head on a wall: its rounded case, the louvre across the outlet, the intake grille on top,
    a small dark display. Back at y = 0."""
    import soft as SF
    g, d = K.Geo(), K.Geo(); w = K.pick(.85, .95)
    g.merge(K.Geo().merge(SF.cushion(w, .28, .2, r=.06, n_in=3, n_arc=3), RX(math.pi / 2)), T((0, 0, 0)))          # the case spans z -.14 to .14: the details sit on it, none floats
    d.merge(K.Geo().merge(SF.cushion(w - .1, .045, .012, r=.005, n_in=2, n_arc=1), RX(math.radians(25))), T((0, -.185, -.1)))
    d.box(-w / 2 + .04, w / 2 - .04, -.19, -.17, -.125, -.115); g.merge(SF.slats(w - .1, .14, 12, .004, .003), T((0, -.1, .1395)) @ RX(-math.pi / 2))
    d.box(w / 2 - .14, w / 2 - .08, -.2005, -.199, .09, .11)
    return [(g, M['ceramic']), (d, M['cab_grey'])]


@O.variable(2)
def switchgear(M, mat='cab_grey'):
    """One section of a switchgear line-up: a steel cabinet with a door, meters, a handle, vents at the foot. Front to -y."""
    import soft as SF
    g, d, k = K.Geo(), K.Geo(), K.Geo(); g.box(-.3, .3, -.3, .3, 0, 2.0); g.box(-.31, .31, -.31, .31, 0, .08)
    d.merge(SF.drawer_front(.56, 1.85, .012), T((0, -.3, .11)))
    for x in (-.13, .13): k.box(x - .07, x + .07, -.318, -.312, 1.55, 1.7); k.merge(O.cyl(.05, .004, 20), T((x, -.318, 1.625)) @ O.RX(math.pi / 2))
    k.box(-.2, .2, -.318, -.312, 1.3, 1.36); k.merge(SF.bar_pull(.16, .008, .03), T((.21, -.312, 1.0)) @ RY(math.pi / 2)); k.merge(SF.slats(.4, .2, 7), T((0, -.312, .3)))
    for i in range(K.pick(3, 5)): k.merge(SF.knob(.012, .015), T((-.15 + i * .07, -.312, 1.2)))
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
    if kind in ('storage', 'storage_black'):   # a large polyethylene storage tank, ribbed, with a manway
        g.merge(K.lathe(P().to(.72, 0).up(.5).to(.75, .53).to(.72, .56).up(.5).to(.75, 1.09).to(.72, 1.12).up(.45).to(.5, 1.8).to(.2, 1.88).to(0, 1.88), 20)); s.merge(O.cyl(.2, .08, 12), T((0, 0, 1.8801))); s.merge(O.cyl(.04, .14, 8), T((.5, 0, .2)) @ RY(math.pi / 2) @ T((0, 0, .22)))
        return [(g, M['tank_white' if kind == 'storage' else 'tank_black']), (s, M['cab_grey'])]
    if kind in ('gas_green', 'gas_grey', 'gas_red'):   # gas cylinder with its cap
        g.merge(K.lathe(P().to(.115, 0).up(1.2).to(.09, 1.3).to(.04, 1.36).to(0, 1.36), 12)); s.merge(K.lathe(P().to(.05, 1.36).up(.1).to(.03, 1.5).to(0, 1.5), 8))
        return [(g, M[dict(gas_green='hose_green', gas_grey='cab_grey', gas_red='red')[kind]]), (s, M['phone_dark'])]
    raise KeyError(kind)


TANKS = ('pressure', 'filter', 'heater', 'gas_green', 'gas_grey', 'gas_red', 'storage', 'storage_black')
TANK_R = dict(pressure=.32, filter=.42, heater=.29, gas_green=.13, gas_grey=.13, gas_red=.13, storage=.75, storage_black=.75)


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


@O.variable(3)
def toolbox(M, mat='red'):
    """A steel toolbox: its lid on two hinges, the latch, the folding handle; or a chest of drawers for tools."""
    import soft as SF
    g, h = K.Geo(), K.Geo(); kind = K.pick('box', 'chest', 'box')
    if kind == 'chest':
        g.merge(O.rounded_box(.5, .3, .36, .008, 2))
        for i in range(4): z = .03 + i * .075; g.merge(SF.drawer_front(.46, .075, .008), T((0, -.15, z))); h.merge(SF.bar_pull(.3, .004, .012), T((0, -.158, z + .04)))
        g.merge(O.rounded_box(.5, .3, .05, .01, 2), T((0, 0, .36))); h.merge(O.tube([(-.12, 0, .41), (-.1, 0, .44), (.1, 0, .44), (.12, 0, .41)], [.008] * 4, 8))
        return [(g, M[mat]), (h, M['chrome'])]
    g.merge(O.rounded_box(.48, .22, .17, .01, 2)); g.merge(O.rounded_box(.48, .2, .04, .012, 2), T((0, .005, .17))); g.box(-.24, .24, -.112, -.108, .165, .172)
    for sx in (-1, 1): h.box(sx * .17 - .025, sx * .17 + .025, -.116, -.108, .13, .2); h.merge(O.cyl(.01, .05, 10), T((sx * .15, .11, .2)) @ RY(math.pi / 2))
    h.merge(O.tube([(-.1, 0, .21), (-.1, 0, .24), (-.06, 0, .26), (.06, 0, .26), (.1, 0, .24), (.1, 0, .21)], [.008] * 6, 8)); h.merge(O.tube([(-.05, 0, .262), (.05, 0, .262)], [.014, .014], 10))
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


@O.variable(3)
def workbench(M):
    """The yellow timber bench with a blue vise; or a bench on olive-green steel drawer cabinets with a worn off-white
    top and the vise on its corner (EFTA00002292, 2301); or a yellow bench with a dark green top and white stencilled
    lettering (EFTA00002622, 2624)."""
    import soft as SF, soft_c as SC
    SC.mats(M)
    form = K.pick('timber', 'olive', 'green_top')
    if form == 'olive':
        g, v, s, c, h = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
        g.merge(O.rounded_box(1.5, .7, .045, .01, 2), T((0, 0, .855)))
        for x0 in (-.72, .14):                              # two steel cabinets of drawers under the top
            c.box(x0, x0 + .58, -.32, .32, .06, .855)
            for i in range(4): z = .08 + i * .19; c.merge(SF.drawer_front(.56, .19, .012), T((x0 + .29, -.32, z))); h.merge(SF.bar_pull(.2, .006, .02), T((x0 + .29, -.335, z + .15)))
            for sx in (x0 + .05, x0 + .53):
                for sy in (-.27, .27): h.merge(O.cyl(.03, .06, 12), T((sx, sy, 0)))
        v.box(.38, .58, -.34, -.14, .9, .96); v.box(.42, .54, -.36, -.3, .96, 1.08); v.box(.42, .54, -.2, -.14, .96, 1.08); s.merge(O.tube([(.48, -.46, 1.0), (.48, -.3, 1.0)], [.01, .01], 5))
        return [(g, M['white_enamel']), (c, M['olive_steel']), (h, M['steel']), (v, M['vise_blue']), (s, M['steel'])]
    g, v, s = K.Geo(), K.Geo(), K.Geo(); g.box(-.75, .75, -.35, .35, .84, .9) if form == 'timber' else None; g.box(-.7, .7, -.3, .3, .2, .23)
    tp = K.Geo()
    if form == 'green_top':
        tp.box(-.75, .75, -.35, .35, .84, .9); lt = K.Geo()
        for i in range(7): lt.box(-.45 + i * .1, -.45 + i * .1 + .06, -.352, -.35, .855, .885)     # stencilled lettering on the top's edge
        g.merge(K.Geo())
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .68 - .04, sx * .68 + .04, sy * .28 - .04, sy * .28 + .04, 0, .84)
    v.box(.38, .58, -.34, -.14, .9, .96); v.box(.42, .54, -.36, -.3, .96, 1.08); v.box(.42, .54, -.2, -.14, .96, 1.08); s.merge(O.tube([(.48, -.46, 1.0), (.48, -.3, 1.0)], [.01, .01], 5)); s.merge(O.tube([(.4, -.46, 1.0), (.56, -.46, 1.0)], [.006, .006], 4))
    if form == 'green_top': return [(g, M['bench_yellow']), (v, M['vise_blue']), (s, M['steel']), (tp, M['olive_dark']), (lt, M['sign_white'])]
    return [(g, M['bench_yellow']), (v, M['vise_blue']), (s, M['steel'])]


@O.variable(6)
def breaker_panel(M):
    """A breaker panel on a wall: its hinged door on a piano hinge, the latch, a card holder, four corner screws and a
    yellow and black warning label; grey most, white, beige, or bright blue enamel (EFTA00000448, 2917, 2949). Some
    stand open, the two columns of black breakers showing (EFTA00002949), and some carry red and yellow switches
    (EFTA00002361). Back at y = 0."""
    import soft as SF, soft_c as SC
    SC.mats(M)
    col = K.pick('cab_grey', 'cab_grey', 'frame_white', 'cab_blue', 'cab_grey', 'pipe_cream'); h = K.pick(.6, .8); ajar = K.chance(.35) if K.VAR else False
    g, dr, d, bk, y_, r_ = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    g.box(-.2, .2, -.1, 0, 0, h); hinge = Matrix.Translation((-.18, -.1, 0)) @ RZ(math.radians(-50) if ajar else 0) @ Matrix.Translation((.18, .1, 0))
    dr.merge(SF.drawer_front(.36, h - .06, .006), hinge @ T((0, -.1, .03)))
    d.merge(K.Geo().box(-.186, -.178, -.108, -.1, .03, h - .03)); d.merge(K.Geo().box(.12, .14, -.118, -.106, h / 2 - .05, h / 2 + .05), hinge); d.merge(SF.label_holder(.12, .08), hinge @ T((-.05, -.106, h - .12)))
    for sx in (-1, 1):
        for z in (.015, h - .015): d.merge(O.cyl(.005, .003, 10), T((sx * .19, -.1, z)) @ O.RX(math.pi / 2))
    tri = K.Geo().add([(-.03, -.107, 0), (.03, -.107, 0), (0, -.107, .052)], [(0, 1, 2)]); y_.merge(tri, hinge @ T((0, 0, h * .62)))
    bk.merge(K.Geo().add([(-.022, -.1075, .009), (.022, -.1075, .009), (0, -.1075, .045)], [(0, 1, 2)]), hinge @ T((0, 0, h * .62)))
    if ajar:                                                 # inside: the dead front and two columns of breakers
        g.box(-.17, .17, -.06, -.055, .05, h - .05)
        for sx in (-1, 1):
            for i in range(int((h - .16) / .03)): bk.box(sx * .045 - .03, sx * .045 + .03, -.075, -.06, .08 + i * .03, .08 + i * .03 + .022)
    elif K.chance(.3):                                       # a row of switches on the door, red and yellow
        for i in range(4): (r_ if i % 2 else y_).merge(O.rounded_box(.03, .02, .05, .006, 2), hinge @ T((-.11 + i * .07, -.115, h * .3)))
    return [(g, M[col]), (dr, M[col]), (d, M['steel']), (y_, M['plastic_yellow']), (bk, M['phone_dark']), (r_, M['plastic_red'])]


# ------------------------------------------------------------------ after the audit of 8 Dec: what the photographs mostly show
def text_geo(s, size=.1):
    """The outline of a word as a flat mesh in the x/y plane, centred, facing +z (Blender's own font)."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    g = K.Geo().add([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me); return g


def _fit(g, w, h):
    """Scale a flat text mesh to fit inside w by h."""
    xs, ys = [v[0] for v in g.v], [v[1] for v in g.v]; k = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys))); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return K.Geo().merge(g, Matrix.Diagonal((k, k, 1, 1)) @ T((-cx, -cy, 0)))


def lettered_sheet(M, text):
    """A sheet of office paper with a letter on it, taped up: the label the searchers gave each door. Back at y = 0."""
    p, t, k = K.Geo(), K.Geo(), K.Geo(); p.box(-.108, .108, -.0012, 0, -.1395, .1395)
    t.merge(_fit(text_geo(text), .15, .13), T((0, -.0018, .02)) @ RX(math.pi / 2))
    for sx in (-1, 1): k.box(sx * .085 - .028, sx * .085 + .028, -.002, -.0013, .118, .15)
    return [(p, M['paper']), (t, M['ink']), (k, M['tape'])]


def floor_sign(M, text):
    """The black plate with white capitals that names a floor in a stairwell. Back at y = 0."""
    p, t = K.Geo(), K.Geo(); w = .09 + .034 * len(text); p.box(-w / 2, w / 2, -.004, 0, -.05, .05)
    t.merge(_fit(text_geo(text), w - .05, .045), T((0, -.0046, 0)) @ RX(math.pi / 2))
    return [(p, M['sign_black']), (t, M['sign_white'])]


@O.variable(3)
def carton(M, w=.46, d=.46, h=.4):
    """A brown cardboard carton, taped shut: its sides bellied a little by what is in it, the flaps' seam under the tape,
    sometimes a white shipping label, sometimes hand holes."""
    import soft as SF
    g, t, s, l = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    g.merge(SF.cushion(w - .008, d - .008, h, r=.006, crown=.008, belly=K.between(.002, .006), n_in=3, n_arc=1))
    s.box(-w / 2 + .004, w / 2 - .004, -.0015, .0015, h - .0005, h + .002)
    tape = K.pick('cross', 'run', 'cross')
    t.box(-w / 2 + .01, w / 2 - .01, -.025, .025, h + .002, h + .0035)
    for sx in (-1, 1): t.box(sx * (w / 2 - .002) - .0007, sx * (w / 2 - .002) + .0007, -.025, .025, h * .7, h + .003)
    if tape == 'cross' and K.chance(.7): t.box(-.025, .025, -d / 2 + .01, d / 2 - .01, h + .0036, h + .0045)
    if K.chance(.5):
        lx, lz = K.between(-w * .2, w * .2), K.between(h * .35, h * .65); l.box(lx - .05, lx + .05, -d / 2 - .0015, -d / 2 + .002, lz - .035, lz + .035)
    return [(g, M['card_brown']), (t, M['tape']), (s, M['ink']), (l, M['paper'])]


CARTONS = ((.46, .46, .4), (.6, .4, .4), (.4, .3, .3), (.5, .35, .26))


def duffel(M, mat='nylon_black'):
    """A duffel bag lying on its side."""
    g, h = K.Geo(), K.Geo(); g.merge(O.cyl(.15, .62, 12), T((0, -.31, .15)) @ RX(-math.pi / 2))
    for sy in (-.1, .1): h.merge(O.tube([(-.1, sy, .2), (-.06, sy, .36), (.06, sy, .36), (.1, sy, .2)], [.012] * 4, 4))
    return [(g, M[mat]), (h, M['nylon_grey' if mat != 'nylon_grey' else 'nylon_black'])]


def backpack(M, mat='nylon_navy'):
    """A backpack standing up, pocket to the front."""
    g, p = K.Geo(), K.Geo(); g.merge(O.rounded_box(.32, .2, .46, .08, 3)); p.merge(O.rounded_box(.24, .06, .22, .025, 2), T((0, -.125, .05)))
    for sx in (-1, 1): p.merge(O.tube([(sx * .09, .1, .42), (sx * .1, .125, .28), (sx * .11, .105, .06)], [.014] * 3, 4))
    p.merge(O.tube([(-.04, 0, .46), (0, 0, .5), (.04, 0, .46)], [.008] * 3, 4))
    return [(g, M[mat]), (p, M['nylon_black' if mat != 'nylon_black' else 'nylon_grey'])]


def garment_bag(M, mat='nylon_black'):
    """A garment bag folded once over and laid down, the hanger's hook out of the top."""
    g, h = K.Geo(), K.Geo(); g.merge(O.rounded_box(.58, .52, .05, .04, 3)); g.merge(O.rounded_box(.58, .5, .045, .04, 3), T((0, .008, .054)))
    h.merge(O.tube([(0, -.26, .08), (0, -.3, .08), (.025, -.33, .08), (0, -.35, .08)], [.004] * 4, 3)); h.box(-.29, .29, -.002, .002, .0995, .1005)
    return [(g, M[mat]), (h, M['steel'])]


def dome_camera(M):
    """A dome camera under a ceiling: the origin is where it meets the ceiling."""
    b, d = K.Geo(), K.Geo(); F = RX(math.pi)
    b.merge(O.cyl(.065, .03, 16), F); d.merge(K.lathe(P().to(.05, 0).curve(-.05, .05, lambda u: (1 - math.cos(u * math.pi / 2), math.sin(u * math.pi / 2)), 6), 16), T((0, 0, -.0301)) @ F)
    return [(b, M['white_enamel']), (d, M['screen'])]


def compact_camera(M, mat='cam_red'):
    """A small digital camera lying on its back edge, lens to -y."""
    g, l = K.Geo(), K.Geo(); g.merge(O.rounded_box(.1, .028, .06, .008, 2)); g.box(-.038, -.02, -.006, .006, .06, .064)
    l.merge(O.cyl(.021, .014, 12), T((.012, -.014, .03)) @ RX(math.pi / 2)); l.box(-.045, -.03, -.0145, -.014, .04, .05)
    return [(g, M[mat]), (l, M['phone_dark'] if mat != 'phone_dark' else M['steel'])]


def grand_piano(M):
    """A black grand piano, lid down, keyboard to -y."""
    out = [(-.75, -1.05), (.75, -1.05), (.75, -.35), (.72, -.1), (.6, .12), (.42, .28), (.26, .48), (.16, .72), (.02, .95), (-.25, 1.05), (-.55, 1.04), (-.75, .93)]
    def slab(pts, z0, z1):
        n = len(pts); return K.Geo().add([(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))])
    c, k, b = K.Geo(), K.Geo(), K.Geo(); c.merge(slab(out, .64, .97)); c.merge(slab([(x * 1.012, y * 1.012) for x, y in out], .976, 1.0))
    c.box(-.74, .74, -1.2, -1.051, .64, .76); c.box(-.74, -.69, -1.2, -1.051, .761, .8); c.box(.69, .74, -1.2, -1.051, .761, .8)
    k.box(-.685, .685, -1.19, -1.055, .761, .775)
    for i in range(36): x = -.67 + i * .0375 + (.0188 if i % 7 in (2, 6) else 0); b.box(x, x + .02, -1.13, -1.056, .7755, .787) if i % 7 not in (2, 6) else None
    for x, y in ((-.62, -.9), (.62, -.9), (-.3, .82)): c.merge(O.loft([((x, y, 0), .035, .035), ((x, y, .1), .045, .045), ((x, y, .639), .06, .06)], 8))
    c.box(-.03, .03, -.82, -.76, .12, .639); c.box(-.14, .14, -.85, -.73, .08, .119)
    for dx in (-.08, 0, .08): b.box(dx - .015, dx + .015, -.95, -.851, .03, .045)
    return [(c, M['piano_black']), (k, M['ceramic']), (b, M['brass'] if False else M['phone_dark'])]


def birdcage(M, r=.3, h=.5):
    """A round wooden birdcage: turned base, bars, a domed top."""
    g = K.Geo(); g.merge(O.cyl(r + .02, .035, 24)); n = 28
    for i in range(n): a = i * math.tau / n; g.merge(O.cyl(.0045, h, 4), T((r * math.cos(a), r * math.sin(a), .035)))
    for z in (.035 + h * .5, .035 + h): g.merge(K.lathe(P(r - .009, z).to(r + .009, z).up(.016).to(r - .009, z + .016).to(r - .009, z), 24))
    for i in range(14): a = i * math.tau / 14; g.merge(O.tube([(r * q * math.cos(a), r * q * math.sin(a), .05 + h + zz) for q, zz in ((1, 0), (.86, .1), (.55, .19), (.2, .235), (.04, .245))], [.0045] * 5, 3))
    g.merge(K.lathe(P().to(.03, 0).to(.035, .02).to(.012, .04).to(.018, .06).to(0, .075), 10), T((0, 0, .29 + h)))
    return [(g, M['pale_wood'])]


def trash_can(M, mat='phone_dark', liner='cloth_white'):
    """A waste bin with a liner folded over its rim."""
    g, l = K.Geo(), K.Geo(); g.merge(K.lathe(P().to(.125, 0).to(.155, .36).to(.148, .36).to(.12, .012).to(0, .012), 16))
    l.merge(K.lathe(P(.158, .3).to(.161, .366).to(.143, .366).to(.138, .2).to(.142, .2).to(.146, .36).to(.158, .3), 16))
    return [(g, M[mat]), (l, M[liner])]


@O.variable(2)
def bucket(M, mat='ceramic', lid=False):
    """A plastic pail: ribbed under its rolled rim, a wire handle with a grip; or one with its lid on."""
    import soft as SF
    g, h = K.Geo(), K.Geo(); r0, r1 = .125, K.vary(.15, .03)
    if lid: g.merge(K.lathe(P().to(r0, 0).to(r1, .33).to(r1 + .01, .33).to(r1 + .01, .36).to(r1 - .02, .365).to(0, .368), 28))
    else:
        g.merge(K.lathe(P().to(r0, 0).to(r1 - .003, .3).to(r1 + .004, .302).to(r1 + .004, .312).to(r1, .315).to(r1 + .008, .33).to(r1 + .008, .345).to(r1 - .006, .345).to(r0 - .006, .012).to(0, .012), 28))
    h.merge(O.tube([(-.155, 0, .31), (-.17, -.06, .2), (-.1, -.16, .1), (0, -.19, .07), (.1, -.16, .1), (.17, -.06, .2), (.155, 0, .31)], [.0035] * 7, 6))
    h.merge(O.tube([(-.05, -.188, .072), (.05, -.188, .072)], [.011, .011], 10))
    for sx in (-1, 1): g.merge(O.cyl(.02, .012, 16), T((sx * (r1 + .002), 0, .305)) @ RY(math.pi / 2))
    return [(g, M[mat]), (h, M['steel'])]


def multi_gym(M):
    """The white multi-station frame with brown pads: pull-up bar above, dip handles, a back pad."""
    f, p = K.Geo(), K.Geo(); r = [.025, .025]
    for sx in (-1, 1):
        f.merge(O.tube([(sx * .28, .5, 0), (sx * .28, .5, 2.15)], r, 4)); f.merge(O.tube([(sx * .28, .5, .03), (sx * .5, -.6, .03)], r, 4)); f.merge(O.tube([(sx * .28, .5, 2.12), (sx * .28, .05, 2.2), (sx * .52, -.05, 2.2)], [.02] * 3, 5))
        f.merge(O.tube([(sx * .28, .5, 1.25), (sx * .3, -.15, 1.25)], [.02, .02], 5)); p.merge(O.rounded_box(.09, .26, .05, .02, 2), T((sx * .3, .1, 1.27))); p.merge(O.cyl(.02, .14, 6), T((sx * .3, -.29, 1.25)) @ RX(math.pi / 2))
    f.merge(O.tube([(-.52, .5, .03), (.52, .5, .03)], r, 4)); f.merge(O.tube([(-.28, .5, 2.12), (.28, .5, 2.12)], r, 4)); f.merge(O.tube([(-.28, .5, 1.25), (.28, .5, 1.25)], r, 4))
    p.merge(O.rounded_box(.3, .07, .46, .03, 3), T((0, .43, 1.36)))
    return [(f, M['frame_white']), (p, M['pad_brown'])]


def exercise_bike(M):
    """A black upright exercise bike."""
    f, s = K.Geo(), K.Geo()
    for y in (-.45, .45): f.merge(O.tube([(-.25, y, .03), (.25, y, .03)], [.03, .03], 5))
    f.merge(O.tube([(0, -.45, .05), (0, .45, .05)], [.03, .03], 5)); f.merge(O.rounded_box(.12, .5, .46, .05, 3), T((0, -.18, .08))); f.merge(O.tube([(0, .1, .3), (0, .2, .92)], [.03, .025], 6)); f.merge(O.tube([(0, -.32, .5), (0, -.42, 1.2)], [.03, .025], 6))
    f.merge(O.tube([(-.24, -.4, 1.22), (-.2, -.46, 1.18), (.2, -.46, 1.18), (.24, -.4, 1.22)], [.016] * 4, 5)); f.merge(O.rounded_box(.16, .04, .12, .015, 2), T((0, -.44, 1.2)) @ RX(math.radians(25)))
    for sx in (-1, 1): f.merge(O.tube([(sx * .07, -.14, .32), (sx * .13, -.14, .32), (sx * .13, -.02, .2)], [.012] * 3, 4)); f.box(sx * .13 - .045, sx * .13 + .045, -.07, .03, .185, .2)
    s.merge(O.rounded_box(.24, .26, .06, .08, 3), T((0, .22, .93)))
    return [(f, M['phone_dark']), (s, M['pad_brown'])]


def weight_machine(M):
    """A silver and grey weight machine: a frame, a stack of plates, a padded seat and back, two handles."""
    f, w, p = K.Geo(), K.Geo(), K.Geo()
    for sx in (-1, 1):
        f.merge(O.tube([(sx * .4, .55, 0), (sx * .4, .55, 1.95)], [.03, .03], 4)); f.merge(O.tube([(sx * .4, .55, .03), (sx * .4, -.6, .03)], [.03, .03], 4)); f.merge(O.tube([(sx * .4, .55, 1.92), (sx * .4, -.2, 1.92)], [.025, .025], 4))
        f.merge(O.tube([(sx * .4, -.2, 1.92), (sx * .4, -.3, 1.3), (sx * .33, -.36, 1.3)], [.018] * 3, 5))
    f.merge(O.tube([(-.4, .55, 1.92), (.4, .55, 1.92)], [.03, .03], 4)); f.merge(O.tube([(-.4, -.6, .03), (.4, -.6, .03)], [.03, .03], 4)); f.merge(O.tube([(0, -.25, .03), (0, -.25, .42)], [.03, .03], 4)); f.merge(O.tube([(0, .02, .03), (0, .08, 1.2)], [.03, .03], 4))
    for i in range(12): w.box(-.16, .16, .44, .6, .12 + i * .06, .17 + i * .06)
    for sx in (-1, 1): f.merge(O.cyl(.012, 1.75, 6), T((sx * .1, .52, .1)))
    p.merge(O.rounded_box(.36, .38, .07, .05, 3), T((0, -.22, .42))); p.merge(O.rounded_box(.32, .07, .6, .03, 3), T((0, .0, .55)) @ RX(math.radians(-6)))
    return [(f, M['cab_grey']), (w, M['phone_dark']), (p, M['mesh_black'])]


GYM = ('multi_gym', 'exercise_bike', 'weight_machine')


def watch_drawer(M):
    """The bedside table of pale wood with its drawer open on several wristwatches and a plastic bag."""
    g, d, s, k, b, c = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    g.box(-.26, .26, -.21, .21, .08, .58); g.box(-.28, .28, -.23, .23, .581, .61)
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .22 - .02, sx * .22 + .02, sy * .17 - .02, sy * .17 + .02, 0, .079)
    d.box(-.23, .23, -.46, -.2101, .42, .428); d.box(-.23, .23, -.48, -.4601, .42, .56)
    for sx in (-1, 1): d.box(sx * .225 - .008, sx * .225 + .008, -.46, -.2101, .4281, .53)
    k.merge(O.cyl(.012, .02, 8), T((0, -.48, .49)) @ RX(math.pi / 2))
    for i, (x, y, a, band, face) in enumerate(((-.15, -.4, .3, 'leather_brown', 'brass'), (-.06, -.33, -.5, 'steel', 'steel'), (.04, -.41, 1.2, 'phone_dark', 'steel'), (.13, -.31, .1, 'steel', 'brass'), (-.14, -.28, 1.9, 'leather_brown', 'steel'), (.15, -.42, -.9, 'phone_dark', 'brass'))):
        Mw = T((x, y, .4285)) @ RZ(a); ring = K.Geo().merge(O.tube([(.034 * math.cos(q * math.tau / 12), 0, .034 + .034 * math.sin(q * math.tau / 12)) for q in range(13)], [.009] * 13, 3), Matrix.Diagonal((1, 1.0, .75, 1)))
        (s if band == 'steel' else b if band == 'leather_brown' else c).merge(ring, Mw); (s if face == 'steel' else k).merge(O.cyl(.019, .009, 10), Mw @ T((0, 0, .054)))
    bag = K.Geo().merge(O.rounded_box(.14, .1, .02, .03, 2), T((.02, -.26, .4285)))
    return [(g, M['pale_wood']), (d, M['pale_wood']), (s, M['steel']), (k, M['brass']), (b, M['leather_brown']), (c, M['phone_dark']), (bag, M['glass'])]


def bowl(M, r=.09):
    return [(K.lathe(P().to(r * .4, 0).to(r * .88, .045).to(r, .07).to(r * .94, .07).to(r * .36, .012).to(0, .012), 14), M['linen'])]


def video_projector(M):
    """A black video projector (photograph EFTA00001583), its lens to +y (the way a projector is placed to face its
    screen): a recessed lens barrel with its glass offset to one side, a ring round it, a vent grille across the rest of
    the front and on the sides, a control pad on top, four screw feet. 0.47 x 0.4 x 0.16."""
    import soft as SF
    g, l, v, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(); g.merge(SF.cushion(.47, .4, .14, r=.03, n_in=3, n_arc=2), T((0, 0, .02)))
    for sx in (-1, 1):
        for sy in (-1, 1): k.merge(O.cyl(.015, .02, 14), T((sx * .19, sy * .15, 0)))
    l.merge(K.lathe(P().to(.055, 0).to(.055, .006).to(.046, .01).to(.042, .03).to(.036, .03).to(.036, .0).to(0, 0), 28), T((-.1, .203, .085)) @ RX(math.pi / 2) @ RX(math.pi))   # the barrel, sunk into the front
    v.merge(O.cyl(.035, .002, 28), T((-.1, .19, .085)) @ RX(-math.pi / 2))
    k.merge(SF.slats(.2, .09, 9, .004, .004), T((.1, .2, .09)) @ RZ(math.pi))
    for sx in (-1, 1): k.merge(SF.slats(.2, .07, 7, .004, .003), T((sx * .236, 0, .09)) @ RZ(sx * math.pi / 2))
    k.merge(O.rounded_box(.12, .07, .004, .01, 2), T((.12, -.06, .16)))
    for i in range(4): k.merge(O.cyl(.007, .004, 10), T((.08 + i * .028, -.06, .163)))
    return [(g, M['phone_dark']), (l, M['mesh_black']), (v, M['glass_blue']), (k, M['mesh_black'])]


PROJECTOR_LENS = (-.1, .22, .085)


def duct_length(M, L=2.4, w=.5, h=.34):
    """A length of galvanised duct hung under a ceiling: along x from the origin, its top .12 below it."""
    import soft_c as SC
    g, s = K.Geo(), K.Geo(); g.box(.012, L - .012, -w / 2, w / 2, -h - .12, -.12)
    for x in (0, L / 2 - .006, L - .012): g.box(x, x + .012, -w / 2 - .03, w / 2 + .03, -h - .15, -.09)      # transverse flange joints, 30 mm proud
    for x0, x1 in ((.03, L / 2 - .02), (L / 2 + .02, L - .03)):                                                 # cross-breaks: an X pressed into each broad face
        for sy in (-1, 1):
            for za, zb in ((-.13, -h - .11), (-h - .11, -.13)): s.merge(SC.tube([(x0, sy * (w / 2 + .001), za), (x1, sy * (w / 2 + .001), zb)], .0025, 6, caps=False))
        for ya, yb in ((-w / 2 + .01, w / 2 - .01), (w / 2 - .01, -w / 2 + .01)): s.merge(SC.tube([(x0, ya, -h - .1205), (x1, yb, -h - .1205)], .0025, 6, caps=False))
    for x in (L * .25, L * .75):
        for sy in (-1, 1): s.box(x - .012, x + .012, sy * (w / 2 + .004) - .002, sy * (w / 2 + .004) + .002, -h - .12, 0)
        s.box(x - .012, x + .012, -w / 2 - .006, w / 2 + .006, -h - .125, -h - .1205)
    return [(g, M['galv']), (s, M['steel'])]


def dehumidifier(M, mat='ceramic'):
    """A portable dehumidifier on castors, grille to the front."""
    g, k = K.Geo(), K.Geo(); g.merge(O.rounded_box(.36, .27, .56, .04, 3), T((0, 0, .04)))
    for sx in (-1, 1):
        for sy in (-1, 1): k.merge(O.cyl(.02, .039, 6), T((sx * .13, sy * .09, 0)))
    for i in range(7): k.box(-.13, .13, -.1375, -.1352, .3 + i * .032, .318 + i * .032)
    k.box(-.1, .1, -.04, .04, .6001, .612)
    return [(g, M[mat]), (k, M['cab_grey'])]


def junction_box(M):
    """A grey electrical box on a wall, a conduit up out of it and one to the side. Back at y = 0."""
    import soft_c as SC
    g, c = K.Geo(), K.Geo(); g.box(-.07, .07, -.06, 0, -.07, .07); g.box(-.075, .075, -.066, -.0601, -.075, .075)
    c.merge(O.cyl(.011, .5, 12), T((0, -.03, .0701))); c.merge(O.cyl(.016, .02, 12), T((0, -.03, .07)))           # up to the ceiling run, through a fitting
    c.merge(SC.tube([(.03, -.03, -.07), (.03, -.03, -.25), (.035, -.03, -.27), (.05, -.03, -.28), (.45, -.03, -.28)], .011, 12))   # down, then a right-angle bend along the wall
    c.merge(O.cyl(.016, .02, 12), T((.03, -.03, -.09)))
    for x in (.25,): c.box(x - .012, x + .012, -.045, 0, -.295, -.265)                                                            # a strap
    return [(g, M['cab_grey']), (c, M['galv'])]


def generator_set(M):
    """The large yellow generator set of the island's plant: an enclosure on a black base, long side to -y."""
    y, k, s = K.Geo(), K.Geo(), K.Geo(); k.box(-1.6, 1.6, -.55, .55, 0, .2); y.box(-1.5, 1.5, -.5, .5, .2001, 1.75)
    for i in range(8): k.box(.55 + i * .1, .6 + i * .1, -.506, -.5001, .6, 1.5)
    k.box(1.5001, 1.51, -.42, .42, .35, 1.6)
    s.box(-1.25, -.75, -.53, -.5001, .9, 1.5); k.box(-1.2, -.8, -.535, -.5301, 1.15, 1.45)
    k.merge(O.cyl(.06, .5, 10), T((1.1, .2, 1.7501))); s.merge(O.cyl(.16, .5, 14), T((-1.5001, -.1, 1.2)) @ RY(-math.pi / 2))
    for x in (-.4, .3): y.box(x, x + .6, -.512, -.5001, .35, 1.6); k.box(x + .52, x + .56, -.52, -.5121, .9, 1.05)
    return [(y, M['cat_yellow']), (k, M['phone_dark']), (s, M['cab_grey'])]


def stepladder(M, mat='cord_orange', h=1.8):
    """An A-frame stepladder, open."""
    g, s = K.Geo(), K.Geo(); r = [.018, .018]
    for sx in (-1, 1):
        g.merge(O.tube([(sx * .27, -.5, 0), (sx * .19, 0, h)], r, 4)); g.merge(O.tube([(sx * .27, .5, 0), (sx * .19, 0, h)], [.014, .014], 4)); s.merge(O.tube([(sx * .25, -.36, h * .28), (sx * .25, .36, h * .28)], [.006, .006], 3))
    for i in range(1, int(h / .3) + 1):
        t = i * .3 / h; x = .27 - .08 * t; y = -.5 * (1 - t); s.box(-x, x, y - .05, y + .04, t * h - .012, t * h + .012)
    g.box(-.21, .21, -.07, .07, h, h + .03)
    return [(g, M[mat]), (s, M['alu'])]


def spill_pallet(M):
    """A yellow plastic spill pallet: a low tub under a black grating."""
    g, k = K.Geo(), K.Geo(); g.merge(O.rounded_box(1.3, 1.3, .3, .06, 3))
    for i in range(9): k.box(-.58, .58, -.56 + i * .14, -.5 + i * .14, .3001, .312)
    return [(g, M['drum_yellow']), (k, M['phone_dark'])]


def lumber_stack(M, seed=0, L=2.4):
    """Boards stacked on stickers."""
    r = random.Random(seed); g = K.Geo()
    for lv in range(5):
        z = .05 + lv * .09
        for i in range(5): x = -.36 + i * .18; g.box(x - .07 + r.uniform(-.008, .008), x + .07, -L / 2 + r.uniform(-.05, .05), L / 2 + r.uniform(-.05, .05), z, z + .038)
        for y in (-L * .35, 0, L * .35): g.box(-.42, .42, y - .02, y + .02, z + .0385, z + .0495)
    for y in (-L * .35, L * .35): g.box(-.42, .42, y - .04, y + .04, 0, .0495)
    return [(g, M['pine'])]


def paper_roll(M):
    """A roll of paper towel, standing."""
    g, c = K.Geo(), K.Geo(); g.merge(K.lathe(P(.02, 0).to(.058, 0).up(.27).to(.02, .27).to(.02, 0), 14)); c.merge(K.lathe(P(.017, .002).to(.0199, .002).up(.266).to(.017, .268).to(.017, .002), 8))
    return [(g, M['cloth_white']), (c, M['card_brown'])]


def torso_form(M):
    """A white headless torso form, the kind a shop stands on a shelf."""
    return [(O.loft([((0, 0, 0), .15, .1), ((0, 0, .1), .17, .115), ((0, 0, .28), .125, .09), ((0, 0, .46), .16, .11), ((0, 0, .58), .19, .09), ((0, 0, .62), .1, .07), ((0, 0, .66), .055, .055), ((0, 0, .7), .05, .05)], 14), M['white_enamel'])]
