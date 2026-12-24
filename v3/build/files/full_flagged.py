"""The files a keyword count flagged for sexual language: which of them may be opened. (The visitor has given a date of birth at the door.)
In this case of all cases nobody can tell from a page how old the person in it was. So what is sexual about somebody stays black, whatever its tone. What opens is
the rest: files the count took for something they are not (a chicken breast, a pain in the ass, the offender registry), which are then judged like any other file; and
files whose words are of the everyday kind (a massage in a diary, a strip club, a prescription), if nothing in them speaks of a child, a girl, an age, a school, of force
or a victim, or of a police or court case. Nothing is printed but counts. Writes full/flagged/open.bin; then `FLAGGED=1 full . flagged/out flagged/open.bin`; then
`full_flagged.py pack` looks once more at what the sieve has let through, and writes data/docs/f<k>.gz, a line of words for each, and their numbers into at.json.
Run it after full_pack.py, which clears data/docs."""
import sys, re, json, gzip, collections, pathlib, struct, multiprocessing as mp, duckdb, full_get as G
OUT = G.OUT / 'flagged'; rx = G.rx
YOUNG = rx(rb"""(?i)\b(?:girls?|girl's|girlie\w*|boys?|boy's|kids?|child\w*|teen\w*|tween\w*|young\w*|youth\w*|school\w*|schools?|college\w*|(?:in|at|her|his|my|your) universit\w*|universit\w* student\w*|students?|freshm[ae]n|sophomore\w*|daughter\w*|sons?|niece\w*|nephew\w*|babes?|bab(?:y|ies)|babysit\w*|infan\w*|toddler\w*|virgin(?:s|ity|al)?\b|lolita\w*|nymph\w*|minors?|under-?age\w*|juvenile\w*|aged?|ages|how old|born|(?:9|1\d|2[0-2]) ?(?:yo|y/o)|years?[ -]old|yrs?[ -]old|(?:9|1[0-9]|2[0-2])[ -]?(?:years?|yrs?)[ -]?old|(?:is|was|only|just|she's|turn(?:s|ed|ing)?) (?:9|1[0-9])\b|(?:9|1\d)(?:th|st|nd|rd) birthday|innocent\w*|petite|puberty|pubescent|orphan\w*|ballerina\w*|cheerleader\w*|gymnast\w*|ni(?:\xc3\xb1|\xf1)[ao]s?|chic[ao]s?|fill(?:e|es|ettes?)|gar\xc3\xa7on\w*|m\xc3\xa4dchen|ragazz[aeio]\w*|bambin[aeio]|menin[ao]s?|jeunes?|joven(?:es|cit\w*)?|devushk\w*|devochk\w*)\b""")
HARM = rx(rb"""(?i)\b(?:rap(?:e|ed|es|ing|ists?)|molest\w*|assault\w*|abus(?:e|ed|er|ers|es|ing|ive)|victim\w*|survivors?|traffick\w*|p(?:a)?edo(?:s|phil\w*)?|csam|harass\w*|coerc\w*|forced|forcibly|forcing|against (?:her|his|my|their) will|threat(?:en|ened|ening|ens)|blackmail\w*|drugged|unconscious|crying|cried|scared|terrified|ashamed|underwear|groom(?:ed|ing)|predator\w*|exploit(?:ed|ing|ation)?|incest\w*|sodom\w*|brothel\w*|prostitut\w*|pimps?|pimping|solicit(?:ing|ation) (?:of|a|for)|suicid\w*|murder\w*|autops\w*|corpse\w*|strangl\w*|hanged|noose|pregnan\w*|abortion\w*|hiv)\b""")
CASE = rx(rb"""(?i)\b(?:alleg(?:e|ed|es|edly|ing|ations?)|plaintiffs?|defendants?|deposition\w*|deponent|testif\w*|testimony|witness(?:es|ed)?|detectives?|police|sheriff\w*|f\.?b\.?i|fd-?302|investigat(?:e|ed|es|ing|ions?|ors?|ive)|indict\w*|grand jury|prosecut\w*|state attorney\w*|u\.?s\.? attorney\w*|jane doe\w*|john doe\w*|affidavit\w*|subpoena\w*|convict(?:ed|ion|ions)|felon\w*|probation|plea (?:deal|agreement|bargain|of)|pleaded|pled|accus(?:e|ed|ers?|es|ing|ations?)|lawsuits?|settle(?:ment|d) (?:with|agreement)|non-?prosecution|interview(?:ed|ee) by|incident report|case (?:no|number|#)|offense|stated that|states that|complainant|suspect)\b""")
QA = rx(rb'(?m)^[ \t]*(?:\d{1,2}[ \t]+)?[QA][.:]?[ \t]+[A-Z]')          # a transcript
# what the count took for something else
ELSE = [rx(p) for p in (
 rb"""(?i)\b(?:(?:chicken|turkey|duck|veal|quail|pheasant|goose|poultry|bird|lamb|beef|boneless|skinless|grilled|roasted?|baked|sliced|poached|smoked|organic|free[- ]range|stuffed|pan[- ]seared|bone-?in|split) breasts?|breasts? (?:of (?:chicken|turkey|duck|veal|lamb|pheasant|quail)|pocket\w*|stroke|plate|fillets?|meat|cancer (?:research|foundation|awareness|society|walk|benefit|charity|fund\w*))|(?:double|single)[- ]breast(?:ed)?|naked (?:eyes?|shorts?|shorting|puts?|calls?|options?|position\w*|truth|juice|capitalism|cowboy|swaps?|cds|pizza|economist|warehouse|wines?)|nude (?:heels?|pumps?|shoes?|colou?r\w*|lipstick|sandals?|polish|nail\w*|patent|leather|descending|study|studies|drawings?|paintings?|sculptures?)|reclining nude|pussy ?(?:riot|willows?|cats?)|fondly|penisula|cum laude|cum[- ](?:dividend|ex)|anal[- ](?:ys|yt|og|yz)\w*)\b""",
 rb"""(?i)\b(?:(?:steel|crane|tent|building|scaffold\w*|structural|precast|panel|wall|tower|fence|truss|frame) erection|erection (?:of (?:the |a )?(?:steel|crane|tent|building|scaffold\w*|structur\w*|panel\w*|wall\w*|tower|fence|truss\w*|frame\w*|house|dock|bridge)|drawings?|sequence|crew|bolts?|contractor|cost\w*|schedule|plan)|ball ?cocks?|stop ?cocks?|vibrators? (?:motor|concrete|plate)|concrete vibrators?|(?:paint|wire|floor|varnish|wax|lacquer) strippers?|(?:food|real estate|house|car) porn)\b""",
 rb"""(?i)\b(?:(?:registered |convicted |level \w+ )?sex(?:ual)?[ -]?off(?:ender|enders|\.)?s?(?:'s)?(?: (?:reg\w*|status|laws?|list))?|(?:same|opposite|single|both|either|fairer|weaker|third)[- ]sex(?:es)?|sex and the city|sexual orientation|sexual preference|sexual(?:ly)? (?:dimorph\w*|reproduc\w*|select\w*)|sex (?:scandals?|discrimination|education|differences?|chromosomes?|ratio|hormones?|determination|symbol|pistols)|sex ?[:/] ?(?:m|f|male|female)|(?:race|color|colour|gender|religion|creed|national origin|marital status|disability|age)[ ,]+(?:or |and )?sex(?:,| or | and ))""",
 rb"""(?i)\b(?:pain in (?:the|my|your|his|her) (?:ass|butt)|(?:kick|bust|work|freez|sav|cover|mov|get|gett|fir|su|laugh|haul|drag|bit|bet|run|runn|walk|sweat|danc|play|talk|scream|cook)(?:e|ed|es|s|ing)?[ -]?(?:some|my|your|his|their|our|its)? ?(?:sorry |lazy |fat |tired |big |old |own |little |whole )?(?:ass|asses|butt|butts)|(?:got|broke|kept|froze|ran|bit) (?:my|your|his|their|our) (?:ass|butt)|(?:my|your|his|their|our) (?:ass|butt)(?:es|s)? (?:off|of in|kicked|handed|in gear|back (?:to|here|in|home))|(?:bad|smart|dumb|jack|half|wise|lazy|kick|cheap|sorry|stupid|crazy|long|tough|grown|broke|punk)[ -]?ass(?:es|ed)?|(?:such an?|an|a complete|a total|what an?|being an?|like an|make an) ass|ass[- ]?(?:holes?|hats?|kick\w*|backwards|clown|wipe)|ass[- ]?(?:is|et|ets|oc|oci\w*|ume\w*|ur|ure\w*|istan\w*|ist|ign\w*|ess\w*|emb\w*|stance|collect|y)\b|& ass\b|ass\. ?(?:from|sec|dir|man|att|gen|prof|vp|vice)\w*|(?:cigarette|cigar|pork|boston) butts?|butt(?:s|ed)? (?:to|up|joints?|weld\w*|against|into|heads?|hinges?|glaz\w*)|butts? of (?:a |the |every |all |many )?jokes?)\b""",
 rb"""(?i)\b(?:(?:what|who|why|how|where|when) (?:in )?the fuck|(?:oh|holy|total|cluster|the|as|rat|mega|for)[ -]?fuck(?:s sake)?\b|(?:give|gives|gave|giving|given) (?:a|two|zero|any) fucks?|fuck(?:ed|ing|s|in|er|ers)?[- ]?(?:ups?|it|off|that|this|around|yeah|yes|no|face|wit|with (?:me|us|it|him|them|people))\b|fuck you\b|fuck\s*[.,!?]|(?:is|are|was|were|be|being|get|getting|got|truly|totally|completely|so|really|we're|i'm|you're|they're) fucked\s*(?:[.,!?)]|$|\n)|fuck(?:ing|in|en) (?:kidding|joke|jok\w*|idiots?|stupid|great|good|amazing|awesome|crazy|insane|unreal|nuts|hot out|cold|freezing|hate|love (?:it|this|that)|believe|thing|things|time|day|year|week|money|phone|computer|email|house|number|deal|mess|disaster|nightmare|ridiculous|incredible|brilliant|genius|weird|awful|terrible|horrible|bad|big|huge|late|early|tired|busy|sick|dead|die|done|serious|real|people|guy|guys|man|bank|lawyers?|car|plane|airport|traffic|weather|ice|city|country|government|war|world|corrects?|test|american|expensive|price|rich|poor|liar|liars|crook\w*|asshole\w*|moron\w*|morons|annoying|boring|funny|beautiful day|perfect|right|wrong|true|way|clue|idea|problem|shit|bullshit|hell|god))\b""",
 rb"""(?i)\b(?:(?:will|to|can|must|shall|should|would|be|been|being|was|were|is|are|please|who|security|police|medical|motorcade|helicopter|ground|airport|customs|personally) escort(?:ed|s|ing)?|escort(?:ed|s|ing)? (?:you|him|them|us|the|to|by|through|past|off|service to|vehicles?|requirements?|required|fee|in|out|from|\d)|ford escort|unsexy|sexy (?:brain|cars?|shoes?|sandals?|cutout|heels?|topic|ideas?|name|title|science|math|physics|problem|projects?|deals?|stocks?|business|headlines?|marketing|logo|design|products?|numbers?|beast|sadie|cut-?out|accent|font|website)|kinky (?:boots|friedman|hair)|aroused? (?:suspicions?|interest|curiosity|anger|by the)|(?:sympathetic|emotional|physiological|cortical|autonomic|general|high|low|brain) arousal|erotic (?:art|novels?|thrillers?|drawings?|poet\w*|literature|capital|paintings?|sculptures?)|seduced by (?:the|a|this|that|its|power|money)|sexist|sexism)\b""",
 rb"""(?i)\b(?:(?:dubin )?breast (?:cent(?:er|re)s?|ctr)|(?:chief|head|director|division|department) of breast|breast cancers?|sex (?:registration|registry|reg|arrests?|crimes?(?: unit)?)|(?:nys|ny|vi|nm|fl|florida|state|level \w+) sex\b|cum\.? ?(?:pfd|pref\w*|perp\w*|div\w*|conv\w*|red\w*|warrants?|rights?)|non[- ]?cum|(?:cl|gl|br|gr|comp|emb|tresp|surp|harr|hbrk|bi) ass|ass (?:ts|ets|ciat\w*|ociat\w*|istant\w*|t|'t)|(?:sp|include|including|with|needs?|requir\w*|no|under|staff|officers?|lieutenant|lt|inmate|unit) escorts?|escorts? (?:unassigned|again|officers?|trips?|team|staff|duty|post|hospital|medical|visit\w*|legal|court|is|was|will|only|needed))\b""",
 rb"""(?i)\b(?:bikini under the bridge|bikinis? (?:atoll|wax\w*|line|collection|bar)|lingerie (?:stores?|shops?|brands?|company|companies|departments?|lines?|collections?|sale|drawers?|bags?)|bras? and lingerie|(?:cable|paint|wire|floor|wax|gel|chemical) strippers?|strippers? (?:and (?:washed|rinsed)|is removed|after the finish)|neutralizing the stripper|(?:revenge|zombie) porn|anti-?porn\w*)\b""")]
