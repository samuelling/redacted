"""The installations: what the files show, arranged as works in the rooms of the State Floor.

    blender-python install.py -- OUT_DIR MANIFEST_JSON MODELS_DIR [--render name ...]

Opens OUT_DIR/state_floor.blend (from house.py), adds the works and the gallery lighting, saves
OUT_DIR/state_floor_works.blend. Every placed object carries the DOJ file number of a photograph that shows the thing.
"""
import json
import math
import random
import shutil
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Matrix, Vector

import kit as K
import objects as O
import sculpt as S
import found as F
import stock as ST

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MANIFEST, MODELS = Path(argv[0]), json.load(open(argv[1])), Path(argv[2])
bpy.ops.wm.open_mainfile(filepath=str(OUT / 'state_floor.blend'))
K._MATS.update({m.name: m for m in bpy.data.materials})
rnd = random.Random(7); T = Matrix.Translation; RZ = O.RZ
MM = ST.mats(F.mats(O.mats())); O.M_NAMES.update(MM)
OBJ = MANIFEST['objects']


def files(key):
    """DOJ file numbers for the objects of one kind, cycled: only photographs that show the thing and nobody, and that
    passed every image screen ('refs' in the manifest). A kind with none gives objects no file number and no link."""
    fs = OBJ[key].get('refs') or [['', '']]
    i = 0
    while True:
        yield fs[i % len(fs)]; i += 1


def work(room, title, key, medium):
    """A collection for one work, with its label data."""
    c = bpy.data.collections.new(f'work_{room}_{key}'); bpy.data.collections[room].children.link(c)
    c['title'] = title; c['photographs'] = OBJ[key]['photos']; c['object'] = OBJ[key]['label']; c['medium'] = medium
    return c


def spot(coll, loc, target, energy, size=50, blend=.4, color=(1, .93, .82), radius=.05):
    L = bpy.data.lights.new('spot', 'SPOT'); L.energy = energy; L.spot_size = math.radians(size); L.spot_blend = blend; L.color = color; L.shadow_soft_size = radius
    ob = bpy.data.objects.new('spot', L); coll.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob


def dim(room, energy):
    for ob in bpy.data.collections[room].objects:
        if ob.type == 'LIGHT': ob.data.energy = energy


def import_model(name):
    """A Poly Haven model (CC0) from the site's model folder, joined into one mesh object at the origin."""
    tmp = Path(tempfile.mkdtemp()) / f'{name}.gltf'; shutil.copy(MODELS / f'{name}.json', tmp)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(tmp)); new = [o for o in set(bpy.data.objects) - before]
    meshes = [o for o in new if o.type == 'MESH']; others = [o.name for o in new if o.type != 'MESH']
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); ob.name = name
    for nm in others:
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    return ob


# ------------------------------------------------------------------ Cross Hall: Hold, please
def cross_hall_phones():
    c = work('halls', 'Hold, Please', 'telephone', 'Telephones, off the hook')
    src = source(c, 'telephone', O.telephone(MM))      # eight versions: white corded, black and grey multi-line sets, a white cordless in its cradle
    f = files('telephone'); n = OBJ['telephone']['photos']; placed = 0
    # three lines the length of the Cross Hall and one up the Entrance Hall; the lines break where a visitor has to cross them
    gaps = ((-9.0, .8), (0, 1.25), (9.3, .8)); segs = []
    for y in (-1.12, -.4, .32):
        x = -11.6
        for gx, gw in gaps: segs.append(((x, y), (gx - gw, y))); x = gx + gw
        segs.append(((x, y), (12.3, y)))
    segs.append(((0, 1.5), (0, 11.3)))
    total_len = sum((Vector(q) - Vector(p)).length for p, q in segs); per = [round(n * (Vector(q) - Vector(p)).length / total_len) for p, q in segs]; per[-1] += n - sum(per)
    for (a, b), k in zip(segs, per):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); yaw = math.atan2(d.y, d.x) - math.pi / 2
        for j in range(k):
            p = a + (b - a) * ((j + .5) / k)
            field(c, src, T((p.x + rnd.uniform(-.012, .012), p.y + rnd.uniform(-.012, .012), .013)) @ RZ(yaw + rnd.uniform(-.09, .09)), 'telephone', 'telephone', f); placed += 1
    dim('halls', 14)
    for x in range(-10, 13, 4): spot(c, (x, -.4, 5.2), (x, -.4, 0), 520, 46, .6)
    for y in (3.5, 7, 10.2): spot(c, (0, y, 5.2), (0, y, 0), 300, 34, .6)
    return placed


# ------------------------------------------------------------------ Entrance Hall: The Release
def entrance_boxes():
    """One box for every photograph that shows cardboard boxes. The audit found them brown cartons in storerooms far more
    often than white file boxes, so that is the mix: columns of cartons to the ceiling, and a few of the white boxes."""
    c = work('halls', 'The Release', 'banker_box', 'Cardboard boxes, stacked to the ceiling'); f = files('banker_box'); n = OBJ['banker_box']['photos']; own = random.Random(71)
    srcs = [(source(c, f'carton_{i}', F.carton(MM, w, d, h)), h) for i, (w, d, h) in enumerate(F.CARTONS)]; white = (source(c, 'banker_box', O.banker_box(MM)), .2555)
    opened = {h_: source(c, f'carton_{i}_open', F.carton(MM, w, d, h_, True)) for i, (w, d, h_) in enumerate(F.CARTONS)}      # the top box of some columns stands open, its flaps up (EFTA00000025)
    cols = [(sx * x, y) for y in (3.7, 4.9, 6.1, 7.3, 8.5, 9.7, 10.9) for x in (1.75, 2.95, 4.15, 5.35) for sx in (1, -1)]; own.shuffle(cols); placed = 0
    for x, y in cols:
        if placed >= n: break
        src, h = white if own.random() < .07 else own.choice(srcs); lean = own.uniform(-.004, .004), own.uniform(-.004, .004)
        top_open = own.random() < .3 and src is not white[0]
        for k in range(int(5.36 / h)):
            if placed >= n: break
            if top_open and (k == int(5.36 / h) - 1 or placed == n - 1): src = opened[h]
            field(c, src, T((x + lean[0] * k + own.uniform(-.008, .008), y + lean[1] * k + own.uniform(-.008, .008), k * (h + .0005))) @ RZ(own.choice((0, math.pi / 2, math.pi)) + own.uniform(-.05, .05)), 'banker_box', 'cardboard box', f); placed += 1
    c['medium'] = f'{n} cardboard boxes, one for each photograph that shows them, in columns to the ceiling: brown cartons, and a few white file boxes.'
    for x in (-3.55, 3.55):
        for y in (4.3, 7.3, 10.3): spot(c, (x, y, 5.45), (x, y, 0), 420, 80, .9)
    return placed


# ------------------------------------------------------------------ East Room: Sitting Room, Interrupted
def east_room_hanging():
    c = work('east_room', 'Sitting Room, Interrupted', 'sofa', 'Sofas, armchairs, lamps, tables and pillows hung from the ceiling round one bulb')
    import works_c as WC, soft_c as SC; SC.mats(MM)
    # the house's own builders in the photographed colours (EFTA00000144, 151, 1028): white, cream and teal sofas, cream
    # armchairs with pink bergeres and a coral tub chair among their versions, a gilt-and-glass coffee table, brass
    # candlestick and urn lamps with cream shades, cream, orange and damask pillows; the console and the clock stay downloaded
    made = {'sofa_white': lambda: ST.sofa(MM, 'sofa_white'), 'sofa_cream': lambda: ST.sofa(MM, 'sofa_cream'), 'sofa_teal': lambda: ST.sofa(MM, 'sofa_teal'),
            'armchair_cream': lambda: F.club_chair(MM), 'armchair_orange': lambda: F.club_chair(MM, 'cloth_orange', False), 'gilt_coffee_table': lambda: WC.gilt_coffee_table(MM),
            'pillow_cream': lambda: O.pillow(MM, 'cloth_cream'), 'pillow_orange': lambda: O.pillow(MM, 'cloth_orange'), 'pillow_damask': lambda: O.pillow(MM, 'damask_red'),
            'lamp_candlestick': lambda: F.lamp(MM, 'candlestick'), 'lamp_urn': lambda: F.lamp(MM, 'urn'), 'tv': lambda: F.flat_screen(MM, 1.1, True), 'mirror_gilt': lambda: F.mirror(MM, 'gilt', .7, 1.0)}
    kinds = [('sofa_white', 'sofa', 8), ('sofa_cream', 'sofa', 6), ('sofa_teal', 'sofa', 4), ('armchair_cream', 'armchair', 10), ('armchair_orange', 'armchair', 6), ('gilt_coffee_table', 'coffee_table', 10),
             ('pillow_cream', 'pillow', 8), ('pillow_orange', 'pillow', 5), ('pillow_damask', 'pillow', 5), ('lamp_candlestick', 'lamp', 6), ('lamp_urn', 'lamp', 6),
             ('ClassicConsole_01', 'side_table', 4), ('vintage_grandfather_clock_01', 'clock', 3), ('tv', 'tv', 5), ('mirror_gilt', 'mirror', 4)]
    c['note'] = 'Not a count: a sitting room of the kinds of thing the photographs show, hung round one bulb.'
    h = 6.1; centre = Vector((19.1, 0, 2.5)); wires = K.Geo(); placed = 0; taken = []
    for name, key, count in kinds:
        if name in made: src = source(c, f'east_{name}', made[name]()); vs = VARS.get(src.name, [src])
        else:
            try: src = import_model(name)
            except Exception as e: print('MODEL FAILED', name, e); continue
            c.objects.link(src); src.hide_render = True; src.hide_viewport = True; vs = [src]
        f = files(key)
        size = max(src.dimensions) or 1
        for k in range(count):
            for attempt in range(60):
                u = rnd.random() ** .5; a = rnd.uniform(0, math.tau); rr = 1.2 + 3.1 * u
                p = centre + Vector((math.cos(a) * rr * .98, math.sin(a) * rr * 2.25, rnd.uniform(-1.5, 2.3)))
                if all((p - q).length > (size + s) * .52 for q, s in taken): break
            taken.append((p, size)); fk, ds = next(f)
            rot = Matrix.Rotation(rnd.uniform(0, math.tau), 4, 'Z') @ Matrix.Rotation(rnd.gauss(0, .45), 4, 'X') @ Matrix.Rotation(rnd.gauss(0, .45), 4, 'Y')
            ob = O.place(vs[k % len(vs)], T(p) @ rot, c, dict(efta=fk, ds=ds, kind=key)); ob.hide_render = False; ob.hide_viewport = False; placed += 1
            for dx, dy in ((.12, .08), (-.1, -.1)):
                top = p + rot.to_3x3() @ Vector((dx * size, dy * size, src.dimensions.z * .5)); wires.box(top.x - .0015, top.x + .0015, top.y - .0015, top.y + .0015, min(top.z, h - .01), h)
    wires.obj('east_room_wires', MM['wire'], coll=c, smooth=0)
    dim('east_room', 0)
    bulb = bpy.data.lights.new('bare_bulb', 'POINT'); bulb.energy = 2200; bulb.color = (1, .78, .5); bulb.shadow_soft_size = .035
    bo = bpy.data.objects.new('bare_bulb', bulb); c.objects.link(bo); bo.location = centre
    g = K.Geo().merge(K.lathe(K.Profile().to(.012, 0).up(.03).curve(.02, .05, lambda u: (math.sin(u * math.pi / 2), u), 5).curve(-.032, .04, lambda u: (1 - math.cos(u * math.pi / 2), math.sin(u * math.pi / 2)), 5).back(), 16), T(centre + Vector((0, 0, .02))) @ Matrix.Rotation(math.pi, 4, 'X'))
    g.obj('bulb_glass', K.material('bulb_glow', (1, .9, .7), .2, emit=(1, .75, .45), emit_strength=300), coll=c)
    K.Geo().box(centre.x - .002, centre.x + .002, centre.y - .002, centre.y + .002, centre.z + .1, h).obj('bulb_flex', MM['wire'], coll=c, smooth=0)
    return placed


# ------------------------------------------------------------------ Red Room: Operatory
OPERATORY_FILES = ['EFTA00001853', 'EFTA00001854', 'EFTA00001856', 'EFTA00001857', 'EFTA00001858', 'EFTA00001860', 'EFTA00001861', 'EFTA00001862', 'EFTA00001863', 'EFTA00001864', 'EFTA00001865', 'EFTA00002013', 'EFTA00002014', 'EFTA00002015']


def red_room_operatory():
    """The room the search photographs show on the island: a dental chair in the middle of a room whose walls are hung
    with masks of human faces. Rebuilt piece for piece on its own plank floor; the masks go on the Red Room's silk."""
    c = work('red_room', 'Operatory', 'dental_room', 'Dental chair, delivery unit, cabinet of drawers, examination table, baskets, and masks of human faces on the walls, as photographed')
    c['files'] = ','.join(OPERATORY_FILES); f = iter(OPERATORY_FILES * 9); cx, cy = -8.95, -7.9; n = 0

    def put(name, parts, M, kind):
        nonlocal n
        ob = O.make(name, parts, c); ob.matrix_world = M; ob['efta'] = next(f); ob['ds'] = 1; ob['kind'] = kind; n += 1; return ob

    put('operatory_floor', [(K.Geo().box(-2.3, 2.3, -2.5, 2.5, 0, .06), MM['plank'])], T((cx, cy, 0)), 'floor')
    Z = .06
    put('dental_chair_orange', O.dental_chair(MM, 'orange_vinyl', 'grey_enamel', wheels=True), T((cx, cy + .1, Z)) @ RZ(math.pi), 'dental_chair')
    put('dental_unit', O.dental_unit(MM), T((cx - 1.0, cy - .1, Z)) @ RZ(math.radians(160)), 'dental_unit')
    put('operatory_counter', O.operatory_counter(MM), T((cx + .4, cy - 2.05, Z)) @ RZ(math.pi), 'cabinet')
    put('basket_stack', O.basket_stack(MM), T((cx - 1.75, cy - 1.7, Z)), 'basket')
    put('basket_single', O.basket_stack(MM, 1), T((cx - 1.3, cy - 2.0, Z)), 'basket')
    put('exam_table', O.exam_table(MM), T((cx + 1.55, cy + .7, Z)) @ RZ(math.radians(4)), 'exam_table')
    put('white_chair_a', O.white_chair(MM), T((cx + .75, cy + 1.75, Z)) @ RZ(math.radians(200)), 'chair')
    put('white_chair_b', O.white_chair(MM), T((cx + 1.45, cy + 2.05, Z)) @ RZ(math.radians(170)), 'chair')
    put('hourglass_stool', O.hourglass_stool(MM), T((cx - 1.7, cy + 1.6, Z)), 'stool')
    # masks, hung at different heights on three walls, clear of the doors, the mantel and its glass
    N_, E_, W_ = (lambda x, z: T((x, -3.61, z)) @ RZ(math.pi)), (lambda y, z: T((-5.51, y, z)) @ RZ(math.pi / 2)), (lambda y, z: T((-12.39, y, z)) @ RZ(-math.pi / 2))
    hang = [N_(-11.85, 1.55), N_(-11.3, 2.2), N_(-10.75, 1.4), N_(-10.85, 2.75), N_(-11.5, 3.05), N_(-7.55, 1.9), N_(-7.0, 1.45), N_(-6.75, 2.6), N_(-6.15, 2.05), N_(-7.45, 3.1), N_(-6.1, 3.0),
            E_(-4.3, 1.75), E_(-4.95, 2.5), E_(-5.7, 1.5), E_(-6.3, 2.25), E_(-7.0, 1.7), E_(-7.6, 2.75), E_(-8.2, 1.95), E_(-5.9, 3.05), E_(-11.3, 1.9), E_(-10.9, 2.7),
            W_(-4.3, 2.1), W_(-4.95, 1.5), W_(-5.6, 2.55), W_(-6.2, 1.8), W_(-11.7, 2.0)]
    for i, Mx in enumerate(hang): put(f'mask_{i:02d}', O.mask(MM, 100 + i), Mx, 'mask')
    dim('red_room', 0)
    lamp = c.objects['dental_chair_orange'].matrix_world @ Vector((.25, .05, 1.7)); head = c.objects['dental_chair_orange'].matrix_world @ Vector((0, .75, .95))
    spot(c, lamp, head, 260, 70, .5, (.92, .97, 1.0), .06)
    spot(c, (cx, cy, 5.3), (cx, cy, 0), 650, 62, .7)
    for loc, tgt, e in (((-9.6, -6.0, 4.6), (-11.3, -3.6, 2.2), 420), ((-8.3, -6.0, 4.6), (-6.8, -3.6, 2.2), 420), ((-8.0, -5.4, 4.6), (-5.5, -5.2, 2.1), 380), ((-8.0, -7.4, 4.6), (-5.5, -7.3, 2.1), 380),
                        ((-8.0, -10.6, 4.6), (-5.5, -11.1, 2.2), 220), ((-9.9, -5.2, 4.6), (-12.4, -5.2, 2.0), 380)):
        spot(c, loc, tgt, e, 52, .85)
    return n


# ------------------------------------------------------------------ Green Room: The Octagon
OCTAGON_FILES = ['EFTA00002921', 'EFTA00002922', 'EFTA00002923', 'EFTA00002924', 'EFTA00002925', 'EFTA00002926', 'EFTA00002927']


def green_room_octagon():
    """The round stone building with the blue roof: a table cut from a trunk, half under a tarp; chairs of horn and hide;
    masks on the stone; a gilt frame whose picture was already covered when the camera found it."""
    c = work('green_room', 'The Octagon', 'mask', 'Stone, a table cut from a tree trunk, a blue tarp, chairs of horn and hide, masks, and a framed picture found covered')
    c['files'] = ','.join(OCTAGON_FILES); f = iter(OCTAGON_FILES * 9); cx, cy = 9.275, -8.05; n = 0; Rr = 2.95; Z = .05

    def put(name, parts, M, kind):
        nonlocal n
        ob = O.make(name, parts, c); ob.matrix_world = M; ob['efta'] = next(f); ob['ds'] = 1; ob['kind'] = kind; n += 1; return ob

    oct_ = [(Rr / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), Rr / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    put('octagon_floor', [(K.Geo().add([(x, y, 0) for x, y in oct_] + [(x, y, Z) for x, y in oct_], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(reversed(range(8))), tuple(range(8, 16))]), MM['terracotta'])], T((cx, cy, 0)), 'floor')
    side = 2 * Rr * math.tan(math.pi / 8); walls = {}
    for k, a in enumerate((-math.pi / 2, -math.pi / 4, -3 * math.pi / 4, 0)):   # south, south-east, south-west, east: the far sides from the door
        Mw = T((cx + (Rr - .2) * math.cos(a), cy + (Rr - .2) * math.sin(a), Z)) @ RZ(a + math.pi / 2); walls[k] = Mw
        put(f'stone_wall_{k}', O.stone_wall(MM, side - .04, 2.75, seed=k), Mw, 'stone wall')
    on = lambda k, x, z: walls[k] @ T((x, .19, z)) @ RZ(0)     # a point on wall k's room face (the face that looks at the centre)
    put('trunk_table', O.trunk_table(MM), T((cx, cy + .1, Z)) @ RZ(math.radians(200)), 'table')
    for i, (a, d, face) in enumerate(((2.0, 1.75, 0), (3.5, 1.9, 0), (.9, 2.0, 0))):
        p = Vector((cx + d * math.cos(a), cy + .1 + d * math.sin(a)))
        put(f'horn_chair_{i}', O.horn_chair(MM, i), T((p.x, p.y, Z)) @ RZ(a + math.pi / 2), 'chair')
    put('round_mask', O.round_mask(MM), on(1, -.45, 2.15), 'mask'); put('white_mask', O.mask(MM, 7, size=(.2, .52), colour='bone', plain=True), on(1, .55, 1.45), 'mask')      # at different heights (EFTA00001858)
    put('mask_a', O.mask(MM, 31, size=(.3, .44), colour='bone', plain=True), on(0, -.75, 1.95), 'mask'); put('mask_b', O.mask(MM, 32, size=(.2, .28), colour='mask_yellow'), on(0, 0, 1.45), 'mask'); put('mask_c', O.mask(MM, 33, size=(.36, .5), colour='mask_brown', plain=True), on(0, .75, 2.15), 'mask')
    put('totem', O.totem(MM), on(2, .5, 1.5), 'carving'); put('covered_frame', O.covered_frame(MM), on(2, -.45, .75), 'frame')
    put('mask_d', O.mask(MM, 34, size=(.26, .4), colour='mask_brown', plain=True), on(3, 0, 1.75), 'mask')
    for i, (x, y) in enumerate(((.35, .3), (-.1, -.35))): put(f'basket_shade_{i}', O.basket_stack(MM, 1), T((cx + x, cy + .1 + y, Z + .75)) @ Matrix.Diagonal((.7, .7, .7, 1)), 'basket')
    dim('green_room', 0)
    spot(c, (cx, cy + .6, 5.3), (cx, cy, 0), 850, 60, .7, (1, .9, .75))
    for k in range(4):
        w = walls[k].translation; spot(c, (cx + (w.x - cx) * .35, cy + (w.y - cy) * .35, 4.8), (w.x, w.y, 1.6), 260, 50, .8)
    return n


