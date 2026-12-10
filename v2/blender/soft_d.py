"""Refiner D's shared parts and materials: the pattern textures of tex_d.py as materials, and small made parts that
several of D's builders use (a fringe, a woven band, a trigger sprayer's head, a ribbed band, a wood hanger).
Everything in metres, z up, front towards -y, like soft.py.
"""
import math

from mathutils import Matrix, Vector

import kit as K

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


# ------------------------------------------------------------------ materials
def mat(name):
    """A material by name; made once. Patterned ones read tex_d.py's textures (site/tex/d_*)."""
    S = dict(
        wicker=lambda: K.material('d_wicker', (.56, .38, .19), .75, tex='d_wicker', tex_scale=.16, neutral=True, bump=.9),
        wicker_dark=lambda: K.material('d_wicker_dark', (.38, .24, .12), .75, tex='d_wicker', tex_scale=.16, neutral=True, bump=.9),
        wicker_white=lambda: K.material('d_wicker_white', (.86, .84, .78), .75, tex='d_wicker', tex_scale=.16, neutral=True, bump=.9),
        rattan=lambda: K.material('d_rattan', (.66, .5, .3), .7, tex='d_wicker', tex_scale=.26, neutral=True, bump=1.0),
        wicker_orange=lambda: K.material('d_wicker_orange', (.66, .36, .14), .75, tex='d_wicker', tex_scale=.12, neutral=True, bump=.9),
        sisal=lambda: K.material('d_sisal', (.62, .48, .28), .9, tex='d_sisal', tex_scale=.35, neutral=True, bump=1.0),
        marble=lambda: K.material('d_marble_white', tex='d_marble_white', tex_scale=1.1, rough=.15),
        porcelain=lambda: K.material('d_porcelain', tex='d_porcelain_blue', tex_scale=.3, rough=.12),
        majolica=lambda: K.material('d_majolica', tex='d_majolica', tex_scale=.45, rough=.2),
        leopard=lambda: K.material('d_leopard', tex='d_leopard', tex_scale=.6, rough=.8),
        paisley=lambda: K.material('d_paisley', tex='d_paisley', tex_scale=.45, rough=.75),
        paisley_purple=lambda: K.material('d_paisley_purple', tex='d_paisley_purple', tex_scale=.45, rough=.75),
        robe_navy=lambda: K.material('d_robe_navy', tex='d_robe_navy', tex_scale=.4, rough=.45),
        stripe_blue=lambda: K.material('d_stripe_blue', tex='d_stripe_blue', tex_scale=.13, rough=.85),
        damask_green=lambda: K.material('d_damask_green', tex='d_damask_green', tex_scale=.1, rough=.8),
        plaid=lambda: K.material('d_plaid', tex='d_throw_plaid', tex_scale=.45, rough=.9),
        satin_red=lambda: K.material('d_satin_red', (.55, .03, .05), .25),
        cloth_orange=lambda: K.material('d_cloth_orange', (.8, .32, .06), .85, tex='rough_linen', tex_scale=.35, neutral=True, bump=.5),
        cloth_mustard=lambda: K.material('d_cloth_mustard', (.76, .56, .12), .85, tex='rough_linen', tex_scale=.35, neutral=True, bump=.5),
        cloth_olive=lambda: K.material('d_cloth_olive', (.3, .32, .14), .85, tex='rough_linen', tex_scale=.35, neutral=True, bump=.5),
        terry_white=lambda: K.material('d_terry_white', (.9, .89, .86), .95, tex='terry_cloth', tex_scale=.2, neutral=True, bump=.9),
        glass=lambda: K.material('d_glass', (.86, .93, .92), .04, alpha=.22, spec=.9),
        glass_edge=lambda: K.material('d_glass_edge', (.35, .62, .55), .05, alpha=.75, spec=.9),
        glass_green=lambda: K.material('d_glass_green', (.18, .45, .2), .05, alpha=.55, spec=.9),
        glass_blue=lambda: K.material('d_glass_blue', (.15, .35, .75), .05, alpha=.4, spec=.9),
        glass_smoke=lambda: K.material('d_glass_smoke', (.05, .05, .06), .05, alpha=.72, spec=.9),
        pet_blue=lambda: K.material('d_pet_blue', (.25, .5, .85), .08, alpha=.45, spec=.9),
        liquid_pink=lambda: K.material('d_liquid_pink', (.9, .35, .55), .1, alpha=.8),
        liquid_blue=lambda: K.material('d_liquid_blue', (.1, .45, .9), .1, alpha=.8),
        liquid_yellow=lambda: K.material('d_liquid_yellow', (.95, .78, .1), .1, alpha=.8),
        liquid_green=lambda: K.material('d_liquid_green', (.2, .7, .25), .1, alpha=.8),
        gold=lambda: K.material('d_gold', (.95, .74, .32), .22, 1.0),
        gilt=lambda: K.material('d_gilt', (.86, .64, .27), .3, 1.0),
        silver=lambda: K.material('d_silver', (.85, .86, .87), .18, 1.0),
        chrome=lambda: K.material('d_chrome', (.8, .81, .83), .1, 1.0),
        brushed=lambda: K.material('d_brushed_steel', (.7, .71, .72), .3, 1.0),
        copper=lambda: K.material('d_copper', (.85, .45, .25), .25, 1.0),
        enamel_white=lambda: K.material('d_enamel_white', (.9, .9, .88), .18),
        enamel_grey=lambda: K.material('d_enamel_grey', (.25, .26, .27), .25),
        putty=lambda: K.material('d_putty_grey', (.26, .26, .25), .4),
        beige=lambda: K.material('d_beige_enamel', (.78, .72, .6), .4),
        plastic_white=lambda: K.material('d_plastic_white', (.9, .9, .88), .35),
        plastic_black=lambda: K.material('d_plastic_black', (.035, .035, .04), .45),
        plastic_grey=lambda: K.material('d_plastic_grey', (.45, .46, .47), .4),
        rubber=lambda: K.material('d_rubber', (.02, .02, .02), .75),
        plastic_red=lambda: K.material('d_plastic_red', (.7, .06, .05), .3),
        plastic_orange=lambda: K.material('d_plastic_orange', (.92, .4, .05), .35),
        plastic_blue=lambda: K.material('d_plastic_blue', (.08, .3, .75), .3),
        plastic_purple=lambda: K.material('d_plastic_purple', (.42, .2, .62), .3),
        plastic_yellow=lambda: K.material('d_plastic_yellow', (.92, .75, .08), .35),
        hdpe_blue=lambda: K.material('d_hdpe_blue', (.06, .25, .62), .45),
        hdpe_black=lambda: K.material('d_hdpe_black', (.04, .04, .045), .5),
        steel_red=lambda: K.material('d_steel_red', (.6, .05, .04), .35, .3),
        steel_dark=lambda: K.material('d_steel_dark', (.12, .12, .13), .4, .6),
        black_iron=lambda: K.material('d_black_iron', (.04, .04, .04), .6, .5),
        soot=lambda: K.material('d_soot', (.025, .022, .02), .95),
        firebrick=lambda: K.material('d_firebrick', (.07, .04, .03), .95),
        walnut=lambda: K.material('d_walnut', tex='walnut_veneer_02', tex_scale=1.0, tint=(.55, .42, .32), rough=.4, bump=.25),
        honey_oak=lambda: K.material('d_honey_oak', tex='oak_veneer_01', tex_scale=.9, tint=(1.0, .78, .5), rough=.4, bump=.3),
        teak=lambda: K.material('d_teak', tex='oak_veneer_01', tex_scale=.9, tint=(.95, .75, .5), rough=.55, bump=.3),
        slab=lambda: K.material('d_slab', tex='fine_grained_wood', tex_scale=.7, tint=(.9, .68, .45), rough=.6, bump=.5),
        bark=lambda: K.material('d_bark', tex='bark_brown_02', tex_scale=.4, rough=.95),
        bamboo=lambda: K.material('d_bamboo', (.42, .24, .12), .45),
        kraft=lambda: K.material('d_kraft', (.66, .5, .3), .85, tex='kraft', tex_scale=.5, neutral=True, bump=.35),
        tape=lambda: K.material('d_tape', (.72, .58, .36), .25, alpha=.85),
        manila=lambda: K.material('d_manila', (.9, .78, .52), .75),
        pressboard=lambda: K.material('d_pressboard', (.36, .55, .42), .8),
        label=lambda: K.material('d_label', (.95, .95, .93), .7),
        leather_red=lambda: K.material('d_leather_oxblood', (.26, .025, .03), .38, tex='fabric_leather_02', tex_scale=.45, neutral=True, bump=.4),
        vinyl_white=lambda: K.material('d_vinyl_white', (.9, .9, .87), .35),
        vinyl_yellow=lambda: K.material('d_vinyl_yellow', (.82, .5, .02), .35),
        vinyl_orange=lambda: K.material('d_vinyl_orange', (.86, .33, .05), .35),
        vinyl_lightblue=lambda: K.material('d_vinyl_lightblue', (.45, .66, .82), .38),
        fur_grey=lambda: K.material('d_fur_grey', (.42, .42, .43), .95, tex='caban', tex_scale=.05, neutral=True, bump=1.0, spec=.2),
        fur_black=lambda: K.material('d_fur_black', (.05, .05, .055), .95, tex='caban', tex_scale=.05, neutral=True, bump=1.0, spec=.2),
        fur_white=lambda: K.material('d_fur_white', (.8, .79, .76), .95, tex='caban', tex_scale=.05, neutral=True, bump=1.0, spec=.2),
        plush=lambda: K.material('d_plush_cream', (.8, .68, .46), .95, tex='caban', tex_scale=.08, neutral=True, bump=.8, spec=.2),
        plush_mane=lambda: K.material('d_plush_mane', (.45, .26, .09), .98, tex='caban', tex_scale=.05, neutral=True, bump=1.0, spec=.2),
        feather_pink=lambda: K.material('d_feather_pink', (.95, .5, .68), .95, spec=.2),
        screen_lit=lambda: K.material('d_screen_lit', (.1, .12, .14), .2, emit=(.5, .66, 1.0), emit_strength=.8),
        stone_charcoal=lambda: K.material('d_stone_charcoal', (.05, .05, .05), .85),
        stone_bluegrey=lambda: K.material('d_stone_bluegrey', (.1, .11, .125), .85),
        stone_brown=lambda: K.material('d_stone_brown', (.11, .075, .05), .85),
        stone_rust=lambda: K.material('d_stone_rust', (.19, .075, .03), .85),
        mortar=lambda: K.material('d_mortar', (.07, .07, .065), .95),
    )
    return S[name]()


