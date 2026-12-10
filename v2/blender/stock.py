"""Open storage: the kinds of thing the search photographs show that had no room in the house.

Each is built plainly, in the colours and forms the photographs' written descriptions give most often (REFERENCES.md has
the tally for each): stainless sinks and white basins, dark and white desks, black filing cabinets, white bedding,
black speakers, glass shower doors with chrome frames, firefighters' helmets over yellow coats. Nothing here was
modelled from a photograph of a person, and nothing is a likeness of a branded thing.

Builders return [(Geo, material)] in metres, standing on z = 0, centred on x and y, the front towards -y.
Things that hang on a wall have their back on y = 0.
"""
import math

from mathutils import Matrix

import kit as K
import objects as O
import found as F
import soft as SF

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def mats(M):
    M.update(
        wood_dark=K.material('wood_dark', tex='dark_wood', tex_scale=1.3, rough=.45, bump=.3), wood_mid=K.material('wood_mid', tex='oak_veneer_01', tex_scale=1.1, rough=.5, bump=.3), lacquer_white=K.material('lacquer_white', (.88, .88, .86), .35), lacquer_black=K.material('lacquer_black', (.03, .03, .032), .4),
        stainless=K.material('stainless', (.62, .64, .65), .28, 1.0), marble_white=K.material('marble_white', (.86, .85, .82), .25), stone_fire=K.material('stone_fire', (.5, .47, .42), .8), mattress=K.material('mattress', (.86, .86, .83), .9, tex='waffle_pique_cotton', tex_scale=0.22, neutral=True, bump=0.8),
        straw=K.material('straw', (.72, .6, .35), .9, tex='hessian_380', tex_scale=0.08, neutral=True, bump=0.7), helmet_yellow=K.material('helmet_yellow', (.9, .68, .04), .35), coat_yellow=K.material('coat_yellow', (.78, .6, .1), .85), vase_blue=K.material('vase_blue', (.05, .12, .45), .12),
        vase_red=K.material('vase_red', (.45, .04, .03), .15), vase_dark=K.material('vase_dark', (.04, .035, .03), .2), bronze_gong=K.material('bronze_gong', (.55, .4, .15), .3, 1.0), fresh_paint=K.material('fresh_paint', (.93, .93, .9), .25),
        plastic_red=K.material('plastic_red', (.6, .05, .04), .35), plastic_orange=K.material('plastic_orange', (.9, .38, .04), .35), plastic_yellow=K.material('plastic_yellow', (.9, .72, .05), .35), plastic_clear=K.material('plastic_clear', (.82, .86, .88), .12, alpha=.4),
        iron_purple=K.material('iron_purple', (.35, .2, .5), .8, tex='cotton_jersey', tex_scale=0.2, neutral=True, bump=0.3), lion=K.material('toy_lion', (.8, .7, .5), .95), mane=K.material('toy_mane', (.55, .36, .16), .95), gold_box=K.material('gold_box', (.8, .62, .22), .3, 1.0),
        pink=K.material('toy_pink', (.9, .45, .6), .8), sofa_teal=K.material('sofa_teal', (.05, .35, .36), .9, tex='caban', tex_scale=0.3, neutral=True, bump=0.6), sofa_cream=K.material('sofa_cream', (.82, .76, .62), .9, tex='caban', tex_scale=0.3, neutral=True, bump=0.6), sofa_blue=K.material('sofa_blue', (.1, .16, .4), .9, tex='caban', tex_scale=0.3, neutral=True, bump=0.6),
        sofa_white=K.material('sofa_white', (.86, .85, .82), .9, tex='caban', tex_scale=0.3, neutral=True, bump=0.6), sofa_dark=K.material('sofa_dark', (.08, .06, .05), .5, tex='brown_leather', tex_scale=0.55, neutral=True, bump=0.45), felt_dark=K.material('felt_dark', (.05, .05, .055), .95, tex='caban', tex_scale=0.2, neutral=True, bump=0.5), cone_orange=K.material('cone_orange', (.85, .3, .03), .5),
        sign_red=K.material('sign_red', (.7, .04, .04), .5), dark_glass=K.material('dark_glass', (.02, .025, .03), .08),
    )
    return M


def _legs(g, w, d, h, t=.04, inset=.03):
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * (w / 2 - inset) - t / 2, sx * (w / 2 - inset) + t / 2, sy * (d / 2 - inset) - t / 2, sy * (d / 2 - inset) + t / 2, 0, h)
    return g


# ------------------------------------------------------------------ office
@O.variable(8)
def desk(M, mat='wood_dark'):
    """A desk, 1.4 by 0.7: a pedestal of three drawers under one end, two pedestals, a smaller writing table on tapered
    legs (1.1 by 0.55, EFTA00000307, 561), a top on a steel frame (a red top on black steel when the desk is black,
    EFTA00000033, 1222), a glass top on a chrome frame (EFTA00001171, 1175, 324), or a white steel desk with a slatted
    top (EFTA00003025). Wooden and dark (a calm walnut brown), mid, white, or black."""
    import soft_c as SC
    SC.mats(M)
    g, hw, mt, gl = K.Geo(), K.Geo(), K.Geo(), K.Geo(); W, D, H = 1.4, .7, .76; kind = K.pick('pedestal', 'glass', 'double', 'table', 'frame', 'pedestal', 'glass', 'slatted'); pull = K.pick('bar', 'knob', 'bar')
    if mat == 'wood_dark': mat = 'wood_walnut'
    if kind == 'table': W, D = 1.1, .55
    top_t = K.pick(.035, .03, .04)
    if kind not in ('glass', 'slatted'): g.merge(O.rounded_box(W, D, top_t, .006, 2), T((0, 0, H - top_t)))
    def pedestal(x0, x1, n):
        g.box(x0, x1, -D / 2 + .03, D / 2 - .04, .02, H - top_t); g.box(x0 + .01, x1 - .01, -D / 2 + .035, D / 2 - .05, 0, .02)
        hh = (H - top_t - .05) / n
        for i in range(n):
            z = .04 + i * hh; g.merge(SF.drawer_front(x1 - x0 - .006, hh, .018), T(((x0 + x1) / 2, -D / 2 + .03, z)))
            hw.merge(SF.bar_pull(min(.16, (x1 - x0) * .4)) if pull == 'bar' else SF.knob(), T(((x0 + x1) / 2, -D / 2 + .012, z + hh * (.7 if i == n - 1 else .5))))
    if kind in ('pedestal', 'double'):
        pedestal(W / 2 - .44, W / 2 - .02, 3)
        if kind == 'double': pedestal(-W / 2 + .02, -W / 2 + .44, 3)
        else: g.box(-W / 2 + .02, -W / 2 + .045, -D / 2 + .03, D / 2 - .04, 0, H - top_t)
        g.box(-W / 2 + .05, W / 2 - .45, D / 2 - .06, D / 2 - .04, .3, H - top_t)
        if kind == 'pedestal': g.merge(SF.drawer_front(W - .5, .1, .018), T((-.02 - .23 + .02, -D / 2 + .03, H - top_t - .11))); hw.merge(SF.bar_pull(.12) if pull == 'bar' else SF.knob(), T((-.23, -D / 2 + .012, H - top_t - .06)))
    elif kind == 'table':
        for sx in (-1, 1):
            for sy in (-1, 1): g.merge(SF.tapered_leg(H - top_t, .045, .03), T((sx * (W / 2 - .05), sy * (D / 2 - .05), 0)))
        g.box(-W / 2 + .05, W / 2 - .05, -D / 2 + .04, -D / 2 + .06, H - top_t - .1, H - top_t); g.box(-W / 2 + .05, W / 2 - .05, D / 2 - .06, D / 2 - .04, H - top_t - .1, H - top_t)
        g.merge(SF.drawer_front(.44, .09, .018), T((0, -D / 2 + .04, H - top_t - .1))); hw.merge(SF.knob(), T((-.07, -D / 2 + .022, H - top_t - .055))); hw.merge(SF.knob(), T((.07, -D / 2 + .022, H - top_t - .055)))
    elif kind == 'frame':
        for sx in (-1, 1):
            mt.box(sx * (W / 2 - .06) - .02, sx * (W / 2 - .06) + .02, -D / 2 + .05, D / 2 - .05, 0, .03); mt.box(sx * (W / 2 - .06) - .02, sx * (W / 2 - .06) + .02, -.02, .02, .03, H - top_t - .03)
            mt.box(sx * (W / 2 - .06) - .02, sx * (W / 2 - .06) + .02, -D / 2 + .08, D / 2 - .08, H - top_t - .03, H - top_t)
        mt.box(-W / 2 + .08, W / 2 - .08, D / 2 - .12, D / 2 - .09, H - top_t - .1, H - top_t - .07)
        if mat == 'lacquer_black': mat = 'plastic_red'                     # the red-topped steel desk
    elif kind == 'glass':        # 12 mm glass on a chrome tube frame: four legs, a rectangular stretcher under the top
        gl.merge(O.rounded_box(W, D, .012, .01, 2), T((0, 0, H - .012)))
        for sx in (-1, 1):
            for sy in (-1, 1): hw.merge(O.cyl(.015, H - .045, 14), T((sx * (W / 2 - .07), sy * (D / 2 - .07), 0))); hw.merge(O.cyl(.02, .02, 14), T((sx * (W / 2 - .07), sy * (D / 2 - .07), H - .032)))
        import soft_c as SC_
        z = H - .045; hw.merge(SC_.tube([(-W / 2 + .07, -D / 2 + .07, z), (W / 2 - .07, -D / 2 + .07, z), (W / 2 - .07, D / 2 - .07, z), (-W / 2 + .07, D / 2 - .07, z)], .012, 12, closed=True, caps=False))
        return [(gl, M['glass_green']), (hw, M['chrome'])]
    else:                        # slatted: white steel, a top of 50 mm slats with 8 mm gaps on square tube legs
        n = int(W / .058)
        for i in range(n): x = -W / 2 + .004 + i * W / n; g.box(x, x + W / n - .008, -D / 2, D / 2, H - .025, H)
        for sy in (-1, 1): g.box(-W / 2, W / 2, sy * (D / 2 - .02) - .02, sy * (D / 2 - .02) + .02, H - .065, H - .025)
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * (W / 2 - .03) - .02, sx * (W / 2 - .03) + .02, sy * (D / 2 - .03) - .02, sy * (D / 2 - .03) + .02, 0, H - .025)
        return [(g, M['white_enamel'])]
    return [(g, M[mat]), (hw, M['brass' if pull == 'knob' and mat != 'lacquer_black' else 'chrome']), (mt, M['phone_dark'])]


@O.variable(3)
def filing_cabinet(M, mat='lacquer_black'):
    """A steel filing cabinet of four, three or two drawers (1.32, 1.02 or 0.71 m; EFTA00000354, 355, 1318), each with
    its pull and card holder, a lock at the top. Black, putty grey, light beige or silver (EFTA00002070, 3016)."""
    import soft_d as SD
    n = K.pick(4, 3, 2); g, h = K.Geo(), K.Geo(); W, D, H = .47, .62, {4: 1.32, 3: 1.02, 2: .71}[n]; g.merge(O.rounded_box(W, D, H - .02, .008, 2), T((0, 0, .02))); g.box(-W / 2 + .02, W / 2 - .02, -D / 2 + .02, D / 2 - .02, 0, .02)
    hh = (H - .04) / n; pull = K.pick('bar', 'cup', 'bar')
    mat = dict(cab_grey='putty', beige='beige', silver='silver').get(mat, mat)
    for i in range(n):
        z = .03 + i * hh; g.merge(SF.drawer_front(W - .02, hh, .012), T((0, -D / 2, z)))
        if pull == 'cup': h.merge(SF.cup_pull(.1), T((0, -D / 2 - .012, z + hh * .58)))
        else: h.merge(SF.bar_pull(.12, .005, .02), T((0, -D / 2 - .012, z + hh * .55)))
        h.merge(SF.label_holder(.075, .035), T((0, -D / 2 - .012, z + hh * .78)))
    h.merge(SF.knob(.009, .008), T((W / 2 - .05, -D / 2 - .012, H - .04)))
    return [(g, M[mat] if mat in M else SD.mat(mat)), (h, M['chrome'])]


@O.variable(3)
def bookshelf(M, mat='lacquer_white'):
    """An empty bookshelf: the books are upstairs, with their spines to the wall."""
    g = K.Geo(); w, d, h = .9, .3, 2.0; n = K.pick(5, 5, 6); t = K.pick(.025, .025, .03)
    g.box(-w / 2, -w / 2 + t, -d / 2, d / 2, 0, h); g.box(w / 2 - t, w / 2, -d / 2, d / 2, 0, h); g.box(-w / 2, w / 2, d / 2 - .008, d / 2, 0, h)
    g.box(-w / 2, w / 2, -d / 2, d / 2, h - t, h); g.box(-w / 2 + t, w / 2 - t, -d / 2 + .01, -d / 2 + .03, 0, .07)
    for i in range(n): z = .07 + i * (h - .1) / n; g.box(-w / 2 + t, w / 2 - t, -d / 2 + .005, d / 2 - .008, z, z + .022)
    if K.chance(.5): g.box(-w / 2 - .01, w / 2 + .01, -d / 2 - .01, d / 2, h - .012, h + .012)
    return [(g, M[mat])]


@O.variable(3)
def printer(M, mat='lacquer_black'):
    """A desktop printer: its scanner lid, the control strip with a dark screen, the paper tray out in front with a sheet
    in it. Or a multifunction printer (EFTA00002081, 2091): a flatbed and its lid with a document feeder on top, a tilted
    control panel with a small screen, an output gap under the scanner, two paper cassettes. Or a mono laser printer
    (EFTA00000888, 895): a box with its output tray sunk into the top."""
    form = K.pick('inkjet', 'mfp', 'laser')
    g, p, d, k = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if form == 'mfp':
        w, dd = .45, .42
        g.merge(O.rounded_box(w, dd, .22, .02, 3)); g.merge(O.rounded_box(w, dd, .07, .02, 3), T((0, 0, .27)))          # body, then the scanner over the output gap
        for sx in (-1, 1): g.box(sx * w / 2 - .03 * sx - .015, sx * w / 2 - .03 * sx + .015, -dd / 2 + .02, dd / 2 - .02, .22, .27)
        p.box(-w * .3, w * .3, -dd / 2 + .03, dd / 2 - .08, .222, .225)                                                    # a sheet in the output
        g.merge(O.rounded_box(w - .01, dd - .01, .02, .015, 3), T((0, 0, .34)))                                            # the lid
        adf = K.Geo(); adf.merge(O.rounded_box(.36, .12, .06, .02, 3), T((0, .12, .36))); adf.box(-.16, .16, -.12, .08, .372, .382)   # the document feeder: its hump and input tray
        g.merge(adf); p.box(-.1, .1, -.11, .06, .382, .385)
        cp = K.Geo(); cp.merge(O.rounded_box(.3, .07, .02, .008, 2)); g.merge(cp, T((0, -dd / 2 - .02, .26)) @ RX(math.radians(30)))
        d.merge(K.Geo().box(-.05, .05, -.02, .02, .02, .022), T((0, -dd / 2 - .02, .26)) @ RX(math.radians(30)))
        for z0 in (.02, .11): g.box(-w / 2 + .02, w / 2 - .02, -dd / 2 - .003, -dd / 2, z0, z0 + .08); k.box(-.05, .05, -dd / 2 - .006, -dd / 2 - .003, z0 + .05, z0 + .065)
        return [(g, M[mat]), (p, M['paper']), (d, M['screen']), (k, M['cab_grey'])]
    if form == 'laser':
        w, dd, hh = .38, .37, .26
        g.merge(O.rounded_box(w, dd, hh, .02, 3)); d.box(-w * .32, w * .32, -.05, dd / 2 - .04, hh - .004, hh + .0005)     # the sunk output tray, dark
        p.box(-w * .25, w * .25, -.02, dd / 2 - .06, hh + .0005, hh + .003); g.box(-w / 2 + .015, w / 2 - .015, -dd / 2 - .003, -dd / 2, .02, .1)
        d.box(w / 2 - .1, w / 2 - .03, -dd / 2 - .002, -dd / 2, hh - .06, hh - .03)
        for i in range(3): k.merge(O.cyl(.006, .004, 12), T((w / 2 - .09 + i * .025, -dd / 2 - .002, hh - .08)) @ RX(math.pi / 2))
        return [(g, M[mat]), (p, M['paper']), (d, M['screen']), (k, M['cab_grey'])]
    w, dd, hh = K.vary(.44, .06), K.vary(.38, .05), K.pick(.2, .24, .18)
    g.merge(O.rounded_box(w, dd, hh - .03, .025, 3)); g.merge(O.rounded_box(w - .004, dd - .004, .028, .022, 3), T((0, 0, hh - .028)))
    g.box(-w / 2 + .02, w / 2 - .02, -dd / 2 - .003, -dd / 2, .02, .1)                       # the cassette's face
    g.box(-w * .38, w * .38, -dd / 2 - .11, -dd / 2, .045, .052); g.box(-w * .38, -w * .38 + .006, -dd / 2 - .11, -dd / 2, .052, .07); g.box(w * .38 - .006, w * .38, -dd / 2 - .11, -dd / 2, .052, .07)
    p.box(-w * .3, w * .3, -dd / 2 - .1, -dd / 2 + .04, .052, .055)
    d.box(-w / 2 + .03, -w / 2 + .12, -dd / 2 + .01, -dd / 2 + .05, hh - .002, hh + .001)
    for i in range(4): k.merge(O.cyl(.007, .004, 12), T((-w / 2 + .15 + i * .025, -dd / 2 + .03, hh - .001)))
    g.box(-w * .3, w * .3, -dd / 2 - .002, -dd / 2, .115, .125)                                 # the output slot's lip
    return [(g, M[mat]), (p, M['paper']), (d, M['screen']), (k, M['cab_grey'])]


@O.variable(3)
def computer(M, mat='alu'):
    """An all-in-one computer on its foot: silver, or black. The screen is off. Or a black mid-tower (EFTA00001300,
    3105, 2900, 2406): front bays, a power button, vents."""
    if K.pick('aio', 'tower', 'aio') == 'tower':
        t, d_, l_ = K.Geo(), K.Geo(), K.Geo(); t.merge(O.rounded_box(.2, .45, .45, .01, 2), T((0, 0, .015)))
        for sx in (-1, 1):
            for sy in (-1, 1): d_.merge(O.cyl(.015, .015, 12), T((sx * .08, sy * .19, 0)))
        d_.box(-.085, .085, -.228, -.225, .3, .43); d_.box(-.07, .07, -.229, -.227, .38, .4); d_.merge(SF.slats(.15, .2, 12, .004, .003), T((0, -.226, .16)))
        l_.merge(O.cyl(.012, .004, 16), T((0, -.229, .33)) @ RX(math.pi / 2))
        return [(t, M['lacquer_black']), (d_, M['phone_dark']), (l_, M['chrome'])]
    g, s, b = K.Geo(), K.Geo(), K.Geo(); W, H = K.pick(.55, .62, .5), K.pick(.43, .47, .4); th = .012; chin = K.pick(.06, .07, .0)
    frame = T((0, .02, .12)) @ RX(math.radians(-5))
    g.merge(K.Geo().merge(O.rounded_box(W, H, th, .014, 3), RX(math.pi / 2) @ T((0, H / 2, 0))), frame)
    s.merge(K.Geo().box(-W / 2 + .012, W / 2 - .012, -th - .0015, -th, .012 + chin, H - .012), frame)
    if K.pick('plate', 'arm', 'plate') == 'plate': b.merge(O.rounded_box(.2, .17, .008, .03, 3), T((0, .04, 0))); b.box(-.07, .07, .05, .062, 0, .2)
    else: b.merge(O.cyl(.09, .01, 24), T((0, .03, 0))); b.merge(O.tube([(0, .05, .01), (0, .07, .12), (0, .045, .2)], [.018, .018, .018], 10))
    return [(g, M[mat]), (s, M['screen']), (b, M[mat])]


