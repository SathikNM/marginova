# Builds the Excel for FP&A files. Run: python excel.py OUTDIR
import sys, datetime as dt, calendar
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.formatting.rule import FormulaRule
from book import *
end = lambda m: dt.date(2026, m, calendar.monthrange(2026, m)[1])
ACC = [(1000, 'Cash at bank', 'Balance sheet'), (1100, 'Receivables', 'Balance sheet'), (1200, 'Inventory', 'Balance sheet'), (1500, 'Equipment', 'Balance sheet'), (2000, 'Payables', 'Balance sheet'), (2100, 'Tax payable', 'Balance sheet'), (2200, 'Bank loan', 'Balance sheet'), (3000, 'Share capital', 'Balance sheet'), (3100, 'Retained profit', 'Balance sheet'),
    (4000, 'Tent sales', 'Revenue'), (4010, 'Pack sales', 'Revenue'), (4020, 'Repair income', 'Revenue'), (5000, 'Cost of tents', 'Cost of sales'), (5010, 'Cost of packs', 'Cost of sales'), (5020, 'Cost of repairs', 'Cost of sales'), (6000, 'Payroll', 'Operating costs'), (6100, 'Marketing', 'Operating costs'), (6200, 'Delivery', 'Operating costs'), (6300, 'Rent', 'Operating costs'), (6400, 'Software and other', 'Operating costs'), (7000, 'Depreciation', 'Below EBITDA'), (7100, 'Interest', 'Below EBITDA'), (7200, 'Tax', 'Below EBITDA')]
NAME = {a: n for a, n, _ in ACC}
tents = [430, 470, 610, 740, 880, 960, 930, 850, 690, 710, 820, 640]; packs = [250, 262, 320, 378, 430, 468, 455, 420, 350, 368, 410, 520]; reps = [62, 64, 75, 84, 96, 104, 102, 98, 85, 88, 90, 70]
marg = [.36, .355, .355, .35, .35, .345, .34, .34, .33, .32, .3, .31]; deliv = [44000, 45600, 52550, 58100, 64600, 68000, 66550, 63500, 55850, 57300, 62000, 56000]; mk = [48, 50, 54, 58, 62, 66, 64, 60, 58, 64, 72, 70]; pay = [236, 236, 238, 240, 240, 243, 243, 244, 245, 246, 248, 249]; sw = [26, 26, 27, 26, 27, 27, 27, 28, 27, 28, 28, 28]
def ledger(m):  # (account, cost centre, product, amount): income is plus, costs are minus
    i = m - 1; z = 0 if m == 11 else 1; t, p, r = tents[i] * 1000 + z * (137 * m % 900), packs[i] * 1000 + z * (211 * m % 800), reps[i] * 1000 + z * (53 * m % 400); k = pay[i] * 1000; mt = round(mk[i] * 625)
    return [(4000, 'Sales', 'Tents', t), (4010, 'Sales', 'Packs', p), (4020, 'Repairs', 'Repairs', r), (5000, 'Warehouse', 'Tents', -round(t * (1 - marg[i]))), (5010, 'Warehouse', 'Packs', -round(p * .5)), (5020, 'Repairs', 'Repairs', -round(r * .4)),
        (6000, 'Sales', 'Shared', -62000), (6000, 'Warehouse', 'Shared', -(k - 62000 - 34000 - 74000)), (6000, 'Repairs', 'Repairs', -34000), (6000, 'Office', 'Shared', -74000), (6100, 'Sales', 'Tents', -mt), (6100, 'Sales', 'Packs', -(mk[i] * 1000 - mt)), (6200, 'Warehouse', 'Shared', -deliv[i]), (6300, 'Warehouse', 'Shared', -30000), (6300, 'Office', 'Shared', -10000), (6400, 'Office', 'Shared', -sw[i] * 1000)]
