# Builds the Excel Dashboards files. Run: python dash.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import LineChart, BarChart, Reference
from book import *
GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']; SH = ['Center', 'Market', 'Station', 'Lakeside']
SEA = [.88, .90, .96, 1.0, 1.05, 1.02, .94, .90, 1.0, 1.04, 1.08, 1.23]; SIZE = [148, 121, 96, 73]
def data():
    import random; random.seed(5); o = []
    for m in range(12):
        for i, s in enumerate(SH):
            bud = SIZE[i] * SEA[m]; act = bud * [1.03, 1.0, .985, 1.02][i] * random.uniform(.975, 1.025) * ((1 - .035 * (m - 6)) if i == 2 and m > 6 else 1); gm = [.62, .60, .61, .59][i] + random.uniform(-.008, .008) - (.02 if i == 1 and m > 7 else 0); st = SIZE[i] * [.27, .28, .30, .29][i] * (1 + .004 * m)
            o.append([m + 1, MON[m], s, round(act, 1), round(bud, 1), round(act * gm, 1), round(st, 1), round(act * 1000 / [7.2, 6.8, 7.0, 6.5][i])])
    return o
def make(path, done):
    b = Book('Copper Cup: a dashboard on one page', 'Four coffee shops, made up for the Marginova finance courses. No real company data.', [('Data', 'One row for each month and shop. US dollars, thousands'), ('Calc', 'Everything the dashboard needs, in one place'), ('Dashboard', 'What the owner sees'), ('Checks', 'Before you share it')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; D = data()
    w = b.sheet('Data', 'All shops, all months', 'US dollars, thousands. 2026', [7, 10, 14, 12, 12, 14, 12, 12], 'A5'); head(w, 4, ['No.', 'Month', 'Shop', 'Revenue', 'Budget', 'Gross profit', 'Staff', 'Customers'])
    for i, r in enumerate(D): put(w, 5 + i, r)
    fmt(w, 'D5:G52', '#,##0.0'); fmt(w, 'H5:H52', '#,##0')
    w = b.sheet('Calc', 'The numbers behind the page', 'US dollars, thousands. This sheet stays hidden from the reader', [24, 13, 13, 13, 13, 4, 14, 13, 13, 13], 'A5'); head(w, 4, ['For the year so far', 'Actual', 'Budget', 'Difference', 'In percent']); R = lambda c: f'Data!${c}$5:${c}$52'
    YTD = lambda c, shop: f'=SUMIFS({R(c)},{R("A")},"<="&$B$12,{R("C")},{shop})'
    w['A12'] = 'Month number'; ans(w, 'B12', '=MATCH(Dashboard!C3,G5:G16,0)'); w['A13'] = 'Shop for SUMIFS'; ans(w, 'B13', '=IF(Dashboard!C4="All shops","*",Dashboard!C4)')
    head(w, 4, ['Month', 'Revenue', 'Budget', 'Shown'], 7)
    for i, m in enumerate(MON):
        r = 5 + i; w[f'G{r}'] = m; ans(w, f'H{r}', f'=SUMIFS({R("D")},{R("B")},$G{r},{R("C")},$B$13)'); ans(w, f'I{r}', f'=SUMIFS({R("E")},{R("B")},$G{r},{R("C")},$B$13)'); ans(w, f'J{r}', f'=IF(ROW()-4<=$B$12,H{r},NA())')
    todo(w, 'H5:J16', '#,##0.0'); w['A5'] = 'Revenue'; ans(w, 'C5', YTD('E', '$B$13'))
    w['A6'] = 'Gross profit'; w['A7'] = 'Staff'; w['A8'] = 'Customers'
    for r, c in ((5, 'D'), (6, 'F'), (7, 'G'), (8, 'H')): ans(w, f'B{r}', YTD(c, '$B$13'))
    w['A9'] = 'Gross margin'; ans(w, 'B9', '=B6/B5'); w['A10'] = 'Staff cost, % of revenue'; ans(w, 'B10', '=B7/B5'); ans(w, 'D5', '=B5-C5'); ans(w, 'E5', '=D5/C5'); w['C9'] = .61; w['C10'] = .29
    ans(w, 'D9', '=B9-C9'); ans(w, 'D10', '=B10-C10'); todo(w, 'B5:B8', '#,##0'); todo(w, 'C5:D5', '#,##0;(#,##0)'); todo(w, 'E5:E5', P); todo(w, 'B9:B10', P); fmt(w, 'C9:C10', P); todo(w, 'D9:D10', P); todo(w, 'B12:B13', 'General')
    head(w, 18, ['Shop', 'Revenue', 'Budget', 'In percent']); 
    for i, s in enumerate(SH):
        r = 19 + i; w[f'A{r}'] = s
        for c, k in (('B', 'D'), ('C', 'E')): ans(w, f'{c}{r}', YTD(k, f'$A{r}'))
        ans(w, f'D{r}', f'=B{r}/C{r}-1')
    todo(w, 'B19:C22', '#,##0'); todo(w, 'D19:D22', P)
    w = b.sheet('Dashboard', 'Copper Cup', 'US dollars, thousands. January to the month you choose', [16, 4, 17, 4, 17, 4, 17, 4, 17], None)
    w['A3'] = 'Month'; w['C3'] = 'Dec'; w['A4'] = 'Shop'; w['C4'] = 'All shops'
    for c in ('C3', 'C4'): w[c].fill = fill(TODO); w[c].font = Font(bold=True, color=BLUE); w[c].alignment = Alignment(horizontal='center'); w[c].border = Border(*[Side(style='thin', color='E3C98A')] * 4)
    for l, c in ((f'"{",".join(MON)}"', 'C3'), ('"All shops,' + ','.join(SH) + '"', 'C4')): v = DataValidation(type='list', formula1=l, allow_blank=False); w.add_data_validation(v); v.add(c)
    for c, t, f, g in (('A', 'Revenue', '=Calc!B5', '#,##0'), ('C', 'Against budget', '=Calc!E5', '+0.0%;-0.0%'), ('E', 'Gross margin', '=Calc!B9', P), ('G', 'Staff cost', '=Calc!B10', P), ('I', 'Per customer, $', '=Calc!B5*1000/Calc!B8', '0.00')):
        w[f'{c}6'] = t; w[f'{c}6'].font = Font(color='46527A'); ans(w, f'{c}7', f); x = w[f'{c}7']; x.font = Font(size=20, bold=True, color=INK); x.number_format = g
        for r in (6, 7): w[f'{c}{r}'].fill = fill(PALE); w[f'{c}{r}'].alignment = Alignment(horizontal='center', vertical='center')
    w.row_dimensions[7].height = 32
    for c, bad, good in (('C7', 'C7<-0.01', 'C7>0'), ('E7', 'E7<0.6', 'E7>=0.61'), ('G7', 'G7>0.3', 'G7<=0.29')): w.conditional_formatting.add(c, FormulaRule(formula=[bad], font=Font(color='B3261E', bold=True))); w.conditional_formatting.add(c, FormulaRule(formula=[good], font=Font(color='1E6B3A', bold=True)))
    ans(w, 'A9', '="Revenue is "&TEXT(ABS(Calc!E5),"0.0%")&IF(Calc!E5<0," below"," above")&" budget. "&INDEX(Calc!A19:A22,MATCH(MIN(Calc!D19:D22),Calc!D19:D22,0))&" is the weakest shop, at "&TEXT(MIN(Calc!D19:D22),"+0.0%;-0.0%")&"."'); w['A9'].font = Font(size=13, bold=True, color=INK)
    w.sheet_view.showGridLines = False
    if done:
        k = b.wb['Calc']; a = LineChart(); a.add_data(Reference(k, min_col=9, max_col=10, min_row=4, max_row=16), titles_from_data=True); a.set_categories(Reference(k, min_col=7, min_row=5, max_row=16)); a.title = 'Revenue and budget by month'; a.width, a.height = 11.8, 7.2; a.y_axis.scaling.min = 0; a.legend.position = 'b'
        for x, col, dash in zip(a.series, ('8FA0CC', '2158D9'), ('dash', 'solid')): x.graphicalProperties.line.solidFill = col; x.graphicalProperties.line.width = 28000; x.graphicalProperties.line.dashStyle = dash; x.smooth = False
        c = BarChart(); c.type = 'col'; c.add_data(Reference(k, min_col=4, min_row=19, max_row=22)); c.set_categories(Reference(k, min_col=1, min_row=19, max_row=22)); c.title = 'Shops against budget'; c.legend = None; c.width, c.height = 7.6, 7.2; c.series[0].graphicalProperties.solidFill = '2158D9'; c.y_axis.number_format = '0%'; c.x_axis.tickLblPos = 'low'
        for x in (a, c): x.x_axis.delete = False; x.y_axis.delete = False
        w.add_chart(a, 'A11'); w.add_chart(c, 'G11')
    w = b.sheet('Checks', 'Is the page right?', 'US dollars, thousands. For December and all shops', [44, 14, 14, 12], 'A5'); head(w, 4, ['Check', 'Dashboard', 'Data', 'Result'])
    for r, (n, x, y) in enumerate([('Revenue', '=Calc!B5', '=SUM(Data!D5:D52)'), ('The four shops together', '=SUM(Calc!B19:B22)', '=SUM(Data!D5:D52)'), ('Rows: 12 months × 4 shops', '=COUNTA(Data!A5:A52)', 48)], 5): w.cell(r, 1, n); ans(w, f'B{r}', x); w[f'C{r}'] = y; ans(w, f'D{r}', f'=IF(ABS(B{r}-C{r})<0.1,"OK","Stop")'); w[f'D{r}'].alignment = Alignment(horizontal='center')
    todo(w, 'B5:B7', '#,##0'); fmt(w, 'C5:C7', '#,##0'); todo(w, 'D5:D7', 'General'); [w.conditional_formatting.add('D5:D7', FormulaRule(formula=[f'D5="{t}"'], **k)) for t, k in (('OK', GRN), ('Stop', RED))]
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/copper-cup.xlsx', False); make(f'{o}/copper-cup-finished.xlsx', True); show(f'{o}/copper-cup-finished.xlsx')
