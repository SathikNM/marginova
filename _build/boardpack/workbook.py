"""Builds downloads/marginova-board-pack.xlsx, the numbers behind the sample board pack, and checks them.
  python3 workbook.py    needs openpyxl and LibreOffice
The inputs come from model.py. Everything else in the file is a formula. After LibreOffice has worked the
formulas out, the main results are compared with model.py, which works them out on its own."""
import subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from openpyxl import Workbook, load_workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from copy import copy
from workbooks import Sheet, readme, fill, L, N, P
from model import *

M = model(); W, N27 = weeks(M), y27(M)
OUT = HERE.parent.parent / 'downloads' / 'marginova-board-pack.xlsx'
wb = Workbook()
readme(wb, 'Board pack workbook', ['Open “Setup” and choose the first and last month. Profit, variance and measures change at once.', 'Type your own numbers over the blue cells in “Actual”, “Budget” and “Last year”, then in the two cash sheets.', 'Look at “Checks”. Every line must say OK before you use a number in your pack.'],
       [('Setup', 'Period, tax rate, bank limits and minimum cash'), ('Profit', 'Actual against budget and last year, for the period you choose and for the full year'), ('Variance', 'Volume, mix, price and cost by product, and the steps from budget to actual EBITDA'), ('Measures', 'Margins, cash days, net debt and the two bank tests'), ('Actual, Budget, Last year', 'Monthly units, revenue, costs and overheads'), ('Cash actual, Cash budget', 'Monthly balance sheet and cash flow'), ('13 weeks', 'Weekly cash with a test for late payment'), ('2027', 'The proposed budget with a low and a high case'), ('Checks', 'Eight tests that compare the sheets with each other')],
       [('Money', 'US$ thousands, rounded to whole thousands.'), ('Months 10 to 12', 'In “Actual” and “Cash actual”, October to December are the forecast.'), ('Effect', 'The effect on profit: plus is good and minus is bad.')])
X1, DY = '#,##0.0;(#,##0.0);"-"', '0'
EFF = '+#,##0;-#,##0;0'
yr = range(12); col = lambda m: L(m + 2)

su = Sheet(wb, 'Setup', 'Setup', 'Choose the period here. Every report sheet follows.', [44, 14, 62])
SET = [('First month (1 to 12)', 1, '0', 'For the third quarter, use 7'), ('Last month (1 to 12)', 9, '0', 'Months after this one are forecast'), ('Tax rate', .2, '0.0%', ''), ('Minimum cash', MINCASH, '#,##0', 'Agreed with the board'), ('Net debt to EBITDA, at most', COV, '0.00"x"', 'Bank limit'), ('Debt service cover, at least', COV_DSCR, '0.00"x"', 'Bank limit'), ('Share of receipts that arrive one week late', LATE, '0%', 'Used in “13 weeks”'), ('Interest rate on the loan', .075, '0.0%', '')]
su.head(4, ['', 'Value', ''])
for i, (a, v, f, note) in enumerate(SET): su.put(5 + i, 1, a); su.put(5 + i, 2, v, f, 'in'); su.put(5 + i, 3, '   ' + note, color='666666')
dv = DataValidation(type='whole', operator='between', formula1='1', formula2='12'); su.ws.add_data_validation(dv); dv.add('B5:B6')
FROM, TO, TAX, MINC, CV, DS, LT, IR = (f'Setup!$B${5 + i}' for i in range(8))

