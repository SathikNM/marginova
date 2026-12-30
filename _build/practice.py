"""Builds the Excel files for the newer practice projects and the build labs, and prints the numbers the pages must show.
Run: python3 _build/practice.py   (needs openpyxl and LibreOffice). Every company here is made up.
Each project gets a file to work in and an answer file with live formulas. Labs get one starter file."""
import sys, random, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE / 'recorded'))
from book import *
from openpyxl import load_workbook
P_, L_ = HERE.parent / 'downloads/projects', HERE.parent / 'downloads/labs'
A = {}  # the numbers, worked out here in Python and again by the formulas in the answer files
def check(path, tab, cells):
    w = load_workbook(path, data_only=True)[tab]
    for c, v in cells.items(): assert w[c].value is not None and abs(w[c].value - v) < .006, (path.name, c, w[c].value, v)
def bold(w, *cs):
    for c in cs: w[c].font = Font(bold=True, color=INK); w[c].fill = fill(PALE)

# ---------------------------------------------------------------- 1. products that lose money
def shop():
    rows = [('Linen cushion', 640, 24, 9.1, .06, 1150), ('Wool throw', 310, 58, 27.5, .08, 1900), ('Oak tray', 420, 32, 13.4, .04, 900), ('Glass vase', 380, 29, 11.8, .19, 2350), ('Candle set', 1250, 18, 5.6, .02, 2100),
            ('Wall clock', 260, 45, 21.0, .12, 1750), ('Table lamp', 340, 52, 26.4, .15, 2900), ('Bath mat', 510, 21, 8.9, .07, 980), ('Coat hook rail', 290, 26, 10.7, .05, 640), ('Floor rug', 150, 119, 71.0, .22, 3100),
            ('Storage basket', 730, 19, 8.2, .05, 1300), ('Photo frame', 880, 12, 4.3, .09, 2600), ('Plant pot', 960, 14, 5.1, .11, 2050), ('Serving bowl', 300, 34, 15.2, .10, 1100)]
    SH, FEE, RT = 5.2, .025, 6.4
    con = [round(u * r) for _, u, *_x, r, _a in rows]
    c = [u * (p - k - SH - p * FEE) - round(u * r) * (p - k + RT) - ad for _, u, p, k, r, ad in rows]
    def data(b):
        w = b.sheet('Products', 'Pebble & Pine: one month of sales', 'An online shop for the home. All figures are for November 2026, in one currency.', [22, 13, 13, 13, 15, 15], 'B5')
        head(w, 4, ['Product', 'Units sold', 'Selling price', 'Unit cost', 'Units returned', 'Advertising'])
        for i, (n, u, p, k, r, ad) in enumerate(rows): put(w, 5 + i, [n, u, p, k, con[i], ad]); w.cell(5 + i, 3).number_format = w.cell(5 + i, 4).number_format = D2; w.cell(5 + i, 6).number_format = N
        w = b.sheet('Costs', 'Costs that follow every order', 'Read these before you start.', [44, 14, 70])
        for i, x in enumerate([('Delivery, for each unit sold', SH, 'Paid once for every unit that leaves the warehouse'), ('Card fee, share of the selling price', FEE, 'Not given back when the customer returns the item'), ('Return delivery and handling, for each return', RT, 'Paid by the shop. The customer gets a full refund and the item goes back into stock')]):
            put(w, 4 + i, x)
        w['B4'].number_format = w['B6'].number_format = D2; w['B5'].number_format = P
    intro = [('The job', 'Find out what each product earns after delivery, card fees, returns and advertising.'), ('Hand in', 'A ranked table, one chart and three sentences that say what to do.')]
    b = Book('Which products lose money?', 'Practice project from Marginova. The company is made up.', intro); data(b); b.save(str(P_ / 'pebble-pine-products.xlsx'))
    b = Book('Which products lose money? Our answer', 'Open this after you finish your own.', [('Method', 'Sales less product cost, delivery, card fees, returns and advertising, one product at a time.')]); data(b)
    w = b.sheet('Answer', 'What each product earns', 'Contribution after every cost that follows the product.', [22, 14, 14, 14, 14, 14, 14, 16], 'B5'); head(w, 4, ['Product', 'Gross margin', 'Delivery', 'Card fees', 'Returns', 'Advertising', 'Contribution', 'Loses money?'])
    for i in range(14):
        r = 5 + i; q = f'Products!'
        put(w, r, [f'={q}A{r}', f'={q}B{r}*({q}C{r}-{q}D{r})', f'=-{q}B{r}*Costs!$B$4', f'=-{q}B{r}*{q}C{r}*Costs!$B$5', f'=-{q}E{r}*({q}C{r}-{q}D{r}+Costs!$B$6)', f'=-{q}F{r}', f'=SUM(B{r}:F{r})', f'=IF(G{r}<0,1,0)'], f=N)
    put(w, 19, ['Total'] + [f'=SUM({x}5:{x}18)' for x in 'BCDEFGH'], f=N); total(w, 19, 8)
    put(w, 21, ['Losses together', '=SUMIF(G5:G18,"<0")'], f=N); put(w, 22, ['Profit without them', '=G19-B21'], f=N); bold(w, 'A21', 'B21', 'A22', 'B22')
    f = P_ / 'pebble-pine-products-answer.xlsx'; b.save(str(f)); lose = [(rows[i][0], round(x)) for i, x in enumerate(c) if x < 0]
    check(f, 'Answer', {'G19': sum(c), 'H19': len(lose), 'B21': sum(x for x in c if x < 0)})
    gm = [u * (p - k) for _, u, p, k, *_ in rows]
    A['shop'] = dict(total=round(sum(c)), lose=lose, losses=round(sum(x for x in c if x < 0)), without=round(sum(x for x in c if x > 0)), best=max(zip(c, [r[0] for r in rows])), gm=round(sum(gm)), gmrank=sorted([(round(g), r[0]) for g, r in zip(gm, rows)], reverse=True)[:6])

