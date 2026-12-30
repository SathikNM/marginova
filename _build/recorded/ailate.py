# Builds the workbooks for Collect Late Payments with AI. Run: python ailate.py OUTDIR
import sys, os
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='8A6100', bold=True), fill=fill('FFF1CC')); D = lambda d, m, y=2026: date(y, m, d); M = '#,##0;-#,##0;0'
INV = [('PF-219', 'Bigger Bikes', 'Catalogue, 2,000 copies', D(23, 8), 5600), ('PF-240', 'Oakwood School', 'School books', D(22, 9), 3200), ('PF-251', 'Fitness Barn', 'Posters', D(6, 10), 1840), ('PF-262', 'Harbour Clinic', 'Forms and cards', D(21, 10), 1150), ('PF-270', 'Tasty Truck', 'Menus', D(29, 10), 760), ('PF-275', 'City Museum', 'Exhibition guide', D(2, 11), 4100), ('PF-288', 'Old Mill Theatre', 'Programmes, autumn', D(11, 11), 2400), ('PF-290', 'Rosa’s Flowers', 'Gift cards', D(14, 11), 240), ('PF-295', 'Old Mill Theatre', 'Posters', D(20, 11), 900), ('PF-301', 'Green Kettle Café', 'Menus', D(26, 11), 480), ('PF-305', 'Lindholm & Partners', 'Letter paper', D(15, 12), 1980), ('PF-308', 'Green Kettle Café', 'Loyalty cards', D(20, 12), 350)]
GR = ['Not due', '1 to 30', '31 to 60', '61 to 90', 'Over 90']
NOTE = [('Bigger Bikes', D(24, 11), '“Business is slow. Can we talk about it?”', 'Can’t pay now', 'Both', 'Call, and agree on small payments'), ('Oakwood School', D(5, 10), '“Our system can’t pay without an order number on the invoice.”', 'Our turn', 'We', 'New invoice, with their order number'), ('Fitness Barn', D(23, 11), '“We’ll pay on Friday.” The second time. Nothing came', 'Broken promise', 'They', 'Firm e-mail, with a date'), ('Harbour Clinic', D(12, 11), '“We never got this one. We’ve had a new e-mail address since September.”', 'Our turn', 'We', 'Send it to the new address'), ('Tasty Truck', D(3, 11), '“The phone number on the menus is wrong! We told your driver.”', 'Our turn', 'We', 'Look at the menu, and print it again'), ('City Museum', D(18, 11), '“The director has to sign it, and is on holiday until 7 December.”', 'Waits for somebody', 'They', 'Ask who else can sign'), ('Old Mill Theatre', None, 'Nothing. They’re always late, and they always pay', 'Always late', 'They', 'Short reminder'), ('Rosa’s Flowers', None, 'Nothing. We haven’t asked yet', 'Forgot?', 'They', 'Friendly reminder'), ('Green Kettle Café', None, 'Nothing. We haven’t asked yet', 'Forgot?', 'They', 'Friendly reminder')]
RE = ['Our turn', 'Can’t pay now', 'Waits for somebody', 'Always late', 'Broken promise', 'Forgot?']
HIST = [('Old Mill Theatre', [22, 25, 24, 25]), ('Green Kettle Café', [4, 6, 5]), ('City Museum', [8, 12, 10]), ('Lindholm & Partners', [0, 1, -1]), ('Rosa’s Flowers', [0, 0, -2, 2]), ('Fitness Barn', [12, 31, 47])]
EXP = [('PF-219', 'Bigger Bikes', 1600, D(4, 12), 'First part, as agreed on the phone', 'Quite sure'), ('PF-240', 'Oakwood School', 3200, D(15, 12), 'New invoice goes out today. Two weeks', 'Quite sure'), ('PF-251', 'Fitness Barn', 1840, None, 'Two broken promises', 'Don’t count it'), ('PF-262', 'Harbour Clinic', 1150, D(15, 12), 'Gets it today for the first time. Two weeks', 'Quite sure'), ('PF-270', 'Tasty Truck', 760, None, 'First, we have to print the menus again', 'Don’t count it'), ('PF-275', 'City Museum', 4100, D(9, 12), 'The director is back on the 7th', 'Maybe'), ('PF-288', 'Old Mill Theatre', 2400, D(7, 12), '24 days late, as always, and that’s a weekend', 'Quite sure'), ('PF-290', 'Rosa’s Flowers', 240, D(3, 12), 'After the reminder', 'Quite sure'), ('PF-295', 'Old Mill Theatre', 900, D(14, 12), '24 days late, as always', 'Quite sure'), ('PF-301', 'Green Kettle Café', 480, D(4, 12), 'After the reminder', 'Quite sure'), ('PF-305', 'Lindholm & Partners', 1980, D(15, 12), 'They pay on the day', 'Quite sure'), ('PF-308', 'Green Kettle Café', 350, D(28, 12), '5 days late, and that’s Christmas', 'Quite sure')]
GF = lambda k: f'=IF(F{k}<=0,"Not due",IF(F{k}<=30,"1 to 30",IF(F{k}<=60,"31 to 60",IF(F{k}<=90,"61 to 90","Over 90"))))'
def opened(b, rows, done, n):
    w = b.sheet('Open', 'Who owes us money?', 'All invoices that aren’t paid yet. Dollars', [12, 24, 26, 14, 12, 11, 12, 4, 16, 12, 10], 'C5'); w['A3'] = 'Today'; w['B3'] = D(1, 12); w['B3'].alignment = Alignment(horizontal='left'); w['B3'].number_format = DT; e = 4 + n
    head(w, 4, ['Invoice', 'Customer', 'What', 'Due', 'Amount', 'Days late', 'Group']); head(w, 4, ['How late?', 'Amount', 'Invoices'], 9)
    for i in range(n):
        k = 5 + i
        if i < len(rows): put(w, k, list(rows[i]))
        if done: w[f'F{k}'] = f'=$B$3-D{k}' if rows else f'=IF(D{k}="","",$B$3-D{k})'; w[f'G{k}'] = GF(k) if rows else f'=IF(D{k}="","",{GF(k)[1:]})'
    for i, g in enumerate(GR):
        w[f'I{5+i}'] = g
        if done: w[f'J{5+i}'] = f'=SUMIFS($E$5:$E${e},$G$5:$G${e},I{5+i})'; w[f'K{5+i}'] = f'=COUNTIFS($G$5:$G${e},I{5+i})'
    w['I10'] = 'Together'; w['J10'] = '=SUM(J5:J9)'; w['K10'] = '=SUM(K5:K9)'; total(w, 10, 3, 9); w['I11'] = 'Late'; w['J11'] = '=J10-J5'; w['I12'] = 'Difference to the list'; w['J12'] = f'=J10-E{e+1}'
    w[f'A{e+1}'] = 'Together'; w[f'E{e+1}'] = f'=SUM(E5:E{e})'; total(w, e + 1, 7); fmt(w, f'D5:D{e}', DT); fmt(w, f'E5:E{e+1}', M); todo(w, f'F5:F{e}', '0'); todo(w, f'G5:G{e}', 'General'); todo(w, 'J5:J9', M); todo(w, 'K5:K9', '0'); fmt(w, 'J10:J12', M)
    w.conditional_formatting.add(f'F5:F{e}', FormulaRule(formula=['AND(ISNUMBER(F5),F5>60)'], **RED)); w.conditional_formatting.add(f'F5:F{e}', FormulaRule(formula=['AND(ISNUMBER(F5),F5>30)'], **YEL)); return w
