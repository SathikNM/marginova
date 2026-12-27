# Builds the data files for the Power BI course, and prints the numbers the dashboard must show. Run: python powerbi.py OUTDIR
import sys, datetime as dt, calendar, collections
from book import *
import excel_data as X
MKT = {4000: 'Tents', 4010: 'Packs', 4020: 'Repairs'}
ACC = [(4000, 'Tent sales', 'Revenue', 1), (4010, 'Pack sales', 'Revenue', 1), (4020, 'Repair income', 'Revenue', 1), (5000, 'Cost of tents', 'Product cost', 2), (5010, 'Cost of packs', 'Product cost', 2), (5020, 'Cost of repairs', 'Product cost', 2), (6000, 'Payroll', 'Operating costs', 3), (6100, 'Marketing', 'Operating costs', 3), (6200, 'Delivery', 'Operating costs', 3), (6300, 'Rent', 'Operating costs', 3), (6400, 'Software and other', 'Operating costs', 3)]
end = lambda y, m: dt.date(y, m, calendar.monthrange(y, m)[1])
def y26():
    for m in range(1, 13):
        t = collections.OrderedDict()
        for a, _, _, v in X.ledger(m): t[a] = t.get(a, 0) + v
        for a, v in t.items(): yield end(2026, m), a, v
# January to May 2027, the same drivers as the forecasting course. Thousands become dollars.
U = dict(tu=[1060, 1150, 1480, 1795, 2050], pu=[2200, 2330, 2900, 3500, 4180], ru=[1080, 1115, 1330, 1490, 1700], tp=[410, 410, 424, 421, 418], pp=[130, 130, 132.6, 132, 131.5], tc=[283, 283, 283, 283, 288], pay=[249.3, 248.4, 249.0, 260.9, 268.0], mk=[38.2, 40.5, 52.4, 61.8, 61.5], dl=[45.9, 47.5, 54.6, 61.9, 74.7])
def y27(n=5):
    for i in range(n):
        g = {k: v[i] for k, v in U.items()} if i < 5 else JUNE
        for a, v in ((4000, g['tu'] * g['tp']), (4010, g['pu'] * g['pp']), (4020, g['ru'] * 60), (5000, -g['tu'] * g['tc']), (5010, -g['pu'] * 65), (5020, -g['ru'] * 24), (6000, -g['pay'] * 1000), (6100, -g['mk'] * 1000), (6200, -g['dl'] * 1000), (6300, -40000), (6400, -25400)): yield end(2027, i + 1), a, round(v)
# June 2027, for the refresh lesson: a second export with one more month
JUNE = dict(tu=2290, pu=4360, ru=1810, tp=422, pp=131.5, tc=288, pay=273.5, mk=69.4, dl=70.9)
def budget27():  # the budget from the budgeting course, by account, in dollars
    from openpyxl import load_workbook
    wb = load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../downloads/budgeting/pellwick-budget-2027-finished.xlsx'), data_only=True); out = {}
    def line(tab, name, nth=-1, first=2): w = wb[tab]; rs = [r for r in range(1, w.max_row + 1) if w.cell(r, 1).value == name]; return [round(w.cell(rs[nth], first + m).value * 1000) for m in range(12)]
    for i, n in enumerate(('Tents', 'Packs', 'Repairs')): out[4000 + 10 * i] = line('Revenue', n, 3); out[5000 + 10 * i] = [-v for v in line('Revenue', n, 4)]
    return out | {a: line('Budget', n) for a, n in ((6000, 'Payroll'), (6100, 'Marketing'), (6200, 'Delivery'), (6300, 'Rent'), (6400, 'Software'))}
def export(rows, last, path):  # the messy export that the course cleans up
    b = Book('Pellwick Outdoor: ledger export', 'x', []); w = b.wb.active; w.title = 'Export'; w.delete_rows(1, 20)
    w['A1'] = 'Pellwick Outdoor Ltd'; w['A2'] = 'General ledger export, January 2026 to ' + last + ' 2027'; w['A3'] = 'Printed on 4 ' + {'May': 'June', 'June': 'July'}[last] + ' 2027'
    head(w, 5, ['Date', 'Account', 'Amount'])
    for i, (d, a, v) in enumerate(rows): put(w, 6 + i, [d, a, v]); w[f'A{6+i}'].number_format = 'd mmm yyyy'; w[f'C{6+i}'].number_format = '#,##0'
    w[f'A{7+len(rows)}'] = 'Total'; w[f'C{7+len(rows)}'] = f'=SUM(C6:C{5+len(rows)})'; [setattr(w.column_dimensions[c], 'width', 16) for c in 'ABC']; b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); rows = [*y26(), *y27()]; bud = budget27()
    export(rows, 'May', f'{o}/pellwick-ledger.xlsx'); export([*y26(), *y27(6)], 'June', f'{o}/pellwick-ledger-june.xlsx')
    b = Book('x', 'x', []); w = b.wb.active; w.title = 'Budget 2027'; w.delete_rows(1, 20); head(w, 1, ['Account', 'Name', *[calendar.month_abbr[m] + ' 2027' for m in range(1, 13)]])
    for i, (a, n, _, _) in enumerate(ACC): put(w, 2 + i, [a, n, *bud[a]]); [setattr(w.cell(2 + i, c), 'number_format', '#,##0') for c in range(3, 15)]
    [setattr(w.column_dimensions[L(c)], 'width', 20 if c == 2 else 11) for c in range(1, 15)]
    w = b.wb.create_sheet('Accounts'); head(w, 1, ['Account', 'Name', 'Group', 'Order']); [put(w, 2 + i, x) for i, x in enumerate(ACC)]; [setattr(w.column_dimensions[c], 'width', 20) for c in 'ABCD']; b.save(f'{o}/pellwick-budget-and-accounts.xlsx')
    grp = {a: g for a, _, g, _ in ACC}
    def s(rs, g=None): return sum(v for a, v in rs if g is None or grp[a] in g)
    A = lambda y, ms: [(a, v) for d, a, v in rows if d.year == y and d.month in ms]; B = lambda ms: [(a, v[m - 1]) for a, v in bud.items() for m in ms]
    for t, rs in (('May 2027', A(2027, [5])), ('May 2027 budget', B([5])), ('May 2026', A(2026, [5])), ('YTD May 2027', A(2027, range(1, 6))), ('YTD budget', B(range(1, 6))), ('YTD 2026', A(2026, range(1, 6))), ('2026', A(2026, range(1, 13))), ('Budget 2027', B(range(1, 13)))):
        r, gp, e = s(rs, ['Revenue']), s(rs, ['Revenue', 'Product cost']), s(rs); print(f'{t:16} revenue {r:>12,}  gross profit {gp:>11,}  margin {gp/r:.1%}  EBITDA {e:>10,}')
    j = [(a, v) for d, a, v in y27(6)]; print('June: YTD revenue', s(j, ['Revenue']), 'EBITDA', s(j), 'June EBITDA', s(j[-11:]))
    print('ledger rows', len(rows), 'EBITDA by month 2027', [s(A(2027, [m])) for m in range(1, 6)], 'budget', [s(B([m])) for m in range(1, 6)])
