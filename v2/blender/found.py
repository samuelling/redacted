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


def _pleated(r_top, r_bot, h, n=28, depth=.012):
    """A pleated lampshade, open top and bottom, its top at z = 0: a ring of shallow vertical folds."""
    g = K.Geo(); m = n * 2; vs = []
    for z, r in ((0, r_top), (-h, r_bot)):
        for i in range(m): a = i * math.tau / m; rr = r + (depth * (r / r_bot) if i % 2 else 0); vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for z, r in ((0, r_top - .004), (-h, r_bot - .004)):
        for i in range(m): a = i * math.tau / m; rr = r + (depth * (r / r_bot) if i % 2 else 0); vs.append((rr * math.cos(a), rr * math.sin(a), z))
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(2 * m + (i + 1) % m, 2 * m + i, 3 * m + i, 3 * m + (i + 1) % m) for i in range(m)]
    fs += [(i, 2 * m + i, 2 * m + (i + 1) % m, (i + 1) % m) for i in range(m)] + [(m + (i + 1) % m, 3 * m + (i + 1) % m, 3 * m + i, m + i) for i in range(m)]
    return K.fix_winding(g.add(vs, fs))


def lamp(M, kind):
    """The lamps in the photographs, by kind. All are on. Each with its harp, finial and socket (lamp_kind)."""
    parts = lamp_kind(M, kind)
    if kind in ('candlestick', 'baluster', 'urn', 'drum', 'blue', 'red_stand', 'candlestick_pleated', 'crystal'):
        top = {'candlestick': .74, 'baluster': .78, 'urn': .7, 'drum': .56, 'blue': .64, 'red_stand': 1.5, 'candlestick_pleated': .74, 'crystal': .76}[kind]; r = {'candlestick': .07, 'baluster': .12, 'urn': .13, 'drum': .14, 'blue': .1, 'red_stand': .08, 'candlestick_pleated': .09, 'crystal': .12}[kind]
        h = K.Geo(); h.merge(O.tube([(-r * .5, 0, top - .14), (-r * .45, 0, top + .02), (0, 0, top + .05), (r * .45, 0, top + .02), (r * .5, 0, top - .14)], [.0025] * 5, 6))
        h.merge(K.lathe(P().to(.009, 0).to(.013, .015).to(.007, .03).to(0, .035), 12), T((0, 0, top + .05))); h.merge(K.lathe(P().to(.017, 0).up(.05).to(0, .05), 14), T((0, 0, top - .2)))
        parts = parts + [(h, M['brass'])]
    return parts


def lamp_kind(M, kind):
    a, b, s, t = K.Geo(), K.Geo(), K.Geo(), K.Geo()   # base, second base material, shade, trim
    if kind == 'candlestick':     # brass column, wide white coolie shade with a gold edge
        a.merge(K.lathe(P().to(.1, 0).up(.02).to(.06, .05).to(.028, .08).to(.022, .3).to(.034, .33).to(.02, .36).up(.2).to(0, .56), 14))
        s.merge(_shade(.07, .27, .2, 36), T((0, 0, .74))); t.merge(K.lathe(P(.27, 0).to(.276, 0).up(.012).to(.27, .012), 36), T((0, 0, .54)))
        return [(a, M['brass']), (s, K.material('d_shade_ivory', (.93, .89, .8), .8, emit=(1, .86, .62), emit_strength=.55)), (t, M['brass'])]
    import soft_d as SD
    ivory = K.material('d_shade_ivory', (.93, .89, .8), .8, emit=(1, .86, .62), emit_strength=.55)       # lit shades are warm ivory in the photographs
    if kind == 'baluster':        # white turned base, pleated cream shade (EFTA00001404, 691)
        a.merge(K.lathe(P().to(.09, 0).up(.03).to(.04, .06).to(.07, .16).to(.03, .26).to(.055, .36).to(.02, .44).up(.12).to(0, .56), 28))
        s.merge(_pleated(.12, .2, .24), T((0, 0, .78)))
        return [(a, M['ceramic']), (s, ivory)]
    if kind == 'candlestick_pleated':   # brass candlestick, a pleated cream shade
        a.merge(K.lathe(P().to(.1, 0).up(.02).to(.06, .05).to(.028, .08).to(.022, .3).to(.034, .33).to(.02, .36).up(.2).to(0, .56), 28))
        s.merge(_pleated(.09, .2, .22, 32), T((0, 0, .74)))
        return [(a, M['brass']), (s, ivory)]
    if kind == 'crystal':         # a cut-crystal column on a brass foot, a pleated cream shade (EFTA00000691)
        a.merge(K.lathe(P().to(.08, 0).up(.02).to(.05, .03).up(.01).to(0, .04), 28)); b.merge(K.Geo().merge(K.lathe(P(0, .04).to(.05, .04).to(.065, .1).to(.05, .16).to(.07, .24).to(.055, .32).to(.04, .38).to(.025, .42).to(0, .42), 8), RZ(math.pi / 8)))
        a.merge(K.lathe(P(0, .42).to(.02, .42).up(.14).to(0, .56), 14))
        s.merge(_pleated(.12, .2, .24), T((0, 0, .76)))
        return [(a, M['brass']), (b, SD.mat('glass')), (s, ivory)]
    if kind == 'black_column':    # a tall black cylinder floor lamp, its light thrown up (EFTA00000589)
        a.merge(K.lathe(P().to(.15, 0).up(.02).to(.11, .03).to(0, .03), 32)); a.merge(K.lathe(P(0, .03).to(.11, .03).up(1.57).to(.104, 1.6).to(.104, 1.59).to(0, 1.59), 40))
        s.merge(K.lathe(P().to(.104, 0).to(0, 0), 32), T((0, 0, 1.592)))
        return [(a, M['phone_dark']), (s, M['bulb_soft'])]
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
        return [(a, M['ceramic']), (s, ivory)]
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


LAMPS = ('candlestick', 'baluster', 'red_stand', 'stained', 'urn', 'square', 'pharmacy', 'drum', 'blue', 'candlestick_pleated', 'crystal', 'black_column')


# ------------------------------------------------------------------ seating
def mesh_chair(M):
    """The black mesh task chair at the wall of screens (EFTA00000016, 873, 1461): a framed mesh back curved in an S to
    the lumbar, with a lumbar pad; a framed mesh headrest; a thick cushioned seat rolling over at the front; T-arms
    with pads; the gas lift and a five-star base on casters."""
    import soft as SF
    import soft_d as SD
    g, p, m = O.star_base(.3, 5, .06), K.Geo(), K.Geo(); g.merge(O.cyl(.026, .34), T((0, 0, .09))); g.merge(O.cyl(.04, .1, 14), T((0, 0, .09)))
    g.merge(SF.cushion(.44, .42, .03, r=.01, n_in=2, n_arc=1), T((0, .02, .41)))
    p.merge(SF.cushion(.5, .48, .08, r=.035, crown=.12, n_in=3, n_arc=3), T((0, 0, .44)))
    def surf(z0, z1, w0, w1, y_of, nu=8, nv=10):
        vs, fs = [], []
        for j in range(nv + 1):
            v = j / nv; z = z0 + (z1 - z0) * v; hw = (w0 + (w1 - w0) * v) / 2
            for i in range(nu + 1):
                u = i / nu * 2 - 1; vs.append((u * hw, y_of(v) + .05 * u * u, z))
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; fs.append((a, a + 1, a + nu + 2, a + nu + 1))
        return vs, fs
    yb = lambda v: .26 + .1 * v - .035 * math.sin(math.pi * min(1, v * 1.6))            # leaning back, the lumbar pushed forward
    vs, fs = surf(.54, 1.12, .44, .46, yb); m.add(vs, fs); m.add([(x, y + .002, z) for x, y, z in vs], [tuple(reversed(f_)) for f_ in fs])
    nu = 8; nv = 10; ring = [vs[j * (nu + 1)] for j in range(nv + 1)] + [vs[nv * (nu + 1) + i] for i in range(1, nu + 1)] + [vs[j * (nu + 1) + nu] for j in range(nv - 1, -1, -1)] + [vs[i] for i in range(nu - 1, 0, -1)]
    g.merge(SF.ring(ring, .014, 6))
    g.merge(SF.cushion(.36, .04, .08, r=.015, n_in=2, n_arc=2), T((0, yb(.25) + .01, .54 + .58 * .25 - .04)))                  # lumbar pad
    vh, fh = surf(1.18, 1.34, .26, .26, lambda v: .4 + .04 * v, 4, 3); m.add(vh, fh); m.add([(x, y + .002, z) for x, y, z in vh], [tuple(reversed(f_)) for f_ in fh])
    ringh = [vh[j * 5] for j in range(4)] + [vh[15 + i] for i in range(1, 5)] + [vh[j * 5 + 4] for j in range(2, -1, -1)] + [vh[i] for i in range(3, 0, -1)]
    g.merge(SF.ring(ringh, .012, 6)); g.merge(O.tube([(0, .4, 1.12), (0, .41, 1.18)], [.012, .012], 8))
    g.merge(O.tube([(0, .18, .44), (0, .27, .5), (0, .28, .56)], [.022] * 3, 8))
    for sx in (-1, 1):
        g.merge(O.tube([(sx * .2, .1, .43), (sx * .27, .08, .5), (sx * .27, .06, .65)], [.016] * 3, 8)); g.merge(SF.cushion(.07, .26, .03, r=.012, n_in=2, n_arc=2), T((sx * .27, .0, .65)))
    return [(g, M['phone_dark']), (p, M['mesh_black']), (m, K.material('d_mesh_weave', (.02, .02, .025), .7, alpha=.72))]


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
MIRROR_BORDER = dict(gilt=.09, black=.035, white=.06, wood=.07, vanity=.02, frameless=.014, hollywood=.09, round_gilt=.06, magnifier_chrome=.03)


def _frame_sweep(profile, w, h, b):
    """A moulding swept round a mirror's glass with mitred corners: the profile runs s from the outer edge in to the
    glass (b wide) and t out from the wall (towards -y). Bottom of the frame at z = 0."""
    pts = [(-w / 2 - b, 0, 0), (w / 2 + b, 0, 0), (w / 2 + b, 0, h + 2 * b), (-w / 2 - b, 0, h + 2 * b)]
    return K.sweep(profile, pts, closed=True, up=(0, -1, 0), toward=(0, 0, h / 2 + b))


