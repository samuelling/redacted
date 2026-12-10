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


M_NAMES = set()          # material names: a builder's colour argument does not change its variants' shapes


class Parts(list):
    """A builder's parts that know how to build themselves again with small differences (see `variable`)."""
    redo, nvar = None, 1


def variable(n=3):
    """Mark a builder whose kind should come in n versions: the first exactly as written, the others drawn with
    kit.vary / pick / chance / between from a seeded Random, so a hundred of a thing are not one thing a hundred times."""
    def deco(fn):
        def w(*a, **kw):
            K.set_var(None); p = Parts(fn(*a, **kw))
            def redo(seed, idx=0):
                K.set_var(seed, idx)
                try: return Parts(fn(*a, **kw))
                finally: K.set_var(None)
            p.redo, p.nvar, p.key = redo, n, fn.__name__ + repr([x for x in a[1:] if not (isinstance(x, str) and x in M_NAMES)]); return p
        w.__name__, w.__doc__ = fn.__name__, fn.__doc__; return w
    return deco


def mats():
    return dict(
        phone=K.material('phone_plastic', (.78, .77, .72), .45), phone_dark=K.material('phone_dark', (.05, .05, .055), .4), lcd=K.material('phone_lcd', (.25, .32, .28), .2),
        card=K.material('card_white', (.86, .85, .80), .75), card_brown=K.material('card_brown', (.5, .37, .22), .85, tex='kraft', tex_scale=0.5, neutral=True, bump=0.35), paper=K.material('paper', (.9, .89, .84), .8),   # card_brown is plain kraft board: the plywood's grain made the cartons read as crates
        ink=K.material('ink', (.04, .04, .045), .6), steel=K.material('steel', (.55, .56, .58), .35, 1.0), wire=K.material('wire', (.08, .08, .08), .5, 1.0),
        red=K.material('ext_red', (.62, .03, .03), .3), brass=K.material('brass', (.8, .6, .25), .3, 1.0), black=K.material('black_rubber', (.02, .02, .02), .6),
        white_enamel=K.material('white_enamel', (.85, .85, .83), .25), green_glow=K.material('exit_green', (.0, .3, .1), .4, emit=(.05, 1.0, .3), emit_strength=6),
        exit_red=K.material('exit_red', (.3, .0, .0), .4, emit=(1.0, .08, .04), emit_strength=6), towel=K.material('towel', (.93, .92, .88), .9, tex='terry_cloth', tex_scale=.25, neutral=True, bump=.8),
        leather_tan=K.material('leather_tan', (.62, .45, .22), .45, tex='fabric_leather_02', tex_scale=0.45, neutral=True, bump=0.35), vinyl=K.material('vinyl_cream', (.8, .76, .66), .4, tex='fabric_leather_02', tex_scale=0.6, neutral=True, bump=0.12), chrome=K.material('chrome', (.8, .8, .82), .08, 1.0),
        orange_vinyl=K.material('orange_vinyl', (.82, .30, .04), .42, tex='fabric_leather_02', tex_scale=0.6, neutral=True, bump=0.12), grey_enamel=K.material('grey_enamel', (.36, .37, .38), .35),
        mask_yellow=K.material('mask_yellow', (.72, .52, .14), .55), mask_brown=K.material('mask_brown', (.36, .2, .09), .55), mask_hair=K.material('mask_hair', (.025, .02, .018), .7),
        wicker=K.material('wicker', (.52, .38, .2), .8, tex='hessian_380', tex_scale=0.18, neutral=True, bump=0.9), turtle=K.material('turtle_green', (.1, .35, .16), .3), screen=K.material('screen_off', (.01, .01, .012), .08),
        alu=K.material('aluminium', (.75, .76, .77), .3, 1.0), plank=K.material('dark_plank', tex='dark_planks', tex_scale=2.4, rough=.4, bump=.5),
        trunk=K.material('trunk_wood', tex='plywood', tex_scale=1.4, tint=(.55, .36, .2), rough=.55), bark=K.material('trunk_bark', tex='bark_brown_02', tex_scale=.8, rough=.9),
        tarp=K.material('blue_tarp', (.01, .12, .62), .38), fur=K.material('dark_fur', (.05, .03, .02), 1.0, spec=.1), horn=K.material('horn', (.2, .15, .1), .25), bone=K.material('bone', (.8, .76, .66), .6),
        stone_grey=K.material('stone_grey', (.36, .36, .35), .85), stone_brown=K.material('stone_brown', (.32, .23, .16), .85), stone_tan=K.material('stone_tan', (.55, .46, .33), .85), mortar=K.material('mortar', (.25, .24, .22), .95),
        terracotta=K.material('terracotta', tex='large_floor_tiles_02', tex_scale=1.2, tint=(.75, .3, .17), rough=.5),
        book_red=K.material('book_red', (.35, .05, .04), .6), book_green=K.material('book_green', (.05, .18, .1), .6), book_navy=K.material('book_navy', (.04, .06, .2), .6),
        book_tan=K.material('book_tan', (.55, .42, .25), .7), book_black=K.material('book_black', (.03, .03, .03), .5), carpet_dark=K.material('carpet_dark', tex='poly_wool_herringbone', tex_scale=.6, tint=(.12, .1, .16), rough=.95),
        shade=K.material('lamp_shade', (.9, .85, .7), .8, emit=(1, .8, .5), emit_strength=3), sheet=K.material('dust_sheet', (.78, .77, .73), .9, tex='rough_linen', tex_scale=0.5, neutral=True, bump=0.4),
        towel_blue=K.material('towel_blue', (.12, .2, .5), .9, tex='terry_cloth', tex_scale=.25, neutral=True, bump=.8), bronze=K.material('bronze', (.25, .17, .09), .4, 1.0), paving=K.material('paving', tex='rectangular_paving', tex_scale=1.2, rough=.8),
        case_black=K.material('case_black', (.03, .03, .035), .55), case_navy=K.material('case_navy', (.04, .06, .14), .5), case_tan=K.material('case_tan', (.42, .3, .18), .6), case_alu=K.material('case_alu', (.6, .61, .62), .3, 1.0),
        crt_beige=K.material('crt_beige', (.55, .52, .44), .5), crt_glow=K.material('crt_glow', (.1, .12, .14), .2, emit=(.5, .66, 1.0), emit_strength=.8), led=K.material('led_green', (.0, .2, .05), .4, emit=(.1, 1, .3), emit_strength=4),
        passport_navy=K.material('passport_navy', (.03, .05, .16), .5), passport_red=K.material('passport_red', (.25, .04, .06), .5), disc=K.material('disc_case', (.75, .78, .8), .15),
        cloth_white=K.material('cloth_white', (.84, .83, .79), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_black=K.material('cloth_black', (.03, .03, .035), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_navy=K.material('cloth_navy', (.05, .07, .17), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_beige=K.material('cloth_beige', (.58, .48, .36), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_blue=K.material('cloth_blue', (.42, .52, .68), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_red=K.material('cloth_red', (.45, .05, .07), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_pink=K.material('cloth_pink', (.78, .55, .6), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5), cloth_grey=K.material('cloth_grey', (.3, .3, .32), .9, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5),
        lamp_white=K.material('lamp_white', (.9, .9, .88), .4, emit=(1, .95, .86), emit_strength=2.5), carpet_beige=K.material('carpet_beige', tex='poly_wool_herringbone', tex_scale=.5, tint=(.6, .52, .4), rough=.75), laminate=K.material('laminate', (.7, .58, .42), .35),
        pine=K.material('pine', (.62, .5, .33), .7), beacon=K.material('beacon', (.3, 0, 0), .4, emit=(1, .06, .03), emit_strength=12),
        cash_green=K.material('cash_green', (.52, .58, .46), .8),
        void=K.material('void', (0, 0, 0), 1.0, spec=0),
        wood=K.material('table_wood', tex='rosewood_veneer1', tex_scale=1.6, rough=.3, bump=.25),          # polished: the grain of a veneer, not panelling
        walnut=K.material('walnut', tex='walnut_veneer_02', tex_scale=1.2, rough=.35, bump=.25), oak=K.material('oak', tex='oak_veneer_01', tex_scale=1.1, rough=.45, bump=.3),
        cherry=K.material('cherry', tex='lacquered_cherry_wood', tex_scale=1.0, rough=.25, bump=.2), fine_wood=K.material('fine_wood', tex='fine_grained_wood', tex_scale=1.0, rough=.4, bump=.3),
        white_oak=K.material('white_oak', tex='white_oak_veneer', tex_scale=1.1, rough=.45, bump=.3), dark_wood=K.material('dark_wood', tex='dark_wood', tex_scale=1.3, rough=.4, bump=.3),
        table_top=K.material('table_top', tex='wood_table_001', tex_scale=1.4, rough=.4, bump=.3), linen=K.material('linen', (.9, .89, .86), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.4), glass=K.material('clear_glass', (.9, .95, .95), .02, 0, alpha=.25),
    )


def rounded_box(w, d, h, r=.01, seg=3):
    """A box with rounded vertical edges, centred on x/y, on z = 0."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, math.pi / 2), (-w / 2 + r, -d / 2 + r, math.pi), (w / 2 - r, -d / 2 + r, 3 * math.pi / 2)):
        for i in range(seg + 1): a = a0 + math.pi / 2 * i / seg; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    n = len(pts); g = K.Geo()
    g.add([(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))])
    return g


def _handset(L=.21):
    """A desk handset in one lofted piece: a curved grip swelling into the ear and mouth cups, cups facing -z, lying on
    its back would put them up. Centred on x and y, its lowest point on z = 0."""
    import soft_c as SC
    n = 15; spine, sec = [], []
    for i in range(n + 1):
        s = i / n * 2 - 1; y = s * L / 2; end = max(0.0, abs(s) - .55) / .45; cup = math.sin(min(1.0, end * 1.15) * math.pi / 2)
        z = .02 * (1 - s * s) + .022 - .008 * cup                 # the grip arches over the cups
        a = .0205 + .0075 * cup; b = .012 + .013 * cup
        if abs(s) > .97: a *= .82; b *= .82                   # the cup's rim rounds over at the very end
        spine.append((0, y, z - b * .35 * cup)); sec.append((a, b, 2.6 if cup > .3 else 2.2))
    g = SC.spine_skin(spine, sec, n=20, up=(0, 0, 1))
    zmin = min(v[2] for v in g.v); return K.Geo().merge(g, T((0, 0, -zmin)))


@variable(8)
def telephone(M, off_hook=True):
    """A desk telephone as the photographs and descriptions give them: white corded sets with a display and many keys
    (EFTA00001793, 672), black multi-line office sets (EFTA00002726), grey multi-line sets with a column of line keys and
    a coiled cord (REFERENCES), and white cordless handsets standing in their cradles (EFTA00000960). The corded ones are
    off the hook: the handset lies beside the base on the end of its coiled cord."""
    import soft_c as SC
    SC.mats(M)
    kind = K.pick('white', 'black', 'grey', 'white', 'cordless', 'black', 'grey', 'white')
    body, dark, lcd, keys = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    col = dict(white='phone_white', black='phone_dark', grey='phone_grey', cordless='phone_white')[kind]
    keycol = dict(white='phone_grey', black='phone_grey', grey='phone_dark', cordless='phone_grey')[kind]
    if kind == 'cordless':
        # base station: a low rounded pod with a slot; the handset stands in it, leaning back
        import soft as SF
        body.merge(SF.cushion(.11, .12, .045, r=.02, n_in=2, n_arc=3, bottom=False))
        dark.box(-.022, .022, -.01, .03, .044, .047)
        hs = K.Geo(); hs.merge(SF.cushion(.05, .028, .16, r=.012, n_in=2, n_arc=2), T((0, 0, 0)))
        Hm = T((0, .008, .02)) @ RX(math.radians(-14))
        body.merge(hs, Hm); lcd.merge(K.Geo().box(-.018, .018, -.0035, -.0015, .105, .135), Hm @ T((0, -.0125, 0)))
        for r in range(4):
            for c in range(3): keys.merge(K.Geo().box(-.006, .006, -.004, -.001, 0, .009), Hm @ T(((c - 1) * .014, -.0125, .03 + r * .016)))
        dark.merge(K.Geo().box(-.03, -.02, .055, .065, 0, .03), T((0, 0, 0)))      # power lead's plug at the back
        return [(body, M[col]), (dark, M['phone_dark']), (lcd, M['lcd']), (keys, M[keycol])]
    w, d, h0, h1 = (.22, .235, .028, .085) if kind == 'white' else (.25, .225, .03, .09)   # wedge: low at the front, high at the back
    import soft as SF
    wedge = K.Geo(); wedge.merge(SF.cushion(w, d, h1, r=.012, n_in=2, n_arc=2, bottom=False))
    for i, (x, y, z) in enumerate(wedge.v):
        f = (y + d / 2) / d; zt = h0 + f * (h1 - h0); wedge.v[i] = (x, y, z * zt / h1)
    body.merge(wedge)
    slope = math.atan2(h1 - h0, d); top = lambda x, y, z=0: T((x, y, h0 + (y + d / 2) / d * (h1 - h0) + z)) @ RX(slope)
    cx = .03 if kind == 'white' else .0                  # the keypad's column
    lcd.merge(K.Geo().box(-.045, .045, -.02, .02, 0, .003) if kind != 'white' else K.Geo().box(-.04, .055, -.022, .022, 0, .003), top(cx + .01, .065))
    for r in range(4):
        for c in range(3): keys.merge(K.Geo().box(-.01, .01, -.0075, .0075, 0, .005), top(cx - .025 + c * .028, -.085 + r * .024))
    if kind == 'white':
        for r in range(5): keys.merge(K.Geo().box(-.008, .008, -.005, .005, 0, .004), top(.095, -.085 + r * .02))
        for c in range(4): keys.merge(K.Geo().box(-.008, .008, -.004, .004, 0, .004), top(-.0 + c * .022, .025))
    else:   # the multi-line set: two columns of line keys with their lamps down the right, function keys under the display
        for r in range(8):
            for c in range(2): keys.merge(K.Geo().box(-.009, .009, -.0045, .0045, 0, .004), top(.075 + c * .022, -.09 + r * .021)); lcd.merge(K.Geo().box(-.002, .002, -.002, .002, 0, .005), top(.064 + c * .044, -.09 + r * .021))
        for c in range(4): keys.merge(K.Geo().box(-.009, .009, -.004, .004, 0, .004), top(-.04 + c * .027, .025))
        dark.merge(K.Geo().box(-.05, .05, -.012, .012, 0, .002), top(0, -.105))             # speaker grille strip
    hx = -w / 2 + .035; body.merge(K.Geo().box(-.035, .035, -.105, .105, 0, .012), top(hx, 0))  # the empty cradle
    dark.merge(K.Geo().box(-.008, .008, -.004, .004, 0, .008), top(hx, -.07)); dark.merge(K.Geo().box(-.008, .008, -.004, .004, 0, .008), top(hx, .07))   # hook switches
    hs = _handset()
    if off_hook:
        Hm = T((-w / 2 - .075, -.03, 0)) @ RZ(.45) @ T((0, 0, .046)) @ RX(math.pi)     # on its back beside the base, cups up
        a, b = Vector((-w / 2 + .004, -d / 2 + .03, .012)), Hm @ Vector((0, -.1, .02))
    else:
        Hm = top(hx, 0, .012); a, b = Vector((-w / 2 + .004, -d / 2 + .03, .012)), Hm @ Vector((0, -.1, .02))
    body.merge(hs, Hm)
    cord = SC.coiled_cord(a, b, r=.0065, wire=.0025, coils=26, sag=0.0 if off_hook else .03, seg=8, per=8)
    for i, (x, y, z) in enumerate(cord.v): cord.v[i] = (x, y, max(z, .0))
    return [(body, M[col]), (dark, M['phone_dark']), (lcd, M['lcd']), (keys, M[keycol]), (cord, M[col if kind != 'white' else 'phone_white'])]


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
    def bar(x0, x1, z0, z1): face.box(x0, x1, -.0265, -.0255, z0, z1); face.box(-x1, -x0, .0255, .0265, z0, z1)   # readable from both sides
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
    return [(legs, M['oak']), (pad, M['vinyl']), (sheet, M['linen'])]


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
    import soft_d as SD
    return [(up, M[upholstery] if upholstery in M else SD.mat(upholstery)), (base, M[base_mat]), (arm, M['white_enamel']), (lamp, M['white_enamel']), (K.Geo().merge(glow, T((.25, .05, 1.72)) @ RX(math.radians(-25))), K.material('exam_light', (1, 1, 1), .3, emit=(1, .97, .9), emit_strength=30))]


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


@variable(3)
def white_chair(M):
    """A white side chair: a dished seat, a curved back on two posts or a slatted one, legs that taper, stretchers between them."""
    import soft as SF
    g = K.Geo(); back = K.pick('solid', 'slats', 'solid'); pad = K.chance(.4)
    g.merge(SF.cushion(.44, .44, .035, r=.012, crown=-.15, n_in=3, n_arc=1), T((0, 0, .43)))
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(SF.tapered_leg(.43, .032, .022, sx * .015, sy * .015), T((sx * .18, sy * .18, 0)))
        g.merge(tube([(sx * .185, -.16, .16), (sx * .185, .16, .16)], [.009, .009], 10))
        g.merge(tube([(sx * .18, .19, .43), (sx * .185, .22, .65), (sx * .19, .24, .86)], [.014, .013, .012], 10))
    g.merge(tube([(-.17, 0, .14), (.17, 0, .14)], [.008, .008], 10))
    if back == 'solid':
        arc = [(x, .23 + .03 * (1 - (x / .19) ** 2), z) for z in (.66, .86) for x in [-.19 + .38 * i / 10 for i in range(11)]]
        bk = K.Geo(); bk.add(arc, [(i, i + 1, 12 + i, 11 + i) for i in range(10)]); g.merge(K.Geo().merge(bk))
        g.merge(K.Geo().add([(x, y + .02, z) for x, y, z in arc], [(11 + i, 12 + i, i + 1, i) for i in range(10)]))
    else:
        g.merge(tube([(-.19, .24, .86), (0, .27, .87), (.19, .24, .86)], [.016] * 3, 10)); g.merge(tube([(-.185, .22, .6), (0, .25, .6), (.185, .22, .6)], [.01] * 3, 10))
        for x in (-.09, 0, .09): g.merge(tube([(x, .24 + .02 * (1 - (x / .19) ** 2), .6), (x, .25 + .02 * (1 - (x / .19) ** 2), .86)], [.007, .007], 8))
    out = [(g, M['white_enamel'])]
    if pad: out.append((SF.cushion(.4, .38, .035, r=.015, crown=.1, n_in=2, n_arc=2), M['cloth_beige']))
    if pad: out[-1] = (K.Geo().merge(out[-1][0], T((0, -.01, .462))), out[-1][1])
    return out


def hourglass_stool(M):
    return [(K.lathe(K.Profile().to(.17, 0).curve(-.08, .23, lambda u: (math.sin(u * math.pi / 2), u), 6).curve(.08, .23, lambda u: (1 - math.cos(u * math.pi / 2), u), 6).to(0, .46), 22), M['white_enamel'])]


def tube(path, radii, seg=8):
    """A tapering tube along a path (a horn, a branch): one ring per point, radius per point."""
    seg = 8 if seg in (4, 5) else max(seg, 12) if seg >= 6 else seg      # a rod is round, not square (9 Dec 2026)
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
    """A length of random rubble wall as the octagon's is (EFTA00002925, 2922, 2923): irregular rounded stones of four to
    seven sides, 0.15 to 0.35 m, their faces domed, charcoal, blue-grey, brown and rust, set in no courses in a deep
    grey mortar recessed between them; on both faces. Standing free like a piece of scenery."""
    import random
    import soft_d as SD
    r = random.Random(seed); gs = [K.Geo() for _ in range(4)]; sp = .24
    for side in (1, -1):
        rows = int(h / (sp * .87)) + 1
        for j in range(rows):
            z = (j + .5) * h / rows; cols = int(w / sp) + 1
            for i in range(cols):
                x = -w / 2 + (i + .5 * (j % 2) + .25) * w / cols + r.uniform(-.04, .04); zz = z + r.uniform(-.035, .035)
                R = r.uniform(.105, .15) * (1.15 if r.random() < .15 else 1); n = r.randint(5, 7); ph = r.uniform(0, math.tau); ex = r.uniform(.8, 1.25)
                pts = []
                for k in range(n):
                    a = ph + k * math.tau / n + r.uniform(-.25, .25); rr = R * r.uniform(.8, 1.1)
                    px, pz = x + rr * math.cos(a) * ex, zz + rr * math.sin(a) / ex
                    pts.append((max(-w / 2 + .01, min(w / 2 - .01, px)), max(.01, min(h - .01, pz))))
                y0 = side * (t / 2 - .07); y1 = side * (t / 2 - r.uniform(.02, .035)); yc = side * (t / 2 + r.uniform(.0, .02))      # domes stand no further out than t/2 + 2 cm
                cx = sum(p_[0] for p_ in pts) / n; cz = sum(p_[1] for p_ in pts) / n; m = len(pts); g = K.Geo()
                vs = [(px, y0, pz) for px, pz in pts] + [(px, y1, pz) for px, pz in pts] + [(cx + (px - cx) * .6, (y1 + yc) / 2, cz + (pz - cz) * .6) for px, pz in pts] + [(cx, yc, cz)]
                fs = [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)] + [(m + k, m + (k + 1) % m, 2 * m + (k + 1) % m, 2 * m + k) for k in range(m)] + [(2 * m + k, 2 * m + (k + 1) % m, 3 * m) for k in range(m)]
                g.add(vs, fs if side > 0 else [tuple(reversed(f_)) for f_ in fs])
                gs[r.choice((0, 0, 1, 1, 2, 3))].merge(g)
    core = K.Geo().box(-w / 2 + .005, w / 2 - .005, -t / 2 + .045, t / 2 - .045, 0, h)
    return [(gs[0], SD.mat('stone_charcoal')), (gs[1], SD.mat('stone_bluegrey')), (gs[2], SD.mat('stone_brown')), (gs[3], SD.mat('stone_rust')), (core, SD.mat('mortar'))]


def four_poster(M):
    """A white four-poster bed made up in white, as in the guest rooms (EFTA00001611 to EFTA00001680)."""
    fr, bed = K.Geo(), K.Geo(); w, l, h = 1.2, 2.0, 2.05
    for sx in (-1, 1):
        for sy in (-1, 1): fr.box(sx * w / 2 - .035, sx * w / 2 + .035, sy * l / 2 - .035, sy * l / 2 + .035, 0, h)
        fr.box(sx * w / 2 - .025, sx * w / 2 + .025, -l / 2, l / 2, h - .06, h); fr.box(sx * w / 2 - .02, sx * w / 2 + .02, -l / 2, l / 2, .3, .42)
    for sy in (-1, 1): fr.box(-w / 2, w / 2, sy * l / 2 - .025, sy * l / 2 + .025, h - .06, h); fr.box(-w / 2, w / 2, sy * l / 2 - .02, sy * l / 2 + .02, .3, .42 if sy < 0 else 1.05)
    import soft as SF
    bed.merge(SF.cushion(w - .06, l - .06, .22, r=.05, crown=.02, n_in=3, n_arc=2), T((0, 0, .42)))                                  # mattress, its top at 0.64
    L_ = l - .06 - .3; y0 = -(l - .06) / 2                                                                                   # the duvet, from the foot to 0.3 m short of the head
    bed.merge(SF.cushion(w - .02, L_, .07, r=.03, crown=.05, n_in=10, n_arc=3, bottom=False), T((0, y0 + L_ / 2 - .01, .62)))
    for sx in (-1, 1): bed.add([(sx * (w / 2 - .005), y0 - .01, .46), (sx * (w / 2 - .005), y0 + L_ - .01, .46), (sx * (w / 2 - .005), y0 + L_ - .01, .66), (sx * (w / 2 - .005), y0 - .01, .66)], [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)])
    bed.add([(-w / 2 + .005, y0 - .012, .46), (w / 2 - .005, y0 - .012, .46), (w / 2 - .005, y0 - .012, .66), (-w / 2 + .005, y0 - .012, .66)], [(0, 1, 2, 3)])
    bed.merge(SF.cushion(w - .01, .3, .025, r=.012, crown=.1, n_in=3, n_arc=2), T((0, y0 + L_ - .15, .67)))                           # the sheet turned down over its head, a straight band
    for sx in (-1, 1):                                                                                                       # two euro squares standing at the head, two pillows lying before them
        bed.merge(K.Geo().merge(SF.cushion(.54, .17, .54, r=.08, crown=0, belly=.05, n_in=3, n_arc=3), RX(math.radians(-10))), T((sx * .28, l / 2 - .2, .62)))
        bed.merge(SF.cushion(.5, .36, .13, r=.06, crown=.25, belly=.02, n_in=3, n_arc=3), T((sx * .27, l / 2 - .48, .63)))
    sk = K.Geo()                                                                                                             # the bed skirt
    for sx in (-1, 1): sk.box(sx * (w / 2 - .03) - .004, sx * (w / 2 - .03) + .004, -l / 2 + .04, l / 2 - .04, .06, .42)
    sk.box(-w / 2 + .04, w / 2 - .04, -l / 2 + .03 - .004, -l / 2 + .03 + .004, .06, .42)
    return [(fr, M['white_enamel']), (bed, M['linen']), (sk, M['linen'])]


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
    dark = K.material('d_library_walnut', tex='walnut_veneer_02', tex_scale=1.0, tint=(.3, .19, .13), rough=.35, bump=.25)    # the library is dark wood (EFTA00000691)
    return [(case, dark)] + [(g, M[k]) for k, g in books.items()]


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
    return [(wood, M['cherry']), (glass, M['glass']), (shade, M['shade'])]


def wood_desk(M):
    wood, dark, alu = K.Geo(), K.Geo(), K.Geo(); wood.box(-.8, .8, -.4, .4, .71, .76)
    for sx in (-1, 1): wood.box(sx * .78 - .02 * sx - .2 * (sx > 0), sx * .78 - .02 * sx + .2 * (sx < 0), -.36, .36, 0, .71)
    alu.box(-.26, .26, .12, .14, .86, 1.2); alu.box(-.03, .03, .1, .14, .76, .9); alu.box(-.1, .1, .04, .2, .76, .77); dark.box(-.25, .25, .118, .12, .87, 1.19)
    alu.merge(K.Geo().box(-.16, .16, -.11, .11, 0, .012), T((.48, -.1, .76))); dark.merge(K.Geo().box(-.16, .16, -.005, .005, 0, .21), T((.48, .02, .77)) @ RX(math.radians(12)))
    return [(wood, M['fine_wood']), (dark, M['screen']), (alu, M['alu'])]


def dust_sheet(M, w=1.8, h=2.4, mat='sheet'):
    """A hanging under a sheet: what the wall held is not shown."""
    g = K.Geo(); n = 12; P = {}; g.box(-w / 2 - .06, w / 2 + .06, .02, .05, h, h + .03)
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; P[i, j] = (-w / 2 + w * u, .05 + .035 * math.sin(u * 11) * (1 - v * .5) + .02 * math.sin(v * 5 + u * 2), h * v)
    g.add([P[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)])
    return [(g, M[mat])]


def gnomon(M, r=1.15, h=1.5):
    """The sundial's blade on its paved disc (EFTA00003093): a dark angled slab on a circle."""
    blade, disc = K.Geo(), K.Geo(); t = .05
    blade.add([(-t, -r * .7, .08), (t, -r * .7, .08), (t, r * .75, .08), (-t, r * .75, .08), (-t, r * .75, h), (t, r * .75, h)], [(0, 3, 2, 1), (0, 4, 3), (1, 2, 5), (0, 1, 5, 4), (2, 3, 4, 5)])
    disc.merge(K.lathe(K.Profile().to(r, 0).up(.06).to(r - .04, .08).to(0, .08), 40))
    return [(blade, M['bronze']), (disc, M['paving'])]


def suitcase(M, mat='case_black', w=.5, l=.75, h=.27):
    """A suitcase, modelled lying flat (its length along y, the wheels at -y): the shell in two halves with the seam where
    it opens, the carry handle and the recessed telescopic handle at the top end, four spinner wheels at the foot. The
    aluminium case is ribbed across both faces, its corners capped, a yellow paper tag on a string from its handle
    (EFTA00000817, 26; REFERENCES); the soft cases have a zipped front pocket with piping."""
    import soft as SF
    import soft_d as SD
    shell, trim, x, tag = K.Geo(), K.Geo(), K.Geo(), K.Geo(); alu = mat == 'case_alu'
    shell.merge(SF.cushion(w, l, h, r=.03 if alu else .05, n_in=3, n_arc=2))
    trim.box(-w / 2 - .003, w / 2 + .003, -l / 2 - .003, l / 2 + .003, h / 2 - .006, h / 2 + .006)
    trim.merge(K.sweep(K.Profile(-.008, -.008).to(.008, -.008).to(.008, .008).to(-.008, .008), [(-.07, l / 2, h / 2), (-.07, l / 2 + .03, h / 2), (.07, l / 2 + .03, h / 2), (.07, l / 2, h / 2)], up=(0, 0, 1), caps=True))
    for sx in (-1, 1): trim.box(sx * .11 - .012, sx * .11 + .012, l / 2 - .004, l / 2 + .006, h * .8 - .012, h * .8 + .012)       # the telescopic handle's tubes, down
    trim.box(-.13, .13, l / 2 + .006, l / 2 + .03, h * .8 - .016, h * .8 + .016)                                                  # and its grip
    for sx in (-1, 1):
        for sz in (.05, h - .05):
            trim.merge(K.Geo().box(-.016, .016, -.02, 0, -.016, .016), T((sx * (w / 2 - .05), -l / 2, sz)))
            trim.merge(K.lathe(K.Profile().to(.022, 0).up(.022).to(0, .022), 14), T((sx * (w / 2 - .05), -l / 2 - .045, sz)) @ RY(math.pi / 2) @ T((0, 0, -.011)))
    if alu:
        for i in range(10):
            y = -l / 2 + .08 + i * (l - .16) / 9
            for z in (-.0035, h - .0015): x.merge(K.Geo().box(-w / 2 + .03, w / 2 - .03, y - .006, y + .006, z, z + .005))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for z in (0, h): trim.merge(SF.cushion(.045, .045, .045, r=.015, n_in=2, n_arc=2), T((sx * (w / 2 - .018), sy * (l / 2 - .018), z - .0225)))
        tag.merge(tube([(.05, l / 2 + .03, h / 2), (.07, l / 2 + .07, h / 2 - .02), (.08, l / 2 + .09, h / 2 - .06)], [.0015] * 3, 4))
        tag.merge(K.Geo().box(.06, .12, l / 2 + .085, l / 2 + .087, h / 2 - .1, h / 2 - .06))
        return [(shell, M[mat]), (x, M[mat]), (trim, M['case_black']), (tag, K.material('d_tag_yellow', (.92, .78, .12), .7))]
    pw, pl = w * .76, l * .6                     # a front pocket on the face at z = 0, its zip in piping
    x.merge(SF.cushion(pw, pl, .03, r=.02, crown=.1, n_in=2, n_arc=2), T((0, -l * .05, -.022)))
    x.merge(SF.ring(SF.rrect(pw - .02, pl - .02, .02, -.0205, 3), .003, 4))
    return [(shell, M[mat]), (x, M[mat]), (trim, M['case_alu' if mat != 'case_alu' else 'case_black'])]


def crt(M, body='crt_beige', w=.6, d=.5, h=.4):
    """A tube television, front towards -y: a set like the hundred-odd the photographs show, tuned to nothing."""
    case, scr, dark = K.Geo(), K.Geo(), K.Geo(); case.merge(rounded_box(w, d * .45, h, .03, 3), T((0, -d * .275, 0)))
    v = [(-w * .46, -d * .05, h * .04), (w * .46, -d * .05, h * .04), (w * .46, -d * .05, h * .96), (-w * .46, -d * .05, h * .96), (-w * .3, d * .5, h * .2), (w * .3, d * .5, h * .2), (w * .3, d * .5, h * .8), (-w * .3, d * .5, h * .8)]
    case.add(v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 7, 6, 5)]); sw, sh = w * .7, h * .78; n = 6; P = {}
    for i in range(n + 1):
        for j in range(n + 1): u, vv = i / n - .5, j / n - .5; P[i, j] = (-w * .08 + u * sw, -d * .5 - .012 * (1 - 4 * u * u) * (1 - 4 * vv * vv) - .001, h * .5 + vv * sh)
    scr.add([P[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)])
    for k in range(2): dark.merge(K.lathe(K.Profile().to(.022, 0).up(.012).to(0, .012), 10), T((w * .4, -d * .5, h * (.7 - k * .22))) @ RX(math.pi / 2))
    return [(case, M[body]), (scr, M['crt_glow']), (dark, M['phone_dark'])]


@variable(3)
def server_unit(M):
    """A rack server, 1U: its drive bays, the vent, the ears that bolt it into a rack, two status lights."""
    import soft as SF
    g, l, b = K.Geo(), K.Geo(), K.Geo(); g.box(-.22, .22, -.35, .35, 0, .042); g.box(-.24, -.22, -.355, -.34, 0, .042); g.box(.22, .24, -.355, -.34, 0, .042)
    g.box(-.22, .22, -.356, -.35, .003, .039); nb = K.pick(4, 8, 2)
    for i in range(nb):
        x = -.2 + i * (.27 / nb); b.box(x + .002, x + .27 / nb - .002, -.359, -.356, .008, .034); l.box(x + .006, x + .01, -.36, -.359, .012, .015)
    b.merge(SF.grille(.1, .026, 14, 4, .0035, .002), T((.14, -.356, .021)))
    l.box(-.2, -.19, -.36, -.356, .036, .039); l.box(.19, .2, -.36, -.356, .036, .039)
    return [(g, M['phone_dark']), (l, M['led']), (b, M['cab_grey'])]


def rack(M, h=1.72):
    g = K.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .28 - .02, sx * .28 + .02, sy * .4 - .02, sy * .4 + .02, 0, h)
    g.box(-.3, .3, -.42, .42, h, h + .04); g.box(-.3, .3, -.42, .42, 0, .05); return [(g, M['grey_enamel'])]


def bullet_camera(M):
    """A security camera on its bracket, looking along -y from the origin (the lens)."""
    g, d = K.Geo(), K.Geo(); g.merge(K.lathe(K.Profile().to(.04, 0).up(.2).to(0, .2), 12), RX(-math.pi / 2)); g.box(-.012, .012, .08, .12, 0, .16); g.box(-.05, .05, .06, .14, .16, .17)
    d.merge(K.lathe(K.Profile().to(.03, 0).up(.004).to(0, .004), 12), T((0, -.002, 0)) @ RX(-math.pi / 2)); return [(g, M['white_enamel']), (d, M['screen'])]


def plinth(M, w=1.0, d=.8, h=.9):
    return [(K.Geo().box(-w / 2, w / 2, -d / 2, d / 2, 0, h), M['white_enamel'])]


def passport(M, red=False):
    g, s = K.Geo(), K.Geo(); g.box(-.044, .044, -.0625, .0625, 0, .006); s.box(-.016, .016, -.005, .027, .006, .0065); return [(g, M['passport_red' if red else 'passport_navy']), (s, M['brass'])]


def hard_drive(M):
    g, l = K.Geo(), K.Geo(); g.box(-.05, .05, -.073, .073, 0, .026); l.box(-.04, .04, -.05, .03, .026, .0265); return [(g, M['alu']), (l, M['paper'])]


def disc_case(M):
    g, d = K.Geo(), K.Geo(); g.box(-.071, .071, -.0625, .0625, 0, .01); d.merge(K.lathe(K.Profile(.008, 0).to(.058, 0).up(.0012).to(.008, .0012), 24), T((.005, 0, .0101))); return [(g, M['disc']), (d, M['chrome'])]


def shredder(M):
    g, d = K.Geo(), K.Geo(); g.merge(rounded_box(.36, .26, .42, .03, 3)); g.merge(rounded_box(.38, .28, .1, .03, 3), T((0, 0, .42))); d.box(-.12, .12, -.01, .01, .52, .5215); return [(g, M['phone_dark']), (d, M['grey_enamel'])]


def safe(M):
    g, t = K.Geo(), K.Geo(); g.merge(rounded_box(.5, .5, .65, .02, 2)); t.box(-.23, .23, -.256, -.25, .04, .61)
    t.merge(K.lathe(K.Profile().to(.045, 0).up(.02).to(.03, .03).to(0, .03), 16), T((-.02, -.256, .38)) @ RX(math.pi / 2)); t.box(.1, .12, -.29, -.256, .28, .42); return [(g, M['phone_dark']), (t, M['grey_enamel'])]


def binder(M, mat='card'):
    g, l = K.Geo(), K.Geo(); g.box(-.035, .035, -.145, .145, 0, .32); l.box(-.022, .022, -.1465, -.145, .2, .27); return [(g, M[mat]), (l, M['paper'])]


def unit_book(M):
    """A book seen from its fore-edge: a block of pages between boards, to be scaled per copy."""
    p, b = K.Geo(), K.Geo(); p.box(.04, .96, 0, 1, .015, .985); b.box(0, .04, 0, 1.01, 0, 1); b.box(.96, 1, 0, 1.01, 0, 1); return [(p, M['paper']), (b, M['book_tan'])]


def shelves(M, w=1.9, h=2.6, d=.3, n=6):
    g = K.Geo(); g.box(-w / 2 - .03, -w / 2, 0, d, 0, h); g.box(w / 2, w / 2 + .03, 0, d, 0, h); g.box(-w / 2, w / 2, d - .015, d, 0, h)
    for i in range(n + 1): g.box(-w / 2, w / 2, 0, d, .08 + i * (h - .1) / n - .025, .08 + i * (h - .1) / n)
    return [(g, M['white_oak'])]


def picture_frame(M, w=.3, h=.4, mat='phone_dark', border=.028, depth=.026):
    """A framed photograph hung on a wall, front towards -y, centred on the origin. The picture is a black rectangle."""
    f, m, k = K.Geo(), K.Geo(), K.Geo(); x, z = w / 2, h / 2
    f.box(-x, -x + border, -depth, 0, -z, z); f.box(x - border, x, -depth, 0, -z, z); f.box(-x + border, x - border, -depth, 0, z - border, z); f.box(-x + border, x - border, -depth, 0, -z, -z + border)
    m.box(-x + border, x - border, -depth * .55, -.002, -z + border, z - border); i = border + min(w, h) * .14
    k.box(-x + i, x - i, -depth * .62, -depth * .55, -z + i, z - i)
    return [(f, M[mat]), (m, M['linen']), (k, M['black'])]


def loft(sections, seg=6):
    """A soft flattened tube through sections of (centre, half-width along x, half-depth along y): a garment's body or sleeve."""
    seg = max(seg, 16) if seg >= 6 else seg
    g = K.Geo(); rings = []
    for (cx, cy, cz), a, b in sections: rings.append([(cx + a * math.cos(i * math.tau / seg), cy + b * math.sin(i * math.tau / seg), cz) for i in range(seg)])
    for r in rings: g.add(r, [])
    for k in range(len(rings) - 1):
        for i in range(seg): j = (i + 1) % seg; g.f.append((k * seg + j, k * seg + i, (k + 1) * seg + i, (k + 1) * seg + j))
    g.f.append(tuple(range(seg))); g.f.append(tuple(reversed(range((len(rings) - 1) * seg, len(rings) * seg)))); return g


@variable(3)
def garment(M, kind='shirt', mat='cloth_white'):
    """A garment on a hanger, its front towards -y, the hanger's hook at the origin: nobody is in it. It hangs as cloth
    hangs: sleeves falling nearly straight down beside the body, a body with some depth and soft folds below the chest.
    A shirt's collar points, placket and buttons; a jacket's lapels and pocket flaps; a coat to the knee, a puffer's
    quilted channels; a robe's shawl collar and tied belt; trousers' waistband and crease. Most hang on wooden hangers
    (EFTA00000232), some on wire; a robe may hang by its loop. `mat` may be a pattern (leopard, paisley, robe_navy...)."""
    import soft_d as SD
    cloth, wire, trim, wood = K.Geo(), K.Geo(), K.Geo(), K.Geo(); lean = K.between(-.012, .012); flare = K.vary(1.0, .05)
    cm = M[mat] if mat in M else SD.mat(mat)
    hanger = 'wire' if (K.VAR is not None and K.VIDX == 2) else 'loop' if (kind == 'robe' and K.VAR is not None and K.VIDX == 1) else 'wood'
    if hanger == 'wire':
        wire.merge(tube([(0, 0, -.1), (0, 0, -.03), (.018, 0, -.005), (.03, 0, .02), (.018, 0, .045), (-.012, 0, .04)], [.004] * 6, 4))
        wire.merge(tube([(-.2, 0, -.118), (-.1, 0, -.1), (0, 0, -.098), (.1, 0, -.1), (.2, 0, -.118)], [.006] * 5, 8))
    elif hanger == 'wood':
        hp = SD.wood_hanger(None, None); wood.merge(hp[0][0]); wire.merge(hp[1][0])
    else:                                      # by its loop, from a door hook: the shoulders slump
        trim.merge(tube([(0, .01, -.1), (0, .0, -.03), (0, .01, .0)], [.006] * 3, 6)); wire.merge(tube([(0, .03, .01), (0, .0, .03), (0, -.02, .0)], [.005] * 3, 6))
    sh = .185 if hanger != 'loop' else .15
    B = lambda z, a, b: ((lean * z, 0, z), a * (flare if z < -.5 else 1), b)
    def body(secs, folds=3, amp=.012): cloth.merge(SD.fold_loft([B(*s_) for s_ in secs], 24, folds, amp, 2))
    def sleeves(z0, length, r=.052, cuff=False):
        for sx in (-1, 1):
            sp = .02 * K.vary(1.0, .4)                                     # within about eight degrees of hanging plumb
            path = [(sx * sh, -.012, z0), (sx * (sh + .025), -.02, z0 - .06), (sx * (sh + .03 + sp * .5), -.026, z0 - length * .5), (sx * (sh + .03 + sp), -.03, z0 - length)]
            cloth.merge(SD.fold_loft([(p_, r * (1 - .12 * i / 3), r * .55 * (1 - .1 * i / 3)) for i, p_ in enumerate(path)], 14))
            if cuff: cloth.merge(loft([((path[-1][0], path[-1][1], z0 - length + .002), r * .9, r * .5), ((path[-1][0], path[-1][1], z0 - length - .055), r * .86, r * .48)]))
    def buttons(z0, z1, n, y=-.05):
        for i in range(n):
            z = z0 + (z1 - z0) * i / max(1, n - 1); trim.merge(cyl(.006, .004, 10), T((lean * z, y, z)) @ RX(math.pi / 2))
    if kind == 'shirt':
        body([(-.1, .05, .02), (-.125, .2, .035), (-.3, .205, .045), (-.55, .2, .045), (-.78, .2, .045)], 3, .01); sleeves(-.135, K.pick(.22, .58, .22), cuff=True)
        cloth.merge(loft([((0, -.01, -.085), .06, .028), ((0, -.012, -.12), .075, .036)]))
        for sx in (-1, 1): cloth.add([(sx * .01, -.05, -.105), (sx * .075, -.047, -.115), (sx * .055, -.05, -.165)], [(0, 1, 2) if sx > 0 else (2, 1, 0)])   # collar points
        cloth.box(-.014, .014, -.051, -.046, -.76, -.13); buttons(-.16, -.72, 7, -.053)
    elif kind in ('jacket', 'coat'):
        L = -.88 if kind == 'jacket' else -1.12; d = .07 if kind == 'jacket' else .1; puffer = kind == 'coat' and K.pick('wool', 'puffer', 'wool') == 'puffer'
        if puffer: d = .12
        body([(-.09, .06, .03), (-.12, .225, .05), (-.4, .225, d), (-.7, .225, d), (L, .235, d * .95)], 2, .014); sleeves(-.135, .6, .068 if not puffer else .085)
        if puffer:
            for z in [-.17 - i * .1 for i in range(int((-.17 - L) / .1))]: cloth.merge(loft([((lean * z, 0, z + .01), .229, d + .001), ((lean * z, 0, z), .232, d + .005), ((lean * z, 0, z - .012), .232, d + .005), ((lean * z, 0, z - .022), .229, d + .001)], 16))
        else:
            for sx in (-1, 1):
                cloth.add([(sx * .02, -d - .002, -.12), (sx * .11, -d - .004, -.14), (sx * .075, -d - .006, -.42), (sx * .01, -d - .003, -.46)], [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)])
                cloth.box(sx * .1 - .065, sx * .1 + .065, -d - .007, -d + .001, -.62, -.6)
            buttons(-.5, -.62 if kind == 'jacket' else -.85, K.pick(2, 3, 1) if kind == 'jacket' else 4, -d - .004)
    elif kind == 'dress': body([(-.1, .04, .02), (-.125, .17, .03), (-.38, .135, .045), (-.7, .2, .07), (-1.02, .26 * K.vary(1, .1), .085)], 4, .016)
    elif kind == 'trousers':
        body([(-.1, .2, .022), (-.14, .2, .03), (-.4, .19, .03), (-.68, .185, .03)], 2, .006); cloth.box(-.2, .2, -.033, .033, -.14, -.1)
        for sx in (-1, 1): cloth.box(sx * .095 - .003, sx * .095 + .003, -.034, -.03, -.66, -.15)
    elif kind == 'robe':
        z0 = -.09 if hanger != 'loop' else -.05
        body([(z0, .06, .03), (z0 - .03, sh + .035, .055), (-.5, .21, .08), (-.75, .22, .085), (-.98, .24, .085)], 4, .016); sleeves(z0 - .045, .55, .075, cuff=True)
        cloth.merge(loft([((0, 0, -.5), .228, .088), ((0, 0, -.54), .228, .088)], 16)); cloth.merge(loft([((.07, -.086, -.53), .02, .008), ((.1, -.1, -.75), .02, .008)])); cloth.merge(loft([((.04, -.088, -.53), .018, .008), ((.02, -.1, -.72), .018, .008)]))
        for sx in (-1, 1): cloth.add([(sx * .02, -.08, z0 - .01), (sx * .1, -.078, z0 - .03), (sx * .03, -.092, -.5), (sx * -.0, -.09, -.5)], [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)])   # shawl collar
        if mat == 'cloth_white' and K.VAR is not None and K.VIDX == 2:      # white robes with blue stripes (EFTA00000232)
            for z in (-.93, -.96): trim.merge(loft([((0, 0, z), .243, .088), ((0, 0, z - .012), .243, .088)], 16))
    tm = M['ceramic'] if mat != 'cloth_white' else M['cab_grey']
    if kind == 'robe': tm = M['cloth_blue'] if mat == 'cloth_white' else cm
    return [(cloth, cm), (wire, M['chrome']), (trim, tm), (wood, K.material('d_hanger_wood', (.62, .42, .22), .35))]


def garment_rail(M, length=6.5, heights=(1.12, 2.1), top=2.25):
    """A double clothes rail along y, on uprights: steel tube, nothing else."""
    g = K.Geo(); n = max(2, round(length / 2.2) + 1)
    for h in heights: g.merge(tube([(0, -length / 2, h + .012), (0, length / 2, h + .012)], [.014, .014], 6))
    for i in range(n): y = -length / 2 + i * length / (n - 1); g.merge(tube([(0, y, 0), (0, y, top)], [.018, .018], 6)); g.box(-.28, .28, y - .02, y + .02, 0, .03)
    return [(g, M['chrome'])]


def cyl(r, h, seg=12):
    return K.lathe(K.Profile().to(r, 0).up(h).to(0, h), seg)


def star_base(r=.28, n=5, z=.05):
    """The five-armed wheeled foot of a stool, a lamp or a machine."""
    g = K.Geo()
    for a in range(n): M_ = RZ(a * math.tau / n); g.merge(K.Geo().box(0, r, -.016, .016, z, z + .03), M_); g.merge(cyl(.022, z), M_ @ T((r - .02, 0, 0)))
    return g


def skirted_massage_table(M):
    """The massage table of the search photographs: a light blue table with a blue face cradle at its head
    (EFTA00001949), a white cotton sheet over the top falling in soft folds over the edges (EFTA00000483), a pale blue
    skirt under it, a blue towel folded at the head."""
    import soft as SF, soft_c as SC
    SC.mats(M)
    if 'vinyl_blue' not in M: M['vinyl_blue'] = K.material('vinyl_powder_blue', (.55, .68, .82), .4, tex='fabric_leather_02', tex_scale=0.6, neutral=True, bump=0.12)
    if 'cloth_powder' not in M: M['cloth_powder'] = K.material('cloth_powder_blue', (.6, .72, .85), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5)
    skirt = K.Geo().box(-.345, .345, -.9, .9, .1, .7); towel = K.Geo(); towel.merge(rounded_box(.34, .26, .05, .016, 4), T((0, .62, .78)))
    parts = [(g, M['vinyl_blue'] if m == M['vinyl'] else m) for g, m in massage_table(M) if m != M['linen']]
    sheet = SF.cushion(.78, 1.6, .1, r=.03, n_in=4, n_arc=2, bottom=False)
    for i, (x, y, z) in enumerate(sheet.v):                 # the sheet's sides hang in soft folds over the edge
        if z < .09: sheet.v[i] = (x * (1 + .012 * math.sin(y * 40)), y, z + .006 * math.sin(x * 30 + y * 17))
    return parts + [(K.Geo().merge(sheet, T((0, -.12, .668))), M['linen']), (skirt, M['cloth_powder']), (towel, M['towel_blue'])]


def exam_lamp(M):
    """A white lamp on a wheeled stand, its head a rectangle of light."""
    g, lit = star_base(.26), K.Geo(); g.merge(cyl(.018, 1.5), T((0, 0, .05))); g.merge(tube([(0, 0, 1.52), (.22, 0, 1.66), (.42, 0, 1.6)], [.012] * 3, 6)); g.box(.3, .66, -.1, .1, 1.555, 1.6); lit.box(.31, .65, -.09, .09, 1.548, 1.555)
    return [(g, M['white_enamel']), (lit, M['lamp_white'])]


def folding_chair(M, cushion='towel_blue'):
    g, pad = K.Geo(), K.Geo(); g.box(-.2, .2, -.19, .19, .44, .46); g.box(-.2, .2, .19, .21, .62, .86)
    for sx in (-1, 1): g.merge(tube([(sx * .2, -.2, 0), (sx * .2, .2, .86)], [.011, .011], 5)); g.merge(tube([(sx * .2, .24, 0), (sx * .2, -.16, .45)], [.011, .011], 5))
    pad.merge(rounded_box(.38, .36, .04, .03, 3), T((0, 0, .46)))
    return [(g, M['phone_dark']), (pad, M[cushion])]


def towel_rack(M):
    """A metal rack of folded blue towels."""
    g, tw = K.Geo(), K.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(tube([(sx * .36, sy * .17, 0), (sx * .36, sy * .17, 1.2)], [.01, .01], 5))
    for i in range(4):
        z = .12 + i * .34; g.box(-.36, .36, -.17, .17, z - .01, z)
        if i < 3:
            for x in (-.19, .19): tw.merge(towel_stack(M, 5, 'towel_blue')[0][0], T((x, 0, z)))
    return [(g, M['chrome']), (tw, M['towel_blue'])]


def bottle_cabinet(M, w=1.3, h=2.1, seed=0):
    """A tall wooden cabinet, its shelves filled with bottles, jars and containers."""
    import random
    r = random.Random(seed); kinds = {k: K.Geo() for k in ('linen', 'disc', 'towel_blue', 'cloth_pink', 'brass', 'phone_dark')}
    for i in range(5):
        z = .08 + i * (h - .1) / 5; x = -w / 2 + .05
        while x < w / 2 - .06:
            rr = r.uniform(.022, .042); hh = r.uniform(.08, .24); g = kinds[r.choice(list(kinds))]; g.merge(cyl(rr, hh, 8), T((x + rr, r.uniform(.08, .2), z))); g.merge(cyl(rr * .45, .03, 6), T((x + rr, .14, z + hh))) if r.random() < .6 else None; x += rr * 2 + r.uniform(.006, .03)
    return shelves(M, w, h, .32, 5) + [(g, M[k]) for k, g in kinds.items()]


def side_table(M, bottles=3):
    g, b = K.Geo(), K.Geo(); g.merge(rounded_box(.46, .46, .03, .02, 3), T((0, 0, .58)))
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .19 - .015, sx * .19 + .015, sy * .19 - .015, sy * .19 + .015, 0, .58)
    for i in range(bottles): b.merge(cyl(.028, .13 + .04 * i, 8), T((.12, -.14 + i * .09, .61)))
    pad = K.Geo().box(-.17, -.06, -.2, -.05, .61, .62)
    return [(g, M['cherry']), (b, M['towel_blue']), (pad, M['paper'])]


