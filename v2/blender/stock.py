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

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def mats(M):
    M.update(
        wood_dark=K.material('wood_dark', tex='dark_wood', tex_scale=1.3, rough=.45, bump=.3), wood_mid=K.material('wood_mid', tex='oak_veneer_01', tex_scale=1.1, rough=.5, bump=.3), lacquer_white=K.material('lacquer_white', (.88, .88, .86), .35), lacquer_black=K.material('lacquer_black', (.03, .03, .032), .4),
        stainless=K.material('stainless', (.62, .64, .65), .28, 1.0), marble_white=K.material('marble_white', (.86, .85, .82), .25), stone_fire=K.material('stone_fire', (.5, .47, .42), .8), mattress=K.material('mattress', (.86, .86, .83), .9),
        straw=K.material('straw', (.72, .6, .35), .9), helmet_yellow=K.material('helmet_yellow', (.9, .68, .04), .35), coat_yellow=K.material('coat_yellow', (.78, .6, .1), .85), vase_blue=K.material('vase_blue', (.05, .12, .45), .12),
        vase_red=K.material('vase_red', (.45, .04, .03), .15), vase_dark=K.material('vase_dark', (.04, .035, .03), .2), bronze_gong=K.material('bronze_gong', (.55, .4, .15), .3, 1.0), fresh_paint=K.material('fresh_paint', (.93, .93, .9), .25),
        plastic_red=K.material('plastic_red', (.6, .05, .04), .35), plastic_orange=K.material('plastic_orange', (.9, .38, .04), .35), plastic_yellow=K.material('plastic_yellow', (.9, .72, .05), .35), plastic_clear=K.material('plastic_clear', (.75, .8, .82), .15),
        iron_purple=K.material('iron_purple', (.35, .2, .5), .8), lion=K.material('toy_lion', (.8, .7, .5), .95), mane=K.material('toy_mane', (.55, .36, .16), .95), gold_box=K.material('gold_box', (.8, .62, .22), .3, 1.0),
        pink=K.material('toy_pink', (.9, .45, .6), .8), sofa_teal=K.material('sofa_teal', (.05, .35, .36), .9), sofa_cream=K.material('sofa_cream', (.82, .76, .62), .9), sofa_blue=K.material('sofa_blue', (.1, .16, .4), .9),
        sofa_white=K.material('sofa_white', (.86, .85, .82), .9), sofa_dark=K.material('sofa_dark', (.08, .06, .05), .5), felt_dark=K.material('felt_dark', (.05, .05, .055), .95), cone_orange=K.material('cone_orange', (.85, .3, .03), .5),
        sign_red=K.material('sign_red', (.7, .04, .04), .5), dark_glass=K.material('dark_glass', (.02, .025, .03), .08),
    )
    return M


def _legs(g, w, d, h, t=.04, inset=.03):
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * (w / 2 - inset) - t / 2, sx * (w / 2 - inset) + t / 2, sy * (d / 2 - inset) - t / 2, sy * (d / 2 - inset) + t / 2, 0, h)
    return g


# ------------------------------------------------------------------ office
def desk(M, mat='wood_dark'):
    """A desk: a top on two panel ends with a modesty panel. Wooden and dark, white, or black, as the photographs have them."""
    g = K.Geo(); g.box(-.7, .7, -.35, .35, .72, .76); g.box(-.68, -.64, -.33, .33, 0, .72); g.box(.64, .68, -.33, .33, 0, .72); g.box(-.64, .64, .2, .22, .3, .72); g.box(.24, .64, -.31, .2, .42, .72)
    return [(g, M[mat])]


def filing_cabinet(M, mat='lacquer_black'):
    g, h = K.Geo(), K.Geo(); g.box(-.235, .235, -.31, .31, 0, 1.32)
    for i in range(4): z = .03 + i * .322; g.box(-.22, .22, -.322, -.31, z, z + .3); h.box(-.07, .07, -.336, -.322, z + .2, z + .225)
    return [(g, M[mat]), (h, M['chrome'])]


def bookshelf(M, mat='lacquer_white'):
    """An empty bookshelf: the books are upstairs, with their spines to the wall."""
    g = K.Geo(); w, d, h = .9, .3, 2.0; g.box(-w / 2, -w / 2 + .025, -d / 2, d / 2, 0, h); g.box(w / 2 - .025, w / 2, -d / 2, d / 2, 0, h); g.box(-w / 2, w / 2, d / 2 - .012, d / 2, 0, h)
    for i in range(6): z = .06 + i * (h - .085) / 5; g.box(-w / 2 + .025, w / 2 - .025, -d / 2, d / 2 - .012, z, z + .025)
    return [(g, M[mat])]


def printer(M, mat='lacquer_black'):
    g, p = K.Geo(), K.Geo(); g.merge(O.rounded_box(.44, .38, .2, .03, 2)); g.box(-.17, .17, -.3, -.19, .02, .035); g.box(-.18, .18, .1, .19, .2, .3); p.box(-.105, .105, -.29, -.19, .035, .04)
    return [(g, M[mat]), (p, M['paper'])]


def computer(M, mat='alu'):
    """An all-in-one computer on its foot: silver, or black. The screen is off."""
    g, s = K.Geo(), K.Geo(); g.merge(O.rounded_box(.55, .025, .43, .01, 2), T((0, 0, .12))); g.merge(O.loft([((0, .04, .0), .1, .08), ((0, .03, .012), .1, .08)], 8)); g.box(-.05, .05, .01, .03, 0, .2)
    s.box(-.255, .255, -.0135, -.0125, .2, .535)
    return [(g, M[mat]), (s, M['screen'])]


