"""Refiner D's new builders, for works whose downloaded model showed the wrong thing: the refrigerators and the
washers and dryers. Modelled from what the search photographs and their descriptions show; clean appliances, no grime.
Builders return [(Geo, material)] in metres on z = 0, centred, front towards -y, like found.py.
"""
import math

from mathutils import Matrix

import kit as K
import objects as O
import soft as SF
import soft_d as SD

T = Matrix.Translation
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def _door(g, x0, x1, z0, z1, y, t=.045, r=.012):
    """A door or drawer front: a slab with rounded edges, its face at y - t."""
    g.merge(SF.cushion(x1 - x0, t, z1 - z0, r=r, n_in=2, n_arc=2), T(((x0 + x1) / 2, y - t / 2, z0)))


def _bar(h, L, z0, x, y, vertical=True, r=.012, stand=.045):
    """A long bar handle on two stand-offs, out towards -y."""
    g = K.Geo()
    if vertical:
        g.merge(O.cyl(r, L, 12), T((x, y - stand, z0)))
        for z in (z0 + .03, z0 + L - .03): g.merge(O.cyl(r * .7, stand, 10), T((x, y, z)) @ RX(math.pi / 2))
    else:
        g.merge(O.cyl(r, L, 12), T((x - L / 2, y - stand, z0)) @ RY(math.pi / 2))
        for xx in (x - L / 2 + .03, x + L / 2 - .03): g.merge(O.cyl(r * .7, stand, 10), T((xx, y, z0)) @ RX(math.pi / 2))
    return g