def face_cradle(M):
    """The U-shaped wooden rest with black padding, on the floor beside the table."""
    g, p = K.Geo(), K.Geo(); g.box(-.14, .14, -.02, .02, 0, .1); g.box(-.14, -.1, -.02, .2, 0, .1); g.box(.1, .14, -.02, .2, 0, .1)
    p.box(-.15, .15, -.03, .03, .1, .14); p.box(-.15, -.09, -.03, .21, .1, .14); p.box(.09, .15, -.03, .21, .1, .14)
    return [(g, M['walnut']), (p, M['phone_dark'])]


def wheeled_stool(M, mat='towel_blue'):
    g, s_ = star_base(.24), K.Geo(); g.merge(cyl(.022, .4), T((0, 0, .06))); s_.merge(rounded_box(.36, .36, .07, .17, 6), T((0, 0, .46)))
    return [(g, M['chrome']), (s_, M[mat])]


def treatment_table(M):
    """The treatment table of the closet (EFTA00001949, 643): a light-blue vinyl pad, its head section raised a little,
    on a white steel frame with four legs, a stretcher between them, rubber feet."""
    import soft as SF
    import soft_d as SD
    f, p, k = K.Geo(), K.Geo(), K.Geo()
    f.box(-.32, .32, -.88, .88, .5, .53)
    for sx in (-1, 1):
        for sy in (-1, 1): f.merge(cyl(.022, .5, 14), T((sx * .29, sy * .82, 0))); k.merge(cyl(.028, .02, 14), T((sx * .29, sy * .82, 0)))
        f.merge(tube([(sx * .29, -.82, .16), (sx * .29, .82, .16)], [.013, .013], 10))
    for sy in (-1, 1): f.merge(tube([(-.29, sy * .82, .16), (.29, sy * .82, .16)], [.013, .013], 10))
    p.merge(SF.cushion(.7, 1.3, .1, r=.04, crown=.03, n_in=3, n_arc=3), T((0, -.27, .53)))
    p.merge(K.Geo().merge(SF.cushion(.7, .5, .1, r=.04, crown=.03, n_in=3, n_arc=3), T((0, .25, 0))), T((0, .385, .54)) @ RX(math.radians(10)))
    return [(f, SD.mat('enamel_white')), (p, SD.mat('vinyl_lightblue')), (k, SD.mat('rubber'))]


