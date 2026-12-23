"""Every file number in the release: which file it is a page of, what kind of file, when, and what the sieve lets through of how it begins.
Then, for each household word, sentences the files have it in. No text is looked at that a keyword count set aside (flags.py)."""
import duckdb, re, re2, sys, pathlib, collections, pickle, hashlib, datetime, multiprocessing as mp
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); import sieve as S; from words import WORDS
W = pathlib.Path('/home/claude/work/text'); EPOCH = datetime.date(1980, 1, 1)
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
D1, D2, D3, D4 = re.compile(r'\b((?:19|20)\d\d)-(\d\d?)-(\d\d?)\b'), re.compile(r'\b(\d\d?)/(\d\d?)/((?:19|20)?\d\d)\b'), re.compile(r'\b([A-Z][a-z]{2})[a-z]*\.? (\d\d?)(?:st|nd|rd|th)?,? +((?:19|20)\d\d)\b'), re.compile(r'\b(\d\d?) ([A-Z][a-z]{2})[a-z]*\.?,? ((?:19|20)\d\d)\b')
def date(s):
    for r, o in ((D1, 'ymd'), (D3, 'mdy'), (D4, 'dmy'), (D2, 'mdy')):
        m = r.search(s or '')
        if not m: continue
        g = dict(zip(o, m.groups()))
        try:
            y = int(g['y']); y += (2000 if y < 40 else 1900) if y < 100 else 0; mo = MON[g['m'].lower()] if g['m'].isalpha() else int(g['m']); d = datetime.date(y, mo, int(g['d']))
            if datetime.date(1985, 1, 1) < d < datetime.date(2026, 2, 1): return (d - EPOCH).days
        except (ValueError, KeyError): pass
    return None
ALL = re2.compile(r'(?i)\b(?:' + '|'.join(p for _, p, _ in WORDS.values() if '(?!x)x' not in p) + r')\b'); ONE = [(w, re.compile(r'(?:' + p + r')$', re.I)) for w, (_, p, _) in WORDS.items() if '(?!x)x' not in p]; memo = {}
def whose(s):
    s = s.lower()
    if s not in memo: memo[s] = [w for w, r in ONE if r.match(s)]
    return memo[s]
END = re.compile(r'[.!?](?=\s|$)|\n\s*\n')
def around(t, a, b):
    lo = max(0, a - 170); e = [m.end() for m in END.finditer(t, lo, a)]; i = e[-1] if e else (lo if lo == 0 else t.find(' ', lo, a) + 1); m = END.search(t, b, b + 170); j = m.end() if m else min(len(t), b + 150); 
    if not m and j < len(t): j = max(b, t.rfind(' ', b, j))
    if len(t[i:j].split()) < 6:
        m = END.search(t, j + 1, j + 160); j = m.end() if m else j
    return t[i:j].strip()
def run(f):
    c = duckdb.connect(str(W / 'files.duckdb'), read_only=True); c.execute("set memory_limit='1800MB'; set threads=1"); rec, cand, cnt = {}, collections.defaultdict(list), collections.defaultdict(set)
    q = c.execute(f"select f.num, f.typ, f.dt, substr(d.full_text, 1, 14000), f.sex, f.mi, f.photo, f.ch from read_parquet('{f}') d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\\d+)$', 1) as integer) where coalesce(d.char_count, 0) = coalesce(f.ch, 0) and coalesce(d.ocr_source, '') = coalesce(f.src, '')")
    while True:
        R = q.fetchmany(4000)
        if not R: break
        for num, typ, dt, t, sex, mi, photo, ch in R:
            t = t or ''; em = S.looks_email(t); day = date(dt) or date(t[:500])
            if sex or mi or photo: rec[num] = (typ, em, day, None); continue
            u = S.clean(t); sub, body = S.email(u) if em else ('', u); a = S.sieve(sub, 9, True)[0] if sub else ''; b = S.sieve(body, 22, not em)[0]; rec[num] = (typ, em, day, a + '\n' + b if em else b)
            v = re.sub(r'(?<!\n)\n(?!\n)', ' ', body if em else u); seen = set()
            for m in ALL.finditer(v):
                for w in whose(m.group()):
                    cnt[w].add(num)
                    if w in seen: continue
                    seen.add(w); s = around(v, *m.span()); x, ok, bad = S.sieve(s, 34)
                    if 6 <= ok + bad <= 30 and ok >= .72 * (ok + bad) and re.search(r'(?<![~\w])' + re.escape(m.group()) + r'(?!\w)', x): cand[w].append((num, x, ok, bad, em))
    for w, L in cand.items(): L.sort(key=lambda r: hashlib.md5(r[1].encode()).digest()); cand[w] = L[:2500]
    return rec, dict(cand), {w: len(s) for w, s in cnt.items()}
if __name__ == '__main__':
    F = sorted(map(str, W.glob('*.parquet')), key=lambda f: -pathlib.Path(f).stat().st_size); rec, cand, cnt = {}, collections.defaultdict(list), collections.Counter()
    with mp.Pool(2) as p:
        for i, (a, b, n) in enumerate(p.imap_unordered(run, F)): rec.update(a); [cand[w].extend(L) for w, L in b.items()]; cnt.update(n); print(i, len(rec), sum(map(len, cand.values())), flush=True)
    pickle.dump(rec, open(W / 'rec.pkl', 'wb'), 4); pickle.dump((dict(cand), cnt), open(W / 'cand.pkl', 'wb'), 4)
