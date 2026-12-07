"""Objects from the files, modelled for the REDACTED rebuild from the screened DOJ photographs.

Each builder returns a list of (Geo, material) parts in metres, standing on z = 0 at the origin. `make(name, parts)`
turns them into one Blender object per material, joined under an empty-free single mesh so it can be instanced.
"""
import math

import bpy
from mathutils import Matrix, Vector

import kit as K

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')


def mats():
    return dict(
        phone=K.material('phone_plastic', (.78, .77, .72), .45), phone_dark=K.material('phone_dark', (.05, .05, .055), .4), lcd=K.material('phone_lcd', (.25, .32, .28), .2),
        card=K.material('card_white', (.86, .85, .80), .75), card_brown=K.material('card_brown', tex='plywood', tex_scale=.6, tint=(.72, .56, .38), rough=.8), paper=K.material('paper', (.9, .89, .84), .8),
        ink=K.material('ink', (.04, .04, .045), .6), steel=K.material('steel', (.55, .56, .58), .35, 1.0), wire=K.material('wire', (.08, .08, .08), .5, 1.0),
        red=K.material('ext_red', (.62, .03, .03), .3), brass=K.material('brass', (.8, .6, .25), .3, 1.0), black=K.material('black_rubber', (.02, .02, .02), .6),
        white_enamel=K.material('white_enamel', (.85, .85, .83), .25), green_glow=K.material('exit_green', (.0, .3, .1), .4, emit=(.05, 1.0, .3), emit_strength=6),
        exit_red=K.material('exit_red', (.3, .0, .0), .4, emit=(1.0, .08, .04), emit_strength=6), towel=K.material('towel', tex='poly_wool_herringbone', tex_scale=.25, tint=(.93, .92, .88), rough=.9),
        leather_tan=K.material('leather_tan', (.62, .45, .22), .45), vinyl=K.material('vinyl_cream', (.8, .76, .66), .4), chrome=K.material('chrome', (.8, .8, .82), .08, 1.0),
        orange_vinyl=K.material('orange_vinyl', (.82, .30, .04), .42), grey_enamel=K.material('grey_enamel', (.36, .37, .38), .35),
        mask_yellow=K.material('mask_yellow', (.72, .52, .14), .55), mask_brown=K.material('mask_brown', (.36, .2, .09), .55), mask_hair=K.material('mask_hair', (.025, .02, .018), .7),
        wicker=K.material('wicker', (.52, .38, .2), .8), turtle=K.material('turtle_green', (.1, .35, .16), .3), screen=K.material('screen_off', (.01, .01, .012), .08),
        alu=K.material('aluminium', (.75, .76, .77), .3, 1.0), plank=K.material('dark_plank', tex='dark_planks', tex_scale=2.4, rough=.4, bump=.5),
        trunk=K.material('trunk_wood', tex='plywood', tex_scale=1.4, tint=(.55, .36, .2), rough=.55), bark=K.material('trunk_bark', tex='bark_brown_02', tex_scale=.8, rough=.9),
        tarp=K.material('blue_tarp', (.01, .12, .62), .38), fur=K.material('dark_fur', (.05, .03, .02), 1.0, spec=.1), horn=K.material('horn', (.2, .15, .1), .25), bone=K.material('bone', (.8, .76, .66), .6),
        stone_grey=K.material('stone_grey', (.36, .36, .35), .85), stone_brown=K.material('stone_brown', (.32, .23, .16), .85), stone_tan=K.material('stone_tan', (.55, .46, .33), .85), mortar=K.material('mortar', (.25, .24, .22), .95),
        terracotta=K.material('terracotta', tex='large_floor_tiles_02', tex_scale=1.2, tint=(.75, .3, .17), rough=.5),
        book_red=K.material('book_red', (.35, .05, .04), .6), book_green=K.material('book_green', (.05, .18, .1), .6), book_navy=K.material('book_navy', (.04, .06, .2), .6),
        book_tan=K.material('book_tan', (.55, .42, .25), .7), book_black=K.material('book_black', (.03, .03, .03), .5), carpet_dark=K.material('carpet_dark', tex='poly_wool_herringbone', tex_scale=.6, tint=(.12, .1, .16), rough=.95),
        shade=K.material('lamp_shade', (.9, .85, .7), .8, emit=(1, .8, .5), emit_strength=3), sheet=K.material('dust_sheet', (.78, .77, .73), .9),
        towel_blue=K.material('towel_blue', tex='poly_wool_herringbone', tex_scale=.25, tint=(.12, .2, .5), rough=.9), bronze=K.material('bronze', (.25, .17, .09), .4, 1.0), paving=K.material('paving', tex='rectangular_paving', tex_scale=1.2, rough=.8),
        case_black=K.material('case_black', (.03, .03, .035), .55), case_navy=K.material('case_navy', (.04, .06, .14), .5), case_tan=K.material('case_tan', (.42, .3, .18), .6), case_alu=K.material('case_alu', (.6, .61, .62), .3, 1.0),
        wood=K.material('table_wood', tex='dark_paneled_wood', tex_scale=1.2, rough=.35), linen=K.material('linen', (.9, .89, .86), .85), glass=K.material('clear_glass', (.9, .95, .95), .02, 0, alpha=.25),
    )


