# Builds the Build a Budget with AI files. Run: python aibudget.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
DAYS = {25: [22, 20, 21, 21, 20, 21, 23, 11, 22, 23, 20, 21], 26: [21, 20, 22, 21, 19, 22, 23, 21, 22, 22, 21, 21], 27: [20, 20, 23, 22, 19, 22, 22, 22, 22, 21, 22, 21]}
CLI = {25: [17, 17, 18, 18, 19, 19, 19, 19, 20, 20, 21, 21], 26: [22, 22, 22, 23, 23, 24, 24, 24, 25, 25, 26, 26]}
EVN = {25: [3, 4, 5, 6, 9, 11, 6, 2, 9, 8, 7, 14], 26: [4, 4, 6, 7, 10, 12, 7, 5, 10, 9, 8, 15], 27: [4, 5, 6, 8, 11, 13, 7, 5, 11, 10, 9, 16]}
PR, EV = {25: 11.0, 26: 11.5}, {25: 4000, 26: 4200}
NOI = [1.01, .985, 1.012, .99, 1.02, .995, .98, 1.005, 1.01, .99, 1.015, .99]
FOOD = {25: [.335, .338, .336, .339, .34, .337, .341, .352, .339, .338, .34, .341], 26: [.34, .341, .343, .342, .344, .343, .345, .346, .344, .346, .347, .348]}
rd = lambda x: int(round(x / 10) * 10)
H = []
for y in (25, 26):
    for m in range(12):
        off = rd(CLI[y][m] * 20 * DAYS[y][m] * PR[y] * NOI[m]); ev = rd(EVN[y][m] * EV[y] * (1.03 if m % 2 else .975)); one = 48000 if (y, m) == (26, 2) else 0; tot = off + ev + one
        H.append((f'{MN[m]} {y}', DAYS[y][m], CLI[y][m], off, EVN[y][m], ev, one, rd(tot * FOOD[y][m]), rd((38000 if y == 25 else 43000) + EVN[y][m] * 900 + (6500 if one else 0)), 9500 if y == 25 else 9800, 11500 if y == 25 else 12400))
