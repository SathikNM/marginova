# Builds the workbook for AI for Small Business Owners: Petal & Stem, a flower shop. Run: python aismall.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
R = random.Random(21); M = [(9, 2026), (10, 2026), (11, 2026)]
def split(total, n, spread=.18):
    x = [1 + R.uniform(-spread, spread) for _ in range(n)]; s = sum(x); v = [round(total * a / s, 2) for a in x]; v[-1] = round(total - sum(v[:-1]), 2); return v
G = ['Sales', 'Flowers', 'Rent', 'Wages', 'Energy', 'Van', 'Subscriptions', 'Insurance', 'Card fees', 'Accountant', 'Loan', 'Private']
B = []
for i, v in enumerate(split(64800, 26)): B.append((date(2026, 9, 1) + timedelta(i * 90 // 26), 'CARD PAYOUT' if i % 2 == 0 else 'CASH DEPOSIT', v, 'Sales'))
for i, v in enumerate(split(25920, 13)): B.append((date(2026, 9, 3) + timedelta(7 * i), 'GREENWAY WHOLESALE FLOWERS' if i % 4 else 'DUTCH AUCTION B.V.', -v, 'Flowers'))
SUB = [('SHOP APP', 39), ('MUSIC FOR SHOPS', 25), ('CLOUD PHOTO+', 12), ('POSTERMAKER PRO', 29), ('WEBSITE HOSTING', 24), ('POSTERMAKER TEAM', 45), ('ROUTE PLANNER', 19), ('E-MAIL NEWS', 22)]
assert sum(x for _, x in SUB) == 215
for m, y in M:
    for d, t, v, g in [(1, 'HARLOW ESTATES', 2400, 'Rent'), (28, 'SALARY N.', 3200, 'Wages'), (12, 'CITY POWER', 380, 'Energy'), (5, 'LEASE VAN 4471', 430, 'Van'), (18, 'FUEL STATION', 180, 'Van'), (8, 'INSURANCE SHOP', 165, 'Insurance'), (30, 'CARD TERMINAL FEE', 330, 'Card fees'), (15, 'K. BROOKS TAX', 250, 'Accountant'), (2, 'BANK LOAN 118', 540, 'Loan'), (3, 'TRANSFER OWN ACCOUNT', 2000, 'Private'), (20, 'SUPERMARKET', 340, 'Private'), (22, 'HOLIDAY FLAT', 660, 'Private')]: B.append((date(y, m, d), t, -v, g))
    for i, (t, v) in enumerate(SUB): B.append((date(y, m, 4 + i), t, -v, 'Subscriptions'))
B.sort(key=lambda r: r[0])
DAYS = [('Monday', 14), ('Tuesday', 19), ('Wednesday', 24), ('Thursday', 29), ('Friday', 44), ('Saturday', 55)]
PR = [('Bouquet', 28, 9.5, 1.2, 1.9, 8), ('Single rose', 4, 1.3, .1, .3, 1.5), ('Plant in a pot', 19, 9, .5, .4, 3), ('Online, with delivery', 45, 15, 9, 3, 25), ('Wreath for a funeral', 120, 42, 8, 5, 50), ('Wedding', 1400, 560, 120, 90, 1320)]
FRI = [(5100, 189, 2040, 520, 2900), (4900, 181, 1960, 610, 2750), (5300, 196, 2173, 640, 2800), (5250, 194, 2205, 590, 3100), (5600, 205, 2464, 480, 3300), (5750, 209, 2645, 310, 3700), (5900, 214, 2773, 150, 4100), (6050, 218, 2874, -60, 4500)]
def book(path, done):
    b = Book('Petal & Stem', 'A made-up flower shop with one owner and one helper, for the Marginova finance courses. In dollars.', [('Bank', 'Lesson 1: three months of the bank account'), ('Groups', 'Lesson 1: where does the money go?'), ('Mine', 'Lesson 1: how much of it is really mine?'), ('Day', 'Lesson 2: how many customers a day?'), ('Products', 'Lesson 3: what’s left, and for how much work?'), ('Hire', 'Lesson 4: can I pay a second helper?'), ('Friday', 'Lesson 5: five numbers')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Bank', 'Our bank account, September to November', 'Account numbers and names of customers are gone', [14, 34, 14, 18], 'A5'); head(w, 4, ['Day', 'Text', 'Amount', 'Group'])
    n = 4 + len(B)
    for i, r in enumerate(B): put(w, 5 + i, list(r[:3])); ans(w, f'D{5+i}', r[3])
    fmt(w, f'A5:A{n}', DT); fmt(w, f'C5:C{n}', '#,##0.00;-#,##0.00'); todo(w, f'D5:D{n}', 'General')
    w = b.sheet('Groups', 'Where does the money go?', 'Three months, and one month on average', [22, 16, 16, 18], 'A5'); head(w, 4, ['Group', 'Three months', 'One month', 'Out of 100 dollars'])
    for i, g in enumerate(G): k = 5 + i; w[f'A{k}'] = g; ans(w, f'B{k}', f'=SUMIF(Bank!$D$5:$D${n},A{k},Bank!$C$5:$C${n})'); ans(w, f'C{k}', f'=B{k}/3'); ans(w, f'D{k}', f'=C{k}/$C$5*100')
    w['A17'] = 'Left over'; [ans(w, f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BCD']; total(w, 17, 4); todo(w, 'B5:C17', '#,##0;-#,##0'); todo(w, 'D5:D17', '0.0;-0.0')
    w = b.sheet('Mine', 'How much of it is really mine?', '30 November. Tax: put 8% of your sales aside (this is our example, so ask your accountant for your own number)', [44, 14], 'A5'); head(w, 4, ['', 'Dollars'])
    for i, (t, v) in enumerate([('In the bank', 9400), ('Tax for three months, 8% of the sales', None), ('Flowers that I haven’t paid yet', -2900), ('Gift cards that people still have', -800)]): w[f'A{5+i}'] = t; w[f'B{5+i}'] = v
    ans(w, 'B6', '=-Groups!B5*8%'); w['A9'] = 'Really mine'; ans(w, 'B9', '=SUM(B5:B8)'); total(w, 9, 2); fmt(w, 'B5:B8', '#,##0;-#,##0'); todo(w, 'B6:B6', '#,##0;-#,##0'); todo(w, 'B9:B9', '#,##0;-#,##0')
    w = b.sheet('Day', 'How many customers a day?', '26 open days a month', [40, 14, 4, 16, 16, 18, 14], 'A5'); head(w, 4, ['One month', 'Dollars']); head(w, 4, ['Day', 'Customers', 'They leave us', 'Enough?'], 4)
    for i, (t, v) in enumerate([('Rent, wages, energy, van, and so on', 7760), ('My own pay', 3000), ('An average sale', 27), ('Flowers and card fee, out of 100', 41.5)]): put(w, 5 + i, [t, v])
    w['A10'] = 'One sale leaves'; ans(w, 'B10', '=B7*(1-B8/100)'); w['A11'] = 'Customers a day, without my pay'; ans(w, 'B11', '=B5/B10/26'); w['A12'] = 'Customers a day, with my pay'; ans(w, 'B12', '=(B5+B6)/B10/26')
    for i, r in enumerate(DAYS): k = 5 + i; put(w, k, list(r), 4); ans(w, f'F{k}', f'=E{k}*$B$10'); ans(w, f'G{k}', f'=IF(E{k}>=$B$12,"yes","no")')
    w['D11'] = 'Average'; w['E11'] = '=AVERAGE(E5:E10)'; fmt(w, 'E11:E11', '0.0'); fmt(w, 'B5:B8', '#,##0.0;-#,##0.0'); fmt(w, 'B5:B7', N); fmt(w, 'E5:E10', '0'); todo(w, 'B10:B10', '0.00'); todo(w, 'B11:B12', '0.0'); todo(w, 'F5:F10', '#,##0'); todo(w, 'G5:G10', 'General')
    w = b.sheet('Products', 'What’s left, and for how much work?', 'For one piece. “Thrown away” is what doesn’t get sold, spread over all pieces', [26, 10, 10, 14, 14, 12, 12, 16], 'A5'); head(w, 4, ['Product', 'Price', 'Flowers', 'Box, delivery', 'Thrown away', 'Minutes', 'Left over', 'Left over, an hour'])
    for i, r in enumerate(PR): k = 5 + i; put(w, k, list(r)); ans(w, f'G{k}', f'=B{k}-SUM(C{k}:E{k})'); ans(w, f'H{k}', f'=G{k}/F{k}*60')
    fmt(w, 'B5:E10', '#,##0.00'); fmt(w, 'F5:F10', '#,##0.0'); todo(w, 'G5:G10', '#,##0.00'); todo(w, 'H5:H10', '0'); w['A12'] = 'Price for a wedding, if an hour should bring 60'; w.column_dimensions['A'].width = 44; ans(w, 'G12', '=SUM(C10:E10)+F10/60*60'); todo(w, 'G12:G12', '#,##0')
    w = b.sheet('Hire', 'Can I pay a second helper?', '1,600 dollars a month. One sale leaves 15.80, and there are 26 open days', [16, 22, 18, 14, 14, 18], 'A5'); head(w, 4, ['Month', 'More customers a day', 'They leave us', 'Helper', 'Change', 'Added up'])
    for i, (m, c) in enumerate(zip(['January', 'February', 'March', 'April', 'May', 'June'], [1, 2, 3, 4, 5, 5])): k = 5 + i; put(w, k, [m, c]); ans(w, f'C{k}', f'=B{k}*26*15.8'); w[f'D{k}'] = -1600; ans(w, f'E{k}', f'=C{k}+D{k}'); ans(w, f'F{k}', f'=SUM(E$5:E{k})')
    w['A12'] = 'Customers a day that pay for the helper'; ans(w, 'F12', '=1600/15.8/26'); w['A13'] = 'The lowest point'; ans(w, 'F13', '=MIN(F5:F10)')
    fmt(w, 'B5:B10', '0'); fmt(w, 'D5:D10', '#,##0;-#,##0'); todo(w, 'C5:C10', '#,##0;-#,##0'); todo(w, 'E5:F10', '#,##0;-#,##0'); todo(w, 'F12:F12', '0.0'); todo(w, 'F13:F13', '#,##0;-#,##0')
    w = b.sheet('Friday', 'Five numbers, each Friday', 'Eight weeks, December and January. “Really mine” is like in the sheet Mine', [14, 12, 12, 14, 16, 14, 16], 'A5'); head(w, 4, ['Week', 'Sales', 'Customers', 'Flowers', 'Flowers, out of 100', 'Really mine', 'Bills that are open'])
    for i, r in enumerate(FRI): k = 5 + i; put(w, k, [f'Week {[49,50,51,52,1,2,3,4][i]}', r[0], r[1], r[2], None, r[3], r[4]]); ans(w, f'E{k}', f'=D{k}/B{k}*100')
    fmt(w, 'B5:D12', '#,##0'); fmt(w, 'F5:G12', '#,##0;-#,##0'); todo(w, 'E5:E12', '0.0'); w.conditional_formatting.add('E5:E12', FormulaRule(formula=['E5>43'], **RED)); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/petal.xlsx', False); book(f'{o}/petal-finished.xlsx', True); show(f'{o}/petal-finished.xlsx')