def keyboard(M, mat='lacquer_white'):
    g, k = K.Geo(), K.Geo(); g.merge(O.rounded_box(.43, .13, .012, .01, 2)); k.box(-.2, .2, -.05, .05, .012, .016)
    return [(g, M[mat]), (k, M['paper' if mat == 'lacquer_white' else 'phone_dark'])]


def laptop(M, mat='lacquer_black'):
    """A laptop, shut."""
    g = K.Geo(); g.merge(O.rounded_box(.33, .23, .012, .012, 2)); g.merge(O.rounded_box(.33, .23, .007, .012, 2), T((0, 0, .013)))
    return [(g, M[mat])]


def pen_cup(M, kind='pens'):
    """A cup of pens, or a calculator: what the desks had on them."""
    g, p, q = K.Geo(), K.Geo(), K.Geo()
    if kind == 'calculator': g.merge(O.rounded_box(.085, .15, .012, .008, 2)); p.box(-.034, .034, .03, .06, .012, .014); q.box(-.034, .034, -.062, .02, .012, .015); return [(g, M['phone_dark']), (p, M['lcd_off']), (q, M['cab_grey'])]
    g.merge(K.lathe(P().to(.038, 0).up(.1).to(.034, .1).to(.034, .006).to(0, .006), 12))
    for i, (a, col) in enumerate(((.3, p), (1.5, q), (2.7, p), (3.9, q), (5.2, p))): col.merge(O.tube([(.012 * math.cos(a), .012 * math.sin(a), .01), (.03 * math.cos(a), .03 * math.sin(a), .16 + .01 * i)], [.0035, .0035], 4))
    return [(g, M['phone_dark']), (p, M['cloth_blue']), (q, M['red'])]


def folder(M, mat='cloth_blue'):
    g, p = K.Geo(), K.Geo(); g.box(-.155, .155, -.12, .12, 0, .004); g.box(-.155, .155, -.12, .12, .009, .013); p.box(-.148, .148, -.114, .117, .004, .009)
    return [(g, M[mat]), (p, M['paper'])]


def whiteboard(M):
    """A whiteboard on a wooden easel. Nothing is written on it."""
    w, b = K.Geo(), K.Geo()
    for sx in (-1, 1): w.merge(O.tube([(sx * .42, -.25, 0), (sx * .12, 0, 1.85)], [.018, .018], 4))
    w.merge(O.tube([(0, .55, 0), (0, 0, 1.8)], [.018, .018], 4)); w.box(-.5, .5, -.2, -.15, .78, .81)
    b.merge(K.Geo().box(-.45, .45, -.012, .012, 0, .62), T((0, -.16, .81)) @ RX(math.radians(-8)))
    return [(w, M['pine']), (b, M['sign_white'])]


# ------------------------------------------------------------------ bedroom
def mattress(M):
    g, p = K.Geo(), K.Geo(); g.merge(O.rounded_box(1.5, 2.0, .24, .07, 3)); p.merge(O.rounded_box(1.512, 2.012, .012, .075, 3), T((0, 0, .02))); p.merge(O.rounded_box(1.512, 2.012, .012, .075, 3), T((0, 0, .208)))
    return [(g, M['mattress']), (p, M['cloth_grey'])]


def bedding(M, mat='cloth_white'):
    """Folded linen: a duvet or a set of sheets, folded square."""
    g = K.Geo()
    for i in range(3): g.merge(O.rounded_box(.52 - i * .012, .4 - i * .012, .045, .03, 3), T((0, 0, i * .046)))
    return [(g, M[mat])]


def dresser(M, mat='wood_dark'):
    g, k = K.Geo(), K.Geo(); g.box(-.55, .55, -.24, .24, .08, .85); g.box(-.57, .57, -.26, .26, .85, .88); _legs(g, 1.1, .48, .08, .05)
    for r in range(3):
        for sx in (-1, 1): z = .11 + r * .245; g.box(sx * .27 - .25, sx * .27 + .25, -.252, -.24, z, z + .225); k.merge(O.cyl(.014, .02, 8), T((sx * .27, -.252, z + .11)) @ RX(math.pi / 2))
    return [(g, M[mat]), (k, M['brass'])]


def nightstand(M, mat='wood_dark'):
    g, k = K.Geo(), K.Geo(); g.box(-.25, .25, -.2, .2, .56, .6); g.box(-.24, .24, -.19, .19, .36, .56); g.box(-.245, .245, -.2, -.19, .38, .54); g.box(-.24, .24, -.19, .19, .1, .12); _legs(g, .5, .4, .56, .035, .025)
    k.merge(O.cyl(.012, .02, 8), T((0, -.2, .46)) @ RX(math.pi / 2))
    return [(g, M[mat]), (k, M['brass'])]


def basket(M, kind='woven'):
    """A woven basket with handles, a tall hamper with a lid, or a white plastic laundry basket."""
    g, h = K.Geo(), K.Geo()
    if kind == 'hamper': g.merge(K.lathe(P().to(.2, 0).to(.25, .58).to(.26, .6).to(.25, .62).to(.06, .66).to(0, .66), 14)); h.merge(O.cyl(.03, .03, 8), T((0, 0, .66))); return [(g, M['wicker']), (h, M['wicker'])]
    if kind == 'plastic': g.merge(K.lathe(P().to(.2, 0).to(.27, .3).to(.285, .3).to(.285, .32).to(.26, .32).to(.19, .012).to(0, .012), 14)); return [(g, M['ceramic'])]
    g.merge(K.lathe(P().to(.17, 0).to(.22, .28).to(.23, .3).to(.21, .3).to(.16, .012).to(0, .012), 14))
    for sx in (-1, 1): h.merge(O.tube([(sx * .22, -.07, .28), (sx * .26, -.04, .34), (sx * .26, .04, .34), (sx * .22, .07, .28)], [.01] * 4, 4))
    return [(g, M['wicker']), (h, M['leather_brown'])]