@O.variable(2)
def keyboard(M, mat='lacquer_white'):
    """A keyboard: its keys in their rows, the long space bar, a slight rake."""
    g, k = K.Geo(), K.Geo(); W = K.pick(.43, .36); g.merge(O.rounded_box(W, .13, .012, .008, 2)); g.merge(O.rounded_box(W, .02, .006, .006, 2), T((0, .055, .012)))
    pitch = .019; cols = int((W - .02) / pitch)
    for r in range(5):
        y = -.045 + r * .021; z = .012 + r * .0012; x0 = -W / 2 + .012
        if r == 0:
            for x, w_ in ((x0, .028), (x0 + .03, .022), (x0 + .054, .022), (x0 + .078, .11), (x0 + .19, .022), (x0 + .214, .022)): k.box(x + .001, x + w_ - .001, y - .008, y + .008, z, z + .006)
            continue
        for i in range(cols): x = x0 + i * pitch; k.box(x + .0015, x + pitch - .0015, y - .008, y + .008, z, z + .006)
    return [(g, M[mat]), (k, M['paper' if mat == 'lacquer_white' else 'phone_dark'])]


@O.variable(3)
def laptop(M, mat='lacquer_black'):
    """A laptop, shut: base and lid, the hinge between them, four rubber feet."""
    g, f = K.Geo(), K.Geo(); w, d = K.pick(.33, .36, .31), K.pick(.23, .25, .215)
    g.merge(O.rounded_box(w, d, .011, .012, 3), T((0, 0, .003))); g.merge(O.rounded_box(w, d, .0065, .012, 3), T((0, 0, .0145)))
    g.merge(K.lathe(K.Profile().to(.005, 0).up(w * .7).to(0, w * .7), 12), T((-w * .35, d / 2 - .004, .014)) @ RY(math.pi / 2))
    for sx in (-1, 1):
        for sy in (-1, 1): f.merge(O.cyl(.006, .003, 12), T((sx * (w / 2 - .025), sy * (d / 2 - .025), 0)))
    g.box(-.04, .04, -d / 2 - .0005, -d / 2 + .004, .0135, .0145)
    return [(g, M[mat]), (f, M['phone_dark'])]


@O.variable(3)
def pen_cup(M, kind='pens'):
    """A cup of pens and pencils, or a calculator with its keys: what the desks had on them."""
    g, p, q = K.Geo(), K.Geo(), K.Geo()
    if kind == 'calculator':
        g.merge(O.rounded_box(.085, .15, .012, .008, 3)); p.box(-.034, .034, .03, .06, .012, .0135)
        for i in range(4):
            for j in range(5): q.box(-.036 + i * .019, -.021 + i * .019, -.066 + j * .018, -.053 + j * .018, .012, .0155)
        return [(g, M['phone_dark']), (p, M['lcd_off']), (q, M['cab_grey'])]
    n = K.pick(5, 7, 4)
    g.merge(K.lathe(P().to(.038, 0).to(.04, .1).to(.036, .1).to(.034, .006).to(0, .006), 28)) if K.pick(True, False) else g.merge(SF.rloft([(.07, .07, .008, 0), (.075, .075, .01, .1), (.068, .068, .007, .1), (.064, .064, .006, .006)]))
    for i in range(n):
        a = i * math.tau / n + K.between(-.3, .3); col = (p, q)[i % 2]; L = .15 + K.between(0, .03)
        col.merge(O.tube([(.012 * math.cos(a), .012 * math.sin(a), .01), (.03 * math.cos(a), .03 * math.sin(a), L)], [.0042, .0042], 6))
        (q if i % 2 == 0 else p).merge(O.cyl(.0045, .012, 8), T((.03 * math.cos(a), .03 * math.sin(a), L)))
    return [(g, M['phone_dark']), (p, M['cloth_blue']), (q, M['red'])]


def folder(M, mat='cloth_blue'):
    """A file folder lying with its papers in it, the tab standing up at the back: manila buff, a saturated blue, red,
    a green pressboard classification folder with a third-cut tab and a white label (as two photographs show them close,
    EFTA00007556, 8475), brown kraft (EFTA00008467); or a manila clasp envelope (EFTA00008507; mat 'envelope')."""
    import soft_d as SD
    g, p, l = K.Geo(), K.Geo(), K.Geo()
    col = dict(card=K.material('d_manila_folder', (.7, .52, .25), .75), cloth_blue=K.material('d_folder_blue', (.03, .14, .5), .7), cloth_red=K.material('d_folder_red', (.5, .04, .05), .7),
               pressboard=K.material('d_pressboard_green', (.16, .32, .2), .85, tex='hessian_380', tex_scale=.12, neutral=True, bump=.25), kraft=K.material('d_kraft_folder', (.38, .23, .1), .8),
               envelope=K.material('d_manila_envelope', (.68, .5, .24), .8)).get(mat) or M[mat]
    if mat == 'envelope':                      # a 10 by 13 clasp envelope, its flap, the brass clasp
        g.box(-.165, .165, -.125, .125, 0, .006); g.add([(-.165, .125, .0061), (.165, .125, .0061), (.13, .06, .0061), (-.13, .06, .0061)], [(0, 3, 2, 1)][::-1])
        l.box(-.012, .012, .058, .068, .0061, .007); l.box(-.003, .003, .045, .068, .007, .0085)
        return [(g, col), (l, M['brass'])]
    t = K.pick(.004, .002, .006); n = K.pick(3, 6, 2)
    g.box(-.155, .155, -.12, .12, 0, t); g.box(-.155, .155, -.12, .12, t + .004 * n, 2 * t + .004 * n)
    third = mat == 'pressboard'; tw = .1 if third else .04; tx = K.pick(-.1, 0, .1) if third else K.pick(-.08, 0, .08)
    g.box(tx - tw / 2, tx + tw / 2, .12, .138, t + .004 * n, 2 * t + .004 * n)
    if third or K.chance(.5): l.box(tx - tw / 2 + .008, tx + tw / 2 - .008, .122, .134, 2 * t + .004 * n, 2 * t + .004 * n + .0006)
    for i in range(n): p.box(-.148 + K.between(-.003, .003), .148 + K.between(-.003, .003), -.114, .117, t + i * .004, t + i * .004 + .003)
    return [(g, col), (p, M['paper']), (l, SD.mat('label'))]


def whiteboard(M):
    """A whiteboard on a wooden easel. Nothing is written on it."""
    w, b = K.Geo(), K.Geo()
    for sx in (-1, 1): w.merge(O.tube([(sx * .42, -.25, 0), (sx * .12, 0, 1.85)], [.018, .018], 4))
    w.merge(O.tube([(0, .55, 0), (0, 0, 1.8)], [.018, .018], 4)); w.box(-.5, .5, -.2, -.15, .78, .81)
    b.merge(K.Geo().box(-.45, .45, -.012, .012, 0, .62), T((0, -.16, .81)) @ RX(math.radians(-8)))
    return [(w, M['pine']), (b, M['sign_white'])]


# ------------------------------------------------------------------ bedroom
@O.variable(4)
def mattress(M):
    """A mattress off its bed: a quilted top, its border, the piping at both seams, a handle on each side."""
    top = K.pick('quilt', 'pillow', 'tight', 'quilt'); w, L, h = K.pick(1.5, 1.5, 1.38, 1.52), K.pick(2.0, 2.0, 1.9, 2.02), K.pick(.24, .22, .25, .24)
    q, b, p = K.Geo(), K.Geo(), K.Geo(); r = .045
    b.merge(SF.cushion(w, L, h - .05, r=.03, n_in=3, n_arc=2, belly=.004))
    if top == 'pillow':
        q.merge(SF.quilted(w - .02, L - .02, .08, 4, 6, .01, .05, .035), T((0, 0, h - .085)))
    else:
        q.merge(SF.quilted(w, L, .07, 4 if top == 'quilt' else 3, 6 if top == 'quilt' else 5, .009 if top == 'quilt' else .004, .03, r), T((0, 0, h - .07)))
    p.merge(SF.ring(SF.rrect(w + .004, L + .004, .03, h - .05, 4), .006, 6)); p.merge(SF.ring(SF.rrect(w + .004, L + .004, .03, .012, 4), .006, 6))
    for sx in (-1, 1): p.merge(O.tube([(sx * (w / 2 + .002), -.12, h * .45), (sx * (w / 2 + .018), -.1, h * .5), (sx * (w / 2 + .018), .1, h * .5), (sx * (w / 2 + .002), .12, h * .45)], [.006] * 4, 6))
    return [(q, M['mattress']), (b, M[K.pick('cloth_white', 'cloth_grey', 'mattress', 'cloth_beige')]), (p, M['cloth_grey'])]


@O.variable(4)
def bedding(M, mat='cloth_white'):
    """Folded linen, two to four pieces on each other, folded as linen is: each piece rounded where it folds on one side
    and showing its hems, a little offset, on the other; soft, a crease or two across its top; a duvet quilted in
    squares. Or a folded throw: grey-and-black striped faux fur (EFTA00001151, 300; 'fur'), a red plaid ('plaid',
    EFTA00000289), or a black quilted moving blanket ('moving', EFTA00002051)."""
    import soft_d as SD
    g, q, f2, f3 = K.Geo(), K.Geo(), K.Geo(), K.Geo(); z = 0.0
    special = mat in ('fur', 'plaid', 'moving'); n = K.pick(3, 2, 4, 3) if not special else K.pick(1, 2, 1, 1)
    for i in range(n):
        h = K.between(.035, .055) if not special else (.07 if mat == 'fur' else .045); w = .52 - i * .01 + K.between(-.02, .02); d = .4 - i * .008 + K.between(-.015, .015)
        M_ = T((K.between(-.01, .01), K.between(-.01, .01), z)) @ RZ(K.between(-.04, .04)); duvet = mat == 'cloth_white' and i == n - 1 and K.chance(.5)
        lay = K.Geo()
        if mat == 'moving' or duvet:
            lay.merge(SF.cushion(w, d, h, r=h * .45, crown=.05, tufts=(4, 3) if duvet else (6, 5), tuft=.008 if duvet else .018, n_in=3, n_arc=3, bottom=i == 0))
        else:
            lay.merge(SF.cushion(w - h * .4, d, h * .5, r=h * .24, crown=.0, n_in=2, n_arc=2, bottom=i == 0), T((-h * .2, 0, 0)))                      # the lower leaf
            lay.merge(SF.cushion(w - h * .4 - .012, d - .004, h * .5, r=h * .24, crown=.04, n_in=3, n_arc=2, bottom=False), T((-h * .2 + .006, .002, h * .5 - .002)))   # the upper, its hem set back
            lay.merge(K.Geo().merge(K.lathe(P().to(h * .5, 0).to(h * .5, d - .004).to(0, d - .004), 12, -math.pi / 2, math.pi / 2), T((w / 2 - h * .45, -d / 2 + .002, h * .5)) @ RX(-math.pi / 2)))   # the fold: round
            for c_ in (-.08, .1): lay.box(-w / 2 + .03, w / 2 - h * .5, c_ - .002, c_ + .002, h - .004, h + .0005)                       # creases across
        if mat == 'fur':                       # three bands of fur across the fold: grey, black, white
            nb = 4; bw = w / nb
            for k in range(nb): (g, f2, f3, f2)[k].merge(SF.cushion(bw + .03, d, h * (1 - .08 * (k % 2)), r=h * .45, crown=.1, n_in=2, n_arc=3, bottom=i == 0), M_ @ T((-w / 2 + bw * (k + .5), 0, 0)))
        else: g.merge(lay, M_)
        z += h - .004
    if mat == 'fur': return [(g, SD.mat('fur_grey')), (f2, SD.mat('fur_black')), (f3, SD.mat('fur_white'))]
    m = SD.mat('plaid') if mat == 'plaid' else K.material('d_moving_black', (.04, .04, .045), .9, tex='rough_linen', tex_scale=.3, neutral=True, bump=.5) if mat == 'moving' else M[mat]
    return [(g, m)]


@O.variable(5)
def dresser(M, mat='wood_dark'):
    """A chest of six drawers, two by three, on its feet: tapered legs, bun feet or a plinth; knobs or bar pulls. Or a
    brown bombe chest, its front and sides swelling, three drawers with brass bail pulls on cabriole feet (REFERENCES
    EFTA00000246; EFTA00000601 'antique-looking ... ornate hardware'); or a narrower chest of five drawers, each with
    one knob (EFTA00001610). White ones have black or chrome knobs (EFTA00001652, 618, 1615), not brass; the dark wood
    is a calm walnut brown. All 0.88 m high at most: they stack in twos."""
    import soft_c as SC
    SC.mats(M)
    form = K.pick('double', 'bombe', 'double', 'five', 'double')
    if form == 'bombe' and mat in ('lacquer_white', 'cab_grey'): form = 'five'        # the bombe chests are brown
    if mat == 'wood_dark': mat = 'wood_walnut'
    g, k, d = K.Geo(), K.Geo(), K.Geo(); fz = .08
    knob_m = ('phone_dark' if K.chance(.6) or K.VAR is None else 'chrome') if mat in ('lacquer_white', 'cab_grey') else 'brass'
    if form == 'bombe':
        mat = 'wood_walnut'; W0, D0, z0, z1 = .98, .46, .12, .82; rings = []; nz = 10
        bul = lambda z: .045 * math.sin(math.pi * min(1.0, max(0.0, (z - z0) / (z1 - z0) * 1.15))) ** 1.3
        for j in range(nz + 1):
            z = z0 + (z1 - z0) * j / nz; b = bul(z)
            rings.append([(x, y - b / 2, z) for x, y, _ in SF.rrect(W0 + 2 * b, D0 + b, .03 + b * .5, 0, 3)])
        g.merge(SC.skin(rings)); g.merge(O.rounded_box(W0 + .06, D0 + .06, .03, .015, 3), T((0, -.01, z1)))
        g.merge(O.rounded_box(W0 + .03, D0 + .03, .03, .01, 2), T((0, 0, z0 - .03)))
        for sx in (-1, 1):                               # cabriole feet
            for sy in (-1, 1):
                x, y = sx * (W0 / 2 - .03), sy * (D0 / 2 - .03)
                g.merge(SC.tube([(x + sx * .015, y + sy * .015, 0), (x + sx * .005, y + sy * .005, .03), (x - sx * .005, y - sy * .005, .06), (x, y, z0 - .03)], [.018, .015, .02, .03], 10))
        for zb in (z0 + .23, z0 + .46):                  # the drawer joints, following the swell
            b = bul(zb); d.box(-W0 / 2 - b + .02, W0 / 2 + b - .02, -D0 / 2 - b - .002, -D0 / 2 - b + .004, zb - .003, zb + .003)
        for i in range(3):                               # bail pulls: a back plate and a swinging handle, two to a drawer, a keyhole between
            zc = z0 + .115 + i * .23; b = bul(zc); yf = -D0 / 2 - b
            for sx in (-1, 1):
                k.merge(O.rounded_box(.075, .006, .035, .01, 2), T((sx * .26, yf - .003, zc - .017)))
                k.merge(SC.tube([(sx * .26 + .03 * math.cos(a * math.pi / 8), yf - .012, zc - .006 - .028 * math.sin(a * math.pi / 8)) for a in range(9)], .0035, 6))
            k.merge(O.rounded_box(.016, .004, .028, .006, 2), T((0, yf - .002, zc - .014)))
        return [(g, M[mat]), (k, M['brass']), (d, M['phone_dark'])]
    pull = K.pick('knob', 'bar', 'knob') if form == 'double' else 'knob'; feet = K.pick('taper', 'plinth', 'bun')
    W = 1.1 if form == 'double' else .78
    g.box(-W / 2, W / 2, -.24, .24, fz, .85); g.merge(O.rounded_box(W + .04, .52, .03, .01, 2), T((0, 0, .85)))
    if feet == 'plinth': g.box(-W / 2 + .01, W / 2 - .01, -.23, .23, 0, fz); g.box(-W / 2 - .005, W / 2 + .005, -.245, .245, fz - .02, fz)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if feet == 'taper': g.merge(SF.tapered_leg(fz, .05, .035), T((sx * (W / 2 - .04), sy * .2, 0)))
            elif feet == 'bun': g.merge(SF.turned_leg(fz, .035, 2), T((sx * (W / 2 - .05), sy * .19, 0)))
    shaker = K.chance(.4)
    if form == 'double':
        for r in range(3):
            for sx in (-1, 1):
                z = fz + .02 + r * .245; g.merge(SF.drawer_front(W / 2 - .01, .245, .02, shaker=shaker), T((sx * W / 4, -.24, z)))
                k.merge(SF.knob() if pull == 'knob' else SF.bar_pull(.14), T((sx * W / 4, -.26 if pull == 'knob' else -.26 + .002, z + .125)))
    else:
        hh = (.85 - fz - .03) / 5
        for r in range(5):
            z = fz + .02 + r * hh; g.merge(SF.drawer_front(W - .02, hh, .02, shaker=shaker), T((0, -.24, z))); k.merge(SF.knob(), T((0, -.26, z + hh / 2)))
    return [(g, M[mat]), (k, M[knob_m] if pull == 'knob' else M['chrome'])]


@O.variable(3)
def nightstand(M, mat='wood_dark'):
    """A nightstand: a drawer and a shelf, or two drawers, on four legs."""
    g, k = K.Geo(), K.Geo(); two = K.pick(False, True, False); g.merge(O.rounded_box(.5, .4, .03, .008, 2), T((0, 0, .57)))
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(SF.tapered_leg(.57, .04, .03, sx * .006, sy * .006), T((sx * .22, sy * .17, 0)))
    g.box(-.24, .24, -.19, .19, .36, .57); g.box(-.22, .22, -.17, .17, .12, .14)
    if two: g.box(-.24, .24, -.19, .19, .14, .36); g.merge(SF.drawer_front(.47, .21, .018), T((0, -.19, .145))); k.merge(SF.knob(.012), T((0, -.208, .25)))
    g.merge(SF.drawer_front(.47, .2, .018), T((0, -.19, .365))); k.merge(SF.knob(.012), T((0, -.208, .46)))
    return [(g, M[mat]), (k, M['brass'])]