rows = {}
def months(name, title, s):
    sh = Sheet(wb, name, title, 'Monthly figures, US$ thousands. Units are machines, cases and contracts.', [28] + [9] * 12 + [11]); sh.ws.freeze_panes = 'B5'
    sh.head(4, [''] + MON + ['Year']); r_ = 5
    def block(lbl, data, key, fmt=N, kind='in', tot=True):
        nonlocal r_
        sh.put(r_, 1, lbl); rows[key] = r_
        for m in yr: sh.put(r_, 2 + m, data[m], fmt, kind)
        if tot: sh.put(r_, 14, f'=SUM(B{r_}:M{r_})', fmt)
        r_ += 1
    def total(lbl, key, f): block(lbl, [f(col(m)) for m in yr], key, kind=None); sh.total(r_ - 1)
    for d in range(3): block(DIV[d] + ', units', s['units'][d], f'u{d}')
    for d in range(3): block(DIV[d] + ', revenue', s['drev'][d], f'r{d}')
    total('Revenue', 'rev', lambda c: f'=SUM({c}{rows["r0"]}:{c}{rows["r2"]})')
    for d in range(3): block(DIV[d] + ', cost', s['dcos'][d], f'c{d}')
    total('Cost of sales', 'cos', lambda c: f'=SUM({c}{rows["c0"]}:{c}{rows["c2"]})')
    total('Gross profit', 'gp', lambda c: f'={c}{rows["rev"]}-{c}{rows["cos"]}')
    for i, o in enumerate(OPEX): block(o, s['dopex'][i], f'o{i}')
    total('Overheads', 'opex', lambda c: f'=SUM({c}{rows["o0"]}:{c}{rows["o4"]})')
    total('EBITDA', 'ebitda', lambda c: f'={c}{rows["gp"]}-{c}{rows["opex"]}')
    block('Depreciation', s['da'], 'da')
    src = {'Actual': 'Cash actual', 'Budget': 'Cash budget'}.get(name)
    if src: block('Interest', [f"=ROUND('{src}'!{L(m + 2)}11*{IR}/12,0)" for m in yr], 'int', kind='link')
    else: block('Interest', s['int'], 'int')
    block('Tax', [f'=ROUND(({col(m)}{rows["ebitda"]}-{col(m)}{rows["da"]}-{col(m)}{rows["int"]})*{TAX},0)' for m in yr], 'tax', kind=None)
    total('Net profit', 'np', lambda c: f'={c}{rows["ebitda"]}-{c}{rows["da"]}-{c}{rows["int"]}-{c}{rows["tax"]}')
    return sh
# report sheets come first in the file, so create them now and fill them after the inputs
pf = Sheet(wb, 'Profit', 'Profit against budget', 'The period follows “Setup”', [28, 11, 11, 11, 10, 11, 3, 13, 11, 11, 10, 11])
va = Sheet(wb, 'Variance', 'What moved profit', 'The period follows “Setup”', [30] + [12] * 8)
me = Sheet(wb, 'Measures', 'Key measures', 'The period follows “Setup”. Balances are at the last month.', [44, 13, 13, 13, 50])
A_ = months('Actual', 'Actual to September, then forecast', M['ac']); months('Budget', 'Budget 2026', M['bu']); months('Last year', 'Actual 2025', M['py'])

