"""Writes what the page fetches: data/files/<block>.gz, a line for each file whose first page is in that block of 4,096 numbers, and data/files/words.json."""
import pickle, re, sys, collections, gzip, json, pathlib, duckdb
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); from words import WORDS, SAID, C; import sieve as S; from pick_lines import best, cnt
W = pathlib.Path('/home/claude/work/text'); OUT = HERE.parents[1] / 'data/files'; OUT.mkdir(exist_ok=True); V2 = HERE.parents[2] / 'v2/data'; CH = 4096; LAST = 2731783; D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
from pack_lib import known, b36; R, types, ti, G, have, num = known()
rows = [(n, b36(ti.get(t, 0)) + how, b36(d) if d is not None else '', x) for n, t, d, how, x in R]; ds2 = sorted(r[0] for r in rows); total = 0; j = 0; import bisect; firsts = [r[0] for r in rows]
for p in OUT.glob('*.gz'):
    if p.stem.isdigit(): p.unlink()          # the others are sheets.py's
for k in range((LAST - 1) // CH + 1):
    a, b = k * CH + 1, min(LAST, (k + 1) * CH); i0 = max(0, bisect.bisect_right(firsts, a) - 1); i1 = bisect.bisect_right(firsts, b); q = rows[i0:i1]; L = []; prev = 0
    for n, t, d, x in q: L.append('\t'.join((b36(n - prev), t, d, x)).rstrip('\t')); prev = n
    if i1 < len(rows): L.append(b36(rows[i1][0] - prev))
    z = gzip.compress('\n'.join(L).encode(), 9, mtime=0); (OUT / f'{k}.gz').write_bytes(z); total += len(z)
print(k + 1, 'blocks', round(total / 1e6, 1), 'MB')
# ---- the words
KEEP = json.load(open(HERE / 'keep.json')); wj = {}          # the lines that have been read over; no others are used
rd = {r[0]: r for r in R}
for w, (lab, pat, gal) in WORDS.items():
    P = []; [P.append(num(e[0])) for k in gal.split() for e in G[k] if num(e[0]) in have and num(e[0]) not in P]; T = []; keys = []
    for s, n, x in best(w, 400):
        if n in KEEP.get(w, []) and not rd[n][3] and n not in keys: keys.append(n); T.append([n, x, ti.get(rd[n][1], 0), rd[n][2]])
    if P or T: wj[w] = dict(l=lab, q=SAID.get(w, ''), c=cnt.get(w, 0), n=len(P), p=P, t=T)
info = json.load(open('/home/claude/work/heap_info.json')); Z = json.load(open(OUT.parent / 'east/zone.json'))['heap']; da = json.load(open(OUT.parent / 'east/zone.json')); hk = []; i = 0
def faces(k): return [(l['i'], bool('uv' in l)) for l in k['lods']]
for K in Z['kinds']:
    fl = [ (Z['db'] if 'uv' in l else Z['da'])[l['i']] if isinstance(Z.get('da'), list) else None for l in K['lods']]; near = 'uv' in K['lods'][0]; nf = fl[0][1] * fl[0][2] // 3; lo = K['lods'][0]['q'][:3]
    while i < len(info) and not (info[i]['near'] == near and info[i]['f'][0 if near else 1] == nf and max(abs(a - b) for a, b in zip(info[i]['lo'], lo)) < .02): i += 1
    assert i < len(info), len(hk); hk.append(C[info[i]['c']]); i += 1
stand = [r[0] for r in R if re.fullmatch(r'(?:native placeholder\s+)?no images produced', r[4].replace('\v', ' ').strip().lower())]; print(len(stand), 'pages that stand for something else'); stand = [stand[int(i * len(stand) / 2000)] for i in range(2000)] if len(stand) > 2000 else stand
# the hidden cameras, and the boxes they went into
SP = json.load(open(HERE / 'hidden.json')); import index as IX; con = duckdb.connect(str(W / 'files.duckdb'), read_only=True); HL = []
for n, pat in SP:
    t = con.execute("select full_text from read_parquet('/home/claude/work/text/*.parquet') where file_key = ? order by length(full_text) desc limit 1", ['EFTA%08d' % n]).fetchone()[0]; assert not rd[n][3], n; v = re.sub(r'(?<!\n)\n(?!\n)', ' ', S.clean(t)); m = re.search(pat, v, re.I); x = S.sieve(v[m.start():m.end()], 60)[0]; x = x[:1].upper() + x[1:]; HL.append([n, x, ti.get(rd[n][1], 0), rd[n][2]]); print('  ', n, x)
hc = con.execute("select count(distinct file_key) from read_parquet('/home/claude/work/text/*.parquet') where file_key like 'EFTA%' and regexp_matches(full_text, '(?i)hidden camera|kleenex')").fetchone()[0]
wj['hidden'] = dict(l='Tissues', q='hidden cameras or Kleenex', c=hc, n=wj['tissue']['n'], p=wj['tissue']['p'][:14], t=HL + [t for t in wj['tissue']['t'] if re.search('kleenex|tissue', t[1], re.I) and t[0] not in [h[0] for h in HL]][:4])
for w_ in wj.values():
    for t_ in w_['t']: t_[1] = re.sub(r'\s*,+\s*\.$', '.', t_[1]).strip()
ord_ = list(wj); second = {}; st = {u[:10]: C.get(m) for u, m in json.load(open(HERE / 'stock_names.json')).items()}
for k in json.load(open(OUT.parent / 'second/zone.json'))['kinds']:
    a, _, u = k.partition('_'); second[k] = st.get(u) if a in ('seat', 'floor') else dict(sweater='sweater', coat='jacket', cardigan='sweater', scarf='scarf', shirt='shirt', dress='dress').get(re.sub(r'\d+$', '', u).strip('_'))
print('second without a word:', [k for k, v in second.items() if not v or v not in wj][:9]); green = {k: C.get(k[3:].replace('ph_', '')) for k in json.load(open(OUT.parent / 'green/zone.json'))['kinds'] if k.startswith('st_')}; print(green)
json.dump(dict(types=types, words=wj, heap=[ord_.index(w) if w in wj else -1 for w in hk], order=ord_, kin={**second, **green}, stand=stand), open(OUT / 'words.json', 'w'), separators=(',', ':'), ensure_ascii=False); print('words.json', (OUT / 'words.json').stat().st_size // 1000, 'KB', {w: (v['n'], len(v['t'])) for w, v in wj.items()})