# ---------------------------------------------------------------- 2. make or buy
def factory():
    v = dict(units=48000, mat=2.10, lab=1.35, var=.55, fix=72000, gone=24000, quote=4.60, fr=.15, hinge=30000)
    make = v['mat'] + v['lab'] + v['var'] + v['gone'] / v['units']; buy = v['quote'] + v['fr']; gap = (buy - make) * v['units']
    def data(b):
        w = b.sheet('Bracket', 'Northfold Fittings: the bracket', 'The workshop makes one part itself. A supplier offers to make it instead.', [48, 14, 74])
        for i, x in enumerate([('Brackets needed each year', v['units'], 'units'), ('Material', v['mat'], 'per unit'), ('Direct labour', v['lab'], 'per unit. The people are on hourly contracts, so the cost stops if the work stops'), ('Power and consumables', v['var'], 'per unit'), ('Fixed workshop cost charged to the bracket', v['fix'], 'a year, which is 1.50 per unit'), ('Of which: lease on the bracket machine', v['gone'], 'a year. The lease can end if the workshop stops making brackets'), ('Supplier price', v['quote'], 'per unit'), ('Freight from the supplier', v['fr'], 'per unit'), ('Profit from a hinge order the workshop could take', v['hinge'], 'a year, before fixed cost. There is only room for it if the bracket work stops')]):
            put(w, 4 + i, x); w.cell(4 + i, 2).number_format = D2 if isinstance(x[1], float) else N
    b = Book('Make it or buy it?', 'Practice project from Marginova. The company is made up.', [('The job', 'The cost sheet says 5.50 a bracket. A supplier quotes 4.60. The owner wants to sign today.'), ('Hand in', 'A one-page comparison, the supplier price at which you would change your mind, and your advice.')]); data(b); b.save(str(P_ / 'northfold-make-or-buy.xlsx'))
    b = Book('Make it or buy it? Our answer', 'Open this after you finish your own.', [('Method', 'Count only the costs that change with the decision.')]); data(b)
    w = b.sheet('Answer', 'Costs that change with the decision', 'A year, for all the brackets.', [54, 16, 16]); head(w, 4, ['', 'Make', 'Buy'])
    for i, x in enumerate([('Material', '=Bracket!B4*Bracket!B5', 0), ('Direct labour', '=Bracket!B4*Bracket!B6', 0), ('Power and consumables', '=Bracket!B4*Bracket!B7', 0), ('Machine lease', '=Bracket!B9', 0), ('Supplier and freight', 0, '=Bracket!B4*(Bracket!B10+Bracket!B11)')]): put(w, 5 + i, x, f=N)
    put(w, 10, ['Cost of brackets', '=SUM(B5:B9)', '=SUM(C5:C9)'], f=N); total(w, 10, 3); put(w, 11, ['Profit from the hinge order', 0, '=-Bracket!B12'], f=N); put(w, 12, ['Net cost', '=B10+B11', '=C10+C11'], f=N); total(w, 12, 3)
    put(w, 14, ['Buying costs more, before the hinge order', '=C10-B10'], f=N); put(w, 15, ['Buying saves, with the hinge order', '=B12-C12'], f=N)
    put(w, 16, ['Highest supplier price worth paying, no hinge order', '=B10/Bracket!B4-Bracket!B11'], f=D2); put(w, 17, ['Highest supplier price worth paying, with the hinge order', '=(B10+Bracket!B12)/Bracket!B4-Bracket!B11'], f=D2)
    f = P_ / 'northfold-make-or-buy-answer.xlsx'; b.save(str(f)); hi = make + v['hinge'] / v['units'] - v['fr']
    check(f, 'Answer', {'B14': gap, 'B15': v['hinge'] - gap, 'B16': make - v['fr'], 'B17': hi}); A['factory'] = dict(make=make, buy=buy, gap=gap, withhinge=v['hinge'] - gap, p1=make - v['fr'], p2=hi)

