"""Puts right what is already published, and rewrites only the blocks it touches. Two faults: forms about one person's health and family (staff files, insurance cards, a doctor's
list) could be read, and are now set aside like the rest that concerns somebody's health; and a few workers' nicknames went through, because they are also words.
Prints counts and nothing else. `full_amend.py` counts; `full_amend.py write` writes. Afterwards run full_stone.py and full_account.py.
Whenever full_pack.py has set the sheets again, run `full_amend.py sheets`: it closes the sheets of every file that is set aside in what is published, and strikes the nicknames in the rest."""
import gzip, json, re, sys, pathlib, bisect, collections
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); D = HERE.parents[1] / 'data'; DOCS = D / 'docs'; W = 'write' in sys.argv; LAST = 2731783
S = r'[\s\v\f,:;.()/#*_-]*'
FORM = re.compile(rf"""(?i)\bblood (?:type|group)\b|\bmarital status{S}(?:single|married|divorced|widow|separated|~|m\b|s\b|d\b)|\bemergency contacts?{S}(?:name|person|information|info|form|number|no|relationship|phone|tel|~)|\bnext of kin\b|\b(?:mother's )?maiden name\b|\b(?:past |family )?medical history\b|\bhealth (?:history|questionnaire|statement)\b|\b(?:attending|treating|primary care|referring) (?:physician|doctor|provider)\b|\b(?:patient (?:id|name|portal|account)|insurance id)\b|\b(?:known|drug) allergies\b|\bmember id\b[\s\S]{{0,200}}\b(?:health|medical|dental|aetna|cigna|oxford|blue|plan)\b|\blab results?\b|\bbiops(?:y|ies)\b|\bcolonoscop(?:y|ies)\b|\bmammogra(?:m|ms|phy)\b|\bchemo(?:therapy)?\b|\bdiagnos(?:ed with|is of|is:|is code)|\bdate of birth{S}[\s\S]{{0,300}}\b(?:height|weight|hair|eyes|sex)\b""")
L_ = r"(?<![\w~'])"; NICK = [re.compile(L_ + r"(?:[Pp]okey|[Pp]okie|POKEY|Sneaky|Jerky|Piney)(?:'s)?(?!\w)"),
 re.compile(r"(?<![\w~'\-])(?<!Lithium )(?<!Li )Ion(?:'s)?(?!\w)(?! ?(?:[Ee]xchange|[Bb]atter|[Cc]hannel|[Bb]eam|[Tt]rap|[Ii]mplant|[Pp]ump|[Dd]rive|[Cc]oncentration|[Tt]rack|[Mm]obility|[Ss]ource|[Tt]orrent|TV\b|[Tt]elevision|[Ll]aser|[Cc]urrent|[Tt]ransport|[Mm]edia))"),
 re.compile(r"(?<!the )(?<!The )(?<!a )(?<!water )(?<!beer )(?<!hot )(?<!cold )(?<!sink )(?<!on )" + L_ + r"[Tt]ap(?= (?:is|was|has|will|says|said|needs|wants|told|asked|found|went|sent|came|did|does|should|would)\b)|(?<=[a-z,&/] )(?<!the )(?<!a )(?<!water )(?<!beer )Tap(?:'s)?(?=[ ,.;:!?]|$)(?! ?(?:Room|room|Water|water|House|Dance|dance|Code|Portugal|Air|Flight))|(?:(?<=[\v\f])|^)Tap(?=[,:]| -| (?:please|and ~|is|has|will))")]
def strike(x):
    k = 0
    for r in NICK: x, n = r.subn(lambda m: '~' + chr(96 + max(2, min(26, len(m.group(0))))), x); k += n
    return x, k
