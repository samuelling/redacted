"""Does every work have what its label says it has?

    python3 v2/scripts/check_placed.py v2/data/manifest.json v2/data/floor.json v2/data/ground.json ...

For each work in each exported floor: how many objects were placed for it, and, for
every census kind among them, how many against how many photographs the census has.
A work with nothing placed is an error (the lifts are the only ones meant to be empty).
A count that differs is printed for a person to read: a fan is a stand and a head, a
pair of boots is two boots, a stack of towels is eight.
"""
import collections, json, sys

census = json.load(open(sys.argv[1]))['objects']; bad = 0
for path in sys.argv[2:]:
    j = json.load(open(path)); n = collections.Counter(); kinds = collections.defaultdict(collections.Counter)
    for name, lst in j['placed'].items():
        for p in lst:
            n[p.get('work')] += 1
            if p.get('key'): kinds[p.get('work')][p['key']] += 1
    print(path)
    for w in j['works']:
        empty = n[w['id']] == 0 and w['title'] != 'Lift'; bad += empty
        diff = {k: f"{v} placed, {census.get(k, {}).get('photos')} photographs" for k, v in kinds[w['id']].items() if census.get(k, {}).get('photos') != v}
        print(f"  {w['room']:14} {w['title'][:24]:24} {n[w['id']]:5}  {'NOTHING PLACED' if empty else ''}{diff or ''}")
sys.exit(1 if bad else 0)
