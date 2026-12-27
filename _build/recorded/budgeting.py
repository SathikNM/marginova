# Builds the Budgeting That Works files. Run: python budgeting.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
import excel_data as X
MON = 'mmm yy'; months = [dt.date(2027, m, 1) for m in range(1, 13)]; K1 = '#,##0.0;(#,##0.0);-'
def monthly(w, r, first, extra=()):  # the month row
    head(w, r, first + months + ['Year'] + list(extra))
    for c in range(len(first) + 1, len(first) + 13): w.cell(r, c).number_format = MON
def row(w, r, label, f, c0=2, fm=N, done=True, tot='SUM', cream=False):  # one formula across twelve months; @ is the column letter
    if label: w.cell(r, 1, label)
    for i in range(12):
        c = L(c0 + i)
        if done: w[f'{c}{r}'] = f[i] if isinstance(f, list) else f.replace('@', c)
        w[f'{c}{r}'].number_format = fm
    if cream: todo(w, f'{L(c0)}{r}:{L(c0+11)}{r}', fm)
    if tot: w[f'{L(c0+12)}{r}'] = f'=SUM({L(c0)}{r}:{L(c0+11)}{r})'; w[f'{L(c0+12)}{r}'].number_format = fm; w[f'{L(c0+12)}{r}'].font = Font(bold=True, color=INK)
