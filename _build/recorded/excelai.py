# Builds the Excel with AI files. Run: python excelai.py OUTDIR
import sys, random, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
BR = ['Airport', 'Harbor', 'North', 'Old Town']; IT = [('Drill', 18), ('Ladder', 14), ('Mixer', 42), ('Generator', 65), ('Small digger', 140), ('Party tent', 95)]; MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
def rows():
    random.seed(18); o = []
    for i in range(140):
        m = random.choices(range(1, 7), [9, 10, 14, 18, 22, 21])[0]; d = dt.date(2026, m, random.randint(1, 28)); b = random.choices(BR, [4, 3, 3, 2])[0]; it, p = random.choice(IT); days = random.choice([1, 1, 2, 2, 3, 4, 5, 7, 7, 8, 10, 14, 21, 30]); a = p * days
        o.append([f'R{3001+i}', b, d, it, days, a])
    o.sort(key=lambda x: x[2]); return [[f'R{3001+i}'] + x[1:] for i, x in enumerate(o)]
TYPO = [i for i, x in enumerate(rows()) if x[1] == 'Harbor' and i > 30][0:8:7]
def messy(i, x):
    random.seed(i); b = x[1]; b = random.choice([b, b, b, b.upper(), b.lower(), b + '  ', '  ' + b]); b = 'Harbro' if i in TYPO else b
    return [x[0], b, x[2].strftime('%d/%m/%Y'), x[3], x[4], f'${x[5]:,.2f}' + random.choice(['', '', ' '])]
