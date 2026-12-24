"""The whole text of every file that may be shown, cleaned of markup and of what the mail programs left in it, for full.cpp to read. Nothing is printed.
Which files are set aside is decided here: by sexual words (flags.py, wide), and by words about children that point to harm, victims, or a death."""
import duckdb, re2, sys, pathlib, struct, multiprocessing as mp, collections
L1 = re2.Options(); L1.encoding = re2.Options.Encoding.LATIN1; rx = lambda p: re2.compile(p, options=L1)          # bytes, one by one
W = pathlib.Path('/home/claude/work/text'); OUT = pathlib.Path('/home/claude/work/full')
ASIDE = rx(rb"""(?i)\b(?:under-?age\w*|minors|minor(?:'s)?,? (?:girl|boy|female|male|child|victim|son|daughter)\w*|(?:a|the|each|any|said|such) minor\b|juveniles?|jane doe\w*|john doe\w*|school ?girls?|school-?girls?|teen-?age\w*|teens?|girls? (?:is|was|are|were|aged?|of) (?:1\d|twelve|thirteen|fourteen|fifteen|sixteen|seventeen)|(?:age[sd]?|only|just|turn(?:s|ed|ing)?|is|was|she's|im|i'm) (?:9|1[0-7])(?: |-)?(?:years?|yrs?|y/?o|yo)\b|\b(?:[4-9]|1[0-7])[ -]?(?:years?|yrs?)[ -]old\w*|(?:[4-9]|1[0-7])[ -]?y/?o\b|young girls?|little girls?|pedo\w*|paedo\w*|child(?:ren)?(?:'s)? (?:abuse|porn\w*|exploit\w*|sex\w*|traffick\w*|molest\w*)|csam|trafficking|traffickers?|trafficked|molest\w*|victims?|victim's|victimi[sz]\w*|survivors|predators?|abusers?|abused|abusing|abusive|sexual\w*|assault\w*|grooming|groomed|grope\w*|suicid\w*|hanged|noose|autops\w*|strangl\w*|corpse\w*|murder\w*|homicid\w*|virginity|virgins?|pregnan\w*|abortions?|miscarr\w*|puberty|hiv|gyna?ecolog\w*|gyno|ob[-/ ]?gyns?|birth control|contracepti\w*|ovar(?:y|ies|ian)|uter(?:us|ine)|menstru\w*|pap smears?|high ?school|middle ?school|elementary school|cheerleader\w*)\b""")
import re as re_; SEX = rx(re_.search(r'SEX = r"(.*)"\n', (pathlib.Path(__file__).parent / 'flags.py').read_text()).group(1).encode()); GAP = rx(rb'[\s\x00]+')
NOT = rx(rb"(?i)\b(?:virgin (?:islands?|gorda|atlantic|america|australia|mobile|galactic|limited|voyages|records|olive|media|money|trains?|isl\w*|is\b|i\.?s\b)|(?:us|u\.s\.|british|the) virgins?|extra virgin|minor (?:changes?|edits?|issues?|repairs?|adjustments?|details?|point|tweaks?|corrections?|works?|problem)|asia minor|ursa minor|c minor|a minor (?:change|edit|issue|repair|adjustment|detail|point|tweak|correction|problem|thing|matter|modification))\b")
B = lambda n: b'\x00' * n
def qp(m):
    try: c = bytes.fromhex(m.group(0).decode().replace('=', '')); return c if c not in (b'\xc2\xa0', b'\xa0') else b' '
    except Exception: return b' '