def acc(L): o, a = [], 0; [o.append(a := a + d) for d in L]; return o
def delta(L): return [b - a for a, b in zip([0] + L, L)]
z = lambda t: gzip.compress(t.encode(), 9, mtime=0); rd = lambda p: gzip.open(p, 'rt', encoding='utf-8', newline='').read().split('\n')
def sheets(aside, starts):
    import sheets as H; fileof = lambda n: starts[bisect.bisect_right(starts, n) - 1]; ch_ = [0, 0, 0]
    def sheet(p, nums):
        L = rd(p); ch = False
        for i, l in enumerate(L):
            if not l.startswith('p\t'): continue
            if fileof(int(nums(i))) in aside: L[i] = '#'; ch = True; ch_[1] += 1; continue
            x, c = strike(l)
            if c: L[i] = x; ch = True; ch_[2] += c
        if ch: p.write_bytes(z('\n'.join(L))); ch_[0] += 1
    for p in (D / 'files/lawn').glob('*.gz'): X, Y = map(int, p.name[:-3].split('_')); sheet(p, lambda i: (((Y * 32 + i // 40) * 1884 + X * 40 + i % 40) * 1571 + 90210) % LAST + 1)
    for name, v in H.halls().items(): q = H.page_no(v); sheet(D / f'files/{name}.gz', lambda i: q[i])
    print(ch_[0], 'blocks of sheets;', ch_[1], 'sheets closed,', ch_[2], 'nicknames')
at = json.load(open(DOCS / 'at.json'))
if 'sheets' in sys.argv:
    aside, starts = set(), []
    for k in range(len(at['at']) // 2):
        n = 0
        for l in rd(DOCS / f'{k}.gz'): f = l.split('\t'); n += int(f[0], 36); starts.append(n); f[1].endswith('M') and aside.add(n)
    print(len(starts), 'files,', len(aside), 'set aside'); sheets(aside, starts); sys.exit()
shut, opened = set(acc(at['shut'])), acc(at['open']); aside, C, starts = set(), collections.Counter(), []; touched = 0; size = 0
for k in range(len(at['at']) // 2):
    L = rd(DOCS / f'{k}.gz'); n = 0; ch = False
    for i, l in enumerate(L):
        f = l.split('\t'); n += int(f[0], 36); starts.append(n)
        if len(f) < 4 or not f[3]: continue
        if FORM.search(f[3]): L[i] = '\t'.join((f[0], f[1] + ('' if n in shut else 'M'), f[2])).rstrip('\t'); ch = True; C['aside'] += n not in shut; n in shut or aside.add(n); C['whole'] += 1; continue
        x, c = strike(f[3])
        if c: C['nicknames'] += c; C['with one'] += 1; f[3] = x; L[i] = '\t'.join(f); ch = True
    if ch:
        touched += 1; b = z('\n'.join(L)); size += len(b)
        if W: (DOCS / f'{k}.gz').write_bytes(b)
cut = at['cut']; o = 0; O2, cut2 = [], []
for k, c in enumerate(cut):
    L = rd(DOCS / f'f{k}.gz'); keep = []; ch = False
    for i in range(c):
        n = opened[o + i]; x, m = strike(L[i])
        if FORM.search(L[i]): C['flagged again'] += 1; ch = True; continue
        ch |= m > 0; C['nicknames'] += m; keep.append(x); O2.append(n)
    o += c; cut2.append(len(keep))
    if ch:
        touched += 1; b = z('\n'.join(keep)); size += len(b)
        if W: (DOCS / f'f{k}.gz').write_bytes(b)
print(dict(C), touched, 'blocks', round(size / 1e6, 1), 'MB')
if W:
    at['open'], at['cut'] = delta(O2), cut2; at['whole'] -= C['whole']; json.dump(at, open(DOCS / 'at.json', 'w'), separators=(',', ':')); gone = set(opened) - set(O2)
    J = json.load(open(D / 'files/words.json')); b = 0
    for w in J['words'].values():
        t = [[n, strike(x)[0], *r] for n, x, *r in w['t'] if n not in aside and n not in gone and not (n == 635305)]; b += len(w['t']) - len(t); w['t'] = t
    json.dump(J, open(D / 'files/words.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(b, 'lines taken out')
    sheets(aside, starts)
