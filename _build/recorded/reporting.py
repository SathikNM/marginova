# Builds the Management Reporting files. Run: python reporting.py OUTDIR
import sys, random
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); DIV = ['Crisps', 'Nuts', 'Bars']
LINES = ['Revenue', 'Ingredients', 'Packaging', 'Staff', 'Transport', 'Marketing', 'Overheads']
BASE = {'Crisps': [900, 342, 81, 153, 54, 45, 72], 'Nuts': [620, 279, 43, 93, 31, 25, 50], 'Bars': [430, 163, 43, 73, 26, 43, 34]}
SEAS = [.92, .93, .97, .99, 1.02, 1.05, 1.06, 1.04, 1.05, 1.0, 1.03, 1.12]
def data():
    random.seed(11); out = []
    for m in range(12):
        for d in DIV:
            for i, l in enumerate(LINES):
                var = i in (0, 1, 2, 4); b = round(BASE[d][i] * (SEAS[m] if var else 1)); ly = round(b * .93); a = round(b * (1 + random.uniform(-.02, .02)))
                if d == 'Bars' and i in (0, 1, 2) and m >= 5: a = round(b * (1.02 + .035 * (m - 4)))
                if d == 'Bars' and i == 4 and m >= 5: a = round(b * (1 + [.2, .55, 1.0, 1.65][m - 5])) if m < 9 else a
                if d == 'Crisps' and i == 5 and m == 8: a = 17
                if d == 'Nuts' and i == 1 and m in (7, 8): a = round(b * 1.06)
                out.append([m + 1, d, l, a if m < 9 else None, b, ly])
    return out
