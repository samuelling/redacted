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
# key: (label, regex, zone, size)   size: s = pile, m = furniture, l = ballroom
L = lambda label, rx, zone, size='s': (label, re.compile(r"\b(" + rx + r")\b", re.I), zone, size)
LEXICON = {
 # --- offices and paper
 'desk': L('Desk', r"desks?", 'office', 'm'), 'office_chair': L('Office chair', r"office chairs?|desk chairs?|swivel chairs?|rolling chairs?", 'office', 'm'),
 'computer': L('Computer', r"computers?|imacs?|desktop pc|pc tower", 'office'), 'monitor': L('Monitor', r"monitors?|computer screens?", 'office'),
 'keyboard': L('Keyboard', r"keyboards?", 'office'), 'laptop': L('Laptop', r"laptops?|macbooks?", 'office'), 'printer': L('Printer', r"printers?|copiers?|fax machines?|scanners?", 'office', 'm'),
 'shredder': L('Paper shredder', r"shredders?", 'office'), 'telephone': L('Telephone', r"telephones?|landlines?|handsets?|desk phones?|multi-line phones?|phones?", 'office'),
 'filing': L('Filing cabinet', r"filing cabinets?|file cabinets?", 'office', 'm'), 'binder': L('Binder', r"binders?", 'office'), 'folder': L('Folder', r"folders?|manila", 'office'),
 'paper': L('Papers', r"papers?|documents?|notepads?|notebooks?|envelopes?", 'office'), 'banker_box': L('Cardboard box', r"cardboard box(?:es)?|banker'?s? box(?:es)?|storage box(?:es)?|boxes", 'office'),
 'whiteboard': L('Whiteboard', r"whiteboards?", 'office', 'm'), 'blackboard': L('Blackboard with equations', r"blackboards?|chalkboards?", 'office', 'm'),
 'books': L('Books', r"books?", 'library'), 'bookshelf': L('Bookshelf', r"bookshel(?:f|ves)|bookcases?", 'library', 'm'), 'globe': L('Globe', r"globes?", 'library'),
 'calculator': L('Calculator, stapler, pens', r"calculators?|staplers?|pens|pencils|scissors", 'office'),
 # --- media and surveillance
 'cd_dvd': L('CDs and DVDs', r"cds?|dvds?|discs?|compact discs?", 'media'), 'hard_drive': L('Hard drive', r"hard drives?|external drives?|usb drives?|thumb drives?", 'media'),
 'server': L('Server rack', r"servers?|server racks?|network racks?|routers?|switches|patch panels?", 'media', 'm'), 'camera': L('Camera', r"cameras?|camcorders?|tripods?|lens(?:es)?", 'media'),
 'security_cam': L('Security camera', r"security cameras?|surveillance cameras?|cctv|dome cameras?", 'media'), 'tv': L('Television', r"televisions?|tvs?|flat-screens?", 'media', 'm'),
 'projector': L('Projector', r"projectors?", 'media'), 'speaker': L('Speaker', r"speakers?|subwoofers?|soundbars?|stereos?", 'media'), 'vhs': L('Video tapes', r"vhs|video ?tapes?|cassettes?|tapes", 'media'),
 'intercom': L('Intercom and keypad', r"intercoms?|keypads?|alarm panels?", 'media'),
 # --- sitting rooms
 'sofa': L('Sofa', r"sofas?|couch(?:es)?|sectionals?|loveseats?", 'sitting', 'm'), 'armchair': L('Armchair', r"armchairs?|lounge chairs?|chaise", 'sitting', 'm'),
 'ottoman': L('Ottoman', r"ottomans?|footstools?", 'sitting', 'm'), 'coffee_table': L('Coffee table', r"coffee tables?|side tables?|end tables?", 'sitting', 'm'),
 'rug': L('Rug', r"rugs?", 'sitting', 'm'), 'lamp': L('Lamp', r"lamps?|lampshades?", 'sitting'), 'chandelier': L('Chandelier', r"chandeliers?", 'sitting', 'm'),
 'piano': L('Piano', r"pianos?", 'sitting', 'm'), 'fireplace': L('Fireplace', r"fireplaces?|mantel(?:piece)?s?", 'sitting', 'm'), 'vase': L('Vase', r"vases?|urns?", 'sitting'),
 'candle': L('Candles', r"candles?|candelabras?", 'sitting'), 'clock': L('Clock', r"clocks?", 'sitting'), 'mirror': L('Mirror', r"mirrors?", 'sitting', 'm'),
 'pillow': L('Pillows and cushions', r"pillows?|cushions?", 'sitting'), 'curtain': L('Curtains', r"curtains?|drapes?", 'sitting', 'm'),
 # --- bedrooms
 'bed': L('Bed', r"beds?|four-poster|mattress(?:es)?|headboards?", 'bedroom', 'm'), 'nightstand': L('Nightstand', r"nightstands?|bedside tables?", 'bedroom', 'm'),
 'dresser': L('Dresser', r"dressers?|chests? of drawers|wardrobes?|armoires?", 'bedroom', 'm'), 'bedding': L('Bedding', r"bedding|blankets?|duvets?|comforters?|sheets|linens", 'bedroom'),
 # --- massage rooms
 'massage_table': L('Massage table', r"massage tables?|massage beds?|massage", 'massage', 'm'), 'towel': L('Towels', r"towels?", 'massage'),
 'lotion': L('Lotions and oils', r"lotions?|oils?|massage oils?", 'massage'), 'robe': L('Robes', r"robes?|bathrobes?", 'massage'),
 # --- bathrooms
 'sink': L('Sink and vanity', r"sinks?|vanit(?:y|ies)|faucets?", 'bath', 'm'), 'toilet': L('Toilet', r"toilets?|bidets?", 'bath', 'm'), 'bathtub': L('Bathtub', r"bathtubs?|tubs?", 'bath', 'm'),
 'shower': L('Shower', r"showers?", 'bath', 'm'), 'toiletries': L('Toiletries', r"toiletries|toothbrush(?:es)?|toothpaste|shampoo|soap|mouthwash|hairbrush|cosmetics?|makeup", 'bath'),
 'tissue': L('Tissues and toilet paper', r"tissues?|toilet paper|paper towels?", 'bath'), 'hairdryer': L('Hair dryer', r"hair ?dryers?", 'bath'),
 # --- kitchens
 'refrigerator': L('Refrigerator', r"refrigerators?|fridges?|freezers?", 'kitchen', 'm'), 'oven': L('Oven and range', r"ovens?|stoves?|ranges?|stovetops?|cooktops?", 'kitchen', 'm'),
 'microwave': L('Microwave', r"microwaves?", 'kitchen'), 'dishwasher': L('Dishwasher', r"dishwashers?", 'kitchen', 'm'), 'coffee_maker': L('Coffee maker', r"coffee makers?|espresso|kettles?|toasters?|blenders?|mixers?", 'kitchen'),
 'bottle': L('Bottles', r"bottles?|jugs?", 'kitchen'), 'cans_jars': L('Cans and jars', r"cans|jars?|canned", 'kitchen'), 'dishes': L('Dishes', r"plates?|bowls?|dishes|cups?|mugs?|glasses|silverware|utensils", 'kitchen'),
 'wine': L('Wine', r"wine", 'kitchen'), 'cooler': L('Cooler', r"coolers?", 'kitchen'), 'dining_table': L('Dining table', r"dining tables?|conference tables?", 'kitchen', 'm'),
 'chair': L('Chair', r"chairs?|stools?", 'kitchen', 'm'), 'trash_can': L('Trash can', r"trash cans?|trash bins?|wastebaskets?|garbage cans?|bins?", 'kitchen'),
 # --- laundry and cleaning
 'washer': L('Washer and dryer', r"washers?|washing machines?|dryers?", 'laundry', 'm'), 'vacuum': L('Vacuum', r"vacuums?|vacuum cleaners?", 'laundry'),
 'mop': L('Mops, brooms, buckets', r"mops?|brooms?|buckets?|dustpans?", 'laundry'), 'cleaning': L('Cleaning supplies', r"cleaning supplies|spray bottles?|detergents?|cleaners?|bleach", 'laundry'),
 'laundry_basket': L('Baskets and hampers', r"baskets?|hampers?", 'laundry'), 'iron': L('Iron and steamer', r"ironing boards?|steamers?", 'laundry'),
 # --- closets
 'clothing': L('Clothes on hangers', r"hangers?|garments?|clothing|clothes|shirts?|jackets?|coats?|suits?|dress(?:es)?", 'closet'), 'shoes': L('Shoes', r"shoes?|boots?|sneakers?|slippers?|sandals?|heels", 'closet'),
 'luggage': L('Luggage', r"luggage|suitcases?|duffels?|backpacks?|bags?", 'closet'), 'hat': L('Hats', r"hats?|caps?|helmets?", 'closet'),
 # --- gym
 'gym_machine': L('Gym machine', r"multi-gym|exercise (?:machine|equipment)|treadmills?|ellipticals?|stationary bikes?|weight machines?|gym", 'gym', 'm'), 'weights': L('Weights', r"dumbbells?|weights|barbells?|kettlebells?", 'gym'),
 'yoga': L('Mats and balls', r"yoga mats?|exercise balls?|mats", 'gym'), 'bicycle': L('Bicycle', r"bicycles?|bikes?", 'gym', 'm'), 'surfboard': L('Surfboards and paddleboards', r"surfboards?|paddleboards?|sup|kayaks?", 'gym', 'm'),
 # --- mechanical
 'pipes': L('Pipes and valves', r"pipes?|piping|valves?|conduits?", 'mechanical', 'm'), 'tank': L('Tank', r"tanks?|water heaters?|boilers?|cylinders?", 'mechanical', 'm'),
 'pump': L('Pump and filter', r"pumps?|filters?|filtration", 'mechanical', 'm'), 'hvac': L('HVAC and ducts', r"hvac|ducts?|ductwork|air conditioners?|air handlers?|dehumidifiers?", 'mechanical', 'm'),
 'generator': L('Generator', r"generators?", 'mechanical', 'l'), 'electrical': L('Electrical panel', r"electrical panels?|breaker (?:box|panel)s?|junction box(?:es)?|electrical", 'mechanical', 'm'),
 'tools': L('Tools', r"tools?|toolbox(?:es)?|drills?|saws?|wrench(?:es)?|hammers?|grinders?", 'mechanical'), 'ladder': L('Ladder', r"ladders?|stepladders?", 'mechanical', 'm'),
 'extinguisher': L('Fire extinguisher', r"extinguishers?", 'mechanical'), 'hose': L('Hose and cable', r"hoses?|cables?|cords?|wires?|spools?", 'mechanical'), 'workbench': L('Workbench', r"workbench(?:es)?", 'mechanical', 'm'),
 'shelving': L('Storage shelving', r"shelving|shelves|racks?", 'mechanical', 'm'), 'paint': L('Paint cans', r"paint cans?|paint|buckets of", 'mechanical'), 'fan': L('Fan', r"fans?", 'mechanical'),
 'locker': L('Lockers', r"lockers?", 'mechanical', 'm'), 'cart': L('Cart and dolly', r"carts?|doll(?:y|ies)|hand trucks?", 'mechanical', 'm'),
 # --- the ballroom: vehicles, plant, building stock
 'atv': L('ATV', r"atvs?|all-terrain|polaris|ranger|kawasaki|utility vehicles?|utvs?", 'ballroom', 'l'), 'golf_cart': L('Golf cart', r"golf carts?", 'ballroom', 'l'),
 'truck': L('Truck', r"trucks?|pickups?|vans?|suvs?|cars?|sedans?|jeeps?|vehicles?", 'ballroom', 'l'), 'excavator': L('Excavator', r"excavators?|backhoes?", 'ballroom', 'l'),
 'loader': L('Loader and telehandler', r"loaders?|telehandlers?|skid steers?|forklifts?|caterpillar|bobcat", 'ballroom', 'l'), 'tractor': L('Tractor and mower', r"tractors?|mowers?|john deere", 'ballroom', 'l'),
 'trailer': L('Trailer', r"trailers?", 'ballroom', 'l'), 'boat': L('Boat', r"boats?|yachts?|watercraft|jet ?skis?|sailboats?|vessels?|dinghy", 'ballroom', 'l'),
 'helicopter': L('Helicopter', r"helicopters?", 'ballroom', 'l'), 'jet': L('Jet aircraft', r"jets?|airplanes?|aircraft|planes?|cockpits?", 'ballroom', 'l'), 'motorcycle': L('Motorcycle', r"motorcycles?", 'ballroom', 'l'),
 'pallet': L('Pallets and lumber', r"pallets?|lumber|plywood|planks?|drywall", 'ballroom', 'l'), 'barrel': L('Barrels and drums', r"barrels?|drums?", 'ballroom', 'l'),
 'cinder': L('Cinder blocks and bags of cement', r"cinder blocks?|bricks?|cement|concrete blocks?", 'ballroom', 'l'), 'container': L('Shipping container', r"shipping containers?|containers?|crates?", 'ballroom', 'l'),
 'compactor': L('Compactor and dumpster', r"compactors?|dumpsters?", 'ballroom', 'l'), 'tarp': L('Tarps', r"tarps?|sheeting", 'ballroom'), 'fuel': L('Fuel and gas cans', r"gas cans?|fuel|diesel|propane", 'ballroom'),
 'umbrella': L('Patio umbrellas and loungers', r"umbrellas?|loungers?|patio furniture|deck chairs?", 'ballroom', 'l'), 'grill': L('Grill', r"grills?|barbecues?", 'ballroom', 'l'),
 # --- the unmundane
 'safe': L('Safe', r"safes?|vaults?", 'sinister', 'm'), 'dental_chair': L('Dental chair', r"dental|dentist", 'sinister', 'm'), 'medical': L('Medical and examination equipment', r"medical|examination|oxygen|syringes?|stethoscopes?|laboratory|lab", 'sinister', 'm'),
 'mask': L('Masks on the wall', r"masks?", 'sinister'), 'taxidermy': L('Taxidermy and animal skins', r"taxiderm\w*|tiger|leopard|zebra|lion|bear|stuffed animals?|animal skins?|fur", 'sinister', 'm'),
 'mannequin': L('Mannequin', r"mannequins?|dolls?", 'sinister', 'm'), 'chess': L('Chess set', r"chess\w*", 'sinister', 'm'), 'sculpture': L('Sculpture and busts', r"sculptures?|statues?|busts?|figurines?", 'sinister', 'm'),
 'painting': L('Paintings', r"paintings?|artworks?|murals?|portraits?", 'sinister', 'm'), 'framed_photos': L('Framed photographs', r"framed photo\w*|photographs", 'sinister'),
 'sundial': L('Sundial', r"sundials?", 'sinister', 'l'), 'temple': L('Temple and pavilion', r"temples?|pavilions?|gazebos?|domes?", 'sinister', 'l'), 'rifle': L('Rifle and targets', r"rifles?|guns?|firearms?|targets|ammunition|holsters?", 'sinister'),
 'binoculars': L('Binoculars and telescope', r"binoculars|telescopes?", 'sinister'), 'passport': L('Passports', r"passports?", 'sinister'), 'cash': L('Cash and jewellery', r"cash|currency|jewel\w*|diamonds?|watch(?:es)?", 'sinister'),
 'gong': L('Gong', r"gongs?", 'sinister', 'm'), 'cage': L('Cages and tanks for animals', r"cages?|aquariums?|terrariums?|snakes?|turtles?", 'sinister', 'm'), 'school_desk': L('School desks', r"school desks?|classroom", 'sinister', 'm'),
 'stretcher': L('Ambulance and stretcher', r"ambulances?|stretchers?|gurneys?|wheelchairs?", 'sinister', 'l'), 'handcuffs': L('Restraints', r"handcuffs?|restraints?|shackles?", 'sinister'),
 'pool_table': L('Pool table and games', r"pool tables?|billiards?|foosball|arcade|pinball", 'sitting', 'm'), 'guitar': L('Guitar', r"guitars?", 'sitting'), 'toy': L('Toys', r"toys?|teddy bears?|plush", 'sinister'),
 'cigar': L('Cigars and ashtrays', r"cigars?|cigarettes?|ashtrays?", 'sitting'), 'flag': L('Flags', r"flags?", 'sitting'), 'sign': L('Signs', r"signs?|signage", 'mechanical'),
}

def main(corpus, status_json):
    con = duckdb.connect(); con.execute("PRAGMA threads=2")
    rows = con.execute(f"select file_key, any_value(dataset), max_by(additional_notes, length(additional_notes)) from read_parquet('{corpus}/data/documents/*.parquet') where is_photo and length(additional_notes) > 40 group by file_key").fetchall()
    status = json.load(open(status_json))
    out = {}
    for key, (label, rx, zone, size) in LEXICON.items():
        hits = [(k, ds, status.get(k)) for k, ds, n in rows if rx.search(n)]
        ok = [k for k, ds, s in hits if s == 'pass']
        out[key] = {'label': label, 'zone': zone, 'size': size, 'photos': len(hits), 'shown': len(ok), 'files': [[k, ds] for k, ds, s in hits][:4000], 'refs': [[k, ds] for k, ds, s in hits if s == 'pass'][:400]}
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'manifest.json').write_text(json.dumps({'photographs': len(rows), 'objects': out}))
    by = collections.defaultdict(list)
    for k, v in out.items(): by[v['zone']].append((v['photos'], v['shown'], k))
    for z, items in by.items(): print(z.upper(), ' '.join(f"{k}:{n}/{s}" for n, s, k in sorted(items, reverse=True)))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
