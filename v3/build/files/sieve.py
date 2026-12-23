"""What is let through: plain words written small, a few makers' and place names, small numbers. Every other thing, names above all, is struck out."""
import re, sys, re2
import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vocab import OK, S, F, KEEP
DROP = set('story rich penny cherry candy glory harmony sunny ivory coral autumn dot bee miss evans murphy hopkins watts sanchez rodriguez ramsey hoffman kong ng ho lo cha eng ap summers gates pussy bullshit disgusting horny prostate urine scar corrupt sick suffering custody trauma perv naughty obese lap ugly idiot mock wildly graduates scholarship semester homework gang victims inmate da hee ty bella rothschild ll tha evil ain gonna'.split()) - {'gates', 'll', 'gonna'}
V = {w for w in OK if w not in DROP}; V |= set("i a towel towels tissue tissues kleenex clock clocks lamp lamps pillow pillows mattress mattresses blanket blankets bedding duvet linens linen curtains curtain drapes blinds sofa sofas couch chairs chair stool stools ottoman armchair table tables desk desks shelf shelves shelving bookcase cabinet cabinets dresser drawer drawers closet closets mirror mirrors rug rugs carpet mat mats vase vases candle candles chandelier chandeliers bulb bulbs lightbulb lampshade shade shades lantern plate plates bowl bowls cup cups mug mugs fork forks spoon spoons silverware napkin napkins teapot kettle toaster blender microwave oven stove grill fridge refrigerator freezer dishwasher washer dryer vacuum broom mop bucket buckets bleach detergent soap shampoo lotion lotions toothbrush toothpaste perfume cologne robe robes slippers sandals shoes boots sneakers socks shirts shirt sweater sweaters jacket jackets coat coats jeans pants dress dresses skirt blouse hat hats cap caps gloves scarf umbrella umbrellas suitcase suitcases luggage briefcase handbag purse wallet bag bags sunglasses eyeglasses keys lock locks padlock camera cameras monitor monitors keyboard keyboards laptop laptops printer printers router modem cable cables charger chargers headphones headset speakers speaker stereo radio radios television televisions tv remote projector phone phones telephone telephones cell cartridge toner ink envelope envelopes folder folders binder binders notebook notebooks notepad pads stapler staples pen pens calculator shredder box boxes carton cartons crate crates barrel barrels pallet pallets ladder ladders tool tools toolbox drill hammer wrench paint pump pumps filter filters heater heaters thermostat faucet faucets sink sinks toilet toilets bathtub tub shower showers generator hose hoses sprinkler sprinklers fan fans extinguisher extinguishers alarm alarms sign signs plant plants planter planters flower flowers wine champagne bottle bottles jar jars groceries grocery fruit bread cookies cookie cake cakes chocolate chocolates yogurt granola juice coffee tea lemon lemons onion onions cheese butter eggs egg bicycle bicycles bike bikes surfboard kayak kayaks paddleboard paddleboards boat boats jet ski skis tire tires truck trucks car cars van vans cart carts golf yoga treadmill weights gym chess puzzle puzzles piano pianos guitar violin painting paintings sculpture sculptures statue statues frame frames photograph photographs book books magazine magazines newspaper newspapers calendar calendars postcard postcards card cards gift gifts watch watches necklace bracelet jewelry safe safes passport passports typewriter tape tapes videotape video videos cds cd dvd dvds disc discs disk disks drive drives wifi mask masks bed beds headboard nightstand trash garbage basket baskets hamper laundry iron ironing hangers hanger fireplace radiator doormat tablecloth tray trays teacup glasses wineglass bookshelf bookshelves binoculars telescope microscope helmet helmets dentist dental furniture upholstery upholstered lacquer walnut mahogany teak marble granite tile tiles plywood drywall plumbing plumber electrician contractor housekeeper housekeepers motion sensor sensors detected hidden record recording i'm i'll i've i'd it's that's he's she's they're we're you're let's what's there's who's here's where's how's we've they've you've we'll you'll he'll she'll they'll it'll we'd you'd he'd she'd they'd can't won't don't didn't doesn't isn't wasn't aren't weren't haven't hasn't hadn't couldn't wouldn't shouldn't ain't im ive ill id thats whats didnt dont cant wont isnt doesnt housekeeping gardener landscaping landscaper caretaker chef driver pilot pilots faxed fax faxes voicemail inbox attn".split())
START = set("will more do her new good see back way may day still best long high little place money free case read power call head small story hope book early oh post hand true large close light low short deal major word self field held main fine price summer land strong weeks gold guess worth blue key hair daily box card straight wall sales speed fair link numbers quick sell stock beach cash laws plant winter block nation hall coffee glass prior brand smart click ring silver driver fix edge sites sides duty mix boss pool holiday pack snow storm kitchen flowers strange guest harder button cable pounds sample bills fee lock grey sessions rounds shorter pleasant shade sheets blank handy brake rains favors carpenter upholstery paint painting paintings towels towel tissue lamp lamps rug rugs mirror mirrors".split())
SURN = {w for w, r in S.items() if r < 9000} - START
PROPER = set("monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december mon tue tues wed thu thurs fri sat sun jan feb mar apr jun jul aug sep sept oct nov dec york manhattan florida paris france london england europe european america american english french italian italy spanish spain german germany swiss switzerland russian russia chinese china japanese japan indian india mexico mexican caribbean california miami boston chicago vegas hollywood atlantic pacific christmas thanksgiving easter halloween hanukkah passover kleenex windex clorox lysol bounty charmin colgate advil fedex amazon ebay google gmail yahoo skype facebook youtube netflix wikipedia microsoft windows excel powerpoint outlook adobe blackberry starbucks nespresso costco walmart staples ikea bloomingdales bloomingdale's macy's sony samsung panasonic bose sonos canon nikon kodak cisco dyson miele bosch whirlpool viking mercedes cadillac suburban escalade honda toyota chevrolet chevy yamaha kubota caterpillar polaris steinway nike adidas gap verizon comcast sprint mobile visa mastercard amex perrier evian fiji voss pepsi coke nyc usa".split())
ACR = set("I A USA US UK EU NY NYC FL NJ CA OK FYI ASAP RSVP AM PM TV TVS DVD CD VHS USB GPS SUV AC PDF DOC ID PS PO UPS DHL USPS HP LG GE IBM AT T LLC INC LTD CO RE FW FWD CC BCC TO FROM SENT DATE SUBJECT TBD ETA PC IT OR AND THE OF FOR IN ON BY AS IS IF NO NOT YES BE WE MY ME SO UP AN DO IPAD IPHONE ATM CEO CFO VAT TAX QTY EA EST EDT ET GMT".split())
SMALL = set("i'm i'll i've i'd it's that's he's she's they're we're you're let's what's there's who's here's where's how's we've they've you've we'll you'll he'll she'll they'll it'll we'd you'd he'd she'd they'd can't won't don't didn't doesn't isn't wasn't aren't weren't haven't hasn't hadn't couldn't wouldn't shouldn't sent thanks thank please pls hi hello yes no ok okay sorry let can could would should do does did are is was were have has had we you he she it they this that these those there here the an and but or so if when what where who why how also just not all any my your his her our their its for from to on in at by with of as be been call see need needs want wants got get good great best regards re fw fwd both once then than after before until while because about only again still now today tomorrow tonight yesterday maybe perhaps next last first second each every some many most more much other another same such very too enough send received attached enjoy happy welcome".split())          # these may have a capital anywhere
LOW = set('pen story crystal star diamond summer art bell carry olive maple moon forest angle manual major sky star royal bear sugar ace jet cash golden era sun season temple echo cliff easter tiger cookie candy angel honey sandy rusty buddy skip lane drew chase dale glen wade grant mark frank bill bob rob jack pat gene ray max dean earl duke woody heather ginger jade amber ruby pearl violet lily daisy iris hazel holly robin wren dawn eve faith grace joy hope'.split())          # names, when they have a capital
MIXED = {'iPhone', 'iPad', 'iPod', 'iMac', 'iTunes', 'iCloud', 'MacBook', 'FedEx', 'BlackBerry', 'WiFi', 'YouTube', 'eBay', 'PayPal', 'PowerPoint', 'DVDs', 'CDs', 'TVs', 'SUVs', 'PDFs', 'OK', 'McDonalds', 'LinkedIn', 'FaceTime'}
PRE = [(re2.compile(r'(?i)</?[a-z][^<>\n@]{0,300}>|&(?:nbsp|amp|lt|gt|quot);|\b(?:span|div|font|style|class|href)=\S*'), ' '), (re2.compile(r'(?i)\[?\(?\bREDACTED\b\)?\]?|█+|■+|\[[^\]\n]{0,24}\]'), ' \x00\x00\x00\x00\x00\x00 '), (re.compile(r'EFTA(?:[_ ]?R\d)?[_ ]?\d+(?:[_ ]\d+)?(?:\.pdf)?', re.I), ' '), (re.compile(r'\n[^\n]*(?:conversation-id|date-last-viewed|date-received|remote-id|<\?xml|encoding=|original-mailbox)[\s\S]*$'), '\n'), (re.compile(r'\b(New|Palm|United|Virgin|Los|Santa|Las|San|Upper|Wall|Union|Central|Park|Home|Best|Bed|Range|Air|Poland|Little)[ \n](York|Mexico|Years?|England|Jersey|Beach|States|Kingdom|Islands|Angeles|Fe|Monica|Vegas|Francisco|Juan|Diego|East|Street|Square|Park|Avenue|Depot|Buy|Bath|Rover|France|Spring)\b'), lambda m: 'Zz' + m.group(1).lower() + 'zz' + m.group(2).lower() + 'zz'), (re2.compile(r'(?i)\S*[@©]\S*|(?:https?:|www\.)\S*|\S+\.(?:com|net|org|edu|gov)\S*'), lambda m: ' ' + '\x00' * min(18, len(m.group())) + ' '), (re.compile(r'-{2,} ?Page \d+[^\n]{0,12}?-{2,}|\bPage \d+ of \d+\b', re.I), ' '), (re.compile(r'[*#|_<>\\{}~=^`]+|\xa0'), ' '), (re.compile('[‘’´]'), "'"), (re.compile('[“”]'), '"'), (re.compile('[–—]'), '-'), (re.compile('[•●▪◦·]'), ' ')]
TOK = re.compile(r"\x00+|[A-Za-z]+(?:'[A-Za-z]+)*|\$ ?\d[\d,]*(?:\.\d\d)?|\d[\d,.:/\-]*\d%?|\d%?|\n|[^\sA-Za-z\d\x00]|[^\S\n]+")
def clean(t):
    for r, s in PRE: t = r.sub(s, t)
    return t
