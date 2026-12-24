"""Where each finished document lies in out/*.bin: index.pkl holds (number, flag, length, file, place), the longer one where a number came twice."""
import struct, glob, pickle, pathlib, re
W = pathlib.Path('/home/claude/work/full')
def index():
    I = []
    for f in sorted(glob.glob(str(W / 'out/*.bin'))):
        b = open(f, 'rb').read(); p = 0
        while p < len(b): n, k, m = struct.unpack_from('<IBI', b, p); p += 9; I.append((n, k, m, f, p)); p += m
    return I
def text(e): f = open(e[3], 'rb'); f.seek(e[4]); return f.read(e[2]).decode('utf-8', 'replace')
show = lambda s: re.sub('~([a-z])', lambda m: '█' * max(2, (ord(m.group(1)) - 96) // 2), s).replace('\v', '\n    ').replace('\f', '\n    --page--\n    ')          # to look at one
if __name__ == '__main__':
    I = index(); I.sort(key=lambda e: (e[0], -e[2])); D = {}
    for e in I: D.setdefault(e[0], e)
    pickle.dump(list(D.values()), open(W / 'index.pkl', 'wb')); print(len(I), 'documents,', len(D), 'numbers')
