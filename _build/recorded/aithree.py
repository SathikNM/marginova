# Builds the Build a Three-Statement Model with AI files. Run: python aithree.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); INP = Font(color='1F4FD8')
Y = [2025, 2026, 2027, 2028, 2029]; Z = '#,##0;(#,##0);0'
PL = [('Sales', 1840, 2180), ('Coffee and packing', 1086, 1264), ('Staff', 402, 462), ('Other costs', 212, 240), ('EBITDA', '=B5-SUM(B6:B8)', None), ('Depreciation', 48, 60), ('Interest', 18, 21), ('Profit before tax', '=B9-B10-B11', None), ('Tax', 18, 33), ('Net profit', '=B12-B13', None)]
BS = [('Bank', 214, 142), ('Customers owe us', 212, 269), ('Stock', 164, 208), ('Machines', 340, 380), ('What we have', '=SUM(B5:B8)', None), ('We owe suppliers', 95, 104), ('Loan', 340, 300), ('Capital', 200, 200), ('Profits of all years', 295, 395), ('Who paid for it', '=SUM(B10:B13)', None), ('Difference', '=B9-B14', None)]
CFL = ['Net profit', 'Depreciation', 'Customers owe us', 'Stock', 'We owe suppliers', 'Money from the business', 'Machines', 'Loan', 'Change in the bank', 'Bank on 1 January', 'Bank on 31 December']
ASM = [('Sales growth', [.22, .20, .18], "='P&L'!C5/'P&L'!B5-1", P), ('Coffee and packing, % of sales', [.58] * 3, "='P&L'!C6/'P&L'!C5", P), ('Staff, growth', [.12] * 3, "='P&L'!C7/'P&L'!B7-1", P), ('Other costs, % of sales', [.11] * 3, "='P&L'!C8/'P&L'!C5", P), ('Depreciation, % of machines on 1 January', [.17] * 3, "='P&L'!C10/'Balance sheet'!B8", P), ('Interest, % of the loan on 1 January', [.07] * 3, "='P&L'!C11/'Balance sheet'!B11", P), ('Tax, % of profit', [.25] * 3, "='P&L'!C13/'P&L'!C12", P), ('Days until customers pay', [45] * 3, "='Balance sheet'!C6/'P&L'!C5*365", '0'), ('Days of stock', [60] * 3, "='Balance sheet'!C7/'P&L'!C6*365", '0'), ('Days until we pay suppliers', [30] * 3, "='Balance sheet'!C10/'P&L'!C6*365", '0'), ('New machines', [320, 90, 90], 100, N), ('We pay back', [60] * 3, 40, N), ('New loan', [0] * 3, 0, Z)]
def fc(c, p):
    a = lambda r: f'Assumptions!{c}{r}'; pl = lambda r, q=c: f"'P&L'!{q}{r}"; bs = lambda r, q=c: f"'Balance sheet'!{q}{r}"
    return ({5: f'={p}5*(1+{a(5)})', 6: f'={c}5*{a(6)}', 7: f'={p}7*(1+{a(7)})', 8: f'={c}5*{a(8)}', 9: f'={c}5-SUM({c}6:{c}8)', 10: f"={bs(8, p)}*{a(9)}", 11: f"={bs(11, p)}*{a(10)}", 12: f'={c}9-{c}10-{c}11', 13: f'={c}12*{a(11)}', 14: f'={c}12-{c}13'},
            {5: f"='Cash flow'!{c}15", 6: f"={pl(5)}*{a(12)}/365", 7: f"={pl(6)}*{a(13)}/365", 8: f"={p}8+{a(15)}-{pl(10)}", 9: f'=SUM({c}5:{c}8)', 10: f"={pl(6)}*{a(14)}/365", 11: f'={p}11-{a(16)}+{a(17)}', 12: f'={p}12', 13: f"={p}13+{pl(14)}", 14: f'=SUM({c}10:{c}13)', 15: f'={c}9-{c}14'},
            {5: f"={pl(14)}", 6: f"={pl(10)}", 7: f"={bs(6, p)}-{bs(6)}", 8: f"={bs(7, p)}-{bs(7)}", 9: f"={bs(10)}-{bs(10, p)}", 10: f'=SUM({c}5:{c}9)', 11: f"={bs(8, p)}-{bs(8)}-{pl(10)}", 12: f"={bs(11)}-{bs(11, p)}", 13: f'={c}10+{c}11+{c}12', 14: f"={bs(5, p)}", 15: f'={c}14+{c}13'})
