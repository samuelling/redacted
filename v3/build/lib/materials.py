"""Every surface in the piece, once: how it looks in the viewer and how it treats light in the baker.

tex: a scan in v3/tex; tile: metres it covers; tint: multiplies its colour; rough: multiplies its roughness; metal 0-1;
nrm: depth of its relief; coat: a clear polish over it; emit: glow (rgb, same scale as light on a white wall);
trans: share of light that comes out of the far side (paper, shades, sheers); flags as in bake.cpp.
"""
import json, pathlib
MEANS = {}
def means(path): MEANS.update(json.load(open(path)))
MATS = {}
def M(name, tex=None, tile=1.0, tint=(1, 1, 1), rough=1.0, metal=0.0, nrm=1.0, coat=0.0, emit=None, trans=0.0, flags=0, **k):
    MATS[name] = dict(tex=tex, tile=tile, tint=list(tint), rough=rough, metal=metal, nrm=nrm, coat=coat, emit=list(emit) if emit else None, trans=trans, flags=flags, **k)

# the house
M('plaster', 'stucco', 1.6, (.98, .955, .90), .95, nrm=.22)
M('plaster_white', 'plaster', 2.4, (.97, .955, .92), .95, nrm=.3)
M('trim', 'stucco', 1.2, (.98, .97, .94), .55, nrm=.12)               # painted woodwork
M('ceiling', 'stucco', 2.6, (.98, .965, .93), 1.0, nrm=.15)
M('marble', 'marble', 2.0, (.95, .93, .9), .55, nrm=.2, coat=.6)
M('marble_pink', 'pinkmarble', 1.6, (.86, .74, .68), .5, nrm=.2, coat=.6)
M('marble_floor', 'marble', 2.3, (.93, .91, .87), .32, nrm=.15, coat=1.0, floor=1)
M('marble_floor2', 'pinkmarble', 1.7, (.72, .66, .63), .34, nrm=.15, coat=1.0, floor=1)
M('marble_black', 'blackmarble', 1.4, (.8, .8, .8), .3, nrm=.2, coat=1.0)
M('parquet', 'parquet', 1.7, (.80, .66, .54), .62, nrm=.5, coat=.7, floor=1)
M('parquet2', 'parquet2', 2.2, (.92, .80, .68), .6, nrm=.5, coat=.7, floor=1)
M('mahogany', 'mahogany', 1.1, (.34, .19, .155), .55, nrm=.35, coat=.8)
M('walnut', 'walnut', .9, (.36, .27, .22), .6, nrm=.4, coat=.5)
M('oak', 'oak', 1.4, (.8, .72, .6), .8, nrm=.6)
M('gold', None, 1, (1.0, .72, .32), .30, 1.0, nrm=0, gild=1)
M('gold_dull', None, 1, (.85, .60, .28), .5, 1.0, nrm=0, gild=1)
M('brass', None, 1, (.90, .68, .36), .26, 1.0)
M('bronze', None, 1, (.36, .25, .16), .42, 1.0)
M('iron', None, 1, (.045, .043, .04), .5, .4)
M('chrome', None, 1, (.82, .83, .84), .12, 1.0)
M('steel', 'metal', 1.0, (.62, .63, .64), .36, 1.0, nrm=0)
M('red_carpet', 'velvet', .8, (.42, .026, .03), 1.0, nrm=.8, sheen=.6)
M('gold_border', 'velvet', .8, (.62, .40, .10), 1.0, nrm=.8, sheen=.4)
M('red_silk', 'damask', 1.5, (.52, .035, .04), .62, nrm=.7, sheen=.5)
M('green_silk', 'damask', 1.5, (.07, .22, .11), .62, nrm=.7, sheen=.5)
M('blue_silk', 'damask', 1.5, (.05, .10, .32), .62, nrm=.7, sheen=.5)
M('gold_silk', 'damask', 1.5, (.72, .52, .22), .58, nrm=.7, sheen=.5)
M('drape_red', 'velvet', .9, (.40, .018, .02), .9, nrm=.6, trans=.06, sheen=.7)
M('drape_lined', 'velvet', .9, (.40, .018, .02), .9, nrm=.6, sheen=.7)                 # the same, each side of the cloth a face of its own
M('drape_gold', 'damask', 1.1, (.68, .47, .17), .6, nrm=.6, trans=.1, sheen=.5)
M('drape_blue', 'velvet', .9, (.04, .075, .24), .9, nrm=.6, trans=.06, sheen=.7)
M('drape_green', 'velvet', .9, (.04, .15, .07), .9, nrm=.6, trans=.06, sheen=.7)
M('sheer', 'poplin', .7, (.93, .93, .9), .9, nrm=.4, trans=.55)
M('crystal', None, 1, (.9, .93, .96), .04, 0, flags=1, crystal=1)
M('glass', None, 1, (.75, .82, .85), .03, 0, flags=1, glass=1)
M('stemware', None, 1, (.92, .94, .96), .04, 0, flags=1, ware=1, two=1)                # to drink from: one sees through it
M('mirror', None, 1, (.86, .87, .86), .03, 1.0)
M('night', None, 1, (.01, .012, .02), .05, 0, emit=(.014, .021, .040), flags=1)          # a window from inside, at night
M('candle', None, 1, (.9, .87, .78), .6, 0, emit=(.9, .5, .2), flags=2)
M('flame', None, 1, (1, .8, .5), 1, 0, emit=(26, 12, 3.6), flags=3)
M('bulb', None, 1, (1, .9, .7), 1, 0, emit=(16, 10.5, 5.2), flags=3)
M('shade', 'linen', .5, (.96, .90, .78), .9, nrm=.3, emit=(2.4, 1.62, .86), trans=.5, flags=3)
M('tube_light', None, 1, (1, 1, 1), 1, 0, emit=(7.5, 8.2, 8.4), flags=3)
# cloth and soft things
M('linen_white', 'linen', .6, (.95, .94, .91), 1.0, nrm=.6, sheen=.3)
M('sheet', 'poplin', .7, (.955, .95, .935), .95, nrm=.5, sheen=.25)
M('towel', 'terry', .42, (.95, .945, .925), 1.0, nrm=1.3, sheen=.5)
M('towel_blue', 'terry', .42, (.26, .40, .62), 1.0, nrm=1.3, sheen=.5)
M('shag_yellow', 'shag', .55, (.86, .62, .12), 1.0, nrm=1.6, sheen=.4)
M('carpet_beige', 'carpet', 1.1, (.78, .68, .54), 1.0, nrm=.7, sheen=.3)
M('carpet_grey', 'carpet', 1.1, (.42, .41, .40), 1.0, nrm=.7, sheen=.2)
M('vinyl_white', 'leather', .5, (.92, .91, .87), .5, nrm=.5, coat=.3)
M('vinyl_orange', 'leather', .5, (.90, .36, .08), .45, nrm=.5, coat=.35)
M('vinyl_black', 'leather', .5, (.035, .035, .037), .5, nrm=.5, coat=.3)
M('vinyl_blue', 'leather', .5, (.42, .60, .72), .5, nrm=.5, coat=.3)
M('leather_red', 'leather', .5, (.42, .03, .03), .5, nrm=.6, coat=.3)
# made things
M('plastic_white', None, 1, (.86, .86, .84), .38)
M('plastic_grey', None, 1, (.40, .41, .42), .45)
M('plastic_black', None, 1, (.022, .022, .024), .38)
M('screen_off', None, 1, (.008, .009, .012), .08)
M('paper', None, 1, (.90, .89, .85), .9, trans=.35)
M('card', None, 1, (.52, .37, .23), .92)
M('enamel_white', None, 1, (.90, .90, .88), .16, coat=1.0)
M('porcelain', None, 1, (.92, .92, .90), .12, coat=1.0)
M('concrete', 'concrete2', 2.6, (.95, .97, 1.0), 1.0, nrm=.8)
M('concrete_wet', 'concrete', 2.6, (.6, .62, .66), .45, nrm=.6, coat=.5, floor=1)
M('plywood', 'plywood', 1.4, (.95, .85, .7), .9, nrm=.5)
M('rusty', 'rust', 1.3, (.7, .5, .4), .9, .3)
M('steel_red', 'rust', 2.0, (.36, .10, .06), .8, .1, nrm=.5)
M('limestone', 'stucco', 1.8, (.93, .915, .87), .85, nrm=.6)               # the house's painted sandstone, outside
M('asphalt', 'asphalt', 2.4, (.8, .8, .83), 1.0, nrm=.9)
M('grass', 'grass', 2.2, (.42, .5, .3), 1.0, nrm=1.0)
M('linoleum', 'linoleum', 1.0, (.80, .79, .74), .35, nrm=.15, coat=.6, floor=1)
M('tiles', 'tiles', 1.4, (.95, .97, .97), .4, nrm=.6, coat=.5)
M('paperfield', None, 1, (.72, .71, .68), .85)
M('window_lit', None, 1, (.9, .8, .6), .5, 0, emit=(1.7, 1.08, .52), flags=2)
M('window_dim', None, 1, (.9, .8, .6), .5, 0, emit=(.20, .13, .07), flags=2)
M('roof', 'concrete2', 2.0, (.32, .33, .34), .9)
M('bark', 'bark', 1.2, (.55, .5, .46), 1.0)
M('ceiling2', 'stucco', 3.0, (.98, .965, .93), 1.0, nrm=.15)
M('void', None, 1, (0, 0, 0), 1, void=1)


