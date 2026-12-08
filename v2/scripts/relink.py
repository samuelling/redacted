"""An object may link only to a photograph that has been looked at and shows nobody.

    python3 relink.py VIEWED.json FLOOR.json [FLOOR.json ...]

VIEWED.json lists the photographs looked at one by one and found to show no person (the gallery). Any placed
object whose file number is not on it loses the number, and so the link. The automated screens are not enough:
of 157 photographs that passed all four, nine showed people. Pages in the Oval Office link to text files by design and are left alone.
"""
import json, sys
ok = set(json.load(open(sys.argv[1]))) | {'EFTA01734105'}       # and the nursery invoice, which is a document: the lawn's plants link to it
for path in sys.argv[2:]:
    j = json.load(open(path)); n = t = 0
    for items in j.get('placed', {}).values():
        for it in items:
            if not it.get('efta') or it.get('kind') == 'page' or it.get('url') or it.get('info'): continue
            t += 1
            if it['efta'] not in ok: it['efta'] = ''; it['ds'] = ''; n += 1
    json.dump(j, open(path, 'w'), separators=(',', ':')); print(path, n, 'of', t, 'links removed')
