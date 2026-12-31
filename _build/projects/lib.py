# The shared parts of the practice projects. Each project is written once: the completed file is built from it,
# and the working file is the same file with the answer cells emptied. See make.py.
import sys, re, random, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'recorded'))
from book import *
from openpyxl.chart import BarChart, LineChart, Reference
D = dt.date
X1, X2 = '0.0"x"', '0.00"x"'
ALL = []
class T:  # an answer that is typed and not calculated: hidden in the working file
    def __init__(s, v): s.v = v
class K:  # a formula that stays in the working file, such as a check
    def __init__(s, v): s.v = v
class Sheet:
    def __init__(s, tab, title, sub, widths, work, freeze): s.tab, s.title, s.sub, s.widths, s.work, s.freeze = tab, title, sub, widths, work, freeze; s.cells, s.heads, s.bolds, s.charts = {}, set(), set(), []
    def put(s, r, vals, f=N, c=1, bold=False):
        for i, v in enumerate(vals):
            if v is None: continue
            g = f[i] if isinstance(f, (list, tuple)) else f
            s.cells[r, c + i] = (v, DT if isinstance(v, D) else g)
        if bold: s.bolds.add((r, c, len(vals)))
        return s
    def head(s, r, vals, c=1): s.heads.add((r, c, len(vals))); return s.put(r, vals, 'General', c)
    def chart(s, kind, title, cats, series, at): s.charts.append((kind, title, cats, series, at)); return s
class Project:
    def __init__(s, id, **k): s.id = id; s.k = k; s.sheets = []; s.want = {}; ALL.append(s)
    def given(s, tab, title, sub, heads, rows, widths=None, f=N, freeze='B5'):
        w = Sheet(tab, title, sub, widths or [max(14, min(44, 3 + max(len(str(r[0])) for r in rows)))] + [15] * (len(heads) - 1), False, freeze); s.sheets.append(w); w.head(4, heads)
        for i, r in enumerate(rows): w.put(5 + i, r, f)
        return w
    def facts(s, rows, tab='Facts', title='What you know', sub='Read these before you start.'):
        w = Sheet(tab, title, sub, [54, 15, 72], False, None); s.sheets.append(w)
        for i, r in enumerate(rows): w.put(4 + i, r[:3], r[3] if len(r) > 3 else P if isinstance(r[1], float) and abs(r[1]) < 1 else D2 if isinstance(r[1], float) else N)
        return w
    def work(s, title, sub, widths, tab='Working', freeze=None): w = Sheet(tab, title, sub, widths, True, freeze); s.sheets.append(w); return w
    def expect(s, tab='Working', **cells): s.want.update({(tab, c): v for c, v in cells.items()})
