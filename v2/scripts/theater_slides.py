"""The Family Theater's slide list, from the gallery of photographs that were looked at.

    python3 v2/scripts/theater_slides.py v2/data/gallery.json v2/data/photos.json

Every photograph in gallery.json was looked at before it was put there and shows no one, so every one of them can be
projected. The withheld slides already in photos.json (file numbers of photographs whose descriptions mention a person;
only the number is shown, on black) are kept, and fall about one in ten among the rest.
"""
import json, sys
g = json.load(open(sys.argv[1])); out = json.load(open(sys.argv[2]))
seen = {}
for kind in sorted(g):
    for f, ds in g[kind]: seen.setdefault(f, ds)
out['shown'] = [dict(f=f, ds=ds) for f, ds in sorted(seen.items())]
out['counts']['shown'] = len(out['shown'])
out['note'] = ('shown: every photograph in gallery.json, each looked at and showing no one. withheld: a sample of Data Set 1 photographs '
               'whose descriptions mention a person; the piece shows only their file numbers.')
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':')); print(len(out['shown']), 'shown,', len(out['withheld']), 'withheld')