def ironing_board(M, mat='iron_purple'):
    """An ironing board folded and leaning against a wall: its back on y = 0."""
    b, l = K.Geo(), K.Geo(); b.merge(O.loft([((0, 0, 0), .19, .012), ((0, 0, 1.0), .19, .012), ((0, 0, 1.3), .06, .012)], 8), T((0, -.2, 0)) @ RX(math.radians(-8)))
    for sx in (-1, 1): l.merge(O.tube([(sx * .12, -.24, .02), (sx * .1, -.085, 1.1)], [.01, .01], 4))
    return [(b, M[mat]), (l, M['chrome'])]


def steamer(M):
    g, d = K.Geo(), K.Geo(); g.merge(O.rounded_box(.3, .34, .22, .06, 3)); g.merge(O.cyl(.012, 1.5, 6), T((0, .1, .2))); d.merge(O.tube([(0, -.05, .22), (.1, -.2, .7), (.06, -.05, 1.3), (0, .08, 1.62)], [.018] * 4, 5)); g.box(-.08, .08, .07, .13, 1.62, 1.7)
    d.merge(O.cyl(.06, .16, 10), T((0, -.08, .22)))
    return [(g, M['cab_grey']), (d, M['plastic_clear'])]


def vacuum(M, kind='shop'):
    """An orange shop vacuum on casters with its black hose, a red upright, or a black canister."""
    g, d = K.Geo(), K.Geo()
    if kind == 'shop':
        g.merge(K.lathe(P().to(.19, .06).up(.3).to(.2, .37).to(.16, .5).to(0, .52), 14)); d.merge(O.cyl(.2, .06, 14)); d.merge(O.tube([(.19, 0, .3), (.34, 0, .34), (.4, .1, .2), (.36, .3, .03), (.2, .45, .03)], [.028] * 5, 6)); return [(g, M['plastic_orange']), (d, M['phone_dark'])]
    if kind == 'upright':
        g.box(-.15, .15, -.17, .14, 0, .12); g.merge(O.rounded_box(.2, .16, .7, .05, 3), T((0, .06, .12))); d.merge(O.tube([(0, .08, .82), (0, .1, 1.1)], [.018, .018], 5)); d.merge(O.tube([(-.07, .1, 1.1), (.07, .1, 1.1)], [.02, .02], 5)); return [(g, M['plastic_red']), (d, M['phone_dark'])]
    g.merge(O.rounded_box(.3, .44, .24, .1, 3), T((0, 0, .04))); d.merge(O.tube([(0, -.2, .2), (0, -.4, .35), (.1, -.5, .2), (.2, -.4, .03), (.3, -.2, .03)], [.022] * 5, 6)); d.merge(O.cyl(.06, .04, 10), T((-.17, .1, .06)) @ RY(math.pi / 2)); d.merge(O.cyl(.06, .04, 10), T((.13, .1, .06)) @ RY(math.pi / 2))
    return [(g, M['lacquer_black']), (d, M['cab_grey'])]


def hairdryer(M):
    g = K.Geo(); g.merge(O.cyl(.035, .17, 10), T((0, -.085, .035)) @ RX(-math.pi / 2)); g.merge(O.rounded_box(.035, .1, .03, .012, 2), T((0, .0, .0))); g.merge(O.cyl(.028, .05, 10), T((0, -.135, .035)) @ RX(-math.pi / 2))
    return [(g, M['lacquer_black'])]


def hat(M, kind='helmet'):
    """What the photographs call hats: firefighters' helmets hung over yellow turnout coats, baseball caps, a straw hat. Back on y = 0, hung at z = 0."""
    g, d = K.Geo(), K.Geo()
    if kind == 'helmet':
        g.merge(K.lathe(P().to(.19, 0).to(.2, .015).to(.125, .03).to(.12, .1).to(.07, .16).to(0, .17), 14), T((0, -.14, -.05)) @ RX(math.radians(75)))
        d.merge(O.loft([((0, -.05, -.3), .06, .03), ((0, -.06, -.34), .24, .05), ((0, -.07, -.7), .23, .08), ((0, -.07, -1.15), .25, .09)], 8))
        for sx in (-1, 1): d.merge(O.loft([((sx * .2, -.06, -.36), .075, .045), ((sx * .26, -.06, -.65), .07, .04), ((sx * .28, -.06, -.95), .065, .04)], 6))
        return [(g, M['helmet_yellow']), (d, M['coat_yellow'])]
    if kind == 'straw': g.merge(K.lathe(P().to(.19, 0).to(.19, .012).to(.09, .02).to(.085, .1).to(0, .11), 16)); d.merge(K.lathe(P(.091, .02).to(.093, .02).up(.03).to(.089, .05), 16)); return [(g, M['straw']), (d, M['wood_dark'])]
    g.merge(K.lathe(P().to(.095, 0).to(.09, .07).to(.05, .11).to(0, .12), 12)); g.merge(O.loft([((0, -.09, .0), .08, .004), ((0, -.17, .0), .07, .004)], 8))
    return [(g, M['cloth_white'])]


