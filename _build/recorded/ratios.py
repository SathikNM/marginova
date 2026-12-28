# Builds the Financial Ratios files. Run: python ratios.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
X = '0.0"x"'; X2 = '0.00"x"'; R1 = '0.0'; RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
PL = [('Revenue', 6200, 7100, 8000), ('Product cost', 3720, 4402, 5120), ('Gross profit', '=@5-@6'), ('Operating costs', 1612, 1846, 2080), ('EBITDA', '=@7-@8'), ('Depreciation', 180, 200, 220), ('Operating profit (EBIT)', '=@9-@10'), ('Interest', 48, 72, 96), ('Tax', 160, 145, 121), ('Net profit', '=@11-@12-@13')]
BS = [('Cash', 420, 260, 90), ('Customers owe us', 680, 895, 1140), ('Stock', 612, 868, 1178), ('Current assets', '=SUM(@17:@19)'), ('Equipment and buildings', 1900, 2050, 2200), ('Total assets', '=@20+@21'), ('We owe suppliers', 510, 579, 645), ('Loans to repay within a year', 100, 250, 500), ('Tax to pay', 160, 145, 121), ('Current liabilities', '=SUM(@23:@25)'), ('Long-term loan', 700, 750, 800), ('Owners’ money (equity)', '=@22-@26-@27')]
def make(path, done):
    b = Book('Tidewell Coffee: ratios for decisions', 'A made-up company for the Marginova finance courses. No real company data.', [('Units', 'US dollars, thousands, unless a sheet says otherwise'), ('Statements', 'Three years of profit and loss and balance sheet'), ('Profit', 'Margins, return, and one product that loses money'), ('Bills', 'Can we pay what is due in the next 30 days?'), ('Days', 'How many days our cash is stuck'), ('Loan', 'Can we afford a second roastery?'), ('Scorecard', 'Every ratio on one page, next to similar companies'), ('Report', 'The decision, on one page')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    def yrs(w, r, first): head(w, r, [first, 2024, 2025, 2026])
    def fill3(w, r, label, f, fm): w.cell(r, 1, label); [ans(w, f'{c}{r}', f.replace('@', c)) for c in 'BCD']; todo(w, f'B{r}:D{r}', fm)
    w = b.sheet('Statements', 'Tidewell Coffee: three years', 'US dollars, thousands', [36, 12, 12, 12], 'B5'); yrs(w, 4, 'Profit and loss'); yrs(w, 16, 'Balance sheet, 31 December')
    for r0, rows in ((5, PL), (17, BS)):
        for i, x in enumerate(rows):
            r = r0 + i; w.cell(r, 1, x[0])
            for k, c in enumerate('BCD'): w[f'{c}{r}'] = x[1].replace('@', c) if isinstance(x[1], str) else x[1 + k]
            fmt(w, f'B{r}:D{r}', N)
            if isinstance(x[1], str): total(w, r, 4)
    S = lambda n: f'Statements!@{n}'
    w = b.sheet('Profit', 'Do we make enough money?', 'US dollars, thousands, and percent', [44, 14, 14, 14, 14], 'B5'); yrs(w, 4, 'Ratio')
    fill3(w, 5, 'Gross margin', f'={S(7)}/{S(5)}', P); fill3(w, 6, 'EBITDA margin', f'={S(9)}/{S(5)}', P); fill3(w, 7, 'Return on capital employed (ROCE)', f'={S(11)}/({S(22)}-{S(26)})', P)
    head(w, 10, ['2026 by product', 'Beans', 'Machines', 'Subscriptions', 'All'])
    for r, x in ((11, ('Revenue', 4400, 2400, 1200)), (12, ('Product cost', 2640, 1896, 584)), (13, ('Selling, delivery and service', 700, 540, 180))): put(w, r, x, f=N); w[f'E{r}'] = f'=SUM(B{r}:D{r})'; w[f'E{r}'].number_format = N
    for r, n, f, m in ((14, 'Gross margin', '=1-@12/@11', P), (15, 'What the product earns', '=@11-@12-@13', N)):
        w.cell(r, 1, n); [ans(w, f'{c}{r}', f.replace('@', c)) for c in 'BCDE']; todo(w, f'B{r}:E{r}', m)
    put(w, 16, ['Gross margin in 2024', .4, '=1-1045/1600', '=1-335/700', .4], f=P)
    head(w, 19, ['What can we do about machines?', 'Change in profit']); head(w, 19, ['We assume', 'Number'], 4)
    for i, (n, v, m) in enumerate([('Price rise', .08, '0%'), ('Buyers we lose', .10, '0%'), ('Bean sales that need a machine', .15, '0%')]): put(w, 20 + i, [n, v], 4); w[f'E{20+i}'].number_format = m
    for r, n, f in ((20, 'Drop machines', '=-C15-E22*B15'), (21, 'Raise the price', '=(C11*(1+E20)-C12-C13)*(1-E21)-C15-E21*E22*B15'), (22, 'Do nothing', '=0')): w.cell(r, 1, n); ans(w, f'B{r}', f)
    todo(w, 'B20:B22'); w.column_dimensions['D'].width = 30; w.conditional_formatting.add('B15:D15', FormulaRule(formula=['AND(B15<>"",B15<0)'], **RED)); w.conditional_formatting.add('B20:B21', FormulaRule(formula=['AND(B20<>"",B20<0)'], **RED))
    w = b.sheet('Bills', 'Can we pay our bills?', 'US dollars, thousands', [44, 14, 14, 14, 4, 34, 12], 'B5'); yrs(w, 4, 'Ratio'); fill3(w, 5, 'Current ratio', f'={S(20)}/{S(26)}', X2); fill3(w, 6, 'Quick ratio', f'=({S(17)}+{S(18)})/{S(26)}', X2); w.conditional_formatting.add('B6:D6', FormulaRule(formula=['AND(B6<>"",B6<1)'], **RED))
    head(w, 9, ['January 2027, day by day', 'Amount'])
    for i, (n, v) in enumerate([('Cash on 31 December', '=Statements!D17'), ('Customers who will really pay in January', 620), ('Suppliers, due in January', -430), ('Payroll', -150), ('Tax', -121), ('Loan repayment', -125)]): put(w, 10 + i, [n, v], f=N)
    put(w, 16, ['Cash on 31 January', '=SUM(B10:B15)' if done else None]); total(w, 16, 2); todo(w, 'B16:B16'); w.conditional_formatting.add('B16', FormulaRule(formula=['AND(B16<>"",B16<0)'], **RED)); w['A9'] = 'January 2027'
    w = b.sheet('Days', 'Where is our cash stuck?', 'Days, and US dollars, thousands', [44, 14, 14, 14, 16, 18], 'B5'); head(w, 4, ['Ratio', 2024, 2025, 2026, 'Goal, days', 'Cash we free up'])
    fill3(w, 5, 'Days customers take to pay', f'={S(18)}/{S(5)}*365', R1); fill3(w, 6, 'Days stock sits on the shelf', f'={S(19)}/{S(6)}*365', R1); fill3(w, 7, 'Days we take to pay suppliers', f'={S(23)}/{S(6)}*365', R1); fill3(w, 8, 'Days our cash is stuck', '=@5+@6-@7', R1); total(w, 8, 6); todo(w, 'B8:D8', R1)
    for r, g, f in ((5, 40, '=(D5-E5)*Statements!D5/365'), (6, 60, '=(D6-E6)*Statements!D6/365'), (7, 50, '=(E7-D7)*Statements!D6/365')): w[f'E{r}'] = g; ans(w, f'F{r}', f)
    ans(w, 'F8', '=SUM(F5:F7)'); todo(w, 'F5:F8')
    head(w, 11, ['Stock by product, 2026', 'Beans', 'Machines', 'Subscriptions']); put(w, 12, ['Stock', 440, 700, 38], f=N); w['A13'] = 'Days on the shelf'; [ans(w, f'{c}13', f'={c}12/Profit!{c}12*365') for c in 'BCD']; todo(w, 'B13:D13', '0')
    w = b.sheet('Loan', 'Can we afford a second roastery?', 'US dollars, thousands', [46, 14, 14, 14, 16, 16], 'B5'); head(w, 4, ['Ratio', 2024, 2025, 2026, 'With the loan', 'If we fix it first']); 
    put(w, 14, ['New loan', None, None, None, 600, 600]); put(w, 15, ['Profit we add with the price rise', None, None, None, 0, '=Profit!B21' if done else None]); put(w, 16, ['Old loan we repay with freed cash', None, None, None, 0, 500]); put(w, 17, ['Interest rate', None, None, None, .08, .08]); put(w, 18, ['Repaid each year on the new loan', None, None, None, 120, 120])
    head(w, 13, ['The plan', '', '', '', 'With the loan', 'If we fix it first']); fmt(w, 'E14:F18', N); fmt(w, 'E17:F17', '0%'); todo(w, 'F15:F15')
    L_ = {5: ('All loans', '=Statements!@24+Statements!@27', '=Statements!$D24+Statements!$D27+@14-@16', N), 6: ('Debt to equity', '=@5/Statements!@28', '=@5/Statements!$D28', X2), 7: ('Interest', '=Statements!@12', '=Statements!$D12+(@14-@16)*@17', N), 8: ('Interest cover', '=Statements!@11/@7', '=(Statements!$D11+@15)/@7', X), 9: ('Loans to repay this year', '=Statements!@24', '=Statements!$D24-@16+@18', N), 10: ('Debt service cover', '=(Statements!@9-Statements!@13)/(@7+@9)', '=(Statements!$D9+@15-Statements!$D13)/(@7+@9)', X2)}
    for r, (n, f, g, m) in L_.items():
        w.cell(r, 1, n)
        for c in 'BCDEF': ans(w, f'{c}{r}', (f if c in 'BCD' else g).replace('@', c))
        todo(w, f'B{r}:F{r}', m)
    put(w, 11, ['The bank wants debt service cover of at least', None, None, None, 1.2, 1.2]); fmt(w, 'E11:F11', X2); w.conditional_formatting.add('B10:F10', FormulaRule(formula=['AND(B10<>"",B10<1.2)'], **RED))
    w = b.sheet('Scorecard', 'Ten ratios on one page', 'Similar companies: an average of five coffee roasters. Made-up numbers.', [40, 12, 12, 12, 18, 16, 16], 'B5'); head(w, 4, ['Ratio', 2024, 2025, 2026, 'Similar companies', 'Three-year trend', 'Against others'])
    K = [('Gross margin', 'Profit', 5, .39, P, 1), ('EBITDA margin', 'Profit', 6, .12, P, 1), ('ROCE', 'Profit', 7, .18, P, 1), ('Current ratio', 'Bills', 5, 1.8, X2, 1), ('Quick ratio', 'Bills', 6, 1.1, X2, 1), ('Days customers take to pay', 'Days', 5, 42, R1, -1), ('Days stock sits on the shelf', 'Days', 6, 65, R1, -1), ('Debt to equity', 'Loan', 6, .6, X2, -1), ('Interest cover', 'Loan', 8, 7, X, 1), ('Debt service cover', 'Loan', 10, 1.5, X2, 1)]
    for i, (n, s, k, o, m, up) in enumerate(K):
        r = 5 + i; w.cell(r, 1, n); w[f'E{r}'] = o; [ans(w, f'{c}{r}', f'={s}!{c}{k}') for c in 'BCD']; todo(w, f'B{r}:D{r}', m); w[f'E{r}'].number_format = m; g = '>' if up > 0 else '<'
        ans(w, f'F{r}', f'=IF(D{r}{g}B{r},"Better","Worse")'); ans(w, f'G{r}', f'=IF(D{r}{g}=E{r},"OK","Weak")')
    todo(w, 'F5:G14', 'General'); [setattr(w[f'{c}{r}'], 'alignment', Alignment(horizontal='center')) for c in 'FG' for r in range(5, 15)]
    for t, k in (('Worse', RED), ('Weak', RED), ('Better', GRN), ('OK', GRN)): w.conditional_formatting.add('F5:G14', FormulaRule(formula=[f'F5="{t}"'], **k))
    put(w, 16, ['Getting worse', '=COUNTIF(F5:F14,"Worse")' if done else None]); put(w, 17, ['Weaker than similar companies', '=COUNTIF(G5:G14,"Weak")' if done else None]); todo(w, 'B16:B17', '0')
    w = b.sheet('Report', 'Tidewell Coffee: invest, hold or fix?', 'One page for the owners', [22, 112])
    T = [('Decision', 'Fix first, then invest. Don’t take the $600k loan this quarter. Ask the bank again in September.'), ('Why not now', 'Debt service cover would be 0.89. We would owe the bank more each year than the business brings in.'), ('What is wrong', 'Machines lose $36k a year and hold $700k of stock. Gross margin fell from 40% to 36% in two years, and almost all of it comes from machines.'), ('What we do', '1. Raise machine prices by 8%. Worth about $160k a year.  2. Bring stock back to 60 days. Frees $336k.  3. Get paid in 40 days. Frees $263k.'), ('What happens then', 'We repay the $500k short-term loan, and debt service cover rises to 3.75. Then we can afford the roastery.'), ('What could go wrong', 'We lose more than 10% of machine buyers. Every extra 10% costs us about $32k a year. We check it every month.')]
    for i, (a, t) in enumerate(T): r = 4 + i; w.cell(r, 1, a).font = Font(bold=True); w.cell(r, 1).alignment = Alignment(vertical='center'); w.cell(r, 2, t if done else None).alignment = Alignment(wrap_text=True, vertical='center'); w.row_dimensions[r].height = 42; w[f'B{r}'].fill = fill(TODO)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/tidewell-ratios.xlsx', False); make(f'{o}/tidewell-ratios-finished.xlsx', True); show(f'{o}/tidewell-ratios-finished.xlsx')