@O.variable(3)
def basket(M, kind='woven'):
    """A basket as the closets and laundries have them: a woven basket with leather handles and a braided rim (they nest);
    a square rattan hamper, open, chunky weave, corner poles (EFTA00000279, 617); a round woven hamper with a domed lid
    and a knob (EFTA00001610, 1624); a white plastic laundry basket with slotted sides and hand holds. The weave is a
    texture with relief; versions differ in the colour of the cane and in their handles."""
    import soft_d as SD
    g, h, r_, x = K.Geo(), K.Geo(), K.Geo(), K.Geo(); a = K.vary(1.0, .06)
    cane = SD.mat(K.pick('wicker', 'wicker_dark', 'rattan'))
    if kind == 'hamper':                       # round, lidded
        R0, R1, H = .2 * a, .225 * a, .58
        g.merge(K.lathe(P().to(R0, 0).to(R1, H).to(R1 - .012, H).to(R0 - .012, .015).to(0, .015), 32))
        r_.merge(SD.braid([(R1 * math.cos(t * math.tau / 48), R1 * math.sin(t * math.tau / 48), H - .005) for t in range(48)], .014))
        r_.merge(SD.braid([(R0 * math.cos(t * math.tau / 48), R0 * math.sin(t * math.tau / 48), .012) for t in range(48)], .012))
        h.merge(K.lathe(P().to(R1 + .018, H + .005).to(R1 + .02, H + .035).to(R1 * .85, H + .07).to(R1 * .45, H + .095).to(0, H + .1), 32))
        r_.merge(SD.braid([((R1 + .016) * math.cos(t * math.tau / 48), (R1 + .016) * math.sin(t * math.tau / 48), H + .03) for t in range(48)], .011))
        r_.merge(K.lathe(P().to(.022, H + .095).to(.026, H + .11).to(.018, H + .13).to(.024, H + .145).to(0, H + .15), 18))
        for sx in (-1, 1): x.merge(O.tube([(sx * R1 * .98, -.06, H - .1), (sx * (R1 + .035), -.05, H - .07), (sx * (R1 + .035), .05, H - .07), (sx * R1 * .98, .06, H - .1)], [.009] * 4, 8))
        return [(g, cane), (h, cane), (r_, cane), (x, M['leather_brown'])]
    if kind == 'square':                       # a square rattan hamper, open
        W, D, H = .45 * a, .35 * a, .4; t = .016
        g.merge(SF.rloft([(W - .03, D - .03, .03, 0), (W, D, .035, H - .02), (W, D, .035, H), (W - 2 * t, D - 2 * t, .025, H), (W - .03 - 2 * t, D - .03 - 2 * t, .02, .03)], cap_first=True, cap_last=True, n=3))
        r_.merge(SD.braid(SF.rrect(W + .008, D + .008, .035, H - .006, 4), .016))
        for sx in (-1, 1):
            for sy in (-1, 1): r_.merge(O.tube([(sx * (W / 2 - .018), sy * (D / 2 - .018), .005), (sx * (W / 2 - .004), sy * (D / 2 - .004), H - .02)], [.014, .016], 10))
        strap = K.pick('leather', 'cut', 'leather')
        for sx in (-1, 1):
            if strap == 'leather': x.merge(O.tube([(sx * (W / 2 + .004), -.07, H - .09), (sx * (W / 2 + .03), -.05, H - .05), (sx * (W / 2 + .03), .05, H - .05), (sx * (W / 2 + .004), .07, H - .09)], [.008] * 4, 8))
            else: x.box(sx * W / 2 - .0035, sx * W / 2 + .0035, -.055, .055, H - .1, H - .065)          # a hand hole cut through the weave
        return [(g, cane), (r_, cane), (x, M['leather_brown'] if strap == 'leather' else SD.mat('soot'))]
    if kind == 'plastic':
        g.merge(SF.rloft([(.42, .3, .06, 0), (.54, .4, .08, .28), (.57, .43, .09, .29), (.57, .43, .09, .31), (.52, .38, .075, .31), (.4, .28, .055, .015)]))
        for sx in (-1, 1): h.box(sx * .285 - .004, sx * .285 + .004, -.06, .06, .24, .27)
        for row in range(2):                   # the slots moulded in its sides
            z = .07 + row * .09; f_ = z / .28; wx, wy = (.42 + .12 * f_) / 2 + .0015, (.3 + .1 * f_) / 2 + .0015
            for i in range(7): xx = -wx * .72 + i * wx * .24; x.box(xx - .016, xx + .016, -wy - .002, -wy + .002, z, z + .055); x.box(xx - .016, xx + .016, wy - .002, wy + .002, z, z + .055)
            for i in range(4): yy = -wy * .6 + i * wy * .4; x.box(-wx - .002, -wx + .002, yy - .014, yy + .014, z, z + .055); x.box(wx - .002, wx + .002, yy - .014, yy + .014, z, z + .055)
        return [(g, M['ceramic']), (h, M['ceramic']), (x, SD.mat('plastic_grey'))]
    g.merge(K.lathe(P().to(.17 * a, 0).to(.22 * a, .28).to(.205 * a, .28).to(.155 * a, .012).to(0, .012), 32))
    r_.merge(SD.braid([(.222 * a * math.cos(t * math.tau / 60), .222 * a * math.sin(t * math.tau / 44), .283) for t in range(44)], .013))
    hd = K.pick('leather', 'rope', 'leather')
    for sx in (-1, 1): h.merge(O.tube([(sx * .225 * a, -.07, .265), (sx * .258 * a, -.045, .33), (sx * .258 * a, .045, .33), (sx * .225 * a, .07, .265)], [.009 if hd == 'leather' else .011] * 4, 8))
    return [(g, cane), (r_, cane), (h, M['leather_brown'] if hd == 'leather' else M['rope_grey'])]


def ironing_board(M, mat='iron_purple'):
    """An ironing board folded and leaning against a wall: its back on y = 0."""
    b, l = K.Geo(), K.Geo(); b.merge(O.loft([((0, 0, 0), .19, .012), ((0, 0, 1.0), .19, .012), ((0, 0, 1.3), .06, .012)], 8), T((0, -.2, 0)) @ RX(math.radians(-8)))
    for sx in (-1, 1): l.merge(O.tube([(sx * .12, -.24, .02), (sx * .1, -.085, 1.1)], [.01, .01], 4))
    return [(b, M[mat]), (l, M['chrome'])]


@O.variable(2)
def steamer(M):
    """A garment steamer: its tank on casters, the telescopic pole, the hose up to the head on its hook."""
    g, d, k = K.Geo(), K.Geo(), K.Geo()
    g.merge(SF.cushion(.3, .34, .22, r=.06, crown=.05, n_in=2, n_arc=3), T((0, 0, .03))); d.merge(SF.cushion(.16, .14, .16, r=.04, n_in=2, n_arc=2), T((0, -.11, .2)))
    k.merge(O.cyl(.012, 1.45, 10), T((0, .1, .25))); k.merge(O.cyl(.016, .3, 10), T((0, .1, .25)))
    for sx in (-1, 1):
        for sy in (-1, 1): k.merge(O.cyl(.025, .02, 14), T((sx * .11, sy * .12, .025)) @ RY(math.pi / 2))
    k.merge(O.tube([(0, -.02, .3), (.12, -.15, .6), (.1, -.08, 1.2), (.03, .06, 1.58), (0, .09, 1.66)], [.013] * 5, 10))
    g.merge(O.rounded_box(.17, .06, .1, .02, 3), T((0, .1, 1.62))); k.merge(SF.knob(.016, .02), T((.1, -.17, .2)))
    return [(g, M['cab_grey']), (d, M['plastic_clear']), (k, M['phone_dark'])]


@O.variable(2)
def vacuum(M, kind='shop'):
    """A vacuum cleaner as the closets have them: a canister on two rear wheels, its black corrugated hose sagging to a
    chrome wand and floor head, red (as the two Miele of EFTA00001278) or black (EFTA00002071); a shop vacuum, an orange
    drum with a black motor head and hose (RIDGID, EFTA00001632, 2303), or all black; a red upright; or a cordless stick
    vacuum standing in its dock, grey with a purple wand and a clear bin (EFTA00000412, 414)."""
    import soft_d as SD
    g, d, k, x = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'shop':
        col = K.pick('plastic_orange', 'phone_dark')
        g.merge(K.lathe(P().to(.18, .075).to(.19, .1).up(.24).to(.2, .35).to(.205, .37).to(0, .37), 28)); k.merge(SF.cushion(.41, .41, .1, r=.035, crown=.12, n_in=2, n_arc=3), T((0, 0, .365)))
        for a in range(4): k.merge(O.cyl(.03, .015, 14), T((.15 * math.cos(a * math.pi / 2 + .7), .15 * math.sin(a * math.pi / 2 + .7), .03)) @ RY(math.pi / 2))
        for sx in (-1, 1): g.box(sx * .2 - .012, sx * .2 + .012, -.03, .03, .26, .34)
        k.merge(O.tube([(-.1, 0, .46), (-.08, 0, .5), (.08, 0, .5), (.1, 0, .46)], [.015] * 4, 10))
        d.merge(SD.hose([(.19, 0, .3), (.3, -.02, .33), (.42, .1, .2), (.38, .3, .05), (.2, .45, .03), (.02, .5, .03)], .026, 6))
        return [(g, M[col]), (d, M['phone_dark']), (k, M['phone_dark'] if col != 'phone_dark' else M['cab_grey'])]
    if kind == 'upright':
        g.merge(SF.cushion(.32, .3, .12, r=.04, n_in=2, n_arc=2), T((0, -.02, 0))); g.merge(O.rounded_box(.2, .16, .62, .06, 4), T((0, .06, .12)))
        d.merge(O.rounded_box(.15, .02, .4, .03, 3), T((0, -.022, .22))); k.merge(O.tube([(0, .08, .74), (0, .1, 1.08)], [.016, .016], 12)); k.merge(O.tube([(-.07, .1, 1.1), (-.05, .1, 1.14), (.05, .1, 1.14), (.07, .1, 1.1)], [.016] * 4, 10))
        for sx in (-1, 1): k.merge(O.cyl(.035, .025, 16), T((sx * .14, .1, .035)) @ RY(math.pi / 2))
        return [(g, M['plastic_red']), (d, M['plastic_clear']), (k, M['phone_dark'])]
    if kind == 'stick':                        # in its floor dock: a motor and clear bin at the top of a long wand, the head at its foot
        g.merge(SF.cushion(.26, .2, .02, r=.02, n_in=2, n_arc=2)); g.box(-.03, .03, .07, .1, .02, .95)
        x.merge(O.cyl(.016, .62, 14), T((0, .04, .1)))                                         # the wand
        k.merge(SF.cushion(.24, .09, .05, r=.02, n_in=2, n_arc=2), T((0, .0, .02)))              # the floor head
        k.merge(K.Geo().merge(K.lathe(P().to(.045, 0).up(.18).to(.04, .2).to(0, .2), 20), T((0, .05, .72))))   # the motor body
        d.merge(K.Geo().merge(K.lathe(P().to(.04, 0).up(.14).to(0, .14), 20), T((0, -.01, .76)) @ RX(math.radians(12))))   # the clear bin
        k.merge(O.tube([(0, .05, .92), (0, .1, 1.0), (0, .13, .92), (0, .1, .86)], [.014] * 4, 10))  # the handle
        return [(g, M['cab_grey']), (k, M['cab_grey']), (x, SD.mat('plastic_purple')), (d, SD.mat('glass'))]
    col = K.pick('plastic_red', 'lacquer_black')
    g.merge(SF.cushion(.3, .44, .22, r=.1, crown=.06, n_in=2, n_arc=3), T((0, 0, .04)))
    for sx in (-1, 1): k.merge(O.cyl(.075, .04, 22), T((sx * .17 - .02, .12, .075)) @ RY(math.pi / 2))
    k.merge(O.cyl(.03, .03, 14), T((0, -.18, 0))); k.merge(O.tube([(-.06, .05, .27), (-.04, .05, .3), (.04, .05, .3), (.06, .05, .27)], [.012] * 4, 10))
    d.merge(SD.hose([(0, -.22, .16), (0, -.34, .2), (.08, -.4, .1), (.2, -.42, .2), (.22, -.36, .5), (.2, -.32, .64)], .021, 6))     # the hose sags, then rises to the handle
    x.merge(O.tube([(.2, -.32, .64), (.2, -.3, .67)], [.02, .018], 12)); x.merge(O.cyl(.016, .64, 14), T((.2, -.3, .03)))   # the wand standing on its floor head
    x.merge(SF.cushion(.26, .08, .035, r=.015, n_in=2, n_arc=2), T((.2, -.3, 0)))
    return [(g, M[col]), (d, M['phone_dark']), (k, M['phone_dark']), (x, SD.mat('chrome'))]


@O.variable(2)
def hairdryer(M):
    """A hairdryer: barrel, nozzle, the intake grille at the back, its handle and two switches."""
    g, d = K.Geo(), K.Geo(); L = K.vary(.17, .1)
    g.merge(K.lathe(P().to(.03, 0).to(.038, .02).to(.04, L * .6).to(.034, L).to(.026, L + .04).to(0, L + .04), 20), T((0, .05, .1)) @ RX(math.pi / 2))
    d.merge(K.lathe(P().to(.036, 0).to(0, .002), 20), T((0, .052, .1)) @ RX(-math.pi / 2))
    g.merge(O.loft([((0, .0, .085), .022, .016), ((0, .01, .0), .02, .015), ((0, .015, -.06), .018, .014)], 12), T((0, 0, .02)))
    for i in range(2): d.box(-.006, .006, -.012, .002, .01 + i * .03, .03 + i * .03)
    d.merge(O.tube([(0, .02, -.04), (0, .04, -.1)], [.005, .004], 8))
    return [(g, M['lacquer_black']), (d, M['cab_grey'])]


@O.variable(3)
def hat(M, kind='helmet'):
    """What the photographs call hats: firefighters' traditional helmets (a high comb, a front shield, the long rear
    brim) hung over yellow turnout coats with sleeves, a high collar and silver reflective bands at chest, cuffs and hem
    (EFTA00002849-2851); baseball caps, a six-panel domed crown with a button and a curved brim, white (EFTA00002896);
    a straw hat with a dark band (EFTA00001673, 2033). Back on y = 0, hung at z = 0."""
    import soft_c as SC
    SC.mats(M)
    g, d, b_, sh = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'helmet':
        H = K.Geo()                                         # helmet, built crown up then hung tipped forward off the hook
        H.merge(SC.lathe([(0, .17), (.06, .165), (.1, .14), (.12, .09), (.125, .03), (.12, 0), (0, 0)], 28))
        rings = []
        for k in range(9):                                  # the brim: narrow at the front, long at the back, turned down at its edge
            r_in = .118; ring = []
            for i in range(32):
                a = i * math.tau / 32; ext = .05 + .09 * max(0.0, math.sin(a)) ** 1.5; r = r_in + ext * k / 8; z = -.02 * (k / 8) ** 2 * (1 + max(0.0, math.sin(a)))
                ring.append((r * math.cos(a), r * math.sin(a), z + .01))
            rings.append(ring)
        H.merge(SC.skin(rings, False, False)); H.merge(SC.skin([[(x, y, z - .006) for x, y, z in r] for r in rings[::-1]], False, False))
        H.merge(SC.tube([(0, -.06, .165), (0, .02, .178), (0, .1, .15)], .012, 10))                     # the comb
        sh.merge(O.rounded_box(.09, .012, .11, .02, 3), T((0, -.128, .05)) @ RX(math.radians(-12)))   # leather front shield
        hm = T((0, -.13, -.21)) @ RX(math.radians(12)); g.merge(H, hm); sh = K.Geo().merge(sh, T((0, -.13, -.21)) @ RX(math.radians(12)))    # perched on the hook over the collar, its long brim to the back
        d.merge(O.loft([((0, -.05, -.3), .07, .035), ((0, -.06, -.34), .24, .06), ((0, -.07, -.7), .23, .085), ((0, -.07, -1.15), .26, .095)], 16))      # the coat
        d.merge(O.loft([((0, -.05, -.24), .075, .045), ((0, -.05, -.31), .085, .05)], 16))                                                      # high collar
        for sx in (-1, 1):
            d.merge(O.loft([((sx * .2, -.06, -.36), .075, .05), ((sx * .25, -.07, -.65), .07, .05), ((sx * .27, -.07, -.92), .065, .045)], 12))
            b_.merge(O.loft([((sx * .27, -.07, -.86), .068, .048), ((sx * .272, -.07, -.9), .068, .048)], 12))                                  # cuff bands
        for z in (-.62, -1.06): b_.merge(O.loft([((0, -.07, z), .238 if z > -.8 else .262, .09 if z > -.8 else .098), ((0, -.07, z - .05), .24 if z > -.8 else .264, .092 if z > -.8 else .1)], 16))
        b_.merge(O.loft([((0, -.065, -.44), .238, .072), ((0, -.065, -.49), .238, .075)], 16))
        hc = K.pick('helmet_yellow', 'helmet_yellow', 'phone_dark') if K.VAR else 'helmet_yellow'
        return [(g, M[hc]), (d, M['coat_yellow']), (b_, M['reflective']), (sh, M['leather_black'])]
    if kind == 'straw':
        g.merge(K.lathe(P().to(.19, 0).to(.19, .012).to(.09, .02).to(.085, .1).to(0, .11), 28)); d.merge(K.lathe(P(.091, .02).to(.093, .02).up(.03).to(.089, .05), 28))
        return [(g, M['straw']), (d, M['cloth_black'])]
    # a baseball cap: a six-panel domed crown with its seams and a button, a curved, rounded brim at the front
    g.merge(SC.lathe([(0, .115), (.04, .11), (.075, .09), (.095, .055), (.1, .02), (.098, 0), (.09, .0), (0, .005)], 32))
    for i in range(6): a = i * math.tau / 6; d.merge(SC.tube([(.098 * math.cos(a), .098 * math.sin(a), .0), (.096 * math.cos(a), .096 * math.sin(a), .055), (.076 * math.cos(a), .076 * math.sin(a), .09), (.04 * math.cos(a), .04 * math.sin(a), .111)], .0018, 6))
    d.merge(O.cyl(.009, .006, 12), T((0, 0, .113)))
    rings = []
    for k in range(7):                                      # the brim: rows from the crown's edge out to its rounded front, curved across
        v = k / 6; ring = []
        for i in range(13):
            u = (i / 12 - .5) * 2; a = -math.pi / 2 + u * .95; r0 = .097; ext = .072 * math.sqrt(max(0.0, 1 - u * u)) ** .8
            r = r0 + ext * v; x, y = r * math.cos(a), r * math.sin(a); z = .004 - .012 * (u * u) * v - .008 * v
            ring.append((x, y, z))
        rings.append(ring)
    top = SC.skin(rings, False, False); bot = SC.skin([[(x, y, z - .005) for x, y, z in r][::-1] for r in rings], False, False)
    b_.merge(top); b_.merge(bot)
    for i in range(13):                                     # close the brim's rim
        pass
    rim = [rings[-1][i] for i in range(13)]; b_.add([p_ for p_ in rim] + [(x, y, z - .005) for x, y, z in rim], [(i, i + 1, 13 + i + 1, 13 + i) for i in range(12)])
    cc = K.pick('cloth_white', 'cloth_white', 'cloth_blue', 'cloth_black') if K.VAR else 'cloth_white'
    return [(g, M[cc]), (d, M[cc]), (b_, M[cc])]


# ------------------------------------------------------------------ kitchen and bath
@O.variable(3)
def sink(M, kind='steel'):
    """A stainless sink out of its counter: two bowls or one, its rolled rim, the drains, the tap deck with its mixer;
    a white basin on a pedestal; or a vanity: a cabinet with a white top, a basin and two doors."""
    g, d, c, k = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    def mixer(z, y=.17):
        t = K.Geo(); t.merge(K.lathe(P().to(.028, 0).to(.026, .02).to(.018, .03).up(.1).to(0, .13), 20), T((0, y, z)))
        t.merge(O.tube([(0, y, z + .12), (0, y - .02, z + .2), (0, y - .09, z + .21), (0, y - .14, z + .17)], [.011] * 4, 12))
        t.merge(O.tube([(0, y + .01, z + .07), (.06, y + .03, z + .09)], [.007, .006], 10)); return t
    if kind == 'steel':
        two = K.pick(True, False, True); W, D = .8, .5
        bowls = ((-.36, -.02), (.02, .36)) if two else ((-.34, .34),); y0, y1 = -.02 - .215, -.02 + .215; xs = [-W / 2] + [x for b_ in bowls for x in (b_[0] - .006, b_[1] + .006)] + [W / 2]
        g.box(-W / 2, W / 2, -D / 2, y0, .19, .202); g.box(-W / 2, W / 2, y1, D / 2, .19, .202)
        for i in range(0, len(xs), 2): g.box(xs[i], xs[i + 1], y0, y1, .19, .202)
        for x0, x1 in bowls:
            cx, bw = (x0 + x1) / 2, x1 - x0
            g.merge(SF.rloft([(bw - .02, .4, .04, .0), (bw, .42, .05, .18), (bw + .012, .43, .055, .19), (bw - .002, .418, .05, .186), (bw - .022, .398, .04, .004)]), T((cx, -.02, 0)))
            d.merge(SF.ring(SF.rrect(.07, .07, .035, .005, 4), .006, 6), T((cx, -.02, 0))); d.merge(O.cyl(.03, .002, 20), T((cx, -.02, .003)))
        g.merge(mixer(.202, .2)); return [(g, M['stainless']), (d, M['phone_dark'])]
    if kind == 'pedestal':
        g.merge(K.lathe(P().to(.13, 0).to(.1, .08).to(.085, .6).to(.11, .7).to(0, .7), 24), T((0, .08, 0)))
        g.merge(O.loft([((0, 0, .68), .12, .1), ((0, 0, .74), .27, .2), ((0, 0, .84), .29, .22), ((0, 0, .85), .28, .21), ((0, 0, .85), .24, .17), ((0, 0, .77), .1, .08)], 24))
        g.box(-.29, .29, .14, .2, .82, .855); d.merge(mixer(.855, .17)); return [(g, M['ceramic']), (d, M['chrome'])]
    c.box(-.37, .37, -.22, .24, .08, .8); c.box(-.35, .35, -.2, .22, 0, .08)
    for sx in (-1, 1): c.merge(SF.drawer_front(.36, .7, .018, shaker=K.chance(.5)), T((sx * .18, -.22, .09))); k.merge(SF.bar_pull(.1, .005, .02), T((sx * .04, -.24, .72)) @ RY(math.pi / 2))
    g.merge(O.rounded_box(.8, .52, .04, .015, 2), T((0, 0, .8)))
    g.merge(O.loft([((0, -.02, .84), .2, .14), ((0, -.02, .86), .21, .15), ((0, -.02, .861), .17, .11), ((0, -.02, .845), .08, .06)], 24)); d.merge(mixer(.84, .2))
    return [(c, M['lacquer_white']), (g, M['ceramic']), (d, M['chrome']), (k, M['chrome'])]