def make(path, done):
    b = Book('Juniper Rentals: reports with a helper', 'A made-up tool rental company for the Marginova finance courses. No real company data.', [('Raw', '140 rentals, January to June 2026, as they came from the shop system'), ('Clean', 'The same rentals, cleaned with formulas, and the discount check'), ('Question', 'One question, one formula, one test'), ('Report', 'Revenue by branch and month'), ('Checks', 'Four checks before you send it')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    R = rows(); e = 4 + len(R); w = b.sheet('Raw', 'From the shop system', 'Nothing is changed here', [12, 16, 16, 18, 10, 16], 'A5'); head(w, 4, ['Rental', 'Branch', 'Date', 'Item', 'Days', 'Amount'])
    for i, x in enumerate(R): put(w, 5 + i, messy(i, x)); w[f'C{5+i}'].number_format = '@'; w[f'F{5+i}'].number_format = '@'
    w = b.sheet('Clean', 'The same list, ready to use', 'Amounts in US dollars, before the discount', [11, 14, 14, 16, 9, 12, 15, 15, 14, 3, 14, 12], 'A5'); head(w, 4, ['Rental', 'Branch', 'Date', 'Item', 'Days', 'Amount', 'Discount, old formula', 'Discount, price list', 'We owe them'])
    for i in range(len(R)):
        r = 5 + i; w[f'A{r}'] = f'=Raw!A{r}'; w[f'D{r}'] = f'=Raw!D{r}'; w[f'E{r}'] = f'=Raw!E{r}'
        ans(w, f'B{r}', f'=SUBSTITUTE(PROPER(TRIM(Raw!B{r})),"Harbro","Harbor")'); ans(w, f'C{r}', f'=DATE(RIGHT(Raw!C{r},4),MID(Raw!C{r},4,2),LEFT(Raw!C{r},2))'); ans(w, f'F{r}', f'=VALUE(SUBSTITUTE(SUBSTITUTE(TRIM(Raw!F{r}),"$",""),",",""))')
        w[f'G{r}'] = f'=IF(E{r}>=30,25%,IF(E{r}>=14,15%,IF(E{r}>7,10%,IF(E{r}>=3,5%,0))))'; w[f'G{r}'].number_format = '0%'; ans(w, f'H{r}', f'=VLOOKUP(E{r},$K$5:$L$9,2,TRUE)'); ans(w, f'I{r}', f'=F{r}*(H{r}-G{r})')
    todo(w, f'B5:B{e}', 'General'); todo(w, f'C5:C{e}', DT); todo(w, f'F5:F{e}'); todo(w, f'H5:H{e}', '0%'); todo(w, f'I5:I{e}', D2); head(w, 4, ['From day', 'Discount'], 11)
    for i, (a, d) in enumerate([(1, 0), (3, .05), (7, .10), (14, .15), (30, .25)]): put(w, 5 + i, [a, d], 11); w[f'L{5+i}'].number_format = '0%'
    w['K11'] = 'We owe'; ans(w, 'L11', f'=SUM(I5:I{e})'); w['K12'] = 'Rentals'; ans(w, 'L12', f'=COUNTIF(I5:I{e},">0")'); todo(w, 'L11:L12')
    w = b.sheet('Question', 'What did Airport earn in March, from rentals of 3 days or more?', 'US dollars, before the discount', [40, 18, 60], None); 
    for r, (n, v) in enumerate([('Branch', 'Airport'), ('From', dt.date(2026, 3, 1)), ('To', dt.date(2026, 3, 31)), ('Days, at least', 3)], 4): put(w, r, [n, v]); w[f'B{r}'].alignment = Alignment(horizontal='right')
    fmt(w, 'B5:B6', DT); w['A9'] = 'Answer'; ans(w, 'B9', f'=SUMIFS(Clean!F5:F{e},Clean!B5:B{e},B4,Clean!C5:C{e},">="&B5,Clean!C5:C{e},"<="&B6,Clean!E5:E{e},">="&B7)'); w['A10'] = 'How many rentals is that?'; ans(w, 'B10', f'=COUNTIFS(Clean!B5:B{e},B4,Clean!C5:C{e},">="&B5,Clean!C5:C{e},"<="&B6,Clean!E5:E{e},">="&B7)'); w['A11'] = 'Counted by hand, with a filter'; t = [x for x in R if x[1] == 'Airport' and x[2].month == 3 and x[4] >= 3]; w['B11'] = sum(x[5] for x in t); todo(w, 'B9:B10'); fmt(w, 'B11:B11', N); w['C11'] = f'{len(t)} rentals: ' + ', '.join(x[0] for x in t); w['A9'].font = Font(bold=True)
    w = b.sheet('Report', 'Juniper Rentals: revenue by branch', 'January to June 2026, US dollars, before the discount', [16, 12, 12, 12, 12, 12, 12, 13], 'B5'); head(w, 4, ['Branch'] + [dt.date(2026, m, 1) for m in range(1, 7)] + ['All']); fmt(w, 'B4:G4', 'mmm')
    for i, n in enumerate(BR):
        r = 5 + i; w[f'A{r}'] = n
        for c in 'BCDEFG': ans(w, f'{c}{r}', f'=SUMIFS(Clean!$F$5:$F${e},Clean!$B$5:$B${e},$A{r},Clean!$C$5:$C${e},">="&{c}$4,Clean!$C$5:$C${e},"<="&EOMONTH({c}$4,0))')
        ans(w, f'H{r}', f'=SUM(B{r}:G{r})')
    w['A9'] = 'All'
    for c in 'BCDEFGH': ans(w, f'{c}9', f'=SUM({c}5:{c}8)')
    total(w, 9, 8); todo(w, 'B5:H9')
    w = b.sheet('Checks', 'Before you send it', 'Four checks that take two minutes', [50, 16, 16, 12], 'A5'); head(w, 4, ['Check', 'Report', 'Raw list', 'Result'])
    for r, (n, a, c) in enumerate([('Total revenue', '=Report!H9', f'=SUMPRODUCT(VALUE(SUBSTITUTE(SUBSTITUTE(TRIM(Raw!F5:F{e}),"$",""),",","")))'), ('Number of rentals', f'=COUNT(Clean!F5:F{e})', f'=COUNTA(Raw!A5:A{e})'), ('Different branches', f'=SUMPRODUCT(1/COUNTIF(Clean!B5:B{e},Clean!B5:B{e}))', 4), ('Rows without a date in 2026', f'=COUNTIFS(Clean!C5:C{e},"<"&DATE(2026,1,1))+COUNTIFS(Clean!C5:C{e},">"&DATE(2026,12,31))', 0)], 5): w.cell(r, 1, n); ans(w, f'B{r}', a); w[f'C{r}'] = c; ans(w, f'D{r}', f'=IF(ABS(B{r}-C{r})<0.5,"OK","Stop")'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'B5:B8', '#,##0'); fmt(w, 'C5:C8', '#,##0'); todo(w, 'D5:D8', 'General'); [w.conditional_formatting.add('D5:D8', FormulaRule(formula=[f'D5="{t}"'], **k)) for t, k in (('OK', GRN), ('Stop', RED))]
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/juniper-rentals.xlsx', False); make(f'{o}/juniper-rentals-finished.xlsx', True); show(f'{o}/juniper-rentals-finished.xlsx')
