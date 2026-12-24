"""Creases: how much of the open each corner of a thing sees past itself (bake/selfao.cpp)."""
import struct, subprocess, numpy as np
from .drawn import WORK, scratch
def selfao(parts, share=.55, rays=96):
    """Darkens the coloured shapes and gives the ones with a picture .SAO."""
    a, b = scratch('tmp_ao.bin'), scratch('tmp_ao.out'); f = open(a, 'wb'); f.write(struct.pack('<I', len(parts)))
    for p in parts: f.write(struct.pack('<2If', len(p.V), len(p.F), max(.05, share * float(np.ptp(p.V, axis=0).max())))); f.write(p.V.astype('<f4').tobytes()); f.write(p.N.astype('<f4').tobytes()); f.write(p.F.astype('<u4').tobytes())
    f.close(); subprocess.run([str(WORK / 'bake/selfao'), str(a), str(b), str(rays)], check=True); r = np.fromfile(b, np.uint8); o = 0
    for p in parts:
        q = r[o:o + len(p.V)]; o += len(p.V)
        if getattr(p, 'COL', None) is not None: p.COL = np.clip(np.round(p.COL * np.sqrt(q / 255)[:, None]), 0, 255).astype(np.uint8)
        else: p.SAO = q.copy()
    a.unlink(); b.unlink(); return r
