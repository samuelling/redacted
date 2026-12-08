"""Walkability of every room, from the installed blend: python -I reach.py -- V2OUT [room ...]  (rooms named get an ASCII map)"""
import bpy, sys, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; show = argv[1:]
bpy.ops.wm.open_mainfile(filepath=OUT + '/state_floor_works.blend'); plan = json.load(open(OUT + '/plan.json'))
R = .3; DYN = {'chandelier', 'figure in white, hung by a rope', 'curtain panel', 'garment', 'EXIT sign', 'telephone', 'page', 'pillow', 'pair of shoes', 'office chair', 'waste bin', 'bucket', 'dehumidifier', 'backpack', 'duffel bag'}; SKIP = {'floor', 'page', 'mask', 'security_cam', 'sign', 'sundial'}
def in_poly(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        xi, yi = P[i]; xj, yj = P[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
def edge(P, x, y):
    d = 1e9; j = len(P) - 1
    for i in range(len(P)):
        ax, ay = P[j]; bx, by = P[i]; ux, uy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy))); d = min(d, math.hypot(x - ax - t * ux, y - ay - t * uy)); j = i
    return d
solids = {}
for room in plan['rooms']:
    rc = bpy.data.collections.get(room)
    if not rc: continue
    fz = plan['rooms'][room].get('z', 0) or 0; L = solids.setdefault(room, [])
    for wc in rc.children:
        if not wc.name.startswith('work_'): continue
        for ob in wc.objects:
            if ob.type != 'MESH' or ob.hide_render or 'kind' not in ob or ob.get('hang'): continue
            k = ob['kind']
            if k in SKIP or k in DYN or (k == 'cage' and wc.get('title') == 'Kept') or wc.name == 'work_east_room_sofa': continue
            cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; x0 = min(c.x for c in cs); x1 = max(c.x for c in cs); y0 = min(c.y for c in cs); y1 = max(c.y for c in cs); z0 = min(c.z for c in cs); z1 = max(c.z for c in cs)
            if z0 >= fz + 1.7: continue
            big = max(x1 - x0, y1 - y0); small = min(x1 - x0, y1 - y0); tall = z1 - max(fz, z0)
            if (big > .95 and tall > .45) or (small > .27 and tall > .7): L.append((x0 - R * .45, x1 + R * .45, y0 - R * .45, y1 + R * .45))
cols = plan.get('columns', [])
res = []
for room, r in plan['rooms'].items():
    if room == 'grounds' or 'outline' not in r: continue
    P = r['outline']; xs = [p[0] for p in P]; ys = [p[1] for p in P]; x0, y0 = min(xs), min(ys); nx = math.ceil((max(xs) - x0) / .25); ny = math.ceil((max(ys) - y0) / .25); ok = [[0] * nx for _ in range(ny)]; inside = free = 0; S = solids.get(room, [])
    for j in range(ny):
        for i in range(nx):
            x = x0 + (i + .5) * .25; y = y0 + (j + .5) * .25
            if not in_poly(P, x, y): continue
            inside += 1
            if edge(P, x, y) < R or any(a < x < b and c < y < d for a, b, c, d in S) or any(c[3] == room and math.hypot(x - c[0], y - c[1]) < c[2] + R for c in cols): continue
            ok[j][i] = 1; free += 1
    seen = [[0] * nx for _ in range(ny)]; q = []
    for d in plan['doors']:
        if d.get('a') != room and d.get('b') != room: continue
        best = None; bd = 2.0
        for j in range(ny):
            for i in range(nx):
                if ok[j][i]:
                    dd = math.hypot(x0 + (i + .5) * .25 - d['x'], y0 + (j + .5) * .25 - d['y'])
                    if dd < bd: bd = dd; best = (i, j)
        if best and not seen[best[1]][best[0]]: seen[best[1]][best[0]] = 1; q.append(best)
    reach = 0
    while q:
        i, j = q.pop(); reach += 1
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < nx and 0 <= b < ny and ok[b][a] and not seen[b][a]: seen[b][a] = 1; q.append((a, b))
    res.append((reach / max(1, inside), room, inside, free, reach))
    if room in show:
        print(f'--- {room}  x {x0:.1f}..{max(xs):.1f}  y {y0:.1f}..{max(ys):.1f}  doors', [(round(d['x'], 1), round(d['y'], 1)) for d in plan['doors'] if d.get('a') == room or d.get('b') == room])
        for j in range(ny - 1, -1, -1): print(''.join('o' if seen[j][i] else '.' if ok[j][i] else '#' for i in range(nx)))
for f, room, inside, free, reach in sorted(res): print(f'REACH {room:16s} free {free / inside:4.0%}  reachable {f:4.0%}  of free {reach / max(1, free):4.0%}')
