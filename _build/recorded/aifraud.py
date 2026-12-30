# Builds the workbook for Fraud and Anomaly Detection with AI: Oakridge Builders. Run: python aifraud.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); YEL = dict(font=Font(color='8A5A00', bold=True), fill=fill('FFE7B8'))
SUP = ['Northwood Timber', 'Pillar Concrete', 'Redline Tools', 'Hoxton Steel', 'City Parking', 'Bright Windows', 'Rosa’s Bakery', 'Delta Cranes', 'Swift Transport', 'Granite & Sons', 'Copperline Electric', 'Blue Pipe Plumbing', 'Ace Safety Wear', 'Metro Waste', 'Harper Paints', 'Vale Roofing', 'Orchard Gardens', 'Fulton Glass', 'Kingsway Fuel', 'Summit Scaffolds', 'Tilia Flooring', 'Westgate Print', 'Ferro Welding', 'Lakeside Gravel', 'BTR Services', 'Mason Supplies', 'Polar Cooling', 'Quick Skip Hire', 'Rowan Architects', 'Stanton Legal', 'Tremont IT', 'Union Phones', 'Vega Lighting', 'Weekend Cleaning', 'Yarrow Tiles', 'Zenith Surveys', 'Amber Insulation', 'Bolton Doors', 'Cedar Kitchens', 'Dovetail Joinery']
LIMIT = 1000
def data():
    R = random.Random(144); D0 = date(2026, 1, 2); rows = []; wd = lambda: next(d for d in iter(lambda: D0 + timedelta(R.randrange(330)), None) if d.weekday() < 5)
    inv = {s: R.randrange(200, 9000) for s in SUP}
    for m in range(1, 12): rows.append([date(2026, m, 3) if date(2026, m, 3).weekday() < 5 else date(2026, m, 5), 'City Parking', 950, 'U2'])
    for i in range(24): rows.append([date(2026, 5, 9) + timedelta(i * 8 + R.randrange(3)), 'BTR Services', R.randrange(925, 998), 'U3'])
    for d in [D0 + timedelta(i) for i in range(330) if (D0 + timedelta(i)).weekday() == 5][::3]: rows.append([d, 'Weekend Cleaning', R.choice([240, 240, 260, 320]), 'U1'])
    for _ in range(26): rows.append([wd(), 'Rosa’s Bakery', R.randrange(35, 180), 'U4'])
    norm = [s for s in SUP if s not in ('City Parking', 'BTR Services', 'Weekend Cleaning', 'Rosa’s Bakery')]
    while len(rows) < 1200: rows.append([wd(), R.choice(norm), round(10 ** R.uniform(1.35, 4.35)), R.choice(['U1', 'U2', 'U3', 'U4'])])
    rows.sort(key=lambda r: r[0]); n = {'BTR Services': 100}
    for r in rows:
        if r[1] == 'BTR Services': n['BTR Services'] += 1; r.append(n['BTR Services'])
        else: inv[r[1]] += R.randrange(3, 60); r.append(inv[r[1]])
    return [[f'Z{2001+i}', d, s, v, a, u] for i, (d, s, a, u, v) in enumerate(rows)]
PA = data()
def master():
    R = random.Random(7); ac = lambda: f'{R.randrange(1000, 9999)}-{R.randrange(1000, 9999)}'; S = []; P = [[f'P{i+1:02}', ac()] for i in range(32)]
    for s in SUP: S.append([s, date(2019, 1, 7) + timedelta(R.randrange(2000)), R.choice(['U1', 'U2', 'U4']), ac()])
    b = S[SUP.index('BTR Services')]; b[1] = date(2026, 5, 4); b[2] = 'U3'; b[3] = P[17][1]; S[SUP.index('Rosa’s Bakery')][3] = P[6][1]; S[SUP.index('Weekend Cleaning')][1] = date(2025, 11, 17); return S, P
