"""Bake the lighting and export the State Floor and its works for the web piece.

    blender-python export.py -- OUT_DIR WEB_DIR [--lm 2048] [--samples 48] [--no-bake] [--rooms name ...]

Reads OUT_DIR/state_floor_works.blend and OUT_DIR/plan.json. Writes to WEB_DIR:
    floor.glb      per room: arch_<room>_flat (walls, floor, ceiling; second UV set for its lightmap),
                   arch_<room>_trim (mouldings, joinery, cloth; baked light in vertex colours), arch_<room>_raw (gilt, glass)
    lm_<room>.jpg  the room's lightmap: radiance of a white surface divided by the room's scale, sRGB-encoded
    works.glb      one mesh per kind of object, at the origin, plus the one-off pieces in place
    floor.json     rooms (outline, lightmap scale), doors, lights, works, and every placed object with its DOJ file

Light is baked with everything in place, so the works' shadows lie on the floors and walls.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, WEB = Path(argv[0]), Path(argv[1]); WEB.mkdir(parents=True, exist_ok=True)
opt = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
LMS, SAMPLES, BAKE = opt('--lm', 2048), opt('--samples', 32), '--no-bake' not in argv
BIG = ('halls', 'east_room', 'center_hall', 'east_wing')   # the rest bake at half the size
def listopt(k):
    if k not in argv: return None
    out = []
    for a in argv[argv.index(k) + 1:]:
        if a.startswith('--'): break
        out.append(a)
    return out


ONLY = listopt('--rooms'); REUSE = listopt('--reuse') or []   # --reuse rooms keep the lightmap already in WEB_DIR (their walls, floor and works must be unchanged)
VSAMPLES = 96
SET = opt('--set', '')            # a named set of rooms (the Ground Floor) written to its own files beside the State Floor's
bpy.ops.wm.open_mainfile(filepath=str(OUT / 'state_floor_works.blend'))
plan = json.load(open(OUT / 'plan.json'))
sc = bpy.context.scene; vl = bpy.context.view_layer
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted()
FLAT = ('_walls', '_floor', '_ceiling', '_sills', '_carpet', '_beam')
RAW_MATS = {'gilt', 'mirror', 'night_glass', 'void', 'bulb', 'screen_glow', 'beacon'}


def gl(M):
    """A Blender world matrix as a column-major array in glTF axes (y up)."""
    M2 = C @ M @ Ci; return [round(M2[r][c], 5) for c in range(4) for r in range(4)]


def glp(p): return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def only(obs):
    for o in vl.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    vl.objects.active = obs[0]


def join(obs, name):
    only(obs); bpy.ops.object.join(); ob = vl.objects.active; ob.name = name; ob.data.name = name; return ob


def densify(ob, longest=.55):
    """Cut long edges so vertex colours can follow pools of light along a moulding."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for _ in range(6):
        es = [e for e in bm.edges if e.calc_length() > longest]
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=False)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(ob.data); bm.free(); ob.data.update()


