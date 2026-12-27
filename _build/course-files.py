# Builds the two course files. Run: python workbook.py OUTDIR
import sys, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
out = sys.argv[1]
BLUE, PALE, GOLD = '12398F', 'E9EFFD', 'FFF1CC'
H = dict(font=Font(name='Calibri', bold=True, color='FFFFFF'), fill=PatternFill('solid', fgColor=BLUE), alignment=Alignment(horizontal='center', vertical='center', wrap_text=True))
def head(ws, r, vals, c=1):
    for i, v in enumerate(vals):
        x = ws.cell(r, c + i, v)
        for k, s in H.items(): setattr(x, k, s)
def title(ws, t, s):
    ws['A1'] = t; ws['A1'].font = Font(size=15, bold=True, color=BLUE); ws['A2'] = s; ws['A2'].font = Font(italic=True, color='46527A')
def fmt(ws, rng, f):
    for row in ws[rng]:
        for c in row: c.number_format = f
def inp(ws, rng):
    for row in ws[rng]:
        for c in row: c.font = Font(color='1F4FD8')
def tot(ws, r, n):
    for c in range(1, n + 1):
        x = ws.cell(r, c); x.font = Font(bold=True); x.fill = PatternFill('solid', fgColor=PALE); x.border = Border(top=Side(style='thin', color=BLUE))
N, P = '#,##0;(#,##0);-', '0.0%'

wb = Workbook(); ws = wb.active; ws.title = 'Read me'
title(ws, 'Lumora Software: month-end file, November 2026', 'A made-up company for the Marginova course "Claude for FP&A". No real client data.')
for i, (a, b) in enumerate([('Business', 'Subscription software for small logistics firms. Three plans, plus paid onboarding services.'), ('Currency and units', 'US dollars, whole dollars'), ('Period', 'November 2026 against budget'), ('Sheet: P&L Nov', 'Actual and budget for the month'), ('Sheet: Plans', 'Average paying customers and average monthly price by plan'), ('Sheet: Notes', 'What the budget owners said about their variances'), ('Sheet: MRR', 'Recurring revenue movements, December 2025 to November 2026'), ('Sheet: Cash', 'Opening cash, open invoices and known payments'), ('Colour code', 'Blue figures are typed in. Black figures are formulas.')]):
    ws.cell(4 + i, 1, a).font = Font(bold=True); ws.cell(4 + i, 2, b)
ws.column_dimensions['A'].width = 24; ws.column_dimensions['B'].width = 95

ws = wb.create_sheet('P&L Nov'); title(ws, 'Profit and loss, November 2026', 'US dollars. A negative variance reduces profit.')
head(ws, 4, ['Line', 'Actual', 'Budget', 'Variance', 'Variance %'])
rows = [('Subscription revenue', "=Plans!F9", "=Plans!G9", 1), ('Services revenue', 31000, 24000, 1), ('Total revenue', 'S5:6', None, 1),
 ('Hosting', 36900, 30100, -1), ('Support team', 33600, 33000, -1), ('Services delivery', 26400, 16800, -1), ('Payment fees', 8060, 8300, -1), ('Cost of sales', 'S8:11', None, -1), ('Gross profit', 'G', None, 1),
 ('Sales and marketing payroll', 61200, 62000, -1), ('Marketing programmes', 52400, 38000, -1), ('Product and engineering payroll', 79500, 84000, -1), ('Software tools', 9900, 9500, -1), ('Finance and admin payroll', 31000, 31000, -1), ('Professional fees', 14600, 8000, -1), ('Rent', 11000, 11000, -1), ('Operating costs', 'S14:20', None, -1), ('EBITDA', 'E', None, 1)]
for i, (n, a, b, s) in enumerate(rows):
    r = 5 + i; ws.cell(r, 1, n)
    for c, v in ((2, a), (3, b)):
        col = L(c)
        if isinstance(a, str) and a[0] == 'S': v = f"=SUM({col}{a[1:].split(':')[0]}:{col}{a.split(':')[1]})"
        elif a == 'G': v = f'={col}7-{col}12'
        elif a == 'E': v = f'={col}13-{col}21'
        ws.cell(r, c, v)
        if isinstance(v, int): ws.cell(r, c).font = Font(color='1F4FD8')
    ws.cell(r, 4, f'=B{r}-C{r}' if s > 0 else f'=C{r}-B{r}'); ws.cell(r, 5, f'=IF(C{r}=0,0,D{r}/ABS(C{r}))')
    if n in ('Total revenue', 'Cost of sales', 'Gross profit', 'Operating costs', 'EBITDA'): tot(ws, r, 5)