@O.variable(10)
def fridge(M):
    """A refrigerator as the kitchens have them (EFTA00000389, 709, 1255, 955, 1525, 1530, 2438, 2032): white top-freezers
    with two doors and vertical handles; stainless French-door fridges with a freezer drawer and long bar handles;
    a stainless built-in column with a grille at its top; a small white under-counter fridge; a stainless commercial
    reach-in; a dark grey French-door. All within 0.76 by 0.74 m, so the ranks of the Cold Storage still fit."""
    kind = K.pick('top', 'french', 'top', 'french', 'column', 'under', 'top', 'french', 'reachin', 'dark')
    body, door, hw, dark, grille = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    W, D = .76, .72
    if kind == 'top':
        H = K.pick(1.68, 1.7, 1.66) if K.VAR else 1.68; fz = H * .7
        body.merge(SF.cushion(W - .01, D - .05, H - .02, r=.02, n_in=2, n_arc=2), T((0, .025, .01)))
        dark.box(-W / 2 + .01, W / 2 - .01, -D / 2 + .02, -D / 2 + .03, .1, H - .01)
        _door(door, -W / 2, W / 2, .1, fz - .004, -D / 2 + .025); _door(door, -W / 2, W / 2, fz + .004, H, -D / 2 + .025)
        x = -W / 2 + .06; hw.merge(_bar(0, .5, fz - .56, x, -D / 2 - .02, r=.011, stand=.035)); hw.merge(_bar(0, .26, fz + .06, x, -D / 2 - .02, r=.011, stand=.035))
        grille.merge(SF.slats(W - .1, .05, 4, .006, .004), T((0, -D / 2 + .028, .05)))
        return [(body, SD.mat('enamel_white')), (door, SD.mat('enamel_white')), (hw, SD.mat('plastic_white')), (dark, SD.mat('plastic_grey')), (grille, SD.mat('plastic_grey'))]
    if kind in ('french', 'dark'):
        H = 1.78; dz = .62; fin = M['stainless'] if kind == 'french' else K.material('d_steel_graphite', (.2, .21, .22), .3, 1.0)
        body.merge(SF.cushion(W - .01, D - .06, H - .02, r=.02, n_in=2, n_arc=2), T((0, .03, .01)))
        dark.box(-W / 2 + .01, W / 2 - .01, -D / 2 + .03, -D / 2 + .035, .08, H - .01)
        _door(door, -W / 2, -.003, dz + .004, H, -D / 2 + .035, .05); _door(door, .003, W / 2, dz + .004, H, -D / 2 + .035, .05)
        _door(door, -W / 2, W / 2, .08, dz - .004, -D / 2 + .035, .07)
        for sx in (-1, 1): hw.merge(_bar(0, .62, dz + .3, sx * .05, -D / 2 - .015, r=.012))
        hw.merge(_bar(0, .5, dz - .1, 0, -D / 2 - .035, vertical=False, r=.012))
        dark.box(-.3, -.14, -D / 2 - .016, -D / 2 - .012, dz + .55, dz + .8)                              # the dispenser's dark recess
        grille.merge(SF.slats(W - .1, .045, 4, .006, .004), T((0, -D / 2 + .033, .04)))
        return [(body, fin), (door, fin), (hw, SD.mat('chrome')), (dark, SD.mat('plastic_black')), (grille, SD.mat('plastic_black'))]
    if kind == 'column':
        H, D = 2.1, .65
        body.merge(SF.cushion(W, D - .04, H, r=.008, n_in=2, n_arc=1), T((0, .02, 0)))
        _door(door, -W / 2 + .005, W / 2 - .005, .12, H - .25, -D / 2 + .02, .03, .006)
        grille.merge(SF.slats(W - .06, .18, 9, .008, .006), T((0, -D / 2 + .02, H - .14))); dark.box(-W / 2 + .02, W / 2 - .02, -D / 2 + .018, -D / 2 + .02, H - .235, H - .045)
        grille.merge(SF.slats(W - .06, .08, 4, .008, .006), T((0, -D / 2 + .02, .06)))
        hw.merge(_bar(0, 1.5, .3, W / 2 - .07, -D / 2 - .01, r=.013, stand=.05))
        return [(body, M['stainless']), (door, M['stainless']), (hw, SD.mat('chrome')), (dark, SD.mat('plastic_black')), (grille, M['stainless'])]
    if kind == 'under':
        W2, D2, H = .5, .55, .85
        body.merge(SF.cushion(W2, D2 - .03, H, r=.02, n_in=2, n_arc=2), T((0, .015, 0)))
        _door(door, -W2 / 2 + .005, W2 / 2 - .005, .07, H - .02, -D2 / 2 + .015, .04, .014)
        hw.merge(K.Geo().box(-W2 / 2 + .03, -W2 / 2 + .05, -D2 / 2 - .04, -D2 / 2 - .025, H - .3, H - .08))
        grille.merge(SF.slats(W2 - .06, .04, 3, .005, .004), T((0, -D2 / 2 + .013, .035)))
        return [(body, SD.mat('enamel_white')), (door, SD.mat('enamel_white')), (hw, SD.mat('plastic_grey')), (grille, SD.mat('plastic_grey'))]
    # a commercial reach-in: one solid stainless door, a louvred compressor box on top, the handle a long pull, on legs
    H, W2 = 2.0, .7
    body.merge(SF.cushion(W2, D - .03, H - .15 - .2, r=.008, n_in=2, n_arc=1), T((0, .015, .15)))
    body.merge(SF.cushion(W2, D - .03, .2, r=.008, n_in=2, n_arc=1), T((0, .015, H - .2)))
    grille.merge(SF.slats(W2 - .06, .14, 7, .008, .006), T((0, -D / 2 + .015, H - .1)))
    _door(door, -W2 / 2 + .02, W2 / 2 - .02, .18, H - .23, -D / 2 + .015, .04, .006)
    hw.merge(_bar(0, .5, 1.0, W2 / 2 - .07, -D / 2 - .02, r=.012, stand=.04))
    for sx in (-1, 1):
        for sy in (-1, 1): hw.merge(K.lathe(P().to(.022, 0).to(.018, .03).up(.12).to(0, .15), 12), T((sx * (W2 / 2 - .05), sy * (D / 2 - .06), 0)))
    hw.merge(K.Geo().box(-.05, .05, -D / 2 - .006, -D / 2 + .01, H - .3, H - .25))
    return [(body, M['stainless']), (door, M['stainless']), (hw, SD.mat('chrome')), (grille, M['stainless'])]


