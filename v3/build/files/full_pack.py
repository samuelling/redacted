"""Writes the whole documents for the page: data/docs/<k>.gz, about 400 KB of text each before packing, a line for every file (its number less the one before, its kind and
state, its day, its words), and data/docs/at.json: the number each block begins with, and how many files come before it. Then the words for the sheets you can get near:
data/files/lawn/<x>_<y>.gz for blocks of 40 by 32 sheets of the lawn, data/files/<place>.gz for the loose sheets of a place, in order. A sheet's line is '' (out of reach),
'#' (set aside: struck whole), '=' (a picture), '.' (nothing that could be read), or its own page, as much as a sheet of 28 lines of 40 letters will hold."""
import sys, json, gzip, zlib, pickle, pathlib, re, bisect, collections, multiprocessing as mp, numpy as np
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); from pack_lib import known, b36; import sheets as H
FULL = pathlib.Path('/home/claude/work/full'); DATA = HERE.parents[1] / 'data'; DOCS = DATA / 'docs'; OUT = DATA / 'files'; LAST = 2731783; RAW = 400_000; C, R = 40, 28; fs = {}
def words(e):
    f = fs.get(e[3]) or fs.setdefault(e[3], open(e[3], 'rb')); f.seek(e[4]); return f.read(e[2]).decode('utf-8', 'ignore').replace('\t', ' ').replace('\n', ' ')
LET = re.compile(r'[^\W\d_]{2,}'); BAR = re.compile('~([a-z])')
LATE = {n: k for k, w in (('S', 'sex'), ('M', 'aside')) for n in json.loads((FULL / 'late.json').read_text())[w]} if (FULL / 'late.json').exists() else {}          # what check.py still found in them as they will be shown
def state(how, e):
    """L a photograph that has been looked at, P one that has not, S and M set aside, N nothing to read, '' may be read"""
    if how in 'LP' and how: return how
    if e is None: return 'N'
    if e[1]: return 'SM'[e[1] - 1]
    if e[0] in LATE: return LATE[e[0]]
    return ''
def pack(a):
    k, rows = a; L = []; prev = 0
    for n, t, d, how, e in rows:
        x = words(e) if e is not None and not how else ''
        if not how and not LET.search(BAR.sub(' ', x)): x = ''; how = 'N'
        L.append('\t'.join((b36(n - prev), t + how, b36(d) if d is not None else '', x)).rstrip('\t')); prev = n
    z = gzip.compress('\n'.join(L).encode(), 9, mtime=0); (DOCS / f'{k}.gz').write_bytes(z); return len(z), sum(1 for l in L if l.count('\t') == 3)
def fit(x):
    """as much of a page as goes on a sheet, by the same rules as print.js"""
    rows = 0; o = []
    for para in x.split('\v'):
        ws = BAR.sub(lambda m: '\x01' * (ord(m.group(1)) - 96), para).split(' '); src = para.split(' '); l = 0; taken = 0
        for w in ws:
            n = len(w)
            if l and l + 1 + n > C: rows += 1; l = 0
            if rows >= R: break
            while n > C: n -= C; rows += 1
            l = l + 1 + n if l else n; taken += 1
        o.append(' '.join(src[:taken])); rows += 1
        if rows >= R: break
    return '\v'.join(o).rstrip('\v ')
def page(x, p, q):
    if q == 1: return x.replace('\f', '\v')
    P = [s for s in x.split('\f')]
    if abs(len(P) - q) <= 1 and len(P) > 1: return P[min(p, len(P)) - 1].strip('\v ')
    x = x.replace('\f', '\v')
    if p == 1: return x
    a = int((p - 1) / q * len(x)); c = x.find('\v', a, a + 240); a = c + 1 if c >= 0 else x.find(' ', a) + 1; return x[a:a + 2600].lstrip('\v ')
need = None
def cut(e_):
    n, e, pages, q = e_; x = words(e); return [(n + p - 1, fit(page(x, p, q))) for p in pages]
