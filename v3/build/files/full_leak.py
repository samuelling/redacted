"""Names of people left in N finished documents taken at random, as a language model finds them.   full_leak.py SEED N"""
import sys, pickle, collections, re, random, multiprocessing as mp; from full_index import W, text
def run(L):
    import spacy; n = spacy.load('en_core_web_md', disable=['parser', 'lemmatizer', 'attribute_ruler', 'tagger']); c = collections.Counter(); T = [re.sub('~[a-z]', '#', text(e))[:4000].replace('\v', '\n').replace('\f', '\n') for e in L]
    for d in n.pipe(T, batch_size=64):
        for e in d.ents:
            if e.label_ == 'PERSON': c[re.sub(r'\s+', ' ', e.text.strip())] += 1
    return c
if __name__ == '__main__':
    random.seed(int(sys.argv[1])); S = random.sample([e for e in pickle.load(open(W / 'index.pkl', 'rb')) if e[1] == 0 and e[2] > 60], int(sys.argv[2])); C = collections.Counter()
    with mp.Pool(2) as p: [C.update(c) for c in p.map(run, [S[k::2] for k in range(2)])]
    long = lambda w: len(re.findall(r'[A-Za-z]{2,}', w)); two = [(n, w) for w, n in C.items() if long(w) > 1 and '#' not in w]; one = [(n, w) for w, n in C.items() if long(w) == 1]; print(sum(C.values()), len(two), len(one)); print('TWO:', ' | '.join(w for n, w in sorted(two, reverse=True)[:420])); print('ONE:', ' | '.join(f'{w} {n}' for n, w in sorted(one, reverse=True)[:260]))
