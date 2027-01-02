"""The workshop behind the 50 sample report packs.

Each pack is a function in packs_*.py. It writes an Excel file with live formulas, yields, and gets the
calculated values back. Every figure in its pages is read from those values, so pack and Excel file agree.
References inside formulas: [key] the same row or month, [key@-1] the one before, [key#0] the first one,
[key:] the whole range, [key:..] from the first one to this one, [key:-2..] the last three, [key_t] the total, [key!0] the name of the first row.
tojs.py turns this file and the packs into JavaScript for the website. Read its first lines before you change words.
"""
import html, math, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.chart.series import SeriesLabel, StrRef
from openpyxl.worksheet.properties import PageSetupProperties

BLUE, ICE, GOLD, INK, SOFT, LINE, GOOD, BAD, GREY = '#2158D9', '#A9BDEB', '#F0AE1B', '#0E1B3D', '#46527A', '#DCE4F6', '#12805C', '#C2373B', '#C6CCDC'
TEAL, VIO, AMB = '#0E9AA7', '#8A4FD3', '#D99A0B'
CAT = [BLUE, AMB, TEAL, VIO, '#7B88A8']
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
esc = html.escape
PACKS = []
WORDS = 200   # rows on the sheet Words
def pack(slug, name, group, company, sector, period, unit, question, line, art, home=''):
    def deco(f):
        PACKS.append(dict(slug=slug, name=name, group=group, company=company, sector=sector, period=period, unit=unit, question=question, line=line, art=art, fn=f)); return f
    return deco

def title(sample, other=''): return sample
def live(words): return words
own = title   # the other value can be missing: own('x') is empty for other numbers
def note_(s): return s

# ---------- numbers in words ----------
def rnd(v, d=0):
    q = 10 ** d; return math.floor(abs(v) * q + .5 + 1e-9) / q * (1 if v >= 0 else -1)
def n(v, d=0):
    v = rnd(v, d); return ('−' if v < 0 else '') + f'{abs(v):,.{d}f}'
def sg(v, d=0): return ('+' if rnd(v, d) > 0 else '') + n(v, d)
def p(v, d=1): return n(100 * v, d) + '%'
def sp(v, d=1): return sg(100 * v, d) + '%'
def x(v, d=2): return n(v, d) + 'x'
def a(v, d=0): return n(abs(v), d)
FX = {'n': '#,##0;(#,##0);"-"', 'n1': '#,##0.0;(#,##0.0);"-"', 'n2': '#,##0.00;(#,##0.00);"-"', 'n3': '0.000', 'p': '0.0%;-0.0%;0.0%', 'p0': '0%', 'x': '0.00"x"', 'x1': '0.0"x"', 'e': '+#,##0;-#,##0;0', 'e1': '+#,##0.0;-#,##0.0;0.0', 'ep': '+0.0%;-0.0%;0.0%', 'u': '+#,##0;-#,##0;0', 't': '@', 'y': '0'}
def show(v, f):
    if v is None or v == '': return ''
    if isinstance(v, str): return v
    return {'n': n, 'n1': lambda v: n(v, 1), 'n2': lambda v: n(v, 2), 'n3': lambda v: n(v, 3), 'p': p, 'p0': lambda v: p(v, 0), 'x': x, 'x1': lambda v: x(v, 1), 'e': sg, 'u': sg, 'e1': lambda v: sg(v, 1), 'ep': sp, 't': str, 'y': lambda v: str(int(v))}[f](v)

def ud(v, d=0): return f'up {a(v, d)}' if rnd(v, d) > 0 else f'down {a(v, d)}' if rnd(v, d) < 0 else 'unchanged'
def udp(v, d=1): return f'up {p(abs(v), d)}' if rnd(100 * v, d) > 0 else f'down {p(abs(v), d)}' if rnd(100 * v, d) < 0 else 'unchanged'
def over(v, d=0, what='budget'): return f'{a(v, d)} over {what}' if rnd(v, d) > 0 else f'{a(v, d)} under {what}' if rnd(v, d) < 0 else f'on {what}'
def most(names, v): return names[v.index(max(v))]
def least(names, v): return names[v.index(min(v))]
def lst(q): return 'none' if not q else q[0] if len(q) == 1 else ', '.join(q[:-1]) + ' and ' + q[-1]
def pl(k, one, many): return f'{n(k)} {one if k == 1 else many}'

# ---------- the Excel file ----------
F = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k)
fill = lambda c: PatternFill('solid', fgColor=c)
thin, mid = Side(style='thin', color='DCE4F6'), Side(style='thin', color='8A97BC')
class Vec:
    def __init__(s, sheet, r, c, cnt, across, label, fmt, style, cats): s.sheet, s.r, s.c, s.cnt, s.across, s.label, s.fmt, s.style, s.cats = sheet, r, c, cnt, across, label, fmt, style, cats
    def nm(s, i): return (f'$B${s.r}' if s.across else f'$B${s.r + i}')
    def at(s, i, ab=False):
        i = max(0, min(s.cnt - 1, i)); r, c = (s.r, s.c + i) if s.across else (s.r + i, s.c); return f'${L(c)}${r}' if ab else f'{L(c)}{r}'
