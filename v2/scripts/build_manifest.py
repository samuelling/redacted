"""Census of every object the photographs in the release show, from their written descriptions.

    python v2/scripts/build_manifest.py CORPUS_DIR SCREEN_STATUS_JSON [SAMPLE]    # -> v2/data/manifest.json

SAMPLE, a number, also writes _research/census_audit_sample.json: for each kind, the sentences that many counted
photographs were counted on, for checking the word against the thing.

For each object in LEXICON: how many photographs describe it, how many of those pass the screen
(and so can be shown and used as modelling reference), and the file numbers. Nothing here reads
beneath a redaction; descriptions of people are counted for their objects only.
"""
import collections, json, re, sys
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
# A photograph counts for an object only when its description names the thing itself, standing in a room. The first
# census matched bare words, and words have other lives: "plate" is also a licence plate and a switch plate, "boxes" are
# also the DOJ's own black redaction boxes, "camera" is mostly where a person is looking, a "diamond" is mostly a pattern,
# and a shirt is mostly on somebody. So each entry now has, besides its words:
#   pre   words that must NOT come just before the match     ("licence" before "plate")
#   post  words that must NOT come just after it             ("towels" after "paper")
#   worn  True for things people wear or hold: a sentence that has a person in it does not count
# and matching is done sentence by sentence.
PERSON = re.compile(r"\b(wearing|wears|worn|dressed in|clad in|holding|holds|carrying|carries|man|men|woman|women|person|persons|people|individuals?|boys?|girls?|child|children|he|she|his|her|their|him|them)\b", re.I)
SENT = re.compile(r"(?<=[.;!?])\s+")
# A photograph counts for an object only if nobody is in it. The release also holds personal snapshots, with the DOJ's
# black boxes over the people in them; a snapshot of someone wearing a necklace is not a photograph of jewellery, and an
# object in the house must never stand for it or link to it. So a description must put no real person in the picture and
# mention no redaction. A person in a painting, a framed photograph or a statue is a thing in the room: a sentence where a
# word for a picture comes before the word for the person is read that way. When in doubt the photograph is left out.
#
# The audit of 8 Dec found five counted photographs with people in them. Three got through because the description's own
# word "photograph" ("the image contains a photograph of...") was read as a picture on the wall, so a loose photograph
# no longer counts as one: it must be framed, hung or on a wall. The others used words that were not on the list. A
# redaction is never excused, and neither is a nude, painted or not.
REAL = re.compile(r"\b(?:persons?|people|individuals?|m[ae]n(?!-made)|wom[ae]n|boys?|girls?|child(?:ren)?|bab(?:y|ies)|toddlers?|teen\w*|kids?|someone|somebody|selfies?|he|she|him|his|hers?|subject'?s|the subject (?:is|has|wears|appears)|they (?:are|is|were|have|has|appear|seem)|their (?:faces?|bod(?:y|ies)|heads?|hair|hands?|identit(?:y|ies))|wearing|wears|dressed in|clad in|posing|poses|smiling|(?:blonde|dark|brown|black|long|short|curly|gr[ae]y|red) hair|ears?|lips|cleavage|thighs?|breasts?|buttocks|wrists?|fingers?|shirtless|bikinis?|swimsuits?|lingerie|underwear"
                  r"|occupants?|passengers?|drivers?(?!'s? (?:seat|side|door))|riders?|adults?|couples?|famil(?:y|ies)(?! rooms?)|gloved|(?:a|human|person's|someone's) hands?(?! (?:trucks?|towels?|soap|rails?|sanitizer|dryer|pump|tools?|saw|held|cart|crank|wheel|mirror|shower|basin|sink))|guests?(?! (?:rooms?|bed\w*|house|bath\w*|suite|quarters|towels?|cottage|wing|accommodations?|chairs?|seating))|crowds?|workers?|staff|figure in the (?:fore|back)ground)\b", re.I)
NUDE = re.compile(r"\b(?:nude|nudes|naked|topless|unclothed|undressed|partially clothed|bare[- ]chested|erotic|explicit|genital\w*)\b", re.I)
DEPICT = re.compile(r"\b(?:paintings?|portraits?|posters?|statues?|statuettes?|sculptures?|busts?|figurines?|artworks?|drawings?|prints?|murals?|tapestr\w+|framed|dolls?|mannequins?|masks?|carv\w+|engrav\w+|illustrat\w+|sketch\w*|reliefs?|(?:hanging|hung|wall|walls)\W+(?:\w+\W+){0,2}(?:photographs?|photos?|pictures?)|(?:photographs?|photos?|pictures?) (?:hang\w*|hung|on the walls?|mounted))\b", re.I)
REDACT = re.compile(r"blacked[- ]out|black (?:box|boxes|bars?|rectangles?|squares?|areas?)|redact\w*|censor\w*|pixelat\w*|(?:faces?|identit\w+|features) (?:is|are|has been|have been) (?:obscured|blurred|covered|hidden)|obscured by a black|blurred (?:out|faces?)", re.I)
LEAD = re.compile(r"^\s*(?:the|this) (?:photograph|photo|image|picture)\b(?: (?:is|appears to be) an? (?:[\w-]+ ){0,3}(?:photograph|photo|image|picture|shot|view)\b)?", re.I)