def rug_mat(tex, length, tag):
    """A carpet's material whose pattern fits it once: the tile is one rug length square (tex_d.py draws it so)."""
    return K.material(f'd_rug_{tag}', tex=tex, tex_scale=length, rough=.95, bump=.4)


# ------------------------------------------------------------------ parts
def fringe(w, y, z, n=None, L=.06, toward=-1, seed=0):
    """A rug's fringe across one end: strands lying flat on the floor, out past the edge at y (toward -1 or +1)."""
    import random
    r = random.Random(seed); g = K.Geo(); n = n or int(w / .012)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n; a = r.uniform(-.25, .25); l = L * r.uniform(.85, 1.1); dx = math.sin(a) * l; t = .0035
        y0, y1 = y - toward * .004, y + toward * l * math.cos(a)
        g.add([(x - t, y0, z), (x + t, y0, z), (x + t + dx, y1, .0015), (x - t + dx, y1, .0015)], [(0, 1, 2, 3) if toward < 0 else (3, 2, 1, 0)])
    return g


def braid(pts, r, seg=8):
    """A rolled cane rim round a closed loop of points (the weave's texture gives it its strands)."""
    import soft as SF
    return SF.ring(pts, r * .9, seg)


def ribs(r, z0, z1, n, depth=.004, seg=24):
    """A cylinder of radius r from z0 to z1 with n raised rings: a moulded bottle's or barrel's ribs."""
    pr = P().to(r, z0); h = (z1 - z0) / n
    for i in range(n): pr.to(r, z0 + i * h + h * .3).to(r + depth, z0 + i * h + h * .45).to(r + depth, z0 + i * h + h * .55).to(r, z0 + i * h + h * .7)
    return pr.to(r, z1)


