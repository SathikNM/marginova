# Builds the Copilot in Excel for Finance files. Run: python copilotxl.py OUTDIR
import sys, random
from datetime import date
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
PR = {'Small candle': (14, 5), 'Large candle': (32, 11), 'Gift box': (58, 26), 'Diffuser': (45, 24)}; SH = ['New York', 'Boston', 'Chicago', 'Online']
random.seed(11); ROWS = []
W = {'New York': [120, 90, 60, 190], 'Boston': [90, 70, 45, 120], 'Chicago': [100, 60, 40, 150], 'Online': [160, 60, 95, 260]}
d_ = [1, 2, 5, 6, 8, 9, 12, 13, 15, 16, 19, 20, 22, 23, 26, 27, 28, 29, 30, 30]
for k in range(10):
    for j, s in enumerate(SH):
        p = list(PR)[(k + j) % 4]; q = round(W[s][list(PR).index(p)] * (.8 + .05 * ((k * 3 + j * 5) % 9)) / 5) * 5 // 2; ROWS.append([date(2026, 10, d_[2 * k + (j > 1)]), s, p, q, q * PR[p][0] * (.9 if s == 'Online' else 1)])
ROWS.insert(23, [date(2026, 10, 20), 'Boston', 'Gift box', -6, -348.0])
CL = [[4100 + i, d, s, p, q, round(a, 2), q * PR[p][1]] for i, (d, s, p, q, a) in enumerate(ROWS)]
RAW = [list(r) for r in CL]
for i, v in ((4, 'NY'), (9, 'boston'), (12, 'New york'), (18, 'Chicago '), (33, 'N.Y.'), (30, 'Boston MA')): RAW[i][2] = v
assert [CL[i][2] for i in (4, 9, 12, 18, 33, 30)] == ['New York', 'Boston', 'New York', 'Chicago', 'New York', 'Boston'] or print([CL[i][2] for i in (4, 9, 12, 18, 33, 30)])
RAW[7][1] = '6 Oct 26'; RAW[21][1] = 'Oct 19, 2026'; RAW[14][5] = f'{RAW[14][5]:,.0f} USD'; RAW[26][5] = f'{RAW[26][5]:,.0f} USD'
RAW.insert(17, list(RAW[16])); RAW.insert(36, list(RAW[35]))
BUD = {'New York': 16500, 'Boston': 14500, 'Chicago': 15500, 'Online': 26000}
def make(path, done):
    b = Book('Solace Candles: sales in October', 'A made-up company that sells candles, for the Marginova finance courses. No real company data.', [('Export', 'Lesson 1 and 2: what the shop system gives us, with twelve problems'), ('Clean', 'Lesson 2: how it should look. Compare it with yours'), ('Prices', 'Lesson 3: the budget for each shop, and the prices'), ('Report', 'Lesson 3: formulas'), ('Products', 'Lesson 4: the margin, right and wrong'), ('Checks', 'Lesson 2 and 4: numbers that have to be the same')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    H = ['Order', 'Date', 'Shop', 'Product', 'Pieces', 'Sales', 'Cost']; wd = [10, 14, 14, 16, 10, 13, 12]
    for nm, ttl, sub, R in (('Export', 'Export from the shop system: October 2026', 'US dollars. Nobody has touched it yet', RAW), ('Clean', 'The same export, clean', 'US dollars. 41 lines', CL)):
        w = b.sheet(nm, ttl, sub, wd, 'A5'); head(w, 4, H)
        for i, r in enumerate(R):
            put(w, 5 + i, r); w[f'A{5+i}'].number_format = '0'; w[f'A{5+i}'].alignment = Alignment(horizontal='left'); w[f'B{5+i}'].number_format = 'd mmm yyyy'; w[f'E{5+i}'].number_format = w[f'F{5+i}'].number_format = w[f'G{5+i}'].number_format = '#,##0;-#,##0'
            if isinstance(r[1], date): w[f'B{5+i}'].alignment = Alignment(horizontal='right')
    n = 4 + len(CL)
    w = b.sheet('Prices', 'Budget and prices', 'US dollars', [16, 12, 12, 4, 16, 12], 'A5'); head(w, 4, ['Product', 'Price', 'Cost']); head(w, 4, ['Shop', 'Budget'], 5)
    for i, (p, (x, c)) in enumerate(PR.items()): put(w, 5 + i, [p, x, c])
    for i, (s, v) in enumerate(BUD.items()): put(w, 5 + i, [s, v], 5)
    fmt(w, 'B5:F8', N)
    w = b.sheet('Report', 'Which shop is on plan?', 'US dollars, October 2026', [16, 13, 13, 13, 12, 13, 14, 12], 'B5'); head(w, 4, ['Shop', 'Sales', 'Cost', 'Margin', 'Margin, %', 'Budget', 'Better (worse)', 'On plan?'])
    for i, s in enumerate(SH):
        r = 5 + i; w[f'A{r}'] = s
        for c, v in zip('BCDEFGH', (f'=SUMIFS(Clean!$F$5:$F${n},Clean!$C$5:$C${n},$A{r})', f'=SUMIFS(Clean!$G$5:$G${n},Clean!$C$5:$C${n},$A{r})', f'=B{r}-C{r}', f'=D{r}/B{r}', f'=INDEX(Prices!$F$5:$F$8,MATCH(A{r},Prices!$E$5:$E$8,0))', f'=B{r}-F{r}', f'=IF(G{r}>=0,"Yes","No")')): ans(w, f'{c}{r}', v)
        w[f'H{r}'].alignment = Alignment(horizontal='center')
    w['A9'] = 'All'; [ans(w, f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCDFG']; ans(w, 'E9', '=D9/B9'); total(w, 9, 8); todo(w, 'B5:D8'); todo(w, 'E5:E8', P); todo(w, 'F5:G8'); todo(w, 'H5:H8', 'General'); fmt(w, 'B9:G9', N); w['E9'].number_format = P
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('H5:H8', FormulaRule(formula=[f'H5="{t}"'], **k))
    w = b.sheet('Products', 'What’s our margin?', 'US dollars, October 2026', [32, 13, 13, 13, 12], 'B5'); head(w, 4, ['Product', 'Sales', 'Cost', 'Margin', 'Margin, %'])
    for i, p in enumerate(PR): r = 5 + i; w[f'A{r}'] = p; w[f'B{r}'] = f'=SUMIFS(Clean!$F$5:$F${n},Clean!$D$5:$D${n},$A{r})'; w[f'C{r}'] = f'=SUMIFS(Clean!$G$5:$G${n},Clean!$D$5:$D${n},$A{r})'; w[f'D{r}'] = f'=B{r}-C{r}'; w[f'E{r}'] = f'=D{r}/B{r}'
    w['A9'] = 'All'; [w.__setitem__(f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCD']; total(w, 9, 5); w['A11'] = 'Average of the four percentages'; w['A12'] = 'All margins, divided by all sales'; ans(w, 'E11', '=AVERAGE(E5:E8)'); ans(w, 'E12', '=D9/B9'); w['A13'] = 'Difference'; ans(w, 'E13', '=E11-E12'); fmt(w, 'B5:D9', N); fmt(w, 'E5:E9', P); todo(w, 'E11:E13', P)
    w = b.sheet('Checks', 'Numbers that have to be the same', 'US dollars', [44, 14, 14, 13], 'B5'); head(w, 4, ['Check', 'Number', 'Should be', 'Same?'])
    raw_n = 4 + len(RAW); dup = RAW[17][5] + RAW[36][5]; txt = sum(CL[i][5] for i in (14, 26))
    for i, (t, a, s, k) in enumerate([('Lines in the export', f'=COUNTA(Export!A5:A{raw_n})', 43, 1), ('Lines after cleaning', f'=COUNTA(Clean!A5:A{n})', '=B5-2', 1), ('Sales in the export, only real numbers', f'=SUM(Export!F5:F{raw_n})', None, 0), ('Plus two amounts with “USD”', round(txt, 2), None, 0), ('Minus two double lines', -round(dup, 2), None, 0), ('Sales after cleaning', f'=SUM(Clean!F5:F{n})', '=SUM(B7:B9)', 1), ('Sales in the report', '=Report!B9', '=B10', 1), ('Sales by product', '=Products!B9', '=B10', 1)]):
        r = 5 + i; w[f'A{r}'] = t; w[f'B{r}'] = a
        if s is not None: w[f'C{r}'] = s
        if k: ans(w, f'D{r}', f'=IF(ROUND(B{r}-C{r},0)=0,"Yes","No")'); todo(w, f'D{r}:D{r}', 'General'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    fmt(w, 'B5:C12', N); w.conditional_formatting.add('D5:D12', FormulaRule(formula=['D5="No"'], **RED)); w.conditional_formatting.add('D5:D12', FormulaRule(formula=['D5="Yes"'], **GRN)); b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/solace.xlsx', False); make(f'{o}/solace-finished.xlsx', True); show(f'{o}/solace-finished.xlsx')