# ------------------------------------------------------------------ kitchen and bath
def sink(M, kind='steel'):
    """A stainless sink bowl out of its counter, a white basin on a pedestal, or a vanity: a cabinet with a white top and a basin."""
    g, d, c = K.Geo(), K.Geo(), K.Geo()
    if kind == 'steel':
        g.box(-.4, .4, -.25, .25, .19, .2)
        for a in ((-.36, -.02, -.21, .21), (.02, .36, -.21, .21)): x0, x1, y0, y1 = a; g.box(x0, x1, y0, y1, 0, .012); g.box(x0, x0 + .012, y0, y1, 0, .19); g.box(x1 - .012, x1, y0, y1, 0, .19); g.box(x0, x1, y0, y0 + .012, 0, .19); g.box(x0, x1, y1 - .012, y1, 0, .19)
        return [(g, M['stainless'])]
    tap = O.tube([(0, .17, 0), (0, .17, .12), (0, .1, .16), (0, .05, .13)], [.012] * 4, 5)
    if kind == 'pedestal':
        g.merge(K.lathe(P().to(.13, 0).to(.1, .08).to(.085, .6).to(.11, .7).to(0, .7), 12), T((0, .08, 0))); g.merge(O.loft([((0, 0, .68), .12, .1), ((0, 0, .74), .27, .2), ((0, 0, .84), .29, .22), ((0, 0, .845), .24, .17), ((0, 0, .76), .1, .08)], 14)); d.merge(tap, T((0, 0, .84)))
        return [(g, M['ceramic']), (d, M['chrome'])]
    c.box(-.37, .37, -.24, .24, .08, .8); c.box(-.35, .35, -.22, .22, 0, .08); g.box(-.39, .39, -.26, .26, .8, .84); g.merge(O.loft([((0, -.02, .84), .2, .14), ((0, -.02, .86), .21, .15), ((0, -.02, .861), .17, .11), ((0, -.02, .845), .08, .06)], 12)); d.merge(tap, T((0, 0, .84)))
    for sx in (-1, 1): d.merge(O.cyl(.01, .012, 6), T((sx * .06, -.24, .5)) @ RX(math.pi / 2))
    return [(c, M['lacquer_white']), (g, M['ceramic']), (d, M['chrome'])]


def shower_door(M):
    """A glass shower door in its chrome frame, off its stall."""
    g, f = K.Geo(), K.Geo(); w, h = .78, 1.95; g.box(-w / 2 + .02, w / 2 - .02, -.004, .004, .02, h - .02)
    f.box(-w / 2, -w / 2 + .02, -.012, .012, 0, h); f.box(w / 2 - .02, w / 2, -.012, .012, 0, h); f.box(-w / 2, w / 2, -.012, .012, 0, .02); f.box(-w / 2, w / 2, -.012, .012, h - .02, h); f.merge(O.tube([(w / 2 - .09, -.012, .95), (w / 2 - .09, -.05, .95), (w / 2 - .09, -.05, 1.15), (w / 2 - .09, -.012, 1.15)], [.008] * 4, 4))
    return [(g, M['glass']), (f, M['chrome'])]


def glass_rack(M, L=2.2):
    """An A-frame on which sheets of glass lean."""
    g = K.Geo()
    for x in (-L / 2, 0, L / 2): g.merge(O.tube([(x, -.45, .1), (x, -.04, 1.9)], [.02, .02], 4)); g.merge(O.tube([(x, .45, .1), (x, .04, 1.9)], [.02, .02], 4)); g.box(x - .03, x + .03, -.55, .55, .06, .1)
    g.box(-L / 2 - .05, L / 2 + .05, -.55, -.45, 0, .06); g.box(-L / 2 - .05, L / 2 + .05, .45, .55, 0, .06); g.box(-L / 2, L / 2, -.05, .05, 1.88, 1.92)
    return [(g, M['pine'])]


def kitchen_range(M, mat='stainless'):
    g, d, k = K.Geo(), K.Geo(), K.Geo(); g.box(-.38, .38, -.32, .33, 0, .9); g.box(-.38, .38, .28, .33, .9, 1.02); d.box(-.31, .31, -.326, -.32, .16, .62); d.box(-.36, .36, -.3, .26, .9, .915)
    for sx in (-1, 1):
        for sy in (-1, 1): d.box(sx * .18 - .1, sx * .18 + .1, sy * .14 - .11, sy * .14 + .09, .915, .93)
    k.box(-.3, .3, -.35, -.335, .64, .66)
    for i in range(5): k.merge(O.cyl(.02, .025, 8), T((-.28 + i * .14, -.32, .78)) @ RX(math.pi / 2))
    return [(g, M[mat]), (d, M['dark_glass']), (k, M['chrome'])]


def microwave(M, mat='stainless'):
    g, d = K.Geo(), K.Geo(); g.merge(O.rounded_box(.5, .38, .29, .02, 2)); d.box(-.23, .11, -.194, -.19, .03, .26); g.box(.125, .14, -.2, -.19, .05, .24)
    return [(g, M[mat]), (d, M['dark_glass'])]


def dishwasher(M, mat='stainless'):
    g, d = K.Geo(), K.Geo(); g.box(-.3, .3, -.29, .3, .1, .85); g.box(-.28, .28, -.26, .28, 0, .1); d.box(-.3, .3, -.3, -.29, .74, .85); d.box(-.25, .25, -.33, -.31, .68, .7)
    for sx in (-1, 1): d.box(sx * .25 - .01, sx * .25 + .01, -.33, -.29, .68, .7)
    return [(g, M[mat]), (d, M['phone_dark'])]


