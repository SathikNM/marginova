# Builds the practice files for the Power Query course, and prints the numbers that the clips must show. Run: python powerquery.py OUTDIR
import sys, calendar, datetime as dt, random
from book import *
H = [('Harbour Inn', 1.0), ('Lakeside Lodge', .8), ('Old Mill', .55), ('Park Hotel', 1.35), ('Station House', .9), ('Valley View', .7)]
LINES = [('Rooms', 182000), ('Restaurant', 61000), ('Staff', -98000), ('Energy', -21000), ('Other costs', -54000)]
SEASON = [.72, .75, .88, 1.0, 1.12, 1.24, 1.3, 1.28, 1.05, .95, .8, 1.02]
end = lambda m: dt.date(2027, m, calendar.monthrange(2027, m)[1])
def budget(h, line, m):
    k = dict(H)[h]; v = dict(LINES)[line]; s = SEASON[m - 1] if line in ('Rooms', 'Restaurant') else .55 + .45 * SEASON[m - 1]
    return round(v * k * s, -2)
def actual(h, line, m):
    random.seed(f'{h}{line}{m}'); f = random.uniform(.97, 1.03)
    if h == 'Old Mill' and line == 'Energy' and m >= 3: f = 1.62  # the heating was never switched back
    if h == 'Park Hotel' and line == 'Rooms': f += .05
    return round(budget(h, line, m) * f)
def messy(h, m): return {0: h, 1: h.upper(), 2: h + ' ', 3: h.lower()}[(m + len(h)) % 4]
def month(m, path):  # one file for each month, the way the hotels' system prints it
    b = Book('x', 'x', []); w = b.wb.active; w.title = 'Report'; w.delete_rows(1, 20)
    w['A1'] = 'Brightwater Hotels'; w['A1'].font = Font(bold=True, size=14); w['A2'] = f'Revenue and costs, {calendar.month_name[m]} 2027, US dollars'; head(w, 4, ['Hotel', 'Line', 'Amount']); r = 5
    for h, _ in H:
        for i, (l, _) in enumerate(LINES): put(w, r, [messy(h, m) if i == 0 else None, l, actual(h, l, m)]); w[f'C{r}'].number_format = '#,##0'; r += 1
    w[f'A{r}'] = 'Total'; w[f'C{r}'] = f'=SUM(C5:C{r-1})'; w[f'C{r}'].number_format = '#,##0'
    for c, x in zip('ABC', (24, 18, 14)): w.column_dimensions[c].width = x
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(f'{o}/months', exist_ok=True); os.makedirs(f'{o}/june', exist_ok=True)
    for m in range(1, 7): month(m, f'{o}/{"months" if m < 6 else "june"}/{end(m)}.xlsx')
    b = Book('x', 'x', []); w = b.wb.active; w.title = 'Budget'; w.delete_rows(1, 20); head(w, 1, ['Hotel', 'Line', *[str(end(m)) for m in range(1, 13)]]); r = 2
    for h, _ in H:
        for l, _ in LINES: put(w, r, [h, l, *[budget(h, l, m) for m in range(1, 13)]]); [setattr(w.cell(r, c), 'number_format', '#,##0') for c in range(3, 15)]; r += 1
    [setattr(w.column_dimensions[L(c)], 'width', 18 if c < 3 else 12) for c in range(1, 15)]; b.save(f'{o}/brightwater-budget-2027.xlsx')
    A = lambda ms, h=None, l=None: sum(actual(x, y, m) for m in ms for x, _ in H for y, _ in LINES if h in (None, x) and l in (None, y)); B = lambda ms, h=None, l=None: sum(budget(x, y, m) for m in ms for x, _ in H for y, _ in LINES if h in (None, x) and l in (None, y))
    print('January total', A([1]), '| rows', 30, 150, 180)
    for ms in (range(1, 6), range(1, 7)):
        print('all', A(ms), int(B(ms)), int(A(ms) - B(ms))); [print('  ', h, A(ms, h), int(B(ms, h)), int(A(ms, h) - B(ms, h))) for h, _ in H]
    print('Old Mill energy, Jan-May', A(range(1, 6), 'Old Mill', 'Energy'), int(B(range(1, 6), 'Old Mill', 'Energy')))
