"""Files that are pictures, though the data does not call them photographs, because there is writing in them: a label, a page of a magazine, a wall in the search
pictures. Nobody has looked at them here, so they are closed like the photographs: not shown, not linked. Their numbers go into data/docs/at.json as `shut`.
Run it last, after full_flagged.py pack. Nothing is printed but counts."""
import duckdb, re, json, gzip, collections, pathlib
D = pathlib.Path(__file__).parents[2] / 'data/docs'; W = pathlib.Path('/home/claude/work/text')
NOTE = re.compile(r"(?i)^\W*(?:this |the |a |an )?(?:image|photo|photograph|picture|snapshot|selfie|scan(?:ned)? (?:photo|image|picture)|close-?up|black and white (?:photo|image))\b|photo_description|\b(?:photo|photograph|picture|image|snapshot|selfie|portrait|painting) (?:of|shows|showing|depicts|depicting|features|contains|displays|is (?:a|of))\b(?! (?:text|the text|a (?:page|document|form|table|chart|graph|logo|letter|statement|signature)))")
KIND = re.compile(r'(?i)^(?:magazine(?: cover| page)?|book cover.*|contact sheet|advertisement|image(?: content)?|flyer|flier|catalog|greeting card|scrapbook page|instagram post|photo.*|picture.*|poster|collage|artwork|painting|portrait|postcard|other|newspaper(?: clipping)?|product (?:packaging|information)|bookshelf|bookcase content|album.*|model card|comp(?:osite)? card)$')
PAPER = re.compile(r'(?i)letter|floor plan|\bform\b|warrant|fd-|manual|progress package|work order|report|trustee|proposal|offender|ledger|petition|memorandum|statement|calendar|instruction|grand jury|cover page|index|custody|submission|architect|blueprint|\bmap\b|log\b|record|invoice|incident|subpoena|domestic|email|message|directions|w-2|transcript|order|testimony|evidence')
if __name__ == '__main__':
    at = json.loads((D / 'at.json').read_text()); st = {}; blank = set()          # blank: the pages that only say that no images were produced
    for k in range(len(at['at']) // 2):
        n = 0
        for l in gzip.open(D / f'{k}.gz', 'rt'): f = l.rstrip('\n').split('\t'); n += int(f[0], 36); st[n] = re.sub('[^A-Z]', '', f[1]) if len(f) > 1 else ''; len(f) > 3 and re.match(r'(?i)(?:native placeholder\W+)?no images produced', f[3]) and blank.add(n)
    c = duckdb.connect(str(W / 'files.duckdb'), read_only=True); c.execute("set memory_limit='4GB'; set threads=2"); shut = {}; T = collections.Counter()
    q = c.execute(r"select f.num, f.typ, f.ch, any_value(d.additional_notes), any_value(d.email_fields is not null and length(d.email_fields) > 4) from read_parquet('/home/claude/work/text/*.parquet') d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\d+)$', 1) as integer) where not f.photo group by 1, 2, 3")
    while R := q.fetchmany(20000):
        for n, typ, ch, note, em in R:
            if st.get(n) not in ('', 'S', 'M') or n in blank: continue
            kind = bool(typ and KIND.match(typ.strip())); pic = bool(note and NOTE.search(note)) and not typ and not em and (ch or 0) < 1500
            if n < 5587 or 8409 <= n < 8529: k = 'in the sets of photographs, and not a paper' if not (typ and PAPER.search(typ)) else ''          # data sets 1, 2, 3 and 5
            elif n < 8409: k = 'in data set 4, without a kind' if not typ or kind else ''
            else: k = 'a picture by its kind' if kind and not em else 'a picture by its description' if pic else ''
            if k: shut[n] = k; T[(k, st[n])] += 1
    op, a = [], 0
    for d in at['open']: a += d; op.append(a)
    L = sorted(shut); at['shut'] = [b - a for a, b in zip([0] + L, L)]; (D / 'at.json').write_text(json.dumps(at, separators=(',', ':'))); print(len(L), 'closed', T.most_common(), len(set(op) & set(L)), 'of them had just been opened')
    j = json.loads((D.parent / 'files/words.json').read_text()); bad = 0
    for w in j['words'].values(): k = len(w['t']); w['t'] = [t for t in w['t'] if t[0] not in shut]; bad += k - len(w['t'])
    k = len(j['stand']); j['stand'] = [n for n in j['stand'] if n not in shut]; print(bad, 'lines and', k - len(j['stand']), 'stand-in pages taken out of the list of things')
    if bad or k != len(j['stand']): (D.parent / 'files/words.json').write_text(json.dumps(j, separators=(',', ':'), ensure_ascii=False))
