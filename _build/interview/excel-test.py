"""The practice Excel test on excel-test.html. Run: python3 _build/interview/excel-test.py   (needs openpyxl and LibreOffice), then node _build/build.mjs.
Every answer is worked out twice: by the formulas in the answer file and by plain Python here. The run stops if they differ.
Writes the two files in downloads/interview-prep and test.json, which the page reads."""
import sys, json, random, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path.insert(0, str(HERE.parent / 'recorded'))
from book import *
from openpyxl import load_workbook
OUT = ROOT / 'downloads/interview-prep'
CO = 'Puffin Travel Goods'
#            unit cost, list price, budget price for June, budget units for June, usual units on an invoice
PROD = {'Large case': (96, 128, 128, 150, 9), 'Cabin case': (52, 84, 84, 160, 10), 'Backpack': (23, 62, 62, 260, 14), 'Laptop bag': (19, 45, 45, 150, 9), 'Travel pillow': (6, 15, 15, 230, 15), 'Packing cubes': (8, 22, 22, 180, 12)}
REG, FIXED, UP = ['North', 'South', 'East', 'West'], 21000, .05

# ---- the data ----
random.seed(27); rows, no = [], 4101
for m in range(1, 7):
    for p, (c, lp, *_ , u) in PROD.items():
        for _ in range(7):
            price = lp if m < 5 or p not in ('Backpack', 'Cabin case') else round(lp * random.choice([.9, .92, .95]), 2)   # discounts start in May
            rows.append([no, dt.date(2026, m, random.randint(1, 28)), random.choice(REG), p, max(2, round(u * random.uniform(.5, 1.5) * (1.9 if p != 'Large case' else 2.2) * (1 + .03 * m))), price]); no += 1
for i in (58, 131, 209): rows[i][4] = -rows[i - 42 + 6][4] // 4      # credit notes: goods sent back
rows.sort(key=lambda r: (r[1], r[0]))
for i, r in enumerate(rows): r[0] = 4101 + i
copies = [37, 96, 158, 231]
for i in reversed(copies): rows.insert(i + 1 + i % 3, list(rows[i]))  # four lines entered twice
north = [i for i, r in enumerate(rows) if r[2] == 'North' and rows.count(r) == 1]
for i in north[3::9]: rows[i][2] = 'North '                            # a space after the name

# ---- the answers in Python ----
seen, clean = set(), []
for r in rows:
    if r[0] not in seen: seen.add(r[0]); clean.append(r)
rev = lambda l: sum(r[4] * r[5] for r in l)
gp = lambda l: sum(r[4] * (r[5] - PROD[r[3]][0]) for r in l)
total, june = rev(clean), [r for r in clean if r[1].month == 6]
byp = {p: gp([r for r in clean if r[3] == p]) for p in PROD}; revp = {p: rev([r for r in clean if r[3] == p]) for p in PROD}
bud = sum(v[2] * v[3] for v in PROD.values()); best = max(byp, key=byp.get)
price = sum(r[4] * (r[5] - PROD[r[3]][2]) for r in june); q2 = rev([r for r in clean if r[1].month > 3]); fc = total + 6 * q2 / 3 * (1 + UP)
A = [len(rows) - len(clean), total, rev([r for r in clean if r[2].strip() == 'North']), gp(clean), gp(clean) / total, best, rev(june) - bud, price, fc, FIXED / (gp(clean) / total)]
assert best != max(revp, key=revp.get), 'the product with the most revenue should not be the one with the most profit'
allgp, pos = gp(rows), [r for r in clean if r[4] > 0]

