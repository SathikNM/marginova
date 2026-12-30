# Builds the AI for Finance Beginners files. Run: python firstweek.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
REV = [('Bike rental', 61200, 68900, 43500), ('Repairs', 18400, 19100, 21300), ('Bike sales', 32600, 29800, 24900)]
OVH = [('Payroll', 44000, 45500, 41000), ('Rent', 14500, 14500, 14500), ('Other costs', 8900, 9400, 7800)]
D = lambda d, m=10: dt.date(2026, m, d)
BILLS = [('Parts Direct', D(12), 1840, 'Yes'), ('City Power', D(14), 620, 'Yes'), ('Velo Import', D(16), 8400, 'No'), ('Shop Rent Co', D(19), 7250, 'No'), ('Tyre House', D(19), 1310, 'No'), ('CleanTeam', D(20), 480, 'No'), ('Parts Direct', D(20), 2260, 'No'), ('Print Corner', D(20), 195, 'Yes'), ('Velo Import', D(21), -1150, 'No'), ('Helmet World', D(21), 1720, 'No'), ('Phone Line', D(21), 240, 'No'), ('Parts Direct', D(22), 2260, 'No'), ('Baylor Insurance', D(23), 3900, 'No'), ('Van Lease', 'Fri 23 Oct', 690, 'No'), ('Tyre House', D(26), 980, 'No'), ('Web Studio', D(27), 750, 'No'), ('City Water', D(28), 310, 'No'), ('Velo Import', D(30), 12600, 'No'), ('Parts Direct', D(2, 11), 1430, 'No'), ('CleanTeam', D(3, 11), 480, 'No'), ('Harbour Radio', D(5, 11), 900, 'No'), ('Lock & Key', D(6, 11), 365, 'No'), ('Helmet World', D(9, 11), 1105, 'No'), ('City Power', D(13, 11), 640, 'No')]
WEEK = [('Explain the month in an email', 90, 'No', 2, 'Yes', 35), ('Sort 60 card payments', 80, 'No', 1, 'Yes', 25), ('Write payment reminders', 75, 'No', 2, 'Yes', 30), ('Write and repair formulas', 70, 'No', 2, 'Yes', 30), ('Read letters and contracts', 60, 'No', 2, 'Yes', 25), ('Tidy up meeting notes', 45, 'No', 1, 'Yes', 15), ('Payroll list', 120, 'Yes', 3, 'No', None), ('Approve and pay bills', 60, 'Yes', 3, 'No', None), ('Cash forecast', 150, 'No', 3, 'Yes', 95), ('Sales tax return', 110, 'No', 3, 'Yes', 90)]
def make(path, done):
    b = Book('Tidewater Bikes: your first week', 'A made-up company for the Marginova finance courses. It rents, repairs and sells bikes in two shops. No real company data.', [('Numbers', 'Monday: profit, stock, bills and the bank account'), ('Loan', 'Tuesday: the promise to the bank. The letter is in loan-letter.docx'), ('Notes', 'Wednesday: rough notes for the email to the bank'), ('Bills', 'Thursday: 24 bills'), ('Week', 'Friday: ten tasks, and what to do with each one')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Numbers', 'Tidewater Bikes: July to September 2026', 'US dollars', [36, 13, 13, 13, 15], 'B5'); head(w, 4, ['', 'July', 'August', 'September', 'Three months'])
    rows = [*REV, ('Revenue', '=SUM(#5:#7)'), ('Cost of bikes and parts', 31900, 30700, 28100), ('Gross profit', '=#8-#9'), *OVH, ('EBITDA', '=#10-SUM(#11:#13)')]
    for i, x in enumerate(rows):
        r = 5 + i; w[f'A{r}'] = x[0]
        for j, c in enumerate('BCD'): w[f'{c}{r}'] = x[1].replace('#', c) if len(x) == 2 else x[1 + j]
        w[f'E{r}'] = f'=SUM(B{r}:D{r})'
        if len(x) == 2: total(w, r, 5)
    fmt(w, 'B5:E14', N); head(w, 17, ['At the end of', 'June', 'September', 'Change', 'Effect on cash'])
    for r, x in enumerate([('Bikes and parts in stock', 71000, 96000), ('Customers owe us', 12000, 14500), ('We owe suppliers', 41000, 38000), ('Bank account', 84900, 52300)], 18): put(w, r, x); w[f'D{r}'] = f'=C{r}-B{r}'
    for r in (18, 19): ans(w, f'E{r}', f'=-D{r}')
    ans(w, 'E20', '=D20'); w['A22'] = 'Loan payments in the three months'; w['B22'] = 31000
    w['A24'] = 'Does it explain the bank account?'; w['A24'].font = Font(bold=True); w['A25'] = 'EBITDA and the effects on cash'; ans(w, 'B25', '=E14+SUM(E18:E20)-B22'); w['A26'] = 'The bank account really changed by'; ans(w, 'B26', '=D21'); w['A27'] = 'Not explained'; ans(w, 'B27', '=B25-B26')
    fmt(w, 'B18:E22', N); todo(w, 'E18:E20'); todo(w, 'B25:B27'); fmt(w, 'B27:B27', '#,##0;(#,##0);0')
    w = b.sheet('Loan', 'Do we keep our promise to the bank?', 'Paragraph 2 of the letter: the ratio has to be at least 1.20', [40, 14, 14, 14, 14, 15], 'B5'); head(w, 4, ['', 'Oct to Dec 25', 'Jan to Mar 26', 'Apr to Jun 26', 'Jul to Sep 26', 'Four quarters'])
    put(w, 5, ['EBITDA', 18600, 9200, 84300, 28900]); put(w, 6, ['Interest and loan payments', 31000, 31000, 31000, 31000])
    for r in (5, 6): w[f'F{r}'] = f'=SUM(B{r}:E{r})'
    fmt(w, 'B5:F6', N); w['A8'] = 'Ratio'; ans(w, 'B8', '=F5/F6'); w['A9'] = 'The bank wants at least'; w['B9'] = 1.2; w['A10'] = 'EBITDA that is missing'; ans(w, 'B10', '=MAX(0,B9*F6-F5)')
    w['A12'] = 'One-time cost: moving the shop, March 2026'; w['B12'] = 9400; w['A13'] = 'Ratio, if the bank agrees to add it back'; ans(w, 'B13', '=(F5+B12)/F6')
    todo(w, 'B8:B8', '0.00'); todo(w, 'B10:B10'); todo(w, 'B13:B13', '0.00'); fmt(w, 'B9:B9', '0.00'); fmt(w, 'B12:B12', N)
    w.conditional_formatting.add('B8', FormulaRule(formula=['AND(ISNUMBER(B8),B8<B9)'], **RED)); w.conditional_formatting.add('B13', FormulaRule(formula=['AND(ISNUMBER(B13),B13>=B9)'], **GRN))
    w = b.sheet('Notes', 'Rough notes for the email', 'Written after the call with the owner', [110], None)
    for i, t in enumerate(NOTES): w[f'A{4+i}'] = t
    w = b.sheet('Bills', 'Open bills on Friday, 16 October 2026', 'US dollars. Which ones do we pay in the week from 19 to 23 October?', [9, 20, 14, 12, 9, 5, 34, 14], 'A5'); head(w, 4, ['Bill', 'Supplier', 'Due', 'Amount', 'Paid'])
    for i, (s, d, a, p) in enumerate(BILLS):
        if done and isinstance(d, str): d = D(23)
        put(w, 5 + i, [f'B-{101+i}', s, d, a, p]); w[f'C{5+i}'].number_format = DT; w[f'C{5+i}'].alignment = Alignment(horizontal='right'); w[f'D{5+i}'].number_format = N; w[f'E{5+i}'].alignment = Alignment(horizontal='center')
    for r, t in ((5, 'Rows in the list'), (6, 'Rows with a real date'), (7, 'Total of the list'), (9, 'To pay, 19 to 23 October'), (10, 'The AI said'), (11, 'Difference')): w[f'G{r}'] = t
    w['H10'] = 20765
    for c, f in (('H5', '=COUNTA(A5:A28)'), ('H6', '=COUNT(C5:C28)'), ('H7', '=SUM(D5:D28)'), ('H9', '=SUMIFS(D5:D28,C5:C28,">="&DATE(2026,10,19),C5:C28,"<="&DATE(2026,10,23),E5:E28,"No")'), ('H11', '=H10-H9')): ans(w, c, f)
    todo(w, 'H5:H7'); todo(w, 'H9:H9'); todo(w, 'H11:H11'); fmt(w, 'H10:H10', N)
    w = b.sheet('Week', 'What do I give to the AI?', 'Minutes in a month. If it’s wrong: 1 is annoying, 2 costs time, 3 costs money or trust', [32, 12, 13, 13, 14, 16, 16, 14], 'B5'); head(w, 4, ['Task', 'Minutes now', 'Private data?', 'If it’s wrong', 'Quick to check?', 'What to do', 'With AI, and a check', 'Saved'])
    for i, (t, m, p, h, q, a) in enumerate(WEEK):
        r = 5 + i; put(w, r, [t, m, p, h, q]); ans(w, f'F{r}', f'=IF(OR(C{r}="Yes",E{r}="No"),"Keep",IF(D{r}<=2,"Start here","Together"))')
        if a: w[f'G{r}'] = a; ans(w, f'H{r}', f'=B{r}-G{r}')
        for c in 'CDEF': w[f'{c}{r}'].alignment = Alignment(horizontal='center')
    w['A15'] = 'All'; w['B15'] = '=SUM(B5:B14)'; ans(w, 'H15', '=SUM(H5:H14)'); total(w, 15, 8); w['A17'] = 'Saved with the first three tasks'; ans(w, 'H17', '=SUM(H5:H7)'); fmt(w, 'B5:B15', N); todo(w, 'F5:F14', 'General'); todo(w, 'H5:H14'); todo(w, 'H17:H17'); fmt(w, 'H15:H15', N)
    for t, k in (('Start here', GRN), ('Together', YEL), ('Keep', RED)): w.conditional_formatting.add('F5:F14', FormulaRule(formula=[f'F5="{t}"'], **k))
    b.save(path)
NOTES = ['ratio 1.14, bank wants 1.20, last four quarters to end of sept', 'moving the shop in march cost 9,400, one time, have the bills', 'para 3 of the letter: they can add it back, up to 10,000 a year, but they have to agree in writing first', 'then its 1.21, ok', 'our numbers are due 14 nov, would like the answer by 30 oct', 'contact at bank = Mr Adler', 'Mia (owner) signs it', 'dont sound scared, we are not in trouble', 'offer a call']
def letter(path):
    from docx import Document; from docx.shared import Pt, Cm
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2.4); n = d.styles['Normal']; n.font.name = 'Calibri'; n.font.size = Pt(11); n.paragraph_format.space_after = Pt(8)
    for t in ('Quayside Bank\nBusiness customers', 'Tidewater Bikes\nMia Larsen', '9 October 2026'): d.add_paragraph(t)
    d.add_paragraph().add_run('Your loan 7741: reporting and conditions from 1 January 2027').bold = True
    for t in ['Dear Mia Larsen,', 'Thank you for choosing Quayside Bank. We have updated the conditions of your loan. The amount outstanding on 30 September 2026 was 410,000 US dollars. Please read this letter carefully.',
      '1. Reports. The borrower shall provide its profit and loss statement and a list of stock within 45 days after the end of each quarter, starting with the quarter that ended on 30 September 2026. The yearly accounts are due within 120 days after the end of the financial year.',
      '2. Cover ratio. The borrower shall ensure that EBITDA for the last four quarters, divided by all payments of interest and principal in the same four quarters, is not less than 1.20. The bank tests this ratio at the end of each quarter.',
      '3. One-time costs. On request, costs that will not occur again may be added back to EBITDA, up to 10,000 US dollars in any four quarters, provided that the bank has agreed in writing before the reports for that quarter are due.',
      '4. If a condition is not met. The bank may increase the interest rate by 1.5 percentage points until the condition is met again, and may ask for additional security. The owners may not take money out of the company during this time.',
      '5. Interest. From 1 January 2027, the margin on the loan changes from 2.9% to 3.2% a year. All other terms of the interest calculation remain the same.',
      '6. Accounts and services. Your business account, online banking and two company cards continue as before. The quarterly service charge for loan customers is 450 US dollars and will be taken from your account on the first working day of each quarter. It was previously waived.',
      '7. Contact. Your contact is Jonas Adler, business customers. Please send reports and requests by email.', 'Yours sincerely,\nQuayside Bank', 'This is a made-up letter for the Marginova finance courses. The bank does not exist.']: d.add_paragraph(t)
    d.core_properties.author = 'Marginova'; d.core_properties.title = 'Letter from the bank (made up)'; d.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/tidewater.xlsx', False); make(f'{o}/tidewater-finished.xlsx', True); letter(f'{o}/loan-letter.docx'); show(f'{o}/tidewater-finished.xlsx')
