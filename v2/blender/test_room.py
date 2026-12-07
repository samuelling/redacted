"""Kit smoke test: one room with an order, doors, windows, mouldings; a Cycles still."""
import sys, math
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
import bpy
from mathutils import Matrix, Vector
import kit as K
bpy.ops.wm.read_factory_settings(use_empty=True)
white = K.material('paint', (.86, .84, .78), .5); gold = K.material('gilt', (1.0, .78, .34), .25, 1.0); oak = K.material('oak', tex='herringbone_parquet', tex_scale=2.4, rough=.35)
o = K.Outline.rect_(-5.6, -12, 5.6, 12); h = 6.1
doors = [(o.project(-5.6, 0), 1.6, 0, 3.0)]; wins = [(o.project(5.6, y), 1.5, .5, 4.4) for y in (-8, -4, 0, 4, 8)]
K.wall_geo(o, h, doors + wins).obj('walls', white)
K.flat_geo(o, 0).obj('floor', oak, uv_scale=1); K.flat_geo(o, h, True).obj('ceiling', white)
ch = .5; cH = K.CORNICE.height * ch
g = K.moulding(o, K.CORNICE.scaled(ch), h - cH); g.merge(K.moulding(o, K.FRIEZE.scaled(ch), h - cH - 1.43 * ch))
blk = [(a, w) for a, w, *_ in doors]
g.merge(K.moulding(o, K.BASEBOARD, 0, blk)); g.merge(K.moulding(o, K.CHAIR_RAIL, .9, blk + [(a, w) for a, w, *_ in wins]))
for a, w, zb, zt in doors + wins:
    g.merge(K.architrave(K.ARCHITRAVE, w, zt - zb), o.frame(a, zb)); g.merge(K.cap(K.CORNICE.scaled(.22), w + .5, .1, zt - zb + .28), o.frame(a, zb))
g.obj('trim', white)
P, T = K.pilaster('corinthian', .55, .09, h - cH - 1.43 * ch)
sh, tr = K.Geo(), K.Geo()
for y in (-10, -6, -2, 2, 6, 10):
    for x in (-5.6, 5.6): M = o.frame(o.project(x, y)); sh.merge(P, M); tr.merge(T, M)
sh.obj('pil', white); tr.obj('pilcap', gold)
cs, ct = K.column('ionic', .6, 4.5, flutes=24); K.Geo().merge(cs, Matrix.Translation((0, -3, 0))).obj('col', white); K.Geo().merge(ct, Matrix.Translation((0, -3, 0))).obj('colcap', gold)
for a, w, zb, zt in wins:
    wd, gl = K.sash(w, zt - zb, 3, 5); M = o.frame(a, zb, -.25); K.Geo().merge(wd, M).obj('sash', white)
    K.reveal_geo(o, a, w, zb, zt, .3).obj('reveal', white)
bpy.ops.object.light_add(type='POINT', location=(0, 0, 4.6)); bpy.context.object.data.energy = 3000; bpy.context.object.data.shadow_soft_size = .4
bpy.ops.object.light_add(type='POINT', location=(0, 8, 4.6)); bpy.context.object.data.energy = 3000
bpy.ops.object.camera_add(location=(-3.5, -11, 1.7)); cam = bpy.context.object; cam.data.lens = 18
cam.rotation_euler = (Vector((2, 6, 2.6)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene; sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 600
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.01, .012, .02, 1)
sc.view_settings.view_transform = 'AgX'; sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
