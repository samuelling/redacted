# How each common word is written in the files: in small letters, or as a name. Only counts are kept.
import duckdb, re, collections, wordfreq, pickle, multiprocessing as mp
W = set(wordfreq.top_n_list('en', 12000)); T = re.compile(r"[A-Za-z]+(?:'[a-z]+)?")
def run(part):
    c = duckdb.connect(); c.execute("set memory_limit='1500MB'; set threads=1"); lo, up = collections.Counter(), collections.Counter()
    for (t,) in c.execute(f"select substr(full_text, 1, 2500) from read_parquet('text/*.parquet') where file_key like 'EFTA%' and full_text is not null and hash(file_key) % 14 = {part}").fetchall():
        for line in t.split('\n'):
            toks = [(m.group(), m.start()) for m in T.finditer(line)]
            if not toks: continue
            for i, (w, s) in enumerate(toks):
                l = w.lower()
                if l not in W: continue
                if w.islower(): lo[l] += 1
                elif i and w[0].isupper() and w[1:].islower() and len(w) > 1:
                    p = line[toks[i - 1][1] + len(toks[i - 1][0]):s]
                    if not re.search(r'[.!?:;"\-*>]', p) and toks[i - 1][0].islower(): up[l] += 1          # a capital in the middle of a sentence
    return lo, up
if __name__ == '__main__':
    with mp.Pool(2) as p: R = p.map(run, range(4))
    lo, up = collections.Counter(), collections.Counter(); [(lo.update(a), up.update(b)) for a, b in R]; pickle.dump((lo, up), open('text/case.pkl', 'wb')); print(len(lo), len(up), sum(lo.values()))
