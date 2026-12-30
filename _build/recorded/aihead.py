# Builds the workbook for Headcount Planning with AI. Run: python aihead.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
D = date; TEAMS = [('Chat', 17), ('E-mail', 12), ('Phone', 14), ('Returns', 3), ('Office', 2)]
def lists():
    random.seed(5); team = [t for t, n in TEAMS for _ in range(n)]; random.shuffle(team)
    # 48 people: 20 for more than 3 years, 16 for 1 to 3 years, 12 in their first year. Numbers follow the start date.
    st = sorted([D(2016, 3, 1) + timedelta(random.randrange(2800)) for _ in range(20)] + [D(2024, 1, 15) + timedelta(random.randrange(690)) for _ in range(16)] + [D(2026, 1, 12) + timedelta(random.randrange(270)) for _ in range(11)]) + [D(2026, 12, 14)]
    ids = [i for i in range(1, 50) if i != 17]; hr = []
    for i, n in enumerate(ids): hr.append([f'P-{n:03d}', team[i], st[i].replace(day=1) if i != 47 else st[i], 40, None])
    ph = next(r for r in hr if r[0] == 'P-023'); i31 = next(r for r in hr if r[0] == 'P-031'); i31[3] = 30
    def swap(r, t):
        if r[1] != t: o = next(x for x in hr if x[1] == t and x[0] not in ('P-008', 'P-023', 'P-031', 'P-049')); o[1], r[1] = r[1], t
    swap(ph, 'Chat'); swap(next(r for r in hr if r[0] == 'P-008'), 'E-mail')
    gone = ['P-017', 'Returns', D(2021, 5, 1), 40, D(2026, 9, 30)]
    base = {'Chat': 2950, 'E-mail': 3050, 'Phone': 3000, 'Returns': 3200, 'Office': 3900}
    pay = [[r[0], r[1], 40, base[r[1]] + 50 * random.randrange(0, 8)] for r in hr if r[0] != 'P-049'] + [['P-017', 'Returns', 40, 3400]]
    for p in pay:
        if p[0] == 'P-008': p[3] = 3150
        if p[0] == 'P-031': p[3] = 3200
    pay.sort(key=lambda r: r[0]); pay.insert(30, ['P-8', 'E-mail', 40, 3150]); hr.append(gone); hr.sort(key=lambda r: r[0]); ph[1] = 'Phone'
    return hr, pay
