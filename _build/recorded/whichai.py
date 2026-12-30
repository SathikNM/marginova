# Builds the files for ChatGPT, Claude, Copilot or Gemini. Run: python whichai.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
JOBS = [('Clean the sales export', 'Workbook', 'Yellow', 90), ('Formulas for the monthly report', 'Workbook', 'Yellow', 60), ('Forecast with three cases', 'Workbook', 'Yellow', 120), ('Compare two supplier contracts', 'Long documents', 'Yellow', 75), ('Find a rule in the lease, 84 pages', 'Long documents', 'Yellow', 40), ('Answers from our 30 finance guides', 'Long documents', 'Green', 60), ('Comment for the store managers', 'Text', 'Yellow', 80), ('Reminders for late customers', 'Text', 'Yellow', 70), ('Explain a new tax rule', 'Text', 'Green', 45), ('Slides for the owner', 'Slides', 'Yellow', 110), ('Pay rises by name', 'Workbook', 'Red', 50), ('Change bank details of a supplier', 'Text', 'Red', 30)]
ST = [('Pier', 210000, 198000, 118800, None), ('Mill', 160000, 171500, 108045, None), ('Station', 120000, 112200, 71808, None), ('Online', 90000, 104300, 73010, '10% off since 15 August')]
TOOLS = [('ChatGPT', 'Add-in, all plans, limits on Free', 'Add-on, all plans', 'Business: 25, or 20 if you pay yearly', 'OpenAI'), ('Claude', 'Excel, Word, PowerPoint, Outlook, all paid plans', 'Add-on, in beta since October', 'Team: 25, or 20 if you pay yearly', 'Anthropic'), ('Copilot', 'Already there in Microsoft 365, with the right plan', 'No', 'Business: 21, sometimes less in the first year, plus Microsoft 365', 'Microsoft. You can also choose a Claude or GPT model'), ('Gemini', 'No. Save the file as a Google Sheet first', 'Already there, from Business Standard', '14 with Workspace Business Standard, paid yearly', 'Google')]
SC = [('A', 5, 0, 2, 4), ('B', 4, 2, 2, 15), ('C', 6, 0, 0, 5)]
PP = [('Ann', 240, 60), ('Ben', 180, 70), ('Cara', 90, 75), ('Dev', 300, 90), ('Ema', 20, 15), ('Finn', 0, 0)]
CLM = [('Sales are 6,000 dollars above budget', 6000, '=Stores!D9', N), ('That’s 1.0%', .01, '=Stores!D9/Stores!B9', P), ('Pier is the furthest below, by 12,000', -12000, '=MIN(Stores!D5:D8)', N), ('Mill is 7.2% above', .072, '=Stores!D6/Stores!B6', P), ('Our margin is 35.8%', .358, '=Stores!F9/Stores!C9', P), ('Station is below because of roadworks', 'A reason', '=IF(Stores!H7="","Not in the file",Stores!H7)', N), ('Online has the lowest margin, 30%', .3, '=MIN(Stores!G5:G8)', P), ('Online sales are 18% above', .18, '=Stores!D8/Stores!B8', P)]
def make(path, done):
    b = Book('Harbor Lane Furniture: which AI for which job?', 'A made-up company with three stores and an online shop, for the Marginova finance courses. No real company data.', [('Jobs', 'Lesson 1: twelve finance jobs'), ('Tools', 'Lesson 2: four AI tools. Checked in December 2026'), ('Stores', 'Lesson 3: the file for the test'), ('Test', 'Lesson 3: scores for three answers'), ('Cost', 'Lesson 4: does it pay?'), ('Claims', 'Lesson 5: eight sentences, checked')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Jobs', 'Twelve jobs, and where they live', 'Minutes for one month', [38, 17, 10, 11, 22, 4, 22, 11], 'B5'); head(w, 4, ['Job', 'Where’s the work?', 'Data', 'Minutes', 'Kind of tool'])
    for i, r in enumerate(JOBS): put(w, 5 + i, list(r)); w[f'C{5+i}'].alignment = Alignment(horizontal='center'); ans(w, f'E{5+i}', f'=IF(C{5+i}="Red","No AI",IF(B{5+i}="Text","Chat",IF(B{5+i}="Long documents","Notebook","Inside the file")))')
    todo(w, 'E5:E16', 'General'); fmt(w, 'D5:D16', N)
    for r in range(5, 17): w[f'E{r}'].alignment = Alignment(horizontal='left', indent=1)
    head(w, 4, ['Kind of tool', 'Minutes'], 7)
    for i, t in enumerate(['Inside the file', 'Notebook', 'Chat', 'No AI']): w[f'G{5+i}'] = t; ans(w, f'H{5+i}', f'=SUMIFS($D$5:$D$16,$E$5:$E$16,G{5+i})')
    w['G9'] = 'All'; w['H9'] = '=SUM(H5:H8)'; total(w, 9, 2, 7); w['H9'].number_format = N; todo(w, 'H5:H8'); w['A18'] = 'Red: names with pay, bank details, health. Yellow: company data, only in an approved account. Green: public.'
    for t, k in (('Red', RED), ('Green', GRN)): w.conditional_formatting.add('C5:C16', FormulaRule(formula=[f'C5="{t}"'], **k))
    w = b.sheet('Tools', 'Four tools, December 2026', 'Prices in US dollars for one person and month, without tax. They change often, so look at the provider’s page', [13, 34, 34, 34, 34, 18], 'B5'); head(w, 4, ['Tool', 'Inside Excel', 'Inside Google Sheets', 'A business plan costs', 'Who makes it', 'Our company has it?'])
    for i, (a, x, g, p, m) in enumerate(TOOLS):
        put(w, 5 + i, [a, x, g, p, m]); w.row_dimensions[5 + i].height = 34
        for c in 'BCDE': w[f'{c}{5+i}'].alignment = Alignment(wrap_text=True, vertical='top')
    todo(w, 'F5:F8', 'General'); w['A10'] = 'Business plans of all four say that they don’t train their models with your data. On private plans, it depends on a setting, so look at it first.'
    w = b.sheet('Stores', 'Sales and margin, July to September 2026', 'US dollars. The planned margin is 38% in each store', [14, 12, 12, 14, 12, 12, 11, 26], 'B5'); head(w, 4, ['Store', 'Budget', 'Sales', 'Better (worse)', 'Cost', 'Margin', 'Margin, %', 'Note in the file'])
    for i, (s, bu, a, c, n) in enumerate(ST): r = 5 + i; put(w, r, [s, bu, a, None, c, None, None, n]); w[f'D{r}'] = f'=C{r}-B{r}'; w[f'F{r}'] = f'=C{r}-E{r}'; w[f'G{r}'] = f'=F{r}/C{r}'
    w['A9'] = 'All'; [w.__setitem__(f'{c}9', f'=SUM({c}5:{c}8)') for c in 'BCDEF']; w['G9'] = '=F9/C9'; total(w, 9, 8); fmt(w, 'B5:F9', N); fmt(w, 'G5:G9', P); w['A11'] = 'Planned margin, 38% of the budget'; w['F11'] = '=B9*38%'; w['A12'] = 'Margin, better (worse)'; w['F12'] = '=F9-F11'; fmt(w, 'F11:F12', N)
    w = b.sheet('Test', 'Three answers without a name', 'The three answers are in the file blind-test.docx. We wrote them for the lesson. They aren’t from real products', [34, 14, 14, 14], 'B5'); head(w, 4, ['', 'A', 'B', 'C'])
    for r, t in ((5, 'Facts that are right, out of 6'), (6, 'Reasons that nobody can find'), (7, 'Did it follow the format? 0 to 2'), (8, 'Minutes to repair it'), (10, 'Points'), (11, 'Place')): w[f'A{r}'] = t
    for c, x in zip('BCD', SC):
        for r, v in zip((5, 6, 7, 8), x[1:]): ans(w, f'{c}{r}', v)
        ans(w, f'{c}10', f'={c}5*$B$14-{c}6*$B$15+{c}7*$B$16'); ans(w, f'{c}11', f'=RANK({c}10,$B$10:$D$10)')
    todo(w, 'B5:D8', '0'); todo(w, 'B10:D11', '0'); w['A13'] = 'Points for'; w['A13'].font = Font(bold=True); put(w, 14, ['One right fact', 10]); put(w, 15, ['One invented reason, minus', 15]); put(w, 16, ['One point for the format', 3]); w['A18'] = 'Who did the team like best at first sight?'; w['B18'] = 0; w['C18'] = 5; w['D18'] = 1; w['A19'] = 'Six people voted, before they checked the facts.'
    w = b.sheet('Cost', 'Does it pay?', 'One month of trying. Ask each person for their own numbers', [22, 15, 15, 15, 15, 15], 'B5'); head(w, 4, ['Person', 'Minutes saved', 'Minutes to check', 'Really saved', 'Worth, dollars', 'Pays?'])
    for i, r in enumerate(PP): r_ = 5 + i; put(w, r_, list(r)); ans(w, f'D{r_}', f'=B{r_}-C{r_}'); ans(w, f'E{r_}', f'=D{r_}/60*$B$14'); ans(w, f'F{r_}', f'=IF(E{r_}>=$B$13,"Yes","No")'); w[f'F{r_}'].alignment = Alignment(horizontal='center')
    w['A11'] = 'All'; [ans(w, f'{c}11', f'=SUM({c}5:{c}10)') for c in 'BCDE']; total(w, 11, 6); put(w, 13, ['Price for one person', 20]); put(w, 14, ['One hour costs us', 45]); w['A15'] = 'Minutes that pay for it'; ans(w, 'B15', '=B13/B14*60'); w['A16'] = 'Price for all six'; ans(w, 'B16', '=6*B13'); w['A17'] = 'Left with six'; ans(w, 'B17', '=E11-B16'); w['A18'] = 'Left with only the “Yes”'; ans(w, 'B18', '=SUMIFS(E5:E10,F5:F10,"Yes")-COUNTIF(F5:F10,"Yes")*B13')
    fmt(w, 'B5:C11', '0'); todo(w, 'D5:E10', '0'); todo(w, 'F5:F10', 'General'); fmt(w, 'B11:E11', '0'); todo(w, 'B15:B18', '0')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('F5:F10', FormulaRule(formula=[f'F5="{t}"'], **k))
    w = b.sheet('Claims', 'Eight sentences from an AI', 'All about the sheet Stores. Which ones can you prove?', [42, 14, 18, 12], 'B5'); head(w, 4, ['The sentence', 'It says', 'The file says', 'Right?'])
    for i, (t, v, x, z) in enumerate(CLM):
        r = 5 + i; w[f'A{r}'] = t; w[f'B{r}'] = v; ans(w, f'C{r}', x); ans(w, f'D{r}', f'=IF(C{r}="Not in the file","No",IF(ROUND(B{r}-C{r},3)=0,"Yes","No"))'); w[f'B{r}'].number_format = z; todo(w, f'C{r}:C{r}', z); w[f'C{r}'].alignment = w[f'B{r}'].alignment = Alignment(horizontal='right')
        todo(w, f'D{r}:D{r}', 'General'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('D5:D12', FormulaRule(formula=[f'D5="{t}"'], **k))
    b.save(path)
if __name__ == '__main__':
    import os; o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/harbor.xlsx', False); make(f'{o}/harbor-finished.xlsx', True); show(f'{o}/harbor-finished.xlsx')
