# Builds the Keep Client Data Safe files. Run: python datasafe.py OUTDIR
import sys, datetime as dt
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
FIELDS = [('Customer name', 'Yes', 'No'), ('Contact email', 'Yes', 'No'), ('Invoice amount', 'No', 'No'), ('Due date', 'No', 'No'), ('Days late', 'No', 'No'), ('Bank account number', 'Yes', 'Yes'), ('Tax number', 'Yes', 'Yes'), ('Employee name', 'Yes', 'No'), ('Salary', 'Yes', 'Yes'), ('Sick days', 'Yes', 'Yes'), ('Password for the bank', 'Yes', 'Yes'), ('Margin of a product group', 'No', 'No'), ('Revenue by month', 'No', 'No'), ('Offer to buy the company', 'No', 'Yes')]
LATE = [('Fjord Timber', 'Ola Berg', 18400, 62, 'Promised to pay on Friday'), ('Oak & Sons', 'Jim Oakes', 6250, 35, 'Says the invoice is wrong'), ('Northgate School', 'Priti Shah', 3900, 48, 'New person in accounts'), ('Baker Marine', 'Lou Baker', 22700, 91, 'Fjord Timber owns them since May'), ('Linden Garage', 'Tom Reid', 1150, 12, ''), ('Castle Hotels', 'Ana Costa', 14300, 75, 'Pays after two reminders'), ('River Dental', 'Dr Hale', 2480, 22, ''), ('Hilltop Farm', 'Sue Marsh', 5600, 40, 'Waits for a subsidy'), ('Kestrel Homes', 'Ravi Nair', 31900, 28, 'Largest customer'), ('Mason Tiles', 'Pat Mason', 8720, 55, 'No answer to three calls'), ('Port Bakery', 'Eva Lund', 940, 18, ''), ('Wren Design', 'Kim Wren', 4360, 66, 'Asked for a payment plan')]
CODE = [7, 3, 11, 5, 9, 2, 12, 4, 10, 1, 8, 6]
TOOL = [('Do they train their AI with our data?', 'Yes, on the free plan', '2', 'No'), ('Can we switch that off?', 'Only on the business plan', '2', 'No'), ('How long do they keep it?', '30 days, and up to 90 in backups', '3', 'Yes'), ('Can people there read it?', 'Yes, for support and safety', '4', 'No'), ('Who else gets it?', 'Other companies. They tell us 10 days before', '5', 'Yes'), ('Where is it stored?', 'United States, and other countries', '5', 'Yes'), ('Do they tell us if something goes wrong?', 'Yes, but no number of hours', '6', 'No'), ('Who owns our files and answers?', 'We do', '1', 'Yes')]
PAY = [('Workshop', 38200), ('Workshop', 41000), ('Workshop', 39500), ('Workshop', 44300), ('Workshop', 36800), ('Workshop', 42600), ('Sales', 52000), ('Sales', 47500), ('Sales', 58300), ('Sales', 49900), ('Sales', 51800), ('Office', 40700), ('Office', 46100), ('IT', 63400)]
PL = [('Sales', 388000, 412000), ('Materials', 142000, 163400), ('Wages in the workshop', 87000, 91200), ('Other costs', 98000, 101500)]
INC = [('When', 'Tuesday, 8 December 2026, 10:20. We noticed it at 10:45'), ('What', 'A list with 14 salaries of Halden Tools, with names'), ('How', 'A colleague pasted it into a private AI account, to make a table'), ('Who can see it', 'The account of our colleague, and the provider under its terms'), ('What we did', 'Chat deleted at 10:50. Training was already switched off in this account'), ('What we don’t know yet', 'If the provider still has a copy. We asked at 11:30'), ('Next', 'We call again on Wednesday at 10:00. Contact: Dana Bramley')]
def make(path, done):
    b = Book('Bramley Finance: client data and AI', 'A made-up finance firm with a made-up client, Halden Tools, for the Marginova finance courses. No real names, companies or data.', [('Fields', 'Lesson 1: what may go into an AI tool?'), ('Late', 'Lesson 2: customers who pay late'), ('Codes', 'Lesson 2: the list that stays with you'), ('For AI', 'Lesson 2: the same list without names'), ('Call list', 'Lesson 2: the names are back'), ('Tool check', 'Lesson 3: eight questions for an AI tool. The terms are in notewell-terms.docx'), ('Pay', 'Lesson 4: when an average gives a person away'), ('Hidden scale', 'Lesson 4: real shapes, wrong size'), ('Incident', 'Lesson 5: the facts, before you call the client')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; mid = lambda w, r, cs: [w[f'{c}{r}'].__setattr__('alignment', Alignment(horizontal='center')) for c in cs]
    w = b.sheet('Fields', 'Which columns may go in?', 'Red stays here. Yellow gets a code. Green may go', [32, 22, 24, 14, 5, 18, 10], 'A5'); head(w, 4, ['Column', 'Points to somebody?', 'Harm if it gets out?', 'Colour'])
    for i, x in enumerate(FIELDS): put(w, 5 + i, x); ans(w, f'D{5+i}', f'=IF(C{5+i}="Yes","Red",IF(B{5+i}="Yes","Yellow","Green"))'); mid(w, 5 + i, 'BCD')
    todo(w, 'D5:D18', 'General'); head(w, 4, ['Colour', 'How many'], 6)
    for i, c in enumerate(('Red', 'Yellow', 'Green')): w[f'F{5+i}'] = c; ans(w, f'G{5+i}', f'=COUNTIF(D$5:D$18,F{5+i})')
    todo(w, 'G5:G7')
    for t, k in (('Red', RED), ('Yellow', YEL), ('Green', GRN)): w.conditional_formatting.add('D5:D18', FormulaRule(formula=[f'D5="{t}"'], **k))
    w = b.sheet('Late', 'Halden Tools: customers who pay late', '4 December 2026, US dollars', [22, 16, 13, 12, 36, 11], 'A5'); head(w, 4, ['Customer', 'Contact', 'Open amount', 'Days late', 'Note', 'Code'])
    for i, x in enumerate(LATE): put(w, 5 + i, x); ans(w, f'F{5+i}', f'=VLOOKUP(A{5+i},Codes!$A$5:$B$16,2,FALSE)'); mid(w, 5 + i, 'F')
    w['A17'] = 'All'; w['C17'] = '=SUM(C5:C16)'; total(w, 17, 6); fmt(w, 'C5:C17', N); todo(w, 'F5:F16', 'General')
    w = b.sheet('Codes', 'The key. It never leaves this file', 'The numbers are mixed, so that nobody can guess them from the alphabet', [22, 11], 'A5'); head(w, 4, ['Customer', 'Code'])
    for i, x in enumerate(LATE): put(w, 5 + i, [x[0], f'C-{CODE[i]:02}']); mid(w, 5 + i, 'B')
    w = b.sheet('For AI', 'The list that may go into the chat', 'No names. Copy only this block', [11, 14, 12, 36, 5, 40, 12], 'A5'); head(w, 4, ['Code', 'Open amount', 'Days late', 'Note'])
    for i, x in enumerate(LATE):
        r = 5 + i; ans(w, f'A{r}', f'=Late!F{r}'); ans(w, f'B{r}', f'=Late!C{r}'); ans(w, f'C{r}', f'=Late!D{r}'); ans(w, f'D{r}', 'C-07 owns them since May' if 'Fjord' in x[4] else x[4])
        if not done: w[f'D{r}'] = x[4]
    todo(w, 'A5:A16', 'General'); todo(w, 'B5:C16'); todo(w, 'D5:D16', 'General'); head(w, 4, ['Check before you copy', ''], 6)
    for r, (t, f) in enumerate([('Names in the first three columns', '=SUMPRODUCT(COUNTIF(A5:C16,Codes!A5:A16))'), ('Names hidden in the notes', '=SUMPRODUCT(COUNTIF(D5:D16,"*"&Codes!A5:A16&"*"))'), ('Total of the amounts', '=SUM(B5:B16)'), ('Different from the real list', '=G7-Late!C17')], 5): w[f'F{r}'] = t; ans(w, f'G{r}', f)
    todo(w, 'G5:G8', '#,##0;(#,##0);0')
    w = b.sheet('Call list', 'Who do we call first?', 'The codes come from the AI. The names come from us', [11, 22, 16, 14, 12, 44], 'A5'); head(w, 4, ['Code', 'Customer', 'Contact', 'Open amount', 'Days late', 'What to say'])
    for i, (c, t) in enumerate([('C-05', 'Oldest bill. Ask for a date today'), ('C-07', 'They promised Friday. Did it arrive?'), ('C-02', 'Send the second reminder'), ('C-06', 'Agree on a payment plan')]):
        r = 5 + i; w[f'A{r}'] = c; w[f'F{r}'] = t; ans(w, f'B{r}', f'=INDEX(Codes!$A$5:$A$16,MATCH(A{r},Codes!$B$5:$B$16,0))')
        for col, src in (('C', 'B'), ('D', 'C'), ('E', 'D')): ans(w, f'{col}{r}', f'=VLOOKUP(B{r},Late!$A$5:$D$16,{"BCD".index(src)+2},FALSE)')
    w['A9'] = 'All'; ans(w, 'D9', '=SUM(D5:D8)'); total(w, 9, 6); todo(w, 'B5:C8', 'General'); todo(w, 'D5:E8'); fmt(w, 'D9:D9', N)
    w = b.sheet('Tool check', 'Notewell AI, free plan: may we use it?', 'Read the terms, and write down the paragraph', [40, 46, 12, 14], 'A5'); head(w, 4, ['Question', 'What the terms say', 'Paragraph', 'Good for us?'])
    for i, x in enumerate(TOOL):
        w[f'A{5+i}'] = x[0]
        for c, v in zip('BCD', x[1:]): ans(w, f'{c}{5+i}', v)
        mid(w, 5 + i, 'CD')
    w['A14'] = 'How many are not good?'; ans(w, 'D14', '=COUNTIF(D5:D12,"No")'); w['A15'] = 'May client data go in?'; ans(w, 'D15', '=IF(COUNTIF(D5:D12,"No")=0,"Yes","No")'); total(w, 15, 4); todo(w, 'B5:D12', 'General'); todo(w, 'D14:D14'); mid(w, 14, 'D'); mid(w, 15, 'D')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('D5:D15', FormulaRule(formula=[f'D5="{t}"'], **k))
    w = b.sheet('Pay', 'Average pay at Halden Tools', 'US dollars in a year. Our rule: at least 5 people in a group', [14, 13, 5, 14, 12, 14, 14], 'A5'); head(w, 4, ['Team', 'Pay']); head(w, 4, ['Team', 'People', 'Average', 'May it go?'], 4)
    for i, x in enumerate(PAY): put(w, 5 + i, x); w[f'B{5+i}'].number_format = N
    for i, t in enumerate(('Workshop', 'Sales', 'Office', 'IT')): r = 5 + i; w[f'D{r}'] = t; ans(w, f'E{r}', f'=COUNTIF(A$5:A$18,D{r})'); ans(w, f'F{r}', f'=AVERAGEIF(A$5:A$18,D{r},B$5:B$18)'); ans(w, f'G{r}', f'=IF(E{r}>=5,"Yes","Too few")'); mid(w, r, 'G')
    w['D10'] = 'Office and IT'; ans(w, 'E10', '=E7+E8'); ans(w, 'G10', '=IF(E10>=5,"Yes","Too few")'); mid(w, 10, 'G')
    todo(w, 'E5:F8'); todo(w, 'G5:G8', 'General'); todo(w, 'E10:E10'); todo(w, 'G10:G10', 'General')
    for t, k in (('Too few', RED), ('Yes', GRN)): w.conditional_formatting.add('G5:G10', FormulaRule(formula=[f'G5="{t}"'], **k))
    w = b.sheet('Hidden scale', 'Halden Tools: real shapes, wrong size', 'US dollars. Multiply everything by one secret number', [28, 14, 14, 5, 16, 16, 5, 20, 12], 'B5'); head(w, 4, ['Real numbers', 'April to June', 'July to Sept']); head(w, 4, ['For AI, Q2', 'For AI, Q3'], 5)
    rows = [PL[0], PL[1], PL[2], ('Gross profit', '=#5-#6-#7'), PL[3], ('Profit', '=#8-#9'), ('Gross margin', '=#8/#5')]
    for i, x in enumerate(rows):
        r = 5 + i; w[f'A{r}'] = x[0]
        for j, (c, z) in enumerate((('B', 'E'), ('C', 'F'))):
            w[f'{c}{r}'] = x[1].replace('#', c) if len(x) == 2 else x[1 + j]
            ans(w, f'{z}{r}', f'={z}8/{z}5' if r == 11 else f'={c}{r}*$I$5')
        if len(x) == 2: total(w, r, 3)
    fmt(w, 'B5:C10', N); fmt(w, 'B11:C11', P); todo(w, 'E5:F10'); todo(w, 'E11:F11', P); head(w, 4, ['Only for you', ''], 8); w['H5'] = 'Secret number'; w['I5'] = 1.37; w['H7'] = 'The AI said'; w['I7'] = 17285; w['H8'] = 'In real dollars'; ans(w, 'I8', '=I7/I5'); todo(w, 'I8:I8'); fmt(w, 'I7:I7', N)
    w = b.sheet('Incident', 'What happened?', 'Only facts. No opinions, and no guessing', [26, 90], None); head(w, 4, ['Question', 'Fact'])
    for i, x in enumerate(INC): put(w, 5 + i, x); w[f'A{5+i}'].font = Font(bold=True)
    b.save(path)
TERMS = ['Notewell AI: terms for your data', 'Version of 1 October 2026. This is a made-up document for the Marginova finance courses. The company does not exist.',
 '1. Your content. Everything that you enter, and every answer that you receive, belongs to you. You give us the right to process it as described below.',
 '2. Improving our service. We may use your content to improve and train our models. Administrators of the business plan can switch this off in the settings. This choice is not available on the free plan.',
 '3. Storage. When you delete a chat, we remove it from our systems within 30 days. Copies may remain in our backups for up to 90 days.',
 '4. Access. Our employees may view content to solve support requests and to check for misuse.',
 '5. Partners and places. We work with other companies that process data for us. The current list is on our website. We announce changes 10 days in advance. We store data in the United States and in other countries where our partners work.',
 '6. Security. We protect your data with suitable measures. If a security incident affects your content, we inform you without unreasonable delay.',
 '7. Changes. We may change these terms. If you continue to use the service, you accept the new version.']
def terms(path):
    from docx import Document; from docx.shared import Pt
    d = Document(); d.styles['Normal'].font.name = 'Calibri'; d.styles['Normal'].font.size = Pt(11); r = d.add_paragraph().add_run(TERMS[0]); r.bold = True; r.font.size = Pt(18)
    for t in TERMS[1:]: d.add_paragraph(t)
    d.core_properties.author = 'Marginova'; d.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/bramley.xlsx', False); make(f'{o}/bramley-finished.xlsx', True); terms(f'{o}/notewell-terms.docx'); show(f'{o}/bramley-finished.xlsx')
