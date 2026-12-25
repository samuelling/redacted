"""The text on a wall, as a museum prints it: where one is, what the work is called, what it is made of, what there is to know."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/opentype/inter/'; INK, SOFT, WHITE = (24, 24, 24), (96, 96, 96), (250, 250, 248)
def wrap(d, s, f, w):
    out = []
    for para in s.split('\n'):
        line = ''
        for word in para.split():
            if d.textlength((line + ' ' + word).strip(), font=f) > w: out.append(line); line = word
            else: line = (line + ' ' + word).strip()
        out.append(line)
    return out
def panel(sc, name, w, h, place, title, made, body, last='', side=1024, top=None):
    """w, h: metres. Written to data/<zone>/<name>.webp, and half as large for phones."""
    S = side; H = round(S * h / w); im = Image.new('RGB', (S, H), WHITE); d = ImageDraw.Draw(im); m = round(S * .075); W = S - 2 * m; f = lambda n, k: ImageFont.truetype(F + n + '.otf', round(S * k)); y = top if top is not None else round(S * .12)
    def put(s, font, gap, ink=INK):
        nonlocal y
        for l in wrap(d, s, font, W): d.text((m, y), l, fill=ink, font=font); y += round(font.size * gap)
    put(place, f('InterDisplay-Medium', .033), 1.3, SOFT); y += round(S * .018); put(title, f('InterDisplay-SemiBold', .100), 1.08); y += round(S * .030); put(made, f('Inter-Regular', .033), 1.42, SOFT); y += round(S * .062)
    for p in body: put(p, f('Inter-Regular', .0425), 1.42); y += round(S * .030)
    if last: y += round(S * .012); put(last, f('Inter-Medium', .0425), 1.42)
    assert y < H - m * .5, f'{name}: the text is too long by {y - H + m // 2} px'; sc.out.mkdir(parents=True, exist_ok=True); im.save(sc.out / f'{name}.webp', quality=90, method=6); im.resize((S // 2, H // 2), Image.LANCZOS).save(sc.out / f'{name}_s.webp', quality=88, method=6); return y

def captions(sc, name, rows, w, h, side=1024):
    """Small lines of lettering for a wall, one under the other on one picture: (what, how many)."""
    S = side; H = round(S * h / w); im = Image.new('RGB', (S, H * len(rows)), WHITE); d = ImageDraw.Draw(im); a, b = ImageFont.truetype(F + 'InterDisplay-SemiBold.otf', round(H * .46)), ImageFont.truetype(F + 'Inter-Regular.otf', round(H * .40))
    for i, (t, n) in enumerate(rows): y = i * H + H * .52; d.text((S * .02, y), t, fill=INK, font=a, anchor='lm'); d.text((S * .02 + d.textlength(t, font=a) + S * .045, y + H * .02), n, fill=SOFT, font=b, anchor='lm')
    sc.out.mkdir(parents=True, exist_ok=True); im.save(sc.out / f'{name}.webp', quality=92, method=6); im.resize((S // 2, H * len(rows) // 2), Image.LANCZOS).save(sc.out / f'{name}_s.webp', quality=90, method=6)