def make(path, done):
    b = Book('Juniper Roasters: the model', 'A made-up company that roasts coffee, for the Marginova finance courses. All amounts are in thousands of US dollars. No real company data.', [('Assumptions', 'Lesson 1 and 2: thirteen drivers'), ('P&L', 'Lesson 2: do we earn money?'), ('Balance sheet', 'Lesson 3: what do we have, and who paid for it?'), ('Cash flow', 'Lesson 4: where did the money go?'), ('Broken', 'Lesson 4: a model that doesn’t balance'), ('Cases', 'Lesson 5: what can we do?')])
    H = [''] + [str(y) for y in Y]; W = [40, 12, 12, 12, 12, 12]; ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Assumptions', 'Thirteen drivers', 'Blue numbers are typed in. Black numbers are calculated', W, 'B5'); head(w, 4, H)
    for i, (t, v, h, f_) in enumerate(ASM):
        r = 5 + i; w[f'A{r}'] = t
        if isinstance(h, str): ans(w, f'C{r}', h); todo(w, f'C{r}:C{r}', f_)
        else: w[f'C{r}'] = h
        for c, x in zip('DEF', v): w[f'{c}{r}'] = x; w[f'{c}{r}'].font = INP
        fmt(w, f'C{r}:F{r}', f_)
    def st(name, ttl, sub, rows, k, tot, sums):
        w = b.sheet(name, ttl, sub, W, 'B5'); head(w, 4, H)
        for i, (t, x, y) in enumerate(rows):
            r = 5 + i; w[f'A{r}'] = t
            if x is not None: w[f'B{r}'] = x; w[f'C{r}'] = y if y is not None else x.replace('B', 'C')
            for c, p in (('D', 'C'), ('E', 'D'), ('F', 'E')):
                v = fc(c, p)[k][r]
                if done or r in sums: w[f'{c}{r}'] = v
                if r not in sums: todo(w, f'{c}{r}:{c}{r}', Z)
        for r in tot: total(w, r, 6)
        fmt(w, f'B5:F{4+len(rows)}', Z); return w
    st('P&L', 'Do we earn money?', 'Thousands of US dollars', PL, 0, (9, 14), (9, 12, 14))
    w = st('Balance sheet', 'What do we have, and who paid for it?', 'Thousands of US dollars, on 31 December', BS, 1, (9, 14), (9, 14, 15))
    for q, k in (('ABS(ROUND(B15,1))>0', RED), ('ABS(ROUND(B15,1))=0', GRN)): w.conditional_formatting.add('B15:F15', FormulaRule(formula=[q], **k))
    w = st('Cash flow', 'Where did the money go?', 'Thousands of US dollars. A minus means that money goes out', [(t, None, None) for t in CFL], 2, (10, 13, 15), (10, 13, 15))
    for r, v in fc('C', 'B')[2].items(): w[f'C{r}'] = v
    fmt(w, 'B5:F15', Z); w.conditional_formatting.add('B15:F15', FormulaRule(formula=['B15<0'], font=Font(color='B3261E', bold=True)))
    # a copy with two mistakes: stock has the wrong sign, and the loan in 2029 is typed in. It stands on numbers, so that nothing else changes
    w = b.sheet('Broken', 'This model doesn’t balance. Why?', 'Thousands of US dollars. A copy of the model, with mistakes', W, 'B5'); head(w, 4, H)
    v = calcv(); lab = [('Net profit', 'pl', 14), ('Depreciation', 'pl', 10), ('Customers owe us', 'cf', 7), ('Stock', 'cf', 8), ('We owe suppliers', 'cf', 9), ('Machines', 'cf', 11), ('Loan', 'cf', 12)]
    for i, (t, k, r0) in enumerate(lab):
        r = 5 + i; w[f'A{r}'] = t
        for j, c in enumerate('DEF'): x = round(v[k][j][r0], 1); w[f'{c}{r}'] = -x if t == 'Stock' else x
    w['A12'] = 'Change in the bank'; w['A13'] = 'Bank'; w['C13'] = 142; w['A15'] = 'Everything else that we have'; w['A16'] = 'Suppliers, capital and profits'; w['A17'] = 'Loan'; w['C17'] = 300; w['A18'] = 'Difference'
    for j, (c, p) in enumerate((('D', 'C'), ('E', 'D'), ('F', 'E'))):
        w[f'{c}12'] = f'=SUM({c}5:{c}11)'; w[f'{c}13'] = f'={p}13+{c}12'; B_ = v['bs'][j]; w[f'{c}15'] = f'={round(B_[6]+B_[7]+B_[8],1)}'; w[f'{c}16'] = f'={round(B_[10]+B_[12]+B_[13],1)}'; w[f'{c}17'] = f'={p}17+{c}11' if c != 'F' else 150; w[f'{c}18'] = f'=ROUND({c}13+{c}15-{c}16-{c}17,0)'
    w['C15'] = 857; w['C16'] = 699; w['C18'] = '=ROUND(C13+C15-C16-C17,0)'; [total(w, r, 6) for r in (12, 18)]; fmt(w, 'B5:F18', Z)
    for q, k in (('ABS(C18)>1', RED), ('ABS(C18)<=1', GRN)): w.conditional_formatting.add('C18:F18', FormulaRule(formula=[q], **k))
    w['A20'] = 'The stock grows by'
    for j, c in enumerate('DEF'): w[f'{c}20'] = f'={c}8'
    w['A21'] = 'The difference grows by'; [ans(w, f'{c}21', f'={c}18-{p}18') for c, p in (('D', 'C'), ('E', 'D'), ('F', 'E'))]; w['A22'] = 'Divided by the stock'; [ans(w, f'{c}22', f'={c}21/{c}20') for c in 'DEF']; fmt(w, 'D20:F20', '0'); todo(w, 'D21:F21', '0'); todo(w, 'D22:F22', '0.0')
    w = b.sheet('Cases', 'What can we do?', 'Thousands of US dollars. Write down the result of each test. Then set the assumption back', [46, 13, 13, 13, 40], 'B5'); head(w, 4, ['Test', 'Bank 2027', 'Bank 2028', 'Bank 2029', 'What do we change?'])
    T = [('As planned', {}, ''), ('New loan of 250 for the machine', {17: [250, 0, 0]}, 'Assumptions, D17'), ('Customers pay after 35 days', {12: [35] * 3}, 'Assumptions, D12 to F12'), ('Lease the machine: 80 in 2027, then 65 a year', None, 'Assumptions, D15, and other costs'), ('Loan, but growth is only 10%', {17: [250, 0, 0], 5: [.10] * 3}, 'D17, and D5 to F5')]
    for i, (t, ch, n) in enumerate(T):
        r = 5 + i; w[f'A{r}'] = t; w[f'E{r}'] = n; x = calcv(ch) if ch is not None else calcv({15: [90, 90, 90]}, lease=65)
        if ch is None: w[f'A{r}'] = 'Lease the machine for 65 a year'; w[f'E{r}'] = 'D15 to 90. Add 65 to other costs'
        for j, c in enumerate('BCD'): ans(w, f'{c}{r}', round(x['bs'][j][5]))
    todo(w, 'B5:D9', Z); w['A11'] = 'The plan now, from the model'; [w.__setitem__(f'{c}11', f"='Balance sheet'!{q}5") for c, q in zip('BCD', 'DEF')]; total(w, 11, 5); fmt(w, 'B11:D11', Z); b.save(path)