def mirror(M, frame, w, h):
    """A mirror to hang, its back on y = 0, its foot at z = 0, the glass w by h inside a border: black (a flat 35 mm
    moulding with a bead), white (a 60 mm ogee), wood (70 mm walnut), gilt (90 mm with a raised bead and a cove, corner
    bosses and a crest; EFTA00001414); frameless bevelled glass (EFTA00000625, 1064, 1179, 1595); a vanity mirror with
    bars of light; a Hollywood mirror ringed with round bulbs (EFTA00000654, 169); a round gilt mirror; a chrome
    magnifying mirror on its folding arm (EFTA00000605)."""
    import soft_d as SD
    f, g, x = K.Geo(), K.Geo(), K.Geo(); b = MIRROR_BORDER[frame]
    if frame == 'round_gilt':
        r = min(w, h) / 2; f.merge(K.lathe(P(r, 0).to(r + b * .7, 0).to(r + b, .02).to(r + b * .8, .045).to(r + b * .4, .035).to(r + .006, .05).to(r, .02), 40), T((0, 0, r + b)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1, -1, 1)))
        g.merge(K.lathe(P().to(r, 0).to(0, 0), 40), T((0, -.02, r + b)) @ RX(math.pi / 2))
        for i in range(12): a = i * math.tau / 12; x.merge(K.lathe(P().to(.012, 0).to(.008, .01).to(0, .012), 10), T(((r + b * .55) * math.cos(a), -.045, r + b + (r + b * .55) * math.sin(a))) @ RX(math.pi / 2))
        return [(f, M['gilt_frame']), (g, M['mirror']), (x, M['gilt_frame'])]
    if frame == 'magnifier_chrome':          # a wall plate, a folding arm, and a round double-sided glass in a chrome ring
        R = .1; f.merge(K.lathe(P().to(.05, 0).to(.05, .012).to(.04, .02).to(0, .02), 24), T((0, 0, .15)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1, -1, 1)))
        f.merge(SD.rod([(0, -.02, .15), (.06, -.1, .15), (0, -.18, .15), (.04, -.24, .15)], .006, up=(0, 0, 1), n=8))
        f.merge(K.lathe(P(R, -.008).to(R + .012, -.006).to(R + .012, .006).to(R, .008).to(R, -.008), 36), T((.04, -.26, .15)) @ RY(math.pi / 2) @ RZ(0))
        g.merge(K.lathe(P().to(R, 0).to(0, 0), 36), T((.04, -.26, .15)) @ RY(math.pi / 2)); g.merge(K.lathe(P().to(R, 0).to(0, 0), 36), T((.039, -.26, .15)) @ RY(-math.pi / 2))
        return [(f, SD.mat('chrome')), (g, M['mirror'])]
    W, H = w + 2 * b, h + 2 * b; d = .045
    if frame == 'frameless':                 # 6 mm glass, a 12 mm bevel all round, on hidden clips
        g.box(-w / 2, w / 2, -.012, -.006, b, h + b)
        for sx in (-1, 1): f.add([(sx * w / 2, -.012, b), (sx * W / 2, -.008, 0), (sx * W / 2, -.008, H), (sx * w / 2, -.012, h + b)], [(0, 1, 2, 3) if sx < 0 else (3, 2, 1, 0)])
        for sz, z0, z1 in ((-1, b, 0), (1, h + b, H)): f.add([(-w / 2, -.012, z0), (w / 2, -.012, z0), (W / 2, -.008, z1), (-W / 2, -.008, z1)], [(0, 1, 2, 3) if sz > 0 else (3, 2, 1, 0)])
        f.box(-W / 2, W / 2, -.008, -.002, 0, H)
        return [(g, M['mirror']), (f, M['mirror']), (x, M['chrome'])]
    if frame in ('black', 'white', 'wood', 'gilt'):
        pr = dict(black=P().up(.028).out(.003).to(b - .009, .03).torus(.0035, 4).to(b, .012).to(b, 0),
                  white=P().up(.03).ovolo(.008, .012).out(.006).cyma_recta(b - .03, -.02).to(b - .006, .02).to(b, .016).to(b, 0),
                  wood=P().up(.034).ovolo(.01, .008).out(.02).cove(.02, -.014).out(b - .056).to(b - .004, .02).to(b, .014).to(b, 0),
                  gilt=P().up(.03).torus(.008, 4).out(.006).cove(.022, .018).out(.004).torus(.007, 4).out(.008).cyma_reversa(b - .065, -.035).to(b, .022).to(b, 0))[frame]
        f.merge(_frame_sweep(pr, w, h, b)); g.quad((-w / 2, -.011, b), (w / 2, -.011, b), (w / 2, -.011, h + b), (-w / 2, -.011, h + b))
        f.box(-W / 2 + .01, W / 2 - .01, -.008, -.002, .01, H - .01)
        if frame == 'gilt':                  # corner bosses of leaves, a crest at the top centre
            for sx in (-1, 1):
                for zz in (b / 2, H - b / 2): x.merge(K.lathe(P().to(.03, 0).to(.034, .01).to(.02, .022).to(.008, .03).to(0, .03), 12), T((sx * (W / 2 - b / 2), -.03, zz)) @ RX(math.pi / 2))
            crest = [(-.16, 0), (-.1, .05), (-.05, .04), (0, .11), (.05, .04), (.1, .05), (.16, 0)]
            x.merge(SD.extrude_xz([(px, H - .01 + pz) for px, pz in crest], -.04, -.01))
            x.merge(K.lathe(P().to(.028, 0).to(.03, .012).to(.012, .024).to(0, .026), 14), T((0, -.04, H + .04)) @ RX(math.pi / 2))
        mm = dict(gilt=M['gilt_frame'], black=M['phone_dark'], white=M['frame_white'], wood=SD.mat('walnut'))[frame]
        return [(f, mm), (g, M['mirror']), (x, mm)]
    if frame == 'hollywood':                 # a flat white frame ringed with round bulbs
        f.box(-W / 2, W / 2, -.03, 0, 0, H); f.box(-w / 2, w / 2, -.031, -.03, b, H - b)
        g.quad((-w / 2, -.033, b), (w / 2, -.033, b), (w / 2, -.033, h + b), (-w / 2, -.033, h + b))
        pts = [(sx * (W / 2 - b / 2), z) for sx in (-1, 1) for z in [b / 2 + i * (H - b) / max(1, int(H / .2)) for i in range(int(H / .2) + 1)]] + [(xx, H - b / 2) for xx in [-W / 2 + b + i * (W - 2 * b) / max(1, int(W / .2)) for i in range(1, int(W / .2))]]
        for px, pz in pts: x.merge(K.lathe(P().to(.008, 0).to(.02, .008).to(.024, .025).to(.016, .042).to(0, .046), 12), T((px, -.03, pz)) @ RX(math.pi / 2))
        return [(f, M['frame_white']), (g, M['mirror']), (x, M['lamp_white'])]
    f.box(-w / 2 - b, w / 2 + b, -.02, 0, 0, b); f.box(-w / 2 - b, w / 2 + b, -.02, 0, h + b, h + 2 * b); f.box(-w / 2 - b, -w / 2, -.02, 0, b, h + b); f.box(w / 2, w / 2 + b, -.02, 0, b, h + b)
    g.quad((-w / 2, -.01, b), (w / 2, -.01, b), (w / 2, -.01, h + b), (-w / 2, -.01, h + b))
    l = K.Geo()
    for sx in (-1, 1): l.box(sx * (w / 2 + .05) - .02, sx * (w / 2 + .05) + .02, -.05, 0, b + h * .1, b + h * .9)
    return [(f, M['chrome']), (g, M['mirror']), (l, M['lamp_white'])]


def round_mirror(M, r, frame='gilt_frame'):
    f = K.lathe(P(r, 0).to(r + .05, 0).to(r + .05, .04).to(r + .02, .055).to(r, .03), 28); g = K.lathe(P().to(r, 0).to(0, .001), 28)
    X = T((0, 0, r + .05)) @ RX(math.pi / 2)
    return [(K.Geo().merge(f, X), M[frame]), (K.Geo().merge(g, X @ T((0, 0, .02))), M['mirror'])]


# sizes as hung in the houses: over a mantel, over a basin, in a hall, by a door
MIRRORS = [('gilt', 1.1, 1.5), ('gilt', .8, 1.1), ('gilt', .6, .8), ('black', .5, 1.5), ('black', .6, .6), ('white', .7, .9), ('white', .45, 1.2), ('wood', .6, .8), ('wood', .9, .6), ('vanity', .9, .7),
           ('frameless', 1.2, .9), ('frameless', .9, 1.1), ('frameless', .7, .9), ('frameless', 1.0, .7), ('hollywood', .7, .8), ('round_gilt', .8, .8), ('magnifier_chrome', .2, .26)]   # frameless bathroom glass is the commonest


# ------------------------------------------------------------------ rugs: a centimetre thick, the pattern a texture on the slab
RUG_TEX = dict(persian='d_persian_navy', persian_red='d_persian_red', modern='d_rug_modern', leaf='d_rug_leaf', zigzag='d_rug_chevron', grid='d_rug_grid',
               stripe='d_rug_stripe', tartan='d_rug_tartan', zebra='d_zebra')


