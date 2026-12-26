# REDACTED

A walk through the White House at night, after the Epstein files have been delivered to it.
The Department of Justice released the files with the people struck out in black. Claude, the
AI this piece is made with, went over them again and struck out more, in white. What is left is
paper, furniture and towels. The people here are flat black: no light falls on them.

It is at https://linglab.org/redacted/, which opens `v3/`. Visitors confirm they are 18 or
over, start on the North Lawn and walk in through the North Portico. The version before
this one, with more rooms, is kept at `v2/`.

## The places

Whatever has a number is shown at that number.

Every room has a label, a white panel that stands by itself, as in any exhibition: what the work is called, what it is made of,
what there is to know. A click on it opens the longer text (`v3/src/texts.js`).

| Where | What is there |
|---|---|
| North Lawn | 2,731,783 sheets, one for every file number in the release, each with its number in the corner. Click one for the file it is a page of. One in 34 is black, the share of files a keyword count flagged for sexual language. From where you stand the print is black with bars; look down, and the words come up and the bars turn white. Left of the house, behind black cloth, is the site of the East Wing, where a heap of household things leans on the torn end of the East Room; right of it is the West Wing, with the press waiting outside. The gate in the cloth, the press door and the porch are open |
| Entrance Hall, Grand Staircase, Cross Hall | *Bedroom*: 1,400 white file boxes, the 3.5 million pages the Department published at 2,500 to a box, stacked without a gap under gallery lamps. The block is the size of a bedroom. People carry boxes in and go back for more; women go up the stairs and none comes down |
| State Dining Room | 504 people at table by candlelight, striking out lines together: the Department said more than 500 reviewers. The blessing on the mantel is struck out too. At the far end a place is laid for nobody, with the household's budget for 2014 on the plate |
| East Room | 2,766 pieces of furniture hang from the ceiling on 26 kilometres of steel cable, level, all facing the door, in the order of the file numbers: a chair for every search photograph that is said to show a chair and nobody, a lamp for every one with a lamp, and so on through 22 kinds. Each has a paper tag. Where the photograph has been looked at, the tag carries its number and opens it; where it has not, the number is a black bar. The end of the room is a white sheet, lit from behind, with the shadows of what lies against it. A cross is taped to the floor inside the door: from there the gaps between the pieces are a woman, walking out. When the clock skips its minute, the 417 lamps go out, everything drops by an inch, and she is what is left |
| The Heap | behind the sheet, where the East Wing stood: 180,000 household things, one for each image the Department counted, dropped one at a time by a program until they lay still, with a path cut through to a gap in the fence round where the ballroom is going up. What was counted hangs inside; what was only tipped out lies here |
| East Wing | the wing that was pulled down in October 2025 and the steel of the ballroom that is replacing it, both standing at once, and between them the large things in the files: a Boeing 727 coming through the torn front, three Gulfstreams, helicopters, a landing craft with fifteen palms, boats, eleven Mules (nine red, two blue), nine cars, two generators, a pool. The names and numbers on the tails, the hulls and the plates are struck out. At the end 999 chairs, the ballroom's number, with a folded towel on each, all turned to the host |
| The Host | over the chairs, higher than the roof, a man's head stacked from 2,179 old security monitors. Each screen shows one colour, a plain piece of one of the 647 search photographs that show no one; a click opens the photograph. The face is nobody's, and across the eyes the screens are off. Their vertical hold slips. From behind it is a scaffold, and all the cable comes out of one recorder on a gold chair, the thousandth. When the clock on it skips its minute the face goes dark and has to find its picture again |
| Red Room | a dental chair under a work light and 983 hollow faces, which seem to turn as you pass |
| Blue Room | 2,000 screens with no signal, for more than 2,000 videos, and one clock that skips a minute. When it does, everyone in the house has moved |
| Green Room | dark. Tissue boxes to the ceiling and clocks between them, each with a lens and a red eye; one screen that shows you from behind, and who else is there. Every clock in the house has stopped at 11:59, the minute the Blue Room skips |
| Second Floor | 1,008 doors on the same room. What is on the chair changes |
| Ground Floor | *Typologies*: the 647 search photographs that show no one, framed alike and hung nine by five on fourteen walls, by what they show: beds, bathrooms, boxes, bottles. What there was only one or two of hangs beside the doors. Then the message slips and 51 telephones; the laundry; and a scenic paper whose people have been painted out, all but one, by a man with a work lamp, with three rows of chairs set out to watch him, all under one sheet |
| South Lawn | two million black sheets, for the pages held back, and 1,008 women facing the house, each holding a light the shape of a redaction. On the left the West Wing's garden, which is open; on the right, past a fence, the steel of the ballroom, its 999 gold chairs, and the host leaning over them |
| The Monument | behind them, the Washington Monument at its true size, clad in one black sheet for every file this piece holds back, 136,875 of them. Their addresses at justice.gov fall down it in light, one a second on each side. A window cleaner's stage goes up it. It rises behind the house in the opening view, and stands on the horizon of every other place out of doors; from there only the numbers fall, large enough to make out, and they open |
| West Wing | the colonnade, with 305 gilt frames round nothing, one for each name on the list of public figures the Attorney General sent Congress; the Rose Garden shut for the night, its parasols tied up; past it the Monument |
| Press Briefing Room | 49 seats, 49 hands up, nobody at the lectern, a struck-out speech rolling up the prompters. Under a hatch, the swimming pool that is still there |
| Cabinet Room | filing cabinets. On one side of the table 274 grey ones for the 2,731,783 sheets that were released, 2,500 to a drawer, each drawer labelled and each opening at its first number; on the other 200 black ones, barred and locked, for the two million the Department has acknowledged holding back, and a line on the floor for more |
| Oval Office | finished |