# ---------------------------------------------------------------- 3. payroll budget
def clinic():
    staff = [('Clinic manager', 62000, 1), ('Doctor', 118000, 1), ('Doctor', 112000, 1), ('Senior nurse', 54000, 1), ('Nurse', 43000, 1), ('Nurse', 43000, 5), ('Healthcare assistant', 29000, 1), ('Receptionist', 27000, 1), ('Receptionist', 27000, 9), ('Billing officer', 33000, 3)]
    ON, RISE, RM, AG = .14, .04, 7, 6200
    def cost(s, m0, rise=RM): return sum(s / 12 * (1 + (RISE if m >= rise else 0)) * (1 + ON) for m in range(m0, 13))
    pay = sum(cost(s, m) for _, s, m in staff); ag = 4 * AG; delay = pay - (sum(cost(s, m) for _, s, m in staff[:-1]) + cost(33000, 6)); late = pay - sum(cost(s, m, 10) for _, s, m in staff)
    def data(b):
        w = b.sheet('Staff', 'Larkfield Clinic: people in 2027', 'Yearly salary before employer costs. Start month 1 means the person already works here in January.', [26, 16, 14], 'B5'); head(w, 4, ['Role', 'Yearly salary', 'Start month'])
        for i, x in enumerate(staff): put(w, 5 + i, x); w.cell(5 + i, 2).number_format = N
        w = b.sheet('Rules', 'Rules for the budget', 'Agreed with the clinic manager.', [52, 14, 66])
        for i, x in enumerate([('Employer costs on top of salary', ON, 'tax, insurance and pension'), ('Pay rise', RISE, 'for everyone, from the month below'), ('Pay rise starts in month', RM, 'July'), ('Agency nurse, for each month before the second nurse starts', AG, 'a month. No employer costs on top')]): put(w, 4 + i, x)
        w['B4'].number_format = w['B5'].number_format = P; w['B7'].number_format = N
    b = Book('Budget the people in a clinic', 'Practice project from Marginova. The company is made up.', [('The job', 'Build the 2027 people budget by month, then test two ways to spend less.'), ('Hand in', 'A 12-month table, the yearly total, and a note on which saving you would choose.')]); data(b); b.save(str(P_ / 'larkfield-people-budget.xlsx'))
    b = Book('Budget the people in a clinic. Our answer', 'Open this after you finish your own.', [('Method', 'One row for each person and one column for each month. One formula fills the whole table.')]); data(b)
    w = b.sheet('Answer', 'People budget for 2027', 'Salary, pay rise and employer costs.', [26] + [11] * 13, 'B5'); head(w, 4, ['Role'] + list(range(1, 13)) + ['Year'])
    for i in range(10):
        r = 5 + i; put(w, r, [f'=Staff!A{r}'] + [f'=IF({L(c)}$4<Staff!$C{r},0,Staff!$B{r}/12*(1+IF({L(c)}$4>=Rules!$B$6,Rules!$B$5,0))*(1+Rules!$B$4))' for c in range(2, 14)] + [f'=SUM(B{r}:M{r})'], f=N)
    put(w, 15, ['Agency nurse'] + [f'=IF({L(c)}$4<Staff!$C$10,Rules!$B$7,0)' for c in range(2, 14)] + ['=SUM(B15:M15)'], f=N); put(w, 16, ['Total'] + [f'=SUM({L(c)}5:{L(c)}15)' for c in range(2, 15)], f=N); total(w, 16, 14)
    f = P_ / 'larkfield-people-budget-answer.xlsx'; b.save(str(f)); check(f, 'Answer', {'N16': pay + ag, 'N15': ag})
    A['clinic'] = dict(pay=round(pay), agency=ag, total=round(pay + ag), jan=round(sum(s / 12 * 1.14 for _, s, m in staff if m == 1) + AG), dec=round(sum(s / 12 * 1.14 * 1.04 for _, s, m in staff)), delayBilling3=round(delay), riseOct=round(late))