NAME = re.compile(rb"(?<![\w'])(?<!my )(?<!My )(?<!your )(?<!his )(?<!big )(?<!hard )(?<!suck )(?<!sucking )(?<!of )Dick(?:'s)?(?![\w'])")          # with a capital it is a man
# everyday words, which stay, if the rest of the file is harmless
DAILY = rx(rb"""(?i)\b(?:massag\w*|masseus\w*|strip club\w*|viagra|cialis|libido|sexuality|playmates?|fetish\w*|arousal|seductive|seduction|dicks?)\b""")
WORN = rx(rb"""(?i)\b(?:in|wearing|wear|wore|your|her|my|a|new|sexy|little|the|that|this|try|on) (?:a |the |your |her |my |sexy |new |little |black |white |red |pink |string )*(?:bikinis?|lingerie)\b|\b(?:my|your|his|big|hard|suck\w*|the|a|ur|ride|hung) dicks?\b|\bseducti\w* (?:look|pose|photo|pic\w*|voice|dress|outfit)|\bcondoms? (?:with|on|off|broke|for (?:me|you|us))\b""")
ACT = rx(rb"""(?i)\b(?:in bed|(?:she|her|you|girl) (?:is|are|was|looks?|looked) (?:so |too |very |a bit |a little )?(?:fat|skinny|thin|hot|heavy)|finger\w*|girlfriends?|skirts?|screen ?shots?|legs|curvy|curves|hips|(?:cute|sexy|attractive|nice|naked|young|new|fit|toned) body|(?:you|her|me|him) on the massage|mirror|pos(?:e|es|ing)|selfies?|(?:take|takes|taking|took|send|sends|sending|sent|more|new|your|ur|her|my|recent|see)(?: \w+){0,3} (?:photos?|phots?|pics?|pictures?|videos?)|tantr\w*|prostate|nuru|weigh(?:s|t)?|\d{2,3} ?(?:pounds|lbs?|kgs?|kilos?)|[45] ?(?:'|ft|feet) ?\d{1,2}|height|blond\w*|brunette\w*|skinny|slim|(?:her|your|ur|my|his|nice|great|hot|perfect|beautiful|good) body|body (?:type|measurements?|shots?)|measurements|belly|uncomfortable|(?:do|did)(?:n'?t| not) want to|(?:our|my|your|a) (?:little )?secret|(?:felt|feel) (?:bad|weird|dirty|strange|used|sick)|used me|hurt me|you made me|trust you|hate (?:myself|you)|depress\w*|in the head|escort (?:girls?|models?|service|agency)|happy endings?|lick\w*|suck(?:ed|ing)? (?:my|his|her|your|on|me|him|it|you)|penetrat\w*|sensual\w*|naughty|(?:touch|rubb?|kiss|strok|spank|caress)(?:e|ed|es|ing)? (?:her|his|him|me|my|your|myself|himself|herself|against|you)|(?:took|take|takes|taking) off (?:her|his|my|your|all)|clothes off|no clothes|bra|bras|wet dream\w*|make love|making love|made love|in bed with|(?:to|into|in|my|your|his) bed (?:with|naked|tonight)|body rub\w*|whores?|sluts?|hookers?|call ?girls?|i came|came (?:twice|\d)|got down on|throat|moan\w*|hard-?on|climax\w*|between (?:her|my|your|his) legs|inside (?:her|me|you)|on top of (?:her|me|you|him)|girlfriend material|xxx rated|nsfw|cam ?girl\w*|web ?cam\w*|send (?:me )?(?:a |some |more |your |new )*(?:photos?|phots?|pics?|pictures?|selfies?|videos?)|(?:photos?|phots?|pics?|pictures?|selfies?|videos?) of (?:her|you|yourself|herself|your body))\b""")
BAD = rx(rb'(?i)\b(?:fuck(?:ing|ed|s)? (?:girls?|budd(?:y|ies)|toys?|friends?|me|her|him|them|you (?:so|hard|all|again|tonight|soon|like|in|from))|having fucked|(?:trying|try|tried|want|wants|wanted|going|gonna|like|love|loves|wanna) (?:to )?fuck|butt?[- ]?fuck\w*|escort (?:girls?|models?|service|agency)|how old|what age|(?:ass|butt|nude|naked|sexy|bikini|lingerie) (?:shots?|pics?|photos?|pictures?|selfies?|videos?)|her (?:ass|butt)|ass in shape|(?:slap|spank|grab|pinch|squeez|kiss|lick|touch)\w* [^.\n]{0,24}\b(?:ass|butt))\b')          # closed at once
CURSE = rx(rb'(?i)\b(?:fuck\w*|cunts?|bitch\w*|ass|asses|butts?|sexy|sexier|nude|naked|bikinis?|lingerie|kinky|porn\w*|strippers?|seduc\w*|arous\w*)\b')          # these are looked at as closely as the everyday ones, even in a turn of speech
STD = rx(rb'(?i)\bstd\b'); ILL = rx(rb'(?i)\bstds?\b[\s\S]{0,60}\b(?:test\w*|clinic\w*|herpes|hiv|doctor|infect\w*|disease\w*|condoms?|clean|sex\w*|partner\w*|gyn\w*|symptom\w*|screen\w*)\b|\b(?:test\w*|clinic\w*|herpes|hiv|doctor|infect\w*|disease\w*|condoms?|sex\w*|partner\w*|gyn\w*|symptom\w*|screen\w*)\b[\s\S]{0,60}\bstds?\b')          # standard, or the scheduled time of departure
def why(t):
    """'' where it may be opened as everyday, 'else' where the count was mistaken, or else what keeps it black"""
    t = G.NOT.sub(b' ', t); u = NAME.sub(b' ', t)
    if BAD.search(t): return 'sexual, about somebody'
    for r in ELSE: u = r.sub(b' ', u)
    if not ILL.search(t): u = STD.sub(b' ', u)
    if not G.SEX.search(u) and not CURSE.search(t): return 'aside' if G.ASIDE.search(t) else 'else'
    if G.SEX.search(DAILY.sub(b' ', u)): return 'sexual, about somebody'
    for k, r in (('someone young', YOUNG), ('harm', HARM), ('a case', CASE), ('worn', WORN), ('an act', ACT)):
        if r.search(t): return k
    return 'a transcript' if len(QA.findall(t)) > 2 else ''
