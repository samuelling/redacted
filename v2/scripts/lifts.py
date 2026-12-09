"""Give every floor file the lift's current stops.

    python3 v2/scripts/lifts.py PLAN.json FLOOR.json [FLOOR.json ...]

PLAN.json is the house plan house.py writes (OUT_DIR/plan.json). The lift is one shaft; each exported floor carries the
list of its stops, and the page takes the list from whichever floor loads first. When a floor is added, the floors
already published need the new stop and nothing else, so this copies the list into them without a re-bake.
"""
import json, sys
lifts = json.load(open(sys.argv[1]))['lifts']
for path in sys.argv[2:]:
    j = json.load(open(path)); j['lifts'] = lifts; json.dump(j, open(path, 'w'), separators=(',', ':')); print(path, [s['name'] for s in lifts[0]['stops']])
