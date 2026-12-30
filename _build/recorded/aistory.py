# Builds the workbook for Turn Numbers into a Story with AI. Run: python aistory.py OUTDIR
import sys
from book import *
DAYS = [('Monday', 6240, 5410, 8, 1050), ('Tuesday', 5980, 4576, 8, 1050), ('Wednesday', 8900, 8320, 8, 1050), ('Thursday', 9100, 8900, 8, 1050), ('Friday', 19300, 18900, 11, 1700), ('Saturday', 27800, 27500, 11, 1700), ('Sunday', 22600, 21900, 11, 1700)]
M = ['December', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November']
L = [11900, 9100, 8300, 8600, 7700, 6900, 6500, 7400, 8100, 7200, 8620, 9600]; T = [11100, 8450, 7700, 7950, 7100, 6250, 5900, 9100, 9000, 6300, 7806, 8850]; SN = [3.12, 3.08, 3.15, 4.12, 4.35, 4.44, 4.42, 4.49, 4.45, 4.52, 4.54, None]
V0, V1 = sum(d[1] for d in DAYS), sum(d[2] for d in DAYS); assert (V0, V1) == (sum(L), sum(T)) == (99920, 95506), (sum(L), sum(T))
sn = [round(a * b) for a, b in zip(T, SN) if b]; sn.append(round(V1 * 4.05) - sum(sn)); print('last month snack', sn[-1] / T[-1])
def book(path, done):
    b = Book('Lantern Cinema: numbers for a story', 'A made-up cinema with three screens, for the Marginova finance courses. No real company data.', [('Year', 'Lesson 1: what happened, and so what?'), ('Small', 'Lesson 2: make the numbers small'), ('Tuesday', 'Lesson 3: the choice'), ('Bridge', 'Lesson 5: what really changed the profit?'), ('Months', 'Lesson 5: the tempting part'), ('Days', 'Visitors for each day of the week')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Year', 'Two years at the Lantern', 'Each year runs from December to November. US dollars', [44, 14, 14, 14], 'B5'); head(w, 4, ['', 'Last year', 'This year', 'Change'])
    for r, x in ((5, ['Visitors', '=Days!B12', '=Days!C12']), (6, ['Ticket, average', 9.6, 9.8]), (7, ['Snacks and drinks per visitor', 3.1, 4.05]), (8, ['Film companies take, % of the ticket', .5, .5]), (9, ['Popcorn and drinks cost us, % of their price', .25, .25])): put(w, r, x); w[f'D{r}'] = f'=C{r}-B{r}'
    w['A11'] = 'What’s left from one visitor'; w['A12'] = 'What’s left from all visitors'; w['A13'] = 'Staff and power on open days'; w['A14'] = 'Rent, office, insurance'; w['A15'] = 'Profit'
    for c, q, o in (('B', '=52*SUM(Days!E5:E11)', 226000), ('C', '=52*SUM(Days!E5:E11)', 231000)):
        ans(w, f'{c}11', f'={c}6*(1-{c}8)+{c}7*(1-{c}9)'); ans(w, f'{c}12', f'={c}5*{c}11'); w[f'{c}13'] = q; w[f'{c}14'] = o; ans(w, f'{c}15', f'={c}12-{c}13-{c}14')
    for r in range(11, 16): w[f'D{r}'] = f'=C{r}-B{r}' if r in (13, 14) else None; (ans(w, f'D{r}', f'=C{r}-B{r}') if r not in (13, 14) else None)
    w['A17'] = 'Snacks: how much more did they bring?'; ans(w, 'C17', '=C5*D7*(1-C9)'); w['A18'] = 'Profit without that'; ans(w, 'C18', '=C15-C17')
    fmt(w, 'B5:D5', N); fmt(w, 'B6:D7', '0.00'); fmt(w, 'B8:D9', '0%'); fmt(w, 'B13:D14', N); todo(w, 'B11:D11', '0.00'); todo(w, 'B12:D12'); todo(w, 'B15:D15'); todo(w, 'C17:C18')
    w = b.sheet('Small', 'Make it small', 'A number that you can see in your head', [46, 14, 44], 'B5'); head(w, 4, ['', 'Number', 'Say it like this'])
    for r, t, v, f, s in ((5, 'Visitors on a normal Tuesday', '=Days!C6/52', '0', '88 people. On eight shows'), (6, 'Visitors in one show on Tuesday', '=B5/8', '0', '11 people. One football team'), (7, 'Seats in one room, average', 107, '0', ''), (8, 'Empty seats, of 10', '=10-10*B6/B7', '0', 'Nine of ten seats are empty'), (9, 'Rent, office and insurance, each day', '=Year!C14/364', '0', '635 dollars, before the first guest comes'), (10, 'Visitors that we need to pay for that', '=B9/Year!C11', '0', '80 people, and then we haven’t paid any staff'), (11, 'Profit from one visitor, dollars', '=Year!C15/Year!C5', '0.00', '46 cents. Less than a handful of popcorn')):
        w[f'A{r}'] = t; (w.__setitem__(f'B{r}', v) if r == 7 else ans(w, f'B{r}', v)); ans(w, f'C{r}', s); w[f'B{r}'].number_format = f; (None if r == 7 else todo(w, f'B{r}:B{r}', f)); todo(w, f'C{r}:C{r}', 'General')
    if not done: w['B9'] = None
    w = b.sheet('Tuesday', 'What do we do with Tuesday?', 'Dollars for one Tuesday', [46, 16, 16], 'B5'); head(w, 4, ['', 'As it is today', 'Rent it out']); w['A5'] = 'Visitors'; w['B5'] = '=Days!C6/52'; w['A6'] = 'Money from visitors, or rent from the school'; ans(w, 'B6', '=B5*(4.9+3.0375)'); w['C6'] = 900; w['A7'] = 'Staff and power'; w['B7'] = 1050; w['C7'] = 160; w['A8'] = 'What’s left'; ans(w, 'B8', '=B6-B7'); ans(w, 'C8', '=C6-C7'); total(w, 8, 3); w['A10'] = 'Better by, one Tuesday'; ans(w, 'B10', '=C8-B8'); w['A11'] = 'Better by, one year'; ans(w, 'B11', '=B10*52'); fmt(w, 'B5:C8', N); todo(w, 'B6:B6'); todo(w, 'B8:C8'); todo(w, 'B10:B11'); w['A13'] = 'The language school next door wants the whole house each Tuesday, for one year. Offer from 19 November 2026.'
    w = b.sheet('Bridge', 'From last year’s profit to this year’s', 'Dollars', [46, 16], 'B5'); head(w, 4, ['', 'Dollars'])
    for r, t, v in ((5, 'Profit, last year', '=99920*(4.8+2.325)-52*SUM(Days!E5:E11)-226000'), (6, 'Fewer visitors', '=(Year!C5-Year!B5)*(4.8+2.325)'), (7, 'More snacks per visitor', '=Year!C5*(Year!C7-Year!B7)*0.75'), (8, 'Higher ticket price', '=Year!C5*(Year!C6-Year!B6)*0.5'), (9, 'Higher rent', '=Year!B14-Year!C14'), (10, 'Profit, this year', '=SUM(B5:B9)')): w[f'A{r}'] = t; ans(w, f'B{r}', v)
    total(w, 10, 2); todo(w, 'B5:B10')
    w = b.sheet('Months', 'Month by month', 'A new popcorn machine and a menu with popcorn and a drink since 1 March', [16, 13, 13, 13, 15, 15], 'B5'); head(w, 4, ['Month', 'Visitors last year', 'Visitors this year', 'Change', 'Snacks, dollars', 'Per visitor'])
    for i in range(12): r = 5 + i; put(w, r, [M[i], L[i], T[i], None, sn[i]]); ans(w, f'D{r}', f'=C{r}/B{r}-1'); ans(w, f'F{r}', f'=E{r}/C{r}')
    w['A17'] = 'All'; [w.__setitem__(f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BCE']; ans(w, 'D17', '=C17/B17-1'); ans(w, 'F17', '=E17/C17'); total(w, 17, 6); fmt(w, 'B5:C17', N); fmt(w, 'E5:E17', N); todo(w, 'D5:D17', '0.0%'); todo(w, 'F5:F17', '0.00')
    w['A19'] = 'July and August: we showed the one film that everybody wanted to see.'
    w = b.sheet('Days', 'Visitors for each day of the week', '52 weeks', [16, 14, 14, 14, 20], 'B5'); head(w, 4, ['Day', 'Last year', 'This year', 'Shows a day', 'Staff and power, one day'])
    for i, d in enumerate(DAYS): put(w, 5 + i, list(d))
    w['A12'] = 'All'; w['B12'] = '=SUM(B5:B11)'; w['C12'] = '=SUM(C5:C11)'; total(w, 12, 5); fmt(w, 'B5:E12', N); b.save(path)
if __name__ == '__main__':
    import os; o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/lantern.xlsx', False); book(f'{o}/lantern-finished.xlsx', True); show(f'{o}/lantern-finished.xlsx')
