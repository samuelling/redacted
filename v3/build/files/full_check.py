"""Over every document as it will be shown: does any word that should have set it aside stand in it after cleaning (late.json, which full_pack.py reads)? And
which words that could be surnames are left standing right after something struck?"""
import collections, struct, glob, json, multiprocessing as mp, full_get as G, full_words as W0
SX, A, N = G.SEX, G.ASIDE, G.NOT; AF = G.rx(rb'~[a-z] ([A-Za-z]{3,16})\b'); W = G.OUT
def run(f):
    b = open(f, 'rb').read(); p = 0; c = 0; sx = []; asd = []; aft = collections.Counter(); hw = collections.Counter()
    while p < len(b):
        n, k, m = struct.unpack_from('<IBI', b, p); p += 9; t = b[p:p + m]; p += m
        if k or not m: continue
        c += 1; x = SX.search(t); y = None if x else A.search(N.sub(b' ', t))
        if x: sx.append(n); hw[x.group(0).lower().decode('latin1')] += 1
        elif y: asd.append(n); hw['aside: ' + y.group(0).lower().decode('latin1')[:30]] += 1
        for w in AF.findall(t): aft[w.decode()] += 1
    return c, sx, asd, aft, hw
if __name__ == '__main__':
    C = 0; S = []; M = []; aft = collections.Counter(); hw = collections.Counter()
    with mp.Pool(2) as p:
        for c, s, a, f, h in p.imap_unordered(run, sorted(glob.glob(str(W / 'out/*.bin')))): C += c; S += s; M += a; aft.update(f); hw.update(h)
    print(C, 'documents;', len(set(S)), 'with a sexual word,', len(set(M)), 'with a word that sets aside', hw.most_common(40)); json.dump(dict(sex=sorted(set(S)), aside=sorted(set(M))), open(W / 'late.json', 'w'))
    print('left standing after a struck word:', ' '.join(f'{w} {n}' for w, n in aft.most_common() if W0.SU.get(w.lower(), 1e9) < 3000)[:2500])