def calcv(ch=None, lease=0):  # the same model in Python, to check the sheet and to fill the copy
    A = {5 + i: list(v) for i, (_, v, _, _) in enumerate(ASM)}; A.update(ch or {})
    pl = {5 + i: v for i, v in enumerate([2180, 1264, 462, 240, 214, 60, 21, 133, 33, 100])}; bs = {5: 142, 6: 269, 7: 208, 8: 380, 10: 104, 11: 300, 12: 200, 13: 395}; R = dict(pl=[], bs=[], cf=[])
    for j in range(3):
        a = {k: v[j] for k, v in A.items()}; q = {5: pl[5] * (1 + a[5])}; q[6] = q[5] * a[6]; q[7] = pl[7] * (1 + a[7]); q[8] = q[5] * a[8] + lease; q[9] = q[5] - q[6] - q[7] - q[8]; q[10] = bs[8] * a[9]; q[11] = bs[11] * a[10]; q[12] = q[9] - q[10] - q[11]; q[13] = q[12] * a[11]; q[14] = q[12] - q[13]
        n = {6: q[5] * a[12] / 365, 7: q[6] * a[13] / 365, 8: bs[8] + a[15] - q[10], 10: q[6] * a[14] / 365, 11: bs[11] - a[16] + a[17], 12: 200, 13: bs[13] + q[14]}
        c = {5: q[14], 6: q[10], 7: bs[6] - n[6], 8: bs[7] - n[7], 9: n[10] - bs[10], 11: -a[15], 12: n[11] - bs[11]}; n[5] = bs[5] + sum(c.values()); assert abs(n[5] + n[6] + n[7] + n[8] - n[10] - n[11] - 200 - n[13]) < 1e-6
        R['pl'].append(q); R['bs'].append(n); R['cf'].append(c); pl, bs = q, n
    return R
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/juniper.xlsx', False); make(f'{o}/juniper-finished.xlsx', True); show(f'{o}/juniper-finished.xlsx')