bt = [420, 460, 600, 730, 860, 940, 930, 860, 720, 740, 780, 650]; bp = [255, 270, 330, 385, 440, 480, 470, 440, 380, 400, 450, 560]; br = [60, 64, 75, 85, 95, 100, 100, 95, 88, 88, 90, 70]; bo = [1950, 2100, 2600, 3050, 3500, 3800, 3750, 3450, 2900, 2950, 2750, 2600]
def budget(m): i = m - 1; return [(4000, bt[i]), (4010, bp[i]), (4020, br[i]), (5000, -round(bt[i] * .65)), (5010, -bp[i] / 2), (5020, -br[i] * .4), (6000, -245), (6100, -60), (6200, -(20 + 12 * bo[i] / 1000)), (6300, -40), (6400, -27)]
LINES = [('Tent sales', 4000), ('Pack sales', 4010), ('Repair income', 4020), ('Revenue', 0), ('Cost of tents', 5000), ('Cost of packs', 5010), ('Cost of repairs', 5020), ('Gross profit', 0), ('Payroll', 6000), ('Marketing', 6100), ('Delivery', 6200), ('Rent', 6300), ('Software and other', 6400), ('Operating costs', 0), ('EBITDA', 0)]
SUM = {'Revenue': '=SUM(@7:@9)', 'Gross profit': '=@10+SUM(@11:@13)', 'Operating costs': '=SUM(@15:@19)', 'EBITDA': '=@14+@20'}
def put_ledger(w, r, ms):
    for m in ms:
        for a, c, p, v in ledger(m): put(w, r, [end(m), a, NAME[a], c, p, 'Income' if v > 0 else 'Cost', v]); w.cell(r, 1).number_format = DT; w.cell(r, 1).alignment = Alignment(horizontal='left'); w.cell(r, 7).number_format = N; r += 1
    return r