@O.variable(3)
def shower_door(M):
    """Glass shower doors off their stalls, the glass clear with a green-blue edge: a hinged door in a 20 mm polished
    chrome U-channel all round with a towel-bar handle (EFTA00000330, 1807); a frameless door with chrome hinges and a
    0.3 m pull; or a bath's sliding bypass pair, two overlapping panels in a top and bottom track with a towel bar
    (EFTA00000311, 562)."""
    import soft_d as SD
    g, e_, f = K.Geo(), K.Geo(), K.Geo(); kind = K.pick('framed', 'frameless', 'bypass')
    def pane(x0, x1, y, z0, z1, t=.008):
        g.box(x0 + .002, x1 - .002, y - t / 2, y + t / 2, z0 + .002, z1 - .002)
        for a, b_, c_, d_ in ((x0, x1, z0, z0 + .002), (x0, x1, z1 - .002, z1), (x0, x0 + .002, z0, z1), (x1 - .002, x1, z0, z1)): e_.box(a, b_, y - t / 2, y + t / 2, c_, d_)
    def channel(x0, x1, z0, z1, y=0.0, c=.02, t=.012):
        for a, b_, c_, d_ in ((x0, x0 + c, z0, z1), (x1 - c, x1, z0, z1), (x0 + c, x1 - c, z0, z0 + c), (x0 + c, x1 - c, z1 - c, z1)): f.box(a, b_, y - t, y + t, c_, d_)
    if kind == 'bypass':
        W, H = 1.5, 1.45
        for i, (x0, y) in enumerate(((-W / 2, -.006), (-.03, .006))): pane(x0 + .02, x0 + W / 2 + .03 - .02, y, .05, H - .03, .005); channel(x0, x0 + W / 2 + .03, .03, H - .01, y, .014, .006)
        f.box(-W / 2 - .02, W / 2 + .02, -.013, .013, H - .01, H + .04); f.box(-W / 2 - .02, W / 2 + .02, -.013, .013, 0, .03)          # the tracks
        f.box(-W / 2 + .1, W / 2 - .1, -.013, .013, .885, .905)                                                                          # the towel bar, along the outer panel
        return [(g, SD.mat('glass')), (e_, SD.mat('glass_edge')), (f, SD.mat('chrome'))]
    w, h = K.pick(.78, .7, .78), 1.95
    pane(-w / 2 + .02, w / 2 - .02, 0, .02, h - .02, .01)
    if kind == 'framed': channel(-w / 2, w / 2, 0, h)
    for z in (.3, h - .3): f.merge(O.rounded_box(.06, .03, .1, .006, 2), T((-w / 2 + .03, 0, z - .05)))
    if kind == 'framed':
        f.merge(O.tube([(w / 2 - .09, -.006, .85), (w / 2 - .09, -.05, .87), (w / 2 - .09, -.05, 1.23), (w / 2 - .09, -.006, 1.25)], [.009] * 4, 10))
    else:
        f.merge(O.cyl(.011, .3, 12), T((w / 2 - .09, -.05, .9))); f.merge(O.cyl(.011, .3, 12), T((w / 2 - .09, .05, .9)))
        for z in (.94, 1.16): f.merge(O.tube([(w / 2 - .09, -.05, z), (w / 2 - .09, .05, z)], [.007, .007], 8))
    return [(g, SD.mat('glass')), (e_, SD.mat('glass_edge')), (f, SD.mat('chrome'))]


def glass_rack(M, L=2.2):
    """An A-frame on which sheets of glass lean."""
    g = K.Geo()
    for x in (-L / 2, 0, L / 2): g.merge(O.tube([(x, -.45, .1), (x, -.04, 1.9)], [.02, .02], 4)); g.merge(O.tube([(x, .45, .1), (x, .04, 1.9)], [.02, .02], 4)); g.box(x - .03, x + .03, -.55, .55, .06, .1)
    g.box(-L / 2 - .05, L / 2 + .05, -.55, -.45, 0, .06); g.box(-L / 2 - .05, L / 2 + .05, .45, .55, 0, .06); g.box(-L / 2, L / 2, -.05, .05, 1.88, 1.92)
    return [(g, M['pine'])]


@O.variable(5)
def kitchen_range(M, mat='stainless'):
    """A freestanding range: a black enamel gas top with cast-iron grates over four burners (EFTA00000566, 2128, 999), or
    a glass top; knobs along the front; the oven door with its window and bar handle; the storage drawer under it. Or a
    professional-style range (EFTA00000104, 388, 960, 1252, 1531): continuous heavy grates, chunky knobs (red on some),
    a tubular handle, a tall stainless backguard with a shelf. Or a double wall-oven stack (EFTA00001531 'two built-in
    ovens'). All 0.76 m wide, as they stand back to back."""
    form = K.pick('gas', 'pro', 'glass', 'pro', 'wall')
    g, d, k, gr, en = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if form == 'wall':                                  # two ovens stacked in a cabinet column
        g.box(-.38, .38, -.3, .32, 0, 2.0)
        for z0 in (.62, 1.32):
            g.box(-.36, .36, -.33, -.3, z0, z0 + .62); d.box(-.27, .27, -.332, -.33, z0 + .1, z0 + .45); k.merge(SF.bar_pull(.56, .009, .04), T((0, -.33, z0 + .55)))
        d.box(-.2, .2, -.332, -.33, 1.98 - .06, 1.98 - .02)
        return [(g, M[mat]), (d, M['dark_glass']), (k, M['chrome'])]
    pro = form == 'pro'; back = pro or K.pick(True, False, True)
    g.box(-.38, .38, -.32, .33, .05, .9); g.box(-.36, .36, -.3, .31, 0, .05)
    if pro: g.merge(O.rounded_box(.76, .7, .02, .005, 2), T((0, -.02, .9))); g.box(-.38, .38, .25, .33, .92, 1.5); g.box(-.38, .38, .12, .33, 1.48, 1.5)     # the backguard and its shelf
    else: g.merge(O.rounded_box(.76, .66, .012, .01, 2), T((0, 0, .9)))
    if back and not pro: g.box(-.38, .38, .29, .33, .912, 1.05); g.box(-.38, .38, .27, .33, 1.05, 1.06)
    if form == 'glass':
        d.box(-.36, .36, -.3, .27, .912, .918)
        for sx in (-1, 1):
            for sy in (-1, 1): k.merge(SF.ring([(sx * .17 + .09 * math.cos(a * math.tau / 32), sy * .13 + .09 * math.sin(a * math.tau / 32), .919) for a in range(32)], .002, 4))
    else:
        en.box(-.37, .37, -.31, .25 if pro else .27, .912, .916)          # the black enamel cooktop
        zt = .922 if pro else .912
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = sx * .18, sy * .14; gr.merge(O.cyl(.05 if pro else .045, .02, 20), T((cx, cy, zt))); gr.merge(O.cyl(.032, .008, 20), T((cx, cy, zt + .02)))
                if not pro:
                    for a in range(4): gr.merge(K.Geo().box(.02, .12, -.006, .006, .945, .957), T((cx, cy, 0)) @ RZ(a * math.pi / 2 + math.pi / 4))
                    gr.merge(SF.ring(SF.rrect(.32, .26, .02, .945, 3), .006, 6), T((cx, cy, 0)))
        if pro:                                         # continuous heavy grates: two of them, each a frame with bars across
            for sx in (-1, 1):
                gr.merge(SF.ring(SF.rrect(.34, .5, .015, .955, 2), .01, 6), T((sx * .18, -.03, 0)))
                for j in range(5): gr.box(sx * .18 - .17, sx * .18 + .17, -.03 - .22 + j * .11 - .008, -.03 - .22 + j * .11 + .008, .945, .965)
                gr.box(sx * .18 - .008, sx * .18 + .008, -.28, .22, .945, .965)
    red = pro and K.chance(.5)
    kn = K.Geo()
    for i in range(5 if not pro else 6): kn.merge(SF.knob(.026 if pro else .018, .03 if pro else .025), T((-.3 + i * (.6 / (5 if pro else 4)), -.33, .82 if pro else .8)))
    d.box(-.33, .33, -.326, -.32, .2, .66); g.box(-.36, .36, -.33, -.32, .17, .2); g.box(-.36, .36, -.33, -.32, .66, .7)
    if pro: k.merge(O.tube([(-.3, -.33, .66), (-.3, -.375, .66), (.3, -.375, .66), (.3, -.33, .66)], [.012] * 4, 12))
    else: k.merge(SF.bar_pull(.56, .009, .04), T((0, -.33, .64)))
    g.box(-.36, .36, -.326, -.32, .06, .16); k.merge(SF.bar_pull(.3, .007, .025), T((0, -.33, .13)))
    g.box(-.36, .36, -.33, -.32, .72, .87)
    out = [(g, M[mat]), (d, M['dark_glass']), (k, M['chrome']), (gr, M['phone_dark']), (kn, M['plastic_red'] if red else M['chrome'])]
    if en.v: out.append((en, M['lacquer_black']))
    return out


@O.variable(3)
def microwave(M, mat='stainless'):
    """A countertop microwave: the door's window, its handle, the keypad and the dark display beside it."""
    g, d, k = K.Geo(), K.Geo(), K.Geo(); w, h = K.vary(.5, .05), K.vary(.29, .05)
    g.merge(O.rounded_box(w, .38, h, .015, 2)); d.box(-w / 2 + .03, w / 2 - .17, -.194, -.19, .03, h - .03)
    g.box(-w / 2 + .01, w / 2 - .14, -.196, -.19, .01, .02); g.box(-w / 2 + .01, w / 2 - .14, -.196, -.19, h - .02, h - .01)
    k.merge(SF.bar_pull(h - .1, .007, .025), T((w / 2 - .155, -.19, h / 2)) @ RY(math.pi / 2))
    d.box(w / 2 - .12, w / 2 - .03, -.194, -.19, h - .07, h - .035)
    for i in range(3):
        for j in range(4): k.box(w / 2 - .115 + i * .028, w / 2 - .093 + i * .028, -.196, -.19, .04 + j * .032, .062 + j * .032)
    g.merge(SF.slats(.18, .12, 9), T((0, .19, h / 2)) @ RZ(math.pi))
    return [(g, M[mat]), (d, M['dark_glass']), (k, M['cab_grey'])]


@O.variable(2)
def dishwasher(M, mat='stainless'):
    """A dishwasher out of its counter: the door with its recessed handle, the control strip, the toe kick."""
    g, d = K.Geo(), K.Geo(); g.box(-.3, .3, -.29, .3, .1, .85); g.box(-.28, .28, -.26, .28, 0, .1); g.merge(SF.drawer_front(.6, .64, .02), T((0, -.29, .1)))
    d.box(-.3, .3, -.31, -.29, .76, .85); d.merge(SF.bar_pull(.42, .008, .03), T((0, -.31, .72)))
    for i in range(5): d.merge(O.cyl(.006, .003, 12), T((-.2 + i * .04, -.3, .855)))
    d.box(.15, .24, -.3, -.26, .851, .853)
    return [(g, M[mat]), (d, M['phone_dark'])]


@O.variable(3)
def small_appliance(M, kind='coffee'):
    """A drip coffee maker with its carafe, a two-slot toaster, or a kettle on its base."""
    g, d, h = K.Geo(), K.Geo(), K.Geo()
    if kind == 'toaster':
        w = K.vary(.28, .06); g.merge(SF.cushion(w, .17, .19, r=.04, n_in=2, n_arc=3)); d.box(-.1, .1, -.05, -.02, .188, .192); d.box(-.1, .1, .02, .05, .188, .192)
        h.box(w / 2, w / 2 + .012, -.012, .012, .11, .135); h.merge(SF.knob(.012, .01), T((w / 2 - .06, -.085, .05)))
        for sx in (-1, 1):
            for sy in (-1, 1): h.merge(O.cyl(.008, .006, 10), T((sx * (w / 2 - .03), sy * .06, -.006)))
        return [(g, M['chrome']), (d, M['phone_dark']), (h, M['phone_dark'])]
    if kind == 'kettle':
        g.merge(K.lathe(P().to(.085, 0).to(.092, .02).to(.088, .12).to(.07, .19).to(.035, .21).to(0, .215), 28), T((0, 0, .025)))
        d.merge(O.tube([(.07, 0, .2), (.12, 0, .23), (.145, 0, .18), (.13, 0, .08), (.08, 0, .06)], [.011] * 5, 10)); d.merge(O.tube([(-.08, 0, .14), (-.13, 0, .2)], [.014, .008], 10))
        h.merge(K.lathe(P().to(.1, 0).to(.1, .02).to(.08, .025).to(0, .025), 28)); d.merge(O.cyl(.03, .012, 20), T((0, 0, .235)))
        return [(g, M['stainless']), (d, M['phone_dark']), (h, M['phone_dark'])]
    if kind == 'toaster_oven':       # a small white or stainless toaster oven: glass door with a dark window, two dials, a bar handle (EFTA00000301, 303, 304)
        body = K.pick('lacquer_white', 'stainless', 'lacquer_white'); w_ = K.Geo()
        g.merge(SF.cushion(.42, .33, .24, r=.02, n_in=2, n_arc=2), T((0, 0, .012)))
        w_.box(-.19, .07, -.168, -.164, .045, .22); d.box(-.17, .05, -.17, -.166, .065, .2)
        for z in (.18, .09): h.merge(SF.knob(.016, .018), T((.14, -.165, z)))
        h.merge(SF.bar_pull(.2, .006, .025), T((-.06, -.168, .235)))
        for sx in (-1, 1):
            for sy in (-1, 1): h.merge(O.cyl(.01, .012, 10), T((sx * .18, sy * .13, 0)))
        return [(g, M[body]), (d, M['dark_glass']), (h, M['phone_dark']), (w_, M['glass'])]
    if kind == 'espresso':           # a compact pod or espresso machine, silver and black
        g.merge(SF.cushion(.15, .3, .25, r=.03, n_in=2, n_arc=2), T((0, .0, .0))); d.merge(O.rounded_box(.13, .1, .03, .01, 2), T((0, -.12, .0)))
        d.box(-.035, .035, -.17, -.14, .2, .23); h.merge(O.cyl(.025, .04, 16), T((0, -.135, .16))); d.merge(O.cyl(.028, .055, 16), T((0, -.11, .035)))
        return [(g, M['stainless']), (d, M['phone_dark']), (h, M['chrome'])]
    import soft_c as SC
    SC.mats(M)
    body = K.pick('lacquer_black', 'stainless', 'lacquer_white'); cf = K.Geo(); gl = K.Geo()
    g.merge(O.rounded_box(.22, .22, .035, .02, 3), T((0, -.01, 0))); g.merge(O.rounded_box(.22, .1, .3, .02, 3), T((0, .08, .035))); g.merge(SF.cushion(.24, .26, .07, r=.02, n_in=2), T((0, .0, .33)))
    gl.merge(K.lathe(P().to(.055, 0).to(.075, .05).to(.075, .1).to(.05, .14).to(.045, .16), 28), T((0, -.025, .036)))   # the carafe: one skin of clear glass
    cf.merge(K.lathe(P().to(.05, 0).to(.069, .05).to(.069, .066).to(0, .066), 28), T((0, -.025, .043)))                                                            # coffee in it, to 40 percent
    h.merge(O.tube([(.07, -.025, .15), (.11, -.025, .14), (.11, -.025, .06), (.07, -.025, .05)], [.009] * 4, 10)); h.merge(O.cyl(.05, .01, 24), T((0, -.025, .19)))
    h.box(-.05, .05, -.131, -.129, .345, .365)                                                                                                                         # the label plate, on the head's front
    return [(g, M[body]), (gl, M['acrylic']), (cf, M['dark_glass']), (h, M['phone_dark'])]


def wine_rack(M):
    """A wooden rack with its bottles, in a medium wood, and two clear glass decanters with stoppers on top, one at
    each end (EFTA00001000, 104, 1443)."""
    g, b, d = K.Geo(), K.Geo(), K.Geo()
    for i in range(4): g.box(-.3, .3, -.14, .14, i * .13, i * .13 + .012)
    for x in (-.3, -.1, .1, .3): g.box(x - .006, x + .006, -.14, .14, 0, .4)
    for r in range(3):
        for c_ in range(3): b.merge(K.lathe(P().to(.037, 0).up(.19).to(.014, .25).up(.05).to(0, .3), 10), T((-.2 + c_ * .2, .13, .055 + r * .13)) @ RX(math.pi / 2))
    for x in (-.2, .2): d.merge(K.lathe(P().to(.06, 0).to(.075, .05).to(.06, .11).to(.018, .15).to(.02, .2).to(0, .2), 28), T((x, 0, .402))); d.merge(K.lathe(P().to(.03, 0).to(.028, .03).to(0, .04), 16), T((x, 0, .6)))
    import soft_c as SC
    SC.mats(M)
    return [(g, M['wood_mid']), (b, M['dark_glass']), (d, M['acrylic'])]


@O.variable(3)
def cooler(M, mat='plastic_orange'):
    """A cooler: the body, its white lid hinged at the back, the swing handle, the drain plug."""
    g, l, h = K.Geo(), K.Geo(), K.Geo(); w = K.pick(.58, .5, .66); g.merge(SF.cushion(w, .34, .3, r=.035, n_in=3, n_arc=2)); l.merge(SF.cushion(w + .02, .36, .07, r=.03, crown=.05, n_in=3, n_arc=2), T((0, 0, .29)))
    h.merge(O.tube([(-w * .35, 0, .37), (-w * .35, 0, .41), (w * .35, 0, .41), (w * .35, 0, .37)], [.012] * 4, 10))
    for sx in (-1, 1): h.box(sx * (w / 2 + .005) - .01, sx * (w / 2 + .005) + .01, -.04, .04, .2, .24)
    h.merge(SF.knob(.012, .012), T((w / 2 - .06, -.17, .04)))
    return [(g, M[mat]), (l, M['ceramic']), (h, M['ceramic'])]