def rounded_box(w, d, h, r=.01, seg=3):
    """A box with rounded vertical edges, centred on x/y, on z = 0."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, math.pi / 2), (-w / 2 + r, -d / 2 + r, math.pi), (w / 2 - r, -d / 2 + r, 3 * math.pi / 2)):
        for i in range(seg + 1): a = a0 + math.pi / 2 * i / seg; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    n = len(pts); g = K.Geo()
    g.add([(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))])
    return g


def telephone(M, off_hook=True):
    """A multi-line desk telephone, as on the desks and floors of the search photographs: wedge base, display, keys, coiled cord."""
    body, dark, lcd = K.Geo(), K.Geo(), K.Geo()
    w, d, h0, h1 = .22, .235, .028, .085   # wedge: low at the front, high at the back
    v = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, -d / 2, h0), (w / 2, -d / 2, h0), (w / 2, d / 2, h1), (-w / 2, d / 2, h1)]
    body.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    slope = math.atan2(h1 - h0, d); top = lambda x, y, z=0: T((x, y, h0 + (y + d / 2) / d * (h1 - h0) + z)) @ RX(slope)
    lcd.merge(K.Geo().box(-.035, .075, -.018, .018, 0, .003), top(.01, .075))
    for r in range(4):
        for c in range(3): dark.merge(K.Geo().box(-.011, .011, -.008, .008, 0, .005), top(-.005 + c * .03, -.085 + r * .026))
    for r in range(6): dark.merge(K.Geo().box(-.009, .009, -.006, .006, 0, .004), top(.085, -.085 + r * .022))
    body.merge(K.Geo().box(-.03, .03, -.1, .1, 0, .012), top(-.078, 0))  # cradle
    hs = K.Geo(); hs.merge(rounded_box(.045, .2, .028, .012)); hs.merge(rounded_box(.05, .055, .04, .014), T((0, -.075, 0))); hs.merge(rounded_box(.05, .055, .04, .014), T((0, .075, 0)))
    cord = K.Geo(); pts = []
    if off_hook:
        Hm = T((-.21, -.02, .0)) @ RZ(.5) @ T((0, 0, .028)) @ RX(math.pi)
        a, b = Vector((-.1, -.11, .012)), Hm @ Vector((0, -.1, .0))
    else:
        Hm = top(-.078, 0, .012); a, b = Vector((-.1, -.11, .012)), Hm @ Vector((0, -.1, .01))
    body.merge(hs, Hm)
    n = 90
    for i in range(n + 1):
        u = i / n; p = a.lerp(b, u) + Vector((0, -.05 * math.sin(math.pi * u), 0)); ang = u * 26 * math.pi
        pts.append((p.x + .006 * math.cos(ang), p.y, max(.004, .008 + .006 * math.sin(ang))))
    cord.merge(K.sweep(K.Profile(-.0015, -.0015).to(.0015, -.0015).to(.0015, .0015).to(-.0015, .0015), pts, up=(0, 0, 1), caps=False))
    return [(body, M['phone']), (dark, M['phone_dark']), (lcd, M['lcd']), (cord, M['phone_dark'])]


def banker_box(M):
    """A white banker's box with its lid and hand holes, as shelved by the dozen behind placard GG."""
    w, d, h = .31, .39, .255; box, lid, hole = K.Geo(), K.Geo(), K.Geo()
    box.box(-w / 2, w / 2, -d / 2, d / 2, 0, h - .01); lid.box(-w / 2 - .006, w / 2 + .006, -d / 2 - .006, d / 2 + .006, h - .07, h)
    for sy in (-1, 1): hole.box(-.045, .045, sy * (d / 2 + .0065) - .001, sy * (d / 2 + .0065) + .001, h * .52, h * .52 + .028)
    lab = K.Geo().box(-.07, .07, -d / 2 - .0072, -d / 2 - .0068, .06, .11)
    return [(box, M['card']), (lid, M['card']), (hole, M['ink']), (lab, M['paper'])]


def fire_extinguisher(M):
    body = K.lathe(K.Profile().to(.062, 0).up(.01).to(.066, .02).up(.33).curve(-.04, .06, lambda u: (math.sin(u * math.pi / 2), 1 - math.cos(u * math.pi / 2) ** .6), 6).up(.03).to(0, .45), 20)
    top = K.Geo().box(-.015, .015, -.02, .02, .45, .5); top.box(-.01, .01, -.02, .09, .5, .512); top.box(-.01, .01, -.02, .07, .47, .478)
    hose = K.sweep(K.Profile(-.008, -.008).to(.008, -.008).to(.008, .008).to(-.008, .008), [(0, -.02, .47), (0, -.07, .45), (0, -.085, .32), (0, -.075, .14)], up=(1, 0, 0), caps=True)
    label = K.lathe(K.Profile(.0665, .16).up(.12), 20, -1.0, 1.0)
    return [(body, M['red']), (top, M['steel']), (hose, M['black']), (label, M['paper'])]


