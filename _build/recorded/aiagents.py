# Builds the AI Agents for Finance files. Run: python aiagents.py OUTDIR
import sys, csv, random, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
ACC = [(4000, 'Revenue', 412000), (5000, 'Paper and ink', 118000), (5100, 'Delivery', 26500), (6000, 'Wages', 142000), (6100, 'Rent', 18500), (6200, 'Electricity', 6400), (6300, 'Repairs', 7500), (6400, 'Software', 5200), (6500, 'Marketing', 14000)]
def ledger():
    random.seed(21); o = []; n = 2101; D = lambda d: dt.date(2026, 11, d)
    def add(d, a, who, amt):
        nonlocal n; o.append([d, f'V{n}', a, dict((x[0], x[1]) for x in ACC).get(a, 'Unknown'), who, round(amt, 2)]); n += 1
    cus = ['Alder Books', 'City of Wren', 'Marlowe Events', 'Pine Schools', 'Quill Magazine', 'Sable Hotels', 'Tern Museum', 'Vale Packaging']
    for i in range(42): add(D(random.randint(1, 30)), 4000, random.choice(cus), random.randint(48, 146) * 100)
    for i in range(16): add(D(random.randint(1, 30)), 5000, random.choice(['Northmill Paper', 'Inkworks', 'Corda Paper']), random.randint(48, 102) * 100)
    for i in range(12): add(D(random.randint(1, 30)), 5100, random.choice(['Swift Couriers', 'Mapleway Freight']), random.randint(14, 31) * 100)
    add(D(28), 6000, 'Payroll November', 143200); add(D(2), 6100, 'Harbor Property', 18500); add(D(4), 6100, 'Harbor Property', 18500)
    add(D(9), 6300, 'Kern Machines', 9600); add(D(17), 6300, 'Tool & Fix', 2350); add(D(23), 6300, 'Tool & Fix', 1480)
    for w, a in (('Layout Pro', 1900), ('Mail and files', 1450), ('Accounting', 1100), ('Backup', 640)): add(D(5), 6400, w, a)
    add(D(12), 6500, 'Print Fair 2026', 11800); add(D(20), 6500, 'Social ads', 4100); add(D(26), 6999, 'Bank transfer, no text', 1240); add(dt.date(2026, 12, 3), 5000, 'Corda Paper', 8700)
    return sorted(o, key=lambda x: (x[0], x[1]))