def word(w, start, title):
    l = w.lower()
    if w[:2] == 'Zz' and l.endswith('zz'): return True
    if w.islower(): return l in V or l in ('i', 'a')
    if w in MIXED or w in ACR or l in PROPER and w[0].isupper(): return True
    if len(w) == 1: return False
    if w.isupper(): return l in V and l not in SURN and l not in F and len(w) > 1
    if w[0].isupper() and l in LOW: return False
    if w[0].isupper() and w[1:].replace("'", '').islower(): return l in SMALL or l in V and l not in SURN and (start or title)
    return False
def number(w):
    if w[0] == '$': return len(w) <= 9
    if re.fullmatch(r'\d{1,2}(?::\d\d){0,2}|19[89]\d|20[012]\d', w): return True
    return bool(re.fullmatch(r'\d{1,2}%|\d\.\d', w))
def sieve(t, limit=30, title=False):
    """-> (text with ~x for a struck-out run, words let through, words struck)"""
    out = []; n = ok = bad = 0; start = True; line = []
    for m in TOK.finditer(t):
        w = m.group()
        if w == '\n': out.append('\n'); start = True; continue
        if w.isspace(): out.append(' '); continue
        if w[0] == '\x00': out.append(('x', len(w))); bad += 1; n += 1; start = False
        elif w[0].isalpha():
            g = word(w, start, title); out.append(w if g else ('x', len(w))); ok += g; bad += not g; n += 1; start = False
        elif w[0].isdigit() or w[0] == '$': g = number(w); out.append(w.replace('$ ', '$') if g else ('x', len(w))); n += 1; bad += not g; start = False
        else:
            if w in '.!?:-)"' : start = w in '.!?:' or start
            if w in '.,!?:;-()\'"/&%+$': out.append(w)
            else: out.append(' ')
        if n >= limit: break
    # one bar for a run of them
    r = []
    for x in out:
        if isinstance(x, tuple):
            j = len(r) - 1; gap = 0
            while j >= 0 and isinstance(r[j], str) and r[j] in ' .,-\'/&': gap += 1; j -= 1
            if j >= 0 and isinstance(r[j], tuple): r[j + 1:] = []; r[j] = ('x', min(26, r[j][1] + gap + x[1]))
            else: r.append(x)
        else: r.append(x)
    s = ''.join(x if isinstance(x, str) else '~' + chr(96 + max(2, min(26, x[1]))) for x in r); s = re.sub(r'[ \t]+', ' ', s); s = re.sub(r' ?\n[ \n]*', '\n', s).strip(' \n,;-'); s = re.sub(r' ([.,;:!?)])', r'\1', s); s = re.sub(r'([(]) ', r'\1', s)
    s = re.sub(r'Zz([a-z]+?)zz([a-z]+?)zz', lambda m: m.group(1).capitalize() + ' ' + m.group(2).capitalize(), s)
    return s, ok, bad