# words of this kind that the sieve does not know, because it learned its words from the other files
SAY = '''massage massages massaged massaging massager massagers masseuse masseuses masseur masseurs escort escorts escorted butt butts ass asses asshole assholes bikini bikinis lingerie sex sexy sexual sexually sexuality sexist sexism
seduced seductive seduction viagra cialis porn porno condom condoms stripper strippers libido arousal aroused erotic playmate playmates fetish fuck fucks fucked fucking fuckin fucker fuckers naked nude breast breasts breasted erection
vibrator vibrators cum kinky offender offenders'''
Q = "select f.num, d.full_text from read_parquet('{f}') d join files f on f.num = try_cast(regexp_extract(d.file_key, '^EFTA0*(\\d+)$', 1) as integer) where (f.sex or f.num in (select num from late)) and not f.photo and d.full_text is not null and coalesce(d.char_count, 0) = coalesce(f.ch, 0) and coalesce(d.ocr_source, '') = coalesce(f.src, '')"
def run(f):
    c = duckdb.connect(str(G.W / 'files.duckdb'), read_only=True); c.execute("set memory_limit='1500MB'; set threads=1"); n = collections.Counter(); w = collections.Counter(); o = []
    late = [int(x) for x in (OUT / 'late.txt').read_text().split()]; c.execute('create temp table late as select unnest(?::integer[]) num', [late]); q = c.execute(Q.format(f=f))
    while True:
        R = q.fetchmany(2000)
        if not R: break
        for num, t in R:
            t = t.encode('utf-8', 'ignore'); k = why(t); u = b''
            if k in ('', 'else'):
                u = G.clean(t); z = why(G.GAP.sub(b' ', u)); k = z if z not in ('', 'else') else 'nothing to read' if not u.strip() else k and z
            n[k or 'everyday'] += 1
            if k in ('', 'else'): o.append((num, 0 if k else 1, u)); w.update({(k or 'daily') + ' ' + (m if isinstance(m, bytes) else m[0]).lower().decode('latin1') for m in G.SEX.findall(t)})
    return n, w, o