PRE = [(rx(rb'(?i)&(?: ?#(?:39|8217|8216|x27)|apos|rsquo|lsquo) ?;'), b"'"), (rx(rb'(?i)&(?: ?#(?:34|8220|8221)|quot|ldquo|rdquo) ?;'), b'"'), (rx(rb'(?i)&(?: ?#38|amp) ?;'), b'&'), (rx(rb'([.,!?;:)] |\n)C2 '), rb'\1'), (rx(rb'(?i)</?[a-z][^<>\n@]{0,300}>|&(?:nbsp|amp|lt|gt|quot|#\d+);|\b(?:span|div|font|style|class|href)=\S*'), b' '), (rx(rb'(?i)\[?\(?\bREDACTED\b\)?\]?|(?:\xe2\x96\x88)+|(?:\xe2\x96\xa0)+|\[[^\]\n]{0,24}\]'), b' ' + B(6) + b' '), (rx(rb'(?i)EFTA(?:[_ ]?R\d)?[_ ]?\d+(?:[_ ]\d+)?(?:\.pdf)?'), b' '), (rx(rb'(?i)\n[^\n]*(?:conversation-id|date-last-viewed|date-received|remote-id|<\?xml|encoding=|original-mailbox)(?s:.*)$'), b'\n'), (rx(rb'(?i)\S*(?:@|\xc2\xa9)\S*|(?:https?:|www\.)\S*|\S+\.(?:com|net|org|edu|gov)\b\S*'), lambda m: b' ' + B(min(18, len(m.group()))) + b' '), (rx(rb'(?i)-{2,} ?Page \d+[^\n]{0,12}?-{2,}'), b'\n\x0c\n'), (rx(b'\xe2\x80[\x98\x99\xb2]|\xc2\xb4|\xe2\x80\x9b'), b"'"), (rx(b'\xe2\x80[\x9c\x9d\x9e]|\xc2[\xab\xbb]'), b'"'), (rx(b'\xe2\x80[\x90-\x95]'), b'-'), (rx(b'\xe2\x80\xa6'), b'...'), (rx(b'\xe2\x80[\xa2\xa3]|\xe2\x97[\x8f\xaa\xa6]|\xc2\xb7|\xe2\x96\xaa'), b'- '), (rx(b'\xc2\xa0|\xe2\x80[\x80-\x8f\xa8-\xaf]|\xef\xbb\xbf|[*#|_<>\\\\{}~=^`\t\r]+'), b' ')]
SOFT = rx(rb'=\n'); HEX = rx(rb'(?:=[0-9A-F]{2})+'); LEFT = [(rx(rb'(?:=[0-9A-F]{2}){2,}'), qp), (rx(rb'=?\bC2 ?=? ?A0\b'), b' '), (rx(rb'(?m)^(?:=?C2|=?A0) '), b''), (rx(rb'(?im)^\s*/?(?:span|div|br|font|pre|blockquote|body|html|head|table|tbody|tr|td|p|o:p|a|b|i|u)\s*$'), b'')]
def clean(t):
    if t.count(b'=\n') > 1 or t.count(b'=20') > 1 or b'=C2=A0' in t: t = HEX.sub(qp, SOFT.sub(b'', t))
    for r, s in LEFT[:1] + PRE + LEFT[1:]: t = r.sub(s, t)
    return t
def run(f):
    c = duckdb.connect(str(W / 'files.duckdb'), read_only=True); c.execute("set memory_limit='1500MB'; set threads=1"); n = collections.Counter(); k = pathlib.Path(f).stem.replace('documents-', '')
    q = c.execute(f"select f.num, f.sex, f.mi, d.full_text from read_parquet('{f}') d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\\d+)$', 1) as integer) where not f.photo and d.full_text is not null and coalesce(d.char_count, 0) = coalesce(f.ch, 0) and coalesce(d.ocr_source, '') = coalesce(f.src, '')")
    with open(OUT / f'{k}.bin', 'wb') as o:
        while True:
            R = q.fetchmany(4000)
            if not R: break
            for num, sex, mi, t in R:
                t = t.encode('utf-8', 'ignore'); m = bool(mi) and bool(ASIDE.search(NOT.sub(b' ', t))); n['sex' if sex else 'aside' if m else 'freed' if mi else 'plain'] += 1
                if sex or m: o.write(struct.pack('<IBI', num, 1 if sex else 2, 0)); continue
                u = clean(t); z = GAP.sub(b' ', u)          # once more, now that the lines and the codes are out of the way
                if SEX.search(z) or ASIDE.search(NOT.sub(b' ', z)): k_ = 1 if SEX.search(z) else 2; n['late'] += 1; o.write(struct.pack('<IBI', num, k_, 0)); continue
                n['pages marked'] += b'\x0c' in u; n['bytes'] += len(u); o.write(struct.pack('<IBI', num, 0, len(u))); o.write(u)
    return n
if __name__ == '__main__':
    F = sorted(map(str, W.glob('*.parquet')), key=lambda f: -pathlib.Path(f).stat().st_size); tot = collections.Counter()
    with mp.Pool(2) as p: [tot.update(x) for x in p.imap_unordered(run, F)]
    print(dict(tot))
