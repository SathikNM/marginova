# Builds the workbook for AI for Fractional CFOs: Northlight Finance. Run: python aifcfo.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
CL = [('Bakery chain', 3, 5, 6, 4, 3), ('Software company', 5, 7, 9, 6, 5), ('Dentists', 3, 5, 6, 4, 3), ('Logistics', 5, 8, 8, 5, 5), ('Charity', 4, 6, 7, 5, 4), ('Design agency', 4, 5, 6, 6, 4)]
SAVE = [.25, .15, .6, 0, .6]
ERR = [('Bakery chain', 'A reason that nobody has told us', '“Because of the weather”'), ('Bakery chain', 'The old plan', 'Plan from January, and not from June'), ('Software company', 'A reason that nobody has told us', '“Customers are waiting for the new version”'), ('Software company', 'Plus or minus', 'Costs are 4% higher, and it said lower'), ('Dentists', 'The old plan', 'Plan from January, and not from June'), ('Dentists', 'A number from another client', '61% wages. That’s the bakery'), ('Logistics', 'A reason that nobody has told us', '“Because fuel is cheaper”'), ('Logistics', 'Plus or minus', 'More debt, and it said less'), ('Logistics', 'The old plan', 'Plan from January, and not from June'), ('Charity', 'A reason that nobody has told us', '“Fewer people give in autumn”'), ('Design agency', 'A wrong name', 'The CEO before the last one')]
KIND = ['A reason that nobody has told us', 'The old plan', 'Plus or minus', 'A number from another client', 'A wrong name']
T = date(2026, 12, 4)
P = {'me': ['Send the cash plan', 'Call the bank', 'Compare the two leasing offers', 'Check the bonus', 'Explain the new report', 'Ask the lawyer about the contract', 'New layout for the board', 'Find an auditor', 'Check the insurance', 'Send the list for the year end', 'Look at the travel costs', 'Update the plan', 'Answer about the loan', 'Send the invoice numbers'], 'client': ['Send the bank statements', 'Count the stock', 'Decide on the price', 'Sign the contract', 'Send the payroll list', 'Name a person for the invoices', 'Approve the budget', 'Send the new rental contract', 'Clean up the open items', 'Talk to the large customer', 'Choose the car', 'Send the list of staff', 'Check the holidays', 'Give us a login', 'Cancel the old software', 'Send the tax letter', 'Decide about the new shop', 'Look for the missing receipts', 'Answer the auditor', 'Send the sales plan']}
R = random.Random(17)
def points():
    o = []
    for who, n_late, n_done in (('me', 5, 6), ('client', 8, 7)):
        for i, t in enumerate(P[who]):
            st = 'late' if i < n_late else 'done' if i < n_late + n_done else 'open'
            due = T - timedelta(R.randrange(4, 40)) if st == 'late' else T - timedelta(R.randrange(5, 60)) if st == 'done' else T + timedelta(R.randrange(3, 25))
            o.append([None, t, who, due, 'yes' if st == 'done' else 'no'])
    # the five that I owe: three to the software company
    c = [x[0] for x in CL]; own = ['Software company', 'Charity', 'Software company', 'Logistics', 'Software company']
    for i, r in enumerate(o): r[0] = own[i] if i < 5 else R.choice(c)
    o.sort(key=lambda r: (r[3], r[1])); return o
