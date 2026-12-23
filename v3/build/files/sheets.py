"""The words for the sheets you can get near: each page's own, through the sieve. By where they lie, so that a step loads little:
data/files/lawn/<x>_<y>.gz for blocks of 40 by 32 sheets of the lawn, data/files/<place>.gz for the loose sheets of a place, in order. A line is '' (out of reach),
'#' (set aside: struck whole), '=' (a picture), '.' (nothing that could be read), e<day> or p, a tab, and the words, bars as ~a to ~z, + if there was more."""
import sys, json, pathlib, pickle, bisect, gzip, collections, re, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); import sieve as S; from pack_lib import b36, status
W = pathlib.Path('/home/claude/work/text'); DATA = HERE.parents[1] / 'data'; OUT = DATA / 'files'; LAST = 2731783; LIM = 36
def page_no(i): i = np.asarray(i, np.uint64); M = np.uint64(0xffffffff); h = (i * np.uint64(2654435761) + np.uint64(7)) & M; h ^= h >> np.uint64(15); h = h * np.uint64(2246822519) & M; h ^= h >> np.uint64(13); h = h * np.uint64(3266489917) & M; h ^= h >> np.uint64(16); return (h % np.uint64(LAST)).astype(np.int64) + 1
def lawn():
    """ids of the sheets within reach, by block"""
    import cv2
    J = json.load(open(DATA / 'lawn_n/zone.json')); n = J['nav']; ok = cv2.imread(str(DATA / 'lawn_n/nav.png'), cv2.IMREAD_UNCHANGED)[:, :, 2] > 127; R = int(4.2 / n['cell']); near = cv2.dilate(ok.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1,) * 2)) > 0
    F = [-188.4, 13, LAST]; id_ = np.arange(LAST); x = F[0] + (id_ % 1884 + .5) * .2; y = F[1] + (id_ // 1884 + .5) * .26; i = ((x - n['o'][0]) / n['cell']).astype(int); j = ((y - n['o'][1]) / n['cell']).astype(int); g = (i >= 0) & (j >= 0) & (i < n['w']) & (j < n['h']); g[g] = near[j[g], i[g]]; return id_, g
def halls():
    o = {}
    for z in ('state', 'dining', 'lawn_n'):
        N = 0; L = []
        for k, K in json.load(open(DATA / z / 'zone.json'))['kinds'].items():
            if re.match(r'sheet\d|ream$', k): L += range(N, N + K['n'])
            N += K['n']
        o[z] = np.array(L)
    return o
def words(t, p, q, em):
    if q > 1 and p > 1: a = int((p - 1) / q * len(t)); t = t[a:a + 1100]; c = re.search(r'\n|\. ', t[:200]); t = t[c.end():] if c else t[t.find(' ') + 1:]; em = False
    else: t = t[:3000]
    u = S.clean(t); sub, body = S.email(u) if em else ('', re.sub(r'(?im)^\s*(?:from|to|cc|bcc|sent|date|subject|importance|attachments?) ?:.*$', '', u) if p > 1 else u); a = S.sieve(sub, 9, True)[0] if sub else ''; b, ok, bad = S.sieve(body, LIM, not em and p == 1); b = b.rstrip()
    return ((a + '\n' + b) if em else b) + ('+' if ok + bad >= LIM else '')
def run(f):
    import duckdb
    need = pickle.load(open(W / 'need.pkl', 'rb')); c = duckdb.connect(str(W / 'files.duckdb'), read_only=True); c.execute("set memory_limit='1500MB'; set threads=1"); o = {}
    q = c.execute(f"select f.num, d.full_text from read_parquet('{f}') d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\\d+)$', 1) as integer) where not f.sex and not f.mi and not f.photo and coalesce(d.char_count, 0) = coalesce(f.ch, 0) and coalesce(d.ocr_source, '') = coalesce(f.src, '')")
    while True:
        R = q.fetchmany(3000)
        if not R: break
        for n, t in R:
            if n in need and t: pg, em = need[n]; [o.__setitem__((n, p), words(t, p, pg[1], em)) for p in pg[0]]
    return o
if __name__ == '__main__':
    st = status(); first = np.array([r[0] for r in st]); id_, g = lawn(); nums = (id_ * 1571 + 90210) % LAST + 1; H = halls(); want = np.unique(np.concatenate([nums[g]] + [page_no(v) for v in H.values()])); print(int(g.sum()), 'sheets of the lawn', {k: len(v) for k, v in H.items()}, len(want), 'pages')
    at = np.searchsorted(first, want, 'right') - 1; end = np.append(first[1:], LAST + 1); need = {}
    for n, i in zip(want.tolist(), at.tolist()):
        f, t, d, how = st[i][:4]
        if not how: need.setdefault(f, (([], int(end[i] - first[i])), t == 'Email'))[0][0].append(n - f + 1)
    pickle.dump(need, open(W / 'need.pkl', 'wb'), 4); print(len(need), 'files to cut from'); own = {}
    with mp.Pool(2) as p: [own.update(o) for o in p.imap_unordered(run, sorted(map(str, W.glob('*.parquet')), key=lambda f: -pathlib.Path(f).stat().st_size))]
    print(len(own), 'pages cut')
    def line(n):
        i = int(np.searchsorted(first, n, 'right') - 1); f, t, d, how = st[i][:4]
        if how: return '#' if how in 'SM' else '=' if how in 'PL' else '.'          # struck whole; a picture, not shown; nothing that could be read
        x = own.get((f, n - f + 1), '')
        if not re.search(r'[A-Za-z]', re.sub('~[a-z]', '', x)) and len(x) < 8: return '#' if x else '.'
        e = t == 'Email' and n == f; return ('e' + (b36(d) if d is not None else '') if e else 'p') + '\t' + x.replace('\n', '\v')
    (OUT / 'lawn').mkdir(exist_ok=True); [p.unlink() for p in (OUT / 'lawn').glob('*.gz')]; tot = 0; bx, by = id_[g] % 1884 // 40, id_[g] // 1884 // 32; blocks = sorted(set(zip(bx.tolist(), by.tolist()))); gs = set(id_[g].tolist())
    for X, Y in blocks:
        L = []
        for j in range(32):
            for i in range(40): k = (Y * 32 + j) * 1884 + X * 40 + i; L.append(line(int(nums[k])) if X * 40 + i < 1884 and k < LAST and k in gs else '')
        z = gzip.compress('\n'.join(L).encode(), 9, mtime=0); (OUT / f'lawn/{X}_{Y}.gz').write_bytes(z); tot += len(z)
    print(len(blocks), 'blocks', round(tot / 1e6, 1), 'MB')
    for z_, v in H.items(): z = gzip.compress('\n'.join(line(int(n)) for n in page_no(v)).encode(), 9, mtime=0); (OUT / f'{z_}.gz').write_bytes(z); print(z_, len(z) // 1000, 'KB')