# ---- the files ----
n0, n1 = 5, 4 + len(rows); R = lambda c: f'Sales!${c}${n0}:${c}${n1}'
def make(done, words=None):
    b = Book(f'{CO}: practice Excel test' + (' (answers)' if done else ''), 'A made-up company. From marginovaai.com/excel-test.html', [
        ('Your task', f'{CO} sells bags to shops in four regions. The sales director wants to know how the first half of 2026 went. You have the sales list, the cost of each product and the budget for June.'),
        ('Time', '45 minutes. Answer the ten questions on the Questions sheet, then write three sentences.'),
        ('Before you start', 'The sales list came straight from the system. Check it before you add it up.'),
        ('Credit notes', 'Lines with negative units are goods that a shop sent back. They are correct, so keep them.'),
        ('Rules', 'Add any columns or sheets you need. Use formulas, so that someone else can follow your work.'),
        ('Amounts', 'US dollars.')])
    w = b.sheet('Sales', 'Sales list, January to June 2026', 'One line for each invoice, as it came from the system', [11, 14, 11, 16, 9, 10] + [3, 9, 13, 12, 13, 12, 9] * done, 'A5')
    head(w, 4, ['Invoice', 'Date', 'Region', 'Product', 'Units', 'Price'])
    for i, r in enumerate(rows, n0):
        put(w, i, r); w[f'B{i}'].number_format = DT; w[f'F{i}'].number_format = '#,##0.00'
        if done:
            for c, f, g in (('H', f'=IF(COUNTIF($A${n0}:A{i},A{i})>1,1,0)', '0'), ('I', f'=TRIM(C{i})', 'General'), ('J', f'=IF(H{i}=1,0,E{i})', N), ('K', f'=J{i}*F{i}', D2), ('L', f'=K{i}-J{i}*INDEX(Products!$B$5:$B$10,MATCH(D{i},Products!$A$5:$A$10,0))', D2), ('M', f'=MONTH(B{i})', '0')): w[f'{c}{i}'] = f; w[f'{c}{i}'].number_format = g
    if done: head(w, 4, ['Copy?', 'Region, clean', 'Units to count', 'Revenue', 'Gross profit', 'Month'], 8)
    w = b.sheet('Products', 'Products, budget and fixed costs', 'US dollars', [24, 13, 20, 20], 'B5'); head(w, 4, ['Product', 'Unit cost', 'Budget price, June', 'Budget units, June'])
    for i, (p, v) in enumerate(PROD.items(), 5): put(w, i, [p, v[0], v[2], v[3]])
    w['A13'] = 'Fixed costs each month'; w['B13'] = FIXED; w['B13'].number_format = N
    if done:
        w = b.sheet('Working', 'Working', 'Each total comes from the clean columns on the Sales sheet', [20, 14, 14, 14, 15, 16, 16], 'B5')
        head(w, 4, ['Product', 'Revenue', 'Gross profit', 'Margin', 'June units', 'June revenue', 'June budget', 'Price effect']); w.column_dimensions['H'].width = 14
        for i in range(5, 11):
            put(w, i, [f'=Products!A{i}', f'=SUMIFS({R("K")},{R("D")},A{i})', f'=SUMIFS({R("L")},{R("D")},A{i})', f'=C{i}/B{i}', f'=SUMIFS({R("J")},{R("D")},A{i},{R("M")},6)', f'=SUMIFS({R("K")},{R("D")},A{i},{R("M")},6)', f'=Products!C{i}*Products!D{i}', f'=F{i}-E{i}*Products!C{i}'])
        put(w, 11, ['Total'] + [f'=SUM({c}5:{c}10)' if c != 'D' else '=C11/B11' for c in 'BCDEFGH']); fmt(w, 'B5:C11', N); fmt(w, 'D5:D11', P); fmt(w, 'E5:H11', N); total_(w, 11, 8)
        head(w, 14, ['Month', 'Revenue', 'Gross profit', 'Margin'])
        for m in range(1, 7): put(w, 14 + m, [m, f'=SUMIFS({R("K")},{R("M")},A{14 + m})', f'=SUMIFS({R("L")},{R("M")},A{14 + m})', f'=C{14 + m}/B{14 + m}'])
        put(w, 21, ['Total', '=SUM(B15:B20)', '=SUM(C15:C20)', '=C21/B21']); fmt(w, 'B15:C21', N); fmt(w, 'D15:D21', P); total_(w, 21, 4)
        w['A24'] = 'Check: months and products agree'; w['A25'] = '=IF(ABS(B21-B11)<0.01,"OK","Stop")'
    w = b.sheet('Questions', 'Ten questions', 'Type each answer on the website to get your score', [6, 86, 18, 62] if done else [6, 86, 18], 'A5'); head(w, 4, ['No.', 'Question', 'Your answer'] if not done else ['No.', 'Question', 'Answer', 'How'])
    F = [(f'=SUM({R("H")})', '0'), (f'=SUM({R("K")})', N), (f'=SUMIFS({R("K")},{R("I")},"North")', N), (f'=SUM({R("L")})', N), ('=C8/C6', P), ('=INDEX(Working!A5:A10,MATCH(MAX(Working!C5:C10),Working!C5:C10,0))', 'General'), ('=Working!F11-Working!G11', N), ('=Working!H11', N), (f'=C6+6*AVERAGE(Working!B18:B20)*(1+{UP})', N), ('=Products!B13/C9', N)]
    for i, ((q, how, *_), (f, g)) in enumerate(zip(QS, F), 5):
        put(w, i, [i - 4, q]); w[f'B{i}'].alignment = Alignment(wrap_text=True, vertical='top'); w[f'A{i}'].alignment = Alignment(vertical='top', horizontal='left'); w.row_dimensions[i].height = 32
        if done: w[f'C{i}'] = f; w[f'D{i}'] = how; w[f'D{i}'].alignment = Alignment(wrap_text=True, vertical='top', horizontal='left', indent=1)
        todo(w, f'C{i}:C{i}', g); w[f'C{i}'].alignment = Alignment(horizontal='right', vertical='top')
    w['B17'] = 'Now write three sentences to the sales director: the result, the main reason, and what you would do next.'; w['B17'].font = Font(bold=True, color=INK); w['B17'].alignment = Alignment(wrap_text=True)
    todo(w, 'B18:B20', 'General')
    for i in range(3): w.row_dimensions[18 + i].height = 34; w[f'B{18 + i}'].alignment = Alignment(wrap_text=True, vertical='top'); w[f'B{18 + i}'] = words[i] if words else None
    return b