# Many descriptions, above all of the personal snapshots in the later data sets, only transcribe the words visible in a
# picture ("the word PUSH is on a door handle") and say nothing of the scene; nine such photographs of people passed
# every screen. A photograph is counted only if its description describes the scene. This also leaves out the later
# sets' second copies of the search photographs, which carry transcriptions and were being counted twice.
SCENE = re.compile(r"\b(?:photograph|photo|image|picture)\s+(?:shows|depicts|captures|features|presents|displays|is (?:of|a|an)|was taken|appears to (?:show|be|depict|have))\b", re.I)
# ...and only if it is a photograph of a place or a thing. Screenshots, collages, graphics and scanned pages describe a
# scene too ("the image is a screenshot of an email with a photograph of a jet"), and were being counted.
NOT_SCENE = re.compile(r"\b(?:photograph|photo|image|picture)\s+(?:is|shows|displays|depicts|appears to be|appears to show|contains|features|presents|captures)\s+(?:an?\s+|the\s+|some\s+)?(?:[\w-]+\s+){0,3}(?:screenshots?|collages?|graphic|scan(?:ned)?|e-?mails?|web ?pages?|websites?|text messages?|documents?|flyers?|brochures?|advertisements?|floor plans?|diagrams?|maps?|spreadsheets?|forms?|letters?|invoices?|receipts?)\b", re.I)
# The census counts the photographs the FBI took in the searches, Data Sets 1 to 8. The later sets are mail, messages and
# attachments; the House Oversight production is not the Department's release at all. Both were being counted.
SEARCH_SETS = {f'DataSet{i}' for i in range(1, 9)}

def nobody(text):
    """True if the description is of a place or a thing, and puts no person in it."""
    if not SCENE.search(text) or NUDE.search(text): return False
    first = SENT.split(text.strip(), 1)[0]
    if NOT_SCENE.search(first): return False
    for sent in SENT.split(text):
        if REDACT.search(sent): return False                # the DOJ redacts people, not things
        s = LEAD.sub('', sent); hit = REAL.search(s)
        if not hit: continue
        d = DEPICT.search(s)
        if d and d.start() < hit.start(): continue          # a picture of a person, not a person
        return False
    return True

# The same audit read 25 counted photographs' sentences for each kind of object and found the word was often not the
# thing. Four rules now apply to every kind, besides each kind's own words:
#   hedge     "possibly a generator", "what appears to be a rifle case", "a cabinet or safe" is not a sighting
#   depicted  a boat in a painting, a car on a calendar: the thing is in a picture, not in the room
#   room      "server room", "locker room", "generator room" names a room, and "-like", "-shaped" names a resemblance
#   veto      a kind may name words that, anywhere in the sentence, mean another sense (not_in), or must be there (only_in)
HEDGE = re.compile(r"\b(?:possibly|perhaps|probably|presumably|maybe|likely|resembl\w+|similar to|reminiscent of|appears? to be|seems? to be|what (?:appears?|looks?|seems?) (?:to be|like)|looks? like|may be|might be|could be|some (?:sort|kind|type) of|suggest\w*)(?: (?:an?|the|some|of))*(?: (?!with\b|and\b|containing\b|including\b|featuring\b|where\b|that\b)[\w-]+){0,3}\s*$", re.I)
NUM = r"(?:one|two|three|four|five|six|more|so|several|a|an|the|some|other|another|similar)"
OR_AFTER = re.compile(r"^\s*,?\s*or\s+(?:an?\s+|the\s+|some\s+|possibly\s+)*((?:[\w-]+\s+){0,2}[\w-]+)", re.I)
OR_BEFORE = re.compile(r"((?:[\w-]+\s+){0,2}[\w-]+),?\s+or\s+(?:an?\s+|the\s+|some\s+|possibly\s+)*(?:[\w-]+\s+){0,2}$", re.I)
PICTURE = re.compile(r"\b(?<!of the )(?<!of this )(?<!in the )(?<!in this )(?:paintings?|pictures?|photographs?|photos?|artworks?|calendars?|posters?|murals?|prints?|images?|collages?|drawings?|illustrations?|magazines?|screens?|book covers?|labels?|logos?|stickers?)\b[^.;]{0,50}?\b(?:of|depict\w*|show\w*|featur\w*|portray\w*|display\w*|illustrat\w*)\b", re.I)
BREAK = re.compile(r"\b(?:hangs?|hung|hanging|above|over|beside|next to|behind|below|beneath|under|near|is|are|sits?|stands?|while|and there)\b|[,:]", re.I)
ROOM = re.compile(r"^(?:[\s]+(?:rooms?|closets?|facilit(?:y|ies))\b|-(?:like|shaped|style|styled|inspired|themed|patterned)\b|[\s]+(?:shaped|pattern(?:ed|s)?|motifs?|prints?|designs?|themed?|symbols?|icons?|logos?|images?|pictures?|photos?|photographs?|illustrations?|drawings?)\b)", re.I)
QUOTED = re.compile(r"(?<!\w)['\"\u201c\u2018][^'\"\u201c\u201d\u2018\u2019]{1,80}['\"\u201d\u2019](?!\w)")      # words read off a label: TOWEL WARMER is not a towel
PICTURES = {'painting', 'framed_photos', 'mural'}          # kinds that are pictures themselves

# key: (label, words, zone, size, pre, post, worn, not_in, only_in)   size: s = pile, m = furniture, l = ballroom
def L(label, rx, zone, size='s', pre=None, post=None, worn=False, not_in=None, only_in=None, case=False):
    rx_ = re.compile(r"\b(" + rx + r")\b", 0 if case else re.I)
    veto = lambda v: v and (v if hasattr(v, 'search') else re.compile(v, re.I))
    return (label, rx_, zone, size, pre and re.compile(r"(?:" + pre + r")[\s'\"-]*$", re.I), post and re.compile(r"^[\s'\"-]*(?:" + post + r")", re.I), worn, veto(not_in), veto(only_in))