def inside(P, x, y):
    c = False
    for i in range(len(P)):
        (xi, yi), (xj, yj) = P[i], P[i - 1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
    return c


def face_centre(ob, c):
    """Turn hanging cloth to face the room, so its lit side is the one baked."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for f in bm.faces:
        p = ob.matrix_world @ f.calc_center_median(); n = ob.matrix_world.to_3x3() @ f.normal
        if n.x * (c[0] - p.x) + n.y * (c[1] - p.y) < 0: f.normal_flip()
    bm.to_mesh(ob.data); bm.free(); ob.data.update()


def vertex_light(obs, scale):
    """Bake diffuse light into each object's 'light' colour attribute, smooth the sampling noise along the mesh, store it over scale."""
    for ob in obs:
        if 'light' not in ob.data.color_attributes: ob.data.color_attributes.new('light', 'FLOAT_COLOR', 'POINT')
        ob.data.color_attributes.active_color = ob.data.color_attributes['light']
    n0 = sc.cycles.samples; sc.cycles.samples = VSAMPLES; only(obs); bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); sc.cycles.samples = n0; means = []
    for ob in obs:
        me = ob.data; ca = me.color_attributes['light']; col = np.empty(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', col); col = col.reshape(-1, 4)
        e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        for _ in range(2):
            acc = col * 2; cnt = np.full(len(col), 2.0, np.float32); np.add.at(acc, e[:, 0], col[e[:, 1]]); np.add.at(acc, e[:, 1], col[e[:, 0]]); np.add.at(cnt, e[:, 0], 1); np.add.at(cnt, e[:, 1], 1); col = acc / cnt[:, None]
        means.append(float(col[:, :3].max(axis=1).mean())); col[:, :3] = np.clip(col[:, :3] / scale, 0, 1); col[:, 3] = 1; ca.data.foreach_set('color', col.ravel())
    return sum(means) / len(means)


def face_inward(ob, outline):
    """Turn every wall face to look into its room, so the bake lights the side a visitor sees."""
    bm = bmesh.new(); bm.from_mesh(ob.data); n = 0
    for f in bm.faces:
        if abs(f.normal.z) > .5: continue
        p = ob.matrix_world @ (f.calc_center_median() + f.normal * .04)
        if not inside(outline, p.x, p.y): f.normal_flip(); n += 1
    bm.to_mesh(ob.data); bm.free(); ob.data.update(); return n


def denoise(img, size):
    """Open Image Denoise over a baked lightmap, through the compositor."""
    tmp = str(OUT / 'lm_noisy.exr'); img.filepath_raw = tmp; img.file_format = 'OPEN_EXR'; img.save()
    s = bpy.data.scenes.new('dn'); s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
    a = nt.nodes.new('CompositorNodeImage'); a.image = img; d = nt.nodes.new('CompositorNodeDenoise'); c = nt.nodes.new('CompositorNodeComposite')
    if hasattr(d, 'use_hdr'): d.use_hdr = True
    elif 'HDR' in d.inputs: d.inputs['HDR'].default_value = True
    nt.links.new(a.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], c.inputs[0])
    cam = bpy.data.objects.new('dn_cam', bpy.data.cameras.new('dn_cam')); s.collection.objects.link(cam); s.camera = cam
    s.render.resolution_x = s.render.resolution_y = size; s.render.resolution_percentage = 100; s.render.engine = 'BLENDER_EEVEE_NEXT'
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = str(OUT / 'lm_clean.exr')
    bpy.ops.render.render(scene=s.name, write_still=True)
    out = bpy.data.images.load(str(OUT / 'lm_clean.exr')); px = np.empty(size * size * 4, np.float32); out.pixels.foreach_get(px)
    bpy.data.images.remove(out); bpy.data.scenes.remove(s); return px.reshape(size, size, 4)


LEVEL = set(ONLY) if SET else {k for k, r in plan['rooms'].items() if not r.get('z')}      # the rooms whose works and lamps belong in this export
rooms = [c for c in sc.collection.children if c.name in LEVEL and (not ONLY or c.name in ONLY)]

# ------------------------------------------------------------------ the works: kinds, instances, one-offs, lights
works, inst, extras, lights, plinths, owner = [], {}, [], [], {}, {}
for room in bpy.data.collections:
    if room.name not in LEVEL: continue
    for L in [o for o in room.objects if o.type == 'LIGHT'] + [o for wc in room.children for o in wc.objects if o.type == 'LIGHT']:
        d = L.data
        if d.energy <= 0: continue
        e = dict(room=room.name, type=d.type.lower(), p=glp(L.matrix_world.translation), color=[round(c, 3) for c in d.color], watts=d.energy)
        if d.type == 'SPOT': t = L.matrix_world @ Matrix.Translation((0, 0, -1)); e.update(t=glp(t.translation), angle=round(d.spot_size / 2, 4), blend=d.spot_blend)
        lights.append(e)
    for wc in room.children:
        works.append(dict(id=wc.name, room=room.name, title=wc['title'], medium=wc['medium'], object=wc['object'], photographs=wc['photographs'], files=wc.get('files', ''), **{k: wc[k] for k in ('note', 'info') if k in wc}))
        if 'screens' in wc: works[-1]['screens'] = json.loads(wc['screens'])
        for ob in wc.objects:
            if ob.type != 'MESH' or ob.hide_render: continue
            if ob.get('kind') == 'floor': plinths.setdefault(room.name, []).append(ob); continue   # a tableau's own floor is lightmapped with the room
            owner[ob.data.name] = (ob, room.name)
            if 'kind' in ob: inst.setdefault(ob.data.name, []).append(dict(m=gl(ob.matrix_world), efta=ob.get('efta', ''), ds=ob.get('ds', ''), kind=ob['kind'], work=wc.name, **{k: ob[k] for k in ('url', 'info', 'hang', 'key') if k in ob and ob[k] != ''}))
            else: extras.append(ob)

