"""Hang the looked-at photographs in the halls: framed, along the walls, grouped by what they show.

    python3 v2/scripts/hang_photos.py v2/data

Reads gallery.json (every photograph in it was looked at and shows no one), the photographs' sizes from photos/, and the
halls' outlines and doors from ground.json, second.json and third.json; writes hang.json, which the page reads: one work
per hall, and a frame for each photograph with its centre, the wall's normal and its size in metres.
"""
import json, sys
from pathlib import Path
from PIL import Image

D = Path(sys.argv[1]); gal = json.load(open(D / 'gallery.json'))
HALLS = [  # room, file, rows (centre height above the floor), the long side of a photograph, the gap between frames
    ('center_hall', 'ground', [2.72], .78, .34),
    ('hall2', 'second', [1.3, 2.13, 2.96], .66, .28),            # a salon hang: three rows on the tall panels
    ('hall3', 'third', [1.25, 2.1], .62, .28),
]
order, seen = [], set()
for key in sorted(gal, key=lambda k: (-len(gal[k]), k)):         # the kinds with the most photographs first, each kind together
    for f, ds in gal[key]:
        if f not in seen and (D / 'photos' / f'{f}.jpg').exists(): seen.add(f); order.append((key, f, ds))
frames, works, at = [], [], 0
for room, set_, rows, L, gap in HALLS:
    j = json.load(open(D / f'{set_}.json')); r = j['rooms'][room]; xs = [p[0] for p in r['outline']]; ys = [p[1] for p in r['outline']]
    x0, x1, y0, y1, z = min(xs), max(xs), min(ys), max(ys), r.get('z', 0)
    doors = [(d['x'], d['w']) for d in j['doors'] if room in (d['a'], d['b']) and d.get('y') is not None]
    first = at; pts = []
    for y, ny in ((y1 - .012, -1), (y0 + .012, 1)):             # the north wall faces south, the south wall north
        busy = [(dx, dw) for dx, dw in doors if abs([d for d in j['doors'] if room in (d['a'], d['b']) and d['x'] == dx][0]['y'] - y) < 1.0]
        x = x0 + .6
        while x < x1 - .6 and at < len(order):
            key, f, ds = order[at]; w, h = Image.open(D / 'photos' / f'{f}.jpg').size; s = L / max(w, h); fw, fh = w * s, h * s
            if any(abs(x + fw / 2 - dx) < dw / 2 + .45 + fw / 2 for dx, dw in busy): x += .25; continue
            for zc in rows:
                if at >= len(order): break
                key, f, ds = order[at]; w, h = Image.open(D / 'photos' / f'{f}.jpg').size; s = L / max(w, h); fw2, fh2 = w * s, h * s
                frames.append(dict(room=room, f=f, ds=ds, key=key, c=[round(x + fw / 2, 3), round(y, 3), round(z + zc, 3)], n=[0, ny], w=round(fw2, 3), h=round(fh2, 3))); at += 1
            pts.append([round(x + fw / 2, 2), round(-(y + ny * 1.0), 2)]); x += fw + gap
    n = at - first
    works.append(dict(id=f'work_{room}_photographs', room=room, title='The Searches', key='photographs',
                      medium=f'{n} photographs taken by the FBI in the searches, framed and hung, grouped by what they show. Each was looked at before it was hung: no one is in it.',
                      note='Click a photograph for its file number and the file at justice.gov.', pts=pts[::3]))
json.dump(dict(works=works, frames=frames), open(D / 'hang.json', 'w'), separators=(',', ':'))
print(len(frames), 'photographs hung:', {w['room']: int(w['medium'].split()[0]) for w in works}, 'of', len(order))
