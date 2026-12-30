# Builds the Monthly Management Pack with AI files. Run: python aipack.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
A = [(1000, 'Bank', 8900, None, 'Balance sheet'), (1100, 'Members and companies owe us', 6200, 2100, 'Balance sheet'), (1200, 'Shop stock', 4000, -1500, 'Balance sheet'), (1500, 'Equipment', 21000, 0, 'Balance sheet'), (1510, 'Depreciation so far', -14000, -14000, 'Balance sheet'), (2000, 'We owe suppliers', -3200, 4700, 'Balance sheet'), (2500, 'Loan', 5000, 5000, 'Balance sheet'),
     (4000, 'Memberships', -186400, -184900, 'Memberships'), (4010, 'Day passes', -14200, -11800, 'Other sales'), (4020, 'Personal training', -38900, -33200, 'Personal training'), (4030, 'Shop', -9600, -13900, 'Other sales'), (4040, 'Refunds to members', 3100, 2900, 'Memberships'), (4045, 'Corporate contracts', -12500, -13000, 'Companies'),
     (5000, 'Trainers, paid by the hour', 27300, 23900, 'Direct costs'), (5010, 'Goods for the shop', 5400, 7700, 'Direct costs'), (5020, 'Card fees', 4200, 4300, 'Direct costs'), (6000, 'Salaries', 71500, 72100, 'People'), (6010, 'Social costs', 12800, 12900, 'People'), (6100, 'Rent', 42000, 42000, 'Rooms'), (6110, 'Energy', 11900, 13400, 'Rooms'), (6120, 'Cleaning', 6700, 6700, 'Rooms'), (6200, 'Marketing', 9800, 12600, 'Marketing'), (6300, 'Software', 4100, 4100, 'Technology'), (6310, 'Phones', 900, 900, 'Technology'), (6315, 'App for members', 2400, 2400, 'Technology'), (6400, 'Repairs', 7900, 4300, 'Equipment'), (6405, 'Treadmills, lease', 3900, 3900, 'Equipment'), (6410, 'Water damage, Station Road', None, 5200, 'Rooms'), (6500, 'Insurance', 2600, 2600, 'Insurance'), (7000, 'Depreciation', 14000, 14000, 'Below EBITDA'), (7100, 'Interest', 3200, 3100, 'Below EBITDA')]
A[0] = (1000, 'Bank', 8900, -sum(x[3] or 0 for x in A), 'Balance sheet'); assert sum(x[2] or 0 for x in A) == 0 and sum(x[3] for x in A) == 0
NEW = (4045, 6315, 6405)
PL = [('Memberships', 190000, 181100), ('Personal training', 36000, 37600), ('Companies', 8000, 9500), ('Other sales', 24000, 24700), ('Sales',), ('Direct costs', 35000, 35800), ('Gross profit',), ('People', 84000, 83600), ('Rooms', 56000, 56400), ('Marketing', 10000, 9100), ('Technology', 5500, 7300), ('Equipment', 8000, 7200), ('Insurance', 2600, 2600), ('EBITDA',)]
M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov']; NEWM = [310, 250, 220, 190, 160, 140, 150, 170, 270, 215, 168]; LEFT = [190, 180, 170, 170, 190, 200, 210, 200, 190, 175, 233]
READ = [('Ines, owner', 'Do we open gym number five next year?', '5 minutes, on her phone'), ('Marc, head of the gyms', 'Which gym needs help this month?', '15 minutes, on paper'), ('Lena, the bank', 'Can they pay the loan back?', '10 minutes, once a quarter')]
NOTE = ['3 November: email to all members, the price goes up by 3 dollars on 1 January', 'Energy: new contract since October, 15% more expensive. We didn’t plan it', 'Treadmills: 20 machines on a lease since November, 36 months', 'Companies: we signed Harbour Logistics, 90 employees', 'Repairs: the sauna at Station Road, 4,600. One time', 'We don’t ask people why they leave']
PACK = [('1 Summary', 'EBITDA was 45,100 dollars', 45100, "='P&L'!B18"), ('1 Summary', '5.8% of our members left', .058, '=Members!E15'), ('2 Profit', 'Sales were 258,500', 258500, "='P&L'!B9"), ('2 Profit', 'EBITDA was 11,800 below budget', 11800, "=-'P&L'!D18"), ('3 Members', 'We have 4,020 members', 4020, '=Members!D15'), ('3 Members', '233 people left', 233, '=Members!C15'), ('4 Costs', 'Rooms were 4,600 over budget', 4600, "=-'P&L'!D13"), ('4 Costs', 'People cost 36% of sales', .36, "='P&L'!B12/'P&L'!B9"), ('5 Next', 'The new price brings 11,900 more a month', 11900, '=Members!D15*3')]
def pl(w, src, col, done, cols, r0=5, a='A', budget=True):
    names = [x[0] for x in PL]
    for i, x in enumerate(PL):
        r = r0 + i; w[f'{a}{r}'] = x[0]; sg = '-' if i < 4 else ''
        if len(x) > 1: w[f'{cols[0]}{r}'] = f"={sg}SUMIF({src}!$E$5:$E$40,{a}{r},{src}!${col}$5:${col}$40)"
        F = {'Sales': f'=SUM(#{r0}:#{r0+3})', 'Gross profit': f'=#{r0+4}-#{r0+5}', 'EBITDA': f'=#{r0+6}-SUM(#{r0+7}:#{r0+12})'}
        if budget and len(x) > 1: w[f'{cols[1]}{r}'] = x[1]; w[f'{cols[3]}{r}'] = x[2]
        if len(x) == 1:
            for c in ([cols[0], cols[1], cols[3]] if budget else [cols[0]]): w[f'{c}{r}'] = F[x[0]].replace('#', c)
        if budget: good = i < 5 or x[0] in ('Gross profit', 'EBITDA'); w[f'{cols[2]}{r}'] = f'={cols[0]}{r}-{cols[1]}{r}' if good else f'={cols[1]}{r}-{cols[0]}{r}'