@O.variable(4)
def dining_table(M, mat='wood_dark'):
    """A dining table, top at 0.76 m. Most often, as nine of fourteen descriptions and the kitchen photographs have it
    (EFTA00000391, 1249, 1463), a 12 mm clear glass top with a green edge on a chrome frame: four square or round legs
    and a perimeter rail, or two sled legs ('glass'). Or a light slatted teak table (EFTA00001698, 'teak'); a white
    wicker table (EFTA00002157, 'wicker'); or wooden, 2 by 1: tapered legs with an apron, turned legs, or trestles."""
    import soft_d as SD
    g = K.Geo()
    if mat == 'glass':
        gl, ed, fr = K.Geo(), K.Geo(), K.Geo(); W, D, H = 1.6, .9, .76; kind = K.pick('square', 'round', 'sled', 'square')
        gl.box(-W / 2 + .002, W / 2 - .002, -D / 2 + .002, D / 2 - .002, H - .012, H)
        for x0, x1, y0, y1 in ((-W / 2, W / 2, -D / 2, -D / 2 + .002), (-W / 2, W / 2, D / 2 - .002, D / 2), (-W / 2, -W / 2 + .002, -D / 2 + .002, D / 2 - .002), (W / 2 - .002, W / 2, -D / 2 + .002, D / 2 - .002)): ed.box(x0, x1, y0, y1, H - .012, H)
        ix, iy = W / 2 - .12, D / 2 - .1
        if kind == 'sled':
            for sx in (-1, 1):
                fr.merge(SD.rod([(sx * ix, -iy, .01), (sx * ix, -iy, H - .035), (sx * ix, iy, H - .035), (sx * ix, iy, .01), (sx * ix, -iy, .01)], .016, up=(1, 0, 0), n=10))
            fr.merge(O.cyl(.014, 2 * ix, 12), T((-ix, 0, H - .035)) @ RY(math.pi / 2))
        else:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    if kind == 'square': fr.box(sx * ix - .02, sx * ix + .02, sy * iy - .02, sy * iy + .02, 0, H - .012)
                    else: fr.merge(O.cyl(.022, H - .012, 14), T((sx * ix, sy * iy, 0)))
            for sy in (-1, 1): fr.box(-ix, ix, sy * iy - .012, sy * iy + .012, H - .062, H - .012)
            for sx in (-1, 1): fr.box(sx * ix - .012, sx * ix + .012, -iy, iy, H - .062, H - .012)
        for sx in (-1, 1):
            for sy in (-1, 1): fr.merge(O.cyl(.018, .004, 12), T((sx * ix, sy * iy, H - .016)))      # the glass sits on clear pads
        return [(gl, SD.mat('glass')), (ed, SD.mat('glass_edge')), (fr, SD.mat('chrome'))]
    if mat == 'teak':                          # light slatted teak: slats with gaps, an apron, square legs
        W, D, H = 1.8, .95, .76; n = 11
        for i in range(n): y = -D / 2 + (i + .5) * D / n; g.box(-W / 2, W / 2, y - D / n / 2 + .006, y + D / n / 2 - .006, H - .025, H)
        for sy in (-1, 1): g.box(-W / 2 + .06, W / 2 - .06, sy * (D / 2 - .06) - .012, sy * (D / 2 - .06) + .012, H - .11, H - .025)
        for sx in (-1, 1): g.box(sx * (W / 2 - .06) - .012, sx * (W / 2 - .06) + .012, -D / 2 + .06, D / 2 - .06, H - .11, H - .025)
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * (W / 2 - .07) - .03, sx * (W / 2 - .07) + .03, sy * (D / 2 - .07) - .03, sy * (D / 2 - .07) + .03, 0, H - .025)
        return [(g, SD.mat('teak'))]
    if mat == 'wicker':                        # white wicker: woven apron and legs under a white top
        w_ = K.Geo(); W, D, H = 1.6, .9, .76
        g.merge(O.rounded_box(W, D, .03, .03, 3), T((0, 0, H - .03)))
        w_.merge(SF.rloft([(W - .08, D - .08, .04, H - .16), (W - .06, D - .06, .04, H - .03)], cap_first=False, cap_last=False))
        for sx in (-1, 1):
            for sy in (-1, 1): w_.merge(O.cyl(.032, H - .1, 14), T((sx * (W / 2 - .1), sy * (D / 2 - .1), 0)))
        return [(g, SD.mat('enamel_white')), (w_, SD.mat('wicker_white'))]
    kind = K.pick('taper', 'turned', 'trestle', 'taper'); g.merge(O.rounded_box(2.0, 1.0, .04, .02, 3), T((0, 0, .72)))
    if kind == 'trestle':
        for sx in (-1, 1): g.box(sx * .75 - .04, sx * .75 + .04, -.38, .38, 0, .06); g.box(sx * .75 - .035, sx * .75 + .035, -.08, .08, .06, .66); g.box(sx * .75 - .04, sx * .75 + .04, -.4, .4, .66, .72)
        g.box(-.75, .75, -.03, .03, .2, .28)
        return [(g, M[mat])]
    g.box(-.92, .92, -.44, -.42, .62, .72); g.box(-.92, .92, .42, .44, .62, .72); g.box(-.94, -.92, -.44, .44, .62, .72); g.box(.92, .94, -.44, .44, .62, .72)
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(SF.tapered_leg(.72, .08, .05) if kind == 'taper' else SF.turned_leg(.72, .045, 1), T((sx * .9, sy * .41, 0)))
    return [(g, M[mat])]


# ------------------------------------------------------------------ sitting room
@O.variable(6)
def sofa(M, mat='sofa_white'):
    """A sofa, 2.0 long and 0.9 deep at most (they stand on end, as movers stand them). White, cream, teal, blue, dark
    leather: the colours the photographs give. Its forms: a three-seat sofa with track arms; an English sofa with low
    rolled arms, a deep seat and turned feet on casters (REFERENCES EFTA00000289, 568); a sectional's one-armed run, in
    white leather when it is white and piped in yellow when it is cream (EFTA00001581, 1547, 886, 1558); a low modern
    sofa on a black plinth that shows as a band (EFTA00000373, photograph 536); a gently curved sofa (EFTA00000648); a
    sloped-arm sofa. Loose seat and back cushions, crowned and piped; the dark leather and teal ones buttoned
    (EFTA00001018). The back is closed behind."""
    import soft_c as SC
    SC.mats(M)
    up, ft, pp = K.Geo(), K.Geo(), K.Geo(); form = K.pick('track', 'english', 'sectional', 'low', 'curved', 'slope')
    W, D = (2.0, .9) if form != 'curved' else (1.8, .8)
    arm = {'english': 'roll', 'slope': 'slope', 'low': 'low'}.get(form, 'track'); leg = 'turned' if form == 'english' else 'plinth' if form == 'low' else K.pick('taper', 'block', 'taper')
    lz = .13 if form == 'low' else .1 if form == 'english' else K.pick(.11, .09, .1); bh = .2 if form != 'low' else .16
    aw = .22 if arm == 'roll' else .19; ns = 3; leather = mat == 'sofa_dark'; tufted = leather or (mat == 'sofa_teal' and form == 'track')
    um = mat; pm = mat
    if form == 'sectional' and mat == 'sofa_white': um = pm = 'leather_white_smooth'
    if form == 'sectional' and mat == 'sofa_cream': pm = 'bench_yellow'
    up.merge(SF.cushion(W, D, bh, r=.025, n_in=3, n_arc=2), T((0, 0, lz)))
    bk_h = .19 if form != 'low' else .17; bk_t = .42 if form != 'low' else .3
    back = SF.cushion(W - .014, bk_t + .08, bk_h, r=.06, tufts=(9, 2) if tufted else (0, 0), tuft=.014, n_in=3, n_arc=2, bottom=True)
    up.merge(back, T((0, D / 2 - bk_h / 2, lz + bh + bk_t / 2 - .01)) @ RX(math.pi / 2))      # flush with the back of the base, closed behind
    arms = (-1, 1) if form != 'sectional' else (-1,)
    for sx in arms:
        if arm == 'roll':      # a low English roll, scrolled over outwards
            a = SF.cushion(aw, D - .02, .2, r=.095, belly=.012, n_in=2, n_arc=2, bottom=True); up.merge(a, T((sx * (W / 2 - aw / 2 - .012), -.01, lz + bh - .03)))
        elif arm == 'low': up.merge(SF.cushion(aw, D, .2, r=.03, n_in=2, n_arc=2, bottom=True), T((sx * (W / 2 - aw / 2), 0, lz + bh - .02)))
        else:
            a = SF.cushion(aw, D, .25 if arm != 'slope' else .21, r=.03 if arm == 'track' else .06, n_in=2, n_arc=2, bottom=True)
            up.merge(a, T((sx * (W / 2 - aw / 2), 0, lz + bh - .02)))
    if form == 'sectional': x0, x1 = -W / 2 + aw, W / 2 - .01
    else: x0, x1 = -W / 2 + aw, W / 2 - aw
    iw = x1 - x0; cw = iw / ns; sd = D - .2
    for i in range(ns):
        x = x0 + (i + .5) * cw
        up.merge(SF.cushion(cw - .012, sd, .13, r=.04, crown=.06, belly=.004, n_in=3, n_arc=2, bottom=False), T((x, -D / 2 + sd / 2 + .005, lz + bh - .005)))
        if not leather:
            pp.merge(SF.piped(cw - .012, sd, .13, .04, (.04, .09), .005), T((x, -D / 2 + sd / 2 + .005, lz + bh - .005)))
            if not tufted: up.merge(SF.cushion(cw - .02, .4 if form != 'low' else .3, .16, r=.06, crown=.1, belly=.01, n_in=3, n_arc=2, bottom=True), T((x, D / 2 - .19 - .042, lz + bh + (.33 if form != 'low' else .26))) @ RX(math.radians(78)))
    if leg == 'plinth':
        ft.merge(O.rounded_box(W - .08, D - .1, lz, .02, 2), T((0, .0, 0)))
    else:
        for sx in (-1, 0, 1):
            for sy in (-1, 1):
                if sx == 0 and sy == 1: continue
                x, y = sx * (W / 2 - .07), sy * (D / 2 - .07)
                if leg == 'taper': ft.merge(SF.tapered_leg(lz, .045, .03, sx * .008, sy * .008), T((x, y, 0)))
                elif leg == 'block': ft.box(x - .03, x + .03, y - .03, y + .03, 0, lz)
                else: ft.merge(SF.turned_leg(lz, .03, 0), T((x, y, 0)))
    out = [(up, M[um]), (ft, M['wood_walnut' if leg in ('taper', 'turned') else 'lacquer_black' if leg == 'plinth' else 'phone_dark']), (pp, M[pm])]
    if form == 'curved':       # bend the whole sofa round a centre in front of it, so the back is the long side of the arc
        Rc = 4.0
        for g, _ in out:
            for i, (x, y, z) in enumerate(g.v):
                th = x / Rc; r = Rc + y; g.v[i] = (r * math.sin(th), r * math.cos(th) - Rc + .07, z)
    return out


@O.variable(7)
def side_table(M, mat='lacquer_white'):
    """A small side table: a round top on a pedestal, a square one on four legs, or a drum. Or what the photographs and
    descriptions add: a brass drum table with reeded sides and an open shelf (photograph EFTA00000714), a mirrored cube
    with chrome edges (EFTA00000035, 1224), a tree-stump table with bark sides and a ringed top (EFTA00001084), a dark
    wood table with carved cabriole legs (EFTA00001403)."""
    import soft_c as SC
    SC.mats(M)
    if mat == 'wood_dark': mat = 'wood_walnut'
    g = K.Geo(); kind = K.pick('pedestal', 'brass', 'legs', 'mirror', 'drum', 'stump', 'carved')
    if kind == 'brass':
        b_ = K.Geo(); r = .225
        b_.merge(SC.lathe([(0, .53), (r, .53), (r, .55), (0, .55)], 40)); b_.merge(SC.lathe([(0, 0), (r, 0), (r, .03), (0, .03)], 40)); b_.merge(SC.lathe([(0, .27), (r - .01, .27), (r - .01, .285), (0, .285)], 40))
        for i in range(36):
            a = i * math.tau / 36; b_.merge(O.cyl(.007, .5, 8), T((r * math.cos(a), r * math.sin(a), .03)))
        return [(b_, M['brass'])]
    if kind == 'mirror':
        mi, ch = K.Geo(), K.Geo(); h = .5; e = .012
        mi.box(-.225, .225, -.225, .225, 0, h)
        for x in (-.225, .225):
            for y in (-.225, .225): ch.box(x - e, x + e, y - e, y + e, 0, h)
            for z in (0, h): ch.box(x - e, x + e, -.225, .225, z - e * (z > 0), z + e * (z == 0)); ch.box(-.225, .225, x - e, x + e, z - e * (z > 0), z + e * (z == 0))
        return [(mi, M['mirror']), (ch, M['chrome'])]
    if kind == 'stump':
        st, tp = K.Geo(), K.Geo(); r = K.between(.2, .25)
        st.merge(SC.lathe([(0, 0), (r * 1.12, 0), (r * 1.03, .06), (r, .2), (r * .98, .44), (0, .44)], 28))
        tp.merge(SC.lathe([(0, .44), (r * .97, .44), (r * .97, .452), (0, .452)], 28))
        for i in range(10): a = i * math.tau / 10; st.merge(O.tube([(r * 1.0 * math.cos(a), r * math.sin(a), .03), (r * 1.0 * math.cos(a + .1), r * math.sin(a + .1), .4)], [.01, .008], 6))
        return [(st, M['bark']), (tp, M['pine'])]
    if kind == 'carved':
        if mat == 'lacquer_white': mat = 'wood_mid'
        g.merge(O.rounded_box(.5, .4, .03, .02, 3), T((0, 0, .56))); g.box(-.22, .22, -.17, .17, .48, .56)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * .2, sy * .15; g.merge(SC.tube([(x + sx * .03, y + sy * .03, 0), (x + sx * .01, y + sy * .01, .06), (x - sx * .01, y - sy * .01, .2), (x + sx * .015, y + sy * .015, .38), (x, y, .5)], [.015, .013, .016, .022, .025], 10))
        g.merge(SC.tube([(-.2, -.17, .47), (-.1, -.17, .44), (0, -.17, .46), (.1, -.17, .44), (.2, -.17, .47)], .01, 8))      # the carved apron's scroll
        return [(g, M['wood_espresso' if mat == 'wood_dark' else mat])]
    if kind == 'legs':
        g.merge(O.rounded_box(.46, .46, .025, .01, 2), T((0, 0, .53)))
        for sx in (-1, 1):
            for sy in (-1, 1): g.merge(SF.tapered_leg(.53, .035, .022, sx * .01, sy * .01), T((sx * .19, sy * .19, 0)))
        g.box(-.19, .19, -.19, .19, .17, .185)
        return [(g, M[mat])]
    if kind == 'drum': g.merge(K.lathe(P().to(.2, 0).to(.21, .02).to(.21, .53).to(.22, .535).to(.22, .555).to(0, .555), 32)); return [(g, M[mat])]
    g.merge(K.lathe(P().to(.24, 0).to(.24, .018).to(.235, .025).to(0, .025), 36), T((0, 0, .53))); g.merge(K.lathe(P().to(.03, 0).to(.022, .2).to(.03, .48).to(.06, .53).to(0, .53), 20))
    g.merge(K.lathe(P().to(.16, 0).to(.16, .015).to(.12, .035).to(0, .04), 32))
    return [(g, M[mat])]


