"""The lawn's trees and palms, grown rather than assembled (10 Dec 2026).

Broadleaf trees: a trunk with a flared foot, scaffold limbs set by the species' habit, each splitting two or three
ways down to twigs; at every twig a cluster of leaf cards (alpha sprays from v2/data/tex/leaves.webp, one quarter per
leaf type) and, behind the cards, a dark smooth clump so the crown has mass. The skeleton is fitted afterwards to the
invoice's height and spread.

Palms: feather palms have a ringed trunk (curved for the coconut), a crownshaft where the species has one, and fronds
whose leaflets are folded strips in a V along an arching rachis; fan palms have pleated, costapalmate fans whose outer
segments split and hang. Materials are plain here; v2/night.js gives them their surfaces: bark and trunk rings, the
leaf atlas, a silvered underside, wind.

Each builder returns parts [(Mesh, material)] for make(); a Mesh carries its own UVs (the cards need theirs).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

V = Vector; UP = V((0, 0, 1))
ATLAS = dict(fine=0, broad=1, ellip=2, round=3)       # quarters of leaves.webp: (0,1) top row, (2,3) bottom row


class Mesh:
    def __init__(self): self.v, self.f, self.uv = [], [], []

    def add(self, verts, faces, uvs=None):
        o = len(self.v); self.v += [tuple(map(float, p)) for p in verts]
        for k, f in enumerate(faces): self.f.append(tuple(i + o for i in f)); self.uv.append(uvs[k] if uvs else None)
        return self

    def merge(self, other, M=None):
        o = len(self.v); self.v += [tuple(M @ V(p)) if M else p for p in other.v]; flip = M is not None and M.determinant() < 0
        for f, uv in zip(other.f, other.uv): self.f.append(tuple(i + o for i in (reversed(f) if flip else f))); self.uv.append(tuple(reversed(uv)) if (uv and flip) else uv)
        return self


def to_object(name, parts, coll):
    """Join the parts into one object, a material slot each; smooth shading; UVs where given."""
    me = bpy.data.meshes.new(name); verts, faces, uvs, mats = [], [], [], []
    for k, (m, mat) in enumerate(parts):
        o = len(verts); verts += m.v; faces += [tuple(i + o for i in f) for f in m.f]; uvs += m.uv; mats += [k] * len(m.f)
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    for _, mat in parts: me.materials.append(mat)
    for p, mi in zip(me.polygons, mats): p.material_index = mi
    uvl = me.uv_layers.new(name='UVMap')
    for p, uv in zip(me.polygons, uvs):
        for j, li in enumerate(p.loop_indices): uvl.data[li].uv = uv[j] if uv else (0.0, 0.0)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); return ob


# ------------------------------------------------------------------ pieces
def frame(t):
    """Two unit vectors square to t."""
    u = t.cross(UP if abs(t.z) < .95 else V((1, 0, 0))).normalized(); return u, t.cross(u).normalized()


def tube(path, radii, seg=7, cap=False):
    m = Mesh(); P = [V(p) for p in path]; n = len(P); rings = []; u0 = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        if u0 is None: u, v = frame(t)
        else: u = (u0 - t * u0.dot(t)).normalized(); v = t.cross(u)       # carried along: no twist
        u0 = u; rings.append([p + (u * math.cos(a * math.tau / seg) + v * math.sin(a * math.tau / seg)) * radii[i] for a in range(seg)])
    m.add([q for r in rings for q in r], [(i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a) for i in range(n - 1) for a in range(seg)])
    if cap: m.add([P[-1] + (P[-1] - P[-2]).normalized() * radii[-1] * .6], []); m.f += [(len(m.v) - 1, (n - 1) * seg + (a + 1) % seg, (n - 1) * seg + a) for a in range(seg)]; m.uv += [None] * seg
    return m


def icosa(c, r, squash=1.0, rng=None, sub=1):
    """A smooth clump: an icosahedron (subdivided onto its sphere), its points jittered."""
    g = (1 + 5 ** .5) / 2; P = [V(p).normalized() for p in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        mid = {}; NF = []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(P); P.append((P[a] + P[b]).normalized())
            return mid[k]
        for a, b, cc in F: ab, bc, ca = m(a, b), m(b, cc), m(cc, a); NF += [(a, ab, ca), (b, bc, ab), (cc, ca, bc), (ab, bc, ca)]
        F = NF
    vs = []
    for p in P:
        q = p * r * (rng.uniform(.9, 1.08) if rng else 1); q.z *= squash; vs.append(V(c) + q)
    return Mesh().add(vs, F)


def card(c, n, up, size, quarter, rng, aspect=1.0):
    """A leaf card centred at c, facing n, its twig end toward -up; UVs into the atlas quarter."""
    n = n.normalized(); x = up.cross(n)
    if x.length < 1e-3: x = frame(n)[0]
    x.normalize(); y = n.cross(x).normalized(); w, h = size * aspect / 2, size / 2
    qx, qy = quarter % 2, 1 - quarter // 2; u0, u1 = qx * .5 + .004, qx * .5 + .496; v0, v1 = qy * .5 + .004, qy * .5 + .496
    if rng.random() < .5: u0, u1 = u1, u0                                  # mirrored half the time
    P = [c - x * w - y * h, c + x * w - y * h, c + x * w + y * h, c - x * w + y * h]
    return Mesh().add(P, [(0, 1, 2, 3)], [((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


# ------------------------------------------------------------------ broadleaf trees
HABIT = {   # clear: bole as a share of height; limbs: scaffold count; elev: their rise (deg); split: children's spread (deg);
            # ratio: child length; depth; tiers: >1 = whorls up a leader; droop: tips bending down; leaf: atlas quarter;
            # card: card size as a share of spread; cards: per twig; flare: foot swelling; buttress: fins
    'dome':     dict(clear=.34, limbs=5, elev=38, split=34, ratio=.72, depth=3, tiers=1, droop=.05, leaf='fine', card=.15, cards=7, flare=1.6),
    'umbrella': dict(clear=.30, limbs=5, elev=24, split=30, ratio=.74, depth=3, tiers=1, droop=.02, leaf='fine', card=.13, cards=7, flare=1.8),
    'tiered':   dict(clear=.45, limbs=4, elev=8, split=26, ratio=.66, depth=2, tiers=3, droop=.0, leaf='broad', card=.2, cards=5, flare=1.5),
    'kapok':    dict(clear=.55, limbs=4, elev=10, split=28, ratio=.68, depth=2, tiers=3, droop=.04, leaf='broad', card=.16, cards=5, flare=1.4, buttress=5),
    'open':     dict(clear=.32, limbs=4, elev=48, split=36, ratio=.7, depth=3, tiers=1, droop=.08, leaf='fine', card=.15, cards=5, flare=1.3),
    'twist':    dict(clear=.3, limbs=4, elev=44, split=40, ratio=.7, depth=3, tiers=1, droop=.0, leaf='ellip', card=.17, cards=5, flare=1.3),
    'round':    dict(clear=.28, limbs=4, elev=50, split=36, ratio=.7, depth=3, tiers=1, droop=.04, leaf='ellip', card=.2, cards=6, flare=1.2),
}


def rot(axis, a): return Matrix.Rotation(a, 3, axis)


def broadleaf(h, spread, seed, habit, MAT, leaf_mat, shade_mat, bark_mat):
    H = HABIT[habit]; r = random.Random(seed); segs = []; tips = []; groups = []
    r0 = .05 + h * .028 + spread * .006; clear = h * H['clear'] * r.uniform(.9, 1.1); lean = V((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * h * .025

    def limb(p0, d, L, ra, depth, grp):
        n = 4; pts = [p0]; dd = d.copy()
        for i in range(1, n + 1):
            dd = (dd + V((r.uniform(-.18, .18), r.uniform(-.18, .18), r.uniform(-.1, .1))) - UP * H['droop'] * (1 + depth) * .5).normalized()
            pts.append(pts[-1] + dd * L / n)
        rads = [ra * (1 - .32 * i / n) for i in range(n + 1)]; segs.append((pts, rads, depth))
        end, rend = pts[-1], rads[-1]
        if depth >= H['depth'] or rend < .012:
            tips.append((end, dd, grp)); return
        k = 2 if r.random() < .6 else 3; ax0 = frame(dd)[0]; spin = r.uniform(0, math.tau)
        for j in range(k):
            ax = rot(dd, spin + j * math.tau / k) @ ax0; a = math.radians(H['split'] * r.uniform(.75, 1.25))
            cd = (rot(ax, a) @ dd).normalized(); cd = (cd + UP * (.12 if habit not in ('tiered', 'kapok') else 0)).normalized()
            limb(end, cd, L * H['ratio'] * r.uniform(.85, 1.1), rend * (1 / k) ** (1 / 2.3) * 1.05, depth + 1, grp)
        # a twig or two off the limb's middle, for leaves inside the crown
        if depth >= 1: tips.append((pts[2], (dd + V((r.uniform(-.6, .6), r.uniform(-.6, .6), .3))).normalized(), grp))

    # the bole, and a leader where the habit has tiers
    top = h * .8 if H['tiers'] > 1 else clear
    bole = [V((0, 0, 0)) + lean * (i / 6) ** 2 + V((0, 0, top * i / 6)) for i in range(7)]
    brad = [r0 * (H['flare'] if i == 0 else 1.15 if i == 1 else 1) * (1 - .45 * (bole[i].z / max(top, 1e-3)) * (H['tiers'] > 1)) for i in range(7)]
    segs.append((bole, brad, -1))
    if H.get('buttress'):
        for b in range(H['buttress']):
            a = b * math.tau / H['buttress'] + r.uniform(-.2, .2); out = V((math.cos(a), math.sin(a), 0))
            fin = Mesh(); th = r0 * .18; side = V((-out.y, out.x, 0)) * th; base = r0 * 3.6; hi = r0 * 4.5
            q = [V((0, 0, 0)) + out * r0 * .6, out * base, out * r0 * .9 + V((0, 0, hi))]
            fin.add([q[0] + side, q[1] + side, q[2] + side, q[0] - side, q[1] - side, q[2] - side], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); segs.append((fin, None, -2))
    tiers = H['tiers']
    for t in range(tiers):
        zt = clear + (top - clear) * (t / max(1, tiers - 1)) * .85 if tiers > 1 else clear
        base = bole[0] + lean * (zt / top) ** 2 + V((0, 0, zt)); scale = 1 - .35 * t / max(1, tiers - 1) if tiers > 1 else 1
        nl = H['limbs'] + r.randint(-1, 1) - (t if tiers > 1 else 0); spin = r.uniform(0, math.tau)
        for i in range(max(2, nl)):
            az = spin + i * math.tau / max(2, nl) + r.uniform(-.3, .3); el = math.radians(H['elev'] * r.uniform(.8, 1.2) + (12 * t if tiers > 1 else 0))
            d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            ra = r0 * (.62 if tiers == 1 else .42 * scale); groups.append(i)
            limb(base, d, spread * .3 * scale * r.uniform(.85, 1.1), ra, 1, len(groups) - 1)
    # fit: the twigs' reach to the spread, the top to the height
    pts_all = [p for p, _, _ in tips]; reach = max(math.hypot(p.x, p.y) for p in pts_all) or 1; ztop = max(p.z for p in pts_all)
    cs = spread / 2 * .82 / reach; zs = (h * .9 - clear) / max(.5, ztop - clear)
    fit = lambda p: V((p.x * cs, p.y * cs, clear + (p.z - clear) * zs)) if p.z > clear else V((p.x * min(1, cs), p.y * min(1, cs), p.z))
    wood = Mesh()
    for pts, rads, depth in segs:
        if rads is None: wood.merge(pts); continue
        wood.merge(tube([fit(p) for p in pts], rads, 8 if depth < 1 else 6 if depth < 2 else 4))
    # leaves: cards round every twig, facing out of the crown and up; behind them a dark clump per limb
    leaves, shade = Mesh(), Mesh(); ctr = V((0, 0, clear + (h * .9 - clear) * .55)); size = spread * H['card']; q = ATLAS[H['leaf']]
    by_grp = {}
    for p, d, g in tips:
        p = fit(p); by_grp.setdefault(g, []).append(p)
        for k in range(H['cards'] * 2):
            c = p + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.6, .9))) * size * .55
            out = (c - ctr); out.z *= .6; out = out.normalized() if out.length > 1e-3 else UP
            n = (out * .9 + UP * .7 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .55).normalized()
            up = (d + out * .5).normalized()
            leaves.merge(card(c, n, up, size * r.uniform(1.1, 1.6), q, r))
    # fill: the crown is one canopy, not a bunch of lobes; leaves between neighbouring twigs, lifted to the crown's top
    allp = [fit(p) for p, _, _ in tips]
    for k in range(len(allp) // 2):
        a, b = r.sample(allp, 2)
        if (a - b).length > spread * .55: continue
        c = (a + b) / 2; c.z = max(a.z, b.z) + r.uniform(-.2, .3) * size; by_grp.setdefault(-1, []).append(c)
        for j in range(H['cards']):
            cc = c + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.4, .6))) * size * .55; out = (cc - ctr); out.z *= .6; out = out.normalized() if out.length > 1e-3 else UP
            leaves.merge(card(cc, (out * .7 + UP * .9 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .5).normalized(), (out + UP).normalized(), size * r.uniform(1.1, 1.6), q, r))
    for g, ps in by_grp.items():
        for k in range(0, len(ps), 3):                 # a clump per three twigs, set a little in from them
            chunk = ps[k:k + 3]; c = sum(chunk, V()) / len(chunk); c = ctr + (c - ctr) * .78
            zlo = clear + (h * .9 - clear) * .35                # never in the crown's lower third: hung below the leaves they read as pods
            if c.z < zlo: c.z = zlo + (c.z - zlo) * .25
            shade.merge(icosa(c, size * (.22 + .06 * len(chunk)), .7, r))
    return [(wood, bark_mat), (shade, shade_mat), (leaves, leaf_mat)]


def shrub(h, w, seed, leaf, leaf_mat, shade_mat, bark_mat, clipped=False):
    """A bush: a few stems, clumps over a dome, leaf cards over the clumps."""
    r = random.Random(seed); wood, shade, leaves = Mesh(), Mesh(), Mesh(); q = ATLAS[leaf]; size = max(.35, w * (.3 if not clipped else .22))
    for s in range(3):
        a = r.uniform(0, math.tau); wood.merge(tube([(0, 0, 0), (math.cos(a) * w * .1, math.sin(a) * w * .1, h * .35), (math.cos(a) * w * .2, math.sin(a) * w * .2, h * .55)], [.035 * h, .025 * h, .012 * h], 5))
    n = 7 if not clipped else 5; ctr = V((0, 0, h * .55))
    for k in range(n):
        if clipped: c = V((r.uniform(-.2, .2) * w, r.uniform(-.2, .2) * w, h * r.uniform(.45, .6))); rr = w * .36
        else: a = r.uniform(0, math.tau); rad = r.uniform(.1, .32) * w; c = V((math.cos(a) * rad, math.sin(a) * rad, h * r.uniform(.4, .75))); rr = w * r.uniform(.22, .32)
        cl = icosa(c, rr * .8, (h / w) * (.9 if not clipped else 1.0) * 1.1, r); shade.merge(cl)
        # cards over this clump's outer face
        for j in range(int(2.3 * 4 * math.pi * rr * rr / (.45 * size * size)) + 8):
            d = V((r.gauss(0, 1), r.gauss(0, 1), max(-.6, r.gauss(.25, 1)) * .8)).normalized(); p = c + V((d.x * rr, d.y * rr, d.z * rr * (h / w) * 1.1)) * r.uniform(.85, 1.08)
            if p.z < .12: continue
            out = (p - ctr).normalized(); n_ = (out + UP * .5 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .5).normalized()
            leaves.merge(card(p, n_, (out + UP).normalized(), size * r.uniform(.8, 1.2), q, r))
    return [(wood, bark_mat), (shade, shade_mat), (leaves, leaf_mat)]


# ------------------------------------------------------------------ palms
def ringed_trunk(h, r0, r1, curve, seed, seg=10, rings=14, swell=1.25):
    """A palm's stem: a smooth taper (swollen at the foot), bent by curve (m of sideways reach at the top)."""
    r = random.Random(seed); a = r.uniform(0, math.tau); side = V((math.cos(a), math.sin(a), 0))
    path = [side * curve * (i / rings) ** 1.8 + V((0, 0, h * i / rings)) for i in range(rings + 1)]
    rads = [(r0 + (r1 - r0) * (i / rings) ** .8) * (1 + (swell - 1) * max(0, 1 - i / 2.5)) for i in range(rings + 1)]
    return tube(path, rads, seg), path[-1], (path[-1] - path[-2]).normalized()


