"""The north front and the North Lawn: where the giant things stand and the island's planting is set out.

    blender-python grounds.py -- OUT_DIR WEB_DIR MANIFEST_JSON MODELS_DIR [--render name ...]

Builds the house's north face with its portico, the lawn, drive and fountain; plants the lawn with the species and
quantities of the nursery invoice in the files (EFTA01734105, "Little St. James Island -- Plants available for
shipment", 14 July 2011); sets the aircraft and vehicles out in ranks. Nothing here is baked: it is night, lit by
floodlights. Writes WEB_DIR/grounds.glb and grounds.json in the same shape as floor.json's works, placed and lights.
"""
import json
import math
import random
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Matrix, Vector

import kit as K
import objects as O
import vehicles as V
import trees as TR

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, WEB, MANIFEST, MODELS = Path(argv[0]), Path(argv[1]), json.load(open(argv[2]))['objects'], Path(argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
T = Matrix.Translation; RZ = O.RZ; RX = O.RX; rnd = random.Random(11)
sc = bpy.context.scene; coll = bpy.data.collections.new('grounds'); sc.collection.children.link(coll)
YF, XH, HT = 13.0, 25.6, 13.2     # the north face's plane, the half-width of the house, the height to the cornice
MAT = dict(
    jet_white=K.material('jet_white', (.82, .83, .84), .3),
    stone=K.material('wh_white', (.86, .85, .80), .6), glass=K.material('lit_glass', (.9, .7, .4), .3, emit=(1.0, .72, .38), emit_strength=2.2), dark=K.material('ext_dark', (.02, .02, .025), .5),
    grass=K.material('lawn', tex='leafy_grass', tex_scale=3.0, rough=.9, tint=(.4, .62, .36)), drive=K.material('drive', tex='asphalt_02', tex_scale=3.0, rough=.85), water=K.material('water', (.02, .05, .07), .05),
    bark=K.material('trunk_bark', tex='bark_brown_02', tex_scale=.8, rough=.9), palm_trunk=K.material('palm_trunk', (.32, .27, .2), .85),
    leaf=K.material('leaf_deep', (.05, .16, .05), .6), leaf2=K.material('leaf_olive', (.12, .2, .06), .6), leaf3=K.material('leaf_blue', (.05, .14, .1), .55), frond=K.material('frond', (.08, .22, .06), .55),
    pot=K.material('nursery_pot', (.03, .03, .03), .7),
    # the grown trees (trees.py); night.js gives these their surfaces: the leaf atlas, bark, trunk rings, wind
    foliage_deep=K.material('foliage_deep', (.85, .95, .85), .7), foliage_olive=K.material('foliage_olive', (1.0, 1.0, .8), .7), foliage_blue=K.material('foliage_blue', (.8, .92, .95), .7),
    shade=K.material('canopy_shade', (.02, .06, .025), .9), trunk_brown=K.material('palm_trunk', (.36, .31, .25), .85), trunk_grey=K.material('palm_grey', (.4, .38, .35), .8),
    trunk_dark=K.material('palm_dark', (.25, .22, .2), .85), crownshaft=K.material('crownshaft', (.3, .42, .28), .4), palm_fruit=K.material('palm_fruit', (.6, .08, .05), .5),
    coconut=K.material('coconut', (.32, .3, .12), .6), frond_dead=K.material('frond_dead', (.4, .3, .16), .8), petiole=K.material('petiole', (.2, .3, .12), .6),
    fan_green=K.material('fan_green', (.14, .3, .1), .4), fan_silver=K.material('fan_silver', (.18, .3, .16), .4),
)


def wall_x(y, x0, x1, z0, z1, openings, face=1):
    """A wall in the plane y, seen from +y (face=1) or -y, with rectangular openings [(xc, w, zb, zt)]."""
    g = K.Geo(); xs = sorted({x0, x1} | {xc - w / 2 for xc, w, *_ in openings} | {xc + w / 2 for xc, w, *_ in openings}); zs = sorted({z0, z1} | {zb for *_, zb, _ in openings} | {zt for *_, zt in openings})
    for xa, xb in zip(xs[:-1], xs[1:]):
        for za, zb_ in zip(zs[:-1], zs[1:]):
            xm, zm = (xa + xb) / 2, (za + zb_) / 2
            if any(abs(xm - xc) < w / 2 and zb < zm < zt for xc, w, zb, zt in openings): continue
            q = [(xa, y, za), (xb, y, za), (xb, y, zb_), (xa, y, zb_)]; g.quad(*(q if face < 0 else q[::-1]))
    return g


# ------------------------------------------------------------------ the north face
WX = (-21.9, -16.3, -10.1, -4.4, 4.4, 10.1, 16.3, 21.9); stone, trim, glass, dark = K.Geo(), K.Geo(), K.Geo(), K.Geo()
openings = [(0, 2.0, -.02, 3.9)] + [(x, 1.42, .55, 4.25) for x in WX] + [(x, 1.3, 6.9, 9.7) for x in WX + (0,)]
stone.merge(wall_x(YF, -XH, XH, -.4, HT, openings))
for sx in (-1, 1): stone.quad(*([(sx * XH, YF, -.4), (sx * XH, -YF, -.4), (sx * XH, -YF, HT), (sx * XH, YF, HT)][::sx]))
stone.quad((-XH, -YF, HT + .2), (XH, -YF, HT + .2), (XH, YF - .5, HT + .2), (-XH, YF - .5, HT + .2))   # the roof, enough to close the box
Mf = lambda x, z: T((x, YF, z)) @ RZ(math.pi)          # a wall frame on the face: local x along the wall, y out towards the lawn
for x, w, zb, zt in openings[1:]:
    wd, gl = K.sash(w, zt - zb, 2, 4 if zt < 5 else 3); trim.merge(wd, Mf(x, zb) @ T((0, -.25, 0))); glass.merge(gl, Mf(x, zb) @ T((0, -.25, 0)))
    for sxx in (-1, 1): stone.quad(*[(x + sxx * w / 2, YF, zb), (x + sxx * w / 2, YF - .3, zb), (x + sxx * w / 2, YF - .3, zt), (x + sxx * w / 2, YF, zt)][::sxx])
    stone.quad((x - w / 2, YF, zt), (x - w / 2, YF - .3, zt), (x + w / 2, YF - .3, zt), (x + w / 2, YF, zt)); stone.quad((x - w / 2, YF - .3, zb), (x - w / 2, YF, zb), (x + w / 2, YF, zb), (x + w / 2, YF - .3, zb))
    trim.merge(K.architrave(K.ARCHITRAVE.scaled(1.3), w, zt - zb), Mf(x, zb)); trim.merge(K.Geo().box(-w / 2 - .3, w / 2 + .3, 0, .14, -.12, 0), Mf(x, zb))
    if zt < 5: trim.merge(K.cap(K.CORNICE.scaled(.3), w + .7, .1, zt - zb + .34), Mf(x, zb))
trim.merge(K.architrave(K.ARCHITRAVE.scaled(1.6), 2.0, 3.9), Mf(0, 0))
# The doorway through the thick wall is lined by the State Floor's own reveal (house.py, the 'halls' door to outside). A second lining here sat
# in the same planes and flickered between the two bakes, so there is none.
band = [(-XH, YF, 0), (XH, YF, 0)]
trim.merge(K.sweep(K.CORNICE.scaled(1.7), band, up=(0, 0, 1), toward=(0, YF + 5, 0)), T((0, 0, HT - 1.0))); trim.box(-XH, XH, YF, YF + .1, 5.55, 5.85)   # main cornice, string course
trim.box(-XH, XH, YF - .5, YF + .15, HT, HT + .22)
for i in range(52):                                   # balustrade: rail, dies and balusters as flat bars
    x = -XH + (i + .5) * 2 * XH / 52
    if i % 4 == 0: trim.box(x - .32, x + .32, YF - .4, YF + .05, HT + .2, HT + 1.25)
    else:
        for k in (-.33, 0, .33): trim.box(x + k - .07, x + k + .07, YF - .26, YF - .1, HT + .2, HT + 1.05)
trim.box(-XH, XH, YF - .42, YF + .08, HT + 1.05, HT + 1.25)

# ------------------------------------------------------------------ the North Portico
PY, PH, PD = 19.2, 10.9, 1.08; cs, ct = K.column('ionic', PD, PH, flutes=0); cols = [(-8.2, PY), (-2.75, PY), (2.75, PY), (8.2, PY), (-8.2, 16.1), (8.2, 16.1)]
for x, y in cols: stone.merge(cs, T((x, y, 0))); trim.merge(ct, T((x, y, 0)))
stone.box(-9.3, 9.3, YF, PY + 1.0, -.4, 0)            # the platform
ent0, ent1 = PH, PH + 1.5
for x0, x1, y0, y1 in ((-8.8, 8.8, PY - .6, PY + .6), (-8.8, -7.6, YF, PY), (7.6, 8.8, YF, PY)): stone.box(x0, x1, y0, y1, ent0, ent1)
trim.merge(K.sweep(K.CORNICE.scaled(1.2), [(-8.95, YF, 0), (-8.95, PY + .75, 0), (8.95, PY + .75, 0), (8.95, YF, 0)], up=(0, 0, 1), toward=(0, 40, 0)), T((0, 0, ent1 - .1)))
ped = K.Geo(); a, b, apex = (-9.3, ent1 + .55), (9.3, ent1 + .55), (0, ent1 + 3.6)
for y in (PY + .78, YF): ped.add([(a[0], y, a[1]), (b[0], y, b[1]), (apex[0], y, apex[1])], [(0, 1, 2) if y > YF else (0, 2, 1)])
ped.quad((a[0], YF, a[1]), (a[0], PY + .78, a[1]), (apex[0], PY + .78, apex[1]), (apex[0], YF, apex[1])); ped.quad((apex[0], YF, apex[1]), (apex[0], PY + .78, apex[1]), (b[0], PY + .78, b[1]), (b[0], YF, b[1]))
stone.merge(ped); stone.box(-8.8, 8.8, YF, PY + .6, ent0 - .02, ent0 + .12)   # the portico's ceiling
K.Geo().merge(K.lathe(K.Profile().to(.22, 0).up(.5).to(.1, .62).to(0, .62), 8), T((0, 16.2, PH - 1.9))).obj('portico_lantern', K.material('lantern', (1, .9, .7), .3, emit=(1, .8, .5), emit_strength=25), coll=coll)
K.Geo().box(-.012, .012, 16.188, 16.212, PH - 1.3, PH).obj('lantern_chain', MAT['dark'], coll=coll, smooth=0)

# ------------------------------------------------------------------ lawn, drive, fountain
LAWN = (-160.0, 160.0, YF, 452.0); CX, CY, RXD, RYD = 0.0, 57.0, 39.0, 34.5
K.Geo().quad((LAWN[0], LAWN[2], -.03), (LAWN[1], LAWN[2], -.03), (LAWN[1], LAWN[3], -.03), (LAWN[0], LAWN[3], -.03)).obj('lawn', MAT['grass'], coll=coll, smooth=0)
drv = K.Geo(); n = 96
for i in range(n):
    q = []
    for j in (i, i + 1):
        t = j * math.tau / n; c, s = math.cos(t), math.sin(t); q.append(((CX + (RXD - 3) * c, CY + (RYD - 3) * s, 0), (CX + (RXD + 3) * c, CY + (RYD + 3) * s, 0)))
    drv.quad(q[0][0], q[0][1], q[1][1], q[1][0])
drv.quad((-9.3, PY + 1.0, 0), (9.3, PY + 1.0, 0), (9.3, CY - RYD + 3.2, 0), (-9.3, CY - RYD + 3.2, 0)); drv.obj('drive', MAT['drive'], coll=coll, smooth=0)
fz = K.Geo().merge(K.lathe(K.Profile(6.2, 0).up(.5).to(6.6, .55).to(6.9, .5).to(6.9, 0), 48), T((CX, CY, 0))); fz.obj('fountain_rim', MAT['stone'], coll=coll)
K.Geo().merge(K.lathe(K.Profile().to(6.25, 0), 48), T((CX, CY, .36))).obj('fountain_water', MAT['water'], coll=coll, smooth=0)
for g, nm, m in ((stone, 'north_face', MAT['stone']), (trim, 'north_trim', MAT['stone']), (glass, 'north_glass', MAT['glass'])): g.obj(nm, m, coll=coll)

works, placed, lights, kinds = [], {}, [], {}


def light(kind, p, target=None, watts=1000, color=(1, .95, .85), size=60, blend=.5):
    L = bpy.data.lights.new(kind, 'SPOT' if target else 'POINT'); L.energy = watts; L.color = color
    ob = bpy.data.objects.new(kind, L); coll.objects.link(ob); ob.location = p; e = dict(room='grounds', type='spot' if target else 'point', p=[round(p[0], 3), round(p[2], 3), round(-p[1], 3)], color=list(color), watts=watts)
    if target: L.spot_size = math.radians(size); L.spot_blend = blend; ob.rotation_euler = (Vector(target) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); e.update(t=[round(target[0], 3), round(target[2], 3), round(-target[1], 3)], angle=round(math.radians(size) / 2, 4), blend=blend)
    lights.append(e)


for x in (-19, -6.5, 6.5, 19): light('flood', (x, 27, .4), (x, YF, 7.5), 9000, (1, .93, .8), 75, .7)
light('lantern', (0, 16.2, PH - 1.7), None, 900, (1, .8, .5))
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted()
gl = lambda M: [round((C @ M @ Ci)[r][c], 5) for c in range(4) for r in range(4)]


def kind(name, parts=None, ob=None):
    """Register one kind of object (a mesh at the origin) to be instanced."""
    if name not in kinds:
        o = ob or O.make(name, parts, coll); o.name = 'kind_' + name; o.data.name = name; o.matrix_world = Matrix(); kinds[name] = o
    return kinds[name]


def put(name, M, work, efta, ds, label, rad=0.0, key=None):
    placed.setdefault(name, []).append(dict(m=gl(M), efta=efta, ds=ds, kind=label, work=work, rad=rad, **(dict(key=key) if key else {}))); o = O.place(kinds[name], M, coll); o.name = 'i_' + name; return o


# ------------------------------------------------------------------ plants
def trunk(h, r0, r1, lean=0.0, seg=7, rings=6):
    return O.tube([(lean * (i / rings) ** 2, 0, h * i / rings) for i in range(rings + 1)], [r0 + (r1 - r0) * (i / rings) ** .7 for i in range(rings + 1)], seg)


def blobs(pts, seed):
    """A canopy: low ellipsoids."""
    r = random.Random(seed); g = K.Geo()
    for (x, y, z, s) in pts:
        prof = K.Profile(.0001, -1); [prof.to(math.sin(a) * 1.0, -math.cos(a)) for a in (math.pi * k / 5 for k in range(1, 5))]; prof.to(.0001, 1)
        g.merge(K.lathe(prof, 7), T((x, y, z)) @ RZ(r.uniform(0, 3)) @ Matrix.Diagonal((s * r.uniform(.9, 1.2), s * r.uniform(.9, 1.2), s * r.uniform(.55, .8), 1)))
    return g


def canopy_tree(h, spread, seed, leaf='leaf'):
    r = random.Random(seed); wood = K.Geo().merge(trunk(h * .5, h * .035 + .05, h * .02 + .03, r.uniform(-.3, .3))); pts = []
    for k in range(5):
        a = k * math.tau / 5 + r.uniform(-.3, .3); d = spread * r.uniform(.25, .5); z = h * r.uniform(.62, .8)
        wood.merge(O.tube([(0, 0, h * .45), (math.cos(a) * d * .5, math.sin(a) * d * .5, h * .55), (math.cos(a) * d, math.sin(a) * d, z)], [h * .02 + .03, h * .014 + .02, .03], 5)); pts.append((math.cos(a) * d, math.sin(a) * d, z, spread * .34))
    pts += [(0, 0, h * .86, spread * .4)] + [(r.uniform(-.3, .3) * spread, r.uniform(-.3, .3) * spread, h * r.uniform(.7, .9), spread * .28) for _ in range(3)]
    return [(wood, MAT['bark']), (blobs(pts, seed), MAT[leaf])]


def shrub(h, w, seed, leaf='leaf2', stem=True):
    r = random.Random(seed); pts = [(r.uniform(-.3, .3) * w, r.uniform(-.3, .3) * w, h * r.uniform(.5, .8), w * r.uniform(.3, .42)) for _ in range(5)]
    parts = [(blobs(pts, seed), MAT[leaf])]
    if stem: parts.insert(0, (K.Geo().merge(trunk(h * .55, .05, .03)), MAT['bark']))
    return parts


def frond(L, droop, leaflets=11, w=.34):
    """One feather leaf along +x from the origin: a rachis and paired leaflets."""
    g = K.Geo(); P = lambda u: Vector((L * u, 0, L * (.42 * u - droop * u * u))); pts = [P(i / leaflets) for i in range(leaflets + 1)]
    for i in range(1, leaflets + 1):
        p, q = pts[i - 1], pts[i]; ww = w * L * math.sin(math.pi * (i - .3) / (leaflets + .6)) ** .7
        for sy in (-1, 1): g.add([tuple(p), tuple(q), (q.x - .05 * L, sy * ww, q.z - .22 * ww), (p.x - .05 * L, sy * ww * .9, p.z - .22 * ww)], [(0, 1, 2, 3) if sy > 0 else (0, 3, 2, 1)])
    return g


def feather_palm(h, seed, crown=2.6, lean=.4):
    r = random.Random(seed); ln = r.uniform(-lean, lean); tr = K.Geo().merge(trunk(h, .19, .11, ln, 8, 9)); fr = K.Geo()
    for k in range(13): fr.merge(frond(crown * r.uniform(.85, 1.1), r.uniform(.35, .7) + .25 * (k % 3)), T((ln, 0, h)) @ RZ(k * math.tau / 13 + r.uniform(-.2, .2)) @ O.RY(-r.uniform(.1, .7)))
    return [(tr, MAT['palm_trunk']), (fr, MAT['frond'])]


def fan_palm(h, seed, leaves=12, rad=.75):
    r = random.Random(seed); tr = K.Geo().merge(trunk(h, .11, .08, r.uniform(-.1, .1), 7, 4)); fr = K.Geo()
    for k in range(leaves):
        a = k * math.tau / leaves + r.uniform(-.2, .2); el = r.uniform(-.2, .9); M = T((0, 0, h)) @ RZ(a) @ O.RY(-el); pet = rad * r.uniform(.6, 1.1)
        fan = K.Geo().add([(pet, 0, 0)] + [(pet + rad * math.cos(t) * .9, rad * math.sin(t), .05 * math.cos(3 * t)) for t in (math.pi * (i / 8 - .5) * .95 for i in range(9))], [(0, i + 1, i + 2) for i in range(8)])
        fr.merge(fan, M); fr.merge(O.tube([(0, 0, 0), (pet, 0, 0)], [.014, .01], 4), M)
    return [(tr, MAT['palm_trunk']), (fr, MAT['frond'])]


# the invoice, line by line: (botanical name, common name, quantity, form)
INVOICE = [
    ('Caesalpinia ferrea', 'Brazilian ironwood', 1, ('tree', 7.5, 6, 'leaf2')), ('Ceiba pentandra', 'kapok tree', 1, ('tree', 9, 7, 'leaf')), ('Bursera simaruba', 'turpentine tree', 2, ('tree', 6.5, 5, 'leaf2')),
    ('Enterolobium cyclocarpum', 'elephant ear tree', 2, ('tree', 7, 8, 'leaf')), ('Pterocarpus indicus', 'narra', 4, ('tree', 6, 5.5, 'leaf3')), ('Samanea saman', 'monkey-pod rain tree', 7, ('tree', 6.5, 9, 'leaf')),
    ('Terminalia catappa', 'tropical almond', 6, ('tree', 5.2, 5.5, 'leaf3')),
    ('Aiphanes media', 'ruffle palm', 2, ('feather', 3.2, 1.8)), ('Cocos nucifera', 'coconut palm', 4, ('feather', 6.5, 3.2)), ('Coccothrinax alta', 'tyre palm', 18, ('fan', 1.6, .6)),
    ('Livistona rotundifolia', 'round-leaf fan palm', 10, ('fan', 2.6, .9)), ('Ptychosperma elegans', 'solitaire palm', 30, ('feather', 4.6, 2.0)), ('Ptychosperma macarthurii', 'MacArthur palm', 3, ('feather', 4.0, 2.1)),
    ('Cassine xylocarpa', 'marble tree', 5, ('tree', 3.9, 3, 'leaf')), ('Coccoloba uvifera', 'sea grape', 40, ('shrub', 2.4, 2.6, 'leaf3')), ('Erithalis fruticosa', 'black torch', 30, ('shrub', 1.0, 1.0, 'leaf')),
    ('Guaiacum officinale', 'lignum vitae', 65, ('shrub', 1.5, 1.5, 'leaf')), ('Jacquinia arborea', 'torchwood', 40, ('shrub', 1.3, 1.2, 'leaf2')), ('Lawsonia inermis', 'henna', 3, ('shrub', 2.6, 1.8, 'leaf2')),
]
PLANT_FILE = ('EFTA01734105', 'DataSet10'); total_plants = sum(q for _, _, q, _ in INVOICE)
works.append(dict(id='work_grounds_plants', room='grounds', title='Plants Available for Shipment', medium='The nursery invoice for the island, 14 July 2011, planted line by line: ' + ', '.join(f'{q} {c}' for _, c, q, _ in INVOICE),
                  object='plant', photographs=total_plants, files='EFTA01734105', note=f'{total_plants} plants, as invoiced.', info='A line on the nursery invoice in the files: plants available for shipment to the island.'))
HABIT_OF = {'Brazilian ironwood': 'open', 'kapok tree': 'kapok', 'turpentine tree': 'twist', 'elephant ear tree': 'dome', 'narra': 'dome', 'monkey-pod rain tree': 'umbrella', 'tropical almond': 'tiered', 'marble tree': 'round'}
SHRUB_LEAF = {'sea grape': 'round', 'black torch': 'ellip', 'lignum vitae': 'ellip', 'torchwood': 'ellip', 'henna': 'fine'}
PALM_OF = {'ruffle palm': 'ruffle', 'coconut palm': 'coconut', 'solitaire palm': 'solitaire', 'MacArthur palm': 'macarthur', 'tyre palm': 'coccothrinax', 'round-leaf fan palm': 'livistona'}
on_ellipse = lambda t, k=1.0: (CX + (RXD * k) * math.cos(t), CY + (RYD * k) * math.sin(t))
spots = {}
spots['solitaire palm'] = [on_ellipse(math.radians(a), 1.12) for a in list(range(200, 341, 10)) + list(range(20, 161, 10))]            # an allée round the drive
spots['coconut palm'] = [(-12.5, 17), (12.5, 17), (-13.5, 23.5), (13.5, 23.5)]
spots['MacArthur palm'] = [(-3.0, 49.5), (3.4, 49.2), (0, 65.5)]; spots['ruffle palm'] = [(-8.5, 57), (8.5, 57)]
spots['monkey-pod rain tree'] = [(-52, 30), (52, 30), (-55, 52), (55, 52), (-50, 76), (50, 76), (0, 88)]
spots['tropical almond'] = [(-44, 20), (44, 20), (-30, 86), (30, 86), (-57, 64), (57, 64)]; spots['narra'] = [(-36, 90), (36, 90), (-58, 42), (58, 42)]
spots['kapok tree'] = [(-16, 90)]; spots['Brazilian ironwood'] = [(16, 90)]; spots['turpentine tree'] = [(-24, 17.5), (24, 17.5)]; spots['elephant ear tree'] = [(-58, 86), (58, 86)]
spots['marble tree'] = [(-20, 30), (20, 30), (-9, 30), (9, 30), (0, 76)]; spots['henna'] = [(-6, 22.8), (6, 22.8), (0, 47)]
spots['lignum vitae'] = [(sx * (12.5 + 2.2 * i), 44 + 2.2 * j) for sx in (-1, 1) for i in range(5) for j in range(7)][:65]                     # two clipped parterres either side of the fountain
spots['tyre palm'] = [(sx * (11 + 2.4 * i), 66) for sx in (-1, 1) for i in range(5)] + [(sx * (11 + 2.4 * i), 69) for sx in (-1, 1) for i in range(4)]
spots['round-leaf fan palm'] = [(sx * 4.2, 24 + 4.6 * i) for sx in (-1, 1) for i in range(5)]
spots['sea grape'] = [(-57 + 114 * i / 39, 93.5) for i in range(40)]                                                                         # the hedge along the avenue
spots['torchwood'] = [(sx * 60, 17 + 3.6 * i) for sx in (-1, 1) for i in range(20)]; spots['black torch'] = [(sx * (26 + 1.6 * i), 15.2) for sx in (-1, 1) for i in range(15)]
for bot, common, qty, form in INVOICE:
    pts = spots[common]; assert len(pts) >= qty, (common, len(pts), qty)
    nv = min(3 if form[0] in ('tree', 'shrub') or qty > 9 else 2, qty)      # the palms seen by the few: fewer variants of them
    for v in range(nv):
        nm = f'{common.replace(" ", "_")}_{v}'; seed = zlib.crc32(f'{common}{v}'.encode()) % 9999
        fol = MAT[{'leaf': 'foliage_deep', 'leaf2': 'foliage_olive', 'leaf3': 'foliage_blue'}[form[3]]] if form[0] in ('tree', 'shrub') else None
        if form[0] == 'tree': parts = TR.broadleaf(form[1], form[2], seed, HABIT_OF[common], MAT, fol, MAT['shade'], MAT['bark'])
        elif form[0] == 'shrub': parts = TR.shrub(form[1], form[2], seed, SHRUB_LEAF[common], fol, MAT['shade'], MAT['bark'], clipped=common == 'lignum vitae')
        elif form[0] == 'feather': parts = TR.feather_palm(form[1], form[2], seed, PALM_OF[common], MAT)
        else: parts = TR.fan_palm(form[1], form[2], seed, PALM_OF[common], MAT)
        kind(nm, ob=TR.to_object(nm, parts, coll))
    for i, (x, y) in enumerate(pts[:qty]):
        nm = f'{common.replace(" ", "_")}_{i % nv}'; s = rnd.uniform(.88, 1.14)
        put(nm, T((x, y, 0)) @ RZ(rnd.uniform(0, math.tau)) @ Matrix.Diagonal((s, s, s, 1)), 'work_grounds_plants', *PLANT_FILE, f'{common} ({bot})', rad=.35 if form[0] != 'shrub' else form[2] * .42)
for x, y in ((-30, 40), (30, 40), (-30, 72), (30, 72)): light('grove', (x, y, 12), (x, y, 0), 6000, (.8, .9, 1.0), 110, 1.0)

# ------------------------------------------------------------------ the giant things, in ranks
def import_glb(path, name, length, yaw=0.0, tris=None, mat=None):
    """A downloaded model, joined, turned so its length lies along y, scaled to its real length, standing on z = 0."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = list(set(bpy.data.objects) - before); names = [o.name for o in new]
    ms = [o for o in new if o.type == 'MESH' and len(o.data.polygons) > 2]        # a two-face mesh is a backdrop card, not part of the thing
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o is not None and o != ob: bpy.data.objects.remove(o, do_unlink=True)
    ob.rotation_euler.z += yaw; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    lo = Vector(map(min, zip(*[v.co for v in ob.data.vertices]))); hi = Vector(map(max, zip(*[v.co for v in ob.data.vertices])))
    if hi.x - lo.x > hi.y - lo.y: ob.rotation_euler.z = math.pi / 2; bpy.ops.object.transform_apply(rotation=True); lo = Vector(map(min, zip(*[v.co for v in ob.data.vertices]))); hi = Vector(map(max, zip(*[v.co for v in ob.data.vertices])))
    s = length / (hi.y - lo.y); c = (lo + hi) / 2; ob.data.transform(Matrix.Diagonal((s, s, s, 1)) @ T((-c.x, -c.y, -lo.z)))
    n0 = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris and n0 > tris * 1.15:                      # thinned for the ranks: these are seen by the hundred
        m = ob.modifiers.new('thin', 'DECIMATE'); m.ratio = tris / n0; bpy.ops.object.modifier_apply(modifier='thin')
    if mat: ob.data.materials.clear(); ob.data.materials.append(mat)
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    coll.objects.link(ob); return ob


def rank(key, title, medium, model, length, origin, cols, dx, dy, n=None, yaw=0.0, label=None, face=0.0, tris=None, mat=None, stagger=0.0):
    """One object per photograph that shows one, parked in rows on the grass."""
    if not (n or MANIFEST[key]['photos']): return        # no photograph with nobody in it shows one: nothing is parked
    files = MANIFEST[key].get('refs') or [['', '']]; n = n or MANIFEST[key]['photos']; wid = f'work_grounds_{key}'      # link only to photographs with nobody in them
    works.append(dict(id=wid, room='grounds', title=title, medium=medium, object=MANIFEST[key]['label'], photographs=MANIFEST[key]['photos'], files=''))
    kind(key, ob=import_glb(model, key, length, yaw, tris, MAT.get(mat) if mat else None))
    for i in range(n):
        r_, c_ = divmod(i, cols); x = origin[0] + (c_ - (cols - 1) / 2) * dx; y = origin[1] + r_ * dy + (c_ % 2) * stagger; f = files[i % len(files)]
        put(key, T((x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05), 0)) @ RZ(face + rnd.uniform(-.02, .02)), wid, f[0], f[1], label or MANIFEST[key]['label'].lower(), rad=min(dx, length) * .42)
    W, D = cols * dx, math.ceil(n / cols) * dy; nx, ny = max(1, round(W / 55)), max(1, round(D / 55))     # floodlights on a grid over the field
    for i in range(nx):
        for j in range(ny):
            p = (origin[0] - W / 2 + (i + .5) * W / nx, origin[1] - dy / 2 + (j + .5) * D / ny); light('rank', (p[0], p[1], 18), (p[0], p[1], 0), 22000, (1, .96, .9), 125, 1.0)


def park(key, title, medium, makers, origin, cols, dx, dy, face=math.pi, light_w=14000):
    """One object per photograph, of the kinds the photographs name: makers is [(name, label, parts or a made object, how many in ten)]."""
    n = MANIFEST[key]['photos']
    if not n: return
    files = MANIFEST[key].get('refs') or [['', '']]; wid = f'work_grounds_{key}'; order = [m for m in makers for _ in range(m[3])]
    works.append(dict(id=wid, room='grounds', title=title, medium=medium.format(n=n), object=MANIFEST[key]['label'], photographs=n, files=''))
    for i in range(n):
        name, label, made, _ = order[i * len(order) // n]
        if name not in kinds: thing = made(); kind(name, **(dict(ob=thing) if isinstance(thing, bpy.types.Object) else dict(parts=thing)))
        r_, c_ = divmod(i, cols); x = origin[0] + (c_ - (min(cols, n) - 1) / 2) * dx; y = origin[1] + r_ * dy; f = files[i % len(files)]
        put(name, T((x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05), 0)) @ RZ(face + rnd.uniform(-.03, .03)), wid, f[0], f[1], label, rad=dx * .4, key=key)
    light('rank', (origin[0], origin[1] + (math.ceil(n / cols) - 1) * dy / 2, 16), (origin[0], origin[1] + (math.ceil(n / cols) - 1) * dy / 2, 0), light_w, (1, .96, .9), 125, 1.0)


G = Path('/mnt/user-data/uploads/MEGA/EpsteinFiles/_models/objaverse/glb')
VM = V.mats(); glb = lambda uid, name, length, tris=None, yaw=0.0: (lambda: import_glb(G / f'{uid}.glb', name, length, yaw, tris))
# What the audit of 8 Dec left on the lawn. Each count is of photographs in which the description plainly names the thing.
park('truck', 'Motor Pool', '{n} trucks, one for each photograph that shows one: a white dump truck, a yellow cement mixer, a white tanker, a box truck, the cab of a semi.',
     [(f'truck_{b}', f'{dict(dump="dump truck", mixer="cement mixer truck", tanker="tanker truck", box="box truck", cab="semi-truck cab")[b]}', (lambda b=b: V.truck(VM, b)), 2) for b in V.TRUCKS], (-90, 24), 5, 4.8, 10)
park('ambulance', 'Standing By', 'A white ambulance with red and silver stripes, as one photograph shows it.', [('ambulance', 'ambulance', lambda: V.truck(VM, 'ambulance'), 10)], (-112, 24), 1, 4, 8)
park('car', 'Visitors', '{n} cars, one for each photograph that shows one parked: dark sedans, a white sedan, a white SUV.',
     [('sedan_navy', 'dark sedan', lambda: V.car(VM, 'sedan', 'navy'), 6), ('sedan_white', 'white sedan', lambda: V.car(VM, 'sedan', 'white'), 2), ('suv_white', 'white SUV', lambda: V.car(VM, 'suv', 'white'), 2)], (-90, 44), 5, 3.4, 6)
park('jetski', 'Wake', '{n} jet skis, one for each photograph that shows them, most on their trailers.',
     [('jet_ski_red', 'jet ski on a trailer', lambda: V.jet_ski(VM, 'red'), 4), ('jet_ski_silver', 'jet ski', lambda: V.jet_ski(VM, 'silver', False), 3), ('jet_ski_orange', 'jet ski on a trailer', lambda: V.jet_ski(VM, 'orange'), 3)], (-90, 84), 7, 2.7, 5)
park('loader', 'Plant', '{n} machines, one for each photograph that shows a loader: telehandlers, skid-steer loaders, front-end loaders.',
     [('telehandler', 'telehandler', lambda: V.telehandler(VM), 3), ('skid_steer', 'skid-steer loader', lambda: V.skid_steer(VM), 3), ('front_loader', 'front-end loader', glb('df9c3cfa98bb40598cfa7b96027db2a5', 'front_loader', 6.2, 4200), 4)], (90, 24), 7, 4.6, 9)
park('compactor', 'Rolled Flat', '{n} road rollers, one for each photograph that shows a roller or a compactor.', [('road_roller', 'road roller', lambda: V.road_roller(VM), 10)], (90, 42), 4, 3.8, 7)
park('atv', 'Off Road', '{n} vehicles, one for each photograph that shows them: quad bikes, and the green utility vehicles with a cargo bed.',
     [('quad', 'quad bike', glb('aa9d465112c8419a832f204e0d97fa52', 'quad', 2.1, 1500), 6), ('utv', 'utility vehicle', lambda: V.utv(VM), 4)], (0, 112), 10, 2.7, 4.2)

park('tractor', 'Grounds Crew', '{n} tractors, one for each photograph that shows one: green, with yellow seats, most with a front loader; one blue.',
     [('tractor_loader', 'green tractor with a front loader', lambda: V.tractor(VM, 'green', True), 5), ('tractor_green', 'green tractor', lambda: V.tractor(VM, 'green', False), 3), ('tractor_blue', 'blue tractor with a front loader', lambda: V.tractor(VM, 'blue', True), 2)], (90, 58), 5, 4.4, 6.2)
# 8 Dec: the kinds that were counted and stood nowhere, and belong out of doors
park('shipping_container', 'Freight', '{n} shipping containers, one for each photograph that shows one: dark green, the doors standing open.', [('shipping_container', 'shipping container', lambda: V.shipping_container(VM), 10)], (-90, 104), 3, 4.6, 8.6)
park('kayak', 'Paddle', '{n} kayaks, one for each photograph that shows one, yellow and red, lying on the ground.', [('kayak_yellow', 'kayak', lambda: V.kayak(VM, 'kayak_yellow', 'red'), 5), ('kayak_orange', 'kayak', lambda: V.kayak(VM, 'kayak_yellow', 'orange'), 5)], (-112, 64), 2, 1.5, 4, light_w=5000)
park('temple', 'Shade', '{n} shelters, one for each photograph that shows a gazebo or a pavilion: thatched gazebos with white lattice, and a white pavilion on four square columns.',
     [('gazebo_thatched', 'thatched gazebo', lambda: V.gazebo(VM, True), 7), ('pavilion_white', 'white pavilion', lambda: V.gazebo(VM, False), 3)], (-128, 96), 2, 8.5, 9)
park('umbrella', 'Fair Weather', '{n} umbrellas, one for each photograph that shows one, open on their poles: black, white, black and white in stripes. Nobody is under them.',
     [('umbrella_black', 'black umbrella', lambda: V.market_umbrella(VM, 'dark'), 5), ('umbrella_white', 'white umbrella', lambda: V.market_umbrella(VM, 'white'), 3), ('umbrella_striped', 'striped umbrella', lambda: V.market_umbrella(VM, 'dark', 'white'), 2)], (0, 134), 8, 3.8, 4.2)
park('grill', 'Covered', '{n} grills, one for each photograph that shows one. Each is under its black cover, as photographed.', [('covered_grill', 'grill under a cover', lambda: V.covered_grill(VM), 10)], (122, 30), 3, 2.6, 2.6, light_w=6000)
park('fuel', 'Refill', '{n} fuel containers, one for each photograph that shows propane or fuel: white propane cylinders, and red gas cans.', [('propane', 'propane cylinder', lambda: V.fuel(VM, 'propane'), 7), ('gas_can', 'gas can', lambda: V.fuel(VM, 'can'), 3)], (122, 42), 6, 1.0, 1, light_w=4000)
park('flag', 'Colours', '{n} flags, one for each photograph that shows one: on poles, hanging, too far off to say whose; and one folded on a bin.', [('flagpole', 'flag on a pole', lambda: V.flagpole(VM), 7), ('folded_flag', 'folded flag', lambda: V.flagpole(VM, True), 3)], (122, 58), 4, 4.5, 1, light_w=9000)
park('lounger', 'Seen Through a Door', 'A glass-topped table and four chairs, as one photograph shows them through a glass door.', [('patio_set', 'patio table and chairs', lambda: V.patio_set(VM), 10)], (122, 74), 1, 3, 1, light_w=5000)

G_ = G
RANKS = json.load(open(Path(__file__).parent / 'ranks.json')) if (Path(__file__).parent / 'ranks.json').exists() else []
for r in RANKS:
    if (G / r['file']).exists(): rank(r['key'], r['title'], r['medium'], G / r['file'], r['length'], r['origin'], r['cols'], r['dx'], r['dy'], r.get('n'), math.radians(r.get('yaw', 0)), r.get('label'), math.radians(r.get('face', 0)), r.get('tris'), r.get('mat'), r.get('stagger', 0))
    else: print('MISSING MODEL', r['file'])

# ------------------------------------------------------------------ write
sc.world = bpy.data.worlds.new('night'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.006, .009, .02, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .8; sc.render.resolution_x, sc.render.resolution_y = 1120, 700
OUT.mkdir(parents=True, exist_ok=True); WEB.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'grounds.blend'))
inst = [o for o in coll.objects if o.name.startswith('i_')]
for o in inst: o.hide_render = False
VIEWS = dict(tractors=((84, 49, 2.2), (92, 59, 1), 24), containers=((-76, 92, 3), (-90, 107, 1.3), 22), umbrellas=((-16, 123, 2.6), (2, 136, 1.5), 22), east2=((115, 20, 2.4), (123, 40, .6), 20), east3=((132, 52, 2.6), (121, 66, 1.2), 22), gazebos=((-110, 84, 3), (-126, 100, 2), 22), kayaks=((-106, 60, 1.8), (-112, 66, .2), 28), west=((-62, 14, 7), (-92, 52, 0), 20), east=((62, 14, 7), (92, 56, 0), 20), atvs=((0, 100, 4), (0, 116, 0), 22), front=((0, 74, 1.7), (0, 13, 7), 24), drive=((-30, 40, 1.7), (6, 14, 6), 22), ranks=((40, 30, 1.7), (30, 60, 2), 20), air=((0, 120, 45), (0, 40, 0), 28), north=((0, -30, 95), (0, 170, 0), 18))
if '--render' in argv:
    if '--draft' in argv: sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 800, 500
    for name in [a for a in argv[argv.index('--render') + 1:] if a in VIEWS]:
        loc, look, lens = VIEWS[name]; cam = bpy.data.cameras.new(name); cam.lens = lens; cam.clip_end = 400; ob = bpy.data.objects.new('cam_' + name, cam); sc.collection.objects.link(ob)
        ob.location = loc; ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob; sc.render.filepath = str(OUT / f'grounds_{name}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
for o in inst: bpy.data.objects.remove(o, do_unlink=True)        # instances travel as matrices, not meshes
for o in bpy.context.view_layer.objects: o.select_set(o.type == 'MESH')
bpy.context.view_layer.objects.active = next(o for o in coll.objects if o.type == 'MESH')
bpy.ops.export_scene.gltf(filepath=str(WEB / 'grounds.glb'), export_format='GLB', use_selection=True, export_yup=True, export_cameras=False, export_lights=False, export_extras=False, export_image_format='JPEG', export_jpeg_quality=85)
walk = [[LAWN[0] + 1, YF + .0], [LAWN[1] - 1, YF + .0], [LAWN[1] - 1, LAWN[3] - 3.5], [LAWN[0] + 1, LAWN[3] - 3.5]]
json.dump(dict(census='search', room=dict(name='North Lawn', h=30, outline=walk, lm=None, scale=1), door=dict(a='halls', b='grounds', x=0, y=12.55, w=2.0, h=3.9), columns=[[x, y, PD * .62] for x, y in cols] + [[CX, CY, 7.0]],
               lights=lights, works=works, placed=placed), open(WEB / 'grounds.json', 'w'), separators=(',', ':'))
print('GROUNDS', len(kinds), 'kinds', sum(len(v) for v in placed.values()), 'placed', len(lights), 'lights', sum(len(o.data.polygons) for o in coll.objects if o.type == 'MESH'), 'polys in file', flush=True)
