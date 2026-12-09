"""The Executive Residence, State Floor, at its real size, for the REDACTED rebuild.

    blender-python house.py -- OUT_DIR [--render]      # writes OUT_DIR/state_floor.blend and preview stills

Plan dimensions after the HABS DC-37 first-floor plan (interior 165' x 80', walls about 3' thick outside and 18"
within): East Room 79' x 37', State Dining Room 48' x 36', Cross Hall 18' wide, Entrance Hall 44' x 32', the oval
Blue Room 30' x 40' between the Green and Red Rooms. Origin at the centre of the house, north = +Y, floor at z = 0.
Each room is a sealed shell with its own collection; doorways are lined through the wall's thickness.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Matrix, Vector

import kit as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = Path(argv[0]) if argv else Path('.')
bpy.ops.wm.read_factory_settings(use_empty=True)
T = Matrix.Translation

# ------------------------------------------------------------------ materials
M = dict(
    paint=K.material('paint_cream', (.82, .79, .70), .55),
    white=K.material('paint_white', (.86, .85, .81), .5),
    gilt=K.material('gilt', (1.0, .76, .33), .28, 1.0),
    plaster=K.material('ceiling_plaster', (.88, .87, .83), .7),
    marble=K.material('marble_floor', tex='tennessee_marble', tex_scale=2.44, rough=.11, bump=.25),
    stone=K.material('hall_stone', (.80, .77, .70), .35),
    parquet=K.material('oak_parquet', tex='herringbone_parquet', tex_scale=2.0, rough=.42, bump=.3, tint=(.62, .5, .4)),
    mahogany=K.material('mahogany', (.16, .05, .03), .22),
    green=K.material('silk_green', tex='quatrefoil_jacquard_fabric', tex_scale=.9, tint=(.25, .52, .33), rough=.5),
    red=K.material('silk_red', tex='quatrefoil_jacquard_fabric', tex_scale=.9, tint=(.62, .08, .09), rough=.5),
    brown=K.material('silk_brown', tex='quatrefoil_jacquard_fabric', tex_scale=.9, tint=(.2, .125, .085), rough=.55),
    blue=K.material('paint_blue', (.75, .76, .72), .5),
    carpet=K.material('red_carpet', tex='poly_wool_herringbone', tex_scale=.5, tint=(.55, .04, .05), rough=.6),
    glass=K.material('night_glass', (.01, .012, .02), .03, 0, emit=(.02, .035, .07), emit_strength=1.0),
    gold_silk=K.material('gold_silk', tex='quatrefoil_jacquard_fabric', tex_scale=.7, tint=(.85, .62, .22), rough=.45),
    bulb=K.material('bulb', (1, .9, .7), .3, emit=(1, .82, .55), emit_strength=40),
    black=K.material('void', (.0, .0, .0), .9, spec=0),
    block=K.material('painted_block', (.74, .74, .71), .7), slab=K.material('grey_slab', (.3, .31, .32), .55), soffit=K.material('soffit', (.62, .62, .6), .8), steel_grey=K.material('steel_grey', (.33, .34, .36), .45),
)
H_STATE = 5.6
WALL_OUT, WALL_IN = .9, .45
X1, Y1 = 24.7, 12.1   # inner faces of the outside walls

# ------------------------------------------------------------------ the plan
R = K.Outline.rect_
ROOMS = dict(
    east_room=dict(name='East Room', o=R(13.5, -Y1, X1, Y1), h=6.1, wall='white', floor='parquet', order='corinthian', bay=4.03, cornice=.62, curtain='gold_silk', mantels=[('W', -6.05), ('W', 6.05), ('E', -6.05), ('E', 6.05)], lights=[(0, -8.07), (0, 0), (0, 8.07)]),
    halls=dict(name='Entrance Hall and Cross Hall', o=K.Outline([(-12.4, -3.15), (13.05, -3.15), (13.05, 2.35), (6.7, 2.35), (6.7, Y1), (-6.7, Y1), (-6.7, 2.35), (-12.4, 2.35)]), h=H_STATE, wall='stone', floor='marble', order='doric', cornice=.5, curtain='red', lights=[(-6, -.4), (6.3, -.4), (0, 7.3)]),
    blue_room=dict(name='Blue Room', o=K.Outline.oval(0, -9.7, 4.6, 6.1, 72), h=H_STATE, wall='blue', floor='parquet', cornice=.48, curtain='gold_silk', lights=[(0, 0)]),
    green_room=dict(name='Green Room', o=R(5.5, -Y1, 13.05, -3.6), h=H_STATE, wall='green', floor='parquet', cornice=.45, curtain='green', mantels=[('E', 0)], lights=[(0, 0)]),
    red_room=dict(name='Red Room', o=R(-12.4, -Y1, -5.5, -3.6), h=H_STATE, wall='red', floor='parquet', cornice=.45, curtain='red', mantels=[('W', 0)], lights=[(0, 0)]),
    state_dining=dict(name='State Dining Room', o=R(-X1, -Y1, -12.85, -1.1), h=H_STATE, wall='paint', floor='parquet', order='corinthian', bay=3.67, cornice=.55, curtain='gold_silk', mantels=[('W', 0)], lights=[(0, 0)]),
    pantry=dict(name="Butler's Pantry", o=R(-15.75, 3.3, -7.15, 6.2), h=3.6, wall='white', floor='marble', cornice=.3, curtain='red', lights=[]),
    family_dining=dict(name='Family Dining Room', o=R(-X1, 3.2, -16.2, Y1), h=H_STATE, wall='paint', floor='parquet', cornice=.42, curtain='gold_silk', mantels=[('W', 0)], lights=[(0, 0)]),
    grand_stair=dict(name='Grand Staircase', o=R(7.15, 2.8, 13.05, Y1), h=H_STATE, wall='stone', floor='marble', cornice=.42, curtain='red', lights=[(0, 0)]),
)
# doorways: (room a, room b, x, y, width, height); the point lies on the wall between them
DOORS = [
    ('halls', 'east_room', 13.27, -.4, 2.3, 3.7), ('halls', 'state_dining', -12.62, -2.1, 1.9, 3.5), ('halls', 'blue_room', 0, -3.37, 1.7, 3.4),
    ('halls', 'green_room', 9.3, -3.37, 1.5, 3.3), ('halls', 'red_room', -9.0, -3.37, 1.5, 3.3), ('halls', 'grand_stair', 6.92, 7.4, 2.6, 3.9),
    ('green_room', 'east_room', 13.27, -10.3, 1.5, 3.3), ('red_room', 'state_dining', -12.62, -10.3, 1.5, 3.3),
    ('state_dining', 'family_dining', -20.4, 1.05, 1.5, 3.3), ('halls', 'pantry', -6.92, 5.25, 1.3, 2.6), ('pantry', 'family_dining', -15.97, 4.1, 1.3, 2.6), ('halls', None, 0, Y1 + WALL_OUT / 2, 2.0, 3.9),
]
# Blue Room's doors to Green and Red pass through the oval's flanks
DOORS += [('blue_room', 'green_room', 5.05, -9.7, 1.3, 3.2), ('blue_room', 'red_room', -5.05, -9.7, 1.3, 3.2)]
# windows: (room, x, y) on an outside wall; sill and head follow the State Floor's tall sashes
WINDOWS = [('east_room', x, Y1) for x in (16.3, 21.9)] + [('east_room', x, -Y1) for x in (16.3, 21.9)] + [('east_room', X1, y) for y in (-9.1, -3.0, 3.0, 9.1)] \
    + [('halls', x, Y1) for x in (-4.4, 4.4)] + [('grand_stair', 10.1, Y1)] + [('family_dining', x, Y1) for x in (-22.5, -18.4)] + [('family_dining', -X1, 7.6)] \
    + [('green_room', x, -Y1) for x in (7.4, 11.2)] + [('red_room', x, -Y1) for x in (-11.2, -7.4)] + [('state_dining', x, -Y1) for x in (-22.2, -18.8, -15.4)] + [('state_dining', -X1, y) for y in (-9.4, -4.0)] \
    + [('blue_room', 4.6 * math.cos(a), -9.7 + 6.1 * math.sin(a)) for a in (math.radians(-90), math.radians(-52), math.radians(-128))]
WIN = dict(w=1.42, sill=.55, head=4.25)


def collection(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def build_room(key, r):
    o, h = r['o'], r['h']; coll = collection(key); r['coll'] = coll
    wall, trim_m = M[r['wall']], M['white']
    doors = []
    for a_, b_, x, y, w, dh in DOORS:
        if key in (a_, b_): doors.append(dict(a=o.project(x, y), w=w, h=dh, other=b_ if key == a_ else a_, outside=b_ is None))
    wins = [dict(a=o.project(x, y), w=WIN['w'], zb=WIN['sill'], zt=min(WIN['head'], h - 1.3)) for k, x, y in WINDOWS if k == key]
    r['doors'], r['wins'] = doors, wins
    cuts = [(d['a'], d['w'], 0, d['h']) for d in doors] + [(w['a'], w['w'], w['zb'], w['zt']) for w in wins]
    K.wall_geo(o, h, cuts).obj(f'{key}_walls', wall, coll=coll, uv_scale=1)
    K.flat_geo(o, 0).obj(f'{key}_floor', M[r['floor']], coll=coll, smooth=0)
    K.flat_geo(o, h, True).obj(f'{key}_ceiling', M[r.get('ceil', 'plaster')], coll=coll, smooth=0)
    trim, gilt = K.Geo(), K.Geo(); plain = r.get('plain')
    ch = r['cornice']; cH = K.CORNICE.height * ch; order = r.get('order'); entH = cH + (1.43 * ch if order else 0)
    if not plain: trim.merge(K.moulding(o, K.CORNICE.scaled(ch), h - cH))
    if order: trim.merge(K.moulding(o, K.FRIEZE.scaled(ch), h - entH))
    # dentils
    dw, dp = ch * .06, ch * .1
    for s in ([] if plain else o.seg):
        u = ch * 1.1 if o.rect or len(o.p) < 12 else 0
        while u < s['L'] - (ch * 1.1 if len(o.p) < 12 else 0):
            Mx = o.frame(s['a0'] + u, h - cH + ch * K.DENTILS['t0']); d = K.Geo().box(-dw / 2, dw / 2, 0, ch * K.DENTILS['s'], 0, ch * (K.DENTILS['t1'] - K.DENTILS['t0'])); gilt.merge(d, Mx); u += dp
    blk_d = [(d['a'], d['w'] + .44) for d in doors]; blk_w = [(w['a'], w['w'] + .44) for w in wins]
    if not plain:
        trim.merge(K.moulding(o, K.BASEBOARD.scaled(1.25), 0, blk_d))
        trim.merge(K.moulding(o, K.CHAIR_RAIL.scaled(1.2), .88, blk_d + blk_w))
    # dado panels and tall wall panels in the clear runs of straight walls
    busy = blk_d + blk_w
    # pilasters at the bay spacing, kept clear of openings
    pil_at = []
    if order and r.get('bay'):
        pw = .56 if h > 5.8 else .5; P, PT = K.pilaster(order, pw, pw * .16, h - entH, flutes=7 if order != 'doric' else 0)
        for s in o.seg:
            n = max(1, round((s['L'] - 1.0) / r['bay']))
            for k in range(n + 1):
                a = s['a0'] + .5 + (s['L'] - 1.0) * k / n
                if any(abs(((a - b + o.P / 2) % o.P) - o.P / 2) < (w + pw) / 2 + .12 for b, w in busy): continue
                pil_at.append(a); trim.merge(P, o.frame(a)); gilt.merge(PT, o.frame(a))
        busy = busy + [(a, pw + .1) for a in pil_at]
    if len(o.p) < 12 and not plain:
        for a0, a1 in K.free_runs(o, busy, .12):
            a = a0
            while a < a1 - .5:
                s = o.seg_at(a + .01); end = min(a1, s['a0'] + s['L'] - .12 if s['a0'] + s['L'] > a + .3 else a1); L = end - a
                if L > .6:
                    n = max(1, round(L / 1.7)); pw_ = L / n - .16
                    for k in range(n):
                        Mx = o.frame(a + (k + .5) * L / n, 0, .004)
                        trim.merge(K.frame_rect(K.PANEL_MOULD, pw_, .5), Mx @ T((0, 0, .26)))
                        if h - entH - 1.5 > 1.5 and r['wall'] in ('paint', 'white', 'stone', 'blue'): trim.merge(K.frame_rect(K.PANEL_MOULD.scaled(1.2), pw_, h - entH - 1.55), Mx @ T((0, 0, 1.15)))
                a = max(end, a + .3) + .24 if end < a1 else a1
    # doors: lining through the wall, architrave, frieze and cap; mahogany leaves folded back
    leaves = K.Geo(); sill = K.Geo()
    for d in doors:
        depth = WALL_OUT if d['outside'] else WALL_IN / 2 + .003
        trim.merge(K.reveal_geo(o, d['a'], d['w'], 0, d['h'], depth, sill=False))
        Mx = o.frame(d['a']); k = 1.25 if d['h'] > 3.6 else 1.0
        if plain:
            sill.merge(K.Geo().box(-d['w'] / 2, d['w'] / 2, -WALL_IN - .02, .02, -.05, .002), Mx) if d['other'] is not None and key < d['other'] else None
            trim.merge(K.Geo().box(-d['w'] / 2 - .05, -d['w'] / 2, 0, .02, 0, d['h'] + .05).box(d['w'] / 2, d['w'] / 2 + .05, 0, .02, 0, d['h'] + .05).box(-d['w'] / 2 - .05, d['w'] / 2 + .05, 0, .02, d['h'], d['h'] + .05), Mx); continue
        trim.merge(K.architrave(K.ARCHITRAVE.scaled(k), d['w'], d['h']), Mx)
        top = d['h'] + .2 * k
        if top + .55 * k < h - entH:
            trim.box_ = None; fr = K.Geo().box(-d['w'] / 2 - .2 * k, d['w'] / 2 + .2 * k, 0, .025, top, top + .22 * k); trim.merge(fr, Mx)
            trim.merge(K.cap(K.CORNICE.scaled(.24 * k), d['w'] + .5 * k, .08 * k, top + .22 * k), Mx)
        if d['other'] is not None and key < d['other']:   # one pair of leaves per doorway, opened into this room
            lw = d['w'] / 2
            for sx in (-1, 1):
                leaf = K.door_leaf(lw, d['h'] - .02)
                hinge = Mx @ T((sx * (d['w'] / 2 + .035), .035, 0)) @ Matrix.Rotation(math.radians(90 - 7 * sx), 4, 'Z')
                leaves.merge(leaf, hinge)
            sill.merge(K.Geo().box(-d['w'] / 2, d['w'] / 2, -WALL_IN - .02, .02, -.05, .002), Mx)   # the floor carried through the wall
    # windows: splayed reveal, sash, night glass, architrave, curtains and pelmet
    sashg, glassg, cloth = K.Geo(), K.Geo(), K.Geo()
    for w in wins:
        Mx = o.frame(w['a'], w['zb']); wh = w['zt'] - w['zb']
        trim.merge(K.reveal_geo(o, w['a'], w['w'], w['zb'], w['zt'], WALL_OUT * .55))
        wd, gl = K.sash(w['w'], wh, 3, 6); back = T((0, -WALL_OUT * .5, 0)); sashg.merge(wd, Mx @ back); glassg.merge(gl, Mx @ back)
        trim.merge(K.architrave(K.ARCHITRAVE, w['w'], wh), Mx)
        py = min(w['zt'] + .5, h - entH - .25) - w['zb']
        gilt.merge(K.cap(K.CORNICE.scaled(.2), w['w'] + 1.2, .22, py), Mx)
        for sx in (-1, 1): cloth.merge(K.curtain(.62, py + w['zb'] - .03, 5, .045), Mx @ T((sx * (w['w'] / 2 + .2), 0, -w['zb'] + .02)))
    # chimneypieces
    marble = K.Geo(); dark = K.Geo(); mirror = K.Geo()
    for side, off in r.get('mantels', []):
        seg = {'W': 3, 'E': 1, 'N': 2, 'S': 0}[side]; s = o.seg[seg]; a = s['a0'] + s['L'] / 2 + (off if side in ('E',) else -off if side == 'W' else off)
        Mx = o.frame(a); w_, hh, d_ = 1.85, 1.28, .3; jw = .26; fh = hh * .72
        for sx in (-1, 1): marble.box(sx * (w_ / 2 - jw) if sx < 0 else w_ / 2 - jw, sx * (w_ / 2) if sx > 0 else -w_ / 2 + jw, 0, d_, 0, fh) if False else None
        mg = K.Geo(); mg.box(-w_ / 2, -w_ / 2 + jw, 0, d_, 0, fh); mg.box(w_ / 2 - jw, w_ / 2, 0, d_, 0, fh); mg.box(-w_ / 2, w_ / 2, 0, d_, fh, hh)
        mg.merge(K.cap(K.CORNICE.scaled(.15), w_ + .14, d_ + .03, hh)); mg.box(-w_ / 2 - .25, w_ / 2 + .25, 0, .55, -.001, .035); marble.merge(mg, Mx)
        dk = K.Geo().box(-w_ / 2 + jw, w_ / 2 - jw, .0, .06, 0, fh); dark.merge(dk, Mx)
        mw, mh = w_ * .86, min(2.3, h - entH - hh - .9)
        mirror.merge(K.Geo().quad((-mw / 2, .02, hh + .3), (mw / 2, .02, hh + .3), (mw / 2, .02, hh + .3 + mh), (-mw / 2, .02, hh + .3 + mh)), Mx)
        gilt.merge(K.frame_rect(K.ARCHITRAVE.scaled(.55).moved(-.11, 0), mw + .22, mh + .22) if False else K.architrave(K.ARCHITRAVE.scaled(.6), mw, mh), Mx @ T((0, .02, hh + .3)))
        g2 = K.Geo().box(-mw / 2 - .12, mw / 2 + .12, .0, .05, hh + .2, hh + .3); gilt.merge(g2, Mx)
    if plain: trim_m = M['steel_grey']
    for g, nm, mt in ((trim, 'trim', trim_m), (gilt, 'gilt', M['gilt']), (leaves, 'doors', M['mahogany']), (sill, 'sills', M[r['floor']]), (sashg, 'sash', M['white']), (glassg, 'glass', M['glass']), (cloth, 'curtains', M[r['curtain']]), (marble, 'mantel', M['white']), (dark, 'firebox', M['black'])):
        if g.v: g.obj(f'{key}_{nm}', mt, coll=coll, uv_scale=1)
    if mirror.v:
        mm = K.material('mirror', (.9, .9, .9), .02, 1.0); mirror.obj(f'{key}_mirror', mm, coll=coll, smooth=0)
    # light: a cluster of warm bulbs under a ceiling rose at each chandelier point
    cx, cy = o.c.x, o.c.y
    for lx, ly in r.get('lights', []):
        x, y = cx + lx, cy + ly
        rose = K.lathe(K.Profile().to(.75, 0).ovolo(-.2, .05).cove(-.2, .03).ovolo(-.3, .06).to(0, .16), 32)
        K.Geo().merge(rose, T((x, y, h)) @ Matrix.Scale(-1, 4, (0, 0, 1))).obj(f'{key}_rose', M['gilt'], coll=coll)
        lamp = bpy.data.lights.new(f'{key}_chandelier', 'POINT'); lamp.energy = 420 * (h / 5.6) ** 2 * (1.5 if key == 'east_room' else 1); lamp.color = (1, .86, .68); lamp.shadow_soft_size = .45
        lo = bpy.data.objects.new(f'{key}_chandelier', lamp); lo.location = (x, y, h - 1.7); coll.objects.link(lo)


def colonnade():
    """The screen of paired columns between the Entrance Hall and the Cross Hall, and the hall's red carpet."""
    coll = bpy.data.collections['halls']; h = H_STATE; r = ROOMS['halls']; ch = r['cornice']; entH = K.CORNICE.height * ch + 1.43 * ch
    sh, tr = K.Geo(), K.Geo(); cs, ct = K.column('doric', .62, h - entH)
    for x in (-5.6, -4.5, -1.6, -.5, .5, 1.6, 4.5, 5.6):
        if abs(x) < 1: continue
        sh.merge(cs, T((x, 2.35, 0))); tr.merge(ct, T((x, 2.35, 0)))
    for x in (-6.7 + .32, 6.7 - .32):
        P, PT = K.pilaster('doric', .6, .14, h - entH, flutes=0)
        for y, rot in ((2.35, 0),):
            Mx = T((x, y, 0)) @ Matrix.Rotation(math.pi / 2 if x < 0 else -math.pi / 2, 4, 'Z'); sh.merge(P, Mx); tr.merge(PT, Mx)
    beam = K.Geo().box(-6.7, 6.7, 2.35 - .34, 2.35 + .34, h - entH, h)
    sh.obj('halls_columns', M['white'], coll=coll); tr.obj('halls_column_trim', M['white'], coll=coll); beam.obj('halls_beam', M['white'], coll=coll, smooth=0)
    K.Geo().box(-12.0, 12.65, -1.5, .7, 0, .012).box(-1.1, 1.1, .7, 11.6, 0, .012).obj('halls_carpet', M['carpet'], coll=coll, smooth=0)