def oxygen_tank(M):
    """A silver oxygen cylinder on a wheeled stand, regulator and tubing."""
    g, k = K.Geo(), K.Geo(); g.merge(K.lathe(K.Profile().to(.085, 0).up(1.0).to(.05, 1.1).to(.022, 1.14).up(.06).to(0, 1.2), 14), T((0, 0, .08))); k.merge(star_base(.2, 4, .04)); k.merge(cyl(.045, .09, 8), T((0, 0, 1.26)))
    k.merge(tube([(0, 0, 1.3), (.12, 0, 1.2), (.16, .05, .6), (.1, .12, .1)], [.006] * 4, 5))
    return [(g, M['chrome']), (k, M['phone_dark'])]


def box_unit(M, w, d, h, mat, label=None, wheels=False):
    """An appliance: a rounded box, a label, casters."""
    g, l = K.Geo(), K.Geo(); z = .05 if wheels else 0; g.merge(rounded_box(w, d, h, .03, 3), T((0, 0, z)))
    if wheels:
        for sx in (-1, 1):
            for sy in (-1, 1): l.merge(cyl(.025, .05, 6), T((sx * (w / 2 - .05), sy * (d / 2 - .05), 0)))
    out = [(g, M[mat]), (l, M['phone_dark'])]
    if label: k = K.Geo(); k.box(-w * .3, w * .3, -d / 2 - .003, -d / 2, z + h * .62, z + h * .8); out.append((k, M[label]))
    return out