def exit_sign(M, green=False):
    case = K.Geo().box(-.17, .17, -.025, .025, 0, .2); face = K.Geo()
    # EXIT in block strokes, 6 cm tall
    x = -.125; s = .012
    def bar(x0, x1, z0, z1): face.box(x0, x1, -.0265, -.0255, z0, z1); face.box(x0, x1, .0255, .0265, z0, z1)
    for ch in 'EXIT':
        if ch == 'E': bar(x, x + s, .06, .14); [bar(x, x + .045, z, z + s) for z in (.06, .094, .128)]
        if ch == 'X': [bar(x + .0038 * i, x + .0038 * i + s, .06 + .0073 * i, .06 + .0073 * i + .0074) for i in range(11)]; [bar(x + .038 - .0038 * i, x + .038 - .0038 * i + s, .06 + .0073 * i, .06 + .0073 * i + .0074) for i in range(11)]
        if ch == 'I': bar(x + .012, x + .012 + s, .06, .14)
        if ch == 'T': bar(x + .017, x + .017 + s, .06, .14); bar(x, x + .046, .128, .14)
        x += .062 if ch != 'I' else .042
    return [(case, M['white_enamel']), (face, M['green_glow' if green else 'exit_red'])]


def towel_stack(M, n=8, mat='towel'):
    g = K.Geo()
    for i in range(n): g.merge(rounded_box(.34, .26, .034, .016, 4), T((0, 0, i * .035)) @ RZ(.02 * math.sin(i * 2.1)))
    return [(g, M[mat])]


def massage_table(M):
    top = rounded_box(.72, 1.85, .075, .1, 6); legs = K.Geo(); pad = K.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1): legs.box(sx * .3 - .02, sx * .3 + .02, sy * .78 - .02, sy * .78 + .02, 0, .68)
    legs.box(-.3, .3, -.79, -.77, .25, .28); legs.box(-.3, .3, .77, .79, .25, .28)
    pad.merge(top, T((0, 0, .68))); head = K.lathe(K.Profile(.07, 0).to(.14, 0).ovolo(.01, .03).up(.02).to(.075, .06).to(.07, 0), 20); pad.merge(head, T((0, 1.08, .7)))
    sheet = K.Geo().merge(rounded_box(.73, 1.5, .012, .1, 6), T((0, -.15, .755)))
    return [(legs, M['wood']), (pad, M['vinyl']), (sheet, M['linen'])]


def dental_chair(M, upholstery='leather_tan', base_mat='white_enamel', wheels=False):
    """The dental chair with its lamp arm. Tan on a white pedestal in EFTA01340956; orange on a grey wheeled base in the
    room of masks (EFTA00001853, EFTA00002013)."""
    up, base, arm, lamp = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if wheels:
        for sx in (-1, 1):
            for sy in (-1, 1): arm.merge(K.lathe(K.Profile().to(.035, 0).up(.03).to(0, .03), 10), T((sx * .27, sy * .42, .035)) @ RY(math.pi / 2) @ T((0, 0, -.015)))
    base.merge(rounded_box(.5, .8, .12, .12, 5)); base.merge(K.lathe(K.Profile().to(.13, 0).up(.36).to(0, .36), 16), T((0, .05, .12)))
    up.merge(rounded_box(.52, .52, .1, .1, 5), T((0, .05, .48)))                                       # seat
    up.merge(rounded_box(.5, .8, .09, .12, 5), T((0, .62, .5)) @ RX(math.radians(52)) @ T((0, .3, 0)))  # back
    up.merge(rounded_box(.26, .26, .08, .08, 5), T((0, 1.12, 1.18)) @ RX(math.radians(52)))             # headrest
    up.merge(rounded_box(.46, .62, .08, .1, 5), T((0, -.28, .47)) @ RX(math.radians(-14)) @ T((0, -.3, 0)))  # leg rest
    for sx in (-1, 1): base.merge(rounded_box(.06, .34, .04, .018), T((sx * .3, .2, .66)))
    post = K.lathe(K.Profile().to(.035, 0).up(1.75).to(0, 1.75), 12); arm.merge(post, T((-.42, .5, .12)))
    seg = K.sweep(K.Profile(-.018, -.018).to(.018, -.018).to(.018, .018).to(-.018, .018), [(-.42, .5, 1.85), (-.1, .25, 2.05), (.25, .05, 1.85)], up=(0, 0, 1)); arm.merge(seg)
    lamp.merge(rounded_box(.26, .18, .08, .05, 4), T((.25, .05, 1.72)) @ RX(math.radians(-25))); arm.merge(K.Geo().box(-.42 - .22, -.42 + .22, .5 - .15, .5 + .15, .98, 1.01))
    glow = K.Geo().box(-.1, .1, -.06, .06, -.004, 0)
    return [(up, M[upholstery]), (base, M[base_mat]), (arm, M['white_enamel']), (lamp, M['white_enamel']), (K.Geo().merge(glow, T((.25, .05, 1.72)) @ RX(math.radians(-25))), K.material('exam_light', (1, 1, 1), .3, emit=(1, .97, .9), emit_strength=30))]


