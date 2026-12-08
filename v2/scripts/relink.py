"""An object may link only to a photograph with nobody in it.

    python3 relink.py LINKABLE.json FLOOR.json [FLOOR.json ...]

LINKABLE.json (written by build_manifest.py; kept out of the repository) lists the photographs that passed every
screen and whose descriptions put no person in the picture. Any placed object whose file number is not on it
loses the number, and so the link. Pages in the Oval Office link to text files by design and are left alone.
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
