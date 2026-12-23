# Quick look at an npz with Cycles: prev.py npz out.jpg camx camy camz tx ty tz lens [names-to-skip]
import sys, json, math, numpy as np, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; d = np.load(a[0]); names = json.loads(str(d['names'])); info = json.load(open(a[0] + '.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {}
def mat(n):
    if n in M: return M[n]
    m = bpy.data.materials.new(n[:50]); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c = (info.get(n) or info.get(n.strip('[]')) or {}).get('rgb') or [200, 198, 190]; p.inputs['Base Color'].default_value = (*[(v / 255) ** 2.2 for v in c], 1); p.inputs['Roughness'].default_value = .6; M[n] = m; return m
for k, (m, c) in enumerate(names):
    T = d[f't{k}'].reshape(-1, 3); me = bpy.data.meshes.new('m'); n = len(T); me.vertices.add(n); me.vertices.foreach_set('co', T.ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n, dtype=np.int32)); me.polygons.add(n // 3); me.polygons.foreach_set('loop_start', np.arange(0, n, 3, dtype=np.int32)); me.update(); me.materials.append(mat(m)); o = bpy.data.objects.new('o', me); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(a[9]) if len(a) > 9 else .6
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3; so = bpy.data.objects.new('s', s); so.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(so)
if len(a) > 10:
    for q in a[10].split(';'):
        x, y, z, e = map(float, q.split(',')); l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.shadow_soft_size = .4; lo = bpy.data.objects.new('p', l); lo.location = (x, y, z); sc.collection.objects.link(lo)
cam = bpy.data.cameras.new('c'); cam.lens = float(a[8]); co = bpy.data.objects.new('c', cam); co.location = tuple(map(float, a[2:5])); co.rotation_euler = (Vector(tuple(map(float, a[5:8]))) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