def frond(L, droop, n, lw, seed, arch=.42, fold=.35, spear=False, ruffle=False):
    """A feather leaf along +x from the origin: a tapering rachis, then n pairs of leaflets folded in a V and hanging
    at their tips. droop bends the rachis down toward its end; arch is its initial rise."""
    r = random.Random(seed); m = Mesh()
    P = lambda u: V((L * u, 0, L * (arch * u - droop * u * u)))
    rach = [P(i / 10) for i in range(11)]; m.merge(tube(rach, [L * .012 * (1 - .8 * i / 10) + .004 for i in range(11)], 4))
    for i in range(n):
        u = .12 + .86 * (i + .5) / n; p = P(u); t = (P(u + .01) - P(u - .01)).normalized(); side = V((0, 1, 0)); nrm = t.cross(side).normalized()
        ln = L * lw * math.sin(math.pi * (.15 + .85 * u)) ** .8 * r.uniform(.9, 1.1)
        for s in (-1, 1):
            ang = math.radians((55 if not spear else 20) - 15 * u + r.uniform(-6, 6)) * (1 if not ruffle else r.uniform(.6, 1.4))
            dirv = (t * math.cos(ang) + side * s * math.sin(ang)); rise = (.25 if not spear else .5) - .5 * u
            dirv = (dirv + nrm * rise).normalized(); wid = ln * (.09 if not ruffle else .18)
            pts, ws = [], []
            for k in range(3):                       # along the leaflet: it droops toward its tip
                f = k / 2; q = p + dirv * ln * f - nrm * (ln * .22 * f * f); pts.append(q); ws.append(wid * math.sin(math.pi * (.2 + .8 * f)) ** .6 * (1 - .7 * f) + .002)
            perp = dirv.cross(nrm).normalized()
            vs = []
            for q, w in zip(pts, ws): vs += [q - perp * w + nrm * w * fold * s * 0, q + nrm * w * fold, q + perp * w]       # the V: the midrib raised
            fs = []
            for k in range(2):
                a, b = 3 * k, 3 * k + 3; fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
            m.add(vs, fs)
    return m