total_ = lambda w, r, n: __import__('book').total(w, r, n)
m2 = lambda v: round(v, 2)
QS = [  # question, how, tolerance, kind, slips: [a wrong answer, what went wrong], course that helps
    ('How many lines in the sales list are a second copy of an invoice?', 'Count each invoice number down the list. The second time it appears, it is a copy.', .1, '', [], 'excel'),
    ('What is the total revenue for the six months? Leave the copies out and keep the credit notes in.', 'Units × price for each line, with 0 units for a copy.', 1.5, '', [(rev(rows), 'You counted the copied invoices. Take them out first.'), (rev(pos), 'You left out the credit notes. They reduce revenue, so they stay in.')], 'excel'),
    ('How much of that revenue comes from the North?', 'Some lines say “North ” with a space at the end. TRIM cleans them, then SUMIFS finds them all.', 1.5, '', [(rev([r for r in clean if r[2] == 'North']), 'Some lines are missing. Look for a space after the word North.'), (rev([r for r in rows if r[2].strip() == 'North']), 'You counted the copied invoices. Take them out first.')], 'excel'),
    ('What is the gross profit for the six months?', 'Revenue less units × unit cost. Look up the cost of each product.', 1.5, '', [(allgp, 'You counted the copied invoices. Take them out first.'), (gp(pos), 'You left out the credit notes. They reduce profit, so they stay in.')], 'excel'),
    ('What is the gross margin, in %? Give one decimal.', 'Gross profit ÷ revenue.', .06, '%', [(m2(gp(clean) / (total - gp(clean)) * 100), 'That is the markup on cost. Divide by revenue instead.'), (m2(sum(byp[p] / revp[p] for p in PROD) / 6 * 100), 'You averaged the six margins. Divide total profit by total revenue.')], 'foundations'),
    ('Which product earns the most gross profit?', 'Add up gross profit by product, then take the largest. It is not the product with the most revenue.', 0, 'pick', [(max(revp, key=revp.get), 'That one has the most revenue. Look at profit.')], 'ratios'),
    ('How far is June revenue from the budget for June? Use a minus sign if it is below.', 'June revenue less budget units × budget price for the six products.', 1.5, '', [(-(rev(june) - bud), 'The amount is right and the sign is wrong. Actual less budget.')], 'variance'),
    ('How much of that gap comes from price? Use a minus sign if price hurt.', 'For each product: June units × (actual price − budget price). In total, June revenue less June units at the budget price.', 1.5, '', [(-price, 'The amount is right and the sign is wrong.'), (rev(june) - bud - price, 'That is the part from volume and mix. Price is the rest.')], 'variance'),
    ('Forecast revenue for the full year. Assume that each month from July to December is 5% above the average of April, May and June.', 'Six months of actual revenue, plus 6 × the average of April to June × 1.05.', 3, '', [(total + q2 * 2, 'You left out the 5%.'), (6 * q2 / 3 * (1 + UP), 'That is July to December only. Add the first six months.'), (total + 6 * total / 6 * (1 + UP), 'You used the average of all six months. Use April to June.')], 'forecasting'),
    ('At the six-month gross margin, how much revenue does the company need each month to cover its fixed costs?', 'Fixed costs ÷ gross margin.', 60, '', [(FIXED, 'Those are the fixed costs. Divide them by the margin.')], 'costs')]