CB = {}
def cash(name, pl_, b, c, title):
    sh = Sheet(wb, name, title, 'Column B is the opening position at 31 December 2025', [34, 11] + [9] * 12 + [11]); sh.ws.freeze_panes = 'C5'
    sh.head(4, ['', 'Opening'] + MON + ['Year']); q = lambda m: L(m + 3); pv = lambda m: L(m + 2); R_ = CB
    for i, (k, lbl) in enumerate([('fa', 'Equipment and vehicles'), ('inv', 'Stock'), ('ar', 'Owed by customers'), ('cash', 'Cash'), ('ap', 'Owed to suppliers'), ('accr', 'Other amounts owed'), ('debt', 'Bank loan'), ('eq', 'Shareholders’ equity')]):
        r_ = 5 + i; R_[k] = r_; sh.put(r_, 1, lbl); sh.put(r_, 2, OPEN[k], N, 'in')
    f = {'fa': lambda m: f'={pv(m)}5+{q(m)}22-{pl_}!{col(m)}{rows["da"]}', 'debt': lambda m: f'={pv(m)}11-{q(m)}23', 'eq': lambda m: f'={pv(m)}12+{pl_}!{col(m)}{rows["np"]}-{q(m)}24', 'cash': lambda m: f'={pv(m)}8+{q(m)}37'}
    for m in yr:
        for k in CB:
            if k in f: sh.put(CB[k], 3 + m, f[k](m), N)
            else: sh.put(CB[k], 3 + m, b[k][m], N, 'in')
        sh.put(14, 3 + m, f'={q(m)}5+{q(m)}6+{q(m)}7+{q(m)}8-SUM({q(m)}9:{q(m)}12)', '0')
    sh.put(14, 1, 'Check: assets less everything owed and equity'); sh.put(14, 2, '=B5+B6+B7+B8-SUM(B9:B12)', '0')
    for r_, lbl, d in [(22, 'Spending on projects', [-x for x in c['capex']]), (23, 'Loan repaid', [-x for x in c['repay']]), (24, 'Dividend', [-x for x in c['div']])]:
        sh.put(r_, 1, lbl)
        for m in yr: sh.put(r_, 3 + m, d[m], N, 'in')
        sh.put(r_, 15, f'=SUM(C{r_}:N{r_})', N)
    sh.head(21, ['Decisions on cash', ''] + MON + ['Year']); sh.head(26, ['Cash flow', ''] + MON + ['Year'])
    fl = [('EBITDA', lambda m: f'={pl_}!{col(m)}{rows["ebitda"]}'), ('Customers', lambda m: f'={pv(m)}7-{q(m)}7'), ('Stock', lambda m: f'={pv(m)}6-{q(m)}6'), ('Suppliers and other amounts owed', lambda m: f'={q(m)}9-{pv(m)}9+{q(m)}10-{pv(m)}10'), ('Operating cash', lambda m: f'=SUM({q(m)}27:{q(m)}30)'),
          ('Tax', lambda m: f'=-{pl_}!{col(m)}{rows["tax"]}'), ('Interest', lambda m: f'=-{pl_}!{col(m)}{rows["int"]}'), ('Projects', lambda m: f'=-{q(m)}22'), ('Loan repaid', lambda m: f'=-{q(m)}23'), ('Dividend', lambda m: f'=-{q(m)}24'), ('Change in cash', lambda m: f'=SUM({q(m)}31:{q(m)}36)')]
    for i, (lbl, g) in enumerate(fl):
        sh.put(27 + i, 1, lbl)
        for m in yr: sh.put(27 + i, 3 + m, g(m), N)
        sh.put(27 + i, 15, f'=SUM(C{27 + i}:N{27 + i})', N)
        if lbl in ('Operating cash', 'Change in cash'): sh.total(27 + i, 15)
    sh.head(16, ['Days', ''] + MON); 
    for i, (lbl, k, base) in enumerate([('Customers take to pay', 7, 'rev'), ('Stock is held', 6, 'cos'), ('We take to pay suppliers', 9, 'cos')]):
        sh.put(17 + i, 1, lbl)
        for m in yr:
            this = f"SUM({pl_}!{col(max(0, m - 2))}{rows[base]}:{col(m)}{rows[base]})"; last = '' if m >= 2 else f"+SUM('Last year'!{col(10 + m)}{rows[base]}:M{rows[base]})"
            sh.put(17 + i, 3 + m, f'=91*{q(m)}{k}/({this}{last})', '0.0')
    return sh
ca = cash('Cash actual', 'Actual', M['ab'], M['acf'], 'Balance sheet and cash, actual and forecast'); cash('Cash budget', 'Budget', M['bb'], M['bc'], 'Balance sheet and cash, budget')

def per(sheet, key): r_ = rows[key]; return f"SUMPRODUCT((COLUMN('{sheet}'!$B${r_}:$M${r_})-1>={FROM})*(COLUMN('{sheet}'!$B${r_}:$M${r_})-1<={TO})*'{sheet}'!$B${r_}:$M${r_})"
yrf = lambda sheet, key: f"'{sheet}'!N{rows[key]}"
# ---------- Profit ----------
pf.put(3, 2, 'Chosen period', bold=True); pf.put(3, 8, 'Full year', bold=True)
pf.head(4, ['', 'Actual', 'Budget', 'Effect', 'Change', 'Last year', '', 'Actual and forecast', 'Budget', 'Effect', 'Change', 'Last year'])
PL = [(DIV[0], 'r0', 1), (DIV[1], 'r1', 1), (DIV[2], 'r2', 1), ('Revenue', 'rev', 1), ('Cost of sales', 'cos', -1), ('Gross profit', 'gp', 1)] + [(o, f'o{i}', -1) for i, o in enumerate(OPEX)] + [('Overheads', 'opex', -1), ('EBITDA', 'ebitda', 1), ('Depreciation', 'da', -1), ('Interest', 'int', -1), ('Tax', 'tax', -1), ('Net profit', 'np', 1)]
PR_ = {}
for i, (lbl, k, sgn) in enumerate(PL):
    r_ = 5 + i; PR_[k] = r_; pf.put(r_, 1, lbl)
    for c0, g in ((2, per), (8, yrf)):
        a, b, e = L(c0), L(c0 + 1), c0 + 2
        pf.put(r_, c0, '=' + g('Actual', k), N); pf.put(r_, c0 + 1, '=' + g('Budget', k), N); pf.put(r_, e, f'={a}{r_}-{b}{r_}' if sgn > 0 else f'={b}{r_}-{a}{r_}', EFF); pf.put(r_, e + 1, f'=IF({b}{r_}=0,0,{a}{r_}/{b}{r_}-1)', P); pf.put(r_, e + 2, '=' + g('Last year', k), N)
    if k in ('rev', 'gp', 'opex', 'ebitda', 'np'): pf.total(r_)