def feather_palm(h, crown, seed, kind, mats):
    """kind: coconut | solitaire | macarthur | ruffle. The MacArthur palm grows in a clump of stems."""
    if kind != 'macarthur': return _feather_one(h, crown, seed, kind, mats)
    r = random.Random(seed); by = {}
    for i in range(3):
        a = i * math.tau / 3 + r.uniform(-.4, .4); off = V((math.cos(a), math.sin(a), 0)) * (.18 if i else 0); lean = math.radians(r.uniform(3, 9)) if i else 0
        M = Matrix.Translation(off) @ Matrix.Rotation(lean, 4, V((-math.sin(a), math.cos(a), 0)))
        for m, mat in _feather_one(h * (1 if not i else r.uniform(.55, .9)), crown * (1 if not i else r.uniform(.75, .95)), seed * 7 + i, kind, mats):
            by.setdefault(mat.name, [Mesh(), mat])[0].merge(m, M)
    return [tuple(v) for v in by.values()]


def _feather_one(h, crown, seed, kind, mats):
    r = random.Random(seed); parts = []
    if kind == 'coconut': trunk, top, tdir = ringed_trunk(h, .2, .13, h * r.uniform(.12, .22), seed, 10, 16, 1.4); tm = mats['trunk_brown']
    elif kind == 'ruffle': trunk, top, tdir = ringed_trunk(h, .09, .07, h * .03, seed, 8, 10, 1.1); tm = mats['trunk_dark']
    else: trunk, top, tdir = ringed_trunk(h * .86, .1 if kind == 'solitaire' else .075, .085 if kind == 'solitaire' else .06, h * r.uniform(0, .05), seed, 9, 12, 1.15); tm = mats['trunk_grey']
    parts.append((trunk, tm)); head = top
    if kind in ('solitaire', 'macarthur'):            # the smooth green crownshaft
        cs = h * .14; shaft = tube([top + tdir * cs * i / 4 for i in range(5)], [top_r * f for top_r, f in [(.1 if kind == 'solitaire' else .075, x) for x in (1.05, 1.15, 1.12, 1.0, .75)]], 10)
        parts.append((shaft, mats['crownshaft'])); head = top + tdir * cs
        fruit = Mesh()                                 # the red fruit hanging below the shaft
        for k in range(2):
            a = r.uniform(0, math.tau); base = top + V((math.cos(a), math.sin(a), 0)) * .12
            for j in range(14): fruit.merge(icosa(base + V((math.cos(a) * r.uniform(.05, .3), math.sin(a) * r.uniform(.05, .3), -r.uniform(.05, .45))), .022, sub=0))
        parts.append((fruit, mats['palm_fruit']))
    if kind == 'coconut':
        nuts = Mesh()
        for k in range(r.randint(6, 10)):
            a = r.uniform(0, math.tau); nuts.merge(icosa(top + V((math.cos(a) * .2, math.sin(a) * .2, -r.uniform(.05, .3))), .1, 1.15, r))
        parts.append((nuts, mats['coconut']))
    green, dead = Mesh(), Mesh(); nf = dict(coconut=20, solitaire=10, macarthur=8, ruffle=12)[kind]
    M0 = Matrix.Translation(head) @ tdir.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for k in range(nf):
        age = k / nf; az = k * 2.39996 + r.uniform(-.1, .1)                # the golden angle: phyllotaxis
        tilt = math.radians(15 + 95 * age ** 1.2 + r.uniform(-8, 8)) if kind == 'coconut' else math.radians(20 + 70 * age + r.uniform(-8, 8))
        L = crown * r.uniform(.85, 1.08) * (1 if age > .1 else .75)
        droop = (.25 + .6 * age) * (1.2 if kind == 'coconut' else 1); spear = age < .08
        f = frond(L, droop, dict(coconut=26, solitaire=17, macarthur=16, ruffle=14)[kind], dict(coconut=.42, solitaire=.36, macarthur=.33, ruffle=.3)[kind], r.randint(0, 99999), arch=.5, spear=spear, ruffle=kind == 'ruffle')
        M = M0 @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Rotation(-(math.pi / 2 - tilt), 4, 'Y')
        green.merge(f, M)
    if kind == 'coconut':                                                   # one or two dead fronds hanging against the trunk
        for k in range(r.randint(1, 2)):
            az = r.uniform(0, math.tau); M = M0 @ Matrix.Translation((0, 0, -.15)) @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Rotation(math.radians(160), 4, 'Y')
            dead.merge(frond(crown * .8, .05, 22, .26, r.randint(0, 9999), arch=.05, spear=True), M)
    parts += [(green, mats['frond'])] + ([(dead, mats['frond_dead'])] if dead.v else [])
    return parts


