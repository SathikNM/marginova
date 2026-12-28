# Builds the Cost Control files. Run: python costs.py OUTDIR
import sys, random, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
COST = [('Wages', 1890, 2060, 'Yes'), ('Energy', 640, 812, 'Yes'), ('Transport', 378, 434, 'Yes'), ('Rent', 300, 306, 'No'), ('Chemicals', 252, 279, 'Yes'), ('Water', 168, 185, 'Yes'), ('Repairs', 130, 171, 'Yes'), ('Software and office', 96, 128, 'No')]
DRY = [(1, 770, 832), (2, 770, 847), (3, 770, 824), (4, 770, 1579), (5, 770, 862), (6, 770, 855)]
SOFT = [('Route planner', 1450, 12, 11), ('Accounting', 980, 6, 6), ('Email and files', 1150, 60, 58), ('Design tool', 420, 10, 2), ('Old booking system', 1300, 25, 0), ('Video meetings', 360, 30, 9), ('HR system', 890, 70, 66), ('Survey tool', 240, 5, 0)]
CON = [('Purewell Chemicals', 'Detergent, a kilo', 2.10), ('Northline Fuel', 'Diesel, a liter', 1.32), ('Pakko', 'Laundry bags, each', .18)]
def inv():
    random.seed(5); o = []; n = 4100
    for m in range(1, 13):
        n += random.randint(3, 9); o.append([dt.date(2026, m, 3), 'Purewell Chemicals', 'Detergent', f'A-{n}', 9000 + random.randint(-6, 6) * 100, 2.10 if m < 6 else 2.35])
        n += random.randint(3, 9); o.append([dt.date(2026, m, 7), 'Northline Fuel', 'Diesel', f'B-{n}', 14000 + random.randint(-8, 8) * 100, 1.32])
        n += random.randint(3, 9); o.append([dt.date(2026, m, 12), 'Pakko', 'Laundry bags', f'C-{n}', 20000 + random.randint(-5, 5) * 500, .18])
        n += random.randint(3, 9); o.append([dt.date(2026, m, 18), 'Tann Repairs', 'Repairs', f'D-{n}', 1, random.choice([3150, 4800, 6250, 8400, 7300, 5100])])
        n += random.randint(3, 9); o.append([dt.date(2026, m, 24), 'Brightline Cleaning', 'Office cleaning', f'E-{n}', 1, 1150])
    r = [x for x in o if x[1] == 'Tann Repairs']
    for a, d in ((r[2], 16), (r[8], 21)): o.append([a[0] + dt.timedelta(d)] + a[1:])
    return sorted(o, key=lambda x: x[0])
