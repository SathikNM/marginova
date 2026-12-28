# Builds the interview practice files. Run: python interview.py OUTDIR
import sys, random
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
def sales():
    random.seed(4); P = [('A10', 12), ('B20', 25), ('C30', 40), ('D40', 8)]; o = []
    for m in range(1, 7):
        for g, k in (('North', 1.1), ('South', .9), ('West', 1)):
            for p, _ in P: o.append([m, g, p, round(random.uniform(180, 420) * k * (1 + .04 * m) * (.72 if g == 'South' and m > 3 else 1))])
    return o, P
def make(path, done):
    b = Book('Practice for your FP&A interview', 'Made-up companies for the Marginova finance courses. No real company data.', [('Test', 'An Excel test for 30 minutes'), ('Linked', 'The question about 10 dollars of depreciation'), ('Case', 'Profit is down. What happened?'), ('Stories', 'Six stories that answer twenty questions'), ('Plan', 'Ten days until the interview')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; S, PL = sales(); e = 4 + len(S)
    w = b.sheet('Test', 'You have 30 minutes', 'Units sold, January to June. Prices in US dollars', [9, 11, 11, 10, 12, 4, 50, 14, 4, 11, 10], 'A5'); head(w, 4, ['Month', 'Region', 'Product', 'Units', 'Revenue']); head(w, 4, ['Question', 'Answer'], 7); head(w, 4, ['Product', 'Price'], 10)
    for r, x in enumerate(S, 5): put(w, r, x); ans(w, f'E{r}', f'=D{r}*VLOOKUP(C{r},$J$5:$K$8,2,FALSE)')
    for r, x in enumerate(PL, 5): put(w, r, x, 10)
    for r, (n, f, g) in enumerate([('1. What’s the total revenue?', f'=SUM(E5:E{e})', N), ('2. How much comes from the South?', f'=SUMIFS(E5:E{e},B5:B{e},"South")', N), ('3. The South, January to March', f'=SUMIFS(E5:E{e},B5:B{e},"South",A5:A{e},"<=3")', N), ('4. The South, April to June', '=H6-H7', N), ('5. How much did it change?', '=H8/H7-1', P), ('6. The other two regions, how much did they change?', f'=(SUMIFS(E5:E{e},A5:A{e},">3")-H8)/(SUMIFS(E5:E{e},A5:A{e},"<=3")-H7)-1', P), ('7. The product with the most revenue', '=INDEX(J5:J8,MATCH(MAX(L5:L8),L5:L8,0))', 'General'), ('Check: do the regions add up?', f'=IF(ABS(SUMIFS(E5:E{e},B5:B{e},"North")+H6+SUMIFS(E5:E{e},B5:B{e},"West")-H5)<1,"OK","Stop")', 'General')], 5): w[f'G{r}'] = n; ans(w, f'H{r}', f); todo(w, f'H{r}:H{r}', g); w[f'H{r}'].alignment = Alignment(horizontal='right')
    w['L4'] = 'Revenue'; head(w, 4, ['Product', 'Price', 'Revenue'], 10); w.column_dimensions['L'].width = 12
    for r in range(5, 9): ans(w, f'L{r}', f'=SUMIFS($E$5:$E${e},$C$5:$C${e},J{r})')
    todo(w, f'E5:E{e}'); todo(w, 'L5:L8'); w.conditional_formatting.add('H12', FormulaRule(formula=['H12="OK"'], **GRN))
    w = b.sheet('Linked', '“Depreciation goes up by 10 dollars. What happens?”', 'US dollars. The tax rate is 25%', [40, 13, 13, 13, 44], 'B5'); head(w, 4, ['', 'Before', 'After', 'Change', 'Say it like this'])
    for r, (n, v, t) in enumerate([('Revenue', 500, ''), ('Costs', -350, ''), ('Depreciation', -50, 'It goes up by 10, so profit goes down'), ('Tax', None, 'But we pay 2.50 less tax'), ('Profit', None, 'So profit falls by 7.50, and not by 10')], 5):
        w[f'A{r}'] = n; w[f'E{r}'] = t
        if v is not None: w[f'B{r}'] = v; w[f'C{r}'] = v if r != 7 else -60
    for c in 'BC':
        for r, f in ((8, f'=-SUM({c}5:{c}7)*25%'), (9, f'=SUM({c}5:{c}8)'), (11, f'={c}9'), (12, f'=-{c}7'), (13, f'={c}11+{c}12'), (15, f'=100+{c}13'), (16, f'=400+{c}7'), (17, f'={c}15+{c}16'), (18, f'=400+{c}9'), (19, '')): f and ans(w, f'{c}{r}', f)
    for r, (n, t) in {11: ('Profit', 'The cash flow starts with the profit'), 12: ('Add back depreciation', 'It’s not cash, so we add it back'), 13: ('Cash we made', 'Cash goes up by 2.50. That’s the tax'), 15: ('Cash', 'Cash is up by 2.50'), 16: ('Machines', 'Machines are down by 10'), 17: ('What we own', 'Together, down by 7.50'), 18: ('Equity (and loans)', 'Equity is down by 7.50. It balances')}.items(): w[f'A{r}'] = n; w[f'E{r}'] = t
    for r in (5, 6, 7, 8, 9, 11, 12, 13, 15, 16, 17, 18): ans(w, f'D{r}', f'=C{r}-B{r}')
    fmt(w, 'B5:C7', N); todo(w, 'B8:C9', '#,##0.00;(#,##0.00)'); todo(w, 'B11:C13', '#,##0.00;(#,##0.00)'); todo(w, 'B15:C18', '#,##0.00;(#,##0.00)'); [todo(w, x, '+0.00;-0.00;0') for x in ('D5:D9', 'D11:D13', 'D15:D18')]; [w[f'A{r}'].__setattr__('font', Font(bold=True)) for r in (9, 13, 17, 18)]
    w = b.sheet('Case', 'A coffee chain. Profit is down. Why?', 'US dollars, thousands', [30, 13, 13, 13, 13, 13, 13], 'B5'); head(w, 4, ['', 'Last year', 'This year', '4 new shops', '20 old shops', 'Change, old shops', 'Part of the drop'])
    for r, x in enumerate([('Revenue', 12000, 12900, 900), ('Milk, beans, food', -3960, -4515, -375), ('People', -3960, -4515, -435), ('Rent', -1680, -1900, -210), ('Other costs', -720, -840, -140)], 5): put(w, r, x); ans(w, f'E{r}', f'=C{r}-D{r}'); ans(w, f'F{r}', f'=E{r}-B{r}')
    w['A10'] = 'Profit'; w['A11'] = 'Profit, % of revenue'
    for c in 'BCDEF': ans(w, f'{c}10', f'=SUM({c}5:{c}9)'); c != 'F' and ans(w, f'{c}11', f'={c}10/{c}5')
    ans(w, 'G6', '=F6/($C$10-$B$10)'); ans(w, 'G7', '=F7/($C$10-$B$10)'); w['A13'] = 'The drop in profit'; ans(w, 'B13', '=C10-B10'); w['A14'] = 'From the new shops'; ans(w, 'B14', '=D10'); w['A15'] = 'From the old shops'; ans(w, 'B15', '=F10'); w['A17'] = 'Prices up by 2% in the old shops'; ans(w, 'B17', '=E5*2%'); w['A18'] = 'If 1% of the customers leave'; ans(w, 'B18', '=-E5*1%*(1+E6/E5)'); w['A19'] = 'Together'; ans(w, 'B19', '=B17+B18')
    fmt(w, 'B5:D9', N); total(w, 10, 7); todo(w, 'E5:F9'); todo(w, 'B10:F10'); todo(w, 'B11:E11', P); todo(w, 'G6:G7', '0%'); todo(w, 'B13:B15'); todo(w, 'B17:B19')
    w = b.sheet('Stories', 'Six stories, twenty questions', 'Write four short sentences for each story', [28, 34, 36, 40, 34], 'B5'); head(w, 4, ['Story', 'The problem', 'What I did', 'What changed, with a number', 'It answers'])
    for r, x in enumerate([('A mistake that I found', 'Rent was booked twice', 'I compared every month with the one before', '$18,500 back, and a check every month', 'Attention to detail?'), ('Somebody disagreed', 'Sales didn’t trust our forecast', 'I built it again, with their numbers', 'From 14% wrong to 6% wrong', 'A conflict at work?'), ('I made it faster', '', '', '', 'What did you improve?'), ('I got it wrong', '', '', '', 'Tell me about a mistake'), ('No clear answer', '', '', '', 'How do you decide?'), ('I explained numbers', '', '', '', 'Working with other teams?')], 5):
        put(w, r, x)
        for c in 'ABCDE': w[f'{c}{r}'].alignment = Alignment(wrap_text=True, vertical='top')
        w.row_dimensions[r].height = 34
    todo(w, 'B7:D10', 'General')
    w = b.sheet('Plan', 'Ten days until the interview', 'Hours', [10, 56, 10, 12], 'A5'); head(w, 4, ['Day', 'What you do', 'Hours', 'Done?'])
    for r, x in enumerate([(1, 'Read the job ad. Mark five words that come up twice', 1), (2, 'Read about the company: how does it make money?', 1.5), (3, 'Write six stories', 2), (4, 'Excel test, with a clock', 1), (5, 'Excel test again, faster', 1), (6, 'The depreciation question, out loud', 1), (7, 'The case, on paper', 1.5), (8, 'The case, out loud to a friend', 1), (9, 'Three questions that you’ll ask them', .5), (10, 'Rest. Pack your things. Go to bed early', 0)], 5): put(w, r, x)
    w['B15'] = 'All'; ans(w, 'C15', '=SUM(C5:C14)'); todo(w, 'C15:C15', '0.0'); todo(w, 'D5:D14', 'General'); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/interview-practice.xlsx', False); make(f'{o}/interview-practice-finished.xlsx', True); show(f'{o}/interview-practice-finished.xlsx')
