# Builds the Prompt Writing for Finance files. Run: python prompting.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
C = 'Orchard Lane Coffee'
REV = [('Wholesale', 214600, 205000), ('Online shop', 88300, 96000), ('Cafés', 61900, 62000)]
COS = [('Green coffee', 118800, 108500), ('Packaging', 21800, 20900), ('Delivery to customers', 24300, 20400)]
OVH = [('Payroll', 96400, 97500), ('Rent', 22000, 22000), ('Marketing', 19800, 14000), ('Repairs', 9600, 3000), ('Software', 4700, 4200), ('Professional fees', 7500, 4000)]
O_REV = [('Wholesale', 201800, 199000), ('Online shop', 83100, 84000), ('Cafés', 60400, 61000)]
O_COS = [('Green coffee', 104900, 103400), ('Packaging', 20100, 20300), ('Delivery to customers', 22700, 19900)]
O_OVH = [('Payroll', 101300, 97500), ('Rent', 22000, 22000), ('Marketing', 10900, 14000), ('Repairs', 2700, 3000), ('Software', 5300, 4200), ('Professional fees', 2400, 2400)]
LED = [(2, 'Rent', 'City Lofts', 'Roastery rent', 14500), (2, 'Rent', 'City Lofts', 'Café rent, two shops', 7500), (3, 'Software', 'TillPoint', 'Till system, monthly', 1900), (3, 'Software', 'Ledgerly', 'Accounting, monthly', 620), (4, 'Software', 'ShopFront', 'Online shop, monthly', 1480),
 (4, 'Marketing', 'Social ads', 'Week 1', 2000), (5, 'Delivery to customers', 'Parcel Post', 'Week 1', 3350), (6, 'Repairs', 'Brew Service', 'Espresso machine service, two cafés', 1150), (9, 'Repairs', 'Roastworks', 'Roaster drum bearing broke, emergency call-out', 7200), (10, 'Professional fees', 'Bell & Tate', 'Bookkeeper, monthly', 2400),
 (11, 'Marketing', 'Social ads', 'Week 2', 2000), (12, 'Delivery to customers', 'Parcel Post', 'Week 2', 3420), (12, 'Marketing', 'Studio Finch', 'Photographer, gift boxes', 1300), (13, 'Marketing', 'Orchard Lane', 'Free samples for shops', 3100), (16, 'Professional fees', 'Rowan Audit', 'Year-end audit, payment 1 of 2', 3900), (17, 'Software', 'PC Corner', 'New laptop for Mia', 700),
 (18, 'Marketing', 'Social ads', 'Week 3', 2000), (18, 'Marketing', 'Brightside', 'Christmas campaign, planned for December', 5200), (19, 'Delivery to customers', 'Parcel Post', 'Week 3', 3610), (19, 'Repairs', 'Lockwell', 'Café door lock', 380), (20, 'Professional fees', 'Hale Legal', 'Trademark, new logo', 1200), (23, 'Delivery to customers', 'Vanline', 'Van hire, November', 4800),
 (24, 'Repairs', 'Brew Service', 'New burrs for the grinder', 870), (25, 'Marketing', 'Social ads', 'Week 4', 2000), (25, 'Marketing', 'Print Hub', 'Leaflets for the trade fair', 2200), (26, 'Delivery to customers', 'Parcel Post', 'Week 4', 3720), (27, 'Payroll', 'Payroll', 'November, 27 people', 96400), (30, 'Delivery to customers', 'Parcel Post', 'Peak season surcharge, from 1 November to 15 January', 2900), (30, 'Delivery to customers', 'City Fuel', 'Fuel, two vans', 2500)]