@O.variable(3)
def coffee_table(M, kind='wood'):
    """A coffee table, 1.2 by 0.6 and 0.4 high at most, so they stack in threes: wooden with a shelf; glass on a chrome
    frame, rectangular or round (EFTA00000810), the glass 12 mm with a green edge; a live-edge slab with its bark on
    chunky block legs (EFTA00002057, 2054); an octagonal dark top with a gilt edge on gilt cabriole legs (EFTA00001039,
    919); a gold geometric frame under glass (EFTA00000148, 1028); or wicker."""
    import random
    import soft_d as SD
    g, t, e_ = K.Geo(), K.Geo(), K.Geo()
    if kind == 'glass':
        form = K.pick('rect', 'round', 'rect')
        if form == 'round':
            g.merge(K.lathe(P().to(.2, 0).to(.2, .015).to(.04, .03).to(.035, .36).to(.12, .375).to(.12, .388).to(0, .388), 28))
            t.merge(K.lathe(P(0, .388).to(.3, .388).up(.012).to(0, .4), 48)); e_.merge(K.lathe(P(.3, .388).to(.302, .388).up(.012).to(.3, .4), 48))
        else:
            for sx in (-1, 1):
                for sy in (-1, 1): g.merge(O.cyl(.014, .388, 16), T((sx * .53, sy * .27, 0)))
            for sy in (-1, 1): g.merge(O.tube([(-.53, sy * .27, .375), (.53, sy * .27, .375)], [.013, .013], 12)); g.merge(O.tube([(-.53, sy * .27, .08), (.53, sy * .27, .08)], [.011, .011], 12))
            for sx in (-1, 1): g.merge(O.tube([(sx * .53, -.27, .375), (sx * .53, .27, .375)], [.013, .013], 12))
            t.box(-.558, .558, -.298, .298, .388, .4)
            for x0, x1, y0, y1 in ((-.56, .56, -.3, -.298), (-.56, .56, .298, .3), (-.56, -.558, -.298, .298), (.558, .56, -.298, .298)): e_.box(x0, x1, y0, y1, .388, .4)
        return [(g, SD.mat('chrome')), (t, SD.mat('glass')), (e_, SD.mat('glass_edge'))]
    if kind == 'slab':                         # live edge: an irregular slab 9 cm thick, its bark on, on two chunky blocks
        r = random.Random(7); L, W_ = 1.18, .58; n = 40; ph = [r.uniform(0, 6) for _ in range(4)]
        ring = []
        for i in range(n):
            a = i / n * math.tau; c, s = math.cos(a), math.sin(a)
            rr = 1 + .05 * math.sin(3 * a + ph[0]) + .03 * math.sin(7 * a + ph[1]) + .015 * math.sin(13 * a + ph[2])
            sq = (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3)                               # squarish ends, wavy sides
            ring.append((c * sq * rr * L / 2 * .98, s * sq * rr * W_ / 2 * .96))
        mx = max(abs(x) for x, _ in ring); my = max(abs(y) for _, y in ring); ring = [(x * L / 2 / mx, y * W_ / 2 / my) for x, y in ring]
        z0, z1 = .31, .4
        g.add([(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring], [tuple(reversed(range(n))), tuple(range(n, 2 * n))])
        cx, cy = 0, 0
        e_.add([(x * 1.006, y * 1.012, z0 + .004) for x, y in ring] + [(x * 1.006, y * 1.012, z1 - .006) for x, y in ring], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        e_.add([(x, y, z0) for x, y in ring] + [(x * 1.006, y * 1.012, z0 + .004) for x, y in ring], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        e_.add([(x * 1.006, y * 1.012, z1 - .006) for x, y in ring] + [(x, y, z1) for x, y in ring], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        for sx in (-1, 1): t.merge(SF.cushion(.16, .42, .31, r=.01, n_in=2, n_arc=1), T((sx * .38, 0, 0)))
        return [(K.fix_winding(g), SD.mat('slab')), (K.fix_winding(e_), SD.mat('bark')), (t, SD.mat('slab'))]
    if kind == 'octagon':                      # dark top, a gilt edge band, gilt cabriole legs with paw feet
        cw, cd, ch_ = .55, .29, .13; oc = [(cw, -cd + ch_), (cw, cd - ch_), (cw - ch_, cd), (-cw + ch_, cd), (-cw, cd - ch_), (-cw, -cd + ch_), (-cw + ch_, -cd), (cw - ch_, -cd)]
        g.add([(x, y, .37) for x, y in oc] + [(x, y, .4) for x, y in oc], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(reversed(range(8))), tuple(range(8, 16))])
        e_.merge(K.fix_winding(K.Geo().add([(x * 1.012, y * 1.022, .365) for x, y in oc] + [(x * 1.012, y * 1.022, .385) for x, y in oc], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])))
        e_.add([(x * .96, y * .94, .33) for x, y in oc] + [(x * .97, y * .95, .37) for x, y in oc], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = sx * .4, sy * .19; pts = [(x0, y0, .35), (x0 + sx * .03, y0 + sy * .02, .26), (x0 + sx * .0, y0, .14), (x0 - sx * .03, y0 - sy * .015, .06), (x0 - sx * .0, y0, .02)]
                e_.merge(SD.rod(pts, .022, up=(-sy, sx, 0), n=10)); e_.merge(K.lathe(P().to(.03, 0).to(.032, .015).to(.02, .03).to(0, .03), 12), T((x0, y0, 0)))
        return [(g, M['wood_dark']), (e_, SD.mat('gilt'))]
    if kind == 'gold':                         # a gold geometric frame: crossed diagonals between two rectangles, glass on top
        W, D, H = 1.1, .58, .388
        for z in (.015, H - .015):
            for sy in (-1, 1): g.box(-W / 2, W / 2, sy * D / 2 - .012, sy * D / 2 + .012, z - .012, z + .012)
            for sx in (-1, 1): g.box(sx * W / 2 - .012, sx * W / 2 + .012, -D / 2, D / 2, z - .012, z + .012)
        for sx in (-1, 1):
            for sy in (-1, 1): g.merge(SD.rod([(sx * W / 2, sy * D / 2, .015), (-sx * W / 6, sy * D / 2, H - .015)], .009, up=(0, 1, 0), n=8)); g.box(sx * W / 2 - .012, sx * W / 2 + .012, sy * D / 2 - .012, sy * D / 2 + .012, 0, H)
        t.box(-.57, .57, -.3, .3, H, .4)
        for x0, x1, y0, y1 in ((-.572, .572, -.302, -.3), (-.572, .572, .3, .302), (-.572, -.57, -.3, .3), (.57, .572, -.3, .3)): e_.box(x0, x1, y0, y1, H, .4)
        return [(g, SD.mat('gold')), (t, SD.mat('glass')), (e_, SD.mat('glass_edge'))]
    leg = K.pick('taper', 'block', 'turned'); g.merge(O.rounded_box(1.2, .6, .045, .015, 2), T((0, 0, .355))); g.box(-.56, .56, -.26, .26, .31, .355)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if leg == 'taper': g.merge(SF.tapered_leg(.31, .05, .035), T((sx * .54, sy * .24, 0)))
            elif leg == 'turned': g.merge(SF.turned_leg(.31, .03, 1), T((sx * .54, sy * .24, 0)))
            else: g.box(sx * .54 - .03, sx * .54 + .03, sy * .24 - .03, sy * .24 + .03, 0, .31)
    g.merge(O.rounded_box(1.06, .46, .02, .01, 2), T((0, 0, .11)))
    return [(g, SD.mat('rattan') if kind == 'wicker' else M['wood_dark'] if kind == 'dark' else M['wood_mid'])]


@O.variable(3)
def ottoman(M, mat='sofa_dark'):
    """An ottoman, 0.41 high so they stack: a crowned, piped square cushion on short legs (the leather ones buttoned),
    in dark leather, blue, cream or wicker; a long deep-red chesterfield ottoman, diamond-buttoned on bun feet
    (EFTA00000186, 662, 1067; 'red_tufted'); a long one in blue striped fabric with a deep blue bullion fringe
    (EFTA00001118, 249; 'blue_stripe'); or a small dark carved footstool with a green damask pad (EFTA00000599, 1106;
    'footstool'). The long ones are 1.1 by 0.56."""
    import random
    import soft_d as SD
    g, l, p = K.Geo(), K.Geo(), K.Geo()
    if mat == 'red_tufted':
        W, D = K.pick(1.1, 1.06, 1.1), .56
        g.merge(SF.cushion(W, D, .3, r=.05, crown=.05, tufts=(7, 3), tuft=.03, belly=.006, n_in=6), T((0, 0, .11)))
        p.merge(SF.piped(W, D, .3, .05, (.15, .39), .006))
        for sx in (-1, 1):
            for sy in (-1, 1): l.merge(SF.turned_leg(.11, .032, 2), T((sx * (W / 2 - .07), sy * (D / 2 - .07), 0)))
        lm = SD.mat('leather_red'); return [(g, lm), (p, lm), (l, M['wood_dark'])]
    if mat == 'blue_stripe':
        W, D = 1.1, .56; fr = K.Geo(); r = random.Random(3)
        g.merge(SF.cushion(W, D, .3, r=.03, crown=.03, n_in=4), T((0, 0, .1)))
        pts = SF.rrect(W + .012, D + .012, .03, 0, 3); per = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        for a, b in per:
            L_ = math.dist(a[:2], b[:2]); n = max(1, int(L_ / .014))
            for k in range(n):
                u = (k + .5) / n; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                fr.box(x - .0045, x + .0045, y - .0045, y + .0045, .0 + r.uniform(0, .006), .2)
        fr.merge(SF.ring(SF.rrect(W + .016, D + .016, .03, .2, 3), .012, 6))
        for sx in (-1, 1):
            for sy in (-1, 1): l.merge(SF.turned_leg(.1, .025, 2), T((sx * (W / 2 - .06), sy * (D / 2 - .06), 0)))
        return [(g, SD.mat('stripe_blue')), (fr, K.material('d_fringe_blue', (.05, .1, .32), .85)), (l, M['wood_dark'])]
    if mat == 'footstool':                     # a small carved footstool: dark frame, cabriole legs, green damask pad
        W, D = .44, .34; fz = K.Geo()
        g.merge(SF.cushion(W - .02, D - .02, .09, r=.03, crown=.08, n_in=3), T((0, 0, .21)))
        fz.merge(SF.cushion(W, D, .05, r=.012, n_in=2, n_arc=2), T((0, 0, .17)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = sx * (W / 2 - .04), sy * (D / 2 - .04)
                leg = [(x0 + sx * dx, y0 + sy * dx * .7, z) for dx, z in SD.smooth([(0, .17), (.014, .12), (-.004, .055), (.01, .012)], 3).pts]
                fz.merge(SD.rod(leg, .016, up=(-sy, sx, 0), n=8))
                fz.merge(K.lathe(P().to(.022, 0).to(.02, .014).to(0, .016), 12), T((x0 + sx * .01, y0 + sy * .006, 0)))
        return [(g, SD.mat('damask_green')), (fz, M['wood_dark'])]
    s = K.pick(.52, .6, .48); leather = mat == 'sofa_dark'
    g.merge(SF.cushion(s, s, .32, r=.05, crown=.04, tufts=(3, 3) if leather or K.chance(.3) else (0, 0), tuft=.012, belly=.008, n_in=4), T((0, 0, .08)))
    p.merge(SF.piped(s, s, .32, .05, (.13, .35), .006))
    for sx in (-1, 1):
        for sy in (-1, 1): l.merge(SF.turned_leg(.09, .025, K.pick(0, 2, 1)), T((sx * (s / 2 - .06), sy * (s / 2 - .06), 0)))
    m = SD.mat('rattan') if mat == 'wicker' else M[mat]
    return [(g, m), (l, M['wood_dark']), (p, m)]


@O.variable(3)
def vase(M, kind='dark'):
    """A vase, each kind its own smooth turned form as the files name them: dark (a tall slim bottle vase, a baluster, an
    ovoid; EFTA00001082); blue-and-white porcelain (a ginger jar with its lid, a baluster, a gourd; EFTA00000122); red (a
    small round vase with a white rim, a dark red glass vase, an orange gourd; EFTA00000183, 1107, 1646); glass (a clear
    cylinder and a flared one; EFTA00000068); urn (a silver urn with handles, a golden egg, a white urn; EFTA00001054,
    688). Their mouths are open and dark inside."""
    import soft_d as SD
    g, x = K.Geo(), K.Geo(); a, b = K.vary(1.0, .06), K.vary(1.0, .06)
    def turn(outer, depth=.1, wall=.006): g.merge(K.lathe(SD.vessel([(r * a, z * b) for r, z in outer], wall, depth, n=3), 36))
    if kind == 'dark':
        form = K.pick('bottle', 'baluster', 'ovoid')
        if form == 'bottle': turn([(.06, 0), (.075, .03), (.09, .12), (.085, .22), (.05, .3), (.022, .36), (.02, .42), (.028, .45)], .08, .005)
        elif form == 'baluster': turn([(.07, 0), (.075, .02), (.12, .12), (.13, .2), (.1, .3), (.055, .36), (.05, .4), (.075, .44)])
        else: turn([(.07, 0), (.1, .04), (.14, .15), (.135, .26), (.09, .35), (.06, .38), (.065, .4)])
        return [(g, M['vase_dark'])]
    if kind == 'blue':                         # blue-and-white porcelain
        form = K.pick('ginger', 'baluster', 'gourd')
        if form == 'ginger':
            turn([(.085, 0), (.1, .02), (.14, .1), (.145, .18), (.12, .26), (.07, .3), (.068, .32)], .06)
            x.merge(K.lathe(SD.smooth([(0, .315), (.085, .315), (.09, .33), (.075, .36), (.03, .385), (.022, .395), (.028, .41), (0, .415)], 4), 40))
            return [(g, SD.mat('porcelain')), (x, SD.mat('porcelain'))]
        if form == 'baluster': turn([(.08, 0), (.09, .03), (.15, .14), (.155, .21), (.1, .32), (.055, .38), (.06, .42), (.085, .45)])
        else: turn([(.06, 0), (.08, .02), (.125, .09), (.1, .18), (.065, .22), (.085, .27), (.07, .33), (.03, .37), (.03, .41), (.04, .43)], .06, .005)
        return [(g, SD.mat('porcelain'))]
    if kind == 'red':
        form = K.pick('round', 'glass', 'gourd')
        if form == 'round':
            turn([(.05, 0), (.08, .03), (.1, .09), (.085, .15), (.045, .19), (.04, .21)], .05)
            x.merge(K.lathe(P(.036, .205).to(.046, .207).to(.048, .218).to(.042, .222).to(.034, .216).to(.036, .205), 32))
            return [(g, M['vase_red']), (x, M['ceramic'])]
        if form == 'glass': turn([(.06, 0), (.08, .05), (.11, .16), (.1, .26), (.06, .33), (.07, .37)], .12, .004); return [(g, K.material('d_glass_red', (.35, .02, .03), .04, alpha=.75, spec=.9))]
        turn([(.05, 0), (.09, .04), (.12, .1), (.1, .17), (.06, .2), (.075, .25), (.06, .3), (.025, .33), (.02, .37)], .05, .005)
        return [(g, SD.mat('plastic_orange') if False else K.material('d_glaze_orange', (.85, .38, .06), .2))]
    if kind == 'glass':
        form = K.pick('cylinder', 'flared')
        if form == 'cylinder': turn([(.055, 0), (.06, .01), (.06, .3), (.062, .32)], .3, .004)
        else: turn([(.045, 0), (.05, .02), (.045, .12), (.06, .24), (.09, .32)], .3, .004)
        return [(g, SD.mat('glass_edge') if False else K.material('d_glass_vase', (.8, .93, .9), .03, alpha=.2, spec=.9))]
    form = K.pick('urn', 'egg', 'white')                                   # urn
    if form == 'egg':
        turn([(.05, 0), (.06, .02), (.11, .1), (.13, .2), (.12, .3), (.08, .38), (.04, .41)], .04, .005); x.merge(K.lathe(P().to(.06, 0).to(.06, .02).to(.05, .03).to(0, .03), 32))
        g2 = K.Geo().merge(g, T((0, 0, .03))); return [(g2, SD.mat('gold')), (x, SD.mat('gold'))]
    turn([(.07, 0), (.06, .04), (.07, .07), (.15, .2), (.16, .3), (.12, .38), (.08, .42), (.085, .45), (.11, .48)], .08)
    ear = SD.smooth([(.14, .33), (.185, .35), (.205, .4), (.19, .445), (.15, .46), (.09, .455)], 4).pts
    for sx in (-1, 1): x.merge(O.tube([(sx * r * a, 0, z * b) for r, z in ear], [.009] * len(ear), 10) if False else SD.rod([(sx * r * a, 0, z * b) for r, z in ear], .009, up=(0, 1, 0), n=8))
    m = SD.mat('silver') if form == 'urn' else M['ceramic']
    return [(g, m), (x, m)]


def candle(M, kind='candelabra'):
    """Candles, none lit: a white candle in a clear glass tumbler, the wax filled to two thirds and a black wick
    (EFTA00001407); a white pillar candle (EFTA00000915, 1173); a brass three-arm candelabra; a gilded two-arm wall
    sconce with its candles (EFTA00000129, 1229, 1431; its back plate on y = 0.06); or a black lantern."""
    import soft_d as SD
    g, w, k = K.Geo(), K.Geo(), K.Geo()
    def wick(x, y, z): k.merge(O.tube([(x, y, z), (x + .001, y, z + .008), (x + .003, y, z + .013)], [.0012] * 3, 4))
    if kind == 'jar':
        g.merge(K.lathe(P().to(.044, 0).to(.045, .004).up(.106).to(.041, .11).to(.04, .012).to(0, .012), 32))
        w.merge(K.lathe(P().to(.0395, .012).up(.06).to(.012, .072).to(.01, .068).to(0, .068), 32)); wick(0, 0, .068)
        return [(g, SD.mat('glass')), (w, M['cloth_white'] if False else SD.mat('enamel_white')), (k, M['ink'])]
    if kind == 'pillar':
        w.merge(K.lathe(P().to(.035, 0).up(.145).to(.032, .15).to(.012, .147).to(0, .145), 32)); wick(0, 0, .145)
        g.merge(K.lathe(P().to(.06, 0).to(.06, .008).to(.045, .012).to(0, .012), 32)); w2 = K.Geo().merge(w, T((0, 0, .012))); k2 = K.Geo().merge(k, T((0, 0, .012)))
        return [(g, M['brass']), (w2, SD.mat('enamel_white')), (k2, M['ink'])]
    if kind == 'sconce':                       # gilded, two arms curling out from a back plate, a candle in each cup
        g.merge(SD.extrude_xz([(-.04, .05), (.04, .05), (.05, .2), (0, .27), (-.05, .2)], .06, .075))
        for sx in (-1, 1):
            arm = [(sx * .0, .055, .14), (sx * .06, .02, .12), (sx * .12, -.02, .1), (sx * .15, -.04, .13), (sx * .15, -.04, .17)]
            g.merge(O.tube(SD.curve3(arm, 4), [.007] * (4 * 4 + 1), 8))
            g.merge(K.lathe(P().to(.008, 0).to(.035, .015).to(.03, .025).to(.014, .025).to(.014, .03).to(0, .03), 16), T((sx * .15, -.04, .17)))
            w.merge(O.cyl(.011, .13, 12), T((sx * .15, -.04, .2))); wick(sx * .15, -.04, .33)
        g.merge(K.lathe(P().to(.012, 0).to(.02, .02).to(.01, .05).to(0, .055), 12), T((0, .06, .02)) @ RX(math.pi))
        return [(g, SD.mat('gilt')), (w, SD.mat('enamel_white')), (k, M['ink'])]
    if kind == 'lantern':
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * .07 - .006, sx * .07 + .006, sy * .07 - .006, sy * .07 + .006, 0, .24)
        g.box(-.08, .08, -.08, .08, 0, .012); g.merge(K.lathe(P(.0, .24).to(.1, .24).to(.02, .31).to(0, .31), 4), RZ(math.pi / 4)); g.merge(O.tube([(0, 0, .31), (0, 0, .36)], [.004, .004], 3)); w.merge(O.cyl(.025, .1, 8), T((0, 0, .012)))
        for a, b_ in (((-.064, -.07), (.064, -.07)), ((-.064, .07), (.064, .07))): k.box(-.064, .064, a[1] - .002, a[1] + .002, .015, .235)
        return [(g, M['lacquer_black']), (w, M['cloth_white']), (K.Geo().box(-.064, .064, -.066, .066, .015, .235), SD.mat('glass'))]
    g.merge(K.lathe(P().to(.07, 0).to(.06, .02).to(.015, .05).to(.012, .26).to(.02, .28).to(0, .28), 28))
    for x in (-.11, 0, .11):
        if x: g.merge(O.tube([(0, 0, .2), (x * .6, 0, .17), (x, 0, .24)], [.006] * 3, 8))
        z = .28 if not x else .24; g.merge(K.lathe(P().to(.02, 0).to(.022, .015).to(.012, .018).to(0, .018), 16), T((x, 0, z))); w.merge(O.cyl(.011, .16, 12), T((x, 0, z + .015))); wick(x, 0, z + .175)
    return [(g, M['brass']), (w, SD.mat('enamel_white')), (k, M['ink'])]


@O.variable(3)
def mantel(M, mat='marble_white'):
    """A chimneypiece off its wall, back on y = 0, no deeper than 0.24 m so they lean in layers. White marble is veined
    and polished (EFTA00000676): a Federal surround; an ornate Louis XV piece, its opening a serpentine arch, a carved
    cartouche at its centre and gilt mounts (EFTA00000932, 822, 1494, 913, 1015); or a surround with a carved frieze,
    corbels and gilt mouldings. Dark wood and stone ones are Federal. Every one has its firebox: sooty black brick
    returns behind the opening and an iron grate."""
    import soft_d as SD
    g, s, gl, fb, gr = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    form = K.pick('federal', 'louis', 'frieze') if mat == 'marble_white' else K.pick('federal', 'federal', 'federal')
    stone = SD.mat('marble') if mat == 'marble_white' else M[mat]
    W = K.pick(1.5, 1.4, 1.65) if form == 'federal' else 1.5; jw = K.pick(.26, .2, .3) if form == 'federal' else .24
    def firebox(x0, x1, z1, depth=.12):        # the firebox behind the opening: back and returns in sooty brick, a grate
        fb.box(x0, x1, -.012, 0, 0, z1); fb.box(x0, x0 + .012, -depth, 0, 0, z1); fb.box(x1 - .012, x1, -depth, 0, 0, z1); fb.box(x0, x1, -depth, 0, z1 - .012, z1)
        fb.box(x0, x1, -depth - .01, 0, 0, .006)
        cx = (x0 + x1) / 2; gw = min(.5, (x1 - x0) * .7)
        for i in range(7): x = cx - gw / 2 + i * gw / 6; gr.box(x - .006, x + .006, -.1, -.03, .1, .2)
        gr.box(cx - gw / 2, cx + gw / 2, -.105, -.095, .1, .115); gr.box(cx - gw / 2, cx + gw / 2, -.035, -.025, .1, .115)
        for sx in (-1, 1): gr.box(cx + sx * gw / 2 - .015, cx + sx * gw / 2 + .015, -.12, -.02, 0, .1)
    if form == 'louis':                        # serpentine arch, scrolled jambs, a shelf with a shaped front, cartouche and gilt
        H, D = 1.12, .2; ow, ot = W - 2 * jw, .78
        arch = [(-ow / 2, 0)] + [(-ow / 2 + ow * i / 16, ot - .1 + .1 * math.sin(math.pi * i / 16) + .03 * math.sin(3 * math.pi * i / 16)) for i in range(17)] + [(ow / 2, 0), (W / 2, 0), (W / 2, H - .06), (-W / 2, H - .06), (-W / 2, 0)]
        g.merge(SD.extrude_xz([(-W / 2, 0), (-ow / 2, 0)] + [(-ow / 2 + ow * i / 16, ot - .1 + .1 * math.sin(math.pi * i / 16) + .03 * math.sin(3 * math.pi * i / 16)) for i in range(17)] + [(ow / 2, 0), (W / 2, 0), (W / 2, H - .06), (-W / 2, H - .06)], -D + .03, 0))
        for sx in (-1, 1):                     # scrolled jamb faces standing proud
            prof = [(sx * (W / 2 - .02), 0), (sx * (W / 2 - jw + .02), 0)] + [(sx * (W / 2 - jw + .02 + .05 * math.sin(math.pi * t)), .05 + t * (ot - .18)) for t in [i / 8 for i in range(9)]] + [(sx * (W / 2 - .02), ot - .1)]
            g.merge(SD.extrude_xz(prof if sx < 0 else list(reversed(prof)), -D, -D + .03))
            gl.merge(K.lathe(P().to(.035, 0).to(.03, .015).to(0, .02), 16), T((sx * (W / 2 - jw / 2), -D, ot - .02)) @ RX(math.pi / 2))
            gl.merge(SD.rod([(sx * (W / 2 - jw / 2), -D - .006, ot - .08), (sx * (W / 2 - jw / 2 + .02), -D - .006, ot - .3), (sx * (W / 2 - jw / 2 - .01), -D - .006, ot - .5)], .009, up=(0, 1, 0), n=6))
        shelf = [(-W / 2 - .05, 0), (-W / 2 - .05, -D - .02)] + [(-W / 2 - .05 + (W + .1) * i / 20, -D - .02 - .025 * math.sin(math.pi * i / 20 * 3) ** 2) for i in range(1, 20)] + [(W / 2 + .05, -D - .02), (W / 2 + .05, 0)]
        g.merge(SD.extrude_xy(shelf, H - .06, H - .02))
        gl.merge(SF.cushion(.16, .02, .12, r=.008, n_in=2, n_arc=2), T((0, -D + .02, ot + .02)) @ RX(math.pi / 2) @ T((0, 0, -.06)) if False else T((0, -D - .0, ot + .02)))
        gl.merge(K.Geo().merge(K.lathe(P().to(.07, 0).to(.06, .012).to(0, .018), 20), T((0, -D, ot + .08)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1.4, 1, 1))))
        gl.merge(SF.ring([(x, -D - .002, z) for x, z in arch[1:18]][::-1] + [(x, -D - .002, z - .025) for x, z in arch[1:18]], .006, 5) if False else K.Geo())
        for i in range(17): x, z = arch[1 + i]; gl.box(x - ow / 34, x + ow / 34, -D - .006, -D + .002, z - .006, z + .006) if i % 2 == 0 else None
        firebox(-ow / 2, ow / 2, ot - .1, .12)
        return [(g, stone), (gl, SD.mat('gilt')), (fb, SD.mat('firebrick')), (gr, SD.mat('black_iron'))]
    for sx in (-1, 1):
        x = sx * (W / 2 - jw / 2); g.box(x - jw / 2, x + jw / 2, -.14, 0, .1, .9); g.box(x - jw / 2 - .02, x + jw / 2 + .02, -.16, 0, 0, .1)
        if K.chance(.6) or form == 'frieze': g.box(x - jw / 2 + .04, x + jw / 2 - .04, -.15, -.14, .2, .86)
    g.box(-W / 2, W / 2, -.14, 0, .9, 1.1)
    g.box(-W / 2 - .06, W / 2 + .06, -.22, 0, 1.13, 1.16)
    g.box(-W / 2 - .03, W / 2 + .03, -.19, 0, 1.1, 1.13); g.box(-W / 2 - .01, W / 2 + .01, -.165, 0, 1.08, 1.1)
    if form == 'frieze':                       # a carved frieze panel with gilt beads, corbels under the shelf
        g.box(-W / 2 + jw, W / 2 - jw, -.155, -.14, .93, 1.07)
        for x in [(-W / 2 + jw + .06) + i * .08 for i in range(int((W - 2 * jw - .12) / .08) + 1)]: gl.merge(K.lathe(P().to(.014, 0).to(.01, .008).to(0, .01), 12), T((x, -.155, 1.0)) @ RX(math.pi / 2))
        for z in (.935, 1.065): gl.box(-W / 2 + jw, W / 2 - jw, -.162, -.155, z - .004, z + .004)
        for sx in (-1, 1):
            x = sx * (W / 2 - jw / 2); g.merge(SD.extrude_xz([(x - .05, .92), (x + .05, .92), (x + .05, 1.1), (x - .05, 1.1)], -.2, -.14))
            gl.box(x - .03, x + .03, -.205, -.2, .95, 1.07); gl.box(x - jw / 2 + .04, x + jw / 2 - .04, -.155, -.15, .2, .21); gl.box(x - jw / 2 + .04, x + jw / 2 - .04, -.155, -.15, .85, .86)
    else: g.box(-W / 2 + jw, W / 2 - jw, -.15, -.14, .94, 1.06)
    firebox(-W / 2 + jw, W / 2 - jw, .9, .12)
    return [(g, stone), (gl, SD.mat('gilt')), (fb, SD.mat('firebrick')), (gr, SD.mat('black_iron'))]


@O.variable(3)
def speaker(M, kind='cabinet'):
    """A speaker: a black cabinet, its grille off, showing a woofer and a tweeter turned as cones are (a concave cone in
    its rubber surround, a domed dust cap), a port, some on a wall bracket; a subwoofer cube with a single spun-copper
    cone (EFTA00001569, 1554; 'orange'); a tall slim floor-standing tower with three drivers on a plinth (EFTA00000587,
    1576; 'tower'); or a soundbar, a rounded bar with its black fabric grille ('bar')."""
    import soft_d as SD
    g, c, d, cap, x = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'bar':
        g.merge(SF.cushion(.9, .09, .07, r=.03, n_in=4, n_arc=3)); c.merge(SF.cushion(.86, .01, .05, r=.008, n_in=3, n_arc=2), T((0, -.044, .01)))
        return [(g, M['lacquer_black']), (c, M['felt_dark'])]
    def driver(r, x0, z, y):
        c.merge(K.lathe(P().to(r * .3, -r * .32).to(r * .55, -r * .22).to(r * .82, -r * .07).to(r * .86, 0).to(r * .86, .0001), 32), T((x0, y, z)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1, -1, 1)))
        d.merge(K.lathe(P(r * .84, 0).to(r * .92, -r * .06).to(r, 0).to(r * 1.06, .002).to(r * 1.06, .0001), 32), T((x0, y, z)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1, -1, 1)))
        cap.merge(K.lathe(P().to(r * .3, 0).to(r * .22, -r * .1).to(0, -r * .14), 24), T((x0, y - r * .3, z)) @ RX(math.pi / 2) @ Matrix.Diagonal((1, 1, -1, 1)) if False else T((x0, y + r * .3, z)) @ RX(math.pi / 2))
    if kind == 'orange':                       # the subwoofer: a cube, one copper cone
        s = .4; g.merge(O.rounded_box(s, s, s, .015, 2)); driver(s * .4, 0, s * .5, -s / 2 - .001)
        for sx in (-1, 1):
            for sy in (-1, 1): x.merge(O.cyl(.02, .015, 12), T((sx * (s / 2 - .04), sy * (s / 2 - .04), -.015)))
        return [(K.Geo().merge(g, T((0, 0, .015))), M['lacquer_black']), (K.Geo().merge(c, T((0, 0, .015))), SD.mat('copper')), (K.Geo().merge(d, T((0, 0, .015))), M['phone_dark']), (K.Geo().merge(cap, T((0, 0, .015))), SD.mat('copper')), (x, M['phone_dark'])]
    if kind == 'tower':
        w, dd, h = .2, .25, 1.1; g.merge(O.rounded_box(w, dd, h - .03, .01, 2), T((0, 0, .03))); x.merge(O.rounded_box(w + .06, dd + .06, .03, .01, 2))
        for z, r in ((h - .12, .028), (h - .3, .075), (h - .5, .075)): driver(r, 0, z, -dd / 2 - .001)
        d.merge(SF.ring([(.02 * math.cos(a * math.tau / 20), -dd / 2 - .001, .2 + .02 * math.sin(a * math.tau / 20)) for a in range(20)], .004, 6))
        return [(g, M['lacquer_black']), (c, M['felt_dark']), (d, M['phone_dark']), (cap, M['phone_dark']), (x, M['phone_dark'])]
    w, h = K.vary(.3, .08), K.vary(.5, .1); g.merge(O.rounded_box(w, .28, h, .012, 2)); bracket = K.pick(False, False, True)
    driver(w * .34, 0, h * .36, -.1405); driver(w * .13, 0, h * .78, -.1405)
    if K.chance(.6) or K.VAR is None: d.merge(SF.ring([(.025 * math.cos(a * math.tau / 24), -.141, h * .1 + .025 * math.sin(a * math.tau / 24)) for a in range(24)], .005, 6))
    if bracket: x.merge(K.Geo().box(-.04, .04, .14, .16, h * .3, h * .7)); x.merge(K.Geo().box(-.015, .015, .16, .24, h * .45, h * .55)); x.merge(K.Geo().box(-.06, .06, .24, .25, h * .35, h * .65))
    return [(g, M['lacquer_black']), (c, M['felt_dark']), (d, M['phone_dark']), (cap, M['phone_dark']), (x, M['phone_dark'])]


@O.variable(2)
def guitar(M):
    """A guitar as the photographs have it: hung on a wall. Back on y = 0, the body's centre at z = 0. Most are the
    decorative collage guitar the descriptions name (EFTA00000895, 807, 888, 893): a 30 mm panel cut to a guitar's
    silhouette, its face pasted with printed scraps, a painted neck and headstock, on a cleat. One version is a plain
    acoustic (EFTA00001455): its sound hole and rosette, bridge and saddle, six strings, frets, tuners."""
    import soft_c as SC
    SC.mats(M)
    if 'collage' not in M: M['collage'] = SC.pmat('collage_print', 'collage', .45, .6, None, 0)
    if K.pick('collage', 'acoustic') == 'collage':
        def half(z):                                    # the silhouette's half-width: two bouts and a waist between them, rounded
            lo = math.sqrt(max(0.0, .19 ** 2 - (z + .08) ** 2)); up = math.sqrt(max(0.0, .145 ** 2 - (z - .13) ** 2))
            return (lo + up + math.sqrt((lo - up) ** 2 + .0004)) / 2 - .01
        zs = [-.27 + .545 * (1 - math.cos(math.pi * i / 40)) / 2 for i in range(41)]
        out = [(half(z), z) for z in zs]; poly = [(x, z) for x, z in out] + [(-x, z) for x, z in reversed(out[1:-1])]
        face, side, nk, ck = K.Geo(), K.Geo(), K.Geo(), K.Geo(); t = .03; n_ = len(poly)
        face.add([(x, -t, z) for x, z in poly], [tuple(range(n_))]); side.add([(x, 0, z) for x, z in poly], [tuple(reversed(range(n_)))])
        side.add([(x, -t, z) for x, z in poly] + [(x, 0, z) for x, z in poly], [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)])
        nk.box(-.026, .026, -t, -.005, .26, .74); nk.merge(O.rounded_box(.085, .025, .18, .02, 3), T((0, -.017, .73)))
        for i in range(6): ck.merge(O.cyl(.006, .006, 10), T((.025 * (1 if i < 3 else -1), -.031, .77 + (i % 3) * .045)) @ RX(math.pi / 2))
        ck.box(-.15, .15, -.004, 0, -.03, .03)          # the cleat it hangs on
        for i in range(6): x0 = -.018 + i * .0072; ck.box(x0 - .0006, x0 + .0006, -t - .003, -t - .001, -.14, .72)     # painted strings
        return [(face, M['collage']), (side, M['wood_mid']), (nk, M['plastic_red']), (ck, M['phone_dark'])]
    b, n, s, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(); wd = K.vary(1.0, .05)
    b.merge(O.loft([((0, 0, z), max(.02, w) * wd, .047) for z, w in [(-.27 + .515 * i / 24, None) for i in range(25)] for w in [max(math.sqrt(max(0.0, .19 ** 2 - (z + .08) ** 2)), math.sqrt(max(0.0, .145 ** 2 - (z - .13) ** 2)))]], 32), T((0, -.05, 0)))
    k.merge(SF.ring([(.045 * math.cos(a * math.tau / 28), -.1, .07 + .045 * math.sin(a * math.tau / 28)) for a in range(28)], .006, 5)); k.merge(O.cyl(.04, .002, 24), T((0, -.096, .07)) @ RX(math.pi / 2))
    k.box(-.055, .055, -.106, -.098, -.14, -.115); k.box(-.04, .04, -.109, -.106, -.13, -.125)
    n.box(-.024, .024, -.075, -.05, .24, .72); n.merge(O.rounded_box(.075, .02, .17, .01, 2), T((0, -.065, .72)) @ RX(math.radians(-12)))
    for i in range(16): z = .27 + i * .028; n.box(-.025, .025, -.0765, -.0745, z, z + .002)
    for i in range(6):
        x0 = -.018 + i * .0072; s.merge(O.tube([(x0 * 1.6, -.11, -.125), (x0, -.08, .72)], [.0007, .0007], 3))
        k.merge(O.cyl(.006, .02, 10), T((.045 * (1 if i < 3 else -1), -.06, .77 + (i % 3) * .04)) @ RY(math.pi / 2))
    return [(b, M['wood_mid']), (n, M['wood_dark']), (s, M['chrome']), (k, M['phone_dark'])]