# ---------------------------------------------------------------- 4. late payers
def ledger():
    R = random.Random(41); today = dt.date(2026, 11, 30)
    cust = [('Aldon Builders', 38), ('Bright Homes', 4), ('Carver & Co', 0), ('Delta Fitouts', 71), ('Eastgate Schools', 22), ('Ferro Works', 9), ('Granite Trade', 0), ('Hollis Interiors', 95), ('Ivory Hotels', 47), ('Juniper Cafes', 12), ('Keystone Repairs', 0), ('Lowell Estates', 28), ('Marsh Joinery', 3), ('Nova Retail', 60), ('Orchard Living', 15)]
    inv = []
    for k in range(110):
        n, d = R.choice(cust); od = max(-29, round(R.gauss(d, 14))) if R.random() > .25 else R.randint(-29, -1); due = today - dt.timedelta(days=od); inv.append([3000 + k, n, due - dt.timedelta(days=30), due, round(R.choice([420, 860, 1500, 2400, 3900, 6800]) * R.uniform(.7, 1.3), 2)])
    inv.sort(key=lambda x: x[2]); [x.__setitem__(0, 3001 + i) for i, x in enumerate(inv)]; owed = sum(x[4] for x in inv); sales = 412500; od = lambda x: (today - x[3]).days
    late = [x for x in inv if od(x) > 0]; by = {}
    for x in late: by[x[1]] = by.get(x[1], 0) + x[4]
    top = sorted(by.items(), key=lambda z: -z[1]); b90 = sum(x[4] for x in inv if od(x) > 60)
    def data(b):
        w = b.sheet('Invoices', 'Copperline Supplies: open invoices', 'Every unpaid invoice on 30 November 2026. Terms are 30 days.', [12, 24, 16, 16, 14], 'A5'); head(w, 4, ['Invoice', 'Customer', 'Invoice date', 'Due date', 'Amount'])
        for i, x in enumerate(inv): put(w, 5 + i, x); w.cell(5 + i, 3).number_format = w.cell(5 + i, 4).number_format = DT; w.cell(5 + i, 5).number_format = D2
        w = b.sheet('Facts', 'Two facts you need', '', [44, 16]); put(w, 4, ['Today', today]); w['B4'].number_format = DT; put(w, 5, ['Sales on credit in the last 90 days', sales]); w['B5'].number_format = N
    b = Book('Who should we call first?', 'Practice project from Marginova. The company is made up.', [('The job', 'Sort 110 unpaid invoices by how late they are, and give the owner a call list for Monday.'), ('Hand in', 'An ageing table, the days sales outstanding, and five names in order with a reason for each.')]); data(b); b.save(str(P_ / 'copperline-open-invoices.xlsx'))
    b = Book('Who should we call first? Our answer', 'Open this after you finish your own.', [('Method', 'Days late is today less the due date. The table adds up each range, and the call list adds up the late money by customer.')]); data(b)
    n = 4 + len(inv); w = b.sheet('Answer', 'Ageing and call list', 'On 30 November 2026.', [30, 16, 12, 4, 24, 16, 14]); head(w, 4, ['How late', 'Amount', 'Share']); rng = f'Invoices!$D$5:$D${n}'; amt = f'Invoices!$E$5:$E${n}'
    bands = [('Not due yet', None, 0), ('1 to 30 days', 0, 30), ('31 to 60 days', 30, 60), ('Over 60 days', 60, None)]
    for i, (t, lo, hi) in enumerate(bands):
        c = [] if lo is None else [f'{rng},"<"&(Facts!$B$4-{lo})']; c += [] if hi is None else [f'{rng},">="&(Facts!$B$4-{hi})']; put(w, 5 + i, [t, f'=SUMIFS({amt},{",".join(c)})', f'=B{5+i}/B$9']); w.cell(5 + i, 2).number_format = N; w.cell(5 + i, 3).number_format = P
    put(w, 9, ['Total', '=SUM(B5:B8)', '=SUM(C5:C8)']); total(w, 9, 3); w['B9'].number_format = N; w['C9'].number_format = P; put(w, 11, ['Days sales outstanding', '=B9/Facts!B5*90']); w['B11'].number_format = '0.0'; bold(w, 'A11', 'B11')
    head(w, 4, ['Customer', 'Late money', 'Share of late'], 5)
    for i, (c, a) in enumerate(top): w.cell(5 + i, 5, c); w.cell(5 + i, 6, f'=SUMIFS({amt},Invoices!$B$5:$B${n},E{5+i},{rng},"<"&Facts!$B$4)').number_format = N; w.cell(5 + i, 7, f'=F{5+i}/SUM(B$6:B$8)').number_format = P
    f = P_ / 'copperline-open-invoices-answer.xlsx'; b.save(str(f)); check(f, 'Answer', {'B9': owed, 'B11': owed / sales * 90, 'B8': b90, 'F5': top[0][1]})
    A['ledger'] = dict(owed=round(owed), late=round(sum(by.values())), share=sum(by.values()) / owed, over60=round(b90), dso=owed / sales * 90, top=[(c, round(a)) for c, a in top[:5]], top3=sum(a for _, a in top[:3]) / sum(by.values()), n=len(late))

