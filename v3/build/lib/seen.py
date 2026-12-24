"""Which of many things can be seen from where a visitor can stand (bake/seen.cpp)."""
import struct, subprocess, numpy as np
from .drawn import WORK, scratch
def seen(meshes, k, p, q, eyes, boxes=(), rays=200000):
    a, b = scratch('tmp_seen.bin'), scratch('tmp_seen.out'); f = open(a, 'wb'); eyes = np.asarray(eyes, '<f4'); f.write(struct.pack('<5I', len(meshes), len(k), len(eyes), rays, len(boxes)))
    for m in meshes: f.write(struct.pack('<2I', len(m.V), len(m.F))); f.write(m.V.astype('<f4').tobytes()); f.write(m.F.astype('<u4').tobytes())
    r = np.zeros(len(k), np.dtype([('k', '<u4'), ('p', '<f4', 3), ('q', '<f4', 4)])); r['k'], r['p'], r['q'] = k, p, q; f.write(r.tobytes()); f.write(eyes.tobytes()); f.write(np.asarray(boxes, '<f4').tobytes()); f.close(); print(subprocess.run([str(WORK / 'bake/seen'), str(a), str(b)], check=True, capture_output=True, text=True).stdout.strip()); a.unlink(); return np.fromfile(b, '<u4')