def treatment_machine(M):
    """The white machine on wheels: drawers, a console with a display, hoses, and a magnifying lamp on an arm."""
    g, d, k = K.Geo(), K.Geo(), K.Geo(); g.merge(rounded_box(.5, .44, .82, .03, 3), T((0, 0, .08))); g.merge(rounded_box(.56, .46, .14, .04, 3), T((0, 0, .9)) @ Matrix.Rotation(math.radians(-12), 4, 'X'))
    for i in range(3): k.box(-.22, .22, -.225, -.22, .2 + i * .22, .21 + i * .22)
    for sx in (-1, 1):
        for sy in (-1, 1): k.merge(cyl(.03, .08, 6), T((sx * .2, sy * .17, 0)))
    d.box(-.2, -.02, -.2, -.02, 1.03, 1.035); g.merge(tube([(.2, .15, .98), (.2, .15, 1.5), (.0, -.1, 1.72), (-.12, -.3, 1.6)], [.012] * 4, 6)); g.merge(K.lathe(K.Profile(.07, 0).to(.1, 0).up(.025).to(.07, .025), 14), T((-.14, -.36, 1.57)))
    for i in range(3): k.merge(tube([(.08 + i * .06, -.2, .98), (.1 + i * .07, -.3, .7), (.12 + i * .05, -.24, .45)], [.007] * 3, 5))
    return [(g, M['white_enamel']), (d, M['lcd']), (k, M['phone_dark'])]


