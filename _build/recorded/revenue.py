# Builds the Revenue Forecasting files. Run: python revenue.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); P0 = '0%;-0%;0%'
PR = ['City bikes', 'E-bikes', 'Kids bikes']; U26, P26, C26 = [5200, 1900, 6800], [640, 2150, 210], [410, 1505, 147]; U25, P25, C25 = [5300, 1250, 6850], [620, 2250, 205], [400, 1500, 142]
S25, S26 = [4, 5, 8.6, 11.8, 13.2, 12.3, 10.1, 8, 7.8, 6.1, 5.2, 7.9], [4.1, 5, 9.2, 12.2, 12.9, 11.8, 9.9, 7.9, 8.1, 5.9, 4.9, 8.1]
def parts(t, s): u = [round(t * x / sum(s)) for x in s]; u[4] += t - sum(u); return u
def make(path, done):
    b = Book('Ashgrove Bikes: revenue forecast 2027', 'A made-up bike company for the Marginova finance courses. No real company data.', [('Products', 'Units, prices and margin for each kind of bike'), ('Season', 'Two years of monthly sales, and the shape of a year'), ('Why', 'Why did margin grow last year? Volume, mix, price and cost'), ('Price', 'How many customers can we lose, or do we need?'), ('Range', 'Low, base and high, and a check after three months')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Products', 'What will we sell next year?', 'US dollars', [22, 12, 12, 12, 13, 13, 12, 12, 15, 15, 15], 'A5'); head(w, 4, ['Product', '2026 units', '2026 price', 'Cost of a bike', 'Units change', 'Price change', '2027 units', '2027 price', '2026 revenue', '2027 revenue', '2027 margin'])
    for i, (n, gu, gp) in enumerate(zip(PR, [-.04, .18, .02], [.03, -.05, 0])):
        r = 5 + i; put(w, r, [n, U26[i], P26[i], C26[i], gu, gp]); ans(w, f'G{r}', f'=B{r}*(1+E{r})'); ans(w, f'H{r}', f'=C{r}*(1+F{r})'); w[f'I{r}'] = f'=B{r}*C{r}'; ans(w, f'J{r}', f'=G{r}*H{r}'); ans(w, f'K{r}', f'=G{r}*(H{r}-D{r})')
    fmt(w, 'B5:D8', N); fmt(w, 'E5:F7', P0); w['A8'] = 'All'; w['B8'] = '=SUM(B5:B7)'; w['I8'] = '=SUM(I5:I7)'
    for c in 'GJK': ans(w, f'{c}8', f'=SUM({c}5:{c}7)')
    total(w, 8, 11); todo(w, 'G5:G8'); todo(w, 'H5:H7', D2); todo(w, 'J5:K8'); fmt(w, 'I5:I8', N)
    for r, n, f, m in ((10, 'The owner’s forecast, 10% more', '=I8*1.1', N), (11, 'Our forecast', '=J8', N), (12, 'Difference', '=B11-B10', N), (13, 'Revenue grows by', '=J8/I8-1', P), (14, 'Margin in 2026', '=SUMPRODUCT(B5:B7,C5:C7-D5:D7)', N), (15, 'Margin grows by', '=K8/B14-1', P)): w.cell(r, 1, n); ans(w, f'B{r}', f) if r != 14 else w.__setitem__('B14', f); (fmt(w, 'B14:B14', N) if r == 14 else todo(w, f'B{r}:B{r}', m))
    w.column_dimensions['A'].width = 30
    w = b.sheet('Season', 'What does a normal year look like?', 'Bikes sold in each month', [14, 11, 14, 11, 12, 12, 12, 13], 'A5'); head(w, 4, ['Month', '2025', 'One-time order', '2026', 'Share 2025', 'Share 2026', 'Average', '2027 units'])
    a, c = parts(12800, S25), parts(13900, S26)
    for i in range(12):
        r = 5 + i; w.cell(r, 1, dt.date(2027, i + 1, 1)).number_format = 'mmm'; w[f'A{r}'].alignment = Alignment(horizontal='left'); w[f'B{r}'] = a[i] + (600 if i == 9 else 0); w[f'C{r}'] = 600 if i == 9 else None; w[f'D{r}'] = c[i]
        ans(w, f'E{r}', f'=(B{r}-C{r})/(B$17-C$17)'); ans(w, f'F{r}', f'=D{r}/D$17'); ans(w, f'G{r}', f'=AVERAGE(E{r}:F{r})'); ans(w, f'H{r}', f'=G{r}*Products!$G$8')
    w['A17'] = 'Year'
    for k in 'BCD': w[f'{k}17'] = f'=SUM({k}5:{k}16)'
    for k in 'EFGH': ans(w, f'{k}17', f'=SUM({k}5:{k}16)')
    fmt(w, 'B5:D17', N); total(w, 17, 8); todo(w, 'E5:G17', P); todo(w, 'H5:H17')
    w = b.sheet('Why', 'Why did margin grow last year?', '2025 to 2026, US dollars', [14, 10, 10, 10, 10, 10, 10, 13, 13, 13, 13, 13], 'A5'); head(w, 4, ['Product', 'Units 2025', 'Units 2026', 'Price 2025', 'Price 2026', 'Cost 2025', 'Cost 2026', 'Volume', 'Mix', 'Price', 'Cost', 'Together'])
    for i, n in enumerate(PR):
        r = 5 + i; put(w, r, [n, U25[i], U26[i], P25[i], P26[i], C25[i], C26[i]]); ans(w, f'H{r}', f'=B{r}*($C$8/$B$8-1)*(D{r}-F{r})'); ans(w, f'I{r}', f'=(C{r}-B{r}*$C$8/$B$8)*(D{r}-F{r})'); ans(w, f'J{r}', f'=(E{r}-D{r})*C{r}'); ans(w, f'K{r}', f'=(F{r}-G{r})*C{r}'); ans(w, f'L{r}', f'=SUM(H{r}:K{r})')
    w['A8'] = 'All'; w['B8'] = '=SUM(B5:B7)'; w['C8'] = '=SUM(C5:C7)'
    for k in 'HIJKL': ans(w, f'{k}8', f'=SUM({k}5:{k}7)')
    fmt(w, 'B5:G8', N); total(w, 8, 12); todo(w, 'H5:L8')
    for r, n, f in ((10, 'Margin 2025', '=SUMPRODUCT(B5:B7,D5:D7-F5:F7)'), (11, 'Margin 2026', '=SUMPRODUCT(C5:C7,E5:E7-G5:G7)'), (12, 'Difference', '=B11-B10')): w.cell(r, 1, n); w[f'B{r}'] = f; fmt(w, f'B{r}:B{r}', N)
    w['A13'] = 'Check'; ans(w, 'B13', '=IF(ROUND(B12-L8,0)=0,"OK","Stop")'); todo(w, 'B13:B13', 'General'); w.column_dimensions['B'].width = 12
    w = b.sheet('Price', 'Is the new price a good idea?', 'What the price change needs, and what we expect because of it', [14, 12, 12, 13, 13, 15, 18, 18, 14], 'A5'); head(w, 4, ['Product', 'Price', 'Cost', 'Margin today', 'New price', 'New margin', 'Units may change by', 'We expect', 'Do it?'])
    for i, (n, g, x) in enumerate(zip(PR, [.03, -.05, .05], [-.04, .09, -.12])): r = 5 + i; put(w, r, [n, P26[i], C26[i]]); w[f'D{r}'] = f'=B{r}-C{r}'; w[f'E{r}'] = f'=B{r}*{1+g}'; ans(w, f'F{r}', f'=E{r}-C{r}'); ans(w, f'G{r}', f'=D{r}/F{r}-1'); w[f'H{r}'] = x; ans(w, f'I{r}', f'=IF(H{r}>G{r},"Yes","No")'); w[f'I{r}'].alignment = Alignment(horizontal='center')
    fmt(w, 'B5:D7', N); fmt(w, 'E5:E7', D2); todo(w, 'F5:F7', D2); todo(w, 'G5:G7', '+0.0%;-0.0%'); fmt(w, 'H5:H7', '+0%;-0%'); todo(w, 'I5:I7', 'General'); [w.conditional_formatting.add('I5:I7', FormulaRule(formula=[f'I5="{t}"'], **k)) for t, k in (('Yes', GRN), ('No', RED))]
    head(w, 10, ['E-bikes', 'Units', 'Price', 'Margin']); put(w, 11, ['Cut the price', 2242, 2042.5]); put(w, 12, ['Keep the price', 2052, 2150]); w['A13'] = 'Difference'; ans(w, 'D11', '=B11*(C11-$C$6)'); ans(w, 'D12', '=B12*(C12-$C$6)'); ans(w, 'D13', '=D12-D11'); w['A11'].alignment = w['A12'].alignment = Alignment(wrap_text=False); w.column_dimensions['A'].width = 18; fmt(w, 'B11:B12', N); fmt(w, 'C11:C12', D2); todo(w, 'D11:D13')
    w = b.sheet('Range', 'Low, base and high', 'US dollars. E-bikes keep their price', [30, 13, 13, 13, 11, 11, 11], 'A5'); head(w, 4, ['Product', '2026 units', '2027 price', 'Cost of a bike', 'Low', 'Base', 'High'])
    for i, (n, p, g) in enumerate(zip(PR, [659.2, 2150, 210], [(-.08, -.04, 0), (0, .08, .16), (-.02, .02, .04)])): put(w, 5 + i, [n, U26[i], p, C26[i], *g])
    fmt(w, 'B5:B7', N); fmt(w, 'C5:D7', D2); fmt(w, 'E5:G7', P0); head(w, 10, ['The year', '', '', '', 'Low', 'Base', 'High']); w['A11'], w['A12'], w['A13'] = 'Bikes', 'Revenue', 'Margin'
    for c in 'EFG': ans(w, f'{c}11', f'=SUMPRODUCT($B5:$B7,1+{c}5:{c}7)'); ans(w, f'{c}12', f'=SUMPRODUCT($B5:$B7,1+{c}5:{c}7,$C5:$C7)'); ans(w, f'{c}13', f'=SUMPRODUCT($B5:$B7,1+{c}5:{c}7,$C5:$C7-$D5:$D7)')
    todo(w, 'E11:G13'); head(w, 16, ['It’s April. How is it going?', 'Number']); [w.column_dimensions.__getitem__(c).__setattr__('width', 13) for c in 'EFG']
    for r, n, f, m in ((17, 'Bikes sold, January to March', 2350, N), (18, 'A normal share for these months', '=SUM(Season!G5:G7)', P), (19, 'The year, at this speed', '=B17/B18', N), (20, 'Compared with our base', '=B19/F11-1', P)): w.cell(r, 1, n); w.__setitem__(f'B{r}', f) if r == 17 else ans(w, f'B{r}', f); fmt(w, f'B{r}:B{r}', m) if r == 17 else todo(w, f'B{r}:B{r}', m)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/ashgrove-forecast.xlsx', False); make(f'{o}/ashgrove-forecast-finished.xlsx', True); show(f'{o}/ashgrove-forecast-finished.xlsx')
