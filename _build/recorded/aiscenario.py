# Builds the workbook for Scenario Planning with AI. Run: python aiscenario.py OUTDIR
import sys, os
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
W = [('Full cups', 380, 14.0, 5.8), ('Golden beans', 315, 15.4, 8.4), ('Quiet cafés', 245, 13.4, 5.6), ('Double trouble', 235, 14.6, 8.4)]
WI = [('Beans cost 30% more', '=-Today!B5*Today!B7*0.3'), ('15% fewer kilos, people drink coffee at home', '=-Today!B5*0.15*(Today!B6-Today!B7-Today!B8)'), ('Our largest customer leaves, 12% of kilos', '=-Today!B5*0.12*(Today!B6-Today!B7-Today!B8)'), ('Cafés accept a price that’s 5% higher', '=Today!B5*Today!B6*0.05'), ('Shipping costs twice as much, now 0.45 for a kilo', '=-Today!B5*0.45'), ('Energy costs 40% more, now 0.50 for a kilo', '=-Today!B5*0.5*0.4'), ('Wages go up by 6%, now 900 a year', '=-900*0.06'), ('Rent goes up by 10%, now 240 a year', '=-240*0.1')]
SG = [('July', 6.0, 5.8), ('August', 6.1, 5.8), ('September', 6.2, 5.9), ('October', 6.6, 5.7), ('November', 6.9, 5.9), ('December', 7.3, 6.0)]
def book(path, done):
    b = Book('Bluff Street Coffee: four worlds for 2027', 'A made-up coffee roaster, for the Marginova finance courses. No real company data.', [('Today', 'All lessons: 2026, the starting point'), ('What if', 'Lesson 1: which question is worth a scenario?'), ('Worlds', 'Lessons 2 and 3: four worlds, with numbers'), ('Options', 'Lesson 4: buy a roaster, rent time, or wait?'), ('Signals', 'Lesson 5: which world is coming?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Today', 'Bluff Street Coffee, 2026', 'Kilos and dollars in thousands', [46, 14, 52], 'B5'); head(w, 4, ['', '2026', 'What it is'])
    for r, x in ((5, ['Kilos sold, thousands', 300, 'Our roaster can do at most 320']), (6, ['Price of a kilo, dollars', 14, 'Average of cafés and offices']), (7, ['Beans for a kilo, dollars', 6.2, 'We buy them each month, without a contract']), (8, ['Bags, energy and shipping for a kilo', 1.3, '']), (10, ['Sales', '=B5*B6', '']), (11, ['Beans', '=B5*B7', '']), (12, ['Bags, energy and shipping', '=B5*B8', '']), (13, ['People, rent and the rest', 1610, '']), (14, ['Profit', '=B10-B11-B12-B13', '']), (16, ['Cash in the bank', 420, ''])): put(w, r, x)
    total(w, 14, 3); fmt(w, 'B5:B5', N); fmt(w, 'B6:B8', '0.00'); fmt(w, 'B10:B16', N)
    w = b.sheet('What if', 'Which question is worth a scenario?', 'One change at a time. Thousand dollars in a year', [54, 18, 20], 'B5'); head(w, 4, ['What if …', 'Change in profit', 'Of today’s profit'])
    for i, (t, f) in enumerate(WI): w[f'A{5+i}'] = t; ans(w, f'B{5+i}', f); ans(w, f'C{5+i}', f'=B{5+i}/Today!B$14')
    todo(w, 'B5:B12', '#,##0;-#,##0'); todo(w, 'C5:C12', '0%;-0%')
    w = b.sheet('Worlds', 'Four worlds for 2027', 'Kilos and dollars in thousands', [46] + [16] * 4, 'B5'); head(w, 4, [''] + [x[0] for x in W])
    for r, t in ((5, 'Kilos that people want, thousands'), (6, 'Kilos that we can roast'), (7, 'Price of a kilo, dollars'), (8, 'Beans for a kilo, dollars'), (9, 'Bags, energy and shipping for a kilo'), (11, 'What’s left from one kilo'), (12, 'What’s left from all kilos'), (13, 'People, rent and the rest'), (14, 'Profit'), (16, 'Cash at the end of 2027, if we do nothing')): w[f'A{r}'] = t
    for i, (_, k, p, bn) in enumerate(W):
        c = 'BCDE'[i]; w[f'{c}5'] = k; ans(w, f'{c}6', f'=MIN({c}5,320)'); w[f'{c}7'] = p; w[f'{c}8'] = bn; w[f'{c}9'] = '=Today!$B$8'; ans(w, f'{c}11', f'={c}7-{c}8-{c}9'); ans(w, f'{c}12', f'={c}6*{c}11'); w[f'{c}13'] = '=Today!$B$13'; ans(w, f'{c}14', f'={c}12-{c}13'); ans(w, f'{c}16', f'=Today!$B$16+{c}14')
    fmt(w, 'B5:E5', N); fmt(w, 'B7:E9', '0.00'); fmt(w, 'B13:E13', N); total(w, 14, 5); todo(w, 'B6:E6'); todo(w, 'B11:E11', '0.00'); todo(w, 'B12:E12'); todo(w, 'B14:E14', '#,##0;-#,##0'); todo(w, 'B16:E16', '#,##0;-#,##0')
    w = b.sheet('Options', 'Buy, rent, or wait?', 'What each option brings in three years, compared with waiting. Thousand dollars', [44] + [16] * 4 + [20], 'B5'); head(w, 4, [''] + [x[0] for x in W] + ['Largest regret'])
    for r, t in ((5, 'Kilos above 320 that we could sell'), (6, 'What’s left from one kilo'), (8, 'Buy a second roaster'), (9, 'Rent time at another roaster'), (10, 'Wait'), (12, 'Best option'), (14, 'Regret: buy'), (15, 'Regret: rent time'), (16, 'Regret: wait')): w[f'A{r}'] = t
    for i, c in enumerate('BCDE'):
        w[f'{c}5'] = f'=MAX(Worlds!{c}5-320,0)'; w[f'{c}6'] = f'=Worlds!{c}7-Worlds!{c}8-Worlds!{c}9'; ans(w, f'{c}8', f'=3*({c}5*{c}6+0.35*Worlds!{c}5-70)-480'); ans(w, f'{c}9', f'=3*{c}5*({c}6-2.2)'); w[f'{c}10'] = 0; ans(w, f'{c}12', f'=MAX({c}8:{c}10)')
        for r in (14, 15, 16): ans(w, f'{c}{r}', f'={c}$12-{c}{r-6}')
    for r in (14, 15, 16): ans(w, f'F{r}', f'=MAX(B{r}:E{r})')
    fmt(w, 'B5:E5', N); fmt(w, 'B6:E6', '0.00'); w['B10'].number_format = w['C10'].number_format = '0'; todo(w, 'B8:E9', '#,##0;-#,##0;0'); todo(w, 'B12:E12', '#,##0;-#,##0;0'); todo(w, 'B14:F16', '#,##0;-#,##0;0')
    w['A18'] = 'The roaster: 480 once, 70 a year for service, and 0.35 less energy for each kilo. Rented time: 2.20 for a kilo, only when we need it.'
    w = b.sheet('Signals', 'Which world is coming?', 'The last six months of 2026. Expensive: beans above 7.00. Full: more than 5.6 thousand kilos a week', [16, 18, 22, 14, 14, 20], 'B5'); head(w, 4, ['Month', 'Beans, a kilo', 'Kilos a week, thousands', 'Beans', 'Cups', 'World'])
    for i, r in enumerate(SG):
        r_ = 5 + i; put(w, r_, list(r)); ans(w, f'D{r_}', f'=IF(B{r_}>7,"Expensive","Cheap")'); ans(w, f'E{r_}', f'=IF(C{r_}>5.6,"Full","Quiet")'); ans(w, f'F{r_}', f'=IF(D{r_}="Cheap",IF(E{r_}="Full","Full cups","Quiet cafés"),IF(E{r_}="Full","Golden beans","Double trouble"))')
    fmt(w, 'B5:B10', '0.00'); fmt(w, 'C5:C10', '0.0'); todo(w, 'D5:F10', 'General'); w['A12'] = 'Beans go up by … a month, last three months'; ans(w, 'F12', '=(B10-B7)/3'); todo(w, 'F12:F12', '0.00'); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/bluff.xlsx', False); book(f'{o}/bluff-finished.xlsx', True); show(f'{o}/bluff-finished.xlsx')
