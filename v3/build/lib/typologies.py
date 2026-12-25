"""The 647 search photographs in rows, by what they show: fourteen walls of forty-five, and seventeen of things there was only one or two of.
Who goes where is an assignment problem: every photograph once, every wall full, and on each wall only pictures that show its thing."""
import json, pathlib, collections, numpy as np
from scipy.optimize import linear_sum_assignment
ROOT = pathlib.Path(__file__).resolve().parents[3]
#        title, what counts, what will do
WALLS = [('Beds', 'bed bedding', 'pillow nightstand'), ('Lamps', 'lamp chandelier', 'candle vase curtain fireplace sculpture side_table'), ('Chairs', 'chair armchair', 'office_chair ottoman sofa dining_table'), ('Desks', 'desk', 'office_chair paper folder binder books computer keyboard filing bookshelf'),
 ('Bathrooms', 'sink shower toilet', 'bathtub toiletries towel mirror'), ('Boxes', 'banker_box', 'storage_bin crate cans_jars'), ('Signs', 'room_label sign exit_sign', 'floor_sign'), ('Bottles', 'bottle', 'tissue toiletries cleaning wine'),
 ('Kitchens', 'refrigerator oven dishes', 'microwave dishwasher coffee_maker'), ('Clothes and towels', 'clothing towel laundry_basket', 'shoes washer luggage iron dresser hat rug'), ('Pipes', 'pipes', 'duct tank pump filter dehumidifier'), ('Hoses and buckets', 'hose bucket', 'mop barrel cleaning tarp trash_can vacuum'),
 ('Telephones and screens', 'telephone monitor tv', 'printer computer keyboard speaker _theater server laptop calculator projector clock'), ('Stores and yards', 'shelving tools pallet', 'ladder workbench cart atv trailer tarp junction_box electrical extinguisher tractor loader jetski air_conditioner fan excavator car boat truck ambulance generator shipping_container compactor cinder fuel weights gym_machine kayak locker grill umbrella')]
ONE = ['mask', 'massage_table', 'temple', 'camera', 'hard_drive', 'cage', 'intercom', 'safe', 'rifle', 'watch', 'lotion', 'medical', 'security_cam', 'shredder', 'hairdryer', 'toy', 'taxidermy', 'globe', 'flag', 'robe', 'chess', 'painting', 'mural', 'piano']
def assign(per=45, ones=17):
    G = json.load(open(ROOT / 'v2/data/gallery.json')); of = collections.defaultdict(set); [of[x[0]].add(k) for k, v in G.items() for x in v]; ids = sorted(of); n = len(ids); C = np.zeros((n, len(WALLS) + 1))
    for i, f in enumerate(ids):
        for w, (_, a, b) in enumerate(WALLS): a, b = set(a.split()), set(b.split()); C[i, w] = 0 if of[f] & a else 2 if of[f] & b else 40; C[i, w] += .02 * len(of[f] - a - b)          # the plainer the picture, the better it stands for its thing
        r = [ONE.index(k) for k in of[f] if k in ONE]; C[i, -1] = .01 * min(r) - 4 if r else 60
    slots = np.repeat(np.arange(len(WALLS) + 1), [per] * len(WALLS) + [ones]); assert len(slots) == n, (len(slots), n); a, b = linear_sum_assignment(C[:, slots]); out = [[] for _ in range(len(WALLS) + 1)]; [out[slots[j]].append((ids[i], float(C[i, slots[j]]))) for i, j in zip(a, b)]
    return [[f for f, _ in o] for o in out], [[c for _, c in o] for o in out], of
if __name__ == '__main__':
    W, C, of = assign()
    for (t, a, b), w, c in zip(WALLS, W, C): c = np.array(c); print(f'{t:24s} shows it {int((c < 1).sum()):3d}  something like it {int(((c >= 1) & (c < 30)).sum()):3d}  neither {int((c >= 30).sum()):3d}')
    print('one of each:', [sorted(of[f] & set(ONE)) for f in W[-1]])
