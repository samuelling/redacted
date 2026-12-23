"""Work out again only the lamps that figures outdoors throw shadows from, and write them into data/<zone>/zone.json: lamps.py zone..."""
import sys, runpy, json, pathlib; R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'build')); import lib.scene as S
def fin(s, *a, **k):
    p = R / 'data' / s.name / 'zone.json'; J = json.load(open(p)); J.update({q: s.extra[q] for q in ('lamps', 'amb', 'moonE', 'lampsFrom', 'soft') if q in s.extra}); json.dump(J, open(p, 'w'), separators=(',', ':')); print(s.name, len(J['lamps']), 'lamps, sky', J['amb'], 'moon', J.get('moonE'))
S.Scene.finish = fin
for z in sys.argv[1:]: sys.argv = [z]; runpy.run_path(str(R / f'build/zones/{z}.py'), run_name='__main__')
