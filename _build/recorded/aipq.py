# Builds the files for Power Query with AI: seven CSV exports, and the workbook. The clean tables are what the queries give. Run: python aipq.py OUTDIR
import sys, os, math, zipfile, io
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
SH = ['Harbour', 'Hillside', 'Millbrook', 'Westgate']; CA = ['Plants', 'Tools', 'Furniture', 'Café']; MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
B0 = {'Harbour': [42, 18, 26, 14], 'Hillside': [30, 12, 34, 10], 'Millbrook': [36, 15, 17, 9], 'Westgate': [25, 10, 14, 7]}; SE = [.45, .55, .95, 1.4, 1.6, 1.35, 1.05, .9, .8, .7, .5, .6]; CF = [.8, .85, .95, 1, 1.1, 1.15, 1.2, 1.2, 1, .95, .85, 1]
bud = lambda s, c, m: round(B0[s][CA.index(c)] * 1000 * (CF if c == 'Café' else SE)[m - 1] / 100) * 100
def act(s, c, m):
    n = SH.index(s) * 40 + CA.index(c) * 9 + m; v = bud(s, c, m) * (1.02 + .05 * math.sin(n * 2.4))
    if s == 'Hillside' and c == 'Furniture' and m >= 4: v *= .6
    return round(v + (n * 37 % 100) / 100, 2)
f2 = lambda v: f'{v:,.2f}'
def raw(m, jl=None):  # the export of one month, row by row
    amt = 'Net amount' if m == 4 else 'Amount'; R = [['Fernwood Garden Centres', '', ''], [f'Sales report, {MN[m-1]} 2026', '', ''], ['US dollars', '', ''], ['Shop', 'Category', amt]]; T = 0
    J = {(r[0], CA[i % 4]): r for i, r in enumerate(jl or [])}
    for s in (JUL if jl else SH):
        t = 0
        for i, c in enumerate(CA): v = J[s, c][2] if jl else act(s, c, m); c = J[s, c][1] if jl else c; t += v; R.append([s if i == 0 else '', c, f2(v)])
        R.append(['', 'Total', f2(t)]); T += t
    return R + [['All shops', 'Total', f2(T)]]
JUL = ['Harbour', 'Hillside', 'Lakeside', 'Millbrook', 'Westgate']
B7 = {'Plants': 21400, 'Tools': 8900, 'Furniture': 15300, 'Café': 9200}
def jul():  # the export for July: a new shop, and a new till in Westgate that writes Cafe
    return [(s, 'Cafe' if s == 'Westgate' and c == 'Café' else c, B7[c] + .4 if s == 'Lakeside' else act(s, c, 7)) for s in JUL for c in CA]
