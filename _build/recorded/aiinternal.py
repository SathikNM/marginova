# Builds the workbook for Internal Audit with AI: Marlow Bikes has 14 shops. Run: python aiinternal.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); YEL = dict(font=Font(color='8A5A00', bold=True), fill=fill('FFE7B8'))
PR = [('Purchasing', 4, 4, 2025, 20, 'Nothing. All points from 2025 are closed'), ('Stock', 4, 4, 2023, 15, 'Two new shops'), ('Payroll', 5, 2, 2024, 15, 'Nothing'), ('Refunds at the till', 3, 4, None, 10, 'New till system since April'), ('Payments by bank', 5, 2, 2025, 10, 'Nothing'), ('Prices and discounts', 3, 3, 2024, 10, 'Nothing'), ('Logins and passwords', 4, 3, 2022, 10, 'New till system since April'), ('Gift cards', 2, 4, None, 8, 'New since May'), ('Repairs', 2, 3, 2024, 10, 'Nothing'), ('Travel', 1, 3, 2023, 5, 'Nothing')]
TALK = [('Ida', 'What happens if a customer brings something back?'), ('Marco', 'We look at it. If it’s fine, they get the money back. Mostly on the card.'), ('Ida', 'Who may do that?'), ('Marco', 'Everybody at the till. Above 100 dollars, I have to approve it. It’s a rule since the new system.'), ('Ida', 'How do you approve it?'), ('Marco', 'I type in my code. Then the till prints it.'), ('Ida', 'And if you aren’t there?'), ('Marco', 'I’m always there. Well, if I’m at lunch, they call me.'), ('Ida', 'And the paper?'), ('Marco', 'They put it in the box. On Friday, I sign all of them together. It’s quicker.'), ('Ida', 'Does anybody count the bikes that come back?'), ('Marco', 'They go back on the shelf. The system does that on its own. I think.'), ('Ida', 'Who looks at the total of the refunds?'), ('Marco', 'Head office, I guess. Nobody has ever asked me.')]
MG = ['Marco', 'Nina', 'Paul', 'Greta', 'Omid', 'Tess', 'Ravi', 'Lena', 'Hugo', 'Ana', 'Kofi', 'Ben', 'Mila', 'Sam']; CA = 'ABCDE'
OFF = [(9, 'Hugo', date(2026, 8, 3), date(2026, 8, 21)), (4, 'Greta', date(2026, 7, 6), date(2026, 7, 10)), (2, 'Nina', date(2026, 9, 14), date(2026, 9, 18)), (12, 'Ben', date(2026, 5, 25), date(2026, 5, 29))]
def data():
    R = random.Random(43); D0 = date(2026, 4, 1); rows = []; off = lambda s, d: any(s == o[0] and o[2] <= d <= o[3] for o in OFF)
    amt = lambda big: R.choice([119, 129, 149, 179, 189, 229, 249, 299, 349, 399, 449, 599, 749, 899]) if big else R.choice([9, 12, 15, 19, 25, 29, 35, 39, 45, 49, 59, 69, 79, 89, 95, 100])
    def add(d, s, big, by=None, own=False):
        c = f'{MG[s-1]}' if own else f'{s:02}-{R.choice(CA)}'; rows.append([d, s, c, amt(big), by])
    day = lambda: D0 + timedelta(R.randrange(183))
    while sum(1 for r in rows) < 400: add(day(), R.randrange(1, 15), False)
    for _ in range(14): add(date(2026, 6, 12), 4, True)                    # the till system was down, slips on paper
    for s, n in ((6, 2), (11, 3), (13, 1), (3, 1), (8, 2)):                      # really missing
        for _ in range(n):
            add(day(), s, True)
    for s, n in ((7, 5), (14, 2), (1, 1)):                                       # the manager is at the till, and approves their own refund
        for _ in range(n): add(day(), s, True, MG[s-1], True)
    for _ in range(18): add(date(2026, 8, 3) + timedelta(R.randrange(18)), 9, True, 'Hugo')  # Hugo is on holiday
    while len(rows) < 640:
        d, s = day(), R.randrange(1, 15)
        if not off(s, d) and not (s == 4 and d == date(2026, 6, 12)): add(d, s, True, MG[s-1])
    rows.sort(key=lambda r: r[0]); return [[f'R{1001+i}', *r] for i, r in enumerate(rows)]
