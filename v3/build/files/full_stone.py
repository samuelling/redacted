"""The files held back, in the order in which they cover the Monument: pictures nobody has looked at, files without a word that could be read, pages that stand for something that is not paper, files with sexual language that may be about somebody, files set aside.
The last three kinds carry their numbers: each opens its own file at justice.gov, all of it words, or the one line "No Images Produced". A picture's facet knows only which data set it is in. Reads the blocks as they are published (heads only). Writes data/stone.json."""
import gzip, json, re, pathlib
D = pathlib.Path(__file__).resolve().parents[2] / 'data'; at = json.load(open(D / 'docs/at.json')); acc = lambda L: (lambda o: [o.append((o[-1] if o else 0) + d) for d in L] and o)([]); opened, shut = set(acc(at['open'])), set(acc(at['shut'])); K = {k: [] for k in 'PNVSM'}
for k in range(len(at['at']) // 2):
    n = 0
    for l in gzip.open(D / f'docs/{k}.gz', 'rt'):
        f = l.rstrip('\n').split('\t'); n += int(f[0], 36); h = re.sub('[^A-Z]', '', f[1]) if len(f) > 1 else ''
        if n in shut: h = 'P'
        elif n in opened: continue
        elif len(f) > 3 and re.match(r'(?i)(?:native placeholder\W+)?no images produced', f[3]): h = 'V'
        if h in K: K[h].append(n)
SETS = [1, 3159, 3858, 5587, 8409, 8529, 9016, 9676, 39025, 1262782, 2212883, 2730265]; per = lambda L: [sum(a <= n < b for n in L) for a, b in zip(SETS, SETS[1:] + [10 ** 9])]; delta = lambda L: [b - a for a, b in zip([0] + L, L)]
json.dump(dict(n=[len(K[k]) for k in 'PNVSM'], p=per(K['P']), w=per(K['N']), v=delta(K['V']), s=delta(K['S']), m=delta(K['M'])), open(D / 'stone.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in K.items()}, sum(map(len, K.values())), (D / 'stone.json').stat().st_size)

# the place itself knows how many there are, too
z = D / 'lawn_s/zone.json'
if z.exists(): s = z.read_text(); a = re.search(r'("stone":\s*\{[^{}]*?"n":\s*)\[[^\]]*\]', s); a and z.write_text(s[:a.start()] + a.group(1) + json.dumps([len(K[k]) for k in 'PNVSM']) + s[a.end():])
