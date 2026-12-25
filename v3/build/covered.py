"""What the painters moved out of their way in the room with the scenic paper: its chairs, pushed together, some of them upside down on the others, and a white sheet thrown over all of it. The sheet falls by Blender's cloth. Kept as parts in work/zones/covered.pkl."""
import sys, math, pathlib, pickle, time; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, numpy as np
from lib.mesh import *; from lib.scene import WORK; from lib.props import ballroom_chair
rng = np.random.default_rng(24); H = .92
def pile():
    """where the chairs stand: (x, y, z, turned, upside down)"""
    L = []
    for i in range(5):
        for j in range(4): L.append(((i - 2) * .50 + rng.normal(0, .025), (j - 1.5) * .56 + rng.normal(0, .025), 0, (0 if j < 2 else math.pi) + rng.normal(0, .07), 0))
    for x, y, a in ((-.55, .28, .3), (.45, -.32, 2.9), (.12, .55, 1.4), (-.15, -.62, -1.7)): L.append((x, y, .47 + H, a, 1))          # seat on seat, legs up
    return L
def chairs(far=1): return [q for x, y, z, a, up in pile_ for q in [p.copy().rot('x', math.pi).rot('z', a).move(x, y, z) if up else p.copy().rot('z', a).move(x, y, z) for p in merged_(far)]]
def merged_(far):
    from lib.props import merged; return merged(ballroom_chair('gold_dull', 'gold_silk', far))
pile_ = pile()
if __name__ == '__main__':
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; N = 120; sc.frame_end = N; ch = join(chairs(1), 'walnut'); ch.UV = None; print('chairs', len(ch.F)); cm = to_blender(ch, 'chairs'); co = bpy.data.objects.new('chairs', cm); sc.collection.objects.link(co); co.modifiers.new('c', 'COLLISION'); co.collision.thickness_outer = .014; co.collision.cloth_friction = 9
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0)); fl = bpy.context.object; fl.modifiers.new('c', 'COLLISION'); fl.collision.thickness_outer = .012; fl.collision.cloth_friction = 26
    W, D, s = 5.0, 5.0, .058; nx, ny = int(W / s), int(D / s); X, Y = np.meshgrid((np.arange(nx + 1) / nx - .5) * W, (np.arange(ny + 1) / ny - .5) * D); a = .21; P = np.c_[(X * math.cos(a) - Y * math.sin(a)).ravel() + .10, (X * math.sin(a) + Y * math.cos(a)).ravel() - .06, 1.62 + rng.normal(0, .004, X.size) + .02 * np.sin(X.ravel() * 3.1) * np.sin(Y.ravel() * 2.7)]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('g'); me.from_pydata(P.tolist(), [], F); me.update(); ob = bpy.data.objects.new('g', me); sc.collection.objects.link(ob); m = ob.modifiers.new('cl', 'CLOTH'); q = m.settings; q.quality = 8; q.mass = .16; q.tension_stiffness = 12; q.compression_stiffness = 12; q.shear_stiffness = 4; q.bending_stiffness = .22; q.air_damping = 1.2; k = m.collision_settings; k.collision_quality = 4; k.distance_min = .012; k.use_self_collision = True; k.self_distance_min = .010; k.self_friction = 6
    for f in range(1, N + 1):
        sc.frame_set(f)
        if f % 20 == 0: print('frame', f, round(time.time() - t0), 's', flush=True)
    dg = bpy.context.evaluated_depsgraph_get(); r = from_blender(ob.evaluated_get(dg).to_mesh(), 'dust_cloth', uv=False); r.UV = None; r = smooth(r, 180); r = r if r.N[:, 2].mean() > 0 else smooth(r.flip(), 180); print('sheet', len(r.F), r.V.min(0).round(2), r.V.max(0).round(2)); pickle.dump(dict(sheet=r, pile=pile_), open(WORK / 'zones/covered.pkl', 'wb')); print(round(time.time() - t0), 's')