def cubby_unit(M):
    """White cubbies: bedding in plastic, a silver case, a towel warmer, a small fridge of bottles."""
    g, a, b, c, e = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(); w, h, d = 1.3, 2.1, .5
    for x in (-w / 2, 0, w / 2): g.box(x - .012, x + .012, 0, d, 0, h)
    for i in range(5): g.box(-w / 2, w / 2, 0, d, i * h / 4 - (.024 if i else 0), i * h / 4 + (0 if i else .024))
    g.box(-w / 2, w / 2, d - .012, d, 0, h); z = lambda i: i * h / 4 + .01
    a.merge(rounded_box(.5, .4, .34, .1, 4), T((-w / 4, .22, z(3)))); b.merge(rounded_box(.48, .34, .16, .02, 3), T((-w / 4, .2, z(2)))); c.merge(rounded_box(.46, .36, .3, .03, 3), T((-w / 4, .2, z(1)))); e.merge(rounded_box(.5, .4, .46, .02, 3), T((-w / 4, .22, z(0))))
    a.merge(rounded_box(.44, .3, .22, .08, 4), T((w / 4, .22, z(1)))); e.merge(rounded_box(.2, .16, .28, .02, 3), T((w / 4 - .14, .2, z(2)))); e.merge(rounded_box(.2, .16, .28, .02, 3), T((w / 4 + .14, .2, z(2))))
    return [(g, M['white_enamel']), (a, M['linen']), (b, M['case_alu']), (c, M['chrome']), (e, M['phone_dark'])]