r_ = 5 + len(PL) + 1; pf.put(r_, 1, 'Gross margin'); pf.put(r_ + 1, 1, 'EBITDA margin')
for c in (2, 3, 6, 8, 9, 12):
    for j, k in enumerate(('gp', 'ebitda')): pf.put(r_ + j, c, f'={L(c)}{PR_[k]}/{L(c)}{PR_["rev"]}', '0.0%')
ch = LineChart(); ch.title = 'EBITDA by month'; ch.height, ch.width = 7.5, 22
for nm in ('Actual', 'Budget'): ch.add_data(Reference(wb[nm], min_col=1, max_col=13, min_row=rows['ebitda']), from_rows=True, titles_from_data=True)
ch.set_categories(Reference(wb['Actual'], min_col=2, max_col=13, min_row=4))
from openpyxl.chart.series import SeriesLabel
for s_, nm, c in zip(ch.series, ('Actual and forecast', 'Budget'), ('2158D9', 'A9BDEB')): s_.tx = SeriesLabel(v=nm); s_.graphicalProperties.line.solidFill = c; s_.smooth = False
ch.y_axis.scaling.min = 100; ch.y_axis.number_format = '0'; ch.x_axis.delete = ch.y_axis.delete = False; ch.legend.position = 'b'; pf.ws.add_chart(ch, f'A{r_ + 3}')
# ---------- Variance ----------
va.head(4, ['Per unit', 'Units actual', 'Units budget', 'Price actual', 'Price budget', 'Cost actual', 'Cost budget', 'Margin budget'])
for d in range(3):
    r_ = 5 + d; va.put(r_, 1, DIV[d]); va.put(r_, 2, '=' + per('Actual', f'u{d}'), N); va.put(r_, 3, '=' + per('Budget', f'u{d}'), N)
    for c, sh, k, u in ((4, 'Actual', 'r', 'B'), (5, 'Budget', 'r', 'C'), (6, 'Actual', 'c', 'B'), (7, 'Budget', 'c', 'C')): va.put(r_, c, f'={per(sh, k + str(d))}/{u}{r_}', '#,##0.000')
    va.put(r_, 8, f'=E{r_}-G{r_}', '#,##0.000')
va.put(8, 1, 'Budget gross margin, all products'); va.put(8, 8, f'=Profit!C{PR_["gp"]}/Profit!C{PR_["rev"]}', '0.0%')
va.head(11, ['Effect on gross profit', 'Budget', 'Volume', 'Mix', 'Price', 'Cost', 'Actual', 'Change', 'Check'])
for d in range(3):
    r_, u = 12 + d, 5 + d; va.put(r_, 1, DIV[d])
    for c, f_ in ((2, f'=C{u}*H{u}'), (3, f'=(B{u}-C{u})*E{u}*$H$8'), (4, f'=(B{u}-C{u})*H{u}-C{r_}'), (5, f'=(D{u}-E{u})*B{u}'), (6, f'=-(F{u}-G{u})*B{u}'), (7, f'=B{u}*(D{u}-F{u})'), (8, f'=G{r_}-B{r_}'), (9, f'=ROUND(H{r_}-SUM(C{r_}:F{r_}),3)')): va.put(r_, c, f_, X1 if c < 9 else '0')
