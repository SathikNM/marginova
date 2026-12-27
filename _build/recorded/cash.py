# Builds the Cash Flow and Runway files. Run: python cash.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
D1 = '#,##0.0;(#,##0.0);-'; DM = 'd mmm'; d = lambda m, x: dt.date(2028, m, x)
IN = [('Summit Sports', 148, d(1, 5), 6), ('Trail & Co', 96, d(1, 9), 20), ('Hillside Outdoor', 122, d(1, 14), 2), ('North Coast Camping', 84, d(1, 18), 0), ('Bramble Stores', 141, d(1, 28), 45), ('Lakeside Hire', 63, d(1, 24), 8), ('Peak Supply', 112, d(1, 28), 5), ('January invoices, small shops', 165, d(2, 12), 7), ('January invoices, Summit Sports', 118, d(2, 16), 6), ('February invoices, small shops', 172, d(3, 13), 7), ('February invoices, Summit Sports', 126, d(3, 18), 6)]
OUT = [('Tent supplier', 'Stock', 236, d(1, 21), 0), ('Pack supplier', 'Stock', 148, d(1, 14), 0), ('Repair parts', 'Stock', 41, d(1, 20), 0), ('Tent supplier', 'Stock', 182, d(2, 4), 0), ('Pack supplier', 'Stock', 120, d(2, 11), 0), ('Tent supplier, spring order', 'Stock', 310, d(2, 25), 0), ('Pack supplier, spring order', 'Stock', 165, d(3, 10), 0), ('Repair parts', 'Stock', 38, d(3, 17), 0), ('January payroll', 'Payroll', 279, d(1, 31), 0), ('February payroll', 'Payroll', 279, d(2, 29), 0), ('March payroll', 'Payroll', 279, d(3, 31), 0), ('Rent', 'Rent', 42, d(1, 3), 0), ('Rent', 'Rent', 42, d(2, 1), 0), ('Rent', 'Rent', 42, d(3, 1), 0), ('Subscriptions', 'Software', 25, d(1, 10), 0), ('Subscriptions', 'Software', 25, d(2, 10), 0), ('Subscriptions', 'Software', 25, d(3, 10), 0), ('Bank loan and interest', 'Loan', 12, d(1, 28), 0), ('Bank loan and interest', 'Loan', 12, d(2, 28), 0), ('Bank loan and interest', 'Loan', 12, d(3, 28), 0), ('Tax for 2027, last part', 'Tax', 46, d(3, 20), 0)]
WEB = [92, 95, 97, 100, 102, 105, 108, 112, 120, 126, 134, 142, 150]; MKT = [22, 22, 23, 23, 25, 25, 26, 26, 28, 29, 30, 30, 31]
def make(path, done):
    b = Book('Pellwick Outdoor: cash flow and runway', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands, unless a sheet says otherwise'), ('Growth', 'Why a profitable company can run out of cash'), ('Two ways', 'The same cash flow, told from the bank and from the P&L'), ('Cycle', 'How many days cash is stuck in the business'), ('Invoices', 'Money coming in, with the date we really expect it'), ('Bills', 'Money going out, with the date we will pay it'), ('13 weeks', 'The forecast, week by week, from 3 January 2028'), ('Runway', 'Pellwick Rentals, a new business living on its first investment'), ('Covenants', 'What we promised the bank')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Growth', 'Growing 20% a month, and running out of cash', 'US dollars. Each unit sells for 100 and costs 70. We buy the stock one month before we sell it.', [38] + [11] * 8, 'B8'); put(w, 4, ['Months until customers pay', 2]); put(w, 5, ['Cash on day one', 50000]); w['B4'].fill = fill(HEAD); w['B4'].font = Font(bold=True, color=BLUE); w['B5'].number_format = N
    head(w, 7, ['Month', 1, 2, 3, 4, 5, 6, 7, 8]); w['A8'] = 'Units sold'
    for i in range(8):
        c, q, n = L(2 + i), L(1 + i), L(3 + i); w[f'{c}8'] = 500 if i == 0 else f'=ROUND({q}8*1.2,0)'
        ans(w, f'{c}9', f'={c}8*30'); ans(w, f'{c}11', f'=IF({c}$7>$B$4,INDEX($B$8:$I$8,{c}$7-$B$4)*100,0)'); ans(w, f'{c}12', f'=-ROUND({c}8*1.2,0)*70'); w[f'{c}13'] = f'={c}11+{c}12'; w[f'{c}14'] = f'=$B$5+{c}13' if i == 0 else f'={q}14+{c}13'
    for r, t in ((9, 'Profit'), (11, 'Customers pay'), (12, 'We pay for next month’s stock'), (13, 'Change in cash'), (14, 'Cash in the bank')): w.cell(r, 1, t)
    fmt(w, 'B8:I14', N); todo(w, 'B9:I9'); todo(w, 'B11:I12'); total(w, 13, 9); total(w, 14, 9); w.conditional_formatting.add('B14:I14', FormulaRule(formula=['B14<0'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')))
    w = b.sheet('Two ways', 'Cash from operations 2027, two ways', 'US dollars, thousands', [38, 14, 5, 38, 14, 5, 34, 14], 'A5'); head(w, 4, ['Direct: what the bank saw', '2027']); head(w, 4, ['Indirect: starting from profit', '2027'], 4); head(w, 4, ['From the model', '2027'], 7)
    M = [('Revenue', 15540.1), ('Product cost', 9230.8), ('Operating costs', 5501.2), ('Interest', 30.4), ('Tax for the year', 115.6), ('Depreciation', 199.5), ('Customers owe us more', 76.4), ('More stock', 102.2), ('We owe suppliers more', 110.0), ('Tax not paid yet', 1.3)]
    for i, (n, v) in enumerate(M): put(w, 5 + i, [n, v], 7); w[f'H{5+i}'].number_format = '#,##0.0'
    for i, (n, f) in enumerate([('Received from customers', '=H5-H11'), ('Paid to suppliers', '=-(H6+H12-H13)'), ('Paid to staff and for running costs', '=-H7'), ('Interest paid', '=-H8'), ('Tax paid', '=-(H9-H14)')]): w.cell(5 + i, 1, n); ans(w, f'B{5+i}', f)
    for i, (n, f) in enumerate([('Net profit', '=H5-H6-H7-H10-H8-H9'), ('Add back depreciation', '=H10'), ('Customers owe us more', '=-H11'), ('More stock', '=-H12'), ('We owe suppliers more', '=H13'), ('Tax not paid yet', '=H14')]): w.cell(5 + i, 4, n); ans(w, f'E{5+i}', f)
    todo(w, 'B5:B9', D1); todo(w, 'E5:E10', D1); put(w, 12, ['Cash from operations', '=SUM(B5:B11)']); put(w, 12, ['Cash from operations', '=SUM(E5:E11)'], 4); total(w, 12, 2); total(w, 12, 2, 4); put(w, 13, ['Same answer?', '=IF(OR(B12=0,E12=0),"To do",IF(ROUND(B12-E12,1)=0,"OK","CHECK"))']); fmt(w, 'B12:B12', D1); fmt(w, 'E12:E12', D1); w['B13'].alignment = Alignment(horizontal='right')
    w = b.sheet('Cycle', 'The cash cycle', 'US dollars, thousands, and days', [42, 14, 14, 14, 4, 40], 'B5'); head(w, 4, ['Line', '2026', '2027', 'Target'])
    for i, x in enumerate([('Revenue', 14389, 15540, 15540), ('Product cost', 8517, 9231, 9231), ('Receivables', 690, 766, None), ('Inventory', 960, 1062, None), ('Payables', 497, 607, None)]): put(w, 5 + i, x, f=N)
    for i, (n, f, t) in enumerate([('Days customers take to pay (DSO)', '=@7/@5*365', 16), ('Days stock sits on the shelf (DIO)', '=@8/@6*365', 36), ('Days we take to pay suppliers (DPO)', '=@9/@6*365', 24)]):
        r = 11 + i; w.cell(r, 1, n); w[f'D{r}'] = t
        for c in 'BC': ans(w, f'{c}{r}', f.replace('@', c))
    todo(w, 'B11:C13', '0.0'); fmt(w, 'D11:D13', '0.0'); w['A14'] = 'Cash cycle, days (CCC)'; [ans(w, f'{c}14', f'={c}11+{c}12-{c}13') for c in 'BCD']; total(w, 14, 4); todo(w, 'B14:D14', '0.0')
    w['A16'] = 'Cash stuck in the business'; [w.__setitem__(f'{c}16', f'={c}7+{c}8-{c}9') for c in 'BC']; w['D16'] = '=D11*D5/365+D12*D6/365-D13*D6/365'; w['A17'] = 'Cash we would free up'; ans(w, 'D17', '=C16-D16'); w['A19'] = 'One day of customers paying faster'; ans(w, 'C19', '=C5/365'); w['A20'] = 'One day less stock'; ans(w, 'C20', '=C6/365'); fmt(w, 'B16:D20', D1); todo(w, 'D17:D17', D1); todo(w, 'C19:C20', D1)
    w = b.sheet('Invoices', 'Money coming in', 'US dollars, thousands. Expected date = due date + how late this customer usually is.', [36, 12, 14, 18, 16], 'A5'); head(w, 4, ['Customer', 'Amount', 'Due', 'Usually late, days', 'We expect it'])
    for i, x in enumerate(IN): r = 5 + i; put(w, r, x); w[f'C{r}'].number_format = DM; ans(w, f'E{r}', f'=C{r}+D{r}')
    todo(w, f'E5:E{4+len(IN)}', DM)
    w = b.sheet('Bills', 'Money going out', 'US dollars, thousands. Type a number in Wait to move a payment. Agree it with the supplier first.', [36, 12, 12, 14, 12, 14], 'A5'); head(w, 4, ['Supplier', 'Type', 'Amount', 'Due', 'Wait, days', 'We pay on'])
    for i, x in enumerate(OUT): r = 5 + i; put(w, r, x); w[f'D{r}'].number_format = DM; w[f'F{r}'] = f'=D{r}+E{r}'; w[f'F{r}'].number_format = DM
    w = b.sheet('13 weeks', '13-week cash forecast', 'US dollars, thousands. Each column is a week that starts on a Monday.', [30] + [9] * 13 + [10], 'B5'); head(w, 4, ['Week starting'] + [d(1, 3) + dt.timedelta(7 * i) for i in range(13)] + ['Total'])
    rows = {5: ('Cash at the start', None), 7: ('Online sales', WEB), 8: ('Shops pay their invoices', '=SUMIFS(Invoices!$B$5:$B$30,Invoices!$E$5:$E$30,">="&@$4,Invoices!$E$5:$E$30,"<"&@$4+7)'), 9: ('Money in', '=@7+@8')}
    for k, t in enumerate(['Stock', 'Payroll', 'Rent', 'Software', 'Loan', 'Tax']): rows[11 + k] = (t, f'=-SUMIFS(Bills!$C$5:$C$40,Bills!$B$5:$B$40,$A{11+k},Bills!$F$5:$F$40,">="&@$4,Bills!$F$5:$F$40,"<"&@$4+7)')
    rows |= {17: ('Marketing and delivery', [-x for x in MKT]), 18: ('Money out', '=SUM(@11:@17)'), 20: ('Change this week', '=@9+@18'), 21: ('Cash at the end', '=@5+@20'), 22: ('The bank wants at least', '=Covenants!$B$5'), 23: ('Room above the limit', '=@21-@22')}
    for r, (n, f) in rows.items():
        w.cell(r, 1, n)
        for i in range(13):
            c = L(2 + i); v = (320 if i == 0 else f'={L(1+i)}21') if r == 5 else f[i] if isinstance(f, list) else f.replace('@', c)
            if done or r not in (8, 11, 12, 13, 14, 15, 16): w[f'{c}{r}'] = v
            w[f'{c}{r}'].number_format = N
        if r in (7, 8, 9, *range(11, 19), 20): w[f'O{r}'] = f'=SUM(B{r}:N{r})'; w[f'O{r}'].number_format = N; w[f'O{r}'].font = Font(bold=True)
    for r in (9, 18, 21, 23): total(w, r, 15)
    for c in range(2, 15): w.cell(4, c).number_format = DM
    todo(w, 'B8:N8'); todo(w, 'B11:N16'); w.conditional_formatting.add('B23:N23', FormulaRule(formula=['B23<0'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')))
    put(w, 25, ['Lowest cash', '=MIN(B21:N21)' if done else None]); put(w, 26, ['In the week of', '=INDEX(B4:N4,MATCH(B25,B21:N21,0))' if done else None]); todo(w, 'B25:B25'); todo(w, 'B26:B26', DM)
    w = b.sheet('Runway', 'Pellwick Rentals: how long does the money last?', 'US dollars, thousands. A new business that rents out tents. It started with one investment.', [36] + [9.5] * 15, 'B7'); put(w, 3, ['Revenue growth, a month', .12]); put(w, 4, ['Cost growth, a month', .02]); fmt(w, 'B3:B4', '0%'); head(w, 6, ['Month', *[dt.date(2027 + (m > 11), m % 12 + 1, 1) for m in range(9, 24)]])
    for c in range(2, 17): w.cell(6, c).number_format = 'mmm yy'
    for r, t in ((7, 'Revenue'), (8, 'Costs we have today'), (9, 'New hires'), (10, 'Net burn'), (11, 'Cash at the end')): w.cell(r, 1, t)
    act = {7: [18, 20, 22], 8: [-88, -92, -97], 9: [0, 0, 0]}
    for i in range(15):
        c, q = L(2 + i), L(1 + i)
        for r in (7, 8, 9): w[f'{c}{r}'] = act[r][i] if i < 3 else {7: f'={q}7*(1+$B$3)', 8: f'={q}8*(1+$B$4)', 9: 0 if i < 5 else -14 if i < 8 else -28}[r]
        ans(w, f'{c}10', f'={c}7+{c}8+{c}9'); w[f'{c}11'] = {0: 1015, 1: 943}.get(i, 868 if i == 2 else f'={q}11+{c}10')
    fmt(w, 'B7:P11', N); todo(w, 'B10:P10'); total(w, 11, 16); w.conditional_formatting.add('B11:P11', FormulaRule(formula=['B11<0'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')))
    put(w, 14, ['Average burn, last three months', '=-AVERAGE(B10:D10)' if done else None]); put(w, 15, ['Runway today, months', '=D11/B14' if done else None]); put(w, 16, ['Runway with the plan, months', '=COUNTIF(E11:P11,">=0")' if done else None]); put(w, 17, ['Months it takes to raise money', 6]); put(w, 18, ['Start raising within, months', '=B16-B17' if done else None]); todo(w, 'B14:B16', '0.0'); todo(w, 'B18:B18', '0.0')
    w = b.sheet('Covenants', 'What we promised the bank', 'US dollars, thousands. We test these every quarter.', [44, 14, 16, 16, 16, 16], 'B5'); head(w, 4, ['Promise', 'Limit', 'Base', 'Downside', 'Room in base', 'Downside OK?'])
    for i, (n, l, x, y, f) in enumerate([('Cash is at least', 200, "=MIN('13 weeks'!B21:N21)" if done else None, None, N), ('EBITDA is at least', 750, 797, 340, N), ('EBITDA ÷ interest is at least', 4, '=C6/30.4', '=D6/30.4', '0.0'), ('(EBITDA − tax) ÷ (interest + loan repaid) is at least', 3, '=(C6-116)/(30.4+120)', '=(D6-20)/(30.4+120)', '0.0')]):
        r = 5 + i; put(w, r, [n, l, x, y]); fmt(w, f'B{r}:D{r}', f); ans(w, f'E{r}', f'=C{r}/B{r}-1'); ans(w, f'F{r}', f'=IF(D{r}="","See week plan",IF(D{r}>=B{r},"OK","BROKEN"))'); w[f'F{r}'].alignment = Alignment(horizontal='center')
    w.column_dimensions['A'].width = 56; todo(w, 'E5:E8', '0%'); todo(w, 'F5:F8', 'General'); w.conditional_formatting.add('F5:F8', FormulaRule(formula=['F5="BROKEN"'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))); w.conditional_formatting.add('E5:E8', FormulaRule(formula=['AND(E5<>"",E5<0)'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')))
    b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-cash.xlsx', False); make(f'{o}/pellwick-cash-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-cash-finished.xlsx')