IT = {'Coffee': 3.5, 'Tea': 2.9, 'Cake': 4.2, 'Sandwich': 6.8}
TL = '0902Coffee 0902Coffee 0914Tea 0921Cake 0921Coffee 0935Coffee 0948Sandwich 1003Coffee 1003Coffee 1003Cake 1012Tea 1026Coffee 1031Cake 1044Coffee 1058Tea 1107Sandwich 1115Coffee 1129Cake 1142Sandwich 1142Sandwich 1156Coffee 1204Sandwich 1213Sandwich 1213Coffee 1225Tea 1238Sandwich 1251Cake 1306Coffee 1306Coffee 1306Coffee 1319Cake 1334Tea 1347Coffee 1402Cake 1415Coffee 1430Tea'.split()
LONG = [(date(2026, m, 1), s, c, act(s, c, m)) for m in range(1, 7) for s in SH for c in CA]
BN = {'Harbour': 'HARBOUR', 'Westgate': 'Westgate '}  # the budget writes two shops in another way
def book(path, done):
    b = Book('Fernwood Garden Centres', 'A made-up company with four garden centres, for the Marginova finance courses. Dollars, January to June 2026. The clean tables are the results of the queries.', [('OneFile', 'Lesson 1: the export for January, as it is'), ('Long', 'Lessons 1 and 2: the clean table, all six months'), ('Control', 'Lesson 2: is everything there?'), ('Budget', 'Lesson 3: the budget, twelve months next to each other'), ('BudgetLong', 'Lesson 3: the budget as a long table'), ('Names', 'Lesson 3: do the names fit?'), ('Compare', 'Lesson 3: actual against budget'), ('Till', 'Lesson 4: one day in the café'), ('July', 'Lesson 5: a new month arrives')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; e = 4 + len(LONG)
    w = b.sheet('OneFile', '2026-01.csv, opened in Excel', 'The export starts in row 4', [26, 16, 14, 4, 40, 16], 'A4')
    for i, r in enumerate(raw(1)):
        k = 4 + i; w[f'A{k}'], w[f'B{k}'] = r[0] or None, r[1] or None
        if i > 3: w[f'C{k}'] = float(r[2].replace(',', '')); w[f'C{k}'].number_format = '#,##0.00'
        elif r[2]: w[f'C{k}'] = r[2]
    w['E8'] = 'If you add up everything'; ans(w, 'F8', '=SUM(C8:C28)'); w['E9'] = 'Without the rows with “Total”'; ans(w, 'F9', '=SUMIFS(C8:C28,B8:B28,"<>Total")'); w['E10'] = 'How many times too high?'; ans(w, 'F10', '=F8/F9'); todo(w, 'F8:F9', '#,##0.00'); todo(w, 'F10:F10', '0.0')
    w = b.sheet('Long', 'The clean table', 'One row for each month, shop and category', [13, 16, 16, 14], 'A5'); head(w, 4, ['Month', 'Shop', 'Category', 'Amount'])
    for i, r in enumerate(LONG): put(w, 5 + i, list(r))
    fmt(w, f'A5:A{e}', 'mmm yyyy'); fmt(w, f'D5:D{e}', '#,##0.00')
    w = b.sheet('Control', 'Is everything there?', 'The first try, with all files in the folder. Last line of each file, against our table', [24, 14, 16, 16, 14, 11], 'A5'); head(w, 4, ['File', 'Rows, first try', 'Amount, first try', 'Last line of the file', 'Difference', 'Ok?'])
    for i, (n, m, rows, a) in enumerate([(f'2026-{m:02d}.csv', m, 16, None if m == 4 else 1) for m in range(1, 7)] + [('2026-05 (copy).csv', 5, 16, 1)]):
        k = 5 + i; S = sum(act(s, c, m) for s in SH for c in CA); put(w, k, [n, rows, round(S, 2) if a else 0, round(S, 2)]); ans(w, f'E{k}', f'=C{k}-D{k}'); ans(w, f'F{k}', f'=IF(ISNUMBER(SEARCH("copy",A{k})),"twice",IF(ABS(E{k})<0.01,"ok","look"))')
    w['A12'] = 'Together'; w['B12'] = '=SUM(B5:B11)'; w['C12'] = '=SUM(C5:C11)'; w['A14'] = 'What it should be'; w['B14'] = 96; w['C14'] = f"=SUM(Long!D5:D{e})"; w['A15'] = 'Difference'; ans(w, 'B15', '=B12-B14'); ans(w, 'C15', '=C12-C14'); fmt(w, 'C5:D15', '#,##0.00'); todo(w, 'E5:E11', '#,##0.00'); todo(w, 'F5:F11', 'General'); todo(w, 'B15:B15', '0'); todo(w, 'C15:C15', '#,##0.00'); total(w, 12, 6)
    for t, z in (('look', RED), ('twice', RED), ('ok', GRN)): w.conditional_formatting.add('F5:F11', FormulaRule(formula=[f'F5="{t}"'], **z))
    w = b.sheet('Budget', 'Budget 2026', 'As it came from the head office', [14, 14] + [10] * 12, 'C5'); head(w, 4, ['Shop', 'Category', *MN]); k = 5
    for s in SH:
        for c in CA: put(w, k, [BN.get(s, s), c, *[bud(s, c, m) for m in range(1, 13)]]); k += 1
    fmt(w, 'C5:N20', N)
    w = b.sheet('BudgetLong', 'The budget as a long table', '16 rows and 12 months become 192 rows', [16, 16, 10, 12], 'A5'); head(w, 4, ['Shop', 'Category', 'Month', 'Budget']); k = 5
    for s in SH:
        for c in CA:
            for m in range(1, 13): put(w, k, [s, c, MN[m - 1], bud(s, c, m)]); k += 1
    fmt(w, f'D5:D{k-1}', N); BE = k - 1
    w = b.sheet('Names', 'Do the names fit?', 'Excel isn’t strict with capital letters. Power Query is', [18, 18, 18, 18], 'A5'); head(w, 4, ['In our sales', 'In the budget', 'Exactly the same?', 'After cleaning?'])
    for i, s in enumerate(SH): k = 5 + i; put(w, k, [s, BN.get(s, s)]); ans(w, f'C{k}', f'=EXACT(A{k},B{k})'); ans(w, f'D{k}', f'=EXACT(A{k},PROPER(TRIM(B{k})))')
    todo(w, 'C5:D8', 'General'); w.conditional_formatting.add('C5:D8', FormulaRule(formula=['AND(C5<>"",C5=FALSE)'], **RED))
    w = b.sheet('Compare', 'Actual against budget', 'April to June 2026, dollars', [18, 13, 13, 13, 11, 4, 18, 13, 13, 13, 11], 'A5'); head(w, 4, ['Shop', 'Actual', 'Budget', 'Difference', '%']); head(w, 4, ['Hillside', 'Actual', 'Budget', 'Difference', '%'], 7)
    A = lambda s, c: f'=SUMIFS(Long!$D$5:$D${e},Long!$A$5:$A${e},">="&DATE(2026,4,1),Long!$B$5:$B${e},{s}' + (f',Long!$C$5:$C${e},{c})' if c else ')')
    U = lambda s, c: '=SUM(SUMIFS(' + f'BudgetLong!$D$5:$D${BE},BudgetLong!$A$5:$A${BE},{s},' + (f'BudgetLong!$B$5:$B${BE},{c},' if c else '') + f'BudgetLong!$C$5:$C${BE},' + '{"Apr","May","Jun"}))'
    for i in range(4):
        k = 5 + i; w[f'A{k}'] = SH[i]; w[f'G{k}'] = CA[i]; ans(w, f'B{k}', A(f'$A{k}', None)); ans(w, f'C{k}', U(f'$A{k}', None)); ans(w, f'H{k}', A('"Hillside"', f'$G{k}')); ans(w, f'I{k}', U('"Hillside"', f'$G{k}'))
        for d, x, y, p in (('D', 'B', 'C', 'E'), ('J', 'H', 'I', 'K')): ans(w, f'{d}{k}', f'={x}{k}-{y}{k}'); ans(w, f'{p}{k}', f'={d}{k}/{y}{k}')
    w['A9'] = 'All shops'; [ans(w, f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCD']; ans(w, 'E9', '=D9/C9'); w['G9'] = 'Together'; [ans(w, f'{c}9', f'=SUM({c}5:{c}8)') for c in 'HIJ']; ans(w, 'K9', '=J9/I9')
    for g in ('B5:D9', 'H5:J9'): todo(w, g, N)
    for g in ('E5:E9', 'K5:K9'): todo(w, g, P)
    total(w, 9, 5); total(w, 9, 5, 7)
    w = b.sheet('Till', 'The café in Harbour, 14 June 2026', 'Each row is one thing that somebody bought', [10, 14, 11, 14, 4, 34, 14], 'A5'); head(w, 4, ['Time', 'Item', 'Dollars', 'How often?']); e2 = 4 + len(TL)
    for i, t in enumerate(TL): k = 5 + i; put(w, k, [f'{t[:2]}:{t[2:4]}', t[4:], IT[t[4:]]]); ans(w, f'D{k}', f'=COUNTIFS($A$5:$A{k},$A{k},$B$5:$B{k},$B{k})')
    fmt(w, f'C5:C{e2}', '0.00'); todo(w, f'D5:D{e2}', '0'); w.conditional_formatting.add(f'D5:D{e2}', FormulaRule(formula=['D5>1'], **RED))
    w['F5'] = 'All rows'; w['F6'] = 'What “Remove duplicates” takes away'; w['F7'] = 'What’s left'; w['F8'] = 'The till says'; w['G8'] = sum(IT[t[4:]] for t in TL); w['F9'] = 'Missing'
    ans(w, 'G5', f'=SUM(C5:C{e2})'); ans(w, 'G6', f'=SUMIFS(C5:C{e2},D5:D{e2},">1")'); ans(w, 'G7', '=G5-G6'); ans(w, 'G9', '=G8-G7'); fmt(w, 'G8:G8', '0.00'); todo(w, 'G5:G7', '0.00'); todo(w, 'G9:G9', '0.00')
    w = b.sheet('July', 'July after the refresh', 'What the query gives for 2026-07.csv, next to the budget', [15, 14, 14, 13, 13, 15, 4, 34, 14], 'A5'); head(w, 4, ['Shop', 'Category', 'Amount', 'Budget', 'Difference', 'Budget found?'])
    for i, r in enumerate(jul()):
        k = 5 + i; put(w, k, list(r)); ans(w, f'D{k}', f'=SUMIFS(BudgetLong!$D$5:$D${BE},BudgetLong!$A$5:$A${BE},A{k},BudgetLong!$B$5:$B${BE},B{k},BudgetLong!$C$5:$C${BE},"Jul")'); ans(w, f'E{k}', f'=IF(D{k}=0,"",C{k}-D{k})'); ans(w, f'F{k}', f'=IF(D{k}=0,"no","yes")')
    fmt(w, 'C5:C24', '#,##0.00'); todo(w, 'D5:E24', N); todo(w, 'F5:F24', 'General'); w.conditional_formatting.add('F5:F24', FormulaRule(formula=['F5="no"'], **RED))
    for k, t, v, f in ((5, 'Sales in July', '=SUM(C5:C24)', N), (6, 'Budget that we found', '=SUM(D5:D24)', N), (7, 'Rows without a budget', '=COUNTIF(F5:F24,"no")', '0'), (8, 'Sales in these rows', '=SUMIFS(C5:C24,F5:F24,"no")', N), (9, 'Last line of the file', None, N), (10, 'Budget for July, all shops', f'=SUMIFS(BudgetLong!D5:D{BE},BudgetLong!C5:C{BE},"Jul")', N)):
        w[f'H{k}'] = t
        if v: ans(w, f'I{k}', v); todo(w, f'I{k}:I{k}', f)
        else: w[f'I{k}'] = round(sum(r[2] for r in jul()), 2); w[f'I{k}'].number_format = f
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); import csv
    with zipfile.ZipFile(f'{o}/fernwood-months.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for n, m in [(f'2026-{m:02d}.csv', m) for m in range(1, 7)] + [('2026-05 (copy).csv', 5)]:
            s = io.StringIO(); csv.writer(s, lineterminator='\r\n').writerows(raw(m)); i = zipfile.ZipInfo(n, (2026, min(m + 1, 12), 3, 9, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, '\ufeff' + s.getvalue())
    csv.writer(open(f'{o}/2026-07.csv', 'w', encoding='utf-8-sig', newline='')).writerows(raw(7, jul())); import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aipq-queries.pq.txt'), f'{o}/power-query-code.txt')
    book(f'{o}/fernwood.xlsx', False); book(f'{o}/fernwood-finished.xlsx', True); show(f'{o}/fernwood-finished.xlsx')