def book(path, done):
    b = Book('Paper Fox: who owes us money?', 'A made-up print shop, for the Marginova finance courses. No real company data. Dollars.', [('Open', 'Lesson 1: open invoices, and how late they are'), ('Notes', 'Lesson 2: what the customers said, and why it’s late'), ('Reminders', 'Lesson 3: the numbers for four e-mails'), ('Deal', 'Lesson 4: small payments for Bigger Bikes'), ('History', 'Lesson 5: how late they’ve paid before'), ('Expected', 'Lesson 5: when the money will really come')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    opened(b, INV, done, 12)
    w = b.sheet('Notes', 'Why is it late?', 'From our e-mails and calls. Only the invoices that are late', [22, 11, 13, 66, 20, 12, 36, 4, 20, 12, 10], 'B5'); head(w, 4, ['Customer', 'Owes', 'When', 'What they said', 'Reason', 'Whose turn?', 'Next step']); head(w, 4, ['Reason', 'Amount', 'Part'], 9)
    for i, r in enumerate(NOTE):
        k = 5 + i; w[f'A{k}'] = r[0]; w[f'B{k}'] = f'=SUMIFS(Open!$E$5:$E$16,Open!$B$5:$B$16,A{k},Open!$D$5:$D$16,"<"&Open!$B$3)'; w[f'C{k}'] = r[1]; w[f'D{k}'] = r[2]; [ans(w, f'{c}{k}', v) for c, v in zip('EFG', r[3:])]
    w['A14'] = 'Late'; w['B14'] = '=SUM(B5:B13)'; total(w, 14, 7); fmt(w, 'B5:B14', M); fmt(w, 'C5:C13', DT); todo(w, 'E5:G13', 'General'); w.conditional_formatting.add('E5:E13', FormulaRule(formula=['E5="Our turn"'], **YEL))
    for i, r in enumerate(RE): w[f'I{5+i}'] = r; ans(w, f'J{5+i}', f'=SUMIFS($B$5:$B$13,$E$5:$E$13,I{5+i})'); ans(w, f'K{5+i}', f'=J{5+i}/$J$11')
    w['I11'] = 'Together'; w['J11'] = '=SUM(J5:J10)'; total(w, 11, 3, 9); todo(w, 'J5:J10', M); todo(w, 'K5:K10', '0%'); fmt(w, 'J11:J11', M)
    w = b.sheet('Reminders', 'The numbers for four e-mails', 'The numbers come from Excel. The nice words come from you and your AI', [12, 22, 14, 12, 12, 70], 'C5'); head(w, 4, ['Invoice', 'Customer', 'Due', 'Amount', 'Days late', 'The sentence for the e-mail'])
    for i, n in enumerate(['PF-290', 'PF-240', 'PF-275', 'PF-251']):
        k = 5 + i; w[f'A{k}'] = n
        for c, x, f in (('B', 'B', 'General'), ('C', 'D', DT), ('D', 'E', M)): w[f'{c}{k}'] = f'=INDEX(Open!${x}$5:${x}$16,MATCH($A{k},Open!$A$5:$A$16,0))'; w[f'{c}{k}'].number_format = f
        w[f'E{k}'] = f'=Open!$B$3-C{k}'; w[f'E{k}'].number_format = '0'; ans(w, f'F{k}', f'="Invoice "&A{k}&", "&TEXT(D{k},"#,##0")&" dollars, was due on "&TEXT(C{k},"d mmmm")&"."')
    w['A9'] = 'Together'; w['D9'] = '=SUM(D5:D8)'; w['D9'].number_format = M; total(w, 9, 6); todo(w, 'F5:F8', 'General')
    w = b.sheet('Deal', 'Bigger Bikes: small payments', 'Change the two cream numbers, and look when it ends', [16, 14, 14, 4, 26, 12], 'A5'); head(w, 4, ['On', 'They pay', 'Still open']); head(w, 4, ['The deal', 'Dollars'], 5); w['E5'] = 'They owe'; w['F5'] = '=Open!E5'; w['E6'] = 'First payment'; w['E7'] = 'Then, each month'; ans(w, 'F6', 1600); ans(w, 'F7', 1000)
    for i in range(12):
        k = 5 + i; w[f'A{k}'] = D(4, (11 + i) % 12 + 1, 2026 + (11 + i) // 12); w[f'B{k}'] = '=MIN(F6,F5)' if i == 0 else f'=MIN($F$7,C{k-1})'; w[f'C{k}'] = '=F5-B5' if i == 0 else f'=C{k-1}-B{k}'
    w['A17'] = 'Together'; w['B17'] = '=SUM(B5:B16)'; total(w, 17, 3); w['E9'] = 'How many payments?'; w['F9'] = '=COUNTIFS(B5:B16,">0")'; fmt(w, 'A5:A16', DT); fmt(w, 'B5:C17', '#,##0;-#,##0;-'); fmt(w, 'F5:F5', M); todo(w, 'F6:F7', M); w.conditional_formatting.add('A5:C16', FormulaRule(formula=['AND($B5>0,$C5=0)'], **GRN))
    w = b.sheet('History', 'How late did they pay before?', 'Invoices of 2026 that are paid. Minus means: too early', [26, 12, 4, 26, 14], 'A5'); head(w, 4, ['Customer', 'Days late']); head(w, 4, ['Customer', 'On average'], 4); k = 5
    for c, v in HIST:
        for x in v: put(w, k, [c, x]); k += 1
    for i, (c, v) in enumerate(HIST): w[f'D{5+i}'] = c; ans(w, f'E{5+i}', f'=AVERAGEIFS($B$5:$B${k-1},$A$5:$A${k-1},D{5+i})')
    fmt(w, f'B5:B{k-1}', '0'); todo(w, 'E5:E10', '0')
    w = b.sheet('Expected', 'When will the money really come?', 'With what they’ve said, and how they’ve paid before', [11, 22, 11, 14, 42, 16, 4, 32, 12], 'C5'); head(w, 4, ['Invoice', 'Customer', 'Amount', 'We expect it', 'Why?', 'How sure?']); head(w, 4, ['Until 10 December', 'Dollars'], 8)
    for i, r in enumerate(EXP): k = 5 + i; put(w, k, list(r[:3])); [ans(w, f'{c}{k}', v) for c, v in zip('DEF', r[3:])]
    for i, (t, f) in enumerate([('In the bank today', 6900), ('Comes until 10 December', '=SUMIFS(C5:C16,D5:D16,"<="&DATE(2026,12,10))'), ('Salaries on 10 December', -12000), ('Left', '=SUM(I5:I7)'), ('Without the museum', '=I8-SUMIFS(C5:C16,B5:B16,"City Museum",D5:D16,"<="&DATE(2026,12,10))')]):
        w[f'H{5+i}'] = t
        if done or i in (0, 2): w[f'I{5+i}'] = f
    total(w, 8, 2, 8); fmt(w, 'I5:I9', M); fmt(w, 'C5:C16', M); todo(w, 'D5:D16', DT); todo(w, 'E5:F16', 'General'); todo(w, 'I6:I6', M); todo(w, 'I8:I9', M); w.conditional_formatting.add('I8:I9', FormulaRule(formula=['AND(ISNUMBER(I8),I8<0)'], **RED))
    for t, s in (('Maybe', YEL), ('Don’t count it', RED), ('Quite sure', GRN)): w.conditional_formatting.add('F5:F16', FormulaRule(formula=[f'F5="{t}"'], **s))
    b.save(path)
def template(path):
    b = Book('My open invoices', 'An empty list for your own company. Marginova, Collect Late Payments with AI.', [('Open', 'Type your invoices, and today’s date in B3. The rest is calculated')]); w = opened(b, [], True, 60); w['A2'] = 'Type in columns A to E. If you want today’s date by itself, write =TODAY() in B3'; b.save(path)
o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/paperfox.xlsx', False); book(f'{o}/paperfox-finished.xlsx', True); template(f'{o}/late-payments-template.xlsx'); show(f'{o}/paperfox-finished.xlsx')
