# Builds the Three-Statement Modelling files. Run: python threestatement.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
D1 = '#,##0.0'; YEARS = ['2026 actual', '2027', '2028', '2029']
def make(path, done):
    b = Book('Pellwick Outdoor: three-statement model', 'A made-up company for the Marginova FP&A courses. No real company data.', [('Units', 'US dollars, thousands. In the P&L and cash flow, plus is money in and minus is money out.'), ('Assumptions', 'Every number we chose. Nothing is typed anywhere else'), ('P&L', 'Did we make money?'), ('Balance sheet', 'What we own and owe on 31 December'), ('Cash flow', 'Why cash moved'), ('Schedules', 'The working behind the balance sheet'), ('Checks', 'Six tests. All must be OK')])
    A = 'Assumptions!'; S = 'Schedules!'
    def fill_row(w, r, label, first, f, fm=N, cream=True, tot=False):  # @ is this year, ~ is the year before
        w.cell(r, 1, label)
        if first is not None: w[f'B{r}'] = first; w[f'B{r}'].number_format = fm
        for c, q in zip('CDE', 'BCD'):
            if done or not cream: w[f'{c}{r}'] = f.replace('@', c).replace('~', q)
            w[f'{c}{r}'].number_format = fm
        if cream and not tot: todo(w, f'C{r}:E{r}', fm)
        if tot: total(w, r, 5)
    w = b.sheet('Assumptions', 'Assumptions', 'Change numbers here, and only here', [40, 14, 12, 12, 12, 60], 'B5'); head(w, 4, ['Driver'] + YEARS + ['Where it comes from'])
    rows = [('Revenue growth', None, (.08, .07, .06), P, 'Rolling forecast, June 2027'), ('Gross margin', "='P&L'!B7/'P&L'!B5", (.406, .412, .418), P, 'Tent margin recovers slowly'), ('Operating costs, share of revenue', "=-'P&L'!B8/'P&L'!B5", (.354, .35, .346), P, 'Payroll grows more slowly than sales'), ('Days customers take to pay', "='Balance sheet'!B6/'P&L'!B5*365", (18, 18, 18), D1, 'Shops pay after 30 days, online customers pay at once'), ('Days stock stays on the shelf', "=-'Balance sheet'!B7/'P&L'!B6*365", (42, 42, 42), D1, '2026 level'), ('Days we take to pay suppliers', "=-'Balance sheet'!B10/'P&L'!B6*365", (24, 24, 24), D1, 'New terms with two suppliers'), ('Equipment we buy', None, (330, 200, 200), N, 'Budget 2027, then a normal year'), ('Depreciation on what we already own', None, (.3, .3, .3), '0%', 'Share of the opening value'), ('Depreciation on new equipment', None, (.15, .15, .15), '0%', 'Half a year in the first year'), ('Loan we repay', None, (120, 120, 120), N, 'Bank contract, 10 a month'), ('Interest rate', None, (.08, .08, .08), P, 'Bank contract'), ('Tax rate', None, (.2, .2, .2), '0%', 'Local rate'), ('Tax not paid yet at year end', None, (.4, .4, .4), '0%', 'We pay the last part in the spring'), ('Lowest cash we accept', None, (250, 250, 250), N, 'One month of payroll')]
    for i, (n, a, v, f, t) in enumerate(rows): r = 5 + i; put(w, r, [n, a if a and done else None, *v, t], f=f); w[f'F{r}'].alignment = Alignment(indent=1); (todo(w, f'B{r}:B{r}', f) if a else None)
    w = b.sheet('P&L', 'Profit and loss', 'US dollars, thousands', [32, 14, 12, 12, 12], 'B5'); head(w, 4, ['Line'] + YEARS)
    fill_row(w, 5, 'Revenue', 14389, f'=~5*(1+{A}@5)'); fill_row(w, 6, 'Product cost', -8517, f'=-@5*(1-{A}@6)'); fill_row(w, 7, 'Gross profit', '=B5+B6', '=@5+@6', cream=False, tot=True); fill_row(w, 8, 'Operating costs', -5133, f'=-@5*{A}@7'); fill_row(w, 9, 'EBITDA', '=B7+B8', '=@7+@8', cream=False, tot=True)
    fill_row(w, 10, 'Depreciation', -180, f'=-{S}@13', cream=False); fill_row(w, 11, 'Operating profit', '=B9+B10', '=@9+@10', cream=False, tot=True); fill_row(w, 12, 'Interest', -60, f'=-{S}@29', cream=False); fill_row(w, 13, 'Profit before tax', '=B11+B12', '=@11+@12', cream=False, tot=True); fill_row(w, 14, 'Tax', -100, f'=-{S}@32', cream=False); fill_row(w, 15, 'Net profit', '=B13+B14', '=@13+@14', cream=False, tot=True)
    w = b.sheet('Balance sheet', 'Balance sheet, 31 December', 'US dollars, thousands', [32, 14, 12, 12, 12], 'B5'); head(w, 4, ['Line'] + YEARS)
    fill_row(w, 5, 'Cash', 210, "='Cash flow'!@17")
    for r, n, v, s in ((6, 'Receivables', 690, 6), (7, 'Inventory', 960, 7), (8, 'Equipment', 500, 14)): fill_row(w, r, n, v, f'={S}@{s}', cream=False)
    fill_row(w, 9, 'Total assets', '=SUM(B5:B8)', '=SUM(@5:@8)', cream=False, tot=True)
    for r, n, v, s in ((10, 'Payables', 497, 8), (11, 'Tax payable', 45, 33), (12, 'Bank loan', 380, 19), (13, 'Overdraft', 0, 25)): fill_row(w, r, n, v, f'={S}@{s}', cream=False)
    fill_row(w, 14, 'Share capital', 300, '=~14', cream=False); fill_row(w, 15, 'Retained profit', 1138, "=~15+'P&L'!@15"); fill_row(w, 16, 'Total liabilities and equity', '=SUM(B10:B15)', '=SUM(@10:@15)', cream=False, tot=True); fill_row(w, 18, 'Difference, must be zero', '=ROUND(B9-B16,1)', '=ROUND(@9-@16,1)', D1, cream=False)
    w = b.sheet('Cash flow', 'Cash flow', 'US dollars, thousands. Minus means cash goes out.', [32, 14, 12, 12, 12], 'B5'); head(w, 4, ['Line'] + YEARS); BS = "'Balance sheet'!"
    fill_row(w, 5, 'Net profit', None, "='P&L'!@15"); fill_row(w, 6, 'Add back depreciation', None, "=-'P&L'!@10"); fill_row(w, 7, 'Customers owe us more', None, f'={BS}~6-{BS}@6'); fill_row(w, 8, 'More stock', None, f'={BS}~7-{BS}@7'); fill_row(w, 9, 'We owe suppliers more', None, f'={BS}@10-{BS}~10'); fill_row(w, 10, 'Tax not paid yet', None, f'={BS}@11-{BS}~11'); fill_row(w, 11, 'Cash from operations', None, '=SUM(@5:@10)', cream=False, tot=True)
    fill_row(w, 12, 'Equipment bought', None, f'=-{S}@12', cream=False); fill_row(w, 13, 'Loan repaid', None, f'=-{S}@18', cream=False); fill_row(w, 14, 'Overdraft used, or paid back', None, f'={S}@26', cream=False); fill_row(w, 15, 'Change in cash', None, '=SUM(@11:@14)', cream=False, tot=True); fill_row(w, 16, 'Opening cash', None, f'={BS}~5', cream=False); fill_row(w, 17, 'Closing cash', 210, '=@15+@16', cream=False, tot=True)
    w = b.sheet('Schedules', 'Schedules', 'US dollars, thousands. Each block explains one line of the balance sheet.', [40, 14, 12, 12, 12], 'B5'); head(w, 4, ['Line'] + YEARS)
    for r, t in ((5, 'Working capital'), (10, 'Equipment'), (16, 'Bank loan'), (21, 'Overdraft'), (28, 'Interest'), (31, 'Tax')): w.cell(r, 1, t).font = Font(bold=True, color=BLUE)
    fill_row(w, 6, 'Receivables = revenue × days ÷ 365', '=' + BS + 'B6', f"='P&L'!@5*{A}@8/365"); fill_row(w, 7, 'Inventory = product cost × days ÷ 365', '=' + BS + 'B7', f"=-'P&L'!@6*{A}@9/365"); fill_row(w, 8, 'Payables = product cost × days ÷ 365', '=' + BS + 'B10', f"=-'P&L'!@6*{A}@10/365")
    fill_row(w, 11, 'Opening', None, '=~14', cream=False); fill_row(w, 12, 'Bought', None, f'={A}@11', cream=False); fill_row(w, 13, 'Depreciation', None, f'=@11*{A}@12+@12*{A}@13'); fill_row(w, 14, 'Closing', '=' + BS + 'B8', '=@11+@12-@13', cream=False, tot=True)
    fill_row(w, 17, 'Opening', None, '=~19', cream=False); fill_row(w, 18, 'Repaid', None, f'=MIN(@17,{A}@14)', cream=False); fill_row(w, 19, 'Closing', '=' + BS + 'B12', '=@17-@18', cream=False, tot=True)
    fill_row(w, 22, 'Opening cash', None, f'={BS}~5', cream=False); fill_row(w, 23, 'Cash flow before the overdraft', None, "='Cash flow'!@11+'Cash flow'!@12+'Cash flow'!@13", cream=False); fill_row(w, 24, 'Lowest cash we accept', None, f'={A}@18', cream=False); fill_row(w, 25, 'Overdraft at year end', '=' + BS + 'B13', '=MAX(0,~25+@24-@22-@23)'); fill_row(w, 26, 'Change', None, '=@25-~25', cream=False)
    fill_row(w, 29, 'Interest on what we owed on 1 January', None, f'=(@17+~25)*{A}@15', D1)
    fill_row(w, 32, 'Tax for the year', 100, f"=MAX(0,'P&L'!@13)*{A}@16"); fill_row(w, 33, 'Not paid yet at year end', '=' + BS + 'B11', f'=@32*{A}@17')
    w = b.sheet('Checks', 'Checks', 'Every difference must be zero', [58, 14, 12, 12, 12, 14], 'B5'); head(w, 4, ['Check'] + YEARS + ['Result'])
    C = [('The balance sheet balances', f'={BS}@18'), ('Closing cash is the same in both places', f"=ROUND({BS}@5-'Cash flow'!@17,1)"), ('Cash is never below our limit', f'=IF(ROUND({BS}@5-{A}@18,1)>=0,0,1)'), ('Equipment is not below zero', f'=IF({S}@14>=0,0,1)'), ('Retained profit moves by net profit', f"=ROUND({BS}@15-{BS}~15-'P&L'!@15,1)"), ('Revenue is a formula, not a typed number', "=IF(ISFORMULA('P&L'!@5),0,1)")]
    for i, (n, f) in enumerate(C):
        r = 5 + i; w.cell(r, 1, n)
        for c, q in zip('CDE', 'BCD'): v = f.replace('@', c).replace('~', q).replace('ISFORMULA', '_xlfn.ISFORMULA'); ans(w, f'{c}{r}', v) if False else w.__setitem__(f'{c}{r}', v); w[f'{c}{r}'].number_format = D1
        w[f'F{r}'] = f'=IF(SUMPRODUCT(ABS(C{r}:E{r}))=0,"OK","CHECK")'; w[f'F{r}'].alignment = Alignment(horizontal='center')
    put(w, 12, ['The whole model', None, None, None, None, '=IF(COUNTIF(F5:F10,"OK")=6,"All OK","CHECK")']); total(w, 12, 6); w['F12'].alignment = Alignment(horizontal='center')
    w.conditional_formatting.add('F5:F12', FormulaRule(formula=['F5="CHECK"'], font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))); w.conditional_formatting.add('F5:F12', FormulaRule(formula=['OR(F5="OK",F5="All OK")'], font=Font(color='1B6B3A', bold=True), fill=fill('DDF3E4')))
    b.save(path)
o = sys.argv[1]; make(f'{o}/pellwick-model.xlsx', False); make(f'{o}/pellwick-model-finished.xlsx', True)
if len(sys.argv) > 2: show(f'{o}/pellwick-model-finished.xlsx')
