"""Architectural kit for the REDACTED rebuild, for Blender (bpy). Everything is in metres, Z up, north = +Y.

Mouldings are profiles swept along paths with mitred corners; columns are turned with entasis; walls are cut for
doors and windows by arc length round a room's outline, so rectangular and oval rooms are built the same way.
Proportions follow the Historic American Buildings Survey drawings of the White House (HABS DC-37, public domain).
"""
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

TAU = math.pi * 2
FT = 0.3048
TEX = Path(__file__).resolve().parent.parent.parent / 'site' / 'tex'


# ------------------------------------------------------------------ profiles (s away from the wall, t up it)
class Profile:
    def __init__(self, s=0.0, t=0.0):
        self.pts = [(s, t)]

    @property
    def last(self):
        return self.pts[-1]

    def to(self, s, t):
        if abs(s - self.last[0]) + abs(t - self.last[1]) > 1e-7: self.pts.append((s, t))
        return self

    def up(self, h): return self.to(self.last[0], self.last[1] + h)
    def out(self, w): return self.to(self.last[0] + w, self.last[1])
    def fillet(self, w, h): return self.out(w).up(h)

    def curve(self, w, h, f, n=6):
        s0, t0 = self.last
        for i in range(1, n + 1):
            a, b = f(i / n); self.to(s0 + w * a, t0 + h * b)
        return self

    def ovolo(self, w, h, n=5): return self.curve(w, h, lambda u: (math.sin(u * math.pi / 2), 1 - math.cos(u * math.pi / 2)), n)
    def cove(self, w, h, n=5): return self.curve(w, h, lambda u: (1 - math.cos(u * math.pi / 2), math.sin(u * math.pi / 2)), n)
    def cyma_recta(self, w, h, n=8): return self.curve(w, h, lambda u: ((1 - math.cos(math.pi * u)) / 2, u), n)
    def cyma_reversa(self, w, h, n=8): return self.curve(w, h, lambda u: (u, (1 - math.cos(math.pi * u)) / 2), n)
    def torus(self, r, n=7): return self.curve(r, 2 * r, lambda u: (math.sin(math.pi * u), 1 - math.cos(math.pi * u)), n)
    def scotia(self, r, n=7): return self.curve(-r, 2 * r, lambda u: (math.sin(math.pi * u), 1 - math.cos(math.pi * u)), n)
    def back(self): return self.to(self.pts[0][0], self.last[1])

    def scaled(self, k, kt=None):
        p = Profile(); p.pts = [(s * k, t * (kt if kt is not None else k)) for s, t in self.pts]; return p

    def moved(self, ds, dt):
        p = Profile(); p.pts = [(s + ds, t + dt) for s, t in self.pts]; return p

    def flipped(self):  # mirror in t: a cornice profile becomes a base profile
        h = self.height; p = Profile(); p.pts = [(s, h - t) for s, t in reversed(self.pts)]; return p

    @property
    def height(self): return max(t for _, t in self.pts) - min(t for _, t in self.pts)
    @property
    def depth(self): return max(s for s, _ in self.pts)


# Interior cornice at unit height: bed mould, dentil band, ovolo, corona, cyma crown.
CORNICE = (Profile().fillet(.04, .03).cyma_reversa(.07, .09).fillet(.015, .02).up(.13).fillet(.02, .02).ovolo(.12, .1)
           .fillet(.02, .015).out(.3).up(.17).fillet(.025, .02).cyma_recta(.16, .2).up(.03).back())
DENTILS = dict(t0=.14, t1=.27, s=.155)
FRIEZE = Profile().fillet(.05, .18).fillet(.025, .22).ovolo(.04, .05).fillet(.015, .03).to(.03, .33).up(.62).to(0, 1.43)   # architrave + frieze, in cornice heights
BASEBOARD = Profile().out(.03).up(.16).fillet(.006, .012).cyma_reversa(-.022, .045).up(.01).back()
CHAIR_RAIL = Profile().cove(.018, .018).fillet(.006, .005).torus(.018).fillet(-.004, .005).cyma_reversa(-.016, .018).back()
ARCHITRAVE = Profile().up(.045).out(.012).cyma_reversa(.028, .012).out(.06).fillet(.012, .006).out(.035).up(.004).cyma_recta(.045, .02).out(.014).to(.20, 0)  # s across the face, t proud of the wall
PANEL_MOULD = Profile().up(.007).cyma_reversa(.02, .014).torus(.006).to(.05, 0)
ATTIC_BASE = Profile().to(.58, 0).up(.08).torus(.045, 5).fillet(-.04, .008).scotia(.035, 5).fillet(.01, .01).torus(.035, 5).fillet(-.02, .01).cove(-.03, .03, 3).back()   # unit diameter
DORIC_CAP = Profile().to(.5, 0).torus(.025, 4).fillet(-.015, .1).fillet(.02, .015).fillet(-.005, .01).ovolo(.12, .12).up(.01).back()
IONIC_ECHINUS = Profile().to(.5, 0).torus(.03, 4).fillet(-.02, .01).ovolo(.1, .1).up(.03).to(0, .2)