RX = lambda a: Matrix.Rotation(a, 4, 'X')


def tripod_camera(M):
    """A camera on a tripod, lens towards -y."""
    g, k = K.Geo(), K.Geo(); g.merge(rounded_box(.16, .1, .11, .015, 2), T((0, 0, 1.42))); g.merge(cyl(.042, .1, 10), T((0, -.05, 1.475)) @ RX(math.pi / 2)); g.box(-.03, .03, -.02, .02, 1.53, 1.56)
    k.merge(cyl(.03, .07, 6), T((0, 0, 1.35)))
    for a in range(3): k.merge(tube([(0, 0, 1.37), (.4 * math.cos(a * 2.094 + .5), .4 * math.sin(a * 2.094 + .5), 0)], [.013, .01], 4))
    return [(g, M['phone_dark']), (k, M['chrome'])]


def lectern(M):
    g, t = K.Geo(), K.Geo(); g.merge(rounded_box(.62, .46, 1.08, .03, 3)); t.merge(K.Geo().box(-.36, .36, -.28, .28, 0, .04), T((0, 0, 1.1)) @ RX(math.radians(-14)))
    return [(g, M['passport_navy']), (t, M['dark_wood'])]


def canvas_back(M, w=.7, h=.9):
    """A painting turned to the wall: the picture faces +y; the room sees stretcher bars, raw canvas and the hanging wire."""
    b, c, k = K.Geo(), K.Geo(), K.Geo(); x, bw = w / 2, .045
    b.box(-x, -x + bw, -.02, 0, 0, h); b.box(x - bw, x, -.02, 0, 0, h); b.box(-x + bw, x - bw, -.02, 0, 0, bw); b.box(-x + bw, x - bw, -.02, 0, h - bw, h); b.box(-x + bw, x - bw, -.018, 0, h / 2 - bw / 2, h / 2 + bw / 2)
    c.box(-x, x, 0, .004, 0, h); k.merge(tube([(-x + bw, -.022, h * .72), (0, -.022, h * .78), (x - bw, -.022, h * .72)], [.002] * 3, 3))
    return [(b, M['pine']), (c, M['linen']), (k, M['chrome'])]


