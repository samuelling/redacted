"""Finished forms for the objects: upholstery, piping, tufting, drawer fronts, handles, feet.

The first builders were boxes and turnings; these are the parts that make a thing read as made: a cushion's crown and its
piped seam, a mattress's quilting, a drawer's pull, a sofa's tapered foot. Everything in metres, z up, front towards -y.
"""
import math

from mathutils import Matrix, Vector

import kit as K

T = Matrix.Translation
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RY = lambda a: Matrix.Rotation(a, 4, 'Y')
P = K.Profile


def _axis(A, R, n_in, n_arc):
    """Coordinates from -A to A along one axis: n_in even steps across the flat part, n_arc steps round each rounded band."""
    ci = max(A - R, 0.0)
    arc = [ci + R * math.sin(math.pi / 2 * i / n_arc) for i in range(1, n_arc + 1)]
    mid = [-ci + 2 * ci * i / n_in for i in range(n_in + 1)] if ci > 1e-6 else [0.0]
    return [-a for a in reversed(arc)] + mid + arc


def cushion(w, d, h, r=None, crown=0.0, tufts=(0, 0), tuft=0.0, n_in=4, n_arc=3, belly=0.0, rz=None, bottom=True):
    """A stuffed form standing on z = 0: a box whose edges are rounded by r (all edges, or rz for the vertical ones'
    ends), its top crowned by `crown` (a fraction of h at the middle), pulled in at `tufts` (nx, ny) buttons by `tuft`
    metres, and its sides bellied out by `belly` metres at mid-height. Cushions, pillows, mattresses, ottomans, seats."""
    A = Vector((w / 2, d / 2, h / 2)); R = min(r if r is not None else min(A) * .6, min(A) - 1e-4)
    nx = max(n_in, 3 * tufts[0] + 1) if tufts[0] else n_in; ny = max(n_in, 3 * tufts[1] + 1) if tufts[1] else n_in
    xs, ys, zs = _axis(A.x, R, nx, n_arc), _axis(A.y, R, ny, n_arc), _axis(A.z, R, max(2, n_in // 2), n_arc)
    lim = A - Vector((R, R, R)); bt = []
    if tufts[0] and tufts[1]:
        for i in range(tufts[0]):
            for j in range(tufts[1]): bt.append(((-1 + (2 * i + 1) / tufts[0]) * (A.x - R) * .92, (-1 + (2 * j + 1) / tufts[1]) * (A.y - R) * .92))
    sig2 = (min(w / max(1, tufts[0]), d / max(1, tufts[1])) * .22) ** 2 if bt else 1

    def pos(x, y, z):
        p = Vector((x, y, z)); q = Vector((max(-lim.x, min(lim.x, x)), max(-lim.y, min(lim.y, y)), max(-lim.z, min(lim.z, z)))); dv = p - q
        n = dv.normalized() if dv.length > 1e-9 else Vector((0, 0, 1 if z > 0 else -1)); p = q + n * R if dv.length > 1e-9 else p
        if n.z > 0:
            f = max(0.0, 1 - (p.x / A.x) ** 2) * max(0.0, 1 - (p.y / A.y) ** 2)
            p.z += crown * h * f * n.z ** 2
            if bt: p.z -= tuft * sum(math.exp(-((p.x - bx) ** 2 + (p.y - by) ** 2) / sig2) for bx, by in bt) * n.z ** 2
        if belly:
            s = max(0.0, 1 - (p.z / A.z) ** 2); hz = math.hypot(n.x, n.y)
            if hz > 1e-6: p.x += belly * s * n.x; p.y += belly * s * n.y
        return (p.x, p.y, p.z + A.z)
    g = K.Geo()

    def face(us, vs, f):
        o = len(g.v); g.v.extend(f(u, v) for v in vs for u in us); nu = len(us)
        g.f.extend((o + j * nu + i, o + j * nu + i + 1, o + (j + 1) * nu + i + 1, o + (j + 1) * nu + i) for j in range(len(vs) - 1) for i in range(nu - 1))
    face(xs, ys, lambda u, v: pos(u, v, A.z))
    if bottom: face(xs, ys, lambda u, v: pos(u, -v, -A.z))       # leave it off where nothing can see under it
    face(xs, zs, lambda u, v: pos(u, -A.y, v)); face(xs, zs, lambda u, v: pos(-u, A.y, v))
    face(ys, zs, lambda u, v: pos(A.x, u, v)); face(ys, zs, lambda u, v: pos(-A.x, -u, v))
    return K.fix_winding(g)


def ring(pts, r, seg=8):
    """A closed tube round a loop of points: piping on a seam, a rim, a bumper."""
    g = K.Geo(); n = len(pts); P_ = [Vector(p) for p in pts]; rings = []
    for i in range(n):
        t = (P_[(i + 1) % n] - P_[i - 1]).normalized(); u = t.cross(Vector((0, 0, 1)))
        if u.length < 1e-4: u = t.cross(Vector((1, 0, 0)))
        u.normalize(); v = t.cross(u)
        rings.append([tuple(P_[i] + (u * math.cos(a * math.tau / seg) + v * math.sin(a * math.tau / seg)) * r) for a in range(seg)])
    g.add([q for rr in rings for q in rr], [(i * seg + a, i * seg + (a + 1) % seg, ((i + 1) % n) * seg + (a + 1) % seg, ((i + 1) % n) * seg + a) for i in range(n) for a in range(seg)])
    return K.fix_winding(g)


def rrect(w, d, r, z=0.0, n=4):
    """A rounded rectangle's outline, anticlockwise from the +x side."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4); pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, math.pi / 2), (-w / 2 + r, -d / 2 + r, math.pi), (w / 2 - r, -d / 2 + r, 3 * math.pi / 2)):
        for i in range(n + 1): a = a0 + math.pi / 2 * i / n; pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts


def piped(w, d, h, r, z_seams, pipe=.006):
    """Piping round a cushion of that size at the given heights."""
    g = K.Geo()
    for z in z_seams: g.merge(ring(rrect(w + pipe * .6, d + pipe * .6, r, z, 3), pipe, 5))
    return g


def quilted(w, d, h, nx, ny, depth=.012, crown=.04, r=None):
    """A quilted pad: a cushion pulled in on a lattice, as a mattress's top is."""
    return cushion(w, d, h, r=r if r is not None else min(h * .45, .06), crown=crown, tufts=(nx, ny), tuft=depth, n_in=4, n_arc=2, bottom=False)


def tapered_leg(h, top, bottom, sx=0.0, sy=0.0):
    """A square leg tapering from `top` to `bottom` wide, splayed by (sx, sy) at the foot; its top centre at (0, 0, h)."""
    a, b = top / 2, bottom / 2
    v = [(-b + sx, -b + sy, 0), (b + sx, -b + sy, 0), (b + sx, b + sy, 0), (-b + sx, b + sy, 0), (-a, -a, h), (a, -a, h), (a, a, h), (-a, a, h)]
    return K.Geo().add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def turned_leg(h, r, kind=0):
    """A turned leg: a column, a spindle with a collar, or a bun foot (kind 0, 1, 2)."""
    if kind == 2: return K.lathe(P().to(r * .7, 0).to(r, h * .35).to(r * .9, h * .8).to(r * .55, h).to(0, h), 16)
    if kind == 1: return K.lathe(P().to(r * .45, 0).to(r * .5, h * .55).to(r * .9, h * .7).to(r, h * .78).to(r * .7, h * .86).to(r * .75, h).to(0, h), 16)
    return K.lathe(P().to(r * .7, 0).to(r * .8, h * .1).to(r, h * .9).to(r, h).to(0, h), 16)


def bar_pull(L, r=.006, stand=.028):
    """A bar pull, centred at the origin, standing out towards -y."""
    g = K.Geo(); g.merge(K.lathe(P().to(r, 0).up(L).to(0, L), 12), T((-L / 2, -stand, 0)) @ RY(math.pi / 2))
    for sx in (-1, 1): g.merge(K.lathe(P().to(r * .8, 0).up(stand).to(0, stand), 10), T((sx * (L / 2 - .012), 0, 0)) @ RX(math.pi / 2))
    return g


def knob(r=.014, stand=.024):
    """A turned knob, centred at the origin, standing out towards -y."""
    return _turn_y(P().to(r * .45, 0).to(r * .4, stand * .5).to(r, stand * .8).to(r * .9, stand).to(0, stand))


def cup_pull(w=.08, r=.02):
    """A cup (bin) pull, as on a kitchen or filing drawer."""
    g = K.Geo(); g.merge(K.lathe(P().to(r, 0).to(r, .004).to(0, .004), 16, 0, math.pi), T((0, -.004, 0)) @ RX(-math.pi / 2) @ RZ(math.pi))
    g.box(-w / 2, w / 2, -.016, -.004, -.004, .003); g.merge(K.lathe(P().to(.003, 0).up(.012).to(0, .012), 8), T((-w / 2 + .006, -.004, 0)) @ RX(math.pi / 2))
    return g


def _turn_y(profile, seg=14):
    """A turning about the y axis, towards -y."""
    return K.Geo().merge(K.lathe(profile, seg), RX(math.pi / 2))


def drawer_front(w, h, t=.02, shaker=False, gap=.003):
    """A drawer front centred on x, its face at y = 0 looking towards -y, its bottom at z = 0; shaker: a raised frame."""
    g = K.Geo(); g.box(-w / 2 + gap, w / 2 - gap, -t, 0, gap, h - gap)
    if shaker:
        b = min(w, h) * .14
        for x0, x1, z0, z1 in ((-w / 2 + gap, w / 2 - gap, gap, gap + b), (-w / 2 + gap, w / 2 - gap, h - gap - b, h - gap),     # rails the full width,
                               (-w / 2 + gap, -w / 2 + gap + b, gap + b, h - gap - b), (w / 2 - gap - b, w / 2 - gap, gap + b, h - gap - b)):   # stiles between them: no overlapping faces
            g.box(x0, x1, -t - .006, -t, z0, z1)
    return g


def label_holder(w=.07, h=.03):
    """A card-holder frame on a filing drawer."""
    g = K.Geo(); g.box(-w / 2, w / 2, -.003, 0, -h / 2, -h / 2 + .004); g.box(-w / 2, w / 2, -.003, 0, h / 2 - .004, h / 2)
    g.box(-w / 2, -w / 2 + .004, -.003, 0, -h / 2 + .004, h / 2 - .004); g.box(w / 2 - .004, w / 2, -.003, 0, -h / 2 + .004, h / 2 - .004); return g


def grille(w, h, nx, nz, hole=.004, t=.002):
    """Rows of small raised dots standing for a perforated grille, on the plane y = 0 facing -y."""
    g = K.Geo()
    for i in range(nx):
        for j in range(nz):
            x = -w / 2 + (i + .5) * w / nx; z = -h / 2 + (j + .5) * h / nz; g.box(x - hole / 2, x + hole / 2, -t, 0, z - hole / 2, z + hole / 2)
    return g


def slats(w, h, n, t=.003, depth=.004):
    """Horizontal vent slats across a panel facing -y, centred at the origin."""
    g = K.Geo()
    for j in range(n): z = -h / 2 + (j + .5) * h / n; g.box(-w / 2, w / 2, -depth, 0, z - t / 2, z + t / 2)
    return g


def caster(r=.035, w=.025):
    """A swivel caster: wheel, fork and plate; its plate top at z = 2r + .02."""
    g, k = K.Geo(), K.Geo(); k.merge(K.lathe(P().to(r * .5, -w / 2).to(r, -w / 2 + .003).to(r, w / 2 - .003).to(r * .5, w / 2).to(0, w / 2), 18), T((0, .01, r)) @ RY(math.pi / 2))
    for sx in (-1, 1): g.box(sx * (w / 2 + .003) - .002, sx * (w / 2 + .003) + .002, -.005, .025, r * .6, 2 * r + .01)
    g.box(-.025, .025, -.02, .03, 2 * r + .01, 2 * r + .02); return g, k


def rloft(rings, cap_first=True, cap_last=True, n=4):
    """A shell through rounded-rectangle rings (w, d, r, z), in order: down the outside, over a lip and back down the
    inside, say, so a bin or a crate has walls with thickness. Capped at its first and last rings."""
    g = K.Geo(); loops = [rrect(w, d, r, z, n) for w, d, r, z in rings]; m = len(loops[0])
    for L in loops: g.add(L, [])
    for k in range(len(loops) - 1):
        for i in range(m): j = (i + 1) % m; g.f.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i))
    if cap_first: g.f.append(tuple(reversed(range(m))))
    if cap_last: g.f.append(tuple(range((len(loops) - 1) * m, len(loops) * m)))
    return K.fix_winding(g)


ASSETS = __import__('pathlib').Path(__file__).resolve().parent / 'assets'
_ASSET_CACHE = {}


def asset(name, scale=1.0):
    """A sculpted or modelled mesh saved as v2/blender/assets/<name>.glb (z up, front towards -y, base on z = 0), as a
    Geo a builder can merge like any other part. Made once per build and cached. Keep each under about 15,000 triangles."""
    import bpy
    if name not in _ASSET_CACHE:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ASSETS / f'{name}.glb'))
        new = [o for o in set(bpy.data.objects) - before]; v, f = [], []
        for o in new:
            if o.type != 'MESH': continue
            M = o.matrix_world; base = len(v)
            v.extend(tuple(M @ p.co) for p in o.data.vertices); f.extend(tuple(base + i for i in p.vertices) for p in o.data.polygons)
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
        _ASSET_CACHE[name] = (v, f)
    v, f = _ASSET_CACHE[name]
    return K.Geo().add([(x * scale, y * scale, z * scale) for x, y, z in v], f)