class Sheet:
    def __init__(s, b, name, note):
        s.b, s.name = b, name; s.ws = b.wb.create_sheet(name); s.ws.sheet_view.showGridLines = False; s.r = 1; s.w = {}
        s.ws['B1'] = name; s.ws['B1'].font = F(size=16, bold=True, color='12398F'); s.ws['B2'] = note; s.ws['B2'].font = F(color='46527A'); s.r = 4; s.ws.column_dimensions['A'].width = 2.5; s.ws.sheet_properties.tabColor = b.tab
        s.ws.page_setup.orientation = 'landscape'; s.ws.page_setup.fitToHeight = 0; s.ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    def put(s, r, c, v, fmt='n', i=None, style='', bold=False):
        cell = s.ws.cell(r, c); inp = not (isinstance(v, str) and v.startswith('='))
        cell.value = v if inp else s.b.resolve(v, s.name, i)
        cell.number_format = FX[fmt]; num = not isinstance(v, str) or not inp
        cell.font = F(bold=bold or 's' in style or 'k' in style, color='0000FF' if inp and num else '008000' if not inp and '!' in cell.value else '000000')
        cell.alignment = Alignment(horizontal='right' if num else 'left', vertical='top', wrap_text=isinstance(v, str) and inp and len(v) > 26)
        cell.border = Border(bottom=mid if 's' in style else thin)
        if inp and (num or v): cell.fill = fill('FFFBEA')
        if 'k' in style: cell.fill = fill('E9EFFD')
        s.w[c] = max(s.w.get(c, 10), min(34, len(str(v)) + 2 if inp else 10)); return cell
    def head(s, r, c, v, left=False):
        k = s.ws.cell(r, c, v); k.font = F(bold=True, color='FFFFFF'); k.fill = fill('12398F'); k.alignment = Alignment(horizontal='left' if left else 'right', wrap_text=True, vertical='center'); s.w[c] = max(s.w.get(c, 10), min(16, len(str(v)) + 2))
    def named(s, r, c, v, kind):
        """The first time a name appears, it can be changed. Every later copy is a formula that reads it."""
        k = s.ws.cell(r, c); at = s.b.names.get(kind)
        if at is None: s.b.names[kind] = (s.name, f'${L(c)}${r}')
        else: k.value = '=' + ('' if at[0] == s.name else f"'{at[0]}'!") + at[1]
    def title(s, t):
        k = s.ws.cell(s.r, 2, t); k.font = F(size=12, bold=True, color='2158D9'); s.r += 1
    def lab(s, r, v, style=''):
        k = s.ws.cell(r, 2, v); k.font = F(bold='s' in style or 'k' in style, color='46527A' if 'm' in style else '000000'); k.border = Border(bottom=mid if 's' in style else thin); k.alignment = Alignment(wrap_text=True, vertical='top')
        if 'k' in style: k.fill = fill('E9EFFD')
        s.w[2] = max(s.w.get(2, 20), min(46, len(v) + 2))
    def inputs(s, title, rows, free=False):
        """rows: (key, label, value or formula, format, note). free: the visitor can change the names"""
        s.title(title)
        for row in rows:
            key, label, v, fmt, note = (list(row) + ['n', ''][len(row) - 3:])[:5] if len(row) < 5 else row
            s.b.reg[key] = Vec(s.name, s.r, 3, 1, True, label, fmt, '', None); s.lab(s.r, label); s.put(s.r, 3, v, fmt)
            if free: s.named(s.r, 2, label, ('row', label))
            if note: k = s.ws.cell(s.r, 4, note); k.font = F(italic=True, color='46527A')
            s.r += 1
        s.r += 1
    def across(s, title, heads, rows, tot='Total'):
        """rows: (key, label, values or formula or (first, rest), format, style, total). Time runs to the right."""
        s.title(title); h = s.r; s.head(h, 2, '', True); cnt = len(heads); hast = any(len(r) > 5 and r[5] for r in rows)
        for i, q in enumerate(heads): s.head(h, 3 + i, q); s.named(h, 3 + i, q, ('head', tuple(heads), i))
        if hast: s.head(h, 3 + cnt, tot)
        for j, row in enumerate(rows): s._reg(row, h + 1 + j, 3, cnt, True, heads)
        for j, row in enumerate(rows):
            key, label, spec, fmt, style, t = (list(row) + ['n', '', None][len(row) - 3:])[:6] if len(row) < 6 else row; r = h + 1 + j; s.lab(r, label, style); typed = any(not (isinstance(z, str) and z[:1] == '=') for z in (spec if isinstance(spec, (list, range, tuple)) else [spec]))
            if typed or ('row', label) in s.b.names: s.named(r, 2, label, ('row', label))
            for i in range(cnt): s.put(r, 3 + i, s._spec(spec, i), fmt, i, style)
            if t: s.put(r, 3 + cnt, f'=SUM([{key}:])' if t is True else t, fmt, None, style, True)
        s.r = h + len(rows) + 2
        if not s.ws.freeze_panes: s.ws.freeze_panes = 'C4'
    def down(s, title, headlabel, labels, cols, tot='Total'):
        """cols: (key, heading, values or formula, format, total). One row for each label."""
        s.title(title); h = s.r; s.head(h, 2, headlabel, True); cnt = len(labels); hast = any(len(c) > 4 and c[4] for c in cols)
        for j, c in enumerate(cols):
            s.head(h, 3 + j, c[1], len(c) > 3 and c[3] == 't'); key, label, spec = c[:3]; fmt = c[3] if len(c) > 3 else 'n'
            s.b.reg[key] = Vec(s.name, h + 1, 3 + j, cnt, False, label, fmt, '', labels)
            if len(c) > 4 and c[4]: s.b.reg[key + '_t'] = Vec(s.name, h + 1 + cnt, 3 + j, 1, True, label, fmt, 's', None)
        for i, l in enumerate(labels):
            s.lab(h + 1 + i, l); s.named(h + 1 + i, 2, l, ('item', tuple(labels), i))
            for j, c in enumerate(cols): s.put(h + 1 + i, 3 + j, s._spec(c[2], i), c[3] if len(c) > 3 else 'n', i)
        if hast:
            r = h + 1 + cnt; s.lab(r, tot, 's')
            for j, c in enumerate(cols):
                t = c[4] if len(c) > 4 else None
                if t: s.put(r, 3 + j, f'=SUM([{c[0]}:])' if t is True else t, c[3], None, 's')
                else: s.ws.cell(r, 3 + j).border = Border(bottom=mid)
        s.r = h + cnt + (3 if hast else 2)
    def _reg(s, row, r, c, cnt, across, cats):
        key, label = row[:2]; fmt = row[3] if len(row) > 3 else 'n'; style = row[4] if len(row) > 4 else ''
        s.b.reg[key] = Vec(s.name, r, c, cnt, across, label, fmt, style, cats)
        if len(row) > 5 and row[5]: s.b.reg[key + '_t'] = Vec(s.name, r, c + cnt, 1, True, label, fmt, style, None)
    def _spec(s, spec, i):
        if isinstance(spec, (list, range)): return spec[i]
        if isinstance(spec, tuple): return spec[0] if i == 0 else spec[1]
        return spec
    def chart(s, kind, title, keys, at=None, stacked=False):
        v0 = s.b.reg[keys[0]]; ch = LineChart() if kind == 'line' else BarChart(); ch.title = title; ch.height, ch.width = 8, 20; ch.roundedCorners = False
        if kind != 'line' and stacked: ch.grouping, ch.overlap = 'stacked', 100
        ws = s.b.wb[v0.sheet]
        for i, k in enumerate(keys):
            v = s.b.reg[k]; ref = Reference(s.b.wb[v.sheet], min_col=v.c, min_row=v.r, max_col=v.c + (v.cnt - 1 if v.across else 0), max_row=v.r + (0 if v.across else v.cnt - 1))
            from openpyxl.chart import Series
            se = Series(ref, title=v.label); se.tx = SeriesLabel(strRef=StrRef(f"'{v.sheet}'!$B${v.r}")) if v.across else se.tx; col = CAT[i % 5][1:]
            if kind == 'line': se.graphicalProperties.line.solidFill = col; se.graphicalProperties.line.width = 28000; se.smooth = False
            else: se.graphicalProperties.solidFill = col
            ch.series.append(se)
        hr, hc = (v0.r, v0.c) if not v0.across else (None, None)
        if v0.across:
            hr = v0.r
            while ws.cell(hr, 2).value: hr -= 1
            cats = Reference(ws, min_col=v0.c, max_col=v0.c + v0.cnt - 1, min_row=hr)
        else: cats = Reference(ws, min_col=2, min_row=v0.r, max_row=v0.r + v0.cnt - 1)
        ch.set_categories(cats); ch.x_axis.delete = ch.y_axis.delete = False; ch.title.overlay = False
        if len(keys) < 2: ch.legend = None
        else: ch.legend.position = 'b'; ch.legend.overlay = False
        ch.y_axis.numFmt = FX[v0.fmt] if v0.fmt != 't' else 'General'; ch.y_axis.number_format = ch.y_axis.numFmt
        s.ws.add_chart(ch, f'B{s.r + 1}'); s.r += 19
