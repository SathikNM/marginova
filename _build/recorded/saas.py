# Builds the SaaS Metrics and Unit Economics files. Run: python saas.py OUTDIR
import sys
from openpyxl.styles import Alignment
from openpyxl.formatting.rule import ColorScaleRule, FormulaRule
from book import *
D1 = '#,##0.0;(#,##0.0);-'; X = '0.0"x"'
# Customer, size, yearly subscription in December 2026 and December 2027. Thousands.
C = [('Northgate Clinics', 'Large', 310, 395), ('Harbour Health', 'Large', 265, 340), ('Alder Medical Group', 'Large', 240, 240), ('Riverside Dental', 'Large', 215, 280), ('Maple Eye Centres', 'Large', 205, 205), ('Calder Physio', 'Large', 190, 245), ('Westfield Care', 'Large', 180, 150), ('Orchard Family Health', 'Large', 170, 170), ('Beacon Hearing', 'Large', 160, 215), ('Stonebridge Clinics', 'Large', 150, 126), ('Lantern Wellness', 'Large', 140, 190), ('Fairview Medical', 'Large', 130, 130), ('Cedar Skin Clinics', 'Large', 110, 160), ('Ashford Vets', 'Large', 100, 0), ('Kingsway Sleep', 'Large', 95, 140), ('Hollis Health', 'Large', 90, 90), ('Meadow Rehab', 'Large', 80, 120), ('Tideway Doctors', 'Large', 70, 70),
 ('Birch Lane Dental', 'Small', 58, 58), ('Quayside Physio', 'Small', 58, 0), ('Elm Street Clinic', 'Small', 57, 57), ('Penrose Eyes', 'Small', 56, 44), ('Copper Hill Vets', 'Small', 55, 55), ('Greenway Doctors', 'Small', 55, 63), ('Summerfield Skin', 'Small', 54, 0), ('Oakridge Hearing', 'Small', 53, 40), ('Millbrook Dental', 'Small', 52, 52), ('Larkspur Health', 'Small', 52, 64), ('Whitby Rehab', 'Small', 51, 51), ('Juniper Physio', 'Small', 50, 0), ('Station Road Clinic', 'Small', 50, 38), ('Foxglove Medical', 'Small', 49, 49), ('Highbank Doctors', 'Small', 48, 60), ('Sandpiper Vets', 'Small', 47, 32), ('Clover Dental', 'Small', 46, 46), ('Redwood Eyes', 'Small', 45, 53), ('Bellweather Care', 'Small', 44, 0), ('Thistle Clinic', 'Small', 42, 28), ('Marlow Sleep', 'Small', 40, 40), ('Pinecrest Health', 'Small', 38, 24),
 ('Summit Health Partners', 'Large', 0, 290), ('Crown Dental Group', 'Large', 0, 235), ('Ferndale Hospitals', 'Large', 0, 210), ('Silverlake Clinics', 'Large', 0, 165), ('Granite Medical', 'Large', 0, 140), ('Hawthorn Eyecare', 'Large', 0, 120),
 ('Dovecote Physio', 'Small', 0, 52), ('Ivy House Clinic', 'Small', 0, 48), ('Brookside Vets', 'Small', 0, 44), ('Amber Dental', 'Small', 0, 41), ('Willow Skin', 'Small', 0, 38), ('Pebble Beach Health', 'Small', 0, 36), ('Saffron Doctors', 'Small', 0, 33), ('Tulip Hearing', 'Small', 0, 28)]
