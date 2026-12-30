# Builds the workbooks for Lease and Contract Reading with AI. The contracts come from ailease-docs.mjs. Run: python ailease.py OUTDIR
import sys, os
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='8A6100', bold=True), fill=fill('FFF1CC')); D = lambda d, m, y=2027: date(y, m, d); Z = '#,##0;-#,##0;0'
FACT = [('Who rents it to us?', 'Grey Stone Properties', '1'), ('From when to when?', '1 March 2027 to 29 February 2032', '2'), ('Rent a month, dollars', 4000, '3'), ('Free months', 'March and April 2027', '3'), ('When does the rent go up?', 'Each 1 March, by 3%, first in 2028', '4'), ('Service charge a month, dollars', 350, '5. It can change'), ('Deposit, dollars', 12000, '6'), ('Can we leave early?', 'Yes, on 28 February 2030. Letter six months before, and two months’ rent', '11'), ('What if we do nothing?', 'Five more years', '12'), ('First payment', '1 April 2027', 'Annex A. But clause 3 says that April is free')]
TRAP = [('It goes on by itself, for five years', '12', 'Red', 'Set a reminder for 1 May 2031'), ('We pay for the heating system', '9', 'Red', 'Ask for a limit, or for a repair before we move in'), ('April is free, or not?', '3 and Annex A', 'Red', 'Correct the annex before we sign'), ('Service charge without a limit', '5', 'Yellow', 'Ask for the last three bills'), ('Everything out at the end', '13', 'Yellow', 'Get an offer from a builder'), ('Open six days a week, always', '7', 'Yellow', 'Ask for two weeks of holidays')]
CON = [('Coffee machine', 'BaristaRent', 310, D(30, 4), 36, 3), ('Cleaning', 'Sparkle Team', 620, D(30, 6), 12, 3), ('Card terminal', 'PayPoint', 45, D(31, 3), 12, 1), ('Music in the shop', 'TuneBox', 29, D(14, 2), 12, 1), ('Towels and aprons', 'Linen Express', 140, D(31, 5), 24, 6), ('Internet', 'CityNet', 70, D(31, 8), 12, 1), ('Shop in Mill Lane', 'Orchard Homes', 2900, D(31, 10, 2028), 60, 9), ('Shop in Harbour Street', 'Grey Stone Properties', 4000, D(29, 2, 2032), 60, 9)]
def book(path, done):
    b = Book('Saltbox Cafés: read it before you sign it', 'A made-up company, for the Marginova finance courses. No real contracts. Dollars.', [('Facts', 'Lesson 1: ten facts, each with its clause'), ('Traps', 'Lesson 2: what could hurt us?'), ('Cost', 'Lesson 3: what the shop really costs'), ('Lease', 'Lesson 4: the lease in the books, with IFRS 16'), ('Contracts', 'Lesson 5: all our contracts, and the last day to say no')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Facts', 'Ten facts from five pages', 'From the file lease-harbour-street.pdf', [34, 66, 44], 'B5'); head(w, 4, ['Question', 'What the contract says', 'Clause'])
    for i, r in enumerate(FACT):
        k = 5 + i; w[f'A{k}'] = r[0]; ans(w, f'B{k}', r[1]); ans(w, f'C{k}', r[2]); w[f'B{k}'].alignment = Alignment(horizontal='left')
    todo(w, 'B5:C14', '#,##0')
    w = b.sheet('Traps', 'What could hurt us?', 'Red: solve it before we sign. Yellow: know it', [40, 18, 12, 56], 'A5'); head(w, 4, ['What', 'Clause', 'Red or yellow?', 'What we do'])
    for i, r in enumerate(TRAP): [ans(w, f'{c}{5+i}', v) for c, v in zip('ABCD', r)]
    todo(w, 'A5:D10', 'General')
    for t, s in (('Red', RED), ('Yellow', YEL)): w.conditional_formatting.add('C5:C10', FormulaRule(formula=[f'C5="{t}"'], **s))
    w = b.sheet('Cost', 'What does the shop really cost?', 'The advert says: only 4,000 dollars a month!', [34, 13, 13, 13, 13, 13, 14, 4, 30, 12], 'B5'); head(w, 4, ['', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5', 'Together']); w['I4'] = 'From the contract'; head(w, 4, ['From the contract', ''], 9)
    for i, (t, v, f) in enumerate([('Rent a month', 4000, Z), ('Goes up each year by', .03, '0%'), ('Free months', 2, '0'), ('Service charge a month', 350, Z), ('Everything out, builder’s offer', 18000, Z)]): w[f'I{5+i}'] = t; w[f'J{5+i}'] = v; w[f'J{5+i}'].number_format = f
    for i, t in enumerate(['Rent a month', 'Months that we pay', 'Rent', 'Service charge', 'Take everything out', 'Together', 'For one month']): w[f'A{5+i}'] = t
    for i, c in enumerate('BCDEF'):
        ans(w, f'{c}5', '=J5' if i == 0 else f'=ROUND({"ABCDEF"[i]}5*(1+$J$6),0)'); ans(w, f'{c}6', '=12-J7' if i == 0 else 12); ans(w, f'{c}7', f'={c}5*{c}6'); ans(w, f'{c}8', '=12*$J$8'); ans(w, f'{c}9', '=J9' if i == 4 else 0); ans(w, f'{c}10', f'=SUM({c}7:{c}9)'); ans(w, f'{c}11', f'={c}10/12')
    for k in (7, 8, 9, 10): ans(w, f'G{k}', f'=SUM(B{k}:F{k})')
    ans(w, 'G11', '=G10/60'); total(w, 10, 7); todo(w, 'B5:G9', Z); todo(w, 'B10:G11', Z)
    w = b.sheet('Lease', 'The lease in the books, IFRS 16', 'The rent is paid at the beginning of each month. Interest rate: what a bank would ask us', [8, 14, 12, 14, 12, 14, 4, 46, 14], 'A5'); head(w, 4, ['Month', 'Date', 'Rent', 'After payment', 'Interest', 'Debt at the end']); head(w, 4, ['', 'Dollars'], 8)
    R = [4000, 4120, 4244, 4371, 4502]
    for m in range(60):
        k = 5 + m; y, mo = 2027 + (m + 2) // 12, (m + 2) % 12 + 1; w[f'A{k}'] = m + 1; w[f'B{k}'] = D(1, mo, y); w[f'C{k}'] = 0 if m < 2 else R[m // 12]
        ans(w, f'D{k}', f'=I6-C{k}' if m == 0 else f'=F{k-1}-C{k}'); ans(w, f'E{k}', f'=D{k}*$I$5/12'); ans(w, f'F{k}', f'=D{k}+E{k}')
    w['A65'] = 'All'; w['C65'] = '=SUM(C5:C64)'; ans(w, 'E65', '=SUM(E5:E64)'); total(w, 65, 6)
    rows = [('Interest rate a year', .06), ('The debt on the first day', '=C5+NPV(I5/12,C6:C64)'), ('Interest, all five years', '=C65-I6'), ('', None), ('IFRS, year 1: write-off', '=I6/5'), ('IFRS, year 1: interest', '=SUM(E5:E16)'), ('IFRS, year 1: together', '=I9+I10'), ('US GAAP, each year: the same amount', '=C65/5'), ('What we really pay in year 1', '=SUM(C5:C16)'), ('', None), ('Not in here: 18,000 for the end. Ask your auditor', None)]
    for i, (t, f) in enumerate(rows):
        k = 5 + i; w[f'H{k}'] = t
        if f is not None and (done or i in (0, 8)): w[f'I{k}'] = f
    fmt(w, 'B5:B64', DT); fmt(w, 'C5:C65', Z); todo(w, 'D5:F64', Z); fmt(w, 'E65:E65', Z); todo(w, 'I6:I7', Z); todo(w, 'I9:I12', Z); fmt(w, 'I13:I13', Z); w['I5'].number_format = '0.0%'
    w = b.sheet('Contracts', 'All our contracts', 'If we do nothing, they go on by themselves', [26, 24, 12, 14, 14, 15, 17, 12, 18], 'B5'); w['A3'] = 'Today'; w['B3'] = D(15, 1); w['B3'].number_format = DT; w['B3'].alignment = Alignment(horizontal='left')
    head(w, 4, ['What for?', 'With', 'A month', 'Ends on', 'Then goes on, months', 'Tell them, months before', 'Last day to say no', 'Days left', 'If we forget it'])
    for i, r in enumerate(CON): k = 5 + i; put(w, k, list(r)); ans(w, f'G{k}', f'=EDATE(D{k},-F{k})'); ans(w, f'H{k}', f'=G{k}-$B$3'); ans(w, f'I{k}', f'=C{k}*E{k}')
    fmt(w, 'C5:C12', Z); fmt(w, 'D5:D12', DT); fmt(w, 'E5:F12', '0'); todo(w, 'G5:G12', DT); todo(w, 'H5:H12', '0'); todo(w, 'I5:I12', Z); w.conditional_formatting.add('H5:H12', FormulaRule(formula=['AND(ISNUMBER(H5),H5<0)'], **RED)); w.conditional_formatting.add('H5:H12', FormulaRule(formula=['AND(ISNUMBER(H5),H5<60)'], **YEL)); b.save(path)
def template(path):
    b = Book('My contracts', 'An empty list for your own contracts. Marginova, Lease and Contract Reading with AI.', [('Contracts', 'Columns A to F are yours. The last day and the cost are calculated')])
    w = b.sheet('Contracts', 'All my contracts', 'Yellow: less than 60 days left. Red: too late', [26, 24, 12, 14, 14, 15, 17, 12, 18], 'B5'); w['A3'] = 'Today'; w['B3'] = '=TODAY()'; w['B3'].number_format = DT; w['B3'].alignment = Alignment(horizontal='left'); head(w, 4, ['What for?', 'With', 'A month', 'Ends on', 'Then goes on, months', 'Tell them, months before', 'Last day to say no', 'Days left', 'If I forget it'])
    for k in range(5, 65): w[f'G{k}'] = f'=IF(D{k}="","",EDATE(D{k},-F{k}))'; w[f'H{k}'] = f'=IF(D{k}="","",G{k}-$B$3)'; w[f'I{k}'] = f'=IF(D{k}="","",C{k}*E{k})'
    fmt(w, 'C5:C64', Z); fmt(w, 'D5:D64', DT); fmt(w, 'G5:G64', DT); fmt(w, 'H5:H64', '0'); fmt(w, 'I5:I64', Z); w.conditional_formatting.add('H5:H64', FormulaRule(formula=['AND(ISNUMBER(H5),H5<0)'], **RED)); w.conditional_formatting.add('H5:H64', FormulaRule(formula=['AND(ISNUMBER(H5),H5<60)'], **YEL)); b.save(path)
o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/saltbox.xlsx', False); book(f'{o}/saltbox-finished.xlsx', True); template(f'{o}/contract-list.xlsx'); show(f'{o}/saltbox-finished.xlsx')