def fan_leaf(R, span, segs, seed, split=.32, droop=.35, cupped=.18):
    """A costapalmate fan in its own frame: petiole end at the origin, blade spreading over +x, top face up.
    span: the fan's angle; segs: its folded segments, each a ridge between two valleys; split: the outer share where
    the segments part, narrow to a point and hang."""
    r = random.Random(seed); m = Mesh(); half = span / segs / 2
    rings = [0, .3, .62, 1 - split, 1 - split * .5, 1.0]
    for k in range(segs):
        a = -span / 2 + (k + .5) * span / segs; extra = r.uniform(.7, 1.4); vs = []
        for f in rings:
            free = max(0, (f - (1 - split)) / split)                     # 0 where the segment leaves the blade, 1 at its tip
            hw = half * (1 - .92 * free ** .8) * (1 if f > 0 else .2)
            for j, da in enumerate((-hw, 0, hw)):
                aa = a + da; rad = R * f; x, y = math.cos(aa) * rad, math.sin(aa) * rad
                z = rad * cupped * abs(math.sin(aa)) - R * droop * free ** 1.6 * extra * .9 - R * droop * .25 * (x / R) ** 2
                z += (R * .05 * min(1, f * 4) * (1 - .5 * free)) if j == 1 else 0           # the fold: a ridge down each segment
                vs.append((x + R * .08, y, z))
        n = len(rings); m.add(vs, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in range(2)])
    return m