def wood_hanger(M_wood, M_hook, w=.44):
    """A wooden coat hanger with a chrome hook: its hook's top at z = 0.04, the bar's ends at about z = -0.12."""
    import objects as O
    b, h = K.Geo(), K.Geo()
    pts = [(-w / 2, 0, -.128), (-w / 4, 0, -.105), (0, 0, -.095), (w / 4, 0, -.105), (w / 2, 0, -.128)]
    b.merge(O.tube(pts, [.009, .011, .012, .011, .009], 10))
    h.merge(O.tube([(0, 0, -.095), (0, 0, -.03), (.018, 0, -.005), (.03, 0, .02), (.018, 0, .045), (-.012, 0, .04)], [.0035] * 6, 6))
    return [(b, M_wood), (h, M_hook)]


def trigger_head(col_head, col_trig, M_metal=None):
    """A trigger sprayer's head, its base on z = 0 over a 28 mm neck: a collar, a shrouded body with the nozzle forward
    (towards -y), the trigger hanging below the nozzle, a dip tube is not seen."""
    import objects as O
    hd, tr = K.Geo(), K.Geo()
    hd.merge(K.lathe(P().to(.0165, 0).up(.016).to(.0145, .02).to(0, .02), 18))                                  # ribbed collar
    hd.merge(O.loft([((0, .006, .018), .016, .02), ((0, .002, .045), .015, .022), ((0, -.012, .072), .014, .03), ((0, -.03, .085), .012, .024), ((0, -.055, .085), .009, .009)], 12))
    hd.merge(K.Geo().box(-.008, .008, -.066, -.052, .076, .094))                                               # nozzle
    tr.merge(O.loft([((0, -.044, .074), .007, .004), ((0, -.05, .055), .008, .005), ((0, -.044, .03), .007, .005)], 8))   # the trigger lever
    return [(hd, col_head), (tr, col_trig)]


