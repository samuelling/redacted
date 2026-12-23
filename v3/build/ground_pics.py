"""Pictures for the Ground Floor: the photographs on two sheets, thirty-two message slips, the wallpaper."""
import json, math, pathlib, sys; import cv2, numpy as np, cairocffi as cairo
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / 'v3/data/ground'; OUT.mkdir(parents=True, exist_ok=True); W = pathlib.Path('/home/claude/work/ground'); rng = np.random.default_rng(647)
def save(n, a, q=82): cv2.imwrite(str(OUT / f'{n}.webp'), a, [cv2.IMWRITE_WEBP_QUALITY, q]); h, w = a.shape[:2]; cv2.imwrite(str(OUT / f'{n}_s.webp'), cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, q])
def photos():
    F = json.load(open(ROOT / 'v2/data/hang.json'))['frames']; P = []; LONG = 262; A = [(1.5, 'a'), (1 / 1.5, 'b'), (1.19, 'c'), (1 / 1.24, 'd')]
    for f in F:
        a = cv2.imread(str(ROOT / f"v2/data/hang/{f['f']}.jpg")); h, w = a.shape[:2]; r, k = min(A, key=lambda q: abs(math.log(q[0] / (w / h)))); cw, ch = (w, w / r) if w / h < r else (h * r, h); x0, y0 = int((w - cw) / 2), int((h - ch) / 2); a = a[y0:y0 + int(ch), x0:x0 + int(cw)]; tw, th = (LONG, round(LONG / r)) if r > 1 else (round(LONG * r), LONG); P.append((f['f'], f['ds'].replace('DataSet', ''), k, cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA)))
    S = 4096; sheets = [np.zeros((S, S, 3), np.uint8)]; x = y = sh = rowh = 0; out = {}
    for i in sorted(range(len(P)), key=lambda i: (-P[i][3].shape[0], i)):
        f, ds, k, a = P[i]; h, w = a.shape[:2]; pad = 4
        if x + w + pad > S: x = 0; y += rowh; rowh = 0
        if y + h + pad > S: sheets.append(np.zeros((S, S, 3), np.uint8)); sh += 1; x = y = rowh = 0
        sheets[sh][y:y + h + pad, x:x + w + pad] = cv2.copyMakeBorder(a, 2, 2, 2, 2, cv2.BORDER_REPLICATE); out[f] = dict(ds=ds, k=k, s=sh, r=[(x + 2.5) / S, (y + 2.5) / S, (w - 1) / S, (h - 1) / S]); x += w + pad; rowh = max(rowh, h + pad)
    print(len(P), 'photographs on', len(sheets), 'sheets'); [save(f'photos{i}', a, 80) for i, a in enumerate(sheets)]; json.dump(out, open(W / 'photos.json', 'w'))
