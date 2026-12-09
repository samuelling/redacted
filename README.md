# REDACTED

A figure-ground piece built from the DOJ Epstein files. The release is so heavily
redacted that mostly ground is left: rooms, objects, paperwork. This gallery is a
comprehensive collection of that ground, arranged in a gilded, enlarged White
House. The people appear only as matte black figures that take no light.

Open `site/index.html` through any static server (or GitHub Pages pointed at
`site/`). Visitors confirm they are 18 or over, start on the North Lawn, and walk
in through the North Portico. WASD and mouse on desktop, twin thumbs on a phone,
and a guided tour.

## How the gallery is arranged

Everything is placed by what it is, not by shooting order. Each object still
carries its photograph's EFTA number, the word that matched, and its position in
the FBI's shooting order (click it).

| Room | Holds |
| --- | --- |
| East Wing Ballroom (a Hall of Mirrors where the East Wing stood) | Storage shelving with the banker's and shipping boxes, fuel drums on pallets, the utility vehicles in rows, garden supplies |
| Oval Office | Offices: desks with the computers, phones and papers, printers, Keep Calm posters, the evidence tables |
| Situation Room | Network racks and a wall of monitors |
| East Room | Sitting rooms: sofas, televisions, DVDs, projectors, the pianos |
| Green Room | Kitchens and pantries |
| Blue Room | The gym |
| Red Room | Bedrooms |
| State Dining Room | Mechanical rooms: the pipe manifold, workbenches and power tools, ladders |
| Library, Vermeil, China, Diplomatic Reception and Map Rooms, the Vault | Library, bathrooms, laundry and linens, closets, massage rooms, safes |

Photographs hang in the room their scene description matches. Halls and stairs
take the corridor photographs.

## What is shown and what is withheld

- **Objects** come from OCR text matched against a lexicon of everyday things
  (`scripts/build_inventory.py`).
- **Photographs**: each wordless photograph is classified from the dataset's scene
  description. Any that describe a person hang as black frames tagged *Withheld:
  shows a person* (the description is shown on click unless it mentions youth,
  undress or beds). Any that describe nudity hang black, tagged *Withheld:
  nudity*, and are never described. Only screened photographs are ever fetched,
  and `scripts/build_photos.py` runs NudeNet and OpenCV's people detector over
  them before use; anything flagged stays black.
- **The grounds**: the North Lawn is laid out from the HABS site and landscape plans
  (sheets 2 and 3): the drive, the fountain, the fence and gates, and every major tree
  in its surveyed place and spread, grown in code by species habit (`site/grounds.js`) as
  they stand in November. Lafayette Square, the Treasury and the Eisenhower Executive
  Office Building stand round it as lit masses under a real night sky (Poly Haven,
  Kloppenheim 07, CC0).
- **Black figures**: one per 1,000 redaction fragments in the release (191). They walk
  slowly about their rooms, stop and stand, or sit at the desks. Each is a woman, a man or,
  where the files do not say, a body halfway between the two, in proportion to what the
  readable text gives (`scripts/build_figures.py`): an honorific left standing beside a
  blacked-out name, a stand-in name ("Jane Doe", "Minor Victim"), or a victim statement
  (the victims in this case were women and girls). That comes to 6 women, no men and 185
  unknown: the release almost never says. Nothing beneath a redaction is read; the
  redactions table's recovered-text and names columns are never opened.
- **Evidence**: the 112 items in the FBI evidence-recovery log appear as sealed,
  tagged bags in the room where they were found. Item types only; adult items,
  photographs and personal papers are sealed in black bags and not described.
- **Computers**: every desktop computer opens a browser history of all 26,318 web
  addresses in the 689,073 emails of the release (`scripts/build_urls.py`). Query
  strings are cut, addresses are text and never links, and 1,458 addresses whose
  words could refer to minors are withheld and labelled as such.
- **Figure Mode** drops the ground: only the redacted people and the seized
  evidence remain.

## Pipeline

