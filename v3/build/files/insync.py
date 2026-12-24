"""Do the words on the loose sheets belong to the file their number is a page of? After a place with loose sheets has been built again they do not, until full_pack.py sheets
and then full_amend.py sheets have been run. Prints counts and nothing else."""
import sys, json, gzip, bisect, re, pathlib, itertools
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); import sheets as H
D = HERE.parents[1] / 'data'; A = list(itertools.accumulate(json.load(open(D / 'docs/at.json'))['at'][0::2])); seen = {}; rd = lambda p: gzip.open(p, 'rt', encoding='utf-8', newline='').read().split('\n'); norm = lambda t: re.findall(r'[A-Za-z]{4,}', t)
def text(n):
    k = bisect.bisect_right(A, n) - 1
    if k not in seen: L = [l.split('\t') for l in rd(D / f'docs/{k}.gz')]; seen[k] = list(itertools.accumulate(int(f[0], 36) for f in L)), L
    f = seen[k][1][bisect.bisect_right(seen[k][0], n) - 1]; return f[3] if len(f) > 3 else ''
for name, v in H.halls().items():
    q, L = H.page_no(v), rd(D / f'files/{name}.gz'); ok = bad = 0
    for i in range(0, min(len(q), len(L)), max(1, len(q) // 400)):
        w = norm(L[i][2:])[:12] if L[i].startswith('p\t') else []
        if len(w) > 3: t = set(norm(text(int(q[i])))); hit = sum(x in t for x in w) > .8 * len(w); ok += hit; bad += not hit
    print(name, len(q), 'sheets', len(L), 'lines;', ok, 'in step,', bad, 'out of step')