va.put(15, 1, 'Total')
for c in range(2, 10): va.put(15, c, f'=SUM({L(c)}12:{L(c)}14)', X1 if c < 9 else '0')
va.total(15)
va.head(18, ['From budget to actual EBITDA', 'Effect', 'Running total']); ST = [('Budget EBITDA', f'=Profit!C{PR_["ebitda"]}'), ('Volume', '=C15'), ('Mix', '=D15'), ('Price', '=E15'), ('Cost', '=F15')] + [(o, f'=Profit!D{PR_[f"o{i}"]}') for i, o in enumerate(OPEX)]
for i, (a, f_) in enumerate(ST): va.put(19 + i, 1, a); va.put(19 + i, 2, f_, X1); va.put(19 + i, 3, '=B19' if i == 0 else f'=C{18 + i}+B{19 + i}', X1)
va.put(29, 1, 'Actual EBITDA'); va.put(29, 2, f'=Profit!B{PR_["ebitda"]}', X1); va.put(29, 3, '=C28', X1); va.total(29, 3)
# ---------- Measures ----------
me.head(4, ['', 'Actual', 'Budget', 'Limit', 'How it is worked out'])
at_ = lambda s, r_: f"INDEX('{s}'!$C${r_}:$N${r_},{TO})"
ltm = lambda s, k: f"(SUMPRODUCT((COLUMN('{s}'!$B${rows[k]}:$M${rows[k]})-1<={TO})*'{s}'!$B${rows[k]}:$M${rows[k]})+SUMPRODUCT((COLUMN('Last year'!$B${rows[k]}:$M${rows[k]})-1>{TO})*'Last year'!$B${rows[k]}:$M${rows[k]}))"
pr = lambda c, a, b: f'=Profit!{c}{PR_[a]}/Profit!{c}{PR_[b]}'
def both(r_, lbl, f_, fmt, how, lim=None): 
    me.put(r_, 1, lbl); me.put(r_, 2, f_('B', 'Cash actual', 'Actual'), fmt); me.put(r_, 3, f_('C', 'Cash budget', 'Budget'), fmt); me.put(r_, 5, '   ' + how, color='666666')
    if lim: me.put(r_, 4, '=' + lim, fmt)
both(5, 'Gross margin', lambda c, s, p_: pr(c, 'gp', 'rev'), '0.0%', 'Gross profit ÷ revenue'); both(6, 'EBITDA margin', lambda c, s, p_: pr(c, 'ebitda', 'rev'), '0.0%', 'EBITDA ÷ revenue'); both(7, 'Overheads to revenue', lambda c, s, p_: pr(c, 'opex', 'rev'), '0.0%', 'Overheads ÷ revenue'); both(8, 'Service share of revenue', lambda c, s, p_: pr(c, 'r2', 'rev'), '0.0%', 'Service contracts ÷ revenue')
both(9, 'Days customers take to pay', lambda c, s, p_: '=' + at_(s, 17), '0', 'Customers ÷ last three months of revenue × 91'); both(10, 'Days of stock', lambda c, s, p_: '=' + at_(s, 18), '0', 'Stock ÷ last three months of cost of sales × 91'); both(11, 'Days we take to pay suppliers', lambda c, s, p_: '=' + at_(s, 19), '0', 'Suppliers ÷ last three months of cost of sales × 91')
both(12, 'Cash', lambda c, s, p_: '=' + at_(s, 8), N, 'At the last month', MINC); both(13, 'Net debt', lambda c, s, p_: f'={at_(s, 11)}-{at_(s, 8)}', N, 'Bank loan less cash'); both(14, 'EBITDA, last 12 months', lambda c, s, p_: '=' + ltm(p_, 'ebitda'), N, 'This year to the last month, plus the rest of last year')
both(15, 'Net debt to EBITDA', lambda c, s, p_: f'={c}13/{c}14', '0.00"x"', 'Must stay below the limit', CV); both(16, 'Debt service cover', lambda c, s, p_: f"=({c}14-{ltm(p_, 'tax')})/({ltm(p_, 'int')}+'{s}'!O23)", '0.00"x"', '(EBITDA less tax) ÷ (interest plus 12 months of loan repayments)', DS)
both(17, 'EBITDA could fall by this much before we break the limit', lambda c, s, p_: f'={c}14-{c}13/{CV}', N, 'Last 12 months of EBITDA less net debt ÷ limit'); me.ws.column_dimensions['A'].width = 54; me.ws.column_dimensions['E'].width = 60
# ---------- 13 weeks ----------
wk = Sheet(wb, '13 weeks', 'Cash for the next 13 weeks', 'Week 1 starts on 1 October 2026. Week 13 includes 31 December.', [34] + [9] * 13 + [11]); wk.head(4, ['Week'] + [str(i + 1) for i in range(13)] + ['Total'])
WR = [('From customers', 'rec'), ('Suppliers', 'sup'), ('Payroll', 'pay'), ('Other overheads', 'ovh'), ('Projects', 'cap'), ('Tax', 'tax'), ('Loan and interest', 'bank')]
wk.put(5, 1, 'Opening cash')
for i in range(13): wk.put(5, 2 + i, "='Cash actual'!K8" if i == 0 else f'={L(1 + i)}14', N, 'link' if i == 0 else None)
for j, (lbl, k) in enumerate(WR):
    wk.put(6 + j, 1, lbl); wk.put(6 + j, 15, f'=SUM(B{6 + j}:N{6 + j})', N)
    for i in range(13): wk.put(6 + j, 2 + i, W['L'][k][i], N, 'in')
