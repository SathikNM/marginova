# Builds the valuation files. Run: python dcf.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); Y = [2027, 2028, 2029, 2030, 2031]
def make(path, done):
    b = Book('Norwick Coatings: what is it worth?', 'A made-up paint maker for the Marginova finance courses. No real company data.', [('Time', 'What money in the future is worth today'), ('Cash', 'The cash for the next five years'), ('Rate', 'What investors want to earn'), ('Value', 'The value of the company and of its shares'), ('Test', 'What if we are wrong, and what do others pay?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Time', 'One hundred dollars, later', 'US dollars', [30, 12, 12, 12, 12, 12, 12], 'B5'); head(w, 4, ['Years from now', 0, 1, 2, 3, 4, 5]); put(w, 5, ['You get', 100, 100, 100, 100, 100, 100]); w['A6'] = 'Worth today'
    for c in 'BCDEFG': ans(w, f'{c}6', f'={c}5/(1+$B$8)^{c}4')
    todo(w, 'B6:G6', '0.00'); w['A8'] = 'You want to earn, a year'; w['B8'] = .10; fmt(w, 'B8:B8', '0%')
    w = b.sheet('Cash', 'Cash that is free for the owners', 'US dollars, thousands', [38, 13, 13, 13, 13, 13, 13], 'C5'); head(w, 4, ['', '2026 actual'] + Y)
    A = [('Revenue growth', [None, .08, .07, .06, .05, .04]), ('EBITDA margin', [.18, .18, .185, .19, .19, .19]), ('Depreciation, % of revenue', [.035] * 6), ('Investment, % of revenue', [.045] * 6)]
    for i, (n, v) in enumerate(A): put(w, 5 + i, [n] + v, f='0.0%')
    w['A9'] = 'Tax'; w['B9'] = .25; w['A10'] = 'Working capital, % of new revenue'; w['B10'] = .12; fmt(w, 'B9:B10', '0%')
    for r, n in enumerate(['Revenue', 'EBITDA', 'Depreciation', 'EBIT', 'Tax on EBIT', 'Investment', 'More working capital', 'Free cash flow'], 12): w[f'A{r}'] = n
    w['B12'] = 24000; ans(w, 'B13', '=B12*B6')
    for p, c in zip('BCDEF', 'CDEFG'):
        for r, f in ((12, f'={p}12*(1+{c}5)'), (13, f'={c}12*{c}6'), (14, f'=-{c}12*{c}7'), (15, f'={c}13+{c}14'), (16, f'=-{c}15*$B$9'), (17, f'=-{c}12*{c}8'), (18, f'=-({c}12-{p}12)*$B$10'), (19, f'={c}13+{c}16+{c}17+{c}18')): ans(w, f'{c}{r}', f)
    total(w, 19, 7); todo(w, 'C12:G19'); todo(w, 'B13:B13'); fmt(w, 'B12:B12', N)
    w = b.sheet('Rate', 'What do investors want?', 'The market figures are examples. Look up today’s before you use this', [44, 13, 60], None); head(w, 4, ['The owners', 'Number', 'What it is'])
    for r, (n, v, t) in enumerate([('A safe government bond', .042, 'What you get without any risk'), ('Extra for shares', .05, 'Shares go up and down, so people want more'), ('How much this company moves (beta)', 1.1, '1 moves with the market. More than 1 moves more'), ('Extra for a small company', .025, 'Harder to sell, fewer customers')], 5): put(w, r, [n, v, t])
    w['A9'] = 'The owners want'; ans(w, 'B9', '=B5+B7*B6+B8'); total(w, 9, 3); head(w, 11, ['The bank', 'Number', 'What it is'])
    for r, (n, v, t) in enumerate([('Interest', .07, 'From the loan contract'), ('Tax', .25, 'Interest lowers the tax')], 12): put(w, r, [n, v, t])
    w['A14'] = 'The bank costs us, after tax'; ans(w, 'B14', '=B12*(1-B13)'); total(w, 14, 3); w['A16'] = 'Share of the owners’ money'; w['B16'] = .75; w['A17'] = 'Share of the bank’s money'; ans(w, 'B17', '=1-B16'); w['A18'] = 'Together (WACC)'; ans(w, 'B18', '=B9*B16+B14*B17'); total(w, 18, 3)
    for r in (5, 6, 8, 12): fmt(w, f'B{r}:B{r}', P)
    fmt(w, 'B13:B13', '0%'); fmt(w, 'B16:B16', '0%'); [todo(w, f'B{r}:B{r}', '0%' if r == 17 else P) for r in (9, 14, 17, 18)]
    for r in (5, 6, 7, 8, 12, 13): w[f'C{r}'].alignment = Alignment(horizontal='left', indent=1)
    w = b.sheet('Value', 'From cash to a price', 'US dollars, thousands', [44, 13, 13, 13, 13, 13], 'B5'); head(w, 4, ['', *Y]); w['A5'] = 'Free cash flow'; w['A6'] = 'Years from now'; w['A7'] = 'Worth today'
    for i, (c, k) in enumerate(zip('BCDEF', 'CDEFG')): ans(w, f'{c}5', f'=Cash!{k}19'); w[f'{c}6'] = i + 1; ans(w, f'{c}7', f'={c}5/(1+Rate!$B$18)^{c}6')
    todo(w, 'B5:F5'); todo(w, 'B7:F7'); w['A9'] = 'Growth after 2031, for ever'; w['B9'] = .025; fmt(w, 'B9:B9', P)
    for r, (n, f) in enumerate([('Value of all years after 2031, in 2031', '=F5*(1+B9)/(Rate!B18-B9)'), ('The same, today', '=B10/(1+Rate!B18)^5'), ('The five years', '=SUM(B7:F7)'), ('Value of the company', '=B11+B12'), ('Loans minus cash', 3600), ('Value of the shares', '=B13-B14'), ('Number of shares, thousands', 2000), ('One share, dollars', '=B15/B16'), ('Part that comes after 2031', '=B11/B13')], 10):
        w[f'A{r}'] = n
        if isinstance(f, str): ans(w, f'B{r}', f)
        else: w[f'B{r}'] = f; w[f'B{r}'].number_format = N
    todo(w, 'B10:B13'); todo(w, 'B15:B15'); todo(w, 'B17:B17', '0.00'); todo(w, 'B18:B18', '0%'); [total(w, r, 2) for r in (13, 15)]
    for r in (13, 15): w[f'B{r}'].fill = fill(TODO)
    w = b.sheet('Test', 'What if we are wrong?', 'Value of the company, US dollars, thousands', [38, 13, 13, 13, 13, 13], None); head(w, 4, ['Investors want / growth for ever', .015, .02, .025, .03, .035]); fmt(w, 'B4:F4', P)
    for i, d in enumerate([-.02, -.01, 0, .01, .02]):
        r = 5 + i; w[f'A{r}'] = f'=Rate!B18+({d})'; w[f'A{r}'].number_format = P; w[f'A{r}'].alignment = Alignment(horizontal='left')
        for c in 'BCDEF': ans(w, f'{c}{r}', f'=SUMPRODUCT(Value!$B$5:$F$5/(1+$A{r})^Value!$B$6:$F$6)+Value!$F$5*(1+{c}$4)/($A{r}-{c}$4)/(1+$A{r})^5')
    todo(w, 'B5:F9'); w.conditional_formatting.add('D7', FormulaRule(formula=['TRUE'], **GRN)); head(w, 12, ['What did others pay?', 'Price', 'EBITDA', 'Times EBITDA'])
    for r, (n, p, e) in enumerate([('Paint maker, sold in 2025', 41000, 6100), ('Glue maker, sold in 2025', 27500, 4400), ('Varnish maker, sold in 2026', 52800, 7300)], 13): put(w, r, [n, p, e], f=N); ans(w, f'D{r}', f'=B{r}/C{r}')
    w['A16'] = 'Average'; ans(w, 'D16', '=AVERAGE(D13:D15)'); w['A17'] = 'Norwick at that price'; w['C17'] = '=Cash!B13'; ans(w, 'B17', '=D16*C17'); w['A18'] = 'Norwick, our value'; w['C18'] = '=Cash!B13'; ans(w, 'B18', '=Value!B13'); ans(w, 'D18', '=B18/C18'); fmt(w, 'C17:C18', N); todo(w, 'D13:D16', '0.0'); todo(w, 'B17:B18'); todo(w, 'D18:D18', '0.0'); total(w, 16, 3)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/norwick-value.xlsx', False); make(f'{o}/norwick-value-finished.xlsx', True); show(f'{o}/norwick-value-finished.xlsx')
