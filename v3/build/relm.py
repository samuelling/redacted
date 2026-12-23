"""Write the light pictures again from the last bake, without baking: relm.py zone..."""
import sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); from lib.scene import write_sheets
for z in sys.argv[1:]:
    out = Path(__file__).parent.parent / 'data' / z; J = json.load(open(out / 'zone.json')); tmp = Path('/home/claude/work/zones') / z
    J['lm'] = write_sheets(tmp, out, J['lm']['w'], J['lm']['h']); json.dump(J, open(out / 'zone.json', 'w'), separators=(',', ':')); print(z, J['lm'], *(f"{n} {(out / (n + '.webp')).stat().st_size // 1000} kB" for n in ('lm', 'lm_s', 'lmd', 'lmd_s')))