for lbl, r_, g in (('Net change', 13, lambda c, i: f'=SUM({c}6:{c}12)'), ('Closing cash', 14, lambda c, i: f'={c}5+{c}13'), ('Closing cash if receipts are late', 16, lambda c, i: f'={c}14-ROUND({c}6*{LT},0)'), ('Above the minimum', 17, lambda c, i: f'={c}14-{MINC}'), ('Above the minimum if receipts are late', 18, lambda c, i: f'={c}16-{MINC}')):
    wk.put(r_, 1, lbl)
    for i in range(13): wk.put(r_, 2 + i, g(L(2 + i), i), N)
wk.put(13, 15, '=SUM(B13:N13)', N); wk.total(14)
wk.ws.conditional_formatting.add('B17:N18', CellIsRule(operator='lessThan', formula=['0'], fill=fill('F4C9CA')))
ch = LineChart(); ch.title = 'Cash by week'; ch.height, ch.width = 7.5, 24
for r_, c in ((14, '2158D9'), (16, 'F0AE1B')): ch.add_data(Reference(wk.ws, min_col=1, max_col=14, min_row=r_), from_rows=True, titles_from_data=True); ch.series[-1].graphicalProperties.line.solidFill = c; ch.series[-1].smooth = False
ch.set_categories(Reference(wk.ws, min_col=2, max_col=14, min_row=4)); ch.x_axis.delete = ch.y_axis.delete = False; ch.y_axis.number_format = '#,##0'; ch.legend.position = 'b'; wk.ws.add_chart(ch, 'A20')
# ---------- 2027 ----------
y = Sheet(wb, '2027', 'The 2027 budget and two other cases', 'Change the blue cells to test your own case', [40, 13, 13, 13, 15]); y.head(4, ['', 'Low case', 'Budget', 'High case', '2026 forecast']); K = ['low', 'base', 'high']; z = {}
def yl(r_, lbl, v, fmt=N, kind=None, last=None):
    y.put(r_, 1, lbl)
    for i, k in enumerate(K): y.put(r_, 2 + i, v(L(2 + i), k), fmt, kind)
    if last: y.put(r_, 5, last, fmt, 'link')
NM = [('Equipment units', 'eq', 0), ('Equipment price', 'eq', 1), ('Equipment unit cost', 'eq', 2), ('Consumables cases', 'co', 0), ('Consumables price', 'co', 1), ('Consumables cost a case', 'co', 2), ('Average service contracts', 'se', 0), ('Service fee a year', 'se', 1), ('Service cost a year', 'se', 2)]
for i, (lbl, d, j) in enumerate(NM):
    dd = {'eq': 0, 'co': 1, 'se': 2}[d]; u = f"Actual!N{rows[f'u{dd}']}" + ('/12' if d == 'se' else ''); last = '=' + (u if j == 0 else f"Actual!N{rows[('r' if j == 1 else 'c') + str(dd)]}/({u})")
    yl(5 + i, lbl, lambda c, k, d=d, j=j: C27[k][d][j], N if j == 0 else '#,##0.000', 'in', last)
