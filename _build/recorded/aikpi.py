# Builds the workbook for KPI Analysis and Early Warnings with AI. Run: python aikpi.py OUTDIR
import sys, os, random, statistics as st
from datetime import date, timedelta
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
random.seed(7); g = lambda s: random.uniform(-1, 1) * s
late = [round(4 + g(.6), 1) for _ in range(16)] + [5.3, 6.1, 6.9, 7.4, 7.9, 8.3, 8.2, 8.7, 8.5, 8.9, 8.6, 9.1, 8.8, 9.0]
canc = [round((12 if i < 21 else 12 + 1.9 * (late[i - 5] - 4)) + g(1.1), 1) for i in range(30)]
food = [round(31 + g(.8), 1) for _ in range(30)]; food[8] = 33.6
ads = [round(38 + g(1.8) + (.0 if i < 12 else .3 * (i - 11)), 1) for i in range(30)]
rate = [round(4.6 + g(.07), 2) for _ in range(30)]
W = [date(2026, 3, 30) + timedelta(7 * i) for i in range(30)]; SER = [('Late deliveries, %', late), ('Cancellations, per 1,000', canc), ('Food cost, % of sales', food), ('Ads for one new customer, $', ads), ('Meal rating, out of 5', rate)]
DEP = [('North', 52000, 1901, 46100, 1706), ('East', 47500, 1852, 41800, 1672), ('South', 58300, 2215, 51200, 9382), ('West', 44200, 1627, 38900, 1440)]
WHY = [('Left the depot too late', 980), ('Wrong order of the stops', 6730), ('Traffic', 1120), ('Wrong address', 552)]
def corr(a, b): ma, mb = st.mean(a), st.mean(b); return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
def make(path, done):
    b = Book('Bluebell Meals: 30 weeks of numbers', 'A made-up company that delivers meal kits, for the Marginova finance courses. No real company data.', [('Weeks', 'All lessons: five numbers, 30 weeks'), ('Range', 'Lesson 1: what is normal?'), ('First', 'Lesson 2: which number moves first?'), ('Alarm', 'Lesson 3: when do we send a message?'), ('Depots', 'Lesson 4: where does it come from?'), ('Damage', 'Lesson 5: what did waiting cost?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Weeks', 'Five numbers, 30 weeks', 'Week 1 starts on 30 March 2026', [8, 14, 13, 15, 13, 15, 13], 'C5'); head(w, 4, ['Week', 'Starts on'] + [n for n, _ in SER])
    for i in range(30): put(w, 5 + i, [i + 1, W[i]] + [v[i] for _, v in SER]); w[f'B{5+i}'].number_format = DT
    fmt(w, 'C5:F34', '0.0'); fmt(w, 'G5:G34', '0.00'); w.row_dimensions[4].height = 46
    w = b.sheet('Range', 'What is normal?', 'From the 16 quiet weeks, 1 to 16', [30, 12, 14, 12, 12, 15, 24], 'B5'); head(w, 4, ['', 'Average', 'Usual distance', 'Normal from', 'Normal to', 'Weeks outside', 'First week outside after 16'])
    for i, (n, v) in enumerate(SER):
        r, c = 5 + i, 'CDEFG'[i]; w[f'A{r}'] = n; q = f'Weeks!{c}$5:{c}$20'; z = f'Weeks!{c}$5:{c}$34'
        for col, x in (('B', f'=AVERAGE({q})'), ('C', f'=STDEV({q})'), ('D', f'=B{r}-2*C{r}'), ('E', f'=B{r}+2*C{r}'), ('F', f'=COUNTIF({z},"<"&D{r})+COUNTIF({z},">"&E{r})')): ans(w, f'{col}{r}', x)
        lo, hi = st.mean(v[:16]) - 2 * st.stdev(v[:16]), st.mean(v[:16]) + 2 * st.stdev(v[:16]); f1 = [k + 1 for k in range(16, 30) if v[k] < lo or v[k] > hi]; ans(w, f'G{r}', f1[0] if f1 else 'None')
    todo(w, 'B5:E9', '0.00'); todo(w, 'F5:G9', '0'); w['A11'] = 'Rule: average, plus and minus two times the usual distance. In a quiet time, about 19 of 20 weeks are inside.'
    w = b.sheet('First', 'Which number moves first?', 'Late deliveries, compared with the cancellations some weeks later', [34, 17, 40], 'B5'); head(w, 4, ['Cancellations, how many weeks later?', 'How close? 0 to 1', '']);
    for k in range(9): w[f'A{5+k}'] = k; w[f'A{5+k}'].alignment = Alignment(horizontal='left'); ans(w, f'B{5+k}', f'=CORREL(Weeks!C$5:C${34-k},Weeks!D${5+k}:D$34)')
    todo(w, 'B5:B13', '0.00'); w['A15'] = 'Highest'; ans(w, 'B15', '=MAX(B5:B13)'); w['A16'] = 'How many weeks later'; ans(w, 'B16', '=INDEX(A5:A13,MATCH(B15,B5:B13,0))'); todo(w, 'B15:B15', '0.00'); todo(w, 'B16:B16', '0'); w['A18'] = '1 means that they move exactly together. 0 means that they have nothing to do with each other.'
    w = b.sheet('Alarm', 'When do we send a message?', 'One: outside the normal range. Two: outside in two weeks in a row', [8, 13, 11, 11, 4, 15, 11, 11], 'B5'); head(w, 4, ['Week', 'Late deliveries', 'One', 'Two']); head(w, 4, ['Cancellations', 'One', 'Two'], 6)
    for i in range(30):
        r = 5 + i; w[f'A{r}'] = i + 1; w[f'B{r}'] = f'=Weeks!C{r}'; w[f'F{r}'] = f'=Weeks!D{r}'
        for v, a, c, x in (('B', 'C', 'D', 5), ('F', 'G', 'H', 6)): ans(w, f'{a}{r}', f'=IF(OR({v}{r}<Range!$D${x},{v}{r}>Range!$E${x}),"Yes","")'); (ans(w, f'{c}{r}', f'=IF(AND({a}{r-1}="Yes",{a}{r}="Yes"),"Yes","")') if i else None)
    fmt(w, 'B5:B34', '0.0'); fmt(w, 'F5:F34', '0.0'); [todo(w, x, 'General') for x in ('C5:D34', 'G5:H34')]
    for x in ('C5:D34', 'G5:H34'): w.conditional_formatting.add(x, FormulaRule(formula=[f'{x[:2]}="Yes"'], **RED))
    for r in range(5, 35):
        for c in 'CDGH': w[f'{c}{r}'].alignment = Alignment(horizontal='center')
    w = b.sheet('Depots', 'Where are the late deliveries?', 'Before: weeks 1 to 16. After: weeks 17 to 30', [30, 13, 12, 13, 12, 12, 12, 40], 'B5'); head(w, 4, ['Depot', 'Before: all', 'Late', 'After: all', 'Late', 'Before, %', 'After, %', 'Note in the file'])
    for i, r_ in enumerate(DEP): r = 5 + i; put(w, r, list(r_)); ans(w, f'F{r}', f'=C{r}/B{r}'); ans(w, f'G{r}', f'=E{r}/D{r}')
    w['A9'] = 'All'; [w.__setitem__(f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCDE']; ans(w, 'F9', '=C9/B9'); ans(w, 'G9', '=E9/D9'); total(w, 9, 8); fmt(w, 'B5:E9', N); todo(w, 'F5:G9', P); w['H7'] = 'New software for the routes since 20 July'
    head(w, 12, ['South, weeks 17 to 30: why late?', 'Deliveries', 'Share'])
    for i, (t, v) in enumerate(WHY): put(w, 13 + i, [t, v]); ans(w, f'C{13+i}', f'=B{13+i}/B$17')
    w['A17'] = 'All'; w['B17'] = '=SUM(B13:B16)'; total(w, 17, 3); fmt(w, 'B13:B17', N); todo(w, 'C13:C16', P)
    w = b.sheet('Damage', 'What did waiting cost?', 'Customers who left, more than usual', [46, 14, 14, 16], 'B5'); head(w, 4, ['Week', 'Cancellations', 'More than usual', 'Customers'])
    for i in range(9): r = 5 + i; w[f'A{r}'] = 22 + i; w[f'A{r}'].alignment = Alignment(horizontal='left'); w[f'B{r}'] = f'=Weeks!D{26+i}'; ans(w, f'C{r}', f'=B{r}-Range!$B$6'); ans(w, f'D{r}', f'=C{r}*$B$16/1000')
    w['A14'] = 'All'; ans(w, 'C14', '=SUM(C5:C13)'); ans(w, 'D14', '=SUM(D5:D13)'); total(w, 14, 4); put(w, 16, ['Customers', 18000]); put(w, 17, ['One customer brings us each month, dollars', 21]); put(w, 18, ['A customer usually stays, months', 8]); w['A20'] = 'It cost us, dollars'; ans(w, 'B20', '=D14*B17*B18'); w['A21'] = 'Repaired in week 20: weeks 25 to 30 saved'; ans(w, 'B21', '=SUM(D8:D13)*B17*B18')
    fmt(w, 'B5:B13', '0.0'); todo(w, 'C5:C13', '0.0'); todo(w, 'D5:D13', N); w['C14'].number_format = '0.0'; w['D14'].number_format = N; w['B16'].number_format = N; todo(w, 'B20:B21'); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/bluebell.xlsx', False); make(f'{o}/bluebell-finished.xlsx', True); show(f'{o}/bluebell-finished.xlsx')
