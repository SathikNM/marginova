# Builds the workbook for Audit a Financial Model with AI. Run: python aiaudit.py OUTDIR
import sys, os
from book import *
from openpyxl.formatting.rule import FormulaRule, CellIsRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
INP = [('Washes a day, one site', 118, 'Our six sites, average of 2026', N), ('Open days a year', 340, '', N), ('More washes each year', .02, '', '0%'), ('A new site in its first year', .5, 'Compared with an old one', '0%'), ('Price of a wash', 14, 'Dollars', D2), ('Price rise a year', .03, '', '0%'), ('Water and soap for a wash', 3.2, 'Dollars', D2), ('Water and soap, rise a year', .04, '', '0%'), ('People, one site', 5, '', N), ('One person a year', 34000, 'Dollars, with taxes', N), ('Wages, rise a year', .03, '', '0%'), ('Rent, one site', 5000, 'Dollars a month', N), ('Rent, rise a year', .02, '', '0%'), ('Repairs, part of revenue', .04, '', '0%'), ('Office', 240000, 'Dollars a year', N), ('Office, rise a year', .03, '', '0%'), ('Loan, 1 January 2028', 2400000, 'Four new sites', N), ('Interest', .08, 'A year', '0%'), ('Paid back in … years', 4, '', N), ('Tax', .25, 'Part of the profit', '0%'), ('The bank wants a cover of', 1.25, 'Each year', D2)]
I = {n: f'Inputs!$B${5+i}' for i, (n, *_) in enumerate(INP)}
g = lambda n: next(I[k] for k in I if k.startswith(n))
ROWS = ['Sites', 'New sites this year', 'Washes, thousands', 'Price of a wash', 'Revenue', 'Water and soap', 'People', 'Rent', 'Repairs', 'Office', 'All costs', 'Profit before loan and tax', 'Interest', 'Tax', 'Money for the loan', 'Paid back', 'Loan payment', 'Cover', 'Loan at the end']
def book(path, done):
    b = Book('Tidewell Car Wash: does the loan work?', 'A made-up company for the Marginova finance courses. No real company data. Dollars in thousands, if nothing else is said.', [('Inputs', 'What the owner typed in'), ('Model', 'Five years, and the cover for the bank' + ('. All findings are repaired here' if done else '. There are seven problems in it')), ('Map', 'Lesson 2: which cells are typed?'), ('Sense', 'Lesson 3: can this be true?'), ('Tests', 'Lesson 4: break it on purpose'), ('Findings', 'Lesson 5: what you found, and what it changes')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Inputs', 'Inputs', 'From the owner of Tidewell, 14 December 2026', [38, 16, 42], 'B5'); head(w, 4, ['What', 'Number', 'Note'])
    for i, (n, v, t, f) in enumerate(INP): put(w, 5 + i, [n, v, t or None]); w[f'B{5+i}'].number_format = f
    w = b.sheet('Model', 'Tidewell, five years', 'Thousands of dollars. Two new sites in 2028, and two in 2029', [30] + [13] * 5, 'B5'); head(w, 4, ['', 2027, 2028, 2029, 2030, 2031])
    for i, t in enumerate(ROWS): w[f'A{5+i}'] = t
    for i, c in enumerate('BCDEF'):
        p = 'ABCDE'[i]; n = f'({c}$4-2027)'; put(w, 5, [6, 8, 10, 10, 10][i:i+1], 2 + i); w[f'{c}6'] = 0 if i == 0 else f'={c}5-{p}5'
        eff = f'({c}5-{c}6*(1-{g("A new site")}))' if done else f'{c}5'
        w[f'{c}7'] = f'={eff}*{g("Washes")}*{g("Open")}/1000*(1+{g("More")})^{n}'; w[f'{c}8'] = f'={g("Price of")}*(1+{g("Price rise")})^{n}'
        w[f'{c}9'] = 6900 if c == 'E' and not done else f'={c}7*{c}8'; w[f'{c}10'] = f'={c}7*{I["Water and soap for a wash"]}*(1+{I["Water and soap, rise a year"]})^{n}'
        w[f'{c}11'] = f'={"C" if c == "D" and not done else c}5*{g("People")}*{g("One person")}/1000*(1+{g("Wages")})^{n}'
        w[f'{c}12'] = f'={c}5*{I["Rent, one site"]}{"*12" if done else ""}/1000*(1+{I["Rent, rise a year"]})^{n}'; w[f'{c}13'] = f'={c}9*{g("Repairs")}'; w[f'{c}14'] = f'={I["Office"]}/1000*(1+{I["Office, rise a year"]})^{n}'
        w[f'{c}15'] = f'=SUM({c}10:{c}{14 if done else 13})'; w[f'{c}16'] = f'={c}9-{c}15'
        w[f'{c}17'] = 0 if i == 0 else f'={g("Loan")}/1000*{g("Interest")}' if i == 1 else f'={p}23*{g("Interest")}'
        t = f'({c}16-{c}17)*{g("Tax")}'; w[f'{c}18'] = (f'=MAX(0,{t})' if done else f'=({c}16-{c}17)/4' if c == 'F' else f'={t}')
        w[f'{c}19'] = f'={c}16-{c}18'; w[f'{c}20'] = 0 if i == 0 else f'={g("Loan")}/1000/{g("Paid")}'; w[f'{c}21'] = f'={c}17+{c}20'; w[f'{c}22'] = None if i == 0 else f'={c}19/{c}21'
        w[f'{c}23'] = 0 if i == 0 else f'={g("Loan")}/1000-{c}20' if i == 1 else f'={p}23-{c}20'
    w['A25'] = 'Is the loan paid back?'; w['B25'] = '=IF(ABS(F23)<0.01,"OK","Look")' if done else 'OK'
    fmt(w, 'B5:F23', N); fmt(w, 'B8:F8', D2); fmt(w, 'B22:F22', '0.00'); total(w, 9, 6); total(w, 16, 6); total(w, 22, 6)
    w.conditional_formatting.add('C22:F22', CellIsRule(operator='lessThan', formula=[g('The bank')], **RED)); w.conditional_formatting.add('C22:F22', CellIsRule(operator='greaterThanOrEqual', formula=[g('The bank')], **GRN))
    w = b.sheet('Map', 'Which cells are typed?', 'The first two rows, sites and new sites, are typed on purpose', [30] + [13] * 5, 'B5'); head(w, 4, ['', 2027, 2028, 2029, 2030, 2031])
    for i, t in enumerate(ROWS): w[f'A{5+i}'] = t; [ans(w, f'{c}{5+i}', f'=IF(_xlfn.ISFORMULA(Model!{c}{5+i}),"",IF(Model!{c}{5+i}="","","typed"))') for c in 'BCDEF']
    w['A25'] = 'Is the loan paid back?'; ans(w, 'B25', '=IF(_xlfn.ISFORMULA(Model!B25),"","typed")'); todo(w, 'B5:F23', 'General'); todo(w, 'B25:B25', 'General'); w.conditional_formatting.add('B5:F25', FormulaRule(formula=['B5="typed"'], **RED))
    w = b.sheet('Sense', 'Can this be true?', 'Small questions for 2027', [50, 16, 52], 'B5'); head(w, 4, ['Question', 'Number', 'What do you think?'])
    for i, (q, f, t, nf) in enumerate([('Washes an hour at one site, if it’s open for 10 hours', f'={g("Washes")}/10', 'A machine can do about 20. That’s fine', '0.0'), ('Rent for one site in the model, dollars a month', '=Model!B12/Model!B5*1000/12', 'The contract says 5,000' if done else None, N), ('Profit from 100 dollars of revenue', '=Model!B16/Model!B9*100', 'It was 24 in 2026' if done else None, '0'), ('Revenue of one site, 2031 compared with 2027', '=(Model!F9/Model!F5)/(Model!B9/Model!B5)-1', '5% more each year. Ask for the reasons', '0%'), ('Rent, part of revenue', '=Model!B12/Model!B9', 'Similar companies: 8% to 12%', P)]): w[f'A{5+i}'] = q; ans(w, f'B{5+i}', f); ans(w, f'C{5+i}', t); todo(w, f'B{5+i}:B{5+i}', nf)
    todo(w, 'C5:C9', 'General'); w['A11'] = 'From the books of 2026: profit before loan and tax was 24 dollars from 100 dollars of revenue.'
    w = b.sheet('Tests', 'Break it on purpose', 'Change one input, look, and change it back', [40, 44, 44, 10], 'A5'); head(w, 4, ['Test', 'What should happen?', 'What happened?', 'Fine?'])
    for i, (t, e, h, k) in enumerate([('Washes a day: 0', 'Revenue is 0 in each year', '2030 still shows 6,900', 'No'), ('A new site in its first year: 0%', 'Cover in 2028 and 2029 falls', 'Nothing moves', 'No'), ('Washes a day: 40', 'A loss, and no tax', 'Tax is below zero. The state pays us', 'No'), ('Interest: 16%', 'Cover falls, and most in 2028', 'It does', 'Yes'), ('Paid back in 5 years', 'The check says “Look”', 'It still says “OK”', 'No'), ('Rent: twice as much', 'Costs go up by 360 in 2027', 'They go up by 30', 'No')]): put(w, 5 + i, [t]); [ans(w, f'{c}{5+i}', v) for c, v in zip('BCD', (e, h, k))]
    todo(w, 'B5:D10', 'General'); w.conditional_formatting.add('D5:D10', FormulaRule(formula=['D5="No"'], **RED)); w.conditional_formatting.add('D5:D10', FormulaRule(formula=['D5="Yes"'], **GRN))
    w = b.sheet('Findings', 'What we found', 'Repaired one after another, in this order', [5, 20, 58, 15, 15, 15, 15], 'A5'); head(w, 4, ['', 'Where', 'What', 'Cover 2028', 'Cover 2029', 'Cover 2030', 'Cover 2031'])
    for i, r in enumerate(FIND): put(w, 5 + i, [i or None, *(r if done or i == 0 else ('', '', None, None, None, None))])
    todo(w, 'B6:C12', 'General'); todo(w, 'D6:G12', '0.00'); fmt(w, 'D5:G5', '0.00'); w.conditional_formatting.add('D5:G12', FormulaRule(formula=['AND(D5<>"",D5<1.25)'], **RED)); b.save(path)
sys.path.insert(0, '/tmp')
def chain():
    def run(typed=1, office=1, slip=1, rent=1, first=1):
        S = [6, 8, 10, 10, 10]; NW = [0, 2, 2, 0, 0]; loan = 2400; out = []
        for i in range(5):
            e = S[i] - (0 if first else NW[i] * .5); q = e * 118 * 340 / 1000 * 1.02 ** i; rev = 6900 if typed and i == 3 else q * 14 * 1.03 ** i
            cost = q * 3.2 * 1.04 ** i + (S[i-1] if slip and i == 2 else S[i]) * 170 * 1.03 ** i + S[i] * (5 if rent else 60) * 1.02 ** i + .04 * rev + (0 if office else 240 * 1.03 ** i)
            it = loan * .08 if i else 0; m = rev - cost - .25 * (rev - cost - it)
            if i: out.append(round(m / (it + 600), 4)); loan -= 600
        return out
    k = {}; r = [run()]
    for n in ('typed', 'slip', 'office', None, 'rent', 'first', None): k.update({n: 0} if n else {}); r.append(run(**k))
    return r
C = chain(); T = [('', 'The model as we got it'), ('Model, E9', 'Revenue in 2030 is typed: 6,900'), ('Model, D11', 'People in 2029 count the sites of 2028'), ('Model, row 15', 'The sum leaves out the office'), ('Model, B25', 'The check is a typed “OK”'), ('Model, row 12', 'Rent is for a month, and the model takes it for a year'), ('Model, row 7', 'New sites count in full from the first day'), ('Model, row 18', 'Tax goes below zero when there’s a loss')]
FIND = [(*t, *c) for t, c in zip(T, C)]
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/tidewell.xlsx', False); book(f'{o}/tidewell-finished.xlsx', True); show(f'{o}/tidewell.xlsx'); print('=' * 60); show(f'{o}/tidewell-finished.xlsx')
