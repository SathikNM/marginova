# Builds the FP&A Foundations files. Run: python foundations.py OUTDIR
import sys, datetime as dt
from book import *
def make(path, done):
    b = Book('Pellwick Outdoor: November 2026', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Business', 'Sells tents and packs online, and repairs outdoor gear.'), ('Units', 'US dollars, thousands, unless a sheet says otherwise'), ('P&L', 'November actual against budget'), ('Balance sheet', '31 October and 30 November'), ('Cash flow', 'Why cash moved in November'), ('Calendar', 'Month-end timetable, counted in working days'), ('Costs', 'Orders and delivery cost by month, in dollars'), ('Summary', 'Your month-end summary')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('P&L', 'Profit and loss, November 2026', 'US dollars, thousands. A negative variance reduces profit.', [30, 12, 12, 12, 12, 4, 22, 12, 12], 'B5'); head(w, 4, ['Line', 'Actual', 'Budget', 'Variance', 'Variance %'])
    rows = [('Tents', 820, 780, 1), ('Packs', 410, 450, 1), ('Repairs', 90, 90, 1), ('Revenue', '=SUM(@5:@7)', 0, 1), ('Cost of tents', 574, 507, -1), ('Cost of packs', 205, 225, -1), ('Cost of repairs', 36, 36, -1), ('Cost of sales', '=SUM(@9:@11)', 0, -1), ('Gross profit', '=@8-@12', 0, 1), ('Payroll', 248, 245, -1), ('Marketing', 72, 60, -1), ('Delivery', 62, 53, -1), ('Rent', 40, 40, -1), ('Software and other', 28, 27, -1), ('Operating costs', '=SUM(@14:@18)', 0, -1), ('EBITDA', '=@13-@19', 0, 1), ('Depreciation', 15, 15, -1), ('Interest', 5, 5, -1), ('Profit before tax', '=@20-@21-@22', 0, 1), ('Tax at 20%', '=ROUND(@23*20%,0)', 0, -1), ('Net profit', '=@23-@24', 0, 1)]
    for i, (n, a, g, s) in enumerate(rows):
        r = 5 + i; f = isinstance(a, str); put(w, r, [n, a.replace('@', 'B') if f else a, a.replace('@', 'C') if f else g, f'=B{r}-C{r}' if s > 0 else f'=C{r}-B{r}', f'=IF(C{r}=0,0,D{r}/C{r})'], f=N); w.cell(r, 5).number_format = P
        if f and 'Tax' not in n: total(w, r, 5)
    head(w, 4, ['Work it out', 'Actual', 'Budget'], 7)
    for r, n, f in [(5, 'Gross margin', '=@13/@8'), (6, 'Tent margin', '=(@5-@9)/@5'), (7, 'EBITDA margin', '=@20/@8')]: w.cell(r, 7, n); ans(w, f'H{r}', f.replace('@', 'B')); ans(w, f'I{r}', f.replace('@', 'C'))
    todo(w, 'H5:I7', P)
    w = b.sheet('Balance sheet', 'Balance sheet', 'US dollars, thousands', [30, 14, 14, 14], 'B5'); head(w, 4, ['Line', '31 October', '30 November', 'Change'])
    rows = [('Cash', 340, 185), ('Receivables', 610, 742), ('Inventory', 880, 968), ('Equipment', 520, 515), ('Total assets', '=SUM(@5:@8)', 0), ('Payables', 540, 575), ('Tax payable', 30, 37), ('Bank loan', 400, 390), ('Share capital', 300, 300), ('Retained profit', 1080, 1108), ('Total liabilities and equity', '=SUM(@10:@14)', 0)]
    for i, (n, a, c) in enumerate(rows):
        r = 5 + i; f = isinstance(a, str); put(w, r, [n, a.replace('@', 'B') if f else a, a.replace('@', 'C') if f else c], f=N); ans(w, f'D{r}', f'=C{r}-B{r}')
        if f: total(w, r, 4)
    todo(w, 'D5:D15')
    w = b.sheet('Cash flow', 'Cash flow, November 2026', 'US dollars, thousands. A negative number means cash went out.', [38, 14, 60], 'B5'); head(w, 4, ['Line', 'Amount', 'Where it comes from'])
    rows = [('Net profit', "='P&L'!B25", 'P&L'), ('Add back depreciation', "='P&L'!B21", 'P&L. It is a cost, but no cash leaves'), ('Customers owe us more', "=-'Balance sheet'!D6", 'Change in receivables'), ('More stock on the shelves', "=-'Balance sheet'!D7", 'Change in inventory'), ('We owe suppliers more', "='Balance sheet'!D10", 'Change in payables'), ('Tax not paid yet', "='Balance sheet'!D11", 'Change in tax payable'), ('Cash from operations', '=SUM(B5:B10)', ''), ('Equipment bought', "=-('Balance sheet'!D8+'P&L'!B21)", 'Change in equipment, plus depreciation'), ('Loan repaid', "='Balance sheet'!D12", 'Change in bank loan'), ('Change in cash', '=SUM(B11:B13)', ''), ('Opening cash', "='Balance sheet'!B5", 'Balance sheet, 31 October'), ('Closing cash', '=B14+B15', 'Must equal the balance sheet, 30 November')]
    for i, x in enumerate(rows):
        r = 5 + i; put(w, r, x); w.cell(r, 2).number_format = N; w.cell(r, 3).alignment = Alignment(indent=1)
        if x[0] in ('Cash from operations', 'Change in cash', 'Closing cash'): total(w, r, 3)
    w = b.sheet('Calendar', 'Month-end timetable', 'Working days are counted from the last day of the month', [44, 24, 16, 20], 'A7'); put(w, 4, ['Month end', dt.date(2026, 11, 30)]); w['B4'].number_format = DT; w['B4'].font = Font(color=BLUE); head(w, 6, ['Step', 'Owner', 'Working day', 'Date'])
    for i, x in enumerate([('Flash sales and cash', 'FP&A', 2), ('Ledger closed', 'Accounting', 4), ('Variances calculated', 'FP&A', 5), ('Budget owners explain their lines', 'Department heads', 6), ('Draft report', 'FP&A', 7), ('CFO review', 'CFO', 8), ('Forecast updated', 'FP&A', 9), ('Board pack sent', 'CFO', 10)]): put(w, 7 + i, x); ans(w, f'D{7+i}', f'=WORKDAY($B$4,C{7+i})')
    todo(w, 'D7:D14', 'ddd d mmm')
    w = b.sheet('Costs', 'Which costs move with orders?', 'US dollars', [14, 12, 16, 16, 4, 34, 16], 'A5'); head(w, 4, ['Month', 'Orders', 'Delivery cost', 'Cost per order'])
    od = [2400, 2000, 2150, 2700, 3200, 3700, 4000, 3900, 3600, 3000, 3100, 3500]; nz = [250, 0, -200, 150, -300, 200, 0, -250, 300, -150, 100, 0]
    for i, o in enumerate(od): r = 5 + i; put(w, r, [dt.date(2025 + (i > 0), (11 + i) % 12 + 1, 1), o, 20000 + 12 * o + nz[i]], f='#,##0'); w.cell(r, 1).number_format = 'mmm yy'; w.cell(r, 1).alignment = Alignment(horizontal='left'); ans(w, f'D{r}', f'=C{r}/B{r}')
    todo(w, 'D5:D16', D2); head(w, 4, ['High-low method', 'Result'], 6)
    hl = [('Most orders in a month', '=MAX(B5:B16)', '#,##0'), ('Highest delivery cost', '=MAX(C5:C16)', '#,##0'), ('Fewest orders in a month', '=MIN(B5:B16)', '#,##0'), ('Lowest delivery cost', '=MIN(C5:C16)', '#,##0'), ('Cost of one more order', '=(G6-G8)/(G5-G7)', D2), ('Fixed part, each month', '=G6-G9*G5', '#,##0')]
    for i, (n, f, k) in enumerate(hl): w.cell(5 + i, 6, n); (w.__setitem__(f'G{5+i}', f) if done or i < 4 else None); w.cell(5 + i, 7).number_format = k
    todo(w, 'G9:G9', D2); todo(w, 'G10:G10', '#,##0'); head(w, 12, ['Break-even, November', 'Per order'], 6)
    be = [('Revenue per order', "='P&L'!B8*1000/B16", D2), ('Cost of the goods', "='P&L'!B12*1000/B16", D2), ('Delivery, from above', '=G9', D2), ('Left to cover fixed costs', '=G13-G14-G15', D2), ('Fixed costs a month', "=('P&L'!B14+'P&L'!B15+'P&L'!B17+'P&L'!B18)*1000+G10", '#,##0'), ('Break-even orders', '=G17/G16', '#,##0')]
    for i, (n, f, k) in enumerate(be): w.cell(13 + i, 6, n); (w.__setitem__(f'G{13+i}', f) if done or i in (0, 1, 2, 4) else None); w.cell(13 + i, 7).number_format = k
    todo(w, 'G16:G16', D2); todo(w, 'G18:G18', '#,##0')
    w = b.sheet('Summary', 'Month-end summary, November 2026', 'Four lines. Anyone in the company should understand them.', [24, 112])
    t = [('Headline', 'Revenue was exactly on budget at $1.32m, but EBITDA was $55k instead of $127k.'), ('Why', 'We sold more tents at a lower margin, 30% instead of 35%, and spent $25k more on operating costs.'), ('What it means', 'Cash fell by $155k to $185k, because customers owe us $132k more and stock rose by $88k.'), ('What we do next', 'Sales reviews the tent discount by 11 December. Finance calls the five largest overdue customers this week.')]
    for i, (n, x) in enumerate(t): r = 4 + i; w.cell(r, 1, n).font = Font(bold=True); ans(w, f'B{r}', x); w.row_dimensions[r].height = 40; todo(w, f'B{r}:B{r}', '@'); w.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='center'); w.cell(r, 1).alignment = Alignment(vertical='center')
    b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-november.xlsx', False); make(f'{o}/pellwick-november-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-november-finished.xlsx')
