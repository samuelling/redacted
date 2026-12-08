"""Blank the file number on any placed object whose photograph the describing models' content filters refused.

    python3 strip_refused.py REFUSED.json FLOOR.json [FLOOR.json ...]

REFUSED.json is the private list of those file numbers (it is not published). The census leaves such files out
(build_manifest.py); this is the same rule applied to an export made from an older install.
"""
import json, sys
refused = set(json.load(open(sys.argv[1])))
for path in sys.argv[2:]:
    j = json.load(open(path)); n = 0
    for items in j.get('placed', {}).values():
        for it in items:
            if it.get('efta') in refused: it['efta'] = ''; it['ds'] = ''; n += 1
    json.dump(j, open(path, 'w'), separators=(',', ':')); print(path, n, 'blanked')