def make(path, done):
    b = Book('Pellwick Outdoor: the report that updates itself', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Export', 'November trial balance, exactly as the accounting system prints it'), ('Accounts', 'Every account code, its name and its place in the report'), ('Ledger', 'Clean data, January to November 2026, in dollars. Income is plus, costs are minus'), ('Budget', 'The 2026 budget in the same layout'), ('December', 'New rows for lesson 5'), ('Lookups', 'Lesson 1'), ('Pivot', 'Lesson 3'), ('Report', 'The P&L report. One cell changes the month'), ('Checks', 'Three tests that must pass before you send the report'), ('Trend', 'Lesson 5')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Export', 'PELLWICK OUTDOOR', 'Trial balance  30/11/2026   Page 1 of 1', [34, 16, 16, 4, 10, 24, 16], 'A5'); head(w, 4, ['Account', 'Debit', 'Credit']); head(w, 4, ['Code', 'Name', 'Amount'], 5)
    pl = {}
    for a, c, p, v in ledger(11): pl[a] = pl.get(a, 0) + v
    tb = {1000: -185000, 1100: -742000, 1200: -968000, 1500: -515000, 2000: 575000, 2100: 37000, 2200: 390000, 3000: 300000, 3100: 1080000, **pl, 7000: -15000, 7100: -5000, 7200: -7000}
    assert sum(tb.values()) == 0; r = 5; tot = 0
    for a, n, _ in ACC:
        if a in (4000, 5000, 6000, 7000): w.cell(r, 1, {4000: 'Total balance sheet', 5000: 'Total income', 6000: 'Total cost of sales', 7000: 'Total operating costs'}[a]); w.cell(r, 3 if tot > 0 else 2, f'{abs(tot):,.2f}').alignment = Alignment(horizontal='left'); r += 2; tot = 0
        v = tb[a]; tot += v; w.cell(r, 1, f'  {a} - {n} '); w.cell(r, 3 if v > 0 else 2, f'{abs(v):,.2f}').alignment = Alignment(horizontal='left'); r += 1
    last = r - 1; put(w, last + 2, [None, None, None, None, None, 'Must be zero']); w.cell(last + 2, 6).font = Font(bold=True)
    for q in range(5, last + 1): ans(w, f'E{q}', f'=IFERROR(VALUE(LEFT(TRIM(A{q}),4)),"")'); ans(w, f'F{q}', f'=IF(E{q}="","",MID(TRIM(A{q}),8,50))'); ans(w, f'G{q}', f'=IF(E{q}="",0,IFERROR(VALUE(C{q}),0)-IFERROR(VALUE(B{q}),0))')
    todo(w, f'E5:E{last}', '0'); todo(w, f'F5:F{last}', 'General'); todo(w, f'G5:G{last}'); ans(w, f'G{last+2}', f'=SUM(G5:G{last})'); todo(w, f'G{last+2}:G{last+2}'); b.tbrow = last
    w = b.sheet('Accounts', 'Account list', 'One row for each account', [12, 26, 22], 'A5'); head(w, 4, ['Account', 'Name', 'Report line'])
    for i, x in enumerate(ACC): put(w, 5 + i, x); w.cell(5 + i, 1).alignment = Alignment(horizontal='left')
    w = b.sheet('Ledger', 'Ledger, clean', 'US dollars. Income is plus, costs are minus.', [15, 11, 22, 15, 12, 10, 14], 'A5'); head(w, 4, ['Month', 'Account', 'Name', 'Cost centre', 'Product', 'Type', 'Amount']); put_ledger(w, 5, range(1, 12))
    w = b.sheet('Budget', 'Budget 2026', 'US dollars. Income is plus, costs are minus.', [15, 11, 22, 14], 'A5'); head(w, 4, ['Month', 'Account', 'Name', 'Amount']); r = 5
    for m in range(1, 13):
        for a, v in budget(m): put(w, r, [end(m), a, NAME[a], round(v * 1000)]); w.cell(r, 1).number_format = DT; w.cell(r, 1).alignment = Alignment(horizontal='left'); w.cell(r, 4).number_format = N; r += 1
    w = b.sheet('December', 'December rows', 'The new month, already clean. You add it to the ledger in lesson 5.', [15, 11, 22, 15, 12, 10, 14], 'A5'); head(w, 4, ['Month', 'Account', 'Name', 'Cost centre', 'Product', 'Type', 'Amount']); put_ledger(w, 5, [12])
    w = b.sheet('Lookups', 'Four formulas that do most of the work', 'Look up, add up and list', [12, 22, 20, 16, 4, 15, 11, 22, 15, 12, 10, 14], 'A5'); head(w, 4, ['Account', 'Name', 'Report line', 'November'])
    for i, a in enumerate([4000, 5000, 6000, 6200, 6999]):
        r = 5 + i; w.cell(r, 1, a).alignment = Alignment(horizontal='left'); ans(w, f'B{r}', f'=_xlfn.XLOOKUP(A{r},Accounts!$A$5:$A$27,Accounts!$B$5:$B$27,"Not in the list")'); ans(w, f'C{r}', f'=IFERROR(INDEX(Accounts!$C$5:$C$27,MATCH(A{r},Accounts!$A$5:$A$27,0)),"Not in the list")'); ans(w, f'D{r}', f'=SUMIFS(Ledger!$G$5:$G$400,Ledger!$B$5:$B$400,A{r},Ledger!$A$5:$A$400,DATE(2026,11,30))')
    todo(w, 'B5:C9', 'General'); todo(w, 'D5:D9'); w['F2'] = 'Cost centre'; w['F2'].font = Font(bold=True); w['G2'] = 'Sales'; w['G2'].font = Font(color=BLUE, bold=True); head(w, 4, ['Month', 'Account', 'Name', 'Cost centre', 'Product', 'Type', 'Amount'], 6)
    if done: w['F5'] = ArrayFormula('F5:L9', '=_xlfn._xlws.FILTER(Ledger!A5:G180,(Ledger!D5:D180=G2)*(Ledger!A5:A180=DATE(2026,11,30)))')
    todo(w, 'F5:F9', DT); todo(w, 'G5:G9', '0'); todo(w, 'H5:K9', 'General'); todo(w, 'L5:L9')
    w = b.sheet('Pivot', 'Pivot tables', 'Built from the Ledger sheet in lesson 3', [18, 16, 16, 16, 16, 16]); fmt(w, 'E5:E20', P)
    if done:
        for r, t in enumerate(['Put the PivotTable in cell A4: select the ledger, then Insert, PivotTable, Existing worksheet.', 'These two tables hold the answers from lesson 3, so you can check yours.']): w.cell(4 + r, 1, t)
        for r, (h, keys, col) in enumerate([('By cost centre, all months', ['Office', 'Repairs', 'Sales', 'Warehouse'], 'D'), ('By product, November', ['Packs', 'Repairs', 'Shared', 'Tents'], 'E')]):
            q = 7 + r * 7; head(w, q, [h, 'Cost', 'Income', 'Total']); mth = ',Ledger!$A$5:$A$400,DATE(2026,11,30)' if r else ''
            for i, k in enumerate(keys): put(w, q + 1 + i, [k] + [f'=SUMIFS(Ledger!$G$5:$G$400,Ledger!${col}$5:${col}$400,$A{q+1+i},Ledger!$F$5:$F$400,{c}${q}{mth})' for c in 'BC'] + [f'=B{q+1+i}+C{q+1+i}'], f=N)
            put(w, q + 5, ['Total'] + [f'=SUM({c}{q+1}:{c}{q+4})' for c in 'BCD'], f=N); total(w, q + 5, 4)
    w = b.sheet('Report', 'Pellwick Outdoor: monthly P&L report', 'US dollars, thousands. A minus variance is bad for profit, on every line.', [24, 10, 12, 12, 12, 12, 3, 12, 12, 12], 'C7'); put(w, 3, ['Month', None, end(11)]); w['C3'].number_format = 'mmm yyyy'; w['C3'].font = Font(bold=True, color=BLUE); w['C3'].fill = fill(HEAD); w['A3'].font = Font(bold=True); put(w, 4, ['Checks', None, '=Checks!C9']); w['A4'].font = Font(bold=True)
    head(w, 6, ['Line', 'Account', 'Actual', 'Budget', 'Variance', 'Variance %']); head(w, 6, ['Year to date', 'YTD budget', 'YTD variance'], 8)
    for i, (n, a) in enumerate(LINES):
        r = 7 + i; w.cell(r, 1, n)
        if a:
            w.cell(r, 2, a).alignment = Alignment(horizontal='left')
            led = f'Ledger!$G$5:$G$400,Ledger!$B$5:$B$400,$B{r},Ledger!$A$5:$A$400'; bud = f'Budget!$D$5:$D$136,Budget!$B$5:$B$136,$B{r},Budget!$A$5:$A$136'
            ans(w, f'C{r}', f'=SUMIFS({led},ReportMonth)/1000'); w[f'D{r}'] = f'=SUMIFS({bud},ReportMonth)/1000'; w[f'H{r}'] = f'=SUMIFS({led},"<="&ReportMonth)/1000'; w[f'I{r}'] = f'=SUMIFS({bud},"<="&ReportMonth)/1000'; todo(w, f'C{r}:C{r}')
        else:
            for c in 'CDHI': w[f'{c}{r}'] = SUM[n].replace('@', c)
        w[f'E{r}'] = f'=C{r}-D{r}'; w[f'F{r}'] = f'=IF(D{r}=0,0,E{r}/ABS(D{r}))'; w[f'J{r}'] = f'=H{r}-I{r}'; fmt(w, f'C{r}:E{r}', N); fmt(w, f'H{r}:J{r}', N); w[f'F{r}'].number_format = P
        if not a: total(w, r, 6); total(w, r, 3, 8)
    b.wb.defined_names['ReportMonth'] = DefinedName('ReportMonth', attr_text='Report!$C$3')
    w = b.sheet('Checks', 'Three checks before you send it', 'Every difference must be zero', [62, 16, 14], 'A5'); head(w, 4, ['Check', 'Difference', 'Result'])
    for i, (n, f) in enumerate([('The report picks up every dollar in the ledger this month', '=ROUND(Report!C21-SUMIFS(Ledger!G5:G400,Ledger!A5:A400,ReportMonth)/1000,1)'), ('Every ledger account is in the account list', '=SUMPRODUCT((Ledger!B5:B400<>"")*(COUNTIF(Accounts!A5:A27,Ledger!B5:B400)=0))'), ('The month has a budget', '=IF(COUNTIF(Budget!A5:A136,ReportMonth)>0,0,1)')]): r = 5 + i; w.cell(r, 1, n); ans(w, f'B{r}', f); w[f'C{r}'] = f'=IF(ISBLANK(B{r}),"To do",IF(B{r}=0,"OK","CHECK"))'; w[f'C{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'B5:B7', '#,##0.0'); w['A9'] = 'All checks'; w['C9'] = '=IF(COUNTBLANK(B5:B7)>0,"To do",IF(COUNTIF(C5:C7,"OK")=3,"All OK","CHECK"))'; total(w, 9, 3); w['C9'].alignment = Alignment(horizontal='center')
    for ws, rg in ((w, 'C5:C9'), (b.wb['Report'], 'C4:C4')): c0 = rg.split(':')[0]; ws.conditional_formatting.add(rg, FormulaRule(formula=[f'{c0}="CHECK"'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))); ws.conditional_formatting.add(rg, FormulaRule(formula=[f'OR({c0}="OK",{c0}="All OK")'], font=Font(color='1B6B3A', bold=True), fill=fill('DDF3E4')))
    w = b.sheet('Trend', 'Tent margin by month', 'Built from the ledger, so it grows when the ledger grows', [14, 14, 14, 14]); head(w, 4, ['Month', 'Tent sales', 'Cost of tents', 'Tent margin'])
    for m in range(1, 13): r = 4 + m; put(w, r, [f'=TEXT(DATE(2026,{m},1),"mmm")', f'=SUMIFS(Ledger!$G$5:$G$400,Ledger!$B$5:$B$400,4000,Ledger!$A$5:$A$400,EOMONTH(DATE(2026,{m},1),0))/1000', f'=SUMIFS(Ledger!$G$5:$G$400,Ledger!$B$5:$B$400,5000,Ledger!$A$5:$A$400,EOMONTH(DATE(2026,{m},1),0))/1000'], f=N); ans(w, f'D{r}', f'=IF(B{r}=0,NA(),(B{r}+C{r})/B{r})')
    todo(w, 'D5:D16', P); b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-report.xlsx', False); make(f'{o}/pellwick-report-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-report-finished.xlsx')