# ------------------------------------------------------------------ mesh buffer
class Geo:
    """Vertices and faces gathered before they become one Blender mesh."""
    def __init__(self):
        self.v, self.f = [], []

    def add(self, verts, faces):
        o = len(self.v); self.v.extend([tuple(map(float, p)) for p in verts]); self.f.extend([tuple(i + o for i in f) for f in faces]); return self

    def merge(self, other, M=None):
        vs = other.v if M is None else [tuple(M @ Vector(p)) for p in other.v]
        fs = other.f
        if M is not None and M.determinant() < 0: fs = [tuple(reversed(f)) for f in fs]
        return self.add(vs, fs)

    def box(self, x0, x1, y0, y1, z0, z1):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        return self.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def quad(self, a, b, c, d): return self.add([a, b, c, d], [(0, 1, 2, 3)])

    def obj(self, name, mat=None, smooth=35, coll=None, uv_scale=1.0, weld=True):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        if weld or True:
            bm = bmesh.new(); bm.from_mesh(me)
            if weld: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if False else None
            bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob)
        if smooth:
            for p in me.polygons: p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(smooth))
        box_uv(me, uv_scale)
        if mat: me.materials.append(mat)
        return ob


def box_uv(me, scale=1.0):
    """World-space box projection, in metres / scale."""
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = ((co.y, co.z) if ax == 0 else (co.x, co.z) if ax == 1 else (co.x, co.y))
            uv.data[li].uv = (u / scale, v / scale)


# ------------------------------------------------------------------ sweeps and turnings
def sweep(profile, path, closed=False, up=(0, 0, 1), side=1, toward=None, caps=True):
    """Carry a profile along a polyline. s runs along cross(tangent, up) * side (or toward the given point), t along up."""
    P = [Vector(p) for p in path]; up = Vector(up).normalized(); n = len(P); segs = n if closed else n - 1
    T = [(P[(j + 1) % n] - P[j]).normalized() for j in range(segs)]
    S = [T[j].cross(up).normalized() * side for j in range(segs)]
    if toward is not None:
        c = (P[0] + P[1]) / 2
        if S[0].dot(Vector(toward) - c) < 0: S = [-s for s in S]
    def miter(i):
        a = S[(i - 1) % segs] if (closed or i > 0) else None; b = S[i % segs] if (closed or i < segs) else None
        if a is None: return b.copy()
        if b is None: return a.copy()
        m = a + b
        if m.length < 1e-6: return b.copy()
        m.normalize(); return m / max(m.dot(b), .25)
    pr = profile.pts; k = len(pr); g = Geo(); rings = n + 1 if closed else n
    verts = []
    for i in range(n):
        m = miter(i)
        verts += [P[i] + m * s + up * t for s, t in pr]
    faces = []
    for j in range(segs):
        a0 = j * k; b0 = ((j + 1) % n) * k
        for e in range(k - 1): faces.append((a0 + e, b0 + e, b0 + e + 1, a0 + e + 1))
    g.add(verts, faces)
    if not closed and caps: g.add(verts[:k], [tuple(range(k))]); g.add(verts[-k:], [tuple(reversed(range(k)))])
    return fix_winding(g)


def fix_winding(g):
    """Make all faces of a closed or open strip consistent and outward (bmesh normal recalculation)."""
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in g.v]
    for f in g.f:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update(); out = Geo(); out.v = [tuple(v.co) for v in bm.verts]; out.f = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return out