class Book:
    def __init__(b, meta):
        b.meta = meta; b.wb = Workbook(); b.wb.remove(b.wb.active); b.reg = {}; b.sheets = []; b.checks = []; b.tab = '2158D9'; b.pages = []; b.data = None; b.use = ''; b.names = {}
    def sheet(b, name, note): s = Sheet(b, name, note); b.sheets.append((name, note)); return s
    def resolve(b, f, here, i):
        def one(m):
            key, op, arg = re.fullmatch(r'(\w+)(?:([@#:!])(.*))?', m[1]).groups(); v = b.reg[key]; pre = '' if v.sheet == here else f"'{v.sheet}'!"
            if op == ':':
                if arg == '': A, B = v.at(0, True), v.at(v.cnt - 1, True)
                elif arg == '..': A, B = v.at(0, True), v.at(i)
                elif arg.endswith('..'): A, B = v.at(i + int(arg[:-2])), v.at(i)
                elif arg.startswith('..'): A, B = v.at(i), v.at(i + int(arg[2:]))
                else: q, w = arg.split(','); A, B = v.at(int(q), True), v.at(int(w), True)
                return f'{pre}{A}:{B}'
            if op == '!': return pre + v.nm(int(arg) if arg else i)
            if op == '#': return pre + v.at(int(arg), True)
            if v.cnt == 1: return pre + v.at(0, True)
            if i is None: raise ValueError(f'{key} needs a position in {f}')
            j = i + int(arg or 0)
            if not 0 <= j < v.cnt: raise ValueError(f'{m[0]} leaves its range in {f}')
            return pre + v.at(j)
        return re.sub(r'\[([^\]]+)\]', one, f)
    def check(b, label, formula): b.checks.append((label, formula))
    def finish(b, path):
        m = b.meta; s = b.sheet('Words', 'The titles and comments of the report. Type your own words in the yellow cells. Leave a cell empty to keep the words beside it'); s.head(4, 2, 'Place', True); s.head(4, 3, 'Words in the report', True); s.head(4, 4, 'Your words', True); s.w = {2: 9, 3: 70, 4: 70}
        for r in range(5, 5 + WORDS):
            for c in (2, 3, 4): k = s.ws.cell(r, c); k.font = F(color='46527A' if c < 4 else '000000'); k.number_format = '@'; k.border = Border(bottom=thin); k.alignment = Alignment(wrap_text=True, vertical='top')
            k.fill = fill('FFFBEA')
        s = b.sheet('Checks', 'Every line must say OK. Change a yellow cell and look here again.'); s.title('Checks'); s.head(s.r, 2, 'Check', True); s.head(s.r, 3, 'Result'); s.r += 1; f0 = s.r
        for l, f in b.checks:
            s.lab(s.r, l); s.put(s.r, 3, f'=IF({f},"OK","CHECK")', 't').font = F(bold=True, color='12805C'); s.r += 1
        b.reg['allok'] = Vec('Checks', s.r, 3, 1, True, '', 't', '', None); s.lab(s.r, 'All checks', 's'); s.put(s.r, 3, f'=IF(COUNTIF(C{f0}:C{s.r - 1},"OK")=ROWS(C{f0}:C{s.r - 1}),"OK","CHECK")', 't', None, 's')
        r = b.sheet('Read me', ''); b.wb.move_sheet('Read me', -len(b.wb.sheetnames) + 1); w = r.ws; w['B1'] = m['name']; w['B2'] = m['question']; w.column_dimensions['C'].width = 90; r.w = {2: 24, 3: 90}; k = 4
        for h, t in [('Company', m['company']), ('Business', m['sector']), ('Period', m['period']), ('Money', m['unit']), ('', ''), ('The sample', f"{m['company']} and all its figures are made up."), ('How to use it', 'Type your own numbers, names and words over the yellow cells, and change the names of rows and months if you need to. Everything else recalculates.'), ('See the report', f"Upload this file at marginovaai.com/pack-{m['slug']}.html. The report then shows your numbers. They stay in your browser."), ('Yellow', 'You type here'), ('Black', 'A formula on the same sheet'), ('Green', 'A formula that reads another sheet'), ('', '')] + [(a_, c) for a_, c in b.sheets if a_ != 'Read me'] + [('', ''), ('All checks', '='), ('Made by', 'Marginova, marginovaai.com. Free to change and use.')]:
            if h:
                w.cell(k, 2, h).font = F(bold=True); c = w.cell(k, 3, t); c.font = F(); c.alignment = Alignment(wrap_text=True, vertical='top')
                if t == '=': c.value = b.resolve('=[allok]', 'Read me', None); c.font = F(bold=True, color='008000')
                if h in ('Company', 'Business', 'Period', 'Money'): c.fill = fill('FFFBEA')
                if h == 'Yellow': w.cell(k, 2).font = F(bold=True, color='0000FF'); w.cell(k, 2).fill = fill('FFFBEA')
                if h == 'Green': w.cell(k, 2).font = F(bold=True, color='008000')
                if h in b.wb.sheetnames: w.cell(k, 2).hyperlink = f"#'{h}'!A1"; w.cell(k, 2).font = F(bold=True, color='2158D9', underline='single')
            k += 1
        for name, q in [(x_.title, x_) for x_ in b.wb]:
            pass
        for s_ in b._all: 
            for c, wd in s_.w.items(): s_.ws.column_dimensions[L(c)].width = wd + 1.5
        b.wb.active = 0; b.wb.save(path)
    @property
    def _all(b): return b.__dict__.setdefault('_s', [])
    # ---------- values ----------
    def load(b, wb): b.data = wb
    def __getitem__(b, k):
        v = b.reg[k]; ws = b.data[v.sheet]; o = [ws.cell(v.r + (0 if v.across else i), v.c + (i if v.across else 0)).value for i in range(v.cnt)]
        o = [0 if q is None else q for q in o]; return o[0] if v.cnt == 1 else o
    def ts(b, keys, c='', every=None, tot=True, heads=None, label='', last=None):
        """A table with time running to the right, straight from the Excel rows."""
        v0 = b.reg[keys[0]]; idx = every if every is not None else list(range(v0.cnt)); heads = heads or [v0.cats[i] for i in idx]; T = tot and any(k + '_t' in b.reg for k in keys)
        rows = []
        for k in keys:
            v = b.reg[k]; d = b[k]; sty = ('sum ' if 's' in v.style else '') + ('key2 ' if 'k' in v.style else '') + ('mutr ' if 'm' in v.style else '') + ('sub' if 'i' in v.style else '')
            rows.append(tr(v.label, [cell(d[i], v.fmt) for i in idx] + ([f'<td><b>{show(b[k + "_t"], v.fmt) if k + "_t" in b.reg else ""}</b></td>'] if T else []), sty))
        return table([label] + [str(h) for h in heads] + (['Total'] if T else []), rows, c)
    def dt(b, keys, label='', c='', rows=None, heads=None, tot=True, totname='Total', widths=None):
        """A table with one row for each item, straight from the Excel columns."""
        v0 = b.reg[keys[0]]; idx = rows if rows is not None else range(v0.cnt); D = {k: b[k] for k in keys}; o = []
        for i in idx: o.append(tr(v0.cats[i], [cell(D[k][i], b.reg[k].fmt) for k in keys]))
        if tot and any(k + '_t' in b.reg for k in keys): o.append(tr(totname, [cell(b[k + '_t'], b.reg[k + '_t'].fmt) if k + '_t' in b.reg else '<td></td>' for k in keys], 'sum'))
        hs = heads or [b.reg[k].label for k in keys]
        return table([label] + [('~' if b.reg[k].fmt == 't' else '') + h for h, k in zip(hs, keys)], o, c, widths)
    def page(b, part, title, body, note='', c=''): b.pages.append((part, title, body, note, c))