def make(path, done):
    b = Book('Harrow Street Gyms: management pack, November 2026', 'A made-up company with four gyms for the Marginova finance courses. No real company data.', [('Readers', 'Lesson 1: who reads the pack, and what do they decide?'), ('TB', 'Lesson 2: the export from the accounting system (trial balance)'), ('P&L', 'Lesson 2: the profit page. It fills itself'), ('Members', 'Lesson 3: who came, and who left'), ('Notes', 'What happened in November'), ('Pack check', 'Lesson 4: every number in the pack against the file'), ('December', 'Lesson 5: the next month, with three checks'), ('Instructions', 'Lesson 5: what the AI has to know every month')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; mid = lambda w, r, cs: [w[f'{c}{r}'].__setattr__('alignment', Alignment(horizontal='center')) for c in cs]
    w = b.sheet('Readers', 'Who reads it, and what do they decide?', 'Start here, not with the numbers', [24, 44, 30], 'A5'); head(w, 4, ['Who', 'What do they decide?', 'How much time?'])
    for i, x in enumerate(READ): put(w, 5 + i, x)
    w = b.sheet('TB', 'Trial balance: November 2026', 'US dollars, movement in the month. A minus is a credit, for example sales', [10, 32, 14, 5, 20, 5, 30, 13], 'A5'); head(w, 4, ['Account', 'Name', 'November']); head(w, 4, ['Line in the pack'], 5); r = 5
    for n, t, v, _, l in A:
        if v is None: continue
        put(w, r, [n, t, v]); w[f'A{r}'].number_format = '0'; w[f'A{r}'].alignment = Alignment(horizontal='left'); w[f'C{r}'].number_format = N
        if done or n not in NEW: w[f'E{r}'] = l
        if n in NEW: todo(w, f'E{r}:E{r}', 'General')
        r += 1
    last = r - 1; head(w, 4, ['Check', ''], 7)
    for q, (t, f) in enumerate([('The export adds up to', f'=SUM(C5:C{last})'), ('Accounts without a line', f'=COUNTA(A5:A{last})-COUNTA(E5:E{last})'), ('Profit in the export', f'=-SUMIF(A5:A{last},">=4000",C5:C{last})'), ('EBITDA in the pack', "='P&L'!B18"), ('Depreciation and interest', f'=SUMIF(E5:E{last},"Below EBITDA",C5:C{last})'), ('Difference', '=H7-H8+H9')], 5): w[f'G{q}'] = t; ans(w, f'H{q}', f)
    todo(w, 'H5:H10', '#,##0;(#,##0);0')
    w = b.sheet('P&L', 'Harrow Street Gyms: profit in November 2026', 'US dollars. Worse than budget is in brackets', [24, 13, 13, 15, 13], 'B5'); head(w, 4, ['Line', 'November', 'Budget', 'Better (worse)', 'October']); pl(w, 'TB', 'C', done, 'BCDE')
    for r in (9, 11, 18): total(w, r, 5)
    fmt(w, 'B5:E18', N); w['A20'] = 'EBITDA, in % of sales'
    for c in 'BCE': w[f'{c}20'] = f'={c}18/{c}9'
    fmt(w, 'B20:E20', P)
    w = b.sheet('Members', 'Who came, and who left?', 'All four gyms, 2026. 3,820 members on 1 January', [12, 12, 12, 16, 16, 4, 14], 'A5'); head(w, 4, ['Month', 'New', 'Left', 'At the end', 'Left, in %'])
    for i, m in enumerate(M): r = 5 + i; put(w, r, [m, NEWM[i], LEFT[i]]); w[f'D{r}'] = f'=3820+B5-C5' if i == 0 else f'=D{r-1}+B{r}-C{r}'; ans(w, f'E{r}', f'=C{r}/3820' if i == 0 else f'=C{r}/D{r-1}'); fmt(w, f'B{r}:D{r}', N)
    todo(w, 'E5:E15', P)
    w = b.sheet('Notes', 'What happened in November?', 'From the meeting on 2 December', [100], None)
    for i, t in enumerate(NOTE): w[f'A{4+i}'] = t
    w = b.sheet('Pack check', 'Every number, one more time', 'The first version of the pack against the file', [14, 42, 14, 14, 10], 'A5'); head(w, 4, ['Page', 'The pack says', 'Number', 'In the file', 'Same?'])
    for i, (p, t, v, f) in enumerate(PACK):
        r = 5 + i; put(w, r, [p, t, v]); ans(w, f'D{r}', f); ans(w, f'E{r}', f'=IF(ABS(C{r}-D{r})<=IF(C{r}<1,0.0005,IF(C{r}=11900,50,0.5)),"Yes","No")'); fm = P if v < 1 else N; w[f'C{r}'].number_format = fm; todo(w, f'D{r}:D{r}', fm); mid(w, r, 'E')
    todo(w, 'E5:E13', 'General')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('E5:E13', FormulaRule(formula=[f'E5="{t}"'], **k))
    w = b.sheet('December', 'December 2026: the same work, one month later', 'US dollars. Paste the export on the left. The lines come from November', [10, 32, 14, 5, 20, 5, 28, 14], 'A5'); head(w, 4, ['Account', 'Name', 'December']); head(w, 4, ['Line in the pack'], 5); r = 5
    for n, t, _, v, l in A:
        put(w, r, [n, t, v]); w[f'A{r}'].number_format = '0'; w[f'A{r}'].alignment = Alignment(horizontal='left'); w[f'C{r}'].number_format = N; w[f'E{r}'] = f'=IFERROR(VLOOKUP(A{r},TB!$A$5:$E$34,5,FALSE),"New")'; r += 1
    lastd = r - 1; w.conditional_formatting.add(f'E5:E{lastd}', FormulaRule(formula=['E5="New"'], **RED)); head(w, 4, ['Three checks', ''], 7)
    for q, (t, f) in enumerate([('1. The export adds up to', f'=SUM(C5:C{lastd})'), ('2. Accounts without a line', f'=COUNTIF(E5:E{lastd},"New")'), ('3. Dollars without a line', f'=SUMIF(E5:E{lastd},"New",C5:C{lastd})')], 5): w[f'G{q}'] = t; ans(w, f'H{q}', f)
    todo(w, 'H5:H7', '#,##0;(#,##0);0'); head(w, 9, ['Line', 'December'], 7); pl(w, 'December', 'C', done, ['H'], 10, 'G', False)
    for r in (14, 16, 23): total(w, r, 2, 7)
    fmt(w, 'H10:H23', N)
    w = b.sheet('Instructions', 'What the AI has to know every month', 'Put this into a Claude project, or on top of your prompt', [100], None)
    for i, t in enumerate(INS): w[f'A{4+i}'] = t; w[f'A{4+i}'].alignment = Alignment(wrap_text=True, vertical='top')
    b.save(path)
INS = ['You help me build the monthly pack of Harrow Street Gyms. Five pages, one question each.', 'First do three checks: the export adds up to zero, every account has a line, and the opening balance of members is last month’s end.', 'If one check fails, stop. Tell me what’s wrong and in which row. Don’t build a page, and don’t guess.', 'Better or worse is always for the profit. Worse goes in brackets.', 'A line needs a comment if it is at least 2,000 dollars and at least 5% away from the budget.', 'Reasons come only from the sheet Notes. If there’s no reason there, write a question and who can answer it.', 'Every page starts with one sentence that says what happened, not what the page is about.', 'The same number is the same on every page. Round only on page 1.']
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/harrow-street.xlsx', False); make(f'{o}/harrow-street-finished.xlsx', True); show(f'{o}/harrow-street-finished.xlsx')
