# Builds the workbook for Pricing and Margin Decisions with AI: Saltmarsh Candles. Run: python aiprice.py OUTDIR
import sys, os, random
from book import *
CUS = [('Home chain, 60 shops', 240000, .22, 9600, 14000, 12000), ('Department stores', 160000, .15, 6000, 8000, 6000), ('Online shop', 130000, .12, 7800, 11000, 0), ('Garden centres', 110000, .08, 3500, 2000, 2000), ('Small gift shops', 100000, .03, 5000, 1000, 0), ('Hotels', 90000, .10, 2000, 0, 0), ('Museum shops', 50000, .05, 1800, 500, 500), ('Market traders', 30000, 0, 0, 0, 0)]
PRO = [('Classic candle', 10, 5, 40000, 34000), ('Big jar', 18, 9.9, 12000, 11000), ('Refill', 6, 4.5, 10000, 34000), ('Gift box', 30, 18, 5000, 5600)]
# 40 comments: product, about the price?, texts
C = {'Classic candle': (3, ['It’s got a bit expensive, but I love the smell.', 'I bought it for 8 dollars last year.', 'Nice, but not cheap.', 'Burns for a very long time.', 'My sister wants one, too.', 'The lavender is perfect.', 'The wick was too short.', 'Smells like my grandmother’s garden.', 'Beautiful label.', 'I always have two at home.', 'The glass was broken.', 'Please make one with pine.', 'A lovely present.', 'It smells stronger than before.']),
     'Big jar': (1, ['A lot of money for a candle.', 'I reuse the jar for pasta.', 'It lasts the whole winter.', 'The lid doesn’t close well.', 'Looks great on the table.', 'Too heavy to send.', 'The best one you have.', 'More colours, please.', 'Burned to the end without smoke.']),
     'Refill': (7, ['The supermarket has it for 4 dollars.', 'Six dollars for some wax?', 'I’d buy more if it was cheaper.', 'Cheaper online.', 'The price is just okay.', 'Why isn’t it much cheaper than the candle?', 'I only buy it when it’s on sale.', 'Easy to change.', 'Good for the planet.', 'It didn’t fit into my old glass.']),
     'Gift box': (0, ['My mother cried. In a good way.', 'So beautiful, I didn’t want to open it.', 'I needed a present quickly, perfect.', 'Four of them for my team.', 'The ribbon is lovely.', 'Please make a small one.', 'It arrived one day late.'])}