PT = points(); assert len(PT) == 34
ENQ = [('Restaurants, 5 places', 3200, 22, 30, 'Three programs, no plan'), ('Software, 30 people', 4500, 18, 14, 'Clean, and they need a board report'), ('Builder, 80 people', 5000, 34, 40, 'Paper in boxes'), ('Physiotherapists', 3600, 15, 10, 'Like our dentists'), ('A friend’s online shop', 900, 12, 12, '“It’s only a little work”')]
def book(path, done):
    b = Book('Northlight Finance', 'A made-up fractional CFO with six clients, for the Marginova finance courses. In dollars.', [('Hours', 'Lesson 1: which of my hours can AI take?'), ('Mistakes', 'Lesson 2: 11 mistakes in six drafts'), ('Points', 'Lesson 3: who has promised what?'), ('Fee', 'Lesson 4: faster, and poorer?'), ('Enquiries', 'Lesson 5: five people would like to work with me')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Hours', 'Which of my hours can AI take?', 'Hours a month, for each client. “AI saves” is what I’ve measured in October, after checking', [26, 12, 12, 12, 12, 12, 12, 16], 'A5'); head(w, 4, ['Client', 'Collect', 'Check', 'Write', 'Calls', 'E-mails', 'Before', 'With AI'])
    for i, r in enumerate(CL): k = 5 + i; put(w, k, list(r)); ans(w, f'G{k}', f'=SUM(B{k}:F{k})'); ans(w, f'H{k}', f'=G{k}-SUMPRODUCT(B{k}:F{k},$B$13:$F$13)')
    w['A11'] = 'Together'
    for c in 'BCDEFGH': ans(w, f'{c}11', f'=SUM({c}5:{c}10)')
    total(w, 11, 8); put(w, 13, ['AI saves', *SAVE]); fmt(w, 'B13:F13', '0%'); fmt(w, 'B5:F10', '0'); todo(w, 'B11:H11', '0'); todo(w, 'G5:H10', '0.0')
    w = b.sheet('Mistakes', '11 mistakes in six drafts', 'October. I’ve found all of them before the reports went out', [20, 36, 46, 4, 36, 10], 'A5'); head(w, 4, ['Client', 'What kind?', 'What was there?']); head(w, 4, ['What kind?', 'How many?'], 5)
    for i, r in enumerate(ERR): put(w, 5 + i, list(r))
    for i, t in enumerate(KIND): w[f'E{5+i}'] = t; ans(w, f'F{5+i}', f'=COUNTIF($B$5:$B$15,E{5+i})')
    w['E10'] = 'Together'; ans(w, 'F10', '=SUM(F5:F9)'); todo(w, 'F5:F10', '0')
    w = b.sheet('Points', 'Who has promised what?', 'From the notes of 18 calls. Today is 4 December 2026', [20, 40, 14, 14, 10, 10, 4, 22, 12, 12], 'A5'); head(w, 4, ['Client', 'What?', 'Who?', 'Until', 'Done?', 'Late?']); head(w, 4, ['Late', 'me', 'client'], 8)
    for i, r in enumerate(PT): k = 5 + i; put(w, k, r); ans(w, f'F{k}', f'=IF(AND(E{k}="no",D{k}<DATE(2026,12,4)),"late","-")')
    for i, r in enumerate(CL):
        k = 5 + i; w[f'H{k}'] = r[0]
        for c in 'IJ': ans(w, f'{c}{k}', f'=COUNTIFS($A$5:$A$38,$H{k},$C$5:$C$38,{c}$4,$F$5:$F$38,"late")')
    w['H11'] = 'Together'; [ans(w, f'{c}11', f'=SUM({c}5:{c}10)') for c in 'IJ']; fmt(w, 'D5:D38', DT); todo(w, 'F5:F38', 'General'); todo(w, 'I5:J11', '0'); w.conditional_formatting.add('F5:F38', FormulaRule(formula=['F5="late"'], **RED))
    w = b.sheet('Fee', 'Faster, and poorer?', 'One month. The average client pays 4,160 dollars today', [44, 14, 14, 16, 18], 'A5'); head(w, 4, ['', 'Clients', 'Hours', 'Fees', 'For one hour'])
    rows = [('Before, by the hour (160 dollars)', 6, 156, '=C5*160'), ('With AI, still by the hour', 6, 105, '=C6*160'), ('With AI, the same fixed fee', 6, 105, '=B7*4160'), ('With AI, fixed fee, two more clients', 8, 140, '=B8*4160')]
    for i, (t, c, h, f) in enumerate(rows): k = 5 + i; put(w, k, [t, c, h]); ans(w, f'D{k}', f); ans(w, f'E{k}', f'=D{k}/C{k}')
    w['A10'] = 'By the hour, AI costs me each month'; ans(w, 'D10', '=D6-D5'); fmt(w, 'B5:C8', '0'); todo(w, 'D5:D8', N); todo(w, 'E5:E8', '0'); todo(w, 'D10:D10', '#,##0;-#,##0')
    w = b.sheet('Enquiries', 'Five people would like to work with me', 'Hours are my guess, with AI. I work at most 150 hours a month for clients, and 105 are taken', [26, 12, 14, 18, 36, 16, 18], 'A5'); head(w, 4, ['Who?', 'Fee a month', 'Hours a month', 'Extra, first month', 'Their books', 'Year, for one hour', 'Take them?'])
    for i, r in enumerate(ENQ): k = 5 + i; put(w, k, list(r)); ans(w, f'F{k}', f'=12*B{k}/(12*C{k}+D{k})'); ans(w, f'G{k}', f'=IF(F{k}>=200,"yes","no")')
    w['A11'] = 'Hours, if I take both'; ans(w, 'C11', '=105+SUMIF(G5:G9,"yes",C5:C9)'); w['A12'] = 'Hours, if both start in the same month'; ans(w, 'C12', '=C11+SUMIF(G5:G9,"yes",D5:D9)')
    fmt(w, 'B5:D9', '#,##0'); todo(w, 'F5:F9', '0'); todo(w, 'G5:G9', 'General'); todo(w, 'C11:C12', '0'); w.column_dimensions['A'].width = 38; b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/northlight.xlsx', False); book(f'{o}/northlight-finished.xlsx', True); show(f'{o}/northlight-finished.xlsx')