OCT = [398400, 114900, 25800, 141600, 18500, 6350, 6900, 5090, 9200]
FIX = {5000: -8700, 6100: -18500, 6200: 6350, 6300: -9600}
def make(path, done):
    b = Book('Linden Print: a month end with an agent', 'A made-up printing company for the Marginova finance courses. No real company data.', [('Tasks', 'What we do every month, and which jobs an agent can take'), ('Ledger', 'November, as it came from the accounting system'), ('Budget', 'November budget and October actual'), ('Agent draft', 'The page the agent wrote, with its open questions'), ('Check', 'Your check of the agent’s work'), ('Time', 'Hours before and after')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Tasks', 'Which jobs can an agent do?', '1 means yes, 0 means no', [44, 14, 16, 18, 20, 12, 16], 'A5'); head(w, 4, ['Job', 'Hours a month', 'Same steps every month?', 'Can we check it fast?', 'Easy to undo?', 'Points', 'Who does it'])
    for i, x in enumerate([('Collect the files and compare them', 3, 1, 1, 1), ('Look for strange entries', 2.5, 1, 1, 1), ('Fill in the profit page', 2, 1, 1, 1), ('First draft of the comments', 2, 1, 1, 1), ('Talk to managers about the reasons', 2.5, 0, 0, 1), ('Change entries in the books', 1, 1, 1, 0), ('Approve the final numbers', .5, 0, 0, 0), ('Pay suppliers', .5, 1, 1, 0)]):
        r = 5 + i; put(w, r, x); ans(w, f'F{r}', f'=SUM(C{r}:E{r})'); ans(w, f'G{r}', f'=IF(F{r}=3,"Agent",IF(E{r}=0,"Only a person","You"))'); [setattr(w[f'{c}{r}'], 'alignment', Alignment(horizontal='center')) for c in 'CDEFG']; w[f'B{r}'].number_format = '0.0'
    w['A13'] = 'All'; w['B13'] = '=SUM(B5:B12)'; w['B13'].number_format = '0.0'; total(w, 13, 7); w['A15'] = 'Hours that an agent can take'; ans(w, 'B15', '=SUMIFS(B5:B12,G5:G12,"Agent")'); todo(w, 'B15:B15', '0.0'); todo(w, 'F5:G12', 'General')
    for t, k in (('Agent', GRN), ('Only a person', RED), ('You', YEL)): w.conditional_formatting.add('G5:G12', FormulaRule(formula=[f'G5="{t}"'], **k))
    Lg = ledger(); e = 4 + len(Lg); w = b.sheet('Ledger', 'November 2026', 'From the accounting system. US dollars', [13, 10, 10, 18, 26, 14], 'A5'); head(w, 4, ['Date', 'Voucher', 'Account', 'Line', 'Who', 'Amount'])
    for i, x in enumerate(Lg): put(w, 5 + i, x); w[f'A{5+i}'].number_format = DT; w[f'F{5+i}'].number_format = '#,##0.00'
    w = b.sheet('Budget', 'What we planned', 'US dollars', [10, 20, 14, 16], 'A5'); head(w, 4, ['Account', 'Line', 'November budget', 'October actual'])
    for i, (a, n, v) in enumerate(ACC): put(w, 5 + i, [a, n, v, OCT[i]]); fmt(w, f'C{5+i}:D{5+i}', N)
    w = b.sheet('Agent draft', 'November: draft from the agent', 'US dollars. Nothing is changed in the books. “If you agree” shows the result after the four questions below', [10, 20, 15, 15, 15, 15, 17], 'A5'); head(w, 4, ['Account', 'Line', 'As booked', 'Our question', 'If you agree', 'Budget', 'Better (worse)'])
    tot = {a: round(sum(x[5] for x in Lg if x[2] == a), 2) for a, _, _ in ACC}
    for i, (a, n, v) in enumerate(ACC): r = 5 + i; put(w, r, [a, n, tot[a], FIX.get(a, 0)]); w[f'E{r}'] = f'=C{r}+D{r}'; w[f'F{r}'] = v; w[f'G{r}'] = f'=E{r}-F{r}' if a == 4000 else f'=F{r}-E{r}'
    w['B14'] = 'EBITDA'
    for c in 'CDEF': w[f'{c}14'] = f'={c}5-SUM({c}6:{c}13)'
    w['G14'] = '=E14-F14'; fmt(w, 'C5:G14', N); total(w, 14, 7); head(w, 16, ['', 'Four questions for you', '', '', '', '', 'Amount'])
    for i, (t, v) in enumerate([('Rent is in the books twice: V2172 and V2173. Is one of them a mistake?', 18500), ('V2174, Kern Machines, 9,600: over our 5,000 limit. Is it a machine, and not a repair?', 9600), ('There is no electricity invoice for November. Add October’s 6,350 as an estimate?', 6350), ('V2184, Corda Paper, has the date 3 December. Move it to December?', 8700)]): w.cell(17 + i, 1, i + 1); w.cell(17 + i, 2, t); w.cell(17 + i, 7, v).number_format = N
    w['B21'] = 'Not in this page: V2183, 1,240, account 6999. I don’t know what it is.'
    w = b.sheet('Check', 'Is the agent right?', 'Our own numbers from the ledger, next to the numbers in the draft', [10, 20, 16, 16, 14, 14, 4, 40, 14], 'A5'); head(w, 4, ['Account', 'Line', 'Agent says', 'Ledger says', 'Difference', 'Result'])
    for i, (a, n, v) in enumerate(ACC): r = 5 + i; put(w, r, [a, n]); w[f'C{r}'] = f"='Agent draft'!C{r}"; ans(w, f'D{r}', f'=SUMIFS(Ledger!$F$5:$F${e},Ledger!$C$5:$C${e},A{r})'); ans(w, f'E{r}', f'=C{r}-D{r}'); ans(w, f'F{r}', f'=IF(ABS(E{r})<1,"OK","Stop")'); w[f'F{r}'].alignment = Alignment(horizontal='center')
    fmt(w, 'C5:C13', N); todo(w, 'D5:E13'); todo(w, 'F5:F13', 'General'); head(w, 4, ['Did it look at everything?', 'Number'], 8)
    for r, n, f in ((5, 'Rows in the ledger', f'=COUNTA(Ledger!B5:B{e})'), (6, 'Rows the agent counted', 84), (7, 'Total of the ledger', f'=SUM(Ledger!F5:F{e})'), (8, 'In the draft, plus the 1,240', "=SUM('Agent draft'!C5:C13)+1240"), (9, 'Difference', '=I7-I8')): w.cell(r, 8, n); w.cell(r, 9, f) if r == 6 else ans(w, f'I{r}', f)
    todo(w, 'I5:I5'); todo(w, 'I7:I9'); [w.conditional_formatting.add('F5:F13', FormulaRule(formula=[f'F5="{t}"'], **k)) for t, k in (('OK', GRN), ('Stop', RED))]
    w = b.sheet('Time', 'Is it worth it?', 'Hours for one month end', [44, 14, 16, 16], 'A5'); head(w, 4, ['Job', 'Before', 'Agent works, you wait', 'You work'])
    for i, x in enumerate([('Collect the files and compare them', 3, .1, .25), ('Look for strange entries', 2.5, .1, .5), ('Fill in the profit page', 2, .1, .25), ('First draft of the comments', 2, .1, .5), ('Check the agent’s work', 0, 0, 1), ('Everything that stays with people', 4.5, 0, 4.5)]): put(w, 5 + i, x)
    w['A11'] = 'One month'
    for c in 'BCD': w[f'{c}11'] = f'=SUM({c}5:{c}10)'
    total(w, 11, 4); fmt(w, 'B5:D11', '0.0#'); w['A13'] = 'Hours we save in a month'; ans(w, 'B13', '=B11-D11'); w['A14'] = 'Hours we save in a year'; ans(w, 'B14', '=B13*12'); w['A15'] = 'Hours to set it up, once'; w['B15'] = 16; w['A16'] = 'Months until it pays back'; ans(w, 'B16', '=B15/B13'); todo(w, 'B13:B14', '0.0'); todo(w, 'B16:B16', '0.0')
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/linden-month-end.xlsx', False); make(f'{o}/linden-month-end-finished.xlsx', True); show(f'{o}/linden-month-end-finished.xlsx')
    csv.writer(open(f'{o}/ledger-november.csv', 'w', newline='')).writerows([['date', 'voucher', 'account', 'line', 'who', 'amount']] + ledger())
    csv.writer(open(f'{o}/budget-november.csv', 'w', newline='')).writerows([['account', 'line', 'november_budget', 'october_actual']] + [[a, n, v, OCT[i]] for i, (a, n, v) in enumerate(ACC)])