def mask(M, seed=0, size=None, colour=None, plain=False):
    """A wall mask shaped like a human face, yellow or brown with dark hair, as the room of the dental chair has them at
    different heights (EFTA00001858, EFTA00001862, EFTA00002013). The features are generic: nobody's likeness."""
    import random
    r = random.Random(seed); W, H = r.uniform(.22, .28), r.uniform(.31, .4); N = r.uniform(.045, .08); tash = r.random() < .6; hair = r.random() < .8
    if size: W, H = size
    if plain: tash = hair = False
    D = r.uniform(.08, .11); brow = r.uniform(.012, .022); lip = r.uniform(.012, .02); hl = r.uniform(.5, .68)
    g = math.exp

    def depth(u, v):
        rr = min(1, u * u + v * v); z = D * math.sqrt(1 - rr); au = abs(u)
        if v > .3: n = .35 * g(-((v - .3) / .15) ** 2); su = .09
        elif v > -.2: t = (.3 - v) / .5; n = .35 + .65 * t; su = .09 + .09 * t
        else: n = g(-((v + .2) / .06) ** 2); su = .18
        z += N * n * g(-(u / su) ** 2)
        z -= .02 * g(-((au - .42) / .2) ** 2 - ((v - .18) / .1) ** 2); z += brow * g(-((au - .42) / .28) ** 2 - ((v - .36) / .07) ** 2)
        z += .01 * g(-((au - .55) / .25) ** 2 - ((v + .12) / .22) ** 2)
        z += lip * (g(-(u / .28) ** 2 - ((v + .47) / .045) ** 2) + g(-(u / .24) ** 2 - ((v + .58) / .05) ** 2)) - .6 * lip * g(-(u / .3) ** 2 - ((v + .525) / .02) ** 2)
        z += .012 * g(-(u / .3) ** 2 - ((v + .8) / .12) ** 2)
        if tash and -.44 < v < -.27 and au < .42: z += .007
        return z * (1 - rr * rr) + .004

    nr, ns = 16, 40; face, dark = K.Geo(), K.Geo()
    P = lambda i, j: ((i / nr) * math.cos(j * math.tau / ns), (i / nr) * math.sin(j * math.tau / ns))
    pos = lambda u, v: (u * W / 2, depth(u, v), v * H / 2)
    for i in range(nr):
        for j in range(ns):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; cu = sum(p[0] for p in q) / 4; cv = sum(p[1] for p in q) / 4
            is_dark = (hair and cv > hl - .25 * cu * cu) or (tash and -.44 < cv < -.27 and abs(cu) < .42)
            (dark if is_dark else face).add([pos(*p) for p in (q if i else q[1:])], [(0, 3, 2, 1) if i else (0, 2, 1)])
    rim = K.Geo().add([pos(*P(nr, j)) for j in range(ns)] + [(P(nr, j)[0] * W / 2, 0, P(nr, j)[1] * H / 2) for j in range(ns)], [(j, ns + j, ns + (j + 1) % ns, (j + 1) % ns) for j in range(ns)])
    face.merge(rim)
    return [(face, M[colour or ('mask_yellow' if r.random() < .6 else 'mask_brown')]), (dark, M['mask_hair'])]


def dental_unit(M):
    """The white delivery unit beside the chair: cart, articulated arm, tray of handpieces, hoses."""
    body, hose, dark = K.Geo(), K.Geo(), K.Geo()
    body.merge(rounded_box(.42, .5, .78, .05, 4)); body.merge(K.lathe(K.Profile().to(.03, 0).up(.5).to(0, .5), 10), T((0, .1, .78)))
    body.merge(K.sweep(K.Profile(-.02, -.015).to(.02, -.015).to(.02, .015).to(-.02, .015), [(0, .1, 1.26), (.3, -.1, 1.34), (.62, -.2, 1.12)], up=(0, 0, 1)))
    body.merge(rounded_box(.34, .24, .035, .03, 3), T((.62, -.2, 1.08))); dark.box(.5, .74, -.335, -.325, 1.085, 1.11)
    for k in range(4):
        x = .5 + k * .08; hose.merge(K.sweep(K.Profile(-.005, -.005).to(.005, -.005).to(.005, .005).to(-.005, .005), [(x, -.33, 1.09), (x, -.37, .9), (x * .6, -.3, .55), (.1, -.26, .62)], up=(1, 0, 0), caps=False))
        body.merge(K.lathe(K.Profile().to(.008, 0).up(.11).to(0, .11), 8), T((x, -.33, 1.09)) @ RX(math.radians(25)))
    body.merge(rounded_box(.2, .05, .14, .012), T((-.05, -.27, .82)))
    for sx in (-1, 1):
        for sy in (-1, 1): dark.merge(K.lathe(K.Profile().to(.03, 0).up(.025).to(0, .025), 10), T((sx * .17, sy * .2, .03)) @ RY(math.pi / 2) @ T((0, 0, -.0125)))
    return [(body, M['white_enamel']), (hose, M['grey_enamel']), (dark, M['phone_dark'])]


