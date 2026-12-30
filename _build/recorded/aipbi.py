# Builds the workbook for Power BI with AI: tables for a model, and checks in Excel. Run: python aipbi.py OUTDIR
import sys, os, math
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
SHOP = [('S1', 'Harbour', 'Westbridge', 2021), ('S2', 'Station', 'Westbridge', 2019), ('S3', 'Old Town', 'Millford', 2018), ('S4', 'Park Lane', 'Millford', 2024), ('S3', 'Old Town (new address)', 'Millford', 2026)]
PROD = [('P1', 'Bikes', .22), ('P2', 'Parts', .40), ('P3', 'Repairs', .70)]
BASE = {('S1', 'P1'): 42, ('S1', 'P2'): 11, ('S1', 'P3'): 7, ('S2', 'P1'): 30, ('S2', 'P2'): 12, ('S2', 'P3'): 10, ('S3', 'P1'): 36, ('S3', 'P2'): 9, ('S3', 'P3'): 6, ('S4', 'P1'): 24, ('S4', 'P2'): 6, ('S4', 'P3'): 4}
SEAS = [.55, .6, .9, 1.25, 1.45, 1.4, 1.2, 1.05, 1.0, .85, .7, 1.05]
GROW = {'S1': 1.08, 'S2': 1.02, 'S3': 1.04, 'S4': 1.22}
def rows():
    n = 0
    for y in (2025, 2026):
        for m in range(1, 13):
            for d in (7, 22):
                if (y, m, d) == (2026, 12, 22): continue
                for s in ('S1', 'S2', 'S3', 'S4'):
                    for p, _, mg in PROD:
                        n += 1; w = 1 + .07 * math.sin(n * 2.399); v = BASE[s, p] * 1000 * SEAS[m - 1] * w * (.5 if d == 7 else .5)
                        if y == 2026: v *= GROW[s]
                        if y == 2026 and s == 'S2' and m >= 7 and p == 'P3': v *= .35  # the mechanic has left
                        if y == 2026 and s == 'S2' and m >= 7 and p == 'P2': v *= .8
                        v = round(v / 10) * 10; yield date(y, m, d), s, p, v, round(v * (1 - mg + .03 * math.sin(n)))
