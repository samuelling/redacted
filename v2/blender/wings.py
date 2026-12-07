"""The wings as the North Lawn sees them: the West Wing's block and entrance, the two terraces, and the hoarding round
the site where the East Wing stood. Their insides are in house.py; this is only what stands above the lawn.

    blender-python wings.py -- WEB_DIR        writes WEB_DIR/wings.glb
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Matrix

import kit as K

WEB = Path(sys.argv[sys.argv.index('--') + 1]); bpy.ops.wm.read_factory_settings(use_empty=True); T = Matrix.Translation
stone = K.material('wh_white', (.86, .85, .80), .6); lit = K.material('lit_glass', (.9, .7, .4), .3, emit=(1.0, .72, .38), emit_strength=2.2); dark = K.material('ext_dark', (.02, .025, .035), .2)
ply = K.material('site_plywood', (.5, .38, .22), .8); roof = K.material('ext_roof', (.2, .2, .2), .8)
S, L, D, P, R = K.Geo(), K.Geo(), K.Geo(), K.Geo(), K.Geo(); Z0 = -.1


def block(x0, x1, y0, y1, z1, wins_n=(), wins_w=(), wz=(1.1, 3.3)):
    """A white block with a parapet; windows on its north and west faces, some of them lit."""
    S.box(x0, x1, y0, y1, Z0, z1); S.box(x0 - .25, x1 + .25, y0 - .25, y1 + .25, z1, z1 + .35); R.box(x0, x1, y0, y1, z1 + .35, z1 + .4)
    for i, x in enumerate(wins_n):
        g = L if (i * 7 + 3) % 5 < 2 else D; g.box(x - .6, x + .6, y1, y1 + .03, *wz); S.box(x - .72, x + .72, y1, y1 + .06, wz[0] - .14, wz[0]); S.box(x - .72, x + .72, y1, y1 + .06, wz[1], wz[1] + .14)
    for i, y in enumerate(wins_w):
        g = L if (i * 5 + 1) % 4 == 0 else D; g.box(x0 - .03, x0, y - .6, y + .6, *wz)


block(-73.0, -48.4, -13.0, 10.2, 4.6, wins_n=[-71 + i * 2.55 for i in range(9)], wins_w=[-11 + i * 2.6 for i in range(8)])      # the West Wing
cs, ct = K.column('doric', .34, 3.3)                                                                                              # its north entrance
for x in (-62.6, -60.6, -57.4, -55.4): S.merge(cs, T((x, 12.2, Z0))); S.merge(ct, T((x, 12.2, Z0)))
S.box(-63.2, -54.8, 10.2, 12.7, 3.3, 3.75); L.box(-59.8, -58.2, 10.2, 10.24, .0, 2.5)
block(-48.4, -25.6, -4.7, 4.0, 1.5)                                                                                               # the west terrace
for i in range(12): S.box(-47.6 + i * 1.9, -47.3 + i * 1.9, 4.0, 4.3, Z0, 1.5)
block(25.6, 37.45, -5.0, 4.2, 1.5)                                                                                                # the east terrace
for i in range(6): S.box(26.4 + i * 1.9, 26.7 + i * 1.9, 4.2, 4.5, Z0, 1.5)
x0, x1, y0, y1 = 37.45, 67.45, -16.0, 12.0                                                                                        # the hoarding
for a, b in (((x0, y1), (x1, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x1, y0))):
    P.box(min(a[0], b[0]) - .03, max(a[0], b[0]) + .03, min(a[1], b[1]) - .03, max(a[1], b[1]) + .03, Z0, 2.4)
for i in range(13): P.box(x0 + i * 2.5 - .05, x0 + i * 2.5 + .05, y1, y1 + .1, Z0, 2.5)
for g, nm, m in ((S, 'wings_stone', stone), (L, 'wings_lit', lit), (D, 'wings_dark', dark), (P, 'wings_hoarding', ply), (R, 'wings_roof', roof)): g.obj(nm, m, smooth=0)
for o in bpy.context.view_layer.objects: o.select_set(o.type == 'MESH')
bpy.ops.export_scene.gltf(filepath=str(WEB / 'wings.glb'), export_format='GLB', use_selection=False, export_yup=True, export_cameras=False, export_lights=False, export_extras=False)
print('WINGS', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'polys')
