"""The numbers in Claude's account (src/account.js): what is open, what is held back and why, how many bars, and the words that are in the release and in nothing that can be read here.
Counts only. Needs the data set (work/text) for the second column of the last. Run it after full_amend.py and full_stone.py. Writes data/account.json."""
import gzip, json, re, glob, pathlib, collections, sys
D = pathlib.Path(__file__).resolve().parents[2] / 'data'; W = '/home/claude/work/text/'; acc = lambda L: (lambda o: [o.append((o[-1] if o else 0) + d) for d in L] and o)([])
WORDS = [('victim', 'victims?'), ('sexual', 'sexual(?:ly)?'), ('trafficking', 'traffick(?:ing|ed|er|ers)'), ('suicide', 'suicides?|suicidal'), ('prostitution', 'prostitut(?:e|es|ed|ion|ing)'), ('minors', 'minors'), ('assault', 'assault(?:s|ed|ing)?'), ('underage', 'under-?age'), ('teenager', 'teen(?:s|age|ager|agers|aged)?'), ('rape', 'rap(?:e|ed|es|ing|ist|ists)'), ('massage', 'massag(?:e|es|ed|ing)|masseuses?')]
R = [re.compile(rf'(?i)\b(?:{r})\b'.encode()) for _, r in WORDS]; at = json.load(open(D / 'docs/at.json')); opened, shut = acc(at['open']), set(acc(at['shut'])); O = set(opened); C = collections.Counter(); here = [0] * len(R); bars = words = 0
BAR = re.compile(rb'(?<!~z)~[a-z]'); ANY = re.compile(rb'~[a-z]'); WORD = re.compile(rb"[A-Za-z\xc3-\xc5][A-Za-z'\x80-\xbf\xc3-\xc5]*|\d[\d.,:/-]*")
def read(x):
    global bars, words
    bars += len(BAR.findall(x)); words += len(WORD.findall(ANY.sub(b' ', x)))
    for i, r in enumerate(R): here[i] += r.search(x) is not None
for k in range(len(at['at']) // 2):
    n = 0
    for l in gzip.open(D / f'docs/{k}.gz').read().split(b'\n'):
        f = l.split(b'\t'); n += int(f[0], 36); h = re.sub(rb'[^A-Z]', b'', f[1]).decode() if len(f) > 1 else ''
        if n in shut: C['P'] += 1; continue
        if n in O: C['open'] += 1; continue
        if h: C[h] += 1; continue
        if len(f) > 3 and re.match(rb'(?i)(?:native placeholder\W+)?no images produced', f[3]): C['V'] += 1; continue
        C['open'] += 1; read(f[3])
for k in range(len(at['cut'])): [read(l) for l in gzip.open(D / f'docs/f{k}.gz').read().split(b'\n') if l]
st = json.load(open(D / 'stone.json')); assert st['n'] == [C[k] for k in 'PNVSM'], (st['n'], C); old = json.load(open(D / 'account.json')) if (D / 'account.json').exists() else {}
if glob.glob(W + '*.parquet'):
    import duckdb; c = duckdb.connect(W + 'files.duckdb', read_only=True); c.execute("set memory_limit='2GB'; set threads=2"); q = ','.join(f"sum(regexp_matches(t, '(?i)\\b(?:{r})\\b')::int)" for _, r in WORDS)
    allof = c.execute(f"select {q} from (select f.num, any_value(d.full_text) t from read_parquet({sorted(glob.glob(W + '*.parquet'))!r}) d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\\d+)$', 1) as integer) where d.full_text is not null and coalesce(d.char_count, 0) = coalesce(f.ch, 0) and coalesce(d.ocr_source, '') = coalesce(f.src, '') group by f.num)").fetchone()
else: allof = [g[1] for g in old['gone']]
o = dict(files=at['files'], open=C['open'], looked=C['L'], held=st['n'], bars=bars, words=words, per=round(words / bars), freed=len(opened), forms=int(sys.argv[1]) if len(sys.argv) > 1 else old.get('forms', 0), gone=[[w, int(a), b] for (w, _), a, b in zip(WORDS, allof, here)], sets=[list(t) for t in zip(st['p'], st['w'])])
assert o['open'] + o['looked'] + sum(o['held']) == o['files']; json.dump(o, open(D / 'account.json', 'w'), separators=(',', ':')); print(o)
