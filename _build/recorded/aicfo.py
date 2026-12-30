# Builds the workbook for AI for CFOs: Meadowgate Dairy. Run: python aicfo.py OUTDIR
import sys, os, random
from book import *
from openpyxl.formatting.rule import FormulaRule
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
JOBS = [('Type in invoices', 96, 3, 1, 3), ('Match the bank', 44, 3, 1, 3), ('Answer the same questions', 38, 3, 1, 2), ('Collect late payments', 34, 2, 2, 2), ('Comments for the monthly report', 30, 2, 2, 3), ('Check expense reports', 28, 3, 1, 3), ('Forecast', 26, 1, 3, 1), ('Board papers', 22, 1, 3, 2), ('Month-end entries', 48, 2, 3, 2), ('Read contracts', 12, 1, 3, 1), ('Tax return', 18, 2, 3, 3), ('Talk to the managers', 40, 1, 3, 1)]
# offer: month, per invoice, setup and training, hours of checking a month
OFF = [('Offer A: “From 300 dollars”', 300, .80, 1500, 26), ('Offer B: “All inclusive”', 1900, 0, 9000, 12), ('Offer C: “Let’s talk”', 900, .15, 14000, 14)]
PIL = [('Type in invoices', 40, 96, 31, 14, 4, 4), ('Match the bank', 20, 44, 15, 6, 3, 3), ('Answer the same questions', 15, 38, 14, 9, 14, 12), ('Forecast', 8, 26, 9, 24, 5, 2)]
R = random.Random(4); DAYS = [0] * 21 + [R.choice([1, 1, 2, 3]) for _ in range(16)] + [R.randrange(4, 21) for _ in range(23)]; R.shuffle(DAYS); TEAMS = ['Sales', 'Production', 'Logistics', 'HR', 'Marketing']
def book(path, done):
    b = Book('Meadowgate Dairy', 'A made-up company with 240 people, for the Marginova finance courses. 14 people in finance, in dollars.', [('Time', 'Lesson 1: where does the time go?'), ('Offers', 'Lesson 2: what does it really cost?'), ('Pilots', 'Lesson 3: eight weeks, and a rule'), ('Seats', 'Lesson 4: 60 people have a login'), ('Hours', 'Lesson 4: what’s become of the time?'), ('Board', 'Lesson 5: the money, before and after the decision')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Time', 'Where does the time go?', 'Hours a month, 14 people. 1 is low, and 3 is high. Points = repeat + data ready + (4 − damage)', [36, 12, 14, 18, 14, 10, 14], 'A5'); head(w, 4, ['Job', 'Hours', 'It repeats', 'Damage if wrong', 'Data ready', 'Points', 'Start here?'])
    for i, r in enumerate(JOBS): k = 5 + i; put(w, k, list(r)); ans(w, f'F{k}', f'=C{k}+E{k}+(4-D{k})'); ans(w, f'G{k}', f'=IF(AND(F{k}>=8,B{k}>=30),"Yes","-")')
    w['A17'] = 'Together'; ans(w, 'B17', '=SUM(B5:B16)'); total(w, 17, 7); w['A18'] = 'Hours in the jobs with a yes'; ans(w, 'B18', '=SUMIF(G5:G16,"Yes",B5:B16)'); w['A19'] = 'Share'; ans(w, 'B19', '=B18/B17')
    fmt(w, 'B5:E16', '0'); todo(w, 'F5:F16', '0'); todo(w, 'G5:G16', 'General'); todo(w, 'B17:B18', '0'); todo(w, 'B19:B19', '0%'); w.conditional_formatting.add('G5:G16', FormulaRule(formula=['G5="Yes"'], **GRN))
    w = b.sheet('Offers', 'Three offers for the invoices', '2,400 invoices a month. One hour in finance costs 48 dollars', [32, 14, 14, 16, 16, 14, 14], 'A5'); head(w, 4, ['Offer', 'A month', 'Per invoice', 'Setup, training', 'Checking, hours', 'First year', 'Two years'])
    for i, r in enumerate(OFF): k = 5 + i; put(w, k, list(r)); ans(w, f'F{k}', f'=12*(B{k}+C{k}*$B$11+E{k}*$B$12)+D{k}'); ans(w, f'G{k}', f'=2*F{k}-D{k}')
    put(w, 8, ['Like today, by hand', 0, 0, 0, 96]); ans(w, 'F8', '=12*(B8+C8*$B$11+E8*$B$12)+D8'); ans(w, 'G8', '=2*F8-D8'); w['A11'] = 'Invoices a month'; w['B11'] = 2400; w['A12'] = 'Dollars an hour'; w['B12'] = 48; w['A14'] = 'First year, better than today (offer C)'; ans(w, 'B14', '=F8-F7')
    for c in ('B11', 'B12'): w[c].font = Font(color='1F4FD8')
    fmt(w, 'B5:B12', '#,##0;-#,##0;-'); fmt(w, 'C5:C8', '0.00;-0.00;-'); fmt(w, 'D5:E8', '#,##0;-#,##0;-'); todo(w, 'F5:G8', N); todo(w, 'B14:B14', N)
    w = b.sheet('Pilots', 'Four pilots, eight weeks', 'The rule was written down before the first day. Hours a month', [30, 16, 12, 12, 16, 12, 14, 16, 12], 'A5'); head(w, 4, ['Pilot', 'Rule: save at least', 'Before', 'After', 'Check and repair', 'Saved', 'People', 'Still there, week 8', 'Go on?'])
    for i, r in enumerate(PIL): k = 5 + i; put(w, k, [r[0], *r[1:5], None, *r[5:]]); ans(w, f'F{k}', f'=C{k}-D{k}-E{k}'); ans(w, f'I{k}', f'=IF(AND(F{k}>=B{k},H{k}/G{k}>=0.7),"Yes","Stop")')
    w['A9'] = 'Together, with a yes'; ans(w, 'F9', '=SUMIF(I5:I8,"Yes",F5:F8)'); total(w, 9, 9); fmt(w, 'B5:H8', '0;-0;0'); todo(w, 'F5:F9', '0;-0;0'); todo(w, 'I5:I8', 'General'); w.conditional_formatting.add('I5:I8', FormulaRule(formula=['I5="Yes"'], **GRN)); w.conditional_formatting.add('I5:I8', FormulaRule(formula=['I5="Stop"'], **RED))
    w = b.sheet('Seats', '60 people have a login for the AI assistant', 'Days in November when somebody opened it. A login costs 30 dollars a month', [10, 16, 18, 4, 30, 12], 'A5'); head(w, 4, ['Person', 'Team', 'Days in November']); head(w, 4, ['Question', 'Answer'], 5)
    for i, d in enumerate(DAYS): put(w, 5 + i, [f'M{i+1:02d}', TEAMS[i % 5], d])
    for k, (t, f) in enumerate([('Never opened', '=COUNTIF(C5:C64,0)'), ('1 to 3 days', '=COUNTIFS(C5:C64,">=1",C5:C64,"<=3")'), ('4 days or more', '=COUNTIF(C5:C64,">=4")'), ('Not needed, dollars a year', '=(F5+F6)*30*12')], 5): w[f'E{k}'] = t; ans(w, f'F{k}', f)
    fmt(w, 'C5:C64', '0'); todo(w, 'F5:F8', '#,##0')
    w = b.sheet('Hours', 'What’s become of the time?', 'Finance, before the pilots and in November', [40, 14, 14, 14], 'A5'); head(w, 4, ['What we’ve measured', 'April', 'November', 'Change'])
    for i, r in enumerate([('Hours saved, says the team', 0, 89), ('Overtime, hours', 62, 60), ('Month-end close, days', 8, 8), ('People from an agency', 1, 1), ('Agency, dollars a month', 3900, 3900), ('Visits to a dairy by finance', 0, 0)]): k = 5 + i; put(w, k, list(r)); ans(w, f'D{k}', f'=C{k}-B{k}')
    fmt(w, 'B5:C10', '#,##0'); todo(w, 'D5:D10', '#,##0;-#,##0;0')
    w = b.sheet('Board', 'The money, each month', '“Now” is November. “Decided” is what happens from January', [40, 14, 14, 14], 'A5'); head(w, 4, ['Dollars a month', 'Now', 'Decided', 'Change'])
    for i, r in enumerate([('Invoices, offer C', 1260, 1260), ('Matching the bank', 400, 400), ('Assistant for questions', 250, 250), ('Logins for the AI assistant', 1800, 690), ('Forecast tool', 700, 0)]): put(w, 5 + i, list(r))
    w['A10'] = 'We pay for AI'; w['A11'] = 'Agency, saved'; w['B11'] = 0; w['C11'] = 3900; w['A12'] = 'Overtime, saved'; w['B12'] = 96; w['C12'] = 96; w['A13'] = 'Left over'
    for c in 'BC': ans(w, f'{c}10', f'=SUM({c}5:{c}9)'); ans(w, f'{c}13', f'={c}11+{c}12-{c}10')
    for k in range(5, 14): ans(w, f'D{k}', f'=C{k}-B{k}')
    total(w, 10, 4); total(w, 13, 4); fmt(w, 'B5:C13', '#,##0;-#,##0;-'); todo(w, 'D5:D13', '#,##0;-#,##0;-'); todo(w, 'B10:C10', '#,##0;-#,##0;-'); todo(w, 'B13:C13', '#,##0;-#,##0;-'); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/meadowgate.xlsx', False); book(f'{o}/meadowgate-finished.xlsx', True); show(f'{o}/meadowgate-finished.xlsx')