def bake_values(name):
    m = MATS[name]; a = MEANS.get(m['tex'], [1, 1, 1]) if m['tex'] else [1, 1, 1]; alb = [min(.92, x * t) for x, t in zip(a, m['tint'])]
    if m['metal'] > .5: alb = [x * .75 for x in alb]
    alb = BAKE.get(name, alb)
    return alb, m['emit'] or [0, 0, 0], m['trans'], m['flags']


def runtime(used):
    return {k: {a: b for a, b in MATS[k].items() if b not in (None, 0, 0.0) or a in ('rough',)} for k in sorted(used)}
M('page', None, 1, (.93, .92, .885), .85, trans=.35, uv=1)
M('boxcard', None, 1, (.72, .70, .66), .9)
M('boxcard2', None, 1, (.50, .36, .23), .92)
M('label', None, 1, (.02, .02, .02), .6)
M('cream_silk', 'damask', 1.1, (1.0, .93, .78), .7, nrm=.45, sheen=.2)
M('pink_wall', 'stucco', 1.4, (.93, .70, .655), .95, nrm=.2)
M('drape_pink', 'velvet', .9, (1.25, .80, .72), .95, nrm=.5, trans=.08, sheen=.5)
M('tissue', None, 1, (.93, .93, .93), .9, trans=.45)
M('tissuebox', None, 1, (.62, .74, .84), .7)
M('led', None, 1, (1, .1, .08), 1, 0, emit=(7, .10, .05), flags=2)
M('clockface', None, 1, (.90, .89, .84), .3, coat=.5)
M('oil', None, 1, (.62, .42, .14), .1, coat=1.0)
M('mask', None, 1, (.86, .84, .80), .42, coat=.4)
M('crt', None, 1, (.52, .50, .45), .5)
M('crt_dark', None, 1, (.06, .06, .065), .45)
M('bluescreen', None, 1, (.02, .02, .03), .1, 0, emit=(.05, .22, 1.25), coat=.6)
M('nvscreen', None, 1, (.02, .02, .03), .1, 0, emit=(.10, .62, .24), coat=.6)
M('clockscreen', None, 1, (.02, .02, .03), .1, 0, emit=(.10, .10, .11), coat=.6)
M('safelight', None, 1, (1, .1, .05), 1, 0, emit=(9, .25, .06), flags=3)
M('ledfloat', None, 1, (1, .1, .08), 1, 0, emit=(9, .12, .06), flags=2)
M('brick', 'brick', 1.2, (.72, .42, .34), 1.0, nrm=1.1)
M('soil', 'soil', 3.2, (.44, .39, .35), 1.0, nrm=1.2)
M('mud', 'mud', 2.6, (.43, .40, .39), .85, nrm=1.5, breakup=1)                                     # trodden wet earth
M('strike', None, 1, (.0016, .0016, .0016), .62)                                            # a name struck out
M('cabin', None, 1, (.02, .018, .015), .12, coat=1.0, emit=(.052, .034, .017), flags=2)       # somebody is waiting in it
M('crane_paint', None, 1, (.52, .52, .49), .42, coat=.45)                                   # off-white, so that the only gold in the sky is the dome
M('beacon', None, 1, (.9, .06, .03), .5, 0, emit=(7.5, .32, .12), flags=2)                  # for whoever is flying
M('tracks', 'tracks', 7.0, (.72, .69, .58), .75, nrm=1.3, uv=1)                             # what the trucks leave
M('scrim', 'poplin', .7, (.018, .018, .019), 1.0, nrm=.6, two=1)                                 # the black cloth on a site fence
M('stock', 'atlas', None, (1, 1, 1), .62, uv=1, atlas=1)
M('stockv', None, 1, (1, 1, 1), .7)
MEANS['atlas'] = [.42, .38, .34]; BAKE = dict(zuber=[.42, .44, .36], photo=[.26, .23, .19], slip=[.84, .54, .58])

M('zuber', None, 1, (1, 1, 1), .92, uv=1)
M('photo', None, 1, (1.0, 1.0, 1.0), .5, coat=.5, uv=1)
M('slip', None, 1, (1, 1, 1), .92, trans=.3, uv=1)
M('frame_black', None, 1, (.030, .028, .026), .42, coat=.3)
M('phone_body', None, 1, (.76, .73, .64), .40)
M('phone_key', None, 1, (.90, .885, .84), .5)
M('ledblink', None, 1, (1, .1, .08), 1, 0, emit=(14, .22, .08), flags=2)
M('washer_glass', None, 1, (.5, .55, .6), .05, coat=1.0)
M('washer_light', None, 1, (1, 1, 1), 1, 0, emit=(5.2, 5.8, 6.4), flags=3)
M('towel_warm', 'terry', .42, (.97, .955, .91), 1.0, nrm=1.3, sheen=.5)
M('blackfield', None, 1, (.10, .10, .10), .85)
M('slipwall', 'stucco', 1.2, (.98, .74, .77), .95, nrm=.2)
M('tube_dim', None, 1, (1, 1, 1), 1, 0, emit=(2.6, 2.45, 2.2), flags=3)