def lathe(profile, seg=32, a0=0.0, a1=TAU, exact=False):
    if 8 <= seg < 28 and not exact:                               # turned things read as round, not as a dozen facets (9 Dec 2026); a knob needs fewer sides than a vase
        rmax = max(p[0] for p in profile.pts); seg = 28 if rmax > .04 else 18 if rmax > .012 else max(seg, 10)
    pr = profile.pts; k = len(pr); g = Geo(); full = abs(a1 - a0 - TAU) < 1e-6; n = seg if full else seg + 1
    verts = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / seg; c, s = math.cos(a), math.sin(a)
        verts += [(r * c, r * s, z) for r, z in pr]
    faces = []
    for i in range(seg):
        a = (i % n) * k; b = ((i + 1) % n) * k
        for e in range(k - 1):
            if pr[e][0] < 1e-9 and pr[e + 1][0] < 1e-9: continue
            faces.append((a + e, b + e, b + e + 1, a + e + 1))
    g.add(verts, faces); return fix_winding(g)


def shaft(d, h, taper=.84, flutes=0, seg=32):
    """Column shaft with entasis; fluted when flutes > 0."""
    rings = 16; around = flutes * 8 if flutes else seg; g = Geo(); verts = []
    for i in range(rings + 1):
        y = h * i / rings; u = y / h
        R = d / 2 * (1 if u < 1 / 3 else 1 - (1 - taper) * math.sin((u - 1 / 3) * 1.5 * math.pi / 2) ** 1.4)
        fade = min(1, min(y, h - y) / (h * .04))
        for k in range(around):
            a = TAU * k / around; rr = R
            if flutes:
                f = (k % 8) / 8; w = .78
                if (1 - w) / 2 < f < 1 - (1 - w) / 2: x = (f - .5) / (w / 2); rr -= R * .055 * math.sqrt(max(0, 1 - x * x)) * fade
            verts.append((math.cos(a) * rr, math.sin(a) * rr, y))
    faces = [(i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k) for i in range(rings) for k in range(around)]
    g.add(verts, faces); return g