REQ = [('Kitchen', 'One more cook from March', 38000, 'We prepare 520 meals a day with 5 cooks. More isn’t safe'), ('Sales', 'Software for customers', 9600, 'We want to see all contacts in one place'), ('Events', 'Software for bookings', 8400, 'Contacts, offers and dates of our customers'), ('Marketing', 'Campaign like last year, plus 10%', 26400, 'It worked well. In 2026, it was 24,000'), ('Office', 'Reserve, just in case', 15000, 'You never know'), ('Delivery', 'Electric van, lease', 7200, 'The old van needed 5,900 of repairs in 2026')]
CUT = [('Later', 30400, 'From May, when we have 28 clients'), ('Together', 9600, 'One software for both'), ('Together', 0, 'Same thing as Sales'), ('No', 0, '24,000 is already in other costs'), ('No', 0, 'We plan a low case. A reserve hides it'), ('Yes', 1300, 'The repairs go away, 5,900')]
ASM = [('Clients in January', 26, 'Client list, 31 December', 'Sure'), ('New clients, one every … months', 2, 'We won 5 in 2026, one every 2.4 months', 'Think'), ('Meals for one client in a day', 20, 'Worked in 2025 and 2026', 'Sure'), ('Price of a meal', 11.85, '3% more. The letter goes out in January', 'Think'), ('One event', 4300, '4,204 in 2026', 'Think'), ('Food, in % of sales', .35, '34.8% in December, and it goes up every month', 'Think'), ('Staff in a month', 44700, '43,000 and 4% more pay', 'Sure'), ('Staff for one event', 940, '900 and 4% more pay', 'Sure'), ('Rent in a month', 9800, 'Contract until 2029', 'Sure'), ('Other costs in a month', 12800, '12,400 and 3% more', 'Guess')]
def make(path, done):
    b = Book('Blue Fern Catering: budget 2027', 'A made-up catering company for the Marginova finance courses. It cooks lunch for offices, and food for events. No real company data.', [('History', 'Lesson 1 and 2: 24 months'), ('Clean', 'Lesson 2: a normal year'), ('Assumptions', 'Lesson 1 and 3: ten numbers that drive everything'), ('Test 2026', 'Lesson 3: does the method work?'), ('Budget 2027', 'Lesson 3: twelve months'), ('Requests', 'Lesson 4: what the teams want'), ('What if', 'Lesson 5: three bad things that can happen')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; mid = lambda w, r, cs: [w[f'{c}{r}'].__setattr__('alignment', Alignment(horizontal='center')) for c in cs]
    w = b.sheet('History', 'What happened in 2025 and 2026?', 'US dollars', [10, 10, 10, 14, 10, 12, 12, 13, 12, 12, 11, 12, 13], 'B5'); head(w, 4, ['Month', 'Workdays', 'Clients', 'Office lunches', 'Events', 'Event sales', 'One time', 'Sales', 'Food', 'Staff', 'Rent', 'Other', 'EBITDA'])
    for i, x in enumerate(H): r = 5 + i; put(w, r, x[:7]); w[f'H{r}'] = f'=D{r}+F{r}+G{r}'; [w.__setitem__(f'{c}{r}', v) for c, v in zip('IJKL', x[7:])]; w[f'M{r}'] = f'=H{r}-SUM(I{r}:L{r})'
    for r, t, a, z in ((30, '2025', 5, 16), (31, '2026', 17, 28)):
        w[f'A{r}'] = t
        for c in 'BDEFGHIJKLM': w[f'{c}{r}'] = f'=SUM({c}{a}:{c}{z})'
        total(w, r, 13)
    fmt(w, 'B5:M31', N); w['A33'] = 'Notes: August 2025, the kitchen was closed for 10 days after a fire. March 2026, food for a festival, it will not come back.'
    w = b.sheet('Clean', 'What is a normal year?', 'US dollars. We take out what will not come back, and put in what was missing', [44, 14, 14, 13], 'B5'); head(w, 4, ['', '2025', '2026', 'Growth'])
    w['A5'] = 'Sales, as they are'; w['B5'] = '=History!H30'; w['C5'] = '=History!H31'; w['A6'] = 'Festival, one time'; ans(w, 'C6', '=-History!G19'); w['A7'] = 'Kitchen closed, 10 workdays missing'; ans(w, 'B7', '=History!D12/11*10'); w['A8'] = 'Sales in a normal year'; ans(w, 'B8', '=SUM(B5:B7)'); ans(w, 'C8', '=SUM(C5:C7)')
    for r in (5, 8): ans(w, f'D{r}', f'=C{r}/B{r}-1')
    total(w, 8, 4); fmt(w, 'B5:C8', N); todo(w, 'B6:C8'); todo(w, 'D5:D5', P); todo(w, 'D8:D8', P)
    w = b.sheet('Assumptions', 'Ten numbers that drive the budget', 'Change a number here, and all months change', [34, 12, 46, 12], 'A5'); head(w, 4, ['Driver', 'For 2027', 'Where does it come from?', 'How sure?'])
    for i, (n, v, s, k) in enumerate(ASM): r = 5 + i; w[f'A{r}'] = n; w[f'B{r}'] = v; w[f'C{r}'] = s; ans(w, f'D{r}', k); mid(w, r, 'D'); w[f'B{r}'].number_format = P if v < 1 else ('0.00' if isinstance(v, float) else '#,##0')
    todo(w, 'D5:D14', 'General')
    for t, k in (('Guess', RED), ('Sure', GRN), ('Think', YEL)): w.conditional_formatting.add('D5:D14', FormulaRule(formula=[f'D5="{t}"'], **k))
    w = b.sheet('Test 2026', 'Would our method have worked for 2026?', 'US dollars. Clients × 20 meals × workdays × 11.50, and events × 4,200', [10, 14, 14, 14, 14, 12], 'B5'); head(w, 4, ['Month', 'Office, method', 'Office, real', 'Events, method', 'Events, real', 'Off by, in %'])
    for i in range(12):
        r, h = 5 + i, 17 + i; w[f'A{r}'] = f'=History!A{h}'; ans(w, f'B{r}', f'=History!C{h}*20*History!B{h}*11.5'); w[f'C{r}'] = f'=History!D{h}'; ans(w, f'D{r}', f'=History!E{h}*4200'); w[f'E{r}'] = f'=History!F{h}'; ans(w, f'F{r}', f'=(B{r}+D{r})/(C{r}+E{r})-1')
    w['A17'] = '2026'
    for c in 'CE': w[f'{c}17'] = f'=SUM({c}5:{c}16)'
    for c in 'BD': ans(w, f'{c}17', f'=SUM({c}5:{c}16)')
    ans(w, 'F17', '=(B17+D17)/(C17+E17)-1'); total(w, 17, 6); fmt(w, 'B5:E17', N); fmt(w, 'F17:F17', '0.0%;(0.0%);0.0%'); todo(w, 'B5:B16'); todo(w, 'D5:D16'); todo(w, 'F5:F16', '0.0%;(0.0%);0.0%')
    w = b.sheet('Budget 2027', 'Blue Fern Catering: budget 2027', 'US dollars. Every month comes from the sheet Assumptions', [22] + [10.5] * 12 + [12], 'B5'); head(w, 4, [''] + MN + ['2027'])
    lab = ['Workdays', 'Clients', 'Events', 'Office lunches', 'Event sales', 'Sales', 'Food', 'Staff', 'Rent', 'Other costs', 'EBITDA']
    for i, t in enumerate(lab): w[f'A{5+i}'] = t
    for m in range(12):
        c = L(2 + m); w[f'{c}5'] = DAYS[27][m]; w[f'{c}7'] = EVN[27][m]
        fs = {6: '=Assumptions!$B$5' if m == 0 else f'=Assumptions!$B$5+INT((COLUMN()-2)/Assumptions!$B$6)', 8: f'={c}6*Assumptions!$B$7*{c}5*Assumptions!$B$8', 9: f'={c}7*Assumptions!$B$9', 10: f'={c}8+{c}9', 11: f'={c}10*Assumptions!$B$10', 12: f'=Assumptions!$B$11+{c}7*Assumptions!$B$12', 13: '=Assumptions!$B$13', 14: '=Assumptions!$B$14', 15: f'={c}10-SUM({c}11:{c}14)'}
        for r, f in fs.items(): ans(w, f'{c}{r}', f)
    for r in (5, 7): w[f'N{r}'] = f'=SUM(B{r}:M{r})'
    for r in range(8, 16): ans(w, f'N{r}', f'=SUM(B{r}:M{r})')
    todo(w, 'B6:M6'); todo(w, 'B8:N15'); total(w, 10, 14); total(w, 15, 14); fmt(w, 'B5:N15', N); w['A17'] = '2026 without the festival'; w['N17'] = '=History!H31-History!G31'; w['A18'] = 'Growth in sales'; ans(w, 'N18', '=N10/N17-1'); fmt(w, 'N17:N17', N); todo(w, 'N18:N18', P)
    w = b.sheet('Requests', 'What do the teams want in 2027?', 'US dollars, on top of the budget', [12, 36, 11, 56, 12, 11, 36], 'A5'); head(w, 4, ['Team', 'What', 'How much', 'Why', 'Answer', 'In budget', 'Because'])
    for i, x in enumerate(REQ):
        r = 5 + i; put(w, r, x); [ans(w, f'{c}{r}', v) for c, v in zip('EFG', CUT[i])]; mid(w, r, 'E')
    w['A11'] = 'All'; w['C11'] = '=SUM(C5:C10)'; ans(w, 'F11', '=SUM(F5:F10)'); total(w, 11, 7); w['A13'] = 'EBITDA before the requests'; w['A14'] = 'EBITDA with the requests that we accept'; w['A15'] = 'Of sales'; ans(w, 'F13', "='Budget 2027'!N15"); ans(w, 'F14', '=F13-F11'); ans(w, 'F15', "=F14/'Budget 2027'!N10")
    fmt(w, 'C5:C11', N); todo(w, 'E5:E10', 'General'); todo(w, 'F5:F10'); todo(w, 'G5:G10', 'General'); todo(w, 'F13:F14'); todo(w, 'F15:F15', P); fmt(w, 'F11:F11', N)
    w = b.sheet('What if', 'Three bad things that can happen', 'US dollars, for the whole year', [46, 15, 15, 15, 46], 'B5'); head(w, 4, ['', 'EBITDA changes by', 'EBITDA then', 'In % of plan', 'We would see it first in'])
    w['A5'] = 'Plan, with the requests'; ans(w, 'C5', '=Requests!F14')
    for r, (t, f, s) in enumerate([('We win no new client', "=-SUMPRODUCT('Budget 2027'!B6:M6-Assumptions!B5,'Budget 2027'!B5:M5)*Assumptions!B7*Assumptions!B8*(1-Assumptions!B10)", 'February: no signed contract. Then no new cook'), ('Food costs 37% and not 35%', "=-'Budget 2027'!N10*0.02", 'The food bills of January'), ('Our largest client leaves in July (60 meals a day)', "=-60*SUM('Budget 2027'!H5:M5)*Assumptions!B8*(1-Assumptions!B10)", 'The talk about the contract in April')], 6):
        w[f'A{r}'] = t; ans(w, f'B{r}', f); ans(w, f'C{r}', f'=C$5+B{r}'); w[f'E{r}'] = s
    w['A9'] = 'All three together, about'; ans(w, 'B9', '=SUM(B6:B8)'); ans(w, 'C9', '=C5+B9'); total(w, 9, 5)
    for r in (6, 7, 8, 9): ans(w, f'D{r}', f'=C{r}/C$5')
    fmt(w, 'B5:C9', N); todo(w, 'B6:C8'); todo(w, 'C5:C5'); todo(w, 'D6:D8', '0%'); fmt(w, 'D9:D9', '0%'); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/blue-fern.xlsx', False); make(f'{o}/blue-fern-finished.xlsx', True); show(f'{o}/blue-fern-finished.xlsx')
