# Builds the workbook for DCF Valuation with AI. Run: python aidcf.py OUTDIR
import sys, os
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='8A6100', bold=True), fill=fill('FFF1CC'))
OUR = ([.10, .09, .08, .07, .06], [.14, .143, .146, .149, .152], .04, .20); SEL = ([.15] * 5, [.15, .16, .17, .18, .19], .02, 0)
CL = [('“Cargo bikes are the future. We’ll double by 2031.”', 'Growth', 'Growth was 8%, 8% and 7% in the last three years', 'Weak'), ('“Our new factory hall is paid, so we hardly need to invest.”', 'Investment', 'They invested 4% of revenue each year, also after the hall was built', 'No'), ('“Our margin will reach 19% when we’re larger.”', 'Margin', 'The best year so far was 14.5%', 'Weak'), ('“Two cities have ordered 300 bikes for 2027.”', 'Growth', 'The contracts are in the data room, 1.1 million dollars', 'Yes'), ('“Our customers love us.”', 'None', 'Nice, but it isn’t a number', 'No'), ('“We build to order, so there’s no stock.”', 'Stock', 'Stock and open invoices are 20% of revenue', 'No'), ('“No competitor has our battery.”', 'Margin', 'The patent ends in 2029', 'Partly'), ('“A new sales partner starts in Canada in March.”', 'Growth', 'The contract is signed, but there’s no minimum order', 'Partly')]
def val(g, m, cap=.04, wc=.2, r=.11, tg=.025):
    R = 12000; pv = 0
    for i in range(5): n = R * (1 + g[i]); e = n * m[i]; f = e - (e - n * .03) * .25 - n * cap - (n - R) * wc; pv += f / (1 + r) ** (i + 1); R = n
    n = R * (1 + tg); e = n * m[4]; f = e - (e - n * .03) * .25 - n * cap - (n - R) * wc; return pv + f / (r - tg) / (1 + r) ** 5