def volute(R, depth):
    """A scroll facing +Y... built in the XZ plane, centre at the origin."""
    g = Geo(); turns, N, tr = 2.4, 40, R * .075
    pts = [(math.sin(i / N * turns * TAU) * R * .92 * .42 ** (i / N * turns), 0, -math.cos(i / N * turns * TAU) * R * .92 * .42 ** (i / N * turns)) for i in range(N + 1)]
    for a, b in zip(pts[:-1], pts[1:]):
        A, B = Vector(a), Vector(b); t = (B - A).normalized(); n1 = Vector((0, 1, 0)); n2 = t.cross(n1)
        ring = lambda p: [p + n1 * (tr * math.cos(q) + depth * .5) + n2 * tr * math.sin(q) for q in (0, TAU / 4, TAU / 2, 3 * TAU / 4)]
        ra, rb = ring(A), ring(B); g.add(ra + rb, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    disc = lathe(Profile().to(R, 0).up(depth).to(0, depth), 20); M = Matrix.Rotation(-math.pi / 2, 4, 'X')
    g.merge(disc, M); return g


def capital(order):
    """Capital at unit neck diameter, base at z=0. Returns (Geo, height)."""
    g = Geo()
    if order == 'doric':
        g.merge(lathe(DORIC_CAP, 28)); g.box(-.7, .7, -.7, .7, .305, .405); return g, .405
    if order == 'ionic':
        g.merge(lathe(IONIC_ECHINUS, 28))
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            g.merge(volute(.2, .08), Matrix.Translation((math.cos(a) * .5, math.sin(a) * .5, .04)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z'))
        ab = Profile().cyma_reversa(.06, .054).up(.042).back()
        g.merge(sweep(ab, [(-.5, -.5, .2), (.5, -.5, .2), (.5, .5, .2), (-.5, .5, .2)], closed=True, toward=(5, -.5, .2)))
        g.box(-.5, .5, -.5, .5, .2, .2 + ab.height); return g, .2 + ab.height
    # corinthian: bell, two rows of acanthus, corner volutes, concave abacus (simplified to a moulded square)
    bell = Profile().to(.5, 0).torus(.025, 4).up(.01).curve(.12, .9, lambda u: (u * u, u), 8).up(.02).back()
    g.merge(lathe(bell, 24))
    for row in range(2):
        n, h, w = 8, (.66 if row else .4), (.26 if row else .3)
        for k in range(n):
            a = (k + row * .5) / n * TAU; leaf = Geo(); rows, cols = 6, 3; lv = []
            for i in range(rows + 1):
                v = i / rows; wid = math.sin(math.pi * min(1, v * 1.15)) * (1 + .18 * math.sin(v * 18)) * w
                for j in range(cols + 1):
                    x = (j / cols - .5); lv.append((x * wid, .5 * v ** 3 * h + abs(x) * .06 * w - .04 * v * h, v * h))
            leaf.add(lv, [(i * (cols + 1) + j, i * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j) for i in range(rows) for j in range(cols)])
            r = .53 + row * .02
            g.merge(leaf, Matrix.Translation((math.cos(a) * r, math.sin(a) * r, .06)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z'))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        g.merge(volute(.09, .05), Matrix.Translation((math.cos(a) * .7, math.sin(a) * .7, .84)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z'))
    ab = Profile().cyma_reversa(.05, .045).up(.035).back()
    g.merge(sweep(ab, [(-.58, -.58, .98), (.58, -.58, .98), (.58, .58, .98), (-.58, .58, .98)], closed=True, toward=(5, -.58, .98)))
    g.box(-.58, .58, -.58, .58, .98, .98 + ab.height); return g, .98 + ab.height


def column(order, d, h, flutes=0):
    """(shaft Geo, trim Geo) for a column of foot diameter d and overall height h, standing on z=0."""
    neck = d * .84; cap, ch = capital(order); ch *= neck; bh = .368 * d
    sh = Geo().merge(shaft(d, h - bh - ch, flutes=flutes), Matrix.Translation((0, 0, bh)))
    trim = Geo().merge(cap, Matrix.Translation((0, 0, h - ch)) @ Matrix.Scale(neck, 4))
    base = Geo().merge(lathe(ATTIC_BASE, 28)); base.box(-.68, .68, -.68, .68, 0, .08)
    trim.merge(base, Matrix.Scale(d, 4)); return sh, trim


def pilaster(order, w, p, h, flutes=7):
    """Flat pilaster against a wall in the XZ plane, projecting toward -Y... local: x along the wall, y out (+), z up."""
    cap, ch = capital(order); ch *= w * .92; bh = .368 * w; g = Geo(); L = h - bh - ch
    pts = [(-w / 2, 0), (-w / 2, p)]
    if flutes:
        edge = w * .1; fw = (w - 2 * edge) / flutes; r = fw * .38
        for k in range(flutes):
            c = -w / 2 + edge + fw * (k + .5); pts.append((c - r, p))
            pts += [(c - r * math.cos(q), p - r * math.sin(q) * .9) for q in np.linspace(0, math.pi, 7)[1:-1]]; pts.append((c + r, p))
    pts += [(w / 2, p), (w / 2, 0)]; n = len(pts)
    g.add([(x, y, bh) for x, y in pts] + [(x, y, bh + L) for x, y in pts], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    sq = Matrix.Diagonal((w * .92, p * 1.7, w * .92, 1))
    trim = Geo().merge(cap, Matrix.Translation((0, 0, h - ch)) @ sq)
    base = Geo().merge(lathe(ATTIC_BASE, 24)); base.box(-.68, .68, -.68, .68, 0, .08)
    trim.merge(base, Matrix.Diagonal((w, p * 1.5, w, 1))); return fix_winding(g), trim


# ------------------------------------------------------------------ rooms
class Outline:
    """A room's inner outline, counter-clockwise seen from above, addressed by arc length."""
    def __init__(self, pts):
        self.p = [Vector((x, y, 0)) for x, y in pts]; n = len(self.p)
        self.seg = []; a = 0
        for i in range(n):
            p, q = self.p[i], self.p[(i + 1) % n]; L = (q - p).length; t = (q - p) / L
            self.seg.append(dict(i=i, p=p, q=q, L=L, t=t, n=Vector((-t.y, t.x, 0)), a0=a)); a += L   # n points into the room
        self.P = a; self.c = sum(self.p, Vector()) / n
        self.rect = n == 4

    @classmethod
    def rect_(cls, x0, y0, x1, y1): return cls([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    @classmethod
    def oval(cls, cx, cy, rx, ry, n=64): return cls([(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n)])

    def seg_at(self, a):
        a %= self.P
        for s in self.seg:
            if a < s['a0'] + s['L'] + 1e-9: return s
        return self.seg[-1]

    def at(self, a, z=0.0, out=0.0):
        s = self.seg_at(a); u = (a % self.P) - s['a0']; p = s['p'] + s['t'] * u + s['n'] * out; return Vector((p.x, p.y, z))

    def frame(self, a, z=0.0, out=0.0):
        """Matrix whose x runs along the wall, y into the room, z up, at arc position a."""
        s = self.seg_at(a); t, n = s['t'], s['n']; p = self.at(a, z, out)
        return Matrix(((t.x, n.x, 0, p.x), (t.y, n.y, 0, p.y), (0, 0, 1, p.z), (0, 0, 0, 1)))

    def project(self, x, y):
        best = None
        for s in self.seg:
            u = max(0, min(s['L'], (Vector((x, y, 0)) - s['p']).dot(s['t']))); d = (s['p'] + s['t'] * u - Vector((x, y, 0))).length
            if best is None or d < best[0]: best = (d, s['a0'] + u)
        return best[1]

    def path(self, a0, a1, z=0.0, out=0.0):
        """Polyline along the walls from a0 to a1 (a1 > a0), corners included."""
        mid = []
        for s in self.seg:
            for k in (0, 1):
                a = s['a0'] + k * self.P
                if a0 + 1e-4 < a < a1 - 1e-4: mid.append((a, self.at(a + 1e-7, z, out) if out == 0 else self._corner(s, z, out)))
        return [self.at(a0, z, out)] + [p for _, p in sorted(mid, key=lambda m: m[0])] + [self.at(a1 - 1e-9, z, out)]   # in arc order, also when the run passes the outline's start

    def _corner(self, s, z, out):
        prev = self.seg[s['i'] - 1]; m = (prev['n'] + s['n']); m.normalize(); m = m / max(m.dot(s['n']), .25); p = s['p'] + m * out; return Vector((p.x, p.y, z))

    def loop(self, z=0.0, out=0.0): return [self._corner(s, z, out) for s in self.seg]


def wall_geo(o, h, openings, z0=0.0):
    """Wall faces (facing into the room) round outline o, cut by openings [(a, w, zb, zt)], a = arc position of the centre."""
    g = Geo()
    cuts = sorted([((a - w / 2) % o.P, w, zb, zt) for a, w, zb, zt in openings])
    for s in o.seg:
        us = {0.0, s['L']}; mine = []
        for a0, w, zb, zt in cuts:
            for shift in (0, -o.P, o.P):
                u0, u1 = a0 + shift - s['a0'], a0 + shift + w - s['a0']
                if u1 > 1e-6 and u0 < s['L'] - 1e-6: u0c, u1c = max(0, u0), min(s['L'], u1); mine.append((u0c, u1c, zb, zt)); us |= {u0c, u1c}
        us = sorted(us); zs = sorted({z0, z0 + h} | {z0 + zb for *_, zb, _ in mine} | {z0 + zt for *_, zt in mine})
        for ua, ub in zip(us[:-1], us[1:]):
            if ub - ua < 1e-6: continue
            for za, zb_ in zip(zs[:-1], zs[1:]):
                um, zm = (ua + ub) / 2, (za + zb_) / 2 - z0
                if any(u0 <= um <= u1 and zb <= zm <= zt for u0, u1, zb, zt in mine): continue
                P = lambda u, z: tuple(s['p'] + s['t'] * u + Vector((0, 0, z)))
                g.quad(P(ua, za), P(ub, za), P(ub, zb_), P(ua, zb_))
    return g


def reveal_geo(o, a, w, zb, zt, depth, sill=True):
    """The lining of an opening through the wall thickness (jambs, head, and sill or threshold)."""
    g = Geo(); M = o.frame(a)
    P = lambda x, y, z: tuple(M @ Vector((x, y, z)))
    g.quad(P(-w / 2, 0, zb), P(-w / 2, -depth, zb), P(-w / 2, -depth, zt), P(-w / 2, 0, zt))
    g.quad(P(w / 2, -depth, zb), P(w / 2, 0, zb), P(w / 2, 0, zt), P(w / 2, -depth, zt))
    g.quad(P(-w / 2, 0, zt), P(-w / 2, -depth, zt), P(w / 2, -depth, zt), P(w / 2, 0, zt))
    if sill: g.quad(P(-w / 2, -depth, zb), P(-w / 2, 0, zb), P(w / 2, 0, zb), P(w / 2, -depth, zb))
    return g


def flat_geo(o, z, down=False):
    """Floor (facing up) or ceiling (facing down) of an outline."""
    pts = [tuple(Vector((p.x, p.y, z))) for p in o.p]; n = len(pts)
    return Geo().add(pts, [tuple(range(n)) if not down else tuple(reversed(range(n)))])


def free_runs(o, blocked, margin=0.0):
    """Arc intervals of the outline not covered by blocked [(a, w)], as (a0, a1) with a1 > a0 (may pass P)."""
    iv = sorted(((a - w / 2 - margin) % o.P, w + 2 * margin) for a, w in blocked)
    if not iv: return [(0.0, o.P)]
    runs = []
    for k, (a0, w) in enumerate(iv):
        end = a0 + w; nxt = iv[(k + 1) % len(iv)][0] + (o.P if k == len(iv) - 1 else 0)
        if nxt - end > 1e-3: runs.append((end, nxt))
    return runs


def moulding(o, profile, z, blocked=(), margin=0.0, out=0.0):
    """A moulding swept round the room at height z, broken at the blocked openings."""
    g = Geo()
    if not blocked:
        return g.merge(sweep(profile.moved(out, 0) if out else profile, o.loop(z), closed=True, toward=tuple(o.c) [:2] + (z,)))
    for a0, a1 in free_runs(o, blocked, margin):
        if a1 - a0 < .05: continue
        pts = o.path(a0, a1, z)
        if len(pts) >= 2: g.merge(sweep(profile, pts, toward=tuple(o.c)[:2] + (z,)))
    return g


def frame_rect(profile, w, h):
    """A moulded rectangle lying on a wall (local x along, z up, y out), bottom-centre at the origin."""
    return sweep(profile, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], closed=True, up=(0, 1, 0), toward=(0, 0, h / 2))


def architrave(profile, w, h):
    """Architrave up both jambs and across the head of an opening (local frame as frame_rect); the profile runs outward."""
    return sweep(profile, [(-w / 2, 0, 0), (-w / 2, 0, h), (w / 2, 0, h), (w / 2, 0, 0)], up=(0, 1, 0), toward=(-w, 0, h / 2))


def cap(profile, w, d, z):
    """A small cornice across the top of a door or window, returned to the wall at both ends (local frame)."""
    g = sweep(profile, [(-w / 2, 0, z), (-w / 2, d, z), (w / 2, d, z), (w / 2, 0, z)], toward=(0, 5, z)); g.box(-w / 2, w / 2, 0, d, z + profile.height - .002, z + profile.height); return g


def sash(w, h, cols, rows, bar=.03, frame=.07, depth=.05):
    """Glazed sash in the local wall frame: (wood Geo, glass Geo)."""
    wood, glass = Geo(), Geo(); x0, x1 = -w / 2, w / 2
    wood.box(x0, x1, -depth / 2, depth / 2, 0, frame); wood.box(x0, x1, -depth / 2, depth / 2, h - frame, h); wood.box(x0, x0 + frame, -depth / 2, depth / 2, 0, h); wood.box(x1 - frame, x1, -depth / 2, depth / 2, 0, h)
    iw, ih = w - 2 * frame, h - 2 * frame
    for c in range(1, cols): x = x0 + frame + iw * c / cols; wood.box(x - bar / 2, x + bar / 2, -depth * .4, depth * .4, frame, h - frame)
    for r in range(1, rows): z = frame + ih * r / rows; wood.box(x0 + frame, x1 - frame, -depth * .4, depth * .4, z - bar / 2, z + bar / 2)
    wood.box(x0 + frame, x1 - frame, -depth * .55, depth * .55, h / 2 - bar, h / 2 + bar)
    glass.quad((x0 + frame, 0, frame), (x1 - frame, 0, frame), (x1 - frame, 0, h - frame), (x0 + frame, 0, h - frame)); return wood, glass


def door_leaf(w, h, t=.055, panels=((.12, .42), (.47, .93))):
    """A panelled door leaf hinged at local x=0, opening along +x; panels are sunk and moulded on both faces."""
    g = Geo(); g.box(0, w, -t / 2, t / 2, 0, h); st = .13
    for zb, zt in panels:
        for side in (-1, 1):
            fr = frame_rect(PANEL_MOULD.scaled(.9), w - 2 * st, (zt - zb) * h)
            g.merge(fr, Matrix.Translation((w / 2, side * t / 2, zb * h)) @ Matrix.Diagonal((1, side, 1, 1)))
    return g


def curtain(w, h, folds=7, amp=.06):
    g = Geo(); nx, nz = folds * 8, 10; v = []
    for j in range(nz + 1):
        z = h * j / nz; flare = 1 + .5 * (1 - z / h)
        for i in range(nx + 1):
            x = (i / nx - .5) * w; v.append((x * (1 + .08 * (1 - z / h)), math.sin((i / nx) * folds * TAU) * amp * flare + amp * 1.6, z))
    g.add(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]); return g


# ------------------------------------------------------------------ materials
_MATS = {}

# ------------------------------------------------------------------ variation: builders draw small differences from here
# None while the first (reference) copy of a kind is built, so it stays exactly as designed; a seeded Random for its variants.
VAR = None
VIDX, _NPICK = 0, 0


def set_var(seed, idx=0):
    """Variant idx draws from Random(seed); its first pick() (a builder's main choice: its form) takes option idx, so
    the versions of a kind differ in form, not only in detail."""
    global VAR, VIDX, _NPICK
    VAR = None if seed is None else __import__('random').Random(seed); VIDX, _NPICK = idx, 0


def vary(x, f=.05):
    """x, or within f of it (a fraction) in a variant."""
    return x if VAR is None else x * (1 + VAR.uniform(-f, f))


def pick(*opts):
    """The first option, or any of them in a variant."""
    global _NPICK
    if VAR is None: return opts[0]
    _NPICK += 1
    return opts[VIDX % len(opts)] if _NPICK == 1 else VAR.choice(opts)


def chance(p):
    return False if VAR is None else VAR.random() < p


def between(a, b):
    return (a + b) / 2 if VAR is None else VAR.uniform(a, b)

def image(path, colorspace='sRGB'):
    img = bpy.data.images.get(Path(path).name) or bpy.data.images.load(str(path)); img.colorspace_settings.name = colorspace; return img


def material(name, color=(0.8, 0.8, 0.8), rough=.5, metal=0.0, tex=None, tex_scale=1.0, emit=None, emit_strength=1.0, tint=None, bump=.6, alpha=1.0, spec=.5, neutral=False):
    """Principled material; tex names a Poly Haven set in site/tex (name_diff/_nor/_arm.jpg). neutral: use the set's grey
    copy (name_ndiff.jpg, mean 0.86, from scripts/neutral_tex.py) tinted to `color`, so a weave or a grain takes any colour."""
    if name in _MATS: return _MATS[name]
    if neutral and tex and (TEX / f'{tex}_ndiff.jpg').exists(): tint = tuple(min(1.0, c / .86) for c in color)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if tex and (TEX / f'{tex}_diff.jpg').exists():
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tex_scale,) * 3; nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        d = nt.nodes.new('ShaderNodeTexImage'); d.image = image(TEX / f"{tex}_{'ndiff' if neutral and (TEX / f'{tex}_ndiff.jpg').exists() else 'diff'}.jpg"); nt.links.new(mp.outputs['Vector'], d.inputs['Vector'])
        if tint:
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; mix.inputs[7].default_value = (*tint, 1)   # exports as the glTF colour factor
            nt.links.new(d.outputs['Color'], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
        else: nt.links.new(d.outputs['Color'], b.inputs['Base Color'])
        if (TEX / f'{tex}_arm.jpg').exists():
            a = nt.nodes.new('ShaderNodeTexImage'); a.image = image(TEX / f'{tex}_arm.jpg', 'Non-Color'); nt.links.new(mp.outputs['Vector'], a.inputs['Vector'])
            sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs['Color'], sep.inputs['Color'])
            mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = rough * 2; nt.links.new(sep.outputs['Green'], mul.inputs[0]); nt.links.new(mul.outputs['Value'], b.inputs['Roughness'])
        if (TEX / f'{tex}_nor.jpg').exists():
            nn = nt.nodes.new('ShaderNodeTexImage'); nn.image = image(TEX / f'{tex}_nor.jpg', 'Non-Color'); nt.links.new(mp.outputs['Vector'], nn.inputs['Vector'])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; nt.links.new(nn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    _MATS[name] = m; return m