def washer(M, kind='front'):
    """A washer or dryer as the laundries have them (EFTA00001285, 2130, 1287, 1718, 733): a white top-loader with its
    lid and the control console at the back; a white front-loader, its round door black glass in a chrome ring, its
    panel of dials; a white dryer with a smaller solid door and lint panel; a stainless commercial stack, two round
    doors one over the other. Clean white enamel throughout."""
    g, d, ch, dk, k = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo()
    W, D = .69, .7
    if kind == 'top':
        H = .92
        g.merge(SF.cushion(W, D, H, r=.015, n_in=2, n_arc=2))
        d.merge(SF.cushion(W - .04, D - .2, .02, r=.008, n_in=2, n_arc=1), T((0, -.07, H)))                 # the lid
        d.box(-.12, .12, -D / 2 + .01, -D / 2 + .03, H + .005, H + .02)
        g.merge(SF.cushion(W, .12, .15, r=.02, n_in=2, n_arc=2), T((0, D / 2 - .06, H)))                   # console at the back
        dk.box(-.09, .09, D / 2 - .125, D / 2 - .118, H + .05, H + .12)
        for x in (-.24, -.16, .2): k.merge(SF.knob(.02, .022), T((x, D / 2 - .118, H + .085)))
        return [(g, SD.mat('enamel_white')), (d, SD.mat('enamel_white')), (dk, SD.mat('plastic_black')), (k, SD.mat('chrome'))]
    if kind == 'commercial':
        H, W = 1.86, .72
        g.merge(SF.cushion(W, D, H, r=.01, n_in=2, n_arc=1)); g.box(-W / 2 + .01, W / 2 - .01, -D / 2 - .004, -D / 2, 1.62, 1.8)
        for z in (.55, 1.25):
            ch.merge(K.Geo().merge(K.lathe(P(.2, 0).to(.25, .01).up(.03).to(.2, .045).to(.2, .0001), 36), T((0, -D / 2, z)) @ RX(math.pi / 2)))
            dk.merge(K.Geo().merge(K.lathe(P().to(.2, 0).to(.19, .02).to(0, .025), 36), T((0, -D / 2 - .02, z)) @ RX(math.pi / 2)))
            d.merge(K.Geo().merge(K.lathe(P().to(.2, 0).to(0, 0), 36), T((0, -D / 2 - .019, z)) @ RX(math.pi / 2)))
        dk.box(-.25, .25, -D / 2 - .008, -D / 2 - .004, 1.66, 1.76)
        for x in (.27,): k.box(x - .02, x + .02, -D / 2 - .03, -D / 2, 1.16, 1.34); k.box(x - .02, x + .02, -D / 2 - .03, -D / 2, .46, .64)
        return [(g, M['stainless']), (ch, SD.mat('chrome')), (dk, SD.mat('glass_smoke')), (k, SD.mat('chrome')), (d, SD.mat('plastic_black'))]
    H = .86
    g.merge(SF.cushion(W, D, H, r=.02, n_in=2, n_arc=2))
    g.box(-W / 2 + .01, W / 2 - .01, -D / 2 - .004, -D / 2 + .01, H - .14, H - .02)                        # control panel
    dk.box(-.05, .1, -D / 2 - .006, -D / 2 - .002, H - .11, H - .06)
    k.merge(SF.knob(.03, .025), T((.2, -D / 2 - .004, H - .08))); k.merge(SF.knob(.012, .012), T((-.2, -D / 2 - .004, H - .08)))
    dk.box(-W / 2 + .03, -W / 2 + .2, -D / 2 - .006, -D / 2 - .002, H - .1, H - .065)                       # detergent drawer's face
    zc = .44; R = .2 if kind == 'front' else .19
    ring = P(R - .03, 0).to(R + .02, .008).up(.03).to(R - .03, .05).to(R - .03, .0001) if kind == 'front' else P().to(R, 0).to(R + .02, .008).up(.03).to(R - .03, .05).to(0, .05)
    ch.merge(K.Geo().merge(K.lathe(ring, 36), T((0, -D / 2, zc)) @ RX(math.pi / 2)))
    if kind == 'front':
        dk.merge(K.Geo().merge(K.lathe(P().to(R - .02, 0).to(R - .045, .03).to(0, .045), 36), T((0, -D / 2 - .02, zc)) @ RX(math.pi / 2)))
        drum = K.Geo().merge(K.lathe(P().to(R - .032, 0).to(R - .06, .004).to(0, .004), 36), T((0, -D / 2 - .0205, zc)) @ RX(math.pi / 2))
    else: d.merge(K.Geo().merge(K.lathe(P().to(R - .02, 0).to(R - .03, .025).to(0, .03), 36), T((0, -D / 2 - .02, zc)) @ RX(math.pi / 2)))
    d.box(-W / 2 + .05, -W / 2 + .2, -D / 2 - .004, -D / 2, .05, .12)                                     # filter or lint panel
    out = [(g, SD.mat('enamel_white')), (ch, SD.mat('chrome') if kind == 'front' else SD.mat('plastic_white')), (dk, SD.mat('glass_smoke') if kind == 'front' else SD.mat('plastic_black')), (d, SD.mat('enamel_white')), (k, SD.mat('plastic_grey'))]
    return out + ([(drum, SD.mat('plastic_black'))] if kind == 'front' else [])
