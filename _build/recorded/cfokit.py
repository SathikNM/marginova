# Builds the fractional CFO files. Run: python cfokit.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE3A1'))
CL = [('Birch Dental', 3200, 21, 24, 5), ('Copperline Bikes', 4500, 30, 47, 8), ('Dana’s Kitchen', 2400, 16, 15, 4), ('Eastgate Labs', 6000, 40, 38, 6), ('Fable Studio', 2800, 18, 33, 5), ('Greenway Farms', 3800, 26, 25, 7), ('Harlow Legal', 3500, 22, 20, 5)]
def make(path, done):
    b = Book('One desk, seven clients', 'Made-up clients for the Marginova finance courses. No real company data.', [('Clients', 'What each client pays, and the hours it takes'), ('Calendar', 'Every month end on one page'), ('Health', 'How is each client doing?'), ('Mapping', 'Seven different account lists, one report'), ('Scope', 'What we agreed, and what we really do')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Clients', 'Which clients pay for our time?', 'US dollars, one month', [26, 13, 13, 13, 15, 15, 14], 'B5'); head(w, 4, ['Client', 'Fee', 'Hours, planned', 'Hours, real', 'For each hour, planned', 'For each hour, real', 'Status'])
    for r, x in enumerate(CL, 5): put(w, r, x[:4]); ans(w, f'E{r}', f'=B{r}/C{r}'); ans(w, f'F{r}', f'=B{r}/D{r}'); ans(w, f'G{r}', f'=IF(F{r}>=$B$15,"OK",IF(F{r}>=$B$14,"Watch","Talk"))'); w[f'G{r}'].alignment = Alignment(horizontal='center')
    w['A12'] = 'All'; [ans(w, f'{c}12', f'=SUM({c}5:{c}11)') for c in 'BCD']; ans(w, 'E12', '=B12/C12'); ans(w, 'F12', '=B12/D12'); total(w, 12, 7); fmt(w, 'B5:B12', N); todo(w, 'E5:F12', '0'); todo(w, 'G5:G11', 'General'); w['A14'] = 'One hour costs us'; w['B14'] = 100; w['A15'] = 'One hour should bring'; w['B15'] = 140; w['A16'] = 'Profit this month'; ans(w, 'B16', '=B12-D12*B14'); w['A17'] = 'With the planned hours'; ans(w, 'B17', '=B12-C12*B14'); todo(w, 'B16:B17'); [w.conditional_formatting.add('G5:G11', FormulaRule(formula=[f'G5="{t}"'], **k)) for t, k in (('OK', GRN), ('Watch', YEL), ('Talk', RED))]
    w = b.sheet('Calendar', 'January: who closes when?', 'Working days after the month end. X means, we work on this client', [24, 11, 11] + [6.5] * 12, 'D5'); head(w, 4, ['Client', 'First day', 'Days'] + list(range(1, 13)))
    for r, (n, s, d) in enumerate([('Birch Dental', 2, 3), ('Copperline Bikes', 3, 5), ('Dana’s Kitchen', 6, 2), ('Eastgate Labs', 3, 4), ('Fable Studio', 4, 3), ('Greenway Farms', 4, 4), ('Harlow Legal', 9, 2)], 5):
        put(w, r, [n, s, d])
        for c in 'DEFGHIJKLMNO': ans(w, f'{c}{r}', f'=IF(AND({c}$4>=$B{r},{c}$4<$B{r}+$C{r}),1,0)')
    w['A12'] = 'Clients on that day'; w['A13'] = 'We can do'; 
    for c in 'DEFGHIJKLMNO': ans(w, f'{c}12', f'=SUM({c}5:{c}11)'); w[f'{c}13'] = 3
    total(w, 12, 15); todo(w, 'D5:O11', '"X";;""'); todo(w, 'D12:O12', '0'); w.conditional_formatting.add('D5:O11', FormulaRule(formula=['D5=1'], font=Font(color='2158D9', bold=True), fill=fill('C9D9FD'))); w.conditional_formatting.add('D12:O12', FormulaRule(formula=['D12>D13'], **RED))
    for row in w['D5:O13']:
        for c in row: c.alignment = Alignment(horizontal='center')
    w = b.sheet('Health', 'How is each client doing?', 'US dollars, thousands. End of November', [24, 11, 13, 11, 12, 14, 14, 12, 12], 'B5'); head(w, 4, ['Client', 'Cash', 'Cash used a month', 'Months left', 'Revenue against plan', 'Unpaid over 60 days', 'Red lights', 'Call first', 'Last call'])
    for r, x in enumerate([('Birch Dental', 210, 0, .02, 4, 18), ('Copperline Bikes', 85, 31, -.14, 38, 41), ('Dana’s Kitchen', 32, 6, -.03, 0, 9), ('Eastgate Labs', 1450, 120, .06, 0, 12), ('Fable Studio', 48, 0, -.11, 27, 35), ('Greenway Farms', 160, 0, .01, 12, 22), ('Harlow Legal', 300, 0, .04, 45, 15)], 5):
        w[f'A{r}'], w[f'B{r}'], w[f'C{r}'], w[f'E{r}'], w[f'F{r}'], w[f'I{r}'] = x[0], x[1], x[2], x[3], x[4], x[5]; ans(w, f'D{r}', f'=IF(C{r}=0,"-",B{r}/C{r})'); ans(w, f'G{r}', f'=IF(C{r}=0,0,IF(B{r}/C{r}<6,1,0))+IF(E{r}<-10%,1,0)+IF(F{r}>25,1,0)+IF(I{r}>30,1,0)'); ans(w, f'H{r}', f'=RANK(G{r},$G$5:$G$11)'); w[f'D{r}'].alignment = Alignment(horizontal='right')
    fmt(w, 'E5:E11', '+0%;-0%'); fmt(w, 'I5:I11', '0" days"'); fmt(w, 'B5:C11', N); todo(w, 'D5:D11', '0.0'); todo(w, 'G5:H11', '0'); w.conditional_formatting.add('G5:G11', FormulaRule(formula=['G5>=2'], **RED)); w.conditional_formatting.add('G5:G11', FormulaRule(formula=['G5=0'], **GRN)); w['A13'] = 'A red light: less than 6 months of cash, revenue more than 10% below plan, more than 25 unpaid, no call for 30 days'
    w = b.sheet('Mapping', 'Different names, one report', 'US dollars, November', [26, 32, 13, 20, 4, 22, 15, 15], 'A5'); head(w, 4, ['Client', 'Account in their books', 'Amount', 'Our line']); head(w, 4, ['Our line', 'Fable Studio', 'Dana’s Kitchen'], 6)
    M = [('Fable Studio', 'Client projects', 41200, 'Revenue'), ('Fable Studio', 'Freelance designers', -13400, 'Direct costs'), ('Fable Studio', 'Payroll', -17900, 'People'), ('Fable Studio', 'Adobe and other tools', -1650, 'Other costs'), ('Fable Studio', 'Studio rent', -3900, 'Other costs'), ('Dana’s Kitchen', 'Restaurant takings', 58300, 'Revenue'), ('Dana’s Kitchen', 'Catering', 9400, 'Revenue'), ('Dana’s Kitchen', 'Food and drink', -20800, 'Direct costs'), ('Dana’s Kitchen', 'Wages kitchen', -16200, 'People'), ('Dana’s Kitchen', 'Wages service', -11700, 'People'), ('Dana’s Kitchen', 'Rent and power', -9800, 'Other costs'), ('Dana’s Kitchen', 'Card fees', -1350, 'Other costs')]
    for r, x in enumerate(M, 5): put(w, r, x[:3]); ans(w, f'D{r}', x[3])
    fmt(w, 'C5:C16', N); todo(w, 'D5:D16', 'General')
    for r, n in enumerate(['Revenue', 'Direct costs', 'People', 'Other costs'], 5): w[f'F{r}'] = n; [ans(w, f'{c}{r}', f'=SUMIFS($C$5:$C$16,$A$5:$A$16,{c}$4,$D$5:$D$16,$F{r})') for c in 'GH']
    w['F9'] = 'Profit'; w['F10'] = 'People, % of revenue'; w['F11'] = 'Check with their books'
    for c in 'GH': ans(w, f'{c}9', f'=SUM({c}5:{c}8)'); ans(w, f'{c}10', f'=-{c}7/{c}5'); ans(w, f'{c}11', f'=IF(ABS({c}9-SUMIFS($C$5:$C$16,$A$5:$A$16,{c}$4))<1,"OK","Stop")'); w[f'{c}11'].alignment = Alignment(horizontal='center')
    total(w, 9, 3, 6); todo(w, 'G5:H9'); todo(w, 'G10:H10', '0%'); todo(w, 'G11:H11', 'General'); w.conditional_formatting.add('G11:H11', FormulaRule(formula=['G11="OK"'], **GRN))
    w = b.sheet('Scope', 'Copperline Bikes: what do we do for 4,500 dollars?', 'Hours a month', [44, 13, 13, 13, 40], 'A5'); head(w, 4, ['Work', 'Agreed', 'Real', 'Extra', 'Why'])
    for r, x in enumerate([('Month end and report', 14, 15, ''), ('Cash forecast', 6, 7, ''), ('Meeting with the owner', 4, 4, ''), ('Budget questions', 6, 6, ''), ('Fixing bookings', 0, 9, 'The bookkeeper left in September'), ('Numbers for the bank', 0, 6, 'New loan, every month until March')], 5): put(w, r, x[:3]); w[f'E{r}'] = x[3]; ans(w, f'D{r}', f'=C{r}-B{r}')
    w['A11'] = 'All'; [ans(w, f'{c}11', f'=SUM({c}5:{c}10)') for c in 'BCD']; total(w, 11, 5); todo(w, 'D5:D10', '0;-0;-'); todo(w, 'B11:D11', '0'); w['A13'] = 'What they pay today'; w['B13'] = 4500; w['A14'] = 'For each hour, planned'; ans(w, 'B14', '=B13/B11'); w['A15'] = 'A fair fee for this work'; ans(w, 'B15', '=C11*B14'); w['A16'] = 'Or: we stop fixing bookings'; ans(w, 'B16', '=(C11-C9)*B14'); fmt(w, 'B13:B13', N); todo(w, 'B14:B16')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/cfo-desk.xlsx', False); make(f'{o}/cfo-desk-finished.xlsx', True); show(f'{o}/cfo-desk-finished.xlsx')
