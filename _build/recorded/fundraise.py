# Builds the fundraising files. Run: python fundraise.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); Q = ['Q1 27', 'Q2 27', 'Q3 27', 'Q4 27', 'Q1 28', 'Q2 28', 'Q3 28', 'Q4 28']; C = 'CDEFGHIJ'
def make(path, done):
    b = Book('Tillo: money for a young company', 'A made-up software company for dentists. For the Marginova finance courses. No real company data.', [('Plan', 'Customers, revenue, costs and cash for eight quarters'), ('Ask', 'How much money, and what for'), ('Shares', 'Who owns what, after the seed round and after Series A'), ('Investors', 'The numbers that investors check first'), ('Exit', 'Who gets what when the company is sold')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Plan', 'Eight quarters', 'US dollars', [34, 11] + [11.5] * 8, 'C5'); head(w, 4, ['', 'Start'] + Q)
    put(w, 5, ['New customers', None, 25, 32, 40, 50, 60, 72, 86, 100]); put(w, 6, ['People in the team', 9, 10, 12, 14, 16, 18, 20, 22, 24])
    for r, n in enumerate(['Customers at the end', 'Revenue', 'Cost to serve', 'Team', 'Marketing and office', 'Cash we use', 'Cash at the end'], 8): w[f'A{r}'] = n
    w['B8'] = 60; w['B14'] = 380000; w['A8'] = 'Customers at the end'
    for r, (n, v, f) in enumerate([('Price a month', 520, N), ('Customers who leave, a quarter', .04, '0%'), ('Cost to serve, % of revenue', .20, '0%'), ('One person, a quarter', 27000, N), ('Office and tools, a quarter', 30000, N), ('Marketing for one new customer', 1800, N)], 17): w[f'A{r}'] = n; w[f'B{r}'] = v; w[f'B{r}'].number_format = f
    for p, c in zip('BCDEFGHI', C):
        for r, f in ((8, f'={p}8*(1-$B$18)+{c}5'), (9, f'=({p}8+{c}8)/2*$B$17*3'), (10, f'=-{c}9*$B$19'), (11, f'=-{c}6*$B$20'), (12, f'=-{c}5*$B$22-$B$21'), (13, f'=SUM({c}9:{c}12)'), (14, f'={p}14+{c}13')): ans(w, f'{c}{r}', f)
    total(w, 13, 10); total(w, 14, 10); todo(w, 'C8:J14'); fmt(w, 'B8:B14', N); w.conditional_formatting.add('C14:J14', FormulaRule(formula=['C14<0'], **RED))
    w = b.sheet('Ask', 'How much money do we need?', 'US dollars', [50, 16, 56], None); head(w, 4, ['', 'Number', 'Why'])
    for r, (n, f, t) in enumerate([('The deepest point of our cash', '=MIN(Plan!C14:J14)', 'Until the end of 2028'), ('If sales are 20% lower and six months late', 700000, 'Things always take longer'), ('What we ask for', '=ROUNDUP((B6-B5)/500000,0)*500000', 'Rounded up to half a million'), ('Cash we use now, a month', '=-Plan!C13/3', 'In the first quarter'), ('Months until the money is gone, today', '=Plan!B14/B8', 'So we have to start now')], 5):
        w[f'A{r}'] = n; w[f'C{r}'] = t
        if isinstance(f, str): ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', '0.0' if r == 9 else N)
        else: w[f'B{r}'] = f; w[f'B{r}'].number_format = N
    head(w, 12, ['What the money is for', 'Number', 'What we show at the end'])
    for r, (n, v, t) in enumerate([('Product: online booking and reminders', .45, 'Customers stay longer'), ('Sales: four people', .35, '400 customers'), ('Safety money', .20, 'Six more months')], 13): w[f'A{r}'] = n; w[f'C{r}'] = t; ans(w, f'B{r}', f'=$B$7*{v}')
    todo(w, 'B13:B15')
    w = b.sheet('Shares', 'Who owns what?', 'Prices in US dollars', [34, 15, 11, 4, 15, 11, 4, 15, 11], None)
    for c, t in (('B', 'Today'), ('E', 'After the seed round'), ('H', 'After Series A')): w[f'{c}4'] = t; w[f'{c}4'].font = Font(bold=True, color=BLUE)
    head(w, 5, ['', 'Shares', 'Part', '', 'Shares', 'Part', '', 'Shares', 'Part'])
    for r, n in enumerate(['Founders', 'Team (option pool)', 'Seed investors', 'Series A investors', 'All'], 6): w[f'A{r}'] = n
    w['B6'] = 8000000; w['B7'] = 0; w['B8'] = 0; w['B9'] = 0
    for r, n in enumerate(['Value before the money', 'New money', 'Value after the money', 'Price of a share', 'Worth of the founders’ shares'], 13): w[f'A{r}'] = n
    w['E13'], w['E14'], w['H13'], w['H14'] = 12000000, 3000000, 32000000, 8000000; w['A12'] = 'Team pool after each round'; w['E12'] = .10; w['H12'] = .10; fmt(w, 'E12:H12', '0%'); fmt(w, 'E13:H14', N)
    for c in 'EH': ans(w, f'{c}15', f'={c}13+{c}14')
    ans(w, 'B10', '=SUM(B6:B9)'); ans(w, 'E6', '=B6'); ans(w, 'E10', '=E6/(1-E14/E15-E12)'); ans(w, 'E8', '=E10*E14/E15'); ans(w, 'E7', '=E10*E12'); w['E9'] = 0
    ans(w, 'H6', '=E6'); ans(w, 'H8', '=E8'); ans(w, 'H10', '=(H6+H8)/(1-H14/H15-H12)'); ans(w, 'H9', '=H10*H14/H15'); ans(w, 'H7', '=H10*H12')
    for c, p in (('B', 'C'), ('E', 'F'), ('H', 'I')):
        for r in range(6, 11): ans(w, f'{p}{r}', f'={c}{r}/{c}$10')
        todo(w, f'{c}10:{c}10', '#,##0'); todo(w, f'{p}6:{p}10', P); fmt(w, f'{c}6:{c}9', '#,##0;(#,##0);-')
    todo(w, 'E6:E8', '#,##0'); todo(w, 'H6:H9', '#,##0')
    for c in 'EH': ans(w, f'{c}16', f'={c}14/{c}{8 if c == "E" else 9}'); ans(w, f'{c}17', f'={c}6*{c}16'); todo(w, f'{c}15:{c}15'); todo(w, f'{c}16:{c}16', '0.00'); todo(w, f'{c}17:{c}17')
    w = b.sheet('Investors', 'What they check first', 'End of 2027', [44, 15, 24, 52], None); head(w, 4, ['', 'Tillo', 'Many investors like', 'What it says'])
    for r, (n, f, g, l, t) in enumerate([('Revenue a year, at today’s speed (ARR)', '=Plan!F8*Plan!B17*12', N, 'around 1 million', 'Are there real customers?'), ('Growth in a year', '=Plan!F8/Plan!B8-1', '0%', 'over 100%', 'Do more and more people want it?'), ('Gross margin', '=1-Plan!B19', '0%', 'over 75%', 'Is it software, or people?'), ('Customers who leave, a year', '=1-(1-Plan!B18)^4', '0%', 'under 15%', 'Do they stay?'), ('Cost of a new customer', '=-(SUM(Plan!C12:F12)+SUM(Plan!C11:F11)*30%)/SUM(Plan!C5:F5)', N, '', 'Marketing, and 30% of the team'), ('Months to earn it back', '=B9/(Plan!B17*B7)', '0.0', 'under 18', 'How long is the money gone?'), ('Cash used for 1 dollar of new ARR', '=-SUM(Plan!C13:F13)/((Plan!F8-Plan!B8)*Plan!B17*12)', '0.0', 'under 2', 'Is the growth too expensive?')], 5): w[f'A{r}'] = n; ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', g); w[f'C{r}'] = l; w[f'C{r}'].alignment = Alignment(horizontal='center'); w[f'D{r}'] = t
    w = b.sheet('Exit', 'The company is sold. Who gets what?', 'US dollars, millions. Investors get their money back first, or their part, whichever is more', [36, 13, 13, 13, 13], 'B5'); head(w, 4, ['Price', 15, 40, 100, 250]); 
    for r, n in enumerate(['Series A investors', 'Seed investors', 'Founders', 'Team', 'All'], 5): w[f'A{r}'] = n
    for c in 'BCDE':
        for r, f in ((5, f'=MAX(Shares!$H$14/10^6,Shares!$I$9*{c}4)'), (6, f'=MAX(Shares!$E$14/10^6,({c}4-{c}5)*Shares!$I$8/(1-Shares!$I$9))'), (7, f'=({c}4-{c}5-{c}6)*Shares!$I$6/(Shares!$I$6+Shares!$I$7)'), (8, f'={c}4-{c}5-{c}6-{c}7'), (9, f'=SUM({c}5:{c}8)'), (11, f'={c}7/{c}4')): ans(w, f'{c}{r}', f)
    w['A11'] = 'The founders’ part of the price'; todo(w, 'B5:E8', '0.0'); total(w, 9, 5); todo(w, 'B9:E9', '0.0'); todo(w, 'B11:E11', '0%'); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/tillo-round.xlsx', False); make(f'{o}/tillo-round-finished.xlsx', True); show(f'{o}/tillo-round-finished.xlsx')