def small_appliance(M, kind='coffee'):
    """A drip coffee maker, a toaster, or a kettle."""
    g, d = K.Geo(), K.Geo()
    if kind == 'toaster': g.merge(O.rounded_box(.28, .17, .19, .04, 3)); d.box(-.1, .1, -.05, -.02, .19, .192); d.box(-.1, .1, .02, .05, .19, .192); d.box(.14, .16, -.02, .02, .1, .13); return [(g, M['chrome']), (d, M['phone_dark'])]
    if kind == 'kettle': g.merge(K.lathe(P().to(.08, 0).to(.09, .02).to(.075, .17).to(.03, .2).to(0, .2), 14)); d.merge(O.tube([(.07, 0, .17), (.13, 0, .2), (.14, 0, .1), (.09, 0, .04)], [.01] * 4, 5)); d.merge(O.tube([(-.07, 0, .12), (-.12, 0, .17)], [.012, .008], 5)); return [(g, M['stainless']), (d, M['phone_dark'])]
    g.box(-.1, .1, -.08, .12, 0, .03); g.box(-.1, .1, .06, .12, .03, .3); g.box(-.1, .1, -.08, .12, .3, .36); d.merge(K.lathe(P().to(.06, 0).to(.07, .1).to(.045, .14).to(0, .14), 12), T((0, -.01, .03)))
    return [(g, M['lacquer_black']), (d, M['dark_glass'])]


def wine_rack(M):
    """A wooden rack with its bottles, and a glass decanter on top."""
    g, b, d = K.Geo(), K.Geo(), K.Geo()
    for i in range(4): g.box(-.3, .3, -.14, .14, i * .13, i * .13 + .012)
    for x in (-.3, -.1, .1, .3): g.box(x - .006, x + .006, -.14, .14, 0, .4)
    for r in range(3):
        for c_ in range(3): b.merge(K.lathe(P().to(.037, 0).up(.19).to(.014, .25).up(.05).to(0, .3), 10), T((-.2 + c_ * .2, .13, .055 + r * .13)) @ RX(math.pi / 2))
    d.merge(K.lathe(P().to(.07, 0).to(.085, .06).to(.02, .16).to(.025, .24).to(0, .24), 12), T((.12, 0, .402)))
    return [(g, M['pine']), (b, M['dark_glass']), (d, M['plastic_clear'])]


def cooler(M, mat='plastic_orange'):
    g, l = K.Geo(), K.Geo(); g.merge(O.rounded_box(.58, .34, .3, .04, 2)); l.merge(O.rounded_box(.6, .36, .07, .04, 2), T((0, 0, .3))); l.merge(O.tube([(-.2, 0, .37), (-.2, 0, .41), (.2, 0, .41), (.2, 0, .37)], [.012] * 4, 4))
    return [(g, M[mat]), (l, M['ceramic'])]


def dining_table(M, mat='wood_dark'):
    g = K.Geo(); g.box(-1.0, 1.0, -.5, .5, .72, .76); g.box(-.92, .92, -.42, .42, .64, .72); _legs(g, 2.0, 1.0, .72, .08, .09)
    return [(g, M[mat])]


# ------------------------------------------------------------------ sitting room
def sofa(M, mat='sofa_white'):
    """A three-seat sofa. White, cream, teal, blue, dark leather: the colours the photographs give."""
    g = K.Geo(); g.merge(O.rounded_box(2.0, .9, .36, .08, 3), T((0, 0, .06))); g.merge(O.rounded_box(2.0, .22, .44, .08, 3), T((0, .34, .42)))
    for sx in (-1, 1): g.merge(O.rounded_box(.22, .9, .26, .08, 3), T((sx * .89, 0, .42)))
    for i in (-1, 0, 1): g.merge(O.rounded_box(.5, .62, .12, .06, 3), T((i * .52, -.1, .42)))
    return [(g, M[mat])]


def side_table(M, mat='lacquer_white'):
    g = K.Geo(); g.merge(O.cyl(.24, .025, 18), T((0, 0, .53))); g.merge(O.cyl(.025, .5, 8), T((0, 0, .03))); g.merge(O.cyl(.15, .03, 14))
    return [(g, M[mat])]


def coffee_table(M, kind='wood'):
    g, t = K.Geo(), K.Geo()
    if kind == 'glass': _legs(g, 1.1, .6, .4, .03, .02); g.box(-.55, .55, -.3, -.27, .37, .4); g.box(-.55, .55, .27, .3, .37, .4); g.box(-.55, -.52, -.3, .3, .37, .4); g.box(.52, .55, -.3, .3, .37, .4); t.box(-.56, .56, -.31, .31, .4, .412); return [(g, M['chrome']), (t, M['glass'])]
    g.box(-.6, .6, -.3, .3, .36, .42); _legs(g, 1.2, .6, .36, .06, .05); g.box(-.52, .52, -.24, .24, .12, .14)
    return [(g, M['wicker' if kind == 'wicker' else 'wood_dark' if kind == 'dark' else 'wood_mid'])]


def ottoman(M, mat='sofa_dark'):
    g, l = K.Geo(), K.Geo(); g.merge(O.rounded_box(.52, .52, .32, .07, 3), T((0, 0, .08))); _legs(l, .52, .52, .08, .035, .06)
    return [(g, M[mat]), (l, M['wood_dark'])]


def vase(M, kind='dark'):
    g = K.Geo()
    if kind == 'urn': g.merge(K.lathe(P().to(.07, 0).to(.06, .04).to(.16, .22).to(.17, .34).to(.09, .46).to(.11, .52).to(.09, .52).to(.07, .46).to(0, .46), 14)); return [(g, M['ceramic'])]
    if kind == 'glass': g.merge(K.lathe(P().to(.05, 0).to(.06, .02).to(.045, .28).to(.06, .32).to(.05, .32).to(.038, .28).to(.05, .03).to(0, .03), 12)); return [(g, M['plastic_clear'])]
    g.merge(K.lathe(P().to(.06, 0).to(.07, .02).to(.13, .18).to(.11, .32).to(.05, .4).to(.065, .44).to(.05, .44).to(.04, .4).to(0, .4), 14))
    return [(g, M[dict(dark='vase_dark', blue='vase_blue', red='vase_red')[kind]])]