def rug(M, kind, w, l, seed=0):
    """A rug as the photographs show them: a Persian (navy, or red, all over flowers, a medallion, three borders) with a
    cream fringe at both ends; the abstract rug in teal, yellow and purple; the blue rug of large leaves; chevrons; the
    cream rug with a royal-blue grid; stripes; a navy-and-green tartan; sisal with a bound edge; a plain light rug; a
    zebra hide. Each pattern is one texture laid on the slab (no coplanar faces), drawn to fit it once where it must."""
    import soft_d as SD
    z1 = .01; parts = []
    if kind == 'zebra':                                               # a hide's outline: body, four legs, the neck
        r = random.Random(seed); pts = []
        for i in range(48):
            a = i / 48 * math.tau; c, s = math.cos(a), math.sin(a); R = 1 + .08 * math.sin(3 * a + 1)
            for la in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
                R += .38 * math.exp(-((math.atan2(math.sin(a - la), math.cos(a - la))) / .12) ** 2)
            R += .22 * math.exp(-((math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2))) / .14) ** 2) + r.uniform(-.02, .02)
            pts.append((c * R * w * .36, s * R * l * .36))
        sx = w / 2 / max(abs(p[0]) for p in pts); sy = l / 2 / max(abs(p[1]) for p in pts); pts = [(x * sx, y * sy) for x, y in pts]; n = len(pts)
        g = K.Geo().add([(x, y, 0) for x, y in pts] + [(x, y, z1 * .6) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
        return [(g, K.material('d_rug_zebra', tex='d_zebra', tex_scale=1.4, rough=.8))]
    g = K.Geo().box(-w / 2, w / 2, -l / 2, l / 2, 0, z1)
    if kind in ('persian', 'persian_red'):
        parts.append((g, SD.rug_mat(RUG_TEX[kind], l, f'{kind}_{int(l * 100)}')))
        fr = K.Geo()
        for s in (-1, 1): fr.merge(SD.fringe(w - .04, s * l / 2, .009, L=.065, toward=s, seed=seed * 2 + (s > 0)))
        return parts + [(fr, M['rug_cream'])]
    if kind in ('modern', 'leaf'): return [(g, SD.rug_mat(RUG_TEX[kind], l, kind))]
    if kind in ('zigzag', 'stripe', 'tartan'): return [(g, K.material(f'd_rug_{kind}', tex=RUG_TEX[kind], tex_scale=dict(zigzag=.7, stripe=1.6, tartan=.75)[kind], rough=.95, bump=.4))]
    if kind == 'grid': return [(g, K.material('d_rug_grid', tex='d_rug_grid', tex_scale=.9, rough=.95, bump=.4))]
    if kind == 'sisal':                                               # natural woven fibre with a cotton binding round the edge
        b = K.Geo(); e = .035
        for x0, x1, y0, y1 in ((-w / 2, w / 2, -l / 2, -l / 2 + e), (-w / 2, w / 2, l / 2 - e, l / 2), (-w / 2, -w / 2 + e, -l / 2 + e, l / 2 - e), (w / 2 - e, w / 2, -l / 2 + e, l / 2 - e)):
            b.box(x0 - .002, x1 + .002, y0 - .002 if y0 <= -l / 2 + 1e-6 else y0, y1 + .002 if y1 >= l / 2 - 1e-6 else y1, -.0002, z1 + .0012)
        return [(g, SD.mat('sisal')), (b, K.material('d_binding', (.24, .16, .1), .85, tex='rough_linen', tex_scale=.3, neutral=True, bump=.4))]
    return [(g, M['rug_cream'] if kind == 'plain' else K.material('d_rug_ivory', (.86, .82, .72), .95, tex='hessian_380', tex_scale=.25, neutral=True, bump=.5))]


# light, plain and textured rugs are the commonest in the descriptions; then the dark Persians of the richest rooms
RUGS = [('persian', 2.4, 3.4), ('persian', 1.7, 2.4), ('persian_red', 1.7, 2.4), ('modern', 2.0, 2.9), ('leaf', 1.5, 2.1), ('zigzag', 1.6, 2.3), ('grid', 2.2, 3.0),
        ('stripe', 1.8, 2.6), ('tartan', 2.2, 3.0), ('sisal', 2.0, 2.8), ('sisal', .8, 3.0), ('textured', 2.0, 2.8), ('plain', .6, .9), ('zebra', 1.5, 2.2)]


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
def flat_screen(M, w=1.1, stand=True, face='screen', pedestal=False):
    """A flat black television or monitor: on its console, on a centre pedestal foot (EFTA00001565, 307), or bare for a
    wall. An 8 mm bezel, the slim deeper back that holds its works, a standby light."""
    g, s, b, l = K.Geo(), K.Geo(), K.Geo(), K.Geo(); h = w * .58
    if stand:
        b.merge(O.rounded_box(w * 1.24, .44, .48, .01, 2)); b.box(-w * .6, w * .6, -.222, -.218, .06, .44)
        g.merge(O.rounded_box(.36, .2, .015, .02, 3), T((0, 0, .48))); g.box(-.03, .03, -.015, .015, .495, .6); z = .58
    elif pedestal:
        fw = max(.22, w * .26); g.merge(O.rounded_box(fw, fw * .7, .014, .02, 3)); g.box(-.03, .03, .02, .045, .014, .1 + h * .3); z = .09
    else: z = 0
    g.merge(K.Geo().merge(O.rounded_box(w, h, .012, .006, 2), RX(math.pi / 2) @ T((0, h / 2, 0))), T((0, -.008, z)))
    g.merge(K.Geo().merge(O.rounded_box(w * K.pick(.8, .7), h * .75, .035, .03, 3), RX(math.pi / 2) @ T((0, h * .375, 0))), T((0, .035, z + h * .12)))
    s.box(-w / 2 + .008, w / 2 - .008, -.0215, -.02, z + .008, z + h - .02)
    l.box(w / 2 - .06, w / 2 - .055, -.022, -.02, z + .004, z + .007)
    return [(g, M['phone_dark']), (s, M[face]), (b, M['wood_dark']), (l, M['led'])]


# ------------------------------------------------------------------ the bathroom cupboards: bottles, jars, boxes of tissues
@O.variable(3)
def bottle(M, kind):
    """A bottle from the bathroom cupboards and the stores, as the descriptions name them: a clear water bottle with a
    blue cap; shampoo; a pump bottle of lotion; an amber medicine bottle; a trigger sprayer of cleaner, its liquid
    showing through (blue, yellow with a red head, green); a detergent jug with its moulded handle; a clear pump bottle
    of pink liquid; perfume in cut glass with a gold cap; small green and blue glass bottles; and the big blue 5-gallon
    water-cooler bottle, laid on its side (EFTA00001258, 710). Versions differ in colour where the files give colours."""
    import soft_d as SD
    g, c, q, lab = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    def body(pr, seg=28): return K.lathe(pr, seg)
    if kind == 'water':
        g.merge(body(P().to(.026, 0).to(.0325, .006).to(.0325, .03).to(.03, .038).to(.0325, .046).to(.0325, .07).to(.03, .078).to(.0325, .086).to(.0325, .15).to(.026, .175).to(.014, .19).up(.008).to(0, .198)))
        lab.merge(body(P(0, .09).to(.0332, .09).up(.05).to(0, .14).to(0, .09)))
        c.merge(K.lathe(P(0, .196).to(.0145, .196).up(.016).to(0, .212), 18))
        return [(g, SD.mat('glass')), (c, SD.mat('plastic_blue')), (lab, M[K.pick('paper', 'paper', 'cab_blue')])]
    if kind == 'shampoo':
        col = K.pick('plastic_blue', 'plastic_white', 'plastic_purple')
        g.merge(O.loft([((0, 0, 0), .034, .017), ((0, 0, .01), .037, .02), ((0, 0, .15), .036, .019), ((0, 0, .18), .022, .016), ((0, 0, .19), .016, .014)], 16))
        c.merge(O.loft([((0, 0, .19), .02, .017), ((0, 0, .225), .02, .017)], 16)); c.box(-.006, .006, -.018, -.01, .215, .226)
        lab.merge(O.loft([((0, 0, .05), .0372, .0202), ((0, 0, .12), .0368, .0198)], 16))
        return [(g, SD.mat(col)), (c, SD.mat('plastic_white' if col != 'plastic_white' else 'plastic_black')), (lab, M['paper'])]
    if kind == 'lotion':                       # a pump bottle: round collar, stem, and a head with a spout curving forward
        col = K.pick('cream', 'pink', 'white')
        g.merge(body(P().to(.034, 0).to(.037, .008).up(.13).to(.03, .155).to(.014, .163).up(.006).to(0, .169)))
        c.merge(K.lathe(P(0, .163).to(.017, .163).up(.016).to(.012, .181).to(0, .181), 18)); c.merge(O.cyl(.004, .03, 10), T((0, 0, .18)))
        c.merge(K.lathe(P(0, .205).to(.012, .205).to(.013, .214).to(.009, .222).to(0, .222), 18))
        c.merge(O.tube([(0, 0, .214), (0, -.02, .216), (0, -.036, .212), (0, -.042, .205)], [.0045, .0042, .004, .0035], 8))
        if col == 'pink': return [(g, SD.mat('glass')), (K.Geo().merge(body(P(0, .004).to(.032, .004).up(.11).to(0, .114))), SD.mat('liquid_pink')), (c, SD.mat('plastic_white'))]
        return [(g, K.material('d_plastic_cream', (.88, .82, .68), .3) if col == 'cream' else SD.mat('plastic_white')), (c, SD.mat('plastic_white' if col == 'cream' else 'chrome'))]
    if kind == 'amber':
        g.merge(body(P().to(.026, 0).to(.029, .006).up(.08).to(.022, .098).to(.016, .102).up(.012).to(0, .114), 18)); c.merge(K.lathe(P(0, .1).to(.019, .1).up(.024).to(0, .124), 18))
        lab.merge(body(P(0, .015).to(.0296, .015).up(.055).to(0, .07).to(0, .015), 18))
        return [(g, M['amber_glass']), (c, SD.mat('plastic_white')), (lab, M['paper'])]
    if kind == 'spray':                        # a translucent sprayer bottle with its coloured cleaner showing, and a trigger head
        liq, head, trig = K.pick(('liquid_blue', 'plastic_white', 'plastic_blue'), ('liquid_yellow', 'plastic_red', 'plastic_red'), ('liquid_green', 'plastic_white', 'plastic_green'))
        pr = P().to(.03, 0).to(.035, .008).up(.06).to(.031, .085).to(.031, .11).to(.035, .135).up(.03).to(.025, .19).to(.0145, .2).up(.012).to(0, .212)
        g.merge(body(pr)); q.merge(body(P(0, .004).to(.032, .004).up(.06).to(.028, .085).to(.028, .11).to(.032, .135).up(.01).to(0, .145)))
        lab.merge(body(P(0, .02).to(.0355, .02).up(.04).to(0, .06).to(0, .02)))
        parts = SD.trigger_head(SD.mat(head), SD.mat(trig) if trig != 'plastic_green' else M['plastic_green'])
        hd = K.Geo().merge(parts[0][0], T((0, 0, .204))); tr = K.Geo().merge(parts[1][0], T((0, 0, .204)))
        c.merge(O.cyl(.0025, .19, 6), T((0, .008, .01)))
        return [(g, SD.mat('glass')), (q, SD.mat(liq)), (hd, parts[0][1]), (tr, parts[1][1]), (lab, M['paper']), (c, SD.mat('plastic_white'))]
    if kind == 'jug':                          # a detergent or bleach jug: a moulded handle at the back, a big cap at the front
        col, cap = K.pick(('plastic_orange', 'plastic_orange'), ('plastic_blue', 'plastic_white'), ('plastic_white', 'plastic_blue'))
        g.merge(SF_cushion_d(.16, .11, .24, .025)); g.merge(K.lathe(P().to(.026, 0).up(.025).to(0, .025), 18), T((0, -.022, .238)))
        g.merge(SD.rod([(0, .03, .19), (0, .058, .215), (0, .066, .25), (0, .058, .282), (0, .035, .296), (0, .0, .285)], .013))
        c.merge(K.lathe(P().to(.03, 0).up(.032).to(.028, .036).to(0, .036), 22), T((0, -.022, .258)))
        lab.merge(K.Geo().box(-.06, .06, -.0565, -.0555, .05, .17))
        return [(g, SD.mat(col)), (c, SD.mat(cap)), (lab, M['paper'])]
    if kind == 'pump':                         # clear with pink liquid and a chrome pump (EFTA00000295)
        g.merge(body(P().to(.036, 0).to(.039, .006).up(.12).to(.03, .145).to(.015, .152).up(.008).to(0, .16)))
        q.merge(body(P(0, .004).to(.035, .004).up(.1).to(0, .104)))
        c.merge(K.lathe(P(0, .155).to(.017, .155).up(.014).to(0, .169), 18)); c.merge(O.cyl(.004, .028, 10), T((0, 0, .168)))
        c.merge(K.lathe(P(0, .19).to(.011, .19).to(.012, .2).to(0, .2), 18)); c.merge(O.tube([(0, 0, .197), (0, -.03, .197), (0, -.038, .19)], [.004] * 3, 8))
        return [(g, SD.mat('glass')), (q, SD.mat('liquid_pink')), (c, SD.mat('chrome'))]
    if kind in ('perfume', 'perfume_round'):   # cut glass, a gold collar and cap (EFTA00001418)
        if kind == 'perfume': g.merge(K.Geo().merge(K.lathe(P().to(.03, 0).up(.004).to(.034, .012).up(.06).to(.028, .08).to(.012, .086).to(0, .086), 6), RZ(math.pi / 6)))
        else: g.merge(K.Geo().merge(K.lathe(P().to(.02, 0).to(.038, .02).to(.04, .045).to(.032, .07).to(.012, .08).to(0, .08), 7)))
        q.merge(K.lathe(P(0, .004).to(.022 if kind == 'perfume' else .026, .004).up(.05).to(0, .054), 12))
        h0 = .086 if kind == 'perfume' else .08; c.merge(K.lathe(P(0, h0).to(.012, h0).up(.008).to(0, h0 + .008), 18))
        c.merge(K.lathe(P(0, h0 + .008).to(.014, h0 + .008).to(.015, h0 + .022).to(.012, h0 + .03).to(0, h0 + .031), 18))
        return [(g, SD.mat('glass')), (q, SD.mat(K.pick('liquid_yellow', 'liquid_pink', 'liquid_yellow'))), (c, SD.mat('gold'))]
    if kind in ('glass_green', 'glass_blue'):  # small glass bottles with a black or silver cap
        g.merge(body(P().to(.024, 0).to(.027, .006).up(.08).to(.024, .1).to(.011, .11).up(.016).to(0, .126), 18))
        c.merge(K.lathe(P(0, .118).to(.0125, .118).up(.018).to(0, .136), 18))
        return [(g, SD.mat(kind)), (c, SD.mat(K.pick('plastic_black', 'silver', 'plastic_black')))]
    if kind == 'water_cooler':                 # the 5-gallon bottle, lying on its side along y: two ribbed bands, a short neck, a blue cap
        pr = P().to(.07, 0).to(.115, .006).to(.133, .03).up(.07)
        for z in (.1, .27): pr.to(.128, z + .01).to(.128, z + .05).to(.133, z + .06).up(.035)
        pr.to(.133, .35).to(.13, .38).to(.1, .43).to(.04, .455).up(.02).to(0, .475)
        g.merge(body(pr, 32)); c.merge(K.lathe(P(0, .46).to(.03, .46).up(.03).to(0, .49), 18))
        X = T((0, -.245, .1335)) @ RX(-math.pi / 2)
        return [(K.Geo().merge(g, X), SD.mat('pet_blue')), (K.Geo().merge(c, X), SD.mat('plastic_blue'))]
    raise KeyError(kind)


def SF_cushion_d(w, d, h, r):
    import soft as SF
    return SF.cushion(w, d, h, r=r, n_in=3, n_arc=3)


BOTTLES = ('water', 'shampoo', 'lotion', 'amber', 'spray', 'pump', 'perfume', 'perfume_round', 'glass_green', 'glass_blue', 'water', 'shampoo')
WATER_COOLER = 'water_cooler'


def toiletry(M, kind):
    import soft_d as SD
    g, c = K.Geo(), K.Geo()
    if kind == 'jar':  g.merge(K.lathe(P().to(.033, 0).to(.036, .005).up(.035).to(.034, .042).to(0, .042), 28)); c.merge(K.lathe(P(0, .04).to(.037, .04).up(.016).to(.035, .058).to(0, .058), 28)); return [(g, M['ceramic']), (c, SD.mat('gold'))]
    if kind == 'tube': g.merge(O.loft([((0, 0, 0), .02, .02), ((0, 0, .02), .022, .022), ((0, 0, .1), .025, .012), ((0, 0, .145), .027, .004), ((0, 0, .15), .027, .003)], 16)); c.merge(K.lathe(P(0, -.024).to(.012, -.024).up(.024).to(0, 0), 18)); return [(K.Geo().merge(g, T((0, 0, .024))), M['ceramic']), (K.Geo().merge(c, T((0, 0, .024))), SD.mat('plastic_blue'))]
    if kind == 'can':  g.merge(K.lathe(P().to(.022, 0).to(.026, .006).up(.145).to(.02, .158).to(0, .16), 28)); c.merge(K.lathe(P(0, .155).to(.024, .155).up(.04).to(.02, .2).to(0, .2), 18)); return [(g, M['steel']), (c, M['phone_dark'])]
    if kind == 'bar':  g.merge(O.rounded_box(.09, .055, .028, .015, 2)); return [(g, M['cloth_cream'])]
    raise KeyError(kind)


TOILETRIES = ('jar', 'tube', 'can', 'bar')
TISSUES = ('printed_white', 'floral', 'cream', 'silver', 'gold', 'plastic_blue')


def tissue_box(M, mat='plastic_blue'):
    """A box of tissues, a white tissue pulled up through its oval slot: printed white card (most of them), floral
    printed card, cream, a blue one; or a metal cover in silver or gold (EFTA00000886, the gold one the toy lion sits on)."""
    import soft_d as SD
    import soft as SF
    g, t, s, b = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    cube = mat in ('floral', 'silver', 'gold'); w, d, h = (.125, .125, .135) if cube else (.235, .118, .09)
    if mat in ('silver', 'gold'): g.merge(SF.cushion(w + .01, d + .01, h + .005, r=.012, n_in=3, n_arc=2))
    else: g.box(-w / 2, w / 2, -d / 2, d / 2, 0, h)
    sw, sd = (.05, .035) if cube else (.08, .022)
    s.merge(K.Geo().merge(K.lathe(P().to(1, 0).to(0, 0), 24), T((0, 0, h + .0012 + (.005 if mat in ('silver', 'gold') else 0))) @ Matrix.Diagonal((sw, sd, 1, 1))))
    zt = h + (.006 if mat in ('silver', 'gold') else .001)
    t.merge(O.loft([((0, 0, zt - .005), sw * .9, sd * .5), ((0, .004, zt + .02), sw * .8, .012), ((.006, 0, zt + .045), sw * .55, .006), ((.012, -.004, zt + .06), sw * .2, .002)], 12))
    if mat == 'printed_white':
        for side in (-1, 1): b.box(-w / 2 - .0006, w / 2 + .0006, side * (d / 2 + .0003) - .0003, side * (d / 2 + .0003) + .0003, .012, .05)
        mats_ = [(g, M['card']), (b, SD.mat('plastic_blue'))]
    elif mat == 'floral': mats_ = [(g, SD.mat('porcelain'))]
    elif mat in ('silver', 'gold'): mats_ = [(g, SD.mat(mat))]
    elif mat == 'cream': mats_ = [(g, M['cloth_cream'])]
    else: mats_ = [(g, M[mat] if mat in M else SD.mat('plastic_blue'))]
    return mats_ + [(s, M['ink']), (t, M['cloth_white'])]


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


@O.variable(4)
def pipe_length(M, r=.08, mat='pipe_blue', L=3.05):
    """One length of pipe, along x from the origin, on a clevis hanger: painted pipe with a bolted flange at each end (a
    flange pair where two lengths meet), a gate valve with a red handwheel on some, a green flow-label band with its
    white arrow on some (REFERENCES: Plant); white insulated pipe in a jacket banded every 0.9 m; black steel with red
    fittings; or a bundle of thin silver conduit with a grey junction box (EFTA00002449, 2359). The versions differ in
    their fittings."""
    import soft_d as SD
    g, fl, vb, wheel, band, lab, arrow, hg = (K.Geo() for _ in range(8)); X = RY(math.pi / 2)
    fit = K.pick('plain', 'valve', 'label', 'valve_label')
    hx = L / 2
    if mat == 'conduit':                       # four runs of EMT with their couplings, and a junction box
        ys = [-.045 + i * .03 for i in range(4)]
        for y in ys:
            g.merge(O.cyl(.0125, L - .01, 10), T((.005, y, 0)) @ X)
            for x in (.02, L - .06): fl.merge(O.cyl(.0145, .04, 10), T((x, y, 0)) @ X)
        bx = L * K.pick(.5, .3, .7, .4); vb.merge(SF_cushion_d(.11, .055, .11, .006), T((bx, -.0, -.055)))
        hg.box(hx - .012, hx + .012, -.065, .065, .014, .02); hg.box(hx - .004, hx + .004, -.004, .004, .02, .42)
        return [(g, SD.mat('silver')), (fl, SD.mat('silver')), (vb, SD.mat('putty')), (hg, M['steel'])]
    ins = mat == 'insulated'
    body = SD.mat('enamel_white') if ins else M[mat]; fmat = M['red'] if mat == 'phone_dark' else (M['steel'] if ins else M[mat])
    if ins:                                    # a lagged pipe: a white jacket, banded at its joints, the steel flanges left bare
        g.merge(O.cyl(r, L - .16, 24), T((.08, 0, 0)) @ X)
        for x in [.08 + i * .9 for i in range(int((L - .16) / .9) + 1)] + [L - .08]: band.merge(O.cyl(r + .004, .025, 24), T((x - .0125, 0, 0)) @ X)
        pr = r * .55
        for x in (0, L - .03): fl.merge(O.cyl(pr * 1.5, .03, 20), T((x, 0, 0)) @ X)
        fl.merge(O.cyl(pr, .08, 16), X); fl.merge(O.cyl(pr, .08, 16), T((L - .08, 0, 0)) @ X)
    else:
        g.merge(O.cyl(r, L - .02, 20), T((.01, 0, 0)) @ X)
        for x in (0, L - .035):
            fl.merge(O.cyl(r * 1.5, .035, 20), T((x, 0, 0)) @ X)
            for i in range(6): a = i * math.tau / 6; fl.merge(O.cyl(.008, .05, 6), T((x - .008, r * 1.3 * math.cos(a), r * 1.3 * math.sin(a))) @ X)
    if 'valve' in fit and not ins:             # a gate valve, its bonnet and handwheel turned to the room (-y)
        vx = L * .3; R = r * 1.25
        vb.merge(O.cyl(R, r * 2.4, 20), T((vx - r * 1.2, 0, 0)) @ X)
        for x in (vx - r * 1.2 - .02, vx + r * 1.2): vb.merge(O.cyl(r * 1.5, .02, 20), T((x, 0, 0)) @ X)
        vb.merge(O.cyl(r * .7, r * 2.2, 16), T((vx, -R * .5, 0)) @ RX(math.pi / 2)); vb.merge(O.cyl(.008, r * 1.2 + .06, 8), T((vx, -R * .5 - r * 2.2, 0)) @ RX(math.pi / 2))
        wy = -R * .5 - r * 2.2 - .05; hr = max(.07, r * 1.6)
        wheel.merge(SD.braid([(vx + hr * math.cos(t * math.tau / 24), wy, hr * math.sin(t * math.tau / 24)) for t in range(24)], .011, 8))
        for i in range(3): a = i * math.tau / 3; wheel.merge(O.tube([(vx, wy, 0), (vx + hr * math.cos(a), wy, hr * math.sin(a))], [.007, .007], 6))
    if 'label' in fit:                         # a green flow-label band and a white arrow on it, on the front and underneath
        lx = L * .66; rr = r + (.006 if ins else .0)
        lab.merge(O.cyl(rr + .003, .26, 24), T((lx, 0, 0)) @ X)
        ar = K.Geo(); ar.box(lx + .03, lx + .15, -.011, .011, 0, .002)
        ar.add([(lx + .15, -.028, 0), (lx + .22, 0, 0), (lx + .15, .028, 0), (lx + .15, -.028, .002), (lx + .22, 0, .002), (lx + .15, .028, .002)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
        for ang in (math.pi / 2 + .5, math.pi): arrow.merge(ar, Matrix.Rotation(ang, 4, 'X') @ T((0, 0, rr + .0032)))
    R2 = r + (.01 if ins else .006)            # the clevis: a strap under the pipe, its rod up to the slab
    hg.merge(O.tube([(hx, R2 * math.cos(a), -R2 * math.sin(a)) for a in [i * math.pi / 8 for i in range(9)]], [.005] * 9, 6))
    hg.box(hx - .005, hx + .005, -.004, .004, R2, R2 + .4)
    return [(g, body), (fl, fmat), (vb, fmat), (wheel, M['red']), (band, M['steel']), (lab, K.material('d_flow_green', (.05, .45, .2), .5)), (arrow, SD.mat('enamel_white')), (hg, M['steel'])]


@O.variable(2)
def pump_set(M, motor='motor_orange'):
    """An end-suction pump and its motor on a concrete plinth (REFERENCES: Plant; EFTA00001316, 1481, 2305): a TEFC
    motor with shallow ribs along its barrel, a fan cowl with its grille at the far end, the terminal box on top, its
    feet on a base rail; a guard over the coupling; the pump's volute casing with a horizontal suction flange and a
    vertical discharge flange, and the pipe stubs. The casing is grey cast iron or beige (EFTA00001482)."""
    import soft as SF
    import soft_d as SD
    c, m, b, p, gd, k = (K.Geo() for _ in range(6)); X = RY(math.pi / 2)
    c.box(-.55, .55, -.24, .24, 0, .12)
    b.box(-.5, .5, -.16, .16, .12, .15)                                     # the base rail both stand on
    zc = .33; R = .13
    m.merge(O.cyl(R, .4, 36), T((.0, 0, zc)) @ X)
    for i in range(28): a = i * math.tau / 28; m.merge(K.Geo().box(.02, .38, -.0035, .0035, 0, .012), T((0, 0, zc)) @ Matrix.Rotation(a, 4, 'X') @ T((0, 0, R)))
    m.merge(K.lathe(P().to(R + .008, 0).up(.03).to(R * .9, .09).to(R * .55, .12).to(0, .125), 28), T((.4, 0, zc)) @ X)       # the fan cowl
    for rr in (.03, .06, .09): k.merge(SF.ring([(.4 + .126 - rr * .05, rr * math.cos(t * math.tau / 20), zc + rr * math.sin(t * math.tau / 20)) for t in range(20)], .003, 4))
    m.merge(SF_cushion_d(.14, .14, .1, .01), T((.2, 0, zc + R)))                                   # terminal box
    for sx in (.05, .33):
        for sy in (-1, 1): m.box(sx - .03, sx + .03, sy * .1 - .03, sy * .1 + .03, .15, zc - .05)
    m.merge(O.cyl(R * .55, .03, 20), T((-.03, 0, zc)) @ X)
    gd.merge(SF_cushion_d(.18, .16, .16, .02), T((-.12, 0, zc - .08)))                             # coupling guard
    vx = -.32; cas = M['cab_grey'] if K.pick('grey', 'beige') == 'grey' else SD.mat('beige')
    p.merge(K.lathe(P().to(.06, -.06).to(.17, -.055).to(.18, -.02).to(.18, .02).to(.17, .055).to(.06, .06).to(0, .06).to(0, -.06), 28), T((vx, 0, zc)) @ X)   # volute
    p.merge(O.cyl(.075, .1, 20), T((vx + .05, 0, zc)) @ X)                                    # bearing frame to the coupling
    p.merge(O.cyl(.05, .19, 18), T((vx, .09, zc + .1)))                                        # discharge, rising off the scroll
    p.merge(O.cyl(.085, .025, 20), T((vx, .09, zc + .29)))
    p.merge(O.cyl(.055, .14, 18), T((vx - .2, 0, zc)) @ X); p.merge(O.cyl(.085, .025, 20), T((vx - .22, 0, zc)) @ X)   # suction
    b.box(vx - .06, vx + .06, -.1, .1, .15, zc - .1)
    pp = K.Geo(); pp.merge(O.cyl(.055, .45, 18), T((vx, .09, zc + .315))); pp.merge(O.cyl(.055, .16, 18), T((vx - .38, 0, zc)) @ X)
    return [(c, M['concrete']), (m, M[motor]), (k, M[motor]), (b, M['phone_dark']), (gd, M['cat_yellow']), (p, cas), (pp, M['pipe_blue'])]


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
    if kind == 'cartridge':  # the blue cartridge filter housing: a tall slim column, domed, flanged, on a black stand (EFTA00002320)
        g.merge(K.lathe(P(0, .3).to(.15, .3).to(.17, .3).up(.03).to(.15, .33).up(.96).to(.17, 1.29).up(.03).to(.15, 1.32).to(.12, 1.38).to(.05, 1.41).to(0, 1.41), 28))
        for i in range(4): a = i * math.tau / 4 + math.pi / 4; s.merge(O.cyl(.015, .32, 8), T((.13 * math.cos(a), .13 * math.sin(a), 0))); s.merge(O.cyl(.03, .01, 10), T((.13 * math.cos(a), .13 * math.sin(a), 0)))
        s.merge(K.lathe(P(0, .28).to(.165, .28).up(.02).to(0, .3), 24)); s.merge(O.cyl(.03, .2, 12), T((.14, 0, 1.12)) @ RY(math.pi / 2)); s.merge(O.cyl(.03, .2, 12), T((-.34, 0, .5)) @ RY(math.pi / 2))
        s.merge(O.cyl(.035, .02, 16), T((0, -.175, 1.2)) @ RX(math.pi / 2)); s.merge(O.cyl(.004, .04, 6), T((0, -.13, 1.2)) @ RX(math.pi / 2))
        return [(g, M['cab_blue']), (s, M['phone_dark'])]
    if kind == 'filter':    # black sand-filter vessel with a valve head
        g.merge(K.lathe(P().to(.2, 0).up(.06).to(.34, .14).to(.4, .4).up(.5).to(.32, 1.12).to(.12, 1.22).to(0, 1.22), 16)); s.merge(O.cyl(.09, .14, 10), T((0, 0, 1.22))); s.box(-.2, .2, -.03, .03, 1.28, 1.34)
        return [(g, M['tank_black']), (s, M['cab_grey'])]
    if kind == 'heater':    # white water heater
        g.merge(K.lathe(P().to(.27, 0).up(1.42).to(.24, 1.48).to(0, 1.5), 16)); s.merge(O.cyl(.02, .2, 6), T((.12, 0, 1.48))); s.merge(O.cyl(.02, .2, 6), T((-.12, 0, 1.48))); s.box(-.08, .08, -.29, -.27, .2, .4)
        return [(g, M['tank_white']), (s, M['brass'])]
    if kind in ('storage', 'storage_black'):   # a large polyethylene storage tank, ribbed, with a manway
        g.merge(K.lathe(P().to(.72, 0).up(.5).to(.75, .53).to(.72, .56).up(.5).to(.75, 1.09).to(.72, 1.12).up(.45).to(.5, 1.8).to(.2, 1.88).to(0, 1.88), 20)); s.merge(O.cyl(.2, .08, 12), T((0, 0, 1.8801))); s.merge(O.cyl(.04, .14, 8), T((.5, 0, .2)) @ RY(math.pi / 2) @ T((0, 0, .22)))
        return [(g, M['tank_white' if kind == 'storage' else 'tank_black']), (s, M['cab_grey'])]
    if kind in ('pressure_grey', 'vertical_grey'):   # grey vessels (EFTA00001994, 1480, 1329): an expansion tank on legs; a vertical tank with a sight glass and a valve
        if kind == 'pressure_grey':
            g.merge(K.lathe(P().to(.1, .12).to(.24, .18).to(.28, .3).up(.85).to(.24, 1.27).to(.1, 1.34).to(0, 1.35), 28))
            for i in range(3): s.merge(O.cyl(.02, .24, 8), T((.2 * math.cos(i * math.tau / 3), .2 * math.sin(i * math.tau / 3), 0)))
            s.merge(O.cyl(.035, .1, 12), T((0, 0, 1.34))); return [(g, K.material('d_tank_grey', (.2, .21, .21), .35)), (s, M['steel'])]
        g.merge(K.lathe(P().to(.27, 0).up(.04).to(.29, .06).up(1.5).to(.25, 1.66).to(.12, 1.72).to(0, 1.73), 28))
        s.merge(K.Geo().box(-.015, .015, -.31, -.29, .25, 1.35)); s.merge(K.Geo().box(-.03, .03, -.305, -.285, .22, .26)); s.merge(K.Geo().box(-.03, .03, -.305, -.285, 1.34, 1.38))
        s.merge(O.cyl(.03, .18, 12), T((0, -.28, .4)) @ RX(math.pi / 2)); s.merge(O.cyl(.05, .03, 14), T((0, -.44, .4)) @ RX(math.pi / 2)); s.merge(O.cyl(.01, .08, 8), T((0, -.47, .4)) @ RY(math.pi / 2) @ T((0, 0, -.04)))
        return [(g, K.material('d_tank_grey', (.2, .21, .21), .35)), (s, M['steel'])] + [(K.Geo().box(-.008, .008, -.312, -.304, .3, 1.3), K.material('d_sight_glass', (.6, .75, .7), .05, alpha=.5))]
    if kind == 'red_legs':                     # a red cylindrical tank on four red legs (EFTA00002472)
        g.merge(K.lathe(P().to(.0, .3).to(.2, .3).to(.27, .36).up(.9).to(.2, 1.32).to(0, 1.33), 28))
        for i in range(4): a = i * math.tau / 4 + math.pi / 4; g.merge(K.Geo().box(-.025, .025, -.025, .025, 0, .42), T((.2 * math.cos(a), .2 * math.sin(a), 0))); g.merge(K.Geo().box(-.05, .05, -.05, .05, 0, .01), T((.2 * math.cos(a), .2 * math.sin(a), 0)))
        s.merge(O.cyl(.04, .1, 12), T((0, 0, 1.32))); return [(g, M['red']), (s, M['steel'])]
    if kind == 'yellow':                       # a yellow cylindrical tank with its bands (EFTA00000751)
        g.merge(K.lathe(P().to(.27, 0).up(1.2).to(.22, 1.28).to(0, 1.3), 28))
        for z in (.2, .65, 1.1): s.merge(K.lathe(P(.27, z).to(.278, z).up(.04).to(.27, z + .04), 28))
        s.merge(O.cyl(.05, .1, 12), T((0, 0, 1.28))); return [(g, M['drum_yellow']), (s, M['phone_dark'])]
    if kind == 'propane':                      # a 20-lb propane cylinder: its foot ring, the collar with hand holes, the valve
        g.merge(K.lathe(P().to(.13, .03).to(.155, .06).up(.3).to(.13, .42).to(.04, .45).to(0, .45), 24)); s.merge(K.lathe(P(.13, 0).to(.135, 0).up(.04).to(.13, .04), 24))
        for a_ in range(3): s.merge(K.Geo().box(-.05, .05, -.004, .004, 0, .12), T((0, 0, .44)) @ RZ(a_ * math.tau / 3) @ T((0, .1, 0)))
        s.merge(SF_cushion_d(.04, .04, .05, .006), T((0, 0, .45))); s.merge(O.cyl(.03, .01, 12), T((0, 0, .5)))
        return [(g, M['ceramic']), (s, M['steel'])]
    if kind in ('gas_green', 'gas_grey', 'gas_red'):   # gas cylinder with its cap
        g.merge(K.lathe(P().to(.115, 0).up(1.2).to(.09, 1.3).to(.04, 1.36).to(0, 1.36), 12)); s.merge(K.lathe(P().to(.05, 1.36).up(.1).to(.03, 1.5).to(0, 1.5), 8))
        return [(g, M[dict(gas_green='hose_green', gas_grey='cab_grey', gas_red='red')[kind]]), (s, M['phone_dark'])]
    raise KeyError(kind)


TANKS = ('pressure', 'filter', 'heater', 'propane', 'gas_grey', 'gas_red', 'storage', 'storage_black', 'pressure_grey', 'vertical_grey', 'red_legs', 'yellow')
TANK_R = dict(pressure=.32, filter=.42, heater=.29, gas_green=.13, gas_grey=.13, gas_red=.13, storage=.75, storage_black=.75, propane=.16, pressure_grey=.29, vertical_grey=.3, red_legs=.28, yellow=.28)


def rack_bay(M, w=1.25, d=.5, h=2.4, n=5, kind='pallet'):
    """One bay of shelving, as the stores and closets have it: black pallet racking with orange beams and pine decks
    ('pallet'), the same with yellow decks ('pallet_yellow', EFTA00002402), blue steel shelving ('steel'), chrome wire
    shelving with its plastic collars ('wire', REFERENCES; EFTA00001727), or white melamine ('white', EFTA00003023,
    1786). Returns the parts and the height of each shelf's top; the heights are the same for every kind."""
    import soft_d as SD
    u, b, sh = K.Geo(), K.Geo(), K.Geo(); zs = [.12 + i * (h - .35) / (n - 1) for i in range(n)]
    if kind == 'wire':
        col = K.Geo()
        for sx in (-1, 1):
            for sy in (-1, 1): u.merge(O.cyl(.0125, h, 10), T((sx * (w / 2 - .0125), sy * (d / 2 - .0125), 0))); u.merge(K.lathe(P().to(.016, 0).up(.02).to(0, .02), 10), T((sx * (w / 2 - .0125), sy * (d / 2 - .0125), 0)))
        for z in zs:
            for sx in (-1, 1):
                for sy in (-1, 1): col.merge(K.lathe(P().to(.018, -.02).to(.015, 0).to(0, 0), 10), T((sx * (w / 2 - .0125), sy * (d / 2 - .0125), z - .02)))
            for sy in (-1, 1): sh.box(-w / 2 + .012, w / 2 - .012, sy * (d / 2 - .012) - .003, sy * (d / 2 - .012) + .003, z - .03, z)
            for sx in (-1, 1): sh.box(sx * (w / 2 - .012) - .003, sx * (w / 2 - .012) + .003, -d / 2 + .012, d / 2 - .012, z - .03, z)
            nw_ = int(w / .068)
            for i in range(nw_): x = -w / 2 + .03 + i * (w - .06) / (nw_ - 1); sh.box(x - .0025, x + .0025, -d / 2 + .012, d / 2 - .012, z - .005, z)
            for j in range(2): y = -d / 2 + .12 + j * (d - .24); sh.box(-w / 2 + .012, w / 2 - .012, y - .002, y + .002, z - .02, z - .005)
        return [(u, SD.mat('chrome')), (sh, SD.mat('chrome')), (col, SD.mat('plastic_black'))], zs
    if kind == 'white':
        for sx in (-1, 1): u.box(sx * w / 2 - .009, sx * w / 2 + .009, -d / 2, d / 2, 0, h)
        u.box(-w / 2, w / 2, d / 2 - .008, d / 2, 0, h); u.box(-w / 2, w / 2, -d / 2 + .02, d / 2 - .01, 0, .08); u.box(-w / 2, w / 2, -d / 2, d / 2, h - .018, h)
        for z in zs: sh.box(-w / 2 + .009, w / 2 - .009, -d / 2 + .005, d / 2 - .008, z - .018, z)
        return [(u, SD.mat('enamel_white')), (sh, SD.mat('enamel_white'))], zs
    for sx in (-1, 1):
        for sy in (-1, 1): u.box(sx * w / 2 - .025, sx * w / 2 + .025, sy * (d / 2 - .02) - .02, sy * (d / 2 - .02) + .02, 0, h)
        for i in range(4): z = .2 + i * (h - .4) / 3; u.box(sx * w / 2 - .01, sx * w / 2 + .01, -d / 2, d / 2, z - .015, z + .015)
    for z in zs:
        for sy in (-1, 1): b.box(-w / 2 + .025, w / 2 - .025, sy * (d / 2 - .02) - .018, sy * (d / 2 - .02) + .018, z - .07, z - .005)
        sh.box(-w / 2 + .03, w / 2 - .03, -d / 2 + .02, d / 2 - .02, z - .012, z)
    if kind == 'steel': return [(u, M['cab_blue']), (b, M['cab_blue']), (sh, M['cab_blue'])], zs
    return [(u, M['phone_dark']), (b, M['rack_orange']), (sh, M['pine'] if kind == 'pallet' else SD.mat('plastic_yellow'))], zs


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


@O.variable(3)
def tin(M, r=.05, h=.12, mat='steel', handle=False):
    """A closed can: a paint can's rolled chimes top and bottom, the pressed lid in its ring, a wrap-round label (white
    with a coloured band, a drip of paint down it on some) and the wire bail with its grip (EFTA00000395, 1631). One
    version of the paint can is the white 5-gallon plastic pail."""
    import soft_d as SD
    g, w, lab, band, lid = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    kind = K.pick('can', 'can', 'pail') if handle else 'can'
    if kind == 'pail':
        R, H = .15, .37
        g.merge(K.lathe(P().to(R * .9, 0).to(R * .92, .01).to(R, H - .03).to(R + .012, H - .028).to(R + .012, H - .01).to(R + .004, H).to(0, H), 32))
        rw = lambda z: R * .92 + R * .08 * (z - .01) / (H - .04)
        for z in (.08, .2): g.merge(K.lathe(P(rw(z) - .001, z).to(rw(z) + .004, z + .004).to(rw(z) + .004, z + .012).to(rw(z) - .001, z + .016), 32))
        lid.merge(K.lathe(P(0, H - .02).to(R + .016, H - .02).to(R + .016, H + .012).to(R - .01, H + .02).to(0, H + .02), 32))
        w.merge(O.tube([(-R - .012, 0, H - .04), (-R * .8, 0, H + .07), (0, 0, H + .1), (R * .8, 0, H + .07), (R + .012, 0, H - .04)], [.003] * 5, 6))
        w.merge(O.tube([(-.06, 0, H + .096), (.06, 0, H + .096)], [.011, .011], 10))
        lab.merge(K.lathe(P(0, .1).to(R * .955 + .002, .1).to(R * .975 + .002, .22).to(0, .22).to(0, .1), 32))
        return [(g, SD.mat('plastic_white')), (lid, SD.mat('plastic_white')), (w, SD.mat('plastic_black')), (lab, M['paper'])]
    g.merge(K.lathe(P().to(r - .003, 0).to(r + .002, .002).to(r + .002, .008).to(r, .01).up(h - .022).to(r + .003, h - .01).to(r + .003, h - .002).to(r - .004, h).to(r - .005, h - .012).to(0, h - .012), 36))
    lid.merge(K.lathe(P(0, h - .0115).to(r - .0052, h - .0115).to(r - .0052, h - .0025).to(r - .013, h - .0025).to(r - .016, h - .0065).to(0, h - .0065), 36))      # the pressed lid in its ring: a solid, so its faces turn up
    lab.merge(K.lathe(P(0, .022).to(r + .0008, .022).up(h - .05).to(0, h - .028).to(0, .022), 36))
    if handle:
        col = K.pick('cab_blue', 'red', 'hose_green')
        band.merge(K.lathe(P(0, .03).to(r + .0016, .03).up(.035).to(0, .065).to(0, .03), 36))
        if K.chance(.6) or K.VAR is None: band.merge(K.Geo().merge(O.loft([((0, 0, h - .03), .006, .002), ((0, 0, h - .07), .005, .002), ((0, 0, h - .085), .004, .002)], 8), T((0, -r - .0015, 0))))
        for sx in (-1, 1): w.merge(K.lathe(P().to(.008, 0).up(.004).to(0, .004), 10), T((sx * (r + .001), 0, h - .035)) @ RY(sx * math.pi / 2))
        w.merge(O.tube([(-r - .004, 0, h - .035), (-r * .85, 0, h + r * .55), (0, 0, h + r * .85), (r * .85, 0, h + r * .55), (r + .004, 0, h - .035)], [.0022] * 5, 6))
        w.merge(O.tube([(-.035, 0, h + r * .85), (.035, 0, h + r * .85)], [.008, .008], 10))
        return [(g, M[mat]), (lid, M[mat]), (lab, SD.mat('label')), (band, M[col]), (w, M[mat] if mat != 'steel' else SD.mat('silver'))]
    return [(g, M[mat]), (lid, M[mat]), (lab, M['paper'])]


@O.variable(3)
def drum(M, mat='drum_orange'):
    """A drum or barrel, 0.88 high so they stack two high. Blue and black ones are moulded plastic (HDPE), as most of
    the photographs show (EFTA00002474, 2471, 2595, 2321): rounded chimes, two moulded rib bands, two bung caps in the
    top; or open-head with a lid and a lever-lock ring, a white lid with a handle on blue (EFTA00002400), a red lid on
    black (EFTA00002595). Red and yellow ones are steel with rolling hoops, or open-head with a clamped lid."""
    import soft_d as SD
    g, b, c, l = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    plastic = mat in ('plastic_blue', 'phone_dark'); form = K.pick('closed', 'open', 'closed' if plastic else 'open')
    body = SD.mat('hdpe_blue') if mat == 'plastic_blue' else SD.mat('hdpe_black') if mat == 'phone_dark' else M[mat]
    if plastic:
        R, H = .29, (.88 if form == 'closed' else .85)        # an open-head one is shorter by its lid, so they still stack
        pr = P().to(R - .03, 0).to(R - .008, .006).to(R, .03).up(.17).to(R - .01, .21).to(R - .01, .25).to(R, .26).up(.36).to(R - .01, .63).to(R - .01, .67).to(R, .68).up(.16).to(R - .008, H - .012).to(R - .03, H)
        if form == 'closed':
            g.merge(K.lathe(pr.to(R - .04, H).to(R - .045, H - .012).to(0, H - .012), 40))
            g.merge(K.lathe(P(R - .045, H - .012).to(R - .03, H + .004).to(R - .02, H + .004).to(R - .035, H - .02), 40))        # the top chime
            for x in (-.15, .15): c.merge(K.lathe(P().to(.035, 0).up(.016).to(.03, .02).to(0, .02), 18), T((x, .05, H - .012))); c.merge(K.Geo().box(-.008, .008, -.026, .026, .02, .03), T((x, .05, H - .012)))
            return [(g, body), (c, body)]
        g.merge(K.lathe(pr.to(R - .012, H).to(R - .012, .04).to(0, .04), 40))
        lid_m = SD.mat('plastic_white') if mat == 'plastic_blue' and K.VIDX != 2 else SD.mat('plastic_red') if mat == 'phone_dark' else SD.mat('hdpe_black')
        l.merge(K.lathe(P().to(R + .008, H - .01).up(.026).to(R - .02, H + .022).to(0, H + .024), 40))
        b.merge(K.lathe(P(R + .008, H - .016).to(R + .016, H - .012).up(.026).to(R + .008, H + .018), 40))           # the lever-lock ring
        b.merge(K.Geo().box(R + .01, R + .04, -.02, .02, H - .02, H + .02)); b.merge(K.Geo().box(R + .035, R + .045, -.1, .02, H - .01, H + .01))
        if mat == 'plastic_blue': l.merge(O.tube([(-.1, 0, H + .022), (-.08, 0, H + .032), (.08, 0, H + .032), (.1, 0, H + .022)], [.006] * 4, 8))
        return [(g, body), (l, lid_m), (b, M['steel'] if mat == 'plastic_blue' else SD.mat('steel_dark'))]
    g.merge(K.lathe(P().to(.285, 0).up(.86).to(.27, .88).to(0, .87), 36))
    for z in (.01, .29, .58, .85): b.merge(K.lathe(P(.285, z).to(.295, z).up(.025).to(.285, z + .025), 36))
    if form == 'open':                         # a clamped lid and its bolt ring
        l.merge(K.lathe(P(0, .87).to(.292, .87).up(.012).to(.27, .885).to(0, .885), 36)); b.merge(K.lathe(P(.29, .862).to(.3, .866).up(.014).to(.29, .884), 36))
        b.merge(K.Geo().box(.295, .32, -.015, .015, .86, .89))
    else:
        for x in (-.15, .15): c.merge(K.lathe(P(0, .87).to(.03, .87).up(.012).to(0, .882), 16), T((x, .05, 0)))
    return [(g, body), (b, M['phone_dark']), (l, body), (c, M['steel'])]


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
def carton(M, w=.46, d=.46, h=.4, open_=False):
    """A brown kraft cardboard carton, taped shut with tan packing tape 48 mm wide over the seam between its two top
    flaps: its sides bellied a little by what is in it, sometimes a white shipping label with a barcode. Or open, its
    four flaps standing up and out (EFTA00000025)."""
    import soft as SF
    import soft_d as SD
    g, t, s, l = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    kraft = K.material('d_kraft_carton', (.4, .25, .1), .85, tex='kraft', tex_scale=.5, neutral=True, bump=.35)
    tapem = K.material('d_tape_tan', (.5, .36, .17), .3, alpha=.88)
    if open_:
        g.merge(SF.rloft([(w - .008, d - .008, .006, 0), (w, d, .008, h - .004), (w - .008, d - .008, .006, h), (w - .016, d - .016, .005, h), (w - .016, d - .016, .005, .01)], n=2))
        for ax, L_, a_ in (('x', w, 1), ('x', w, -1), ('y', d, 1), ('y', d, -1)):
            fl = K.Geo(); fw = (d if ax == 'x' else w) - .01; fh = (L_ / 2 if ax == 'y' else d / 2) * .95; fl.box(-fw / 2, fw / 2, -.002, .002, 0, fh)
            ang = math.radians(K.between(100, 120) if K.VAR else 110) - math.pi / 2
            if ax == 'x': M_ = T((a_ * (w / 2 - .002), 0, h)) @ RZ(math.pi / 2) @ RX(-a_ * ang)
            else: M_ = T((0, a_ * (d / 2 - .002), h)) @ RX(a_ * ang)
            g.merge(fl, M_)
        return [(g, kraft)]
    g.merge(SF.cushion(w - .008, d - .008, h, r=.006, crown=.008, belly=K.between(.002, .006), n_in=3, n_arc=1))
    s.box(-w / 2 + .004, w / 2 - .004, -.0015, .0015, h - .0005, h + .002)
    tape = K.pick('cross', 'run', 'cross')
    t.box(-w / 2 + .01, w / 2 - .01, -.024, .024, h + .002, h + .0035)
    for sx in (-1, 1): t.box(sx * (w / 2 - .002) - .0007, sx * (w / 2 - .002) + .0007, -.024, .024, h * .7, h + .003)
    if tape == 'cross' and K.chance(.7): t.box(-.024, .024, -d / 2 + .01, d / 2 - .01, h + .0036, h + .0045)
    if K.chance(.5) or K.VAR is None:
        lx, lz = K.between(-w * .2, w * .2), K.between(h * .35, h * .65); l.box(lx - .05, lx + .05, -d / 2 - .0015, -d / 2 + .002, lz - .035, lz + .035)
        for i in range(9): bx = lx - .035 + i * .008; s.box(bx, bx + .004 * (1 + i % 2), -d / 2 - .0025, -d / 2 - .0015, lz - .025, lz)      # its barcode
    return [(g, kraft), (t, tapem), (s, M['ink']), (l, M['paper'])]


CARTONS = ((.46, .46, .4), (.6, .4, .4), (.4, .3, .3), (.5, .35, .26))


def duffel(M, mat='nylon_black'):
    """A duffel bag lying on its side."""
    g, h = K.Geo(), K.Geo(); g.merge(O.cyl(.15, .62, 12), T((0, -.31, .15)) @ RX(-math.pi / 2))
    for sy in (-.1, .1): h.merge(O.tube([(-.1, sy, .2), (-.06, sy, .36), (.06, sy, .36), (.1, sy, .2)], [.012] * 4, 4))
    return [(g, M[mat]), (h, M['nylon_grey' if mat != 'nylon_grey' else 'nylon_black'])]


def backpack(M, mat='nylon_navy'):
    """A backpack standing up: its body, a front pocket with its zip, the zip round the top, two padded shoulder straps
    down its back (+y) with their buckles, and the grab loop at the top."""
    import soft as SF
    import soft_d as SD
    g, p, z = K.Geo(), K.Geo(), K.Geo(); g.merge(SF.cushion(.32, .2, .46, r=.07, crown=.06, belly=.01, n_in=3, n_arc=3))
    p.merge(SF.cushion(.24, .07, .22, r=.03, crown=.0, belly=.006, n_in=2, n_arc=2), T((0, -.115, .05)))
    z.merge(SF.ring([(.12 * math.cos(a * math.tau / 24) * .95, -.152, .16 + .1 * math.sin(a * math.tau / 24)) for a in range(13)][::-1] + [(-.11, -.152, .16)], .003, 4) if False else K.Geo().box(-.1, .1, -.152, -.148, .25, .256))
    z.merge(K.Geo().box(-.15, .15, -.004, .004, .455, .461)); z.merge(K.Geo().box(.06, .075, -.16, -.15, .235, .265))
    for sx in (-1, 1):
        strap = [(sx * .08, .1, .43), (sx * .1, .14, .34), (sx * .11, .145, .2), (sx * .11, .125, .08), (sx * .1, .1, .03)]
        p.merge(O.loft([((x_, y_, z_), .03, .012) for x_, y_, z_ in reversed(strap)], 10) if False else SD.rod(strap, .016, up=(1, 0, 0), n=8))
        z.merge(K.Geo().box(sx * .11 - .02, sx * .11 + .02, .13, .15, .12, .15))
    p.merge(O.tube([(-.04, 0, .45), (-.03, 0, .5), (.03, 0, .5), (.04, 0, .45)], [.009] * 4, 8))
    return [(g, M[mat]), (p, M['nylon_black' if mat != 'nylon_black' else 'nylon_grey']), (z, M['phone_dark'])]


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
    """A large round birdcage of reddish-brown stained bamboo (EFTA00002269): a solid base drum 10 cm deep, dense fine
    bars, a band at mid height and one at the shoulder, a domed top of ribs closing to a ring and a hook."""
    g, b = K.Geo(), K.Geo(); n = 56
    b.merge(K.lathe(P().to(r + .02, 0).up(.1).to(r + .025, .105).to(r + .025, .115).to(r - .01, .115).to(r - .01, .02).to(0, .02), 36))
    for i in range(n): a = i * math.tau / n; g.merge(O.cyl(.004, h - .08, 6), T((r * math.cos(a), r * math.sin(a), .11)))
    for z in (.11 + (h - .08) * .45, .11 + h - .08): b.merge(K.lathe(P(r - .01, z).to(r + .012, z).up(.022).to(r - .01, z + .022).to(r - .01, z), 36))
    top = .11 + h - .08 + .02
    for i in range(28):
        a = i * math.tau / 28; g.merge(O.tube([(r * q * math.cos(a), r * q * math.sin(a), top + zz) for q, zz in ((1, 0), (.9, .09), (.65, .17), (.32, .22), (.08, .235))], [.004] * 5, 4))
    b.merge(K.lathe(P(.02, top + .225).to(.035, top + .225).up(.02).to(.02, top + .245).to(.02, top + .225), 16))
    b.merge(O.tube([(0, 0, top + .24), (0, 0, top + .29), (.03, 0, top + .32), (.05, 0, top + .29), (.035, 0, top + .27)], [.005] * 5, 6))
    m = K.material('d_bamboo_stained', (.16, .055, .016), .4)
    return [(g, m), (b, m)]


def trash_can(M, mat='phone_dark', liner='cloth_white'):
    """A waste bin: a tapered round bin with a plastic liner bag folded over its rim, drooping in soft folds (black,
    white, grey; blue with a white liner, EFTA00000418); a brushed stainless step can with its black lid and foot pedal
    (EFTA00002029, 962, 870; mat 'steel'); or a woven wastebasket, orange-brown (EFTA00000815, 1155; mat 'wicker')."""
    import soft_d as SD
    g, l, k = K.Geo(), K.Geo(), K.Geo()
    if mat == 'steel':                         # the step can: a cylinder, a black lid band and domed lid hinged at the back, a pedal
        R, H = .15, .6
        g.merge(K.lathe(P().to(R - .01, 0).to(R, .015).up(H - .05).to(R - .002, H - .03).to(0, H - .03), 40))
        k.merge(K.lathe(P(0, H - .035).to(R + .004, H - .035).up(.03).to(R, H).to(R * .7, H + .03).to(0, H + .04), 40))
        k.merge(K.Geo().box(-.05, .05, -R - .07, -R + .02, .02, .045)); k.merge(K.Geo().box(-.04, .04, -R - .01, -R + .02, .015, .06))
        k.box(-.04, .04, R - .01, R + .025, H - .06, H - .02)
        return [(g, SD.mat('brushed')), (k, SD.mat('plastic_black'))]
    if mat == 'wicker':                        # a woven wastebasket, its rim rolled
        g.merge(K.lathe(P().to(.11, 0).to(.135, .3).to(.125, .3).to(.1, .012).to(0, .012), 32))
        k.merge(SD.braid([(.136 * math.cos(t * math.tau / 40), .136 * math.sin(t * math.tau / 40), .298) for t in range(40)], .011))
        k.merge(SD.braid([(.112 * math.cos(t * math.tau / 40), .112 * math.sin(t * math.tau / 40), .008) for t in range(40)], .009))
        return [(g, SD.mat('wicker_orange')), (k, SD.mat('wicker_orange'))]
    g.merge(K.lathe(P().to(.125, 0).to(.155, .36).to(.148, .36).to(.12, .012).to(0, .012), 32))
    # the liner: a thin bag over the rim, drooping outside in soft folds and scallops
    ring = []
    for i in range(48):
        a = i * math.tau / 48; dz = .04 + .018 * math.sin(a * 3 + 1) ** 2 + .006 * math.sin(a * 7); ring.append((a, dz))
    vs, fs = [], []
    for a, dz in ring:
        c, s_ = math.cos(a), math.sin(a)
        for r_, z_ in ((.14, .3), (.152, .358), (.158, .366), (.162, .36), (.161 + .003 * math.sin(a * 9), .366 - dz)): vs.append((r_ * c, r_ * s_, z_))
    for i in range(48):
        j = (i + 1) % 48
        for q in range(4): fs.append((i * 5 + q, j * 5 + q, j * 5 + q + 1, i * 5 + q + 1))
    l.add(vs, fs); l.add([(x * .995, y * .995, z) for x, y, z in vs], [tuple(reversed(f_)) for f_ in fs])
    return [(g, M[mat] if mat in M else SD.mat(mat)), (l, M[liner])]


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
    """The bedside table of honey oak (EFTA00001963, 1964): a curved front, its quarter-round drawer swung out on its
    pivot at the front corner, and lying in the drawer in rows ten wristwatches, dark straps and steel bracelets, two
    with blue faces, and a clear plastic bag."""
    import soft as SF
    import soft_d as SD
    g, d, st, dk, fc, bl, wh, bag = (K.Geo() for _ in range(8)); oak = SD.mat('honey_oak')
    W, D, H = .5, .42, .6; arc = [(-W / 2 + W * i / 16, -D / 2 - .04 * math.sin(math.pi * i / 16)) for i in range(17)]   # the front bows out
    outline = [(W / 2, D / 2), (-W / 2, D / 2)] + arc
    g.merge(SD.extrude_xy([(x * 1.04, y * 1.04 - (.004 if y < 0 else -.004)) for x, y in outline], H - .03, H))      # the top
    for z0_, z1_ in ((.3, H - .03), (.08, .16)):                                                                       # the carcass above the open drawer, and below it
        g.box(-W / 2, W / 2, -D / 2 + .01, D / 2, z0_, z1_)
        g.add([(x, y + .01, z) for x, y in arc for z in (z0_, z1_)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(16)])          # its bowed front
        for zz, flip in ((z1_, False), (z0_, True)):
            f_ = [(x, y + .01, zz) for x, y in arc]; base = len(g.v); g.add(f_, [tuple(range(len(f_)))[::-1] if not flip else tuple(range(len(f_)))])
    g.box(W / 2 - .015, W / 2, -D / 2 + .01, D / 2 - .015, .16, .3); g.box(-W / 2, -W / 2 + .015, -D / 2 + .01, D / 2 - .015, .16, .3)    # sides and back round the drawer's opening
    g.box(-W / 2, W / 2, D / 2 - .015, D / 2, .16, .3)
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(SF.tapered_leg(.08, .045, .035), T((sx * (W / 2 - .04), sy * (D / 2 - .05), 0)))
    # the drawer: a quarter-round, pivoted at the front left corner, swung out 70 degrees
    R = .44; z0 = .165; z1 = .29; piv = (-W / 2 + .02, -D / 2 + .01); sw = math.radians(70)
    Mp = T((piv[0], piv[1], 0)) @ RZ(-sw)
    fan = [(0, 0)] + [(R * math.cos(-math.pi / 2 + math.pi / 2 * i / 12) * 0 + R * math.sin(math.pi / 2 * i / 12), R * math.cos(math.pi / 2 * i / 12)) for i in range(13)]
    fan = [(x, y) for x, y in fan]
    d.merge(SD.extrude_xy(fan, z0, z0 + .012), Mp)
    for i in range(12):
        a0, a1 = math.pi / 2 * i / 12, math.pi / 2 * (i + 1) / 12
        p0 = (R * math.sin(a0), R * math.cos(a0)); p1 = (R * math.sin(a1), R * math.cos(a1))
        d.merge(K.Geo().add([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1), (p0[0] * .96, p0[1] * .96, z0), (p1[0] * .96, p1[1] * .96, z0), (p1[0] * .96, p1[1] * .96, z1), (p0[0] * .96, p0[1] * .96, z1)],
                            [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)]), Mp)
    for (ax, ay) in ((0, 1), (1, 0)): d.merge(K.Geo().box(0 if ax == 0 else 0, .012 if ax == 0 else R, 0, R if ax == 0 else .012, z0, z1), Mp)
    k = K.Geo(); k.merge(SF.knob(.014, .02), Mp @ T((R * .7, R * .7, (z0 + z1) / 2)) @ RZ(-math.pi * .75))
    # ten watches in rows, lying on their straps
    spots = [(.07 + i * .075, .1 + j * .085) for j in range(4) for i in range(4) if math.hypot(.07 + i * .075, .1 + j * .085) < R - .07][:10]
    for n_, (x, y) in enumerate(spots):
        Mw = Mp @ T((x, y, z0 + .012)) @ RZ(.3 * math.sin(n_ * 2.1)); steel = n_ % 3 == 1
        band = K.Geo().merge(SF.ring(SF.rrect(.02, .085, .009, 0, 3), .006, 4) if False else SF.cushion(.022, .1, .006, r=.003, n_in=2, n_arc=1))
        (st if steel else dk).merge(band, Mw)
        st.merge(K.lathe(P().to(.019, 0).up(.011).to(.017, .013).to(0, .013), 20), Mw @ T((0, 0, .004)))
        (bl if n_ in (2, 7) else fc if n_ % 2 else wh).merge(K.lathe(P().to(.015, 0).to(0, 0), 20), Mw @ T((0, 0, .0175)))
    bag.merge(SF.cushion(.16, .12, .02, r=.008, crown=.3, n_in=3, n_arc=2), Mp @ T((.08, .33, z0 + .012)) @ RZ(.4))
    return [(g, oak), (d, oak), (k, M['brass']), (st, M['steel']), (dk, M['phone_dark']), (fc, M['phone_dark']), (bl, K.material('d_watch_blue', (.02, .07, .3), .2)),
            (wh, SD.mat('enamel_white')), (bag, K.material('d_bag_clear', (.9, .92, .93), .1, alpha=.3, spec=.9))]


@O.variable(6)
def bowl(M, r=.09):
    """A bowl with a rounded body on a foot ring: white glazed (most); grey stone (EFTA00000307); clear glass, as the
    candy bowls are; white with a spiky surface (EFTA00001521)."""
    import soft_d as SD
    form = K.pick('white', 'white', 'stone', 'white', 'glass', 'spiky'); g, x = K.Geo(), K.Geo()
    outer = [(r * .38, 0), (r * .42, .006), (r * .55, .012), (r * .82, .03), (r * .96, .055), (r, .072)]
    g.merge(K.lathe(SD.vessel(outer, .005 if form != 'stone' else .012, .07, 3), 36))
    if form == 'spiky':
        for i in range(14):
            for j, (rr, z) in enumerate(((r * .7, .024), (r * .9, .045), (r * .99, .064))):
                a = (i + .5 * (j % 2)) * math.tau / 14; n_ = Vector((math.cos(a) * .9, math.sin(a) * .9, -.4 + j * .2)).normalized()
                x.merge(K.lathe(P().to(.006, 0).to(0, .016), 6), T((rr * math.cos(a), rr * math.sin(a), z)) @ n_.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    m = dict(white=M['ceramic'], stone=K.material('d_stone_bowl', (.42, .41, .39), .75, tex='granite_tile', tex_scale=.3), glass=SD.mat('glass'), spiky=M['ceramic'])[form]
    return [(g, m), (x, m)]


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
    """A white headless torso form as a shop stands on a shelf (EFTA00000275): a smooth body turned through many
    sections, hips, waist and a shaped bust, the shoulders sloping to the neck, a wooden neck cap with its knob."""
    import soft_d as SD
    # (z, half-width, half-depth, forward offset of the front)
    tab = [(0, .15, .1, 0), (.06, .165, .11, 0), (.14, .17, .115, 0), (.24, .14, .095, 0), (.3, .125, .088, 0), (.38, .135, .095, -.005), (.44, .15, .11, -.018), (.5, .155, .108, -.016),
           (.56, .17, .095, -.006), (.6, .18, .085, 0), (.63, .14, .07, 0), (.655, .07, .055, 0), (.68, .052, .05, 0), (.72, .05, .05, 0)]
    secs = []
    for i in range(len(tab) - 1):
        for k in range(3):
            t = k / 3; a_, b_ = tab[i], tab[i + 1]; s_ = t * t * (3 - 2 * t)
            z, hw, hd, f = (a_[j] + (b_[j] - a_[j]) * s_ for j in range(4)); secs.append(((0, f, z), hw, hd + abs(f)))
    secs.append(((0, 0, .72), .05, .05))
    g = SD.fold_loft(secs, 32)
    cap = K.lathe(P(0, .72).to(.056, .72).up(.012).to(.03, .74).to(.012, .75).to(.018, .77).to(0, .78), 24)
    return [(g, M['white_enamel']), (cap, SD.mat('walnut'))]