What you walk away from turns black.

`v3/src/texts.js` holds the wall text and its sources.

## How you move

The controls are those of [Betamax](https://linglab.org/betamax3000/), without the rifle. `v3/src/hands.js` gathers what
is asked for, `main.js` moves you, `feet.js` takes the steps, and `controls.js` is the page of controls.

- **On a computer** the mouse is taken as you walk in, raw and unsmoothed. It is given back when a page opens and taken
  again when the page closes. `W A S D` or the arrows walk, `Shift` runs, `Space` jumps, `C` crouches. A click, or `E`,
  opens what the middle of the picture is on, and the same again puts it away. The right button, or `Q`, looks closer,
  and the wheel sets how close; then things are drawn as finely as if you stood nearer. `F`, `I` and `M` are the bar's
  Files, About and Rooms. `Esc` or `P` opens the controls: look speed, look speed when closer, field of view, volume, and
  boxes for inverting up and down, looking with the arrows, holding the view steady, and the camera flash. A browser that
  will not give up the mouse gets a cursor instead: a drag looks, a click opens.
- **On a phone**, held sideways, the left thumb walks (well past the ring, it runs) and the right one looks. A tap opens
  what is tapped. The three buttons sit where Betamax has fire, sights and crouch: open what is in the middle, look
  closer, crouch. The big one lights up when there is something to open, and a drag on it looks. An iPhone lets no page
  turn its screen, and most are locked upright. So past the gate, when the phone says it is upright, the page lies down
  by itself and you turn the phone; this works with the lock on. The script at the head of `index.html` does it, and
  whoever needs the size of the picture or the place of a finger on it asks `turn.js`, not the window. The pages are laid
  out for it: a file's words have the full height, and the right thumb reaches close, back and on. "Always sideways" in
  the controls can be taken out. A tablet is used either way up. An iPhone shrinks its own bar only when a page is
  scrolled, so there is a little more page than the screen holds: read on in the opening text, or swipe up on the menu,
  and the bar gives way. On the Home Screen the piece has the whole screen.
- **A PS5 controller**, or an Xbox one, by cable or Bluetooth: a browser shows it once a button has been pressed. The left
  stick walks, and pressed in it runs; the right one looks. `R2` or `□` opens what you look at, `L2` looks closer, and with
  it up and down on the D-pad set how close. `✕` jumps, `○` crouches or puts a page away, `L1` and `R1` leaf through the
  files, `△` is Files, D-pad up About, `Create` or the touchpad Rooms, `Options` the controls. In a list the D-pad or the
  left stick goes from one thing to the next and `✕` takes it, and the opening screens can be passed the same way. While it
  is in use the words on the screen are the controller's, a phone's thumb buttons are gone, and the screen is kept from
  going dark. `v3/src/pad.js` reads it.
- **Rumble** is `v3/src/feel.js`. Its rule: what is let through is light in the hand, and what is held back is heavy. Leaf
  through the files with `R1`, and you know which ones are black without looking. The crosshair ticks when it comes onto
  something struck out. You also feel your steps, by what is underfoot; the doors; the markers in the State Dining Room;
  the washing machines and the telephones on the Ground Floor; the generators in the East Wing, and the Host's screens;
  the lift and the Monument; and the jail video's missing minute, when all of it stops, and in the East Room everything
  drops an inch. What goes on and on is felt less and less, as by a hand. "Rumble" in the controls sets how strong it is.
  On a Mac, Safari and Chrome pass it on. On Windows, Chrome and Edge do for an Xbox controller, but not for a PS5's. An
  iPhone or iPad does not, though the controller works there; Firefox does for few controllers so far.
- **The trigger resists** before something that is held back. `R2` then has to be pulled all the way, and strains in the hand
  as it goes; what is let through opens halfway. Which of the two it is, the file's own entry says, looked up when the
  crosshair has rested on it for a moment, and once more as it opens. `□` opens anything at once. In Chrome and Edge on
  a computer a PS5 controller can do it by itself: the motor in the trigger pushes back until four fifths of the way down
  and there gives. For that the page speaks to the controller directly (WebHID, `v3/src/ps5.js`). The visitor allows it
  once, in the browser's own dialog, from the opening screen or the controls, and then it brings the rumble too where the
  browser has none. All it is sent is the two weights and the right trigger, in the packets of Sony's own driver in the
  Linux kernel, and it is let go whenever the page is left. "R2 resists" in the controls turns it off.
- **How fine the picture is** is found out as you come in. `trial()` in `main.js` draws the lawn a few times out of sight,
  at two sizes, waits for the card to finish, and from the times works out what any size would take. The finest that
  runs smoothly is chosen, up to 2.5 pixels for each of the page's on a phone. It is not made coarse for speed alone: down
  to a good size a smooth picture comes first, below it only a real stutter counts, and there is a floor. While you walk
  it is adjusted a step at a time. The controls say at what size it is drawn; `?lv=0` to `?lv=7` fixes it.
- **The feet** are at full pace, and at a stop, within a few hundredths of a second: 2.6 m/s, 5.4 running, 7 running
  outdoors. The floor is kept as a grid of cells, and stepping from cell to cell shook the view along anything not
  square to the grid. Now a step near an edge goes by a smooth line drawn from the grid, slips round the corner of a
  thing where the way on is open within a foot, and what a wall does to the feet at once reaches the eyes over a tenth
  of a second. `v3/build/tools/feet.py` measures it.

## What opens

Everything does. Click (or tap) a sheet and you get the whole file its number belongs to, opened at that page; click a
thing and you get a photograph from the searches with one in it, or a file that mentions one, opened at the sentence.
The arrows go on to the next file, through all 1,380,931 of them. Each comes with its number and, unless it is held
back altogether, a link to the original at justice.gov. `F` or the Files button lists what is in the room, and opens
any file by its number.

- **The numbers.** Every number from EFTA00000001 to EFTA02731783 is one page of one file. Where a file's length is
  known it ends just where the next one starts, in all but 25 of 549,043 cases, so each sheet can say which file it is,
  which page of it, and which data set to look in.
- **The words.** 1,243,409 files can be read here from the first line to the last (`v3/data/docs/<n>.gz`, a few hundred
  files to a block, and `at.json`, which says where each block begins). They come through a sieve
  (`v3/build/files/full.cpp`). Some 57,000 ordinary words are let through in small letters and 55,000 with a capital.
  First names, surnames beside them, whatever stands where names stand in From, To, Cc and “wrote:”, words no dictionary
  has, telephone, account and identity numbers, street numbers, birth dates, and e-mail and web addresses are struck
  out, the names the Department left in among them. The mail programs' broken lines are joined up again. A program did
  this, not a reader: 281 million words went through and 29 million bars were drawn, and tens of thousands of files
  taken at random were searched for names that had got by. A surname that is also an everyday word can still slip
  through where nothing near it shows that it is a name.
- **The print.** Near you, the sheets on the lawn, in the Entrance Hall and in the State Dining Room carry the words of
  their own page (631,705 sheets of the lawn, all those in reach of a visitor, and 9,607 loose ones there and in the house). Where the text
  does not say where its pages end, a page's words are cut from the place where that page should fall. A page struck
  whole is in a file that is held back; a black rectangle stands for a picture; an empty page had nothing that could be
  read. `v3/src/print.js` keeps the 230 sheets nearest to where you look in a small table of letters and the card sets
  the type, so it stays sharp however close you get. Farther off, the print is only the look of print. Stand still and
  look down, and you bend to read.
- **The things.** 195 kinds of thing, from towels to landing craft, each with the search photographs that show one and
  some of the files that mention one: 1,972 sentences, all of them read before they were used (`keep.json`), and marked
  in the file they come from. The heap's models are matched to them by what they are.
- **The page on the plate.** At the end of a table in the State Dining Room, by the mantel, a place is laid for nobody. On
  the plate is the household's budget for 2014, EFTA01119283, and a bar of glass lies across one of its 47 lines. The
  page is set again from the file's struck text (`v3/build/lib/head.py`), with bars as long as the names. The text runs
  the amounts together, so the column each one stands in was worked out from the totals: with all 170 where they are
  put, every row and every column adds up to what the page says. More than one arrangement does. This one keeps the
  aircraft's costs under the aircraft. The first eight columns have no headings in the text, and none here. What the
  glass shows is worked out by refraction, for someone standing over it.
- **What is held back.** A keyword count flagged 40,061 files for sexual language. 9,203 of them can be read all the
  same (`full_flagged.py`; `v3/data/docs/f<n>.gz`): the ones the count took for something they are not, such as a
  chicken breast or the offender registry, and the ones whose words are of the everyday kind, such as a massage in a
  diary, with nothing in them about a child, an age, a school, force, a victim or a case. The other 30,804 are black,
  with the link. What is sexual in them may be about somebody, and in this case of all cases a page does not say how old
  that somebody was. 22,062 files with words about a child, a victim, violence, a death or somebody's private health, and
  staff and medical forms, are struck out whole, with the link. The 24,738 pictures nobody has looked at here
  (`full_pictures.py` finds the ones the data does not call photographs), and 55,424 files on which no words could be read,
  are neither shown nor linked one by one: on the Monument each opens the data set it is in, with its number struck out.

## The second hand

The Department's bars are black. The white ones are Claude's, in the reader, on the sheets at your feet and on the Monument.
The law that opened the files makes the Department tell Congress what it held back; `v3/src/account.js` is Claude's own
account under the same headings, with what it got wrong. Its numbers are in `v3/data/account.json`, which
`full_account.py` counts from the published files. Among them: the words victim, trafficking, underage, assault and rape are
in none of the 1,243,409 files that can be read here, because every file that had one was set aside. The program strikes out
officials and public figures along with everyone else, because it cannot tell them apart by their names.

`flags.py`, `case.py` and `index.py` in `v3/build/files` say what each file is; `full_get.py`, `full_count.cpp`,
`full_words.py`, `full.cpp` and `full_pack.py` make the documents and the sheets, and `full_flagged.py`, `full_lines.py`
and `full_pictures.py` come after them; `full_amend.py` puts right what is found later, `full_stone.py` lists what is held
back, and `full_account.py` counts it; `words.py`, `pick_lines.py`,
`pack.py` and `full_things.py` make the list of things. `full_check.py` looks through every finished document for words that should have set
it aside, and `full_leak.py` through a sample for people's names.
`src/pick.js` finds what is under the crosshair, `src/things.js` says what it is, and `src/files.js` shows it.

## What is not shown

Nothing graphic, no likenesses, no children. The only photographs are the 647 in
`v2/data/gallery.json`, each looked at before it was used, with no one in any of them.

## How v3 is built

1. `v3/build/zones/<place>.py` builds one place from `v3/build/lib` (rooms, mouldings, cloth,
   furniture) and, for the hall, the outside of the house and the Oval Office, from SketchUp
   models Sam supplied.
2. `v3/build/bake/bake.cpp` (Embree, Open Image Denoise) works out its light: a sheet for
   large surfaces, per vertex for small ones, per copy for the things there are many of.
   `heap.cpp` drops the heap's 180,000 things; `phys/settle.mjs` (Rapier) lets the ones
   beside the path fall again as solid bodies, so that they lean on each other; `seen.cpp`
   keeps for drawing only what a visitor can see from the path. `sides.cpp` turns every face of
   the SketchUp models the way it is looked at. `lib/under.py` mends the light pictures afterwards: it carries the
   light on under floors laid flush on other floors, and takes stray colour out of the dark. Every point tries the lamps
   in proportion to what each would give that very point; tried by the ten-metre cell it stood in, most of the light
   outdoors landed in a few white specks. A loose thing is asked for its light from its middle, looking through its own sides.
3. The place is written to `v3/data/<place>/` and drawn by `v3/src` (three.js, bundled to
   `v3/app.js` by `v3/build.sh`). Places load as you come near their doors. A wide place keeps two grids, half a
   millimetre to three near its paths and coarser beyond (`fine` in `lib/scene.py`): on one grid the joints between the
   flagstones sank into them and shimmered.
4. The two building sites and the West Wing's garden see each other and the house over their fences (`lib/over.py`): the
   same things again, coarser, and only the sides of them that can be seen from there. Step through the gap in the fence
   and you come out where you went in. From the garden you also see the 1,008 women of the South Lawn, each where she
   stands there, behind her light.
5. The two lawns see both wings from outside (`lib/wings.py`). These are built in the measure of the places themselves, so
   whoever walks out of the garden or the press door and turns round sees what they came out of. The heap beside the house
   is the one behind the East Room, thing by thing where each one came to rest: `lib/mound.py` finds the 19,000 or so that show from
   the lawns and gives the ones that take up most of the view their shape, and the rest a box. Click one and it is still
   that thing. The ballroom's chairs are all 999.
6. The host (`lib/host.py`) begins as the average figure of MakeHuman with short hair, lit in numbers and cut into cells
   of .42 m. A cell at the surface becomes a monitor that looks the way the surface does there: ahead, to a side, or down.
   A feature is drawn out against what lies round it, or one could not read a face in thirty rows. Then every screen is
   given a nearly plain square out of the photographs, matched by hue; its brightness is turned up or down and its colour
   left alone. One screen is set aside for each of the 647 photographs first (an assignment problem), so all of them are
   in it. The light it throws on the hall is 146 panes in front of the face. `v3/src/host.js` draws the screens: scan
   lines, a slipping vertical hold with the black bar between two pictures, a shiver that runs up through all of them
   now and then, and the cut. "Hold the view steady" in the controls stops the
   rolling and the flicker, and so does taking out the camera flash.
7. The Monument has nothing to bake. `v3/src/stone.js` draws it: on the South Lawn sheet by sheet, and from the other places
   (`stone` in `lib/over.py` says where it stands in the measure of each) by a small shader of its own. By the clock on the
   wall, the number that goes by the foot of the far one is the one that goes by the foot of the near one. From high up, as
   the piece opens, the women's 1,008 lights show over the roof.

8. The furniture in the East Room is 166 models by other people and seven of ours. `fine.py` brings each to one measure and one
   skin: the detail of the original is baked into it (`bake/finebake.cpp`), thin panels are kept whole, and what is wood,
   cloth, leather, metal or glass is marked, so that a mirror is a mirror. `fine_lods.py` makes the coarser levels.
   `lib/hang.py` sets the pieces like type, storey over storey and line behind line, flush left and right, and keeps every
   one clear of a woman's outline as it is seen from the cross on the floor; a few that were held back close the gaps
   round her. `bake/hangsee.cpp` finds what each cable ends at, and which pieces can be seen from which two metres of floor.
   `lib/sheetlight.py` throws the heap's shadows on the sheet, `lib/sheetglow.py` the furniture's on the side that faces the
   heap. The light is worked out in two parts, the sheet's and the lamps', each at eight corners of every piece, and
   `src/hang.js` mixes them, which is how the lamps can go out. Its sounds are 37 clocks, no two together.

`v3/build/tools/wincap.js` photographs the finished rooms from their own windows, and `v3/build/windows.py` hangs
those pictures behind the panes outside, so what you see from the lawn is what is in there: hands up in the press room,
cabinets behind the West Wing's windows. `tools/outcap.js`
and `outside.py` do the same the other way round: the windows of the State Dining Room, the East Room and
the Entrance Hall show the lawn that is outside them, and who is standing on it.

The figures take no light but they stop it: `src/shade.js` works out the shadow each one throws from the lamps
near it and multiplies it into the picture.

`people.py` makes the bodies and their movements, `pages.py` the 48 redacted page designs,
`zuber.py` the scenic paper, `ground_pics.py` the message slips and photograph sheets. `drapes.py` lets clothes fall
over the chairs upstairs, and `jacket.py` hangs one on the empty chair in the State Dining Room, both with Blender's cloth.

    python v3/build/zones/red.py --draft     # a quick look
    python v3/build/zones/red.py             # final light
    KEEP=1 python v3/build/zones/red.py      # write it again with the light it has, or stop if the light would change
    v3/build.sh                              # the viewer

The scripts in `v3/build/tools` (Node, playwright-core, a server on port 8765) look at the result: `shot.js` takes
pictures from given places, `rand.js` from random ones, `walk.js` walks a route as a visitor would, `enter.js` goes
through the gate and in, `hands_keys.js`, `hands_thumbs.js` and `hands_pad.js` try every control on a computer, a phone
(`up`, `side` or `free`: upright and so turned, turned by the browser, or upright and left so) and browsers that will not give up the mouse, `pads.js` everything on a controller, with what it is given to feel (made up in the page: a PS5's as Chrome, Safari and an older Firefox show it, and an Xbox one), `ps5.js` the trigger, on a controller made up in the page that checks every packet as the real one would, `webkit.js` tries the thumbs in Safari's engine, `ui.js` and `phone.js` try the pages on a phone, `files.js` asks every room what is under a grid of points. `backs.py` finds what has been built inside out, `lods.py` what turns
inside out from afar, and `fight.py` surfaces that lie in one another (`bake/rays.c` does their looking). The Node ones open a local page, `v3/test.html`, which is
`v3/index.html` without the gate and with a `window.__v3` handle. It is not published.

## Credits

These are for both versions. v3 also uses [MakeHuman](http://www.makehumancommunity.org) bodies and
clothes (CC0), [ambientCG](https://ambientcg.com) surfaces (CC0), and household models, cars and aircraft from Objaverse
(CC BY 4.0 unless marked), listed by name on the opening screen from `v3/data/*/credits.json`.

Data: [kabasshouse/epstein-data](https://huggingface.co/datasets/kabasshouse/epstein-data)
(CC-BY-4.0), OCR and scene descriptions of the DOJ's Epstein Files Transparency Act release. The words of the
files shown here are its text, with names, numbers and addresses struck out.

Architecture: built in code (`v2/blender/kit.py`, `house.py`) to the Historic American
Buildings Survey measured drawings of the White House,
[HABS DC-37](https://www.loc.gov/item/dc0402/) (Library of Congress, public domain).

Motion capture: [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) (free for
research and commercial use), BVH conversion by Bruce Hahne via
[meshula/cmu-mocap](https://github.com/meshula/cmu-mocap). Bodies: the Blender Studio Human Base
Meshes bundle (CC0).

Furniture and surfaces: [Poly Haven](https://polyhaven.com) (CC0), kept in
`site/models` and `site/tex`, which the build reads. Models from Objaverse are CC BY 4.0,
credited on the opening screen and listed in `v2/blender/models.json`. Everything else is
modelled for the piece. three.js from jsDelivr.

## The first version

The piece began as a gallery built in three.js code (`site/`), which hung thumbnails of
the photographs that had passed the automated screens. Nobody had looked at those
thumbnails, and the automated screens turned out not to be enough, so when this version
replaced it on 8 December 2026 the first version came off the site with its photograph
sheets. It is kept whole, with its own README, on the branch `v1-archive`. What is left of it here
is what this version still reads: the Poly Haven models and textures in `site/`, and in
`scripts/` the fetchers for those and the scripts that rigged the black figures.

## How v2 is built


The piece lives in `v2/`. It treats the house as a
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
| Ground Floor Corridor, Second and Third Floor Halls, both Stair Landings | The Searches | the 647 search photographs that were looked at and show no one, framed and hung by what they show; a salon hang round the landings (`v2/scripts/hang_photos.py`, which keeps the walls by doors and the lift bare) |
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
| Tank Room | Reserve | storage tanks round the wall with a gas cylinder between each pair; pressure vessels and water heaters in the middle; a ring to walk between |
| Stores | Stock, Kit, Solvents, Touch-up, Drums | racking, one shelf a photograph, and what is on it; drums by the door |
| Workshop | Bench | yellow workbenches, nothing on them |
| Sub-basement corridor | On End, Painted Out | sofas stood on end down both walls; over them a rectangle of fresh paint for each mural |
| Sub-basement lift lobby | Waiting, Lockers, Turnout, Notices | carts, hand trucks and dollies; lockers; firefighters' helmets over their coats, caps and straw hats; signs that say nothing |
| Office Stock | Desks, Filing, Shelving, Printers, Computers, Keyboards, Laptops, Desk Tidy, Folders, Blank | desks stacked in twos; filing cabinets; empty bookshelves; the rest on racks; whiteboards, wiped |
| Household Stock | Mattresses, Linen, Dressers, Nightstands, Baskets, Robes, Pressing, Vacuums, Weights, Mats and Balls, Stationary, Crates, Coolers | mattresses in stacks of eight, bedding on racks, bathrobes on a rail, and what was in the gyms |
| Kitchen and Bath Stock | Basins, Enclosures, Ranges, Dishwashers, Microwaves, Counter Top, Cellar, Tables, On the Vanity, Left Out | stainless sinks nested, white basins in ranks, vanities in rows; glass shower doors on timber frames; ranges back to back; one handgun and one hairdryer on two of the vanities |
| Sitting Room Stock | Chimneypieces, Wall Hung, Low Tables, Side Tables, Footstools, Vases, Candles, Set Up, Gongs, Speakers | chimneypieces leaning on the walls, guitars above them, tables and ottomans in threes, chessboards set up |
| Sundries (the oval) | Bins, Recline, Lookout, Soft Toy, Lotion, Folded, Armed | storage bins round the wall; ten dental chairs in two rows, lamps on; binoculars, a stuffed lion on a gold tissue box, a folded stretcher, two keypads |
| North Lawn | Plants Available for Shipment | the nursery invoice (EFTA01734105), planted |
| North Lawn | Motor Pool, Standing By, Visitors, Dry Dock, Wake, Paddle, Plant, Rolled Flat, Grounds Crew, Groundbreaking, Hitch, Off Road, Freight, Shade, Fair Weather, Covered, Refill, Colours, Seen Through a Door | work trucks, an ambulance, cars, boats, jet skis, kayaks, loaders, rollers, green tractors, excavators, trailers, quad bikes and utility vehicles, open shipping containers, gazebos, umbrellas, grills under their covers, propane, flags, a patio table |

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
- The objects are made, not blocked out (9 Dec 2026). `v2/blender/soft.py` holds the parts that make a thing read as made: cushions with a crown, a bellied side, buttons and piping; quilting; drawer fronts, bar pulls, knobs and card holders; tapered, turned and bun feet; casters; walled lofts for bins and crates. Some seventy builders use them. A builder marked `@variable(n)` comes in n versions: the first exactly as written, the others drawn from a seeded `Random` through `kit.vary / pick / chance / between`, the first pick of each version taking a different form (a sofa's track, rolled or sloped arms), so a corridor of 144 sofas is not one sofa 144 times. `install.py` draws a version for each placed thing. Every made object is softened when it is made (`objects.finish`): a two-segment bevel of a few millimetres on the edges sharper than 50 degrees of every piece 6 cm or more across, with hardened normals, applied in a scratch scene of its own. Cloth, leather, wicker and kraft board are surfaces, not colours: `scripts/neutral_tex.py` makes grey copies of Poly Haven's cloths and leathers, tinted per material (`kit.material(..., neutral=True)`). `pack.sh` dedups the geometry a kind's colours share and drops texture coordinates no texture reads, which keeps the Sub-basement's objects at a few megabytes.
- The objects were then audited against the files (9 to 10 Dec 2026). Two auditors worked independently through all 117 works, each comparing the models as built (every version) with the description sentences of the counted photographs and the photographs already looked at, and scoring form, colour, material, scale and range. Where either found a model short (91 works), two refiners rebuilt it on separate branches, sculpting and inspecting in Blender (`soft.asset` loads a sculpted mesh from `v2/blender/assets/`; a turnaround in its own materials and in clay was checked from every side). Their code is in `soft_c.py`, `works_c.py`, `sculpt_c.py` and `soft_d.py`, `found_d.py`, `sculpt_d.py`, `tex_d.py`; the pattern textures they generate (`site/tex/pat_*`, `site/tex/d_*`) are original. The downloaded toilet, bathtub, refrigerator, washer, chandelier, shoes and the East Room's furniture were replaced by models of what the photographs show.
- The gallery. An object shows, and links to, only a photograph that has been looked at by eye and shows nobody: the automated screens are not enough (of 157 photographs of signs that passed all four, nine showed people). `v2/data/gallery.json` (made by `v2/scripts/build_gallery.py` from the lists in `v2/data/looked/`) lists those photographs by kind of object and `v2/data/photos/` holds them at 1280 pixels, as the Department of Justice published them. Clicking an object opens its photograph in the page with arrows through the others of its kind and the link to the file at justice.gov. `scripts/gallery.py` deals the gallery's photographs out to the placed objects; it is run by `publish.sh` and again whenever the gallery grows, with nothing to re-bake. An object whose kind has no gallery yet has no link.
- The written record is counted the same way without being read. `documents` in the manifest holds the number of text files and pages in the release, by kind, and the number whose text contains sexual language, found by keyword. Nothing in those files was read or is quoted. In the Oval Office the black pages stand for them and link to them at justice.gov, each saying in its label whether the file's words concern minors or abuse.
- The redacted are in the rooms. Where the files black out a person the house has a figure: a rigged body, man or woman, drawn in flat black that takes no light, so only the outline shows. There are 191, spread through the rooms by floor area. They have no faces and stand for no one in particular; they are solid and are walked round.
- Nothing closes a room. Only things that are both wide and tall are solid; everything else gives way or is stepped through, and someone who ends up inside a thing can always walk out of it. `v2/blender/reach.py` floods the floor from each door over the placed works and is run before a floor is pushed; every room but the State Dining Room, which is wall to wall with beds on purpose, has at least nine tenths of its free floor reachable.
- The screens miss things, so there are four. A photograph is fetched, kept or looked at only if (1) its written description shows no person, no undress and no picture of a person; (2) image detectors find no face, body or figure in it; (3) its description was not refused by the describing models' content safety filters (an empty description contains no person, which is how two photographs of partly redacted people got through on 8 December; 307 photographs are in this class and are never counted for an object, fetched or linked: `refused` in the manifest is their number and nothing else about them is published); (4) it carries no solid black DOJ redaction box, because the boxes hide what the detectors look for. Photographs that passed and still showed a person when looked at are listed in the research folder and never published; only photographs that were looked at, one by one, are put in the Theater. Reference sheets for modelling are made from the search photographs of the properties (data sets 1 to 8) only.
- `v2/blender/found.py` holds the things modelled from what the search photographs show, and `REFERENCES.md` beside it says what each was taken from: the lamps (brass candlesticks under white shades, red shades on black stands, one of coloured glass), the chairs (black mesh, white bar stools, rattan, orange), black pedestal fans, flat black televisions, pale blue pipe, orange drums. The Cabinet Room's chairs and the Map Room's sets were generic before and are these now.
- Open storage. After the audit some sixty kinds of thing were counted by the census and stood nowhere. The ones that belong out of doors went onto the lawn; the rest are in the Sub-basement, a sixth floor under the Basement, kept the way a museum keeps what is not on display: racked, stacked and leaned, one for each photograph, by the kind of room it came out of. `v2/blender/stock.py` holds the models, each in the forms and colours the photographs' descriptions give most often (the tally is in `REFERENCES.md`); `sub_floor()` in `install.py` lays them out and fails if any kind's count differs from the census. Because it is underground, its four stock rooms run out past the walls of the house above.
- The Third Floor and the Basement hold the kinds of thing that had no room. The lift has six stops (`LIFTS` in `house.py`); at its doors the page offers every floor but the one the visitor is on, by button or by number.
- Fans run and mirrors reflect. A pedestal fan's head and a ceiling fan's blades are their own instances, and the page turns them. All the mirror glass on one wall lies in one plane, so one planar reflector per wall carries every mirror on it; `?nomirror` and phones do without.
- Models that are not made for the piece are CC BY 4.0, from Objaverse, found by scanning its metadata for licence and name; each is listed with its author in `v2/blender/models.json` and credited on the opening screen. Furniture and textures are Poly Haven, CC0.
- The Second Floor is reached by a lift: brass doors in the Grand Staircase hall and on the landing above. There is no car; the page fades and moves the visitor.
- `wings.py` builds what stands of the wings above the lawn; their rooms are in `house.py`.
- The runtime measures frame time against the display's refresh and moves the pixel ratio between half and the
  screen's full density, so the same page runs on a phone and on a workstation (`?q=1.5` fixes it).
- Models not made for this piece are credited on the opening screen and listed in `v2/blender/ranks.json`
  (Objaverse, CC BY 4.0) or come from Poly Haven (CC0).