for key, r in ROOMS.items():
    build_room(key, r)
colonnade()

# ------------------------------------------------------------------ the Ground Floor, one storey down
ZG = -4.9
GROUND = dict(
    center_hall=dict(name='Ground Floor Corridor', o=R(-X1, -3.15, X1, 2.35), h=3.9, wall='white', floor='marble', cornice=.3, curtain='red', lights=[]),
    dip_room=dict(name='Diplomatic Reception Room', o=K.Outline.oval(0, -9.7, 4.6, 6.1, 72), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    map_room=dict(name='Map Room', o=R(-12.4, -Y1, -5.5, -3.6), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='red', lights=[]),
    china_room=dict(name='China Room', o=R(5.5, -Y1, 12.4, -3.6), h=3.9, wall='red', floor='parquet', cornice=.3, curtain='red', lights=[]),
    vermeil=dict(name='Vermeil Room', o=R(12.85, -Y1, X1, -3.6), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    doctor=dict(name="Doctor's Office", o=R(-X1, -Y1, -12.85, -3.6), h=3.9, wall='brown', floor='parquet', cornice=.3, curtain='red', lights=[]),
    press_room=dict(name='Press Briefing Room', o=R(-48.0, -4.2, -X1 - .45, 3.4), h=3.9, wall='white', floor='parquet', cornice=.3, curtain='red', lights=[]),
    ww_hall=dict(name='West Wing', o=R(-72.0, -1.5, -48.45, 1.1), h=3.9, wall='paint', floor='marble', cornice=.3, curtain='red', lights=[]),
    cabinet_room=dict(name='Cabinet Room', o=R(-60.5, -11.0, -49.5, -1.95), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='red', lights=[]),
    oval_office=dict(name='Oval Office', o=K.Outline.oval(-66.8, -7.35, 4.4, 5.4, 72), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    roosevelt_room=dict(name='Roosevelt Room', o=R(-62.0, 1.55, -53.0, 9.5), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='red', lights=[]),
    kitchen=dict(name='Kitchen', o=R(-X1, 2.8, -8.0, Y1), h=3.9, wall='white', floor='marble', cornice=.3, curtain='red', lights=[]),
    bath=dict(name='Housekeeping', o=R(-7.55, 2.8, 4.0, Y1), h=3.9, wall='white', floor='marble', cornice=.3, curtain='red', lights=[]),
    library=dict(name='Library', o=R(13.5, 2.8, X1, Y1), h=3.9, wall='paint', floor='parquet', cornice=.3, curtain='red', lights=[]),
    vault=dict(name="Curator's Office", o=R(4.45, 2.8, 9.95, Y1), h=3.9, wall='white', floor='parquet', cornice=.3, curtain='red', lights=[]),
    theater=dict(name='Family Theater', o=R(X1 + .45, -4.6, X1 + 12.3, 3.8), h=3.9, wall='red', floor='parquet', cornice=.3, curtain='red', lights=[]),
)
GDOORS = [('center_hall', 'dip_room', 0, -3.37, 1.6, 2.7), ('center_hall', 'map_room', -9.0, -3.37, 1.3, 2.6), ('center_hall', 'china_room', 9.0, -3.37, 1.3, 2.6),
          ('center_hall', 'theater', X1 + .22, -.4, 1.6, 2.7), ('center_hall', 'vermeil', 18.75, -3.37, 1.3, 2.6), ('center_hall', 'doctor', -18.75, -3.37, 1.3, 2.6),
          ('center_hall', 'press_room', -X1 - .22, -.4, 1.6, 2.7), ('press_room', 'ww_hall', -48.22, -.2, 1.4, 2.6), ('ww_hall', 'cabinet_room', -55.0, -1.72, 1.4, 2.6),
          ('ww_hall', 'oval_office', -66.8, -1.72, 1.3, 2.6), ('ww_hall', 'roosevelt_room', -57.5, 1.32, 1.4, 2.6), ('theater', 'east_wing', 37.22, 2.85, 1.3, 2.6), ('center_hall', 'kitchen', -18.75, 2.57, 1.3, 2.6), ('center_hall', 'bath', -1.8, 2.57, 1.3, 2.6), ('center_hall', 'library', 18.75, 2.57, 1.3, 2.6), ('center_hall', 'vault', 7.2, 2.57, 1.3, 2.6), ('center_hall', 'grand_stair', 11.7, 2.57, 1.4, 2.6)]
WELL = dict(x0=10.4, x1=13.05, y_bot=4.0, y_top=10.6, y0=2.8)          # the stair well in the Grand Staircase hall
keep = DOORS, WINDOWS; DOORS, WINDOWS = GDOORS, []
for key, r in GROUND.items():
    build_room(key, r)
    for ob in r['coll'].objects: ob.location.z += ZG
DOORS, WINDOWS = keep
# ------------------------------------------------------------------ the Second Floor: the residence, reached by the lift in the Grand Staircase hall
Z2 = 6.6
UPPER = dict(
    hall2=dict(name='Second Floor', o=R(-X1, -2.2, X1, 2.35), h=3.6, wall='paint', floor='carpet', cornice=.3, curtain='gold_silk', lights=[]),
    landing2=dict(name='Stair Landing', o=R(7.15, 2.8, 13.05, Y1), h=3.6, wall='stone', floor='parquet', cornice=.3, curtain='red', lights=[]),
    yellow_oval=dict(name='Yellow Oval Room', o=K.Outline.oval(0, -8.75, 4.6, 6.1, 72), h=3.6, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    treaty=dict(name='Treaty Room', o=R(5.5, -Y1, 12.4, -2.65), h=3.6, wall='green', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    lincoln=dict(name='Lincoln Bedroom', o=R(12.85, -Y1, X1, -2.65), h=3.6, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    master=dict(name='Dressing Room', o=R(-12.4, -Y1, -5.5, -2.65), h=3.6, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    queens=dict(name="Queens' Bedroom", o=R(13.5, 2.8, X1, Y1), h=3.6, wall='red', floor='parquet', cornice=.3, curtain='red', lights=[]),
    west_sitting=dict(name='West Sitting Hall', o=R(-X1, -Y1, -12.85, -2.65), h=3.6, wall='paint', floor='parquet', cornice=.3, curtain='gold_silk', lights=[]),
    bedroom2=dict(name='Master Bedroom', o=R(-X1, 2.8, -12.9, Y1), h=3.6, wall='paint', floor='carpet', cornice=.3, curtain='gold_silk', lights=[]),
    gym=dict(name='Workout Room', o=R(-12.45, 2.8, 6.7, Y1), h=3.6, wall='white', floor='parquet', cornice=.3, curtain='red', lights=[]),
)
UDOORS = [('hall2', 'landing2', 10.1, 2.57, 1.4, 2.6), ('hall2', 'yellow_oval', 0, -2.42, 1.4, 2.6), ('hall2', 'treaty', 9.0, -2.42, 1.3, 2.6), ('hall2', 'lincoln', 18.75, -2.42, 1.3, 2.6),
          ('hall2', 'master', -9.0, -2.42, 1.3, 2.6), ('hall2', 'queens', 18.75, 2.57, 1.3, 2.6), ('hall2', 'gym', -3.0, 2.57, 1.3, 2.6), ('hall2', 'west_sitting', -18.75, -2.42, 1.3, 2.6), ('hall2', 'bedroom2', -18.75, 2.57, 1.3, 2.6)]
keep = DOORS, WINDOWS; DOORS, WINDOWS = UDOORS, []
for key, r in UPPER.items():
    build_room(key, r)
    for ob in r['coll'].objects: ob.location.z += Z2
DOORS, WINDOWS = keep
# ------------------------------------------------------------------ the Third Floor: the rooms under the roof, for what the houses were furnished with
Z3 = 10.8
THIRD = dict(
    hall3=dict(name='Third Floor', o=R(-X1, -2.2, X1, 2.35), h=3.0, wall='paint', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    landing3=dict(name='Upper Landing', o=R(7.15, 2.8, 13.05, Y1), h=3.0, wall='stone', floor='parquet', cornice=.22, curtain='red', lights=[]),
    solarium=dict(name='Solarium', o=K.Outline.oval(0, -8.75, 4.6, 6.1, 72), h=3.0, wall='white', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    game_room=dict(name='Game Room', o=R(5.5, -Y1, 12.4, -2.65), h=3.0, wall='green', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    mirror_room=dict(name='East Bedroom', o=R(12.85, -Y1, X1, -2.65), h=3.0, wall='blue', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    linen_room=dict(name='Linen Room', o=R(-12.4, -Y1, -5.5, -2.65), h=3.0, wall='white', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    control_room=dict(name='Office', o=R(13.5, 2.8, X1, Y1), h=3.0, wall='paint', floor='carpet', cornice=.22, curtain='red', lights=[]),
    store_room=dict(name='Storeroom', o=R(-X1, -Y1, -12.85, -2.65), h=3.0, wall='paint', floor='parquet', cornice=.22, curtain='gold_silk', lights=[]),
    fan_room=dict(name='Music Room', o=R(-12.45, 2.8, 6.7, Y1), h=3.0, wall='white', floor='parquet', cornice=.22, curtain='red', lights=[]),
)
TDOORS = [('hall3', 'landing3', 10.1, 2.57, 1.4, 2.4), ('hall3', 'solarium', 0, -2.42, 1.4, 2.4), ('hall3', 'game_room', 9.0, -2.42, 1.3, 2.4), ('hall3', 'mirror_room', 18.75, -2.42, 1.3, 2.4),
          ('hall3', 'linen_room', -9.0, -2.42, 1.3, 2.4), ('hall3', 'control_room', 18.75, 2.57, 1.3, 2.4), ('hall3', 'fan_room', -3.0, 2.57, 1.3, 2.4), ('hall3', 'store_room', -18.75, -2.42, 1.3, 2.4)]
keep = DOORS, WINDOWS; DOORS, WINDOWS = TDOORS, []
for key, r in THIRD.items():
    build_room(key, r)
    for ob in r['coll'].objects: ob.location.z += Z3
DOORS, WINDOWS = keep
# ------------------------------------------------------------------ the Basement: painted block, grey slab, and the plant that kept the houses running
ZB = -9.2
PB = dict(h=3.4, wall='block', floor='slab', ceil='soffit', cornice=.2, curtain='red', lights=[], plain=1)
BASEMENT = dict(
    b_hall=dict(name='Basement Corridor', o=R(-X1, -3.15, X1, 2.35), **PB),
    b_landing=dict(name='Lift Lobby', o=R(7.15, 2.8, 13.05, Y1), **PB),
    plant=dict(name='Plant Room', o=R(-X1, 2.8, 6.7, Y1), **PB),
    stores=dict(name='Stores', o=R(-X1, -Y1, -5.5, -3.6), **PB),
    workshop=dict(name='Workshop', o=R(5.5, -Y1, X1, -3.6), **PB),
    tank_room=dict(name='Tank Room', o=K.Outline.oval(0, -9.7, 4.6, 6.1, 72), **PB),
    switch_room=dict(name='Switch Room', o=R(13.5, 2.8, X1, Y1), **PB),
)
BDOORS = [('b_hall', 'b_landing', 10.1, 2.57, 1.4, 2.4), ('b_hall', 'plant', -9.0, 2.57, 1.8, 2.4), ('b_hall', 'stores', -15.0, -3.37, 1.8, 2.4), ('b_hall', 'workshop', 15.0, -3.37, 1.8, 2.4),
          ('b_hall', 'tank_room', 0, -3.37, 1.6, 2.4), ('b_hall', 'switch_room', 18.75, 2.57, 1.3, 2.4)]
keep = DOORS, WINDOWS; DOORS, WINDOWS = BDOORS, []
for key, r in BASEMENT.items():
    build_room(key, r)
    for ob in r['coll'].objects: ob.location.z += ZB
DOORS, WINDOWS = keep
# ------------------------------------------------------------------ the Sub-basement: open storage. The same plan as the Basement, a floor further down;
# what the photographs show that has no room upstairs is kept here, racked and stacked by the kind of room it came out of. It is under the
# ground, so the four stock rooms run out past the walls of the house above.
ZS = -13.4
SUB = dict(
    s_hall=dict(name='Stock Corridor', o=R(-X1, -3.15, X1, 2.35), **PB),
    s_landing=dict(name='Lift Lobby', o=R(7.15, 2.8, 13.05, Y1), **PB),
    s_office=dict(name='Office Stock', o=R(-X1, 2.8, 6.7, 16.5), **PB),
    s_bed=dict(name='Household Stock', o=R(-X1, -20.0, -5.5, -3.6), **PB),
    s_kitchen=dict(name='Kitchen and Bath Stock', o=R(5.5, -20.0, X1, -3.6), **PB),
    s_sundry=dict(name='Sundries', o=K.Outline.oval(0, -9.7, 4.6, 6.1, 72), **PB),
    s_sitting=dict(name='Sitting Room Stock', o=R(13.5, 2.8, X1, 16.5), **PB),
)
SDOORS = [('s_hall', 's_landing', 10.1, 2.57, 1.4, 2.4), ('s_hall', 's_office', -9.0, 2.57, 1.8, 2.4), ('s_hall', 's_bed', -15.0, -3.37, 1.8, 2.4), ('s_hall', 's_kitchen', 15.0, -3.37, 1.8, 2.4),
          ('s_hall', 's_sundry', 0, -3.37, 1.6, 2.4), ('s_hall', 's_sitting', 18.75, 2.57, 1.3, 2.4)]
keep = DOORS, WINDOWS; DOORS, WINDOWS = SDOORS, []
for key, r in SUB.items():
    build_room(key, r)
    for ob in r['coll'].objects: ob.location.z += ZS
DOORS, WINDOWS = keep
M['bulb_lift'] = K.material('bulb', (1, .9, .7), .4, emit=(1, .8, .5), emit_strength=6)


def lift_doors(room, x, z):
    """The lift: brass doors in the north wall, a lit panel above. There is no car; the page carries the visitor between floors."""
    coll = bpy.data.collections[room]; f, d, l = K.Geo(), K.Geo(), K.Geo(); y = Y1
    f.box(x - .8, x - .62, y - .07, y, z, z + 2.4); f.box(x + .62, x + .8, y - .07, y, z, z + 2.4); f.box(x - .8, x + .8, y - .07, y, z + 2.22, z + 2.4)
    d.box(x - .62, x - .005, y - .035, y, z, z + 2.22); d.box(x + .005, x + .62, y - .035, y, z, z + 2.22); l.box(x - .16, x + .16, y - .09, y - .07, z + 2.27, z + 2.35)
    f.obj(f'{room}_lift_frame', M['white'], coll=coll, smooth=0); d.obj(f'{room}_lift_doors', M['gilt'], coll=coll, smooth=0); l.obj(f'{room}_lift_light', M['bulb_lift'], coll=coll, smooth=0)


lift_doors('grand_stair', 8.2, 0); lift_doors('landing2', 8.2, Z2); lift_doors('landing3', 8.2, Z3); lift_doors('b_landing', 8.2, ZB); lift_doors('s_landing', 8.2, ZS); lift_doors('vault', 8.2, ZG)
# one shaft, six stops; the page offers every floor but the one the visitor is on
LIFTS = [dict(stops=[dict(room='landing3', x=8.2, y=11.35, name='Third Floor'), dict(room='landing2', x=8.2, y=11.35, name='Second Floor'), dict(room='grand_stair', x=8.2, y=11.35, name='State Floor'),
                     dict(room='vault', x=8.2, y=11.35, name='Ground Floor'), dict(room='b_landing', x=8.2, y=11.35, name='Basement'), dict(room='s_landing', x=8.2, y=11.35, name='Sub-basement')])]
# the East Wing: gone. A building site behind hoarding, open to the sky, with the steel of the ballroom going up
EW = R(37.45, -16.0, 67.45, 12.0); ew = collection('east_wing'); M['concrete'] = K.material('site_concrete', (.4, .39, .37), .9); M['plywood'] = K.material('site_plywood', (.5, .38, .22), .8); M['steel'] = K.material('site_steel', (.42, .14, .08), .6)
K.wall_geo(EW, 3.0, [(EW.project(37.45, 2.85), 1.3, 0, 2.6)], z0=ZG).obj('east_wing_walls', M['plywood'], coll=ew, uv_scale=1)
K.flat_geo(EW, ZG).obj('east_wing_floor', M['concrete'], coll=ew, smooth=0)
st = K.Geo(); EW_COLS = [(x, y) for x in (43.45, 52.45, 61.45) for y in (-10.0, -2.0, 6.0)]
for x, y in EW_COLS: st.box(x - .16, x + .16, y - .16, y + .16, ZG, ZG + 9.0)
for y in (-10.0, -2.0, 6.0): st.box(43.45, 61.45, y - .12, y + .12, ZG + 8.7, ZG + 9.0)
for x in (43.45, 52.45, 61.45): st.box(x - .12, x + .12, -10.0, 6.0, ZG + 8.7, ZG + 9.0); st.box(x - .12, x + .12, -10.0, 6.0, ZG + 4.4, ZG + 4.7)
st.obj('east_wing_steel', M['steel'], coll=ew, smooth=0)
import objects as O
cg, cl = O.tower_crane(); Mc = T((63.5, 8.6, ZG)) @ Matrix.Rotation(math.radians(205), 4, 'Z')
K.Geo().merge(cg, Mc).obj('east_wing_crane', K.material('crane_yellow', (.75, .55, .08), .6), coll=ew, smooth=0)
K.Geo().merge(cl, Mc).obj('east_wing_beacons', K.material('beacon', (.3, 0, 0), .4, emit=(1, .06, .03), emit_strength=12), coll=ew)
# the stair: the hall's floor opens along its east side and a single flight goes down to the corridor
gs = bpy.data.collections['grand_stair']; bpy.data.objects.remove(bpy.data.objects['grand_stair_floor'], do_unlink=True)
fl = K.Geo().quad((7.15, 2.8, 0), (WELL['x0'], 2.8, 0), (WELL['x0'], Y1, 0), (7.15, Y1, 0)).quad((WELL['x0'], WELL['y_top'], 0), (WELL['x1'], WELL['y_top'], 0), (WELL['x1'], Y1, 0), (WELL['x0'], Y1, 0))
fl.obj('grand_stair_floor', M['marble'], coll=gs, smooth=0)
wo = R(WELL['x0'], WELL['y0'], WELL['x1'], WELL['y_top'])
K.wall_geo(wo, -ZG, [(wo.project(11.7, WELL['y0']), 1.4, 0, 2.6)], z0=ZG).obj('grand_stair_well_walls', M['stone'], coll=gs, uv_scale=1)
K.flat_geo(wo, ZG).obj('grand_stair_well_floor', M['marble'], coll=gs, smooth=0)
steps = K.Geo(); NS = 27; run = (WELL['y_top'] - WELL['y_bot']) / NS; rise = -ZG / NS
for i in range(NS): steps.box(WELL['x0'], WELL['x1'], WELL['y_top'] - (i + 1) * run, WELL['y_top'] - i * run, ZG, -(i + 1) * rise)
steps.obj('grand_stair_steps', M['stone'], coll=gs, smooth=0)
rail = K.Geo(); rail.box(WELL['x0'] - .04, WELL['x0'] + .04, WELL['y0'], WELL['y_top'], .9, .97)
for i in range(int((WELL['y_top'] - WELL['y0']) / .22) + 1): rail.box(WELL['x0'] - .02, WELL['x0'] + .02, WELL['y0'] + i * .22 - .02, WELL['y0'] + i * .22 + .02, 0, .9)
rail.obj('grand_stair_rail', M['white'], coll=gs, smooth=0)

sc = bpy.context.scene
sc.world = bpy.data.worlds.new('night'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.004, .006, .012, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0
sc.render.resolution_x, sc.render.resolution_y = 1120, 700
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'state_floor.blend'))
import json
rooms_out = {k: dict(name=r['name'], h=r['h'], outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in ROOMS.items()}
rooms_out.update({k: dict(name=r['name'], h=r['h'], z=ZG, outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in GROUND.items()})
rooms_out.update({k: dict(name=r['name'], h=r['h'], z=Z2, outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in UPPER.items()})
rooms_out.update({k: dict(name=r['name'], h=r['h'], z=Z3, outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in THIRD.items()})
rooms_out.update({k: dict(name=r['name'], h=r['h'], z=ZB, outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in BASEMENT.items()})
rooms_out.update({k: dict(name=r['name'], h=r['h'], z=ZS, outline=[[round(p.x, 3), round(p.y, 3)] for p in r['o'].p]) for k, r in SUB.items()})
rooms_out['grand_stair']['ramp'] = dict(WELL, z=ZG)
rooms_out['east_wing'] = dict(name='East Wing', h=3.0, z=ZG, open=1, outline=[[round(p.x, 3), round(p.y, 3)] for p in EW.p])
json.dump(dict(rooms=rooms_out,
               doors=[dict(a=a, b=b, x=x, y=y, w=w, h=h) for a, b, x, y, w, h in DOORS + GDOORS + UDOORS + TDOORS + BDOORS + SDOORS], wall=WALL_IN, lifts=LIFTS,
               columns=[[x, 2.35, .36, 'halls'] for x in (-5.6, -4.5, -1.6, 1.6, 4.5, 5.6)] + [[x, y, .26, 'east_wing'] for x, y in EW_COLS]), open(OUT / 'plan.json', 'w'))
tris = sum(len(p.vertices) - 2 for ob in bpy.data.objects if ob.type == 'MESH' for p in ob.data.polygons)
print('BUILT', len(bpy.data.objects), 'objects', tris, 'triangles')

VIEWS = dict(
    east_room=((15.2, -10.6, 1.65), (22.5, 6, 2.9), 16), cross_hall=((-11.5, -.4, 1.65), (12, -.4, 2.3), 18), entrance=((0, 11.2, 1.65), (0, -3, 2.3), 16),
    state_dining=((-13.9, -2.3, 1.65), (-23, -11, 2.5), 16), blue_room=((0, -4.4, 1.65), (0, -15, 2.4), 15), green_room=((6.2, -4.3, 1.65), (12.8, -11.5, 2.2), 16),
)
if '--render' in argv:
    which = [a for a in argv[1:] if a in VIEWS] or list(VIEWS)
    for name in which:
        loc, look, lens = VIEWS[name]
        cam = bpy.data.cameras.new(name); cam.lens = lens; cam.clip_start = .05; ob = bpy.data.objects.new('cam_' + name, cam); sc.collection.objects.link(ob)
        ob.location = loc; ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob
        sc.render.filepath = str(OUT / f'still_{name}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
