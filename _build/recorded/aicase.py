# Builds the workbook for Investment Cases with AI. Run: python aicase.py OUTDIR
import sys, os
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); Z = '#,##0;-#,##0;0'
MAIL = ['“We need the Alpina X900. Now. The old machines stood still for eleven days this year.', 'It costs 640,000 dollars. It’s twice as fast, so we need four people less.', 'Together with gas, repairs and late deliveries, we save 354,400 a year.', 'So it pays for itself in less than two years! Please sign until Friday. Ray”']
FACTS = [('Kilos a day, normal', 9000), ('Kilos a day, ten weeks in summer', 10200), ('Hours that we iron each day, two shifts', 16), ('People at the ironing machines, each shift', 6), ('Gas for ironing, a year', 96000), ('Repairs this year, with a new motor for 20,000', 58000), ('Paid to hotels for late deliveries', 22000), ('Of that, because a van was late', 9000), ('Days when a machine stood still', 11)]
OFF = [('Machine', 640000, 455000, 390000), ('Transport and installation', 'not included', 35000, 'on request'), ('Training', 9000, 'included', 6000), ('Weight, tonnes', 11, 6, 5), ('Service contract, a year', 38000, 24000, 'nothing about it'), ('Gas, a year', 52000, 58000, 71000), ('Kilos an hour', 900, 600, 500), ('People for each shift', 5, 5, 6), ('Delivery, weeks', 30, 22, 14), ('Warranty, months', 12, 24, 12), ('Offer is valid until', '31 January', '28 February', '“only this week!”')]
ALL = [('Machine', 640000, 455000, 390000), ('Transport and installation', 48000, 35000, 29000), ('Training', 9000, 0, 6000), ('Stronger floor, above 8 tonnes', 30000, 0, 0), ('Take out the old machines', 12000, 12000, 12000)]
SAV = [(8, 'Gas', 44000, 38000, 'Head of technology', 'Bills: 96,000 now. The offer says 58,000'), (9, 'Repairs', 58000, 32000, 'Head of technology', 'The motor for 20,000 came once. And 6,000 stay'), (10, 'New service contract', 0, -24000, 'Head of technology', 'It’s in the offer, and it wasn’t in the e-mail'), (11, 'Late deliveries', 22000, 13000, 'Head of transport', '9,000 were because of a van')]
def book(path, done):
    b = Book('Juniper Laundry: do we buy the big machine?', 'A made-up laundry that washes for forty hotels, for the Marginova finance courses. No real company data. Dollars.', [('Wish', 'Lesson 1: an e-mail, and the facts of 2026'), ('Options', 'Lessons 1 and 4: five ways to solve the problem'), ('Offers', 'Lesson 2: three offers, and what’s missing in them'), ('Savings', 'Lesson 3: what Ray says, and what we can prove'), ('Case', 'Lesson 4: the money, year by year'), ('One year later', 'Lesson 5: plan and reality in June 2028')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Wish', 'An e-mail from production', '14 December 2026', [62, 16], None)
    for i, t in enumerate(MAIL): w[f'A{4+i}'] = t
    head(w, 9, ['The facts of 2026', 'Number'])
    for i, r in enumerate(FACTS): put(w, 10 + i, list(r))
    fmt(w, 'B10:B18', N)
    w = b.sheet('Options', 'Five ways to solve it', 'Dollars. We want 10% a year', [44, 14, 14, 10, 16, 62], 'B5'); head(w, 4, ['Option', 'Costs once', 'Saves a year', 'Years', 'Worth today', 'In one sentence'])
    for i, (t, c, s, y, f, n) in enumerate([('Do nothing', 0, 0, 8, 0, 'The old machines stand still, a bit more each year'), ('Repair both old machines', 140000, 33000, 4, '=-PV(10%,D6,C6)-B6', 'Cheap, but only for four years'), ('Cosma 500', '=Offers!D25+22500', 31000, 8, '=C7*NPV(10%,Case!C7:J7)-B7', 'Too small: 8,000 kilos a day, and we need 9,000'), ('Brightline 600', '=Offers!C25+22500', '=Savings!C12', 8, '=C8*NPV(10%,Case!C7:J7)-B8', 'Fits. In summer, we iron one hour longer'), ('Alpina X900', '=Offers!B25+22500', 166200, 8, '=C9*NPV(10%,Case!C7:J7)-B9', 'Great machine, but we’d use only 63% of it')]):
        r = 5 + i; w[f'A{r}'] = t if done or r in (5, 9) else None; ans(w, f'B{r}', c); ans(w, f'C{r}', s); ans(w, f'D{r}', y); ans(w, f'E{r}', f); ans(w, f'F{r}', n)
    todo(w, 'A6:A8', 'General'); todo(w, 'B5:C9', Z); todo(w, 'D5:D9', '0'); todo(w, 'E5:E9', Z); todo(w, 'F5:F9', 'General'); w['A11'] = '22,500 is for the three weeks of the change, when another laundry irons a part for us.'
    w = b.sheet('Offers', 'Three offers', 'Dollars, as written in the offers', [40, 18, 18, 20], 'B5'); head(w, 4, ['', 'Alpina X900', 'Brightline 600', 'Cosma 500'])
    for i, r in enumerate(OFF): put(w, 5 + i, list(r)); [setattr(w.cell(5 + i, c), 'alignment', Alignment(horizontal='right')) for c in (2, 3, 4)]
    fmt(w, 'B5:D15', N); w['A17'] = 'Kilos a day in 16 hours. We need 9,000'
    for c in 'BCD': ans(w, f'{c}17', f'={c}11*16')
    todo(w, 'B17:D17', N); head(w, 19, ['Everything in', 'Alpina X900', 'Brightline 600', 'Cosma 500'])
    for i, r in enumerate(ALL): w[f'A{20+i}'] = r[0]; [ans(w, f'{c}{20+i}', v) for c, v in zip('BCD', r[1:])]
    for c, s in zip('BCD', (38000, 24000, 26000)): ans(w, f'{c}25', f'=SUM({c}20:{c}24)'); ans(w, f'{c}26', s * 8); ans(w, f'{c}27', f'={c}10*8'); ans(w, f'{c}28', f'=SUM({c}25:{c}27)')
    for r, t in ((25, 'Costs once'), (26, 'Service, eight years'), (27, 'Gas, eight years'), (28, 'Eight years, together')): w[f'A{r}'] = t
    todo(w, 'B20:D28', Z); total(w, 25, 4); total(w, 28, 4)
    w = b.sheet('Savings', 'What do we really save?', 'A year, dollars. Ray’s numbers are for the X900. Ours are for the Brightline 600', [44, 14, 14, 24, 60], 'B5'); head(w, 4, ['', 'Ray says', 'We can prove', 'Who signs for it', 'Proof'])
    w['A5'] = 'People that we don’t need any more'; w['B5'] = 4; ans(w, 'C5', 2); ans(w, 'D5', 'Head of production, Ray'); ans(w, 'E5', 'One retires in March. One open job stays open'); w['A6'] = 'What one person costs a year, with taxes'; w['B6'] = 57600; w['C6'] = 57600; w['A7'] = 'People'; w['B7'] = '=B5*B6'; ans(w, 'C7', '=C5*C6')
    for r, t, x, y, s, p in SAV: w[f'A{r}'] = t; w[f'B{r}'] = x; ans(w, f'C{r}', y); ans(w, f'D{r}', s); ans(w, f'E{r}', p)
    w['A12'] = 'Savings a year'; w['B12'] = '=SUM(B7:B11)'; ans(w, 'C12', '=SUM(C7:C11)'); fmt(w, 'B5:C12', Z); todo(w, 'C5:C5', '0'); todo(w, 'C7:C11', Z); todo(w, 'D5:E11', 'General'); total(w, 12, 5); w['A14'] = 'Ray also says: “We could wash for three more hotels.” Nobody has asked them yet, so it isn’t in the sum.'
    w = b.sheet('Case', 'The case for the Brightline 600', 'Order in January 2027, start on 1 July 2027. Dollars', [42, 13] + [11] * 8, 'B5'); head(w, 4, ['', 'Start'] + [f'Year {i}' for i in range(1, 9)])
    w['A5'] = 'Machine, with everything'; w['A6'] = 'Three weeks of change'; w['A7'] = 'Part of the year that it works'; w['A8'] = 'Savings'; w['A9'] = 'Money in and out'
    ans(w, 'B5', '=-Offers!C25'); w['B6'] = -22500; ans(w, 'B9', '=B5+B6')
    for i, c in enumerate('CDEFGHIJ'): w[f'{c}7'] = .5 if i == 0 else 1; ans(w, f'{c}8', f'={c}7*Savings!$C$12'); ans(w, f'{c}9', f'={c}8')
    fmt(w, 'B5:J9', Z); fmt(w, 'C7:J7', '0%'); todo(w, 'B5:B5', Z); todo(w, 'C8:J8', Z); todo(w, 'B9:J9', Z); w['A11'] = 'We want each year'; w['B11'] = .1; w['B11'].number_format = '0%'
    for r, t, f, nf in ((12, 'Worth today, after all costs', '=B9+NPV(B11,C9:J9)', Z), (13, 'Savings that we need each year', '=-B9/NPV(B11,C7:J7)', Z), (14, 'Savings may fall by', '=1-B13/Savings!C12', '0%')): w[f'A{r}'] = t; ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', nf)
    for f, k in (('B12<0', RED), ('AND(ISNUMBER(B12),B12>=0)', GRN)): w.conditional_formatting.add('B12', FormulaRule(formula=[f], **k))
    w = b.sheet('One year later', 'One year later', 'July 2027 to June 2028, for the Brightline 600. Dollars', [34, 14, 14, 14, 26, 48], 'B5'); head(w, 4, ['', 'Plan', 'Real', 'Difference', 'Who signed for it', 'What happened?'])
    for i, (t, p, r, s, n) in enumerate([('People', 115200, 57600, 'Head of production, Ray', 'The second job was filled again in April'), ('Gas', 38000, 31000, 'Head of technology', 'The machine starts too early in the morning'), ('Repairs', 32000, 36000, 'Head of technology', None), ('New service contract', -24000, -24000, 'Head of technology', None), ('Late deliveries', 13000, 13000, 'Head of transport', None)]): put(w, 5 + i, [t, p, r]); ans(w, f'D{5+i}', f'=C{5+i}-B{5+i}'); w[f'E{5+i}'] = s; ans(w, f'F{5+i}', n)
    w['A10'] = 'Savings'; w['B10'] = '=SUM(B5:B9)'; w['C10'] = '=SUM(C5:C9)'; ans(w, 'D10', '=C10-B10'); fmt(w, 'B5:C10', Z); todo(w, 'D5:D10', Z); todo(w, 'F5:F9', 'General'); total(w, 10, 6); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/juniper.xlsx', False); book(f'{o}/juniper-finished.xlsx', True); show(f'{o}/juniper-finished.xlsx')