ws['A23'] = 'Gross margin'; ws['B23'] = '=B13/B7'; ws['C23'] = '=C13/C7'; ws['D23'] = '=B23-C23'
fmt(ws, 'B5:D22', N); fmt(ws, 'E5:E22', P); fmt(ws, 'B23:D23', P)
ws.column_dimensions['A'].width = 34
for c in 'BCDE': ws.column_dimensions[c].width = 14
ws.freeze_panes = 'B5'

ws = wb.create_sheet('Plans'); title(ws, 'Subscription revenue by plan, November 2026', 'Average paying customers x average monthly price')
head(ws, 4, ['Plan', 'Customers actual', 'Customers budget', 'Price actual', 'Price budget', 'Revenue actual', 'Revenue budget', 'Variance'])
for i, p in enumerate([('Starter', 510, 420, 85, 90), ('Growth', 296, 310, 415, 420), ('Enterprise', 38, 42, 2700, 2600)]):
    r = 6 + i
    for c, v in enumerate(p): ws.cell(r, 1 + c, v)
    ws.cell(r, 6, f'=B{r}*D{r}'); ws.cell(r, 7, f'=C{r}*E{r}'); ws.cell(r, 8, f'=F{r}-G{r}')
inp(ws, 'B6:E8'); ws['A9'] = 'Total'
for c in 'BCFGH': ws[f'{c}9'] = f'=SUM({c}6:{c}8)'
ws['D9'] = '=F9/B9'; ws['E9'] = '=G9/C9'; tot(ws, 9, 8); fmt(ws, 'B6:H9', N); fmt(ws, 'D9:E9', '#,##0.00')
for c in 'ABCDEFGH': ws.column_dimensions[c].width = 16

ws = wb.create_sheet('Notes'); title(ws, 'What the budget owners said', 'Collected by email, first week of December 2026')
head(ws, 4, ['Owner', 'Line', 'Note'])
for i, x in enumerate([('Head of Sales', 'Subscription revenue', 'Record month for new customers. The revenue miss is down to discounting.'),
 ('Head of Marketing', 'Marketing programmes', 'The whole overspend is the trade show that moved from October to November. The invoice was 9,500.'),
 ('CTO', 'Hosting', 'One-time data migration for a new enterprise customer, 3,200.'),
 ('CTO', 'Product and engineering payroll', 'One engineer role is open. The new person starts on 5 January.'),
 ('Head of Services', 'Services delivery', 'We used contractors for two onboarding projects because the team was full.'),
 ('Finance manager', 'Professional fees', 'Audit preparation of 6,600 was budgeted in December and invoiced in November.')]):
    for c, v in enumerate(x): ws.cell(5 + i, 1 + c, v).alignment = Alignment(wrap_text=True, vertical='top')
for c, w in zip('ABC', (20, 32, 90)): ws.column_dimensions[c].width = w

ws = wb.create_sheet('MRR'); title(ws, 'Monthly recurring revenue movements', 'US dollars. Sales and marketing cost is payroll plus programmes.')
head(ws, 4, ['Month', 'Opening MRR', 'New', 'Expansion', 'Contraction', 'Churn', 'Closing MRR', 'Opening customers', 'New customers', 'Lost customers', 'Closing customers', 'Sales and marketing cost'])
new = [9200, 8800, 9600, 10100, 9400, 9900, 9100, 8700, 9300, 9800, 9500, 9900]; ex = [3100, 2900, 3000, 3300, 3100, 2800, 2700, 2600, 2500, 2400, 2300, 2200]
co = [900, 1000, 900, 1100, 1200, 1200, 1300, 1400, 1500, 1600, 1700, 1800]; ch = [4200, 4300, 4100, 4600, 4800, 5000, 5300, 5500, 5900, 6200, 6800, 7300]
nc = [38, 36, 40, 41, 40, 43, 42, 41, 45, 48, 52, 58]; lc = [15, 15, 14, 17, 18, 19, 21, 22, 24, 26, 29, 33]
sm = [88400, 86900, 89200, 92300, 90800, 94100, 93500, 92700, 96400, 98900, 101200, 113600]
for i in range(12):
    r = 5 + i; ws.cell(r, 1, dt.date(2025 + (i > 0), 12 if i == 0 else i, 1)).number_format = 'mmm yyyy'
    ws.cell(r, 2, 204800 if i == 0 else f'=G{r-1}'); ws.cell(r, 8, 588 if i == 0 else f'=K{r-1}')
    for c, v in ((3, new[i]), (4, ex[i]), (5, -co[i]), (6, -ch[i]), (9, nc[i]), (10, -lc[i]), (12, sm[i])): ws.cell(r, c, v).font = Font(color='1F4FD8')
    ws.cell(r, 7, f'=SUM(B{r}:F{r})'); ws.cell(r, 11, f'=SUM(H{r}:J{r})')