if __name__ == '__main__':
    k = lambda v: f'{abs(v):,.0f}'; gm = A[4]
    mm = lambda a, b: gp([r for r in clean if a <= r[1].month <= b]) / rev([r for r in clean if a <= r[1].month <= b])
    words = [f'Revenue for the half year was {k(total)} at a gross margin of {gm:.1%}, and June finished {k(A[6])} {"below" if A[6] < 0 else "above"} budget.',
             f'Discounts on backpacks and cabin cases explain {k(price)} of that gap, fewer units and a different mix explain the rest, and the margin fell from {mm(1, 4):.1%} in January to April to {mm(5, 6):.1%} in May and June.',
             f'I would ask who approved the discounts, and hold the list price on backpacks until we know, because backpacks earn more than any other product.']
    OUT.mkdir(parents=True, exist_ok=True); a, z = OUT / 'excel-test.xlsx', OUT / 'excel-test-answers.xlsx'; make(0).save(str(a)); make(1, words).save(str(z))
    v = load_workbook(z, data_only=True)
    for w in v:
        for row in w.iter_rows():
            for c in row: assert not (isinstance(c.value, str) and c.value.startswith(('#', 'Err:'))), (w.title, c.coordinate, c.value)
    assert v['Working']['A25'].value == 'OK'
    for i, x in enumerate(A): g = v['Questions'][f'C{5 + i}'].value; assert g == x if isinstance(x, str) else abs(g - x) < 1e-4, (i + 1, g, x)
    out = []
    for (q, how, tol, kind, slips, learn), x in zip(QS, A):
        s = x if kind == 'pick' else m2(x * 100) if kind == '%' else m2(x)
        for t, _ in slips: assert t != s if kind == 'pick' else abs(t - s) > 3 * tol, (q, t, s)
        out.append(dict(q=q, how=how, tol=tol, kind=kind, answer=s, slips=[[t if kind == 'pick' else m2(t), h] for t, h in slips], learn=learn))
    (HERE / 'test.json').write_text(json.dumps(dict(co=CO, lines=len(rows), products=list(PROD), words=words, questions=out), ensure_ascii=False, indent=1) + '\n')
    for o in out: print(o['answer'], o['slips'])
    print(*words, sep='\n'); print('June budget', bud, 'June', rev(june), 'GP half', gp(clean), 'fixed half', FIXED * 6, {p: (round(revp[p]), round(byp[p])) for p in PROD}, len(rows), sum(r[2] == 'North ' for r in rows), sum(r[4] < 0 for r in rows))