def candle(M, kind='candelabra'):
    """A brass candelabra with three white candles, a white candle in a glass jar, or a black lantern. None is lit."""
    g, w = K.Geo(), K.Geo()
    if kind == 'jar': g.merge(K.lathe(P().to(.045, 0).up(.11).to(.04, .11).to(.04, .008).to(0, .008), 12)); w.merge(O.cyl(.037, .07, 10), T((0, 0, .009))); return [(g, M['plastic_clear']), (w, M['cloth_white'])]
    if kind == 'lantern':
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * .07 - .006, sx * .07 + .006, sy * .07 - .006, sy * .07 + .006, 0, .24)
        g.box(-.08, .08, -.08, .08, 0, .012); g.merge(K.lathe(P(.0, .24).to(.1, .24).to(.02, .31).to(0, .31), 4), RZ(math.pi / 4)); g.merge(O.tube([(0, 0, .31), (0, 0, .36)], [.004, .004], 3)); w.merge(O.cyl(.025, .1, 8), T((0, 0, .012)))
        return [(g, M['lacquer_black']), (w, M['cloth_white'])]
    g.merge(K.lathe(P().to(.07, 0).to(.06, .02).to(.015, .05).to(.012, .26).to(.02, .28).to(0, .28), 10))
    for x in (-.11, 0, .11):
        if x: g.merge(O.tube([(0, 0, .2), (x * .6, 0, .17), (x, 0, .24)], [.006] * 3, 4))
        z = .28 if not x else .24; g.merge(O.cyl(.02, .015, 8), T((x, 0, z))); w.merge(O.cyl(.011, .16, 8), T((x, 0, z + .015)))
    return [(g, M['brass']), (w, M['cloth_white'])]


def mantel(M, mat='marble_white'):
    """A chimneypiece off its wall: two jambs, a lintel and a shelf. Back on y = 0."""
    g = K.Geo()
    for sx in (-1, 1): g.box(sx * .62 - .13, sx * .62 + .13, -.14, 0, 0, 1.05); g.box(sx * .62 - .15, sx * .62 + .15, -.16, 0, 0, .1)
    g.box(-.75, .75, -.14, 0, .88, 1.1); g.box(-.84, .84, -.22, 0, 1.1, 1.15); g.box(-.8, .8, -.18, 0, 1.06, 1.1)
    return [(g, M[mat])]


def speaker(M, kind='cabinet'):
    """A black speaker cabinet, or a soundbar."""
    g, c = K.Geo(), K.Geo()
    if kind == 'bar': g.merge(O.rounded_box(.9, .09, .075, .03, 3)); return [(g, M['lacquer_black'])]
    g.box(-.15, .15, -.14, .14, 0, .5); c.merge(O.cyl(.1, .008, 16), T((0, -.14, .18)) @ RX(math.pi / 2)); c.merge(O.cyl(.04, .008, 12), T((0, -.14, .38)) @ RX(math.pi / 2))
    return [(g, M['lacquer_black']), (c, M['plastic_orange' if kind == 'orange' else 'felt_dark'])]


def guitar(M):
    """A guitar as the photographs have it: hung on a wall. Back on y = 0, the body's centre at z = 0."""
    b, n = K.Geo(), K.Geo(); b.merge(O.loft([((0, 0, -.22), .02, .04), ((0, 0, -.16), .17, .045), ((0, 0, -.06), .19, .045), ((0, 0, .04), .12, .045), ((0, 0, .13), .145, .045), ((0, 0, .2), .11, .045), ((0, 0, .245), .02, .04)], 12), T((0, -.05, 0)))
    n.box(-.025, .025, -.07, -.045, .24, .72); n.box(-.035, .035, -.075, -.045, .72, .88); n.merge(O.cyl(.045, .004, 14), T((0, -.096, .0)) @ RX(math.pi / 2))
    return [(b, M['wood_mid']), (n, M['wood_dark'])]


def gong(M):
    """A gong hung by a rope in a wooden stand."""
    f, d, r = K.Geo(), K.Geo(), K.Geo()
    for sx in (-1, 1): f.box(sx * .5 - .03, sx * .5 + .03, -.03, .03, 0, 1.2); f.box(sx * .5 - .04, sx * .5 + .04, -.22, .22, 0, .05)
    f.box(-.56, .56, -.035, .035, 1.2, 1.26); d.merge(K.lathe(P().to(.36, 0).to(.38, .03).to(.36, .035).to(0, .012), 24), T((0, -.017, .66)) @ RX(-math.pi / 2))
    for sx in (-1, 1): r.merge(O.tube([(sx * .16, 0, 1.2), (sx * .13, 0, .99)], [.006, .006], 4))
    return [(f, M['wood_dark']), (d, M['bronze_gong']), (r, M['rope_grey'])]


def chess_table(M):
    """A small dark table with a chessboard set up for a game."""
    g, b, w, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(); g.box(-.32, .32, -.32, .32, .66, .7); _legs(g, .64, .64, .66, .04, .04); b.box(-.2, .2, -.2, .2, .7, .712)
    for i in range(8):
        for r, col in ((0, w), (1, w), (6, k), (7, k)): h = .028 if r in (1, 6) else .045; col.merge(O.cyl(.012, h, 6), T((-.175 + i * .05, -.175 + r * .05, .712)))
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 0: w.box(-.2 + i * .05, -.15 + i * .05, -.2 + j * .05, -.15 + j * .05, .712, .7125)
    return [(g, M['wood_dark']), (b, M['lacquer_black']), (w, M['ceramic']), (k, M['brass'])]


