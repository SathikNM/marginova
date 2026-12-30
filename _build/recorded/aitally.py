# Builds the workbook for Tally Data Analysis with AI. The first sheet looks like an export from TallyPrime. Run: python aitally.py OUTDIR
import sys, os
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
N = IN
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='8A6100', bold=True), fill=fill('FFF1CC')); D = lambda m, d: date(2026, m, d)
ST, ME, HV, LA, CI, CA = 'Star Garments', 'Meenakshi Stores', 'Hotel Vaigai', 'Lakshmi Silks', 'City Bazaar', 'Cash sales'; ER, SU, KA = 'Erode Weavers', 'Surat Fabrics', 'Karur Towels'
V = [(D(m, d), p, 'Sales', a, n) for m, d, p, a, n in [(10, 3, ST, 210000, None), (10, 5, ME, 64000, None), (10, 8, HV, 88000, None), (10, 12, LA, 72000, None), (10, 15, CI, 38000, None), (10, 19, ST, 185000, None), (10, 23, CA, 26000, None), (10, 28, ME, 57000, None), (11, 2, ST, 260000, 'For Diwali'), (11, 3, LA, 118000, 'For Diwali'), (11, 4, ME, 96000, 'For Diwali'), (11, 5, CA, 52000, None), (11, 10, HV, 92000, 'Towels came late'), (11, 16, CI, 44000, None), (11, 20, ST, 170000, None), (11, 26, ME, 48000, None), (12, 1, ST, 195000, None), (12, 7, CI, 35000, None), (12, 11, LA, 66000, None), (12, 16, ME, 59000, None), (12, 21, ST, 140000, None), (12, 28, CA, 25000, None)]]
V += [(D(m, d), p, 'Purchase', a, n) for m, d, p, a, n in [(10, 1, SU, 240000, None), (10, 6, ER, 160000, None), (10, 14, KA, 85000, 'Bill KT-188'), (11, 3, SU, 190000, None), (11, 9, KA, 48500, 'Bill KT-209'), (11, 18, ER, 140000, None), (12, 4, ER, 120000, None), (12, 10, SU, 208800, None), (12, 18, KA, 40000, 'Bill KT-231'), (12, 22, SU, 151200, '60 silk sarees')]]
V += [(D(m, d), p, 'Receipt', a, None) for m, d, p, a in [(10, 10, ST, 150000), (10, 17, ME, 64000), (10, 24, HV, 88000), (10, 30, ST, 200000), (11, 6, LA, 72000), (11, 12, ME, 57000), (11, 17, CI, 38000), (11, 24, ST, 245000), (12, 3, LA, 118000), (12, 9, ST, 170000), (12, 15, ME, 144000), (12, 23, CI, 44000)]]
V += [(D(m, d), p, 'Payment', a, n) for m, d, p, a, n in [(10, 1, 'Rent', 35000, None), (10, 20, ER, 160000, None), (10, 27, SU, 240000, None), (10, 29, 'Electricity', 8400, None), (10, 31, 'Salaries', 110000, None), (11, 1, 'Rent', 35000, None), (11, 2, KA, 85000, 'Bill KT-188'), (11, 9, 'Tea and small things', 1100, 'Cash'), (11, 12, KA, 48500, 'Bill KT-209'), (11, 14, KA, 48500, 'Bill KT-209, from Selvi’s phone'), (11, 19, 'Repairs', 18000, 'Cash, shop front painted'), (11, 25, SU, 190000, None), (11, 27, 'Electricity', 7900, None), (11, 28, 'Tea and small things', 900, 'Cash'), (11, 30, 'Salaries', 110000, None), (12, 1, 'Rent', 35000, None), (12, 8, ER, 140000, None), (12, 28, 'Electricity', 8200, None)]]
V += [(D(10, 31), 'Depreciation', 'Journal', 12000, None), (D(11, 30), 'Depreciation', 'Journal', 12000, None), (D(12, 27), 'Suspense', 'Journal', 100000, 'Adjustment'), (D(11, 6), 'Bank', 'Contra', 50000, 'Cash to the bank'), (D(11, 21), 'Bank', 'Contra', 20000, 'Cash from the bank')]
O = ['Purchase', 'Sales', 'Receipt', 'Payment', 'Contra', 'Journal']; V.sort(key=lambda v: (v[0], O.index(v[2]))); cnt = dict(Sales=100, Purchase=50, Receipt=70, Payment=30, Journal=10, Contra=5); PRE = dict(Sales='S', Purchase='P', Receipt='R', Payment='PMT', Journal='J', Contra='C'); VV = []
for d, p, t, a, n in V:
    cnt[t] += 1
    if t == 'Sales' and cnt[t] == 118: cnt[t] += 1  # one number is missing
    VV.append((d, p, t, f'{PRE[t]}-{cnt[t]}', a, n))