# ------------------------------------------------------------------ architecture: three objects a room
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.render.bake.margin = 8; sc.render.bake.use_pass_direct = True; sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False
info = {}
for room in rooms:
    key = room.name; meshes = [o for o in room.objects if o.type == 'MESH']
    flat = [o for o in meshes if o.name.endswith(FLAT)]
    extra_flat = plinths.get(key, [])
    raw = [o for o in meshes if o not in flat and o.data.materials and o.data.materials[0].name in RAW_MATS]
    trim = [o for o in meshes if o not in flat and o not in raw]
    for o in flat:
        if o.name.endswith('_walls'): face_inward(o, plan['rooms'][key]['outline'])
    oc = plan['rooms'][key]['outline']; cen = (sum(p[0] for p in oc) / len(oc), sum(p[1] for p in oc) / len(oc))
    for o in meshes:
        if o.name.endswith('_curtains'): face_centre(o, cen)
    LM = LMS if key in BIG else LMS // 2
    A = join(flat + extra_flat, f'arch_{key}_flat'); B = join(trim, f'arch_{key}_trim') if trim else None; R = join(raw, f'arch_{key}_raw') if raw else None
    me = A.data; lm = me.uv_layers.new(name='lm'); me.uv_layers.active = lm; me.uv_layers[0].active_render = True
    only([A]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.004, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    if B: densify(B)
    scale = 1.0; pj = WEB / f"{SET or 'floor'}.json"; prev_rooms = json.load(open(pj))['rooms'] if pj.exists() else {}
    if BAKE and key in REUSE and key in prev_rooms and (WEB / f'lm_{key}.jpg').exists():
        scale = prev_rooms[key]['scale']; print('REUSED', key, 'lightmap, scale', scale, flush=True)
    elif BAKE:
        img = bpy.data.images.new(f'lm_{key}', LM, LM, float_buffer=True, alpha=False)
        for m in me.materials:
            nt = m.node_tree; n = nt.nodes.get('lm_target') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'lm_target'; n.image = img; nt.nodes.active = n
            for x in nt.nodes: x.select = x is n
        only([A]); bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); print('BAKED', key, 'flat', flush=True)
        px = denoise(img, LM); lum = px[..., :3].max(axis=2)
        scale = float(max(.05, np.percentile(lum[lum > 0], 99.7) * 1.15)) if (lum > 0).any() else 1.0
        px[..., :3] = np.clip(px[..., :3] / scale, 0, 1); px[..., 3] = 1
        out = bpy.data.images.new(f'lm_{key}_out', LM, LM, alpha=False); v = px[..., :3]; out.pixels.foreach_set(np.concatenate([np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055), px[..., 3:]], axis=2).ravel())
        out.filepath_raw = str(WEB / f'lm_{key}.jpg'); out.file_format = 'JPEG'; out.save(quality=93)
        for m in me.materials: m.node_tree.nodes.remove(m.node_tree.nodes['lm_target'])
    if BAKE and B: print('BAKED', key, 'trim, mean %.3f' % vertex_light([B], scale), 'scale %.3f' % scale, flush=True)
    info[key] = dict(plan['rooms'][key], scale=round(scale, 4), lm=f'lm_{key}.jpg' if BAKE else None)

# one-off pieces (a tableau's furniture) carry their baked light in vertex colours, like the mouldings
singles = {}
for name, recs in inst.items():
    if len(recs) == 1 and (not ONLY or SET) and BAKE: ob, rk = owner[name]; singles.setdefault(rk, []).append(ob); recs[0]['baked'] = 1
for rk, obs in singles.items():
    for ob in obs: densify(ob, .22)
    print('BAKED', rk, len(obs), 'single pieces, mean %.3f' % vertex_light(obs, info[rk]['scale']), flush=True)

# ------------------------------------------------------------------ write the files
arch = [o for o in vl.objects if o.name.startswith('arch_')]
GL = dict(export_format='GLB', use_selection=True, export_yup=True, export_cameras=False, export_lights=False, export_extras=False, export_image_format='JPEG', export_jpeg_quality=85)
if arch:
    only(arch); bpy.ops.export_scene.gltf(filepath=str(WEB / f"{SET or 'floor'}.glb"), export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, **GL)
if not ONLY or SET:
    tmp = bpy.data.collections.new('kinds'); sc.collection.children.link(tmp); kinds = []
    for name in inst:
        ob = bpy.data.objects.new('kind_' + name, bpy.data.meshes[name]); tmp.objects.link(ob); kinds.append(ob)
    for o in extras: o.name = 'extra_' + o.name
    only(kinds + extras); bpy.ops.export_scene.gltf(filepath=str(WEB / (f'{SET}_works.glb' if SET else 'works.glb')), export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, **GL)
prev = json.load(open(WEB / 'floor.json')) if ONLY and not SET and (WEB / 'floor.json').exists() else None
if prev: prev['rooms'].update(info); info = prev['rooms']
json.dump(dict(census='search', rooms=info, doors=plan['doors'], wall=plan['wall'], columns=plan['columns'], lifts=plan.get('lifts', []), lights=lights, works=works, placed=inst), open(WEB / f"{SET or 'floor'}.json", 'w'), separators=(',', ':'))
print('EXPORTED', len(arch), 'arch objects', len(inst), 'kinds', sum(len(v) for v in inst.values()), 'placed', len(lights), 'lights', flush=True)
