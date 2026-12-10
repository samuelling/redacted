"""Refiner C's shared parts: patterned cloth and woven cane materials, smooth tubes, lofted skins, coils.

Everything in metres, z up, front towards -y, like soft.py. The pattern textures are made by sculpt_c.py (textures).
"""
import math

from mathutils import Matrix, Vector

import kit as K

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')


# ------------------------------------------------------------------ materials
def pmat(name, pattern, tex_scale=.5, rough=.85, nor='rough_linen', bump=.4, tint=(1, 1, 1), metal=0.0, spec=.5):
    """A material whose colour is the pattern image site/tex/pat_<pattern>_diff.jpg (one tile per tex_scale metres) and
    whose relief is the pattern's own normal map if it has one, else the weave of `nor` (a Poly Haven set) or none."""
    if name in K._MATS: return K._MATS[name]
    m = K.material(name, (1, 1, 1), rough, metal, spec=spec); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tex_scale,) * 3; nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    d = nt.nodes.new('ShaderNodeTexImage'); d.image = K.image(K.TEX / f'pat_{pattern}_diff.jpg'); nt.links.new(mp.outputs['Vector'], d.inputs['Vector'])
    if tint != (1, 1, 1):
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; mix.inputs[7].default_value = (*tint, 1)
        nt.links.new(d.outputs['Color'], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    else: nt.links.new(d.outputs['Color'], b.inputs['Base Color'])
    own = K.TEX / f'pat_{pattern}_nor.jpg'; nf = own if own.exists() else (K.TEX / f'{nor}_nor.jpg' if nor else None)
    if nf is not None and nf.exists():
        nn = nt.nodes.new('ShaderNodeTexImage'); nn.image = K.image(nf, 'Non-Color')
        if nf == own: nt.links.new(mp.outputs['Vector'], nn.inputs['Vector'])
        else:                                       # the weave keeps its own (finer) scale under the print
            mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1 / .35,) * 3; nt.links.new(tc.outputs['UV'], mp2.inputs['Vector']); nt.links.new(mp2.outputs['Vector'], nn.inputs['Vector'])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; nt.links.new(nn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m


def mats(M):
    """Refiner C's materials, added to the dictionary the builders share (idempotent)."""
    if 'leopard' in M: return M
    M.update(
        leopard=pmat('leopard_print', 'leopard', .32, .8, 'rough_linen', .35),
        rattan=pmat('rattan_weave', 'rattan', .07, .65, None, .9),
        stripe_red_green=pmat('stripe_red_green', 'stripe_red_green', .2, .85), stripe_black_white=pmat('stripe_black_white', 'stripe_black_white', .2, .85),
        damask_red=pmat('damask_red', 'damask_red', .22, .7, 'rough_linen', .3), chevron_navy=pmat('chevron_navy', 'chevron_navy', .45, .85),
        toile_blue=pmat('toile_blue', 'toile_blue', .9, .85), felt_band=pmat('felt_band', 'felt_band', .14, .95, 'rough_linen', .5),
        china=K.material('vitreous_china', (.92, .92, .9), .08, spec=.6), seat_white=K.material('seat_white_plastic', (.9, .9, .88), .3),
        acrylic=K.material('acrylic_clear', (.9, .94, .96), .05, alpha=.18), bin_clear=K.material('bin_clear', (.78, .84, .9), .25, alpha=.22), velvet_red=K.material('velvet_red', (.32, .025, .03), .75, tex='caban', tex_scale=.3, neutral=True, bump=.25),
        velvet_navy=K.material('velvet_navy', (.035, .05, .16), .75, tex='caban', tex_scale=.3, neutral=True, bump=.25),
        sheer_white=K.material('sheer_white', (.93, .92, .89), .8, alpha=.45, tex='rough_linen', tex_scale=.35, neutral=True, bump=.3),
        cloth_coral=K.material('cloth_coral', (.85, .38, .3), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5),
        cloth_peach=K.material('cloth_peach', (.88, .62, .55), .85, tex='caban', tex_scale=0.3, neutral=True, bump=0.5),
        cloth_green=K.material('cloth_green', (.12, .4, .2), .85, tex='rough_linen', tex_scale=0.35, neutral=True, bump=0.5),
        cloth_darkgrey=K.material('cloth_darkgrey', (.13, .13, .14), .9, tex='caban', tex_scale=0.3, neutral=True, bump=0.5),
        fur_grey=K.material('fur_grey', (.33, .32, .31), 1.0, tex='terry_cloth', tex_scale=.12, neutral=True, bump=1.0, spec=.2),
        leather_white_smooth=K.material('leather_white_smooth', (.86, .85, .82), .38, tex='brown_leather', tex_scale=0.35, neutral=True, bump=0.2),
        leather_black=K.material('leather_black', (.025, .022, .02), .35, tex='brown_leather', tex_scale=0.3, neutral=True, bump=0.35),
        leather_cognac=K.material('leather_cognac', (.36, .17, .07), .4, tex='brown_leather', tex_scale=0.3, neutral=True, bump=0.35),
        suede_tan=K.material('suede_tan', (.5, .34, .18), .9, tex='fabric_leather_02', tex_scale=0.3, neutral=True, bump=0.2),
        mesh_white=K.material('trainer_white', (.9, .9, .88), .7, tex='cotton_jersey', tex_scale=0.15, neutral=True, bump=0.4),
        sole_white=K.material('sole_white', (.88, .87, .84), .55), sole_gum=K.material('sole_gum', (.45, .28, .12), .6),
        glass_cobalt=K.material('glass_cobalt', (.02, .1, .6), .05, alpha=.75, spec=.8), crystal=K.material('crystal', (.95, .97, 1.0), .02, alpha=.35, spec=.9),
        iron_black=K.material('iron_black', (.03, .035, .03), .45, .6), iron_green=K.material('iron_green', (.05, .12, .08), .45, .5),
        candle_bulb=K.material('candle_bulb', (1, .9, .7), .3, emit=(1, .78, .45), emit_strength=6), alabaster=K.material('alabaster', (.9, .86, .78), .5, emit=(1, .85, .6), emit_strength=1.2),
        phone_grey=K.material('phone_grey', (.42, .43, .44), .45), phone_white=K.material('phone_white', (.88, .88, .85), .35),
        plastic_white=K.material('plastic_white', (.9, .9, .88), .3), lid_blue=K.material('lid_blue', (.12, .3, .65), .35),
        wood_espresso=K.material('wood_espresso', tex='fine_grained_wood', tex_scale=1.0, tint=(.32, .2, .13), rough=.35, bump=.25),
        wood_walnut=K.material('wood_walnut_brown', tex='walnut_veneer_02', tex_scale=.9, tint=(.38, .25, .17), rough=.35, bump=.25),
        marble_tile=K.material('white_wall_tile', tex='long_white_tiles', tex_scale=1.2, rough=.25, bump=.3),
        bronze_dark=K.material('bronze_dark', (.07, .055, .045), .4, .6),
        plywood_weathered=K.material('plywood_weathered', tex='plywood', tex_scale=1.2, tint=(.66, .6, .52), rough=.8, bump=.4),
        reflective=K.material('reflective_band', (.78, .8, .74), .3, .4),
        olive_steel=K.material('olive_steel', (.24, .27, .14), .5, .2), olive_dark=K.material('bench_green_top', (.06, .16, .08), .6),
        glass_green=K.material('glass_desk', (.75, .9, .86), .02, alpha=.3, spec=.8),
    )
    return M


# ------------------------------------------------------------------ geometry
def frames(path):
    """Parallel-transport frames (t, u, v) along a polyline, so a tube neither twists nor flips on a vertical run."""
    P = [Vector(p) for p in path]; n = len(P); out = []
    t0 = (P[1] - P[0]).normalized(); u = t0.cross(Vector((0, 0, 1)))
    if u.length < 1e-3: u = t0.cross(Vector((1, 0, 0)))
    u.normalize()
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)); u = u.normalized() if u.length > 1e-6 else t.orthogonal().normalized()
        out.append((t, u, t.cross(u)))
    return out