ws['B5'].font = ws['H5'].font = Font(color='1F4FD8')
fmt(ws, 'B5:L16', N); ws['A17'] = '12 months'
for c in 'CDEFIJL': ws[f'{c}17'] = f'=SUM({c}5:{c}16)'
tot(ws, 17, 12); fmt(ws, 'B17:L17', N)
for c in range(1, 13): ws.column_dimensions[L(c)].width = 13
ws.freeze_panes = 'B5'

ws = wb.create_sheet('Cash'); title(ws, 'Cash inputs for the 13 weeks from Monday 30 November 2026', 'US dollars')
ws['A4'] = 'Opening cash, 30 November'; ws['D4'] = 412000; ws['A5'] = 'Minimum cash agreed with the bank'; ws['D5'] = 250000
head(ws, 7, ['Open invoices', 'Invoice due', 'Usually pays, days late', 'Amount'])
D = dt.date
for i, x in enumerate([('Atlas Freight', D(2026,12,4), 5, 46800), ('Borealis Cargo', D(2026,12,11), 0, 32400), ('Corvane Logistics', D(2026,12,15), 21, 58500), ('Delphi Haulage', D(2026,12,18), 10, 27300), ('Eastmark Shipping', D(2027,1,8), 30, 64800), ('Fernway Couriers', D(2027,1,15), 7, 31200)]):
    for c, v in enumerate(x): ws.cell(8 + i, 1 + c, v).font = Font(color='1F4FD8' if c else '000000')
    ws.cell(8 + i, 2).number_format = 'd mmm yyyy'
head(ws, 16, ['Regular and known items', 'When', 'Direction', 'Amount'])
for i, x in enumerate([('Card receipts, Starter and Growth plans', 'Every week, from week 1', 'In', 38500), ('Enterprise monthly invoices, issued from December', 'Weeks 8 and 12', 'In', 88000), ('Payroll, all teams', 'Weeks 4, 9 and 13', 'Out', 205300), ('Hosting', 'Weeks 2, 6 and 10', 'Out', 35200), ('Suppliers, tools, rent and fees', 'Every week, from week 1', 'Out', 13800), ('Marketing programmes', 'Weeks 3, 7 and 11', 'Out', 38000), ('Trade show final invoice', 'Week 2', 'Out', 9500), ('Sales tax payment', 'Week 8', 'Out', 41000), ('Annual insurance', 'Week 6', 'Out', 24000)]):
    for c, v in enumerate(x): ws.cell(17 + i, 1 + c, v)
    ws.cell(17 + i, 4).font = Font(color='1F4FD8')
fmt(ws, 'D4:D5', N); fmt(ws, 'D8:D25', N)
for c, w in zip('ABCD', (50, 26, 24, 14)): ws.column_dimensions[c].width = w
wb.save(f'{out}/lumora-month-end.xlsx')

# --- forecast model, with six mistakes planted for the audit lesson ---
bad = '--clean' not in sys.argv
wb = Workbook(); a = wb.active; a.title = 'Drivers'; title(a, 'Lumora Software: 12-month forecast drivers', 'US dollars. Change blue cells only.')
head(a, 4, ['Driver', 'Starter', 'Growth', 'Enterprise'])
for i, x in enumerate([('Opening customers', 528, 294, 37), ('New customers a month', 48, 9, 1), ('Monthly churn, %', .045, .022, .012), ('Average monthly price', 85, 415, 2700)]):
    for c, v in enumerate(x): a.cell(5 + i, 1 + c, v)
inp(a, 'B5:D8'); fmt(a, 'B7:D7', P); fmt(a, 'B8:D8', N)
head(a, 11, ['Cost driver', 'Value'])
for i, (n, v, f) in enumerate([('Services revenue a month', 28000, N), ('Services delivery, % of services revenue', .78, P), ('Hosting, % of subscription revenue', .13, P), ('Payment fees, % of subscription revenue', .03, P), ('Support payroll a month', 33600, N), ('Sales and marketing payroll a month', 61200, N), ('Marketing programmes a month', 38000, N), ('Engineering payroll a month', 79500, N), ('New engineer, annual salary cost', 132000, N), ('Software tools a month', 9900, N), ('Admin payroll a month', 31000, N), ('Professional fees a month', 8000, N), ('Rent a month', 11000, N), ('Opening cash', 412000, N)]):
    a.cell(12 + i, 1, n); x = a.cell(12 + i, 2, v); x.number_format = f; x.font = Font(color='1F4FD8')