def gong(M):
    """A gong hung by a rope in a wooden stand."""
    f, d, r = K.Geo(), K.Geo(), K.Geo()
    for sx in (-1, 1): f.box(sx * .5 - .03, sx * .5 + .03, -.03, .03, 0, 1.2); f.box(sx * .5 - .04, sx * .5 + .04, -.22, .22, 0, .05)
    f.box(-.56, .56, -.035, .035, 1.2, 1.26); d.merge(K.lathe(P().to(.36, 0).to(.38, .03).to(.36, .035).to(0, .012), 24), T((0, -.017, .66)) @ RX(-math.pi / 2))
    for sx in (-1, 1): r.merge(O.tube([(sx * .16, 0, 1.2), (sx * .13, 0, .99)], [.006, .006], 4))
    return [(f, M['wood_dark']), (d, M['bronze_gong']), (r, M['rope_grey'])]


@O.variable(3)
def chess_table(M):
    """A small chess table as the descriptions give it (EFTA00000056, 919, 927, 918, 825, 824; photograph 053): an
    octagonal top of black lacquer with a gilt edge band, at coffee-table height, on a gilt pedestal or on four splayed
    gilt legs, one round; a board inlaid, white and black pieces set up for a game (one set gold)."""
    import soft_c as SC
    SC.mats(M)
    g, gl, b, w, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(); base = K.pick('pedestal', 'legs', 'round'); H = .5; R = .32
    n = 8 if base != 'round' else 40; a0 = math.pi / 8 if n == 8 else 0
    top = [(R * math.cos(a0 + i * math.tau / n), R * math.sin(a0 + i * math.tau / n)) for i in range(n)]
    g.add([(x, y, H - .03) for x, y in top] + [(x, y, H) for x, y in top], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(reversed(range(n)))])
    gl.merge(SC.tube([(x * 1.012, y * 1.012, H - .015) for x, y in top], .009, 8, closed=True, caps=False))          # the gilt edge band
    if base == 'legs':
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2; c, s_ = math.cos(a), math.sin(a)
            gl.merge(SC.tube([(c * .2, s_ * .2, H - .03), (c * .22, s_ * .22, H * .6), (c * .27, s_ * .27, .08), (c * .3, s_ * .3, 0)], [.018, .015, .012, .014], 10))
        gl.merge(SC.tube([(.2 * math.cos(math.pi / 4 + i * math.pi / 2), .2 * math.sin(math.pi / 4 + i * math.pi / 2), H - .05) for i in range(4)], .01, 8, closed=True, caps=False))
    else:
        gl.merge(SC.lathe([(0, 0), (.2, 0), (.2, .02), (.12, .05), (.05, .08), (.035, .14), (.05, .22), (.03, .3), (.03, H - .08), (.06, H - .04), (.1, H - .03), (0, H - .03)], 28))
    b.box(-.2, .2, -.2, .2, H, H + .004)
    gold = K.VAR is not None and K.VIDX == 2
    for i in range(8):
        for r, col in ((0, w), (1, w), (6, k), (7, k)):
            h = .028 if r in (1, 6) else .045; col.merge(SC.lathe([(0, 0), (.013, 0), (.013, .006), (.007, .012), (.006, h * .7), (.01, h * .8), (.0, h)], 12), T((-.175 + i * .05, -.175 + r * .05, H + .004)))
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 0: w.box(-.2 + i * .05, -.15 + i * .05, -.2 + j * .05, -.15 + j * .05, H + .004, H + .0045)
    return [(g, M['lacquer_black']), (gl, M['gilt_frame']), (b, M['phone_dark']), (w, M['ceramic']), (k, M['brass' if gold else 'piano_black'])]


# ------------------------------------------------------------------ sundries
@O.variable(3)
def storage_bin(M, kind='black'):
    """A plastic storage bin with its lid: black with a ribbed yellow snap lid (EFTA00002614), clear with a white
    latching lid and what is stored showing through it (EFTA00001298, 1799, 2267, 578: folded linens, shoe boxes), or
    white. Ribbed sides, a lip, hand holds moulded into the short ends, the lid's raised ribs."""
    import soft_c as SC
    SC.mats(M)
    g, l, x_, c_ = K.Geo(), K.Geo(), K.Geo(), K.Geo(); W, D, H = .66, .45, .32
    stuff = K.pick('linen', 'boxes', 'linen')
    rings = [(W - .1, D - .08, .04, 0), (W - .095, D - .075, .045, .01), (W - .03, D - .03, .06, H - .03), (W, D, .065, H - .028), (W, D, .065, H), (W - .045, D - .045, .05, H), (W - .12, D - .1, .03, .015)]
    g.merge(SF.rloft(rings))
    for sx in (-1, 1):                                       # hand holds: a ledge under a recess in each short end
        g.box(sx * (W / 2 - .012) - .012, sx * (W / 2 - .012) + .012, -.09, .09, H - .085, H - .072)
        for sy in (-1, 1): g.box(sx * (W / 2 - .02) - .012, sx * (W / 2 - .02) + .012, sy * .095 - .006, sy * .095 + .006, H - .085, H - .03)
    for sy in (-1, 1):                                       # vertical ribs down the long sides
        for i in range(5): x = -W * .32 + i * W * .16; f = 1 - .5 * (1 - (H - .03) / H); g.box(x - .006, x + .006, sy * (D / 2 - .018) - .006, sy * (D / 2 - .018) + .006, .03, H - .04)
    l.merge(SF.cushion(W + .012, D + .012, .025, r=.012, n_in=3, n_arc=2), T((0, 0, H)))
    if kind == 'black':                                      # the snap lid: raised ribs either side of a moulded hand grip
        for i in range(-3, 4):
            if i == 0: continue
            l.merge(SF.cushion(.03, D - .1, .012, r=.006, n_in=2, n_arc=1), T((i * .07, 0, H + .022)))
        l.merge(SF.cushion(.07, .18, .02, r=.01, n_in=2, n_arc=2), T((0, 0, H + .02)))
    else:
        l.merge(SF.cushion(W - .14, D - .12, .012, r=.006, n_in=2, n_arc=2), T((0, 0, H + .022)))
        if kind == 'clear':                                  # latch clips over the lip at the ends
            for sx in (-1, 1): l.box(sx * (W / 2 + .004) - .006, sx * (W / 2 + .004) + .006, -.05, .05, H - .04, H + .02)
    if kind == 'clear':                                      # what is in it, 60 to 80 percent full
        fill = K.between(.6, .8) * (H - .03)
        if stuff == 'linen':
            z = .016; k = 0
            while z < fill:
                t = K.between(.035, .055); c_.merge(O.rounded_box(W - .14 - .02 * (k % 2), D - .11, t, .02, 2), T((.01 * (k % 3 - 1), 0, z))); z += t + .002; k += 1
        else:
            for sx in (-1, 1): c_.merge(O.rounded_box(W / 2 - .08, D - .12, min(fill, .13), .004, 1), T((sx * (W / 4 - .03), 0, .016)))
            if fill > .2: c_.merge(O.rounded_box(W / 2 - .08, D - .12, .1, .004, 1), T((-.02, 0, .016 + .132)))
    body, lid = dict(black=('lacquer_black', 'plastic_yellow'), clear=('bin_clear', 'ceramic'), white=('ceramic', 'ceramic'))[kind]
    out = [(g, M[body]), (l, M[lid])]
    if c_.v: out.append((c_, M['towel' if stuff == 'linen' else 'card_brown']))
    return out


@O.variable(3)
def crate(M, kind='wood'):
    """A slatted wooden crate; a milk crate with open grid sides and hand holds, red, blue or black (EFTA00001200, 354,
    1312); or a large plywood shipping crate, 1.2 m long, its panels framed with battens, weathered, stencilled, some
    with the lid off (EFTA00002395, 2453, 2976, 2249)."""
    import soft_c as SC
    SC.mats(M)
    g = K.Geo()
    if kind == 'wood':
        gap = K.pick(.03, .02, .04); sh = (.34 - .02 - 2 * gap) / 3
        for z in (.02, .02 + sh + gap, .02 + 2 * (sh + gap)): g.box(-.3, .3, -.2, -.185, z, z + sh); g.box(-.3, .3, .185, .2, z, z + sh); g.box(-.3, -.285, -.2, .2, z, z + sh); g.box(.285, .3, -.2, .2, z, z + sh)
        for i in range(4): g.box(-.29 + i * .145, -.29 + i * .145 + .13, -.19, .19, 0, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * .265 - .02, sx * .265 + .02, sy * .165 - .02, sy * .165 + .02, 0, .34)
        return [(g, M['pine'])]
    if kind == 'plywood':
        W, L, H, t, b = .72, 1.2, .7, .018, .09; bt, st = K.Geo(), K.Geo(); open_ = K.VAR is not None and K.VIDX == 1      # one version with its lid off
        g.box(-W / 2, W / 2, -L / 2, L / 2, 0, t)                                                   # floor
        for sx in (-1, 1): g.box(sx * W / 2 - t / 2, sx * W / 2 + t / 2, -L / 2, L / 2, t, H)
        for sy in (-1, 1): g.box(-W / 2, W / 2, sy * L / 2 - t / 2, sy * L / 2 + t / 2, t, H)
        if not open_: g.box(-W / 2 - .005, W / 2 + .005, -L / 2 - .005, L / 2 + .005, H, H + t)
        o = .012                                                                                   # battens: a frame round each long face and a middle upright
        for sx in (-1, 1):
            x = sx * (W / 2 + t / 2 + o / 2)
            for z0, z1 in ((0, b), (H - b, H)): bt.box(x - o, x + o, -L / 2, L / 2, z0, z1)
            for y in (-L / 2 + b / 2, 0, L / 2 - b / 2): bt.box(x - o, x + o, y - b / 2, y + b / 2, b, H - b)
            for i in range(3): st.box(x + sx * (o + .001) - .0005, x + sx * (o + .001) + .0005, -.32 + i * .1, -.32 + i * .1 + .07, H * .55, H * .55 + .09)   # stencilled marks
            st.box(x + sx * (o + .001) - .0005, x + sx * (o + .001) + .0005, .08, .34, H * .42, H * .42 + .04)
        for sy in (-1, 1):
            y = sy * (L / 2 + t / 2 + o / 2)
            for z0, z1 in ((0, b), (H - b, H)): bt.box(-W / 2 - t / 2, W / 2 + t / 2, y - o, y + o, z0, z1)
            for x in (-W / 2 + b / 2, W / 2 - b / 2): bt.box(x - b / 2, x + b / 2, y - o, y + o, b, H - b)
        return [(g, M['plywood_weathered']), (bt, M['plywood_weathered']), (st, M['ink'])]
    # a milk crate: a lattice of square holes in each side, hand slots, a grid floor
    S, H, t = .36, .34, .012; n = 6; cell = S / n
    for sy in (-1, 1):
        for face in ('x', 'y'):
            for j in range(n + 1):                                   # posts
                u = -S / 2 + j * cell
                if face == 'x': g.box(u - t / 2, u + t / 2, sy * S / 2 - t / 2, sy * S / 2 + t / 2, 0, H)
                else: g.box(sy * S / 2 - t / 2, sy * S / 2 + t / 2, u - t / 2, u + t / 2, 0, H)
            for zz in (0, H * .3, H * .55, H - .05):                  # rails, a deep top band with the hand slot in it
                hz = .05 if zz == H - .05 else t
                q = t * .65                                            # rails a little proud of the posts: no coincident faces
                if face == 'x': g.box(-S / 2 - .002, S / 2 + .002, sy * S / 2 - q, sy * S / 2 + q, zz, zz + hz)
                else: g.box(sy * S / 2 - q, sy * S / 2 + q, -S / 2 - .002, S / 2 + .002, zz, zz + hz)
    for j in range(1, n): g.box(-S / 2, S / 2, -S / 2 + j * cell - t / 2, -S / 2 + j * cell + t / 2, 0, t * .8); g.box(-S / 2 + j * cell - t / 2, -S / 2 + j * cell + t / 2, -S / 2, S / 2, .0005, t * .8 + .0005)
    return [(g, M[{'red': 'plastic_red', 'blue': 'plastic_blue', 'black': 'phone_dark'}.get(kind, 'plastic_red')])]