PAGES = [('Summary', 1, 5, 'Yes'), ('P&L, whole company', 2, 4, 'Yes'), ('P&L by division', 3, 6, 'Yes'), ('P&L by office', 6, 9, 'No'), ('Balance sheet', 2, 4, 'Yes'), ('Cash', 1, 4, 'Yes'), ('Bank account list', 2, 2, 'No'), ('Revenue by customer', 5, 6, 'Yes'), ('Revenue by product code', 7, 8, 'No'), ('Travel by person', 3, 5, 'No'), ('Phone costs', 1, 2, 'No'), ('Headcount list', 3, 3, 'No'), ('Marketing by channel', 2, 4, 'No'), ('Old forecast, for reference', 3, 2, 'No'), ('Notes', 1, 1, 'No')]
DEL = [('Marlow Stores', 34, 1), ('Marlow Stores', 14, 0), ('Penn & Hale', 4, 1), ('Penn & Hale', 9, 0), ('Corner shops', 2, 1), ('Corner shops', 11, 0), ('Online', 1, 1), ('Online', 8, 0)]
def make(path, done):
    b = Book('Larkfield Snacks: a monthly pack that gets read', 'A made-up snack company for the Marginova finance courses. No real company data.', [('Old pack', '15 sections, the hours they take, and if anybody used them'), ('Data', 'Actual, budget and last year, from the accounting system. US dollars, thousands'), ('P&L page', 'Page 2 of the new pack. Change the month in B3 and everything follows'), ('Charts', 'Transport by month'), ('Why', 'Transport by division, and the deliveries behind it'), ('Comments', 'Weak comments, and better ones'), ('Checks', 'Three checks before you send it, and a plan for the first five days')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Old pack', 'Who reads all this?', 'We asked eight managers: did you use this section in the last three months?', [34, 12, 14, 22, 4, 40, 12], 'A5'); head(w, 4, ['Section', 'Pages', 'Hours to make', 'Did anybody use it?'])
    for i, x in enumerate(PAGES): put(w, 5 + i, x); w.cell(5 + i, 4).alignment = Alignment(horizontal='center')
    head(w, 4, ['What does it cost us?', 'Result'], 6)
    for r, n, f, m in ((5, 'Pages in the pack', '=SUM(B5:B19)', '0'), (6, 'Pages that somebody used', '=SUMIFS(B5:B19,D5:D19,"Yes")', '0'), (7, 'Hours a month', '=SUM(C5:C19)', '0'), (8, 'Hours for pages that nobody used', '=SUMIFS(C5:C19,D5:D19,"No")', '0'), (9, 'Share of our time', '=G8/G7', '0%')): w.cell(r, 6, n); ans(w, f'G{r}', f); todo(w, f'G{r}:G{r}', m)
    R = data(); w = b.sheet('Data', 'From the accounting system', 'US dollars, thousands. One row for each month, division and line', [10, 14, 16, 12, 12, 12], 'A5'); head(w, 4, ['Month', 'Division', 'Line', 'Actual', 'Budget', 'Last year'])
    for i, x in enumerate(R): put(w, 5 + i, x)
    e = 4 + len(R); S = lambda col, line, extra='': f'SUMIFS(Data!${col}:${col},Data!$A:$A,$B$3,Data!$C:$C,{line}{extra})'
    w = b.sheet('P&L page', 'Larkfield Snacks: profit this month', 'US dollars, thousands. Costs are positive numbers', [26, 12, 12, 14, 14, 12, 4, 12, 12, 14], None); w['A3'] = 'Month number'; w['A3'].font = Font(bold=True); w['B3'] = 9; w['C3'] = '=INDEX({"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"},B3)' ; w['B3'].fill = fill('FFE9B0')
    head(w, 5, ['', 'Actual', 'Budget', 'Better (worse)', '%', 'Look at it?']); head(w, 5, ['Year so far', 'Budget', 'Better (worse)'], 8); w['H5'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for i, l in enumerate(LINES):
        r = 6 + i; w.cell(r, 1, l); sg = '1' if i == 0 else '-1'
        ans(w, f'B{r}', '=' + S('D', f'$A{r}')); ans(w, f'C{r}', '=' + S('E', f'$A{r}'))
        w[f'H{r}'] = f'=SUMIFS(Data!$D:$D,Data!$A:$A,"<="&$B$3,Data!$C:$C,$A{r})'; w[f'I{r}'] = f'=SUMIFS(Data!$E:$E,Data!$A:$A,"<="&$B$3,Data!$C:$C,$A{r})'; w[f'J{r}'] = f'=H{r}-I{r}' if i == 0 else f'=I{r}-H{r}'
    w['A13'] = 'EBITDA'
    for c in 'BC': ans(w, f'{c}13', f'={c}6-SUM({c}7:{c}12)')
    for c in 'HI': w[f'{c}13'] = f'={c}6-SUM({c}7:{c}12)'
    w['J13'] = '=H13-I13'
    for r in range(6, 14):
        ans(w, f'D{r}', f'=B{r}-C{r}' if r in (6, 13) else f'=C{r}-B{r}'); ans(w, f'E{r}', f'=D{r}/C{r}'); ans(w, f'F{r}', f'=IF(AND(ABS(D{r})>=20,ABS(E{r})>=5%),"Look","")'); w[f'F{r}'].alignment = Alignment(horizontal='center')
    total(w, 13, 6); total(w, 13, 3, 8); todo(w, 'B6:D13'); todo(w, 'E6:E13', P); todo(w, 'F6:F13', 'General'); fmt(w, 'H6:J13', N)
    w['A15'] = 'We look at it when the difference is 20 thousand or more, and 5% or more.'; w['A15'].font = Font(italic=True, color='46527A')
    w.conditional_formatting.add('F6:F13', FormulaRule(formula=['F6="Look"'], **RED))
    w = b.sheet('Charts', 'What happened to transport?', 'US dollars, thousands', [12, 14, 14], 'A5'); head(w, 4, ['Month', 'Actual', 'Budget'])
    for i in range(9):
        r = 5 + i; w.cell(r, 1, MON[i]); 
        for c, col in (('B', 'D'), ('C', 'E')): w[f'{c}{r}'] = f'=SUMIFS(Data!${col}:${col},Data!$A:$A,{i+1},Data!$C:$C,"Transport")'
    fmt(w, 'B5:C13', N); w = b.sheet('Why', 'Where does it come from?', 'Transport, September. US dollars, thousands', [32, 16, 16, 16], 'A5'); head(w, 4, ['September by division', 'Actual', 'Budget', 'Over budget'])
    for i, d in enumerate(DIV):
        r = 5 + i; w.cell(r, 1, d)
        for c, col in (('B', 'D'), ('C', 'E')): ans(w, f'{c}{r}', f'=SUMIFS(Data!${col}:${col},Data!$A:$A,9,Data!$C:$C,"Transport",Data!$B:$B,$A{r})')
        ans(w, f'D{r}', f'=B{r}-C{r}')
    todo(w, 'B5:D7'); head(w, 10, ['Bars deliveries, September', 'Urgent?', 'Deliveries', 'Cost'])
    for i, (n, q, u) in enumerate(DEL): put(w, 11 + i, [n, 'Yes' if u else 'No', q, None]); w[f'D{11+i}'] = {('Marlow Stores', 1): 45, ('Marlow Stores', 0): 7.75}.get((n, u), {1: 1.5, 0: .5}[u] * q / (2 if u else 1) ); w[f'B{11+i}'].alignment = Alignment(horizontal='center')
    fmt(w, 'D11:D18', '#,##0.0')
    w = b.sheet('Comments', 'What do we write next to the number?', 'September. Four weak comments, and four that help', [16, 14, 52, 74], 'A5'); head(w, 4, ['Line', 'Better (worse)', 'What the old pack said', 'What we write now'])
    for i, (l, c, o, n) in enumerate([('Revenue', 6, 'Revenue is above budget due to higher sales.', 'Bars sold $72k more than planned, because Marlow Stores put them in 200 more shops. We expect the same in October.'), ('Transport', 10, 'Transport is over budget due to higher transport costs.', 'We sent 34 urgent deliveries to Marlow because the factory was late. Cost $45k. Two extra shifts from 12 October fix it.'), ('Marketing', 11, 'Marketing is under budget. Good cost control.', 'Not a saving. The Crisps campaign moved to October, so $28k comes back next month.'), ('Ingredients', 7, 'Unfavourable variance in ingredients.', 'About half comes from selling more Bars. The rest is mostly nuts, which cost more since August. We ask two new suppliers by 20 October.')]):
        r = 5 + i; w.cell(r, 1, l); w[f'B{r}'] = f"='P&L page'!D{c}"; w[f'B{r}'].number_format = N; w.cell(r, 3, o); ans(w, f'D{r}', n); w.row_dimensions[r].height = 36
        for k in 'ABCD': w[f'{k}{r}'].alignment = Alignment(wrap_text=True, vertical='center')
    todo(w, 'D5:D8', 'General')
    w = b.sheet('Checks', 'Before you send it', 'Three checks, and five days', [50, 16, 16, 14], 'A5'); head(w, 4, ['Check', 'In the pack', 'In the data', 'Result'])
    for r, n, p, q in ((5, 'EBITDA this month', "='P&L page'!B13", '=SUMIFS(Data!D:D,Data!A:A,\'P&L page\'!B3,Data!C:C,"Revenue")*2-SUMIFS(Data!D:D,Data!A:A,\'P&L page\'!B3)'), (6, 'Budget this month', "='P&L page'!C13", '=SUMIFS(Data!E:E,Data!A:A,\'P&L page\'!B3,Data!C:C,"Revenue")*2-SUMIFS(Data!E:E,Data!A:A,\'P&L page\'!B3)'), (7, 'Rows with an actual number', '=21', "=COUNTIFS(Data!A:A,'P&L page'!B3,Data!D:D,\"<>\")")): w.cell(r, 1, n); w[f'B{r}'] = p if done or r == 7 else None; ans(w, f'C{r}', q); ans(w, f'D{r}', f'=IF(ROUND(B{r}-C{r},0)=0,"OK","Stop")'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'B5:C7'); todo(w, 'D5:D7', 'General'); [w.conditional_formatting.add('D5:D7', FormulaRule(formula=[f'D5="{t}"'], **k)) for t, k in (('OK', GRN), ('Stop', RED))]
    head(w, 10, ['The first five days', 'Who', 'Hours', 'Day'])
    for i, x in enumerate([('Books are closed, download the data', 'Accounting', 2, 1), ('Paste the data, change the month, run the checks', 'You', 1, 2), ('Talk to the people behind the red lines', 'You', 3, 2), ('Write the comments and the summary', 'You', 3, 3), ('Someone else reads it', 'The CFO', 1, 4), ('Send it, one day before the meeting', 'You', 1, 5)]): put(w, 11 + i, x); [setattr(w.cell(11 + i, k), 'alignment', Alignment(horizontal='center')) for k in (2, 3, 4)]
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/larkfield-pack.xlsx', False); make(f'{o}/larkfield-pack-finished.xlsx', True); show(f'{o}/larkfield-pack-finished.xlsx')