def tryv(g, m5): return val([g] * 5, [.14 + (m5 - .14) * (i + 1) / 5 for i in range(5)])
def book(path, done):
    b = Book('Bramble Cycles: is it worth 18 million?', 'A made-up company that builds cargo bikes, for the Marginova finance courses. No real company or market data. Thousands of dollars, if nothing else is said.', [('Past', 'Four years from the books'), ('Claims', 'Lesson 1: what the sellers say'), ('Drivers', 'Lesson 1: the sellers’ numbers, and ours'), ('Cash', 'Lesson 2: free cash for five years'), ('Rate', 'Lesson 3: the yearly return that we want'), ('Value', 'Lesson 4: what it’s worth, and how sure that is'), ('Try', 'Lesson 5: what has to be true for 18 million?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Past', 'Bramble Cycles, four years', 'Thousands of dollars, from the books', [44] + [12] * 4, 'B5'); head(w, 4, ['', 2023, 2024, 2025, 2026])
    for i, (t, v) in enumerate([('Revenue', [9600, 10370, 11200, 12000]), ('EBITDA', [1267, 1504, 1546, 1680]), ('Depreciation', [285, 312, 340, 360]), ('Investment', [394, 394, 470, 480]), ('Stock and open invoices, minus open bills', [1930, 2060, 2250, 2400])]): put(w, 5 + i, [t, *v])
    for r, t, f in ((11, 'Growth', '={c}5/{p}5-1'), (12, 'EBITDA margin', '={c}6/{c}5'), (13, 'Investment, part of revenue', '={c}8/{c}5'), (14, 'Stock and so on, part of revenue', '={c}9/{c}5')):
        w[f'A{r}'] = t
        for i, c in enumerate('BCDE'):
            if r > 11 or i: w[f'{c}{r}'] = f.replace('{c}', c).replace('{p}', 'ABCD'[i])
    fmt(w, 'B5:E9', N); fmt(w, 'B11:E14', P)
    w = b.sheet('Claims', 'What the sellers say', 'From the brochure, November 2026', [62, 14, 66, 12], 'A5'); head(w, 4, ['They say', 'Driver', 'What we found', 'Proof?'])
    for i, r in enumerate(CL): put(w, 5 + i, [r[0]]); [ans(w, f'{c}{5+i}', v) for c, v in zip('BCD', r[1:])]
    todo(w, 'B5:D12', 'General')
    for t, k in (('No', RED), ('Weak', RED), ('Partly', YEL), ('Yes', GRN)): w.conditional_formatting.add('D5:D12', FormulaRule(formula=[f'D5="{t}"'], **k))
    w = b.sheet('Drivers', 'Two versions of the future', 'Type 1 or 2 in B4, and the whole file changes', [46] + [12] * 5, 'B6'); w['A4'] = 'We calculate with: 1 = sellers, 2 = ours'; w['A4'].font = Font(bold=True); w['B4'] = 2 if done else 1; w['B4'].fill = fill(TODO); w['B4'].font = Font(bold=True, color=BLUE); head(w, 5, ['', 2027, 2028, 2029, 2030, 2031])
    for r, t, v in ((6, 'Growth, sellers', SEL[0]), (7, 'Growth, ours', OUR[0]), (9, 'EBITDA margin, sellers', SEL[1]), (10, 'EBITDA margin, ours', OUR[1]), (12, 'Investment, part of revenue, sellers', [.02]), (13, 'Investment, part of revenue, ours', [.04]), (15, 'Stock and so on, part of new revenue, sellers', [0]), (16, 'Stock and so on, part of new revenue, ours', [.2]), (18, 'Depreciation, part of revenue', [.03]), (19, 'Tax', [.25]), (20, 'Growth after 2031, each year', [.025])): put(w, r, [t, *v]); fmt(w, f'B{r}:F{r}', P)
    CH = lambda a, c: f'CHOOSE(Drivers!$B$4,Drivers!{c}{a},Drivers!{c}{a+1})'
    w = b.sheet('Cash', 'Free cash', 'Thousands of dollars. The last column is one normal year after 2031', [32] + [12] * 7, 'B5'); head(w, 4, ['', 2026, 2027, 2028, 2029, 2030, 2031, 'After'])
    for i, t in enumerate(['Revenue', 'EBITDA', 'Depreciation', 'Tax', 'Investment', 'More stock and invoices', 'Free cash']): w[f'A{5+i}'] = t
    w['B5'] = 12000
    for i, c in enumerate('CDEFGH'):
        p = 'BCDEFG'[i]; d = 'BCDEFF'[i]; last = c == 'H'
        ans(w, f'{c}5', f'={p}5*(1+{"Drivers!$B$20" if last else CH(6, d)})'); ans(w, f'{c}6', f'={c}5*{CH(9, d)}'); ans(w, f'{c}7', f'={c}5*Drivers!$B$18'); ans(w, f'{c}8', f'=({c}6-{c}7)*Drivers!$B$19'); ans(w, f'{c}9', f'={c}5*{CH(12, "$B$")}'); ans(w, f'{c}10', f'=({c}5-{p}5)*{CH(15, "$B$")}'); ans(w, f'{c}11', f'={c}6-{c}8-{c}9-{c}10')
    total(w, 11, 8); fmt(w, 'B5:H11', N); todo(w, 'C5:H11', N)
    w = b.sheet('Rate', 'The return that we want', 'The three market numbers are made up for this course. Look up the real ones on the day when you need them', [52, 12, 60], 'B5'); head(w, 4, ['', 'Number', 'Where do you find the real one?'])
    for r, t, v, s in ((5, 'A safe loan to the state, ten years', .04, 'Your central bank, today’s rate'), (6, 'More for shares, on average', .05, 'A yearly study. Write down which one'), (7, 'Beta: moves more or less than the market', 1.2, 'Listed companies that build bikes'), (8, 'More for a small company that’s hard to sell', .03, 'Judgement. Say it out loud'), (11, 'Interest on a loan', .07, 'Ask two banks'), (12, 'Tax', .25, 'Drivers'), (15, 'Part that comes from owners', .75, 'Similar companies'), (16, 'Part that comes from a loan', .25, '')): put(w, r, [t, v, s or None]); w[f'B{r}'].number_format = '0.0' if r == 7 else P
    for r, t, f in ((9, 'Owners want', '=B5+B6*B7+B8'), (13, 'The loan costs, after tax', '=B11*(1-B12)'), (17, 'Together', '=B9*B15+B13*B16'), (18, 'We take', '=ROUND(B17,2)')): w[f'A{r}'] = t; ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', P); w[f'A{r}'].font = Font(bold=True)
    if not done: w['B18'] = .11
    w = b.sheet('Value', 'What’s it worth?', 'Thousands of dollars', [44] + [13] * 5, 'B5'); head(w, 4, ['', 2027, 2028, 2029, 2030, 2031])
    for i, t in enumerate(['Free cash', 'Years from today', 'Worth today', None, 'Five years together', 'Value in 2031 of all later years', 'The same, worth today', 'Value of the company', None, 'Part that comes after 2031', 'Value in 2031 ÷ EBITDA of 2031', 'The sellers want']): w[f'A{5+i}'] = t
    for i, c in enumerate('BCDEF'): ans(w, f'{c}5', f'=Cash!{"CDEFG"[i]}11'); w[f'{c}6'] = i + 1; ans(w, f'{c}7', f'={c}5/(1+Rate!$B$18)^{c}6')
    for r, f in ((9, '=SUM(B7:F7)'), (10, '=Cash!H11/(Rate!B18-Drivers!B20)'), (11, '=B10/(1+Rate!B18)^5'), (12, '=B9+B11'), (14, '=B11/B12'), (15, '=B10/Cash!G6')): ans(w, f'B{r}', f)
    w['B16'] = 18000; total(w, 12, 2); todo(w, 'B5:F5', N); todo(w, 'B7:F7', N); todo(w, 'B9:B12', N); todo(w, 'B14:B14', '0%'); todo(w, 'B15:B15', '0.0'); w['B16'].number_format = N
    head(w, 19, ['Our numbers. Growth after 2031 →', .015, .025, .035]); fmt(w, 'B19:D19', P)
    for j, r in enumerate((.10, .11, .12)):
        k = 20 + j; w[f'A{k}'] = r; w[f'A{k}'].number_format = '"Return that we want: "0%'; w[f'A{k}'].alignment = Alignment(horizontal='left')
        for c, t in zip('BCD', (.015, .025, .035)):
            if done: w[f'{c}{k}'] = round(val(*OUR, r=r, tg=t))
            w[f'{c}{k}'].number_format = N
    todo(w, 'B20:D22', N)
    w = b.sheet('Try', 'What has to be true?', 'Type a growth and a margin into the cream cells. Investment, stock, tax and return are ours', [44] + [12] * 6, 'B4')
    w['A4'] = 'Growth, each year until 2031'; w['B4'] = .08; w['A5'] = 'EBITDA margin in 2031. Today: 14%'; w['B5'] = .15; todo(w, 'B4:B5', P); head(w, 7, ['', 2026, 2027, 2028, 2029, 2030, 2031, 'After'])
    for i, t in enumerate(['Revenue', 'EBITDA', 'Free cash']): w[f'A{8+i}'] = t
    w['B8'] = 12000
    for i, c in enumerate('CDEFGH'):
        p = 'BCDEFG'[i]; w[f'{c}8'] = f'={p}8*(1+{"Drivers!$B$20" if c == "H" else "$B$4"})'; w[f'{c}9'] = f'={c}8*(0.14+($B$5-0.14)*{min(i+1,5)}/5)'; w[f'{c}10'] = f'={c}9-({c}9-{c}8*Drivers!$B$18)*Drivers!$B$19-{c}8*Drivers!$B$13-({c}8-{p}8)*Drivers!$B$16'
    fmt(w, 'B8:H10', N); w['A12'] = 'Value of the company'; w['B12'] = '=NPV(0.11,C10:G10)+H10/(0.11-Drivers!B20)/1.11^5'; w['A13'] = 'Minus the price of 18,000'; w['B13'] = '=B12-18000'; total(w, 12, 2); fmt(w, 'B12:B12', N); w['B13'].number_format = '#,##0;-#,##0'
    head(w, 16, ['Write down your tries. Growth →', .06, .08, .10, .12, .15]); fmt(w, 'B16:F16', '0%')
    for j, m in enumerate((.15, .16, .17, .18, .19)):
        k = 17 + j; w[f'A{k}'] = m; w[f'A{k}'].number_format = '"Margin in 2031: "0%'; w[f'A{k}'].alignment = Alignment(horizontal='left')
        if done:
            for c, g in zip('BCDEF', (.06, .08, .10, .12, .15)): w[f'{c}{k}'] = round(tryv(g, m))
    todo(w, 'B17:F21', N); w.conditional_formatting.add('B17:F21', FormulaRule(formula=['AND(B17<>"",B17>=18000)'], **GRN)); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/bramble.xlsx', False); book(f'{o}/bramble-finished.xlsx', True); show(f'{o}/bramble-finished.xlsx'); print(val(*OUR), val(*SEL), tryv(.08, .15))