HR, PAY = lists(); assert len(HR) == 49 and len(PAY) == 49
WISH = [('Chat', 4, 'We’re drowning. Everybody is tired, and the mood is bad.'), ('E-mail', 2, '1,900 mails a week, and each one takes 9 minutes. Two of my 12 people leave in March.'), ('Phone', 3, 'Last year, we also got three. And the chat team always gets more than we do.'), ('Returns', 1, 'Fable Shoes signed the contract. They start on 1 April, with about 400 returns a week.'), ('Office', 1, 'The reports for our customers take one person three days, each week.')]
WORK = [('Chat', 5200, 5.5, 17), ('E-mail', 1900, 9, 10), ('Phone', 3100, 6.2, 14), ('Returns, with Fable Shoes', 1550, 4, 3)]
CHAT = [('Where’s my parcel?', 1976, 3), ('How do I send it back?', 884, 4), ('Change my address', 468, 5), ('It’s broken, or wrong', 728, 11.5), ('Everything else', 1144, None)]
rest = (5200 * 5.5 - sum(n * m for _, n, m in CHAT[:4])) / 1144; CHAT[4] = ('Everything else', 1144, round(rest, 1))
TEN = [('First year', 40, 12, 12), ('Second and third year', 40, 6, 16), ('Longer', 50, 3, 20)]
def book(path, done):
    b = Book('Larkfield Help: people for 2027', 'A made-up company that answers customer questions for online shops, for the Marginova finance courses. No real people, and no real company data.', [('HR list', 'Lesson 1: who works here?'), ('Payroll', 'Lesson 1: who gets paid?'), ('Wishes', 'Lesson 2: what the managers want'), ('Work', 'Lesson 2: how many people does the work need?'), ('Chat', 'Lesson 3: a person, or a better process?'), ('Leavers', 'Lesson 4: how many will leave?'), ('Plan', 'Lesson 5: three plans, and what they cost')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('HR list', 'Who works here?', 'From HR, 30 December 2026. Numbers, and no names', [12, 14, 16, 16, 16], 'B5'); head(w, 4, ['Number', 'Team', 'Started', 'Hours a week', 'Last day'])
    for i, r in enumerate(HR): put(w, 5 + i, r); w[f'C{5+i}'].number_format = w[f'E{5+i}'].number_format = DT
    w = b.sheet('Payroll', 'Who gets paid?', 'From payroll, December 2026. Dollars a month', [12, 14, 14, 16, 18, 16, 20], 'B5'); head(w, 4, ['Number', 'Team', 'Hours paid', 'Salary, month', 'Times in HR list', 'Hours in HR', 'Look at it?'])
    for i, r in enumerate(PAY):
        k = 5 + i; put(w, k, r); ans(w, f'E{k}', f"=COUNTIF('HR list'!A$5:A$53,A{k})"); ans(w, f'F{k}', f"=SUMIFS('HR list'!D$5:D$53,'HR list'!A$5:A$53,A{k},'HR list'!E$5:E$53,\"\")"); ans(w, f'G{k}', f'=IF(C{k}=F{k},"","Look")')
    w['A54'] = 'All'; w['C54'] = '=COUNTA(A5:A53)'; w['D54'] = '=SUM(D5:D53)'; ans(w, 'G54', '=COUNTIF(G5:G53,"Look")'); total(w, 54, 7); fmt(w, 'D5:D54', N); todo(w, 'E5:F53', '0'); todo(w, 'G5:G54', '0'); w.conditional_formatting.add('G5:G53', FormulaRule(formula=['G5="Look"'], **RED))
    w = b.sheet('Wishes', 'What the managers want', 'For 2027', [14, 14, 92], 'B5'); head(w, 4, ['Team', 'New people', 'Why'])
    for i, r in enumerate(WISH): put(w, 5 + i, list(r))
    w['A10'] = 'All'; w['B10'] = '=SUM(B5:B9)'; total(w, 10, 3)
    w = b.sheet('Work', 'How many people does the work need?', 'One person has 40 hours a week. After holidays, sick days, training and breaks, 26 are left for customers', [30, 16, 18, 18, 14, 22, 14], 'B5'); head(w, 4, ['Team', 'Cases a week', 'Minutes for one', 'Hours a week', 'Need', 'People in April 2027', 'Missing'])
    for i, (t, c, m, p) in enumerate(WORK): r = 5 + i; put(w, r, [t, c, m]); ans(w, f'D{r}', f'=B{r}*C{r}/60'); ans(w, f'E{r}', f'=D{r}/$B$11'); w[f'F{r}'] = p; ans(w, f'G{r}', f'=ROUNDUP(E{r},0)-F{r}')
    w['A11'] = 'Hours for customers, one person'; w['B11'] = 26; fmt(w, 'B5:B8', N); fmt(w, 'C5:C8', '0.0'); todo(w, 'D5:D8', '0'); todo(w, 'E5:E8', '0.0'); todo(w, 'G5:G8', '+0;-0;0')
    w['A13'] = 'E-mail: 12 people today, and 2 leave in March. The number is without a replacement.'
    w = b.sheet('Chat', 'What do people ask in the chat?', 'One normal week in November 2026', [42, 16, 18, 16], 'B5'); head(w, 4, ['Question', 'Cases a week', 'Minutes for one', 'Hours a week'])
    for i, r in enumerate(CHAT): put(w, 5 + i, list(r)); ans(w, f'D{5+i}', f'=B{5+i}*C{5+i}/60')
    w['A10'] = 'All'; w['B10'] = '=SUM(B5:B9)'; ans(w, 'D10', '=SUM(D5:D9)'); total(w, 10, 4); fmt(w, 'B5:B10', N); fmt(w, 'C5:C9', '0.0'); todo(w, 'D5:D10', '0'); head(w, 12, ['If a chatbot answers “Where’s my parcel?”', 'Number', '', ''])
    for r, t, v, f in ((13, 'Part that it answers', .6, '0%'), (14, 'Of these, people who ask again', .1, '0%'), (15, 'Minutes, if they ask again', 6, '0'), (16, 'Hours a week to check the chatbot', 4, '0')): w[f'A{r}'] = t; w[f'B{r}'] = v; w[f'B{r}'].number_format = f
    for r, t, f in ((18, 'Hours that it takes over', '=D5*B13'), (19, 'Hours that come back', '=B5*B13*B14*B15/60'), (20, 'Hours that we really save', '=B18-B19-B16'), (21, 'People that we need in the chat', '=(D10-B20)/26')): w[f'A{r}'] = t; ans(w, f'B{r}', f)
    todo(w, 'B18:B20', '0'); todo(w, 'B21:B21', '0.0')
    w = b.sheet('Leavers', 'How many will leave?', 'Leavers in 2024 to 2026, counted in groups. “People” counts each person once for each year', [30, 16, 18, 14, 16, 20], 'B5'); head(w, 4, ['How long were they here?', 'People, 3 years', 'Leavers, 3 years', 'Rate', 'People today', 'Leave in 2027, about'])
    for i, r in enumerate(TEN): k = 5 + i; put(w, k, [r[0], r[1], r[2]]); ans(w, f'D{k}', f'=C{k}/B{k}'); w[f'E{k}'] = r[3]; ans(w, f'F{k}', f'=D{k}*E{k}')
    w['A8'] = 'All'; w['B8'] = '=SUM(B5:B7)'; w['C8'] = '=SUM(C5:C7)'; w['E8'] = '=SUM(E5:E7)'; ans(w, 'D8', '=C8/B8'); ans(w, 'F8', '=SUM(F5:F7)'); total(w, 8, 6); todo(w, 'D5:D8', P); todo(w, 'F5:F8', '0.0')
    w['A10'] = 'Months until a new person is here'; w['B10'] = 3; w['A11'] = 'One empty chair costs, a month'; w['B11'] = 0; w['A11'] = None; w['B11'] = None; w['A11'] = 'Empty months, if we only start when somebody has left'; w.column_dimensions['A'].width = 50; ans(w, 'B11', '=ROUND(F8,0)*B10'); todo(w, 'B11:B11', '0')
    w = b.sheet('Plan', 'Three plans for 2027', 'Dollars. New people start on 1 April', [44, 18, 18, 24], 'B5'); head(w, 4, ['', 'All wishes', 'What the work needs', 'With a chatbot'])
    for r, v in ((5, ['New people: chat', 4, 2, 0]), (6, ['New people: e-mail', 2, 1, 1]), (7, ['New people: phone', 3, 0, 0]), (8, ['New people: returns', 1, 1, 1]), (9, ['New people: office', 1, 0, 0]), (15, ['Chatbot, for 2027', 0, 0, 27600])): put(w, r, v)
    for r, t, f in ((10, 'All new people', '=SUM({c}5:{c}9)'), (12, 'Salary and taxes, April to December', '={c}10*$B$18*9/12'), (13, 'Finding and training', '={c}10*$B$19'), (16, 'Cost in 2027', '=SUM({c}12:{c}15)')):
        w[f'A{r}'] = t
        for c in 'BCD': ans(w, f'{c}{r}', f.replace('{c}', c))
    w['A18'] = 'One person, one year, with taxes'; w['B18'] = 46000; w['A19'] = 'Finding and training one person'; w['B19'] = 4000; w['A20'] = 'Budget for new people in 2027'; w['B20'] = 150000; total(w, 10, 4); total(w, 16, 4); todo(w, 'B10:D10', '0'); todo(w, 'B12:D13', N); fmt(w, 'B15:D15', N); todo(w, 'B16:D16', N); fmt(w, 'B18:B20', N); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/larkfield.xlsx', False); book(f'{o}/larkfield-finished.xlsx', True); show(f'{o}/larkfield-finished.xlsx')