R = list(rows())
def book(path, done):
    b = Book('Bluebird Bikes', 'A made-up company with four bike shops, for the Marginova finance courses. Dollars. Sales until 15 December 2026.', [('Sales', 'A table for Power BI: one row for each shop, product group and half month'), ('Shops', 'A table for Power BI. Something’s wrong with it'), ('Products', 'A table for Power BI'), ('Budget', 'A table for Power BI: one row for each shop and month'), ('Check', 'Lessons 1 to 3: the same numbers, calculated in Excel'), ('Tests', 'Lesson 5: five tests before you publish')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; e = 4 + len(R)
    w = b.sheet('Sales', 'Sales', 'Load this sheet into Power BI', [13, 9, 11, 12, 12, 11], 'A5'); head(w, 4, ['Date', 'ShopID', 'ProductID', 'Sales', 'Cost', 'Margin %'])
    for i, r in enumerate(R): put(w, 5 + i, list(r)); w[f'F{5+i}'] = f'=(D{5+i}-E{5+i})/D{5+i}'
    fmt(w, f'A5:A{e}', DT); fmt(w, f'D5:E{e}', N); fmt(w, f'F5:F{e}', '0%')
    w = b.sheet('Shops', 'Shops', 'Each ShopID should be here once', [11, 28, 16, 12, 14], 'A5'); head(w, 4, ['ShopID', 'Shop', 'City', 'Open since', 'How often?'])
    for i, r in enumerate(SHOP): put(w, 5 + i, list(r)); ans(w, f'E{5+i}', f'=COUNTIF($A$5:$A$9,A{5+i})')
    todo(w, 'E5:E9', '0'); w.conditional_formatting.add('E5:E9', FormulaRule(formula=['AND(ISNUMBER(E5),E5>1)'], **RED))
    w = b.sheet('Products', 'Products', 'Three groups', [12, 16], 'A5'); head(w, 4, ['ProductID', 'Product'])
    for i, r in enumerate(PROD): put(w, 5 + i, list(r[:2]))
    w = b.sheet('Budget', 'Budget 2026', 'One amount for each shop and month', [13, 9, 12], 'A5'); head(w, 4, ['Month', 'ShopID', 'Budget']); i = 5
    for m in range(1, 13):
        for s in ('S1', 'S2', 'S3', 'S4'): put(w, i, [date(2026, m, 1), s, round(sum(BASE[s, p] for p in ('P1', 'P2', 'P3')) * SEAS[m - 1] * (1.2 if s == 'S4' else 1.05)) * 1000]); i += 1
    fmt(w, f'A5:A{i-1}', DT); fmt(w, f'C5:C{i-1}', N)
    w = b.sheet('Check', 'Checks in Excel', 'If Power BI shows something else, stop and look', [54, 14, 14, 14, 13], 'B5'); X = lambda c: f'Sales!${c}$5:${c}${e}'
    head(w, 4, ['Lesson 1: sales in 2026', 'Dollars']); w['A5'] = 'All shops'; w['A6'] = 'Old Town, S3'; w['A7'] = 'If S3 counts twice'
    ans(w, 'B5', f'=SUMIFS({X("D")},{X("A")},">="&DATE(2026,1,1))'); ans(w, 'B6', f'=SUMIFS({X("D")},{X("A")},">="&DATE(2026,1,1),{X("B")},"S3")'); ans(w, 'B7', '=B5+B6')
    head(w, 9, ['Lesson 2: margin in 2026', 'Sales', 'Cost', 'Margin %'])
    for i, p in enumerate(PROD): r = 10 + i; w[f'A{r}'] = p[1]; [ans(w, f'{c}{r}', f'=SUMIFS({X(k)},{X("A")},">="&DATE(2026,1,1),{X("C")},"{p[0]}")') for c, k in (('B', 'D'), ('C', 'E'))]; ans(w, f'D{r}', f'=(B{r}-C{r})/B{r}')
    w['A13'] = 'All products'; [ans(w, f'{c}13', f'=SUM({c}10:{c}12)') for c in 'BC']; ans(w, 'D13', '=(B13-C13)/B13'); w['A14'] = 'The average of all rows'; ans(w, 'D14', f'=AVERAGEIFS({X("F")},{X("A")},">="&DATE(2026,1,1))')
    head(w, 16, ['Lesson 3: against last year', '2025', '2026', 'Change', 'Change, %']); per = [('January to November', '1,1', '11,30'), ('December, the full month', '12,1', '12,31'), ('December, until the 15th', '12,1', '12,15'), ('The year until 15 December', '1,1', '12,15')]
    for i, (t, a, z) in enumerate(per): r = 17 + i; w[f'A{r}'] = t; [ans(w, f'{c}{r}', f'=SUMIFS({X("D")},{X("A")},">="&DATE({y},{a}),{X("A")},"<="&DATE({y},{z}))') for c, y in (('B', 2025), ('C', 2026))]; ans(w, f'D{r}', f'=C{r}-B{r}'); ans(w, f'E{r}', f'=D{r}/B{r}')
    head(w, 22, ['Lesson 4: July to 15 December', '2025', '2026', 'Change', 'Change, %'])
    for i, s in enumerate(SHOP[:4]): r = 23 + i; w[f'A{r}'] = s[1]; [w.__setitem__(f'{c}{r}', f'=SUMIFS({X("D")},{X("A")},">="&DATE({y},7,1),{X("A")},"<="&DATE({y},12,15),{X("B")},"{s[0]}")') for c, y in (('B', 2025), ('C', 2026))]; w[f'D{r}'] = f'=C{r}-B{r}'; w[f'E{r}'] = f'=D{r}/B{r}'
    w['A27'] = 'Station, repairs only'; [w.__setitem__(f'{c}27', f'=SUMIFS({X("D")},{X("A")},">="&DATE({y},7,1),{X("A")},"<="&DATE({y},12,15),{X("B")},"S2",{X("C")},"P3")') for c, y in (('B', 2025), ('C', 2026))]; w['D27'] = '=C27-B27'; w['E27'] = '=D27/B27'
    head(w, 29, ['Budget, January to November 2026', 'Budget', 'Sales', 'Difference', '%'])
    for i, s in enumerate(SHOP[:4]): r = 30 + i; w[f'A{r}'] = s[1]; w[f'B{r}'] = f'=SUMIFS(Budget!$C$5:$C$52,Budget!$B$5:$B$52,"{s[0]}",Budget!$A$5:$A$52,"<"&DATE(2026,12,1))'; w[f'C{r}'] = f'=SUMIFS({X("D")},{X("A")},">="&DATE(2026,1,1),{X("A")},"<="&DATE(2026,11,30),{X("B")},"{s[0]}")'; w[f'D{r}'] = f'=C{r}-B{r}'; w[f'E{r}'] = f'=D{r}/B{r}'
    for g in ('B5:B7', 'B10:C13', 'B17:D20'): todo(w, g, N)
    for g in ('D10:D14', 'E17:E20'): todo(w, g, P)
    fmt(w, 'B23:D33', N); fmt(w, 'E23:E33', P); total(w, 13, 4)
    w = b.sheet('Tests', 'Five tests before you publish', 'Write down what Power BI shows. Excel compares', [48, 16, 16, 13, 12], 'A5'); head(w, 4, ['Test', 'Excel', 'Power BI', 'Difference', 'Ok?'])
    T = [('Sales, 2026, all shops', '=Check!B5', 'N'), ('Sales, 2026, Old Town', '=Check!B6', 'N'), ('Margin, 2026, all products', '=Check!D13', 'P'), ('Sales until 15 December, against last year', '=Check!E20', 'P'), ('Station, repairs, July to 15 December', '=Check!C27', 'N')]
    for i, (t, x, k) in enumerate(T): r = 5 + i; w[f'A{r}'] = t; ans(w, f'B{r}', x); ans(w, f'D{r}', f'=IF(C{r}="","",C{r}-B{r})'); ans(w, f'E{r}', f'=IF(C{r}="","",IF(ABS(D{r})<0.001*MAX(1,ABS(B{r})),"ok","look"))'); todo(w, f'B{r}:D{r}', N if k == 'N' else P); todo(w, f'E{r}:E{r}', 'General')
    w.conditional_formatting.add('E5:E9', FormulaRule(formula=['E5="ok"'], **GRN)); w.conditional_formatting.add('E5:E9', FormulaRule(formula=['E5="look"'], **RED))
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/bluebird.xlsx', False); book(f'{o}/bluebird-finished.xlsx', True); show(f'{o}/bluebird-finished.xlsx')