CUS = [('Marlow Hotels', 2400, 38400, 22, 1, 900), ('Corner Bakehouse', 1150, 18400, 9, 0, 150), ('City Canteens', 3100, 37200, 64, 2, 1400), ('Northside Gym', 420, 7140, 13, 1, 220), ('Fable Bookshops', 900, 14850, 12, 0, 180), ('Union Offices', 1900, 18240, 84, 3, 1650), ('Petit Cafés', 1300, 22100, 12, 0, 0), ('Station Kiosks', 1650, 15675, 78, 1, 600), ('Hillview Clinic', 380, 6460, 8, 0, 110), ('Lantern Cinemas', 760, 11400, 10, 1, 260), ('Brook Farm Shops', 640, 10240, 11, 0, 0), ('Two Rivers College', 892, 14495, 9, 0, 240)]
assert sum(x[2] for x in CUS) == REV[0][1]
for n, v, _ in COS[2:] + OVH: assert sum(l[4] for l in LED if l[1] == n) == v, n
def pl(b, tab, month, rev, cos, ovh, done, open_=True):
    w = b.sheet(tab, f'{C}: {month}', 'US dollars. Better (worse): a minus means less profit than planned', [26, 13, 13, 15, 12, 14], 'B5'); head(w, 4, ['Line', 'Actual', 'Budget', 'Better (worse)', '% of budget', 'Explain it?'])
    r = 5; at = {}
    def line(n, a, c, s): nonlocal r; put(w, r, [n, a, c]); at[n] = r; calc(r, s, True); r += 1
    def calc(q, s, flag):
        if done or not open_: w[f'D{q}'] = f'=(B{q}-C{q})*{s}' if s < 0 else f'=B{q}-C{q}'; w[f'E{q}'] = f'=D{q}/C{q}'
        if flag and (done or not open_): w[f'F{q}'] = f'=IF(AND(ABS(D{q})>=2000,ABS(E{q})>=5%),"Yes","")'
        w[f'F{q}'].alignment = Alignment(horizontal='center')
    def tot(n, f): nonlocal r; w[f'A{r}'] = n; w[f'B{r}'] = f.replace('#', 'B'); w[f'C{r}'] = f.replace('#', 'C'); calc(r, -1 if n in ('Overheads',) else 1, False); at[n] = r; total(w, r, 6); r += 1
    for x in rev: line(*x, 1)
    tot('Revenue', '=SUM(#5:#7)')
    for x in cos: line(*x, -1)
    tot('Gross profit', '=#8-SUM(#9:#11)')
    for x in ovh: line(*x, -1)
    tot('Overheads', '=SUM(#13:#18)'); tot('EBITDA', '=#12-#19')
    fmt(w, 'B5:D20', N); fmt(w, 'E5:E20', '0.0%;(0.0%);-')
    if open_: todo(w, 'D5:D20'); todo(w, 'E5:E20', '0.0%;(0.0%);-'); todo(w, 'F5:F20', 'General')
    w.conditional_formatting.add('F5:F20', FormulaRule(formula=['F5="Yes"'], **YEL)); return w
