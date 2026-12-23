"""What is known of every file: its number, kind and day, whether its words may be shown, and how it begins. For pack.py and sheets.py."""
import pickle, re, sys, collections, json, pathlib, duckdb
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); import sieve as S
W = pathlib.Path('/home/claude/work/text'); V2 = HERE.parents[2] / 'v2/data'; D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36); s = D36[r] + s
        if not n: return s
def label(t, em):
    if em: return 'Email'
    t = re.sub(r'\s+', ' ', re.sub(r'\(.*?\)', '', t or '')).strip()
    if not t: return 'File'
    l = t.lower(); l = {'email header': 'Email', 'email': 'Email', 'email disclaimer': 'Email', 'email chain': 'Email', 'imessage': 'Text messages', 'sms': 'Text messages', 'sms conversation': 'Text messages', 'imessage conversation': 'Text messages', 'skype chat log': 'Chat log', 'skype chat': 'Chat log', 'placeholder': 'Placeholder', 'placeholder document': 'Placeholder', 'document produced in native format': 'Placeholder', 'document': 'File', 'confidential': 'File', 'table': 'Table'}.get(l, l)
    x, ok, bad = S.sieve(re.sub(r'\b(?:bank|court|invoice|memorandum|itinerary|placeholder|brokerage|affidavit|deposition|transcript|passport|calendar|resume|subpoena|spreadsheet|checking|wire|escrow|promissory|prospectus|biography)\b', 'paper', l), 12); return (l[:1].upper() + l[1:]) if not bad and 3 < len(l) < 48 and re.fullmatch(r"[A-Za-z ,'/&\-]+", l) else 'File'
def known():
    rec = pickle.load(open(W / 'rec.pkl', 'rb')); G = json.load(open(V2 / 'gallery.json')); H = json.load(open(V2 / 'hang.json')); num = lambda e: int(re.search(r'EFTA0*(\d+)', str(e)).group(1)); have = {num(p.name) for p in (V2 / 'photos').glob('*.jpg')}
    seen = {num(e[0]) for k in G.values() for e in k} & have
    f = duckdb.connect(str(W / 'files.duckdb'), read_only=True).execute('select num, typ, sex, mi, photo, ch, ds from files').fetchall(); PH = re.compile(r'photo|interior|exterior|passport|driver|licen[cs]e|\bid card|identification|gif (?:meta|info)|portrait|floor plan image', re.I)
    tc = collections.Counter(); R = []
    for n, typ, sex, mi, photo, ch, ds in f:
        r = rec.get(n); t = label(typ, r and r[1]); x = (r and r[3]) or ''; x = x.replace('\t', ' ').rstrip(); d = r[2] if r else None
        how = 'L' if n in seen else 'P' if photo or PH.search(typ or '') else 'S' if sex else 'M' if mi else 'N' if not x.strip() else ''
        if how == 'N' and (ch or 0) >= 6 and re.search(r'redact', str(typ or ''), re.I): how = ''
        tc[t] += 1; R.append([n, t, d, how, x.replace('\n', '\v') if not how else ''])
    types = [t for t, c in tc.most_common() if c >= 25]; types.remove('File'); types.insert(0, 'File'); ti = {t: i for i, t in enumerate(types)}; R.sort(); print(len(R), 'files', len(types), 'types', collections.Counter(r[3] for r in R))
    return R, types, ti, G, have, num
def status(): return known()[0]