```
pip install duckdb pymupdf nudenet opencv-python-headless
npm i -g @gltf-transform/cli
python scripts/build_rooms.py documents-00000.parquet
python scripts/build_inventory.py recovered_redactions-00000.parquet documents-00000.parquet
python scripts/build_gallery.py documents-00000.parquet     # -> site/gallery.json
python scripts/build_urls.py                                 # -> site/computers/urls.json
python scripts/fetch_models.py /tmp/polyhaven && python scripts/glb_to_json.py
python scripts/fetch_surfaces.py
python scripts/build_photos.py PDF_DIR                       # screened photographs only
```

## Credits

Data: [kabasshouse/epstein-data](https://huggingface.co/datasets/kabasshouse/epstein-data)
(CC-BY-4.0), OCR and scene descriptions of the DOJ's Epstein Files Transparency Act release.

Architecture: built in code (`site/arch.js`) to the Historic American Buildings Survey
measured drawings of the White House, [HABS DC-37](https://www.loc.gov/item/dc0402/)
(Library of Congress, public domain): the first-floor plan, the north elevations, the North
Portico column and entablature (sheet 76), the typical first-floor windows (sheet 82) and the
north entrance (sheet 79). Every surveyed dimension is kept and scaled by the same factor as
the enlarged rooms.

Motion capture: [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) (free for
research and commercial use), BVH conversion by Bruce Hahne via
[meshula/cmu-mocap](https://github.com/meshula/cmu-mocap). Bodies: the Blender Studio Human Base
Meshes bundle (CC0).

Models, surfaces and the ballroom HDRI: [Poly Haven](https://polyhaven.com) (CC0),
resized and recompressed; the model list is in `scripts/fetch_models.py`. Everything
else is built in code. three.js 0.160 from jsDelivr.

## Photographs and figures (added)

- `scripts/build_photos.py` + `scripts/build_photo_sheets.py`: the 1,731 photographs
  whose descriptions passed the text screen were fetched from justice.gov after the
  site's age check, run through NudeNet and OpenCV's people detector (315 flagged and
  withheld), and the remaining 1,416 packed into thumbnail and enlargement sheets in
  `site/photos/`. No one viewed them during processing.
- `scripts/rig_figures.py` (run with Blender's Python): the redacted figures are the
  Blender Studio Human Base Meshes (CC0, realistic male and female, plus their average),
  rigged with the motion-capture skeleton and driven by the CMU Graphics Lab Motion
  Capture Database (Bruce Hahne's BVH conversion): 07_04 slow walk, 77_02 standing and
  114_05 sitting in a chair. One stride is cut from the walk and run in place, and the
  page moves each figure at the stride's own speed so the feet do not slide.
  (`scripts/pose_figures.py`, the earlier static poses, is no longer used.)

## The architecture kit (`site/arch.js`)

Classical mouldings are drawn as profiles (fillets, ovolos, cavettos, cymas, tori, scotias)
and swept along the walls, so cornices, bases, chair rails, architraves and pediments are
curved, with crisp corners. Columns are turned with entasis, with Attic bases and Doric,
Ionic (four angled volutes and festoons, as at the North Portico) or Corinthian capitals.
Pilasters are fluted, ceilings are coffered or panelled, and windows have deep reveals with
panelled linings, glazing bars, curtains and swagged pelmets.

The Entrance Hall's diagonal checkerboard floor, the veined marble of the halls and the
boiserie and chimneypieces of the state rooms follow 3D Warehouse models of those rooms,
used for reference only. None of their geometry is published here.

## The rebuild (`v2/`)

A second version is being built at `/v2/` and will replace the first when it is complete. It treats the house as a
gallery at night and the files as the collection: each work is either a **census** (one object for every photograph in
the release that shows one), a **tableau** (a photographed room rebuilt piece by piece from the written descriptions of
the search photographs), or a **planting** (the island's nursery invoice set out line by line).

| Where | Work | What |
|---|---|---|
| Entrance Hall | The Release | cardboard boxes in columns to the ceiling: brown cartons, a few white file boxes |
| Cross Hall | Hold, Please | telephones off the hook |
| East Room | Sitting Room, Interrupted | sitting-room furniture hung round one bulb |
| Red Room | Operatory | the dental chair and the masks |
| Green Room | The Octagon | the stone room, trunk table, horn chairs, the frame found covered |
| Blue Room | Hours | twelve stacks of folded towels round the sundial, one for each hour; massage tables at the quarters |
| State Dining Room | Guest Rooms | white four-poster beds, wall to wall |
| Family Dining Room | The Library | shelves, white sofa, the tiger |
| Butler's Pantry | Service | plates and bowls on the pantry shelves; the way into the Family Dining Room |
| Grand Staircase | Departures | suitcases, backpacks and duffels going down the stair a tread at a time; garment bags folded at its head |
| Ground Floor Corridor | Egress | EXIT signs, the only light; fire extinguishers; the black signs that name a floor, each saying what its photograph says |
| Ground Floor Corridor | Likenesses | framed pictures and photographs along both walls, every picture blacked out |
| Map Room | Watching | television sets tuned to nothing, servers, dome cameras, one chair |
| Diplomatic Reception Room | Exhibits | passports, hard drives, discs, small cameras, binders, shredders, safes |
| China Room | Spines In | books shelved with their spines to the wall |
| Vermeil Room | Wardrobe | garments on hangers, on rails; nobody is in them |
| Doctor's Office | Appointment, Closet | the massage room and the closet of treatment machines, as photographed |
| Family Theater | In Camera | projectors; four throw photographs from the release on the walls |
| Press Briefing Room | Index | sheets of office paper, each with a letter, taped round the walls: the label each room was given when it was searched, one for every photograph of one, saying what its photograph says |
| Roosevelt Room | Verso | paintings, every one turned to the wall |
| Cabinet Room | Quorum | chairs: twenty white ones at the table, stools by the door, upholstered and wicker chairs stacked in threes along the walls |
| Oval Office | Released | the written record: one page for every 1,000 text files, struck out, edge to edge over the floor; the black pages are the files with sexual language, in proportion |
| East Wing | Ballroom | a building site open to the sky: pallets, spill pallets and lumber, concrete blocks, tarps and plastic sheeting, ladders and stepladders, the yellow generator |
| West Wing corridor | Headroom | chandeliers hung at head height the length of the corridor; they swing aside |
| Kitchen | Cold Storage | refrigerators in ranks, doors shut |
| Housekeeping | Facilities, Cycle | toilets in ranks facing the door; washers and dryers stacked round the walls |
| Second Floor hall | Emptied | waste bins, each with its liner, along both walls |
| Yellow Oval Room | Recital | black grand pianos in a ring, lids down, keyboards to the wall |
| Treaty Room | Spheres of Influence | small globes on their stands, each on a plinth |
| Lincoln Bedroom | Kept | two round wooden birdcages, one resting on the other, as one photograph shows them |
| Dressing Room | Fitting, Sizes | pairs of shoes in rows; two white torso forms on a shelf |
| Queens' Bedroom | Drawn | empty clawfoot bathtubs |
| Workout Room | Reps | white multi-gyms, black exercise bikes, weight machines, all facing the wall |
| West Sitting Hall | Privacy | curtains hung in rows the depth of the room; the way through is through them |
| Master Bedroom | Soft Furnishings | pillows over the whole floor |
| Library | Under Wraps | sculpture and busts: those a description gives a form are modelled, faceless where they are figures; the rest stay under dust sheets |
| Curator's Office | Consideration | a bedside table, its drawer open on several wristwatches |
| Third Floor hall | Underfoot | rugs in twelve piles, as a dealer stacks them |
| Solarium | Left On | every lamp in the photographs, all of them on |
| East Bedroom | No One | mirrors frame to frame on four walls; the room is in them and nobody is |
| Storeroom | In Storage | armchairs stacked in threes, the middle one upside down |
| Music Room | Circulation | black pedestal fans in ranks, turning their heads; ceiling fans over them |
| Game Room | No Time | clocks round the walls, their hands taken off |
| Office | Night Desk | a wall of black screens over a white desk; black mesh chairs facing them |
| Linen Room | Sundries | bottles, jars, tubes, boxes of tissues and rolls of paper towel on wire shelves |
| Basement corridor | Services, Slack | lengths of pipe under the ceiling wall to wall; hoses and cords coiled on hooks |
| Lift Lobby | Housekeeping | white plastic buckets in rows; mops and brooms leaning on the wall |
| Plant Room | Duty, Standby; Conditioned | pumps on plinths and blue filter housings; air-conditioner heads round the walls, duct under the ceiling, dehumidifiers on the floor |
| Switch Room | Load | grey electrical panels and junction boxes on the walls, two sections of switchgear |
| Tank Room | Reserve | storage tanks, pressure vessels, a few water heaters and gas cylinders, in rings |
| Stores | Stock, Kit, Solvents, Touch-up, Drums | racking, one shelf a photograph, and what is on it; drums by the door |
| Workshop | Bench | yellow workbenches, nothing on them |
| North Lawn | Plants Available for Shipment | the nursery invoice (EFTA01734105), planted |
| North Lawn | Motor Pool, Standing By, Visitors, Dry Dock, Wake, Plant, Rolled Flat, Grounds Crew, Groundbreaking, Hitch, Off Road | work trucks, an ambulance, cars, boats, jet skis, loaders and telehandlers, road rollers, tractors, excavators, trailers, quad bikes and utility vehicles, in the numbers the photographs give |

How it is made:

- `v2/blender/kit.py` is the architecture kit (profiles, sweeps, orders); `house.py` builds the State Floor and the Ground Floor;
  `objects.py` and `found.py` model the things; `install.py` places the works; `grounds.py` builds the north front and the lawn.
- `export.py` bakes the light in Cycles (lightmaps for walls, floors and ceilings; vertex light for mouldings and
  one-off pieces) and writes GLB and JSON to `v2/data/`. `v2/index.html` is the runtime.
- Every placed object carries the DOJ file number of a photograph or document it stands for; clicking it opens that
  file at justice.gov, which asks the visitor's age itself.
- Masks, hangings and frames that depict people are generic or shown covered. No likeness of anyone is modelled.
- The Family Theater is the one place photographs from the release are shown. The projectors are off until the visitor
  turns them on. Every photograph in `v2/data/photos/` was looked at before it was put there and shows no one; the
  black slides are photographs whose descriptions mention a person, and carry only a file number (`photos.json`).
- `v2/scripts/pack.sh` packs an exported GLB for the web: textures to WebP at 1024 px (512 for the works and the lawn's models), geometry meshopt-compressed. The page keeps one copy of the textures its three files of rooms share, and draws a room's walls and works only when the visitor is in it or next door.
- M, or the Plan button, lays a plan of the floor the visitor is on over the view: rooms, works, the lift, and where they stand.
- `window.__doors()` in the page's console walks every doorway both ways and lists any that do not let through.
- The works give way: hung pieces swing on their wires, clothes sway, telephones and pages slide when walked into, and the office chairs roll.
- Walking is the system from Frisky and Ashland: W A S D with Shift to hurry, arrows to turn and look, C to crouch, the wheel to zoom; a click on an empty part of the room takes the mouse (Esc frees it) and a click then acts on what the centre dot is on; without the mouse held, dragging looks. On a phone a thumbstick lands under the left thumb (past its rim hurries) and a drag anywhere else looks. Walking, turning and looking ease in and out.
- Lamps are pooled. The house has about 175 lamps and a pixel pays for each one that is lit, so a fixed pool of 14 spots and 6 points (10 and 6 on a phone) takes the places of the lamps nearest the visitor and fades as it moves. The light count never changes, so shaders are not rebuilt between rooms. `?lamps=N` sets the number of spots.
- `v2/sound.js` gives every room one of six tones: a cello drone, a music box playing traditional nursery tunes in the harmonic minor as its spring runs down, synthesizer pads over a pulse, steel pan heard from the next room, a playground, and chords played on one sung note in reverb and delay. All of it is synthesised in the browser except three CC0 recordings in `v2/data/audio/`: cello section sustains from VSCO 2 Community Edition, "Children in Playground" by acollier123 (Freesound 242920), and "Overtone singing, G" (BigSoundBank 3037). `ROOM_CUE` maps rooms to tones; `?cue=name` forces one and `?mute` starts silent. The cues also run in an OfflineAudioContext (`Sound.preview`), which is how they are checked.
- `v2/blender/sculpt.py` holds the Library's sculpture, out of Blender metaballs turned to mesh, a line per file in `CATALOGUE`. Most pieces are modelled from what the photograph's written description says they are. Where a photograph passed both screens (a description with no person, undress or picture of a person in it; image detectors that find no face, body or figure) it was looked at and the piece modelled from it. Animals and objects are modelled as they are; figures have no faces; grey clay means no material is named. A file with no line stays under a sheet: its description gives no form, or it is a child, a nude or a torso, or it is someone else's design (an award statuette, a named sculptor's work). The figure in white that hangs by a rope is hung in the aisles and gives way.
- The census is `v2/scripts/build_manifest.py`. It reads the written description of every photograph sentence by sentence and counts a photograph for a kind of object only when a sentence says the object is there. A word used as something else does not count: a "box" that is a lock box, a "camera" that took the picture, a "plate" on a door, clothing in a sentence about someone wearing it. Each kind's rule lists the words before and after that rule it out. Every work is laid out from these counts, so a door handle is never shown as a dish.
- A photograph counts for an object only if nobody is in it. The release also holds personal snapshots with the DOJ's black boxes over the people in them, and the first counts took them in: a cash bundle stood for, and linked to, a snapshot of someone wearing a necklace. Now a description must put no real person in the picture and mention no redaction (`nobody()` in `build_manifest.py`; a person in a painting, a framed photograph or a statue is a thing in the room and does not count as someone). The description must also describe the scene: for the personal snapshots in the later data sets the corpus only transcribes the words visible in the picture, which says nothing of who is in it, and nine such photographs of people passed every screen. That leaves 2,969 photographs, nearly all of them the search photographs of the properties in Data Set 1 (the later sets' second copies of those were being counted twice). The people in the photographs are the black figures, not the objects.
- The audit. On 8 December a second reader, given only the sentences each photograph had been counted on and the list of what was in each room, checked every kind of object two ways: is the word the thing, and is the thing rendered the thing photographed. Several works were false. No photograph shows an animal cage (the "cages" were the wire guards of fans and lamps), a stretcher under a sheet, a banknote, a pickup, a jet seen anywhere but in a collage, or a helicopter; "home gym" named a room, not a treadmill; a "plush" armchair counted as a toy; twenty of twenty-five "mops" were buckets. Those works are withdrawn or remade from what the photographs name. The census now counts only the search photographs (Data Sets 1 to 8; the later sets are mail and attachments, and the House Oversight production is not the Department's release), and four rules apply to every kind: a hedged sighting ("possibly a generator", "a cabinet or safe") does not count; a thing inside a picture does not count; a room's name ("server room") or a resemblance ("fan-like") does not count; and a kind may name words that mean another sense anywhere in the sentence. Words read off a label do not count either. `build_manifest.py CORPUS STATUS 25` writes the sentences 25 counted photographs of each kind were counted on, so the check can be run again. `v2/blender/vehicles.py` holds the lawn's trucks, cars and plant, built as plain forms from the descriptions.
- The count on a label is checked against what was built. `python3 v2/scripts/check_placed.py v2/data/manifest.json v2/data/floor.json …` lists, for every work on every exported floor, how many objects were placed against how many photographs the census has, and fails on a work with nothing in it. It was written after the Game Room came out of a bake with a label for 37 clocks and bare walls.
- The gallery. An object shows, and links to, only a photograph that has been looked at by eye and shows nobody: the automated screens are not enough (of 157 photographs of signs that passed all four, nine showed people). `v2/data/gallery.json` (made by `v2/scripts/build_gallery.py` from the lists in `v2/data/looked/`) lists those photographs by kind of object and `v2/data/photos/` holds them at 1280 pixels, as the Department of Justice published them. Clicking an object opens its photograph in the page with arrows through the others of its kind and the link to the file at justice.gov. `scripts/gallery.py` deals the gallery's photographs out to the placed objects; it is run by `publish.sh` and again whenever the gallery grows, with nothing to re-bake. An object whose kind has no gallery yet has no link.
- The written record is counted the same way without being read. `documents` in the manifest holds the number of text files and pages in the release, by kind, and the number whose text contains sexual language, found by keyword. Nothing in those files was read or is quoted. In the Oval Office the black pages stand for them and link to them at justice.gov, each saying in its label whether the file's words concern minors or abuse.
- The redacted are in the rooms. Where the files black out a person the house has a figure: a rigged body, man or woman, drawn in flat black that takes no light, so only the outline shows. There are 191, spread through the rooms by floor area. They have no faces and stand for no one in particular; they are solid and are walked round.
- Nothing closes a room. Only things that are both wide and tall are solid; everything else gives way or is stepped through, and someone who ends up inside a thing can always walk out of it. `v2/blender/reach.py` floods the floor from each door over the placed works and is run before a floor is pushed; every room but the State Dining Room, which is wall to wall with beds on purpose, has at least nine tenths of its free floor reachable.
- The screens miss things, so there are four. A photograph is fetched, kept or looked at only if (1) its written description shows no person, no undress and no picture of a person; (2) image detectors find no face, body or figure in it; (3) its description was not refused by the describing models' content safety filters (an empty description contains no person, which is how two photographs of partly redacted people got through on 8 December; 307 photographs are in this class and are never counted for an object, fetched or linked: `refused` in the manifest is their number and nothing else about them is published); (4) it carries no solid black DOJ redaction box, because the boxes hide what the detectors look for. Photographs that passed and still showed a person when looked at are listed in the research folder and never published; only photographs that were looked at, one by one, are put in the Theater. Reference sheets for modelling are made from the search photographs of the properties (data sets 1 to 8) only.
- `v2/blender/found.py` holds the things modelled from what the search photographs show, and `REFERENCES.md` beside it says what each was taken from: the lamps (brass candlesticks under white shades, red shades on black stands, one of coloured glass), the chairs (black mesh, white bar stools, rattan, orange), black pedestal fans, flat black televisions, pale blue pipe, orange drums. The Cabinet Room's chairs and the Map Room's sets were generic before and are these now.
- The Third Floor and the Basement hold the kinds of thing that had no room. The lift has five stops (`LIFTS` in `house.py`); at its doors the page offers every floor but the one the visitor is on, by button or by number.
- Fans run and mirrors reflect. A pedestal fan's head and a ceiling fan's blades are their own instances, and the page turns them. All the mirror glass on one wall lies in one plane, so one planar reflector per wall carries every mirror on it; `?nomirror` and phones do without.
- Models that are not made for the piece are CC BY 4.0, from Objaverse, found by scanning its metadata for licence and name; each is listed with its author in `v2/blender/models.json` and credited on the opening screen. Furniture and textures are Poly Haven, CC0.
- The Second Floor is reached by a lift: brass doors in the Grand Staircase hall and on the landing above. There is no car; the page fades and moves the visitor.
- `wings.py` builds what stands of the wings above the lawn; their rooms are in `house.py`.
- The runtime measures frame time against the display's refresh and moves the pixel ratio between half and the
  screen's full density, so the same page runs on a phone and on a workstation (`?q=1.5` fixes it).
- Models not made for this piece are credited on the opening screen and listed in `v2/blender/ranks.json`
  (Objaverse, CC BY 4.0) or come from Poly Haven (CC0).