if __name__ == '__main__':
    st, types, ti, *_ = known(); I = {e[0]: e for e in pickle.load(open(FULL / 'index.pkl', 'rb'))}; rows = [(n, b36(ti.get(t, 0)), d, state(how, I.get(n)), I.get(n)) for n, t, d, how, x in st]; print(collections.Counter(r[3] for r in rows))
    if 'sheets' not in sys.argv:
        DOCS.mkdir(exist_ok=True); [p.unlink() for p in DOCS.glob('*.gz')]; B, cur, s = [], [], 0
        for r in rows:
            z = r[4][2] if r[4] is not None and not r[3] else 0
            if cur and s + z > RAW and s > RAW * .3: B.append(cur); cur, s = [], 0
            cur.append(r); s += z + 10
        B.append(cur); at, n = [], 0
        for b in B: at.append([b[0][0], n]); n += len(b)
        with mp.Pool(2) as p: Z = p.map(pack, enumerate(B), chunksize=4)
        flat = []; pa = pn = 0
        for a, n_ in at: flat += [a - pa, n_ - pn]; pa, pn = a, n_
        json.dump(dict(files=len(rows), whole=sum(z[1] for z in Z), at=flat), open(DOCS / 'at.json', 'w'), separators=(',', ':')); print(len(B), 'blocks', round(sum(z[0] for z in Z) / 1e6, 1), 'MB, the largest', max(z[0] for z in Z) // 1000, 'KB;', sum(z[1] for z in Z), 'documents whole'); [p.unlink() for p in OUT.glob('*.gz') if p.stem.isdigit()]
    if 'docs' in sys.argv: sys.exit()
    first = np.array([r[0] for r in rows]); end = np.append(first[1:], LAST + 1); id_, g = H.lawn(); nums = (id_ * 1571 + 90210) % LAST + 1; hall = H.halls(); want = np.unique(np.concatenate([nums[g]] + [H.page_no(v) for v in hall.values()])); at = np.searchsorted(first, want, 'right') - 1; need = {}
    for n, i in zip(want.tolist(), at.tolist()):
        r = rows[i]
        if not r[3]: need.setdefault(i, []).append(n - r[0] + 1)
    J = [(rows[i][0], rows[i][4], P, int(end[i] - first[i])) for i, P in need.items()]; own = {}
    with mp.Pool(2) as p: [own.update(o) for o in p.imap_unordered(cut, J, chunksize=400)]
    print(len(own), 'pages cut, on average', round(sum(map(len, own.values())) / len(own)), 'letters')
    def line(n):
        r = rows[int(np.searchsorted(first, n, 'right') - 1)]
        if r[3]: return {'S': '#', 'M': '#', 'P': '=', 'L': '=', 'N': '.'}[r[3]]
        x = own.get(n, ''); return 'p\t' + x if LET.search(BAR.sub(' ', x)) or len(x) > 8 else '.'
    (OUT / 'lawn').mkdir(exist_ok=True); [p.unlink() for p in (OUT / 'lawn').glob('*.gz')]; bx, by = id_[g] % 1884 // 40, id_[g] // 1884 // 32; blocks = sorted(set(zip(bx.tolist(), by.tolist()))); gs = set(id_[g].tolist()); tot = 0; c = collections.Counter()
    for X, Y in blocks:
        L = []
        for j in range(32):
            for i in range(40): k = (Y * 32 + j) * 1884 + X * 40 + i; L.append(line(int(nums[k])) if X * 40 + i < 1884 and k < LAST and k in gs else '')
        c.update(l[:1] for l in L); z = gzip.compress('\n'.join(L).encode(), 9, mtime=0); (OUT / f'lawn/{X}_{Y}.gz').write_bytes(z); tot += len(z)
    print(len(blocks), 'blocks', round(tot / 1e6, 1), 'MB', c)
    for z_, v in hall.items(): z = gzip.compress('\n'.join(line(int(n)) for n in H.page_no(v)).encode(), 9, mtime=0); (OUT / f'{z_}.gz').write_bytes(z); print(z_, len(z) // 1000, 'KB')
