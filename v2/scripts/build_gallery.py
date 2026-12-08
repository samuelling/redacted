"""Write v2/data/gallery.json from the list of photographs that have been looked at.

    python3 build_gallery.py MANIFEST.json LOOKED_AT.json [LOOKED_AT.json ...] > gallery.json

Each LOOKED_AT.json has "ok": [[file number, data set], ...]: photographs looked at by eye and found to show nobody,
no picture of a person, and nothing else that should not be shown. For every kind of object in the census the gallery
is those of its screened photographs ('refs') that are on the list and whose image is in v2/data/photos.
"""
import json, os, sys
man = json.load(open(sys.argv[1]))['objects']; ok = {}
for p in sys.argv[2:]:
    for k, d in json.load(open(p))['ok']: ok[k] = d
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'photos')
have = {f[:-4] for f in os.listdir(here)}; out = {}
for key, o in man.items():
    L = [[k, d] for k, d in o.get('refs', []) if k in ok and k in have]
    if L: out[key] = L
old = os.path.join(here, '..', 'photos.json')
if os.path.exists(old): out['_theater'] = [[s['f'], f"DataSet{s['ds']}"] for s in json.load(open(old))['shown']]
json.dump(out, sys.stdout, separators=(',', ':'))