def stack_chair(M, seat='cloth_navy'):
    """A plain stacking chair, front towards -y."""
    g, p = K.Geo(), K.Geo()
    for sx in (-1, 1): g.merge(tube([(sx * .21, -.2, 0), (sx * .2, -.19, .44), (sx * .2, .2, .44), (sx * .2, .25, .84)], [.011] * 4, 4)); g.merge(tube([(sx * .21, .26, 0), (sx * .2, .2, .44)], [.011] * 2, 4))
    p.merge(rounded_box(.42, .4, .035, .04, 3), T((0, 0, .44))); p.merge(rounded_box(.4, .03, .26, .012, 2), T((0, .235, .58)) @ RX(math.radians(-8)))
    return [(g, M['chrome']), (p, M[seat])]


def page(M, seed=0):
    """A sheet of paper lying flat, every line of it struck out."""
    import random
    r = random.Random(seed); sh, bars = K.Geo(), K.Geo(); w, h = .216, .279; q = lambda g, x0, x1, y0, y1, z: g.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
    q(sh, -w / 2, w / 2, -h / 2, h / 2, .003); y = h / 2 - .03
    while y > -h / 2 + .025:
        x = -w / 2 + .022
        while x < w / 2 - .03: L = min(r.uniform(.03, .15), w / 2 - .022 - x); q(bars, x, x + L, y - .008, y, .0045); x += L + r.uniform(.004, .012)
        y -= r.choice((.013, .013, .013, .026))
    return [(sh, M['paper']), (bars, M['black'])]


def pallet(M, load=None):
    """A wooden pallet; loaded, as the descriptions have some: a block of brown cartons (EFTA00003125, 2391), a pile of
    white woven sacks (EFTA00002307, 2308), or a crate in clear stretch-wrap (EFTA00002249)."""
    import random
    import soft as SF
    import soft_d as SD
    g = K.Geo(); w, d = 1.2, 1.0
    for y in (-d / 2 + .05, 0, d / 2 - .05): g.box(-w / 2, w / 2, y - .045, y + .045, .022, .122)
    for i in range(7): x = -w / 2 + .05 + i * (w - .1) / 6; g.box(x - .05, x + .05, -d / 2, d / 2, .122, .144)
    for x in (-w / 2 + .05, 0, w / 2 - .05): g.box(x - .05, x + .05, -d / 2, d / 2, 0, .022)
    parts = [(g, M['pine'])]; z0 = .144; r = random.Random(hash(load) & 255)
    if load == 'cartons':
        c, t = K.Geo(), K.Geo(); bw, bd, bh = w / 4 - .004, d / 3 - .004, .25
        for k in range(3):
            for i in range(4):
                for j in range(3):
                    x = -w / 2 + (i + .5) * w / 4 + r.uniform(-.006, .006); y = -d / 2 + (j + .5) * d / 3 + r.uniform(-.006, .006); z = z0 + k * (bh + .002)
                    c.box(x - bw / 2, x + bw / 2, y - bd / 2, y + bd / 2, z, z + bh); t.box(x - .024, x + .024, y - bd / 2 - .0008, y + bd / 2 + .0008, z + bh - .0002, z + bh + .0008)
        parts += [(c, M['card_brown']), (t, SD.mat('tape'))]
    elif load == 'sacks':
        s = K.Geo()
        for k in range(4):
            for i in range(2):
                for j in range(2 if k % 2 == 0 else 1):
                    if k % 2 == 0: x, y, sw, sd = -w / 4 + i * w / 2, 0, w / 2 - .03, d - .05
                    else: x, y, sw, sd = 0, -d / 4 + i * d / 2, w - .05, d / 2 - .03
                    if j: continue
                    s.merge(SF.cushion(sw, sd, .13, r=.06, crown=.15, belly=.012, n_in=3, n_arc=3), T((x + r.uniform(-.015, .015), y + r.uniform(-.015, .015), z0 + k * .125)) @ RZ(r.uniform(-.04, .04)))
        parts += [(s, K.material('d_sack_white', (.88, .87, .84), .7, tex='hessian_380', tex_scale=.06, neutral=True, bump=.4))]
    elif load == 'crate':
        c, wr = K.Geo(), K.Geo(); ch = .7
        c.box(-w / 2 + .03, w / 2 - .03, -d / 2 + .03, d / 2 - .03, z0, z0 + ch)
        for zz in (z0 + .02, z0 + ch / 2, z0 + ch - .06):
            for sy in (-1, 1): c.box(-w / 2 + .02, w / 2 - .02, sy * (d / 2 - .02) - .01, sy * (d / 2 - .02) + .01, zz, zz + .06)
        wr.merge(SF.cushion(w - .02, d - .02, ch + .03, r=.03, n_in=3, n_arc=2), T((0, 0, z0 - .01)))
        parts += [(c, M['pine']), (wr, K.material('d_stretch_wrap', (.86, .9, .92), .12, alpha=.3, spec=.9))]
    return parts


def cinder_block(M):
    g, k = K.Geo(), K.Geo(); g.box(-.195, .195, -.095, .095, 0, .19)
    for x in (-.095, .095): k.quad((x - .065, -.06, .191), (x + .065, -.06, .191), (x + .065, .06, .191), (x - .065, .06, .191))
    return [(g, M['stone_grey']), (k, M['black'])]


def tarp_heap(M, seed=0, w=1.25, d=.95, h=.5, kind='tarp'):
    """A blue tarpaulin thrown over something on the ground (a pallet, a pile of lumber), its sides hanging and creased,
    white grommets along its hem (EFTA00002212, 2345); or, kind 'sheeting', clear plastic sheeting lying in folded
    layers with sharp creases and a loose corner lifting, glossy and see-through."""
    import random
    import soft_d as SD
    r = random.Random(seed); g, gr = K.Geo(), K.Geo()
    if kind == 'sheeting':
        z = 0.0
        for k in range(r.randint(3, 6)):
            lw, ld = w * r.uniform(.82, 1.0), d * r.uniform(.8, 1.0); a = r.uniform(-.15, .15); n = 6; P_ = []
            for i in range(n + 1):
                for j in range(n + 1):
                    u, v = i / n - .5, j / n - .5; crease = .006 * (abs(math.sin((u * 3 + r.random()) * math.pi)) + abs(math.sin((v * 2.3) * math.pi)))
                    lift = .12 * max(0, (u + v) - .55) ** 1.5 * (k == 0)                     # a loose corner on the top layer
                    P_.append((u * lw * math.cos(a) - v * ld * math.sin(a), u * lw * math.sin(a) + v * ld * math.cos(a), z + .004 + crease + lift))
            g.add(P_, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]); z += .012
        g.add([(p[0], p[1], p[2] - .003) for p in g.v], [tuple(reversed(f)) for f in g.f])
        return [(g, K.material('d_sheeting', (.82, .88, .92), .12, alpha=.45, spec=.9))]
    n = 14; P_ = {}; bw, bd = w * r.uniform(.62, .72), d * r.uniform(.6, .7); ph = [r.uniform(0, 6) for _ in range(4)]
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n - .5, j / n - .5
            ex, ey = max(0, abs(u * w) - bw / 2), max(0, abs(v * d) - bd / 2); e = math.hypot(ex, ey)            # distance outside the load's top
            hh = h * max(0, 1 - e / .2) ** 1.3 if e < .2 else 0.0
            wr = .025 * math.sin(u * 19 + ph[0] + v * 5) * math.sin(v * 15 + ph[1]) * (1 if e > .01 else .4) + .012 * math.sin(u * 7 + ph[2])
            P_[i, j] = (u * w, v * d, max(.006, hh + wr + .01))
    g.add([P_[i, j] for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)])
    g.add([(x, y, z - .004) for x, y, z in list(g.v)], [tuple(reversed(f)) for f in list(g.f)])     # its underside, where a corner lifts
    for (i, j) in [(i, 0) for i in range(1, n, 3)] + [(i, n) for i in range(1, n, 3)] + [(0, j) for j in range(1, n, 3)] + [(n, j) for j in range(1, n, 3)]:
        x, y, z = P_[i, j]; gr.merge(K.lathe(K.Profile(.006, 0).to(.011, 0).to(.011, .004).to(.006, .004).to(.006, 0), 10), T((x * .985, y * .985, z)))
    return [(g, M['tarp'] if 'tarp' in M else SD.mat('plastic_blue')), (gr, SD.mat('enamel_white'))]


def ladder(M, h=2.6):
    """An aluminium extension ladder: D-section rails 70 mm deep, flat ribbed rungs every 0.3 m, rubber feet."""
    import soft_d as SD
    g, f = K.Geo(), K.Geo(); W = .42
    for sx in (-1, 1):
        x = sx * W / 2; g.box(x - .0125, x + .0125, -.035, .035, 0, h); g.box(x - sx * .0125 - .002, x - sx * .0125 + .002, -.038, .038, 0, h)    # the rail and its flanges
        f.box(x - .02, x + .02, -.045, .045, 0, .05)
    for i in range(int((h - .3) / .3) + 1):
        z = .3 + i * .3; g.box(-W / 2 + .0125, W / 2 - .0125, -.016, .016, z - .016, z + .016)
        for k in range(3): g.box(-W / 2 + .0125, W / 2 - .0125, -.012 + k * .012 - .002, -.012 + k * .012 + .002, z + .016, z + .019)
    return [(g, M['alu']), (f, SD.mat('rubber'))]


