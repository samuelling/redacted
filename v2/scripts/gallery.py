"""Give the placed objects their photographs: only ones that have been looked at.

    python3 gallery.py GALLERY.json FLOOR.json [FLOOR.json ...]

GALLERY.json (v2/data/gallery.json) holds, for each kind of object, the photographs of it that were looked at one by
one and show nobody: {"sign": [["EFTA00000283", "DataSet1"], ...]}. Those are the photographs the page shows and the
only ones an object may link to. The automated screens are not enough for this: of 157 photographs that passed all
four, nine showed people.

Each object of a kind takes the next photograph in that kind's gallery, round and round. An object of a kind with no
gallery yet keeps its file number only if that photograph is in some gallery; otherwise it has no number and no link.
Run again whenever the gallery grows: nothing needs re-baking. Pages (which link to text files by design), things with
their own note or address, and the lawn's plants (the nursery invoice, a document) are left alone.
"""
import json, sys
G = json.load(open(sys.argv[1])); seen = {k for L in G.values() for k, _ in L}; KEEP = {'EFTA01734105'}
OWN = {'sculpture'}          # kinds whose objects each stand for one particular photograph: they keep their own or have none
for path in sys.argv[2:]:
    j = json.load(open(path)); n = off = 0; at = {}
    for name, items in j.get('placed', {}).items():
        for it in items:
            if it.get('kind') == 'page' or it.get('url') or it.get('info') or it.get('efta') in KEEP: continue
            key = it.get('key') or (name if name in G else None); L = G.get(key)
            if it.get('efta') in seen and (key in OWN or not L): n += 1
            elif L and key not in OWN: i = at.get(key, 0); it['efta'], it['ds'] = L[i % len(L)]; at[key] = i + 1; n += 1
            elif it.get('efta'): it['efta'] = ''; it['ds'] = ''; off += 1
    json.dump(j, open(path, 'w'), separators=(',', ':')); print(path, n, 'objects linked to a photograph that was looked at;', off, 'links removed')