def tube(path, r, seg=12, caps=True, closed=False):
    """A round tube along a path (radius r, or one radius per point), parallel-transported: cords, hoses, rails, arms."""
    P = [Vector(p) for p in path]; n = len(P); R = r if isinstance(r, (list, tuple)) else [r] * n; F = frames(P + ([P[0], P[1]] if closed else []))[:n]
    g = K.Geo(); vs = []
    for i in range(n):
        t, u, v = F[i]
        vs += [tuple(P[i] + (u * math.cos(a * math.tau / seg) + v * math.sin(a * math.tau / seg)) * R[i]) for a in range(seg)]
    m = n if closed else n - 1
    fs = [(i * seg + a, i * seg + (a + 1) % seg, ((i + 1) % n) * seg + (a + 1) % seg, ((i + 1) % n) * seg + a) for i in range(m) for a in range(seg)]
    if caps and not closed: fs += [tuple(reversed(range(seg))), tuple(range((n - 1) * seg, n * seg))]
    return K.fix_winding(g.add(vs, fs))


def skin(rings, cap0=True, cap1=True):
    """A closed skin through rings of points (each the same count, in order round): handsets, shoes, bowls."""
    g = K.Geo(); m = len(rings[0])
    for r in rings: g.add(r, [])
    for k in range(len(rings) - 1):
        for i in range(m): j = (i + 1) % m; g.f.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i))
    if cap0: g.f.append(tuple(reversed(range(m))))
    if cap1: g.f.append(tuple(range((len(rings) - 1) * m, len(rings) * m)))
    return K.fix_winding(g)