def tower_crane(h=40.0, jib=38.0):
    """A tower crane, its mast at the origin and its jib along +x: (steel Geo, lamp Geo)."""
    g, l = K.Geo(), K.Geo(); s = .9
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * s - .07, sx * s + .07, sy * s - .07, sy * s + .07, 0, h)
    for i in range(int(h / 2.4)):
        z = i * 2.4
        for a in range(4): g.merge(tube([(s, -s, z), (s, s, z + 2.4)] if i % 2 else [(s, s, z), (s, -s, z + 2.4)], [.035, .035], 4), RZ(a * math.pi / 2))
    g.box(-12, jib, -.5, -.42, h, h + .08); g.box(-12, jib, .42, .5, h, h + .08); g.box(-12, jib, -.05, .05, h + 1.1, h + 1.18)
    for i in range(int((jib + 12) / 2)): x = -12 + i * 2; g.merge(tube([(x, -.46, h), (x + 1, 0, h + 1.14), (x + 2, .46, h)], [.03] * 3, 4))
    g.box(-1.1, 1.1, -1.1, 1.1, h - 2.2, h); g.box(-.06, .06, -.06, .06, h, h + 7); g.merge(tube([(0, 0, h + 7), (jib * .8, 0, h + 1.2)], [.02, .02], 4)); g.merge(tube([(0, 0, h + 7), (-11, 0, h + 1.2)], [.02, .02], 4)); g.box(-12, -9, -.8, .8, h - 1.4, h)
    g.merge(tube([(jib * .6, 0, h), (jib * .6, 0, h - 22)], [.012, .012], 4)); g.box(jib * .6 - .2, jib * .6 + .2, -.2, .2, h - 22.5, h - 22)
    for x, z in ((0, h + 7.1), (jib - .3, h + 1.3), (-11.8, h + 1.3)): l.merge(cyl(.14, .22, 8), T((x, 0, z)))
    return g, l


@variable(4)
def pillow(M, mat='cloth_white', w=.5):
    """A pillow or cushion: square or oblong with knife edges, plump in the middle and pinched to points at the corners
    (the sides draw in a little between them), with a seam or piping round the edge: a 0.5 m throw cushion, a bed pillow
    (white ones piped in blue, EFTA00001677), a 0.5 m square, a lumbar cushion. Any cloth, plain or printed."""
    import soft_c as SC
    SC.mats(M)
    form = K.pick('throw', 'bed', 'square', 'lumbar')
    W, D, Tm = {'throw': (w, w, .085), 'bed': (w * 1.3, w * .86, .075), 'square': (w * 1.04, w * 1.04, .09), 'lumbar': (w * 1.0, w * .6, .07)}[form]
    if mat == 'fur_grey': Tm *= 1.1
    W, D = K.vary(W, .04), K.vary(D, .04); g, p = K.Geo(), K.Geo(); n = 16; pinch = .055
    wr = [K.between(-.004, .004) for _ in range(4)]
    def at(u, v, sgn):
        x = u * W / 2 * (1 - pinch * (1 - v * v)); y = v * D / 2 * (1 - pinch * (1 - u * u))
        f = max(0.0, (1 - abs(u) ** 2.2) * (1 - abs(v) ** 2.2)) ** .6
        z = Tm * f + (wr[0] * math.sin(u * 5 + wr[1] * 400) + wr[2] * math.sin(v * 4 + wr[3] * 400)) * f
        return (x, y, Tm + sgn * z)
    us = [-1 + 2 * i / n for i in range(n + 1)]
    for sgn in (1, -1):
        o = len(g.v); g.v.extend(at(u, v, sgn) for v in us for u in us); r = n + 1
        q = [(o + j * r + i, o + j * r + i + 1, o + (j + 1) * r + i + 1, o + (j + 1) * r + i) for j in range(n) for i in range(n)]
        g.f.extend(q if sgn > 0 else [tuple(reversed(f)) for f in q])
    g = K.fix_winding(g)
    edge = [at(u, -1, 1) for u in us[:-1]] + [at(1, v, 1) for v in us[:-1]] + [at(u, 1, 1) for u in us[::-1][:-1]] + [at(-1, v, 1) for v in us[::-1][:-1]]
    piped = form == 'bed' or (K.VAR is not None and K.chance(.4)) or mat in ('damask_red', 'leopard')
    p.merge(SC.tube(edge + [edge[0]], .0055 if piped else .0035, 8, caps=False))
    pm = 'cloth_navy' if (form == 'bed' and mat == 'cloth_white') else 'gilt_frame' if mat == 'leopard' else 'cloth_red' if mat == 'damask_red' else mat
    return [(g, M[mat]), (p, M[pm])]


def shroud(M, seed=0, h=1.7, r=.26):
    """Something that stands, under a dust sheet: a sculpture, with no likeness to show."""
    import random
    rr = random.Random(seed); seg, rings = 14, 9; g = K.Geo(); ph = [rr.uniform(0, 6.28) for _ in range(3)]; lean = rr.uniform(-.04, .04); idx = []
    for k in range(rings + 1):
        t = k / rings; z = h * (1 - t); rad = r * (.42 + .25 * math.sin(min(1, t * 2.2) * math.pi / 2) + .5 * t ** 1.6) * (1.15 if .1 < t < .3 else 1); row = []
        for i in range(seg):
            a = i * math.tau / seg; f = 1 + t * .16 * math.sin(a * 3 + ph[0]) + t * .1 * math.sin(a * 5 + ph[1]); row.append((math.cos(a) * rad * f + lean * z, math.sin(a) * rad * f * .82, z if k else h))
        idx.append(row)
    vs = [p for row in idx for p in row]; fs = [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(rings) for i in range(seg)]
    g.add(vs + [(lean * h, 0, h + r * .12)], fs + [(i, len(vs), (i + 1) % seg) for i in range(seg)])
    return [(g, M['sheet'])]


def cash_bundle(M):
    """A banded bundle of banknotes."""
    g, b = K.Geo(), K.Geo(); g.box(-.078, .078, -.033, .033, 0, .013); b.box(-.016, .016, -.0335, .0335, -.0003, .0134)
    return [(g, M['cash_green']), (b, M['paper'])]


@variable(8)
def plate(M, r=.135):
    """A dinner plate, glazed white: a foot ring, a flat well, a rim rising at 25 degrees to a rolled lip. One version in
    eight is the majolica plate of EFTA00001447: a crest in the well, rings of cobalt, orange and gold."""
    import soft_d as SD
    form = K.pick('white', 'white', 'white', 'white', 'white', 'white', 'white', 'majolica'); rw = r * K.pick(.63, .6, .66, .62, .64, .6, .63, .62)
    pr = (K.Profile().to(r * .36, 0).to(r * .37, .004).to(r * .34, .005).to(rw, .006).to(r * .95, .006 + (r * .95 - rw) * .466).to(r, .025)
          .to(r - .003, .028).to(r * .94, .0235).to(rw, .0035 + .0008).to(0, .0035 + .0008))
    g = K.lathe(pr, 40)
    m = M['ceramic'] if form == 'white' else K.material(f'd_majolica_{int(r * 2000)}', tex='d_majolica', tex_scale=2 * r, rough=.2)
    return [(g, m)]


_FS = None
FLAT = ('page', 'paint_patch', 'sheet_', 'rug', 'operatory_floor', 'octagon_floor', 'massage_floor', 'closet_floor', 'library_carpet', 'canvas_back')


def mark_edges(ob, angle=50, least=.06):
    """Give a bevel weight to the edges sharper than `angle` of every loose piece of ob at least `least` metres across:
    a desk's top and a drawer's front are softened, a key, a screw or a grille's dot is left as it is."""
    import bmesh
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
    lay = bm.edges.layers.float.get('bevel_weight_edge') or bm.edges.layers.float.new('bevel_weight_edge'); seen = set(); lim = math.radians(angle); isls = []
    for v0 in bm.verts:
        if v0.index in seen: continue
        stack, isl = [v0], []
        seen.add(v0.index)
        while stack:
            v = stack.pop(); isl.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o.index not in seen: seen.add(o.index); stack.append(o)
        isls.append(isl)
    if len(isls) > 120: least = max(least, .3)          # a case of books, a wall of stones: soften the case, not each book
    for isl in isls:
        lo = [min(v.co[i] for v in isl) for i in range(3)]; hi = [max(v.co[i] for v in isl) for i in range(3)]
        if max(hi[i] - lo[i] for i in range(3)) < least: continue
        es = {e for v in isl for e in v.link_edges}
        for e in es:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim: e[lay] = 1.0
    bm.to_mesh(me); bm.free()


def finish(ob):
    """Soften every hard edge a little, as nothing made is sharp: a 2-segment bevel on edges sharper than 50 degrees,
    a few millimetres wide by the object's size, with hardened normals so the flat faces stay flat (9 Dec 2026).
    Only pieces 6 cm or more across are softened (mark_edges): the small ones would cost more than they show."""
    if ob.name.startswith(FLAT) or len(ob.data.polygons) > 40000: return
    size = max(ob.dimensions)
    if size < .03: return
    w = min(.006, max(.0012, size * .0045)); mark_edges(ob)
    bv = ob.modifiers.new('soften', 'BEVEL'); bv.width = w; bv.segments = 2; bv.limit_method = 'WEIGHT'
    bv.use_clamp_overlap = True; bv.harden_normals = True; bv.miter_outer = 'MITER_ARC'
    global _FS                                       # evaluated in a scene of its own: an operator would update the whole house each time
    if _FS is None or _FS.name not in bpy.data.scenes: _FS = bpy.data.scenes.new('finish_scratch')
    _FS.collection.objects.link(ob)
    try:
        with bpy.context.temp_override(scene=_FS, view_layer=_FS.view_layers[0]):
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        old = ob.data; ob.modifiers.remove(bv); nm = old.name; ob.data = me; bpy.data.meshes.remove(old); me.name = nm
    except Exception as e: print('finish: no bevel on', ob.name, e); ob.modifiers.remove(bv)
    finally: _FS.collection.objects.unlink(ob)


def make(name, parts, coll=None):
    """Join parts into one object with material slots; origin on the floor at the centre."""
    obs = []
    for i, (g, m) in enumerate(parts):
        if not g.v: continue
        obs.append(g.obj(f'{name}_{i}', m, coll=coll, smooth=40))
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    finish(ob)
    return ob


def place(src, M, coll=None, meta=None):
    """A linked copy of src at matrix M (shares the mesh, so it exports as an instance)."""
    ob = src.copy(); (coll or src.users_collection[0]).objects.link(ob); ob.matrix_world = M
    if meta:
        for k, v in meta.items(): ob[k] = v
    return ob
