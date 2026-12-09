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
HALLS = [  # room, file, rows (centre height above the floor), the long side of a photograph, the gap between frames, walls
    ('center_hall', 'ground', [2.72], .78, .34, 'NS'),
    ('hall2', 'second', [1.3, 2.13, 2.96], .66, .28, 'NS'),      # a salon hang: three rows on the tall panels
    ('hall3', 'third', [1.25, 2.1], .62, .28, 'NS'),
    ('landing2', 'second', [1.3, 2.13, 2.96], .66, .28, 'WEN'),  # the stair landings (9 Dec 2026): the rest, round the walls
    ('landing3', 'third', [1.25, 2.05], .62, .28, 'WEN'),
]
KEEP = {'landing2': [(8.2, 11.35, 1.5)], 'landing3': [(8.2, 11.35, 1.5)]}   # the lift: keep the walls by its doors bare
order, seen = [], set()
for key in sorted(gal, key=lambda k: (-len(gal[k]), k)):         # the kinds with the most photographs first, each kind together
    for f, ds in gal[key]:
        if f not in seen and (D / 'photos' / f'{f}.jpg').exists(): seen.add(f); order.append((key, f, ds))


def size(f, L):
    w, h = Image.open(D / 'photos' / f'{f}.jpg').size; s = L / max(w, h); return w * s, h * s


frames, works, at = [], [], 0
for room, set_, rows, L, gap, walls in HALLS:
    j = json.load(open(D / f'{set_}.json')); r = j['rooms'][room]; xs = [p[0] for p in r['outline']]; ys = [p[1] for p in r['outline']]
    x0, x1, y0, y1, z = min(xs), max(xs), min(ys), max(ys), r.get('z', 0)
    doors = [d for d in j['doors'] if room in (d['a'], d['b']) and d.get('y') is not None]
    first = at; pts = []
    for side in walls:
        # each wall: where it stands, which way it runs, which way it faces; a door in it, or the lift near it, is kept clear
        if side in 'NS':
            y = y1 - .012 if side == 'N' else y0 + .012; n = (0, -1) if side == 'N' else (0, 1); a0, a1 = x0, x1
            busy = [(d['x'], d['w']) for d in doors if abs(d['y'] - y) < 1.0] + [(kx, kw) for kx, ky, kw in KEEP.get(room, []) if abs(ky - y) < 1.2]
            at_ = lambda u: (u, y)
        else:
            x = x0 + .012 if side == 'W' else x1 - .012; n = (1, 0) if side == 'W' else (-1, 0); a0, a1 = y0, y1
            busy = [(d['y'], d['w']) for d in doors if d.get('x') is not None and abs(d['x'] - x) < 1.0 and d.get('wall') == 'x'] + [(ky, kw) for kx, ky, kw in KEEP.get(room, []) if abs(kx - x) < 1.2]
            at_ = lambda u, x=x: (x, u)
        u = a0 + .6
        while u < a1 - .6 and at < len(order):
            fw, fh = size(order[at][1], L)
            if room in KEEP and u + fw > a1 - .6: break               # (the halls were hung before this check, and keep their hang)
            if any(abs(u + fw / 2 - bu) < bw / 2 + .45 + fw / 2 for bu, bw in busy): u += .25; continue
            cu = u + fw / 2
            for zc in rows:
                if at >= len(order): break
                key, f, ds = order[at]; fw2, fh2 = size(f, L); cx, cy = at_(cu)
                frames.append(dict(room=room, f=f, ds=ds, key=key, c=[round(cx, 3), round(cy, 3), round(z + zc, 3)], n=list(n), w=round(fw2, 3), h=round(fh2, 3))); at += 1
            cx, cy = at_(cu); pts.append([round(cx + n[0], 2), round(-(cy + n[1]), 2)]); u += fw + gap
    n_ = at - first
    if n_: works.append(dict(id=f'work_{room}_photographs', room=room, title='The Searches', key='photographs',
                      medium=f'{n_} photographs taken by the FBI in the searches, framed and hung, grouped by what they show. Each was looked at before it was hung: no one is in it.',
                      note='Click a photograph for its file number and the file at justice.gov.', pts=pts[::3]))
json.dump(dict(works=works, frames=frames), open(D / 'hang.json', 'w'), separators=(',', ':'))
(D / 'hang').mkdir(exist_ok=True)
for fr in frames:                                                 # the walls' 384-pixel copies, from the looked-at photographs only
    t = D / 'hang' / f"{fr['f']}.jpg"
    if not t.exists(): im = Image.open(D / 'photos' / f"{fr['f']}.jpg").convert('RGB'); im.thumbnail((384, 384)); im.save(t, quality=80)
print(len(frames), 'photographs hung:', {w['room']: int(w['medium'].split()[0]) for w in works}, 'of', len(order))
