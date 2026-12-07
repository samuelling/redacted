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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Matrix, Vector

import kit as K
import objects as O

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MANIFEST, MODELS = Path(argv[0]), json.load(open(argv[1])), Path(argv[2])
bpy.ops.wm.open_mainfile(filepath=str(OUT / 'state_floor.blend'))
K._MATS.update({m.name: m for m in bpy.data.materials})
rnd = random.Random(7); T = Matrix.Translation; RZ = O.RZ
MM = O.mats()
OBJ = MANIFEST['objects']


def files(key):
    """DOJ file numbers of the photographs that show this object, cycled."""
    fs = OBJ[key]['files'] or [['', '']]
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
    meshes = [o for o in new if o.type == 'MESH']
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); ob.name = name
    for o in new:
        if o is not ob and o.name in bpy.data.objects and o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    return ob


# ------------------------------------------------------------------ Cross Hall: Hold, please
def cross_hall_phones():
    c = work('halls', 'Hold, Please', 'telephone', 'Telephones, off the hook')
    src = O.make('telephone', O.telephone(MM), c); src.hide_render = True; src.hide_viewport = True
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
            p = a + (b - a) * ((j + .5) / k); key, ds = next(f)
            ob = O.place(src, T((p.x + rnd.uniform(-.012, .012), p.y + rnd.uniform(-.012, .012), .013)) @ RZ(yaw + rnd.uniform(-.09, .09)), c, dict(efta=key, ds=ds, kind='telephone'))
            ob.hide_render = False; ob.hide_viewport = False; placed += 1
    dim('halls', 14)
    for x in range(-10, 13, 4): spot(c, (x, -.4, 5.2), (x, -.4, 0), 520, 46, .6)
    for y in (3.5, 7, 10.2): spot(c, (0, y, 5.2), (0, y, 0), 300, 34, .6)
    return placed


# ------------------------------------------------------------------ Entrance Hall: The Release
def entrance_boxes():
    c = work('halls', 'The Release', 'banker_box', "Banker's boxes, stacked to the ceiling")
    src = O.make('banker_box', O.banker_box(MM), c); src.hide_render = True; src.hide_viewport = True
    f = files('banker_box'); n = OBJ['banker_box']['photos']; per = 21; cols = []
    for y in (3.7, 4.9, 6.1, 7.3, 8.5, 9.7, 10.9):
        for x in (1.75, 2.95, 4.15, 5.35): cols += [(x, y), (-x, y)]
    cols = cols[:math.ceil(n / per)]; placed = 0
    for x, y in cols:
        lean = rnd.uniform(-.004, .004), rnd.uniform(-.004, .004)
        for k in range(per):
            if placed >= n: break
            key, ds = next(f)
            ob = O.place(src, T((x + lean[0] * k + rnd.uniform(-.006, .006), y + lean[1] * k + rnd.uniform(-.006, .006), k * .2555)) @ RZ(rnd.choice((0, math.pi / 2, math.pi)) + rnd.uniform(-.05, .05)), c, dict(efta=key, ds=ds, kind='banker_box'))
            ob.hide_render = False; ob.hide_viewport = False; placed += 1
    for x in (-3.55, 3.55):
        for y in (4.3, 7.3, 10.3): spot(c, (x, y, 5.45), (x, y, 0), 420, 80, .9)
    return placed


# ------------------------------------------------------------------ East Room: Sitting Room, Interrupted
def east_room_hanging():
    c = work('east_room', 'Sitting Room, Interrupted', 'sofa', 'Sofas, armchairs, lamps, tables and pillows hung from the ceiling round one bulb')
    kinds = [('Sofa_01', 'sofa', 9), ('sofa_02', 'sofa', 9), ('ArmChair_01', 'armchair', 16), ('coffee_table_round_01', 'coffee_table', 10), ('throw_pillows_01', 'pillow', 18),
             ('desk_lamp_arm_01', 'lamp', 12), ('ClassicConsole_01', 'coffee_table', 4), ('vintage_grandfather_clock_01', 'clock', 3), ('Television_01', 'tv', 5), ('ornate_mirror_01', 'mirror', 4)]
    h = 6.1; centre = Vector((19.1, 0, 2.5)); wires = K.Geo(); placed = 0; taken = []
    for name, key, count in kinds:
        try: src = import_model(name)
        except Exception as e: print('MODEL FAILED', name, e); continue
        c.objects.link(src); src.hide_render = True; src.hide_viewport = True; f = files(key)
        size = max(src.dimensions) or 1
        for k in range(count):
            for attempt in range(60):
                u = rnd.random() ** .5; a = rnd.uniform(0, math.tau); rr = 1.2 + 3.1 * u
                p = centre + Vector((math.cos(a) * rr * .98, math.sin(a) * rr * 2.25, rnd.uniform(-1.5, 2.3)))
                if all((p - q).length > (size + s) * .52 for q, s in taken): break
            taken.append((p, size)); fk, ds = next(f)
            rot = Matrix.Rotation(rnd.uniform(0, math.tau), 4, 'Z') @ Matrix.Rotation(rnd.gauss(0, .45), 4, 'X') @ Matrix.Rotation(rnd.gauss(0, .45), 4, 'Y')
            ob = O.place(src, T(p) @ rot, c, dict(efta=fk, ds=ds, kind=key)); ob.hide_render = False; ob.hide_viewport = False; placed += 1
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
    c = work('red_room', 'Operatory', 'dental_chair', 'Dental chair, delivery unit, cabinet of drawers, examination table, baskets, and masks of human faces on the walls, as photographed')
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


counts = dict(phones=cross_hall_phones(), boxes=entrance_boxes(), hung=east_room_hanging(), operatory=red_room_operatory())
print('PLACED', counts)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'state_floor_works.blend'))

sc = bpy.context.scene; sc.cycles.samples = 96; sc.view_settings.exposure = .25
VIEWS = dict(
    hold_please=((-11.6, -2.2, .6), (9, -.1, .4), 20), release=((.9, 2.6, 1.6), (-3.2, 10.5, 2.9), 17), sitting=((14.6, -10.9, 1.6), (20.5, 3.0, 3.2), 15), sitting2=((23.6, 10.6, 1.5), (16.8, -2, 3.0), 15), operatory=((-9.0, -3.9, 1.6), (-8.95, -8.4, 1.25), 17), operatory2=((-6.0, -4.1, 1.6), (-10.2, -9.0, 1.2), 17), masks=((-9.4, -7.2, 1.6), (-5.5, -5.9, 2.1), 20),
)
if '--draft' in argv: sc.cycles.samples = 20; sc.render.resolution_x, sc.render.resolution_y = 640, 400
if '--render' in argv:
    for name in argv[argv.index('--render') + 1:]:
        loc, look, lens = VIEWS[name]
        cam = bpy.data.cameras.new(name); cam.lens = lens; cam.clip_start = .05; ob = bpy.data.objects.new('cam_' + name, cam); sc.collection.objects.link(ob)
        ob.location = loc; ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob
        sc.render.filepath = str(OUT / f'work_{name}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