# ------------------------------------------------------------------ sundries
def storage_bin(M, kind='black'):
    """A plastic storage bin with its lid: black with a yellow lid, clear with a white lid, or white."""
    g, l = K.Geo(), K.Geo(); g.merge(K.lathe(P().to(.25, 0).to(.3, .32).to(0, .32), 4), Matrix.Diagonal((1.41, .94, 1, 1)) @ RZ(math.pi / 4)); l.merge(O.rounded_box(.66, .45, .035, .04, 2), T((0, 0, .32)))
    body, lid = dict(black=('lacquer_black', 'plastic_yellow'), clear=('plastic_clear', 'ceramic'), white=('ceramic', 'ceramic'))[kind]
    return [(g, M[body]), (l, M[lid])]


def crate(M, kind='wood'):
    """A slatted wooden crate, or a plastic one."""
    g = K.Geo()
    if kind == 'wood':
        for z in (.02, .13, .24): g.box(-.3, .3, -.2, -.185, z, z + .08); g.box(-.3, .3, .185, .2, z, z + .08); g.box(-.3, -.285, -.2, .2, z, z + .08); g.box(.285, .3, -.2, .2, z, z + .08)
        g.box(-.3, .3, -.2, .2, 0, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * .27 - .02, sx * .27 + .02, sy * .17 - .02, sy * .17 + .02, 0, .34)
        return [(g, M['pine'])]
    g.box(-.18, .18, -.18, .18, 0, .015)
    for z in (.015, .1, .19, .26): g.box(-.18, .18, -.18, -.168, z, z + .04); g.box(-.18, .18, .168, .18, z, z + .04); g.box(-.18, -.168, -.18, .18, z, z + .04); g.box(.168, .18, -.18, .18, z, z + .04)
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * .17 - .012, sx * .17 + .012, sy * .17 - .012, sy * .17 + .012, 0, .3)
    return [(g, M['plastic_red' if kind == 'red' else 'plastic_blue'])]


def cart(M, kind='utility'):
    """A metal cart with two shelves, a laundry cart with its white bag, a red hand truck, or a wooden dolly."""
    g, d, w = K.Geo(), K.Geo(), K.Geo()
    def casters(pts):
        for x, y in pts: w.merge(O.cyl(.04, .03, 8), T((x - .015, y, .04)) @ RY(math.pi / 2))
    if kind == 'dolly': g.box(-.38, .38, -.23, .23, .09, .12); g.box(-.38, .38, -.23, -.15, .12, .15); g.box(-.38, .38, .15, .23, .12, .15); casters([(sx * .3, sy * .17) for sx in (-1, 1) for sy in (-1, 1)]); return [(g, M['pine']), (w, M['phone_dark'])]
    if kind == 'hand_truck':
        for sx in (-1, 1): g.merge(O.tube([(sx * .17, .02, .1), (sx * .17, .1, 1.2)], [.014, .014], 5))
        g.merge(O.tube([(-.17, .1, 1.2), (0, .14, 1.3), (.17, .1, 1.2)], [.014] * 3, 5)); g.box(-.2, .2, -.22, .02, .0, .012)
        for z in (.4, .8): g.box(-.17, .17, .03, .07, z, z + .03)
        for sx in (-1, 1): w.merge(O.cyl(.1, .05, 12), T((sx * .23 - .025, .06, .1)) @ RY(math.pi / 2))
        return [(g, M['red']), (w, M['phone_dark'])]
    if kind == 'laundry':
        for sx in (-1, 1):
            for sy in (-1, 1): g.merge(O.tube([(sx * .3, sy * .2, .08), (sx * .34, sy * .24, .85)], [.01, .01], 4))
        for sy in (-1, 1): g.merge(O.tube([(-.34, sy * .24, .85), (.34, sy * .24, .85)], [.01, .01], 4))
        for sx in (-1, 1): g.merge(O.tube([(sx * .34, -.24, .85), (sx * .34, .24, .85)], [.01, .01], 4))
        d.merge(O.loft([((0, 0, .14), .26, .16), ((0, 0, .5), .31, .21), ((0, 0, .85), .33, .23)], 10)); casters([(sx * .3, sy * .2) for sx in (-1, 1) for sy in (-1, 1)])
        return [(g, M['chrome']), (d, M['cloth_white']), (w, M['phone_dark'])]
    for z in (.16, .78): g.box(-.4, .4, -.225, .225, z, z + .02); g.box(-.4, .4, -.225, -.21, z + .02, z + .06); g.box(-.4, .4, .21, .225, z + .02, z + .06)
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(O.tube([(sx * .38, sy * .205, .08), (sx * .38, sy * .205, .9)], [.011, .011], 4))
    g.merge(O.tube([(.38, -.205, .9), (.46, -.205, .95), (.46, .205, .95), (.38, .205, .9)], [.011] * 4, 4)); casters([(sx * .36, sy * .19) for sx in (-1, 1) for sy in (-1, 1)])
    return [(g, M['stainless']), (w, M['phone_dark'])]


def locker(M, mat='cab_grey'):
    """One locker of a bank: a tall steel door with vents and a keyhole."""
    g, d = K.Geo(), K.Geo(); g.box(-.19, .19, -.225, .225, 0, 1.8); d.box(-.175, .175, -.231, -.225, .03, 1.77)
    for i in range(5): d.box(-.1, .1, -.236, -.231, 1.5 + i * .04, 1.515 + i * .04)
    d.merge(O.cyl(.012, .01, 8), T((.13, -.231, .95)) @ RX(math.pi / 2))
    return [(g, M[mat]), (d, M[mat])]