SHOP = [(210, 204), (188, 186), (240, 231), (175, 175), (160, 158), (225, 219), (198, 190), (205, 204), (180, 176), (232, 226), (190, 188), (197, 195)], [(205, 221), (190, 202), (236, 250), (170, 184), (165, 176), (228, 245), (195, 209), (200, 214), (182, 193), (230, 248), (185, 199), (194, 206)]
NEW = [(36000, 0), (26000, .02), (22000, .03), (20000, .06), (19000, .06), (16000, .06), (9000, .06), (6000, .06)]
def book(path, done):
    b = Book('Saltmarsh Candles', 'A made-up company that makes candles, for the Marginova finance courses. In dollars.', [('Customers', 'Lesson 1: what’s left of the price?'), ('Products', 'Lesson 2: more sales, less margin'), ('Increase', 'Lesson 3: how many customers can we lose?'), ('Comments', 'Lesson 3: 40 comments'), ('Test', 'Lesson 4: 24 shops, eight weeks'), ('Arrived', 'Lesson 5: how much of the 6% has arrived?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Customers', 'What’s left of the price?', 'This year. Making the candles costs 58.5% of the list price', [26, 14, 12, 14, 12, 12, 14, 14, 12], 'A5'); head(w, 4, ['Customer', 'At list price', 'Discount', 'Free delivery', 'Returns', 'Displays', 'Making it', 'Left over', 'Left, %'])
    for i, r in enumerate(CUS): k = 5 + i; put(w, k, [*r, f'=B{k}*$B$15']); ans(w, f'H{k}', f'=B{k}*(1-C{k})-SUM(D{k}:G{k})'); ans(w, f'I{k}', f'=H{k}/B{k}')
    w['A13'] = 'Together'
    for c in 'BDEFG': w[f'{c}13'] = f'=SUM({c}5:{c}12)'
    ans(w, 'H13', '=SUM(H5:H12)'); ans(w, 'I13', '=H13/B13'); total(w, 13, 9); w['A15'] = 'Making it, share of list price'; w['B15'] = .585; w['B15'].font = Font(color='1F4FD8'); fmt(w, 'B15:B15', '0.0%'); fmt(w, 'B5:B13', N); fmt(w, 'C5:C12', '0%'); fmt(w, 'D5:G13', '#,##0;-#,##0;-'); todo(w, 'H5:H13', N); todo(w, 'I5:I13', '0.0%')
    w = b.sheet('Products', 'More sales, less margin', 'At list price. No price and no cost has changed', [22, 10, 10, 14, 14, 14, 14, 14, 14, 12], 'A5'); head(w, 4, ['Product', 'Price', 'Cost', 'Pieces, last year', 'Pieces, this year', 'Sales, last year', 'Sales, this year', 'Margin, last year', 'Margin, this year', 'Margin, %'])
    for i, r in enumerate(PRO):
        k = 5 + i; put(w, k, list(r))
        for c, f in zip('FGHIJ', (f'=B{k}*D{k}', f'=B{k}*E{k}', f'=(B{k}-C{k})*D{k}', f'=(B{k}-C{k})*E{k}', f'=(B{k}-C{k})/B{k}')): ans(w, f'{c}{k}', f)
    w['A9'] = 'Together'
    for c in 'FGHI': ans(w, f'{c}9', f'=SUM({c}5:{c}8)')
    w['A11'] = 'Margin, last year'; ans(w, 'B11', '=H9/F9'); w['A12'] = 'Margin, this year'; ans(w, 'B12', '=I9/G9')
    total(w, 9, 10); fmt(w, 'B5:C8', '0.00'); fmt(w, 'D5:E8', N); todo(w, 'F5:I9', N); todo(w, 'J5:J8', '0%'); todo(w, 'B11:B12', '0.0%')
    w = b.sheet('Increase', 'How many pieces can we lose?', 'Before a higher price brings less money than today', [22, 12, 18, 22, 16, 16, 18], 'A5'); head(w, 4, ['Product', 'Margin', 'Price goes up by', 'Pieces we can lose', 'Comments', 'About the price', 'Do it?'])
    for i, r in enumerate(PRO): k = 5 + i; w[f'A{k}'] = r[0]; w[f'B{k}'] = f'=Products!J{k}' if done else round(1 - r[2] / r[1], 2); w[f'C{k}'] = .06; ans(w, f'D{k}', f'=C{k}/(B{k}+C{k})'); ans(w, f'E{k}', f'=COUNTIF(Comments!$B$5:$B$44,A{k})'); ans(w, f'F{k}', f'=COUNTIFS(Comments!$B$5:$B$44,A{k},Comments!$D$5:$D$44,"yes")'); ans(w, f'G{k}', 'No' if r[0] == 'Refill' else 'Yes, test it')
    fmt(w, 'B5:C8', '0%'); todo(w, 'D5:D8', '0.0%'); todo(w, 'E5:F8', '0'); todo(w, 'G5:G8', 'General')
    w = b.sheet('Comments', '40 comments from customers', 'From the online shop, without names', [8, 18, 60, 18], 'A5'); head(w, 4, ['No.', 'Product', 'Comment', 'About the price?']); L = [(p, t, i < n) for p, (n, ts) in C.items() for i, t in enumerate(ts)]; assert len(L) == 40; random.Random(3).shuffle(L)
    for i, (p, t, y) in enumerate(L): put(w, 5 + i, [i + 1, p, t]); ans(w, f'D{5+i}', 'yes' if y else 'no')
    todo(w, 'D5:D44', 'General')
    w = b.sheet('Test', '24 shops, eight weeks', 'Classic candle, pieces. 12 shops with the new price (10.60), and 12 with the old one (10.00). Drawn by chance', [14, 16, 16, 4, 14, 16, 16], 'A6'); w['A4'] = 'New price'; w['E4'] = 'Old price'; head(w, 5, ['Shop', '8 weeks before', '8 weeks after']); head(w, 5, ['Shop', '8 weeks before', '8 weeks after'], 5)
    for i, (a, z) in enumerate(zip(*SHOP)): put(w, 6 + i, [f'N{i+1:02d}', *a]); put(w, 6 + i, [f'O{i+1:02d}', *z], 5)
    w['A18'] = 'Together'; w['E18'] = 'Together'; w['A19'] = 'Change'; w['E19'] = 'Change'
    for c in 'BCFG': ans(w, f'{c}18', f'=SUM({c}6:{c}17)')
    ans(w, 'C19', '=C18/B18-1'); ans(w, 'G19', '=G18/F18-1')
    for k, (t, f) in enumerate([('Pieces without a new price', '=B18*(1+G19)'), ('What the new price does', '=C18/B21-1'), ('Margin without it, dollars', '=B21*(10-5)'), ('Margin with it, dollars', '=C18*(10.6-5)'), ('Better by', '=B24-B23')], 21): w[f'A{k}'] = t; ans(w, f'B{k}', f)
    w.column_dimensions['A'].width = 28; fmt(w, 'B6:C17', '0'); fmt(w, 'F6:G17', '0'); todo(w, 'B18:C18', N); todo(w, 'F18:G18', N); todo(w, 'C19:C19', '0.0%;-0.0%'); todo(w, 'G19:G19', '0.0%;-0.0%'); todo(w, 'B21:B21', N); todo(w, 'B22:B22', '0.0%;-0.0%'); todo(w, 'B23:B25', N)
    w = b.sheet('Arrived', 'How much of the 6% has arrived?', 'January to March 2027, without refills.', [26, 20, 16, 16, 16], 'A5'); head(w, 4, ['Customer', 'Sales, old price', 'Increase, really', 'Plan, 6%', 'Arrived'])
    for i, (r, n) in enumerate(zip(CUS, NEW)): k = 5 + i; put(w, k, [r[0], *n]); ans(w, f'D{k}', f'=B{k}*6%'); ans(w, f'E{k}', f'=B{k}*C{k}')
    w['A13'] = 'Together'; w['B13'] = '=SUM(B5:B12)'; ans(w, 'C13', '=E13/B13'); ans(w, 'D13', '=SUM(D5:D12)'); ans(w, 'E13', '=SUM(E5:E12)'); w['A15'] = 'Missing'; ans(w, 'B15', '=D13-E13'); total(w, 13, 5); fmt(w, 'B5:B13', N); fmt(w, 'C5:C12', '0%'); todo(w, 'C13:C13', '0.0%'); todo(w, 'D5:E13', N); todo(w, 'B15:B15', N); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/saltmarsh.xlsx', False); book(f'{o}/saltmarsh-finished.xlsx', True); show(f'{o}/saltmarsh-finished.xlsx')