def build(p, done, found=None):
    k = p.k; wb = Workbook(); w = wb.active; w.title = 'Our answer' if done else 'Guide'
    for i, x in enumerate([26, 104]): w.column_dimensions[L(i + 1)].width = x
    w['A1'] = plain(k['name']) + (' (completed file)' if done else ' (working file)'); w['A1'].font = Font(size=16, bold=True, color=BLUE)
    w['A2'] = f"Practice project from Marginova. {k['co']} {'are' if ' and ' in k['co'] else 'is'} made up. marginovaai.com/project-{p.id}.html"; w['A2'].font = Font(italic=True, color='46527A')
    r = 4
    def block(name, items, num=False):
        nonlocal r
        for i, x in enumerate(items):
            a = w.cell(r, 1, name if i == 0 else None); a.font = Font(bold=True, color=INK); a.alignment = Alignment(vertical='top')
            b = w.cell(r, 2, (f'{i + 1}. ' if num else '') + plain(x)); b.alignment = Alignment(wrap_text=True, vertical='top'); w.row_dimensions[r].height = 16 * (1 + len(plain(x)) // 108); r += 1
        r += 1
    block('The problem', [k['brief']])
    if done:
        block('What we found', found or k['check']); block('How we did it', k['steps'], True); block('Mistakes to avoid', k['traps'])
        block('Colour code', ['Blue figures are given. Black figures are formulas, so click a cell to see how it works.'])
    else:
        block('What to hand in', k['make']); block('Steps', k['steps'], True); block('Mistakes to avoid', k['traps'])
        block('Colour code', ['Blue figures are given. Cream cells are for you to fill in, with formulas where you can. Open the completed file only after you finish.'])
        w.cell(r, 1, 'Your notes').font = Font(bold=True, color=INK)
        for i in range(4): c = w.cell(r + i, 2); c.fill = fill(TODO); c.border = Border(*[Side(style='thin', color='E3C98A')] * 4); w.row_dimensions[r + i].height = 22
    w.sheet_view.showGridLines = False
    for s in p.sheets:
        w = wb.create_sheet(s.tab); w['A1'] = s.title; w['A1'].font = Font(size=15, bold=True, color=BLUE); w['A2'] = s.sub; w['A2'].font = Font(italic=True, color='46527A'); w.freeze_panes = s.freeze
        for i, x in enumerate(s.widths): w.column_dimensions[L(i + 1)].width = x
        for (rr, c), (v, f) in s.cells.items():
            x = w.cell(rr, c); ask = s.work and (isinstance(v, T) or isinstance(v, str) and v[:1] == '='); val = v.v if isinstance(v, (T, K)) else v
            if not ask or done: x.value = val
            num = isinstance(val, (int, float)) or isinstance(val, D) or isinstance(val, str) and val[:1] == '='
            if num: x.number_format = f
            if isinstance(val, (int, float, D)) and not isinstance(v, T): x.font = Font(color=BLUE)
            if isinstance(val, str) and val[:1] != '=': x.alignment = Alignment(wrap_text=c > 1 and len(val) > 26, vertical='top' if len(val) > 40 else None, horizontal='left', indent=1 if c > 1 else 0)
            if ask and not done: x.fill = fill(TODO); x.border = Border(*[Side(style='thin', color='E3C98A')] * 4)
        for rr, c, n in s.heads: head(w, rr, [w.cell(rr, c + i).value for i in range(n)], c)
        for rr, c, n in s.bolds:
            for i in range(c, c + n):
                x = w.cell(rr, i); x.font = Font(bold=True, color=INK); x.border = Border(top=Side(style='thin', color=BLUE))
                if x.fill.fgColor.rgb[-6:] != TODO: x.fill = fill(PALE)
        if done:
            for kind, title, cats, series, at in s.charts:
                ch = LineChart() if kind == 'line' else BarChart(); ch.title = title; ch.height, ch.width = 8.5, 17
                if kind == 'bar': ch.type = 'col'
                for ref in series: ch.add_data(Reference(w, range_string=f"'{s.tab}'!{ref}"), titles_from_data=True)
                ch.set_categories(Reference(w, range_string=f"'{s.tab}'!{cats}")); ch.legend.position = 'b'
                if len(series) == 1: ch.legend = None
                for i, q in enumerate(ch.series):
                    col = ['2158D9', 'F0AE1B', '16264F', '8FAEF0'][i % 4]
                    if kind == 'line': q.graphicalProperties.line.solidFill = col; q.smooth = False
                    else: q.graphicalProperties.solidFill = col
                ch.x_axis.tickLblPos = 'low'; ch.x_axis.delete = ch.y_axis.delete = False; ch.y_axis.numFmt = '#,##0'; w.add_chart(ch, at)
    for w in wb:
        for row in w.iter_rows():
            for c in row:
                if c.value is not None and c.font.name != 'Calibri': o = c.font; c.font = Font(name='Calibri', size=o.sz or 11, bold=o.b, italic=o.i, color=o.color)
    for w in wb: w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
    return wb
def plain(t): return re.sub(r'<[^>]+>', '', t).replace('&amp;', '&')
def say(v, f=''):
    if isinstance(v, (dt.datetime, D)): return f'{v.day} {v:%B %Y}'
    if isinstance(v, str): return v
    if 'a' in f: v = abs(v); f = f.replace('a', '')
    s = {'p': f'{abs(v):.1%}', 'P': f'{abs(v):.0%}', '1': f'{abs(v):,.1f}', '2': f'{abs(v):,.2f}', 'x': f'{abs(v):.1f} times', 'X': f'{abs(v):.2f}', '3': f'{abs(v):.3f}'}.get(f, f'{abs(v):,.0f}')
    return ('−' if v < 0 and re.search('[1-9]', s) else '') + s
def texts(p, get): return [re.sub(r'\{(?:([^{}!|]+)!)?([A-Z]+\d+)(?:\|(\w+))?\}', lambda m: say(get(m[1] or 'Working', m[2]), m[3] or ''), x) for x in p.k['check']]