def operatory_counter(M):
    """The long white cabinet of drawers with its sink, and what stands on it: an iMac, an office telephone, a green
    turtle, a tray with binoculars (EFTA00001858, EFTA00002014)."""
    L, Dp, Hc = 2.6, .58, .9; body, pulls, top, things, screen, turtle, dark = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    body.box(-L / 2, L / 2, -Dp / 2 + .03, Dp / 2, .08, Hc - .04); top.box(-L / 2 - .01, L / 2 + .01, -Dp / 2, Dp / 2 + .01, Hc - .04, Hc)
    for c in range(5):
        x0 = -L / 2 + .02 + c * (L - .04) / 5; x1 = x0 + (L - .04) / 5 - .012
        for rI in range(4):
            z0 = .1 + rI * .19; body.box(x0, x1, -Dp / 2 + .012, -Dp / 2 + .03, z0, z0 + .178); pulls.box((x0 + x1) / 2 - .06, (x0 + x1) / 2 + .06, -Dp / 2, -Dp / 2 + .012, z0 + .12, z0 + .132)
    top.merge(rounded_box(.42, .34, .015, .06, 4), T((-.85, .02, Hc))); dark.merge(rounded_box(.36, .28, .004, .05, 4), T((-.85, .02, Hc + .0125)))   # basin
    pulls.merge(K.sweep(K.Profile(-.009, -.009).to(.009, -.009).to(.009, .009).to(-.009, .009), [(-.85, .22, Hc), (-.85, .22, Hc + .2), (-.85, .1, Hc + .24), (-.85, .06, Hc + .19)], up=(1, 0, 0)))
    things.merge(rounded_box(.2, .16, .008, .02), T((-.2, .12, Hc))); things.merge(K.Geo().box(-.035, .035, -.004, .004, 0, .16), T((-.2, .15, Hc)) @ RX(math.radians(-8)))
    things.merge(K.Geo().box(-.27, .27, -.008, .008, 0, .42), T((-.2, .1, Hc + .1)) @ RX(math.radians(-5))); screen.merge(K.Geo().box(-.255, .255, -.001, .001, .09, .405), T((-.2, .091, Hc + .1)) @ RX(math.radians(-5)))
    shell = K.lathe(K.Profile().to(.07, 0).curve(-.07, .05, lambda u: (1 - math.cos(u * math.pi / 2), math.sin(u * math.pi / 2)), 6), 14); turtle.merge(shell, T((.72, .02, Hc + .012)) @ Matrix.Diagonal((1.25, 1, 1, 1)))
    turtle.merge(rounded_box(.04, .04, .03, .015), T((.83, .02, Hc + .012)))
    for sx in (-1, 1):
        for sy in (-1, 1): turtle.merge(rounded_box(.03, .03, .014, .01), T((.72 + sx * .06, .02 + sy * .055, Hc)))
    things.merge(rounded_box(.3, .2, .012, .02), T((1.02, .0, Hc)))
    for sy in (-1, 1): dark.merge(K.lathe(K.Profile().to(.022, 0).up(.1).to(.03, .11).up(.03).to(0, .14), 12), T((1.02 - .07, sy * .033, Hc + .04)) @ RY(math.pi / 2))
    return [(body, M['white_enamel']), (top, M['white_enamel']), (pulls, M['chrome']), (things, M['alu']), (screen, M['screen']), (turtle, M['turtle']), (dark, M['phone_dark'])]


def basket_stack(M, n=3):
    """Woven baskets of varying sizes stacked on the floor (EFTA00001857)."""
    g = K.Geo(); z = 0
    for i in range(n):
        r0 = .26 - i * .055; h = .3 - i * .05
        g.merge(K.lathe(K.Profile().to(r0 * .8, 0).curve(r0 * .2, h * .5, lambda u: (math.sin(u * math.pi / 2), u), 5).curve(-r0 * .12, h * .5, lambda u: (u * u, u), 4).to(r0 * .82, h + .012).to(r0 * .8, h - .01).to(r0 * .75, .02).to(0, .02), 22), T((.02 * math.sin(i * 2.3), .02 * math.cos(i * 1.7), z))); z += h * .96
    return [(g, M['wicker'])]


def exam_table(M):
    """The white examination table with white cushions stacked on it (EFTA00002013)."""
    frame, pad = K.Geo(), K.Geo()
    frame.box(-.36, .36, -.92, .92, .5, .62)
    for sx in (-1, 1):
        for sy in (-1, 1): frame.box(sx * .3 - .025, sx * .3 + .025, sy * .82 - .025, sy * .82 + .025, 0, .5)
    pad.merge(rounded_box(.74, 1.88, .09, .08, 5), T((0, 0, .62)))
    for i in range(3): pad.merge(rounded_box(.62, .62, .11, .1, 5), T((.02 * i, -.5 + .03 * i, .71 + i * .112)) @ RZ(.06 * i))
    return [(frame, M['white_enamel']), (pad, M['vinyl'])]


def white_chair(M):
    g = K.Geo(); g.merge(rounded_box(.44, .44, .035, .06, 4), T((0, 0, .43))); g.merge(rounded_box(.44, .035, .42, .015, 3), T((0, .2, .46)) @ RX(math.radians(-7)))
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(K.lathe(K.Profile().to(.014, 0).up(.43).to(0, .43), 8), T((sx * .18, sy * .18, 0)))
    return [(g, M['white_enamel'])]


def hourglass_stool(M):
    return [(K.lathe(K.Profile().to(.17, 0).curve(-.08, .23, lambda u: (math.sin(u * math.pi / 2), u), 6).curve(.08, .23, lambda u: (1 - math.cos(u * math.pi / 2), u), 6).to(0, .46), 22), M['white_enamel'])]


def tube(path, radii, seg=8):
    """A tapering tube along a path (a horn, a branch): one ring per point, radius per point."""
    g = K.Geo(); pts = [Vector(p) for p in path]; n = len(pts); rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1)))
        if u.length < 1e-4: u = t.cross(Vector((1, 0, 0)))
        u.normalize(); v = t.cross(u)
        rings.append([tuple(p + (u * math.cos(a * math.tau / seg) + v * math.sin(a * math.tau / seg)) * radii[i]) for a in range(seg)])
    vs = [q for r in rings for q in r]; fs = [(i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a) for i in range(n - 1) for a in range(seg)]
    fs += [tuple(reversed(range(seg))), tuple(range((n - 1) * seg, n * seg))]
    return K.fix_winding(g.add(vs, fs))