@O.variable(2)
def cart(M, kind='utility'):
    """A metal cart with two shelves, a laundry cart with its white bag, a red hand truck, or a wooden dolly; on swivel casters."""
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
        d.merge(O.loft([((0, 0, .14), .26, .16), ((0, 0, .5), .31, .21), ((0, 0, .8), .34, .24), ((0, 0, .86), .355, .255), ((0, 0, .82), .33, .23)], 16)); casters([(sx * .3, sy * .2) for sx in (-1, 1) for sy in (-1, 1)])
        return [(g, M['chrome']), (d, M['cloth_white']), (w, M['phone_dark'])]
    for z in (.16, .78):
        g.merge(SF.rloft([(.8, .45, .03, z), (.8, .45, .03, z + .05), (.77, .42, .025, z + .05), (.77, .42, .025, z + .015)]))
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(O.tube([(sx * .38, sy * .205, .09), (sx * .38, sy * .205, .9)], [.012, .012], 10))
    g.merge(O.tube([(.38, -.205, .9), (.46, -.205, .95), (.46, .205, .95), (.38, .205, .9)], [.012] * 4, 10)); d.merge(O.tube([(.46, -.12, .95), (.46, .12, .95)], [.018, .018], 12)); casters([(sx * .36, sy * .19) for sx in (-1, 1) for sy in (-1, 1)])
    return [(g, M['stainless']), (w, M['phone_dark']), (d, M['phone_dark'])]


def locker(M, mat='cab_grey'):
    """One locker of a bank: a tall steel door with its louvres, a handle and a hasp."""
    g, d, h = K.Geo(), K.Geo(), K.Geo(); g.box(-.19, .19, -.225, .225, 0, 1.8); d.merge(SF.drawer_front(.37, 1.74, .008), T((0, -.225, .03)))
    for top in (1.48, .12):
        for i in range(5): d.box(-.1, .1, -.241, -.233, top + i * .04, top + .012 + i * .04)
    h.box(.12, .14, -.25, -.233, .85, 1.05); h.merge(SF.knob(.01, .01), T((.13, -.25, 1.1)))
    h.box(-.08, .08, -.236, -.233, 1.7, 1.73)
    return [(g, M[mat]), (d, M[mat]), (h, M['chrome'])]


def binoculars(M, kind='binoculars'):
    """A pair of black porro-prism binoculars lying on their side (EFTA00002006, 1881, 1895): two offset prism housings,
    the objective barrels forward with their blue-coated lenses, the narrower eyepieces behind with rubber cups, the
    hinge bar between them and its focus wheel. Or a brass telescope on a wooden tripod: a tapered tube in draw
    sections with rings, its eyepiece, a sunshade (EFTA00001018, 119)."""
    import soft as SF
    import soft_d as SD
    g, d, lens, ru = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'telescope':
        for i in range(3): a = i * math.tau / 3; g.merge(O.tube([(.35 * math.cos(a), .35 * math.sin(a), 0), (.04 * math.cos(a), .04 * math.sin(a), 1.12)], [.016, .014], 8))
        g.merge(K.lathe(P().to(.06, 1.1).up(.04).to(0, 1.14), 16)); g.merge(O.cyl(.012, .08, 10), T((0, 0, 1.14)))
        tube = P().to(.012, 0).up(.05).to(.018, .06).up(.14).to(.026, .2).to(.03, .21).up(.18).to(.034, .4).to(.038, .41).up(.28).to(.046, .69).up(.1).to(.044, .79).to(0, .79)
        X = T((0, -.3, 1.2)) @ RX(math.radians(-78))
        d.merge(K.lathe(tube, 28), X)
        for z in (.06, .21, .41, .69): d.merge(K.lathe(P(.0, z).to(.05 if z > .5 else .04 if z > .3 else .034, z).up(.012).to(0, z + .012), 28), X)
        lens.merge(K.lathe(P().to(.04, .79).to(0, .791), 24), X)
        return [(g, M['wood_dark']), (d, M['brass']), (lens, SD.mat('glass_blue'))]
    z0 = .045
    for sx in (-1, 1):
        x = sx * .062
        g.merge(K.Geo().merge(SF.cushion(.06, .075, .05, r=.018, n_in=2, n_arc=2), T((x, -.0, z0 - .025))))                          # prism housing
        g.merge(K.lathe(P().to(.03, 0).up(.07).to(.033, .075).up(.02).to(0, .095), 24), T((x + sx * .012, -.035, z0)) @ RX(math.pi / 2))      # objective barrel, out towards -y
        lens.merge(K.lathe(P().to(.026, 0).to(0, .003), 24), T((x + sx * .012, -.131, z0)) @ RX(math.pi / 2))
        g.merge(K.lathe(P().to(.016, 0).up(.045).to(0, .045), 18), T((x - sx * .012, .035, z0)) @ RX(-math.pi / 2))                    # eyepiece, towards +y
        ru.merge(K.lathe(P(.014, 0).to(.02, 0).up(.025).to(.016, .025).to(.014, .002), 18), T((x - sx * .012, .075, z0)) @ RX(-math.pi / 2))
    d.box(-.04, .04, -.01, .03, z0 + .012, z0 + .03); d.merge(K.lathe(P().to(.014, 0).up(.02).to(0, .02), 16), T((-.01, .01, z0 + .02)) @ RY(math.pi / 2))
    return [(g, SD.mat('rubber')), (d, M['lacquer_black']), (lens, SD.mat('glass_blue')), (ru, SD.mat('rubber'))]


def weights(M, kind='rack'):
    """A black two-tier rack of hex dumbbells with green accents on their ends (EFTA00002241), three black kettlebells on
    the floor under it (EFTA00000616); or a plate tree: weight plates with their centre holes and raised hubs on the
    tree's posts."""
    import soft_d as SD
    g, d, gr, kb = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'plates':
        g.merge(SF.cushion(.5, .4, .04, r=.01, n_in=2, n_arc=1)); g.merge(O.cyl(.025, .95, 14), T((0, 0, .04)))
        for z, sy in ((.26, -1), (.26, 1), (.72, -1), (.72, 1)): g.merge(O.cyl(.016, .2, 12), T((0, 0, z)) @ RX(sy * math.pi / 2))
        for (z, sy), rs in zip(((.26, -1), (.26, 1), (.72, -1), (.72, 1)), ((.225, .2), (.225, .17), (.17, .14), (.17,))):
            y = .04
            for R in rs:
                pr = P(.026, 0).to(R * .35, 0).to(R * .4, .008).to(R * .9, .008).to(R, .002).to(R, .03).to(R * .9, .024).to(R * .4, .024).to(R * .35, .032).to(.026, .032).to(.026, 0)
                d.merge(K.lathe(pr, 32), T((0, sy * y, z)) @ RX(-sy * math.pi / 2)); y += .036
        return [(g, M['lacquer_black']), (d, M['lacquer_black'])]
    for sx in (-1, 1): g.merge(O.tube([(sx * .5, .22, 0), (sx * .5, -.05, .75)], [.02, .02], 8)); g.box(sx * .5 - .03, sx * .5 + .03, -.25, .25, 0, .04)
    for z, y in ((.3, .1), (.62, -.02)):
        g.box(-.5, .5, y - .1, y - .08, z, z + .02); g.box(-.5, .5, y + .08, y + .1, z, z + .02)
        for i in range(4):
            x = -.36 + i * .24; s_ = .045 + i * .006
            d.merge(O.cyl(.016, .2, 10), T((x, y - .1, z + .08)) @ RX(-math.pi / 2))
            for yy in (y - .1, y + .05):
                d.merge(K.Geo().merge(O.cyl(s_ * 1.15, .05, 6), RZ(math.pi / 6)), T((x, yy, z + .08)) @ RX(-math.pi / 2))      # hex heads
                gr.merge(O.cyl(s_ * 1.05, .006, 6), T((x, yy - .001 if yy < y else yy + .045, z + .08)) @ RX(-math.pi / 2) @ RZ(math.pi / 6))   # green ends
    for i, x in enumerate((-.25, 0, .25)):
        R = .085 + i * .01; kb.merge(K.lathe(P().to(R * .6, 0).to(R * .95, R * .4).to(R, R).to(R * .8, R * 1.6).to(R * .45, R * 1.8).to(0, R * 1.8), 28), T((x, .02, .045)))
        kb.merge(O.tube([(x - R * .55, .02, .045 + R * 1.6), (x - R * .5, .02, .045 + R * 2.4), (x, .02, .045 + R * 2.6), (x + R * .5, .02, .045 + R * 2.4), (x + R * .55, .02, .045 + R * 1.6)], [.016] * 5, 10))
    return [(g, M['lacquer_black']), (d, M['lacquer_black']), (gr, K.material('d_dumbbell_green', (.05, .45, .12), .4)), (kb, SD.mat('black_iron'))]


@O.variable(4)
def yoga(M, kind='ball'):
    """An exercise ball, blue, red, yellow or clear (EFTA00000619, 1134, 2244); or a blue foam mat, rolled and standing
    on end with its spiral showing, or folded flat in a stack (EFTA00001393, 620, 1132)."""
    import soft_c as SC
    SC.mats(M)
    g = K.Geo()
    if kind == 'ball':
        col = K.pick('plastic_blue', 'plastic_red', 'plastic_yellow', 'bin_clear')
        pr = P(0, 0)
        for i in range(1, 13): u = i * math.pi / 12; pr.to(.32 * math.sin(u), .32 - .32 * math.cos(u))
        g.merge(K.lathe(pr, 32)); return [(g, M[col])]
    if K.pick('rolled', 'flat', 'rolled', 'flat') == 'flat':
        for i in range(K.pick(3, 4, 5)): g.merge(O.rounded_box(.61, .45, .012, .02, 2), T((K.between(-.01, .01), K.between(-.01, .01), i * .0125)))
        return [(g, M['plastic_blue'])]
    pts = []                                           # a rolled mat: a spiral of foam, stood on end
    for i in range(120):
        a = i / 120 * 4.2 * math.tau; r = .02 + .055 * i / 120; pts.append((r * math.cos(a), r * math.sin(a)))
    n = len(pts); th = .006
    inner = [(x * (1 - th / math.hypot(x, y)), y * (1 - th / math.hypot(x, y))) for x, y in pts]
    ring = pts + inner[::-1]; m = len(ring)
    g.add([(x, y, 0) for x, y in ring] + [(x, y, .61) for x, y in ring], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(reversed(range(m))), tuple(range(m, 2 * m))])
    return [(K.fix_winding(g), M['plastic_blue'])]


def toy(M, kind='lion'):
    """A stuffed lion, light cream, sitting on a gold tissue box with a white tissue pulled up from its slot, as four
    photographs show it (EFTA00000298, 299, 1153, 1389); or a small pink marabou feather toy at the end of a black stick
    (EFTA00000289), its feathers double-sided."""
    import random
    import sculpt_d as SCD
    import soft as SF
    import soft_d as SD
    g, m, b, t = K.Geo(), K.Geo(), K.Geo(), K.Geo()
    if kind == 'feather':
        b.merge(O.tube([(0, -.2, .006), (0, .2, .006)], [.004, .004], 8)); r = random.Random(5)
        for i in range(26):                    # marabou: soft feather cards radiating from the stick's end, both faces
            a = r.uniform(0, math.tau); e = r.uniform(-.9, .9); L = r.uniform(.04, .07); d = (math.cos(a) * math.cos(e), math.sin(e) * .6 + .4, math.sin(a) * math.cos(e))
            c0 = (0, .21, .012); tip = (c0[0] + d[0] * L, c0[1] + abs(d[1]) * L + .01, max(.004, c0[2] + d[2] * L)); w = .012
            side = (-d[2] * w, 0, d[0] * w)
            q = [(c0[0] - side[0], c0[1], c0[2] - side[2]), (c0[0] + side[0], c0[1], c0[2] + side[2]), (tip[0] + side[0] * 1.6, tip[1], tip[2] + side[2] * 1.6), (tip[0] - side[0] * 1.6, tip[1], tip[2] - side[2] * 1.6)]
            g.add(q, [(0, 1, 2, 3)]); g.add(q, [(3, 2, 1, 0)])
        g.merge(K.lathe(P().to(.012, 0).to(.016, .015).to(0, .03), 10), T((0, .2, .012)) @ RX(-math.pi / 2))
        return [(b, M['lacquer_black']), (g, SD.mat('feather_pink'))]
    b.merge(SF.cushion(.265, .135, .095, r=.012, n_in=3, n_arc=2))
    t.merge(K.Geo().merge(K.lathe(P().to(1, 0).to(0, 0), 24), T((-.05, 0, .0965)) @ Matrix.Diagonal((.05, .02, 1, 1))))
    tissue = K.Geo().merge(O.loft([((-.05, 0, .09), .04, .01), ((-.05, .004, .115), .035, .016), ((-.045, 0, .14), .026, .006), ((-.04, -.004, .155), .01, .002)], 12))
    body, mane = SCD.lion_clay()
    k_ = .2 / .85; X = T((.04, 0, .095)) @ Matrix.Diagonal((k_, k_, k_, 1))
    g.merge(body, X); m.merge(mane, X)
    return [(b, SD.mat('gold')), (g, SD.mat('plush')), (m, SD.mat('plush_mane')), (t, M['ink']), (tissue, M['cloth_white'])]


@O.variable(2)
def keypad(M):
    """An alarm panel: a keypad on a wall, or a red steel fire alarm control panel with a small display window, a key
    switch and a label (photograph EFTA00000437). Back on y = 0."""
    if K.pick('keypad', 'fire') == 'fire':
        g, w_, k = K.Geo(), K.Geo(), K.Geo(); g.box(-.2, .2, -.11, 0, 0, .5)
        w_.box(-.08, .08, -.113, -.11, .36, .42); k.box(-.12, .12, -.113, -.11, .25, .29); k.merge(O.cyl(.012, .012, 14), T((.12, -.11, .38)) @ RX(math.pi / 2))
        for sx in (-1, 1):
            for z in (.02, .48): k.merge(O.cyl(.005, .003, 10), T((sx * .18, -.11, z)) @ RX(math.pi / 2))
        return [(g, M['sign_red']), (w_, M['screen']), (k, M['ceramic'])]
    g, k = K.Geo(), K.Geo(); g.box(-.08, .08, -.03, 0, 0, .12); k.box(-.06, .06, -.033, -.03, .075, .105)
    for i in range(4):
        for j in range(3): k.box(-.045 + i * .026, -.027 + i * .026, -.034, -.03, .012 + j * .02, .026 + j * .02)
    return [(g, M['ceramic']), (k, M['cab_grey'])]


def stretcher(M):
    """A folding stretcher, folded, standing against a wall. Back on y = 0."""
    p, c = K.Geo(), K.Geo()
    for sx in (-1, 1): p.merge(O.tube([(sx * .09, -.1, .02), (sx * .09, -.02, 2.0)], [.016, .016], 5))
    c.merge(O.loft([((0, -.095, .25), .08, .03), ((0, -.03, 1.75), .08, .03)], 6))
    return [(p, M['alu']), (c, M['plastic_orange'])]


def handgun(M):
    """One black handgun, lying flat on its side, as one photograph shows it on a vanity: its silhouette only, a slide
    with a rounded front over the frame, a trigger guard, the grip angled back. Matte black."""
    import soft as SF, soft_c as SC
    g = K.Geo(); t = .028
    g.merge(SF.cushion(.185, .03, t, r=.008, n_in=2, n_arc=2), T((-.005, .03, 0)))                              # the slide
    g.merge(SF.cushion(.15, .016, t * .85, r=.006, n_in=2, n_arc=2), T((.0, .008, .002)))                      # the frame under it
    grip = K.Geo(); grip.merge(SF.cushion(.034, .105, t * .95, r=.01, n_in=2, n_arc=2)); g.merge(grip, T((.062, -.04, .0)) @ RZ(math.radians(-18)))
    g.merge(SC.tube([(.012, .0, t / 2), (.008, -.03, t / 2), (.03, -.04, t / 2), (.045, -.025, t / 2)], .004, 8))  # trigger guard
    g.merge(SC.tube([(.03, -.0, t / 2), (.027, -.018, t / 2)], .003, 8))                                         # trigger
    return [(g, M['phone_dark'])]


@O.variable(2)
def sign(M, kind='white'):
    """A sign on a wall: a white plate with a black border, a black plate, or a red and white one, on four screws.
    Most of the photographs do not say what the sign says; these say nothing. Back on y = 0."""
    g, b, s = K.Geo(), K.Geo(), K.Geo()
    def screws(w, h, z0):
        for sx in (-1, 1):
            for sz in (0, 1): s.merge(O.cyl(.006, .002, 12), T((sx * (w / 2 - .015), -.007, z0 + .015 + sz * (h - .03))) @ RX(math.pi / 2))
    if kind == 'black': g.merge(K.Geo().merge(O.rounded_box(.3, .1, .006, .008, 3), RX(math.pi / 2) @ T((0, .05, 0)))); screws(.3, .1, 0); return [(g, M['sign_black']), (s, M['chrome'])]
    if kind == 'red': g.merge(K.Geo().merge(O.rounded_box(.4, .28, .006, .01, 3), RX(math.pi / 2) @ T((0, .14, 0)))); b.box(-.19, .19, -.0075, -.006, .19, .27); screws(.4, .28, 0); return [(g, M['sign_white']), (b, M['sign_red']), (s, M['chrome'])]
    g.merge(K.Geo().merge(O.rounded_box(.3, .21, .006, .01, 3), RX(math.pi / 2) @ T((0, .105, 0))), T((0, 0, -.005)))
    for x0, x1, z0, z1 in ((-.13, .13, .0, .008), (-.13, .13, .192, .2), (-.13, -.122, 0, .2), (.122, .13, 0, .2)): b.box(x0, x1, -.0072, -.006, z0, z1)
    screws(.3, .21, -.005)
    return [(g, M['sign_white']), (b, M['sign_black']), (s, M['chrome'])]


def paint_patch(M, w=1.9, h=1.05):
    """Where a mural was: a rectangle of fresh paint on the wall. Back on y = 0."""
    g = K.Geo(); g.box(-w / 2, w / 2, -.004, 0, 0, h)
    return [(g, M['fresh_paint'])]


def hook_rail(M, L=3.0):
    g = K.Geo(); g.box(-L / 2, L / 2, -.02, 0, -.04, .04)
    for i in range(int(L / .5)): g.merge(O.tube([(-L / 2 + .25 + i * .5, -.02, 0), (-L / 2 + .25 + i * .5, -.07, -.01), (-L / 2 + .25 + i * .5, -.07, .03)], [.006] * 3, 4))
    return [(g, M['pine'])]