a.column_dimensions['A'].width = 44
for c in 'BCD': a.column_dimensions[c].width = 14
m = wb.create_sheet('Forecast'); title(m, 'Forecast, December 2026 to November 2027', 'US dollars')
head(m, 4, ['Line'] + [dt.date(2026 + (i > 0), 12 if i == 0 else i, 1) for i in range(12)] + ['12 months'])
for c in range(2, 14): m.cell(4, c).number_format = 'mmm yy'
lab = {5: 'Starter customers', 6: 'Growth customers', 7: 'Enterprise customers', 9: 'Starter revenue', 10: 'Growth revenue', 11: 'Enterprise revenue', 12: 'Subscription revenue', 13: 'Services revenue', 14: 'Total revenue', 16: 'Hosting', 17: 'Support team', 18: 'Services delivery', 19: 'Payment fees', 20: 'Cost of sales', 21: 'Gross profit', 23: 'Sales and marketing payroll', 24: 'Marketing programmes', 25: 'Engineering payroll', 26: 'Software tools', 27: 'Admin payroll', 28: 'Professional fees', 29: 'Rent', 30: 'Operating costs', 31: 'EBITDA', 33: 'Opening cash', 34: 'Closing cash', 36: 'Check: cash movement equals EBITDA'}
for r, n in lab.items(): m.cell(r, 1, n)
for i in range(12):
    c, p = L(2 + i), L(1 + i)
    for r, d in ((5, 'B'), (6, 'C'), (7, 'D')):
        prev = f'Drivers!${d}$5' if i == 0 else f'{p}{r}'
        m[f'{c}{r}'] = f'={prev}+Drivers!${d}$6-{prev}*Drivers!${d}$7'
        m[f'{c}{r+4}'] = f'={c}{r}*Drivers!${d}$8'
    m[f'{c}12'] = f'=SUM({c}9:{c}11)'; m[f'{c}13'] = '=Drivers!$B$12'; m[f'{c}14'] = f'={c}12+{c}13'
    m[f'{c}16'] = f'={c}12*Drivers!$B$14'; m[f'{c}17'] = '=Drivers!$B$16'; m[f'{c}18'] = f'={c}13*Drivers!$B$13'; m[f'{c}19'] = f'={c}12*Drivers!$B$15'
    m[f'{c}20'] = f'=SUM({c}16:{c}19)'; m[f'{c}21'] = f'={c}14-{c}20'
    m[f'{c}23'] = '=Drivers!$B$17'; m[f'{c}24'] = '=Drivers!$B$18'; m[f'{c}25'] = '=Drivers!$B$19' + ('+Drivers!$B$20/12' if i else '')
    m[f'{c}26'] = '=Drivers!$B$21'; m[f'{c}27'] = '=Drivers!$B$22'; m[f'{c}28'] = '=Drivers!$B$23'; m[f'{c}29'] = '=Drivers!$B$24'
    m[f'{c}30'] = f'=SUM({c}23:{c}29)'; m[f'{c}31'] = f'={c}21-{c}30'
    m[f'{c}33'] = '=Drivers!$B$25' if i == 0 else f'={p}34'; m[f'{c}34'] = f'={c}33+{c}31'
    m[f'{c}36'] = f'=IF(ABS({c}34-{c}33-{c}31)<1,"OK","ERROR")'
if bad:
    m['E10'] = 131500                                                   # 1 typed over a formula (March)
    for i in range(12): m[f'{L(2+i)}30'] = f'=SUM({L(2+i)}23:{L(2+i)}28)'   # 2 rent left out of the total
    m['G5'] = '=F5+Drivers!$B$6+F5*Drivers!$B$7'                        # 3 churn added in May
    for i in range(1, 12): m[f'{L(2+i)}25'] = '=Drivers!$B$19+Drivers!$B$20'  # 4 annual salary charged monthly
    for i in range(6, 12): m[f'{L(2+i)}19'] = f'={L(2+i)}12*Drivers!$B$14'    # 5 fees pick up the hosting rate from June
    for i in range(12): m[f'{L(2+i)}36'] = 'OK'                         # 6 check is typed text
for r in lab:
    if r in (5, 6, 7, 33, 34, 36): continue
    m[f'N{r}'] = f'=SUM(B{r}:M{r})'
for r in (12, 14, 20, 21, 30, 31, 34): tot(m, r, 14)
fmt(m, 'B5:N34', N); m.column_dimensions['A'].width = 36
for c in range(2, 15): m.column_dimensions[L(c)].width = 12
m.freeze_panes = 'B5'
wb.save(f"{out}/lumora-forecast-model{'' if bad else '-corrected'}.xlsx")
