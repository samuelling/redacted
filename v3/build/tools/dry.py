"""Run a zone script up to the point where its light would be worked out: dry.py zone..."""
import sys, runpy, time, traceback; sys.path.insert(0, '/home/claude/redacted/v3/build'); import lib.scene as S
def fin(s, *a, **k): print(f"   {s.name}: {sum(len(p.F) for p in s.parts)} tris in {len(s.parts)} parts, {sum(map(len, s.inst.values()))} props of {len(s.kinds)} kinds")
S.Scene.finish = fin
for z in sys.argv[1:]:
    t = time.time(); sys.argv = [z]
    try: runpy.run_path(f'/home/claude/redacted/v3/build/zones/{z}.py', run_name='__main__')
    except SystemExit as e: print('exit', e)
    except Exception: traceback.print_exc(limit=-3)
    print(z, round(time.time() - t, 1), 's')