def done():
    b = (OUT / 'out/open.bin').read_bytes(); p = 0
    while p < len(b): num, k, m = struct.unpack_from('<IBI', b, p); p += 9; yield num, b[p:p + m]; p += m
def pack():
    D = pathlib.Path(__file__).parents[2] / 'data/docs'; at = json.loads((D / 'at.json').read_text()); daily = set(map(int, (OUT / 'daily.txt').read_text().split())); keep = []; n = collections.Counter(); S = set(); LET = re.compile(rb'[A-Za-z\xc3-\xf4]{2}')
    for k in range(len(at['at']) // 2):          # only those that stand black now: a passport is a picture first
        i = 0
        for l in gzip.open(D / f'{k}.gz', 'rt'):
            f = l.rstrip('\n').split('\t'); i += int(f[0], 36)
            if len(f) > 1 and f[1].endswith('S'): S.add(i)
    for num, t in done():
        if num not in S: continue
        u = rx(rb'~[a-z]').sub(b' ', t); u = G.NOT.sub(b' ', G.GAP.sub(b' ', u)); k = next((k for k, r in (('sexual, about somebody', BAD), *((('someone young', YOUNG), ('harm', HARM), ('a case', CASE), ('worn', WORN), ('an act', ACT)) if num in daily else (('aside', G.ASIDE),))) if r.search(u)), '' if LET.search(u) else 'nothing to read'); n[k or 'open'] += 1
        if not k: keep.append((num, t.decode('utf-8', 'ignore').replace('\t', ' ').replace('\n', ' ')))
    keep.sort(); B, cur, s = [], [], 0
    for num, x in keep:
        if cur and s + len(x) > 400_000 and s > 120_000: B.append(cur); cur, s = [], 0
        cur.append(x); s += len(x)
    B.append(cur); [f.unlink() for f in D.glob('f*.gz')]; z = 0
    for k, b in enumerate(B): g = gzip.compress('\n'.join(b).encode(), 9, mtime=0); (D / f'f{k}.gz').write_bytes(g); z += len(g)
    a = 0; d = []
    for num, _ in keep: d.append(num - a); a = num
    at['open'] = d; at['cut'] = [len(b) for b in B]; (D / 'at.json').write_text(json.dumps(at, separators=(',', ':'))); print(dict(n), len(B), 'blocks', round(z / 1e6, 1), 'MB; at.json', (D / 'at.json').stat().st_size // 1000, 'KB')
if __name__ == '__main__' and 'pack' in sys.argv: pack(); sys.exit()
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); (G.OUT / 'w_flagged.txt').write_text('\n'.join(SAY.split())); late = []
    for f in G.OUT.glob('*.bin'):          # those flagged only after cleaning
        b = f.read_bytes(); p = 0
        while p < len(b):
            num, k, m = struct.unpack_from('<IBI', b, p); p += 9 + m
            if k == 1: late.append(num)
    (OUT / 'late.txt').write_text(' '.join(map(str, sorted(set(late))))); F = sorted(map(str, G.W.glob('*.parquet')), key=lambda f: -pathlib.Path(f).stat().st_size); N = collections.Counter(); W = collections.Counter(); O = []
    with mp.Pool(2) as p:
        for n, w, o in p.imap_unordered(run, F): N.update(n); W.update(w); O += o
    with open(OUT / 'open.bin', 'wb') as f:
        for num, d, u in sorted(O, key=lambda x: x[0]): f.write(struct.pack('<IBI', num, 0, len(u))); f.write(u)
    (OUT / 'daily.txt').write_text(' '.join(str(num) for num, d, u in O if d)); print(len(set(late)), 'flagged;', len(O), 'open;', dict(N)); print(W.most_common(80))
