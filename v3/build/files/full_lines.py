"""Lines for the massage tables of the Second Floor (and two for the towels), out of the flagged files that may be opened (full_flagged.py). Each was read before it was
used. Puts them into data/files/words.json; run after pack.py and full_flagged.py."""
import json, re, pathlib, duckdb; from pack_lib import known; import full_flagged as F
OUT = pathlib.Path(__file__).parents[2] / 'data/files/words.json'
PICK = dict(massage_table=[(89432, r'MASSEUSES'), (306109, r'stubborn stains which I tried to removed in massage room and near his vanity\.'), (543151, r'iPod dock for massage room'), (562108, r'sturdy wood for massage hut'), (557084, r'This is the corridor between the chinese room and the massage room'),
  (644429, r'The first one in the massage room above the fireplace and the 2nd one where it is in the first entrance'), (645316, r'fabric for massage room new york\?'), (663033, r'lets put a dock box with pillows blanket and bed sheet by the massage hut bed on the beach'), (669922, r'Here is my selection for the massage room'),
  (707666, r'Your personal products in the massage room\.'), (725521, r'Massage Cabana: \$ 8,097\.00'), (764405, r'Perhaps you can use it in the ceiling of your dressing or bathroom or even a massage room\.'), (812014, r'it should have a regular massage room'), (827681, r'new bathroom carpet and mats\. lights in massage room\.'),
  (942144, r'massage room, wire speakers for yoga area\. clean up mess\.'), (1022406, r'Pump is in closet in massage room'), (1745927, r'I also want ask about the massage table can u tell me what is needs fixing on the massage table\?'), (1752183, r'Faux fur for massage room'), (1751413, r'Quote for massage room walls in fur is \$ 21'),
  (1839389, r'i can only find two in my shower, and none in the massage shower or anywhere else\.'), (1916260, r'The shower in the massage room is fixed'), (2324587, r'Can you please order this for the massage room\?'),
  (2330068, r"We're contacting you on behalf of the customer regarding the massage bed The item has arrived, but it was not as expected\.\s?The trim and head rest instead beige color it is bright yellow\."), (2553936, r'yes houses\. and an extra massage room for you, in bullet proof glass'), (2572510, r'The Ballet and Massage Room Painted'),
  (987904, r'lets move bed from grotto to massage hut on main beach\.'), (2265782, r'a guest left her apple watch and a ring in the massage room\.'), (837137, r'also wanted to make sure you were ok with switches in massage room'), (1828886, r'sinks in the massage rooms, as well as storage for towels and oils'),
  (567813, r'Massage Table Sheets - Flannel Cotton'), (579218, r'Did you get a massage table yet'), (1722823, r'Beige Massage Table \(Bulky\)'), (2298854, r'Massage Table Warmer'), (694004, r'in Yoga and Massage room will be fixed tomorrow\.'), (2414623, r'will come around 11am to borrow the massage room with his masseuse today\.'),
  (2008217, r'remove the cow and the plants from the massage hut, tiki house\.'), (1059324, r"It blankets the front half of the floor, but doesn't reach into the back rooms \(wardrobe, guest room or massage room\)\."), (1801092, r'For inside the toilets or also the corridor outside massage room and Ladies dressing room\.')],
  towel=[(1828886, r'sinks in the massage rooms, as well as storage for towels and oils'), (2320284, r'I have all the guest towels at 71st, and more blue massage towels')])
if __name__ == '__main__':
    j = json.loads(OUT.read_text()); at = json.loads((OUT.parents[1] / 'docs/at.json').read_text()); a = 0; may = set()
    for d in at['open']: a += d; may.add(a)
    T = {n: t.decode('utf-8', 'ignore') for n, t in F.done()}; R, types, ti, *_ = known(); rd = {r[0]: r for r in R}
    for w, L in PICK.items():
        e = j['words'][w]; had = {t[0] for t in e['t']}; new = []
        for n, p in L:
            if n not in may: print('not open:', n); continue
            m = re.search(p, T[n].replace('\v', ' ')) or re.search(p, T[n]); assert m, (n, p)
            x = m.group(0); x = x[:1].upper() + x[1:]
            if n not in had: new.append([n, x, ti.get(rd[n][1], 0), rd[n][2]])
        e['t'] = new + e['t'] if w == 'towel' else e['t'] + new; print(w, len(new), 'added,', len(e['t']), 'in all')
    c = duckdb.connect(str(F.G.W / 'files.duckdb'), read_only=True); n = c.execute("select count(distinct file_key) from read_parquet('/home/claude/work/text/*.parquet') where file_key like 'EFTA%' and regexp_matches(full_text, '(?i)\\bmassages?\\b|\\bmasseuses?\\b')").fetchone()[0]
    # the first to open is the list headed MASSEUSES, every name on it struck out by the Department
    j['words']['massage_table'].update(l='Massage table', q='massages', c=n, f=89432); print(n, 'files mention one'); OUT.write_text(json.dumps(j, separators=(',', ':'), ensure_ascii=False))