def make(path, done):
    b = Book('Merrow Laundry: find the leaks', 'A made-up laundry for hotels, for the Marginova finance courses. No real company data.', [('Costs', 'All costs for two years, and the kilos we washed'), ('Dryers', 'How much power each dryer uses'), ('Invoices', '62 invoices from five suppliers, 2026'), ('Software', 'What we pay for, and who uses it'), ('Actions', 'Eight ideas. Which ones do we start?'), ('Track', 'Did we really save it?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Costs', 'Where does the money go?', 'US dollars, thousands. Kilos of laundry, thousands', [26, 11, 11, 12, 14, 14, 16, 16, 14], 'A5'); head(w, 4, ['Cost', '2025', '2026', 'Change', 'Share of 2026', 'Added up', 'Grows with kilos?', 'It should be', 'Leak'])
    for i, (n, a, c, g) in enumerate(COST):
        r = 5 + i; put(w, r, [n, a, c]); ans(w, f'D{r}', f'=C{r}-B{r}'); ans(w, f'E{r}', f'=C{r}/C$13'); ans(w, f'F{r}', f'=SUM(E$5:E{r})'); w[f'G{r}'] = g; w[f'G{r}'].alignment = Alignment(horizontal='center'); ans(w, f'H{r}', f'=IF(G{r}="Yes",B{r}*$C$16/$B$16,B{r})'); ans(w, f'I{r}', f'=C{r}-H{r}')
    w['A13'] = 'All costs'; w['B13'] = '=SUM(B5:B12)'; w['C13'] = '=SUM(C5:C12)'
    for c in 'DHI': ans(w, f'{c}13', f'=SUM({c}5:{c}12)')
    fmt(w, 'B5:C13', N); total(w, 13, 9); todo(w, 'D5:D13'); todo(w, 'E5:F12', '0%'); todo(w, 'H5:I13')
    for r, n, a, c in ((15, 'Revenue', 4620, 5082), (16, 'Kilos washed', 4200, 4620), (17, 'Profit', '=B15-B13', '=C15-C13'), (18, 'Cost of one kilo, dollars', '=B13/B16', '=C13/C16')): w.cell(r, 1, n); w[f'B{r}'] = a if r != 18 or done else None; w[f'C{r}'] = c if r != 18 or done else None; fmt(w, f'B{r}:C{r}', N if r < 18 else '0.000')
    todo(w, 'B18:C18', '0.000'); w.conditional_formatting.add('I5:I12', FormulaRule(formula=['AND(ISNUMBER(I5),I5>=25)'], **RED))
    w = b.sheet('Dryers', 'Which dryer uses too much power?', '2026. One kilowatt hour costs 14 cents', [18, 16, 18, 18, 18], 'A5'); head(w, 4, ['Dryer', 'Kilos, thousands', 'Power, MWh', 'kWh for one kilo', 'Too much, dollars'])
    for i, (n, k, p) in enumerate(DRY): r = 5 + i; put(w, r, [f'Dryer {n}', k, p]); ans(w, f'D{r}', f'=C{r}/B{r}'); ans(w, f'E{r}', f'=MAX(0,D{r}-$B$13)*B{r}*1000*$B$14')
    w['A11'] = 'All'; w['B11'] = '=SUM(B5:B10)'; w['C11'] = '=SUM(C5:C10)'; ans(w, 'D11', '=C11/B11'); ans(w, 'E11', '=SUM(E5:E10)'); total(w, 11, 5); todo(w, 'D5:D11', '0.00'); todo(w, 'E5:E11'); fmt(w, 'B5:C11', N); put(w, 13, ['A good dryer, kWh', 1.12]); put(w, 14, ['Price of 1 kWh', .14]); fmt(w, 'B13:B14', '0.00'); w.conditional_formatting.add('D5:D10', FormulaRule(formula=['AND(ISNUMBER(D5),D5>1.5)'], **RED)); w.column_dimensions['A'].width = 22
    I = inv(); e = 4 + len(I); w = b.sheet('Invoices', 'What did we really pay?', '2026, five suppliers', [12, 21, 15, 9, 10, 10, 11, 12, 13, 13, 2, 22, 18, 10], 'A5'); head(w, 4, ['Date', 'Supplier', 'What for', 'Invoice', 'Quantity', 'Price', 'Amount', 'Paid twice?', 'Contract price', 'Paid too much'])
    for i, x in enumerate(I):
        r = 5 + i; put(w, r, x); w[f'A{r}'].number_format = DT; w[f'E{r}'].number_format = N; w[f'F{r}'].number_format = '#,##0.00'; w[f'G{r}'] = f'=E{r}*F{r}'; w[f'G{r}'].number_format = N; ans(w, f'H{r}', f'=IF(COUNTIFS($B$5:B{r},B{r},$D$5:D{r},D{r})>1,"Twice","")'); ans(w, f'I{r}', f'=IFERROR(VLOOKUP(B{r},$L$5:$N$7,3,0),F{r})'); ans(w, f'J{r}', f'=(F{r}-I{r})*E{r}'); w[f'H{r}'].alignment = Alignment(horizontal='center')
    todo(w, f'H5:H{e}', 'General'); todo(w, f'I5:I{e}', '#,##0.00'); todo(w, f'J5:J{e}'); w.conditional_formatting.add(f'H5:H{e}', FormulaRule(formula=['H5="Twice"'], **RED)); w.conditional_formatting.add(f'J5:J{e}', FormulaRule(formula=['AND(ISNUMBER(J5),J5>1)'], **RED))
    head(w, 4, ['Supplier', 'What we agreed', 'Price'], 12)
    for i, x in enumerate(CON): put(w, 5 + i, x, 12); w[f'N{5+i}'].number_format = '0.00'
    w['L10'] = 'Paid twice'; ans(w, 'N10', f'=SUMIFS(G5:G{e},H5:H{e},"Twice")'); w['L11'] = 'Above the contract'; ans(w, 'N11', f'=SUM(J5:J{e})'); todo(w, 'N10:N11')
    w = b.sheet('Software', 'Who uses it?', 'US dollars. We asked the IT team for the people who signed in last month', [26, 14, 14, 18, 16, 18], 'A5'); head(w, 4, ['Tool', 'Cost a month', 'People we pay for', 'People who use it', 'A year', 'Nobody needs'])
    for i, x in enumerate(SOFT): r = 5 + i; put(w, r, x); w[f'E{r}'] = f'=B{r}*12'; ans(w, f'F{r}', f'=E{r}*(1-D{r}/C{r})'); fmt(w, f'E{r}:E{r}', N)
    w['A13'] = 'All'; w['B13'] = '=SUM(B5:B12)'; w['E13'] = '=SUM(E5:E12)'; ans(w, 'F13', '=SUM(F5:F12)'); total(w, 13, 6); fmt(w, 'B5:E13', N); todo(w, 'F5:F13')
    w = b.sheet('Actions', 'What do we do first?', 'US dollars. Eight ideas from the team', [40, 14, 14, 16, 18, 14, 30], 'A5'); head(w, 4, ['Idea', 'Saves a year', 'Costs once', 'Months until it pays', 'Do customers notice?', 'Decision', 'Where the number comes from'])
    for i, (n, s, c, q, z) in enumerate([('Repair dryer 4', '=Dryers!E8', 24000, 'No', 'Dryers'), ('Detergent back to the contract price', '=Invoices!N11', 0, 'No', 'Invoices'), ('Cancel software that nobody uses', '=Software!F13', 0, 'No', 'Software'), ('Better delivery routes', 18000, 6000, 'No', 'Costs, transport'), ('Fewer people on the night shift', 60000, 10000, 'Yes', 'Operations team'), ('Cheaper detergent', 35000, 0, 'Yes', 'Purchasing team'), ('Insulate the building', 22000, 90000, 'No', 'Builder’s offer'), ('No fruit in the office', 1900, 0, 'No', 'Office team')]):
        r = 5 + i; put(w, r, [n, s if done or i > 2 else None, c]); ans(w, f'D{r}', f'=C{r}/B{r}*12'); w[f'E{r}'] = q; ans(w, f'F{r}', f'=IF(E{r}="Yes","No",IF(B{r}<5000,"Skip",IF(D{r}<=6,"Now","Later")))'); w[f'G{r}'] = z; [setattr(w[f'{k}{r}'], 'alignment', Alignment(horizontal='center')) for k in 'EF']
    fmt(w, 'B5:C12', N); todo(w, 'B5:B7'); todo(w, 'D5:D12', '0.0'); todo(w, 'F5:F12', 'General'); w['A14'] = 'What we start now, a year'; ans(w, 'B14', '=SUMIFS(B5:B12,F5:F12,"Now")'); w['A15'] = 'What it costs once'; ans(w, 'B15', '=SUMIFS(C5:C12,F5:F12,"Now")'); todo(w, 'B14:B15')
    for t, k in (('Now', GRN), ('Later', YEL), ('No', RED)): w.conditional_formatting.add('F5:F12', FormulaRule(formula=[f'F5="{t}"'], **k))
    w = b.sheet('Track', 'Did we really save it?', 'US dollars a month, 2027', [36, 20, 13, 10, 10, 10, 10, 13, 13, 13], 'A5'); head(w, 4, ['Action', 'Owner', 'Promised', 'Jan', 'Feb', 'Mar', 'Apr', 'Four months', 'Of the plan', 'Status'])
    for i, x in enumerate([('Repair dryer 4', 'Head of the plant', 8350, 0, 7900, 8500, 8600), ('Detergent back to the contract price', 'Purchasing', 2250, 2300, 2200, 2260, 2240), ('Cancel software that nobody uses', 'IT', 2020, 0, 0, 0, 0), ('Better delivery routes', 'Head of drivers', 1500, 300, 700, 1100, 1400)]):
        r = 5 + i; put(w, r, x); ans(w, f'H{r}', f'=SUM(D{r}:G{r})'); ans(w, f'I{r}', f'=H{r}/(C{r}*4)'); ans(w, f'J{r}', f'=IF(I{r}>=90%,"OK",IF(I{r}>=50%,"Watch","Call"))'); w[f'J{r}'].alignment = Alignment(horizontal='center')
    w['A9'] = 'All'
    for c in 'CDEFG': w[f'{c}9'] = f'=SUM({c}5:{c}8)'
    ans(w, 'H9', '=SUM(D9:G9)'); ans(w, 'I9', '=H9/(C9*4)'); total(w, 9, 10); fmt(w, 'C5:G9', '#,##0'); todo(w, 'H5:H9'); todo(w, 'I5:I9', '0%'); todo(w, 'J5:J8', 'General')
    for t, k in (('OK', GRN), ('Watch', YEL), ('Call', RED)): w.conditional_formatting.add('J5:J8', FormulaRule(formula=[f'J5="{t}"'], **k))
    head(w, 12, ['Cost of one kilo, dollars', '', '2026', 'Jan', 'Feb', 'Mar', 'Apr']); put(w, 13, ['All costs ÷ kilos', None, .947, .944, .931, .928, .926]); fmt(w, 'C13:G13', '0.000')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/merrow-costs.xlsx', False); make(f'{o}/merrow-costs-finished.xlsx', True); show(f'{o}/merrow-costs-finished.xlsx')
