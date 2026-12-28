# Builds the e-commerce files. Run: python ecom.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
def make(path, done):
    b = Book('Pim & Paws: an online shop for pets', 'A made-up shop for the Marginova finance courses. No real company data.', [('Order', 'What we earn on one order'), ('Ads', 'Which channel brings good customers'), ('Again', 'Do they come back?'), ('Stock', 'What to buy again, and what’s stuck'), ('Peak', 'Cash before and after the big sale')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Order', 'One order', 'US dollars, average of all orders in 2026', [38, 14, 14, 14, 48], 'B5'); head(w, 4, ['', 'All orders', 'Food', 'Toys and beds', 'Where it comes from'])
    for r, (n, f, t, x) in enumerate([('What the customer pays', 58, 74, 'Orders, before discounts'), ('Discount', -3.5, -9, 'Codes and sales'), ('Goes back to customers (returns)', -1.1, -11.8, '2% for food, 18% for toys and beds'), ('Goods', -31.2, -25.1, 'What we pay the supplier'), ('Shipping and packing', -8.9, -9.4, 'Food is heavy'), ('Shipping of returns', -.2, -2.3, 'We pay for the way back'), ('Payment fees', -1.7, -1.9, 'About 3%')], 5): w[f'A{r}'] = n; w[f'C{r}'] = f; w[f'D{r}'] = t; w[f'E{r}'] = x; ans(w, f'B{r}', f'=C{r}*$C$14+D{r}*$D$14')
    w['A12'] = 'What is left before ads'; w['A13'] = 'In percent of what we keep'
    for c in 'BCD': ans(w, f'{c}12', f'=SUM({c}5:{c}11)'); ans(w, f'{c}13', f'={c}12/SUM({c}5:{c}7)')
    w['A14'] = 'Share of the orders'; w['C14'] = .7; w['D14'] = .3; fmt(w, 'C14:D14', '0%'); total(w, 12, 5); fmt(w, 'C5:D11', '#,##0.00;(#,##0.00)'); todo(w, 'B5:B11', '#,##0.00;(#,##0.00)'); todo(w, 'B12:D12', '#,##0.00;(#,##0.00)'); todo(w, 'B13:D13', P)
    w = b.sheet('Ads', 'What does a new customer cost?', 'November 2026, US dollars', [28, 12, 13, 13, 15, 15, 17, 14], 'B5'); head(w, 4, ['Channel', 'Ads', 'Revenue, says the channel', 'New customers', 'Dollars back for one dollar', 'Cost of a new customer', 'First order, before ads', 'After the first order'])
    for r, x in enumerate([('Search', 18000, 81000, 900), ('Social video', 26000, 130000, 780), ('Influencers', 9000, 22000, 410), ('Our own newsletter', 1200, 54000, 40)], 5):
        put(w, r, x[:4]); ans(w, f'E{r}', f'=C{r}/B{r}'); ans(w, f'F{r}', f'=B{r}/D{r}'); ans(w, f'G{r}', '=Order!$B$12'); ans(w, f'H{r}', f'=G{r}-F{r}')
    w['A9'] = 'All channels'; [w.__setitem__(f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCD']; ans(w, 'E9', '=C9/B9'); ans(w, 'F9', '=B9/D9'); ans(w, 'G9', '=Order!$B$12'); ans(w, 'H9', '=G9-F9'); total(w, 9, 8); w['A11'] = 'Revenue in our shop system'; w['C11'] = 214000; w['A12'] = 'Counted twice by the channels'; ans(w, 'C12', '=C9-C11'); todo(w, 'C12:C12'); fmt(w, 'B5:D9', N); fmt(w, 'C11:C11', N); todo(w, 'E5:E9', '0.0'); todo(w, 'F5:H9', '#,##0.00;(#,##0.00)')
    w = b.sheet('Again', 'Do they come back?', 'Out of 100 customers who bought for the first time in that month', [22] + [10] * 8 + [16], 'B5'); head(w, 4, ['First order in', 'Month 0', 1, 2, 3, 4, 5, 6, '', 'Orders in 6 months'])
    for r, x in enumerate([('Jan', 100, 22, 19, 17, 16, 15, 15), ('Feb', 100, 23, 19, 18, 16, 15, 14), ('Mar', 100, 21, 18, 17, 15, 14, 14), ('Apr', 100, 14, 10, 8, 7, 6, 6), ('May', 100, 22, 20, 17, 16, 15, 15)], 5): put(w, r, x); ans(w, f'J{r}', f'=SUM(B{r}:H{r})/100')
    w['A10'] = 'Average'; [ans(w, f'{c}10', f'=AVERAGE({c}5:{c}9)') for c in 'BCDEFGH']; ans(w, 'J10', '=AVERAGE(J5:J9)'); total(w, 10, 10); todo(w, 'B10:H10', '0'); todo(w, 'J5:J10', '0.00')
    for r, (n, f, g) in enumerate([('Before ads, one order', '=Order!B12', '#,##0.00'), ('In 6 months', '=B13*J10', '#,##0.00'), ('Cost of a new customer', '=Ads!F9', '#,##0.00'), ('Left after 6 months', '=B14-B15', '#,##0.00;(#,##0.00)'), ('Every dollar brings', '=B14/B15', '0.0')], 13): w[f'A{r}'] = n; ans(w, f'B{r}', f); todo(w, f'B{r}:B{r}', g)
    w = b.sheet('Stock', 'What do we buy?', 'Pieces, and US dollars', [30, 11, 13, 13, 13, 14, 14, 14], 'B5'); head(w, 4, ['Product', 'In stock', 'Sold a week', 'Cost of one', 'Weeks left', 'Weeks until new ones come', 'Money in it', 'What we do'])
    for r, x in enumerate([('Dry food, 10 kg', 840, 210, 24, 6), ('Wet food, box', 1900, 240, 17, 4), ('Cat litter', 620, 55, 9, 3), ('Dog bed, large', 410, 9, 38, 8), ('Chew toys', 1500, 130, 4, 7), ('Cat tree', 190, 2, 61, 9)], 5):
        put(w, r, x[:4]); w[f'F{r}'] = x[4]; ans(w, f'E{r}', f'=B{r}/C{r}'); ans(w, f'G{r}', f'=B{r}*D{r}'); ans(w, f'H{r}', f'=IF(E{r}<F{r}+2,"Buy now",IF(E{r}>26,"Sell it off","OK"))'); w[f'H{r}'].alignment = Alignment(horizontal='center')
    w['A11'] = 'All'; ans(w, 'G11', '=SUM(G5:G10)'); total(w, 11, 8); fmt(w, 'B5:B10', '#,##0'); todo(w, 'E5:E10', '0.0'); todo(w, 'G5:G11'); todo(w, 'H5:H10', 'General'); w['A12'] = 'In things that we should sell off'; ans(w, 'G12', '=SUMIFS(G5:G10,H5:H10,"Sell it off")'); todo(w, 'G12:G12'); [w.conditional_formatting.add('H5:H10', FormulaRule(formula=[f'H5="{t}"'], **k)) for t, k in (('OK', GRN), ('Buy now', dict(font=Font(color='7A5200', bold=True), fill=fill('FFE3A1'))), ('Sell it off', RED))]
    w = b.sheet('Peak', 'Cash around the big sale', 'US dollars', [34, 13, 13, 13, 13, 13, 13], 'B5'); head(w, 4, ['', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan'])
    for r, x in enumerate([('Sales', 150000, 155000, 160000, 330000, 260000, 130000), ('Returns, a month later', -5000, -5000, -5200, -5400, -21000, -24000), ('Pay for goods', -88000, -160000, -190000, -95000, -80000, -70000), ('Shipping and fees', -27000, -28000, -29000, -60000, -47000, -24000), ('Ads', -22000, -24000, -34000, -62000, -26000, -14000), ('Team and rent', -26000, -26000, -26000, -29000, -29000, -26000)], 5): put(w, r, x)
    w['A11'] = 'Change'; w['A12'] = 'Cash at the end'; w['A13'] = 'Cash at the start'; w['B13'] = 165000; 
    for i, c in enumerate('BCDEFG'): ans(w, f'{c}11', f'=SUM({c}5:{c}10)'); ans(w, f'{c}12', '=B13+B11' if i == 0 else f'={"BCDEFG"[i-1]}12+{c}11')
    fmt(w, 'B5:G10', N); fmt(w, 'B13:B13', N); total(w, 12, 7); todo(w, 'B11:G12'); w.conditional_formatting.add('B12:G12', FormulaRule(formula=['B12<0'], **RED))
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/pim-and-paws.xlsx', False); make(f'{o}/pim-and-paws-finished.xlsx', True); show(f'{o}/pim-and-paws-finished.xlsx')
