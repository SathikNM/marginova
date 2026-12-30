# Builds the files for AI for Accounting Students. Run: python aistudent.py OUTDIR
import sys, os
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
TX = [('Lena puts her own money into the bank', 'Bank', 'Capital', 12000), ('She buys shelves and pays', 'Equipment', 'Bank', 3600), ('Tea comes from a supplier, she pays later', 'Stock', 'Suppliers', 2700), ('Rent for September, October and November, paid', 'Rent paid in advance', 'Bank', 2400), ('Customers pay in the shop', 'Bank', 'Sales', 4100), ('A hotel buys tea and pays later', 'Customers', 'Sales', 1350), ('She pays a part to the supplier', 'Suppliers', 'Bank', 1500), ('Wages, paid', 'Wages', 'Bank', 1250)]
AC = ['Bank', 'Customers', 'Stock', 'Rent paid in advance', 'Equipment', 'Suppliers', 'Capital', 'Sales', 'Wages']
MY = [(7350, None), (1530, None), (2700, None), (2400, None), (3600, None), (None, 1200), (None, 12000), (None, 5450), (1250, None)]
AD = [('Sales', 5450, None), ('Cost of the tea that we sold', '=-(2700-1000)', '2,700 bought, 1,000 still on the shelf'), ('Wages', -1250, None), ('Rent for September', '=-2400/3', '2,400 for three months'), ('Depreciation of the shelves', '=-3600/5/12', '3,600, five years'), ('Power, the bill isn’t here yet', -120, 'The meter says about 120')]
EX = [('Debit and credit', 10, .9), ('Trial balance and mistakes', 10, .8), ('Adjusting entries', 25, .52), ('Bank reconciliation', 15, .6), ('Stock and cost of sales', 15, .7), ('Depreciation', 10, .85), ('Cash flow', 15, .4)]
def make(path, done):
    b = Book('Fern & Field: the first month of a tea shop', 'A made-up shop for accounting students, for the Marginova finance courses. No real company data.', [('Journal', 'Lesson 1: eight things that happened in September'), ('Trial', 'Lesson 2: a trial balance with one mistake'), ('Adjust', 'Lesson 3: profit or loss?'), ('Exam', 'Lesson 4: where do you lose points?'), ('Page', 'Lesson 5: the numbers for your one page')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Journal', 'What happened in September?', 'US dollars. Which account gets the debit, and which one the credit?', [6, 46, 22, 22, 12], 'A5'); head(w, 4, ['No.', 'What happened', 'Debit', 'Credit', 'Amount'])
    for i, (t, d, c, a) in enumerate(TX): r = 5 + i; put(w, r, [i + 1, t, None, None, a]); ans(w, f'C{r}', d); ans(w, f'D{r}', c)
    todo(w, 'C5:D12', 'General'); fmt(w, 'E5:E12', N); w['B14'] = 'Accounts: ' + ', '.join(AC); w['B14'].alignment = Alignment(wrap_text=True, vertical='top'); w.row_dimensions[14].height = 48
    w = b.sheet('Trial', 'My trial balance', 'US dollars. Something’s wrong. A student typed columns B and C', [26, 13, 13, 4, 15, 13], 'B5'); head(w, 4, ['Account', 'Debit', 'Credit']); head(w, 4, ['From the journal', 'Difference'], 5)
    J = "Journal!$E$5:$E$12"
    for i, (a, (d, c)) in enumerate(zip(AC, MY)): r = 5 + i; put(w, r, [a, d, c]); ans(w, f'E{r}', f'=ABS(SUMIFS({J},Journal!$C$5:$C$12,A{r})-SUMIFS({J},Journal!$D$5:$D$12,A{r}))'); ans(w, f'F{r}', f'=B{r}+C{r}-E{r}')
    w['A14'] = 'All'; w['B14'] = '=SUM(B5:B13)'; w['C14'] = '=SUM(C5:C13)'; total(w, 14, 3); fmt(w, 'B5:C14', N); todo(w, 'E5:F13'); w['A16'] = 'Difference'; ans(w, 'B16', '=B14-C14'); w['A17'] = 'Divided by 2'; ans(w, 'B17', '=B16/2'); w['A18'] = 'Divided by 9'; ans(w, 'B18', '=B16/9'); todo(w, 'B16:B18', '#,##0.0')
    w.conditional_formatting.add('F5:F13', FormulaRule(formula=['AND(F5<>"",F5<>0)'], **RED))
    w = b.sheet('Adjust', 'Did the shop make a profit in September?', 'US dollars. A minus is a cost', [34, 13, 40, 4, 34, 13], 'B5'); head(w, 4, ['', 'Your answer', 'What you know']); head(w, 4, ['An answer from the internet', ''], 5)
    for i, (t, v, n) in enumerate(AD): r = 5 + i; w[f'A{r}'] = t; w[f'C{r}'] = n; (w.__setitem__(f'B{r}', v) if i in (0, 2) else ans(w, f'B{r}', v)); w[f'E{r}'] = t; w[f'F{r}'] = [5450, -1700, -1250, -2400, -60, -120][i]
    w['A11'] = 'Profit (loss)'; ans(w, 'B11', '=SUM(B5:B10)'); w['E11'] = 'Profit (loss)'; w['F11'] = '=SUM(F5:F10)'; total(w, 11, 3); total(w, 11, 2, 5); todo(w, 'B6:B6'); todo(w, 'B8:B10'); fmt(w, 'B5:B11', N); fmt(w, 'F5:F11', N)
    for i, (t, v) in enumerate([('Proof: what the shop has', None), ('Bank', 7350), ('Customers', 1350), ('Stock, on the shelf', 1000), ('Rent for October and November', '=2400+B8'), ('Shelves', '=3600+B9'), ('All', '=SUM(B14:B18)'), ('Who paid for it?', None), ('Suppliers, and the power bill', '=1200-B10'), ('Lena’s capital', 12000), ('Profit', '=B11'), ('All', '=SUM(B21:B23)')]): r = 13 + i; w[f'A{r}'] = t; ans(w, f'B{r}', v) if v is not None else None
    for r in (13, 20): w[f'A{r}'].font = Font(bold=True)
    todo(w, 'B14:B18'); todo(w, 'B21:B23'); total(w, 19, 2); total(w, 24, 2); fmt(w, 'B19:B19', N); fmt(w, 'B24:B24', N)
    w = b.sheet('Exam', 'Ten hours until the exam', 'Points in the exam, and your result in the practice test', [30, 13, 14, 15, 14, 15], 'B5'); head(w, 4, ['Topic', 'Points', 'Your result', 'Points you lose', 'Share', 'Minutes'])
    for i, (t, p, s) in enumerate(EX): r = 5 + i; put(w, r, [t, p, s]); ans(w, f'D{r}', f'=B{r}*(1-C{r})'); ans(w, f'E{r}', f'=D{r}/D$12'); ans(w, f'F{r}', f'=E{r}*$B$14')
    w['A12'] = 'All'; w['B12'] = '=SUM(B5:B11)'; [ans(w, f'{c}12', f'=SUM({c}5:{c}11)') for c in 'DEF']; ans(w, 'C12', '=1-D12/B12'); total(w, 12, 6); put(w, 14, ['Minutes until the exam', 600]); fmt(w, 'B5:B14', '0'); fmt(w, 'C5:C12', '0%'); todo(w, 'D5:D11', '0.0'); todo(w, 'E5:E11', '0%'); todo(w, 'F5:F11', '0'); w['D12'].number_format = '0.0'; w['E12'].number_format = '0%'; w['F12'].number_format = '0'; w['C12'].number_format = '0%'
    w = b.sheet('Page', 'Numbers for your one page', 'Four questions that a person asks who has a tea shop', [52, 13, 46], 'B5'); head(w, 4, ['Question', 'Answer', 'How you get it'])
    for i, (t, v, z, h) in enumerate([('Did we make a profit?', '=Adjust!B11', N, 'Sales minus the costs of September'), ('Of each 100 dollars that we sell, what’s left after the tea?', '=(Adjust!B5+Adjust!B6)/Adjust!B5', P, 'Sales minus cost of the tea, divided by sales'), ('We made a profit. How much money left the bank?', '=12000-7350', N, 'Lena’s 12,000 minus the bank now'), ('How much do we have to sell to reach zero?', '=(1250+800+60+120)/B6', N, 'The other costs, divided by what’s left of each dollar')]): r = 5 + i; w[f'A{r}'] = t; ans(w, f'B{r}', v); w[f'C{r}'] = h; todo(w, f'B{r}:B{r}', z)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/fern.xlsx', False); make(f'{o}/fern-finished.xlsx', True); show(f'{o}/fern-finished.xlsx')
