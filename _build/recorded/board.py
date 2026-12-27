# Builds the Board Reporting files: two workbooks and the finished board pack. Run: python board.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment
from book import *
D1 = '#,##0.0;(#,##0.0);-'; RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
OLD = [('Agenda', 1), ('Letter from the CEO', 3), ('P&L by month, 12 columns', 5), ('P&L by product', 4), ('Balance sheet', 3), ('Cash flow', 3), ('Revenue against budget', 2), ('Revenue by country', 2), ('Revenue by day of the week', 2), ('Tent margin by month', 2), ('Marketing spend by channel', 3), ('Website visits', 2), ('Social media followers', 1), ('Warehouse photos', 1), ('Hiring by department', 2), ('Staff survey', 3), ('IT projects', 3), ('Cash against the bank limit', 2), ('Forecast for the full year', 3), ('Risks, all 31 of them', 6), ('Price rise: we need a decision', 4), ('Any other business', 1)]
YES = {'Revenue against budget', 'Tent margin by month', 'Cash against the bank limit', 'Forecast for the full year', 'Price rise: we need a decision'}
def make(path, done):
    b = Book('Pellwick Outdoor: board pack, first quarter 2028', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands, unless a sheet says otherwise'), ('Old pack', 'Every page of the last board pack. Which ones help the board decide something?'), ('Quarter', 'January to March 2028 against budget'), ('Headline', 'What we write on page one'), ('Tents', 'Price and cost of one tent, by month'), ('Options', 'What we can do about it, and what it is worth'), ('What if', 'The answer to the first question you will get')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Old pack', 'The last board pack: 22 pages', 'Write Yes if the page helps the board to decide something', [40, 16, 22, 4, 34, 12], 'A5'); head(w, 4, ['Page', 'Minutes to read', 'Helps a decision?'])
    for i, (n, m) in enumerate(OLD): put(w, 5 + i, [n, m]); ans(w, f'C{5+i}', 'Yes' if n in YES else 'No'); w[f'C{5+i}'].alignment = Alignment(horizontal='center')
    todo(w, 'C5:C26', 'General')
    for r, t, f in ((5, 'Pages', '=COUNTA(A5:A26)'), (6, 'Pages that help', '=COUNTIF(C5:C26,"Yes")'), (7, 'Minutes to read it all', '=SUM(B5:B26)'), (8, 'Minutes that help', '=SUMIFS(B5:B26,C5:C26,"Yes")')): w.cell(r, 5, t); ans(w, f'F{r}', f)
    todo(w, 'F5:F8', '0'); w.conditional_formatting.add('A5:C26', FormulaRule(formula=['$C5="Yes"'], fill=fill('DDF3E4')))
    w = b.sheet('Quarter', 'January to March 2028', 'US dollars, thousands. A minus in the last column makes profit lower.', [34, 13, 13, 16], 'B5'); head(w, 4, ['', 'Actual', 'Budget', 'Effect on profit'])
    Q = [('Tents', 1610, 1650), ('Packs', 905, 790), ('Parts and repairs', 990, 980), ('Revenue', '=SUM(@5:@7)', None), ('Cost of tents', -1159, -1089), ('Cost of packs', -679, -593), ('Cost of parts and repairs', -312, -309), ('Gross profit', '=SUM(@8:@11)', None), ('Operating costs', -1324, -1333), ('EBITDA', '=@12+@13', None)]
    for i, (n, a, u) in enumerate(Q):
        r = 5 + i; w.cell(r, 1, n)
        for c, v in (('B', a), ('C', u)): w[f'{c}{r}'] = a.replace('@', c) if isinstance(a, str) else v
        ans(w, f'D{r}', f'=B{r}-C{r}')
        if isinstance(a, str): total(w, r, 4)
    todo(w, 'D5:D14'); fmt(w, 'B5:C14', N); put(w, 16, ['Tents sold', 4025, 4125]); put(w, 17, ['Cost of one tent, dollars', '=-B9/B16*1000', '=-C9/C16*1000']); put(w, 18, ['Tent margin', '=(B5+B9)/B5', '=(C5+C9)/C5']); fmt(w, 'B16:C17', N); fmt(w, 'B18:C18', '0%')
    head(w, 20, ['Why EBITDA is 65 lower', 'Effect'])
    for i, (n, f) in enumerate([('Tents cost us more', '=B9+B16*C17/1000'), ('We sold fewer tents', '=(B16-C16)*(C5+C9)/C16'), ('We sold more packs', '=D6+D10'), ('Parts and repairs', '=D7+D11'), ('We spent less', '=D13')]): r = 21 + i; w.cell(r, 1, n); ans(w, f'B{r}', f)
    put(w, 26, ['Total', '=SUM(B21:B25)']); total(w, 26, 2); todo(w, 'B21:B25'); fmt(w, 'B26:B26', N)
    w = b.sheet('Headline', 'Page one', 'If they read only this, do they know what to do?', [20, 110])
    H = [('Before', 'Q1 revenue was $3,505k, 2.5% above budget, driven by packs (+14.6%), partly offset by tents (-2.4%). Gross margin was 38.7% compared to a budget of 41.8%. EBITDA was $31k versus $96k. Operating costs were slightly favourable.'), None, ('Headline', 'We sell more and earn less. If we do nothing, we break our promise to the bank in December.'), ('What happened', 'Our tent supplier raised prices by 9% in January. That cost us $96k in three months, and it will cost $360k more by December.'), ('What it means', 'Full-year EBITDA falls from $1,031k to $606k. The bank wants at least $750k.'), ('What we want', 'Two decisions today: raise tent prices by $20 from 1 June, and buy from a second supplier from September. Together they bring EBITDA back to $804k.')]
    for i, x in enumerate(H):
        if x: r = 4 + i; w.cell(r, 1, x[0]).font = Font(bold=True); w.cell(r, 2, x[1] if done or i == 0 else None).alignment = Alignment(wrap_text=True, vertical='center'); w.cell(r, 1).alignment = Alignment(vertical='center'); w.row_dimensions[r].height = 44
    for r in range(6, 10): w[f'B{r}'].fill = fill(TODO)
    w = b.sheet('Tents', 'What one tent costs us', 'US dollars for one tent', [16, 13, 13, 13], 'A5'); head(w, 4, ['Month', 'We sell it for', 'It costs us', 'We keep'])
    cost = [262, 263, 262, 264, 263, 264, 265, 264, 263, 264, 265, 264, 287, 288, 289]
    for i, k in enumerate(cost): r = 5 + i; w.cell(r, 1, dt.date(2027 + i // 12, i % 12 + 1, 1).strftime('%b %y')); w[f'B{r}'] = 400; w[f'C{r}'] = k; ans(w, f'D{r}', f'=B{r}-C{r}')
    todo(w, 'D5:D19')
    w = b.sheet('Options', 'What can we do about it?', 'US dollars, thousands, unless the line says dollars', [58, 14, 5, 50, 14]); head(w, 4, ['If we do nothing', '2028']); head(w, 4, ['What we assume', 'Number'], 4)
    for i, (n, v, m) in enumerate([('Tents still to sell, April to December', 15000, N), ('Extra cost of each tent, dollars', 24, N), ('Price rise, dollars', 20, N), ('Tents sold after 1 June', 11000, N), ('Buyers we lose because of the price', .06, '0%'), ('What we keep on a tent today, dollars', 112, N), ('Tents from the second supplier, from September', 5000, N), ('They are cheaper by, dollars', 18, N), ('Cost of changing, once', 25, N), ('The bank wants EBITDA of at least', 750, N)]): put(w, 5 + i, [n, v], 4); w[f'E{5+i}'].number_format = m
    O = [(5, 'Budget EBITDA for the year', 1031, 0), (6, 'First quarter, already lost', '=Quarter!D14', 1), (7, 'Tents keep costing more', '=-E5*E6/1000', 1), (8, 'EBITDA if we do nothing', '=SUM(B5:B7)', 0), (9, 'Room above the bank’s limit', '=B8-E14', 0), (12, 'Higher price on the tents we still sell', '=E8*(1-E9)*E7/1000', 1), (13, 'Buyers we lose', '=-E8*E9*E10/1000', 1), (14, 'A. Raise tent prices from 1 June', '=B12+B13', 0), (15, 'B. Second supplier from September', '=E11*E12/1000-E13', 1), (18, 'Only A', '=B8+B14', 1), (19, 'Only B', '=B8+B15', 1), (20, 'A and B', '=B8+B14+B15', 1), (21, 'Room above the limit with both', '=IF(B20="","",B20-E14)', 0)]
    head(w, 11, ['What each option is worth', '2028']); head(w, 17, ['EBITDA for the year', '2028'])
    if not done: w['B14'] = None
    for r, n, f, t in O:
        w.cell(r, 1, n)
        if done or not t: w[f'B{r}'] = f
        w[f'B{r}'].number_format = N
        if t: todo(w, f'B{r}:B{r}')
    for r in (8, 14, 21): total(w, r, 2)
    for rg in ('B8:B8', 'B18:B20'): w.conditional_formatting.add(rg, FormulaRule(formula=[f'AND({rg[:rg.index(":")]}<>"",{rg[:rg.index(":")]}<$E$14)'], **RED))
    w = b.sheet('What if', 'What if we lose more buyers than we think?', 'EBITDA for the year with both options. US dollars, thousands', [38, 14, 18, 16], 'A5'); head(w, 4, ['Buyers we lose', 'EBITDA', 'Room above limit', 'OK with the bank?'])
    for i, x in enumerate([0, .03, .06, .09, .12, .15]):
        r = 5 + i; w[f'A{r}'] = x; w[f'A{r}'].number_format = '0%'; w[f'A{r}'].alignment = Alignment(horizontal='left')
        ans(w, f'B{r}', f'=Options!$B$8+Options!$B$15+Options!$E$8*((1-A{r})*Options!$E$7-A{r}*Options!$E$10)/1000'); ans(w, f'C{r}', f'=B{r}-Options!$E$14'); ans(w, f'D{r}', f'=IF(C{r}>=0,"OK","No")'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'B5:C10'); todo(w, 'D5:D10', 'General'); w.conditional_formatting.add('B5:D10', FormulaRule(formula=['AND($C5<>"",$C5<0)'], **RED)); w['A12'] = 'We can lose this share, and still be OK'; ans(w, 'B12', '=(Options!B8+Options!B15+Options!E8*Options!E7/1000-Options!E14)/(Options!E8*(Options!E7+Options!E10)/1000)'); todo(w, 'B12:B12', P)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/pellwick-board.xlsx', False); make(f'{o}/pellwick-board-finished.xlsx', True); show(f'{o}/pellwick-board-finished.xlsx')
