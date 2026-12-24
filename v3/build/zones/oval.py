"""The Oval Office, from the model Sam supplied. All of it is finished."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lib.scene import *; from lib.mesh import *; from lib.arch import *; from lib.props import *; from lib import drawn, office, dental, household as hh
from lib.materials import M as mk
DRAFT = '--draft' in sys.argv; rng = np.random.default_rng(1909); sc = Scene('oval', density=20 if DRAFT else 36, exposure=1.35); sc.room('oval', (-4.5, .1, 0), (4.6, 9.4, 5.0), probe=(1.0, 4.75, 1.5))
mk('lacquer', None, 1, (.0045, .0045, .005), .24, coat=1.0, two=1); mk('lacquer_wall', None, 1, (.006, .006, .0065), .42, coat=.8, two=1); mk('lacquer_floor', 'parquet2', 2.2, (.010, .010, .011), .26, nrm=.35, coat=1.0, floor=1); mk('ticket', None, 1, (.90, .89, .86), .9, 0, emit=(.19, .19, .195)); mk('ticketink', None, 1, (.02, .02, .02), .9); mk('latedigits', None, 1, (.30, .02, .01), .8, 0, emit=(.85, .040, .018)); mk('blank', None, 1, (1, 1, 1), 1, 0, emit=(4.6, 4.7, 4.8), flags=3)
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
# ---- from the other Oval Office (lib/household.py)
# the room's middle is (.05, 5.35), its wall about 4.1 m from there; desk top .749, round table .487
OV = lambda parts, a, x, y, z: sc.add([p.rot('z', a).move(x, y, z) for p in parts], 'oval', bake='vtx')
def cut(x0, y0, x1, y1, z0, z1):                                   # the flowers on the round table make room for the dish
    for p in list(sc.parts):
        q = p.V[p.F].mean(1); g = (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1) & (q[:, 2] > z0) & (q[:, 2] < z1)
        if g.any(): p.F = p.F[~g]
faces = lambda x, y, tx, ty: math.atan2(-(tx - x), ty - y)           # these are all made to look along +y
OV(hh.dispenser(), faces(-1.51, 4.70, .4, 2.65), -1.51, 4.70, .7495); cut(1.02, 5.16, 1.64, 5.72, .4895, 1.3); OV(hh.lollipops(), .3, 1.32, 5.43, .4875)
OV(hh.guitar(), faces(4.03, 3.93, .05, 5.35), 4.03, 3.93, 1.72); OV(hh.shrouded(), faces(-1.36, 2.20, .6, 3.2), -1.36, 2.20, .004); OV(hh.bentlamp(reach=.52, rise=.42), faces(-1.60, 1.80, -1.30, 2.35), -1.60, 1.80, 2.00)
OV(hh.lateclock(), faces(1.36, 8.98, .4, 2.65), 1.36, 8.98, 1.450)
[sc.walk(oval(.08, 4.75, 4.1, 4.15, 48))]; sc.blockbox(-3.1, 4.4, -1.25, 6.4); sc.blockbox(-4.6, 2.0, -3.3, 7.6); sc.free = [(-.62, .2, .66, 1.75)]; sc.spawn = [.4, 2.65, 0, math.atan2(2.6, 2.75)]; sc.extra['floorz'] = .0045; sc.extra['ports'] = [dict(box=[-.75, .0, .75, 1.08], to='west', at=[-26.35, 33.0, 0, -math.pi / 2])]
sc.finish(spp=64 if DRAFT else 256, vspp=160 if DRAFT else 640, ispp=100)
