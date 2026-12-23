"""The Oval Office, from the model Sam supplied. All of it is finished."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import drawn, office, dental
from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1909); sc = Scene('oval', density=20 if DRAFT else 36, exposure=1.35); sc.room('oval', (-4.5, .1, 0), (4.6, 9.4, 5.0), probe=(1.0, 4.75, 1.5))
mk('lacquer', None, 1, (.0045, .0045, .005), .24, coat=1.0); mk('lacquer_wall', None, 1, (.006, .006, .0065), .42, coat=.8); mk('lacquer_floor', 'parquet2', 2.2, (.010, .010, .011), .26, nrm=.35, coat=1.0, floor=1); mk('blank', None, 1, (1, 1, 1), 1, 0, emit=(4.6, 4.7, 4.8), flags=3)
G = [(m, c, t) for m, c, t in drawn.load(WORK / 'skp/Oval_Office.npz')]; GL = ('_Glass Blue Tint_', '_Gray Glass_'); O = drawn.orient([t for _, _, t in G], reach=5, rays=40, inside=True); byk = {}
for (m, c, _), (t, op, sh) in zip(G, O):
    k = op > .01; t = t[k]; q = t.mean(1); nz = face_normals(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3)); nz = nz / np.maximum(np.linalg.norm(nz, axis=1, keepdims=True), 1e-9); fl = (t[:, :, 2].max(1) < .034) & (np.abs(nz[:, 2]) > .9)
    if m in ('_Charcoal_', '_Silver_'):                            # his chair, turned to the window
        ch = (q[:, 0] < -2.3) & (q[:, 0] > -3.25) & (q[:, 1] > 4.9) & (q[:, 1] < 5.95) & (q[:, 2] < 1.3); a_ = math.pi + .16; R_ = np.array([[math.cos(a_), -math.sin(a_)], [math.sin(a_), math.cos(a_)]]); w = t[ch].copy(); w[:, :, :2] = (w[:, :, :2] - [-2.79, 5.43]) @ R_.T + [-2.98, 5.43]; t = t.copy(); t[ch] = w
    if m in GL: t = t[~(q[:, 0] < -3.3)]; byk.setdefault('lacquer', []).append(t); continue
    wall = (np.hypot(q[:, 0] / 4.6, (q[:, 1] - 4.75) / 4.75) > .93) & (np.abs(nz[:, 2]) < .2); [byk.setdefault(n, []).append(t[s]) for n, s in (('floor', fl), ('lacquer_wall', wall & ~fl), ('lacquer', ~wall & ~fl))]
for m, L in byk.items():
    T = np.concatenate(L)
    if m == 'floor' or not len(T): continue
    [sc.add(p, 'oval') for p in drawn.split(T, m, wide=.3, big=.4, cell=.5, ang=34)]
sc.add(polygon([oval(.08, 4.75, 4.75, 4.76, 96)], .004, 'lacquer_floor'), 'oval'); sc.add(polygon([oval(.08, 4.75, 4.9, 4.9, 72)], 5.06, 'lacquer_wall', up=False), 'oval')
for y0, y1 in ((.9, 8.7),): sc.add(flat(quad((-5.4, y0, -.2), (-5.4, y1, -.2), (-5.4, y1, 4.6), (-5.4, y0, 4.6), 'blank', bake='vtx')), 'oval'); sc.panel((-5.38, (y0 + y1) / 2, 2.1), (0, (y1 - y0) / 2, 0), (0, 0, 2.2), (9.0, 9.2, 9.4))
sc.add([p.rot('z', math.pi / 2 + .25).move(-2.05, 6.02, .757) for p in office.phone(0)], 'oval', bake='vtx'); [q.__setattr__('mat', 'lacquer') for q in sc.parts if q.mat in ('phone_body', 'phone_key', 'screen_off', 'plastic_black')]
sc.lamp((-2.05, 6.02, .95), (.10, .004, .002), r=.02)
[sc.walk(oval(.08, 4.75, 4.1, 4.15, 48))]; sc.blockbox(-3.1, 4.4, -1.25, 6.4); sc.blockbox(-4.6, 2.0, -3.3, 7.6); sc.spawn = [3.0, 4.75, 0, math.pi / 2]; sc.extra['floorz'] = .0045; sc.extra['ports'] = [dict(box=[-.75, .0, .75, 1.08], to='ground', at=[-21.2, 0, -4.9, -math.pi / 2])]
sc.finish(spp=64 if DRAFT else 256, vspp=160 if DRAFT else 640, ispp=100)