def fan_palm(h, R, seed, kind, mats):
    """kind: livistona (round-leaf, glossy green, near-circular fans) | coccothrinax (tyre palm: small silver-backed fans)."""
    r = random.Random(seed); parts = []
    trunk, top, tdir = ringed_trunk(h, .12 if kind == 'livistona' else .07, .1 if kind == 'livistona' else .06, h * r.uniform(0, .06), seed, 9, 10, 1.15)
    parts.append((trunk, mats['trunk_grey' if kind == 'livistona' else 'trunk_dark']))
    leaves, pets = Mesh(), Mesh(); n = 12 if kind == 'livistona' else 11; M0 = Matrix.Translation(top) @ tdir.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for k in range(n):
        age = k / n; az = k * 2.39996; el = math.radians(78 - 95 * age + r.uniform(-8, 8)); pl = R * (1.1 if kind == 'livistona' else .7) * r.uniform(.8, 1.1)
        Mp = M0 @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Rotation(-el, 4, 'Y')
        pp = [Mp @ V((pl * t, 0, -pl * .12 * t * t)) for t in (0, .33, .66, 1)]; pets.merge(tube(pp, [.02, .016, .013, .011], 4))
        tip = pp[-1]; td = (pp[-1] - pp[-2]).normalized(); fr = td.to_track_quat('X', 'Z').to_matrix().to_4x4()
        Mf = Matrix.Translation(tip) @ fr @ Matrix.Rotation(math.radians(r.uniform(-15, 15)), 4, 'X') @ Matrix.Rotation(math.radians(25 + 25 * age), 4, 'Y')
        leaves.merge(fan_leaf(R * r.uniform(.9, 1.08), math.radians(300 if kind == 'livistona' else 270), 28 if kind == 'livistona' else 22, r.randint(0, 9999),
                              split=.32 if kind == 'livistona' else .5, droop=.3 + .2 * age), Mf)
    parts += [(pets, mats['petiole']), (leaves, mats['fan_green' if kind == 'livistona' else 'fan_silver'])]
    if kind == 'livistona':                     # a skirt of old leaf bases under the head
        skirt = Mesh()
        for k in range(10):
            a = k * math.tau / 10; skirt.merge(tube([top + V((0, 0, -.1)), top + V((math.cos(a) * .25, math.sin(a) * .25, -.55))], [.03, .012], 4))
        parts.append((skirt, mats['frond_dead']))
    return parts
