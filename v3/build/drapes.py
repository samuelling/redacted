"""Clothes left over the back of a chair: cloth dropped on the chair and allowed to settle. Cached as parts."""
import sys, math, pathlib, pickle; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, numpy as np
from lib.mesh import *; from lib.scene import WORK
def pattern(kind, s=.016):
    """Flat garment as a grid of cells kept or cut away. x across, y along (0 = collar)."""
    W, L, SL, SW = dict(sweater=(.50, .62, .52, .17), coat=(.54, .98, .56, .18), cardigan=(.50, .74, .54, .15), scarf=(.26, 1.5, 0, 0), shirt=(.48, .70, .20, .19), dress=(.42, .98, 0, 0))[kind]; nx, ny = int((W + 2 * SL) / s), int(L / s); X = (np.arange(nx + 1) - nx / 2) * s; Y = np.arange(ny + 1) * s; V, F, idx = [], [], {}
    def ok(x, y):
        w = W / 2 * (1 + (.55 * max(0, y / L - .45) if kind == 'dress' else .10 * y / L if kind == 'coat' else 0)); 
        if kind == 'dress' and y < .30 * L: w *= .72
        if abs(x) < .075 and y < .055 and kind != 'scarf': return False
        return abs(x) <= w or (SL and y < SW + .05 * abs(x) and abs(x) <= W / 2 + SL)
    for j in range(ny):
        for i in range(nx):
            if ok((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2):
                q = []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if (a, b) not in idx: idx[a, b] = len(V); V.append((X[a], Y[b]))
                    q.append(idx[a, b])
                F.append(q)
    return np.array(V), F
def settle(kind, chair, seed):
    rng = np.random.default_rng(seed); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_end = 90; cm = to_blender(chair, 'chair'); co = bpy.data.objects.new('chair', cm); sc.collection.objects.link(co); co.modifiers.new('c', 'COLLISION'); co.collision.thickness_outer = .006; co.collision.cloth_friction = 22
    V, F = pattern(kind); c = dict(sweater=.24, coat=.30, cardigan=.27, scarf=.72, shirt=.26, dress=.36)[kind] + rng.normal(0, .03); top = .945; x = V[:, 0] + rng.normal(0, .02); d = V[:, 1] - c; r = .035; a = np.clip(d / r, -math.pi / 2, math.pi / 2); y = -.285 + np.sin(a) * r * -1; z = top + r * np.cos(a) - np.maximum(0, np.abs(d) - r * math.pi / 2); y += rng.normal(0, .0007, len(V)); fl = np.abs(x) > .20; z = z + .03; P = np.c_[x, y, z]; me = bpy.data.meshes.new('g'); me.from_pydata(P.tolist(), [], F); me.update(); ob = bpy.data.objects.new('g', me); sc.collection.objects.link(ob); m = ob.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .22; s.tension_stiffness = 14; s.compression_stiffness = 14; s.shear_stiffness = 6; s.bending_stiffness = .35 if kind != 'coat' else 1.2; s.air_damping = 1.6; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .006; m.collision_settings.distance_min = .006; m.point_cache.frame_end = 90
    for f in range(1, 91): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); q = from_blender(ev.to_mesh(), 'cloth', uv=False); q = smooth(q, 180); t = .004; n = len(q.V); th = Part(np.r_[q.V + q.N * t, q.V - q.N * t], np.r_[q.F, q.F[:, ::-1] + n], 'cloth'); 
    e = np.sort(np.concatenate([q.F[:, [0, 1]], q.F[:, [1, 2]], q.F[:, [2, 0]]]), 1); u, ct = np.unique(e, axis=0, return_counts=True); b = u[ct == 1]; th.F = np.r_[th.F, np.c_[b[:, 0], b[:, 1], b[:, 1] + n], np.c_[b[:, 0], b[:, 1] + n, b[:, 0] + n]]; return th
if __name__ == '__main__':
    exec(open(pathlib.Path(__file__).parent / 'zones/second.py').read().split("# the chair, facing the door")[0].split("# ---- half of the corridor")[0].split("DRAFT =")[0].split("from lib.materials import M as mk")[0].replace("pathlib.Path(__file__).resolve().parents[1]", "pathlib.Path(__file__).resolve().parent"))
    src = open(pathlib.Path(__file__).parent / 'zones/second.py').read(); ns = globals(); exec(src[src.index("def soft("):src.index("# the table: long side")]); exec(src[src.index("def side_chair():"):src.index("ch = side_chair()")]); ch = join(side_chair(), 'walnut'); ch.UV = None; out = {}
    for i, k in enumerate(('sweater', 'coat', 'cardigan', 'scarf', 'shirt', 'dress')): q = settle(k, ch, i); out[k] = [simplify(q, 3000), simplify(q, 700), simplify(q, 160)]; print(k, len(q.F), q.V.min(0).round(2), q.V.max(0).round(2), flush=True)
    pickle.dump(out, open(WORK / 'zones/personal.pkl', 'wb'))
