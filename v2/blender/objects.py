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


def towel_stack(M, n=8):
    g = K.Geo()
    for i in range(n): g.merge(rounded_box(.34, .26, .034, .016, 4), T((0, 0, i * .035)) @ RZ(.02 * math.sin(i * 2.1)))
    return [(g, M['towel'])]


def massage_table(M):
    top = rounded_box(.72, 1.85, .075, .1, 6); legs = K.Geo(); pad = K.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1): legs.box(sx * .3 - .02, sx * .3 + .02, sy * .78 - .02, sy * .78 + .02, 0, .68)
    legs.box(-.3, .3, -.79, -.77, .25, .28); legs.box(-.3, .3, .77, .79, .25, .28)
    pad.merge(top, T((0, 0, .68))); head = K.lathe(K.Profile(.07, 0).to(.14, 0).ovolo(.01, .03).up(.02).to(.075, .06).to(.07, 0), 20); pad.merge(head, T((0, 1.08, .7)))
    sheet = K.Geo().merge(rounded_box(.73, 1.5, .012, .1, 6), T((0, -.15, .755)))
    return [(legs, M['wood']), (pad, M['vinyl']), (sheet, M['linen'])]


def dental_chair(M):
    """The dental chair with its lamp arm, from EFTA01340956: tan upholstery, white pedestal, articulated light."""
    up, base, arm, lamp = K.Geo(), K.Geo(), K.Geo(), K.Geo()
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
    return [(up, M['leather_tan']), (base, M['white_enamel']), (arm, M['white_enamel']), (lamp, M['white_enamel']), (K.Geo().merge(glow, T((.25, .05, 1.72)) @ RX(math.radians(-25))), K.material('exam_light', (1, 1, 1), .3, emit=(1, .97, .9), emit_strength=30))]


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
