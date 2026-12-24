"""Adds to the list of things (data/files/words.json) what the check against the files found missing: the household's own Oval Office and Blue Room, the aeroplanes, boats, carts and
plant, and the kinds of paper the house ran on. things.json holds the lines, all of them read, with the workers' names struck. Lines whose file has since been set aside are left out."""
import json, pathlib, gzip, bisect, re, sys
sys.argv = sys.argv[:1]; HERE = pathlib.Path(__file__).parent; D = HERE.parents[1] / 'data'; T = json.load(open(HERE / 'things.json')); J = json.load(open(D / 'files/words.json')); at = json.load(open(D / 'docs/at.json'))
gal = {int(e[0][4:]) for v in json.load(open(HERE.parents[2] / 'v2/data/gallery.json')).values() for e in v}; acc = lambda L: (lambda o: [o.append((o[-1] if o else 0) + d) for d in L] and o)([]); A = acc(at['at'][0::2]); part = {}; shut, opened = set(acc(at['shut'])), set(acc(at['open']))
def head(n):
    """kind and day of the file n, or None if it cannot be read here"""
    k = bisect.bisect_right(A, n) - 1
    if k not in part:
        m = 0; o = part[k] = {}
        for l in gzip.open(D / f'docs/{k}.gz', 'rt', encoding='utf-8', newline='').read().split('\n'): f = l.split('\t'); m += int(f[0], 36); o[m] = f
    f = part[k].get(n)
    if f is None or n in shut or (re.search('[A-Z]$', f[1] if len(f) > 1 else '') and n not in opened) or (len(f) < 4 and n not in opened): return None
    return int(re.sub('[A-Z]$', '', f[1]) or '0', 36), int(f[2], 36) if len(f) > 2 and f[2] else None
# kind in things.json: (word, label, how it is said, lines and pictures already there: before, after or none)
MAP = dict(oval_office=('oval_office', 'The other Oval Office', 'the Oval Office', ''), blue_room=('blue_room', 'The other Blue Room', 'the Blue Room', ''), boeing_727=('boeing', 'Boeing 727', 'the 727', ''), gulfstream=('gulfstream', 'Gulfstream', 'a Gulfstream', ''), helicopters=('helicopter', 'Helicopters', 'a helicopter', ''), boats=('boat', 'Boats', 'a boat', 'after'), barge=('barge', 'The barge', 'the barge', ''),
 jet_skis=('jetski', 'Jet skis', 'jet skis', ''), cars=('car', 'Cars', 'a car', 'after'), carts=('golfcart', 'Golf carts', 'golf carts', ''), earthmovers=('digger', 'Diggers and tractors', 'a digger, a bulldozer or a tractor', ''), trucks_plant=('truck', 'Crane and trucks', 'a crane or a truck', ''), generators=('generator', 'Generators', 'a generator', 'after'), containers=('container', 'Containers', 'a container', ''), tanks=('bigtank', 'Tanks', 'a tank', ''),
 palms=('palm', 'Palm trees', 'palm trees', ''), statues=('statue', 'Statues', 'a statue', ''), piano=('piano', 'Pianos', 'a piano', 'after'), pool=('pool', 'The pools', 'the pool', ''), dock=('dock', 'The dock', 'the dock', ''), sundial=('sundial', 'The sundial', 'the sundial', ''), dome=('dome', 'The gold dome', 'the gold dome', ''), flagpoles=('flagpole', 'Flagpoles', 'a flagpole', ''), safe=('safe', 'Safes', 'a safe', 'after'), hangar=('hangar', 'The hangar', 'the hangar', ''),
 important_message=('message', None, None, 'after'), dental_chair=('dentist', None, None, 'photos'), african_masks=('mask', None, None, 'photos'), kleenex=('tissue', None, None, 'after'), confidential=('notice', 'The notice at the foot', 'that they are confidential', ''), wire_order=('wire', 'Orders to wire money', 'a wire', ''), approval=('approval', 'May I have your approval', 'approval', ''), manifest=('wheels', 'Wheels up', 'wheels up', ''), place_card=('placecard', 'Place cards', 'place cards or a guest list', ''),
 household_manual=('manual', 'The household manual', 'the household manual', ''), visa=('visa', 'Visas', 'a visa', ''), envelope=('envelope', 'Envelopes', 'an envelope', 'after'), tuition=('tuition', 'Tuition bills', 'tuition', ''), budget=('budget', 'The household budget', 'the budget', ''), cello=('cello', 'A cello', 'a cello', ''), blackboard=('blackboard', 'The blackboard', 'the blackboard', ''), press=('comment', 'No comment', 'a request for comment, or staying off the record', ''))
W = J['words']; out = 0; new = 0
for k, (w, lab, said, old) in MAP.items():
    v = T[k]; L = []
    for n, x in v['lines']:
        h = head(n)
        if h is None: out += 1; continue
        L.append([n, x, h[0], h[1]])
    was = W.get(w); P = [n for n in v.get('photos', []) if n in gal]
    if was: seen = {l[0] for l in L}; t = L + ([] if old == 'photos' else [l for l in was['t'] if l[0] not in seen]); p = P + [n for n in was['p'] if n not in P]; was.update(t=t, p=p, n=len(p), c=max(was['c'], v['count']) if old != 'photos' else v['count'] if w != 'mask' else was['c'], **({'l': lab, 'q': said} if lab else {}))
    else: W[w] = dict(l=lab, q=said, c=v['count'], n=len(P), p=P, t=L); J['order'].append(w); new += 1
json.dump(J, open(D / 'files/words.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(new, 'new kinds;', out, 'lines left out;', len(W), 'kinds,', sum(len(v['t']) for v in W.values()), 'lines')