def rod(pts, r, up=(1, 0, 0), n=10):
    """A round rod along a path in a plane, framed by a fixed `up` (the plane's normal), so it never twists where the
    path turns vertical as a tube framed by z does: a jug's handle, a hanger's hook, a bail."""
    pr = P(r, 0)
    for i in range(1, n + 1): a = i / n * math.tau; pr.to(r * math.cos(a), r * math.sin(a))
    return K.sweep(pr, pts, up=up)


def smooth(pts, n=5):
    """A Profile through control points (r, z) by Catmull-Rom: a vase's or a jar's smooth curve, no hard shoulder."""
    pr = P(*pts[0]); m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for k in range(1, n + 1):
            t = k / n; t2, t3 = t * t, t * t * t
            pr.to(*(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return pr


def vessel(outer, wall=.006, depth=.12, n=5):
    """A hollow turned vessel: the smooth outer curve from the foot (outer[0], on the axis side at z=0) to the lip
    (outer[-1]), over the lip and down the inside `depth`, closed there; so its mouth is open and dark inside."""
    pr = smooth(outer, n); r1, z1 = outer[-1]
    pr.to(r1 - wall, z1).to(r1 - wall * 1.4, z1 - .01)
    inner = [(r - wall * 1.4, z) for r, z in reversed(outer) if z > z1 - depth][1:]
    for r, z in inner: pr.to(max(r, .004), z)
    zb = max(z1 - depth, outer[0][1] + .01); pr.to(max(.004, inner[-1][0] if inner else r1 - wall), zb).to(0, zb)
    return P(0, 0).to(outer[0][0], 0) if False else _prepend_base(pr, outer[0])


def _prepend_base(pr, foot):
    out = P(0, 0); out.to(*foot)
    for p in pr.pts[1:]: out.to(*p)
    return out


def extrude_xz(poly, y0, y1):
    """A slab from a polygon in the wall plane (x, z), from y0 to y1: an arched apron, a serpentine shelf's face."""
    n = len(poly); g = K.Geo()
    g.add([(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(reversed(range(n, 2 * n)))])
    return K.fix_winding(g)


def extrude_xy(poly, z0, z1):
    """A slab from a polygon in plan (x, y), from z0 to z1: a shelf with a shaped front."""
    n = len(poly); g = K.Geo()
    g.add([(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))])
    return K.fix_winding(g)


def fold_loft(sections, seg=24, folds=0, amp=0.0, fold_from=0):
    """A soft tube through sections ((cx, cy, cz), half-width, half-depth) like objects.loft, but cloth: from section
    `fold_from` down, `folds` soft vertical folds ripple its front and back, growing toward the hem by `amp`."""
    g = K.Geo(); rings = []; m = len(sections)
    for k, ((cx, cy, cz), a, b) in enumerate(sections):
        t = 0 if k < fold_from else (k - fold_from + 1) / max(1, m - fold_from); ring = []
        for i in range(seg):
            th = i * math.tau / seg; c, s = math.cos(th), math.sin(th)
            rip = amp * t * math.cos(folds * 2 * th) if folds else 0.0
            ring.append((cx + a * c, cy + (b + rip) * s, cz))
        rings.append(ring)
    for r in rings: g.add(r, [])
    for k in range(m - 1):
        for i in range(seg): j = (i + 1) % seg; g.f.append((k * seg + j, k * seg + i, (k + 1) * seg + i, (k + 1) * seg + j))
    g.f.append(tuple(range(seg))); g.f.append(tuple(reversed(range((m - 1) * seg, m * seg))))
    return g


def curve3(pts, n=6):
    """Points along a Catmull-Rom curve through 3-d control points: a hose's or a cable's run."""
    out = [tuple(pts[0])]; m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for k in range(1, n + 1):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    return out


def hose(pts, r, n=8, ribbed=True):
    """A corrugated hose along a smooth curve through pts: its ribs alternate fat and thin."""
    import objects as O
    c = curve3(pts, n); radii = [r * (1.12 if (ribbed and i % 2) else 1.0) for i in range(len(c))]
    return O.tube(c, radii, 10)
