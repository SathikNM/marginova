# Builds the KPI Design files. Run: python kpi.py OUTDIR
import sys, datetime as dt, random
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0')); D1 = '#,##0.0'
VIS = [6.1, 6.0, 6.2, 5.9, 5.8, 5.9, 5.6, 5.4, 5.5, 5.2, 5.1, 5.3, 5.0, 4.8, 4.9, 4.6, 4.7, 4.5]
CAN = [4.0, 4.1, 3.9, 4.1, 3.8, 4.0, 4.2, 4.0, 4.5, 4.5, 4.7, 4.8, 5.1, 4.9, 5.2, 5.6, 5.4, 5.8]
REV = [1.148, 1.152, 1.155, 1.159, 1.16, 1.163, 1.166, 1.168, 1.169, 1.17, 1.171, 1.17, 1.169, 1.168, 1.166, 1.163, 1.16, 1.155]
def members():
    random.seed(7); out = []
    for i in range(400):
        k = random.random(); paid = dt.date(2026, 9, 1); frozen = 'No'; last = dt.date(2026, 9, 30) - dt.timedelta(random.randint(0, 27))
        if k < .06: paid = dt.date(2026, random.choice([5, 6, 7]), 1); last = paid + dt.timedelta(random.randint(0, 25))
        elif k < .13: frozen = 'Yes'; last = dt.date(2026, 7, 1) + dt.timedelta(random.randint(0, 40))
        elif k < .36: last = dt.date(2026, 6, 1) + dt.timedelta(random.randint(0, 88))
        out.append((f'M{1001+i}', dt.date(2023 + i // 150, i % 12 + 1, 1), paid, frozen, last))
    return out
def make(path, done):
    b = Book('Oakline Gyms: KPI design', 'A made-up chain of 12 gyms for the Marginova finance courses. No real company data.', [('Drivers', 'What really moves profit? Improve every number by 5% and see'), ('Early signs', 'Visits, cancellations and revenue, month by month'), ('Members', '400 members of the Harbour gym, September 2026'), ('Definitions', 'Three teams, three answers to one question'), ('Targets', 'When is a number good, and when is it bad?'), ('One page', 'The KPI page for the monthly meeting')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Drivers', 'What really moves profit?', 'US dollars, thousands. One year, all 12 gyms', [38, 13, 13, 16, 16, 18], 'B5'); head(w, 4, ['Driver', 'Today', '5% better', 'Average members', 'Profit', 'Extra profit'])
    DR = [('Members today', 24000, 1, N), ('New members a month', 1180, 1, N), ('Cancellations a month', .058, -1, P), ('Fee a month, dollars', 42, 1, D2), ('Shop and classes, dollars a month', 6, 1, D2), ('Staff cost a year', 5200, -1, N), ('Rent a year', 4100, -1, N), ('Energy and other', 2300, -1, N), ('Marketing for one new member, dollars', 65, -1, N)]
    for i, (n, v, s, m) in enumerate(DR): r = 5 + i; put(w, r, [n, v]); w[f'B{r}'].number_format = m; ans(w, f'C{r}', f'=B{r}*{1.05 if s > 0 else 0.95}'); w[f'C{r}'].number_format = m
    todo(w, 'C5:C13'); [setattr(w[f'C{5+i}'], 'number_format', x[3]) for i, x in enumerate(DR)]
    def prof(r):  # profit with driver r changed; r = 0 means today
        g = lambda k: f'$C${k}' if k == r else f'$B${k}'
        av = f'={g(6)}/{g(7)}+({g(5)}-{g(6)}/{g(7)})*(1-(1-{g(7)})^12)/(12*{g(7)})'
        return av, lambda row: f'=D{row}*({g(8)}+{g(9)})*12/1000-{g(10)}-{g(11)}-{g(12)}-{g(6)}*12*{g(13)}/1000'
    for r in range(5, 14):
        av, pf = prof(r); w[f'D{r}'] = f'=IF(C{r}="","",{av[1:]})'; w[f'E{r}'] = f'=IF(C{r}="","",{pf(r)[1:]})'; ans(w, f'F{r}', f'=E{r}-$E$15')
    av, pf = prof(0); w['A15'] = 'Today, nothing changes'; w['D15'] = av; w['E15'] = pf(15); total(w, 15, 6); todo(w, 'F5:F13'); fmt(w, 'D5:E15', N)
    w = b.sheet('Early signs', 'Which number warns us first?', 'All 12 gyms', [14, 18, 18, 18, 4, 44, 12], 'A5'); head(w, 4, ['Month', 'Visits per member', 'Cancellations, %', 'Revenue, $ million'])
    for i in range(18): r = 5 + i; w.cell(r, 1, dt.date(2025 + (3 + i) // 12, (3 + i) % 12 + 1, 1).strftime('%b %y')); w[f'B{r}'] = VIS[i]; w[f'C{r}'] = CAN[i]; w[f'D{r}'] = REV[i]
    fmt(w, 'B5:C22', '0.0'); fmt(w, 'D5:D22', '0.000'); head(w, 4, ['How closely do they move together?', 'Result'], 6)
    for r, n, f in ((5, 'Visits and cancellations, same month', '=CORREL(B5:B22,C5:C22)'), (6, 'Visits, and cancellations 2 months later', '=CORREL(B5:B20,C7:C22)'), (7, 'Visits, and revenue in the same month', '=CORREL(B5:B22,D5:D22)')): w.cell(r, 6, n); ans(w, f'G{r}', f)
    todo(w, 'G5:G7', '0.00')
    M = members(); e = 4 + len(M); w = b.sheet('Members', 'Harbour gym, 400 contracts', '30 September 2026', [14, 14, 14, 12, 14], 'A5'); head(w, 4, ['Member', 'Joined', 'Last payment', 'Frozen?', 'Last visit'])
    for i, x in enumerate(M): put(w, 5 + i, x); [setattr(w.cell(5 + i, c), 'number_format', DT) for c in (2, 3, 5)]
    w = b.sheet('Definitions', 'How many active members do we have?', 'Harbour gym, 30 September 2026. Three teams, three answers', [36, 58, 14], 'A5'); head(w, 4, ['Who says it', 'What they count', 'Members']); R = lambda c: f'Members!${c}$5:${c}${e}'
    for i, (n, t, f) in enumerate([('Sales', 'Everybody with a contract', f'=COUNTA({R("A")})'), ('Finance', 'Paid in September', f'=COUNTIFS({R("C")},">="&DATE(2026,9,1))'), ('The gym manager', 'Paid in September, not frozen, and came at least once', f'=COUNTIFS({R("C")},">="&DATE(2026,9,1),{R("D")},"No",{R("E")},">="&DATE(2026,9,1))')]): r = 5 + i; w.cell(r, 1, n); w.cell(r, 2, t); ans(w, f'C{r}', f)
    todo(w, 'C5:C7'); put(w, 9, ['Paid, but didn’t come']); ans(w, 'C9', '=C6-C7'); todo(w, 'C9:C9'); w['B9'] = 'They pay today. Many of them cancel soon.'
    head(w, 11, ['KPI card', 'Active members', ''])
    for i, (a, t) in enumerate([('What we count', 'Paid this month, not frozen, and at least one visit this month'), ('Where it comes from', 'Members sheet, exported on the last day of the month'), ('Who owns it', 'The gym manager'), ('When we look at it', 'Every month, on the third working day'), ('What we do if it’s red', 'Call everybody who paid and didn’t come')]): w.cell(12 + i, 1, a); ans(w, f'B{12+i}', t); w[f'B{12+i}'].fill = fill(TODO)
    w = b.sheet('Targets', 'When is a number good, and when is it bad?', 'Cancellations, percent a month. The first eight months were quiet. We test the rest', [16, 16, 16, 16, 4, 40, 12], 'A5'); head(w, 4, ['Month', 'Cancellations, %', 'Simple rule', 'Our rule'])
    for i in range(18):
        r = 5 + i; w.cell(r, 1, dt.date(2025 + (3 + i) // 12, (3 + i) % 12 + 1, 1).strftime('%b %y')); w[f'B{r}'] = CAN[i]
        if i: ans(w, f'C{r}', f'=IF(B{r}>B{r-1},"Red","Green")')
        if i > 7: ans(w, f'D{r}', f'=IF(B{r}>$G$8,"Red",IF(B{r}>$G$7,"Yellow","Green"))')
    todo(w, 'C6:C22', 'General'); todo(w, 'D13:D22', 'General'); fmt(w, 'B5:B22', '0.0'); [setattr(w[f'{c}{r}'], 'alignment', Alignment(horizontal='center')) for c in 'CD' for r in range(5, 23)]
    head(w, 4, ['Our rule', 'Number'], 6)
    for r, n, f in ((5, 'Normal: average of the quiet months', '=AVERAGE(B5:B12)'), (6, 'Usual ups and downs (standard deviation)', '=STDEV(B5:B12)'), (7, 'Yellow above', '=G5+G6'), (8, 'Red above', '=G5+2*G6'), (10, 'Reds with the simple rule', '=COUNTIF(C6:C12,"Red")'), (11, 'In the same nine quiet months', '=COUNTIF(B5:B12,">"&G8)')): w.cell(r, 6, n); ans(w, f'G{r}', f)
    w['F10'] = 'False alarms, simple rule, quiet months'; w['F11'] = 'False alarms, our rule, same months'; todo(w, 'G5:G8', '0.00'); todo(w, 'G10:G11', '0')
    for t, k in (('Red', RED), ('Green', GRN), ('Yellow', YEL)): w.conditional_formatting.add('C6:D22', FormulaRule(formula=[f'C6="{t}"'], **k))
    w = b.sheet('One page', 'Oakline Gyms: September 2026', 'Seven numbers. Each one has a name next to it', [32, 12, 12, 12, 14, 20, 54], 'B5'); head(w, 4, ['KPI', 'Now', 'Yellow at', 'Red at', 'Status', 'Owner', 'What we do now'])
    K = [('Visits per member', 4.5, 5.2, 4.8, 1, '0.0', 'Gym managers', 'Call members with no visit in 3 weeks. Start on 5 October'), ('Cancellations, % a month', 5.8, 4.1, 4.3, -1, '0.0', 'Head of members', 'Offer a two-month break before they cancel'), ('New members', 1180, 1100, 1000, 1, N, 'Head of sales', ''), ('Fee per member, dollars', 42, 41.5, 40.5, 1, '0.0', 'Head of sales', ''), ('Staff cost, % of revenue', 37.5, 38.5, 40, -1, '0.0', 'Operations', ''), ('EBITDA, $ thousands', 109, 120, 90, 1, N, 'CFO', 'Falls because of cancellations. See line 2'), ('Cash, $ thousands', 1420, 1200, 1000, 1, N, 'CFO', '')]
    for i, (n, v, y, rd, s, m, o, a) in enumerate(K):
        r = 5 + i; put(w, r, [n, v, y, rd]); fmt(w, f'B{r}:D{r}', m); g = ('<', '<') if s > 0 else ('>', '>'); ans(w, f'E{r}', f'=IF(B{r}{g[0]}D{r},"Red",IF(B{r}{g[1]}C{r},"Yellow","Green"))'); w.cell(r, 6, o).alignment = Alignment(indent=1); w[f'G{r}'] = a if done or not a else None; w[f'E{r}'].alignment = Alignment(horizontal='center'); w.row_dimensions[r].height = 20
    todo(w, 'E5:E11', 'General'); todo(w, 'G5:G11', 'General')
    for t, k in (('Red', RED), ('Green', GRN), ('Yellow', YEL)): w.conditional_formatting.add('E5:E11', FormulaRule(formula=[f'E5="{t}"'], **k))
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/oakline-kpi.xlsx', False); make(f'{o}/oakline-kpi-finished.xlsx', True); show(f'{o}/oakline-kpi-finished.xlsx')
