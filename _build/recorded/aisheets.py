# Builds the workbook for Google Sheets with Gemini for Finance: Paper Crane, a small design studio. Run: python aisheets.py OUTDIR
import sys, os, random
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
PE = [('Ana', 62), ('Ben', 48), ('Chloe', 55), ('Dev', 48), ('Emil', 40), ('Fay', 70)]
PJ = [('Owl Books', 9500, 'USD'), ('Lemon Bank', 24000, 'USD'), ('Nordic Tea', 14000, 'EUR'), ('Fig Hotel', 12500, 'USD'), ('Kite Museum', 16000, 'EUR')]
H = [('Ana', 'Owl Books', 34), ('Ben', 'Owl Books', 52), ('Chloe', 'Owl Books', 41), ('Fay', 'Owl Books', 18), ('Ana', 'Lemon Bank', 61), ('Dev', 'Lemon Bank', 88), ('Emil', 'Lemon Bank', 74), ('Fay', 'Lemon Bank', 39), ('Ben', 'Nordic Tea', 63), ('Chloe', 'Nordic Tea', 58), ('Fay', 'Nordic Tea', 21), ('Ana', 'Fig Hotel', 27), ('Dev', 'Fig Hotel', 49), ('Emil', 'Fig Hotel', 56), ('Chloe', 'Kite Museum', 47), ('Emil', 'Kite Museum', 33), ('Fay', 'Kite Museum', 44), ('Ben', 'Owl Book', 24), ('Dev', 'Owl  Books', 16)]
random.seed(39); ROW = []
for p, j, h in H:  # each number over the four weeks
    a = [round(h / 4)] * 4; a[3] = h - sum(a[:3])
    ROW += [(date(2026, 11, 2 + 7 * i), p, j, x) for i, x in enumerate(a)] if h > 24 else [(date(2026, 11, 9), p, j, h // 2), (date(2026, 11, 23), p, j, h - h // 2)]
ROW.sort(key=lambda r: (r[0], r[1]))
# text, amount, the answer to an open question (one cell at a time), the answer with a list, what's right
EX = [('ADOBE *CREATIVE CLOUD', 329, 'Software', 'Software', 'Software'), ('FIGMA MONTHLY', 180, 'Design tools', 'Software', 'Software'), ('UBER TRIP 7TH AVE', 34, 'Transportation', 'Travel', 'Travel'), ('UBER EATS', 86, 'Meals', 'Food', 'Food'), ('DELTA AIR 006234', 612, 'Airfare', 'Travel', 'Travel'), ('APPLE STORE R112', 2899, 'Electronics', 'Equipment', 'Equipment'), ('APPLE.COM/BILL', 12, 'Subscriptions', 'Software', 'Software'), ('AMZN MKTP US*2K4', 147, 'Shopping', 'Unclear', 'Office'), ('WEWORK 5TH FLOOR', 3400, 'Rent', 'Office', 'Office'), ('BLUE BOTTLE COFFEE', 41, 'Coffee', 'Food', 'Food'), ('HILTON CHICAGO', 743, 'Lodging', 'Travel', 'Travel'), ('GOOGLE *ADS4471', 1250, 'Advertising', 'Marketing', 'Marketing'), ('GOOGLE *WORKSPACE', 144, 'Software', 'Software', 'Software'), ('LINKEDIN PREMIUM', 60, 'Professional services', 'Marketing', 'Software'), ('STAPLES 0231', 95, 'Office supplies', 'Office', 'Office'), ('SQ *LUIGI', 210, 'Restaurants', 'Unclear', 'Food'), ('MAILCHIMP', 75, 'Email marketing', 'Marketing', 'Marketing'), ('AMTRAK 8821', 188, 'Train tickets', 'Travel', 'Travel'), ('SHUTTERSTOCK', 249, 'Stock photos', 'Software', 'Software'), ('CON EDISON', 264, 'Utilities', 'Office', 'Office'), ('PAYPAL *JTHOMPSON', 900, 'Transfer', 'Unclear', 'Freelancer'), ('WACOM STORE', 419, 'Hardware', 'Equipment', 'Equipment'), ('ZOOM.US', 48, 'Video conferencing', 'Software', 'Software'), ('CHIPOTLE 1882', 63, 'Fast food', 'Food', 'Food')]
CAT = ['Software', 'Travel', 'Food', 'Office', 'Equipment', 'Marketing', 'Freelancer', 'Unclear']
INV = [('PC-141', 'Nordic Tea', 14000, 'EUR'), ('PC-142', 'Kite Museum', 16000, 'EUR'), ('PC-143', 'Lemon Bank', 24000, 'USD'), ('PC-144', 'Fig Hotel', 12500, 'USD'), ('PC-145', 'Owl Books', 9500, 'USD')]
def book(path, done):
    b = Book('Paper Crane', 'A made-up design studio with six people, for the Marginova finance courses. November 2026. Open it in Google Sheets: File, Import, or File, Save as Google Sheets.', [('Hours', 'Lesson 1: who worked on what'), ('People', 'What an hour costs us. Not for clients'), ('Projects', 'Lesson 1: the profit of each project'), ('Expenses', 'Lesson 2: 24 payments with the company card'), ('Categories', 'Lessons 2 and 3: the total for each category'), ('Rates', 'Lesson 4: invoices in euros. The exchange rates are made up'), ('Share', 'Lesson 5: who may see what?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; e = 4 + len(ROW)
    w = b.sheet('Hours', 'Hours in November', 'Everybody types their own hours', [14, 12, 18, 10, 4, 34, 12], 'A5'); head(w, 4, ['Week', 'Person', 'Project', 'Hours'])
    for i, r in enumerate(ROW): put(w, 5 + i, list(r))
    fmt(w, f'A5:A{e}', DT); w['F5'] = 'All hours'; w['F6'] = 'Hours in the sheet Projects'; w['F7'] = 'Missing'; ans(w, 'G5', f'=SUM(D5:D{e})'); ans(w, 'G6', '=SUM(Projects!D5:D9)'); ans(w, 'G7', '=G5-G6'); todo(w, 'G5:G7', '0')
    w = b.sheet('People', 'What one hour costs us', 'Salary and social costs, divided by the hours', [14, 14], 'A5'); head(w, 4, ['Person', 'Dollars'])
    for i, r in enumerate(PE): put(w, 5 + i, list(r))
    w = b.sheet('Projects', 'Is the project worth it?', 'Dollars. Euros at 1.10, the made-up average rate of November', [18, 12, 12, 10, 12, 13, 11], 'A5'); head(w, 4, ['Project', 'Fee', 'Fee, dollars', 'Hours', 'Cost', 'Profit', '%'])
    for i, (p, f, c) in enumerate(PJ):
        k = 5 + i; put(w, k, [p, f]); w[f'C{k}'] = f'=B{k}*Rates!$F$5' if c == 'EUR' else f'=B{k}'; ans(w, f'D{k}', f'=SUMIFS(Hours!$D$5:$D${e},Hours!$C$5:$C${e},A{k})')
        ans(w, f'E{k}', f'=SUMPRODUCT((Hours!$C$5:$C${e}=A{k})*Hours!$D$5:$D${e}*SUMIF(People!$A$5:$A$10,Hours!$B$5:$B${e},People!$B$5:$B$10))'); ans(w, f'F{k}', f'=C{k}-E{k}'); ans(w, f'G{k}', f'=F{k}/C{k}')
    w['A10'] = 'Together'; w['C10'] = '=SUM(C5:C9)'
    for c in 'DEF': ans(w, f'{c}10', f'=SUM({c}5:{c}9)')
    ans(w, 'G10', '=F10/C10'); fmt(w, 'B5:C10', N); todo(w, 'D5:F9', N); todo(w, 'G5:G10', '0%'); fmt(w, 'D10:F10', N); total(w, 10, 7)
    w = b.sheet('Expenses', 'The company card, November', 'The two columns with answers are from Claude, one cell at a time. Gemini may answer in another way', [26, 11, 24, 24, 18, 10], 'A5'); head(w, 4, ['Text', 'Dollars', 'Open question', 'With a list', 'What’s right', 'Same?'])
    for i, (t, a, x, y, z) in enumerate(EX): k = 5 + i; put(w, k, [t, a, x, y, z]); ans(w, f'F{k}', f'=IF(D{k}=E{k},"ok","look")')
    x = 4 + len(EX); fmt(w, f'B5:B{x}', N); todo(w, f'F5:F{x}', 'General'); w[f'E{x+1}'] = 'To look at'; ans(w, f'F{x+1}', f'=COUNTIF(F5:F{x},"look")'); todo(w, f'F{x+1}:F{x+1}', '0')
    w.conditional_formatting.add(f'D5:D{x}', FormulaRule(formula=['D5="Unclear"'], **RED)); w.conditional_formatting.add(f'F5:F{x}', FormulaRule(formula=['F5="look"'], **RED))
    w = b.sheet('Categories', 'Expenses by category', 'A formula, next to an answer that’s only a text', [18, 16, 20, 4, 30, 12], 'A5'); head(w, 4, ['Category', 'With a formula', 'Answer from an AI'])
    for i, c in enumerate(CAT):
        k = 5 + i; w[f'A{k}'] = c; ans(w, f'B{k}', f'=SUMIFS(Expenses!$B$5:$B${x},Expenses!$D$5:$D${x},A{k})'); v = sum(r[1] for r in EX if r[3] == c); w[f'C{k}'] = f'{v:,}'; w[f'C{k}'].alignment = Alignment(horizontal='left')
    w['A13'] = 'Together'; w['B13'] = '=SUM(B5:B12)'; w['C13'] = '=SUM(C5:C12)'; w['E5'] = 'All expenses'; w['F5'] = f'=SUM(Expenses!B5:B{x})'; w['E6'] = 'Difference to the formulas'; ans(w, 'F6', '=F5-B13'); todo(w, 'B5:B12', N); fmt(w, 'B13:C13', '#,##0'); fmt(w, 'F5:F5', N); todo(w, 'F6:F6', '0'); total(w, 13, 3)
    w = b.sheet('Rates', 'Invoices in two currencies', 'The rates are made up. In Google Sheets, GOOGLEFINANCE gives you the real one, and it changes', [12, 18, 12, 11, 34, 12, 14, 14], 'A8')
    w['E4'] = 'One euro in dollars'; w['F4'] = 'Rate'; [setattr(w[c], 'font', Font(bold=True)) for c in ('E4', 'F4')]; w['E5'] = 'Average of November, closed'; w['F5'] = 1.10; w['E6'] = 'Today, 14 December'; w['F6'] = 1.14; fmt(w, 'F5:F6', '0.00')
    head(w, 7, ['Invoice', 'Client', 'Amount', 'Currency', '', '', 'With today’s rate', 'With the closed rate'])
    for i, r in enumerate(INV): k = 8 + i; put(w, k, list(r)); ans(w, f'G{k}', f'=IF(D{k}="EUR",C{k}*$F$6,C{k})'); ans(w, f'H{k}', f'=IF(D{k}="EUR",C{k}*$F$5,C{k})')
    w['B13'] = 'Revenue, November'; w['E13'] = 'Difference'; ans(w, 'F13', '=G13-H13'); [ans(w, f'{c}13', f'=SUM({c}8:{c}12)') for c in 'GH']; fmt(w, 'C8:C12', N); todo(w, 'G8:H12', N); todo(w, 'F13:F13', N); fmt(w, 'G13:H13', N); total(w, 13, 8)
    w = b.sheet('Share', 'Who may see what?', 'If you share the file, you share all of it. Hidden sheets, too', [18, 16, 16, 16, 40], 'A5'); head(w, 4, ['Sheet', 'Team', 'Accountant', 'Client', 'Why?'])
    for i, r in enumerate([('Hours', 'yes', 'yes', None, 'The client sees only their own project'), ('People', 'no', 'yes', None, 'What an hour costs is close to a salary'), ('Projects', 'yes', 'yes', None, 'Our profit isn’t for clients'), ('Expenses', 'yes', 'yes', None, None), ('Rates', 'yes', 'yes', None, None)]): put(w, 5 + i, list(r)); ans(w, f'D{5+i}', 'no')
    todo(w, 'D5:D9', 'General'); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/papercrane.xlsx', False); book(f'{o}/papercrane-finished.xlsx', True); show(f'{o}/papercrane-finished.xlsx')
