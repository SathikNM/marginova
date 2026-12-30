# Shared look for the course workbooks. Each course file imports this and calls save().
import subprocess, os, tempfile, shutil
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
HEAD, PALE, TODO, INK, BLUE = 'C9D9FD', 'E9EFFD', 'FFF5DB', '0E1B3D', '2158D9'
N, P, D2, DT = '#,##0;(#,##0);-', '0.0%', '#,##0.00;(#,##0.00);-', 'd mmm yyyy'
fill = lambda c: PatternFill('solid', fgColor=c)
class Book:
    def __init__(s, name, intro, rows):
        s.wb = Workbook(); s.first = True; w = s.sheet('Read me', name, intro, [24, 100])
        for i, (a, b) in enumerate(rows + [('Colour code', 'Blue figures are typed in. Black figures are formulas. Cream cells are for you to fill in.')]): w.cell(4 + i, 1, a).font = Font(bold=True); w.cell(4 + i, 2, b).alignment = Alignment(wrap_text=True, vertical='top')
    def sheet(s, tab, title, sub, widths, freeze=None):
        w = s.wb.active if s.first else s.wb.create_sheet(); s.first = False; w.title = tab
        w['A1'] = title; w['A1'].font = Font(size=15, bold=True, color=BLUE); w['A2'] = sub; w['A2'].font = Font(italic=True, color='46527A')
        for i, x in enumerate(widths): w.column_dimensions[L(i + 1)].width = x
        w.freeze_panes = freeze; w.sheet_view.showGridLines = True; return w
    def save(s, path):
        for w in s.wb:
            for row in w.iter_rows():
                for c in row:
                    if c.value is not None and not c.font.b and isinstance(c.value, (int, float)) and c.font.color is None: c.font = Font(color=BLUE)
        for w in s.wb:  # words right after a number get a small gap
            for row in w.iter_rows(min_row=5):
                for a, c in zip(row, row[1:]):
                    if isinstance(c.value, str) and c.value[:1] not in ('', '=') and not c.alignment.horizontal and (isinstance(a.value, (int, float)) or a.number_format != 'General'): c.alignment = Alignment(horizontal='left', indent=1, wrap_text=c.alignment.wrap_text, vertical=c.alignment.vertical)
        t = tempfile.mkdtemp(); f = os.path.join(t, os.path.basename(path)); s.wb.save(f)  # LibreOffice stores the calculated values
        subprocess.run(['soffice', f'-env:UserInstallation=file://{t}/p', '--headless', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', os.path.dirname(os.path.abspath(path)), f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); shutil.rmtree(t)
def head(w, r, vals, c=1):
    for i, v in enumerate(vals): x = w.cell(r, c + i, v); x.font = Font(bold=True, color=INK); x.fill = fill(HEAD); x.alignment = Alignment(horizontal='left' if i == 0 else 'center', vertical='center', wrap_text=True)
def put(w, r, vals, c=1, f=None):
    for i, v in enumerate(vals):
        if v is not None: x = w.cell(r, c + i, v)
        if f and i: w.cell(r, c + i).number_format = f
def total(w, r, n, c=1):
    for i in range(c, c + n): x = w.cell(r, i); x.font = Font(bold=True, color=INK); x.fill = fill(PALE); x.border = Border(top=Side(style='thin', color=BLUE))
def todo(w, rng, f=N):
    for row in w[rng]:
        for c in row: c.fill = fill(TODO); c.number_format = f; c.border = Border(*[Side(style='thin', color='E3C98A')] * 4)
def fmt(w, rng, f):
    for row in w[rng]:
        for c in row: c.number_format = f
def show(path):  # prints the calculated values, for checking the script against the file
    import openpyxl
    for w in openpyxl.load_workbook(path, data_only=True):
        print('##', w.title)
        for r in w.iter_rows():
            t = [f'{c.coordinate}={round(c.value, 4) if isinstance(c.value, float) else str(c.value)[:34]}' for c in r if c.value is not None]
            if t: print(' | '.join(t))
IN = '[>=100000]##\\,##\\,##0;[>0]#,##0;#,##0'  # rupees with lakhs: 5,80,000