def blob(r, h, lobes, seed, seg=40):
    """An irregular slab: a cross-cut of a trunk."""
    import random
    rr = random.Random(seed); ph = [rr.uniform(0, math.tau) for _ in lobes]
    R = lambda a: r * (1 + sum(amp * math.sin(k * a + p) for (k, amp), p in zip(lobes, ph)))
    ring = [(R(i * math.tau / seg) * math.cos(i * math.tau / seg), R(i * math.tau / seg) * math.sin(i * math.tau / seg)) for i in range(seg)]
    g = K.Geo().add([(x, y, 0) for x, y in ring] + [(x, y, h) for x, y in ring], [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))])
    return g, R


def trunk_table(M, seed=3):
    """The table made from a tree trunk, part of it under a blue tarp (EFTA00002922, EFTA00002926)."""
    top, R = blob(1.25, .13, ((2, .16), (3, .1), (5, .05)), seed); wood, bark, tarp = K.Geo(), K.Geo(), K.Geo()
    wood.merge(top, T((0, 0, .62)))
    for a, d in ((.4, .55), (2.5, .6), (4.4, .5)):
        bark.merge(K.lathe(K.Profile().to(.3, 0).curve(-.12, .2, lambda u: (u ** .5, u), 5).up(.42).to(0, .62), 14), T((d * math.cos(a), d * math.sin(a), 0)))
    # the tarp: lies on the far third of the top and falls over its edge
    n = 26; zt = .775; P = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x = -.3 + 2.0 * i / n; y = -1.5 + 3.0 * j / n; a = math.atan2(y, x); rad = math.hypot(x, y); edge = R(a)
            over = max(0, rad - edge); fall = min(1, over / .25); z = zt - (fall * fall * (3 - 2 * fall)) * min(.66, .25 + over * 1.6) + .007 * math.sin(7 * x + 3 * y) * (1 + 4 * fall)
            pull = 1 - .35 * min(1, over / .5); P[i, j] = (x * (pull if over > 0 else 1), y * (pull if over > 0 else 1), max(.012, z))
    tarp.add([P[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)])
    return [(wood, M['trunk']), (bark, M['bark']), (tarp, M['tarp'])]


