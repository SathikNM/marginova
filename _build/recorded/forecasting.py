# Builds the Rolling Forecasts and Scenarios files. Run: python forecasting.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
import excel_data as X
MON = 'mmm yy'; K1 = '#,##0.0;(#,##0.0);-'; months = [dt.date(2027 + (m > 11), m % 12 + 1, 1) for m in range(17)]; n = len(months)
up = lambda v, g: [round(x * g) for x in v]; year2 = lambda v, g: v + [round(x * g) for x in v[:5]]
u26 = {k: [round(v / p) for v in X.year(a)] for k, a, p in (('t', 4000, 410), ('p', 4010, 130), ('r', 4020, 60))}
BT, BP, BR = year2(up(u26['t'], 1.03), 1.03), year2(up(u26['p'], 1.12), 1.06), year2(up(u26['r'], 1.05), 1.03)
PAY = [248.9, 248.9, 248.9, 260.1, 273.5, 273.5, 273.5, 273.5, 278.8, 278.8, 278.8, 278.8, 278.8, 278.8, 278.8, 287.2, 287.2]
BE = [-77.1, -60.8, 34.9, 92.8, 153.8, 199.7, 181.7, 139.5, 47.7, 61.6, 119.0, 117.4]  # budget EBITDA by month, from the budgeting course
A = {'Tent units': [1060, 1150, 1480, 1795, 2050], 'Pack units': [2200, 2330, 2900, 3500, 4180], 'Repair units': [1080, 1115, 1330, 1490, 1700], 'Tent price': [410, 410, 424, 421, 418], 'Pack price': [130, 130, 132.6, 132, 131.5], 'Tent cost': [283, 283, 283, 283, 288], 'Payroll': [249.3, 248.4, 249.0, 260.9, 268.0], 'Marketing': [38.2, 40.5, 52.4, 61.8, 61.5], 'Delivery': [45.9, 47.5, 54.6, 61.9, 74.7]}
def months_row(w, r, first): head(w, r, [first] + months); [setattr(w.cell(r, c), 'number_format', MON) for c in range(2, n + 2)]
def row(w, r, label, f, fm=N, on=True, cream=False):
    w.cell(r, 1, label)
    for i in range(n):
        c = L(2 + i); v = f[i] if isinstance(f, list) and i < len(f) else None if isinstance(f, list) else f.replace('@', c)
        if on and v is not None: w[f'{c}{r}'] = v
        w[f'{c}{r}'].number_format = fm
    if cream: todo(w, f'B{r}:{L(n+1)}{r}', fm)