def make(path, done):
    b = Book('Orchard Lane Coffee: practice file for prompts', 'A made-up coffee company for the Marginova finance courses. It roasts coffee and sells it to businesses, online and in two cafés. No real company data.', [('P&L', 'November 2026 against budget'), ('Ledger', 'The bills behind delivery and overheads'), ('Coffee', 'Kilos and price, plan and actual'), ('House rules', 'How this company counts. Paste them into your prompt'), ('Examples', 'Two good comments and one bad one'), ('Customers', 'Twelve business customers, and what each one really earns'), ('October', 'Last month, for testing a prompt'), ('Test', 'Five checks: does the prompt work?'), ('Prompt list', 'Your own library')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = pl(b, 'P&L', 'November 2026', REV, COS, OVH, done)
    w['A22'] = 'Gross margin, two ways'; w['A22'].font = Font(bold=True); w['A23'] = 'With delivery as a cost'; ans(w, 'B23', '=B12/B8'); w['A24'] = 'Without delivery'; ans(w, 'B24', '=(B12+B11)/B8'); todo(w, 'B23:B24', P)
    w = b.sheet('Ledger', 'Bills in November 2026', 'US dollars. Delivery and overheads only', [13, 22, 16, 50, 13], 'A5'); head(w, 4, ['Date', 'Line', 'Who', 'Text', 'Amount'])
    for i, (d, l, who, t, a) in enumerate(LED): put(w, 5 + i, [dt.date(2026, 11, d), l, who, t, a]); w[f'A{5+i}'].number_format = DT; w[f'E{5+i}'].number_format = N
    w = b.sheet('Coffee', 'Why did green coffee cost more?', 'US dollars', [34, 14, 14, 14], 'A5'); head(w, 4, ['', 'Actual', 'Budget', 'Difference']); put(w, 5, ['Kilos', 18000, 17500]); put(w, 6, ['Price for one kilo', 6.6, 6.2]); put(w, 7, ['Cost']); w['B7'] = '=B5*B6'; w['C7'] = '=C5*C6'
    for r in (5, 6, 7): w[f'D{r}'] = f'=B{r}-C{r}'
    fmt(w, 'B5:D7', N); fmt(w, 'B6:D6', '0.00'); w['A9'] = 'Because we used more'; ans(w, 'B9', '=D5*C6'); w['A10'] = 'Because the price went up'; ans(w, 'B10', '=D6*B5'); w['A11'] = 'Both'; ans(w, 'B11', '=B9+B10'); total(w, 11, 2); todo(w, 'B9:B11')
    w = b.sheet('House rules', 'How we count at Orchard Lane', 'Paste this at the top of every prompt about our numbers', [24, 96], None); head(w, 4, ['Rule', 'What it means'])
    for i, x in enumerate(RULES): put(w, 5 + i, x); w[f'A{5+i}'].font = Font(bold=True); w[f'B{5+i}'].alignment = Alignment(wrap_text=True, vertical='top')
    w['A11'] = 'Version 2, after the test'; w['A11'].font = Font(bold=True); w['A12'] = 'Big enough to explain'; ans(w, 'B12', 'At least 2,000 dollars and at least 5% of the budget. Or at least 3,500 dollars, whatever the percent.'); todo(w, 'B12:B12', 'General'); w['B12'].alignment = Alignment(wrap_text=True, vertical='top')
    w = b.sheet('Examples', 'Show it what good looks like', 'From our October report', [12, 100], None); head(w, 4, ['', 'Comment'])
    for i, x in enumerate(EXAMPLES): put(w, 5 + i, x); w[f'A{5+i}'].font = Font(bold=True); w[f'B{5+i}'].alignment = Alignment(wrap_text=True, vertical='top')
    w = b.sheet('Customers', 'Who do we really earn money with?', 'Business customers, November 2026, US dollars', [22, 9, 11, 12, 11, 12, 13, 13, 13, 15, 4, 32, 10], 'B5'); head(w, 4, ['Customer', 'Kilos', 'Sales', 'Deliveries', 'Training visits', 'Machine on loan', 'Coffee and packaging', 'Delivery cost', 'Training cost', 'What we keep'])
    for i, x in enumerate(CUS):
        r = 5 + i; put(w, r, x); ans(w, f'G{r}', f'=B{r}*$M$5'); ans(w, f'H{r}', f'=D{r}*$M$6'); ans(w, f'I{r}', f'=E{r}*$M$7'); ans(w, f'J{r}', f'=C{r}-F{r}-G{r}-H{r}-I{r}')
    w['A17'] = 'All'
    for c in 'BCDEF': w[f'{c}17'] = f'=SUM({c}5:{c}16)'
    for c in 'GHIJ': ans(w, f'{c}17', f'=SUM({c}5:{c}16)')
    total(w, 17, 10); fmt(w, 'B5:F17', N); todo(w, 'G5:J17'); head(w, 4, ['Cost', 'US$'], 12)
    for r, (n, v) in enumerate([('Coffee and packaging, one kilo', 7.8), ('One delivery', 38), ('One training visit', 120)], 5): put(w, r, [n, v], 12); w[f'M{r}'].number_format = '0.00'
    w.conditional_formatting.add('J5:J16', FormulaRule(formula=['AND(ISNUMBER(J5),J5<0)'], **RED))
    pl(b, 'October', 'October 2026', O_REV, O_COS, O_OVH, True, False)
    w = b.sheet('Test', 'Does the prompt work?', 'Run it on October. We know these answers, because the report was checked and sent', [54, 20, 20, 20, 12, 12], 'A5'); head(w, 4, ['Check', 'We know', 'Version 1 said', 'Version 2 said', 'Version 1', 'Version 2'])
    for i, (q, a, p1, p2) in enumerate(TEST):
        r = 5 + i; put(w, r, [q, a]); ans(w, f'C{r}', p1); ans(w, f'D{r}', p2); ans(w, f'E{r}', f'=IF(C{r}=B{r},"Pass","Fail")'); ans(w, f'F{r}', f'=IF(D{r}=B{r},"Pass","Fail")')
        for c in 'BCDEF': w[f'{c}{r}'].alignment = Alignment(horizontal='center', wrap_text=True)
    w['A10'] = 'Passed'; ans(w, 'E10', '=COUNTIF(E5:E9,"Pass")'); ans(w, 'F10', '=COUNTIF(F5:F9,"Pass")'); total(w, 10, 6); todo(w, 'C5:D9', '#,##0.#;(#,##0.#);0'); todo(w, 'E5:F9', 'General'); fmt(w, 'B5:B9', '#,##0;(#,##0);0'); fmt(w, 'B8:D8', '0.0'); fmt(w, 'C5:D7', '#,##0;(#,##0);0'); fmt(w, 'C9:D9', '0')
    for t, k in (('Pass', GRN), ('Fail', RED)): w.conditional_formatting.add('E5:F9', FormulaRule(formula=[f'E5="{t}"'], **k))
    w = b.sheet('Prompt list', 'Prompts we use again', 'One row for each prompt', [30, 34, 34, 40, 12, 14], 'A5'); head(w, 4, ['Name', 'When we use it', 'What it needs', 'How we check it', 'Version', 'Last tested'])
    for i, x in enumerate(LIB if done else LIB[:1]):
        put(w, 5 + i, x); w[f'F{5+i}'].number_format = DT
        for c in 'ABCD': w[f'{c}{5+i}'].alignment = Alignment(wrap_text=True, vertical='top')
    if not done: todo(w, 'A6:F10', 'General')
    b.save(path)
RULES = [('Gross profit', 'Delivery to customers is a cost of sales. Take it off before gross profit.'), ('Signs', 'Better means more profit than planned. Show worse in brackets, for sales and for costs.'), ('Big enough to explain', 'At least 2,000 dollars and at least 5% of the budget. Both.'), ('Months', 'Calendar months. Our year ends on 31 December.'), ('When you don’t know', 'Write “not in the file”, and say who could know it. Never guess a reason.')]
EXAMPLES = [('Good 1', 'Payroll, 3,800 worse. Two people started in October, a month before the plan. It stays for November, and then we are back on budget.'), ('Good 2', 'Marketing, 3,100 better. The photo shoot moved to November. It is not a saving, the bill comes next month.'), ('Bad', 'Payroll costs were unfavourable compared to budget due to higher than expected staff costs during the period.')]
TEST = [('How many lines need a comment?', 3, 2, 3), ('Marketing, better (worse)', 3100, 3100, 3100), ('Delivery, better (worse)', -2800, -2800, -2800), ('Gross margin, in %', 57.2, 57.2, 57.2), ('Reasons that it made up', 0, 0, 0)]
LIB = [('Explain a cost over budget', 'When a manager asks “why?”', 'P&L, ledger, name of the reader', 'Reasons add up to the total', 2, dt.date(2026, 12, 4)), ('Pick the lines to explain', 'First day of the report', 'P&L, house rules', 'Run it on last month', 2, dt.date(2026, 12, 4)), ('Write the comments', 'After the lines are clear', 'Two good examples', 'Every number is in the file', 1, dt.date(2026, 12, 4)), ('Profit by customer, three steps', 'Every quarter', 'Customer list, cost for one kilo, delivery and visit', 'Sales add up to the P&L', 1, dt.date(2026, 12, 4))]
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/orchard-lane.xlsx', False); make(f'{o}/orchard-lane-finished.xlsx', True); show(f'{o}/orchard-lane-finished.xlsx')