for i, o in enumerate(OPEX): yl(15 + i, o, lambda c, k, i=i: C27[k]['opex'][i], N, 'in', f'=Actual!N{rows[f"o{i}"]}')
for r_, lbl, k_, last in ((20, 'Depreciation', None, f'=Actual!N{rows["da"]}'), (21, 'Spending on projects', 'capex', "='Cash actual'!O22"), (22, 'Cash released from customers and stock', 'wc', "=SUM('Cash actual'!O28:O30)"), (23, 'Dividend', 'div', "='Cash actual'!O24"), (24, 'Loan repaid', 800, "='Cash actual'!O23")): yl(r_, lbl, lambda c, k, k_=k_: 600 if k_ is None else 800 if k_ == 800 else C27[k][k_], N, 'in', last)
for d in range(3): yl(26 + d, DIV[d] + ', revenue', lambda c, k, d=d: f'=ROUND({c}{5 + 3 * d}*{c}{6 + 3 * d},0)', N, None, f'=Actual!N{rows[f"r{d}"]}')
yl(29, 'Revenue', lambda c, k: f'=SUM({c}26:{c}28)', N, None, f'=Actual!N{rows["rev"]}'); y.total(29)
yl(30, 'Cost of sales', lambda c, k: '=' + '+'.join(f'ROUND({c}{5 + 3 * d}*{c}{7 + 3 * d},0)' for d in range(3)), N, None, f'=Actual!N{rows["cos"]}'); yl(31, 'Gross profit', lambda c, k: f'={c}29-{c}30', N, None, f'=Actual!N{rows["gp"]}'); yl(32, 'Overheads', lambda c, k: f'=SUM({c}15:{c}19)', N, None, f'=Actual!N{rows["opex"]}'); yl(33, 'EBITDA', lambda c, k: f'={c}31-{c}32', N, None, f'=Actual!N{rows["ebitda"]}'); y.total(33)
yl(34, 'Interest', lambda c, k: '=' + '+'.join(f"3*ROUND(('Cash actual'!$N$11-{c}24*{i}/4)*{IR}/12,0)" for i in range(4)), N, None, f'=Actual!N{rows["int"]}'); yl(35, 'Tax', lambda c, k: f'=ROUND(({c}33-{c}20-{c}34)*{TAX},0)', N, None, f'=Actual!N{rows["tax"]}'); yl(36, 'Net profit', lambda c, k: f'={c}33-{c}20-{c}34-{c}35', N, None, f'=Actual!N{rows["np"]}'); y.total(36)
yl(37, 'Cash at year end', lambda c, k: f"='Cash actual'!$N$8+{c}33+{c}22-{c}21-{c}34-{c}35-{c}23-{c}24", N, None, "='Cash actual'!N8"); yl(38, 'Bank loan at year end', lambda c, k: f"='Cash actual'!$N$11-{c}24", N, None, "='Cash actual'!N11")
yl(39, 'Gross margin', lambda c, k: f'={c}31/{c}29', '0.0%', None, '=E31/E29'); yl(40, 'Net debt to EBITDA', lambda c, k: f'=({c}38-{c}37)/{c}33', '0.00"x"', None, '=(E38-E37)/E33'); yl(41, 'Debt service cover', lambda c, k: f'=({c}33-{c}35)/({c}34+{c}24)', '0.00"x"', None, '=(E33-E35)/(E34+E24)')
yl(42, 'Cash above the minimum?', lambda c, k: f'=IF({c}37>={MINC},"Yes","No")', None, None, f'=IF(E37>={MINC},"Yes","No")'); yl(43, 'Inside both bank limits?', lambda c, k: f'=IF(AND({c}40<={CV},{c}41>={DS}),"Yes","No")', None, None, f'=IF(AND(E40<={CV},E41>={DS}),"Yes","No")')
y.head(14, ['Overheads and cash', '', '', '', '']); y.head(25, ['Result', 'Low case', 'Budget', 'High case', '2026 forecast'])
for r_ in (42, 43):
    for c in range(2, 6): x = copy(y.ws.cell(r_, c).alignment); x.horizontal = 'right'; y.ws.cell(r_, c).alignment = x