_init = Sheet.__init__
def _i(s, b, *q): _init(s, b, *q); b._all.append(s)
Sheet.__init__ = _i

# ---------- page parts ----------
def cell(v, f):
    if f == 't': return f'<td class="l">{v or ""}</td>'
    return f'<td class="{("up" if rnd(v, 4) > 0 else "dn" if rnd(v, 4) < 0 else "") if f in ("e", "ep", "e1") and not isinstance(v, str) else ""}">{show(v, f)}</td>'
def tr(name, cells, c=''): return f'<tr class="{c}"><th>{name}</th>' + ''.join(q if str(q).startswith('<td') else f'<td>{q}</td>' for q in cells) + '</tr>'
def table(head, rows, c='', widths=None):
    col = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in widths) + '</colgroup>' if widths else ''
    return f'<table class="{c}">{col}<thead><tr>' + ''.join(f'<th class="l">{h[1:]}</th>' if h[:1] == '~' else f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table>'
def words(head, rows, widths=None, c=''): return table(head, ['<tr><th>' + r[0] + '</th>' + ''.join(f'<td>{q}</td>' for q in r[1:]) + '</tr>' for r in rows], 'txt ' + c, widths)
def rowsof(head, rows, c='', widths=None):
    """rows of ready-made text; a name that starts with * is a total line"""
    return table(head, [tr(r[0].lstrip('*'), r[1:], 'sum' if r[0][0] == '*' else '') for r in rows], c, widths)
def up(v, d=0, f=None): return f'<td class="{"up" if v > 0 else "dn" if v < 0 else ""}">{f(v) if f else sg(v, d)}</td>'
ICON = {'g': 'M2.5 6.4l2.4 2.4 4.6-5', 'a': 'M6 2.4v4.4M6 9.3v.3', 'r': 'M3 3l6 6M9 3l-6 6'}
def st(s, w=None): return f'<b class="st {s}"><svg viewBox="0 0 12 12"><path d="{ICON[s]}"/></svg>{w or dict(g="On track", a="Watch", r="Off track")[s]}</b>'
def good_(ok, close=False): return 'g' if ok else 'a' if close else 'r'
def mark_(ok, close=False): return f'<td>{st(good_(ok, close), "Good" if ok else "Close" if close else "Low")}</td>'
def tiles(*t):
    """(name, value, small text, status letter or '', own word for the status)"""
    return f'<div class="tiles" style="grid-template-columns:repeat({len(t)},1fr)">' + ''.join(f'<div class="tile"><p>{q[0]}</p><b>{q[1]}</b><span>{q[2]}</span>{st(q[3], q[4] if len(q) > 4 else None) if len(q) > 3 and q[3] else ""}</div>' for q in t) + '</div>'
def ul(*q): return '<ul>' + ''.join(f'<li>{i}</li>' for i in q) + '</ul>'
def ol(*q): return '<ol>' + ''.join(f'<li>{i}</li>' for i in q) + '</ol>'
def box(h, body, c=''): return f'<div class="box {c}"><h3>{h}</h3>{body if body.lstrip()[:1] == "<" else f"<p>{body}</p>"}</div>'
def ask(h, *q): return box(h, ol(*q), 'ask')
def two(*q): return f'<div class="two">{"".join(q)}</div>'
def three(*q): return f'<div class="three">{"".join(q)}</div>'
def wide(l, r, flip=False): return f'<div class="wide{" flip" if flip else ""}"><div>{l}</div><div class="col">{r}</div></div>'
def sub(h, t=''): return f'<h3 class="subh">{h}</h3>' + (f'<p class="cap">{t}</p>' if t else '')
gap = '<div style="height:20px"></div>'
def decisions(*d):
    """(decision, what it is worth, other option, owner, date)"""
    return f'<div class="dec d{len(d)}">' + ''.join(f'<div class="box"><i>{i + 1}</i><h3>{q[0]}</h3><div><dl><dt>Worth</dt><dd>{q[1]}</dd><dt>Other option</dt><dd>{q[2]}</dd><dt>Owner</dt><dd class="res">{q[3]}, {'at' if q[4] == 'this meeting' else 'by'} {q[4]}</dd></dl><p class="tick"><span></span>Approved<span></span>Changed<span></span>Not approved</p></div></div>' for i, q in enumerate(d)) + '</div>'
def steps(*q): return '<ol class="steps">' + ''.join(f'<li><b>{h}</b><p>{t}</p></li>' for h, t in q) + '</ol>'

# ---------- charts ----------
def t(X, Y, s, an='middle', fs=13, f=INK, w=400, h=False): return f'<text x="{X:.1f}" y="{Y:.1f}" text-anchor="{an}" font-size="{fs}" fill="{f}" font-weight="{w}"{(" class=h" if h is True else f" class={h}") if h else ""}>{s}</text>'
def svg(w, h, body, label): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">{body}</svg>'
def key(*k): return '<p class="key">' + ''.join(f'<span><i style="background:{c}"></i>{s}</span>' for s, c in k) + '</p>'
def nice(lo, hi, k=4):
    if hi <= lo: hi = lo + 1
    raw = (hi - lo) / k; m = 10 ** math.floor(math.log10(raw)); stp = next(q * m for q in (1, 2, 2.5, 5, 10) if q * m >= raw - 1e-12); a0 = math.floor(lo / stp + 1e-9) * stp; o = [a0]
    while o[-1] < hi - 1e-9 * abs(hi): o.append(o[-1] + stp)
    return o
def tw(s, fs): return len(re.sub('<[^>]+>|&[a-z]+;', 'x', str(s))) * fs * .56
def autof(tk):
    d = tk[1] - tk[0]; dd = 0 if d >= 1 and abs(d - round(d)) < 1e-9 else 1 if abs(d * 10 - round(d * 10)) < 1e-9 else 2
    return lambda v: n(v, dd)
def waterfall(items, w=1168, h=330, label='Bridge', lo=0, d=0, good=1):
    """items: (name, value, 't' for a total or 's' for a step). | breaks a name. good=-1 when a rise is bad."""
    run, pts = 0, []
    for nm, v, k in items:
        A, B = (lo, v) if k == 't' else (run, run + v); run = v if k == 't' else run + v; pts.append((nm, v, k, A, B))
    top = max(max(q[3], q[4]) for q in pts); bot = min(min(q[3], q[4]) for q in pts); span = top - min(bot, lo); hi = top + span * .06; lo2 = min(lo, bot - (span * .09 if bot < lo else 0)); nmx = max(q[0].count('|') for q in pts) + 1
    base = h - 14 - 17 * nmx; Y = lambda v: base - (v - lo2) / (hi - lo2) * (base - 24); stp = w / len(pts); bw = min(stp * .62, 92); o = ''
    for i, (nm, v, k, A, B) in enumerate(pts):
        X = i * stp + (stp - bw) / 2; y0, y1 = sorted((Y(A), Y(B))); ht = max(y1 - y0, 2.5)
        o += f'<rect x="{X:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{ht:.1f}" rx="3" fill="{BLUE if k == "t" else GOOD if v * good >= 0 else BAD}"/>'
        if i < len(pts) - 1: o += f'<path d="M{X + bw:.1f} {Y(B):.1f}H{X + stp:.1f}" stroke="#8A97BC"/>'
        o += t(X + bw / 2, y0 - 8, n(v, d) if k == 't' else sg(v, d), fs=15.5, w=600, h=True)
        for j, q in enumerate(nm.split('|')): o += t(X + bw / 2, base + 20 + 16 * j, q, fs=13.5, f=INK if k == 't' else SOFT, w=600 if k == 't' else 400)
    return svg(w, h, o + f'<path d="M0 {Y(lo):.1f}H{w}" stroke="#8A97BC"/>', label)
def line(xs, series, w=760, h=300, label='Chart', lo=None, hi=None, ref=None, f=None, every=None, band=None, area=False, mark=(), ends=True, split=None, refbad=True):
    """series: (name, values with None for gaps, colour, 'd' dashed or 'thin'). ref: (value, words). mark: (series, index, words, up or down)."""
    vals = [v for q in series for v in q[1] if v is not None] + ([ref[0]] if ref else []) + ([v for q in band for v in q] if band else [])
    l0 = min(vals) if lo is None else lo; h0 = max(vals) if hi is None else hi
    if lo is None and l0 > 0 and l0 < .45 * h0: l0 = 0
    tk = nice(l0, h0, 4 if h > 190 else 3); lo, hi = tk[0], tk[-1]; f = f or autof(tk); Lm = max(tw(f(k), 12.5) for k in tk) + 14; endw = max([tw(f(q[1][-1]), 14) + 14 for q in series if q[1][-1] is not None] or [14]) if ends else 16; T, B, R = 20, h - 28, w - endw
    X = lambda i: Lm + i * (R - Lm) / max(1, len(xs) - 1); Y = lambda v: B - (v - lo) / (hi - lo) * (B - T); o = ''
    if split is not None: o += f'<rect x="{X(split):.1f}" y="{T - 8}" width="{R - X(split):.1f}" height="{B - T + 8}" fill="#FFF5DB" rx="4"/>'
    for k in tk: o += f'<path d="M{Lm:.0f} {Y(k):.1f}H{R:.0f}" stroke="{LINE}"/>' + t(Lm - 9, Y(k) + 4, f(k), 'end', 12.5, SOFT)
    mx = max(tw(q, 12.5) for q in xs); every = every or max(1, math.ceil((mx + 10) / ((R - Lm) / max(1, len(xs) - 1))))
    for i, q in enumerate(xs):
        if i % every == 0: o += t(X(i), h - 8, q, fs=12.5, f=SOFT)
    if band: o += f'<path d="M{" L".join(f"{X(i):.1f} {Y(q):.1f}" for i, q in enumerate(band[1]))} L{" L".join(f"{X(i):.1f} {Y(q):.1f}" for i, q in reversed(list(enumerate(band[0]))))}Z" fill="{BLUE}" opacity=".13"/>'
    if ref:
        rc = BAD if refbad else SOFT; near = [abs(Y(series[0][1][i]) - Y(ref[0])) for i in range(min(len(xs), 3)) if series[0][1][i] is not None]; below = Y(ref[0]) + 17 < B and not (series[0][1][0] is not None and series[0][1][0] < ref[0])
        o += f'<path d="M{Lm:.0f} {Y(ref[0]):.1f}H{R:.0f}" stroke="{rc}" stroke-width="1.6" stroke-dasharray="6 5"/>' + t(Lm + 6, Y(ref[0]) + (17 if below else -8), ref[1], 'start', 13, rc, 600, 'hh')
    lab = []
    for j, q in enumerate(series):
        v, c, sty = q[1], q[2], q[3] if len(q) > 3 else ''; pt = [(X(i), Y(z)) for i, z in enumerate(v) if z is not None]
        if area and j == 0: o += f'<path d="M{" L".join(f"{A:.1f} {D:.1f}" for A, D in pt)} L{pt[-1][0]:.1f} {Y(max(lo, 0)):.1f} L{pt[0][0]:.1f} {Y(max(lo, 0)):.1f}Z" fill="{c}" opacity=".12"/>'
        o += f'<path d="M{" L".join(f"{A:.1f} {D:.1f}" for A, D in pt)}" fill="none" stroke="{c}" stroke-width="{2 if "thin" in sty else 3}" stroke-linejoin="round" stroke-linecap="round"{" stroke-dasharray=" + chr(34) + "7 5" + chr(34) if "d" in sty.replace("thin", "") else ""}/>'
        if ends and v[-1] is not None: o += f'<circle cx="{pt[-1][0]:.1f}" cy="{pt[-1][1]:.1f}" r="5" fill="{c}" stroke="#fff" stroke-width="2"/>'; lab.append([pt[-1][1] + 5, f(v[-1])])
    lab.sort()
    for i in range(1, len(lab)): lab[i][0] = max(lab[i][0], lab[i - 1][0] + 16)
    for y_, s in lab: o += t(R + 10, y_, s, 'start', 14, w=600, h=True)
    for m in mark:
        v = series[m[0]][1][m[1]]; dy = -13 if (m[3] if len(m) > 3 else 1) > 0 else 24; s = m[2] or f(v); xx = min(max(X(m[1]), Lm + tw(s, 14) / 2), w - tw(s, 14) / 2)
        o += f'<circle cx="{X(m[1]):.1f}" cy="{Y(v):.1f}" r="5.5" fill="{series[m[0]][2]}" stroke="#fff" stroke-width="2"/>' + t(xx, Y(v) + dy, s, fs=14, w=600, h=True)
    k = key(*[(q[0], q[2]) for q in series]) if len(series) > 1 else ''
    return k + svg(w, h, o, label)
def cols(cats, series, w=760, h=300, label='Chart', stacked=False, f=None, lab=True, ref=None, hl=None, lo=None, tot=True, over=None, good=False, refbad=True):
    """series: (name, values, colour). over: a line drawn on top, (name, values, colour). hl: index drawn in gold. good: colour by sign."""
    f = f or n; k = len(series); m = len(cats)
    if stacked: tops = [sum(max(0, q[1][i]) for q in series) for i in range(m)]; bots = [sum(min(0, q[1][i]) for q in series) for i in range(m)]
    else: tops = [max(q[1][i] for q in series) for i in range(m)]; bots = [min(q[1][i] for q in series) for i in range(m)]
    hi = max(tops + [0] + (over[1] if over else []) + ([ref[0]] if ref else [])); l0 = min(bots + [0]) if lo is None else lo; sh = max(c.count('|') for c in cats) + 1; T, B = 26, h - 12 - 16 * sh; span = hi - l0 or 1; hi += span * .03; bt = l0 - (max(span * .09, span * 20 / (h - 60)) if l0 < 0 else 0)
    Y = lambda v: B - (v - bt) / (hi - bt) * (B - T); stp = w / m; kk = 1 if stacked else k; bw = min((stp * .76 - 2 * (kk - 1)) / kk, 62); o = ''; z = Y(max(0, l0))
    for i, c in enumerate(cats):
        X0 = i * stp + (stp - bw * kk - 2 * (kk - 1)) / 2; u, d_ = 0, 0
        for j, q in enumerate(series):
            v = q[1][i]; col = q[2]
            if good: col = GOOD if v >= 0 else BAD
            if hl is not None and i == hl and not stacked: col = GOLD
            if stacked:
                s0 = u if v >= 0 else d_; y0, y1 = Y(s0), Y(s0 + v); u, d_ = (u + v, d_) if v >= 0 else (u, d_ + v); X = X0
                if v: o += f'<rect x="{X:.1f}" y="{min(y0, y1) + 1:.1f}" width="{bw:.1f}" height="{max(abs(y1 - y0) - 2, 1):.1f}" rx="2" fill="{col}"/>'
            else:
                X = X0 + j * (bw + 2); y1 = Y(v); ht = max(abs(y1 - z), 1.5); o += f'<rect x="{X:.1f}" y="{min(y1, z):.1f}" width="{bw:.1f}" height="{ht:.1f}" rx="3" fill="{col}"/>'
                if lab and tw(f(v), 13) < (stp - 2 if kk == 1 else bw + 8): o += t(X + bw / 2, y1 - 7 if v >= 0 else y1 + 16, f(v), fs=13, w=600, h=True)
        if stacked and tot and tw(f(u + d_), 13) < stp: o += t(X0 + bw / 2, Y(u) - 7, f(u + d_), fs=13, w=600, h=True)
        for j, q in enumerate(c.split('|')): o += t(i * stp + stp / 2, B + 19 + 16 * j, q, fs=13 if stp > 46 else 12, f=SOFT)
    if over:
        pt = [(i * stp + stp / 2, Y(v)) for i, v in enumerate(over[1])]; o += f'<path d="M{" L".join(f"{A:.1f} {D:.1f}" for A, D in pt)}" fill="none" stroke="{over[2]}" stroke-width="3" stroke-linejoin="round"/>' + ''.join(f'<circle cx="{A:.1f}" cy="{D:.1f}" r="4.5" fill="{over[2]}" stroke="#fff" stroke-width="2"/>' for A, D in pt)
    if ref: rc = BAD if refbad else SOFT; o += f'<path d="M0 {Y(ref[0]):.1f}H{w}" stroke="{rc}" stroke-width="1.6" stroke-dasharray="6 5"/>' + t(w - 2, Y(ref[0]) - 7, ref[1], 'end', 13, rc, 600, 'hh')
    kk_ = [(q[0], q[2]) for q in series] + ([(over[0], over[2])] if over else [])
    return (key(*kk_) if len(kk_) > 1 else '') + svg(w, h, o + f'<path d="M0 {z:.1f}H{w}" stroke="#8A97BC"/>', label)
def bars(rows, w=560, lw=170, f=None, rh=34, label='Chart', col=BLUE, hi=None, ref=None, extra=None):
    """rows: (name, value, colour or None, small text or None). Handles plus and minus."""
    f = f or n; mx = max([max(0, q[1]) for q in rows] + ([ref[0]] if ref else [])) if hi is None else hi; mn = min([0] + [q[1] for q in rows]); vw = max(tw(f(q[1]), 14) for q in rows) + 14; sw = max([tw(q[3], 12.5) for q in rows if len(q) > 3 and q[3]] or [0]) + (12 if any(len(q) > 3 and q[3] for q in rows) else 0)
    L0 = lw + (vw if mn < 0 else 0); k = (w - L0 - vw - sw) / ((mx - mn) or 1); Z = L0 - mn * k; o = ''; top = 20 if ref else 0
    for i, q in enumerate(rows):
        y_ = top + i * rh; v = q[1]; c = q[2] if len(q) > 2 and q[2] else (col if v >= 0 else BAD); W = max(abs(v) * k, 1.5); X = Z if v >= 0 else Z - W
        o += t(0, y_ + rh / 2 + 5, q[0], 'start', 14) + f'<rect x="{X:.1f}" y="{y_ + rh / 2 - 9:.1f}" width="{W:.1f}" height="18" rx="3" fill="{c}"/>' + (t(X + W + 8, y_ + rh / 2 + 5, f(v), 'start', 14, w=600, h=True) if v >= 0 else t(X - 8, y_ + rh / 2 + 5, f(v), 'end', 14, w=600, h=True))
        if len(q) > 3 and q[3]: o += t(w, y_ + rh / 2 + 5, q[3], 'end', 12.5, SOFT)
    if ref: X = Z + ref[0] * k; o += f'<path d="M{X:.1f} {top}V{top + len(rows) * rh}" stroke="{SOFT}" stroke-width="1.5" stroke-dasharray="6 4"/>' + t(min(max(X, tw(ref[1], 12.5) / 2), w - tw(ref[1], 12.5) / 2), 13, ref[1], fs=12.5, f=SOFT, w=600)
    return svg(w, top + len(rows) * rh + 4, o, label)
def tornado(rows, base, w=760, lw=210, f=None, rh=40, names=('Low case', 'High case'), label='What moves the result most'):
    """rows: (name, result when low, result when high), largest first"""
    f = f or n; lo, hi = min(min(q[1:3]) for q in rows), max(max(q[1:3]) for q in rows); pad = tw(f(hi), 13) + 16; k = (w - lw - 2 * pad) / (hi - lo); X = lambda v: lw + pad + (v - lo) * k; o = ''
    for i, q in enumerate(rows):
        y_ = 24 + i * rh; o += t(0, y_ + 20, q[0], 'start', 14)
        for v, c in ((q[1], AMB), (q[2], BLUE)):
            A, B = sorted((X(v), X(base))); o += f'<rect x="{A:.1f}" y="{y_ + 4}" width="{max(B - A, 1):.1f}" height="22" rx="3" fill="{c}"/>' + (t(X(v) + 7, y_ + 20, f(v), 'start', 13, w=600, h=True) if v >= base else t(X(v) - 7, y_ + 20, f(v), 'end', 13, w=600, h=True))
    return key((names[0], AMB), (names[1], BLUE)) + svg(w, 30 + len(rows) * rh, o + f'<path d="M{X(base):.1f} 20V{24 + len(rows) * rh}" stroke="{INK}" stroke-width="1.5"/>' + t(X(base), 13, 'Base ' + f(base), fs=13, w=600), label)
def scatter(pts, w=700, h=380, xl='', yl='', xf=None, yf=None, label='Map', xr=None, yr=None, cut=None, quad=None):
    """pts: (name, x, y, size 0-1, colour, side: r l t b). cut: (x, y) lines. quad: four corner words, top left first."""
    tx = nice(*(xr or (min(q[1] for q in pts), max(q[1] for q in pts)))); ty = nice(*(yr or (min(q[2] for q in pts), max(q[2] for q in pts)))); xf = xf or autof(tx); yf = yf or autof(ty); Lm = max(tw(yf(k), 12.5) for k in ty) + 12; T, B, R = 26, h - 46, w - 24
    X = lambda v: Lm + (v - tx[0]) / (tx[-1] - tx[0]) * (R - Lm); Y = lambda v: B - (v - ty[0]) / (ty[-1] - ty[0]) * (B - T); o = t(0, 12, yl, 'start', 12.5, SOFT, 600) + t(R, h - 5, xl, 'end', 12.5, SOFT, 600)
    for k in ty: o += f'<path d="M{Lm:.0f} {Y(k):.1f}H{R}" stroke="{LINE}"/>' + t(Lm - 8, Y(k) + 4, yf(k), 'end', 12.5, SOFT)
    for k in tx: o += t(X(k), B + 19, xf(k), fs=12.5, f=SOFT)
    if cut: o += f'<path d="M{X(cut[0]):.1f} {T}V{B}M{Lm:.0f} {Y(cut[1]):.1f}H{R}" stroke="{SOFT}" stroke-width="1.5" stroke-dasharray="6 4"/>'
    if quad:
        for s, (qx, qy, an) in zip(quad, ((Lm + 8, T + 14, 'start'), (R - 6, T + 14, 'end'), (Lm + 8, B - 8, 'start'), (R - 6, B - 8, 'end'))): o += t(qx, qy, s, an, 12.5, '#6B779B', 600)
    for q in pts:
        r = 6 + 20 * (q[3] if len(q) > 3 else 0) ** .5; c = q[4] if len(q) > 4 else BLUE; sd = q[5] if len(q) > 5 else 'r'; cx, cy = X(q[1]), Y(q[2])
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{c}" fill-opacity=".88" stroke="#fff" stroke-width="2"/>'; o += {'r': lambda: t(cx + r + 5, cy + 5, q[0], 'start', 13, w=500), 'l': lambda: t(cx - r - 5, cy + 5, q[0], 'end', 13, w=500), 't': lambda: t(cx, cy - r - 5, q[0], fs=13, w=500), 'b': lambda: t(cx, cy + r + 15, q[0], fs=13, w=500)}[sd]()
    return svg(w, h, o, label)
def seg(parts, w=1168, h=30, f=None, label='Shares', legend=True):
    """One whole split into parts: (name, value, colour)"""
    T = sum(q[1] for q in parts); X = 0; o = ''; f = f or (lambda v: p(v / T, 0))
    for nm, v, c in parts:
        W = v / T * w
        if W > 3: o += f'<rect x="{X:.1f}" y="0" width="{W - 2:.1f}" height="{h}" rx="4" fill="{c}"/>' + (t(X + 9, h / 2 + 5, f(v), 'start', 13.5, '#fff' if c in (BLUE, VIO, BAD, GOOD, INK, TEAL, '#7B88A8') else INK, 600) if W > tw(f(v), 13.5) + 18 else '')
        X += W
    return (key(*[(nm + (f' {f(v)}' if v / T * w <= tw(f(v), 13.5) + 18 else ''), c) for nm, v, c in parts]) if legend else '') + svg(w, h, o, label)
def funnel(rows, w=700, f=None, rh=52, label='Funnel', note=None, lw=170):
    """rows: (stage, value). note: words between the stages, such as conversion."""
    f = f or n; mx = rows[0][1]; o = ''; bw = w - lw - 130
    for i, (nm, v) in enumerate(rows):
        W = max(v / mx * bw, 3); y_ = i * rh; o += t(0, y_ + 22, nm, 'start', 14.5, w=500) + f'<rect x="{lw}" y="{y_ + 2}" width="{W:.1f}" height="30" rx="4" fill="{[BLUE, "#4A78E0", "#7396E6", ICE, GOLD][min(i, 3) if i < len(rows) - 1 else 4]}"/>' + t(lw + W + 9, y_ + 23, f(v), 'start', 15, w=600, h=True)
        if note and i < len(rows) - 1: o += t(lw + 4, y_ + 47, note[i], 'start', 12.5, SOFT)
    return svg(w, len(rows) * rh - 12, o, label)
def dumb(rows, w=620, lw=170, f=None, rh=36, names=('Before', 'After'), label='Change', better=1, colrs=None):
    """rows: (name, before, after)"""
    f = f or n; vs = [v for q in rows for v in q[1:3]]; lo, hi = min(vs), max(vs); pad = max(tw(f(v), 13) for v in vs) + 16; k = (w - lw - 2 * pad) / ((hi - lo) or 1); X = lambda v: lw + pad + (v - lo) * k; o = ''
    for i, (nm, A, B) in enumerate(rows):
        y_ = i * rh + rh / 2; c = BLUE; o += t(0, y_ + 5, nm, 'start', 14) + f'<path d="M{X(A):.1f} {y_}H{X(B):.1f}" stroke="{GOOD if (B - A) * better >= 0 else BAD}" stroke-width="3" opacity=".55"/><circle cx="{X(A):.1f}" cy="{y_}" r="6.5" fill="{ICE}" stroke="#fff" stroke-width="2"/><circle cx="{X(B):.1f}" cy="{y_}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/>'
        l, r = (A, B) if A <= B else (B, A); o += t(X(l) - 12, y_ + 5, f(l), 'end', 13, w=600, h=True) + t(X(r) + 12, y_ + 5, f(r), 'start', 13, w=600, h=True)
    return key((names[0], ICE), (names[1], BLUE)) + svg(w, len(rows) * rh + 4, o, label)
def meter(v, lim, lo, hi, w=520, f=None, good='below', label='Limit', names=('Now', 'Limit'), marks=()):
    f = f or x; X = lambda q: (q - lo) / (hi - lo) * w; L_ = X(lim); ok, no = ('#D6EBE3', '#F5D9DA'); a_, b_ = (ok, no) if good == 'below' else (no, ok)
    o = f'<rect x="0" y="34" width="{L_ - 1:.1f}" height="16" rx="4" fill="{a_}"/><rect x="{L_ + 1:.1f}" y="34" width="{w - L_ - 1:.1f}" height="16" rx="4" fill="{b_}"/><path d="M{L_:.1f} 28V56" stroke="{BAD}" stroke-width="2"/>' + t(min(max(L_, 50), w - 50), 74, f'{names[1]} {f(lim)}', fs=13, f=BAD, w=600)
    for nm, q in marks: o += f'<circle cx="{X(q):.1f}" cy="42" r="6" fill="{ICE}" stroke="#fff" stroke-width="2"/>' + t(X(q), 74, f'{nm} {f(q)}', fs=12.5, f=SOFT)
    return svg(w, 80, o + f'<circle cx="{X(v):.1f}" cy="42" r="8" fill="{BLUE}" stroke="#fff" stroke-width="2"/>' + t(min(max(X(v), 46), w - 46), 20, f'{names[0]} {f(v)}', fs=14.5, w=600, h=True), label)
def spark(v, goal=None, w=118, h=26):
    q = v + ([goal] if goal is not None else []); lo, hi = min(q), max(q); k = (hi - lo) or 1; X = lambda i: 4 + i * (w - 10) / (len(v) - 1); Y = lambda z: h - 5 - (z - lo) / k * (h - 10)
    return svg(w, h, (f'<path d="M4 {Y(goal):.1f}H{w - 6}" stroke="{GREY}" stroke-width="1.5"/>' if goal is not None else '') + f'<path d="M{" L".join(f"{X(i):.1f} {Y(z):.1f}" for i, z in enumerate(v))}" fill="none" stroke="{BLUE}" stroke-width="2"/><circle cx="{X(len(v) - 1):.1f}" cy="{Y(v[-1]):.1f}" r="3.2" fill="{BLUE}"/>', 'Trend')
def heat(v, f=n, mx=None, both=True, rev=False):
    """A shaded cell. both: green above zero and red below. Otherwise one blue scale up to mx."""
    if v is None: return '<td></td>'
    k = min(1, abs(v) / (mx or 1)); v2 = -v if rev else v
    return f'<td style="background:{f"rgba({"18,128,92" if v2 > 0 else "194,55,59"},{.36 * k:.2f})" if both else f"rgba(33,88,217,{.08 + .42 * k:.2f})"}">{f(v)}</td>'
def gantt(heads, rows, cw=(270, 110, 250), last='How we know it worked'):
    """rows: (action, owner, from, to, proof, colour) with positions from 1"""
    m = len(heads); g = f'style="grid-template-columns:{cw[0]}px {cw[1]}px 1fr {cw[2]}px"'; wk = f'style="grid-template-columns:repeat({m},1fr)"'; bg = f'style="grid-template-columns:repeat({m},1fr);background:repeating-linear-gradient(90deg,#DCE4F6 0 1px,transparent 1px {100 / m:.4f}%)"'
    return f'<div class="gantt"><div class="gh" {g}><b>Action</b><b>Owner</b><div class="wkh" {wk}>{"".join(f"<span>{q}</span>" for q in heads)}</div><b>{last}</b></div>' + ''.join(f'<div class="gr" {g}><b>{q[0]}</b><span>{q[1]}</span><div class="wks" {bg}><div class="g" style="grid-column:{q[2]}/{q[3] + 1};background:{q[5] if len(q) > 5 else BLUE}"></div></div><span>{q[4]}</span></div>' for q in rows) + '</div>'
def riskmap(items, w=345):
    """items: (number, chance 1-5, effect 1-5)"""
    c = w / 5 - 3; o = ''; seen = {}
    for i in range(5):
        for j in range(5): s = (i + 1) * (j + 1); o += f'<rect x="{18 + i * (c + 2):.1f}" y="{(4 - j) * (c * .8 + 2):.1f}" width="{c - 2:.1f}" height="{c * .8:.1f}" rx="3" fill="{"#F3C9CB" if s >= 15 else "#FBE6B5" if s >= 8 else "#DDEFE8"}"/>'
    for k, ch, ef in items:
        q = seen.get((ch, ef), 0); seen[ch, ef] = q + 1; cx = 18 + (ch - 1) * (c + 2) + 17 + 27 * (q % 2); cy = (5 - ef) * (c * .8 + 2) + 15 + 25 * (q // 2); o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" fill="{INK}"/>' + t(cx, cy + 5, k, fs=13, f='#fff', w=600)
    H = 5 * (c * .8 + 2); return svg(w + 10, int(H + 24), o + t(18 + w / 2, H + 17, 'How likely it is', fs=12.5, f=SOFT) + f'<text transform="translate(11 {H / 2:.0f}) rotate(-90)" text-anchor="middle" font-size="12.5" fill="{SOFT}">How much it would hurt</text>', 'Risk map')

# ---------- the pages ----------
def cover(m, b, A):
    kind, k = m['art'][0], m['art'][1]; v = b[k]; v = [q for q in v if isinstance(q, (int, float))]; w, h = 600, 560; lo, hi = min(v + [0]), max(v); o = ''
    if kind == 'line':
        lo = min(v) - (max(v) - min(v)) * .35; X = lambda i: 20 + i * (w - 20) / (len(v) - 1); Y = lambda q: h - 60 - (q - lo) / (hi - lo) * 330; pt = ' L'.join(f'{X(i):.0f} {Y(q):.0f}' for i, q in enumerate(v)); j = m['art'][2] if len(m['art']) > 2 else v.index(min(v))
        o = f'<path d="M{pt} L{w} {h} L20 {h}Z" fill="#fff" opacity=".1"/>' + ''.join(f'<path d="M{X(i):.0f} {Y(q):.0f}V{h}" stroke="#A9BDEB" stroke-opacity=".3"/>' for i, q in enumerate(v)) + f'<path d="M{pt}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/><circle cx="{X(j):.0f}" cy="{Y(v[j]):.0f}" r="19" fill="#F0AE1B" stroke="#12398F" stroke-width="7"/>'
    else:
        v = v[:14]; st_ = (w - 20) / len(v); j = m['art'][2] if len(m['art']) > 2 else v.index(max(v)); z = h if lo >= 0 else h - 60 - (0 - lo) / (hi - lo) * 300
        for i, q in enumerate(v): H = max(abs(q) / (hi - lo if lo < 0 else hi) * (300 if lo < 0 else 430), 6); o += f'<rect x="{20 + i * st_:.0f}" y="{z - H if q >= 0 else z:.0f}" width="{st_ * .74:.0f}" height="{H + (0 if lo < 0 else 9):.0f}" rx="6" fill="{"#F0AE1B" if i == j else "#fff" if i % 2 == 0 else "#A9BDEB"}"/>'
    return f'''<section class="cover"><img src="{A}img/logo-slogan-on-blue.svg" alt="Marginova. Light up your margins."><div class="tx"><p class="smp">Sample report</p><h1>{m['name']}</h1><p class="qn">{m['question']}</p><p class="co">{m['company']}</p><p style="font-size:16px">{m['sector']}. {m['period']}</p></div><svg class="ca" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">{o}</svg><p class="lic">The company and every figure are made up. {m['unit']}.</p></section>'''
def sections(m, b, A):
    parts = []; o = ''
    for z in b.pages:
        if z[0] not in parts: parts.append(z[0])
    for i, (pt, ti, body, note, c) in enumerate(b.pages):
        k = parts.index(pt); nav = ''.join(f'<a class="{"on" if j == k else "was" if j < k else ""}"><i>{j + 1}</i>{q}</a>' for j, q in enumerate(parts)); last = i == len(b.pages) - 1
        o += f'''<section id="p{i + 2}" class="{c}"><header><img src="{A}img/logo-name.svg" alt="Marginova"><nav>{nav}</nav></header><p class="q">{m['name']}</p><h2>{ti}</h2><main>{body}{f'<p class="note">{note}</p>' if note else ''}</main><footer><span>{'<b class="cta">Want this with your numbers? hello@marginovaai.com</b>' if last else ''}</span><span>{m['company']}. Sample with made-up figures, {m['unit']}.</span><b>{i + 2}</b></footer></section>'''
    return o