def import_glb_file(path, name, length, tris=None, zscale=1.0):
    """A downloaded model as one object: its longest side along y and `length` metres long, standing on z = 0."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = list(set(bpy.data.objects) - before); names = [o.name for o in new]; ms = [o for o in new if o.type == 'MESH' and len(o.data.polygons) > 2]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o is not None and o != ob: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); vs = [v.co for v in ob.data.vertices]
    lo = Vector(map(min, zip(*vs))); hi = Vector(map(max, zip(*vs))); turn = RZ(math.pi / 2) if hi.x - lo.x > hi.y - lo.y else Matrix(); s = length / max(hi.x - lo.x, hi.y - lo.y); c = (lo + hi) / 2
    ob.data.transform(turn @ Matrix.Diagonal((s, s, s * zscale, 1)) @ T((-c.x, -c.y, -lo.z))); ob.name = name; ob.data.name = name
    n0 = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris and n0 > tris * 1.15: m = ob.modifiers.new('thin', 'DECIMATE'); m.ratio = tris / n0; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='thin')      # thinned: these stand by the hundred
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    return ob


# ------------------------------------------------------------------ State Dining Room: Guest Rooms
BED_FILES = 'EFTA00001611,EFTA00001612,EFTA00001613,EFTA00001615,EFTA00001616,EFTA00001618,EFTA00001619,EFTA00001620,EFTA00001621,EFTA00001632,EFTA00001633,EFTA00001635,EFTA00001637,EFTA00001638,EFTA00001646,EFTA00001647,EFTA00001648,EFTA00001650,EFTA00001651,EFTA00001654,EFTA00001655,EFTA00001657,EFTA00001658,EFTA00001666,EFTA00001667,EFTA00001668,EFTA00001669,EFTA00001671,EFTA00001672,EFTA00001674,EFTA00001675,EFTA00001676,EFTA00001677,EFTA00001680,EFTA00002034,EFTA00002035,EFTA00002038,EFTA00002039,EFTA00002040,EFTA00002041,EFTA00002044'.split(',')


def state_dining_beds():
    """Forty-one photographs of the island's guest rooms show the same white four-poster bed made up in white.
    Forty-one beds, wall to wall: there is nowhere to stand but the doorways."""
    c = bpy.data.collections.new('work_state_dining_beds'); bpy.data.collections['state_dining'].children.link(c)
    c['title'] = 'Guest Rooms'; c['photographs'] = len(BED_FILES); c['object'] = 'White four-poster bed'; c['medium'] = 'White four-poster beds, made up in white, wall to wall'
    src = O.make('four_poster', O.four_poster(MM), c); src.hide_render = True; src.hide_viewport = True; n = 0; x0, y0 = -24.7 + .73, -12.1 + 1.13; own = random.Random(3)   # its own dice, so the other works keep the places their baked shadows were made for
    for row in range(5):
        for col in range(9):
            if col >= 7 and row in (0, 4): continue      # the two doorways stay clear
            ob = O.place(src, T((x0 + col * 1.3, y0 + row * 2.15, 0)) @ RZ(own.uniform(-.006, .006)), c, dict(efta=BED_FILES[n], ds=1, kind='bed')); ob.hide_render = False; ob.hide_viewport = False; n += 1
    dim('state_dining', 0)
    for x in (-22.2, -18.8, -15.4):
        for y in (-9.4, -4.0): spot(c, (x, y, 5.3), (x, y, 0), 330, 95, .9, (.9, .95, 1.0))
    return n


# ------------------------------------------------------------------ Family Dining Room: The Library
TIGER = Path('/mnt/user-data/uploads/MEGA/EpsteinFiles/_models/objaverse/glb/10cf99350bfe4435a75868381a61abad.glb')


def family_dining_library():
    """The library of the search photograph EFTA00000691: shelves to the ceiling, a white sofa between two lamps, a desk,
    and a taxidermied tiger on a dark carpet. The tapestries with their figures hang under sheets."""
    c = work('family_dining', 'The Library', 'taxidermy', 'Bookshelves, a white sofa, two lamps, a desk, a dark carpet, hangings under sheets, and a taxidermied tiger')
    c['files'] = 'EFTA00000691'; cx, cy = -20.45, 7.5; n = 0; Z = .03

    def put(name, parts, M, kind, ob=None):
        nonlocal n
        ob = ob or O.make(name, parts, c)
        if ob.name not in c.objects: c.objects.link(ob)
        ob.matrix_world = M; ob['efta'] = 'EFTA00000691'; ob['ds'] = 1; ob['kind'] = kind; n += 1; return ob

    import soft_d as SD
    put('library_carpet', [(K.Geo().box(-3.1, 3.1, -3.3, 3.3, 0, Z), SD.rug_mat('d_persian_carpet', 6.6, 'library'))], T((cx, cy, 0)), 'floor')      # a dark navy Persian, red and ivory (EFTA00000149, 689, 1035)
    for i, x in enumerate((-2.15, 0, 2.15)): put(f'bookcase_{i}', O.bookcase(MM, 2.1, 3.3, seed=i), T((cx + x, cy + 3.1, Z)), 'bookcase')
    for i, y in enumerate((-1.2, 1.2)): put(f'bookcase_w{i}', O.bookcase(MM, 2.3, 3.3, seed=5 + i), T((cx - 2.92, cy + y, Z)) @ RZ(math.pi / 2), 'bookcase')
    put('white_sofa', O.white_sofa(MM), T((cx + .2, cy + .3, Z)), 'sofa')
    for i, sx in enumerate((-1, 1)): put(f'table_lamp_{i}', O.table_lamp(MM), T((cx + .2 + sx * 1.55, cy + .35, Z)), 'lamp')
    put('wood_desk', O.wood_desk(MM), T((cx + .3, cy + 1.75, Z)) @ RZ(math.pi), 'desk')
    for i, y in enumerate((-1.5, 1.2)): put(f'covered_hanging_{i}', O.dust_sheet(MM, 1.9, 2.5), T((-16.23, cy + y, .9)) @ RZ(math.pi / 2), 'hanging, covered')
    if TIGER.exists(): put('tiger', None, T((cx - .3, cy - 1.75, Z)) @ RZ(math.radians(100)), 'taxidermied tiger', import_glb_file(TIGER, 'tiger', 2.75))
    else: print('MISSING tiger model')
    dim('family_dining', 6)
    for sx in (-1, 1):
        L = bpy.data.lights.new('table_lamp', 'POINT'); L.energy = 55; L.color = (1, .78, .5); L.shadow_soft_size = .1; o = bpy.data.objects.new('table_lamp', L); c.objects.link(o); o.location = (cx + .2 + sx * 1.55, cy + .35, Z + 1.18)
    spot(c, (cx - .3, cy - 1.2, 5.2), (cx - .3, cy - 1.75, .5), 420, 42, .6); spot(c, (cx, cy + 1.2, 5.2), (cx, cy + 3.1, 1.6), 300, 70, .8)
    return n


# ------------------------------------------------------------------ Blue Room: Hours
def blue_room_hours():
    """Twelve stacks of folded towels round the island's sundial, one for each hour, and the massage tables at the
    quarters, heads to the wall. One low lamp throws the gnomon's shadow across them. The towels in the photographs are
    white far more often than blue: one stack in twelve is blue."""
    c = work('blue_room', 'Hours', 'towel', 'Towels, massage tables and a sundial'); nt = OBJ['massage_table']['photos']; ntw = OBJ['towel']['photos']; ft, fw = files('massage_table'), files('towel')
    c['medium'] = f"{ntw} folded towels in twelve stacks, one stack for each hour, round a sundial; {nt} massage tables at the quarters. One towel for each photograph that shows towels, one table for each that shows a massage table."
    table = source(c, 'massage_table', O.massage_table(MM)); cx, cy = 0.0, -9.7; n = 0
    for i in range(nt):
        t = math.radians(45 + i * 360 / max(nt, 1)); p = Vector((cx + 3.2 * math.cos(t), cy + 4.7 * math.sin(t), 0)); yaw = math.atan2(4.7 * math.sin(t), 3.2 * math.cos(t)) - math.pi / 2
        field(c, table, T(p) @ RZ(yaw), 'massage_table', 'massage table', ft); n += 1
    per = [ntw // 12 + (1 if i < ntw % 12 else 0) for i in range(12)]; stacks = {}
    for i, k in enumerate(per):
        if not k: continue
        mat = 'towel_blue' if i == 7 else 'towel'
        if (k, mat) not in stacks: stacks[k, mat] = source(c, f'towels_{k}_{mat}', O.towel_stack(MM, k, mat))
        t = math.radians(90 - i * 30); field(c, stacks[k, mat], T((cx + 1.75 * math.cos(t), cy + 2.35 * math.sin(t), 0)) @ RZ(t + math.pi / 2), 'towel', f'{k} towels', fw); n += 1
        for _ in range(k - 1): next(fw)
    if OBJ['sundial']['photos']:
        g = O.make('sundial', O.gnomon(MM, .95, 1.3), c); g.matrix_world = T((cx, cy, 0)) @ RZ(math.radians(20)); k, ds = next(files('sundial')); g['efta'] = k; g['ds'] = ds; g['kind'] = 'sundial'; g['key'] = 'sundial'; n += 1
    dim('blue_room', 4)
    spot(c, (cx + 1.2, cy + 4.6, 2.6), (cx - .3, cy - 1.5, 0), 900, 100, .9, (1, .82, .6), .03); spot(c, (cx, cy, 5.3), (cx, cy, 0), 260, 120, 1.0, (.8, .88, 1.0))
    return n


# ------------------------------------------------------------------ Grand Staircase: Departures
def grand_stair_luggage():
    """One piece of luggage for every photograph that shows luggage, in the kinds the photographs name: suitcases,
    backpacks and duffels going down the stair a tread at a time, and the garment bags folded in piles at its head."""
    c = work('grand_stair', 'Departures', 'luggage', 'Luggage'); n = OBJ['luggage']['photos']; f = files('luggage'); own = random.Random(9)
    ng = round(n * 8 / 22); rest = n - ng; ns = round(rest * 7 / 14); nb = round(rest * 4 / 14); nd = rest - ns - nb
    c['medium'] = f'{n} pieces of luggage, one for each photograph that shows luggage: {ns} suitcases, {nb} backpacks and {nd} duffel bags on the stair down, and {ng} garment bags folded at its head.'
    suit = [source(c, f'suitcase_{i}', O.suitcase(MM, m)) for i, m in enumerate(('case_alu', 'case_black', 'case_navy'))]; back = [source(c, f'backpack_{m}', F.backpack(MM, m)) for m in ('nylon_navy', 'nylon_black')]
    duf = [source(c, f'duffel_{m}', F.duffel(MM, m)) for m in ('nylon_black', 'nylon_grey')]; gb = source(c, 'garment_bag', F.garment_bag(MM)); placed = 0
    order = ['s'] * ns + ['b'] * nb + ['d'] * nd; own.shuffle(order); run, rise = (10.6 - 4.0) / 27, 4.9 / 27
    for i, q in enumerate(order):
        t = i % 27; yc, zt = 10.6 - (t + .5) * run, -(t + 1) * rise; x = (12.72, 12.15)[(i + i // 27) % 2] + own.uniform(-.03, .03)
        if q == 's': field(c, own.choice(suit), T((x, yc + .135, zt + .375)) @ O.RX(math.pi / 2) @ RZ(own.choice((0, math.pi))), 'luggage', 'suitcase', f)
        elif q == 'b': field(c, own.choice(back), T((x, yc, zt)) @ RZ(own.choice((0, math.pi)) + own.uniform(-.2, .2)), 'luggage', 'backpack', f)
        else: field(c, own.choice(duf), T((x, yc, zt)) @ RZ(math.pi / 2 + own.uniform(-.08, .08)), 'luggage', 'duffel bag', f)
        placed += 1
    for i in range(ng):
        pile, k = divmod(i, 6); field(c, gb, T((9.2 + pile * .75, 3.6 + own.uniform(-.02, .02), k * .105)) @ RZ(own.uniform(-.1, .1)), 'luggage', 'garment bag', f); placed += 1
    dim('grand_stair', 5); spot(c, (8.2, 7.4, 5.3), (9.4, 4.6, .4), 700, 80, .8); spot(c, (11.7, 9.6, 5.2), (11.7, 6.0, -2.5), 900, 60, .7); spot(c, (11.7, 4.6, ZG + 3.6), (11.7, 3.4, ZG), 300, 90, .9, (1, .85, .65))
    return placed


ZG = -4.9


def glight(c, loc, energy, color=(1, .86, .68), soft=.2):
    L = bpy.data.lights.new('lamp', 'POINT'); L.energy = energy; L.color = color; L.shadow_soft_size = soft; o = bpy.data.objects.new('lamp', L); c.objects.link(o); o.location = loc; return o


VARS, VPICK = {}, {}            # a kind's versions (objects.variable), and the seeded draw that picks one for each placed thing


def field(c, src, M, key, kind, f, url=None):
    if src.name in VARS:
        vs = VARS[src.name]; r = VPICK.setdefault(src.name, random.Random(zlib.crc32(src.name.encode()))); src = vs[r.randrange(len(vs))]
    k, ds = next(f); meta = dict(efta=k, ds=ds, kind=kind, key=key)      # key: which count this object belongs to, so its link can be re-drawn from the gallery later
    if url: meta['url'] = url
    ob = O.place(src, M, c, meta); ob.hide_render = False; ob.hide_viewport = False; return ob


def source(c, name, parts):
    o = O.make(name, parts, c); o.hide_render = True; o.hide_viewport = True
    if getattr(parts, 'redo', None) and parts.nvar > 1:
        vs = [o]
        for i in range(1, parts.nvar):
            v = O.make(f'{name}_v{i}', parts.redo(zlib.crc32(f'{parts.key}/{i}'.encode()), i), c); v.hide_render = True; v.hide_viewport = True; vs.append(v)
        VARS[o.name] = vs
    return o


# ------------------------------------------------------------------ Ground Floor corridor: Egress
def center_hall_egress():
    """One EXIT sign for every photograph that shows one, hung in a line the length of the corridor, and the corridor lit
    by nothing else; one fire extinguisher for every photograph of one, in a single rank along the wall; and over the
    rank, the black signs that name a floor, which the photographs show above the extinguishers in the stairwells."""
    c = work('center_hall', 'Egress', 'exit_sign', 'EXIT signs, fire extinguishers and floor signs'); ns, ne, nf = OBJ['exit_sign']['photos'], OBJ['extinguisher']['photos'], OBJ['floor_sign']['photos']; own = random.Random(21)
    c['medium'] = f'{ns} EXIT signs, one for each photograph that shows one; {ne} fire extinguishers; and {nf} signs that name a floor, each saying what its photograph says.'
    sign = source(c, 'exit_sign', O.exit_sign(MM)); ext = source(c, 'fire_extinguisher', O.fire_extinguisher(MM)); f, fe = files('exit_sign'), files('extinguisher'); n = 0
    for i in range(ns): field(c, sign, T((-24.1 + i * 48.2 / max(1, ns - 1), -.4 + own.uniform(-.1, .1), ZG + 3.1 + own.uniform(0, .3))) @ RZ(math.pi / 2), 'exit_sign', 'EXIT sign', f); n += 1
    gaps = (-18.75, -1.8, 7.2, 11.7, 18.75); free = 48.4 - 2.2 * len(gaps)                                     # the rank breaks at each doorway in the north wall
    def pos(u):
        x = -24.2 + u
        for g in gaps:
            if x > g - 1.1: x += 2.2
        return x
    for i in range(ne): field(c, ext, T((pos(i * free / (ne - 1)), 2.16, ZG)) @ RZ(math.pi + own.uniform(-.2, .2)), 'extinguisher', 'fire extinguisher', fe); n += 1
    said = OBJ['floor_sign'].get('text', {}); plates = {}
    for i, (k, ds) in enumerate(OBJ['floor_sign']['files']):
        t = said.get(k)
        if not t: continue
        if t not in plates: plates[t] = source(c, 'floor_sign_' + t.replace(' ', '_'), F.floor_sign(MM, t))
        ob = O.place(plates[t], T((pos((i + .5) * free / nf), 2.349, ZG + .82)), c, dict(efta='', ds='', kind=f'sign reading {t}', key='floor_sign')); ob.hide_render = False; ob.hide_viewport = False; n += 1
    for i in range(13): glight(c, (-24 + i * 4, -.4, ZG + 2.7), 16, (1, .1, .06), .5)
    return n


def center_hall_frames():
    """One framed photograph for every photograph that shows them, hung along both walls of the corridor. Every picture is blacked out."""
    c = work('center_hall', 'Likenesses', 'framed_photos', 'Framed pictures and photographs'); nf = OBJ['framed_photos']['photos']; own = random.Random(26); f = files('framed_photos')
    c['medium'] = f'{nf} framed pictures and photographs, one for each photograph that shows them on a wall or a shelf. The pictures are blacked out.'
    sizes = [(.2, .25), (.25, .2), (.28, .36), (.36, .28), (.3, .4), (.4, .3)]; src = {}
    for si, (w, h) in enumerate(sizes):
        for m in ('phone_dark', 'brass', 'wood', 'chrome'): src[si, m] = source(c, f'frame_{si}_{m}', O.picture_frame(MM, w, h, m))
    blocked = {1: [(11.7, 1.0), (-18.75, .95), (-1.8, .95), (7.2, .95), (18.75, .95)], -1: [(-9.0, .95), (0, 1.1), (9.0, .95), (18.75, .95), (-18.75, .95)]}; slots = []                     # doorways: the stair on the north wall, three rooms on the south
    for side in (1, -1):
        for i in range(87):
            x = -23.65 + i * .55
            if any(abs(x - bx) < bw for bx, bw in blocked[side]): continue
            slots += [(side, x, 0), (side, x, 1)]
    own.shuffle(slots); n = 0
    for side, x, row in slots[:nf]:
        key = (own.randrange(len(sizes)), own.choice(('phone_dark', 'phone_dark', 'brass', 'wood', 'chrome'))); z = ZG + (1.42 if row == 0 else 2.02) + own.uniform(-.07, .07)
        M = T((x + own.uniform(-.05, .05), 2.35 - .012 if side == 1 else -3.15 + .012, z)) @ (Matrix.Identity(4) if side == 1 else RZ(math.pi)) @ Matrix.Rotation(own.uniform(-.02, .02), 4, 'Y')
        field(c, src[key], M, 'framed_photos', 'framed picture', f); n += 1
    return n


# ------------------------------------------------------------------ Map Room: Watching
def map_room_watching():
    """A wall of television sets, one for each photograph that shows one, all on and showing nothing; four racks of
    servers; the cameras; and one chair they are all pointed at."""
    c = work('map_room', 'Watching', 'tv', 'Television sets, servers, cameras, one chair'); nt, nsv, ncam = OBJ['tv']['photos'], OBJ['server']['photos'], OBJ['security_cam']['photos']; own = random.Random(22)
    nrk = math.ceil(nsv / 36); c['medium'] = f"{nt} television sets (large ones below, on feet and on the wall; smaller above), {nsv} servers in {'a rack' if nrk == 1 else f'{nrk} racks'}, {ncam} dome cameras in the ceiling, and one chair"; n = 0
    crts = [source(c, 'flat_tv', F.flat_screen(MM, .6, False, 'crt_glow'))]; f = files('tv'); cols = 13      # the sets in the photographs are flat black panels
    big = [source(c, 'flat_tv_55', F.flat_screen(MM, 1.23, False, 'crt_glow', pedestal=True)), source(c, 'flat_tv_49', F.flat_screen(MM, 1.1, False, 'crt_glow', pedestal=True))]
    bigw = [source(c, 'flat_tv_55w', F.flat_screen(MM, 1.23, False, 'crt_glow'))]       # the large sets of the photographs (55 to 65 inches) on the two lowest rows: on pedestal feet on the floor, and over them on the wall
    nb_ = min(12, nt); i = 0
    for i in range(nb_):
        row, col = divmod(i, 6); y = -12.1 + .68 + col * 1.31
        field(c, own.choice(big) if row == 0 else bigw[0], T((-12.4 + .04 + (.12 if row == 0 else 0), y, ZG + (0 if row == 0 else .98))) @ RZ(math.pi / 2), 'tv', 'television', f, url='https://www.justice.gov/epstein'); n += 1
    for j in range(nt - nb_):
        row, col = divmod(j, cols); field(c, own.choice(crts), T((-12.4 + .04, -12.1 + .42 + col * .64, ZG + 1.72 + row * .38)) @ RZ(math.pi / 2), 'tv', 'television', f, url='https://www.justice.gov/epstein'); n += 1
    unit = source(c, 'server_unit', O.server_unit(MM)); rk = source(c, 'rack', O.rack(MM)); f = files('server')
    for i in range(nsv):
        r_, u = divmod(i, 36); field(c, unit, T((-5.5 - .5, -11.3 + r_ * .7, ZG + .06 + u * .0455)) @ RZ(-math.pi / 2), 'server', 'server', f); n += 1
    for r_ in range(nrk): field(c, rk, T((-5.5 - .5, -11.3 + r_ * .7, ZG)) @ RZ(-math.pi / 2), 'server', 'server rack', f)
    chair = Vector((-8.2, -7.85, ZG + .9)); cam = source(c, 'dome_camera', F.dome_camera(MM)); f = files('security_cam')      # where the photographs give the cameras a shape, it is a dome
    for i in range(ncam):
        a = i * math.tau / max(1, ncam); field(c, cam, T((chair.x + 1.5 * math.cos(a), chair.y + 1.5 * math.sin(a), ZG + 3.74)), 'security_cam', 'dome camera', f); n += 1
    try:
        ch = import_model('dining_chair_02'); c.objects.link(ch); ch.matrix_world = T((chair.x, chair.y, ZG)) @ RZ(math.pi / 2); ch['efta'] = ''; ch['ds'] = ''; ch['kind'] = 'chair'; n += 1
    except Exception as e: print('MODEL FAILED chair', e)
    glight(c, (-10.6, -7.85, ZG + 1.9), 130, (.55, .7, 1.0), .6); spot(c, (-8.2, -7.85, ZG + 3.7), (-8.2, -7.85, ZG), 140, 34, .5)
    return n


# ------------------------------------------------------------------ Diplomatic Reception Room: Exhibits
def dip_room_exhibits():
    """What was bagged and tagged, laid out as exhibits: passports, hard drives, discs, binders, shredders, safes."""
    c = work('dip_room', 'Exhibits', 'hard_drive', 'Passports, hard drives, discs, cameras, binders, shredders and safes on white plinths'); own = random.Random(23); n = 0; cy = -9.7
    N = {k: OBJ[k]['photos'] for k in ('passport', 'hard_drive', 'cd_dvd', 'binder', 'shredder', 'safe', 'camera')}
    c['medium'] = f"{N['passport']} passports, {N['hard_drive']} hard drives, {N['cd_dvd']} discs, {N['camera']} small cameras, {N['binder']} binders, {N['shredder']} shredders and {N['safe']} safes, one for each photograph that shows one, laid out as exhibits"
    pl = source(c, 'plinth', O.plinth(MM)); spots = dict(passport=(-1.7, cy + 1.3), hard_drive=(1.7, cy + 1.3), cd_dvd=(0, cy - 1.5), camera=(0, cy + 1.3))
    for key, (px, py) in spots.items():
        ob = O.place(pl, T((px, py, ZG)) @ Matrix.Diagonal((1.25 if key == 'cd_dvd' else 1, 1, 1, 1)), c, dict(efta='', ds='', kind='plinth')); ob.hide_render = False; ob.hide_viewport = False; spot(c, (px, py, ZG + 3.75), (px, py, ZG + .9), 150, 36, .5)
    pp = [source(c, 'passport_navy', O.passport(MM))]; f = files('passport')      # the one whose colour is given is blue
    for i in range(N['passport']): r_, k = divmod(i, 5); field(c, own.choice(pp), T((spots['passport'][0] - .36 + k * .18, spots['passport'][1] - .3 + r_ * .15, ZG + .9)) @ RZ(own.uniform(-.08, .08)), 'passport', 'passport', f); n += 1
    cams = [source(c, 'camera_red', F.compact_camera(MM)), source(c, 'camera_black', F.compact_camera(MM, 'phone_dark'))]; f = files('camera')
    for i in range(N['camera']): field(c, cams[0 if i % 3 < 2 else 1], T((spots['camera'][0] - .22 + (i % 5) * .22, spots['camera'][1] - .1 + (i // 5) * .2, ZG + .9)) @ RZ(own.uniform(-.5, .5)), 'camera', 'camera', f); n += 1
    hd = source(c, 'hard_drive', O.hard_drive(MM)); f = files('hard_drive')
    for i in range(N['hard_drive']): r_, k = divmod(i, 5); field(c, hd, T((spots['hard_drive'][0] - .36 + k * .18, spots['hard_drive'][1] - .31 + r_ * .155, ZG + .9)) @ RZ(own.uniform(-.05, .05)), 'hard_drive', 'hard drive', f); n += 1
    dc = source(c, 'disc_case', O.disc_case(MM)); f = files('cd_dvd')
    for i in range(N['cd_dvd']): r_, k = divmod(i, 8); field(c, dc, T((spots['cd_dvd'][0] - .54 + k * .154, spots['cd_dvd'][1] - .3 + r_ * .14, ZG + .9)) @ RZ(own.uniform(-.05, .05)), 'cd_dvd', 'disc', f); n += 1
    bs = [source(c, f'binder_{m}', O.binder(MM, m)) for m in ('card', 'phone_dark', 'passport_navy')]; f = files('binder'); sh = O.make('binder_shelf', O.shelves(MM, 2.7, .9, .33, 2), c); sh.matrix_world = T((0, cy - 4.55, ZG)) @ RZ(math.pi); sh['efta'] = ''; sh['ds'] = ''; sh['kind'] = 'shelf'
    for i in range(N['binder']): tier, k = divmod(i, 34); field(c, own.choice(bs), T((-1.28 + k * .0775, cy - 4.55 - .16, ZG + .08 + tier * .4)) @ RZ(math.pi), 'binder', 'binder', f); n += 1
    sd = source(c, 'shredder', O.shredder(MM)); f = files('shredder')
    for i in range(N['shredder']): field(c, sd, T((3.55 - .012 * (i - 8) ** 2, cy - 3.3 + i * .42, ZG)) @ RZ(math.pi / 2), 'shredder', 'paper shredder', f); n += 1
    sf = source(c, 'safe', O.safe(MM)); f = files('safe')
    for i in range(N['safe']): field(c, sf, T((-3.5 + .016 * (i - 6) ** 2, cy - 3.3 + i * .56, ZG)) @ RZ(-math.pi / 2), 'safe', 'safe', f); n += 1
    spot(c, (2.0, cy, ZG + 3.75), (3.5, cy, ZG + .3), 220, 100, .9); spot(c, (-2.0, cy, ZG + 3.75), (-3.5, cy, ZG + .3), 220, 100, .9); spot(c, (0, cy - 3.2, ZG + 3.75), (0, cy - 4.6, ZG + .5), 160, 70, .8)
    return n


# ------------------------------------------------------------------ China Room: Spines In
def china_room_spines():
    """One book for every photograph that shows books, shelved the wrong way round: page edges out, nothing to read."""
    c = work('china_room', 'Spines In', 'books', 'Books, shelved with their spines to the wall'); nb = OBJ['books']['photos']; own = random.Random(24); f = files('books'); c['medium'] = f'{nb} books, shelved with their spines to the wall'
    book = source(c, 'book', O.unit_book(MM)); n = 0; cases = [(7.9, -12.1 + .02), (10.0, -12.1 + .02)]; per = math.ceil(nb / (len(cases) * 6))
    for ci, (x0, y0) in enumerate(cases):
        sh = O.make(f'bookshelf_{ci}', O.shelves(MM, 1.9, 2.62, .3, 6), c); sh.matrix_world = T((x0, y0 + .3, ZG)) @ RZ(math.pi); sh['efta'] = ''; sh['ds'] = ''; sh['kind'] = 'shelf'
        for s_ in range(6):
            x = x0 - .93; z = ZG + .08 + s_ * (2.62 - .1) / 6
            for k in range(per):
                if n >= nb: break
                w = own.uniform(.03, .062); h = own.uniform(.24, .34); d = own.uniform(.17, .22)
                if x + w > x0 + .93: break
                field(c, book, T((x, y0 + .285 - d, z)) @ Matrix.Diagonal((w, d, h, 1)), 'books', 'book', f); x += w + .003; n += 1
    try:
        ch = import_model('ArmChair_01'); c.objects.link(ch); ch.matrix_world = T((8.95, -8.6, ZG)) @ RZ(math.pi); ch['efta'] = ''; ch['ds'] = ''; ch['kind'] = 'armchair'
    except Exception as e: print('MODEL FAILED armchair', e)
    spot(c, (8.95, -9.2, ZG + 3.75), (8.95, -12.0, ZG + 1.3), 260, 85, .8); print('BOOKS', n, 'of', nb)
    return n


# ------------------------------------------------------------------ Vermeil Room: Wardrobe
def vermeil_wardrobe():
    """One garment for every photograph that shows clothes on hangers, on double rails the length of the room. Nobody is in them."""
    c = work('vermeil', 'Wardrobe', 'clothing', 'Clothes'); ng = OBJ['clothing']['photos']; own = random.Random(27); f = files('clothing')
    c['medium'] = f'{ng:,} garments on hangers, one for each photograph that shows clothes. Nobody is in them.'
    mats_ = (['cloth_white'] * 5 + ['cloth_black'] * 4 + ['cloth_navy'] * 3 + ['cloth_grey'] * 2 + ['cloth_beige'] * 2 + ['cloth_blue'] * 2 + ['cloth_pink', 'cloth_red']
             + ['leopard', 'paisley', 'paisley_purple', 'satin_red', 'cloth_orange', 'cloth_mustard', 'cloth_olive', 'robe_navy'])      # the patterned and bright pieces of the closet photographs (EFTA00000232, 279, 793)
    kinds_ = dict(top=['shirt'] * 5 + ['jacket'] * 3 + ['trousers'] * 2, low=['shirt'] * 3 + ['dress'] * 3 + ['robe'] * 2 + ['trousers'] * 2 + ['jacket', 'coat', 'coat']); src = {}
    def get(kind, mat):
        if (kind, mat) not in src: src[kind, mat] = source(c, f'garment_{kind}_{mat}', O.garment(MM, kind, mat))
        return src[kind, mat]
    nr = max(1, min(8, round(ng / 40))); xs = [18.75 + (i - (nr - 1) / 2) * 1.3 for i in range(nr)]; y0, y1 = -11.75, -5.0      # an aisle, not a rail, faces the door
    rail = source(c, 'garment_rail', O.garment_rail(MM, y1 - y0)); per = math.ceil(ng / (len(xs) * 2)); n = 0
    for x in xs:
        ob = O.place(rail, T((x, (y0 + y1) / 2, ZG)), c, dict(efta='', ds='', kind='rail')); ob.hide_render = False; ob.hide_viewport = False
        for tier, h in (('low', 1.12), ('top', 2.1)):
            for k in range(per):
                if n >= ng: break
                y = y0 + .12 + (k + .5) * (y1 - y0 - .24) / per
                field(c, get(own.choice(kinds_[tier]), own.choice(mats_)), T((x, y + own.uniform(-.012, .012), ZG + h)) @ RZ(math.pi / 2 + own.uniform(-.12, .12)), 'clothing', 'garment', f); n += 1
    for x in (14.85, 18.75, 22.65): spot(c, (x, -8.4, ZG + 3.75), (x, -8.4, ZG), 320, 120, .9)
    spot(c, (18.75, -4.4, ZG + 3.75), (18.75, -4.4, ZG), 120, 110, .9)
    return n


# ------------------------------------------------------------------ Doctor's Office: two rooms as photographed
MASSAGE_FILES = [f'EFTA{n:08d}' for n in (163, 164, 165, 166, 167, 483, 484, 485)]
TREATMENT_FILES = [f'EFTA{n:08d}' for n in (1783, 1784, 1785, 1786, 1788, 1789)]


def doctor_tableaux():
    """Two rooms the search photographs show, rebuilt from their written descriptions, each on its own floor: the massage
    room (brown damask, red curtains, the table, the telephone, the cabinet of bottles) and the white closet of treatment
    machines. The pictures that hang in the massage room are here under covers."""
    n = 0
    def tableau(title, key, medium, fl):
        c = work('doctor', title, key, medium); c['files'] = ','.join(fl); it = iter(fl * 9)
        def put(name, parts, M, kind):
            nonlocal n
            ob = O.make(name, parts, c); ob.matrix_world = M; ob['efta'] = next(it); ob['ds'] = 1; ob['kind'] = kind; n += 1; return ob
        return c, put
    W = lambda y, z=0: T((-24.69, y, ZG + z)) @ RZ(-math.pi / 2)                                             # on the west wall, facing the room
    c, put = tableau('Appointment', 'massage_table', 'Massage table, lamp, telephone, cabinet of bottles, blue towels and folding chairs, as photographed. The pictures on its walls are covered here.', MASSAGE_FILES)
    cx, cy, Z = -21.9, -8.2, ZG + .06
    put('massage_floor', [(K.Geo().box(-24.68, -19.8, -10.6, -5.8, ZG, ZG + .06), MM['carpet_beige'])], Matrix.Identity(4), 'floor')
    put('massage_table_skirted', O.skirted_massage_table(MM), T((cx, cy, Z)), 'massage_table')
    put('exam_lamp', O.exam_lamp(MM), T((cx + .85, cy + .75, Z)) @ RZ(math.radians(200)), 'lamp')
    put('massage_side_table', O.side_table(MM), T((cx - 1.0, cy - .2, Z)), 'side_table')
    put('massage_phone', O.telephone(MM, off_hook=False), T((cx - 1.02, cy - .14, Z + .61)) @ RZ(math.radians(100)), 'telephone')
    put('bottle_cabinet', O.bottle_cabinet(MM, seed=5), T((-24.34, cy + 1.55, Z)) @ RZ(math.pi / 2), 'cabinet')
    put('towel_rack', O.towel_rack(MM), T((-20.45, cy + 1.95, Z)) @ RZ(math.radians(-25)), 'towel_rack')
    put('folding_chair_a', O.folding_chair(MM), T((-21.3, cy + 2.0, Z)) @ RZ(math.radians(165)), 'chair')
    put('folding_chair_b', O.folding_chair(MM), T((-20.75, cy + 1.25, Z)) @ RZ(math.radians(120)), 'chair')
    put('massage_stool', O.wheeled_stool(MM), T((cx + .95, cy - .7, Z)), 'stool')
    put('face_cradle', O.face_cradle(MM), T((cx + .7, cy - 1.45, Z)) @ RZ(.4), 'cradle')
    put('massage_basket', O.basket_stack(MM, 1), T((-20.35, cy - 1.9, Z)), 'basket')
    put('speaker', O.box_unit(MM, .2, .2, .34, 'phone_dark'), T((-24.3, -10.2, Z)), 'speaker')
    put('red_curtain_a', O.dust_sheet(MM, 1.5, 3.0, 'cloth_red'), W(-10.0, .25), 'curtain'); put('red_curtain_b', O.dust_sheet(MM, 1.1, 3.0, 'cloth_red'), W(-5.2, .25), 'curtain')
    for i, (y, w, h, z) in enumerate(((-8.55, 1.0, 1.3, 1.0), (-7.2, .7, .9, 1.35), (-6.2, .9, 1.2, 1.1))): put(f'covered_picture_{i}', O.covered_frame(MM, w, h), W(y, z), 'covered_frame')
    spot(c, (cx + .6, cy, ZG + 3.75), (cx, cy, ZG + .7), 460, 105, .85, (1, .86, .68)); spot(c, (-22.6, cy, ZG + 3.75), (-24.6, cy, ZG + 1.6), 160, 80, .9, (1, .86, .68)); glight(c, (cx + .5, cy + .8, ZG + 1.5), 14, (1, .95, .86), .2)

    c, put = tableau('Closet', 'medical', 'Blue padded table, oxygen cylinder, air purifier, oxygen concentrator, a treatment machine on wheels and the cubbies beside them, as photographed', TREATMENT_FILES)
    Z = ZG + .05
    put('closet_floor', [(K.Geo().box(-18.2, -12.87, -11.9, -7.9, ZG, ZG + .05), MM['laminate'])], Matrix.Identity(4), 'floor')
    put('treatment_table', O.treatment_table(MM), T((-17.5, -10.5, Z)), 'treatment_table')
    put('oxygen_tank', O.oxygen_tank(MM), T((-16.65, -11.35, Z)), 'oxygen_tank')
    put('air_purifier', O.box_unit(MM, .3, .3, 1.02, 'phone_dark'), T((-16.1, -11.45, Z)), 'air_purifier')
    put('oxygen_concentrator', O.box_unit(MM, .36, .5, .6, 'crt_beige', label='towel_blue', wheels=True), T((-15.45, -11.25, Z)) @ RZ(math.pi), 'oxygen_concentrator')
    put('treatment_machine', O.treatment_machine(MM), T((-14.55, -10.6, Z)) @ RZ(math.radians(-25)), 'treatment_machine')
    put('cubby_unit', O.cubby_unit(MM), T((-13.39, -9.3, Z)) @ RZ(-math.pi / 2), 'cubbies')
    spot(c, (-15.6, -9.6, ZG + 3.75), (-15.6, -10.3, ZG + .5), 480, 110, .9, (.94, .97, 1))
    return n


# ------------------------------------------------------------------ the West Wing
def press_room_index():
    """Most of the signs in the photographs are not signs at all but sheets of office paper with a letter on them, taped
    to a door or a wall: the label each room was given when it was searched. One sheet for every photograph that shows
    one, each with the letter its photograph has, in the order of the alphabet, round the walls of the briefing room."""
    c = work('press_room', 'Index', 'room_label', 'Lettered sheets of paper, taped up'); said = OBJ['room_label'].get('text', {}); own = random.Random(31)
    items = sorted(((said[k], k, ds) for k, ds in OBJ['room_label']['files'] if said.get(k)), key=lambda q: (q[0][0].isdigit(), len(q[0]), q[0])); n = len(items); f = files('room_label')
    c['medium'] = f'{n} sheets of paper, each with a letter or a number, taped to the walls: one for each photograph that shows one taped to a door, and each says what its photograph says. Rooms were lettered as they were searched.'
    made = {}; frames = wall_frames(-48.0, -4.2, -25.15, 3.4); runs = [(0, .5 + i * .001) for i in range(int((frames[0][2] - 1.0) * 1000))] + [(2, .5 + i * .001) for i in range(int((frames[2][2] - 1.0) * 1000))]; step = len(runs) / max(1, n)
    for i, (t, k, ds) in enumerate(items):
        if t not in made: made[t] = source(c, f'sheet_{t}', F.lettered_sheet(MM, t))
        wi, u = runs[int(i * step)]; field(c, made[t], on_wall(frames[wi], u, ZG + 1.55 + own.uniform(-.04, .04)) @ Matrix.Rotation(own.uniform(-.03, .03), 4, 'Y'), 'room_label', f"sheet lettered {t}", f)
    for x in (-30.5, -36.5, -42.5): spot(c, (x, -.4, ZG + 3.75), (x, 3.3, ZG + 1.5), 300, 120, .9); spot(c, (x, -.4, ZG + 3.75), (x, -4.1, ZG + 1.5), 300, 120, .9)
    return n


def roosevelt_verso():
    """One painting for every photograph that shows paintings, every one of them turned to the wall: hung backs-out, and stacked leaning in ranks."""
    c = work('roosevelt_room', 'Verso', 'painting', 'Paintings, turned to the wall'); npt = OBJ['painting']['photos']; own = random.Random(32); f = files('painting'); n = 0
    c['medium'] = f'{npt} paintings, one for each photograph that shows them, all turned to the wall.'
    sizes = [(.6, .8), (.9, .7), (1.0, 1.3), (.5, .5), (.75, 1.0)]; src = [source(c, f'canvas_{i}', O.canvas_back(MM, w, h)) for i, (w, h) in enumerate(sizes)]
    walls = [(lambda u, o_: T((-61.99 + o_, 2.2 + u, ZG)) @ RZ(math.pi / 2), 6.9), (lambda u, o_: T((-61.4 + u, 9.49 - o_, ZG)), 7.8), (lambda u, o_: T((-53.01 - o_, 8.9 - u, ZG)) @ RZ(-math.pi / 2), 6.9)]
    for Mw, L in walls:                                     # hung, backs out
        u = .5
        while u < L - .4 and n < npt:
            i = own.randrange(len(sizes)); w, h = sizes[i]
            if n < npt: field(c, src[i], Mw(u + w / 2, .03) @ T((0, 0, 2.75 - h)), 'painting', 'painting', f); n += 1
            u += w + own.uniform(.12, .3)
    ranks = [(Mw, L, .3) for Mw, L in walls] + [(lambda u, o_: T((-60.2 + u, 5.3 - o_, ZG)), 5.4, 0), (lambda u, o_: T((-60.2 + u, 5.3 + .05 + o_, ZG)) @ RZ(math.pi), 5.4, 0)]
    k = 0
    while n < npt:                                         # leaning in stacks, a rank deeper each pass
        for Mw, L, base in ranks:
            u = .45
            while u < L - .45 and n < npt:
                i = own.randrange(len(sizes)); w, h = sizes[i]
                field(c, src[i], Mw(u + w / 2 + own.uniform(-.03, .03), base + .32 + k * .05) @ O.RX(math.radians(-11 - own.uniform(0, 2))), 'painting', 'painting', f); n += 1; u += w + .06
        k += 1
    spot(c, (-57.5, 4.0, ZG + 3.75), (-57.5, 5.3, ZG), 380, 130, .9); spot(c, (-57.5, 7.6, ZG + 3.75), (-57.5, 9.3, ZG + 1.2), 200, 110, .9)
    return n


def cabinet_chairs():
    """One chair for every photograph that shows a chair (the office chairs have their own room upstairs), in the kinds
    the photographs name: upholstered chairs most of all, then wicker, white chairs, stools, a few folding chairs.
    Twenty white chairs are at the table. The rest are stacked along the walls."""
    c = work('cabinet_room', 'Quorum', 'chair', 'Chairs, a table'); nch = OBJ['chair']['photos']; own = random.Random(33); f = files('chair'); n = 0; cx, cy = -55.0, -6.7
    white = source(c, 'white_chair', O.white_chair(MM)); fold = source(c, 'folding_chair_black', O.folding_chair(MM, 'cloth_black')); stool = source(c, 'bar_stool', F.bar_stool(MM))
    soft = [source(c, 'chair_cream', F.club_chair(MM)), source(c, 'chair_orange', F.club_chair(MM, 'cloth_orange', False)), source(c, 'chair_tan', F.club_chair(MM, 'cloth_beige', False)), source(c, 'chair_wicker', F.wicker_armchair(MM, 'cloth_cream'))]
    tb = O.make('cabinet_table', [(K.Geo().merge(O.rounded_box(6.4, 1.9, .05, .9, 8), T((0, 0, .72))), MM['wood']), (K.Geo().box(-2.6, 2.6, -.3, .3, 0, .72), MM['phone_dark'])], c); tb.matrix_world = T((cx, cy, ZG)); tb['efta'] = ''; tb['ds'] = ''; tb['kind'] = 'table'
    def put(src, M, kind):
        nonlocal n
        if n < nch: field(c, src, M, 'chair', kind, f); n += 1
    import works_c as WC
    leo = source(c, 'dining_chair_leopard', WC.dining_chair(MM))       # eight leopard-print dining chairs round the middle of the table (EFTA00000068, 786)
    for i in range(9):
        for sy in (-1, 1): put(leo if 2 <= i <= 5 else white, T((cx - 2.6 + i * .65, cy + sy * 1.2, ZG)) @ RZ(0 if sy > 0 else math.pi), 'leopard-print dining chair' if 2 <= i <= 5 else 'chair')
    for sx in (-1, 1): put(white, T((cx + sx * 3.45, cy, ZG)) @ RZ(-sx * math.pi / 2), 'chair')
    ns = round(nch * .095)
    for i in range(ns): r_, k = divmod(i, 18); put(stool, T(((-60.1 + k * .46) if k < 9 else (-53.9 + (k - 9) * .46), -2.3 - r_ * .5, ZG)) @ RZ(math.pi + own.uniform(-.5, .5)), 'bar stool')
    # upholstered and wicker chairs, three high as movers stack them, two deep along three walls
    slots = [(T((-60.05, -8.1 + i * .86, ZG)) @ RZ(-math.pi / 2)) for i in range(6)] + [(T((-49.95, -8.1 + i * .86, ZG)) @ RZ(math.pi / 2)) for i in range(6)] + [(T((-59.95 + i * .83, -10.55 + r_ * .84, ZG)) @ RZ(math.pi)) for r_ in range(2) for i in range(13)]
    nest = [T((-58.2 + i * .5, y, ZG)) for y in (-4.3, -3.65) for i in range(13) if abs(-58.2 + i * .5 + 55.0) > .8]
    nsoft = min(len(slots) * 3, round(nch * .55))
    for i in range(nsoft):
        k, lvl = divmod(i, 3); src = soft[(k * 7) % len(soft)] if k % 4 != 3 else soft[3]; S0 = slots[k] @ RZ(own.uniform(-.03, .03)) if lvl == 0 else S0
        put(src, (S0, S0 @ T((0, 0, 1.27)) @ O.RX(math.pi), S0 @ T((0, 0, 1.28)))[lvl], 'wicker chair' if src == soft[3] else 'upholstered chair')
    nf = round(nch * .05); k = 0
    while n < nch:      # the rest: white chairs nested eight high, and the folding chairs, in two rows north of the table either side of the door
        left = nch - n; src, kind, m = (fold, 'folding chair', min(10, nf)) if nf > 0 and left <= nf else (white, 'chair', min(8, left - nf if left > nf else left)); S0 = nest[k % len(nest)] @ T((0, 0, (k // len(nest)) * .9))
        for j in range(m): put(src, S0 @ T((0, .012 * j, .105 * j)), kind)
        if src == fold: nf -= m
        k += 1
    c['medium'] = f'{nch} chairs, one for each photograph that shows a chair: twenty white chairs at the table, white leather bar stools by the door, and along the walls the upholstered and wicker chairs stacked in threes, white chairs nested, and a few folding chairs.'
    spot(c, (cx, cy, ZG + 3.75), (cx, cy, ZG), 800, 130, .9); spot(c, (cx - 3.6, cy, ZG + 3.75), (cx - 5, cy, ZG + .8), 420, 120, .9); spot(c, (cx + 3.6, cy, ZG + 3.75), (cx + 5, cy, ZG + .8), 420, 120, .9); return n


def oval_office_pages():
    """The release is mostly not photographs: 1.36 million files of email, scans and records. One page for every thousand of
    them, every line struck out, laid edge to edge over the floor, and what would not fit on the desk. One page in fifty
    is black: it stands for a thousand files whose text uses sexual language. Each page is one real file, at the DOJ."""
    c = work('oval_office', 'Released', 'paper', 'Pages'); own = random.Random(34); n = 0; cx, cy = -66.8, -7.35; DOC = MANIFEST.get('documents')
    pg = [source(c, f'page_{i}', O.page(MM, i)) for i in range(6)]
    if DOC:
        names = dict(email=('email', 'emails and messages'), untyped=('scanned document', 'scanned documents the release gives no type'), other=('record', 'statements, court papers, memoranda and logs'))
        items = [(k, ds, f"One of the release's {cat['files']:,} {names[cat['cat']][1]}, as the Department of Justice published it. This page stands for a thousand of them.", False) for cat in DOC['cats'] for k, ds in cat['sample']]
        items += [(k, ds, f"Not shown here. This page stands for a thousand of the {DOC['sexual']:,} files whose text uses sexual language. The file is at the Department of Justice, redacted as the Department redacted it." + (" This one also has words about minors or abuse." if mn else ""), True) for k, ds, _, mn in DOC['withheld']['sample']]
        own.shuffle(items); npg = len(items); black = source(c, 'page_black', [(K.Geo().box(-.108, .108, -.1395, .1395, 0, .004), MM['void'])])
        c['medium'] = f"{npg:,} pages, one for every thousand of the {DOC['files']:,} files of text in the release: emails, scans, statements, court papers. Every line is struck out. {DOC['withheld']['pages']} are black, one for every thousand files whose text uses sexual language; about half of those files also have words about minors or abuse, and the black pages link to them in that proportion."
        c['note'] = f"{DOC['files']:,} files of text were released, {DOC['pages']:,} pages. Click a page for one of them."

        def lay(M):
            k, ds, info, dark = items[n]; ob = O.place(black if dark else own.choice(pg), M, c, dict(efta=k, ds=ds, kind='page', info=info)); ob.hide_render = False; ob.hide_viewport = False
    else:
        npg = OBJ['paper']['photos']; f = files('paper'); c['medium'] = f'{npg:,} pages, one for each photograph that shows papers, every line struck out. They cover the floor; the rest are on the desk.'
        lay = lambda M: field(c, own.choice(pg), M, 'page', 'page', f)
    dk = O.make('oval_desk', O.wood_desk(MM), c); dk.matrix_world = T((cx, cy - 3.1, ZG)); dk['efta'] = ''; dk['ds'] = ''; dk['kind'] = 'desk'
    y = cy + 5.2
    while y > cy - 5.2:
        x = cx - 4.3
        while x < cx + 4.3:
            if ((x - cx) / 4.18) ** 2 + ((y - cy) / 5.18) ** 2 < 1 and not (abs(x - cx) < .95 and abs(y - (cy - 3.1)) < .5) and n < npg:
                lay(T((x, y, ZG)) @ RZ(own.uniform(-.03, .03) + (math.pi if own.random() < .5 else 0))); n += 1
            x += .229
        y -= .292
    k = 0
    while n < npg: lay(T((cx - .5 + (k % 4) * .3, cy - 3.1 + own.uniform(-.02, .02), ZG + .76 + (k // 4) * .0045)) @ RZ(own.uniform(-.15, .15))); n += 1; k += 1
    spot(c, (cx, cy + 1.0, ZG + 3.75), (cx, cy + 1.0, ZG), 520, 140, .95); spot(c, (cx, cy - 2.4, ZG + 3.75), (cx, cy - 3.1, ZG + .8), 160, 50, .6)
    return n


GLB = Path('/mnt/user-data/uploads/MEGA/EpsteinFiles/_models/objaverse/glb')


def glb_source(c, uid, name, length, tris=None, zscale=1.0):
    ob = import_glb_file(GLB / f'{uid}.glb', name, length, tris, zscale); c.objects.link(ob); ob.hide_render = True; ob.hide_viewport = True; return ob


def west_wing_hall():
    """One chandelier for every photograph that shows one, hung at head height the length of the corridor: the way through is between them."""
    c = work('ww_hall', 'Headroom', 'chandelier', 'Chandeliers'); nc = OBJ['chandelier']['photos']; own = random.Random(36); f = files('chandelier'); n = 0
    c['medium'] = f'{nc} chandeliers, one for each photograph that shows one, hung at head height the length of the corridor.'
    import works_c as WC
    ch = source(c, 'chandelier', WC.chandelier(MM))      # gilt with crystal, plain gilt, cobalt Murano glass, an iron hall lantern, an alabaster bowl (was a downloaded gilt model)
    for i in range(nc):
        col, row = divmod(i, 3); x = -49.3 - col * .47 + own.uniform(-.08, .08); y = (-.95, -.2, .55)[row] + own.uniform(-.1, .1)
        field(c, ch, T((x, y, ZG + own.uniform(1.35, 2.25))) @ RZ(own.uniform(0, math.tau)), 'chandelier', 'chandelier', f); n += 1
    for x in (-51.5, -57.5, -63.5, -69.5): glight(c, (x, -.2, ZG + 3.3), 60, (1, .86, .68), .3)
    return n


# ------------------------------------------------------------------ the service rooms north of the corridor
def kitchen_cold():
    """One refrigerator for every photograph that shows one, in ranks, doors shut."""
    c = work('kitchen', 'Cold Storage', 'refrigerator', 'Refrigerators'); nf = OBJ['refrigerator']['photos']; f = files('refrigerator'); n = 0
    c['medium'] = f'{nf} refrigerators, one for each photograph that shows one, in ranks, doors shut.'
    import found_d as FD
    fr = source(c, 'refrigerator', FD.fridge(MM))          # modelled, in ten versions: white top-freezers, stainless French-door, a built-in column, under-counter, a reach-in, dark grey
    rows = [(3.2, 0), (4.95, math.pi), (5.7, 0), (7.45, math.pi), (8.2, 0), (9.95, math.pi), (10.7, 0)]
    xs = [-24.25 + k * .78 for k in range(7)] + [-17.93 + k * .78 for k in range(13)]          # an aisle on the door's axis runs through every rank
    for y, a in rows:
        for x in xs:
            if n < nf: field(c, fr, T((x, y, ZG)) @ RZ(a + FRIDGE_TURN), 'refrigerator', 'refrigerator', f); n += 1
    k = 0
    while n < nf: field(c, fr, T((-8.57 - k * .78, 11.7, ZG)) @ RZ(math.pi + FRIDGE_TURN), 'refrigerator', 'refrigerator', f); n += 1; k += 1      # the last few against the north wall
    for x in (-21.5, -16.3, -11.1): spot(c, (x, 6.6, ZG + 3.75), (x, 6.6, ZG), 1000, 150, .95, (.9, .95, 1)); spot(c, (x, 11.3, ZG + 3.75), (x, 11.3, ZG), 400, 140, .95, (.9, .95, 1)); spot(c, (x, 4.1, ZG + 3.75), (x, 4.1, ZG), 400, 140, .95, (.9, .95, 1))
    return n


FRIDGE_TURN = math.pi; TOILET_TURN = math.pi; WASHER_TURN = math.pi      # the modelled fridges and washers face -y; the downloaded ones faced +y


def bath_facilities():
    """One toilet for every photograph that shows one, in ranks facing the door; washers and dryers stacked round the walls."""
    c = work('bath', 'Facilities', 'toilet', 'Toilets'); nt = OBJ['toilet']['photos']; f = files('toilet'); n = 0
    c['medium'] = f'{nt} toilets, one for each photograph that shows one, in ranks facing the door.'
    import works_c as WC
    to = source(c, 'toilet', WC.toilet(MM))      # clean white china: close-coupled, one-piece with a bidet seat, wall-hung (was a downloaded grimy toilet)
    for i in range(nt): row, k = divmod(i, 16); field(c, to, T((-6.0 + k * .55 + (.6 if k > 7 else 0), 4.4 + row * 1.25, ZG) if row < 6 else (-6.0 + 7.5 * .55 + .3 + (i - 96) * .6, 10.65, ZG)) @ RZ(0.0), 'toilet', 'toilet', f); n += 1      # ranks a body can walk between, and an aisle up the middle
    c2 = work('bath', 'Cycle', 'washer', 'Washers and dryers'); nw = OBJ['washer']['photos']; f = files('washer')
    c2['medium'] = f'{nw} washers and dryers, one for each photograph that shows them, round the walls: white top-loaders, front-loaders with dryers stacked on some, and commercial stacks.'
    import found_d as FD          # modelled: white top-loaders, front-loaders with dryers stacked on some, commercial stacks (EFTA00001285, 2130, 1287, 733)
    wk = {q: source(c2, f'washer_{q}', FD.washer(MM, q)) for q in ('top', 'front', 'dryer', 'commercial')}; own_w = random.Random(27)
    slots = [(T((-7.1 + k * .76, 11.72, ZG)) @ RZ(math.pi + WASHER_TURN)) for k in range(15)] + [(T((-7.17, 4.2 + k * .76, ZG)) @ RZ(-math.pi / 2 + WASHER_TURN)) for k in range(9)] + [(T((3.62, 4.2 + k * .76, ZG)) @ RZ(math.pi / 2 + WASHER_TURN)) for k in range(9)]
    nc = max(1, round(nw * .1)); nd = min(round(nw * .25), len(slots)); nt = round(nw * .35); nf_ = nw - nc - nd - nt
    while nc + nt + nf_ > len(slots): nt -= 1; nd += 1                 # what cannot stand on the floor goes up, as a dryer on a front-loader
    while nd > nf_: nd -= 1; nf_ += 1
    floor = ['commercial'] * nc + ['top'] * nt + ['front'] * nf_; own_w.shuffle(floor); fronts = [i for i, q in enumerate(floor) if q == 'front']
    for i, q in enumerate(floor): field(c2, wk[q], slots[i] @ RZ(0), 'washer', {'top': 'washer', 'front': 'washer', 'commercial': 'washer and dryer'}[q], f); n += 1
    for i in fronts[:nd]: field(c2, wk['dryer'], slots[i] @ T((0, 0, .861)), 'washer', 'dryer', f); n += 1
    for x in (-4.6, -1.8, 1.0): spot(c, (x, 7.2, ZG + 3.75), (x, 7.2, ZG), 420, 150, .95, (.9, .95, 1))
    return n



# ------------------------------------------------------------------ the East Wing: a building site
def east_wing_site():
    """Where the East Wing stood, the files' own building materials, in the kinds the photographs name: pallets, yellow
    spill pallets and stacked lumber; concrete blocks; tarps and plastic sheeting; ladders, half of them stepladders;
    and the island's yellow generator, once for each photograph of it."""
    c = work('east_wing', 'Ballroom', 'pallet', 'Building materials'); N = {k: OBJ[k]['photos'] for k in ('pallet', 'cinder', 'tarp', 'ladder', 'generator')}; own = random.Random(35); n = 0
    c['medium'] = f"{N['pallet']} pallets and stacks of lumber, {N['cinder']} concrete blocks, {N['tarp']} tarps and sheets of plastic, {N['ladder']} ladders and {N['generator']} generators, one for each photograph that shows them, on the site of the East Wing."
    pl = source(c, 'pallet', O.pallet(MM)); sp = source(c, 'spill_pallet', F.spill_pallet(MM)); lm = [source(c, f'lumber_{i}', F.lumber_stack(MM, i)) for i in range(2)]; f = files('pallet'); np_ = N['pallet']; nsp, nlm = round(np_ * .25), round(np_ * .2)
    ld_ = [source(c, f'pallet_{q}', O.pallet(MM, q)) for q in ('cartons', 'sacks', 'crate')]; npl = np_ - nsp - nlm      # a third of the stacks carry a load on top
    for i in range(npl):
        st, k = divmod(i, 6); top = k == 5 or i == npl - 1; src_ = ld_[(st // 3) % 3] if top and st % 3 == 0 else pl
        field(c, src_, T((45.5 + (st % 8) * 1.45, 8.0 + (st // 8) * 1.25, ZG + k * .146)) @ RZ(own.uniform(-.04, .04)), 'pallet', 'pallet' if src_ is pl else 'loaded pallet', f); n += 1
    for i in range(nsp): st, k = divmod(i, 3); field(c, sp, T((45.6 + st * 1.5, 10.6, ZG + k * .31)) @ RZ(own.uniform(-.03, .03)), 'pallet', 'spill pallet', f); n += 1
    for i in range(nlm): field(c, lm[i % 2], T((51.5 + i * 1.1, 10.9, ZG)) @ RZ(own.uniform(-.05, .05)), 'pallet', 'stack of lumber', f); n += 1
    cb = source(c, 'cinder_block', O.cinder_block(MM)); f = files('cinder')
    for i in range(N['cinder']): course, k = divmod(i, 5); field(c, cb, T((44.2 + k * .4 + (.2 if course % 2 else 0), -13.4, ZG + course * .19)), 'cinder', 'concrete block', f); n += 1
    tp = [source(c, f'tarp_heap_{i}', O.tarp_heap(MM, i)) for i in range(2)] + [source(c, f'tarp_heap_{m}', [(g, MM[m] if q_ == 0 else mt_) for q_, (g, mt_) in enumerate(O.tarp_heap(MM, 5 + j))]) for j, m in enumerate(('tarp_red', 'tarp_black', 'tarp_orange'))]
    sh = [source(c, f'sheeting_heap_{i}', O.tarp_heap(MM, 10 + i, 1.3, 1.0, .32, kind='sheeting')) for i in range(4)]; f = files('tarp')
    for i in range(N['tarp']): r_, k = divmod(i, 15); src, kind = (own.choice(sh), 'plastic sheeting') if own.random() < .6 else (own.choice(tp), 'tarp'); field(c, src, T((44.6 + k * 1.5 + own.uniform(-.1, .1), -11.6 + r_ * 1.16 + own.uniform(-.08, .08), ZG)) @ RZ(own.uniform(-.3, .3) + own.choice((0, math.pi / 2))), 'tarp', kind, f); n += 1
    ld = source(c, 'ladder', O.ladder(MM)); sl = [source(c, f'stepladder_{m}', F.stepladder(MM, m, h)) for m, h in (('cord_orange', 1.8), ('cab_blue', 1.5), ('alu', 2.1))]; f = files('ladder'); nl = N['ladder']
    for i in range(nl // 2): field(c, ld, T((67.43, -15.2 + i * .2, ZG)) @ RZ(-math.pi / 2) @ O.RX(math.radians(-13)) @ T((0, -.6, 0)), 'ladder', 'ladder', f); n += 1
    for i in range(nl - nl // 2): r_, k = divmod(i, 16); field(c, sl[i % 3], T((66.6 - r_ * 1.15, -8.2 + k * .82, ZG)) @ RZ(math.pi / 2 + own.uniform(-.1, .1)), 'ladder', 'stepladder', f); n += 1
    gen = source(c, 'generator_set', F.generator_set(MM)); f = files('generator')
    for i in range(N['generator']): field(c, gen, T((40.6, -14.6 + i * 1.75, ZG)) @ RZ(math.pi + own.uniform(-.02, .02)), 'generator', 'generator', f); n += 1
    for x, y in ((43.45, -2.0), (52.45, -2.0), (61.45, -2.0), (52.45, 6.0)): spot(c, (x + .5, y + .5, ZG + 8.4), (x + 4, y - 3, ZG), 1500, 110, .8, (.85, .92, 1))
    return n


# ------------------------------------------------------------------ the Second Floor
Z2 = 6.6
TURN = dict(piano=0.0, treadmill=math.pi, cage=0.0, stretcher=0.0, tub=0.0, shoe=0.0)


def second_floor():
    n = {}
    # the hall: waste bins, each with a liner, down the middle
    c = work('hall2', 'Emptied', 'trash_can', 'Waste bins'); k = OBJ['trash_can']['photos']; f = files('trash_can'); own = random.Random(40); c['medium'] = f'{k} waste bins, one for each photograph that shows one, each with its liner, along both walls of the hall.'
    bins = [source(c, f'bin_{m}_{l}', F.trash_can(MM, m, l)) for m, l in (('phone_dark', 'cloth_white'), ('white_enamel', 'cloth_white'), ('steel', 'cloth_black'), ('phone_dark', 'cloth_black'), ('wicker', 'cloth_white'), ('plastic_blue', 'cloth_white'), ('cab_grey', 'cloth_black'))]   # stainless step cans, woven baskets and a blue bin among them
    doors = {1: (10.1, 18.75, -3.0, -18.75), -1: (0, 9.0, 18.75, -9.0, -18.75)}; at = [(x, sy) for j in range(80) for sy in (1, -1) for x in [-24.0 + j * .61] if all(abs(x - d) > 1.05 for d in doors[sy])]
    for x, sy in at[:k]: field(c, own.choice(bins), T((x + own.uniform(-.04, .04), (2.3 if sy > 0 else -2.15) + own.uniform(-.03, .03), Z2)) @ RZ(own.uniform(0, math.tau)), 'trash_can', 'waste bin', f)
    for x in (-20, -12, -4, 4, 12, 20): glight(c, (x, .1, Z2 + 3.1), 50, (1, .86, .68), .3)
    n['emptied'] = k
    c = work('landing2', 'Lift', 'lamp', 'The lift'); c['medium'] = 'The way back down.'; c['note'] = 'Five floors, one shaft.'; glight(c, (10.1, 7.4, Z2 + 3.0), 70, (1, .86, .68), .3)
    # the Yellow Oval Room: the grand piano, once for each photograph of it, in a ring, lids down
    c = work('yellow_oval', 'Recital', 'piano', 'Pianos'); k = OBJ['piano']['photos']; f = files('piano'); c['medium'] = f'{k} black grand pianos, one for each photograph that shows a piano, in a ring, lids down, keyboards to the wall.'
    pn = source(c, 'grand_piano', F.grand_piano(MM))
    for i in range(k):
        a = math.radians(128) + i * math.radians(284) / max(1, k - 1); p = Vector((3.05 * math.cos(a), -8.75 + 4.55 * math.sin(a)))       # the ring opens toward the door, wide enough to walk in by
        field(c, pn, T((p.x, p.y, Z2)) @ RZ(math.atan2(-8.75 - p.y, -p.x) - math.pi / 2), 'piano', 'grand piano', f)
    spot(c, (0, -8.75, Z2 + 3.45), (0, -8.75, Z2), 1200, 150, .95); n['recital'] = k
    # the Treaty Room: the globes, on plinths: the photographs show small ones on stands, on desks and shelves
    c = work('treaty', 'Spheres of Influence', 'globe', 'Globes'); k = OBJ['globe']['photos']; f = files('globe'); own = random.Random(41); c['medium'] = f'{k} globes on their stands, one for each photograph that shows a globe, each on a plinth.'
    gl = glb_source(c, '0318ad51a7294885b452ff4f408353ba', 'table_globe', .3, 2600); pl = source(c, 'globe_plinth', O.plinth(MM, .45, .45, 1.0))
    import works_c as WC
    gls = [gl, source(c, 'globe_made', WC.globe(MM))]      # the antique table globe, and a celestial globe on brass or a green political desk globe
    for i in range(k):
        row, col = divmod(i, 3); x, y = 7.45 + col * 1.5, -8.6 + row * 2.4 - (k > 3) * 1.2
        ob = O.place(pl, T((x, y, Z2)), c, dict(efta='', ds='', kind='plinth')); ob.hide_render = False; ob.hide_viewport = False
        field(c, gls[i % 3 != 0], T((x, y, Z2 + 1.0)) @ RZ(own.uniform(0, math.tau)), 'globe', 'globe', f); spot(c, (x, y + .3, Z2 + 3.45), (x, y, Z2 + 1.1), 110, 30, .5)
    spot(c, (8.95, -7.4, Z2 + 3.45), (8.95, -7.4, Z2), 160, 150, 1.0); n['spheres'] = k
    # the Lincoln Bedroom: two wooden birdcages, as one photograph shows them
    k = OBJ['cage']['photos']
    if k:
        c = work('lincoln', 'Kept', 'cage', 'Birdcages'); fl = [q[0] for q in OBJ['cage']['files']]; c['files'] = ','.join(fl); c['medium'] = 'Two large round wooden birdcages, one resting on the other, as a photograph shows them.'
        cg = source(c, 'birdcage', F.birdcage(MM, .36, .62))
        for j, M_ in enumerate((T((18.6, -7.5, Z2)), T((18.98, -7.25, Z2 + .46)) @ O.RX(math.radians(-58)) @ RZ(.4))): ob = O.place(cg, M_, c, dict(efta=fl[0], ds=1, kind='birdcage', key='cage')); ob.hide_render = False; ob.hide_viewport = False
        spot(c, (18.75, -6.6, Z2 + 3.45), (18.75, -7.4, Z2 + .3), 500, 40, .6); spot(c, (18.75, -7.4, Z2 + 3.45), (18.75, -7.4, Z2), 140, 150, 1.0)
    n['kept'] = 2 if k else 0
    # the Dressing Room: shoes in rows, and the two torso forms on a shelf
    c = work('master', 'Fitting', 'shoes', 'Shoes'); k = OBJ['shoes']['photos']; f = files('shoes'); own = random.Random(42); c['medium'] = f'{k} pairs of shoes, one for each photograph that shows shoes, in rows on the floor.'
    import works_c as WC
    sp = source(c, 'shoe_pair', WC.shoe_pair(MM))      # fourteen kinds of pair, leather shoes and boots about half (were a downloaded sneaker pair and a single heeled boot)
    for i in range(k):
        row, col = divmod(i, 14); x = -11.0 + col * .31; y = -9.6 + row * .55
        field(c, sp, T((x, y, Z2)) @ RZ(TURN['shoe'] + own.uniform(-.08, .08)), 'shoes', 'pair of shoes', f)
    fl = [q[0] for q in OBJ['mannequin']['files'] if q[0] == 'EFTA00000275']
    if fl:
        c2 = work('master', 'Sizes', 'mannequin', 'Torso forms'); c2['files'] = fl[0]; c2['medium'] = 'Two white torso forms on a shelf, as a photograph shows them. Neither has a head.'
        sh = O.make('form_shelf', O.shelves(MM, 1.4, 1.7, .4, 2), c2); sh.matrix_world = T((-8.95, -11.95, Z2)) @ RZ(math.pi); sh['efta'] = ''; sh['ds'] = ''; sh['kind'] = 'shelf'
        df = source(c2, 'torso_form', F.torso_form(MM))
        for dx in (-.33, .33): ob = O.place(df, T((-8.95 + dx, -11.75, Z2 + .89)) @ RZ(own.uniform(-.25, .25)), c2, dict(efta=fl[0], ds=1, kind='torso form', key='mannequin')); ob.hide_render = False; ob.hide_viewport = False
    spot(c, (-8.95, -8.0, Z2 + 3.45), (-8.95, -8.4, Z2), 500, 150, .95); spot(c, (-8.95, -10.6, Z2 + 3.45), (-8.95, -11.8, Z2 + 1.2), 260, 60, .7); n['fitting'] = k + (2 if fl else 0)
    # the Queens' Bedroom: bathtubs
    c = work('queens', 'Drawn', 'bathtub', 'Bathtubs'); k = OBJ['bathtub']['photos']; f = files('bathtub'); c['medium'] = f'{k} bathtubs, one for each photograph that shows one, empty.'
    import works_c as WC
    tb = source(c, 'bathtub', WC.bathtub(MM))      # oval soaking tubs in a stone surround and alcove tubs behind sliding glass (was a downloaded clawfoot tub)
    for i in range(k): row, col = divmod(i, 5); field(c, tb, T((15.3 + col * 1.75, 5.2 + row * 2.3, Z2)) @ RZ(TURN['tub'] + (math.pi if (row + col) % 2 else 0)), 'bathtub', 'bathtub', f)
    for x in (16.3, 21.9): spot(c, (x, 7.4, Z2 + 3.45), (x, 7.4, Z2), 450, 150, .95)
    n['drawn'] = k
    # the Workout Room: the machines the photographs name, facing the wall
    c = work('gym', 'Reps', 'gym_machine', 'Gym machines'); k = OBJ['gym_machine']['photos']; f = files('gym_machine'); own = random.Random(44)
    c['medium'] = f'{k} gym machines, one for each photograph that shows one: white multi-gyms with brown pads, black exercise bikes, silver and grey weight machines, ellipticals. All of them face the wall.'
    gm = {q: source(c, q, getattr(F, q)(MM)) for q in F.GYM}; order = ['multi_gym'] * 6 + ['exercise_bike'] * 3 + ['weight_machine'] * 2 + ['elliptical']
    for i in range(k): row, col = divmod(i, 9); q = order[(i * 5) % len(order)]; field(c, gm[q], T((-11.2 + col * 2.05, 10.9 - row * 2.5, Z2)) @ RZ(math.pi), 'gym_machine', q.replace('_', ' ').replace('multi gym', 'multi-gym'), f)
    for x in (-8.5, -2.9, 2.8): spot(c, (x, 7.4, Z2 + 3.45), (x, 7.4, Z2), 480, 150, .95, (.92, .96, 1))
    n['reps'] = k
    return n


# ------------------------------------------------------------------ the last plots: curtains, pillows, shrouded sculpture, cash
def last_plots():
    n = {}
    # West Sitting Hall: curtains hung in rows the depth of the room; the way through is through them
    c = work('west_sitting', 'Privacy', 'curtain', 'Curtains'); k = OBJ['curtain']['photos']; f = files('curtain'); own = random.Random(51); c['medium'] = f'{k} curtains, one for each photograph that shows them, hung in rows the depth of the room. The way through is through them.'
    import works_c as WC
    CURTAINS = ('sheer_white', 'cloth_white', 'cloth_cream', 'toile_blue', 'chevron_navy', 'edge_stripe', 'velvet_red', 'velvet_navy', 'cloth_black')
    cu = [source(c, f'curtain_panel_{m}', WC.curtain_panel(MM, m, 1.02, 3.25)) for m in CURTAINS]; mix = [0] * 4 + [1] * 3 + [2] * 3 + [3] * 2 + [4] * 2 + [5] + [6] * 2 + [7] * 2 + [8]      # sheer, white and cream half; printed a quarter (photographs 212, 246, 249; EFTA00001389); dark red and navy velvet, black a quarter
    for i in range(k):
        row, col = divmod(i, 11); y = -3.75 - row * .255; x = -24.15 + col * 1.075 + (.5 if row % 2 else 0) * 1.075 * (0 if col == 10 else 1)
        field(c, cu[own.choice(mix)], T((x + own.uniform(-.04, .04), y, Z2 + .12)) @ RZ(own.choice((0, math.pi))), 'curtain', 'curtain panel', f)
    for x in (-21.5, -16.0): spot(c, (x, -7.4, Z2 + 3.5), (x, -7.4, Z2), 500, 150, .95)
    n['privacy'] = k
    # Master Bedroom: pillows over the whole floor
    c = work('bedroom2', 'Soft Furnishings', 'pillow', 'Pillows and cushions'); k = OBJ['pillow']['photos']; f = files('pillow'); own = random.Random(52); c['medium'] = f'{k} pillows, one for each photograph that shows pillows or cushions, over the whole floor.'
    import soft_c as SC; SC.mats(MM)
    PILLOWS = ['cloth_white'] * 5 + ['linen'] * 2 + ['cloth_cream'] * 2 + ['stripe_red_green', 'stripe_black_white', 'damask_red', 'leopard'] + ['cloth_darkgrey'] * 2 + ['fur_grey', 'cloth_orange', 'cloth_green', 'cloth_pink']
    pl_ = {m: source(c, f'pillow_{m}', O.pillow(MM, m)) for m in dict.fromkeys(PILLOWS)}; pl = [pl_[m] for m in PILLOWS]     # white and cream about half; printed (EFTA00001403, 1224, 151), dark and fur, colours (EFTA00000569, 1028)
    for i in range(k):
        row, col = divmod(i, 21); x = -24.3 + col * .545 + own.uniform(-.06, .06); y = 3.95 + row * .46 + own.uniform(-.05, .05)
        field(c, own.choice(pl), T((x, y, Z2 + own.choice((0, 0, .02)))) @ RZ(own.uniform(0, math.tau)) @ O.RX(own.uniform(-.12, .12)), 'pillow', 'pillow', f)
    for x in (-21.5, -16.0): spot(c, (x, 7.6, Z2 + 3.5), (x, 7.6, Z2), 480, 150, .95, (1, .9, .78))
    n['soft'] = k
    # Library (Ground Floor): sculpture. What a photograph's description gives a form is modelled; what it does not stays under a sheet.
    c = work('library', 'Under Wraps', 'sculpture', 'Sculpture and busts'); k = OBJ['sculpture']['photos']; f = files('sculpture'); own = random.Random(53); S.materials(MM); cat = S.catalogue(); src = {}; PW = .3

    def on_plinth(parts, ph, mat='white_enamel'):
        return [(K.Geo().merge(g, T((0, 0, ph))), m) for g, m in parts] + [(K.Geo().box(-PW / 2, PW / 2, -PW / 2, PW / 2, 0, ph), MM[mat])]

    def piece(d):
        fn, size, cls, label = S.FORMS[d['form']]; h = d['h'] or size; cls = 'L' if d['floor'] else cls; ph = round(min(1.15, max(.75, 1.45 - h)), 2) if cls == 'S' else 0; key = (d['form'], d['mat'], h, ph, d['plinth'])
        if key not in src: parts = S.build(MM, d['form'], d['mat'], h); src[key] = source(c, f"sc{len(src):02d}_{d['form']}_{d['mat']}", on_plinth(parts, ph, d['plinth'] or 'white_enamel') if ph else parts)
        return src[key], cls, d['label'] or label
    sheets = [source(c, f'shroud_small_{i}', on_plinth(O.shroud(MM, 20 + i, own.uniform(.42, .68), .145), own.uniform(.85, 1.05))) for i in range(5)]
    large = [source(c, f'shroud_tall_{i}', O.shroud(MM, i, own.uniform(1.6, 1.95), own.uniform(.25, .3))) for i in range(2)]
    small, floor, hung = [], [], []
    for i in range(k):
        key, ds = next(f); d = cat.get(key)
        if d: ob, cls, label = piece(d)
        elif key in S.LARGE: ob, cls, label = large[len(floor) % 2], 'L', S.DRAPED.get(key, 'large sculpture under a sheet')
        else: ob, cls, label = own.choice(sheets), 'S', S.DRAPED.get(key, 'sculpture under a sheet')
        (small if cls == 'S' else hung if cls == 'H' else floor).append((ob, dict(efta=key, ds=ds, kind=label)))

    def put(ob, meta, M):
        o = O.place(ob, M, c, meta); o.hide_render = False; o.hide_viewport = False
    # the small ones on plinths in fourteen ranks, back to back in pairs, with aisles between the pairs: each faces its aisle
    for i, (ob, meta) in enumerate(small):
        r, j = divmod(i, 18); pr, side = divmod(r, 2); put(ob, meta, T((14.6 + pr * 1.5 + (side * 2 - 1) * .2, 4.55 + j * .37, ZG)) @ RZ(math.pi / 2 * (side * 2 - 1)))
    # the large ones on the floor along the south and north walls, the deepest to the north
    ext = lambda ob: [max(v.co[a] for v in ob.data.vertices) - min(v.co[a] for v in ob.data.vertices) for a in (0, 1)]
    floor.sort(key=lambda t: ext(t[0])[1]); runs = [[13.95, 17.9, 3.0, math.pi], [19.6, 24.3, 3.0, math.pi], [13.95, 24.3, 11.95, 0.0]]
    for ob, meta in floor:
        w, dp = ext(ob); run = next(r for r in runs if r[0] + w + .1 <= r[1] and (dp < .75 or r[3] == 0.0)); y = 2.88 + dp / 2 if run[3] else 12.02 - dp / 2
        put(ob, meta, T((run[0] + w / 2, y, ZG)) @ RZ(run[3])); run[0] += w + .16; print('FLOOR', meta['kind'], round(w, 2), round(dp, 2), 'north' if not run[3] else 'south', flush=True)
    # the figure in white hangs in the aisles, in the way, once for each photograph of it
    for i, (ob, meta) in enumerate(hung): put(ob, meta, T((15.35 + (i * 3 % 5) * 1.5, (6.1, 9.4, 7.6, 5.2, 10.1, 8.3)[i % 6], ZG + .22)) @ RZ(own.uniform(0, math.tau)))
    ns = sum(1 for key, _ in OBJ['sculpture']['files'][:k] if key in cat)
    c['medium'] = f'{k} sculptures and busts, one for each photograph that shows them. {ns} are modelled from what the photographs\' descriptions say they are; the figures have no faces, and grey clay means no material is named. The other {k - ns}, whose descriptions give no form or describe a child or a nude, stay under dust sheets.'
    for x in (16.1, 21.9):
        for y in (5.6, 9.6): spot(c, (x, y, ZG + 3.75), (x + (19 - x) * .15, y + (7.6 - y) * .2, ZG), 420, 150, .95, (1, .9, .78))
    n['wraps'] = k
    # Curator's Office (Ground Floor): no photograph shows cash. Three show the same drawer of wristwatches
    fl = [q[0] for q in OBJ['watch']['files']]; k = 0
    if fl:
        c = work('vault', 'Consideration', 'watch', 'Wristwatches in a drawer'); c['files'] = ','.join(fl); c['medium'] = 'A bedside table of pale wood, its drawer open on several wristwatches and a plastic bag, as photographed.'
        wd = O.make('watch_drawer', F.watch_drawer(MM), c); wd.matrix_world = T((7.2, 7.6, ZG)); wd['efta'] = fl[0]; wd['ds'] = 1; wd['kind'] = 'bedside table and watches'; wd['key'] = 'watch'; k = 1
        spot(c, (7.2, 6.5, ZG + 3.75), (7.2, 7.5, ZG + .5), 380, 26, .5); spot(c, (7.2, 7.6, ZG + 3.75), (7.2, 7.6, ZG), 60, 150, 1.0)
    n['consideration'] = k
    return n


# ------------------------------------------------------------------ Butler's Pantry: the way into the Family Dining Room
def pantry_service():
    """One dish for every photograph that shows dishes: plates and bowls in equal number, as the photographs have them,
    in twos on the shelves of the pantry between the hall and the Family Dining Room."""
    c = work('pantry', 'Service', 'dishes', 'Dishes'); k = OBJ['dishes']['photos']; f = files('dishes'); own = random.Random(61); c['medium'] = f'{k} plates and bowls, one for each photograph that shows dishes, on the pantry shelves.'
    pl = source(c, 'plate', O.plate(MM)); bw = source(c, 'bowl', F.bowl(MM)); n = 0; places = []
    for i, x in enumerate((-13.4, -11.0, -8.6)):
        sh = O.make(f'pantry_shelves_{i}', O.shelves(MM, 2.2, 2.2, .34, 4), c); sh.matrix_world = T((x, 6.2 - .35, 0)); sh['efta'] = ''; sh['ds'] = ''; sh['kind'] = 'shelves'
        places += [(x - .9 + st * .36, .08 + lvl * .525) for lvl in (1, 2, 3, 0) for st in range(6)]
    per = max(2, math.ceil(k / len(places)))
    for j, (x, z) in enumerate(sorted(places, key=lambda q: (-(q[1] > .5), q[0]))):
        for h in range(per):
            if n < k: field(c, bw if j % 2 else pl, T((x + own.uniform(-.01, .01), 6.2 - .18 + own.uniform(-.01, .01), z + h * (.034 if j % 2 else .021))), 'dishes', 'bowl' if j % 2 else 'plate', f); n += 1
    for x in (-13.4, -9.8): spot(c, (x, 4.6, 3.5), (x, 5.9, 1.1), 260, 110, .9)
    return n


# ------------------------------------------------------------------ Family Theater: In Camera
SCREENS = [dict(c=(31.075, 3.74), n=(0, -1), w=3.6, h=2.7, z=2.05), dict(c=(36.94, -.4), n=(-1, 0), w=3.6, h=2.7, z=2.05),
           dict(c=(31.075, -4.54), n=(0, 1), w=3.6, h=2.7, z=2.05), dict(c=(25.21, -2.95), n=(1, 0), w=2.8, h=2.1, z=1.95)]


def theater_in_camera():
    """One projector for every photograph that shows one. Four run, one at each wall, and throw the photographs of the
    searched houses that show no one; the rest sit in the seats. The slides themselves are the runtime's (photos.json)."""
    c = work('theater', 'In Camera', 'projector', 'Projectors'); npj = OBJ['projector']['photos']; f = files('projector'); room = bpy.data.collections['theater']; cx, cy = 31.075, -.4; n = 0
    c['medium'] = f'{npj} black video projectors, one for each photograph that shows one. Four are running; the rest have the seats.'
    glow = K.material('screen_glow', (.8, .8, .8), .9, emit=(.9, .95, 1.0), emit_strength=.4); out = []
    pj = source(c, 'video_projector', F.video_projector(MM))      # the photographs show one black video projector on a white table, six times
    pl = O.make('theater_plinth', O.plinth(MM, 1.1, 1.1, .95), c); pl.matrix_world = T((cx, cy, ZG)); pl['efta'] = ''; pl['ds'] = ''; pl['kind'] = 'plinth'
    for s in SCREENS:
        (sx, sy), (nx, ny) = s['c'], s['n']; tx, ty = -ny, nx; hw, hh = s['w'] / 2, s['h'] / 2; z = ZG + s['z']; g = K.Geo()
        a = (sx - tx * hw, sy - ty * hw); b = (sx + tx * hw, sy + ty * hw); back = lambda q: (q[0] - nx * .05, q[1] - ny * .05)
        g.quad((*a, z - hh), (*b, z - hh), (*b, z + hh), (*a, z + hh))                                             # the lit face, looking into the room
        for p, q in ((a, b),): g.quad((*back(p), z - hh), (*p, z - hh), (*p, z + hh), (*back(p), z + hh)); g.quad((*q, z - hh), (*back(q), z - hh), (*back(q), z + hh), (*q, z + hh))
        g.quad((*back(a), z + hh), (*a, z + hh), (*b, z + hh), (*back(b), z + hh)); g.quad((*a, z - hh), (*back(a), z - hh), (*back(b), z - hh), (*b, z - hh))
        g.obj('theater_screen', glow, smooth=0, coll=room)
        d = Vector((sx - cx, sy - cy)); d.normalize(); yaw = math.atan2(d.y, d.x) - math.pi / 2; M = T((cx + d.x * .3, cy + d.y * .3, ZG + .95)) @ RZ(yaw)
        field(c, pj, M, 'projector', 'projector', f); n += 1; lens = M @ Vector(F.PROJECTOR_LENS)
        out.append(dict(c=[sx + nx * .012, sy + ny * .012], n=[nx, ny], w=s['w'], h=s['h'], z=round(z, 3), lens=[round(v, 3) for v in lens]))
    c['screens'] = json.dumps(out)
    ch = import_model('ArmChair_01'); c.objects.link(ch); ch.hide_render = True; ch.hide_viewport = True                    # the house seats, facing the east wall
    seats = [(x, y) for x in (27.5, 28.95) for y in (3.0, 2.0, 1.0, -1.8, -2.8, -3.8)] + [(30.4, -2.3)]
    for i in range(npj - 4):
        x, y = seats[i % len(seats)]; ob = O.place(ch, T((x, y, ZG)) @ RZ(math.pi / 2), c, dict(efta='', ds='', kind='armchair')); ob.hide_render = False; ob.hide_viewport = False
        field(c, pj, T((x + .02, y, ZG + .47)) @ RZ(-math.pi / 2), 'projector', 'projector', f); n += 1
    glight(c, (cx, cy, ZG + 2.6), 6, (1, .8, .6), .3)
    return n



# ------------------------------------------------------------------ the Third Floor: what the houses were furnished with, as photographed
Z3 = 10.8


def wall_frames(x0, y0, x1, y1):
    """The four walls of a rectangular room as (origin, angle, length): a thing with its back on local y = 0 and its face to -y, placed at
    T(origin + t * along) @ RZ(angle), hangs on the wall t metres along it."""
    return [((x0, y1), 0.0, x1 - x0), ((x1, y1), -math.pi / 2, y1 - y0), ((x1, y0), math.pi, x1 - x0), ((x0, y0), math.pi / 2, y1 - y0)]


def on_wall(frame, t, z, off=0.0):
    (ox, oy), a, _ = frame; return T((ox + math.cos(a) * t + math.sin(a) * off, oy + math.sin(a) * t - math.cos(a) * off, z)) @ RZ(a)


def twin(c, src, M, kind, k, ds, key=''):
    ob = O.place(src, M, c, dict(efta=k, ds=ds, kind=kind, key=key)); ob.hide_render = False; ob.hide_viewport = False; return ob


def third_floor():
    n = {}; own = random.Random(303)
    # the hall: rugs in piles, as a dealer stacks them
    c = work('hall3', 'Underfoot', 'rug', 'Rugs'); k = OBJ['rug']['photos']; f = files('rug'); piles = 12; per = math.ceil(k / piles); placed = 0
    srcs = [(source(c, f'rug_{kind}_{i}', F.rug(MM, kind, w, l, i)), w * l) for i, (kind, w, l) in enumerate(F.RUGS)]
    for p_ in range(piles):
        x = -22.2 + p_ * 44.4 / (piles - 1); m = min(per, k - placed); pile = sorted((own.choice(srcs) for _ in range(m)), key=lambda q: -q[1])
        for j, (src, _) in enumerate(pile): field(c, src, T((x + own.uniform(-.1, .1), .08 + own.uniform(-.08, .08), Z3 + j * .0118)) @ RZ(math.pi / 2 + own.uniform(-.05, .05)), 'rug', 'rug', f); placed += 1
    for x in (-20.2, -12.1, -4.0, 4.0, 12.1, 20.2): spot(c, (x, .08, Z3 + 2.9), (x, .08, Z3), 300, 125, .9)
    c['medium'] = f'{k} rugs, one for each photograph that shows one, in twelve piles down the hall, as a dealer stacks them.'; n['underfoot'] = placed
    c = work('landing3', 'Lift', 'lamp', 'The lift'); c['medium'] = 'The way back down.'; c['note'] = 'Five floors, one shaft.'; glight(c, (10.1, 7.4, Z3 + 2.6), 60, (1, .86, .68), .3)
    # the Solarium: every lamp in the photographs, all of them on
    c = work('solarium', 'Left On', 'lamp', 'Lamps'); k = OBJ['lamp']['photos']; f = files('lamp'); L = {kind: source(c, f'lamp_{kind}', F.lamp(MM, kind)) for kind in F.LAMPS}
    cx, cy, a, b = 0.0, -8.75, 4.6, 6.1; d = .5
    while True:
        pts = []; s_ = .93
        while s_ > .2:
            per_ = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))) * s_; m = int(per_ / d)
            for i in range(m):
                u = i * math.tau / m + s_ * 7; x, y = cx + a * s_ * math.cos(u), cy + b * s_ * math.sin(u)
                if abs(x - cx) < .7 or abs(y - cy) < .6: continue                # two aisles cross in the middle: from the door to the far wall, and side to side
                pts.append((x, y, s_))
            s_ -= d * .9 / 5.3
        if len(pts) >= k: break
        d -= .01
    table = [q for q in F.LAMPS if q not in ('red_stand', 'pharmacy', 'black_column', 'blue')] + ['candlestick_pleated', 'baluster']     # pleated shades often; the one of blue glass once
    for i_, (x, y, s_) in enumerate(pts[:k]):
        kind = 'blue' if i_ == k // 2 else own.choice(('red_stand', 'pharmacy', 'red_stand', 'black_column')) if s_ > .9 and own.random() < .7 else own.choice(table)
        field(c, L[kind], T((x, y, Z3)) @ RZ(math.atan2(cy - y, cx - x) + math.pi / 2 + own.uniform(-.3, .3)), 'lamp', 'lamp', f)
    for dx, dy in ((0, 0), (2.4, 2.6), (-2.4, 2.6), (2.4, -3.2), (-2.4, -3.2)): glight(c, (cx + dx, cy + dy, Z3 + .9), 26, (1, .82, .56), .25)
    c['medium'] = f'{k} lamps, one for each photograph that shows one: brass candlesticks, white urns, red shades on black stands, one of coloured glass. All of them are on.'; n['left_on'] = k
    # the East Bedroom: mirrors on every wall. Nobody is in them
    c = work('mirror_room', 'No One', 'mirror', 'Mirrors'); k = OBJ['mirror']['photos']; f = files('mirror'); frames = wall_frames(12.85, -12.1, 24.7, -2.65); B = dict(F.MIRROR_BORDER, vanity=.07)

    def hang(sc, do):
        rr = random.Random(41); m = 0; made = {}
        for wi, fr in enumerate(frames):
            t = .2
            while t < fr[2] - .2:
                col = []; z = .3; wmax = 0
                tries = 0
                while tries < 14:
                    fm, w, h = rr.choice(F.MIRRORS); w, h = round(w * sc, 2), round(h * sc, 2); W_, H_ = w + 2 * B[fm], h + 2 * B[fm]; tries += 1
                    if wmax and not (.72 * wmax <= W_ <= 1.04 * wmax): continue       # a column holds mirrors of about one width
                    if z + H_ > 2.72: continue
                    col.append((fm, w, h, z)); z += H_ + .05; wmax = max(wmax, W_)
                if not col or t + wmax > fr[2] - .2: break
                door = wi == 0 and t < 5.9 + .95 and t + wmax > 5.9 - .95
                for fm, w, h, z in col:
                    if door and z < 2.6: continue
                    if m >= k: return m
                    if do:
                        key = (fm, w, h)
                        if key not in made: made[key] = source(c, f'mirror_{fm}_{int(round(w * 1000))}x{int(round(h * 1000))}_{int(round(F.MIRROR_BORDER[fm] * 1000))}', F.mirror(MM, fm, w, h))     # the page reads the glass from the name
                        field(c, made[key], on_wall(fr, t + wmax / 2, Z3 + z), 'mirror', 'mirror', f)
                    m += 1
                t += wmax + .06
        return m

    sc = .9
    while hang(sc, False) < k: sc -= .02
    n['no_one'] = hang(sc, True)
    spot(c, (18.75, -7.4, Z3 + 2.9), (18.75, -7.4, Z3), 700, 150, .95); c['medium'] = f'{k} mirrors, one for each photograph that shows one, hung frame to frame on four walls. The room is in them. Nobody is.'
    # the Storeroom: armchairs, stacked the way movers stack them
    c = work('store_room', 'In Storage', 'armchair', 'Armchairs'); k = OBJ['armchair']['photos']; f = files('armchair')
    ch = [source(c, 'wicker_armchair', F.wicker_armchair(MM)), source(c, 'wicker_armchair_red', F.wicker_armchair(MM, 'cloth_red')), source(c, 'club_chair_cream', F.club_chair(MM)), source(c, 'club_chair_orange', F.club_chair(MM, 'cloth_orange', False))]
    pod = source(c, 'pod_chair', F.pod_chair(MM)); m = 0
    # four blocks two columns wide, each column facing its aisle; the aisles run from the south wall to a cross aisle along the north, where the door is
    cols = [(-24.1, -1), (-23.12, 1), (-21.2, -1), (-20.22, 1), (-17.28, -1), (-16.3, 1), (-14.38, -1), (-13.4, 1)]
    slots = sorted([(x, -11.55 + j * .93, sx) for x, sx in cols for j in range(9)], key=lambda q: q[1])[:k // 3]
    for x, y, sx in slots:
        kind = own.choice(ch); S0 = T((x, y, Z3)) @ RZ(sx * math.pi / 2 + own.uniform(-.04, .04))        # facing the aisle
        for Ms in (S0, S0 @ T((0, 0, 1.27)) @ O.RX(math.pi), S0 @ T((0, 0, 1.28))): field(c, kind, Ms, 'armchair', 'armchair', f); m += 1
    for x in (-24.1, -13.4)[:max(0, k - m)]: field(c, pod, T((x, -3.6, Z3)) @ RZ(own.uniform(-.4, .4)), 'armchair', 'woven chair', f); m += 1
    for y in (-10.0, -5.2): spot(c, (-18.75, y, Z3 + 2.92), (-18.75, y, Z3), 520, 150, .95)
    c['medium'] = f'{k} armchairs, one for each photograph that shows one: rattan with cream cushions, cream with rolled arms, orange. Stacked in threes, the middle one upside down, as movers stack them.'; n['in_storage'] = m
    # the Music Room: fans. They are running
    c = work('fan_room', 'Circulation', 'fan', 'Fans'); k = OBJ['fan']['photos']; f = files('fan'); nc = round(k * .18); m = 0      # about one photographed fan in six is a ceiling fan
    st, hd, mt, bl = source(c, 'pedestal_fan', F.pedestal_fan_stand(MM)), source(c, 'fan_head', F.pedestal_fan_head(MM)), source(c, 'ceiling_fan', F.ceiling_fan_mount(MM)), source(c, 'fan_blades', F.ceiling_fan_blades(MM))
    stw, hdw = source(c, 'pedestal_fan_white', F.pedestal_fan_stand(MM, 'white_enamel')), source(c, 'fan_head_white', F.pedestal_fan_head(MM, 'white_enamel'))     # white standing fans (EFTA00000306, 1130)
    tw, dr = source(c, 'tower_fan', F.tower_fan(MM)), source(c, 'drum_fan', F.drum_fan(MM))
    mtw, blw = source(c, 'ceiling_fan_white', F.ceiling_fan_mount(MM, 'white_enamel')), source(c, 'fan_blades_white', F.ceiling_fan_blades(MM, 3, 'white_enamel'))      # white three-blade ceiling fans
    for i in range(nc):
        col, row = divmod(i, 3); x, y = -10.4 + col * 2.1, 4.9 + row * 2.5; e, ds = next(f); white = own.random() < .3
        twin(c, mtw if white else mt, T((x, y, Z3 + 3.0)), 'fan', e, ds, 'fan'); twin(c, blw if white else bl, T((x, y, Z3 + 3.0 - F.FAN_DROP)) @ RZ(own.uniform(0, math.tau)), 'fan blades', e, ds, 'fan'); m += 1
    xs = [-3.0 - .655 - i * 1.31 for i in range(7)] + [-3.0 + .655 + i * 1.31 for i in range(7)]
    for x in xs:
        for j in range(10):
            if m >= k: break
            y = 4.3 + j * .8; e, ds = next(f); r_ = own.random()
            if r_ < .1: twin(c, tw, T((x, y, Z3)) @ RZ(own.uniform(-.3, .3)), 'fan', e, ds, 'fan')            # a white tower fan
            elif r_ < .2: twin(c, dr, T((x, y, Z3)) @ RZ(own.uniform(-.3, .3)), 'fan', e, ds, 'fan')          # a black drum fan on its stand
            else:
                w_ = r_ < .5; twin(c, stw if w_ else st, T((x, y, Z3)), 'fan', e, ds, 'fan'); twin(c, hdw if w_ else hd, T((x, y, Z3 + F.FAN_HEAD_Z)), 'fan head', e, ds, 'fan')
            m += 1
    for x in (-9.5, -3.0, 3.5): spot(c, (x, 7.4, Z3 + 2.95), (x, 7.4, Z3), 520, 150, .95)
    c['medium'] = f'{k} fans, one for each photograph that shows one: black and white pedestal fans in ranks, turning their heads, tower and drum fans among them, and ceiling fans over them. They are running.'; n['circulation'] = m
    # the Game Room: clocks, their hands removed
    c = work('game_room', 'No Time', 'clock', 'Clocks'); k = OBJ['clock']['photos']; f = files('clock'); frames = wall_frames(5.5, -12.1, 12.4, -2.65)
    ck = [source(c, 'wall_clock', F.wall_clock(MM)), source(c, 'wall_clock_chrome', F.wall_clock(MM, .15, 'chrome')), source(c, 'wall_clock_brass', F.wall_clock(MM, .18, 'brass')), source(c, 'digital_clock', F.digital_clock(MM)), source(c, 'wall_clock_ornate', F.wall_clock(MM, .15, 'ornate'))]
    runs = [(wi, t) for wi, fr in enumerate(frames) for t in [.35 + i * .001 for i in range(int((fr[2] - .7) * 1000))] if not (wi == 0 and abs(t - 3.5) < .95)]; step = len(runs) / k
    for i in range(k):
        wi, t = runs[int(i * step)]; src = ck[3] if i % 3 == 1 else ck[4] if i % 9 == 4 else own.choice(ck[:3]); field(c, src, on_wall(frames[wi], t, Z3 + (1.42 if i % 2 else 1.92)), 'clock', 'clock', f)      # a third of the photographed clocks are digital
    spot(c, (8.95, -7.4, Z3 + 2.9), (8.95, -7.4, Z3), 420, 150, .95); c['medium'] = f'{k} clocks, one for each photograph that shows one, round the room at two heights, a third of them digital. The hands have been taken off.'; n['no_time'] = k
    # the Office: the desk with the wall of screens, and the chairs
    c = work('control_room', 'Night Desk', 'monitor', 'Screens and chairs'); k = OBJ['monitor']['photos']; kc = OBJ['office_chair']['photos']; f = files('monitor'); fc = files('office_chair'); frames = wall_frames(13.5, 2.8, 24.7, 12.1)
    scr = source(c, 'wall_screen', F.flat_screen(MM, .56, False)); chs = source(c, 'mesh_chair', F.mesh_chair(MM)); m = 0
    side = max(0, min(70, (k - 74) // 2))
    for wi, cnt in ((0, k - 2 * side), (1, side), (3, side)):
        fr = frames[wi]; cols = int((fr[2] - .5) / .59); per_row = math.ceil(cnt / 5)
        for i in range(cnt): row, col = divmod(i, per_row); field(c, scr, on_wall(fr, (fr[2] - per_row * .59) / 2 + .295 + col * .59, Z3 + .98 + row * .37, .03), 'monitor', 'screen', f); m += 1
    cg = K.Geo().box(13.5, 24.7, 11.4, 12.1, Z3 + .7, Z3 + .74).box(13.5, 14.2, 4.6, 11.4, Z3 + .7, Z3 + .74).box(24.0, 24.7, 4.6, 11.4, Z3 + .7, Z3 + .74)
    for x0, x1, y0, y1 in ((13.5, 24.7, 11.95, 12.1), (13.5, 13.65, 4.6, 11.4), (24.55, 24.7, 4.6, 11.4)): cg.box(x0, x1, y0, y1, Z3, Z3 + .7)
    ob = cg.obj('night_desk', MM['frame_white'], coll=c, smooth=0); ob['efta'] = ''; ob['ds'] = ''; ob['kind'] = 'desk'
    seats = [(x, 4.3 + j * .62) for j in range(11) for x in [18.0 - i * .8 for i in range(5)] + [19.5 + i * .8 for i in range(6)]][:kc]
    for x, y in seats: field(c, chs, T((x, y, Z3)) @ RZ(math.pi + own.uniform(-.3, .3)), 'office_chair', 'office chair', fc)
    glight(c, (19.1, 7.0, Z3 + 2.75), 150, (.6, .72, 1.0), .5); glight(c, (19.1, 10.6, Z3 + 2.75), 90, (.7, .8, 1.0), .5); spot(c, (19.1, 8.2, Z3 + 2.9), (19.1, 11.9, Z3 + 1.6), 420, 130, .9, (.75, .85, 1))
    c['medium'] = f'{k} screens, one for each photograph that shows a monitor, off, on three walls over a white desk. {kc} black mesh chairs, one for each photograph that shows an office chair, face them.'; n['night_desk'] = m + len(seats)
    # the Linen Room: what was in the bathroom cupboards
    c = work('linen_room', 'Sundries', 'bottle', 'Bottles, toiletries, jars, tissues'); kb, kt, ks, kj = OBJ['bottle']['photos'], OBJ['toiletries']['photos'], OBJ['tissue']['photos'], OBJ['cans_jars']['photos']; m = 0
    rk, zs = F.wire_rack(MM); rack = source(c, 'wire_rack', rk)
    bs = [source(c, f'bottle_{q}', F.bottle(MM, q)) for q in F.BOTTLES]; ts = [source(c, f'toiletry_{q}', F.toiletry(MM, q)) for q in F.TOILETRIES]; tb = [source(c, f'tissue_box_{q}', F.tissue_box(MM, q)) for q in F.TISSUES] + [source(c, 'tissue_box_printed_white_2', F.tissue_box(MM, 'printed_white')), source(c, 'paper_roll', F.paper_roll(MM))]; wj = source(c, 'bottle_water_cooler', F.bottle(MM, F.WATER_COOLER)); jar = [source(c, 'jar', F.toiletry(MM, 'jar')), source(c, 'jar_glass', [(O.cyl(.04, .09, 12), MM['glass']), (K.Geo().merge(O.cyl(.042, .012, 12), T((0, 0, .0901))), MM['steel'])])]
    def racks(Ms, srcs, total, per, key, kind, low=None):
        f_ = files(key); done = 0
        for R_ in Ms:
            ob = O.place(rack, R_, c, dict(efta='', ds='', kind='rack')); ob.hide_render = False; ob.hide_viewport = False
            for zi, z in enumerate(zs):
                row = low if (low is not None and zi == 0) else None; n_ = 3 if row else per     # the bottom shelf of a bottle rack: a row of 5-gallon water bottles on their sides
                for i in range(n_):
                    if done >= total: return done
                    field(c, row or own.choice(srcs), R_ @ T((-.52 + (i + .5) * 1.04 / n_ + own.uniform(-.008, .008), own.uniform(-.1, .1) if not row else 0, z)) @ RZ(own.uniform(-.5, .5) if kind != 'tissues' and not row else own.uniform(-.06, .06)), key, kind, f_); done += 1
        return done
    m += racks([T((-12.4 + .26, -11.4 + i * 1.25, Z3)) @ RZ(-math.pi / 2) for i in range(7)], bs, kb, 11, 'bottle', 'bottle', wj)
    m += racks([T((-5.5 - .26, -11.4 + i * 1.25, Z3)) @ RZ(math.pi / 2) for i in range(7)], tb, ks, 6, 'tissue', 'tissues')
    m += racks([T((-10.8 + i * 1.25, -12.1 + .26, Z3)) for i in range(3)], ts, kt, 8, 'toiletries', 'toiletry')
    m += racks([T((-10.8 + 3 * 1.25, -12.1 + .26, Z3))], jar, kj, 8, 'cans_jars', 'jar')
    spot(c, (-8.95, -7.4, Z3 + 2.9), (-8.95, -7.4, Z3), 520, 150, .95)
    c['medium'] = f'{kb} bottles, {kt} tubes, cans and bars of soap, {kj} jars, {ks} boxes of tissues and rolls of paper towel: one for each photograph that shows them, on wire shelves.'; n['sundries'] = m
    return n



# ------------------------------------------------------------------ the Basement: the plant that kept the houses running
ZB = -9.2


def skip_spans(t, spans): return any(abs(t - a) < w for a, w in spans)


def basement():
    n = {}; own = random.Random(909); cool = (.9, .95, 1.0)
    # the corridor: pipe overhead, wall to wall, and hose on the walls
    c = work('b_hall', 'Services', 'pipes', 'Pipe'); k = OBJ['pipes']['photos']; f = files('pipes'); runs = max(2, math.ceil(k / 16)); m = 0
    kinds_ = ((.05, 'pipe_blue'), (.1, 'pipe_blue'), (.11, 'insulated'), (.07, 'pipe_cream'), (.05, 'red'), (.06, 'phone_dark'), (.03, 'conduit'), (.13, 'insulated'), (.06, 'cab_grey'))   # painted, lagged, black steel, conduit; red (sprinkler) one run in ten
    ps = [source(c, f'pipe_{mat}_{int(r * 100)}', F.pipe_length(MM, r, mat)) for r, mat in kinds_]; rad = [r if mat != 'conduit' else .06 for r, mat in kinds_]; red_ = 4
    for j in range(runs):
        q = own.choice([i for i in range(len(ps)) if i != red_]) if j % 10 else red_; y = -2.95 + j * 5.1 / (runs - 1)
        for i in range(16):
            if m >= k: break
            field(c, ps[q], T((-24.5 + i * 3.05, y, ZB + 3.0 - rad[q])), 'pipes', 'length of pipe', f); m += 1
    for x in (-21, -14, -7, 0, 7, 14, 21): glight(c, (x, -.4, ZB + 2.5), 55, cool, .4)
    c['medium'] = f'{k} lengths of pipe, one for each photograph that shows pipes, valves or conduit, hung under the ceiling from wall to wall, the length of the corridor.'; n['services'] = m
    c = work('b_hall', 'Slack', 'hose', 'Hoses and cords'); k = OBJ['hose']['photos']; f = files('hose'); frames = wall_frames(-24.7, -3.15, 24.7, 2.35); m = 0
    hs_ = {mat: source(c, f'coil_{mat}', F.hose_coil(MM, mat)) for mat in dict.fromkeys(F.HOSES)}; hs = [hs_[mat] for mat in F.HOSES]      # weighted: black and white cables most
    for wi, spans in ((0, ((34.8, 1.1), (15.7, 1.3), (43.45, 1.05))), (2, ((39.7, 1.3), (9.7, 1.3), (24.7, 1.2)))):
        fr = frames[wi]; t = .4
        while t < fr[2] - .3:
            if not skip_spans(t, spans):
                for z in (1.0, 1.55, 2.1):
                    if m < k: field(c, own.choice(hs), on_wall(fr, t, ZB + z), 'hose', 'coil', f); m += 1
            t += .48
    c['medium'] = f'{k} hoses, cables and cords, one for each photograph that shows them, coiled on hooks down both walls.'; n['slack'] = m
    # the lift lobby: mops and brooms against the walls, and the buckets. The photographs show five buckets for every two mops
    c = work('b_landing', 'Housekeeping', 'bucket', 'Buckets, mops and brooms'); k = OBJ['mop']['photos']; kb = OBJ['bucket']['photos']; f = files('mop'); fb = files('bucket'); frames = wall_frames(7.15, 2.8, 13.05, 12.1); m = 0
    ms = [source(c, f'mop_{q}', F.mop(MM, q)) for q in ('mop', 'broom', 'push')]; bk = [source(c, 'bucket_white', F.bucket(MM)), source(c, 'bucket_white_lid', F.bucket(MM, 'ceramic', True)), source(c, 'bucket_orange', F.bucket(MM, 'cord_orange')), source(c, 'bucket_black', F.bucket(MM, 'phone_dark')), source(c, 'bucket_yellow', F.bucket(MM, 'drum_yellow'))]
    step = max(.094, (frames[1][2] - .7) / max(1, k))
    for i in range(k): field(c, own.choice(ms), on_wall(frames[1], .35 + i * step, ZB) @ RZ(own.uniform(-.2, .2)), 'mop', 'mop', f); m += 1
    for i in range(kb): row, col = divmod(i, 5); field(c, bk[own.choice((0, 0, 0, 0, 1, 1, 2, 3, 4))], T((10.95 + col * .4 + own.uniform(-.02, .02), 3.3 + row * .44 + own.uniform(-.02, .02), ZB)) @ RZ(own.uniform(0, math.tau)), 'bucket', 'bucket', fb); m += 1
    glight(c, (10.1, 7.4, ZB + 2.9), 80, cool, .4); c['medium'] = f'{kb} buckets, most of them white plastic pails, and {k} mops and brooms: one for each photograph that shows them, where the lift comes down.'; n['housekeeping'] = m
    # the plant room: pumps on their plinths, filters, dehumidifiers, duct under the ceiling, air-conditioner heads on the walls
    c = work('plant', 'Duty, Standby', 'pump', 'Pumps and filters'); k = OBJ['pump']['photos']; kf = OBJ['filter']['photos']; f = files('pump'); ff = files('filter'); m = 0
    pm = [source(c, f'pump_{q}', F.pump_set(MM, q)) for q in ('cab_blue', 'motor_orange', 'cab_grey', 'red')]; fl = source(c, 'filter_vessel', F.tank(MM, 'cartridge'))      # blue motors most, then orange, grey, red
    xs = [x for x in [-23.7 + i * 1.45 for i in range(21)] if abs(x + 9.0) >= .8]
    for i in range(k): j, q = divmod(i, len(xs)); field(c, pm[(i + j) % 4 if own.random() < .8 else 0], T((xs[q], 4.6 + j * 1.5, ZB)) @ RZ(math.pi if j % 2 else 0), 'pump', 'pump', f); m += 1
    for i in range(kf): j, q = divmod(i, len(xs)); field(c, fl, T((xs[q], 7.3 + j * 1.3, ZB)), 'filter', 'filter', ff); m += 1
    for x in (-20, -12, -4, 3): glight(c, (x, 7.4, ZB + 2.9), 90, cool, .4)
    c['medium'] = f'{k} pumps, each with its motor on a concrete plinth, and {kf} blue filter housings: one for each photograph that shows a pump, and one for each that shows a filter.'; n['duty'] = m
    c = work('plant', 'Conditioned', 'air_conditioner', 'Air conditioners, dehumidifiers and duct'); k = OBJ['air_conditioner']['photos']; kd = OBJ['duct']['photos']; kh = OBJ['dehumidifier']['photos']; f = files('air_conditioner'); frames = wall_frames(-24.7, 2.8, 6.7, 12.1); ac = source(c, 'split_ac', F.split_ac(MM)); m = 0
    for z in (2.35, 1.9, 1.45):
        for wi, fr in enumerate(frames):
            t = .7
            while t < fr[2] - .6:
                if m < k and not (wi == 2 and abs(t - 15.7) < 1.4 and z < 2.6): field(c, ac, on_wall(fr, t, ZB + z), 'air_conditioner', 'air conditioner', f); m += 1
                t += 1.0
    dc = source(c, 'duct_length', F.duct_length(MM)); fd = files('duct'); per = 12
    for i in range(kd): j, q = divmod(i, per); field(c, dc, T((-23.6 + q * 2.42, 3.8 + j * 1.5, ZB + 3.0)), 'duct', 'length of duct', fd); m += 1
    dh = [source(c, 'dehumidifier_white', F.dehumidifier(MM)), source(c, 'dehumidifier_blue', F.dehumidifier(MM, 'cab_blue')), source(c, 'dehumidifier_black', F.dehumidifier(MM, 'phone_dark'))]; fh = files('dehumidifier')
    for i in range(kh): field(c, dh[(0, 0, 0, 1, 0, 2)[i % 6]], T((-23.4 + i * 1.12, 11.1, ZB)) @ RZ(math.pi + own.uniform(-.15, .15)), 'dehumidifier', 'dehumidifier', fh); m += 1
    c['medium'] = f'{k} air-conditioner heads round the walls, {kd} lengths of duct under the ceiling and {kh} dehumidifiers on the floor: one for each photograph that shows them.'; n['conditioned'] = m
    # the switch room: the grey panels the photographs show on walls, the small boxes on their conduit, and the two sections of switchgear
    c = work('switch_room', 'Load', 'electrical', 'Electrical panels and junction boxes'); k = OBJ['electrical']['photos']; kj = OBJ['junction_box']['photos']; f = files('electrical'); fj = files('junction_box'); m = 0
    sg = source(c, 'switchgear', F.switchgear(MM)); bp = source(c, 'breaker_panel', F.breaker_panel(MM)); jb = source(c, 'junction_box', F.junction_box(MM)); nsg = min(k, round(k * 2 / 25)); frames = wall_frames(13.5, 2.8, 24.7, 12.1)
    sgb = source(c, 'switchgear_blue', F.switchgear(MM, 'cab_blue'))      # two bright blue enamel cabinets in the line-up (EFTA00000448)
    for i in range(nsg): field(c, sgb if nsg >= 4 and abs(i - (nsg - 1) / 2) < 1 else sg, T((18.75 + (i - (nsg - 1) / 2) * .62, 8.0, ZB)) @ RZ(math.pi), 'electrical', 'switchgear', f); m += 1
    at = [(wi, t, z) for wi in (1, 3) for z in (1.1, 1.95) for t in [.5 + q * .62 for q in range(int((frames[wi][2] - 1.7) / .62))]]
    for wi, t, z in at[:k - nsg]: field(c, bp, on_wall(frames[wi], t, ZB + z), 'electrical', 'electrical panel', f); m += 1
    at = [(wi, t, z) for z in (1.5, 2.2, .9) for wi in (0, 2) for t in [.5 + q * .5 for q in range(int((frames[wi][2] - 1.0) / .5))] if not (wi == 2 and abs(t - 5.95) < 1.0)]
    for wi, t, z in at[:kj]: field(c, jb, on_wall(frames[wi], t, ZB + z), 'junction_box', 'junction box', fj); m += 1
    glight(c, (18.75, 4.0, ZB + 2.9), 70, cool, .4); glight(c, (18.75, 8.7, ZB + 2.9), 60, cool, .4)
    c['medium'] = f'{k} electrical panels, two of them sections of switchgear, and {kj} junction boxes on their conduit: one for each photograph that shows them, on the walls.'; n['load'] = m
    # the tank room, under the oval rooms
    c = work('tank_room', 'Reserve', 'tank', 'Tanks and cylinders'); k = OBJ['tank']['photos']; f = files('tank'); tk = {q: source(c, f'tank_{q}', F.tank(MM, q)) for q in F.TANKS}; cx, cy, a, b = 0.0, -9.7, 4.6, 6.1; m = 0
    # The big storage tanks stand round the wall with a gas cylinder in each gap between them; the pressure vessels and water heaters are an island in the
    # middle; the way round is the ring between the two. (Laid in concentric rings, as it was first, the room could be entered and not walked.)
    ea, eb = a - .88, b - .88; fine = [(cx + ea * math.cos(q * math.tau / 2000 + math.pi / 2), cy + eb * math.sin(q * math.tau / 2000 + math.pi / 2)) for q in range(2001)]; acc = [0.0]
    for q in range(2000): acc.append(acc[-1] + math.dist(fine[q], fine[q + 1]))
    cnt = int(acc[-1] / 1.62); ring = []; q = 0
    for i in range(cnt):                                                                   # equal steps of arc, starting half a step from the door
        while acc[q] < (i + .5) * acc[-1] / cnt: q += 1
        x, y = fine[q]
        if abs(x - cx) < 1.5 and y > cy: ring.append(None); continue                       # the doorway
        field(c, tk['storage_black' if i % 3 == 2 else 'storage'], T((x, y, ZB)) @ RZ(own.uniform(0, math.tau)), 'tank', 'storage tank', f); m += 1; ring.append((x, y))
    gas = 0
    for i in range(cnt):
        p0, p1 = ring[i], ring[(i + 1) % cnt]
        if p0 is None or p1 is None or gas >= 14: continue
        dx, dy = (p0[0] + p1[0]) / 2 - cx, (p0[1] + p1[1]) / 2 - cy; g_ = 1 / math.sqrt((dx / (a - .22)) ** 2 + (dy / (b - .22)) ** 2)
        field(c, tk[F.TANKS[3 + gas % 3]], T((cx + dx * g_, cy + dy * g_, ZB)), 'tank', 'gas cylinder', f); m += 1; gas += 1
    ia, ib = a - .88 - .75 - 1.2 - .32, b - .88 - .75 - 1.2 - .32; pitch = .64
    while True:
        pts = [(cx + (ix + (iy % 2) * .5) * pitch, cy + iy * pitch * .866) for ix in range(-8, 9) for iy in range(-8, 9)]; pts = sorted((p_ for p_ in pts if ((p_[0] - cx) / ia) ** 2 + ((p_[1] - cy) / ib) ** 2 <= 1), key=lambda p_: ((p_[0] - cx) / ia) ** 2 + ((p_[1] - cy) / ib) ** 2)
        if len(pts) >= k - m or pitch < .6: break
        pitch -= .01
    mid = ['pressure'] * 4 + ['pressure_grey'] * 3 + ['vertical_grey'] * 3 + ['heater'] * 3 + ['red_legs', 'yellow']     # grey vessels as often as blue; one red on its legs, a yellow
    for x, y in pts[:k - m]: field(c, tk[own.choice(mid)], T((x, y, ZB)) @ RZ(own.uniform(0, math.tau)), 'tank', 'tank', f); m += 1
    glight(c, (0, -9.7, ZB + 2.9), 110, cool, .4); glight(c, (0, -5.5, ZB + 2.9), 50, cool, .4)
    c['medium'] = f'{m} tanks, one for each photograph that shows one: white and black storage tanks round the wall, a gas cylinder between each pair, and blue pressure vessels and white water heaters in the middle.'; n['reserve'] = m; assert m == k, (m, k)
    # the stores: racking, and what is on it; drums by the door
    c = work('stores', 'Stock', 'shelving', 'Shelves'); k = OBJ['shelving']['photos']; f = files('shelving'); bays = math.ceil(k / 5); m = 0
    BAYK = ('white', 'wire', 'white', 'wire', 'pallet', 'white', 'wire', 'steel', 'white', 'pallet_yellow', 'wire', 'white', 'wire', 'pallet', 'white', 'wire', 'white', 'steel', 'wire', 'white')   # white most, chrome wire next, then black racking (orange or yellow), blue
    rk, zs = {}, None
    for q_ in sorted(set(BAYK)): parts_, zs = F.rack_bay(MM, 1.0, kind=q_); rk[q_] = source(c, f'rack_bay_{q_}' if q_ != 'pallet' else 'rack_bay', parts_)
    xs = [-24.1 + i * 1.05 for i in range(8)] + [-13.5 + i * 1.05 for i in range(7)]; slots = []
    def short(n_):       # the last bay has only as many shelves as there are photographs left
        parts, zz = F.rack_bay(MM, 1.0, n=max(2, n_), kind='white'); return source(c, f'rack_bay_white_{n_}', parts), zz[:n_]
    for y, a_, q in [(-11.83, 0.0, 1)] + [(yc + dy, a_, 0) for yc in (-10.2, -8.1, -6.0) for dy, a_ in ((-.27, math.pi), (.27, 0.0))]:
        for x in xs:
            if m >= bays: break
            R_ = T((x, y, ZB)) @ RZ(a_); e, ds = next(f); left = k - len(slots); src, zz = (rk[BAYK[m % len(BAYK)]], zs) if left >= 5 else short(left); twin(c, src, R_, 'shelving', e, ds, 'shelving'); m += 1
            for z in zz: slots.append((R_, z))
    n['stock'] = len(slots); c['medium'] = f'{len(slots)} shelves in {m} bays of racking, one shelf for each photograph that shows shelving.'
    for x in (-20, -10): glight(c, (x, -7.8, ZB + 2.95), 110, cool, .4)
    own.shuffle(slots); it = iter(slots)
    for key, title, kind, said, srcs in (('tools', 'Kit', 'tool box', 'tool boxes, one for each photograph that shows tools', [source(c, f'toolbox_{q}', F.toolbox(MM, q)) for q in ('red', 'drum_yellow', 'phone_dark', 'cab_blue')]),
                                   ('cleaning', 'Solvents', 'cleaner', 'jugs and spray bottles of cleaner, one for each photograph that shows cleaning supplies', [source(c, 'cleaner_jug', F.bottle(MM, 'jug')), source(c, 'cleaner_spray', F.bottle(MM, 'spray'))]),
                                   ('paint', 'Touch-up', 'can of paint', 'cans of paint, one for each photograph that shows paint', [source(c, 'paint_can', F.tin(MM, .085, .19, 'steel', True))])):
        c2 = work('stores', title, key, OBJ[key]['label']); kk = OBJ[key]['photos']; f2 = files(key)
        for _ in range(kk):
            R_, z = next(it); field(c2, own.choice(srcs), R_ @ T((own.uniform(-.3, .3), own.uniform(-.08, .08), z)) @ RZ(own.uniform(-.4, .4)), key, kind, f2)
        c2['medium'] = f'{kk} {said}, on the shelves.'; n[title.lower()] = kk
    c = work('stores', 'Drums', 'barrel', 'Drums'); k = OBJ['barrel']['photos']; f = files('barrel'); dr = [source(c, f'drum_{q}', F.drum(MM, q)) for q in ('plastic_blue', 'red', 'drum_yellow', 'phone_dark')]; m = 0      # blue plastic barrels most of all; red, yellow and black drums
    spots_ = [(x, y, z) for z in (0, .885) for y in (-3.95, -4.56) for x in [-24.3 + i * .62 for i in range(13)] + [-13.6 + i * .62 for i in range(13)]]
    for x, y, z in spots_[:k]: field(c, dr[0] if own.random() < .6 else own.choice(dr), T((x, y, ZB + z)), 'barrel', 'drum', f); m += 1
    c['medium'] = f'{k} drums, one for each photograph that shows barrels or drums, two high along the wall by the door.'; n['drums'] = m
    # the workshop
    c = work('workshop', 'Bench', 'workbench', 'Workbenches'); k = OBJ['workbench']['photos']; f = files('workbench'); wb = source(c, 'workbench', F.workbench(MM)); m = 0
    for j in range(6):
        for x in [6.75 + i * 1.6 for i in range(5)] + [16.85 + i * 1.6 for i in range(5)]:
            if m < k: field(c, wb, T((x, -11.6 + j * 1.4, ZB)) @ RZ(math.pi), 'workbench', 'workbench', f); m += 1
    for x in (10, 20): glight(c, (x, -7.8, ZB + 2.95), 110, cool, .4)
    c['medium'] = f'{k} workbenches, one for each photograph that shows one. A vice on each, and nothing else.'; n['bench'] = m
    return n


ZS = -13.4


def oval_ring(cx, cy, ea, eb, pitch):
    """Points round an ellipse at equal steps of arc, starting half a step from its north end: (x, y, angle that turns a thing's front, its local -y, to the centre)."""
    fine = [(cx + ea * math.cos(q * math.tau / 2000 + math.pi / 2), cy + eb * math.sin(q * math.tau / 2000 + math.pi / 2)) for q in range(2001)]; acc = [0.0]
    for q in range(2000): acc.append(acc[-1] + math.dist(fine[q], fine[q + 1]))
    cnt = int(acc[-1] / pitch); out = []; q = 0
    for i in range(cnt):
        while acc[q] < (i + .5) * acc[-1] / cnt: q += 1
        x, y = fine[q]; d = math.hypot(cx - x, cy - y); out.append((x, y, math.atan2((cx - x) / d, -(cy - y) / d)))
    return out


def sub_floor():
    """Open storage, a floor below the Basement: every kind of thing the search photographs show that had no room upstairs, one for each photograph,
    racked and stacked by the kind of room it came out of. The audit left some sixty kinds counted and standing nowhere; this is where they stand."""
    n = {}; NK = {}; own = random.Random(1313); cool = (.9, .95, 1.0); Z = ZS

    def W(room, key, title, medium):
        c = work(room, title, key, OBJ[key]['label']); k = OBJ[key]['photos']; c['medium'] = medium.format(n=k); n[f'{room}:{key}'] = 0; NK[c.name] = f'{room}:{key}'; return c, k, files(key)

    def mix(c, makers, k):
        """k (source, label) pairs in the makers' proportions, shuffled: makers is [(name, label, parts, weight)]."""
        srcs = [(source(c, name, parts), label, wt) for name, label, parts, wt in makers]; tot = sum(q[2] for q in srcs); seq = []
        for i in range(k):
            t_ = (i + .5) * tot / k; acc = 0
            for s_, lab, wt in srcs:
                acc += wt
                if t_ <= acc: seq.append((s_, lab)); break
        own.shuffle(seq); return seq

    def neutral(c, src, M_, kind='rack'):
        ob = O.place(src, M_, c, dict(efta='', ds='', kind=kind)); ob.hide_render = False; ob.hide_viewport = False; return ob

    def put(c, key, f, sl, M_):
        field(c, sl[0], M_, key, sl[1], f); n[NK[c.name]] += 1

    def grid(c, key, f, seq, cells, stack=1, dz=0.0, up=None, jit=.015, rj=.03, z0=0.0):
        """Fill floor cells (x, y, angle) in order, `stack` things to a cell, each dz above the last; up(j) is an extra turn for level j."""
        i = 0
        for x, y, a in cells:
            for j in range(stack):
                if i >= len(seq): return i
                M_ = T((x + own.uniform(-jit, jit), y + own.uniform(-jit, jit), Z + z0 + j * dz)) @ RZ(a + own.uniform(-rj, rj))
                put(c, key, f, seq[i], M_ @ up(j) if up else M_); i += 1
        assert i >= len(seq), (key, i, len(seq)); return i

    def line(x0, x1, y, pitch, a=0.0, skip=()):
        out = []
        for q in range(int((x1 - x0) / pitch + 1e-6)):
            x = x0 + (q + .5) * pitch
            if not any(abs(x - xc) < hw for xc, hw in skip): out.append((x, y, a))
        return out

    def col(x, y0, y1, pitch, a=0.0, skip=()):
        out = []
        for q in range(int((y1 - y0) / pitch + 1e-6)):
            y = y0 + (q + .5) * pitch
            if not any(abs(y - yc) < hw for yc, hw in skip): out.append((x, y, a))
        return out

    def shelve(c, key, f, seq, bays, zs, per, start=0, rot=.15, depth=.08, lift=0.0):
        """Things on rack shelves: `per` to a shelf, bay after bay. Returns how many of seq are placed."""
        i = start
        for R_ in bays:
            for z in zs:
                for q in range(per):
                    if i >= len(seq): return i
                    put(c, key, f, seq[i], R_ @ T((-.52 + (q + .5) * 1.04 / per, own.uniform(-depth, depth), z + lift)) @ RZ(own.uniform(-rot, rot))); i += 1
        assert i >= len(seq), (key, i, len(seq)); return i

    def lamps(c, x0, x1, y0, y1, w=95):
        nx, ny = max(1, round((x1 - x0) / 6.5)), max(1, round((y1 - y0) / 6.5))
        for i in range(nx):
            for j in range(ny): glight(c, (x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny, Z + 3.0), w, cool, .4)

    flip = lambda j: O.RX(math.pi) if j % 2 else Matrix()
    rack5, zs5 = F.rack_bay(MM, 1.25, .5, 2.4, 5); rack4, zs4 = F.rack_bay(MM, 1.25, .5, 2.4, 4)

    # ---------------------------------------------------------------- the corridor: sofas stood on end, and over them the murals, painted out
    c, k, f = W('s_hall', 'sofa', 'On End', '{n} sofas, one for each photograph that shows one, stood on end down both walls of the corridor, as movers stand them: white, cream, teal, blue, dark leather.')
    seq = mix(c, [(f'sofa_{m_}', 'sofa', ST.sofa(MM, m_), w_) for m_, w_ in (('sofa_white', 9), ('sofa_cream', 5), ('sofa_teal', 4), ('sofa_blue', 2), ('sofa_dark', 3))], k)
    nd, sd = ((10.1, 1.25), (-9.0, 1.45), (18.75, 1.2)), ((-15.0, 1.45), (15.0, 1.45), (0.0, 1.35))
    cells = line(-24.5, 24.5, 1.88, .92, 0.0, nd) + line(-24.5, 24.5, -2.68, .92, math.pi, sd)
    second = line(-24.5, 24.5, .93, .92, 0.0, nd) + line(-24.5, 24.5, -1.73, .92, math.pi, sd); second.sort(key=lambda q: -abs(q[0]))
    assert len(cells) + len(second) >= k
    for i, (x, y, a) in enumerate((cells + second)[:k]): put(c, 'sofa', f, seq[i], T((x, y, Z + 1.0)) @ RZ(a + own.uniform(-.02, .02)) @ T((.43, 0, 0)) @ O.RY(-math.pi / 2))
    lamps(c, -24.7, 24.7, -3.15, 2.35, 70)
    c, k, f = W('s_hall', 'mural', 'Painted Out', '{n} rectangles of fresh paint, one for each photograph that shows a mural, high on the walls of the corridor and the lift lobby. The murals are not shown.')
    patch = source(c, 'paint_patch', ST.paint_patch(MM, 1.45, .95)); fr = wall_frames(-24.7, -3.15, 24.7, 2.35); slots = []
    for wi, doors in ((0, [(x + 24.7, hw + .45) for x, hw in nd]), (2, [(24.7 - x, hw + .45) for x, hw in sd]), (1, []), (3, [])):
        for q in range(int((fr[wi][2] - .5) / 1.6)):
            t_ = .25 + (q + .5) * 1.6
            if not any(abs(t_ - d) < hw for d, hw in doors): slots.append(on_wall(fr[wi], t_, Z + 2.2))
    fl = wall_frames(7.15, 2.8, 13.05, 12.1); slots += [on_wall(fl[wi], .3 + (q + .5) * 1.6, Z + 2.2) for wi in (1, 3) for q in range(5)]                 # the overflow goes over the lobby's signs
    assert len(slots) >= k, (len(slots), k)
    for M_ in slots[:k]: put(c, 'mural', f, (patch, 'where a mural was'), M_)

    # ---------------------------------------------------------------- the lift lobby: carts, lockers, hats, signs
    c, k, f = W('s_landing', 'cart', 'Waiting', '{n} carts, one for each photograph that shows a cart, a hand truck or a dolly: steel and black carts with two shelves, laundry carts with their white bags, grey carts of drawers, a brass bar cart, red hand trucks against the wall, wooden dollies in a stack.')
    floor_n = k - round(k * 3 / 25) - round(k * 3 / 25); nh = round(k * 3 / 25); ndl = k - floor_n - nh
    seq = mix(c, [('cart_utility', 'cart', ST.cart(MM, 'utility'), 12), ('cart_laundry', 'laundry cart', ST.cart(MM, 'laundry'), 4), ('cart_drawers', 'cart of drawers', ST.cart(MM, 'drawers'), 3), ('cart_bar', 'bar cart', ST.cart(MM, 'bar'), 1)], floor_n)
    cells = [(x, y, own.choice((0, math.pi))) for y in [4.6 + r * .52 for r in range(14)] for x in (9.95, 10.77, 11.59, 12.41)]; grid(c, 'cart', f, seq, cells)
    ht = source(c, 'hand_truck', ST.cart(MM, 'hand_truck')); dl = source(c, 'dolly', ST.cart(MM, 'dolly'))
    for i in range(nh): put(c, 'cart', f, (ht, 'hand truck'), on_wall(fl[0], 2.5 + i * .42, Z, .2))
    for i in range(ndl): put(c, 'cart', f, (dl, 'dolly'), T((7.75, 3.3, Z + i * .16)) @ RZ(own.uniform(-.08, .08)))
    lamps(c, 7.15, 13.05, 2.8, 12.1, 80)
    c, k, f = W('s_landing', 'locker', 'Lockers', '{n} lockers, one for each photograph that shows lockers, in one bank: grey steel, white, red with mesh doors, cream. All shut.')
    seq = mix(c, [(f'locker_{m_}', 'locker', ST.locker(MM, m_), w_) for m_, w_ in (('grey', 5), ('white', 3), ('red', 3), ('cream', 2))], k)
    for i in range(k): put(c, 'locker', f, seq[i], T((7.15 + .23, 4.2 + i * .385, Z)) @ RZ(math.pi / 2))
    c, k, f = W('s_landing', 'hat', 'Turnout', '{n} of them, one for each photograph that shows a hat: firefighters\' helmets hung over their yellow coats, baseball caps and straw hats on the lockers.')
    nhel = round(k * 7 / 19); hel = source(c, 'helmet_and_coat', ST.hat(MM, 'helmet')); rail = source(c, 'hook_rail', ST.hook_rail(MM, 3.0)); cap = source(c, 'baseball_cap', ST.hat(MM, 'cap')); straw = source(c, 'straw_hat', ST.hat(MM, 'straw'))
    for i in range(math.ceil(nhel * .5 / 3.0)): neutral(c, rail, on_wall(fl[1], 2.0 + i * 3.0, Z + 1.82), 'hook rail')
    for i in range(nhel): put(c, 'hat', f, (hel, 'firefighter\'s helmet and coat'), on_wall(fl[1], .75 + i * .5, Z + 1.8))
    for i in range(k - nhel): put(c, 'hat', f, ((cap, 'baseball cap') if i % 3 == 0 else (straw, 'straw hat')), T((7.15 + .24, 4.3 + i * .48, Z + 1.8)) @ RZ(own.uniform(0, math.tau)))
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} hats and helmets')
    c, k, f = W('s_landing', 'sign', 'Notices', '{n} signs, one for each photograph that shows a sign on a wall or a door: white plates with black borders, black plates, a few red and white. Most of the photographs do not say what the signs say. These say nothing.')
    seq = mix(c, [('sign_white', 'sign', ST.sign(MM, 'white'), 7), ('sign_black', 'sign', ST.sign(MM, 'black'), 3), ('sign_red', 'sign', ST.sign(MM, 'red'), 2)], k); slots = []
    for wi, gaps in ((0, [(8.2 - 7.15, 1.1)]), (2, [(13.05 - 10.1, 1.05)]), (3, []), (1, [])):
        for z in (2.05, 2.42):
            for q in range(int((fl[wi][2] - .5) / .55)):
                t_ = .25 + (q + .5) * .55
                if not any(abs(t_ - d) < hw for d, hw in gaps): slots.append(on_wall(fl[wi], t_, Z + z + own.uniform(-.03, .03)))
    assert len(slots) >= k, (len(slots), k)
    for i in range(k): put(c, 'sign', f, seq[i], slots[i])

    # ---------------------------------------------------------------- Office Stock
    R0 = ('s_office', -24.7, 2.8, 6.7, 16.5); ax = (-9.0, .95)                                            # the aisle that runs north from the door
    c, k, f = W('s_office', 'desk', 'Desks', '{n} desks, one for each photograph that shows a desk, stacked in twos, the upper one upside down on the lower: dark wood, white, black.')
    seq = mix(c, [(f'desk_{m_}', 'desk', ST.desk(MM, m_), w_) for m_, w_ in (('wood_dark', 6), ('wood_mid', 3), ('lacquer_white', 5), ('lacquer_black', 2))], k)
    cells = [q for y in (4.95, 5.7, 7.5, 8.25, 10.05, 10.8, 12.6, 13.35) for q in line(-23.3, -1.3, y, 1.5, 0.0, [ax])]; grid(c, 'desk', f, seq, cells, 2, 1.52, flip)
    lamps(c, -24.7, 6.7, 2.8, 16.5)
    rk5 = source(c, 'stock_rack_office', rack5); rk4 = source(c, 'stock_rack_office_4', rack4)
    sb = [T((x, 2.8 + .27, Z)) for x, _, _ in line(-24.55, 6.65, 0, 1.3, 0.0, [(-9.0, 1.55)])]; nb = 0                # rack bays along the south wall
    def bays(c_, m, rk=None):
        nonlocal nb
        out = sb[nb:nb + m]; nb += m; assert len(out) == m, ('south wall bays', nb, len(sb))
        for R_ in out: neutral(c_, rk or rk5, R_)
        return out
    c, k, f = W('s_office', 'printer', 'Printers', '{n} printers, one for each photograph that shows one, black and white, on the racks.')
    seq = mix(c, [('printer_black', 'printer', ST.printer(MM, 'lacquer_black'), 7), ('printer_white', 'printer', ST.printer(MM, 'lacquer_white'), 6)], k); shelve(c, 'printer', f, seq, bays(c, math.ceil(k / 10)), zs5, 2, rot=.06)
    c, k, f = W('s_office', 'computer', 'Computers', '{n} computers, one for each photograph that shows one: most are all-in-ones on a foot, silver or black. The screens are off.')
    seq = mix(c, [('computer_silver', 'computer', ST.computer(MM, 'alu'), 6), ('computer_black', 'computer', ST.computer(MM, 'lacquer_black'), 4)], k); shelve(c, 'computer', f, seq, bays(c, math.ceil(k / 8), rk4), zs4, 2, rot=.05)
    c, k, f = W('s_office', 'keyboard', 'Keyboards', '{n} keyboards, one for each photograph that shows one, white and black.')
    seq = mix(c, [('keyboard_white', 'keyboard', ST.keyboard(MM, 'lacquer_white'), 5), ('keyboard_black', 'keyboard', ST.keyboard(MM, 'lacquer_black'), 3)], k); shelve(c, 'keyboard', f, seq, bays(c, math.ceil(k / 15)), zs5, 3, rot=.1)
    c, k, f = W('s_office', 'laptop', 'Laptops', '{n} laptops, one for each photograph that shows one, shut.')
    seq = mix(c, [('laptop_black', 'laptop', ST.laptop(MM, 'lacquer_black'), 3), ('laptop_white', 'laptop', ST.laptop(MM, 'lacquer_white'), 2)], k); shelve(c, 'laptop', f, seq, bays(c, math.ceil(k / 15)), zs5, 3, rot=.15)
    c, k, f = W('s_office', 'calculator', 'Desk Tidy', '{n} of them, one for each photograph that shows pens, scissors, a stapler or a calculator: cups of pens, and calculators.')
    seq = mix(c, [('pen_cup', 'cup of pens', ST.pen_cup(MM, 'pens'), 21), ('calculator', 'calculator', ST.pen_cup(MM, 'calculator'), 4)], k); shelve(c, 'calculator', f, seq, bays(c, math.ceil(k / 40)), zs5, 8, rot=1.0)
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} cups of pens and calculators')
    c, k, f = W('s_office', 'folder', 'Folders', '{n} folders, one for each photograph that shows them: blue, red, manila. Shut.')
    seq = mix(c, [('folder_blue', 'folder', ST.folder(MM, 'cloth_blue'), 2), ('folder_red', 'folder', ST.folder(MM, 'cloth_red'), 1), ('folder_manila', 'folder', ST.folder(MM, 'card'), 3), ('folder_green', 'folder', ST.folder(MM, 'pressboard'), 2), ('folder_kraft', 'folder', ST.folder(MM, 'kraft'), 1), ('envelope_manila', 'envelope', ST.folder(MM, 'envelope'), 1)], k); shelve(c, 'folder', f, seq, bays(c, math.ceil(k / 15)), zs5, 3, rot=.2)
    c, k, f = W('s_office', 'filing', 'Filing', '{n} filing cabinets, one for each photograph that shows one, black and grey steel, along the west wall. The drawers are shut.')
    seq = mix(c, [('filing_black', 'filing cabinet', ST.filing_cabinet(MM, 'lacquer_black'), 8), ('filing_grey', 'filing cabinet', ST.filing_cabinet(MM, 'cab_grey'), 3), ('filing_beige', 'filing cabinet', ST.filing_cabinet(MM, 'beige'), 2), ('filing_silver', 'filing cabinet', ST.filing_cabinet(MM, 'silver'), 1)], k)
    cells = col(-24.7 + .33, 4.6, 16.2, .5, math.pi / 2); cells += line(-24.0, -1.0, 16.5 - .33, .5)[:max(0, k - len(cells))]; grid(c, 'filing', f, seq, cells, rj=0)
    c, k, f = W('s_office', 'bookshelf', 'Shelving', '{n} bookshelves, one for each photograph that shows one, white and wooden, in rows. They are empty: the books are on the Ground Floor, with their spines to the wall.')
    seq = mix(c, [('bookshelf_white', 'bookshelf', ST.bookshelf(MM, 'lacquer_white'), 8), ('bookshelf_wood', 'bookshelf', ST.bookshelf(MM, 'wood_mid'), 5)], k); cells = []
    for x, a in ((0.2, -math.pi / 2), (0.5, math.pi / 2), (2.05, -math.pi / 2), (2.35, math.pi / 2), (3.9, -math.pi / 2), (4.2, math.pi / 2), (6.7 - .16, -math.pi / 2)): cells += col(x, 4.5, 16.3, .92, a)
    cells += line(-18.6, -1.2, 16.5 - .16, .92)
    grid(c, 'bookshelf', f, seq, cells, rj=0, jit=0)
    c, k, f = W('s_office', 'whiteboard', 'Blank', '{n} whiteboards on wooden easels, one for each photograph that shows one. In the photographs they carry diagrams and text; here they are wiped.')
    wb = source(c, 'whiteboard', ST.whiteboard(MM)); grid(c, 'whiteboard', f, [(wb, 'whiteboard')] * k, [(-22.6 + i * 1.6, 15.2, 0.0) for i in range(k)], rj=.1)

    # ---------------------------------------------------------------- Household Stock: bedrooms, laundry, and what was in the gyms
    c, k, f = W('s_bed', 'bed', 'Mattresses', '{n} mattresses, one for each photograph that shows a bed, in stacks of eight along the south wall.')
    mt = source(c, 'mattress', ST.mattress(MM)); cells = line(-24.6, -7.0, -18.95, 1.6) + line(-24.6, -13.4, -16.85, 1.6); grid(c, 'bed', f, [(mt, 'mattress')] * k, cells, 8, .245, rj=.02)
    lamps(c, -24.7, -5.5, -20.0, -3.6)
    c, k, f = W('s_bed', 'vacuum', 'Vacuums', '{n} vacuum cleaners, one for each photograph that shows one: black canisters, orange shop vacuums, red uprights.')
    seq = mix(c, [('vacuum_canister', 'vacuum cleaner', ST.vacuum(MM, 'canister'), 7), ('vacuum_shop', 'shop vacuum', ST.vacuum(MM, 'shop'), 5), ('vacuum_upright', 'vacuum cleaner', ST.vacuum(MM, 'upright'), 2), ('vacuum_stick', 'stick vacuum', ST.vacuum(MM, 'stick'), 3)], k)
    grid(c, 'vacuum', f, seq, [q for y in (-17.4, -16.7, -16.0) for q in line(-12.8, -7.2, y, .56)], rj=.5)
    c, k, f = W('s_bed', 'weights', 'Weights', '{n} of them, one for each photograph that shows weights: racks of dumbbells, and stacks of plates.')
    seq = mix(c, [('dumbbell_rack', 'rack of dumbbells', ST.weights(MM, 'rack'), 7), ('weight_plates', 'stack of weight plates', ST.weights(MM, 'plates'), 6)], k); grid(c, 'weights', f, seq, line(-24.2, -24.2 + k * 1.02, -14.6, 1.02), rj=.04)
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} racks and stacks')
    xb = -24.2 + k * 1.02 + .5
    c, k, f = W('s_bed', 'bicycle', 'Stationary', '{n} exercise bikes, one for each photograph that calls one a bicycle. Both are the kind that go nowhere.')
    bk = source(c, 'spin_bike', F.exercise_bike(MM, 'spin')); grid(c, 'bicycle', f, [(bk, 'exercise bike')] * k, line(xb, xb + k * 1.2, -14.6, 1.2, math.pi / 2))
    c, k, f = W('s_bed', 'crate', 'Crates', '{n} crates, one for each photograph that shows one: wooden, and red and blue plastic, stacked.')
    kp = round(k * .4); ks = k - kp      # large plywood shipping crates (EFTA00002395, 2453, 2976, 2249), stacked three high, their long side across the aisle; then the small crates
    seqp = mix(c, [('crate_plywood', 'plywood crate', ST.crate(MM, 'plywood'), 1)], kp); xp = -24.2 + math.ceil(kp / 3) * .8
    grid(c, 'crate', f, seqp, line(-24.2, xp, -13.3, .8), 3, .725, rj=.02)
    seq = mix(c, [('crate_wood', 'wooden crate', ST.crate(MM, 'wood'), 5), ('crate_red', 'milk crate', ST.crate(MM, 'red'), 4), ('crate_blue', 'milk crate', ST.crate(MM, 'blue'), 3), ('crate_black', 'milk crate', ST.crate(MM, 'black'), 1)], ks); seq.sort(key=lambda q: q[1])
    grid(c, 'crate', f, seq, line(xp + .1, xp + .1 + math.ceil(ks / 3) * .75, -13.3, .75), 3, .345, rj=.08); x_ = xp + .1 + math.ceil(ks / 3) * .75 + .4
    c, k, f = W('s_bed', 'cooler', 'Coolers', '{n} coolers, one for each photograph that shows one: orange, red, blue, grey.')
    seq = mix(c, [(f'cooler_{m_}', 'cooler', ST.cooler(MM, m_), 1) for m_ in ('plastic_orange', 'plastic_red', 'plastic_blue', 'cab_grey')], k); grid(c, 'cooler', f, seq, line(x_, x_ + math.ceil(k / 2) * .75, -13.3, .75), 2, .375, rj=.08); x_ += math.ceil(k / 2) * .75 + .5
    c, k, f = W('s_bed', 'yoga', 'Mats and Balls', '{n} of them, one for each photograph that shows them: blue exercise balls, and mats rolled and stood on end.')
    seq = mix(c, [('exercise_ball', 'exercise ball', ST.yoga(MM, 'ball'), 5), ('exercise_mat', 'rolled mat', ST.yoga(MM, 'mat'), 6)], k); grid(c, 'yoga', f, seq, line(x_, x_ + k * .5, -13.3, .5))
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} balls and mats')
    c, k, f = W('s_bed', 'dresser', 'Dressers', '{n} dressers, one for each photograph that shows one, stacked in twos: dark wood, white, grey.')
    seq = mix(c, [(f'dresser_{m_}', 'dresser', ST.dresser(MM, m_), w_) for m_, w_ in (('wood_dark', 7), ('wood_mid', 5), ('lacquer_white', 6), ('cab_grey', 2))], k)
    cells = line(-24.3, -7.5, -11.35, 1.2) + line(-24.3, -7.5, -10.85, 1.2, math.pi) + line(-24.3, -15.9, -8.8, 1.2); grid(c, 'dresser', f, seq, cells, 2, .89, rj=.02)
    c, k, f = W('s_bed', 'nightstand', 'Nightstands', '{n} nightstands, one for each photograph that shows one, stacked in twos.')
    seq = mix(c, [(f'nightstand_{m_}', 'nightstand', ST.nightstand(MM, m_), w_) for m_, w_ in (('wood_dark', 6), ('wood_mid', 4), ('lacquer_white', 2))], k)
    grid(c, 'nightstand', f, seq, line(-15.2, -7.2, -8.8, .56) + line(-12.0, -6.9, -6.8, .56), 2, .61, rj=.03)
    rkb = source(c, 'stock_rack_bed', rack5); bb = [T((x, -6.8, Z)) for x in [-23.65 + i * 1.3 for i in range(6)] + [-13.1]]
    c, k, f = W('s_bed', 'bedding', 'Linen', '{n} sets of bedding, one for each photograph that shows linens, a blanket or a duvet, folded on the racks. Nearly all of it is white.')
    for R_ in bb[:math.ceil(k / 20)]: neutral(c, rkb, R_)
    seq = mix(c, [('bedding_white', 'folded bedding', ST.bedding(MM, 'cloth_white'), 22), ('bedding_dark', 'folded bedding', ST.bedding(MM, 'cloth_navy'), 1), ('throw_fur', 'fur throw', ST.bedding(MM, 'fur'), 1),
                  ('throw_plaid', 'plaid throw', ST.bedding(MM, 'plaid'), .6), ('moving_blanket', 'moving blanket', ST.bedding(MM, 'moving'), .6)], k)
    half = (k + 1) // 2; shelve(c, 'bedding', f, seq[:half], bb, zs5, 2, rot=.05); shelve(c, 'bedding', f, seq[half:], bb, zs5, 2, rot=.05, lift=.142)
    c, k, f = W('s_bed', 'laundry_basket', 'Baskets', '{n} baskets, one for each photograph that shows one: woven baskets with handles, nested; white plastic ones; hampers with their lids on.')
    nw, ns_, nh_ = round(k * .3), round(k * .3), round(k * .2); nq = k - nw - ns_ - nh_; ec = col(-5.5 - .32, -19.6, -4.4, .54)     # square rattan hampers and handled baskets most, then round lidded hampers and white plastic
    bw, bp, bh, bs = source(c, 'basket_woven', ST.basket(MM, 'woven')), source(c, 'basket_plastic', ST.basket(MM, 'plastic')), source(c, 'hamper', ST.basket(MM, 'hamper')), source(c, 'hamper_square', ST.basket(MM, 'square'))
    a_ = math.ceil(nw / 5); b_ = math.ceil(nq / 8); s_ = math.ceil(ns_ / 3); grid(c, 'laundry_basket', f, [(bw, 'woven basket')] * nw, ec[:a_], 5, .1, rj=.5); grid(c, 'laundry_basket', f, [(bp, 'laundry basket')] * nq, ec[a_:a_ + b_], 8, .06, rj=.5)
    grid(c, 'laundry_basket', f, [(bs, 'square hamper')] * ns_, ec[a_ + b_:a_ + b_ + s_], 3, .401, rj=.04); grid(c, 'laundry_basket', f, [(bh, 'hamper')] * nh_, ec[a_ + b_ + s_:], 2, .735, rj=.3)
    c, k, f = W('s_bed', 'iron', 'Pressing', '{n} of them, one for each photograph that shows an ironing board or a steamer: boards folded against the wall, and garment steamers.')
    fb = wall_frames(-24.7, -20.0, -5.5, -3.6); nst = round(k * 2 / 18); ib = source(c, 'ironing_board', ST.ironing_board(MM)); ig = source(c, 'ironing_board_grey', ST.ironing_board(MM, 'cloth_grey')); stm = source(c, 'steamer', ST.steamer(MM))
    for i in range(k - nst): put(c, 'iron', f, ((ib, 'ironing board') if i % 3 == 0 else (ig, 'ironing board')), on_wall(fb[0], .6 + i * .5, Z))
    for i in range(nst): put(c, 'iron', f, (stm, 'garment steamer'), T((-24.2, -5.0 - i * .6, Z)) @ RZ(math.pi / 2))
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} boards and steamers')
    c, k, f = W('s_bed', 'robe', 'Robes', '{n} bathrobes, one for each photograph that shows one, on a rail: white, a few dark, a few blue. Nobody is in them.')
    seq = mix(c, [(f'robe_{m_}', 'bathrobe', O.garment(MM, 'robe', m_), w_) for m_, w_ in (('cloth_white', 19), ('robe_navy', 3), ('cloth_navy', 1), ('cloth_blue', 2))], k); L_ = k * .25 + .4
    neutral(c, source(c, 'robe_rail', O.garment_rail(MM, L_, (1.78,), 1.92)), T((-13.3 + L_ / 2, -4.3, Z)) @ RZ(math.pi / 2), 'rail')
    for i in range(k): put(c, 'robe', f, seq[i], T((-13.1 + (i + .5) * .25, -4.3, Z + 1.78 - .012)) @ RZ(math.pi / 2 + own.uniform(-.12, .12)))

    # ---------------------------------------------------------------- Kitchen and Bath Stock
    c, k, f = W('s_kitchen', 'sink', 'Basins', '{n} sinks, one for each photograph that shows one: stainless bowls out of their counters, nested in stacks; white basins on pedestals, in ranks; vanities and marble washstands, in rows. All of them face the door.')
    ns_, nv = round(k * .4), round(k * .25); npd = k - ns_ - nv
    st = source(c, 'sink_steel', ST.sink(MM, 'steel')); pd = source(c, 'sink_pedestal', ST.sink(MM, 'pedestal')); vn = source(c, 'sink_vanity', ST.sink(MM, 'vanity'))
    grid(c, 'sink', f, [(st, 'stainless sink')] * ns_, line(5.9, 5.9 + math.ceil(ns_ / 8) * .9, -19.65, .9), 8, .05, rj=.02)
    grid(c, 'sink', f, [(pd, 'basin on a pedestal')] * npd, [q for y in [-14.5 + r * .62 for r in range(6)] for q in line(6.1, 13.94, y, .56, math.pi)], rj=.02)
    vcells = [q for y in [-14.4 + r * 1.2 for r in range(6)] for q in line(15.9, 24.3, y, .84, math.pi)]; grid(c, 'sink', f, [(vn, 'vanity')] * nv, vcells, rj=0, jit=0)
    lamps(c, 5.5, 24.7, -20.0, -3.6)
    c, k, f = W('s_kitchen', 'rifle', 'On the Vanity', 'A black handgun lying on a vanity, as one photograph shows it among the toiletries.')
    put(c, 'rifle', f, (source(c, 'handgun', ST.handgun(MM)), 'handgun'), T((vcells[4][0] + .2, vcells[4][1] + .1, Z + .84)) @ RZ(.5))
    c, k, f = W('s_kitchen', 'hairdryer', 'Left Out', 'A hairdryer on a vanity, as one photograph shows it.')
    put(c, 'hairdryer', f, (source(c, 'hairdryer', ST.hairdryer(MM)), 'hairdryer'), T((vcells[17][0] - .2, vcells[17][1] + .1, Z + .84)) @ RZ(2.0))
    c, k, f = W('s_kitchen', 'dining_table', 'Tables', '{n} dining tables, one for each photograph that shows one, stacked in twos, the upper one upside down.')
    seq = mix(c, [('dining_glass', 'dining table', ST.dining_table(MM, 'glass'), 15), ('dining_dark', 'dining table', ST.dining_table(MM, 'wood_dark'), 4), ('dining_teak', 'dining table', ST.dining_table(MM, 'teak'), 2),
                  ('dining_wicker', 'dining table', ST.dining_table(MM, 'wicker'), 2), ('dining_white', 'dining table', ST.dining_table(MM, 'lacquer_white'), 2)], k)      # glass on chrome most of all, as the descriptions have it
    grid(c, 'dining_table', f, seq, line(6.5, 18.0, -17.9, 2.3) + line(6.5, 18.0, -16.9, 2.3), 2, 1.52, flip, rj=.01)
    rkk = source(c, 'stock_rack_kitchen', rack5); kb = [T((17.85 + i * 1.3, -20.0 + .27, Z)) for i in range(5)] + [T((20.9 + i * 1.3, -3.6 - .27, Z)) for i in range(3)]
    for R_ in kb: neutral(c, rkk, R_)
    c, k, f = W('s_kitchen', 'microwave', 'Microwaves', '{n} microwave ovens, one for each photograph that shows one: stainless, white, black.')
    seq = mix(c, [(f'microwave_{m_}', 'microwave oven', ST.microwave(MM, m_), w_) for m_, w_ in (('stainless', 6), ('lacquer_white', 4), ('lacquer_black', 4))], k); shelve(c, 'microwave', f, seq, kb[:5], zs5, 2, rot=.04)
    c, k, f = W('s_kitchen', 'coffee_maker', 'Counter Top', '{n} of them, one for each photograph that shows a coffee maker, a toaster or a kettle.')
    seq = mix(c, [('coffee_maker', 'coffee maker', ST.small_appliance(MM, 'coffee'), 12), ('toaster', 'toaster', ST.small_appliance(MM, 'toaster'), 6), ('kettle', 'kettle', ST.small_appliance(MM, 'kettle'), 4), ('toaster_oven', 'toaster oven', ST.small_appliance(MM, 'toaster_oven'), 6), ('espresso_machine', 'espresso machine', ST.small_appliance(MM, 'espresso'), 3)], k); shelve(c, 'coffee_maker', f, seq, kb[5:7], zs5, 5, rot=.3)
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} coffee makers, toasters and kettles')
    c, k, f = W('s_kitchen', 'wine', 'Cellar', '{n} wine racks with their bottles and a decanter, one for each photograph that shows wine.')
    wr = source(c, 'wine_rack', ST.wine_rack(MM)); shelve(c, 'wine', f, [(wr, 'wine rack')] * k, kb[7:], zs5[:4], 2, rot=.03)
    c, k, f = W('s_kitchen', 'oven', 'Ranges', '{n} ranges and ovens, one for each photograph that shows one: stainless steel, a few black, one white. Back to back, doors shut.')
    seq = mix(c, [(f'range_{m_}', 'range', ST.kitchen_range(MM, m_), w_) for m_, w_ in (('stainless', 10), ('lacquer_black', 3), ('lacquer_white', 1))], k)
    grid(c, 'oven', f, seq, line(5.9, 15.02, -9.95, .76) + line(5.9, 15.02, -9.27, .76, math.pi) + line(5.9, 15.02, -7.75, .76) + line(5.9, 15.02, -7.07, .76, math.pi), rj=0, jit=0)
    c, k, f = W('s_kitchen', 'dishwasher', 'Dishwashers', '{n} dishwashers, one for each photograph that shows one, stainless and white, doors shut.')
    seq = mix(c, [('dishwasher_steel', 'dishwasher', ST.dishwasher(MM, 'stainless'), 8), ('dishwasher_white', 'dishwasher', ST.dishwasher(MM, 'lacquer_white'), 7)], k)
    grid(c, 'dishwasher', f, seq, line(6.0, 13.7, -3.6 - .32, .64) + line(6.0, 14.34, -5.6, .64, math.pi) + line(16.2, 20.1, -3.6 - .32, .64), rj=0, jit=0)
    c, k, f = W('s_kitchen', 'shower', 'Enclosures', '{n} glass shower doors in chrome frames, one for each photograph that shows a shower, leaning on two timber frames.')
    sd_ = source(c, 'shower_door', ST.shower_door(MM)); gr = source(c, 'glass_rack', ST.glass_rack(MM)); per = math.ceil(k / 4); q = 0
    for cx_ in (18.0, 21.6):
        neutral(c, gr, T((cx_, -6.2, Z)), 'timber frame')
        for side in (-1, 1):
            for j in range(per):
                if q >= k: break
                put(c, 'shower', f, (sd_, 'shower door'), T((cx_ + own.uniform(-.5, .5), -6.2 + side * (.47 + j * .028), Z + .06)) @ O.RX(side * math.radians(11.5 - j * .1))); q += 1

    # ---------------------------------------------------------------- Sitting Room Stock
    c, k, f = W('s_sitting', 'fireplace', 'Chimneypieces', '{n} chimneypieces, one for each photograph that shows a fireplace, off their walls and leaning against these: white marble, dark wood, stone.')
    seq = mix(c, [(f'mantel_{m_}', 'chimneypiece', ST.mantel(MM, m_), w_) for m_, w_ in (('marble_white', 5), ('wood_dark', 3), ('stone_fire', 2))], k); fs = wall_frames(13.5, 2.8, 24.7, 16.5); q = 0
    for layer in range(4):
        for wi, t0, t1 in ((3, 1.2, 13.4), (0, .7, 10.5), (1, .3, 12.5)):
            for j in range(int((t1 - t0) / 1.8)):
                if q >= k: break
                put(c, 'fireplace', f, seq[q], on_wall(fs[wi], t0 + (j + .5) * 1.8 + own.uniform(-.05, .05), Z, .12 + layer * .25) @ O.RX(math.radians(-5))); q += 1
    assert q == k, (q, k); lamps(c, 13.5, 24.7, 2.8, 16.5)
    c, k, f = W('s_sitting', 'guitar', 'Wall Hung', '{n} guitars, one for each photograph that shows one. In the photographs they hang on walls; here they hang on this one.')
    gt = source(c, 'guitar', ST.guitar(MM))
    for i in range(k): put(c, 'guitar', f, (gt, 'guitar'), on_wall(fs[0], 1.0 + i * 1.3, Z + 2.25))
    rks = source(c, 'stock_rack_sitting', rack5); sbays = [T((x, 2.8 + .27, Z)) for x in (14.55, 15.85, 17.15, 20.35, 21.65, 22.95)]
    for R_ in sbays[:5]: neutral(c, rks, R_)
    c, k, f = W('s_sitting', 'vase', 'Vases', '{n} vases, one for each photograph that shows one: dark, blue, red, glass, white urns. Empty.')
    seq = mix(c, [(f'vase_{q_}', 'vase', ST.vase(MM, q_), w_) for q_, w_ in (('dark', 6), ('blue', 4), ('red', 3), ('glass', 3), ('urn', 4))], k); shelve(c, 'vase', f, seq, sbays[:3], zs5, 5, rot=1.0)
    c, k, f = W('s_sitting', 'candle', 'Candles', '{n} of them, one for each photograph that shows candles: brass candelabra, white candles in glass, black lanterns. None is lit.')
    seq = mix(c, [('candelabra', 'candelabra', ST.candle(MM, 'candelabra'), 4), ('candle_jar', 'candle', ST.candle(MM, 'jar'), 7), ('candle_pillar', 'candle', ST.candle(MM, 'pillar'), 3), ('candle_sconce', 'wall sconce', ST.candle(MM, 'sconce'), 4), ('lantern', 'lantern', ST.candle(MM, 'lantern'), 2)], k); shelve(c, 'candle', f, seq, sbays[3:5], zs5, 5, rot=.6)
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} candelabra, candles and lanterns')
    c, k, f = W('s_sitting', 'coffee_table', 'Low Tables', '{n} coffee tables, one for each photograph that shows one, stacked in threes: wood, dark wood, glass on chrome, wicker.')
    seq = mix(c, [(f'coffee_table_{q_}', 'coffee table', ST.coffee_table(MM, q_), w_) for q_, w_ in (('wood', 2), ('dark', 1), ('glass', 3), ('slab', 2), ('octagon', 1), ('gold', 1), ('wicker', 2))], k)
    grid(c, 'coffee_table', f, seq, [(x, 4.75 + r * .7, 0.0) for r in range(11) for x in (15.75, 17.05)], 3, .425, rj=.04)
    c, k, f = W('s_sitting', 'ottoman', 'Footstools', '{n} ottomans, one for each photograph that shows one, stacked: long deep-red buttoned leather and blue striped with a fringe, five high; dark leather, carved footstools in green, blue, white, wicker, in threes.')
    nl_ = max(k - 36, min(20, round(k * .32))); long_ = mix(c, [('ottoman_red_tufted', 'ottoman', ST.ottoman(MM, 'red_tufted'), 9), ('ottoman_blue_stripe', 'ottoman', ST.ottoman(MM, 'blue_stripe'), 7)], nl_)      # the long ones take two cells, up to five high
    seq = mix(c, [(f'ottoman_{m_}', 'ottoman', ST.ottoman(MM, m_), w_) for m_, w_ in (('sofa_dark', 10), ('footstool', 6), ('sofa_blue', 4), ('sofa_white', 3), ('wicker', 3))], k - nl_)
    grid(c, 'ottoman', f, long_, [(15.4 + .29 + i * 1.16, 12.7 + r * .62, 0.0) for r in range(2) for i in range(2)], 5, .405, rj=.02)
    grid(c, 'ottoman', f, seq, [(15.4 + 4 * .58, 12.7 + r * .62, 0.0) for r in range(2)] + [(15.4 + i * .58, 12.7 + r * .62, 0.0) for r in range(2, 4) for i in range(5)], 3, .405, rj=.06)
    c, k, f = W('s_sitting', 'side_table', 'Side Tables', '{n} side tables, one for each photograph that shows one, stacked in threes: white, wooden, dark.')
    seq = mix(c, [(f'side_table_{m_}', 'side table', ST.side_table(MM, m_), w_) for m_, w_ in (('lacquer_white', 6), ('wood_mid', 6), ('wood_dark', 3))], k)
    grid(c, 'side_table', f, seq, [(19.7 + i * .58, 4.75 + r * .6, 0.0) for r in range(5) for i in range(6)], 3, .556, rj=.3)
    c, k, f = W('s_sitting', 'chess', 'Set Up', '{n} chessboards, one for each photograph that shows one, each on its small table with the pieces set up for a game. Nobody has moved.')
    ch = source(c, 'chess_table', ST.chess_table(MM)); grid(c, 'chess', f, [(ch, 'chess set on a table')] * k, [(19.8 + i * .74, 8.15 + r * .78, 0.0) for r in range(3) for i in range(5)], rj=0)
    c, k, f = W('s_sitting', 'gong', 'Gongs', '{n} gongs, one for each photograph that shows one, each hung by a rope in its wooden stand.')
    gg = source(c, 'gong', ST.gong(MM)); grid(c, 'gong', f, [(gg, 'gong')] * k, [(19.95 + i * 1.3, 10.7 + r * .75, 0.0) for r in range(3) for i in range(3)], rj=.03)
    c, k, f = W('s_sitting', 'speaker', 'Speakers', '{n} speakers, one for each photograph that shows them: black cabinets stacked in threes, one with an orange cone, and soundbars in a pile.')
    nbar = round(k * 3 / 25); ntw = round(k * 2 / 25); seq = mix(c, [('speaker_cabinet', 'speaker', ST.speaker(MM, 'cabinet'), 20), ('speaker_orange', 'subwoofer', ST.speaker(MM, 'orange'), 1)], k - nbar - ntw)
    stw = source(c, 'speaker_tower', ST.speaker(MM, 'tower')); grid(c, 'speaker', f, [(stw, 'floor-standing speaker')] * ntw, [(19.6 + i * .42, 14.5, 0.0) for i in range(9) if abs(19.6 + i * .42 - 21.2) > .6], rj=.05)
    grid(c, 'speaker', f, seq, [(19.6 + i * .42, 13.2 + r * .5, 0.0) for r in range(2) for i in range(9)], 3, .505, rj=.05); sbar = source(c, 'soundbar', ST.speaker(MM, 'bar'))
    grid(c, 'speaker', f, [(sbar, 'soundbar')] * nbar, [(21.2, 14.5, 0.0)], nbar, .08, rj=.2)

    # ---------------------------------------------------------------- Sundries: the oval room
    cx, cy, a, b = 0.0, -9.7, 4.6, 6.1
    c, k, f = W('s_sundry', 'storage_bin', 'Bins', '{n} plastic storage bins, one for each photograph that shows them, stacked in fours round the wall: black with yellow lids, clear, white. The lids are on.')
    seq = mix(c, [(f'storage_bin_{q_}', 'storage bin', ST.storage_bin(MM, q_), w_) for q_, w_ in (('black', 7), ('clear', 9), ('white', 4))], k)
    ring = [q for q in oval_ring(cx, cy, a - .42, b - .42, .9) if not (abs(q[0] - cx) < 1.5 and q[1] > cy)]; need = math.ceil(k / 4); assert len(ring) >= need + 1, (len(ring), need)
    grid(c, 'storage_bin', f, seq, ring[1:need + 1], 4, .357, rj=.03)
    glight(c, (0, -9.7, Z + 3.0), 110, cool, .4); glight(c, (0, -5.8, Z + 3.0), 50, cool, .4); glight(c, (0, -13.4, Z + 3.0), 50, cool, .4)
    c, k, f = W('s_sundry', 'stretcher', 'Folded', 'A stretcher, folded, against the wall by the door, as one photograph shows it.')
    x, y, an = ring[0]; d_ = math.hypot(cx - x, cy - y); put(c, 'stretcher', f, (source(c, 'stretcher', ST.stretcher(MM)), 'stretcher'), T((x - (cx - x) / d_ * .3, y - (cy - y) / d_ * .3, Z)) @ RZ(an))
    c, k, f = W('s_sundry', 'intercom', 'Armed', '{n} keypads, one for each photograph that shows an alarm panel or a keypad lock, on the wall either side of the door.')
    kp = source(c, 'keypad', ST.keypad(MM))
    for i, u in enumerate([math.pi / 2 - .42, math.pi / 2 + .42][:k]):
        x, y = cx + (a - .02) * math.cos(u), cy + (b - .02) * math.sin(u); d_ = math.hypot(cx - x, cy - y); put(c, 'intercom', f, (kp, 'keypad'), T((x, y, Z + 1.35)) @ RZ(math.atan2((cx - x) / d_, -(cy - y) / d_)))
    c, k, f = W('s_sundry', 'dental_chair', 'Recline', '{n} dental chairs, one for each photograph that shows one, in two rows, their feet to the aisle and their lamps on: white, grey, orange, tan.')
    seq = mix(c, [(f'stock_dental_chair_{m_}', 'dental chair', O.dental_chair(MM, m_, 'grey_enamel', wheels=True), w_) for m_, w_ in (('vinyl_orange', 5), ('vinyl_yellow', 3), ('vinyl_white', 2))], k)      # orange, yellow, white, as the descriptions count them; grey bases
    for i in range(k): side = -1 if i % 2 else 1; put(c, 'dental_chair', f, seq[i], T((side * 1.8, cy + 2.3 - (i // 2) * 1.25, Z)) @ RZ(-side * math.pi / 2))
    rko = source(c, 'stock_rack_sundry', rack5); Rr = T((cx, cy - 4.3, Z)); neutral(c, rko, Rr)
    c, k, f = W('s_sundry', 'binoculars', 'Lookout', '{n} of them, one for each photograph that shows binoculars or a telescope: black binoculars on the rack, brass telescopes on tripods beside it.')
    nt = round(k * 3 / 15); bn = source(c, 'binoculars', ST.binoculars(MM)); tl = source(c, 'telescope', ST.binoculars(MM, 'telescope')); shelve(c, 'binoculars', f, [(bn, 'binoculars')] * (k - nt), [Rr], zs5[2:], 4, rot=.6)
    for i in range(nt): put(c, 'binoculars', f, (tl, 'telescope'), T((cx + (-1.15, 1.15, -1.7, 1.7)[i % 4], cy - 4.25, Z)) @ RZ(i * 2.1))
    c['medium'] = c['medium'].replace(f'{k} of them', f'{k} binoculars and telescopes')
    c, k, f = W('s_sundry', 'toy', 'Soft Toy', '{n} toys, one for each photograph that shows one: a stuffed lion sitting on a gold tissue box, as four photographs show it on a dresser; and a pink feather on a stick.')
    seq = mix(c, [('toy_lion', 'stuffed lion on a tissue box', ST.toy(MM, 'lion'), 5), ('toy_feather', 'feather toy', ST.toy(MM, 'feather'), 2)], k); shelve(c, 'toy', f, seq, [Rr], zs5[1:2], 7, rot=.3)
    c, k, f = W('s_sundry', 'lotion', 'Lotion', '{n} bottles of lotion, one for each photograph that names one.')
    lo = source(c, 'stock_lotion', F.bottle(MM, 'lotion')); shelve(c, 'lotion', f, [(lo, 'bottle of lotion')] * k, [Rr], zs5[0:1], max(1, k), rot=.5)
    bad = {q: v for q, v in n.items() if v != OBJ[q.split(':')[1]]['photos']}; assert not bad, bad
    return sum(n.values())



counts = dict(egress=center_hall_egress(), likenesses=center_hall_frames(), watching=map_room_watching(), exhibits=dip_room_exhibits(), spines=china_room_spines(), camera=theater_in_camera(), wardrobe=vermeil_wardrobe(), doctor=doctor_tableaux(), press=press_room_index(), verso=roosevelt_verso(), quorum=cabinet_chairs(), released=oval_office_pages(), hall=west_wing_hall(), site=east_wing_site(), cold=kitchen_cold(), facilities=bath_facilities(), **second_floor(), **third_floor(), **basement(), **last_plots(), service=pantry_service(), luggage=grand_stair_luggage(), hours=blue_room_hours(), beds=state_dining_beds(), library=family_dining_library(), octagon=green_room_octagon(), phones=cross_hall_phones(), boxes=entrance_boxes(), hung=east_room_hanging(), operatory=red_room_operatory(), open_storage=sub_floor())
print('PLACED', counts)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'state_floor_works.blend'))

sc = bpy.context.scene; sc.cycles.samples = 96; sc.view_settings.exposure = .25
VIEWS = dict(
    uw1=((18.75, 3.3, ZG + 1.6), (18.2, 9, ZG + 1.0), 16), uw2=((16.85, 4.2, ZG + 1.55), (16.85, 10, ZG + 1.0), 20), uw3=((21.35, 10.9, ZG + 1.55), (20.7, 6, ZG + 1.15), 28), uw4=((23.0, 3.6, ZG + 1.6), (15, 3.0, ZG + .9), 20),
    hold_please=((-11.6, -2.2, .6), (9, -.1, .4), 20), release=((.9, 2.6, 1.6), (-3.2, 10.5, 2.9), 17), sitting=((14.6, -10.9, 1.6), (20.5, 3.0, 3.2), 15), sitting2=((23.6, 10.6, 1.5), (16.8, -2, 3.0), 15), operatory=((-9.0, -3.9, 1.6), (-8.95, -8.4, 1.25), 17), operatory2=((-6.0, -4.1, 1.6), (-10.2, -9.0, 1.2), 17), masks=((-9.4, -7.2, 1.6), (-5.5, -5.9, 2.1), 20), octagon=((9.3, -4.0, 1.6), (9.25, -8.6, 1.2), 17), beds=((-13.3, -2.0, 1.6), (-22, -9.5, .8), 15), hours=((0, -4.3, 1.6), (0, -10.5, .7), 15), luggage=((7.6, 11.4, 1.6), (11.6, 5.0, -1.0), 14), egress=((-23.5, -.4, -3.3), (10, -.4, -3.0), 16), watching=((-6.3, -4.4, -3.3), (-11.5, -9.5, -3.4), 15), exhibits=((0, -4.4, -3.3), (0, -11, -4.2), 15), spines=((9.0, -4.4, -3.3), (9.0, -12, -3.6), 16), camera=((26.0, .6, -3.3), (36.9, -1.2, -3.0), 14), wardrobe=((18.75, -4.2, -3.3), (18.9, -12, -3.9), 14), likenesses=((14.0, -.6, -3.3), (30, 2.2, -3.2), 16), press=((-26.3, 2.6, -3.3), (-46, -2.5, -3.9), 15), verso=((-57.5, 2.0, -3.3), (-58.5, 9, -4.0), 14), quorum=((-55.0, -2.4, -3.3), (-55.5, -9, -4.2), 14), released=((-66.8, -2.6, -3.3), (-66.8, -9, -4.7), 14), site=((38.3, 2.85, -3.3), (58, -4, -2.0), 14), hall=((-49.0, -.2, -3.3), (-70, -.2, -3.2), 16), cold=((-18.75, 3.4, -3.3), (-14, 9, -4.2), 14), oncall=((-23.5, .1, 8.2), (20, .1, 7.6), 16), privacy=((-18.75, -3.2, 8.2), (-18.75, -9, 8.0), 14), service=((-7.7, 4.4, 1.62), (-13, 6.0, 1.2), 15), soft=((-18.75, 3.3, 8.2), (-18.5, 9, 6.8), 14), wraps=((18.75, 3.3, -3.3), (19, 9, -3.7), 14), consideration=((7.2, 3.3, -3.3), (7.2, 8, -4.1), 14), recital=((0, -3.3, 8.2), (0, -9, 7.2), 14), spheres=((9.0, -3.3, 8.2), (9, -9, 7.0), 14), kennel=((18.75, -3.3, 8.2), (18.5, -9, 7.2), 14), fitting=((-9.0, -3.3, 8.2), (-9, -10, 6.9), 14), drawn=((18.75, 3.4, 8.2), (19, 9, 7.0), 14), pace=((-3.0, 3.4, 8.2), (-3, 10, 7.4), 14), facilities=((-1.8, 3.3, -3.3), (-1.5, 9, -4.3), 14), appointment=((-19.3, -5.0, -3.3), (-23.2, -8.6, -4.1), 15), closet=((-18.6, -7.0, -3.3), (-15.2, -11.0, -4.2), 15), library=((-17.2, 4.2, 1.6), (-21.2, 8.6, 1.2), 16), octagon2=((6.6, -5.6, 1.6), (10.2, -9.2, 1.2), 18),
)
if '--draft' in argv: sc.cycles.samples = 20; sc.render.resolution_x, sc.render.resolution_y = 640, 400
if '--render' in argv:
    for name in argv[argv.index('--render') + 1:]:
        loc, look, lens = VIEWS[name]
        cam = bpy.data.cameras.new(name); cam.lens = lens; cam.clip_start = .05; ob = bpy.data.objects.new('cam_' + name, cam); sc.collection.objects.link(ob)
        ob.location = loc; ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob
        sc.render.filepath = str(OUT / f'work_{name}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