# ---------- Checks ----------
ck = Sheet(wb, 'Checks', 'Checks', 'Every line must say OK', [66, 14, 10]); ck.head(4, ['', 'Difference', 'Result'])
CK = [('The actual balance sheet balances in every month', "=SUMPRODUCT(ABS('Cash actual'!B14:N14))"), ('The budget balance sheet balances in every month', "=SUMPRODUCT(ABS('Cash budget'!B14:N14))"), ('Opening cash plus the cash flow equals closing cash, actual', "='Cash actual'!B8+'Cash actual'!O37-'Cash actual'!N8"), ('Opening cash plus the cash flow equals closing cash, budget', "='Cash budget'!B8+'Cash budget'!O37-'Cash budget'!N8"), ('Volume, mix, price and cost add up to the change in gross profit', f'=ROUND(SUM(Variance!C15:F15)-Profit!D{PR_["gp"]},3)'), ('The steps from budget arrive at actual EBITDA', '=ROUND(Variance!C28-Variance!B29,3)'), ('The 13-week forecast ends at the December forecast', "='13 weeks'!N14-'Cash actual'!N8"), ('Revenue by product equals total revenue', f'=SUM(Profit!B5:B7)-Profit!B{PR_["rev"]}')]
for i, (a, f_) in enumerate(CK): ck.put(5 + i, 1, a); ck.put(5 + i, 2, f_, '0'); ck.put(5 + i, 3, f'=IF(ABS(B{5 + i})<0.5,"OK","Look")', bold=True, align='right')
ck.ws.conditional_formatting.add('C5:C12', CellIsRule(operator='equal', formula=['"OK"'], fill=fill('CFE8DE'))); ck.ws.conditional_formatting.add('C5:C12', CellIsRule(operator='equal', formula=['"Look"'], fill=fill('F4C9CA')))
wb.active = 0
tmp = Path(tempfile.mkdtemp()); wb.save(tmp / OUT.name); (tmp / 'o').mkdir()
subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{tmp}/u', '--convert-to', 'xlsx', '--outdir', str(tmp / 'o'), str(tmp / OUT.name)], check=True, capture_output=True)
(OUT).write_bytes((tmp / 'o' / OUT.name).read_bytes())

v = load_workbook(OUT, data_only=True); g = lambda s, c: v[s][c].value
for ws in v:
    for row in ws.iter_rows():
        for c in row: assert not (isinstance(c.value, str) and c.value.startswith('#')), (ws.title, c.coordinate, c.value)
S9 = lambda x: sum(x[:9]); a, b = M['ac'], M['bu']; p4 = pvm(b, a, 0, 9); T = []
for k in PR_:
    fld = {'r': 'drev', 'o': 'dopex'}.get(k[0]) if k[1:].isdigit() else None; val = lambda s: s[fld][int(k[1])] if fld else s[k]
    T += [(k + ' ' + c, g('Profit', f'{c}{PR_[k]}'), e) for c, e in (('B', S9(val(a))), ('C', S9(val(b))), ('F', S9(val(M['py']))), ('H', sum(val(a))), ('I', sum(val(b))))]
for d in range(3): T += [(f'{x}{d}', g('Variance', f'{c}{12 + d}'), p4[d][x]) for c, x in zip('CDEF', ('vol', 'mix', 'price', 'cost'))]
for m in yr: T += [(f'cash {m}', g('Cash actual', f'{L(m + 3)}8'), M['ab']['cash'][m]), (f'cash b {m}', g('Cash budget', f'{L(m + 3)}8'), M['bb']['cash'][m]), (f'eq {m}', g('Cash actual', f'{L(m + 3)}12'), M['ab']['eq'][m])]
for i in range(13): T += [(f'week {i}', g('13 weeks', f'{L(i + 2)}14'), W['cash'][i]), (f'late {i}', g('13 weeks', f'{L(i + 2)}16'), W['late'][i])]
for c, k in zip('BCD', K): T += [(f'27 {k} {n_}', g('2027', f'{c}{r_}'), N27[k][n_]) for r_, n_ in ((29, 'rev'), (33, 'ebitda'), (34, 'int'), (35, 'tax'), (37, 'cash'), (40, 'lev'), (41, 'dscr'))]
e12 = sum(M['py']['ebitda'][9:]) + S9(a['ebitda']); T += [('lev', g('Measures', 'B15'), (M['ab']['debt'][8] - M['ab']['cash'][8]) / e12)]
bad = [t_ for t_ in T if abs(t_[1] - t_[2]) > 1e-6]
assert not bad, bad[:8]
assert all(g('Checks', f'C{5 + i}') == 'OK' for i in range(len(CK)))
print(f'{OUT.name}: {len(T)} results agree with model.py, {len(CK)} checks say OK. Cover {g("Measures", "B16"):.3f}x, limit room {g("Measures", "B17"):.0f}')