HEAD = re.compile(r'^\s*(from|to|cc|bcc|sent|date|subject|attachments?|importance|reply-to|received|sender|return-path|message-id|x-[\w-]+|mime-version|content-\S+|thread-\S+)\s*:', re.I); FOOT = re.compile(r'please note\b|the information contained in this|this (?:e-?mail|message|communication|transmission)[^\n]{0,60}(?:confidential|intended|privileged)|confidentiality notice|privileged (?:and|&) confidential|unauthorized use, disclosure', re.I); QUOT = re.compile(r'\n[^\n]{0,12}\bOn [^\n]{6,120}(?:\n[^\n]{0,80})?wrote:|-{3,} ?(?:original|forwarded) message|_{6,}|\nfrom:', re.I)
def email(t):
    """-> (subject, body) of the newest message in it"""
    L = t.split('\n'); sub = ''; i = 0; last = 0; seen = 0
    for i, l in enumerate(L[:30]):
        m = HEAD.match(l)
        if m:
            seen += 1; last = i
            if m.group(1).lower() == 'subject' and not sub: sub = l[m.end():].strip()
        elif seen >= 2 and l.strip() and i - last > (2 if not sub else 0): break
    b = '\n'.join(L[last + 1:]) if seen else t; f = FOOT.search(b); b = b[:f.start()] if f else b; q = QUOT.search('\n' + b); c = b[:max(0, q.start() - 1)] if q else b
    return sub, c if len(c.strip()) > 2 else b
def looks_email(t): h = t[:700].lower(); return ('from:' in h) + ('subject:' in h) + ('sent:' in h or 'date:' in h) + ('to:' in h) >= 3
