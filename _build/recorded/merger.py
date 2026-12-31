# Builds the M&A files. Run: python merger.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
def make(path, done):
    b = Book('Corvane buys Pellman: is it worth it?', 'Two made-up companies for the Marginova finance courses. No real company data.', [('Price', 'What they ask, and what the company is worth alone'), ('Together', 'What gets better when we are one company'), ('Worth', 'What the savings are worth today'), ('Earnings', 'Profit for each share, before and after'), ('Limit', 'The highest price, and what if we are wrong'), ('After', 'The first year after the deal')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    def rows(w, r0, items):
        for r, (n, v, f) in enumerate(items, r0):
            w[f'A{r}'] = n
            if isinstance(v, str): ans(w, f'B{r}', v); todo(w, f'B{r}:B{r}', f)
            else: w[f'B{r}'] = v; w[f'B{r}'].number_format = f
    w = b.sheet('Price', 'What do they ask?', 'US dollars, thousands', [46, 14, 50], None); head(w, 4, ['Pellman Parts', 'Number'])
    rows(w, 5, [('Revenue', 28000, N), ('EBITDA they show us', 4700, N), ('Sale of an old building, only once', -300, N), ('The owner takes no salary', -200, N), ('EBITDA in a normal year', '=SUM(B6:B8)', N), ('What they ask', 32000, N), ('Times EBITDA, as they show it', '=B10/B6', '0.0'), ('Times EBITDA, in a normal year', '=B10/B9', '0.0'), ('Others paid, times EBITDA', 6.5, '0.0'), ('Worth alone', '=B9*B13', N), ('Extra that they ask', '=B10-B14', N)])
    w = b.sheet('Together', 'What gets better?', 'US dollars, thousands a year', [40, 13, 13, 13, 46], 'A5'); head(w, 4, ['Idea', 'If it all works', 'How sure?', 'We count', 'Who says so?'])
    for r, (n, v, p, t) in enumerate([('Buy steel together', 900, .8, 'Two price lists, side by side'), ('One warehouse, not two', 650, .7, 'The rent ends in 18 months'), ('One office team', 400, .9, 'Named jobs, agreed with HR'), ('Sell their parts to our customers', 800, .3, 'Nobody has asked a customer')], 5): put(w, r, [n, v, p, None, t]); ans(w, f'D{r}', f'=B{r}*C{r}'); w[f'C{r}'].number_format = '0%'
    w['A9'] = 'All'; ans(w, 'B9', '=SUM(B5:B8)'); ans(w, 'D9', '=SUM(D5:D8)'); fmt(w, 'B5:B8', N); total(w, 9, 5); todo(w, 'D5:D9'); todo(w, 'B9:B9'); w['A11'] = 'What it costs us once'; w['B11'] = 1500; fmt(w, 'B11:B11', N)
    w = b.sheet('Worth', 'What is that worth today?', 'US dollars, thousands', [40, 13, 13, 13, 16], 'B5'); head(w, 4, ['', 'Year 1', 'Year 2', 'Year 3', 'All years after']); put(w, 5, ['How much is working', .4, .8, 1, 1], f='0%')
    for r, n in enumerate(['Better, a year', 'Costs, once', 'Tax', 'After tax', 'Worth today'], 6): w[f'A{r}'] = n
    for i, c in enumerate('BCD'): ans(w, f'{c}6', f'=Together!$D$9*{c}5'); ans(w, f'{c}8', f'=-({c}6+{c}7)*$B$13'); ans(w, f'{c}9', f'=SUM({c}6:{c}8)'); ans(w, f'{c}10', f'={c}9/(1+$B$12)^{i+1}')
    ans(w, 'B7', '=-Together!B11'); w['C7'] = 0; w['D7'] = 0; ans(w, 'E9', '=D9/B12'); ans(w, 'E10', '=E9/(1+B12)^3'); todo(w, 'B6:D10'); todo(w, 'E9:E10'); fmt(w, 'C7:D7', N)
    rows(w, 12, [('We want to earn, a year', .12, '0%'), ('Tax', .25, '0%'), ('All of it, today', '=SUM(B10:E10)', N), ('Worth alone', '=Price!B14', N), ('Worth to us', '=B14+B15', N), ('What they ask', '=Price!B10', N), ('What is left for us', '=B16-B17', N), ('Part of the savings that the seller gets', '=Price!B15/B14', '0%')])
    w = b.sheet('Earnings', 'Profit for each share', 'US dollars, thousands. Year 3, before amortisation of what we buy', [40, 14, 14, 16, 16], 'B5'); head(w, 4, ['', 'Corvane', 'Pellman', 'Together, no savings', 'Together'])
    for r, (n, x, y) in enumerate([('EBITDA', 14400, '=Price!B9'), ('Savings', 0, 0), ('Depreciation', -2700, -840), ('Interest', -600, 0)], 5): put(w, r, [n, x, y]); 
    for r in (5, 7): ans(w, f'D{r}', f'=B{r}+C{r}'); ans(w, f'E{r}', f'=D{r}')
    w['D6'] = 0; ans(w, 'E6', '=Together!D9'); ans(w, 'D8', '=B8-B17*B18'); ans(w, 'E8', '=D8')
    for r, n in enumerate(['Tax', 'Profit', 'Shares, thousands', 'Profit for each share, dollars', 'Better than before'], 9): w[f'A{r}'] = n
    for c in 'BCDE': ans(w, f'{c}9', f'=-SUM({c}5:{c}8)*25%'); ans(w, f'{c}10', f'=SUM({c}5:{c}9)')
    w['B11'] = 5000
    for c in 'DE': ans(w, f'{c}11', '=$B$11+$B$19/$B$20'); ans(w, f'{c}13', f'={c}12/$B$12-1')
    for c in 'BDE': ans(w, f'{c}12', f'={c}10/{c}11')
    fmt(w, 'B5:E11', N); todo(w, 'D5:E11'); todo(w, 'B9:C10'); todo(w, 'B12:B12', '0.00'); todo(w, 'D12:E12', '0.00'); todo(w, 'D13:E13', P); total(w, 10, 5); [w[f'{c}10'].__setattr__('fill', fill(TODO)) for c in 'BCDE']; head(w, 16, ['How we pay', 'Number']); rows(w, 17, [('Loan', 20000, N), ('Interest on it', .07, '0%'), ('New shares, money', 12000, N), ('Price of our share, dollars', 22, '0.00')])
    w = b.sheet('Limit', 'How far do we go?', 'What is left for us. US dollars, thousands', [40, 13, 13, 13, 13], None); head(w, 4, ['Savings that really come / price', 28000, 30000, 32000, 34000]); fmt(w, 'B4:E4', N)
    for r, s in enumerate([1, .75, .5, .25], 5):
        w[f'A{r}'] = s; w[f'A{r}'].number_format = '0%'; w[f'A{r}'].alignment = Alignment(horizontal='left')
        for c in 'BCDE': ans(w, f'{c}{r}', f'=Worth!$B$15+$A{r}*(Worth!$B$14+Together!$B$11*(1-Worth!$B$13)/(1+Worth!$B$12))-Together!$B$11*(1-Worth!$B$13)/(1+Worth!$B$12)-{c}$4')
    todo(w, 'B5:E8'); w.conditional_formatting.add('B5:E8', FormulaRule(formula=['B5<0'], **RED)); w.conditional_formatting.add('B5:E8', FormulaRule(formula=['B5>0'], **GRN)); w['A10'] = 'Highest price, if 75% of the savings come'; ans(w, 'B10', '=B6+B4'); w['A11'] = 'We keep at least a third for ourselves'; ans(w, 'B11', '=Worth!B15+(B10-Worth!B15)*2/3'); todo(w, 'B10:B11')
    w = b.sheet('After', 'The first year after the deal', 'US dollars, thousands', [36, 13, 13, 13, 13, 22], 'A5'); head(w, 4, ['Idea', 'Plan, year 1', 'Real', 'Reached', 'Status', 'Owner'])
    for r, (n, a, c, o) in enumerate([('Buy steel together', 288, 340, 'Head of purchasing'), ('One warehouse, not two', 182, 0, 'Head of logistics'), ('One office team', 144, 130, 'Head of HR'), ('Sell their parts to our customers', 96, 15, 'Head of sales')], 5): put(w, r, [n, a, c]); ans(w, f'D{r}', f'=C{r}/B{r}'); ans(w, f'E{r}', f'=IF(D{r}>=0.9,"OK","Call")'); w[f'F{r}'] = o; w[f'E{r}'].alignment = Alignment(horizontal='center')
    w['A9'] = 'All'; ans(w, 'B9', '=SUM(B5:B8)'); ans(w, 'C9', '=SUM(C5:C8)'); ans(w, 'D9', '=C9/B9'); total(w, 9, 6); fmt(w, 'B5:C9', N); todo(w, 'D5:D9', '0%'); todo(w, 'E5:E8', 'General'); w.conditional_formatting.add('E5:E8', FormulaRule(formula=['E5="OK"'], **GRN)); w.conditional_formatting.add('E5:E8', FormulaRule(formula=['E5="Call"'], **RED)); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/corvane-deal.xlsx', False); make(f'{o}/corvane-deal-finished.xlsx', True); show(f'{o}/corvane-deal-finished.xlsx')