def horn_chair(M, seed=0):
    """A chair of horn and hide: fur seat and back, curved horns for arms and legs (EFTA00002927)."""
    import random
    r = random.Random(seed); fur, horn = K.Geo(), K.Geo()
    fur.merge(rounded_box(.56, .52, .14, .12, 5), T((0, 0, .36))); fur.merge(rounded_box(.56, .12, .5, .05, 4), T((0, .24, .44)) @ RX(math.radians(-10)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            horn.merge(tube([(sx * .22, sy * .2, .38), (sx * .27, sy * .25, .2), (sx * .3, sy * .3, .06), (sx * .27, sy * .34, 0)], [.045, .04, .028, .018]))
        horn.merge(tube([(sx * .26, .26, .5), (sx * .36, .12, .66), (sx * .38, -.1, .68), (sx * .3, -.3, .6), (sx * .22, -.36, .52)], [.04, .038, .032, .022, .008]))
        horn.merge(tube([(sx * .2, .3, .9), (sx * .3, .32, 1.08), (sx * .34, .26, 1.24)], [.035, .026, .008]))
    return [(fur, M['fur']), (horn, M['horn'])]


def round_mask(M, r=.33):
    """The large circular wooden mask with geometric patterns (EFTA00002927)."""
    wood, dark = K.Geo(), K.Geo()
    wood.merge(K.lathe(K.Profile().to(r, 0).up(.02).to(r - .02, .035).to(r * .55, .05).to(0, .06), 36), RX(-math.pi / 2))
    for k in range(4): dark.merge(K.lathe(K.Profile(r * (.5 + .12 * k), 0).up(.006).to(r * (.5 + .12 * k) + .012, .006).to(r * (.5 + .12 * k) + .012, 0), 36), T((0, .05 - k * .006, 0)) @ RX(-math.pi / 2))
    for i in range(16): a = i * math.tau / 16; dark.merge(K.Geo().box(-.008, .008, 0, .008, r * .62, r * .9), T((0, .034, 0)) @ Matrix.Rotation(a, 4, 'Y'))
    for sx in (-1, 1): dark.merge(K.Geo().box(-.035, .035, 0, .012, -.008, .008), T((sx * .07, .056, .04)))
    wood.merge(K.Geo().box(-.014, .014, 0, .03, -.09, .04), T((0, .052, 0))); dark.merge(K.Geo().box(-.05, .05, 0, .012, -.006, .006), T((0, .054, -.12)))
    return [(wood, M['mask_brown']), (dark, M['mask_hair'])]


def totem(M):
    """The wooden artifact above the window: stacked wooden elements with a skull-like face at the bottom (EFTA00002924)."""
    wood, bone = K.Geo(), K.Geo(); z = .2
    for w, h in ((.2, .12), (.26, .07), (.16, .14), (.22, .06), (.12, .16)): wood.merge(rounded_box(w, .07, h, .02), T((0, .035, z))); z += h + .008
    bone.merge(K.lathe(K.Profile().to(.085, 0).curve(.015, .1, lambda u: (math.sin(u * math.pi), u), 6).to(0, .2), 16), T((0, .05, 0)) @ Matrix.Diagonal((1, .7, 1, 1)))
    dark = K.Geo()
    for sx in (-1, 1): dark.merge(K.lathe(K.Profile().to(.022, 0).up(.004).to(0, .004), 10), T((sx * .035, .112, .12)) @ RX(-math.pi / 2))
    dark.box(-.03, .03, .105, .109, .04, .05)
    return [(wood, M['mask_brown']), (bone, M['bone']), (dark, M['mask_hair'])]


def covered_frame(M, w=1.1, h=1.5):
    """The ornate black and gold frame whose contents hang under a blue tarp (EFTA00002924): covered when the camera found it."""
    fr, gold, tarp = K.Geo(), K.Geo(), K.Geo()
    fr.merge(K.frame_rect(K.PANEL_MOULD.scaled(3.2), w, h)); gold.merge(K.frame_rect(K.PANEL_MOULD.scaled(1.1), w - .3, h - .3), T((0, .012, .15)))
    n = 14; P = {}
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; P[i, j] = (-w / 2 + .1 + (w - .2) * u, .05 + .03 * math.sin(u * 9) * (1 - v) + .02 * math.sin(v * 7 + u * 3), .1 + (h - .2) * v)
    tarp.add([P[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)])   # wound to face the room
    return [(fr, M['phone_dark']), (gold, M['brass']), (tarp, M['tarp'])]


def stone_wall(M, w=2.4, h=2.7, t=.34, seed=0):
    """A length of rubble stone wall, grey, brown and tan (EFTA00002926), standing free like a piece of scenery."""
    import random
    r = random.Random(seed); gs = [K.Geo(), K.Geo(), K.Geo()]; z = 0
    while z < h - .05:
        ch = min(r.uniform(.16, .3), h - z); x = -w / 2
        while x < w / 2 - .02:
            cw = min(r.uniform(.22, .55), w / 2 - x)
            if w / 2 - x - cw < .15: cw = w / 2 - x
            g = rounded_box(cw - .012, t + r.uniform(-.05, .03), ch - .012, .035, 2); gs[r.choice((0, 0, 1, 2))].merge(g, T((x + cw / 2, 0, z + .006)) @ RZ(r.uniform(-.03, .03))); x += cw
        z += ch
    core = K.Geo().box(-w / 2 + .03, w / 2 - .03, -t / 2 + .06, t / 2 - .06, 0, h - .02)
    return [(gs[0], M['stone_grey']), (gs[1], M['stone_brown']), (gs[2], M['stone_tan']), (core, M['mortar'])]


def four_poster(M):
    """A white four-poster bed made up in white, as in the guest rooms (EFTA00001611 to EFTA00001680)."""
    fr, bed = K.Geo(), K.Geo(); w, l, h = 1.2, 2.0, 2.05
    for sx in (-1, 1):
        for sy in (-1, 1): fr.box(sx * w / 2 - .035, sx * w / 2 + .035, sy * l / 2 - .035, sy * l / 2 + .035, 0, h)
        fr.box(sx * w / 2 - .025, sx * w / 2 + .025, -l / 2, l / 2, h - .06, h); fr.box(sx * w / 2 - .02, sx * w / 2 + .02, -l / 2, l / 2, .3, .42)
    for sy in (-1, 1): fr.box(-w / 2, w / 2, sy * l / 2 - .025, sy * l / 2 + .025, h - .06, h); fr.box(-w / 2, w / 2, sy * l / 2 - .02, sy * l / 2 + .02, .3, .42 if sy < 0 else 1.05)
    bed.merge(rounded_box(w - .06, l - .06, .24, .06, 3), T((0, 0, .4))); bed.merge(rounded_box(w - .02, l * .72, .07, .08, 3), T((0, -l * .12, .62))); bed.merge(rounded_box(.62, .36, .13, .1, 4), T((0, l / 2 - .28, .64)))
    return [(fr, M['white_enamel']), (bed, M['linen'])]


def bookcase(M, w=3.0, h=3.0, d=.36, seed=0):
    """Floor-to-ceiling shelves of books (EFTA00000691)."""
    import random
    r = random.Random(seed); case = K.Geo(); books = {k: K.Geo() for k in ('book_red', 'book_green', 'book_navy', 'book_tan', 'book_black')}
    case.box(-w / 2, w / 2, d / 2 - .02, d / 2, 0, h); case.box(-w / 2, -w / 2 + .04, -d / 2, d / 2, 0, h); case.box(w / 2 - .04, w / 2, -d / 2, d / 2, 0, h); z = .08
    while z < h - .3:
        case.box(-w / 2, w / 2, -d / 2, d / 2, z - .03, z); x = -w / 2 + .05; gap = r.uniform(.3, .38)
        while x < w / 2 - .08:
            bw = r.uniform(.022, .06); bh = gap - r.uniform(.03, .12)
            if r.random() < .06: x += r.uniform(.05, .2); continue
            books[r.choice(list(books))].box(x, x + bw, -d / 2 + .03 + r.uniform(0, .03), d / 2 - .03, z, z + bh); x += bw + .002
        z += gap + .03
    case.box(-w / 2, w / 2, -d / 2, d / 2, h - .06, h)
    return [(case, M['wood'])] + [(g, M[k]) for k, g in books.items()]


def white_sofa(M):
    g, p = K.Geo(), K.Geo(); g.merge(rounded_box(2.2, .95, .4, .1, 4), T((0, 0, .05))); g.merge(rounded_box(2.2, .24, .5, .1, 4), T((0, .36, .42)))
    for sx in (-1, 1): g.merge(rounded_box(.26, .95, .32, .1, 4), T((sx * .97, 0, .42))); g.merge(rounded_box(.8, .66, .14, .08, 4), T((sx * .42, -.1, .44)))
    for sx in (-1, 1): p.merge(rounded_box(.46, .14, .46, .06, 4), T((sx * .62, .16, .56)) @ RX(math.radians(-14)))
    return [(g, M['linen']), (p, M['book_red'])]


def table_lamp(M):
    """A lamp with a crystal base and a pleated cream shade, on a small table."""
    wood, glass, shade = K.Geo(), K.Geo(), K.Geo()
    wood.merge(K.lathe(K.Profile().to(.2, 0).up(.03).to(.05, .06).up(.5).to(.27, .58).up(.03).to(0, .61), 16))
    glass.merge(K.lathe(K.Profile().to(.07, 0).curve(.03, .14, lambda u: (math.sin(u * math.pi), u), 6).to(.02, .3).up(.1).to(0, .4), 12), T((0, 0, .61)))
    shade.merge(K.lathe(K.Profile(.13, 0).to(.2, -.26).to(.21, -.26).to(.14, 0), 24), T((0, 0, 1.3)))
    return [(wood, M['wood']), (glass, M['glass']), (shade, M['shade'])]


def wood_desk(M):
    wood, dark, alu = K.Geo(), K.Geo(), K.Geo(); wood.box(-.8, .8, -.4, .4, .71, .76)
    for sx in (-1, 1): wood.box(sx * .78 - .02 * sx - .2 * (sx > 0), sx * .78 - .02 * sx + .2 * (sx < 0), -.36, .36, 0, .71)
    alu.box(-.26, .26, .12, .14, .86, 1.2); alu.box(-.03, .03, .1, .14, .76, .9); alu.box(-.1, .1, .04, .2, .76, .77); dark.box(-.25, .25, .118, .12, .87, 1.19)
    alu.merge(K.Geo().box(-.16, .16, -.11, .11, 0, .012), T((.48, -.1, .76))); dark.merge(K.Geo().box(-.16, .16, -.005, .005, 0, .21), T((.48, .02, .77)) @ RX(math.radians(12)))
    return [(wood, M['wood']), (dark, M['screen']), (alu, M['alu'])]


def dust_sheet(M, w=1.8, h=2.4):
    """A hanging under a sheet: what the wall held is not shown."""
    g = K.Geo(); n = 12; P = {}; g.box(-w / 2 - .06, w / 2 + .06, .02, .05, h, h + .03)
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; P[i, j] = (-w / 2 + w * u, .05 + .035 * math.sin(u * 11) * (1 - v * .5) + .02 * math.sin(v * 5 + u * 2), h * v)
    g.add([P[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)])
    return [(g, M['sheet'])]


def gnomon(M, r=1.15, h=1.5):
    """The sundial's blade on its paved disc (EFTA00003093): a dark angled slab on a circle."""
    blade, disc = K.Geo(), K.Geo(); t = .05
    blade.add([(-t, -r * .7, .08), (t, -r * .7, .08), (t, r * .75, .08), (-t, r * .75, .08), (-t, r * .75, h), (t, r * .75, h)], [(0, 3, 2, 1), (0, 4, 3), (1, 2, 5), (0, 1, 5, 4), (2, 3, 4, 5)])
    disc.merge(K.lathe(K.Profile().to(r, 0).up(.06).to(r - .04, .08).to(0, .08), 40))
    return [(blade, M['bronze']), (disc, M['paving'])]


def suitcase(M, mat='case_black', w=.5, l=.75, h=.27):
    """A suitcase lying flat: shell, the seam where it opens, a handle, two wheels."""
    shell, trim = K.Geo(), K.Geo(); shell.merge(rounded_box(w, l, h, .05, 3)); trim.box(-w / 2 - .003, w / 2 + .003, -l / 2 - .003, l / 2 + .003, h / 2 - .008, h / 2 + .008)
    trim.merge(K.sweep(K.Profile(-.008, -.008).to(.008, -.008).to(.008, .008).to(-.008, .008), [(-.07, l / 2, h / 2), (-.07, l / 2 + .035, h / 2), (.07, l / 2 + .035, h / 2), (.07, l / 2, h / 2)], up=(0, 0, 1), caps=True))
    for sx in (-1, 1): trim.merge(K.lathe(K.Profile().to(.025, 0).up(.03).to(0, .03), 8), T((sx * (w / 2 - .07), -l / 2 - .01, .03)) @ RY(math.pi / 2) @ T((0, 0, -.015)))
    return [(shell, M[mat]), (trim, M['case_alu' if mat != 'case_alu' else 'case_black'])]


def make(name, parts, coll=None):
    """Join parts into one object with material slots; origin on the floor at the centre."""
    obs = []
    for i, (g, m) in enumerate(parts):
        if not g.v: continue
        obs.append(g.obj(f'{name}_{i}', m, coll=coll, smooth=40))
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    return ob


def place(src, M, coll=None, meta=None):
    """A linked copy of src at matrix M (shares the mesh, so it exports as an instance)."""
    ob = src.copy(); (coll or src.users_collection[0]).objects.link(ob); ob.matrix_world = M
    if meta:
        for k, v in meta.items(): ob[k] = v
    return ob