def sightings(entry, text, key=''):
    """Each sentence of a description in which the thing itself is plainly said to be there, with the word that says so."""
    label, rx, zone, size, pre, post, worn, not_in, only_in = entry
    for sent in SENT.split(text):
        if worn and PERSON.search(sent): continue
        if not_in and not_in.search(sent): continue
        if only_in and not only_in.search(sent): continue
        lead = LEAD.match(sent); off = lead.end() if lead else 0
        quoted = [q.span() for q in QUOTED.finditer(sent)]
        for m in rx.finditer(sent):
            before, after = sent[max(off, m.start() - 60):m.start()], sent[m.end():m.end() + 40]
            if any(a <= m.start() and m.end() <= b for a, b in quoted): continue
            if pre and pre.search(before[-34:]): continue
            if post and post.search(after[:34]): continue
            if ROOM.search(after) or HEDGE.search(before): continue
            o = OR_AFTER.match(after)
            if o and not rx.search(o.group(1)) and not re.match(NUM + r"\b", o.group(1), re.I): continue
            o = OR_BEFORE.search(before)
            if o and not rx.search(o.group(1)) and not re.fullmatch(NUM, o.group(1).split()[-1], re.I): continue
            if key not in PICTURES:
                p = None
                for p in PICTURE.finditer(sent[off:m.start()]): pass
                if p and not BREAK.search(sent[off + p.end():m.start()]): continue
            yield m.group(0), sent
            break

def shows(entry, text, key=''):
    return next(sightings(entry, text, key), None) is not None

LETTERED = re.compile(r"(?:letters?|numbers?|numerals?|labell?ed|marked|reads?|reading|says?|saying|with(?: a| the)?(?: large| black| handwritten| printed)*) ['\"“‘][A-Z0-9]{1,3}['\"”’]")      # the search teams' own room labels: a sheet with 'FF' taped to a door
FLOOR = re.compile(r"(?:GROUND|\d+(?:ST|ND|RD|TH)|FIRST|SECOND|THIRD|FOURTH|FIFTH) FLOOR|CELLAR|BASEMENT")
EXIT = r"exit signs?|EXIT['\"”’]? signs?|signs? (?:that )?(?:reads?|reading|says?|saying|labell?ed|marked|with the word) ['\"“‘]?EXIT"

