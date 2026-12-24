# What each of them left: something over the chair, something on it, something beside it. No two rooms alike.
import json as _j
mk('cloth', 'wool', .55, (1.25, 1.25, 1.25), 1.0, nrm=1.2, sheen=.35, two=1); mk('onlylit', None, 1, (.5, .45, .4), 1, flags=4); rp = np.random.default_rng(1008)
SEAT = dict(handbag=9, shoulder_bag=6, tote_bag=5, backpack=6, satchel=3, clutch_bag=3, book=5, hardback_book=5, paperback_book=4, notebook=4, diary=3, headset=4, earphone=2, camera=3, sunglasses=4, hat=2, sunhat=3, baseball_cap=4, beanie=2, umbrella=2, violin=2, cellular_telephone=4, laptop_computer=2, magazine=4, water_bottle=3, hairbrush=3, perfume=3, gift_wrap=3, cassette=2, bouquet=2, shopping_bag=5, wallet=2, alarm_clock=2, CD_player=1, spectacles=2, passport=1, calendar=1, postcard=1); FLOOR = {'shoe': 14, 'sandal_(type_of_shoe)': 6, 'boot': 6, 'flip-flop_(sandal)': 3, 'slipper_(footwear)': 3, 'suitcase': 4, 'duffel_bag': 4, 'backpack': 3, 'guitar': 2}
by = {}
for u, f in stocklib.index().items(): z_ = np.load(f); m_ = _j.loads(str(z_['meta'])); by.setdefault(m_['c'], []).append((u, f, z_['tex'].reshape(-1, 3).astype(float) / 255))
SH = stocklib.Sheet(cols=13); slots = {'seat': [], 'floor': [], 'back': []}; R0 = math.pi + .16; pose = {}
def dull(t): m = t[(t.sum(1) > .3)]; m = m if len(m) > 50 else t; return m.mean() > .50 and np.ptp(m.mean(0)) < .07
for slot, cats in (('seat', SEAT), ('floor', FLOOR)):
    for c, n in cats.items():
        for u, f, t in by.get(c, [])[:n]:
            if len(SH.tiles) >= 168: break
            L, size, meta = SH.add(f); k = f'{slot}_{u[:10]}'; big = max(size[:2]); fl = size[2] > 1.15 * big and c in ('book', 'hardback_book', 'paperback_book', 'notebook', 'diary', 'magazine', 'laptop_computer', 'cellular_telephone', 'umbrella', 'calendar', 'wallet', 'passport', 'postcard')
            for p in L:
                if fl: p.rot('x', -math.pi / 2)
                p.V[:, 2] -= p.V[:, 2].min(); p.V[:, :2] -= (p.V[:, :2].min(0) + p.V[:, :2].max(0)) / 2
            g = L[1].copy(); g.mat = 'onlylit'; g.UV = None; sc.kind(k, [L[0]], [[L[1]], [L[2]]], dist=(3.0, 8), far=24, bake=[g]); off_ = (CX, CY - .015, .507) if slot == 'seat' else ((CX + .04, CY - .40, .003) if c not in ('suitcase', 'duffel_bag', 'backpack', 'guitar') else (CX + .47, CY + .06, .003)); pose[k] = mat4(rotm('z', R0), off_); slots[slot].append((k, n, dull(t))); sc.put(k, pose[k])
for nm, L in pickle.load(open(pk, 'rb')).items():
    P_ = []
    for q in L: q = smooth(q, 180); q.mat = 'cloth'; P_.append(q)
    g = P_[1].copy(); g.mat = 'onlylit'; k = 'back_' + nm; sc.kind(k, [P_[0]], [[P_[1]], [P_[2]]], dist=(3.2, 8), far=24, bake=[g]); pose[k] = mat4(rotm('z', R0), (CX, CY, 0)); slots['back'].append((k, dict(sweater=4, coat=3, cardigan=4, scarf=2, shirt=4, dress=2)[nm], True)); sc.put(k, pose[k])
