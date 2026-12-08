"""Census of every object the photographs in the release show, from their written descriptions.

    python v2/scripts/build_manifest.py CORPUS_DIR SCREEN_STATUS_JSON    # -> v2/data/manifest.json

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
REAL = re.compile(r"\b(?:persons?|people|individuals?|m[ae]n(?!-made)|wom[ae]n|boys?|girls?|child(?:ren)?|bab(?:y|ies)|toddlers?|teen\w*|kids?|someone|somebody|selfies?|he|she|him|his|hers?|subject'?s|the subject (?:is|has|wears|appears)|they (?:are|is|were|have|has|appear|seem)|their (?:faces?|bod(?:y|ies)|heads?|hair|hands?|identit(?:y|ies))|wearing|wears|dressed in|clad in|posing|poses|smiling|(?:blonde|dark|brown|black|long|short|curly|gr[ae]y|red) hair|ears?|lips|cleavage|thighs?|breasts?|buttocks|wrists?|fingers?|nude|naked|shirtless|topless|bikinis?|swimsuits?|lingerie|underwear)\b", re.I)
DEPICT = re.compile(r"\b(?:paintings?|portraits?|photographs?|photos?|pictures?|posters?|statues?|statuettes?|sculptures?|busts?|figurines?|artworks?|drawings?|prints?|murals?|tapestr\w+|depict\w*|framed|frames?|dolls?|mannequins?|masks?|magazines?|covers?|screens?|carv\w+|engrav\w+|figures?|illustrat\w+|sketch\w*|reliefs?)\b", re.I)
REDACT = re.compile(r"blacked[- ]out|black (?:box|boxes|bars?|rectangles?|squares?|areas?)|redact\w*|censor\w*|pixelat\w*", re.I)
LEAD = re.compile(r"^\s*(?:the|this) (?:photograph|photo|image|picture)\b", re.I)

# Many descriptions, above all of the personal snapshots in the later data sets, only transcribe the words visible in a
# picture ("the word PUSH is on a door handle") and say nothing of the scene; nine such photographs of people passed
# every screen. A photograph is counted only if its description describes the scene. This also leaves out the later
# sets' second copies of the search photographs, which carry transcriptions and were being counted twice.
SCENE = re.compile(r"\b(?:photograph|photo|image|picture)\s+(?:shows|depicts|captures|features|presents|displays|is (?:of|a|an)|was taken|appears to (?:show|be|depict|have))\b", re.I)

def nobody(text):
    """True if the description describes the scene and puts no person in it."""
    if not SCENE.search(text): return False
    for sent in SENT.split(text):
        s = LEAD.sub('', sent); hit = REAL.search(s) or REDACT.search(s)
        if not hit: continue
        d = DEPICT.search(s)
        if d and d.start() < hit.start(): continue          # a picture of a person, not a person
        return False
    return True

# key: (label, words, zone, size, pre, post, worn)   size: s = pile, m = furniture, l = ballroom
def L(label, rx, zone, size='s', pre=None, post=None, worn=False):
    return (label, re.compile(r"\b(" + rx + r")\b", re.I), zone, size, pre and re.compile(r"(?:" + pre + r")[\s'\"-]*$", re.I), post and re.compile(r"^[\s'\"-]*(?:" + post + r")", re.I), worn)

def shows(entry, text):
    label, rx, zone, size, pre, post, worn = entry
    for sent in SENT.split(text):
        if worn and PERSON.search(sent): continue
        for m in rx.finditer(sent):
            if pre and pre.search(sent[max(0, m.start() - 34):m.start()]): continue
            if post and post.search(sent[m.end():m.end() + 34]): continue
            return True
    return False

LEXICON = {
 # --- offices and paper
 'desk': L('Desk', r"desks?", 'office', 'm', pre=r"front|reception|school|help"), 'office_chair': L('Office chair', r"office chairs?|desk chairs?|swivel chairs?|rolling chairs?", 'office', 'm'),
 'computer': L('Computer', r"computers?|imacs?|desktop pc|pc tower", 'office'), 'monitor': L('Monitor', r"monitors?|computer screens?", 'office'),
 'keyboard': L('Keyboard', r"keyboards?", 'office', pre=r"piano|musical"), 'laptop': L('Laptop', r"laptops?|macbooks?", 'office'), 'printer': L('Printer', r"printers?|copiers?|fax machines?|scanners?", 'office', 'm'),
 'shredder': L('Paper shredder', r"shredders?", 'office'), 'telephone': L('Telephone', r"telephones?|landlines?|handsets?|desk phones?|multi-line phones?|corded phones?|office phones?", 'office', post=r"numbers?|poles?|lines?|wires?|booths?"),
 'filing': L('Filing cabinet', r"filing cabinets?|file cabinets?", 'office', 'm'), 'binder': L('Binder', r"binders?", 'office'), 'folder': L('Folder', r"folders?|manila envelopes?", 'office'),
 'paper': L('Papers', r"papers|paperwork|notepads?|notebooks?|envelopes?|(?:pieces?|sheets?|stacks?|piles?|reams?) of (?:paper|papers|documents)|loose documents|rolled(?:-up)? documents|documents (?:are|lie|scattered|stacked|piled)", 'office', post=r"towels?"),
 'banker_box': L('Cardboard box', r"cardboard box(?:es)?|banker'?s? box(?:es)?|storage box(?:es)?|moving box(?:es)?|file box(?:es)?|boxes", 'office', pre=r"black|redaction|junction|electrical|breaker|fuse|text|dialog|check|tool|jewel(?:le)?ry|pizza|mail|light|outlet|switch|window|planter|flower|cable|control|utility|shadow|gift"),
 'whiteboard': L('Whiteboard', r"whiteboards?", 'office', 'm'), 'blackboard': L('Blackboard with equations', r"blackboards?|chalkboards?", 'office', 'm'),
 'books': L('Books', r"books?", 'library', post=r"cover for"), 'bookshelf': L('Bookshelf', r"bookshel(?:f|ves)|bookcases?", 'library', 'm'), 'globe': L('Globe', r"globes?", 'library', pre=r"glass|frosted|opaque|light|lamp|snow"),
 'calculator': L('Calculator, stapler, pens', r"calculators?|staplers?|pens|pencils|scissors", 'office'),
 # --- media and surveillance
 'cd_dvd': L('CDs and DVDs', r"cds?|dvds?|compact discs?|cd-roms?", 'media', post=r"player|drive|rack"), 'hard_drive': L('Hard drive', r"hard drives?|external drives?|usb drives?|thumb drives?", 'media'),
 'server': L('Server rack', r"servers?|server racks?|network racks?|routers?|network switch(?:es)?|patch panels?|modems?", 'media', 'm'),
 'camera': L('Camera', r"cameras?|camcorders?|tripods?", 'media', pre=r"(?:at|to|towards?|toward|from|facing|off|on|into|for|by|of|behind|near|closer to|away from|with) the|the|security|surveillance|dome|cctv|web|trail|backup|rear", post=r"angle|flash|is (?:positioned|angled|looking|tilted|held)|lens flare|operator|icon|roll|app|phone", worn=True),
 'security_cam': L('Security camera', r"security cameras?|surveillance cameras?|cctv|dome cameras?", 'media'), 'tv': L('Television', r"televisions?|tvs?|flat-screens?", 'media', 'm', pre=r"apple", post=r"stations?|wall mount|4k"),
 'projector': L('Projector', r"projectors?", 'media'), 'speaker': L('Speaker', r"speakers?|subwoofers?|soundbars?|stereos?", 'media', worn=True), 'vhs': L('Video tapes', r"vhs|video ?tapes?|video ?cassettes?|cassettes?", 'media'),
 'intercom': L('Intercom and keypad', r"intercoms?|alarm panels?|security keypads?|keypads?", 'media', pre=r"phone|telephone|numeric|calculator"),
 # --- sitting rooms
 'sofa': L('Sofa', r"sofas?|couch(?:es)?|sectionals?|loveseats?", 'sitting', 'm'), 'armchair': L('Armchair', r"armchairs?|lounge chairs?|chaise", 'sitting', 'm'),
 'ottoman': L('Ottoman', r"ottomans?|footstools?", 'sitting', 'm'), 'coffee_table': L('Coffee table', r"coffee tables?|side tables?|end tables?", 'sitting', 'm'),
 'rug': L('Rug', r"rugs?", 'sitting', 'm'), 'lamp': L('Lamp', r"lamps?|lampshades?", 'sitting', pre=r"heat|street"), 'chandelier': L('Chandelier', r"chandeliers?", 'sitting', 'm'),
 'piano': L('Piano', r"pianos?", 'sitting', 'm'), 'fireplace': L('Fireplace', r"fireplaces?|mantel(?:piece)?s?", 'sitting', 'm'), 'vase': L('Vase', r"vases?|urns?", 'sitting'),
 'candle': L('Candles', r"candles?|candelabras?", 'sitting'), 'clock': L('Clock', r"clocks?", 'sitting'), 'mirror': L('Mirror', r"mirrors?", 'sitting', 'm', pre=r"rearview|rear-view|side|wing"),
 'pillow': L('Pillows and cushions', r"pillows?|cushions?", 'sitting'), 'curtain': L('Curtains', r"curtains?|drapes?", 'sitting', 'm', pre=r"shower"),
 # --- bedrooms
 'bed': L('Bed', r"beds?|four-poster|mattress(?:es)?|headboards?", 'bedroom', 'm', pre=r"flower|garden|truck|flat|river|massage|tanning|planting|raised|gravel"), 'nightstand': L('Nightstand', r"nightstands?|bedside tables?", 'bedroom', 'm'),
 'dresser': L('Dresser', r"dressers?|chests? of drawers|wardrobes?|armoires?", 'bedroom', 'm'), 'bedding': L('Bedding', r"bedding|blankets?|duvets?|comforters?|bed ?sheets|bed linens?|linens", 'bedroom'),
 # --- massage rooms
 'massage_table': L('Massage table', r"massage tables?|massage beds?|massage chairs?", 'massage', 'm'), 'towel': L('Towels', r"towels?", 'massage', pre=r"paper"),
 'lotion': L('Lotions and oils', r"lotions?|massage oils?|body oils?|essential oils?", 'massage'), 'robe': L('Robes', r"robes?|bathrobes?", 'massage', worn=True),
 # --- bathrooms
 'sink': L('Sink and vanity', r"sinks?|vanit(?:y|ies)|faucets?", 'bath', 'm'), 'toilet': L('Toilet', r"toilets?|bidets?", 'bath', 'm', post=r"paper|tissue|brush|seat cover|rolls?"), 'bathtub': L('Bathtub', r"bathtubs?|tubs?", 'bath', 'm', pre=r"plastic|storage|rubber"),
 'shower': L('Shower', r"showers?", 'bath', 'm'), 'toiletries': L('Toiletries', r"toiletries|toothbrush(?:es)?|toothpaste|shampoo|soap|mouthwash|hairbrush|cosmetics?|makeup", 'bath'),
 'tissue': L('Tissues and toilet paper', r"tissues?|toilet paper|paper towels?", 'bath'), 'hairdryer': L('Hair dryer', r"hair ?dryers?", 'bath'),
 # --- kitchens
 'refrigerator': L('Refrigerator', r"refrigerators?|fridges?|freezers?", 'kitchen', 'm'), 'oven': L('Oven and range', r"ovens?|stoves?|stovetops?|cooktops?|kitchen ranges?|gas ranges?", 'kitchen', 'm'),
 'microwave': L('Microwave', r"microwaves?", 'kitchen'), 'dishwasher': L('Dishwasher', r"dishwashers?", 'kitchen', 'm'), 'coffee_maker': L('Coffee maker', r"coffee makers?|coffee machines?|espresso|kettles?|toasters?|blenders?", 'kitchen'),
 'bottle': L('Bottles', r"bottles?|jugs?", 'kitchen', pre=r"spray"), 'cans_jars': L('Cans and jars', r"jars?|canned|tin cans?|soda cans?|cans of", 'kitchen', post=r"paint"),
 'dishes': L('Dishes', r"plates?|bowls?|dishes|cups?|mugs?|saucers?|glassware|(?:wine|drinking|water|champagne|cocktail|shot) glass(?:es)?|silverware|cutlery|utensils", 'kitchen',
             pre=r"licen[cs]e|switch|light|outlet|cover|strike|wall|name|face|metal|steel|door|kick|base|mounting|lock|number|registration|vehicle|car|tectonic|writing|satellite|toilet|sink", post=r"holders?|-shaped|shaped|of (?:candy|fruit)", worn=False),
 'wine': L('Wine', r"wine", 'kitchen'), 'cooler': L('Cooler', r"coolers?", 'kitchen', pre=r"water"), 'dining_table': L('Dining table', r"dining tables?|conference tables?", 'kitchen', 'm'),
 'chair': L('Chair', r"chairs?|stools?", 'kitchen', 'm', pre=r"dental|massage|wheel|step"), 'trash_can': L('Trash can', r"trash cans?|trash bins?|wastebaskets?|garbage cans?|waste bins?|recycling bins?", 'kitchen'),
 # --- laundry and cleaning
 'washer': L('Washer and dryer', r"washers?|washing machines?|dryers?", 'laundry', 'm', pre=r"pressure|power|hand|hair|blow"), 'vacuum': L('Vacuum', r"vacuums?|vacuum cleaners?", 'laundry'),
 'mop': L('Mops, brooms, buckets', r"mops?|brooms?|buckets?|dustpans?", 'laundry'), 'cleaning': L('Cleaning supplies', r"cleaning supplies|spray bottles?|detergents?|cleaners?|bleach", 'laundry', pre=r"vacuum"),
 'laundry_basket': L('Baskets and hampers', r"baskets?|hampers?", 'laundry'), 'iron': L('Iron and steamer', r"ironing boards?|steamers?", 'laundry'),
 # --- closets
 'clothing': L('Clothes on hangers', r"hangers?|garments?|clothing|clothes|shirts?|jackets?|coats?|suits?|dress(?:es)?", 'closet', post=r"of arms|shirt|code", worn=True), 'shoes': L('Shoes', r"shoes?|boots?|sneakers?|slippers?|sandals?", 'closet', post=r"polish", worn=True),
 'luggage': L('Luggage', r"luggage|suitcases?|duffels?|duffel bags?|backpacks?|travel bags?|garment bags?|briefcases?|tote bags?|handbags?|purses?", 'closet', worn=True), 'hat': L('Hats', r"hats?|baseball caps?|helmets?", 'closet', worn=True),
 # --- gym
 'gym_machine': L('Gym machine', r"multi-gym|exercise (?:machine|equipment)s?|treadmills?|ellipticals?|stationary bikes?|weight machines?|home gym", 'gym', 'm'), 'weights': L('Weights', r"dumbbells?|weights|barbells?|kettlebells?", 'gym'),
 'yoga': L('Mats and balls', r"yoga mats?|exercise balls?|exercise mats?", 'gym'), 'bicycle': L('Bicycle', r"bicycles?|bikes?", 'gym', 'm', pre=r"stationary|exercise"), 'surfboard': L('Surfboards and paddleboards', r"surfboards?|paddleboards?|kayaks?", 'gym', 'm'),
 # --- mechanical
 'pipes': L('Pipes and valves', r"pipes?|piping|valves?|conduits?", 'mechanical', 'm'), 'tank': L('Tank', r"tanks?|water heaters?|boilers?|cylinders?", 'mechanical', 'm', pre=r"fish|toilet", post=r"tops?"),
 'pump': L('Pump and filter', r"pumps?|filters?|filtration", 'mechanical', 'm'), 'hvac': L('HVAC and ducts', r"hvac|ducts?|ductwork|air conditioners?|air handlers?|dehumidifiers?", 'mechanical', 'm'),
 'generator': L('Generator', r"generators?", 'mechanical', 'l'), 'electrical': L('Electrical panel', r"electrical panels?|breaker (?:box|panel)s?|junction box(?:es)?|fuse box(?:es)?|electrical (?:box|cabinet)(?:es|s)?", 'mechanical', 'm'),
 'tools': L('Tools', r"tools?|toolbox(?:es)?|drills?|wrench(?:es)?|hammers?|grinders?", 'mechanical'), 'ladder': L('Ladder', r"ladders?|stepladders?", 'mechanical', 'm'),
 'extinguisher': L('Fire extinguisher', r"extinguishers?", 'mechanical'), 'hose': L('Hose and cable', r"hoses?|cables?|cords?|wires?|spools?", 'mechanical'), 'workbench': L('Workbench', r"workbench(?:es)?", 'mechanical', 'm'),
 'shelving': L('Storage shelving', r"shelving|shelves|storage racks?|shelving units?", 'mechanical', 'm'), 'paint': L('Paint cans', r"paint cans?|cans of paint|paint buckets?|buckets of paint", 'mechanical'), 'fan': L('Fan', r"fans?", 'mechanical', post=r"of"),
 'locker': L('Lockers', r"lockers?", 'mechanical', 'm'), 'cart': L('Cart and dolly', r"carts?|doll(?:y|ies)|hand trucks?", 'mechanical', 'm', pre=r"golf"),
 # --- the ballroom: vehicles, plant, building stock
 'atv': L('ATV', r"atvs?|all-terrain vehicles?|polaris|kawasaki|utility vehicles?|utvs?", 'ballroom', 'l'), 'golf_cart': L('Golf cart', r"golf carts?", 'ballroom', 'l'),
 'truck': L('Truck', r"trucks?|pickups?|vans?|suvs?|cars?|sedans?|jeeps?|limousines?|vehicles?", 'ballroom', 'l', pre=r"hand|utility|all-terrain|construction|toy|model|golf|reinh", post=r"wash|hausen"), 'excavator': L('Excavator', r"excavators?|backhoes?", 'ballroom', 'l'),
 'loader': L('Loader and telehandler', r"loaders?|telehandlers?|skid steers?|forklifts?|caterpillar|bobcat", 'ballroom', 'l'), 'tractor': L('Tractor and mower', r"tractors?|mowers?", 'ballroom', 'l'),
 'trailer': L('Trailer', r"trailers?", 'ballroom', 'l'), 'boat': L('Boat', r"boats?|yachts?|watercraft|jet ?skis?|sailboats?|dingh(?:y|ies)|catamarans?", 'ballroom', 'l'),
 'helicopter': L('Helicopter', r"helicopters?", 'ballroom', 'l'), 'jet': L('Jet aircraft', r"jets?|airplanes?|aircraft|planes?|cockpits?", 'ballroom', 'l', pre=r"water|paper|model|toy", post=r"skis?|ski|black|engine icon"), 'motorcycle': L('Motorcycle', r"motorcycles?", 'ballroom', 'l'),
 'pallet': L('Pallets and lumber', r"pallets?|lumber|(?:sheets?|stacks?|piles?) of (?:plywood|drywall|wood|boards)", 'ballroom', 'l'), 'barrel': L('Barrels and drums', r"barrels?|drums?", 'ballroom', 'l', pre=r"brake|snare|bass"),
 'cinder': L('Cinder blocks and bags of cement', r"cinder blocks|concrete blocks|bricks|pavers|bags? of (?:cement|concrete|mortar)|cement bags?", 'ballroom', 'l', pre=r"made of|constructed of|constructed from|built of|painted|of white|white|of exposed|tiles or", post=r"walls?|construction|wall"),
 'container': L('Shipping container', r"shipping containers?|cargo containers?|storage containers?|crates?", 'ballroom', 'l'),
 'compactor': L('Compactor and dumpster', r"compactors?|dumpsters?", 'ballroom', 'l'), 'tarp': L('Tarps', r"tarps?|sheeting", 'ballroom'), 'fuel': L('Fuel and gas cans', r"gas cans?|fuel|diesel|propane", 'ballroom'),
 'umbrella': L('Patio umbrellas and loungers', r"umbrellas?|loungers?|patio furniture|deck chairs?", 'ballroom', 'l', worn=True), 'grill': L('Grill', r"grills?|barbecues?", 'ballroom', 'l'),
 # --- the unmundane
 'safe': L('Safe', r"safes?|vaults?", 'sinister', 'm'), 'dental_chair': L('Dental chair', r"dental|dentist", 'sinister', 'm'), 'medical': L('Medical and examination equipment', r"medical|oxygen|syringes?|stethoscopes?|laboratory|examination tables?", 'sinister', 'm'),
 'mask': L('Masks on the wall', r"masks?", 'sinister', pre=r"dust|gas|surgical|face|oxygen|diving|snorkel|ski", worn=True),
 'taxidermy': L('Taxidermy and animal skins', r"taxiderm\w*|(?:tiger|zebra|bear|lion|leopard|cow|animal)(?:-| )?(?:skin|hide|pelt)s?(?: rugs?)?|(?:tiger|zebra|bear|lion|leopard) rugs?|mounted (?:animal )?heads?|antlers?|stuffed (?:tiger|lion|bear|bird|animal head)s?", 'sinister', 'm'),
 'mannequin': L('Mannequin', r"mannequins?|dolls?", 'sinister', 'm'), 'chess': L('Chess set', r"chess\w*", 'sinister', 'm'), 'sculpture': L('Sculpture and busts', r"sculptures?|statues?|busts?|figurines?", 'sinister', 'm'),
 'painting': L('Paintings', r"paintings?|artworks?|murals?|framed art", 'sinister', 'm'), 'framed_photos': L('Framed photographs', r"framed photo\w*|framed pictures?|picture frames?|photo frames?", 'sinister'),
 'sundial': L('Sundial', r"sundials?", 'sinister', 'l'), 'temple': L('Temple and pavilion', r"temples?|pavilions?|gazebos?", 'sinister', 'l'), 'rifle': L('Rifle and targets', r"rifles?|guns?|firearms?|handguns?|pistols?|ammunition|holsters?", 'sinister', pre=r"nail|glue|staple|caulk|spray|heat|grease"),
 'binoculars': L('Binoculars and telescope', r"binoculars|telescopes?", 'sinister', worn=True), 'passport': L('Passports', r"passports?", 'sinister'),
 'cash': L('Cash and jewellery', r"cash|currency|banknotes?|dollar bills?|stacks? of (?:money|bills)|jewel(?:le)?ry|watch(?:es)?|necklaces?|bracelets?", 'sinister', post=r"register|exchange|conversions?|bands?", worn=True),
 'gong': L('Gong', r"gongs?", 'sinister', 'm'), 'cage': L('Cages and tanks for animals', r"cages?|aquariums?|terrariums?|kennels?", 'sinister', 'm', pre=r"rib|roll|protective|batting|light", post=r"-like|like|club"), 'school_desk': L('School desks', r"school desks?|classroom", 'sinister', 'm'),
 'stretcher': L('Ambulance and stretcher', r"ambulances?|stretchers?|gurneys?|wheelchairs?", 'sinister', 'l', post=r"symbol|ramp|accessible"), 'handcuffs': L('Restraints', r"handcuffs?|restraints?|shackles?", 'sinister'),
 'pool_table': L('Pool table and games', r"pool tables?|billiards?|foosball|arcade|pinball", 'sitting', 'm'), 'guitar': L('Guitar', r"guitars?", 'sitting', worn=True), 'toy': L('Toys', r"toys?|teddy bears?|plush", 'sinister'),
 'cigar': L('Cigars and ashtrays', r"cigars?|cigarettes?|ashtrays?", 'sitting', worn=True), 'flag': L('Flags', r"flags?", 'sitting'), 'sign': L('Signs', r"signs?|signage", 'mechanical', post=r"of (?:wear|rust|age|damage|use|aging|water|decay|neglect|disrepair|weathering|construction|life|recent)"),
}

def main(corpus, status_json):
    con = duckdb.connect(); con.execute("PRAGMA threads=2")
    rows = con.execute(f"select file_key, any_value(dataset), max_by(additional_notes, length(additional_notes)) from read_parquet('{corpus}/data/documents/*.parquet') where is_photo and length(additional_notes) > 40 and file_key not in (select file_key from read_parquet('{corpus}/data/documents/*.parquet') where additional_notes ilike '%safety filter%' or additional_notes like '[Processed by%') group by file_key").fetchall()
    # a photograph the describing models' content filters refused has no description: it is never counted for an object, fetched or linked
    refused = con.execute(f"select count(distinct file_key) from read_parquet('{corpus}/data/documents/*.parquet') where is_photo and (additional_notes ilike '%safety filter%' or additional_notes like '[Processed by%')").fetchone()[0]
    status = json.load(open(status_json))
    clear = {k for k, ds, n in rows if nobody(n)}
    out = {}
    for key, entry in LEXICON.items():
        label, zone, size = entry[0], entry[2], entry[3]
        every = [(k, ds, status.get(k)) for k, ds, n in rows if shows(entry, n)]; hits = [h for h in every if h[0] in clear and h[2] != 'flagged']      # nobody in it, and the image detectors agree
        ok = [k for k, ds, s in hits if s == 'pass']
        out[key] = {'label': label, 'zone': zone, 'size': size, 'photos': len(hits), 'shown': len(ok), 'files': [[k, ds] for k, ds, s in hits][:4000], 'refs': [[k, ds] for k, ds, s in hits if s == 'pass'][:400], 'peopled': len(every) - len(hits)}
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'manifest.json').write_text(json.dumps({'photographs': len(rows), 'unpeopled': len(clear), 'refused': refused, 'objects': out}))
    (ROOT / '_research').mkdir(exist_ok=True); (ROOT / '_research' / 'linkable.json').write_text(json.dumps(sorted(k for k in clear if status.get(k) == 'pass')))      # the only photographs an object may link to
    by = collections.defaultdict(list)
    for k, v in out.items(): by[v['zone']].append((v['photos'], v['shown'], k))
    for z, items in by.items(): print(z.upper(), ' '.join(f"{k}:{n}/{s}" for n, s, k in sorted(items, reverse=True)))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