def sec(w, r, t): w.cell(r, 1, t).font = Font(bold=True, color=BLUE)
SOFT = [('Online shop platform', 'Whole company', 96, 96, 'We cannot sell without it'), ('Warehouse system', 22, 54, 54, 'Runs every order'), ('New planning tool', 6, 45, 0, 'Asked for. Look again in 2028'), ('Accounting system', 5, 42, 42, 'Needed by law and by the bank'), ('Email and documents', 64, 38, 30, '12 accounts belong to people who left'), ('Customer support tool', 18, 36, 24, 'Only 12 people use it'), ('Second reporting tool', 3, 31, 0, 'Does the same job as the first one'), ('Old design suite', 4, 22, 0, 'Nobody opened it this year'), ('Phone and internet', 'Whole company', 16, 16, 'Contract runs to 2028'), ('Backup', 'Whole company', 12, 6, 'Smaller plan is enough')]
ROLES = [('Warehouse staff', 'Warehouse', 20, 39500, 0), ('Warehouse lead', 'Warehouse', 1, 56000, 0), ('Sales and service', 'Sales', 10, 46000, 0), ('Marketing managers', 'Sales', 2, 58000, 0), ('Head of sales', 'Sales', 1, 88000, 0), ('Repair technicians', 'Repairs', 8, 39000, 0), ('Repair lead', 'Repairs', 1, 52000, 0), ('Finance', 'Office', 3, 62000, 0), ('HR and office', 'Office', 3, 48000, 0), ('IT', 'Office', 2, 72000, 0), ('Buying', 'Office', 3, 58000, 0), ('CEO', 'Office', 1, 145000, 0), ('NEW Marketing analyst', 'Sales', 1, 60000, 2), ('NEW IT support', 'Office', 1, 55000, 3), ('NEW Repair technician', 'Repairs', 1, 39000, 4), ('NEW Warehouse staff', 'Warehouse', 2, 39500, 5)]
VERSIONS = [914.6, 961.7, 993.2, 1010.2]  # EBITDA after each step of the review
def make(path, done, agreed=True):  # agreed=False is version 1, before the review
    b = Book('Pellwick Outdoor: budget 2027', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands, unless a sheet says otherwise. Drivers are in dollars.'), ('Approach', 'What the CEO wants against what the departments ask for'), ('Software', 'One cost line, built from zero'), ('Drivers', 'Every assumption in the budget, with an owner'), ('Revenue', 'Units, prices, revenue and product cost by month'), ('People', 'Every role, with a start month'), ('Costs', 'Marketing, delivery, rent and software'), ('Capex', 'What we buy, and the depreciation it brings'), ('Budget', 'The 12-month budget. It has no typed numbers'), ('Review', 'The gap to the target, and a log of every change')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Approach', 'Two budgets that do not agree', 'US dollars, thousands', [28, 14, 14, 14, 14, 4, 30, 12], 'B5'); head(w, 4, ['Line', '2026 actual', 'Top-down', 'Bottom-up', 'Gap']); head(w, 4, ['What the CEO wants', '2027'], 7); put(w, 5, ['Revenue growth', .1], 7); put(w, 6, ['EBITDA, share of revenue', .08], 7); fmt(w, 'H5:H6', '0%')
    for i, (n, a, d) in enumerate([('Revenue', 14389, 15000), ('Gross profit', 5872, 6150), ('Payroll', 2908, 3260), ('Marketing', 726, 860), ('Delivery', 694, 740), ('Rent', 480, 480), ('Software', 325, 392), ('Operating costs', '=SUM(@7:@11)', ''), ('EBITDA', '=@6-@12', '')]):
        r = 5 + i; f = isinstance(a, str); put(w, r, [n, a.replace('@', 'B') if f else a, None, a.replace('@', 'D') if f else d], f=N)
        if f or i < 2: total(w, r, 5)
    for c, f in [('C5', '=B5*(1+H5)'), ('C6', '=C5*B6/B5'), ('C13', '=C5*H6'), ('C12', '=C6-C13')]: ans(w, c, f); todo(w, f'{c}:{c}')
    for r in (5, 6, 12, 13): ans(w, f'E{r}', f'=D{r}-C{r}'); todo(w, f'E{r}:E{r}')
    w = b.sheet('Software', 'Software, built from zero', 'US dollars, thousands a year. Start at nothing, and let each line earn its place.', [28, 18, 14, 14, 48], 'A5'); head(w, 4, ['Subscription', 'People using it', 'Asked for', 'Approved', 'Why'])
    for i, (n, u, a, k, y) in enumerate(SOFT): put(w, 5 + i, [n, u, a, k if done else None, y], f=N); w.cell(5 + i, 5).alignment = Alignment(indent=1); w.cell(5 + i, 2).alignment = Alignment(horizontal='center')
    todo(w, 'D5:D14'); put(w, 15, ['Total', None, '=SUM(C5:C14)', '=SUM(D5:D14)'], f=N); total(w, 15, 5)
    w = b.sheet('Drivers', 'Drivers for 2027', 'Change a number here, and the whole budget moves', [36, 14, 22, 20, 50], 'A5'); head(w, 4, ['Driver', 'Value', 'Unit', 'Owner', 'Where it comes from'])
    D = [('Tents: volume growth', .03, P, 'a year', 'Head of sales', 'The market grew 3% in 2026'), ('Tents: price in 2026', 410, N, 'dollars each', 'Head of sales', 'December price list'), ('Tents: price rise', .04, P, 'once', 'Head of sales', 'To win back part of the lost margin'), ('Tents: price rise starts', dt.date(2027, 3, 1), MON, 'month', 'Head of sales', 'Before the season'), ('Tents: cost each', 283, N, 'dollars each', 'Buying', 'Supplier quote, December'),
        ('Packs: volume growth', .12, P, 'a year', 'Head of sales', 'December was a record month'), ('Packs: price in 2026', 130, N, 'dollars each', 'Head of sales', 'December price list'), ('Packs: price rise', .02, P, 'once', 'Head of sales', 'In line with inflation'), ('Packs: price rise starts', dt.date(2027, 3, 1), MON, 'month', 'Head of sales', 'Same day as tents'), ('Packs: cost each', 65, N, 'dollars each', 'Buying', 'Contract until 2028'),
        ('Repairs: volume growth', .05, P, 'a year', 'Repair lead', 'One more technician'), ('Repairs: price in 2026', 60, N, 'dollars each', 'Repair lead', 'Average job'), ('Repairs: price rise', 0, P, 'once', 'Repair lead', 'No change'), ('Repairs: price rise starts', dt.date(2027, 3, 1), MON, 'month', 'Repair lead', ''), ('Repairs: parts for each job', 24, N, 'dollars each', 'Repair lead', 'Average job'),
        ('Pay rise', .03, P, 'a year', 'HR', 'Agreed with the CEO'), ('Pay rise starts', dt.date(2027, 4, 1), MON, 'month', 'HR', ''), ('Employer taxes and benefits', .12, P, 'on top of salary', 'HR', '2026 average'), ('Marketing', .047 if done and agreed else .05, P, 'of revenue', 'Marketing', '2026 was 5.0%'), ('Orders: growth', .05, P, 'a year', 'Warehouse lead', 'Follows the units'), ('Delivery: fixed part', 20000, N, 'dollars a month', 'Warehouse lead', 'Contract'), ('Delivery: each order', 12, N, 'dollars', 'Warehouse lead', 'High-low method, 2026'), ('Rent now', 40000, N, 'dollars a month', 'Office', 'Lease'), ('Rent from July', 42000, N, 'dollars a month', 'Office', 'Lease, clause on indexation'), ('Software', '=Software!D15*1000' if done else 268000, N, 'dollars a year', 'IT', 'Built from zero, Software sheet'), ('EBITDA target', 1000000, N, 'dollars a year', 'CEO and CFO', 'Agreed after the first review')]
    for i, (n, v, f, u, o, y) in enumerate(D): put(w, 5 + i, [n, v, u, o, y]); w.cell(5 + i, 2).number_format = f; w.cell(5 + i, 3).alignment = Alignment(indent=1); w.cell(5 + i, 2).font = Font(color=INK if isinstance(v, str) else BLUE)
    W12 = [9.5] * 12 + [11]
    w = b.sheet('Revenue', 'Revenue and product cost', 'Units, then dollars each, then thousands', [28] + W12, 'B5'); monthly(w, 4, ['Line'])
    u = [[round(v / p) for v in X.year(a)] for a, p in ((4000, 410), (4010, 130), (4020, 60))]; sec(w, 5, 'Units sold in 2026')
    for i, n in enumerate(['Tents', 'Packs', 'Repairs']):
        d0 = 5 + 5 * i; own = done or i > 0
        row(w, 6 + i, n, u[i]); row(w, 10 + i, n, f'=ROUND(@{6+i}*(1+Drivers!$B${d0}),0)', done=own, cream=i == 0); row(w, 14 + i, n, f'=Drivers!$B${d0+1}*(1+IF(@$4>=Drivers!$B${d0+3},Drivers!$B${d0+2},0))', done=own, cream=i == 0, tot=None, fm='#,##0.00;-#,##0.00;-')
        row(w, 18 + i, n, f'=@{10+i}*@{14+i}/1000', done=own, cream=i == 0); row(w, 23 + i, n, f'=@{10+i}*Drivers!$B${d0+4}/1000', done=own, cream=i == 0)
    for r, t in ((9, 'Units in 2027'), (13, 'Price each, dollars'), (17, 'Revenue, thousands'), (22, 'Product cost, thousands')): sec(w, r, t)
    row(w, 21, 'Revenue', '=SUM(@18:@20)'); row(w, 26, 'Product cost', '=SUM(@23:@25)'); row(w, 27, 'Gross profit', '=@21-@26'); row(w, 28, 'Gross margin', '=IF(@21=0,0,@27/@21)', fm=P, tot=None); w['N28'] = '=IF(N21=0,0,N27/N21)'; w['N28'].number_format = P
    for r in (21, 26, 27): total(w, r, 14)
    w = b.sheet('People', 'People and payroll', 'US dollars, thousands. Salaries are in dollars a year.', [26, 12, 9, 11, 11] + W12, 'F5'); monthly(w, 4, ['Role', 'Team', 'People', 'Salary', 'Start'])
    final = {'NEW Marketing analyst': 5, 'NEW IT support': 9} if done and agreed else {}
    for i, (n, t, q, s, m) in enumerate(ROLES):
        r = 5 + i; put(w, r, [n, t, q, s, dt.date(2027, final.get(n, m), 1) if m else dt.date(2026, 1, 1)]); w.cell(r, 4).number_format = N; w.cell(r, 5).number_format = MON
        row(w, r, None, f'=IF($E{r}<=@$4,$C{r}*$D{r}/12*(1+Drivers!$B$22)*(1+IF(@$4>=Drivers!$B$21,Drivers!$B$20,0))/1000,0)', 6, K1, done, cream=True)
    row(w, 21, 'Payroll', '=SUM(@5:@20)', 6); total(w, 21, 18); row(w, 22, 'People in the company', '=SUMIFS($C$5:$C$20,$E$5:$E$20,"<="&@$4)', 6, tot=None)
    w = b.sheet('Costs', 'Costs that are not people', 'US dollars, thousands', [28] + W12, 'B5'); monthly(w, 4, ['Line']); row(w, 5, 'Orders in 2026', X.orders); row(w, 6, 'Orders in 2027', '=ROUND(@5*(1+Drivers!$B$24),0)')
    row(w, 8, 'Marketing', '=Revenue!@21*Drivers!$B$23', done=done, cream=True); row(w, 9, 'Delivery', '=(Drivers!$B$25+Drivers!$B$26*@6)/1000', done=done, cream=True); row(w, 10, 'Rent', '=IF(MONTH(@$4)>=7,Drivers!$B$28,Drivers!$B$27)/1000', done=done, cream=True); row(w, 11, 'Software', '=Drivers!$B$29/12/1000', done=done, cream=True); row(w, 12, 'Total', '=SUM(@8:@11)'); total(w, 12, 14)
    w = b.sheet('Capex', 'What we buy, and what it costs each month', 'US dollars, thousands. Cost is in dollars.', [28, 11, 11, 9] + W12, 'E5'); monthly(w, 4, ['Item', 'Cost', 'Bought', 'Life, years'])
    for i, (n, c, m, l) in enumerate([('New website', 90000, 2, 3), ('Packing machine', 180000, 4, 5), ('Delivery van', 60000, 7, 4)]): r = 5 + i; put(w, r, [n, c, dt.date(2027, m, 1), l]); w.cell(r, 2).number_format = N; w.cell(r, 3).number_format = MON; row(w, r, None, f'=IF(AND(@$4>=$C{r},@$4<EDATE($C{r},$D{r}*12)),$B{r}/($D{r}*12),0)/1000', 5, D2, done, cream=True)
    row(w, 8, 'Equipment we already own', [15] * 12, 5, D2); row(w, 9, 'Depreciation', '=SUM(@5:@8)', 5, D2); total(w, 9, 17); row(w, 11, 'Cash we pay', '=SUMIFS($B$5:$B$7,$C$5:$C$7,@$4)/1000', 5); total(w, 11, 17)
    w = b.sheet('Budget', 'Budget 2027', 'US dollars, thousands. Income is plus, costs are minus.', [24] + W12 + [11, 10], 'B5'); monthly(w, 4, ['Line'], ['2026', 'Change'])
    A = [('Tents', '=Revenue!@18', 8734), ('Packs', '=Revenue!@19', 4635), ('Repairs', '=Revenue!@20', 1020), ('Revenue', '=SUM(@5:@7)', 0), ('Product cost', '=-Revenue!@26', -8517), ('Gross profit', '=@8+@9', 0), ('Payroll', '=-People!%21', -2908), ('Marketing', '=-Costs!@8', -726), ('Delivery', '=-Costs!@9', -694), ('Rent', '=-Costs!@10', -480), ('Software', '=-Costs!@11', -325), ('Operating costs', '=SUM(@11:@15)', 0), ('EBITDA', '=@10+@16', 0), ('Depreciation', '=-Capex!~9', -180), ('Operating profit', '=@17+@18', 0)]
    for i, (n, f, a) in enumerate(A):
        r = 5 + i; row(w, r, n, [f.replace('@', L(2 + j)).replace('%', L(6 + j)).replace('~', L(5 + j)) for j in range(12)]); w[f'O{r}'] = a or f.replace('@', 'O'); w[f'O{r}'].number_format = N; w[f'P{r}'] = f'=IF(O{r}=0,0,N{r}/O{r}-1)'; w[f'P{r}'].number_format = P
        if not a: total(w, r, 16)
    w = b.sheet('Review', 'Budget review', 'US dollars, thousands', [30, 14, 14, 54, 16], None); put(w, 4, ['EBITDA in the budget', '=Budget!N17']); put(w, 5, ['Target', '=Drivers!B30/1000']); put(w, 6, ['Gap', '=B4-B5']); fmt(w, 'B4:B6', K1); total(w, 6, 2)
    head(w, 8, ['Version', 'EBITDA', 'Change', 'What we changed', 'Who agreed'])
    V = [('Version 1', 'First full budget', 'Everyone'), ('Version 2', 'Marketing from 5.0% to 4.7% of revenue', 'Marketing'), ('Version 3', 'IT support starts in September, not March', 'IT'), ('Version 4', 'Marketing analyst starts in May, not February', 'Head of sales')]
    for i, (n, c, o) in enumerate(V):
        r = 9 + i; put(w, r, [n, None, None, c if done and agreed or i == 0 else None, o if done and agreed or i == 0 else None]); (w.__setitem__(f'B{r}', VERSIONS[i]) if done and agreed else None); w[f'C{r}'] = f'=IF(OR(B{r}="",B{r-1}=""),"",B{r}-B{r-1})' if i else None; w[f'D{r}'].alignment = Alignment(indent=1)
    todo(w, 'B9:B12', K1); fmt(w, 'C9:C12', K1); todo(w, 'D10:E12', 'General'); head(w, 15, ['Check', 'Difference', 'Result'])
    for i, (n, f) in enumerate([('Twelve months add up to the year', '=ROUND(SUM(Budget!B8:M8)-SUM(Budget!B11:M15)*-1+SUM(Budget!B9:M9)-Budget!N17,1)'), ('Payroll matches the people sheet', '=ROUND(Budget!N11+People!R21,1)'), ('Every driver has an owner', '=COUNTBLANK(Drivers!D5:D30)')]): r = 16 + i; put(w, r, [n, f, f'=IF(B{r}=0,"OK","CHECK")']); w[f'B{r}'].number_format = '#,##0.0'; w[f'C{r}'].alignment = Alignment(horizontal='center')
    w.conditional_formatting.add('C16:C18', FormulaRule(formula=['C16="CHECK"'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))); w.conditional_formatting.add('C16:C18', FormulaRule(formula=['C16="OK"'], font=Font(color='1B6B3A', bold=True), fill=fill('DDF3E4')))
    b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-budget-2027.xlsx', False); make(f'{o}/pellwick-budget-2027-version-1.xlsx', True, False); make(f'{o}/pellwick-budget-2027-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-budget-2027-finished.xlsx')
