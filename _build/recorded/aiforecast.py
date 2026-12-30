# Builds the workbook for AI Forecasting: Methods and Limits. Run: python aiforecast.py OUTDIR
import sys, os
from book import *
from openpyxl.formatting.rule import FormulaRule
MO = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
Y = [[40.3, 44.7, 59.2, 76.3, 97.6, 131.8, 145.1, 141.7, 101.0, 64.7, 47.3, 50.6], [43.1, 46.6, 62.9, 80.4, 99.6, 165.1, 159.1, 158.5, 108.1, 67.2, 50.9, 54.5], [46.5, 48.9, 63.7, 87.9, 107.5, 143.4, 180.0, 168.8, 95.1, 65.9, 45.7, 52.3]]
TEAM = [52, 54, 70, 95, 118, 160, 195, 185, 98, 68, 47, 54]
NOTE = {5: '2025: one order of 30 for a music festival. It won’t come back', 8: '2026: the chain Hartwell stopped buying on 31 August. It was 14% of our tubs'}
D1 = '0.0'; RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
def book(path, done):
    b = Book('Polar Scoop: three years of ice cream', 'A made-up ice cream maker, for the Marginova finance courses. No real company data.', [('Data', 'All lessons: tubs sold, in thousands'), ('Methods', 'Lesson 2: five methods, tested on 2026'), ('Range', 'Lesson 3: how far off can it be?'), ('Next year', 'Lesson 4: 2027, with what we know'), ('Score', 'Lesson 5: people, method, or both?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Data', 'Tubs sold, in thousands', 'January 2024 to December 2026', [14, 11, 11, 11, 66, 3, 8, 11], 'B5'); head(w, 4, ['Month', '2024', '2025', '2026', 'What we know']); head(w, 4, ['Nr', 'Tubs'], 7)
    for i in range(12): put(w, 5 + i, [MO[i], *[y[i] for y in Y], NOTE.get(i)])
    w['A17'] = 'All'; [w.__setitem__(f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BCD']; total(w, 17, 5); fmt(w, 'B5:D17', D1); w['A19'] = 'Also: prices went up by 6% on 1 March 2026. The hotel group Aldea signed on 11 December: 3.0 a month from April 2027.'
    for i in range(24): w[f'G{5+i}'] = i + 1; w[f'H{5+i}'] = f'={"BC"[i // 12]}{5 + i % 12}'
    fmt(w, 'H5:H28', D1)
    w = b.sheet('Methods', 'Five methods, tested on 2026', 'Each one only sees 2024 and 2025', [22, 11, 15, 15, 17, 17, 17], 'C5'); head(w, 4, ['Month', '2026', 'Average of 2025', 'Straight line', 'Same month last year', 'The same, plus growth', 'Without the festival'])
    for i in range(12):
        r = 5 + i; w[f'A{r}'] = MO[i]; w[f'B{r}'] = f'=Data!D{r}'; ans(w, f'C{r}', '=Data!C$17/12'); ans(w, f'D{r}', f'=FORECAST(24+ROW()-4,Data!H$5:H$28,Data!G$5:G$28)'); ans(w, f'E{r}', f'=Data!C{r}'); ans(w, f'F{r}', f'=Data!C{r}*Data!C$17/Data!B$17'); ans(w, f'G{r}', f'=(Data!C{r}-IF(A{r}="June",30,0))*(Data!C$17-30)/Data!B$17')
    w['A17'] = 'All'; w['B17'] = '=SUM(B5:B16)'; [ans(w, f'{c}17', f'=SUM({c}5:{c}16)') for c in 'CDEFG']; total(w, 17, 7); w['A19'] = 'Off by, %'; [ans(w, f'{c}19', f'=SUMPRODUCT(ABS({c}5:{c}16-$B5:$B16))/$B17') for c in 'CDEFG']; fmt(w, 'B5:B17', D1); todo(w, 'C5:G17', D1); todo(w, 'C19:G19', P)
    w = b.sheet('Range', 'How far off can it be?', 'The best method, month by month', [16, 13, 13, 13, 14], 'B5'); head(w, 4, ['Month', 'Method', '2026', 'Off by, %', '12% or less?'])
    M = [round((Y[1][i] - (30 if i == 5 else 0)) * 1066 / 1000.3, 1) for i in range(12)]
    for i in range(12): r = 5 + i; put(w, r, [MO[i], M[i]]); w[f'C{r}'] = f'=Data!D{r}'; ans(w, f'D{r}', f'=B{r}/C{r}-1'); ans(w, f'E{r}', f'=IF(ABS(D{r})<=0.12,"Yes","No")')
    w['A17'] = 'All'; w['B17'] = '=SUM(B5:B16)'; w['C17'] = '=SUM(C5:C16)'; ans(w, 'D17', '=B17/C17-1'); total(w, 17, 5); w['A19'] = 'How often?'; ans(w, 'E19', '=COUNTIF(E5:E16,"Yes")'); fmt(w, 'B5:C17', D1); todo(w, 'D5:D17', P); todo(w, 'E5:E16', 'General'); todo(w, 'E19:E19', '0')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('E5:E16', FormulaRule(formula=[f'E5="{t}"'], **k))
    w = b.sheet('Next year', '2027, with what we know', 'Tubs, in thousands', [16, 11, 15, 17, 14, 13, 11, 11], 'B5'); head(w, 4, ['Month', '2026', 'Method, plus 7.8%', 'Hartwell is gone', 'Hotels', 'Forecast', 'Low', 'High'])
    for i in range(12):
        r = 5 + i; w[f'A{r}'] = MO[i]; w[f'B{r}'] = f'=Data!D{r}'; ans(w, f'C{r}', f'=B{r}*1.078'); ans(w, f'D{r}', f'=-C{r}*0.14' if i < 8 else 0); w[f'E{r}'] = 3 if i >= 3 else 0; ans(w, f'F{r}', f'=C{r}+D{r}+E{r}'); ans(w, f'G{r}', f'=F{r}*0.88'); ans(w, f'H{r}', f'=F{r}*1.12')
    w['A17'] = 'All'; [w.__setitem__(f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BE']; [ans(w, f'{c}17', f'=SUM({c}5:{c}16)') for c in 'CDF']; total(w, 17, 8); fmt(w, 'B5:B17', D1); fmt(w, 'E5:E17', D1); todo(w, 'C5:D17', '0.0;-0.0;0.0'); todo(w, 'F5:F17', D1); todo(w, 'G5:H16', D1); w['A19'] = 'Growth: January to August 2026, compared with 2025 without the festival'; ans(w, 'F19', '=SUM(Data!D5:D12)/(SUM(Data!C5:C12)-30)-1'); todo(w, 'F19:F19', P); w['A20'] = 'One tub brings us, dollars'; w['F20'] = 2.1; w['F20'].number_format = '0.00'; w['A21'] = 'Without the events we’d have planned too much, thousand dollars'; ans(w, 'F21', '=(C17-F17)*F20'); todo(w, 'F21:F21', N)
    w = b.sheet('Score', 'People, method, or both?', 'Forecasts for 2026, made in December 2025. “Both” got the news about Hartwell on 1 August', [16, 11, 14, 14, 14], 'B5'); head(w, 4, ['Month', '2026', 'Sales team', 'Method', 'Both'])
    for i in range(12): r = 5 + i; w[f'A{r}'] = MO[i]; w[f'B{r}'] = f'=Data!D{r}'; w[f'C{r}'] = TEAM[i]; w[f'D{r}'] = f'=Range!B{r}'; ans(w, f'E{r}', f'=D{r}' if i < 8 else f'=D{r}*0.86')
    w['A17'] = 'All'; [w.__setitem__(f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BCD']; ans(w, 'E17', '=SUM(E5:E16)'); total(w, 17, 5); w['A19'] = 'Off by, %'; w['A20'] = 'Too high (+), too low (−)'
    for c in 'CDE': ans(w, f'{c}19', f'=SUMPRODUCT(ABS({c}5:{c}16-$B5:$B16))/$B17'); ans(w, f'{c}20', f'={c}17/$B17-1')
    fmt(w, 'B5:D17', D1); todo(w, 'E5:E17', D1); todo(w, 'C19:E20', '+0.0%;-0.0%'); [w.__setitem__(f'{c}19', w[f'{c}19'].value) or setattr(w[f'{c}19'], 'number_format', P) for c in 'CDE']; b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/polar.xlsx', False); book(f'{o}/polar-finished.xlsx', True); show(f'{o}/polar-finished.xlsx')