# ---------------------------------------------------------------- 5. two sites
def sites():
    R = .12; a, c = [-180000, 48000, 66000, 72000, 74000, 76000], [-340000, 70000, 112000, 128000, 134000, 140000]
    npv = lambda f: sum(x / (1 + R) ** i for i, x in enumerate(f))
    def irr(f):
        lo, hi = 0, 1
        for _ in range(80): m = (lo + hi) / 2; lo, hi = (m, hi) if sum(x / (1 + m) ** i for i, x in enumerate(f)) > 0 else (lo, m)
        return lo
    def pay(f):
        t = f[0]
        for i, x in enumerate(f[1:], 1):
            if t + x >= 0: return i - 1 - t / x
            t += x
    rows = [('Station Road', a), ('Market Square', c)]; low = [c[0]] + [x * .85 for x in c[1:]]
    def data(b):
        w = b.sheet('Sites', 'Tidewater Coffee: two sites, one budget', 'Cash the site is expected to bring in after its own costs. The first column is the money to open it.', [22] + [13] * 6); head(w, 4, ['Site', 'Opening cost', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'])
        for i, (n, f) in enumerate(rows): put(w, 5 + i, [n] + f, f=N)
        put(w, 8, ['Return we ask for', R]); w['B8'].number_format = P; put(w, 9, ['Money available', 350000], f=N); put(w, 10, ['Note: the lease on both sites ends after year 5, and the fittings have no value then.'])
    b = Book('Which site should open?', 'Practice project from Marginova. The company is made up.', [('The job', 'There is money for one new café. Two sites look good, and different measures pick different winners.'), ('Hand in', 'NPV, IRR and payback for both sites, one test of the weakest assumption, and your choice.')]); data(b); b.save(str(P_ / 'tidewater-two-sites.xlsx'))
    b = Book('Which site should open? Our answer', 'Open this after you finish your own.', [('Method', 'Discount each year at 12%. Year 0 is not discounted.')]); data(b); w = b.sheet('Answer', 'Two sites compared', 'The last column cuts the yearly cash of Market Square by 15%.', [26, 16, 16, 22]); head(w, 4, ['', 'Station Road', 'Market Square', 'Market Square, less 15%'])
    put(w, 5, ['NPV', '=Sites!B5+NPV(Sites!B8,Sites!C5:G5)', '=Sites!B6+NPV(Sites!B8,Sites!C6:G6)', '=Sites!B6+0.85*NPV(Sites!B8,Sites!C6:G6)'], f=N); put(w, 6, ['IRR', '=IRR(Sites!B5:G5)', '=IRR(Sites!B6:G6)'], f=P)
    put(w, 7, ['NPV for each 1 invested', '=-B5/Sites!B5', '=-C5/Sites!B6', '=-D5/Sites!B6'], f=D2); head(w, 9, ['Cash after each year', 'Station Road', 'Market Square'])
    for y in range(6): put(w, 10 + y, [f'Year {y}', f'=SUM(Sites!$B$5:{L(2+y)}5)'.replace(f':{L(2+y)}5', f':{L(2+y)}$5'), f'=SUM(Sites!$B$6:{L(2+y)}$6)'], f=N)
    put(w, 17, ['Payback in years', '=2+-B12/Sites!E5', '=3+-C13/Sites!F6'], f=D2); f = P_ / 'tidewater-two-sites-answer.xlsx'; b.save(str(f))
    fall = 1 + npv(c) / c[0] / 1 if 0 else npv(c) / (npv(c) - c[0]); A['sites'] = {n: dict(npv=round(npv(q)), irr=irr(q), pay=pay(q), pi=-npv(q) / q[0]) for n, q in rows + [('low', low)]}; A['sites']['fallToZeroB'] = fall; A['sites']['fallToEqualA'] = (npv(c) - npv(a)) / (npv(c) - c[0])
    print('pay', pay(a), pay(c)); check(f, 'Answer', {'B5': npv(a), 'C5': npv(c), 'B6': irr(a), 'C6': irr(c), 'B17': pay(a), 'C17': pay(c), 'D5': npv(low)})

# ================================================================ build labs
def lab_price():
    b = Book('Build a price and break-even tool', 'Starter file for a Marginova build lab. The company is made up.', [('What you build', 'A small tool that tells a coffee cart how many cups it must sell, and what a discount really costs.'), ('How', 'Follow the five steps on the lab page. Type your formulas in the cream cells.')])
    w = b.sheet('Tool', 'The Corner Cart', 'One month of trading.', [44, 14, 60]); head(w, 4, ['Inputs', '', 'What it means'])
    for i, x in enumerate([('Price of a cup', 4.5, 'What the customer pays'), ('Cost of a cup', 1.62, 'Beans, milk, cup and card fee'), ('Fixed costs a month', 5760, 'Pitch, wages and insurance'), ('Cups sold a month', 2600, 'Last month'), ('Discount to test', .1, 'Off the price'), ('Profit the owner wants', 3000, 'A month')]): put(w, 5 + i, x)
    w['B5'].number_format = w['B6'].number_format = D2; w['B7'].number_format = w['B8'].number_format = w['B10'].number_format = N; w['B9'].number_format = P; head(w, 12, ['Your tool', '', ''])
    for i, x in enumerate(['1. Contribution from one cup', '2. Cups to break even', '3. Profit this month', '4. Cups to break even with the discount', '5. Price needed for the profit the owner wants']): put(w, 13 + i, [x])
    todo(w, 'B13:B17', D2); b.save(str(L_ / 'price-and-break-even-starter.xlsx'))
    import math; k = 4.5 - 1.62; A['lab1'] = [k, 5760 / k, 2600 * k - 5760, math.ceil(5760 / (4.05 - 1.62)), (5760 + 3000) / 2600 + 1.62]

def lab_dupes():
    R = random.Random(17); sup = ['Acorn Print', 'Beacon Energy', 'Cobalt IT', 'Dunmore Freight', 'Elm Street Cleaning', 'Fairway Fleet', 'Grove Catering', 'Harbour Legal', 'Inkwell Stationery', 'Jasper Security', 'Kite Telecom', 'Larch Timber']
    out, start = [], dt.date(2026, 7, 1)
    def workday(d):
        while d.weekday() > 4: d += dt.timedelta(days=1)
        return d
    for i in range(372): s = R.choice(sup); out.append([workday(start + dt.timedelta(days=R.randint(0, 150))), s, f'{s[:2].upper()}-{4100 + i}', round(R.lognormvariate(6.4, .8), 2)])
    ex = R.sample(range(372), 14); near = R.sample([i for i in range(372) if i not in ex], 6)
    dup = [[workday(out[i][0] + dt.timedelta(days=R.randint(6, 30))), out[i][1], out[i][2], out[i][3]] for i in ex]; nd = [[workday(out[i][0] + dt.timedelta(days=R.randint(6, 30))), out[i][1], out[i][2].replace('-', ' ') if j % 2 else out[i][2].replace('-', ''), out[i][3]] for j, i in enumerate(near)]
    ghost = [[workday(start + dt.timedelta(days=30 * k + 12)), 'Kyte Telecom', f'KY-{880 + k}', 1940.0] for k in range(4)]; al = out + dup + nd + ghost; al.sort(key=lambda x: (x[0], x[1], x[2])); key = lambda x: (x[1], x[2].replace('-', '').replace(' ', ''), x[3])
    n1 = len(al) - len({(x[1], x[2], x[3]) for x in al}); n2 = len(al) - len({key(x) for x in al}); assert (n1, n2) == (14, 20), (n1, n2)
    b = Book('Find the payments made twice', 'Starter file for a Marginova build lab. The company and suppliers are made up.', [('What you build', 'A checker that finds duplicate payments and names the approved list does not have.'), ('How', 'Follow the five steps on the lab page. Add your columns to the right of the data.')])
    w = b.sheet('Payments', 'Payments from July to November 2026', f'{len(al)} payments.', [10, 14, 24, 16, 14, 18, 14, 14], 'A5'); head(w, 4, ['No.', 'Paid on', 'Supplier', 'Invoice', 'Amount', 'Clean invoice', 'Seen before', 'On the list'])
    for i, x in enumerate(al): put(w, 5 + i, [i + 1] + x); w.cell(5 + i, 2).number_format = DT; w.cell(5 + i, 5).number_format = D2
    todo(w, f'F5:H{4+len(al)}', 'General'); w = b.sheet('Suppliers', 'Approved suppliers', 'Checked by the finance manager.', [28]); head(w, 4, ['Supplier'])
    for i, s in enumerate(sup): put(w, 5 + i, [s])
    b.save(str(L_ / 'payments-to-check.xlsx')); A['lab2'] = dict(rows=len(al), total=round(sum(x[3] for x in al), 2), exact=n1, all=n2, back=round(sum(x[3] for x in dup + nd), 2), ghost=round(sum(x[3] for x in ghost)))

def lab_dash():
    R = random.Random(9); reg = {'North': 1.0, 'South': 1.35, 'East': .8, 'West': 1.1}; prod = {'Desk': (320, 208), 'Chair': (145, 84), 'Lamp': (58, 26), 'Shelf': (96, 61), 'Cabinet': (240, 171)}; season = [1, .95, 1.08, 1.02, 1.1, 1.15, .82, .9, 1.12, 1.2, 1.3, 1.05]
    rows = []
    for i in range(1200):
        m = R.choices(range(12), season)[0]; d = dt.date(2026, m + 1, R.randint(1, 28)); g = R.choices(list(reg), reg.values())[0]; p = R.choices(list(prod), [3, 5, 6, 4, 2])[0]; q = R.randint(1, 9); pr = round(prod[p][0] * R.choice([1, 1, 1, .95, .9]), 2); rows.append([d, g, p, q, pr, prod[p][1]])
    rows.sort(key=lambda x: x[0]); rv = lambda x: x[3] * x[4]; rev = sum(map(rv, rows)); gp = sum(x[3] * (x[4] - x[5]) for x in rows); mon = [sum(rv(x) for x in rows if x[0].month == m) for m in range(1, 13)]; f = lambda k: sorted(((round(sum(rv(x) for x in rows if x[k] == v)), v) for v in {x[k] for x in rows}), reverse=True)
    pm = {p: sum(x[3] * (x[4] - x[5]) for x in rows if x[2] == p) / sum(rv(x) for x in rows if x[2] == p) for p in prod}; mv = [mon[i] / mon[i - 1] - 1 for i in range(1, 12)]
    b = Book('Build a sales dashboard', 'Starter file for a Marginova build lab. The company is made up.', [('What you build', 'One page that shows sales, margin, regions and the month that needs a question.'), ('How', 'Follow the five steps on the lab page. Excel, Google Sheets, LibreOffice and Power BI all work.')])
    w = b.sheet('Sales', 'Oakline Furniture: every sale in 2026', '1,200 sales.', [14, 12, 14, 10, 14, 14], 'A5'); head(w, 4, ['Date', 'Region', 'Product', 'Units', 'Price', 'Unit cost'])
    for i, x in enumerate(rows): put(w, 5 + i, x); w.cell(5 + i, 1).number_format = DT; w.cell(5 + i, 5).number_format = w.cell(5 + i, 6).number_format = D2
    b.save(str(L_ / 'oakline-sales-2026.xlsx')); A['lab3'] = dict(rev=round(rev, 2), gm=gp / rev, reg=f(1), prod=f(2), pm=pm, months=[round(x) for x in mon], worst=(min(mv), mv.index(min(mv)) + 2))

def lab_ai():
    pl = [('Revenue', 412, 430), ('Cost of sales', 251, 249), ('Payroll', 88, 90), ('Marketing', 31, 24), ('Rent and admin', 27, 27)]; g = [pl[0][i] - pl[1][i] for i in (1, 2)]; e = [g[i] - sum(x[i + 1] for x in pl[2:]) for i in (0, 1)]
    b = Book('AI writes, you check', 'Starter file for a Marginova build lab. The company is made up.', [('What you build', 'A checked page of month-end comments, and a prompt you can use again next month.'), ('How', 'Follow the five steps on the lab page. Never paste real client data into a public AI tool.')])
    w = b.sheet('Month', 'Fernhill Bakery: November 2026', 'Thousands.', [26, 13, 13, 18]); head(w, 4, ['', 'Actual', 'Budget', 'Effect on profit'])
    for i, x in enumerate(pl): put(w, 5 + i, x, f=N)
    todo(w, 'D5:D9'); put(w, 11, ['Gross profit']); put(w, 12, ['EBITDA']); todo(w, 'B11:D12')
    w = b.sheet('Notes', 'Notes from the managers', 'Use these as the only source of reasons.', [110])
    for i, t in enumerate(['Sales: two hotel customers moved their Christmas orders from November to December. They are worth 20 of revenue.', 'Kitchen: butter cost more from the first week of November.', 'Marketing: the Christmas campaign started a month early. The yearly marketing budget has not changed.', 'Payroll: one baker left on 6 November and has not been replaced yet.']): w.cell(4 + i, 1, t)
    b.save(str(L_ / 'fernhill-november.xlsx')); A['lab4'] = dict(gp=g, ebitda=e, gm=[g[0] / 412, g[1] / 430])
for fn in (shop, factory, clinic, ledger, sites, lab_price, lab_dupes, lab_dash, lab_ai): fn()
import json; print(json.dumps(A, indent=1, default=str))