STOCK = [('Towels, large', 400, 900, 1100, 180, D(12, 28)), ('Towels, small', 600, 500, 700, 70, D(12, 21)), ('Bed sheets, double', 300, 250, 380, 420, D(12, 21)), ('Bed sheets, single', 250, 200, 210, 290, D(12, 16)), ('Silk sarees', 120, 60, 50, 2400, D(12, 11)), ('Cotton sarees', 200, 300, 330, 650, D(12, 16)), ('Cloth for shirts, metres', 900, 1200, 1500, 140, D(12, 21)), ('Curtains, grey', 150, 0, 4, 520, D(10, 5)), ('Table cloths', 180, 100, 90, 160, D(12, 7)), ('Cloth for school uniforms, metres', 700, 0, 20, 150, D(10, 15))]
CASH = [(D(11, 1), 'From October', 4500, 0), (D(11, 5), 'Cash sales', 52000, 0), (D(11, 6), 'To the bank', 0, 50000), (D(11, 9), 'Tea and small things', 0, 1100), (D(11, 19), 'Shop front painted', 0, 18000), (D(11, 21), 'From the bank', 20000, 0), (D(11, 28), 'Tea and small things', 0, 900)]
FIX = [('PMT-40', 'Karur Towels, paid twice, 48,500', 'Ask for the money back. Enter it when it comes', 'Selvi'), ('PMT-41', '18,000 in cash', 'Ask the accountant', 'Accountant'), ('C-7', 'Probably from 18 November, and not from the 21st', 'Look at the bank statement, then correct the date', 'Selvi'), ('J-13', '1 lakh, “Adjustment”, on a Sunday', 'Who was it, and why? Then correct it', 'Arun'), ('S-118', 'The number is missing', 'Cancelled? Then enter it as cancelled', 'Arun')]
def book(path, done):
    b = Book('Palm Tree Textiles, Madurai', 'A made-up shop for the Marginova finance courses. Rupees, with GST. October to December 2026. It looks like an export from TallyPrime.', [('DayBook', 'Lesson 1: the export, as it comes out of Tally'), ('Clean', 'Lessons 2 and 3: the same data, as a table'), ('Months', 'Lesson 2: three months, and the customers'), ('Cash', 'Lesson 3: the cash box in November'), ('Stock', 'Lesson 4: what sells, and what sleeps'), ('Fix', 'Lesson 5: what a person corrects in Tally')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('DayBook', 'Palm Tree Textiles', 'Day Book, 1-Oct-26 to 30-Dec-26', [13, 34, 12, 11, 15, 15, 4, 11, 13, 32, 10], 'A5'); head(w, 4, ['Date', 'Particulars', 'Vch Type', 'Vch No.', 'Debit Amount', 'Credit Amount']); head(w, 4, ['Voucher?', 'Amount', 'Note', 'Month'], 8); k = 5
    for d, p, t, no, a, n in VV:
        put(w, k, [d, p, t, no, a if t in ('Sales', 'Payment', 'Journal', 'Contra') else None, None if t in ('Sales', 'Payment', 'Journal', 'Contra') else a]); k += 1
        if n: w.cell(k, 2, n).font = Font(italic=True, color='46527A'); k += 1
    last = k - 1; w[f'B{k}'] = 'Total'; w[f'E{k}'] = f'=SUM(E5:E{last})'; w[f'F{k}'] = f'=SUM(F5:F{last})'; total(w, k, 6)
    if done:
        for r in range(5, k + 1): w[f'H{r}'] = f'=ISNUMBER(A{r})'; w[f'I{r}'] = f'=IF(H{r},E{r}+F{r},0)'; w[f'J{r}'] = f'=IF(AND(H{r},A{r+1}=""),B{r+1},"")' if r < last else ''; w[f'K{r}'] = f'=IF(H{r},TEXT(A{r},"MMM"),"")'
    fmt(w, f'A5:A{k}', 'd-mmm-yy'); fmt(w, f'E5:F{k}', N); todo(w, f'H5:H{k}', 'General'); todo(w, f'I5:I{k}', N); todo(w, f'J5:K{k}', 'General')
    w = b.sheet('Clean', 'One row for each voucher', 'The export from lesson 1, without the rows that aren’t vouchers', [12, 11, 10, 25, 13, 30, 9, 11, 13, 17], 'A5'); head(w, 4, ['Date', 'Type', 'Number', 'Who or what', 'Amount', 'Note', 'Month', 'Day', 'How often?', 'Cash, too much?'])
    e = 4 + len(VV)
    for i, (d, p, t, no, a, n) in enumerate(VV): r = 5 + i; put(w, r, [d, t, no, p, a, n, d.strftime('%b')]); ans(w, f'H{r}', f'=TEXT(A{r},"DDD")'); ans(w, f'I{r}', f'=COUNTIFS($B$5:$B${e},B{r},$D$5:$D${e},D{r},$E$5:$E${e},E{r},$F$5:$F${e},"Bill*")'); ans(w, f'J{r}', f'=IF(AND(B{r}="Payment",LEFT(F{r},4)="Cash",E{r}>10000),"look","")')
    fmt(w, f'A5:A{e}', DT); fmt(w, f'E5:E{e}', N); todo(w, f'H5:H{e}', 'General'); todo(w, f'I5:I{e}', '0'); todo(w, f'J5:J{e}', 'General'); w.conditional_formatting.add(f'H5:H{e}', FormulaRule(formula=['AND(H5="Sun",OR(B5="Journal",B5="Payment"))'], **YEL)); w.conditional_formatting.add(f'I5:I{e}', FormulaRule(formula=['AND(ISNUMBER(I5),I5>1)'], **RED)); w.conditional_formatting.add(f'J5:J{e}', FormulaRule(formula=['J5="look"'], **RED))
    w = b.sheet('Months', 'Three months', 'From the sheet Clean. December only until the 29th', [30, 13, 13, 13, 14, 11], 'B5'); head(w, 4, ['Rupees', 'Oct', 'Nov', 'Dec', 'Together', 'Share'])
    for i, t in enumerate(['Sales', 'Purchase', 'Receipt', 'Payment']):
        r = 5 + i; w[f'A{r}'] = t; [ans(w, f'{c}{r}', f'=SUMIFS(Clean!$E$5:$E${e},Clean!$B$5:$B${e},$A{r},Clean!$G$5:$G${e},{c}$4)') for c in 'BCD']; ans(w, f'E{r}', f'=SUM(B{r}:D{r})')
    head(w, 11, ['Sales to', 'Oct', 'Nov', 'Dec', 'Together', 'Share'])
    for i, t in enumerate([ST, ME, LA, HV, CI, CA]):
        r = 12 + i; w[f'A{r}'] = t; [ans(w, f'{c}{r}', f'=SUMIFS(Clean!$E$5:$E${e},Clean!$B$5:$B${e},"Sales",Clean!$D$5:$D${e},$A{r},Clean!$G$5:$G${e},{c}$11)') for c in 'BCD']; ans(w, f'E{r}', f'=SUM(B{r}:D{r})'); ans(w, f'F{r}', f'=E{r}/$E$18')
    w['A18'] = 'All sales'; [ans(w, f'{c}18', f'=SUM({c}12:{c}17)') for c in 'BCDE']; todo(w, 'B5:E8', N); todo(w, 'B12:E18', N); todo(w, 'F12:F17', '0%'); total(w, 18, 6)
    w = b.sheet('Cash', 'The cash box, November 2026', 'A box can be empty. But it can’t have less than nothing', [13, 30, 12, 12, 13], 'A5'); head(w, 4, ['Date', 'What', 'In', 'Out', 'In the box'])
    for i, r in enumerate(CASH): k = 5 + i; put(w, k, list(r)); ans(w, f'E{k}', '=C5-D5' if i == 0 else f'=E{k-1}+C{k}-D{k}')
    fmt(w, 'A5:A11', DT); fmt(w, 'C5:D11', N); todo(w, 'E5:E11', N); w.conditional_formatting.add('E5:E11', FormulaRule(formula=['AND(ISNUMBER(E5),E5<0)'], **RED))
    w = b.sheet('Stock', 'Stock on 29 December 2026', 'From the Stock Summary. In and out: October to December', [34, 10, 10, 10, 11, 10, 13, 14, 13, 14], 'B5'); head(w, 4, ['Item', 'On 1 Oct', 'In', 'Out', 'Now', 'Cost of one', 'Value', 'Months it lasts', 'Last sale', 'Group'])
    for i, (n, op, i_, ou, c, d) in enumerate(STOCK): k = 5 + i; put(w, k, [n, op, i_, ou, f'=B{k}+C{k}-D{k}', c, f'=E{k}*F{k}']); w[f'I{k}'] = d; ans(w, f'H{k}', f'=E{k}/(D{k}/3)'); ans(w, f'J{k}', f'=IF(H{k}<1,"order now",IF(H{k}>6,"sleeps","ok"))')
    w['A15'] = 'All items'; w['G15'] = '=SUM(G5:G14)'; w['A16'] = 'Money that sleeps'; ans(w, 'G16', '=SUMIF(J5:J14,"sleeps",G5:G14)'); fmt(w, 'B5:G15', N); fmt(w, 'I5:I14', DT); todo(w, 'H5:H14', '0.0'); todo(w, 'J5:J14', 'General'); todo(w, 'G16:G16', N); total(w, 15, 10)
    for t, z in (('sleeps', RED), ('order now', YEL), ('ok', GRN)): w.conditional_formatting.add('J5:J14', FormulaRule(formula=[f'J5="{t}"'], **z))
    w = b.sheet('Fix', 'What we correct in Tally', 'A person does it. First a backup, then one voucher after the other', [12, 52, 52, 14, 10], 'A5'); head(w, 4, ['Voucher', 'What’s wrong?', 'What do we do?', 'Who?', 'Done?'])
    for i, r in enumerate(FIX):
        if done: put(w, 5 + i, list(r))
    todo(w, 'A5:E9', 'General'); w['A11'] = 'Still open'; w['B11'] = '=COUNTA(A5:A9)-COUNTIF(E5:E9,"yes")'; total(w, 11, 5); w['B11'].alignment = Alignment(horizontal='left'); w.conditional_formatting.add('E5:E9', FormulaRule(formula=['E5="yes"'], **GRN))
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/palmtree.xlsx', False); book(f'{o}/palmtree-finished.xlsx', True); show(f'{o}/palmtree-finished.xlsx')