COH = [('2026 Q1', [260, 260, 255, 252, 252, 250, 250, 247]), ('2026 Q2', [280, 279, 274, 272, 272, 269, 268]), ('2026 Q3', [300, 300, 295, 292, 290, 288]), ('2026 Q4', [290, 288, 285, 282, 281]), ('2027 Q1', [380, 365, 342, 319]), ('2027 Q2', [400, 380, 352]), ('2027 Q3', [420, 395]), ('2027 Q4', [414])]
def make(path, done):
    b = Book('Lumora: the numbers investors ask for', 'A made-up software company for the Marginova FP&A courses. It sells booking software to clinics. No real company data.', [('Units', 'US dollars, thousands, unless a sheet says otherwise'), ('Contracts', 'What counts as ARR, and what does not'), ('Customers', 'Every customer, with the yearly subscription in December 2026 and December 2027'), ('Bridge', 'From the old ARR to the new one, and how much we keep'), ('Unit economics', 'What a customer costs to win, and what they bring in'), ('Cohorts', 'Customers grouped by the quarter they joined'), ('KPI pack', 'The one page for investors')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Contracts', 'What sales reported, and what is really ARR', 'US dollars, thousands. December 2027', [44, 14, 20, 60], 'A5'); head(w, 4, ['In the sales report', 'Amount', 'Is it ARR?', 'Why'])
    for i, (n, v, a, y) in enumerate([('Subscriptions that are live today', 5600, 'Yes', 'They pay every month until they cancel'), ('Set-up and training fees', 160, 'No', 'They pay it once'), ('Three-month trials, paid', 140, 'No', 'Nobody has promised to stay'), ('Signed, but starting in March', 80, 'No', 'Show it separately, as signed but not live')]): put(w, 5 + i, [n, v, a if done else None, y]); w[f'B{5+i}'].number_format = N; w[f'C{5+i}'].alignment = Alignment(horizontal='center')
    todo(w, 'C5:C8', 'General'); put(w, 9, ['Sales report', '=SUM(B5:B8)']); total(w, 9, 4); [setattr(w[f'D{i}'], 'alignment', Alignment(indent=1)) for i in range(5, 9)]; put(w, 11, ['ARR', '=SUMIFS(B5:B8,C5:C8,"Yes")' if done else None]); put(w, 12, ['MRR, one month of it', '=B11/12' if done else None]); w['A11'].font = Font(bold=True); fmt(w, 'B9:B9', N); todo(w, 'B11:B11'); todo(w, 'B12:B12', D1)
    n = 4 + len(C); w = b.sheet('Customers', 'Yearly subscription for every customer', 'US dollars, thousands', [30, 10, 13, 13, 12, 12], 'A5'); head(w, 4, ['Customer', 'Size', 'Dec 2026', 'Dec 2027', 'Change', 'What happened'])
    for i, x in enumerate(C): r = 5 + i; put(w, r, x); ans(w, f'E{r}', f'=D{r}-C{r}'); ans(w, f'F{r}', f'=IF(C{r}=0,"New",IF(D{r}=0,"Lost",IF(D{r}>C{r},"Grew",IF(D{r}<C{r},"Shrank","Same"))))')
    fmt(w, f'C5:D{n}', N); todo(w, f'E5:F{n}'); w.auto_filter.ref = f'A4:F{n}'
    w = b.sheet('Bridge', 'ARR in 2027, and how much we keep', 'US dollars, thousands', [44, 13, 13, 13], 'B5'); head(w, 4, ['', 'All', 'Large', 'Small'])
    R = lambda c: f'Customers!${c}$5:${c}${n}'
    for r, t in ((5, 'ARR in December 2026'), (6, 'New'), (7, 'Grew'), (8, 'Shrank'), (9, 'Lost'), (10, 'ARR in December 2027'), (11, 'Same as the customer list?'), (13, 'Gross retention (GRR)'), (14, 'Net retention (NRR)'), (16, 'Customers at the start'), (17, 'Customers we lost'), (18, 'Share of customers lost')): w.cell(r, 1, t)
    for c in 'BCD':
        s = '' if c == 'B' else f',{R("B")},{c}$4'
        w[f'{c}5'] = f'=SUM({R("C")})' if c == 'B' else f'=SUMIFS({R("C")}{s})'
        for r in (6, 7, 8, 9): ans(w, f'{c}{r}', f'=SUMIFS({R("E")},{R("F")},$A{r}{s})')
        w[f'{c}10'] = f'=SUM({c}5:{c}9)'; w[f'{c}11'] = f'=IF(COUNT({c}6:{c}9)=0,"To do",IF({c}10=' + (f'SUM({R("D")})' if c == 'B' else f'SUMIFS({R("D")}{s})') + ',"OK","CHECK"))'; w[f'{c}11'].alignment = Alignment(horizontal='right')
        ans(w, f'{c}13', f'=({c}5+{c}8+{c}9)/{c}5'); ans(w, f'{c}14', f'=({c}5+{c}7+{c}8+{c}9)/{c}5')
        w[f'{c}16'] = f'=COUNTIFS({R("C")},">0"{s})'; w[f'{c}17'] = f'=COUNTIFS({R("C")},">0",{R("D")},0{s})'; w[f'{c}18'] = f'={c}17/{c}16'
    fmt(w, 'B5:D10', N); fmt(w, 'B18:D18', P); fmt(w, 'B16:D17', '0'); todo(w, 'B6:D9'); todo(w, 'B13:D14', P); total(w, 10, 4)
    w = b.sheet('Unit economics', 'What a customer costs, and what they bring in', 'US dollars, thousands. We count at most five years, however loyal they look.', [50, 13, 13, 13], 'B5'); head(w, 4, ['', 'All', 'Large', 'Small'])
    for r, t in enumerate(['Sales and marketing cost', 'New customers', 'Cost to win one customer (CAC)', 'Yearly subscription, new customer', 'Gross margin', 'Months to earn it back (payback)', None, 'ARR we lose each year', 'Years they stay', 'Lifetime value (LTV)', 'LTV divided by CAC', None, 'Years they stay, five at most', 'Lifetime value, five years at most', 'LTV divided by CAC, five years at most']): w.cell(5 + r, 1, t)
    for c, s, g in (('B', '=C5+D5', .78), ('C', 1440, .8), ('D', 780, .72)):
        w[f'{c}5'] = s; w[f'{c}6'] = f'=COUNTIFS({R("F")},"New"' + ('' if c == 'B' else f',{R("B")},{c}$4') + ')' if done else {'B': 14, 'C': 6, 'D': 8}[c]; w[f'{c}8'] = f'=Bridge!{c}6/{c}6' if done else {'B': '=1480/14', 'C': '=1160/6', 'D': 40}[c]; w[f'{c}9'] = g
        w[f'{c}12'] = f'=1-Bridge!{c}13' if done else {'B': .11, 'C': '=154/2900', 'D': .26}[c]
        for r, f in ((7, '=@5/@6'), (10, '=@7/(@8*@9)*12'), (13, '=1/@12'), (14, '=@8*@9*@13'), (15, '=@14/@7'), (17, '=MIN(5,@13)'), (18, '=@8*@9*@17'), (19, '=@18/@7')): ans(w, f'{c}{r}', f.replace('@', c))
    fmt(w, 'B5:D6', N); fmt(w, 'B8:D8', D1); fmt(w, 'B9:D9', '0%'); fmt(w, 'B12:D12', P)
    for r, f in ((7, D1), (10, '0.0'), (13, '0.0'), (14, D1), (15, X), (17, '0.0'), (18, D1), (19, X)): todo(w, f'B{r}:D{r}', f)
    w = b.sheet('Cohorts', 'Do new customers stay as long as the old ones did?', 'ARR in US dollars, thousands. Every row is the group of customers that joined in one quarter.', [26] + [9.5] * 8, 'B5'); head(w, 4, ['Quarters after joining', *range(8)]); head(w, 15, ['Share still with us', *range(8)])
    for i, (q, v) in enumerate(COH):
        put(w, 5 + i, [q, *v], f=N); w.cell(16 + i, 1, q)
        for k in range(len(v)): ans(w, f'{L(2+k)}{16+i}', f'={L(2+k)}{5+i}/$B{5+i}')
        todo(w, f'B{16+i}:{L(1+len(v))}{16+i}', '0%')
    for r, t, a, z in ((25, 'Joined in 2026', 5, 8), (26, 'Joined in 2027', 9, 12)):
        w.cell(r, 1, t)
        for k in range(8 if r == 25 else 4): c = L(2 + k); ans(w, f'{c}{r}', f'=SUM({c}{a}:{c}{z})/SUMIFS($B{a}:$B{z},{c}{a}:{c}{z},">0")')
    todo(w, 'B25:I25', '0%'); todo(w, 'B26:E26', '0%')
    if done: w.conditional_formatting.add('B16:I23', ColorScaleRule(start_type='num', start_value=.82, start_color='F7C9C3', mid_type='num', mid_value=.92, mid_color='FFF5DB', end_type='num', end_value=1, end_color='BFE5CC'))
    w['A13'] = 'Joined in 2027, first ARR'; w['B13'] = '=SUM(B9:B12)'; w['C13'] = 'today'; w['D13'] = '=E9+D10+C11+B12'; w['E13'] = 'gone'; w['F13'] = '=B13-D13'; fmt(w, 'B13:F13', N)
    w = b.sheet('KPI pack', 'Lumora: key numbers, December 2027', 'US dollars, thousands, unless the line says otherwise', [36, 13, 13, 78], 'B5'); head(w, 4, ['', '2027', '2026', 'How we count it'])
    K = [('ARR', '=Bridge!B10', 4000, N, 'Live subscriptions only. No set-up fees, no trials, nothing that has not started'), ('ARR growth', '=B5/C5-1', .48, '0%', 'Against December last year'), ('Net retention (NRR)', '=Bridge!B14', 1.08, '0%', 'Customers we had a year ago. New customers are not in it'), ('Gross retention (GRR)', '=Bridge!B13', .92, '0%', 'The same customers, without the ones that grew'), ('Payback, months', "='Unit economics'!B10", 19, '0', 'All sales and marketing cost, salaries included, and after gross margin'), ('LTV divided by CAC', "='Unit economics'!B19", 3.1, X, 'After gross margin, five years at most'), ('Revenue', 4776, 3340, N, 'From the P&L'), ('Cash burned', 1600, 1690, N, 'The drop in the bank balance, without new investment'), ('Burn multiple', '=B12/(B5-C5)', 1.3, X, 'Cash burned for each new dollar of ARR'), ('Rule of 40', '=(B6-B12/B11)*100', -3, '0', 'ARR growth plus cash margin, in points'), ('Cash in the bank', 3200, 4800, N, 'On 31 December'), ('Runway, months', '=B15/B12*12', None, '0', 'If we burn the same as this year')]
    for i, (n_, f, p, m, t) in enumerate(K):
        r = 5 + i; put(w, r, [n_, f if done or not str(f).startswith('=') else None, p, t]); fmt(w, f'B{r}:C{r}', m)
        w[f'D{r}'].alignment = Alignment(indent=1)
        if str(f).startswith('='): todo(w, f'B{r}:B{r}', m)
        w[f'B{r}'].font = Font(bold=True, color=BLUE if isinstance(f, int) else INK)
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/lumora-metrics.xlsx', False); make(f'{o}/lumora-metrics-finished.xlsx', True); show(f'{o}/lumora-metrics-finished.xlsx')