def binoculars(M, kind='binoculars'):
    """A pair of black binoculars, or a brass telescope on a tripod."""
    g, d = K.Geo(), K.Geo()
    if kind == 'telescope':
        for i in range(3): a = i * math.tau / 3; g.merge(O.tube([(.35 * math.cos(a), .35 * math.sin(a), 0), (0, 0, 1.2)], [.012, .012], 4))
        d.merge(K.lathe(P().to(.035, 0).up(.5).to(.045, .52).up(.25).to(0, .77), 12), T((0, -.38, 1.14)) @ RX(math.radians(-80))); return [(g, M['wood_dark']), (d, M['brass'])]
    for sx in (-1, 1): g.merge(K.lathe(P().to(.022, 0).up(.05).to(.03, .07).up(.06).to(0, .13), 10), T((sx * .035, -.065, .03)) @ RX(-math.pi / 2))
    g.box(-.02, .02, -.02, .03, .02, .04)
    return [(g, M['lacquer_black'])]


def weights(M, kind='rack'):
    """A rack of dumbbells, or a stack of weight plates."""
    g, d = K.Geo(), K.Geo()
    if kind == 'plates':
        for i in range(6): d.merge(O.cyl(.19 - i * .015, .035, 16), T((0, 0, i * .036)))
        return [(d, M['lacquer_black'])]
    for sx in (-1, 1): g.merge(O.tube([(sx * .5, .22, 0), (sx * .5, -.05, .75)], [.02, .02], 4)); g.box(sx * .5 - .03, sx * .5 + .03, -.25, .25, 0, .04)
    for z, y in ((.3, .1), (.62, -.02)):
        g.box(-.5, .5, y - .1, y - .08, z, z + .02); g.box(-.5, .5, y + .08, y + .1, z, z + .02)
        for i in range(4):
            x = -.36 + i * .24; d.merge(O.cyl(.018, .2, 6), T((x, y - .1, z + .08)) @ RX(-math.pi / 2))
            for yy in (y - .1, y + .05): d.merge(O.cyl(.06, .05, 10), T((x, yy, z + .08)) @ RX(-math.pi / 2))
    return [(g, M['cab_grey']), (d, M['lacquer_black'])]


def yoga(M, kind='ball'):
    """A blue exercise ball, or a rolled mat standing on end."""
    g = K.Geo()
    if kind == 'ball':
        pr = P(0, 0)
        for i in range(1, 13): u = i * math.pi / 12; pr.to(.32 * math.sin(u), .32 - .32 * math.cos(u))
        g.merge(K.lathe(pr, 20)); return [(g, M['plastic_blue'])]
    g.merge(K.lathe(P().to(.075, 0).up(.61).to(.02, .61).to(.02, 0), 14))
    return [(g, M['plastic_blue'])]


def toy(M, kind='lion'):
    """A stuffed lion sitting on a gold tissue box, as four photographs show it; or a pink feather toy on a stick."""
    g, m, b = K.Geo(), K.Geo(), K.Geo()
    if kind == 'feather': b.merge(O.tube([(0, -.2, .006), (0, .2, .006)], [.004, .004], 4)); g.merge(O.loft([((0, .2, .008), .004, .004), ((0, .26, .012), .03, .01), ((0, .34, .012), .02, .008), ((0, .38, .01), .003, .003)], 6)); return [(b, M['lacquer_black']), (g, M['pink'])]
    b.merge(O.rounded_box(.26, .13, .09, .01, 2)); g.merge(O.loft([((0, 0, .09), .05, .045), ((0, 0, .13), .07, .06), ((0, 0, .2), .055, .05), ((0, 0, .23), .02, .02)], 10)); g.merge(O.loft([((0, -.025, .2), .02, .02), ((0, -.03, .24), .045, .042), ((0, -.03, .28), .03, .03), ((0, -.03, .295), .008, .008)], 10))
    m.merge(K.lathe(P(.03, 0).to(.06, .0).to(.065, .03).to(.03, .04), 12), T((0, 0, .215)) @ RX(math.radians(-12)))
    for sx in (-1, 1): g.merge(O.loft([((sx * .05, -.05, .09), .018, .025), ((sx * .05, -.07, .1), .018, .02)], 6))
    return [(b, M['gold_box']), (g, M['lion']), (m, M['mane'])]


def keypad(M):
    """An alarm panel: a keypad on a wall. Back on y = 0."""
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
    """One black handgun, lying flat, as one photograph shows it on a vanity."""
    g = K.Geo(); g.box(-.09, .09, 0, .035, 0, .028); g.box(.035, .08, -.085, 0, 0, .028)
    return [(g, M['lacquer_black'])]


def sign(M, kind='white'):
    """A sign on a wall: a white plate with a black border, a black plate, or a red and white one. Most of the photographs do not say what the sign says; these say nothing. Back on y = 0."""
    g, b = K.Geo(), K.Geo()
    if kind == 'black': g.box(-.15, .15, -.006, 0, 0, .1); return [(g, M['sign_black'])]
    if kind == 'red': g.box(-.2, .2, -.006, 0, 0, .28); b.box(-.2, .2, -.008, -.006, .2, .28); return [(g, M['sign_white']), (b, M['sign_red'])]
    g.box(-.14, .14, -.006, 0, 0, .2); b.box(-.15, .15, -.004, 0, -.01, .21)
    return [(g, M['sign_white']), (b, M['sign_black'])]


def paint_patch(M, w=1.9, h=1.05):
    """Where a mural was: a rectangle of fresh paint on the wall. Back on y = 0."""
    g = K.Geo(); g.box(-w / 2, w / 2, -.004, 0, 0, h)
    return [(g, M['fresh_paint'])]


def hook_rail(M, L=3.0):
    g = K.Geo(); g.box(-L / 2, L / 2, -.02, 0, -.04, .04)
    for i in range(int(L / .5)): g.merge(O.tube([(-L / 2 + .25 + i * .5, -.02, 0), (-L / 2 + .25 + i * .5, -.07, -.01), (-L / 2 + .25 + i * .5, -.07, .03)], [.006] * 3, 4))
    return [(g, M['pine'])]