def make(path, done):
    b = Book('Pellwick Outdoor: rolling forecast', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands. Prices are in dollars.'), ('Actuals', 'January to May 2027, from the ledger'), ('Budget', 'Units, payroll and EBITDA from the 2027 budget, and a first look at 2028'), ('Scenarios', 'The drivers, in three versions. One cell picks which version is live'), ('Forecast', 'Actuals where we have them, drivers where we do not'), ('Impact', 'Which drivers matter'), ('Sensitivity', 'Two drivers at a time'), ('Accuracy', 'How good our forecasts have been')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; W = [24] + [9.5] * n
    w = b.sheet('Actuals', 'Actuals', 'Type a new month here when it closes', W, 'B5'); months_row(w, 4, 'Line')
    for i, (k, v) in enumerate(A.items()): row(w, 5 + i, k, v, '#,##0.0' if i > 5 or k == 'Pack price' else N)
    w = b.sheet('Budget', 'Budget', 'Units, then thousands of dollars', W, 'B5'); months_row(w, 4, 'Line'); row(w, 5, 'Tent units', BT); row(w, 6, 'Pack units', BP); row(w, 7, 'Repair units', BR); row(w, 8, 'Payroll', PAY, K1); row(w, 9, 'Rent', [40] * 6 + [42] * 11); row(w, 10, 'Software', [22.3] * 4 + [25.4] * 13, K1); row(w, 11, 'EBITDA in the budget', BE, K1); w['A13'] = '2028 is a first estimate. Nobody has approved it yet.'; w['A13'].font = Font(italic=True, color='46527A')
    w = b.sheet('Scenarios', 'Three versions of the same year', 'Change cell B4, and the whole forecast follows', [32, 14, 14, 14, 14, 62], 'B7'); put(w, 4, ['Scenario', 'Base']); w['B4'].font = Font(bold=True, color=BLUE); w['B4'].fill = fill(HEAD); w['B4'].alignment = Alignment(horizontal='center'); w['A4'].font = Font(bold=True); put(w, 5, ['Last month with actuals', dt.date(2027, 5, 1)]); w['B5'].number_format = MON; head(w, 6, ['Driver, from the next month', 'Live', 'Base', 'Upside', 'Downside', 'What has to be true'])
    S = [('Tent units, against budget', .95, 1, .86, P, 'Base: May continues. Upside: the June trade show works. Downside: the discounter opens nearby.'), ('Pack units, against budget', 1.08, 1.12, 1.02, P, 'Base: growth slows a little after May'), ('Tent price, dollars', 422, 426.4, 412, '#,##0.00', 'Base: the discount ends on 15 June. Downside: it does not'), ('Pack price, dollars', 131.5, 132.6, 130, '#,##0.00', 'Follows the tent offer'), ('Tent cost, dollars', 288, 286, 294, N, 'Upside: buying gets part of the rise back. Downside: a weaker dollar'), ('Delivery, dollars an order', 13.5, 12, 14, '#,##0.00', 'Upside: the courier drops the fuel charge'), ('Marketing, share of revenue', .047, .047, .047, P, 'The same in all three. We control it')]
    for i, (k, x, y, z, f, t) in enumerate(S):
        r = 7 + i; put(w, r, [k, None, x, y, z, t]); fmt(w, f'C{r}:E{r}', f); w[f'F{r}'].alignment = Alignment(indent=1); ans(w, f'B{r}', f'=INDEX(C{r}:E{r},MATCH($B$4,$C$6:$E$6,0))'); todo(w, f'B{r}:B{r}', f)
    if not done:
        for i in range(len(S)): w[f'B{7+i}'] = None
    head(w, 16, ['EBITDA, thousands', 'Live', 'Base', 'Upside', 'Downside']); put(w, 17, ['Full year 2027', '=Forecast!S22'] + (RES[0] if done else [])); put(w, 18, ['Next 12 months', '=Forecast!T22'] + (RES[1] if done else [])); put(w, 19, ['Against the budget of 1,010', '=B17-1010'] + (['=C17-1010', '=D17-1010', '=E17-1010'] if done else [])); fmt(w, 'B17:E19', N); todo(w, 'C17:E19')
    w = b.sheet('Forecast', 'Rolling forecast', 'US dollars, thousands. Income is plus, costs are minus.', W + [11, 11], 'B6'); months_row(w, 4, 'Line'); head(w, 4, ['2027', 'Next 12'], n + 2); row(w, 5, 'Status', '=IF(@$4<=Scenarios!$B$5,"Actual","Forecast")', 'General'); [setattr(w.cell(5, c), 'alignment', Alignment(horizontal='right')) for c in range(2, n + 2)]
    pick = lambda a, f: f'=IF(@$5="Actual",Actuals!@{a},{f})'
    row(w, 7, 'Tent units', pick(5, 'ROUND(Budget!@5*Scenarios!$B$7,0)'), on=done, cream=True); row(w, 8, 'Pack units', pick(6, 'ROUND(Budget!@6*Scenarios!$B$8,0)')); row(w, 9, 'Repair units', pick(7, 'Budget!@7')); row(w, 10, 'Tent price', pick(8, 'Scenarios!$B$9')); row(w, 11, 'Pack price', pick(9, 'Scenarios!$B$10'), '#,##0.0'); row(w, 12, 'Tent cost', pick(10, 'Scenarios!$B$11'))
    row(w, 14, 'Revenue', '=(@7*@10+@8*@11+@9*60)/1000'); row(w, 15, 'Product cost', '=-(@7*@12+@8*65+@9*24)/1000'); row(w, 16, 'Gross profit', '=@14+@15'); row(w, 17, 'Payroll', '=-IF(@$5="Actual",Actuals!@11,Budget!@8)'); row(w, 18, 'Marketing', '=-IF(@$5="Actual",Actuals!@12,@14*Scenarios!$B$13)'); row(w, 19, 'Delivery', '=-IF(@$5="Actual",Actuals!@13,20+Scenarios!$B$12*SUM(@7:@9)/2/1000)'); row(w, 20, 'Rent and software', '=-(Budget!@9+Budget!@10)'); row(w, 21, 'Operating costs', '=SUM(@17:@20)'); row(w, 22, 'EBITDA', '=@16+@21')
    row(w, 24, 'EBITDA in the budget', [f'=Budget!{L(2+i)}11' for i in range(12)]); row(w, 25, 'Better or worse', [f'={L(2+i)}22-{L(2+i)}24' for i in range(12)])
    for r in [7, 8, 9] + list(range(14, 23)): w[f'S{r}'] = f'=SUM(B{r}:M{r})'; w[f'T{r}'] = f'=SUM(G{r}:R{r})'; fmt(w, f'S{r}:T{r}', N)
    for r in (24, 25): w[f'S{r}'] = f'=SUM(B{r}:M{r})'; w[f'S{r}'].number_format = N
    for r in (14, 16, 21, 22, 25): total(w, r, n + 3)
    for r in (7, 8, 9, 15, 17, 18, 19, 20, 24): [setattr(w[f'{c}{r}'], 'font', Font(bold=True)) for c in 'ST']
    w.conditional_formatting.add('B5:R5', FormulaRule(formula=['B5="Forecast"'], font=Font(color=BLUE, bold=True)))
    w = b.sheet('Impact', 'What does 5% do?', 'Effect on EBITDA from June to December, US dollars, thousands', [34, 18, 18, 14, 4, 40], 'A5'); head(w, 4, ['If this moves by 5%', 'June to December', 'Effect on EBITDA', 'Rank'])
    I = [('Tent price', '=SUMPRODUCT(Forecast!G7:M7,Forecast!G10:M10)/1000', '=B5*5%'), ('Tent cost', '=SUMPRODUCT(Forecast!G7:M7,Forecast!G12:M12)/1000', '=B6*5%'), ('Pack price', '=SUMPRODUCT(Forecast!G8:M8,Forecast!G11:M11)/1000', '=B7*5%'), ('Payroll', '=-SUM(Forecast!G17:M17)', '=B8*5%'), ('Pack units', '=(B7-SUM(Forecast!G8:M8)*65/1000)', '=B9*5%'), ('Tent units', '=B5-B6', '=B10*5%'), ('Delivery', '=-SUM(Forecast!G19:M19)', '=B11*5%'), ('Marketing', '=-SUM(Forecast!G18:M18)', '=B12*5%'), ('Rent and software', '=-SUM(Forecast!G20:M20)', '=B13*5%')]
    for i, (k, f, g) in enumerate(I): r = 5 + i; put(w, r, [k, f], f=N); ans(w, f'C{r}', g); w[f'D{r}'] = f'=IF(C{r}="","",RANK(C{r},$C$5:$C$13))'; w[f'D{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'C5:C13', K1); w['F4'] = 'Units lines show gross profit, because more units also cost more'; w['F4'].font = Font(italic=True, color='46527A'); w['F4'].alignment = Alignment(wrap_text=True)
    w = b.sheet('Sensitivity', 'EBITDA 2027, if tent price and tent units move', 'US dollars, thousands. Pink is below what the bank expects.', [50, 13, 13, 13, 13, 13], None); put(w, 4, ['EBITDA 2027 in the live scenario', '=Forecast!S22']); put(w, 5, ['Tent units, June to December', '=SUM(Forecast!G7:M7)']); put(w, 6, ['Tent price', '=Scenarios!B9']); put(w, 7, ['Tent cost', '=Scenarios!B11']); put(w, 8, ['EBITDA the bank expects', 750]); fmt(w, 'B4:B8', N); w['B6'].number_format = '#,##0.00'
    head(w, 11, ['Price change, dollars   /   change in units', -.1, -.05, 0, .05, .1]); fmt(w, 'B11:F11', '+0%;-0%;0%')
    for i, p in enumerate((-20, -10, 0, 10, 20)):
        r = 12 + i; put(w, r, [p]); w[f'A{r}'].number_format = '+0;-0;0'; w[f'A{r}'].alignment = Alignment(horizontal='center'); w[f'A{r}'].font = Font(bold=True)
        for c in 'BCDEF': ans(w, f'{c}{r}', f'=$B$4+($B$5*(1+{c}$11)*($B$6+$A{r}-$B$7)-$B$5*($B$6-$B$7))/1000')
    todo(w, 'B12:F16'); w.conditional_formatting.add('B12:F16', FormulaRule(formula=['AND(B12<>"",B12<$B$8)'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')))
    put(w, 19, ['Units we can lose before we miss the bank’s number', '=(B4-B8)*1000/(B6-B7)/B5' if done else None]); todo(w, 'B19:B19', P)
    w = b.sheet('Accuracy', 'How good are our forecasts?', 'Revenue, US dollars, thousands. Each forecast was made one month before.', [14, 14, 14, 14, 14, 16, 4, 38, 12], 'A5'); head(w, 4, ['Month', 'Forecast', 'Actual', 'Error', 'Error %', 'Size of error'])
    err = [.03, .05, -.01, .04, .06, .02, .05, .04]; act = [round(sum(v for a, _, _, v in X.ledger(m) if a < 5000) / 1000) for m in (10, 11, 12)]
    for i in range(8):
        r = 5 + i; m = dt.date(2026, 10 + i, 1) if i < 3 else months[i - 3]; av = act[i] if i < 3 else round((A['Tent units'][i-3] * A['Tent price'][i-3] + A['Pack units'][i-3] * A['Pack price'][i-3] + A['Repair units'][i-3] * 60) / 1000)
        put(w, r, [m, round(av * (1 + err[i])), av], f=N); w[f'A{r}'].number_format = MON; w[f'A{r}'].alignment = Alignment(horizontal='left'); ans(w, f'D{r}', f'=B{r}-C{r}'); ans(w, f'E{r}', f'=D{r}/C{r}'); ans(w, f'F{r}', f'=ABS(E{r})')
    todo(w, 'D5:D12'); todo(w, 'E5:F12', P); head(w, 4, ['Two scores', 'Result'], 8); put(w, 5, ['Average size of error', '=AVERAGE(F5:F12)' if done else None], 8); put(w, 6, ['Bias: plus means we are too hopeful', '=AVERAGE(E5:E12)' if done else None], 8); put(w, 7, ['Months we were too high', '=COUNTIF(D5:D12,">0")' if done else None], 8); put(w, 9, ['June forecast from the model', '=Forecast!G14'], 8); put(w, 10, ['June, after taking out the bias', '=I9/(1+I6)' if done else None], 8); todo(w, 'I5:I6', P); todo(w, 'I7:I7', '0'); w['I9'].number_format = N; todo(w, 'I10:I10')
    b.save(path)
import openpyxl, tempfile, os
o = sys.argv[1]; RES = [[0, 0, 0], [0, 0, 0]]; t = tempfile.mkdtemp()
_sheet = Book.sheet
def run(name):  # one scenario, to write its result next to the others
    make(f'{t}/x.xlsx', True); w = openpyxl.load_workbook(f'{t}/x.xlsx'); w['Scenarios']['B4'] = name; w.save(f'{t}/y.xlsx'); subprocess.run(['soffice', f'-env:UserInstallation=file://{t}/p', '--headless', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', f'{t}/o', f'{t}/y.xlsx'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); f = openpyxl.load_workbook(f'{t}/o/y.xlsx', data_only=True)['Forecast']; return round(f['S22'].value), round(f['T22'].value)
r = [run(x) for x in ('Base', 'Upside', 'Downside')]; RES = [[x[0] for x in r], [x[1] for x in r]]
make(f'{o}/pellwick-forecast.xlsx', False); make(f'{o}/pellwick-forecast-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-forecast-finished.xlsx')