LEXICON = {
 # --- offices and paper
 'desk': L('Desk', r"desks?", 'office', 'm', pre=r"front|reception|school|help", post=r"lamps?|chairs?|phones?|organi[sz]ers?"), 'office_chair': L('Office chair', r"office chairs?|desk chairs?|swivel chairs?|rolling chairs?", 'office', 'm'),
 'computer': L('Computer', r"computers?|imacs?|desktop pc|pc tower", 'office', post=r"monitors?|screens?|mouse|mice|keyboards?|analysis"), 'monitor': L('Monitor', r"monitors?|computer screens?", 'office'),
 'keyboard': L('Keyboard', r"keyboards?", 'office', pre=r"piano|musical"), 'laptop': L('Laptop', r"laptops?|macbooks?", 'office'), 'printer': L('Printer', r"printers?|copiers?|fax machines?|scanners?", 'office', 'm'),
 'shredder': L('Paper shredder', r"shredders?", 'office'), 'telephone': L('Telephone', r"telephones?|landlines?|handsets?|desk phones?|multi-line phones?|corded phones?|office phones?", 'office', post=r"numbers?|poles?|lines?|wires?|booths?"),
 'filing': L('Filing cabinet', r"filing cabinets?|file cabinets?", 'office', 'm'), 'binder': L('Binder', r"binders?", 'office', post=r"clips?"), 'folder': L('Folder', r"folders?|manila envelopes?", 'office'),
 'paper': L('Papers', r"papers|paperwork|notepads?|notebooks?|envelopes?|(?:pieces?|sheets?|stacks?|piles?|reams?) of (?:paper|papers|documents)|loose documents|rolled(?:-up)? documents|documents (?:are|lie|scattered|stacked|piled)", 'office', post=r"towels?|with (?:the |a )?(?:large |black |handwritten )*letters?", not_in=LETTERED),
 'banker_box': L('Cardboard box', r"cardboard box(?:es)?|cartons?|banker'?s? box(?:es)?|storage box(?:es)?|moving box(?:es)?|file box(?:es)?|boxes", 'office', pre=r"black|redaction|junction|electrical|breaker|fuse|text|dialog|check|tool|jewel(?:le)?ry|pizza|mail|light|outlet|switch|window|planter|flower|cable|control|utility|shadow|gift|tissue|leather|wooden|milk|egg", post=r"of (?:milk|eggs|juice|cigarettes)", not_in=r"\bgrid\b"),
 'whiteboard': L('Whiteboard', r"whiteboards?", 'office', 'm'), 'blackboard': L('Blackboard', r"blackboards?|chalkboards?", 'office', 'm'),
 'books': L('Books', r"books?", 'library', post=r"cover for"), 'bookshelf': L('Bookshelf', r"bookshel(?:f|ves)|bookcases?", 'library', 'm'),
 'globe': L('Globe', r"globes?", 'library', pre=r"glass|frosted|opaque|light|lamp|snow|white|tinted|fixture with an?", post=r"or decorative sphere|or map", not_in=r"\b(?:lights?|fixtures?|lamps?|sconces?|chandeliers?|pendants?|bulbs?)\b"),
 'calculator': L('Pens, staplers and calculators', r"calculators?|staplers?|pens|pencils|scissors", 'office'),
 # --- media and surveillance
 'cd_dvd': L('CDs and DVDs', r"cds?|dvds?|compact discs?|cd-roms?", 'media', post=r"player|drive|rack|rw"), 'hard_drive': L('Hard drive', r"hard drives?|external drives?|usb drives?|thumb drives?", 'media', post=r"(?:is |are )?installed|bays?|slots?"),
 'server': L('Server rack', r"servers?|server racks?|network racks?|network switch(?:es)?|patch panels?", 'media', 'm', post=r"setup|closet|details?|names?|address(?:es)?|information"),
 'camera': L('Camera', r"cameras?|camcorders?", 'media', pre=r"(?:at|to|towards?|toward|from|facing|off|on|into|for|by|of|behind|near|closer to|away from|with) the|the|security|surveillance|dome|cctv|web|trail|backup|rear", post=r"angle|flash|is (?:positioned|angled|looking|tilted|held)|lens flare|operator|icon|roll|app|phone|or sensor|mounted on the ground|, photo gallery", worn=True),
 'security_cam': L('Security camera', r"security cameras?|surveillance cameras?|cctv|dome cameras?", 'media'), 'tv': L('Television', r"televisions?|tvs?|flat-screens?", 'media', 'm', pre=r"apple", post=r"stations?|wall mount|4k|monitors?|displays?"),
 'projector': L('Projector', r"projectors?", 'media'), 'speaker': L('Speaker', r"speakers?|subwoofers?|soundbars?|stereos?", 'media', worn=True), 'vhs': L('Video tapes', r"vhs|video ?tapes?|video ?cassettes?|cassettes?", 'media'),
 'intercom': L('Intercom and alarm panel', r"intercoms?|alarm panels?|security keypads?|keypad locks?", 'media'),
 # --- sitting rooms
 'sofa': L('Sofa', r"sofas?|couch(?:es)?|sectionals?|loveseats?", 'sitting', 'm'), 'armchair': L('Armchair', r"armchairs?|lounge chairs?|chaise", 'sitting', 'm'),
 'ottoman': L('Ottoman', r"ottomans?|footstools?", 'sitting', 'm'), 'coffee_table': L('Coffee table', r"coffee tables?", 'sitting', 'm'), 'side_table': L('Side table', r"side tables?|end tables?", 'sitting', 'm'),
 'rug': L('Rug', r"rugs?", 'sitting', 'm'), 'lamp': L('Lamp', r"lamps?|lampshades?", 'sitting', pre=r"heat|street"), 'chandelier': L('Chandelier', r"chandeliers?", 'sitting', 'm'),
 'piano': L('Piano', r"pianos?", 'sitting', 'm'), 'fireplace': L('Fireplace', r"fireplaces?|mantel(?:piece)?s?", 'sitting', 'm'), 'vase': L('Vase', r"vases?|urns?", 'sitting'),
 'candle': L('Candles', r"candles?|candelabras?", 'sitting', pre=r"faux|fake|electric", post=r"holders?|sticks?"), 'clock': L('Clock', r"clocks?", 'sitting'), 'mirror': L('Mirror', r"mirrors?", 'sitting', 'm', pre=r"rearview|rear-view|side|wing"),
 'pillow': L('Pillows and cushions', r"pillows?|cushions?", 'sitting'), 'curtain': L('Curtains', r"curtains?|drapes?", 'sitting', 'm', pre=r"shower"),
 # --- bedrooms
 'bed': L('Bed', r"beds?|four-poster|mattress(?:es)?|headboards?", 'bedroom', 'm', pre=r"flower|garden|truck|flat|river|massage|tanning|planting|raised|gravel|dump|cargo", post=r"pads?"), 'nightstand': L('Nightstand', r"nightstands?|bedside tables?", 'bedroom', 'm'),
 'dresser': L('Dresser', r"dressers?|chests? of drawers|wardrobes?|armoires?", 'bedroom', 'm'), 'bedding': L('Bedding', r"bedding|blankets?|duvets?|comforters?|bed ?sheets|bed linens?|linens", 'bedroom'),
 # --- massage rooms
 'massage_table': L('Massage table', r"massage tables?|massage beds?|massage chairs?", 'massage', 'm'), 'towel': L('Towels', r"towels?", 'massage', pre=r"paper", post=r"racks?|bars?|rails?|warmers?|holders?|rings?|hooks?|dispensers?"),
 'lotion': L('Lotion', r"lotions?|massage oils?|body oils?|essential oils?", 'massage'), 'robe': L('Robes', r"robes?|bathrobes?", 'massage', worn=True),
 # --- bathrooms
 'sink': L('Sink and vanity', r"sinks?|vanit(?:y|ies)|faucets?", 'bath', 'm'), 'toilet': L('Toilet', r"toilets?|bidets?", 'bath', 'm', post=r"paper|tissue|brush|seat cover|rolls?"), 'bathtub': L('Bathtub', r"bathtubs?|tubs?", 'bath', 'm', pre=r"plastic|storage|rubber"),
 'shower': L('Shower', r"showers?", 'bath', 'm', post=r"curtains?|gel|caps?"), 'toiletries': L('Toiletries', r"toiletries|toothbrush(?:es)?|toothpaste|shampoo|soap|mouthwash|hairbrush|cosmetics?|makeup", 'bath'),
 'tissue': L('Tissues and paper towels', r"tissues?|toilet paper|paper towels?", 'bath', post=r"holders?|dispensers?"), 'hairdryer': L('Hair dryer', r"hair ?dryers?", 'bath'),
 # --- kitchens
 'refrigerator': L('Refrigerator', r"refrigerators?|fridges?|freezers?", 'kitchen', 'm'), 'oven': L('Oven and range', r"ovens?|stoves?|stovetops?|cooktops?|kitchen ranges?|gas ranges?", 'kitchen', 'm', pre=r"microwave|toaster"),
 'microwave': L('Microwave', r"microwaves?", 'kitchen'), 'dishwasher': L('Dishwasher', r"dishwashers?", 'kitchen', 'm'), 'coffee_maker': L('Kettles, toasters and coffee makers', r"coffee makers?|coffee machines?|espresso|kettles?|toasters?|blenders?", 'kitchen'),
 'bottle': L('Bottles', r"bottles?|jugs?", 'kitchen', pre=r"spray"), 'cans_jars': L('Jars and cans', r"jars?|canned|tin cans?|soda cans?|cans of", 'kitchen', pre=r"candles? in an?(?: glass)?", post=r"paint"),
 'dishes': L('Dishes', r"plates?|bowls?|dishes|cups?|mugs?|saucers?|glassware|(?:wine|drinking|water|champagne|cocktail|shot) glass(?:es)?|silverware|cutlery|utensils", 'kitchen',
             pre=r"licen[cs]e|switch|light|outlet|cover|strike|wall|name|face|metal|steel|door|kick|base|mounting|lock|number|registration|vehicle|car|tectonic|writing|satellite|toilet|sink|brass|rubber|dice|suction|pen|pencil", post=r"holders?|of (?:candy|fruit)|holding|filled with pens|, likely for dice"),
 'wine': L('Wine', r"wine", 'kitchen'), 'cooler': L('Cooler', r"coolers?", 'kitchen', pre=r"water", post=r"tones?|colou?rs?|temperatures?|hues?"), 'dining_table': L('Dining table', r"dining tables?|conference tables?", 'kitchen', 'm'),
 'chair': L('Chair', r"chairs?|stools?", 'kitchen', 'm', pre=r"dental|massage|wheel|step|office|desk|swivel|rolling|lounge|deck"), 'trash_can': L('Trash can', r"trash cans?|trash bins?|wastebaskets?|garbage cans?|waste bins?|recycling bins?", 'kitchen'),
 # --- laundry and cleaning
 'washer': L('Washer and dryer', r"washers?|washing machines?|dryers?", 'laundry', 'm', pre=r"pressure|power|hand|hair|blow"), 'vacuum': L('Vacuum', r"vacuums?|vacuum cleaners?", 'laundry', post=r"bags?|hoses?|attachments?"),
 'mop': L('Mops and brooms', r"mops?|brooms?|dustpans?", 'laundry'), 'bucket': L('Buckets', r"buckets?|pails?", 'laundry', pre=r"with a large|loader|excavator|paint|ice|arm and|hydraulic", post=r"of paint|seats?|attachments?", not_in=r"\b(?:excavators?|backhoes?|loaders?)\b"),
 'cleaning': L('Cleaning supplies', r"cleaning supplies|spray bottles?|detergents?|cleaners?|bleach", 'laundry', pre=r"vacuum"),
 'laundry_basket': L('Baskets', r"baskets?|hampers?", 'laundry'), 'iron': L('Iron and steamer', r"ironing boards?|steamers?", 'laundry'),
 # --- closets
 'clothing': L('Clothes', r"hangers?|garments?|clothing|clothes|shirts?|jackets?|coats?|suits?|dress(?:es)?", 'closet', pre=r"empty", post=r"of arms|shirt|code|racks?|rods?|rails?|bags?|hooks?", worn=True), 'shoes': L('Shoes', r"shoes?|boots?|sneakers?|slippers?|sandals?", 'closet', pre=r"boat", post=r"polish|racks?", worn=True),
 'luggage': L('Luggage', r"luggage|suitcases?|duffels?|duffel bags?|backpacks?|travel bags?|garment bags?|briefcases?|tote bags?|handbags?|purses?", 'closet', pre=r"plastic|clear", worn=True), 'hat': L('Hats', r"hats?|baseball caps?|helmets?", 'closet', worn=True),
 # --- gym
 'gym_machine': L('Gym machine', r"multi-gym|multi-station (?:exercise|weight) machines?|exercise machines?|treadmills?|ellipticals?|elliptical (?:machine|trainer)s?|stationary bi(?:ke|cycle)s?|exercise bikes?|spin bikes?|recumbent bi(?:ke|cycle)s?|rowing machines?|weight machines?", 'gym', 'm'), 'weights': L('Weights', r"dumbbells?|weights|barbells?|kettlebells?", 'gym'),
 'yoga': L('Mats and balls', r"yoga mats?|exercise balls?|exercise mats?", 'gym'), 'bicycle': L('Bicycle', r"bicycles?|bikes?", 'gym', 'm', pre=r"stationary|exercise|recumbent|spin|quad|dirt|motor", not_in=r"\bgym\b|digital display"),
 'surfboard': L('Surfboards and paddleboards', r"surfboards?|paddleboards?", 'gym', 'm'), 'kayak': L('Kayak', r"kayaks?|canoes?", 'gym', 'm'),
 # --- mechanical
 'pipes': L('Pipes, valves and conduit', r"pipes?|piping|valves?|conduits?", 'mechanical', 'm'),
 'tank': L('Tank', r"tanks?|water heaters?|boilers?|(?:gas|oxygen|propane) cylinders?", 'mechanical', 'm', pre=r"fish|toilet|its|think", post=r"tops?|of the toilet|and bowl", not_in=r"\btoilets?\b"),
 'pump': L('Pump', r"pumps?", 'mechanical', 'm', pre=r"soap|hand|lotion|heat", post=r"bottles?|dispensers?|tops?|action"), 'filter': L('Filter', r"filters?|filtration", 'mechanical', 'm', pre=r"light to|to|cigarette|coffee|photo", post=r"into|through|in from"),
 'duct': L('Ducts', r"ducts?|ductwork", 'mechanical', 'm', post=r"tape"), 'air_conditioner': L('Air conditioner', r"air conditioners?|air[- ]conditioning units?|air handlers?|ac units?", 'mechanical', 'm'), 'dehumidifier': L('Dehumidifier', r"dehumidifiers?", 'mechanical', 'm'),
 'generator': L('Generator', r"generators?", 'mechanical', 'l'), 'electrical': L('Electrical panel', r"electrical panels?|breaker (?:box|panel)(?:es|s)?|fuse box(?:es)?|electrical cabinets?|switchgear", 'mechanical', 'm'), 'junction_box': L('Junction box', r"junction box(?:es)?|electrical box(?:es)?", 'mechanical'),
 'tools': L('Tools', r"tools?|toolbox(?:es)?|drills?|wrench(?:es)?|hammers?|(?:angle|bench) grinders?", 'mechanical', pre=r"cleaning|grooming|writing|fireplace"), 'ladder': L('Ladder', r"ladders?|stepladders?", 'mechanical', 'm', post=r"handles?|rungs?"),
 'extinguisher': L('Fire extinguisher', r"extinguishers?", 'mechanical'), 'hose': L('Hose and cable', r"hoses?|cables?|cords?|wires?|spools?", 'mechanical', pre=r"vacuum|vacuum cleaner|rope or|fabric,?", post=r"racks?|mesh|baskets?|shelv\w+|frames?|hangers?|cutters?|ties?", not_in=r"\bshowers?\b"), 'workbench': L('Workbench', r"workbench(?:es)?", 'mechanical', 'm'),
 'shelving': L('Storage shelving', r"shelving(?: units?)?|storage racks?|(?:metal|wire|steel|industrial) shelves", 'mechanical', 'm'), 'paint': L('Paint cans', r"paint cans?|cans of paint|paint buckets?|buckets of paint", 'mechanical'), 'fan': L('Fan', r"fans?", 'mechanical', post=r"of", pre=r"cooling"),
 'locker': L('Lockers', r"lockers?", 'mechanical', 'm', post=r"areas?"), 'cart': L('Cart and dolly', r"carts?|doll(?:y|ies)|hand trucks?", 'mechanical', 'm', pre=r"golf"),
 # --- the ballroom: vehicles, plant, building stock
 'atv': L('ATV', r"atvs?|all-terrain vehicles?|quad bikes?|polaris|kawasaki|utility vehicles?|utvs?", 'ballroom', 'l'), 'golf_cart': L('Golf cart', r"golf carts?", 'ballroom', 'l', pre=r"similar to|like|resembling"),
 'truck': L('Truck', r"trucks?|pickups?|vans?|tankers?", 'ballroom', 'l', pre=r"hand|toy|model|reinh", post=r"wash|hausen"), 'car': L('Car', r"cars?|sedans?|suvs?|jeeps?|limousines?|convertibles?", 'ballroom', 'l', pre=r"toy|model|golf|cable|rail|side-by-side", post=r"batter(?:y|ies)|parts?|seats?|keys?|doors?|wash|ports?|garages?|parks?|dealership|wax|covers?|jacks?|tires?|chargers?|magazines?|stereo|radio"),
 'excavator': L('Excavator', r"excavators?|backhoes?", 'ballroom', 'l'), 'loader': L('Loader and telehandler', r"loaders?|telehandlers?|skid[- ]steers?|forklifts?", 'ballroom', 'l', not_in=r"wash|laundry|dryer"), 'tractor': L('Tractor', r"tractors?", 'ballroom', 'l'), 'mower': L('Mower', r"mowers?", 'ballroom', 'l'),
 'trailer': L('Trailer', r"trailers?", 'ballroom', 'l'), 'boat': L('Boat', r"boats?|yachts?|sailboats?|dingh(?:y|ies)|catamarans?", 'ballroom', 'l', pre=r"paper|toy|model", post=r"shoes?|trailers?|motors?|or aircraft|house|covers?"), 'jetski': L('Jet ski', r"jet ?skis?|personal watercraft|watercraft|waverunners?", 'ballroom', 'l'),
 'helicopter': L('Helicopter', r"helicopters?", 'ballroom', 'l'), 'jet': L('Jet aircraft', r"jets?|airplanes?|aircraft|planes?", 'ballroom', 'l', pre=r"water|paper|model|toy|interior of an|layout of an|boat or", post=r"skis?|ski|black|engine icon|debris|cabin"), 'motorcycle': L('Motorcycle', r"motorcycles?", 'ballroom', 'l'),
 'pallet': L('Pallets and lumber', r"pallets?|lumber|(?:sheets?|stacks?|piles?) of (?:plywood|drywall|wood|boards)", 'ballroom', 'l', pre=r"constructed from|made of"),
 'barrel': L('Barrels and drums', r"barrels?|drums?", 'ballroom', 'l', pre=r"brake|snare|bass|dryer|washer|front|rear|rotating|cylindrical|its", post=r"door|at the front|shades?|lampshades?|pendants?|tables?", not_in=r"\b(?:rollers?|mixers?|dryers?|washing machines?|compactors?)\b"),
 'cinder': L('Concrete blocks', r"cinder ?blocks?|concrete blocks?", 'ballroom', 'l', pre=r"(?:constructed|made|built|composed) (?:of|from)(?: [\w-]+){0,3}|painted|of white|white|of exposed|tiles or|visible on the|stone or|drywall and(?: [\w-]+){0,2}", post=r"walls?|construction|wall|visible on", not_in=r"\bwalls?\b|hearth|\bfloor\b|walkway|paved|patio|foundation"),
 'shipping_container': L('Shipping container', r"shipping containers?|cargo containers?", 'ballroom', 'l'), 'crate': L('Crates', r"crates?", 'ballroom', 'm'), 'storage_bin': L('Storage bins', r"storage containers?|storage bins?|storage tubs?|plastic (?:bins?|tubs?|totes?|containers?)", 'ballroom'),
 'compactor': L('Rollers and compactors', r"compactors?|road rollers?|steam ?rollers?", 'ballroom', 'l'), 'dumpster': L('Dumpster', r"dumpsters?", 'ballroom', 'l'), 'tarp': L('Tarps and plastic sheeting', r"tarps?|tarpaulins?|sheeting", 'ballroom', pre=r"metal|corrugated(?: metal)?|steel"), 'fuel': L('Fuel and gas cans', r"gas cans?|fuel|diesel|propane", 'ballroom'),
 'umbrella': L('Umbrellas', r"umbrellas?", 'ballroom', 'l', post=r"stands?", worn=True), 'lounger': L('Loungers and patio furniture', r"loungers?|sun ?beds?|patio furniture|deck chairs?", 'ballroom', 'l', worn=True), 'grill': L('Grill', r"grills?|barbecues?", 'ballroom', 'l', pre=r"circular|fan|metal|protective|front|speaker"),
 'ambulance': L('Ambulance', r"ambulances?", 'ballroom', 'l'),
 # --- the unmundane
 'safe': L('Safe', r"safes?|vaults?", 'sinister', 'm'), 'dental_chair': L('Dental chair', r"dental chairs?|dentist'?s? chairs?", 'sinister', 'm'), 'dental_room': L('Dental room', r"dental|dentist", 'sinister', 'm', post=r"care|floss|kits?|hygiene"),
 'medical': L('Medical and examination equipment', r"medical|oxygen|syringes?|stethoscopes?|examination tables?", 'sinister', 'm', post=r"space|services|monitoring|scan|x-ray|-looking|or emergency|office|center|centre|records?|bills?"),
 'mask': L('Masks on the wall', r"masks?", 'sinister', pre=r"dust|gas|surgical|face|oxygen|diving|snorkel|ski", worn=True),
 'taxidermy': L('Taxidermy and animal skins', r"taxiderm\w*|(?:tiger|zebra|bear|lion|leopard|cow|animal)(?:-| )?(?:skin|hide|pelt)s?(?: rugs?)?|(?:tiger|zebra|bear|lion|leopard) rugs?|mounted (?:animal )?heads?|antlers?|stuffed (?:tiger|lion|bear|bird|animal head)s?", 'sinister', 'm', post=r"toys?"),
 'mannequin': L('Mannequin', r"mannequins?|dress forms?|torso forms?", 'sinister', 'm'), 'chess': L('Chess set', r"chess\w*", 'sinister', 'm'), 'sculpture': L('Sculpture and busts', r"sculptures?|statues?|busts?|figurines?", 'sinister', 'm'),
 'painting': L('Paintings', r"paintings?|artworks?|framed art", 'sinister', 'm'), 'mural': L('Murals', r"murals?|frescos?|frescoes", 'sinister', 'm'), 'framed_photos': L('Framed pictures and photographs', r"framed photo\w*|framed pictures?|picture frames?|photo frames?", 'sinister'),
 'sundial': L('Sundial', r"sundials?", 'sinister', 'l'), 'temple': L('Gazebos and pavilions', r"temples?|pavilions?|gazebos?", 'sinister', 'l'), 'rifle': L('Firearms', r"rifles?|guns?|firearms?|handguns?|pistols?|ammunition|holsters?", 'sinister', pre=r"nail|glue|staple|caulk|caulking|spray|heat|grease|massage", post=r"cases?|safes?|racks?"),
 'binoculars': L('Binoculars and telescope', r"binoculars|telescopes?", 'sinister', worn=True), 'passport': L('Passports', r"passports?", 'sinister'),
 'cash': L('Cash', r"cash|currency|banknotes?|dollar bills?|stacks? of (?:money|bills)", 'sinister', post=r"register|exchange|conversions?"), 'watch': L('Watches', r"(?:wrist|pocket)[- ]?watch(?:es)?|watch(?:es)?", 'sinister', pre=r"to|can|will|night|neighbou?rhood", post=r"bands?|over|as\b|towers?|dogs?|tv|the\b|them|for\b|from", worn=True),
 'jewellery': L('Jewellery', r"jewel(?:le)?ry|necklaces?|bracelets?|earrings?", 'sinister', post=r"or cosmetic|stores?|shops?", worn=True),
 'gong': L('Gong', r"gongs?", 'sinister', 'm'), 'cage': L('Cages and tanks for animals', r"(?:bird|animal|dog|pet) cages?|birdcages?|aquariums?|terrariums?|kennels?|fish tanks?", 'sinister', 'm'), 'school_desk': L('School desks', r"school desks?|classroom", 'sinister', 'm'),
 'stretcher': L('Stretcher', r"stretchers?|gurneys?", 'sinister', 'l'), 'wheelchair': L('Wheelchair', r"wheelchairs?", 'sinister', 'm', post=r"symbol|ramp|accessible|access|lift"), 'handcuffs': L('Restraints', r"handcuffs?|restraints?|shackles?", 'sinister'),
 'pool_table': L('Pool table and games', r"pool tables?|billiards?|foosball|arcade|pinball", 'sitting', 'm'), 'guitar': L('Guitar', r"guitars?", 'sitting', worn=True), 'toy': L('Toys', r"toys?|teddy bears?|stuffed animals?|plush (?:toys?|animals?)", 'sinister'),
 'cigar': L('Cigars and ashtrays', r"cigars?|cigarettes?|ashtrays?", 'sitting', worn=True), 'flag': L('Flags', r"flags?", 'sitting'),
 # the signs, by what they say: most are not EXIT signs but the letters the search teams taped to each door
 'room_label': L('Lettered sheets on doors', r"signs?|notes?|labels?|placards?|(?:pieces?|sheets?) of paper|papers?", 'mechanical', only_in=LETTERED), 'floor_sign': L('Floor signs', r"signs?|signage|plaques?", 'mechanical', only_in=FLOOR),
 'exit_sign': L('Exit signs', EXIT, 'mechanical'),
 'sign': L('Signs', r"signs?|signage", 'mechanical', post=r"of\b", not_in=re.compile(LETTERED.pattern + '|' + FLOOR.pattern + r"|(?i:exit)")),
}

