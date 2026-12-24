"""Surfaces: scans from Poly Haven and ambientCG (both CC0), reworked into two small images each.
    python3 textures.py CACHE OUT [name...]  writes OUT/{1k,512}/<name>_a.webp (colour) and _n.webp (normal x, normal y, roughness)
Some are made neutral so a room can tint them; the mean colour of each goes to OUT/means.json for the light baker."""
import json, sys, urllib.request, pathlib
import cv2, numpy as np
CACHE, OUT = map(pathlib.Path, sys.argv[1:3])
# name: (scan, what to do to its colour)   neutral = grey it, keep its light and dark; gain = contrast of that
T = dict(
    marble=('acg:Marble012', {}), pinkmarble=('acg:Marble020', {}), blackmarble=('acg:Marble016', {}), plaster=('white_plaster_02', dict(neutral=1, gain=.6, level=.86)), stucco=('white_stucco', dict(neutral=1, gain=.8, level=.8)),
    parquet=('herringbone_parquet', {}), parquet2=('diagonal_parquet', {}), damask=('floral_jacquard', dict(neutral=1, gain=1.5, level=.6)), jacquard=('quatrefoil_jacquard_fabric', dict(neutral=1, gain=1.4, level=.6)),
    velvet=('velour_velvet', dict(neutral=1, gain=1.2, level=.6)), wool=('poly_wool_herringbone', dict(neutral=1, gain=1.2, level=.6)), shag=('curly_teddy_natural', dict(neutral=1, gain=1.6, level=.62)), carpet=('dirty_carpet', dict(neutral=1, gain=.9, level=.62)),
    linen=('rough_linen', dict(neutral=1, gain=1.0, level=.8)), poplin=('stretch_poplin', dict(neutral=1, gain=1.0, level=.84)), terry=('terry_cloth', dict(neutral=1, gain=1.0, level=.84)), fleece=('polar_fleece', dict(neutral=1, gain=1.2, level=.62)),
    leather=('leather_white', dict(neutral=1, gain=1.2, level=.72)), denim=('denim_fabric', {}),
    concrete=('concrete_floor_02', {}), concrete2=('brushed_concrete', {}), asphalt=('asphalt_02', {}), grass=('leafy_grass', {}), gravel=('gravel_road', {}), slabs=('concrete_pavers', {}), linoleum=('old_linoleum_flooring_01', dict(neutral=1, gain=.8, level=.7)),
    mahogany=('sapele_veneer', {}), walnut=('black_walnut_veneer_01', {}), oak=('wood_table', {}), plywood=('plywood', {}), planks=('wood_planks', {}), rust=('rusty_metal_02', {}), metal=('metal_plate', dict(neutral=1, gain=1.0, level=.6)), tiles=('long_white_tiles', {}), brick=('painted_brick', dict(neutral=1, gain=1.0, level=.8)), bark=('bark_brown_02', {}), soil=('brown_mud_leaves_01', {}), mud=('brown_mud_03', {}), tracks=('aerial_mud_1', {}),
    rubble=('rubble', {}), debris=('concrete_debris', {}), palmbark=('palm_tree_bark', {}), sacking=('hessian_230', {}), oldplaster=('worn_cracked_plaster', dict(neutral=1, gain=1.0, level=.74)),
)
if sys.argv[3:]: T = {k: v for k, v in T.items() if k in sys.argv[3:]}
def acg(scan):
    import io, zipfile
    f = CACHE / f'{scan}_1K.zip'
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://ambientcg.com/get?file={scan}_1K-JPG.zip', headers={'User-Agent': 'redacted-build'}), timeout=120).read())
    z = zipfile.ZipFile(io.BytesIO(f.read_bytes())); rd = lambda k: next((cv2.imdecode(np.frombuffer(z.read(n), np.uint8), 1) for n in z.namelist() if n.endswith(k + '.jpg')), None)
    return rd('_Color'), rd('_NormalGL'), rd('_Roughness')
def get(scan, kind, res='1k'):
    f = CACHE / f'{scan}_{kind}_{res}.jpg'
    if not f.exists():
        for u in (f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{res}/{scan}/{scan}_{kind}_{res}.jpg',):
            try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'redacted-build'}), timeout=60).read()); break
            except Exception as e: err = e
        else: return None
    return cv2.imread(str(f))
means = {}
for name, (scan, o) in T.items():
    a = None
    if scan.startswith('acg:'):
        a, n, q = acg(scan[4:]); r = None; rr = q[:, :, 0] if q is not None else np.full(a.shape[:2], 40, np.uint8)
    for k in ('diff', 'col_01', 'col_1', 'coll1', 'diff_png'):
        if a is None: a = get(scan, k)
    if not scan.startswith('acg:'): n = get(scan, 'nor_gl'); r = get(scan, 'arm'); rr = r[:, :, 1] if r is not None else None
    if rr is None: q = get(scan, 'rough'); rr = q[:, :, 0] if q is not None else np.full(a.shape[:2] if a is not None else (1024, 1024), 160, np.uint8)
    if a is None or n is None: print('MISSING', name, scan, a is None, n is None); continue
    ao = r[:, :, 2].astype(np.float32) / 255 if r is not None else 1
    f = a.astype(np.float32) / 255
    if o.get('neutral'):
        g = f @ np.array([.114, .587, .299], np.float32); lo = cv2.GaussianBlur(g, (0, 0), 90, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); g = o['level'] + (g - (lo * .5 + g.mean() * .5)) * o['gain']; f = np.repeat(np.clip(g, .02, .98)[:, :, None], 3, 2)
    f = f * (np.asarray(ao)[..., None] ** .5 if np.ndim(ao) else 1); a8 = (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8); means[name] = [float(v) for v in ((f.reshape(-1, 3)[:, ::-1]) ** 2.2).mean(0)]
    n8 = np.dstack([rr, n[:, :, 1], n[:, :, 2]])          # stored BGR: blue = roughness, green = normal y, red = normal x
    for d, s in (('1k', 1024), ('512', 512)):
        (OUT / d).mkdir(parents=True, exist_ok=True); cv2.imwrite(str(OUT / d / f'{name}_a.webp'), cv2.resize(a8, (s, s), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80]); cv2.imwrite(str(OUT / d / f'{name}_n.webp'), cv2.resize(n8, (s, s), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 84])
if sys.argv[3:]: means = {**json.load(open(OUT / 'means.json')), **means}
json.dump({k: [round(x, 4) for x in v] for k, v in means.items()}, open(OUT / 'means.json', 'w')); print(len(means), 'surfaces')
