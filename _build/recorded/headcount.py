# Builds the Headcount and Payroll files. Run: python headcount.py OUTDIR
import sys, random, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); C = lambda i: L(i)
TEAMS = [('Technicians', 14, 52000), ('Office', 10, 45000), ('Sales', 5, 58000), ('Management', 4, 96667)]
def people():
    random.seed(3); out = []; k = 1
    for t, n, avg in TEAMS:
        d = [random.randint(-6, 6) * 500 for _ in range(n - 1)]; d.append(-sum(d)); random.shuffle(d)
        for i in range(n): out.append([f'P{k:03d}', t, avg * n - sum(round(avg + x) for x in d[:-1]) if i == n - 1 else round(avg + d[i]), dt.date(random.randint(2018, 2025), random.randint(1, 12), 1), None]); k += 1
    out[4][4] = dt.date(2027, 6, 30); out[19][4] = dt.date(2027, 8, 31); return out
ROLES = [('Technician', 'Technicians', 52000, 1), ('Technician', 'Technicians', 52000, 1), ('Sales manager', 'Sales', 62000, 1), ('Office assistant', 'Office', 42000, 4), ('Finance analyst', 'Office', 55000, 7), ('Team lead', 'Management', 78000, 9)]
GAP = [40, 60, 150, 230, 260, 250, 180, 160, 240, 230, 120, 60]
def make(path, done):
    b = Book('Halden Home Services: headcount and payroll plan 2027', 'A made-up repair company for the Marginova finance courses. No real company data, and no real people.', [('Full cost', 'What one technician really costs'), ('People', '33 people, one row each, and their salary for each month'), ('Hiring', 'Six open roles, on time and in real life'), ('Plan', 'Payroll for 2027, month by month'), ('Hire or not', 'One new technician, two, or none?'), ('Actual', 'January to March: plan against actual')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Full cost', 'What does one technician cost?', 'US dollars a year', [44, 14, 14, 4, 40, 14], 'A5'); head(w, 4, ['Cost', 'Rate', 'A year'])
    for r, (n, q, f) in enumerate([('Salary', None, 52000), ('Employer taxes', .10, '=B6*$C$5'), ('Pension', .04, '=B7*$C$5'), ('Health plan', None, 4800), ('Van, tools and phone', None, 6900)], 5): put(w, r, [n, q, None]); ans(w, f'C{r}', f) if q else w.__setitem__(f'C{r}', f); (w[f'B{r}'].__setattr__('number_format', '0%'))
    w['A10'] = 'Every year'; ans(w, 'C10', '=SUM(C5:C9)'); w['A11'] = 'Hiring agency, first year only'; w['B11'] = .15; w['B11'].number_format = '0%'; ans(w, 'C11', '=B11*C5'); w['A12'] = 'First weeks of training'; w['C12'] = 1500; w['A13'] = 'First year'; ans(w, 'C13', '=C10+C11+C12'); w['A15'] = 'First year, compared with the salary'; ans(w, 'C15', '=C13/C5')
    fmt(w, 'C5:C13', N); [todo(w, f'{x}:{x}') for x in ('C6', 'C7', 'C11')]; total(w, 10, 3); total(w, 13, 3); todo(w, 'C10:C10'); todo(w, 'C13:C13'); todo(w, 'C15:C15', '0.00'); head(w, 4, ['Hours that customers pay for', 'Hours'], 5)
    for r, (n, v) in enumerate([('52 weeks of 40 hours', 2080), ('Vacation', -120), ('Public holidays', -80), ('Sick days', -40), ('Training and meetings', -40)], 5): put(w, r, [n, v], 5)
    w['E10'] = 'Hours at work'; ans(w, 'F10', '=SUM(F5:F9)'); w['E11'] = 'Share with a customer, the rest is driving'; w['F11'] = .75; w['E12'] = 'Hours that customers pay for'; ans(w, 'F12', '=F10*F11'); w['E13'] = 'Real cost of one hour'; ans(w, 'F13', '=C10/F12'); w['E14'] = 'Salary divided by 2,080 hours'; ans(w, 'F14', '=C5/F5'); w['E15'] = 'What we charge for one hour'; w['F15'] = 78
    fmt(w, 'F5:F9', '#,##0;-#,##0'); fmt(w, 'F11:F11', '0%'); todo(w, 'F10:F10'); todo(w, 'F12:F12'); todo(w, 'F13:F14', D2); fmt(w, 'F15:F15', D2)
    M = people(); e = 4 + len(M); MF = lambda s, st, en, c, r: f'=IF(AND(${st}{r}<=EOMONTH({c}$4,0),OR(${en}{r}="",${en}{r}>={c}$4)),${s}{r}/12,0)'
    w = b.sheet('People', 'Who works here, and when?', 'Salaries a year, US dollars. A blank end date means that the person stays', [9, 14, 11, 13, 13] + [9] * 12, 'F5'); head(w, 4, ['Person', 'Team', 'Salary', 'Start', 'End'] + [dt.date(2027, m, 1) for m in range(1, 13)]); fmt(w, 'F4:Q4', 'mmm')
    for i, x in enumerate(M):
        r = 5 + i; put(w, r, x); w[f'C{r}'].number_format = N; w[f'D{r}'].number_format = DT; w[f'E{r}'].number_format = DT
        for c in range(6, 18): ans(w, f'{C(c)}{r}', MF('C', 'D', 'E', C(c), r))
    todo(w, f'F5:Q{e}')
    w = b.sheet('Hiring', 'Six open roles', 'Everybody plans the first of January. Real life takes longer', [18, 14, 11, 14, 16, 16, 16, 16] + [9] * 12, 'A5'); head(w, 4, ['Role', 'Team', 'Salary', 'Planned start', 'Realistic start', 'Cost if on time', 'Realistic cost', 'Not spent'] + [dt.date(2027, m, 1) for m in range(1, 13)]); fmt(w, 'I4:T4', 'mmm')
    for i, (n, t, s, m) in enumerate(ROLES):
        r = 5 + i; put(w, r, [n, t, s, dt.date(2027, m, 1)]); w[f'C{r}'].number_format = N; ans(w, f'E{r}', f'=EDATE(D{r},$C$14)'); ans(w, f'F{r}', f'=C{r}/12*(13-MONTH(D{r}))*(1+$C$15)'); ans(w, f'G{r}', f'=MAX(0,F{r}-C{r}/12*$C$14*(1+$C$15))'); ans(w, f'H{r}', f'=F{r}-G{r}')
        for c in range(9, 21): w[f'{C(c)}{r}'] = f'=IF($E{r}="",0,IF($E{r}<=EOMONTH({C(c)}$4,0),$C{r}/12,0))'
    fmt(w, 'D5:E10', DT); w['A11'] = 'All six'
    for c in 'FGH': ans(w, f'{c}11', f'=SUM({c}5:{c}10)')
    total(w, 11, 20); todo(w, 'E5:E10', DT); todo(w, 'F5:H11'); fmt(w, 'I5:T10', N); w['A14'] = 'Months to hire, last year'; w['C14'] = 3; w['A15'] = 'Taxes, pension and health'; w['C15'] = .2; w['C15'].number_format = '0%'
    w = b.sheet('Plan', 'Payroll plan 2027', 'US dollars', [30] + [10] * 12 + [12], 'B5'); head(w, 4, ['Month'] + [dt.date(2027, m, 1) for m in range(1, 13)] + ['Year']); fmt(w, 'B4:M4', 'mmm')
    for r, n in enumerate(['Salaries, people today', 'Raise', 'Salaries, new people', 'Taxes, pension and health', 'Payroll', 'People'], 5): w.cell(r, 1, n)
    for i in range(12):
        c, p, h = C(2 + i), C(6 + i), C(9 + i); ans(w, f'{c}5', f'=SUM(People!{p}5:{p}{e})'); ans(w, f'{c}6', f'=IF({c}$4>=$B$14,{c}5*$B$13,0)'); ans(w, f'{c}7', f'=SUM(Hiring!{h}5:{h}10)'); ans(w, f'{c}8', f'=SUM({c}5:{c}7)*$B$15'); ans(w, f'{c}9', f'=SUM({c}5:{c}8)'); ans(w, f'{c}10', f'=COUNTIF(People!{p}5:{p}{e},">0")+COUNTIF(Hiring!{h}5:{h}10,">0")')
    for r in range(5, 10): ans(w, f'N{r}', f'=SUM(B{r}:M{r})')
    total(w, 9, 14); todo(w, 'B5:N9'); todo(w, 'B10:M10', '0'); head(w, 12, ['We assume', '']); put(w, 13, ['Raise', .03]); put(w, 14, ['From', dt.date(2027, 4, 1)]); put(w, 15, ['Taxes, pension and health', .2]); w['B13'].number_format = '0%'; w['B14'].number_format = 'd mmm yy'; w['B15'].number_format = '0%'
    w = b.sheet('Hire or not', 'One, two, or nobody?', 'Hours of work that our 14 technicians can’t do', [30, 13, 13, 13, 13, 4, 36, 14], 'A5'); head(w, 4, ['Month', 'Hours missing', '1 new person does', '2 new people do', '3 new people do'])
    for i in range(12):
        r = 5 + i; w.cell(r, 1, dt.date(2027, i + 1, 1)).number_format = 'mmmm'; w[f'A{r}'].alignment = Alignment(horizontal='left'); w[f'B{r}'] = GAP[i]
        for k, c in enumerate('CDE', 1): ans(w, f'{c}{r}', f'=MIN($B{r},$H$5*{k})')
    w['A17'] = 'Year'; w['A18'] = 'Hours for a contractor'; w['A19'] = 'Cost of new people, every year'; w['A20'] = 'Cost of contractors'; w['A21'] = 'Total cost'
    for k, c in enumerate('BCDE'): ans(w, f'{c}17', f'=SUM({c}5:{c}16)'); ans(w, f'{c}18', '=B17' if k == 0 else f'=$B17-{c}17'); ans(w, f'{c}19', f"={k}*'Full cost'!$C$10"); ans(w, f'{c}20', f'={c}18*$H$6'); ans(w, f'{c}21', f'={c}19+{c}20')
    fmt(w, 'B5:B16', N); todo(w, 'C5:E16'); todo(w, 'B17:E20'); total(w, 21, 5); todo(w, 'B21:E21'); head(w, 4, ['We know', 'Number'], 7); put(w, 5, ['Hours a month, one technician', 112.5], 7); put(w, 6, ['Contractor, dollars an hour', 68], 7); w['H5'].number_format = '0.0'; w['B22'], w['C22'], w['D22'], w['E22'] = 'Nobody', '1 person', '2 people', '3 people'; [setattr(w[f'{c}22'], 'alignment', Alignment(horizontal='right')) for c in 'BCDE']
    w.conditional_formatting.add('B21:E21', FormulaRule(formula=['AND(B21<>"",B21=MIN($B$21:$E$21))'], **GRN))
    w = b.sheet('Actual', 'January to March: plan against actual', 'Cost for each person is for three months, with taxes, pension and health. US dollars', [16, 10, 14, 10, 14, 13, 13, 14, 16, 16], 'A5'); head(w, 4, ['Team', 'People, plan', 'Cost each, plan', 'People, actual', 'Cost each, actual', 'Plan', 'Actual', 'Over (under)', 'Because of people', 'Because of pay'])
    for i, x in enumerate([('Technicians', 16, 15600, 14, 17700), ('Office', 10, 13500, 10, 13650), ('Sales', 6, 17400, 5, 17600), ('Management', 4, 29000, 4, 29000)]):
        r = 5 + i; put(w, r, x); w[f'F{r}'] = f'=B{r}*C{r}'; w[f'G{r}'] = f'=D{r}*E{r}'; ans(w, f'H{r}', f'=G{r}-F{r}'); ans(w, f'I{r}', f'=(D{r}-B{r})*C{r}'); ans(w, f'J{r}', f'=(E{r}-C{r})*D{r}')
    w['A9'] = 'All'; w['B9'] = '=SUM(B5:B8)'; w['D9'] = '=SUM(D5:D8)'; w['F9'] = '=SUM(F5:F8)'; w['G9'] = '=SUM(G5:G8)'
    for c in 'HIJ': ans(w, f'{c}9', f'=SUM({c}5:{c}8)')
    fmt(w, 'B5:G9', N); total(w, 9, 10); todo(w, 'H5:J9'); head(w, 12, ['For the owner', '']); w.merge_cells('B13:J13'); w.merge_cells('B14:J14'); w.merge_cells('B15:J15')
    for r, (n, t) in enumerate([('What we see', 'Payroll is $17k under plan. But we haven’t saved anything.'), ('Why', 'Three roles are still open. That’s $49k less. Overtime and higher pay cost us $32k more.'), ('What we ask', 'Hire one technician now, and use contractors for the busy months. Don’t open the second role.')], 13): w[f'A{r}'] = n; w[f'A{r}'].font = Font(bold=True); ans(w, f'B{r}', t); w[f'B{r}'].fill = fill(TODO); w.row_dimensions[r].height = 22; w[f'A{r}'].alignment = Alignment(vertical='center'); w[f'B{r}'].alignment = Alignment(vertical='center')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/halden-headcount.xlsx', False); make(f'{o}/halden-headcount-finished.xlsx', True); show(f'{o}/halden-headcount-finished.xlsx')