DA = data()
def book(path, done):
    b = Book('Marlow Bikes', 'A made-up company with 14 bike shops, for the Marginova finance courses. Refunds from April to September 2026, in dollars.', [('Plan', 'Lesson 1: where do we look first?'), ('Talk', 'Lesson 2: what Marco said'), ('Controls', 'Lesson 2: on paper, and in real life'), ('Refunds', 'Lesson 3: all 640'), ('Results', 'Lessons 3 and 4: how many?'), ('Holidays', 'Lesson 4: who was away?'), ('Actions', 'Lesson 5: is it really done?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Plan', 'Where do we look first?', 'Damage and chance, from 1 to 5. Ida has 60 days', [26, 10, 10, 10, 14, 12, 42, 14], 'A5'); head(w, 4, ['Process', 'Damage', 'Chance', 'Score', 'Last audit', 'Days', 'What’s changed?', 'This year?'])
    ch = {'Stock': 'yes', 'Refunds at the till': 'yes', 'Logins and passwords': 'yes', 'Gift cards': 'yes', 'Purchasing': '5 days only'}
    for i, (p, d, c, l, n, x) in enumerate(PR): k = 5 + i; put(w, k, [p, d, c]); ans(w, f'D{k}', f'=B{k}*C{k}'); w[f'E{k}'] = l or 'never'; w[f'F{k}'] = n; w[f'G{k}'] = x; ans(w, f'H{k}', ch.get(p, 'no'))
    fmt(w, 'B5:C14', '0'); fmt(w, 'E5:F14', '0'); todo(w, 'D5:D14', '0'); todo(w, 'H5:H14', 'General')
    w = b.sheet('Talk', 'Ida talks to Marco, shop 1', 'He’s the manager. 9 September 2026', [10, 90], 'A5'); head(w, 4, ['Who', 'What they said'])
    for i, r in enumerate(TALK): put(w, 5 + i, list(r))
    w = b.sheet('Controls', 'On paper, and in real life', 'From the talk with Marco. The answers are from Claude', [36, 40, 44, 36], 'A5'); head(w, 4, ['What could go wrong?', 'What should stop it?', 'What happens really?', 'How do we test it?'])
    for i, r in enumerate([('Somebody pays money to a friend', 'Above 100 dollars, the manager approves', 'He types in a code. Who knows the code?', 'All refunds above 100: is there an approval?'), ('The manager approves their own refund', 'A second person looks at it', 'Nobody has said anything about it', 'Is the cashier the same as the approver?'), ('The approval is only a habit', 'The manager signs the paper', 'On Friday, all together', 'Compare approvals with the days when he was away'), ('The bike doesn’t come back', 'The system counts it in', '“I think”', 'Take ten refunds, and look for the bikes'), ('Nobody sees that refunds go up', 'Head office looks at the total', '“I guess”', 'Ask head office for the last report')]):
        put(w, 5 + i, [r[0]] + (list(r[1:]) if done else []))
        for c in 'ABCD': w[f'{c}{5+i}'].alignment = Alignment(wrap_text=True, vertical='top')
        w.row_dimensions[5 + i].height = 32
    todo(w, 'B5:D9', 'General')
    w = b.sheet('Refunds', 'All refunds, April to September', 'Rule: above 100 dollars, the manager approves. Nobody approves their own refund', [10, 13, 8, 11, 11, 13, 16, 18], 'A5'); head(w, 4, ['Refund', 'Day', 'Shop', 'At the till', 'Dollars', 'Approved by', 'Test 1', 'Test 2'])
    for i, r in enumerate(DA):
        k = 5 + i; put(w, k, r); ans(w, f'G{k}', f'=IF(E{k}<=100,"-",IF(F{k}="","missing",IF(F{k}=D{k},"own refund","ok")))')
        ans(w, f'H{k}', f'=IF(COUNTIFS(Holidays!$B$5:$B$8,F{k},Holidays!$C$5:$C$8,"<="&B{k},Holidays!$D$5:$D$8,">="&B{k})>0,"on holiday","-")')
    fmt(w, 'B5:B644', DT); fmt(w, 'C5:C644', '0'); fmt(w, 'E5:E644', N); todo(w, 'G5:H644', 'General')
    for t, c, z in (('missing', 'G', RED), ('own refund', 'G', RED), ('on holiday', 'H', YEL)): w.conditional_formatting.add(f'{c}5:{c}644', FormulaRule(formula=[f'{c}5="{t}"'], **z))
    w = b.sheet('Results', 'What did we find?', 'Refunds above 100 dollars need an approval', [44, 12, 14, 4, 12, 14, 14, 14], 'A5'); head(w, 4, ['Question', 'How many', 'Dollars']); 
    for c, t in zip('EFGH', ['Shop', 'Missing', 'Own refund', 'On holiday']): w[f'{c}4'] = t; w[f'{c}4']._style = w['A4']._style
    L = [('All refunds', '=COUNTA(Refunds!A5:A644)', '=SUM(Refunds!E5:E644)'), ('Above 100 dollars', '=COUNTIF(Refunds!E5:E644,">100")', '=SUMIF(Refunds!E5:E644,">100")'), ('No approval', '=COUNTIF(Refunds!G5:G644,"missing")', '=SUMIF(Refunds!G5:G644,"missing",Refunds!E5:E644)'), ('Approved their own refund', '=COUNTIF(Refunds!G5:G644,"own refund")', '=SUMIF(Refunds!G5:G644,"own refund",Refunds!E5:E644)'), ('Approved while on holiday', '=COUNTIF(Refunds!H5:H644,"on holiday")', '=SUMIF(Refunds!H5:H644,"on holiday",Refunds!E5:E644)')]
    for i, (t, f, g) in enumerate(L): k = 5 + i; w[f'A{k}'] = t; ans(w, f'B{k}', f); ans(w, f'C{k}', g)
    w['A11'] = 'Share of the approvals that are wrong, test 1'; ans(w, 'B11', '=(B7+B8)/B6')
    for i in range(14):
        k = 5 + i; w[f'E{k}'] = i + 1
        for c, col, t in (('F', 'G', 'missing'), ('G', 'G', 'own refund'), ('H', 'H', 'on holiday')): ans(w, f'{c}{k}', f'=COUNTIFS(Refunds!$C$5:$C$644,$E{k},Refunds!${col}$5:${col}$644,"{t}")')
    todo(w, 'B5:C9', N); todo(w, 'B11:B11', '0.0%'); todo(w, 'F5:H18', '0;-0;-')
    w = b.sheet('Holidays', 'When were the managers away?', 'From HR. Only holidays, and only managers', [8, 14, 14, 14], 'A5'); head(w, 4, ['Shop', 'Manager', 'From', 'Until'])
    for i, r in enumerate(OFF): put(w, 5 + i, list(r))
    fmt(w, 'A5:A8', '0'); fmt(w, 'C5:D8', DT)
    w = b.sheet('Actions', 'Is it really done?', 'Points from the audit of the stock in 2023', [6, 44, 14, 12, 50, 12], 'A5'); head(w, 4, ['No.', 'What we agreed', 'Who', 'They say', 'What they sent us', 'Closed?'])
    for i, (t, h, s, e, z) in enumerate([('Count the bikes twice a year', 'All shops', 'done', 'Lists from 14 shops, May and October', 'yes'), ('Two people count together', 'All shops', 'done', 'Lists with one signature each', 'no'), ('Lock the room with the expensive parts', 'Shop 5', 'done', 'A photo of the new lock', 'yes'), ('Explain differences above 200 dollars', 'Head office', 'done', '“We do that now”', 'no'), ('Remove old logins from the stock system', 'IT', 'done', 'A list from the system, 3 October', 'yes'), ('A report each month to the CFO', 'Head office', 'done', 'The report from January. Nothing after it', 'no'), ('A rule for bikes that are lent to people', 'Shop 2', 'open', 'Nothing', 'no'), ('Write off broken parts', 'Head office', 'done', 'Entries from March and September', 'yes')]):
        put(w, 5 + i, [i + 1, t, h, s, e]); ans(w, f'F{5+i}', z)
    w['E14'] = 'They say done'; ans(w, 'F14', '=COUNTIF(D5:D12,"done")'); w['E15'] = 'Closed, with proof'; ans(w, 'F15', '=COUNTIF(F5:F12,"yes")'); todo(w, 'F5:F15', 'General'); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/marlow.xlsx', False); book(f'{o}/marlow-finished.xlsx', True); show(f'{o}/marlow-finished.xlsx')
