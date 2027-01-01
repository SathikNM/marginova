"""Writes Brand.gs: the logo and the fonts for the PDF of the ambassador agreement. Needs fonttools and brotli.
Run from the site folder: python3 _build/admin/brand.py"""
import base64, io, json, re, zlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset

svg = open('assets/img/logo-slogan-on-blue.svg').read()
svg = re.sub(r'<metadata.*?</metadata>', '', svg, flags=re.S)
num = lambda n: ('%.1f' % n).rstrip('0').rstrip('.') if abs(n) >= .05 else '0'
def ops(d, dx, dy):
    out, x, y, sx, sy = [], 0, 0, 0, 0
    for c, a in re.findall(r'([MLHVQZ])([^MLHVQZ]*)', d):
        n = [float(v) for v in re.findall(r'-?[\d.]+', a)]
        if c == 'Z': out.append('h'); x, y = sx, sy; continue
        step = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4}[c]
        for i in range(0, len(n), step):
            p = n[i:i + step]
            if c == 'Q':
                a1, b1, x2, y2 = p; k = [x + 2 / 3 * (a1 - x), y + 2 / 3 * (b1 - y), x2 + 2 / 3 * (a1 - x2), y2 + 2 / 3 * (b1 - y2), x2, y2]
                out.append(' '.join(num(v + (dy if j % 2 else dx)) for j, v in enumerate(k)) + ' c'); x, y = x2, y2; continue
            x, y = (p[0], y) if c == 'H' else (x, p[0]) if c == 'V' else p
            if c == 'M' and i == 0: sx, sy = x, y
            out.append(f"{num(x + dx)} {num(y + dy)} {'m' if c == 'M' and i == 0 else 'l'}")
    return ' '.join(out) + ' f'
logo = []
for part in re.split(r'(?=<g )|(?<=</g>)', svg):
    g = re.match(r'<g transform="translate\((\S+?),(\S+?)\)"', part); gx, gy = (float(g[1]), float(g[2])) if g else (0, 0)
    for tag in re.findall(r'<path[^>]*>', part):
        t = re.search(r'translate\((\S+?),(\S+?)\)', tag); c = re.search(r'fill="#(\w{6})"', tag)[1]
        logo.append(' '.join(num2 for num2 in ['%.3g' % (int(c[i:i + 2], 16) / 255) for i in (0, 2, 4)]) + ' rg ' + ops(re.search(r' d="([^"]+)"', tag)[1], gx + (float(t[1]) if t else 0), gy + (float(t[2]) if t else 0)))

codes = [bytes([i]).decode('cp1252', 'ignore') or ' ' for i in range(32, 256)]
def font(file, weight, name):
    f = instantiateVariableFont(TTFont(f'assets/fonts/{file}.woff2'), {'wght': weight}); f.flavor = None
    o = subset.Options(); o.layout_features = []; o.hinting = False; o.name_IDs = [0, 13, 14]; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in codes]); s.subset(f)
    cmap, h, k = f.getBestCmap(), f['hmtx'], 1000 / f['head'].unitsPerEm
    b = io.BytesIO(); f.save(b); raw = b.getvalue(); head = f['head']
    return {'name': name, 'size': len(raw), 'wide': [round(h[cmap[ord(c)]][0] * k) if ord(c) in cmap else round(h['.notdef'][0] * k) for c in codes],
            'box': [round(v * k) for v in (head.xMin, head.yMin, head.xMax, head.yMax)], 'up': round(f['hhea'].ascent * k), 'down': round(f['hhea'].descent * k),
            'data': base64.a85encode(zlib.compress(raw, 9)).decode() + '~>'}
fonts = {'n': font('figtree', 400, 'MNVAAA+Figtree-Regular'), 'b': font('figtree', 700, 'MNVAAB+Figtree-Bold'), 'h': font('outfit', 600, 'MNVAAC+Outfit-SemiBold')}
with open('_build/admin/Brand.gs', 'w') as f:
    f.write('/* The logo and the fonts (Figtree and Outfit, SIL Open Font License) for the agreement PDF. Made by _build/admin/brand.py. Do not edit. */\n')
    f.write('var PDF_LOGO = ' + json.dumps('\n'.join(logo)) + ';\nvar PDF_FONTS = ' + json.dumps(fonts, separators=(',', ':')) + ';\n')
