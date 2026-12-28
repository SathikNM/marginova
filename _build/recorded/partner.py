# Builds the Finance Business Partnering files. Run: python partner.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0')); D1 = '#,##0.0;(#,##0.0);-'
CU = [('Norden Hotels', 1240, 818, 310, 420, 46), ('City of Lorne', 880, 607, 64, 88, 9), ('Fennwick Bank', 760, 494, 52, 70, 6), ('Brisco Offices', 690, 462, 240, 265, 31), ('Small shops, 214 of them', 620, 403, 900, 610, 38), ('Tarn Schools', 540, 389, 38, 45, 4), ('Opal Clinics', 480, 317, 45, 60, 5), ('Rede & Partners', 390, 246, 28, 33, 3), ('Kestrel Media', 310, 202, 30, 36, 2)]
def make(path, done):
    b = Book('Rowan Furniture: working with the sales team', 'A made-up office furniture company for the Marginova finance courses. No real company data.', [('Customers', 'What each customer really brings'), ('Deal', 'Norden wants 12% off. Four ways to answer'), ('Message', 'The email before, and the email after'), ('Log', 'Decisions we took together, and what came out of them')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Customers', 'Who brings the money?', '2026. US dollars, thousands', [28, 11, 13, 13, 11, 12, 11, 15, 15, 14], 'B5'); head(w, 4, ['Customer', 'Revenue', 'Product cost', 'Gross margin', 'Orders', 'Deliveries', 'Returns', 'Cost to serve', 'What’s left', 'Left, % of revenue'])
    for i, (n, r1, c, o, d, q) in enumerate(CU): r = 5 + i; put(w, r, [n, r1, c, None, o, d, q]); w[f'D{r}'] = f'=B{r}-C{r}'; ans(w, f'H{r}', f'=(E{r}*$B$17+F{r}*$B$18)/1000+G{r}'); ans(w, f'I{r}', f'=D{r}-H{r}'); ans(w, f'J{r}', f'=I{r}/B{r}')
    e = 4 + len(CU); t = e + 1; w[f'A{t}'] = 'All'
    for c in 'BCDEFG': w[f'{c}{t}'] = f'=SUM({c}5:{c}{e})'
    for c in 'HI': ans(w, f'{c}{t}', f'=SUM({c}5:{c}{e})')
    ans(w, f'J{t}', f'=I{t}/B{t}'); fmt(w, f'B5:G{t}', N); total(w, t, 10); todo(w, f'H5:I{t}'); todo(w, f'J5:J{t}', '0%;-0%'); head(w, 16, ['What it costs us', 'Dollars']); put(w, 17, ['One order in the office', 140]); put(w, 18, ['One delivery with two people', 310]); w.conditional_formatting.add(f'I5:I{e}', FormulaRule(formula=['AND(ISNUMBER(I5),I5<0)'], **RED))
    w = b.sheet('Deal', 'Norden wants 12% off', 'US dollars, thousands a year', [36, 14, 16, 18, 20], 'B5'); head(w, 4, ['', 'Today', '12% off, that’s all', '12% off, one order a week', '6% off, one order a week'])
    for r, n, v, m in ((5, 'Discount', (0, .12, .12, .06), '0%'), (6, 'They buy more', (0, .30, .30, .15), '0%'), (7, 'Fewer orders', (0, 0, .60, .60), '0%'), (8, 'Fewer deliveries', (0, 0, .50, .50), '0%'), (9, 'Fewer returns', (0, 0, .50, .50), '0%')): put(w, r, [n, *v]); fmt(w, f'B{r}:E{r}', m)
    for r, n in ((11, 'Revenue'), (12, 'Product cost'), (13, 'Orders, deliveries and returns'), (14, 'What’s left'), (15, 'Better (worse) than today')): w.cell(r, 1, n)
    for c in 'BCDE':
        ans(w, f'{c}11', f'=Customers!$B$5*(1+{c}6)*(1-{c}5)'); ans(w, f'{c}12', f'=Customers!$C$5*(1+{c}6)'); ans(w, f'{c}13', f'=(1+{c}6)*(Customers!$E$5*(1-{c}7)*Customers!$B$17/1000+Customers!$F$5*(1-{c}8)*Customers!$B$18/1000+Customers!$G$5*(1-{c}9))'); ans(w, f'{c}14', f'={c}11-{c}12-{c}13'); ans(w, f'{c}15', f'={c}14-$B14')
    todo(w, 'B11:E15'); total(w, 14, 5); todo(w, 'B14:E14'); w.conditional_formatting.add('B15:E15', FormulaRule(formula=['AND(ISNUMBER(B15),B15<0)'], **RED)); w.conditional_formatting.add('B15:E15', FormulaRule(formula=['AND(ISNUMBER(B15),B15>0)'], **GRN))
    w = b.sheet('Message', 'One email, two ways', 'To Sam, head of sales', [22, 100], None)
    old = ['Hi Sam, please find attached the analysis of the Norden proposal (v7).', 'A 12% discount leads to a gross margin of 25.0% against 34.0% and an unfavourable impact on contribution of 132.7k before other effects.', 'Finance cannot support this proposal. Please advise how you want to proceed.']
    new = [('The point', 'Sam, let’s offer Norden 6% off if they order once a week. We earn $76k more a year than today.'), ('Why', 'At 12% off with daily orders, we sell 30% more and earn $133k less. Every delivery costs us $310.'), ('What Norden gets', 'A lower price, and one fixed delivery day. Their own office saves time too.'), ('If they say no', 'We can go to 12% off, but only with one order a week. That’s still $16k better than today.'), ('What I need', 'Can we talk for 15 minutes on Tuesday, before you call them?')]
    head(w, 4, ['Before', 'What finance sent'])
    for i, x in enumerate(old): w.cell(5 + i, 2, x); w.row_dimensions[5 + i].height = 24
    head(w, 10, ['After', 'What we send now'])
    for i, (a, x) in enumerate(new): r = 11 + i; w.cell(r, 1, a).font = Font(bold=True); ans(w, f'B{r}', x); w[f'B{r}'].fill = fill(TODO); w.row_dimensions[r].height = 24
    for r in (5, 6, 7, 11, 12, 13, 14, 15): w[f'A{r}'].alignment = Alignment(vertical='center'); w[f'B{r}'].alignment = Alignment(vertical='center', wrap_text=True)
    w.row_dimensions[6].height = 36
    w = b.sheet('Log', 'What did we decide, and did it work?', 'US dollars, thousands. Six months after the first one', [40, 16, 14, 14, 14, 15, 13, 13], 'A5'); head(w, 4, ['Decision', 'With', 'Expected, a year', 'Months so far', 'Really so far', 'At this speed, a year', 'Of the plan', 'Status'])
    for i, x in enumerate([('Norden: 6% off, one order a week', 'Sales', 76, 6, 41), ('Small shops: order fee of $45', 'Sales', 38, 5, 6), ('Second supplier for chairs', 'Purchasing', 54, 4, 17), ('No weekend deliveries', 'Operations', 25, 6, 13)]): r = 5 + i; put(w, r, x); ans(w, f'F{r}', f'=E{r}/D{r}*12'); ans(w, f'G{r}', f'=F{r}/C{r}'); ans(w, f'H{r}', f'=IF(G{r}>=90%,"Works",IF(G{r}>=60%,"Watch","Talk"))'); w[f'H{r}'].alignment = Alignment(horizontal='center')
    w['A9'] = 'All'; w['C9'] = '=SUM(C5:C8)'; w['E9'] = '=SUM(E5:E8)'; ans(w, 'F9', '=SUM(F5:F8)'); ans(w, 'G9', '=F9/C9'); total(w, 9, 8); fmt(w, 'C5:E9', N); todo(w, 'F5:F9'); todo(w, 'G5:G9', '0%'); todo(w, 'H5:H8', 'General')
    for t, k in (('Works', GRN), ('Watch', YEL), ('Talk', RED)): w.conditional_formatting.add('H5:H8', FormulaRule(formula=[f'H5="{t}"'], **k))
    head(w, 12, ['Where does my week go?', 'Hours now', 'Hours, goal'])
    for i, x in enumerate([('Making reports', 22, 12), ('Emails and corrections', 8, 6), ('Meetings inside finance', 6, 4), ('Time with the business', 4, 18)]): put(w, 13 + i, x)
    w['A17'] = 'A week'; w['B17'] = '=SUM(B13:B16)'; w['C17'] = '=SUM(C13:C16)'; total(w, 17, 3); w['A18'] = 'Share of time with the business'; ans(w, 'B18', '=B16/B17'); ans(w, 'C18', '=C16/C17'); todo(w, 'B18:C18', '0%')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/rowan-partner.xlsx', False); make(f'{o}/rowan-partner-finished.xlsx', True); show(f'{o}/rowan-partner-finished.xlsx')