def main(corpus, status_json, sample=0):
    con = duckdb.connect(); con.execute("PRAGMA threads=2")
    every_photo = con.execute(f"select file_key, any_value(dataset), max_by(additional_notes, length(additional_notes)) from read_parquet('{corpus}/data/documents/*.parquet') where is_photo and length(additional_notes) > 40 and file_key not in (select file_key from read_parquet('{corpus}/data/documents/*.parquet') where additional_notes ilike '%safety filter%' or additional_notes like '[Processed by%') group by file_key").fetchall()
    rows = [r for r in every_photo if r[1] in SEARCH_SETS]
    # a photograph the describing models' content filters refused has no description: it is never counted for an object, fetched or linked
    refused = con.execute(f"select count(distinct file_key) from read_parquet('{corpus}/data/documents/*.parquet') where is_photo and (additional_notes ilike '%safety filter%' or additional_notes like '[Processed by%')").fetchone()[0]
    status = json.load(open(status_json))
    clear = {k for k, ds, n in rows if nobody(n)}
    out, seen = {}, {}
    for key, entry in LEXICON.items():
        label, zone, size = entry[0], entry[2], entry[3]
        every = [(k, ds, status.get(k), n) for k, ds, n in rows if shows(entry, n, key)]; hits = [h for h in every if h[0] in clear and h[2] != 'flagged']      # nobody in it, and the image detectors agree
        ok = [k for k, ds, s, n in hits if s == 'pass']
        out[key] = {'label': label, 'zone': zone, 'size': size, 'photos': len(hits), 'shown': len(ok), 'files': [[k, ds] for k, ds, s, n in hits][:4000], 'refs': [[k, ds] for k, ds, s, n in hits if s == 'pass'][:400], 'peopled': len(every) - len(hits)}
        if key in ('room_label', 'floor_sign'):      # what each one says, so the sheet in the house can say it too
            said = {}
            for k, ds, s, n in hits:
                sent = next(sightings(entry, n, key))[1]; q = [t.group(0)[1:-1].strip() for t in QUOTED.finditer(sent)]
                q = [t for t in q if (re.fullmatch(r"[A-Z0-9]{1,3}", t) if key == 'room_label' else FLOOR.search(t))]
                if q: said[k] = q[0].upper()
            out[key]['text'] = said
        if sample:      # for the audit: the sentence each of a random few was counted on
            import random
            seen[key] = {'label': label, 'counted': len(hits), 'sample': [[k, ds, *next(sightings(entry, n, key))] for k, ds, s, n in random.Random(8).sample(hits, min(sample, len(hits)))]}
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'manifest.json').write_text(json.dumps({'photographs': len(every_photo), 'searched': len(rows), 'unpeopled': len(clear), 'refused': refused, 'objects': out}))
    (ROOT / '_research').mkdir(exist_ok=True); (ROOT / '_research' / 'linkable.json').write_text(json.dumps(sorted(k for k in clear if status.get(k) == 'pass')))      # the only photographs an object may link to
    if sample: (ROOT / '_research' / 'census_audit_sample.json').write_text(json.dumps(seen))
    print('photographs', len(every_photo), 'from the searches', len(rows), 'with nobody', len(clear))
    by = collections.defaultdict(list)
    for k, v in out.items(): by[v['zone']].append((v['photos'], v['shown'], k))
    for z, items in by.items(): print(z.upper(), ' '.join(f"{k}:{n}/{s}" for n, s, k in sorted(items, reverse=True)))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