def slips():
    CW, CH, NX, NY = 256, 330, 8, 4; SF = cairo.ImageSurface(cairo.FORMAT_RGB24, CW * NX, CH * NY); X = cairo.Context(SF); INK = [(.10, .12, .34), (.08, .08, .09), (.12, .16, .42), (.30, .06, .08), (.25, .25, .27)]; HELV = ('Helvetica', 'Nimbus Sans', 'Arial', 'sans-serif')
    def text(x, y, s, size, bold=False, c=(.32, .10, .16)): X.select_font_face('Nimbus Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); X.set_font_size(size); X.set_source_rgb(*c); X.move_to(x, y); X.show_text(s)
    def hand(x, y, w, r, c, k=1.0):                              # writing that says nothing
        X.set_source_rgba(*c, .92); X.set_line_width(1.5 * k); X.set_line_cap(cairo.LINE_CAP_ROUND); X.new_path(); q = x; X.move_to(q, y); n = 0
        while q < x + w:
            s = r.uniform(3.0, 5.4) * k; up = r.choice([3.5, 4.5, 9.5, 5, 4]) * k * r.uniform(.85, 1.15); dn = r.choice([0, 0, 0, 5]) * k; X.curve_to(q + s * .2, y - up, q + s * .9, y - up * r.uniform(.6, 1.1), q + s * .7, y + dn); X.curve_to(q + s * .7, y + dn * .4, q + s, y + 1, q + s * 1.2, y - r.uniform(0, 2)); q += s * 1.2; n += 1
            if n > r.integers(3, 9): q += r.uniform(4, 8) * k; X.move_to(q, y + r.normal(0, .6)); n = 0
        X.stroke()
    def bar(x, y, w, h=13): X.set_source_rgb(0, 0, 0); X.rectangle(x, y - h * .78, w, h); X.fill()
    for i in range(NX * NY):
        r = np.random.default_rng(900 + i); X.save(); X.translate((i % NX) * CW, (i // NX) * CH); X.rectangle(0, 0, CW, CH); X.clip(); p = [(.975, .70, .755), (.96, .665, .73), (.985, .735, .775), (.95, .69, .70), (.98, .72, .80)][int(r.integers(5))]; X.set_source_rgb(*p); X.paint(); L = (.40, .12, .20); ink = INK[int(r.integers(5))]
        text(CW / 2 - 92, 27, 'WHILE YOU WERE OUT', 16.2, True, L); X.set_source_rgb(*L); X.set_line_width(1.1)
        def rule(x0, x1, y): X.set_source_rgb(*L); X.set_line_width(.9); X.move_to(x0, y); X.line_to(x1, y); X.stroke()
        text(12, 50, 'TO', 9, True); rule(30, 244, 52); bar(40, 48, r.uniform(80, 150)); text(12, 70, 'DATE', 8, True); rule(38, 120, 72); hand(46, 68, 50, r, ink); text(128, 70, 'TIME', 8, True); rule(152, 244, 72); hand(160, 68, 42, r, ink); text(12, 94, 'M', 13, True); rule(28, 244, 96); bar(36, 91, r.uniform(110, 190), 15); text(12, 114, 'OF', 8, True); rule(30, 244, 116); (bar(38, 112, r.uniform(60, 150)) if r.random() < .6 else hand(38, 112, r.uniform(50, 120), r, ink)); text(12, 134, 'PHONE', 8, True); rule(44, 244, 136); bar(54, 132, r.uniform(90, 160))
        X.set_source_rgb(*L); X.set_line_width(1); X.rectangle(12, 144, 232, 62); X.stroke(); X.move_to(128, 144); X.line_to(128, 206); X.stroke(); lab = [('TELEPHONED', 'PLEASE CALL'), ('CAME TO SEE YOU', 'WILL CALL AGAIN'), ('RETURNED YOUR CALL', 'URGENT')]
        for j, (a, b) in enumerate(lab):
            yy = 157 + j * 20.5; text(17, yy, a, 7.6, True); text(133, yy, b, 7.6, True); X.set_source_rgb(*L); X.rectangle(111, yy - 9, 12, 12); X.rectangle(227, yy - 9, 12, 12); X.stroke(); j < 2 and rule(12, 244, 144 + (j + 1) * 20.6)
            for xx, pr in ((111, .75 if j == 0 else .25), (227, .6 if j != 2 else .3)):
                if r.random() < pr: X.set_source_rgb(*ink); X.set_line_width(1.8); X.move_to(xx - 1, yy - 4); X.line_to(xx + 4, yy + 3); X.line_to(xx + 14, yy - 13); X.stroke()
        text(12, 222, 'MESSAGE', 8, True); n = int(r.integers(1, 5))
        for j in range(5):
            yy = 240 + j * 16.5; rule(12, 244, yy + 2)
            if j < n:
                x = 16
                while x < 226: w = min(r.uniform(24, 90), 236 - x); (bar(x, yy - 1, w) if r.random() < .55 else hand(x, yy - 1, w, r, ink)); x += w + 7
        text(12, 325, 'OPERATOR', 7, True); hand(60, 324, 34, r, ink); X.restore()
    SF.flush(); a = np.frombuffer(SF.get_data(), np.uint8).reshape(CH * NY, CW * NX, 4)[:, :, :3].copy(); save('slips', a, 88); cv2.imwrite(str(W / 'slips.png'), a); print('slips')
w = sys.argv[1:] or ['photos', 'slips', 'zuber']
if 'photos' in w: photos()
if 'slips' in w: slips()
if 'zuber' in w: a = cv2.imread(str(W / 'zuber.png')); save('zuber', a, 84); print('paper')
import os; print({f.name: round(f.stat().st_size / 1e6, 2) for f in sorted(OUT.iterdir())})
