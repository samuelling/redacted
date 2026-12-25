"""The labels: one white panel in every room, as in any exhibition: where one is, what the work is called, what it is made of, what there is to know.
Writes tex/labels/<name>.webp (and _s for phones). Where each stands is in src/labels.js."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import label
OUT = pathlib.Path(__file__).resolve().parents[1] / 'tex/labels'; W, H = 1.06, 2.06
L = dict(
 lawn_n=('North Lawn', 'The Release', '2,731,783 sheets of paper', ['One for every file number in the release, laid one deep.', 'The black bars are the Department’s. The white ones are Claude’s, the AI this exhibition was made with.', 'About one sheet in 34 is black to the edge. Some of the people in these files were children, and a page does not say which.'], 'Look down.'),
 state=('Entrance Hall', 'Bedroom', '1,400 file boxes', ['In January 2026 the Department of Justice said it had published 3.5 million pages. At 2,500 to a box they fill 1,400 boxes.', 'Stacked without a gap, the boxes are 13 feet 7 inches wide, 15 feet 4 inches long and 8 feet 10 inches high.'], ''),
 dining=('State Dining Room', 'Review', '504 people, paper, candles, black markers', ['The Department of Justice said more than 500 attorneys and reviewers worked on the files. Here they sit down to it, and strike out lines together.', 'At the far end, by the mantel, a place is laid for nobody. What is on the plate is a page of the household’s budget.'], ''),
 east=('Site of the East Wing', 'Household', '180,000 things, gravity', ['One for each image the Department counted. A program dropped them one at a time, until each lay still.', 'None of them is from the files. The files are full of them.'], ''),
 wing=('Site of the East Wing', 'Large Items', 'An airliner, three jets, helicopters, boats, nine cars, eleven Mules, a pool', ['The large things in the files, painted plain. The names and numbers on them are struck out.', 'The East Wing was torn down in October 2025. Here it stands at the same time as the ballroom that replaces it.'], ''),
 host=('Ballroom', 'The Host', '2,179 security monitors, scaffold, cable, one gold chair', ['Each screen shows one color. It is a plain piece of a photograph from the searches: a wall, a towel, a strip of sky.', 'The face is nobody’s. Claude does not make likenesses of real people.', 'There are 999 chairs in the hall. The recorder stands on the thousandth.'], ''),
 red=('Red Room', 'Operatory', 'Dental chair, 983 hollow faces, camera flash', ['The house on Little St. James had a dental chair, in a room hung with masks of men’s faces. This chair and this room are made up.', 'The faces are nobody’s, and they are hollow. You are looking at the insides.'], 'They will seem to follow you.'),
 blue=('Blue Room', 'No Signal', '2,000 monitors, one clock', ['The Department counted more than 2,000 videos. There is a screen here for each, and nothing on it.', 'The clock goes from 11:58:58 pm straight to midnight, as it did in the jail’s video. When it does, everyone in the house has moved.'], ''),
 green=('Green Room', 'Kleenex', 'Tissue boxes, clocks, infrared light, one screen', ['In 2014 Epstein asked for three hidden cameras. His pilot wrote back that he was “installing them into Kleenex boxes now.”', 'It is dark inside. The room can be seen only on the screen.'], 'So can you.'),
 second=('Second Floor', 'Appointment', '1,008 doors, one room', ['The Department of Justice and the FBI wrote that Epstein harmed over one thousand victims. They gave no exact number.', 'There are 1,008 doors on this corridor. Each opens on the same room.'], ''),
 ground=('Ground Floor', 'Typologies', '647 photographs by the FBI, framed', ['The search photographs that show no one, each looked at before it was hung.', 'They are arranged by what they show, forty-five to a wall. What there was only one or two of hangs beside the doors.'], ''),
 messages=('Ground Floor', 'Will Call Again', 'Message pads, 51 telephones', ['The Palm Beach police took the telephone message pads from the house in 2005. The printed form comes up about 4,000 times in the files.', 'The slips copy the form. What is written on them is invented.'], ''),
 laundry=('Ground Floor', 'Cycle', 'Towels, washing machines', ['Of the 647 search photographs that show no one, 95 show towels.', 'These are more than that.'], ''),
 dip=('Diplomatic Reception Room', 'Views of North America', 'Scenic wallpaper, black paint, one painter, twelve chairs under a sheet', ['The people on the wallpaper have been painted out, all but one.'], ''),
 west=('West Colonnade', '305', 'Gold frames, black pictures', ['In February 2026 the Attorney General sent Congress a list of every official and public figure named in the files. There is a frame for each, all alike.', 'Being on the list says nothing about what anybody did.'], ''),
 press=('Press Briefing Room', 'Off the Record', '49 seats, 49 raised hands', ['There is somebody in every seat, and nobody at the lectern.'], ''),
 cabinet=('Cabinet Room', 'Two Sides of the Table', '474 filing cabinets, 200 padlocks, one table', ['On the left is what was released.', 'On the right, at the same rate, is what the Department has acknowledged holding back. Those do not open.'], ''),
 lawn_s=('South Lawn', 'Withheld', 'Black paper, 1,008 lights', ['The Department has acknowledged withholding at least two million more pages. They are the black sheets.', 'There is a woman here for every door upstairs, and each holds a bar of light.', 'Everywhere else in this exhibition, what you walk away from turns black. These lights stay on.'], ''),
 stone=('South Lawn', 'The Second Hand', '136,875 black sheets, the Washington Monument', ['One sheet for every file Claude held back. Their addresses fall down it in light, one a second on each side.', 'It takes nine and a half hours for all of them.'], ''),
)
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); only = sys.argv[1:]
    class S: out = OUT
    for k, (place, title, made, body, last) in L.items():
        if only and k not in only: continue
        y = label.panel(S, k, W, H, place, title, made, body, last); print(k, round(y / (1024 * H / W), 2), end='  ')
    print(sum(f.stat().st_size for f in OUT.glob('*.webp')) // 1000, 'kB')