WARDROBE = np.array([(.10, .13, .24), (.42, .44, .47), (.86, .82, .74), (.52, .07, .08), (.80, .52, .54), (.045, .045, .05), (.55, .38, .21), (.12, .22, .15), (.24, .34, .50), (.74, .70, .68), (.32, .16, .26), (.78, .62, .22), (.62, .75, .80), (.88, .88, .88), (.30, .22, .17)])
def expand(s, il):
    order = [k for k in s.kin]; E0 = {}; o = 0
    for k in order: E0[k] = il[o]; o += len(s.inst[k])
    new = {k: [] for k in order}; light = {k: [] for k in order}; w = {sl: np.array([x[1] for x in v], float) for sl, v in slots.items()}; seen = set()
    for r in range(N):
        for sg in (1, -1):
            base_ = mat4(rotm('z', 0 if sg > 0 else math.pi), ((r + .5 - N / 2) * P, 0, Z)); pick = []
            for sl, pr in (('back', .80), ('seat', .88), ('floor', .86)):
                if rp.random() < pr: pick.append(slots[sl][int(rp.choice(len(slots[sl]), p=w[sl] / w[sl].sum()))])
            if len(pick) < 2: pick += [slots['seat'][int(rp.integers(len(slots['seat'])))]]
            for k, _, d in pick:
                j = mat4(rotm('z', rp.normal(0, .32) if not k.startswith('back') else rp.normal(0, .012)), (rp.normal(0, .02) if k.startswith('seat') else 0, 0, 0)); M_ = base_ @ mat4(None, pose[k][:3, 3]) @ mat4(pose[k][:3, :3]) @ j; tn = tuple(np.clip(WARDROBE[int(rp.integers(len(WARDROBE)))] * rp.uniform(.85, 1.15) * (1.15 if not k.startswith('back') else 1), 0, 1)) if d else (1, 1, 1); new[k].append((M_, tn, 0, rp.random())); e = E0[k].copy(); (sg < 0) and e.__setitem__(slice(3, 9), -e[3:9]); light[k].append(e)
    s.inst = {k: new[k] for k in order}; s.kin = [k for k in order if new[k]]; print('left behind', sum(map(len, new.values())), 'of', len(s.kin), 'kinds'); return np.array([e for k in s.kin for e in light[k]])
sc.expand = expand; sc.out.mkdir(parents=True, exist_ok=True); SH.write(sc.out / 'things'); sc.extra['atlas'] = 'second/things'; _j.dump({k: {a: v[a] for a in ('name', 'user', 'lic', 'url')} for k, v in SH.credits.items()}, open(sc.out / 'credits.json', 'w'))
# ---- the one who makes the rooms ready, always a little way ahead
def trolley():
    q = [tube([(-.24, -.41, .94), (-.24, -.47, .975), (-.21, -.485, .985), (.21, -.485, .985), (.24, -.47, .975), (.24, -.41, .94)], .0125, 8, 'chrome'), box(-.25, -.42, .16, .25, .42, .19, 'steel', .004), box(-.25, -.42, .56, .25, .42, .59, 'steel', .004), box(-.25, -.42, .92, .25, .42, .95, 'steel', .004)]; q += [tube([(sx * .24, sy * .41, .06), (sx * .24, sy * .41, .98)], .013, 6, 'chrome') for sx in (-1, 1) for sy in (-1, 1)]; q += [tube([(sx * .24, sy * .38, .045), (sx * .24 + .02, sy * .38, .045)], .045, 10, 'plastic_black') for sx in (-1, 1) for sy in (-1, 1)]
    for lv in (.19, .59, .95):
        for i in range(2):
            for j_ in range(4 if lv < .9 else 5): q.append(box(-.20, -.38 + i * .40, lv + .002 + j_ * .046, .20, -.04 + i * .40, lv + .044 + j_ * .046, 'towel', .014))
    return merged(q)
sc.held = dict(trolley=(trolley(), 'Hips', (0, .92, 0), 1)); sc.grids = []; sc.fig('f_maid', 'cart', 40, .35, -math.pi / 2, z=Z, ghost=False, held='trolley', tag='keeper')
