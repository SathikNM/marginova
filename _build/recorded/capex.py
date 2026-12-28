# Builds the capital budgeting files. Run: python capex.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); C = 'BCDEFGHI'
def make(path, done):
    b = Book('Lowell Bakery: should we buy the oven?', 'A made-up bakery for the Marginova finance courses. No real company data.', [('Oven', 'Only the cash that changes'), ('Decide', 'Payback, NPV and IRR'), ('Compare', 'A small project against a big one'), ('Budget', 'Six ideas and 600,000 dollars'), ('Review', 'Did it work, one year later?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Oven', 'The new oven line', 'US dollars', [40, 13] + [12] * 7, 'B5'); head(w, 4, ['', 'Today'] + [f'Year {i}' for i in range(1, 8)])
    for r, (n, a, y) in enumerate([('Oven', -420000, None), ('Installation', -40000, None), ('We sell the old one', 15000, None), ('Fewer hours', None, 62000), ('Less energy', None, 28000), ('More bread to sell, margin', None, 45000), ('More maintenance', None, -12000)], 5):
        put(w, r, [n, a] + [y] * 7)
    fmt(w, 'B5:I11', N); w['A12'] = 'Cash before tax'; w['A13'] = 'Tax'; w['A14'] = 'We sell it at the end, after tax'; w['I14'] = 22500; w['A15'] = 'Cash that changes'
    for c in C: ans(w, f'{c}12', f'=SUM({c}5:{c}11)'); ans(w, f'{c}15', f'={c}12+{c}13+{c}14'); c != 'B' and ans(w, f'{c}13', f'=-({c}12-$B$18)*$B$17')
    todo(w, 'B12:I12'); todo(w, 'C13:I13'); todo(w, 'B15:I15'); fmt(w, 'I14:I14', N); total(w, 15, 9)
    for c in C: w[f'{c}15'].fill = fill(TODO)
    w['A17'] = 'Tax rate'; w['B17'] = .25; w['B17'].number_format = '0%'; w['A18'] = 'Depreciation a year, 7 years'; ans(w, 'B18', '=-(B5+B6)/7'); todo(w, 'B18:B18'); w['A20'] = 'Not in the table'; w['A20'].font = Font(bold=True); w['A21'] = 'Consultant, already paid'; w['B21'] = 18000; w['A22'] = 'Share of the head office'; w['B22'] = 9000; w['A23'] = 'Interest on the loan'; w['B23'] = 27000; fmt(w, 'B21:B23', N)
    w = b.sheet('Decide', 'Three ways to look at it', 'US dollars', [40, 13] + [12] * 7, 'B5'); head(w, 4, ['', 'Today'] + [f'Year {i}' for i in range(1, 8)]); w['A5'] = 'Cash that changes'; w['A6'] = 'Added up'; w['A7'] = 'Worth today'; w['A8'] = 'Year'
    for i, c in enumerate(C): w[f'{c}8'] = i; ans(w, f'{c}5', f'=Oven!{c}15'); ans(w, f'{c}6', '=B5' if i == 0 else f'={C[i-1]}6+{c}5'); ans(w, f'{c}7', f'={c}5/(1+$B$10)^{c}8')
    todo(w, 'B5:I7'); w['A10'] = 'We want to earn, a year'; w['B10'] = .10; fmt(w, 'B10:B10', '0%')
    for r, (n, f, g) in enumerate([('Payback, years', '=COUNTIF(B6:I6,"<0")-1+-INDEX(B6:I6,COUNTIF(B6:I6,"<0"))/INDEX(B5:I5,COUNTIF(B6:I6,"<0")+1)', '0.0'), ('NPV, by hand', '=SUM(B7:I7)', N), ('NPV, with the function', '=B5+NPV(B10,C5:I5)', N), ('IRR', '=IRR(B5:I5)', P)], 12): w[f'A{r}'] = n; ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', g)
    w['A17'] = 'The savings can fall by'; ans(w, 'B17', '=B13/(-PV(B10,7,1)*SUM(Oven!C8:C10)*(1-Oven!B17))'); todo(w, 'B17:B17', P); w['C17'] = 'before the NPV is zero'
    w = b.sheet('Compare', 'Small and fast, or big?', 'US dollars. We can only do one of them', [26, 13] + [12] * 7 + [12, 10], 'B5'); head(w, 4, ['', 'Today'] + [f'Year {i}' for i in range(1, 8)] + ['NPV', 'IRR']); w['A5'] = 'New oven line'
    for c in C: ans(w, f'{c}5', f'=Oven!{c}15')
    put(w, 6, ['Bread slicer', -40000] + [16000] * 5 + [0, 0], f=N)
    for r in (5, 6): ans(w, f'J{r}', f'=B{r}+NPV(10%,C{r}:I{r})'); ans(w, f'K{r}', f'=IRR(B{r}:I{r})')
    todo(w, 'B5:I5'); todo(w, 'J5:J6'); todo(w, 'K5:K6', P)
    w = b.sheet('Budget', 'Six ideas, one budget', 'US dollars. We have 600,000', [30, 14, 14, 16, 10, 14, 16], 'A5'); head(w, 4, ['Idea', 'Costs today', 'NPV', 'NPV for each dollar', 'Rank', 'Do we do it?', 'Money used'])
    P6 = [('New oven line', 445000, None), ('Bread slicer', 40000, None), ('Second van', 65000, 11000), ('Online shop', 90000, 41000), ('New shop front', 120000, 9000), ('Solar roof', 210000, -12000)]
    for r, (n, c, v) in enumerate(P6, 5):
        w[f'A{r}'] = n; w[f'B{r}'] = c
        if v is None: ans(w, f'C{r}', f'=Compare!J{r}'); todo(w, f'C{r}:C{r}')
        else: w[f'C{r}'] = v
        ans(w, f'D{r}', f'=C{r}/B{r}'); ans(w, f'E{r}', f'=RANK(D{r},$D$5:$D$10)'); ans(w, f'F{r}', f'=IF(AND(C{r}>0,SUMIFS($B$5:$B$10,$E$5:$E$10,"<="&E{r})<=600000),"Yes","No")'); ans(w, f'G{r}', f'=IF(F{r}="Yes",B{r},0)'); w[f'F{r}'].alignment = Alignment(horizontal='center')
    fmt(w, 'B5:C10', N); todo(w, 'D5:D10', '0.00'); todo(w, 'E5:F10', 'General'); todo(w, 'G5:G11'); w['A11'] = 'All'; ans(w, 'G11', '=SUM(G5:G10)'); w['A12'] = 'NPV of what we do'; ans(w, 'G12', '=SUMIFS(C5:C10,F5:F10,"Yes")'); todo(w, 'G12:G12'); [w.conditional_formatting.add('F5:F10', FormulaRule(formula=[f'F5="{t}"'], **k)) for t, k in (('Yes', GRN), ('No', RED))]
    w = b.sheet('Review', 'One year later', 'US dollars, year 1', [32, 14, 14, 14, 50], 'A5'); head(w, 4, ['', 'We promised', 'It is', 'Difference', 'Why'])
    for r, (n, a, c, t) in enumerate([('Fewer hours', 62000, 58000, 'Training took two months'), ('Less energy', 28000, 31500, 'Better than the brochure'), ('More bread to sell, margin', 45000, 22000, 'Two hotels have not started yet'), ('More maintenance', -12000, -12500, '')], 5): put(w, r, [n, a, c]); ans(w, f'D{r}', f'=C{r}-B{r}'); w[f'E{r}'] = t
    w['A9'] = 'All'; [ans(w, f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCD']; total(w, 9, 5); fmt(w, 'B5:C9', N); todo(w, 'D5:D9')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/lowell-oven.xlsx', False); make(f'{o}/lowell-oven-finished.xlsx', True); show(f'{o}/lowell-oven-finished.xlsx')