def superellipse(a, b, e=2.5, n=24, a0=0.0):
    """Points (x, y) round a superellipse of half-axes a, b and exponent e (2 an ellipse, higher squarer)."""
    out = []
    for i in range(n):
        t = a0 + math.tau * i / n; c, s = math.cos(t), math.sin(t)
        out.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    return out


def ring_at(centre, frame, a, b, e=2.5, n=24):
    """A superellipse ring of half-axes a (along frame's u) and b (along v) about centre, in the plane normal to t."""
    t, u, v = frame; c = Vector(centre)
    return [tuple(c + u * x + v * y) for x, y in superellipse(a, b, e, n)]


def spine_skin(spine, sections, e=2.5, n=24, up=(0, 0, 1)):
    """Skin along a spine: sections[i] = (a, b) half-widths (a sideways, b along `up`-ish) at spine[i]."""
    P = [Vector(p) for p in spine]; rings = []; upv = Vector(up)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(upv).normalized(); v = u.cross(t)
        a, b = sections[i][:2]; ee = sections[i][2] if len(sections[i]) > 2 else e
        rings.append(ring_at(p, (t, u, v), a, b, ee, n))
    return skin(rings)


def helix(centre, r, pitch, turns, n_per=48, a0=0.0, sag=None):
    """Points along a helix about the vertical through centre; sag(u) can pull each point (u in 0..1 of the run)."""
    c = Vector(centre); pts = []
    N = max(2, int(turns * n_per))
    for i in range(N + 1):
        u = i / N; a = a0 + u * turns * math.tau; p = c + Vector((math.cos(a) * r, math.sin(a) * r, pitch * turns * u))
        if sag: p = sag(p, u, a)
        pts.append(p)
    return pts


def coiled_cord(a, b, r=.006, wire=.0022, coils=26, sag=.04, seg=8, per=8):
    """A coiled telephone cord between points a and b, hanging a little between them."""
    a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a).normalized(); u = t.cross(Vector((0, 0, 1)))
    if u.length < 1e-4: u = Vector((1, 0, 0))
    u.normalize(); v = t.cross(u); N = coils * per; pts = []
    for i in range(N + 1):
        s = i / N; ang = s * coils * math.tau; p = a.lerp(b, s) - Vector((0, 0, sag * math.sin(math.pi * s)))
        pts.append(p + (u * math.cos(ang) + v * math.sin(ang)) * r)
    return tube(pts, wire, seg)


def lathe(pts, seg=28):
    """A turning of (r, z) points about z."""
    p = K.Profile(*pts[0])
    for q in pts[1:]: p.to(*q)
    return K.lathe(p, seg)
