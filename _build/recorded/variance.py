# Builds the Variance Analysis files. Run: python variance.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
K1 = '#,##0.0;(#,##0.0);-'
UNITS = [('Tents', 2212, 426.4, 283, 2050, 418, 288), ('Packs', 3707, 132.6, 65, 4180, 131.5, 65), ('Repairs', 1684, 60, 24, 1700, 60, 24)]
COSTS = [('Payroll, warehouse', 88.9, 89.3), ('Payroll, sales', 69.6, 63.8), ('Payroll, repairs', 38.7, 38.9), ('Payroll, office', 76.3, 76.0), ('Online ads', 52.0, 53.1), ('Trade show', 14.0, 2.0), ('Catalogue and photos', 6.2, 6.4), ('Delivery', 66.6, 74.7), ('Rent', 40.0, 40.0), ('Software', 22.3, 25.4)]
def make(path, done):
    b = Book('Pellwick Outdoor: May 2027 against budget', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands. Prices and unit costs are in dollars. Income is plus, costs are minus.'), ('Report', 'May actual against budget, line by line'), ('Bridge', 'Why gross profit moved: volume, mix, price and cost'), ('Timing', 'What May means for the rest of the year'), ('Flexed', 'The budget we would have made if we had known the volumes'), ('Commentary', 'The words that go with the numbers')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Report', 'May 2027: actual against budget', 'US dollars, thousands. A minus variance is bad for profit.', [26, 12, 12, 12, 12, 14, 4, 32, 12], 'B5'); head(w, 4, ['Line', 'Budget', 'Actual', 'Variance', 'Variance %', 'Explain?'])
    rows = [(n, f'=Bridge!B{5+i}*Bridge!C{5+i}/1000', f'=Bridge!E{5+i}*Bridge!F{5+i}/1000') for i, (n, *_) in enumerate(UNITS)] + [('Revenue', '=SUM(@5:@7)', 0)] + [('Cost of ' + n.lower(), f'=-Bridge!B{5+i}*Bridge!D{5+i}/1000', f'=-Bridge!E{5+i}*Bridge!G{5+i}/1000') for i, (n, *_) in enumerate(UNITS)] + [('Gross profit', '=SUM(@8:@11)', 0)] + [(n, -a, -c) for n, a, c in COSTS] + [('Operating costs', '=SUM(@13:@22)', 0), ('EBITDA', '=@12+@23', 0)]
    for i, (n, a, c) in enumerate(rows):
        r = 5 + i; t = c == 0; put(w, r, [n, a.replace('@', 'B') if t else a, a.replace('@', 'C') if t else c], f=K1); w[f'D{r}'] = f'=C{r}-B{r}'; w[f'E{r}'] = f'=IF(B{r}=0,0,D{r}/ABS(B{r}))'; w[f'D{r}'].number_format = K1; w[f'E{r}'].number_format = P; w[f'F{r}'].alignment = Alignment(horizontal='center')
        if t: total(w, r, 6)
        else: ans(w, f'F{r}', f'=IF(AND(ABS(D{r})>=$I$5,ABS(E{r})>=$I$6),"Explain","")'); todo(w, f'F{r}:F{r}', 'General')
    w.conditional_formatting.add('F5:F24', FormulaRule(formula=['F5="Explain"'], font=Font(color='8A5A00', bold=True), fill=fill('FFE7A8')))
    head(w, 4, ['Our limits', 'Value'], 8); put(w, 5, ['At least this many thousand dollars', 5 if done else None], 8); put(w, 6, ['And at least this share of budget', .05 if done else None], 8); put(w, 7, ['Lines to explain', '=COUNTIF(F5:F24,"Explain")'], 8); put(w, 8, ['Lines on the report', '=COUNTA(A5:A24)-4'], 8); todo(w, 'I5:I5'); todo(w, 'I6:I6', '0%')
    w = b.sheet('Bridge', 'Why did gross profit move?', 'Units, dollars each, and effects in thousands', [26, 12, 12, 12, 12, 12, 12, 15, 15, 15, 12], 'B5'); head(w, 4, ['Product', 'Budget units', 'Budget price', 'Budget cost', 'Actual units', 'Actual price', 'Actual cost', 'Volume and mix', 'Price', 'Cost', 'Total'])
    for i, x in enumerate(UNITS):
        r = 5 + i; put(w, r, x, f=N)
        for c in 'CF': w[f'{c}{r}'].number_format = '#,##0.00'
        ans(w, f'H{r}', f'=(E{r}-B{r})*(C{r}-D{r})/1000'); ans(w, f'I{r}', f'=(F{r}-C{r})*E{r}/1000'); ans(w, f'J{r}', f'=-(G{r}-D{r})*E{r}/1000'); w[f'K{r}'] = f'=SUM(H{r}:J{r})'; w[f'K{r}'].number_format = K1
    todo(w, 'H5:J7', K1); put(w, 8, ['Total', '=SUM(B5:B7)', None, None, '=SUM(E5:E7)', None, None, '=SUM(H5:H7)', '=SUM(I5:I7)', '=SUM(J5:J7)', '=SUM(K5:K7)'], f=K1); fmt(w, 'B8:E8', N); total(w, 8, 11)
    head(w, 11, ['Split volume from mix', 'Result']); L4 = [('Budget profit for an average unit, dollars', '=Report!B12*1000/B8', D2), ('Volume: more units, normal mix', '=(E8-B8)*B12/1000', K1), ('Mix: more of the small products', '=H8-B13', K1), ('Price', '=I8', K1), ('Cost', '=J8', K1), ('Gross profit variance', '=SUM(B13:B16)', K1), ('Same as the report?', '=IF(ROUND(B17-Report!D12,1)=0,"OK","CHECK")', 'General')]
    w.column_dimensions['A'].width = 38
    for i, (n, f, k) in enumerate(L4):
        r = 12 + i; w.cell(r, 1, n); c = f'B{r}'; (ans(w, c, f) if i < 3 else w.__setitem__(c, f)); w[c].number_format = k
        if i < 3: todo(w, f'{c}:{c}', k)
    total(w, 17, 2); w['B18'].alignment = Alignment(horizontal='right')
    w = b.sheet('Timing', 'Will it happen again?', 'US dollars, thousands. The value for each unit is in dollars.', [32, 12, 14, 15, 20, 14, 14, 44], 'B5'); head(w, 4, ['What happened', 'May', 'Type', 'Value each', 'Units, June to Dec', 'Rest of year', 'Full year', 'How we know'])
    T = [('Tent discounts', '=Bridge!I5', 'Permanent', -8.4, 14075, 'The spring offer has no end date'), ('Tents cost more to buy', '=Bridge!J5', 'Permanent', -5, 14075, 'New supplier price list from 1 May'), ('Courier fuel charge', -6.1, 'Permanent', -1.5, 25305, 'On every invoice since 3 May, for each order'), ('Trade show moved to June', '=Report!D18', 'Timing', None, None, 'Booked for 14 June'), ('Marketing analyst not hired yet', '=Report!D14', 'One-off', None, None, 'Starts on 1 June'), ('New design software', '=Report!D22', 'Permanent', -3100, 7, 'Twelve-month contract, signed in April')]
    for i, (n, v, t, a, u, y) in enumerate(T): r = 5 + i; put(w, r, [n, v, t if done else None, a, u, None, f'=B{r}+F{r}', y]); fmt(w, f'B{r}:B{r}', K1); w[f'D{r}'].number_format = '#,##0.00;-#,##0.00'; w[f'E{r}'].number_format = N; w[f'G{r}'].number_format = K1; w[f'H{r}'].alignment = Alignment(indent=1); ans(w, f'F{r}', f'=IF(C{r}="Timing",-B{r},IF(C{r}="Permanent",D{r}*E{r}/1000,0))')
    todo(w, 'C5:C10', 'General'); todo(w, 'F5:F10', K1); put(w, 11, ['Total', '=SUM(B5:B10)', None, None, None, '=SUM(F5:F10)', '=SUM(G5:G10)'], f=K1); total(w, 11, 8)
    w = b.sheet('Flexed', 'The budget at the volumes we really had', 'US dollars, thousands. Income is plus, costs are minus.', [26, 14, 14, 14, 18, 18, 4, 24, 12], 'B5'); head(w, 4, ['Line', 'Budget', 'Flexed budget', 'Actual', 'Because of volume', 'Because of us']); head(w, 4, ['Orders', 'May'], 8); put(w, 5, ['Budget orders', 3885], 8); put(w, 6, ['Actual orders', 4050], 8); put(w, 7, ['Delivery, fixed part', 20000], 8); put(w, 8, ['Delivery, each order', 12], 8); fmt(w, 'I5:I8', N)
    FL = [('Revenue', 'Report!@8', '=SUMPRODUCT(Bridge!E5:E7,Bridge!C5:C7)/1000'), ('Product cost', 'SUM(Report!@9:@11)', '=-SUMPRODUCT(Bridge!E5:E7,Bridge!D5:D7)/1000'), ('Gross profit', None, '=C5+C6'), ('Payroll', 'SUM(Report!@13:@16)', '=B8'), ('Marketing', 'SUM(Report!@17:@19)', '=B9'), ('Delivery', 'Report!@20', '=-(I7+I8*I6)/1000'), ('Rent', 'Report!@21', '=B11'), ('Software', 'Report!@22', '=B12'), ('EBITDA', None, '=SUM(C7:C12)')]
    for i, (n, f, x) in enumerate(FL):
        r = 5 + i; g = lambda c: '=' + f.replace('@', c) if f else ('=%s5+%s6' if n == 'Gross profit' else '=SUM(%s7:%s12)')
        put(w, r, [n, g('B') if f else g('') % ('B', 'B'), None, g('C') if f else g('') % ('D', 'D'), f'=C{r}-B{r}', f'=D{r}-C{r}'], f=K1); w[f'C{r}'].number_format = K1
        if f: ans(w, f'C{r}', x); todo(w, f'C{r}:C{r}', K1)
        else: w[f'C{r}'] = x; total(w, r, 6)
    w = b.sheet('Commentary', 'What we tell the CFO', 'Before and after. Same numbers, different value.', [26, 128])
    C = [('Before', 'Revenue was 1.8% below budget, mainly due to lower tent sales, partly offset by higher pack sales. Marketing was favourable. Delivery was unfavourable due to higher costs.', 1), ('Headline', 'EBITDA was $136k against a budget of $154k. The gap looks small, but it grows to about $280k by December if nothing changes.', 0), ('Why', 'We sold 7% fewer tents and discounted them by $8 each. Packs sold 13% more, but a pack earns half as much as a tent.', 0), ('What will not last', 'Marketing is $12k under budget only because the trade show moved to June.', 0), ('Decision needed', 'End the tent discount by 15 June, or accept $118k less profit this year. The head of sales decides on Friday.', 0)]
    for i, (n, x, k) in enumerate(C): r = 4 + i + (i > 0); w.cell(r, 1, n).font = Font(bold=True); w.cell(r, 1).alignment = Alignment(vertical='center'); (w.__setitem__(f'B{r}', x) if done or k else None); w.row_dimensions[r].height = 40; (todo(w, f'B{r}:B{r}', '@') if not k else None); w.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='center')
    b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-may-variance.xlsx', False); make(f'{o}/pellwick-may-variance-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-may-variance-finished.xlsx')