MS, PE = master()
def steps(s): v = [r[3] for r in PA if r[2] == s]; return (v[-1] - v[0]) / (len(v) - 1)
def book(path, done):
    b = Book('Oakridge Builders', 'A made-up building company, for the Marginova finance courses. All payments from January to November 2026, in dollars. Up to 1,000 dollars, one person can pay alone.', [('Traces', 'Lesson 1: how could somebody do it?'), ('Payments', 'Lesson 2: all 1,200'), ('Digits', 'Lesson 2: how do the amounts begin?'), ('Suppliers', 'Lessons 3 and 4: 40 suppliers, and their points'), ('People', 'Lesson 3: bank accounts, only with codes'), ('Alarms', 'Lesson 4: how many are real?'), ('Diary', 'Lesson 5: who did what, and when')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Traces', 'How could somebody do it?', 'Think like a thief for ten minutes. Then look for the traces', [44, 48, 40], 'A5'); head(w, 4, ['The trick', 'Which trace does it leave?', 'Which data do we need?'])
    for i, r in enumerate([('A supplier that doesn’t exist', 'The bank account of a colleague. Invoices 101, 102, 103', 'Suppliers, and bank accounts of staff'), ('Stay under the limit', 'Many payments just below 1,000', 'All payments'), ('Pay when nobody’s there', 'Payments on Saturday and Sunday', 'The day of each payment'), ('Change the bank account of a real supplier', 'A new account, and soon after a large payment', 'A list of changes'), ('Send the same bill twice', 'Same amount, almost the same number', 'Invoice numbers')]): put(w, 5 + i, [r[0]] + (list(r[1:]) if done else []))
    todo(w, 'B5:C9', 'General')
    w = b.sheet('Payments', 'All payments, January to November', '1,200 payments to 40 suppliers', [10, 13, 24, 11, 12, 10, 12, 14, 12], 'A5'); head(w, 4, ['No.', 'Day', 'Supplier', 'Invoice', 'Dollars', 'Paid by', 'First digit', 'Just below?', 'Weekend?'])
    for i, r in enumerate(PA): k = 5 + i; put(w, k, r); ans(w, f'G{k}', f'=VALUE(LEFT(E{k},1))'); ans(w, f'H{k}', f'=IF(AND(E{k}>=900,E{k}<1000),1,0)'); ans(w, f'I{k}', f'=IF(WEEKDAY(B{k},2)>5,1,0)')
    fmt(w, 'B5:B1204', DT); fmt(w, 'D5:D1204', '0'); fmt(w, 'E5:E1204', N); todo(w, 'G5:I1204', '0')
    w = b.sheet('Digits', 'How do the amounts begin?', 'In many lists, 30% of the numbers begin with a 1, and less than 5% with a 9. It’s called Benford’s law', [14, 14, 16, 14, 14], 'A5'); head(w, 4, ['First digit', 'Payments', 'You’d expect', 'Difference', 'Share'])
    for i in range(9): k = 5 + i; w[f'A{k}'] = i + 1; ans(w, f'B{k}', f'=COUNTIF(Payments!$G$5:$G$1204,A{k})'); ans(w, f'C{k}', f'=1200*LOG10(1+1/A{k})'); ans(w, f'D{k}', f'=B{k}-C{k}'); ans(w, f'E{k}', f'=B{k}/1200')
    fmt(w, 'A5:A13', '0'); todo(w, 'B5:C13', '0'); todo(w, 'D5:D13', '+0;-0;0'); todo(w, 'E5:E13', '0.0%')
    w = b.sheet('Suppliers', '40 suppliers, and their points', 'Same account as somebody here: 3 points. 5 or more just below 1,000: 2. Invoice numbers almost in a row: 2. More than half on a weekend: 1. New this year: 1', [24, 13, 11, 13, 14, 11, 12, 11, 16, 12, 10], 'B5')
    head(w, 4, ['Supplier', 'New since', 'Added by', 'Bank account', 'Same as', 'Payments', 'Dollars', 'Just below', 'Invoice numbers, step', 'Weekend', 'Points'])
    for i, r in enumerate(MS):
        k = 5 + i; put(w, k, r); ans(w, f'E{k}', f'=IFERROR(INDEX(People!$A$5:$A$36,MATCH(D{k},People!$B$5:$B$36,0)),"-")'); ans(w, f'F{k}', f'=COUNTIF(Payments!$C$5:$C$1204,A{k})'); ans(w, f'G{k}', f'=SUMIF(Payments!$C$5:$C$1204,A{k},Payments!$E$5:$E$1204)')
        ans(w, f'H{k}', f'=SUMIF(Payments!$C$5:$C$1204,A{k},Payments!$H$5:$H$1204)'); w[f'I{k}'] = round(steps(r[0]), 1); ans(w, f'J{k}', f'=SUMIF(Payments!$C$5:$C$1204,A{k},Payments!$I$5:$I$1204)')
        ans(w, f'K{k}', f'=IF(E{k}<>"-",3,0)+IF(H{k}>=5,2,0)+IF(I{k}<2,2,0)+IF(J{k}/F{k}>0.5,1,0)+IF(YEAR(B{k})=2026,1,0)')
    fmt(w, 'B5:B44', DT); fmt(w, 'I5:I44', '0.0'); todo(w, 'E5:E44', 'General'); todo(w, 'F5:H44', N); todo(w, 'J5:K44', '0;-0;-')
    w.conditional_formatting.add('K5:K44', FormulaRule(formula=['K5>=4'], **RED)); w.conditional_formatting.add('K5:K44', FormulaRule(formula=['AND(K5>=1,K5<4)'], **YEL)); w.conditional_formatting.add('E5:E44', FormulaRule(formula=['AND(E5<>"-",E5<>"")'], **RED))
    w = b.sheet('People', 'Bank accounts of our staff', 'From HR, only with codes, and only for this check. HR and the data protection officer have said yes', [12, 16], 'A5'); head(w, 4, ['Person', 'Bank account'])
    for i, r in enumerate(PE): put(w, 5 + i, r)
    w = b.sheet('Alarms', 'How many alarms are real?', 'One alarm for each payment, or points for each supplier?', [46, 14, 14, 14, 14], 'A5'); head(w, 4, ['Rule', 'Alarms', 'BTR Services', 'Share', 'Hours to check'])
    for i, (t, f, g) in enumerate([('Payment just below 1,000', '=SUM(Payments!H5:H1204)', '=SUMIF(Payments!C5:C1204,"BTR Services",Payments!H5:H1204)'), ('Payment on a weekend', '=SUM(Payments!I5:I1204)', '=SUMIF(Payments!C5:C1204,"BTR Services",Payments!I5:I1204)'), ('One of the two', '=SUMPRODUCT(--(Payments!H5:H1204+Payments!I5:I1204>0))', '=SUMPRODUCT((Payments!C5:C1204="BTR Services")*(Payments!H5:H1204+Payments!I5:I1204>0))')]): k = 5 + i; w[f'A{k}'] = t; ans(w, f'B{k}', f); ans(w, f'C{k}', g); ans(w, f'D{k}', f'=C{k}/B{k}'); ans(w, f'E{k}', f'=B{k}*15/60')
    w['A9'] = 'Suppliers with 1 point or more'; ans(w, 'B9', '=COUNTIF(Suppliers!K5:K44,">=1")'); w['A10'] = 'Suppliers with 4 points or more'; ans(w, 'B10', '=COUNTIF(Suppliers!K5:K44,">=4")')
    todo(w, 'B5:C7', '0'); todo(w, 'D5:D7', '0%'); todo(w, 'E5:E7', '0.0'); todo(w, 'B9:B10', '0')
    w = b.sheet('Diary', 'Who did what, and when?', 'From the system. Write a diary from the first day, with facts and sources', [16, 12, 62, 26], 'A5'); head(w, 4, ['Day', 'Login', 'What happened', 'Source'])
    bt = [r for r in PA if r[2] == 'BTR Services']
    for i, r in enumerate([(date(2026, 5, 4), 'U3', 'Adds the supplier BTR Services', 'List of changes'), (bt[0][1], 'U3', f'First payment, {bt[0][4]} dollars', 'Payments'), (bt[-1][1], 'U3', f'Payment number {len(bt)}, {bt[-1][4]} dollars', 'Payments'), (date(2026, 12, 7), 'You', 'You find the same bank account as P18', 'Suppliers, People'), (date(2026, 12, 7), 'You', 'You call the CFO. You tell nobody else', 'Your notes')]): put(w, 5 + i, list(r))
    fmt(w, 'A5:A9', DT); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/oakridge.xlsx', False); book(f'{o}/oakridge-finished.xlsx', True); show(f'{o}/oakridge-finished.xlsx')
