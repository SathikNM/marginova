# Cash (6), costing and pricing (8)
from lib import *

# ------------------------------------------------ 12
p = Project('cash-statement', name='Profit is up. Where did the cash go?', cat='Cash flow', level='Intermediate', co='Osprey Bikes', pic=['hourglass', 'Where Did the Cash Go?'], learn='threestatement.html',
  brief='A bike maker reports its best profit ever. Cash fell in the same year. The bank manager wants a cash flow statement by Friday.',
  skills='Indirect cash flow statement, working capital',
  make=['A cash flow statement built from two balance sheets and one profit and loss', 'A proof that it explains the whole change in cash', 'Three lines for the bank on where the cash went'],
  steps=['Work out the change in every balance sheet line.', 'Start with profit after tax. Add back depreciation, because no cash leaves for it.', 'Take out the profit on the van sale. The full sale price belongs under investing.', 'More stock and more unpaid customer invoices use cash. More unpaid supplier invoices keep cash in.', 'Find what was paid for equipment: closing net value, less opening, plus depreciation, plus the net value of the van sold.', 'Work out the dividend from the movement in retained profit.', 'Add the three sections and compare with the change in the bank balance.'],
  traps=['Reading the change in equipment as the amount spent. Depreciation and the van sale also moved it.', 'Counting the van twice, once in profit and again in the sale price.'],
  check=['Operating cash flow is only {B14}, against a profit of {B6}', 'Stock and unpaid customer invoices together took {B27|a}', 'The company paid {B17|a} for equipment, not the {B28} that the balance sheet seems to show', 'Cash fell by {B24|a}, and the statement explains all of it'],
  ask=['What did the company pay for new equipment?', 'B26', 1])
bs = [('Cash', 142000, 57000), ('Customers owe us', 186000, 274000), ('Stock', 208000, 311000), ('Equipment, net of depreciation', 420000, 498000), ('We owe suppliers', 131000, 158000), ('Tax payable', 24000, 31000), ('Bank loan', 260000, 230000), ('Share capital', 100000, 100000), ('Retained profit', 441000, 621000)]
p.given('Balance sheet', 'Balance sheet at 31 December', 'Assets first, then what the company owes and the owners’ share.', ['Line', '2025', '2026'], bs, [34, 14, 14])
p.facts([('Profit after tax, 2026', 230000, ''), ('Depreciation, 2026', 72000, 'inside the profit figure'), ('Van sold: price received', 19000, ''), ('Van sold: net value in the books', 12000, 'so the profit on the sale was 7,000')])
w = p.work('Cash flow statement, 2026', 'Cash in is plus, cash out is minus.', [52, 16]); B = "'Balance sheet'!"
w.head(5, ['Operating', 'Amount']); L_ = [(6, 'Profit after tax', '=Facts!B4'), (7, 'Add back depreciation', '=Facts!B5'), (8, 'Take out the profit on the van', '=-(Facts!B6-Facts!B7)'), (9, 'Customers owe us', f'={B}B6-{B}C6'), (10, 'Stock', f'={B}B7-{B}C7'), (11, 'We owe suppliers', f'={B}C9-{B}B9'), (12, 'Tax payable', f'={B}C10-{B}B10'), (17, 'New equipment', '=-B26'), (18, 'Van sale', '=Facts!B6'), (21, 'Loan repaid', f'={B}C11-{B}B11'), (22, 'Dividend paid', f'=-({B}B13+Facts!B4-{B}C13)')]
for r, a, b in L_: w.put(r, [a, b])
w.put(14, ['Operating cash flow', '=SUM(B6:B12)'], bold=True); w.head(16, ['Investing', '']); w.head(20, ['Financing', '']); w.put(24, ['Change in cash', '=B14+B17+B18+B21+B22'], bold=True)
w.put(25, ['Does it match the bank balance?', K(f'=IF(B24="","",IF(ABS(B24-({B}C5-{B}B5))<0.5,"Yes","No, look again"))')]); w.put(26, ['Working: paid for equipment', f'={B}C8-{B}B8+Facts!B5+Facts!B7']); w.put(27, ['Working: stock and customers together', '=B9+B10']); w.put(28, ['Working: change in equipment on the balance sheet', f'={B}C8-{B}B8'])
p.expect(B24=-85000, B14=230000 + 72000 - 7000 - 88000 - 103000 + 27000 + 7000, B26=162000, B22=-50000)

# ------------------------------------------------ 13
p = Project('cash-cycle', name='Free the cash inside the business', cat='Working capital', level='Beginner', co='Hazel Kitchenware', pic=['leak', 'Free the|Trapped|Cash'], learn='cash.html',
  brief='A distributor grows every year and is always short of cash. The answer is not a bigger loan. It sits in stock and in unpaid invoices.',
  skills='DSO, DIO, DPO, cash conversion cycle',
  make=['Days of stock, customers and suppliers for three years', 'The cash conversion cycle for each year', 'How much cash returns if the days go back to 2024'],
  steps=['Customer days: what customers owe, divided by revenue, times 365.', 'Stock days: stock divided by cost of sales, times 365.', 'Supplier days: what you owe, divided by cost of sales, times 365.', 'Cash cycle: stock days plus customer days less supplier days.', 'For each of the three, put the 2024 days into the 2026 revenue or cost and compare with the 2026 balance.', 'Add up the cash and choose the part you would start with.'],
  traps=['Dividing stock by revenue. Stock is recorded at cost, so use cost of sales.', 'Blaming growth for everything. Growth raises the balances, but it does not raise the days.'],
  check=['The cash cycle went from {B9|1} days to {D9|1} days in two years', 'Going back to the 2024 days would free {B17}', 'Stock is the largest part, with {B14}', 'Paying suppliers earlier than in 2024 uses {B16}. Did you ask why anyone chose to do that?'],
  ask=['How much cash would the 2024 days free in total?', 'B17', 10])
cc = [('Revenue', 4200000, 5050000, 6100000), ('Cost of sales', 2730000, 3330000, 4080000), ('Customers owe us', 483000, 664000, 903000), ('Stock', 426000, 612000, 939000), ('We owe suppliers', 337000, 383000, 425000)]
p.given('Accounts', 'Three years of figures', 'Year-end balances.', ['Line', '2024', '2025', '2026'], cc, [26, 14, 14, 14])
w = p.work('Days and cash', 'Days first, then what they cost.', [44, 15, 15, 15]); w.head(5, ['Days', '2024', '2025', '2026'])
for r, n, a, b in [(6, 'Stock days', 8, 6), (7, 'Customer days', 7, 5), (8, 'Supplier days', 9, 6)]: w.put(r, [n] + [f'=Accounts!{c}{a}/Accounts!{c}{b}*365' for c in 'BCD'], '0.0')
w.put(9, ['Cash cycle'] + [f'={c}6+{c}7-{c}8' for c in 'BCD'], '0.0', bold=True)
w.head(13, ['Cash freed by going back to the 2024 days', 'Amount']); w.put(14, ['Stock', '=(D6-B6)/365*Accounts!D6']); w.put(15, ['Customers', '=(D7-B7)/365*Accounts!D5']); w.put(16, ['Suppliers', '=(B8-D8)/365*Accounts!D6']); w.put(17, ['Total', '=SUM(B14:B16)'], bold=True); w.chart('bar', 'Cash cycle in days', 'B5:D5', [], 'F4') if 0 else None
p.expect(B17=939000 - 426000 / 2730000 * 4080000 + 903000 - 483000 / 4200000 * 6100000 + 337000 / 2730000 * 4080000 - 425000, D9=365 * (939 / 4080 + 903 / 6100 - 425 / 4080), B14=939000 - 426000 / 2730 * 4080)

# ------------------------------------------------ 14
p = Project('loan-covenant', name='Will we break the bank’s rules?', cat='Cash flow', level='Advanced', co='Granite Peak Quarries', pic=['scale', 'Will We Break the Rules?'], learn='cash.html',
  brief='A quarry has a loan with two promises attached. Trading is slowing. The finance director wants to know which quarter breaks a promise, before the bank finds it.',
  skills='Loan schedules, covenants, headroom',
  make=['A loan schedule for eight quarters', 'Both covenant tests for every quarter, with headroom', 'The first quarter at risk, and what you would say to the bank'],
  steps=['Build the loan schedule: opening balance, interest on it, repayment, closing balance.', 'Add EBITDA for the last four quarters at each test date. The first tests need the 2026 quarters.', 'Leverage: net debt divided by EBITDA of the last four quarters. It must stay at or below the limit.', 'Debt service cover: EBITDA less tax and equipment spending for four quarters, divided by interest and repayments for the same four quarters. It must stay at or above the limit.', 'Mark each test as pass or fail.', 'For the weakest quarter, work out how much EBITDA is missing.'],
  traps=['Testing one quarter times four. The bank uses the last four quarters, so a bad quarter hurts for a full year.', 'Waiting for the breach. A bank listens better before it happens.'],
  check=['Leverage passes in every quarter. It peaks at {B26|X} times', 'Debt service cover first fails in quarter {B27}, at {B28|X} times', '{B29} of the eight tests fail', 'In the weakest quarter the company is short of {B30} of EBITDA. That is the figure to take to the bank'],
  ask=['What is the lowest debt service cover in the eight quarters?', 'B31', .011])
q14 = [('2026 Q1', 410000, 31000, 60000), ('2026 Q2', 455000, 36000, 50000), ('2026 Q3', 470000, 38000, 70000), ('2026 Q4', 390000, 28000, 45000), ('2027 Q1', 350000, 22000, 55000), ('2027 Q2', 395000, 27000, 60000), ('2027 Q3', 385000, 26000, 65000), ('2027 Q4', 300000, 16000, 50000), ('2028 Q1', 285000, 14000, 50000), ('2028 Q2', 370000, 24000, 45000), ('2028 Q3', 410000, 30000, 45000), ('2028 Q4', 360000, 25000, 45000)]
p.given('Quarters', 'EBITDA, tax and equipment spending', 'The four quarters of 2026 are actual. The rest is the forecast.', ['Quarter', 'EBITDA', 'Tax paid', 'Equipment'], q14, [14, 14, 14, 14])
p.facts([('Loan at 31 December 2026', 3600000, ''), ('Repayment each quarter', 225000, 'the same in every quarter of 2026'), ('Interest rate, a year', .076, 'a quarter of it each quarter, on the opening balance'), ('Interest paid in each quarter of 2026', 77000, 'use it for the tests that look back into 2026'), ('Cash held at every test date', 400000, 'keep it level to make the test simple'), ('Leverage limit', 2.0, 'net debt divided by EBITDA, or lower', X2), ('Debt service cover limit', 1.0, 'or higher', X2)])
w = p.work('Loan and covenants', 'Eight test dates, from 2027 Q1 to 2028 Q4.', [46] + [13] * 8, freeze='B5'); w.head(4, ['Line'] + [q[0] for q in q14[4:]])
for j in range(8):
    c, b, r = L(2 + j), L(1 + j), 9 + j
    prev = max(0, 3 - j); own = min(4, j + 1); rng = f'{L(2 + j - own + 1)}7:{c}7'
    col = [None, '=Facts!$B$4' if j == 0 else f'={b}9', f'={c}6*Facts!$B$6/4', '=Facts!$B$5', f'={c}6-{c}8', None, f'=SUM(Quarters!B{r-3}:B{r})', f'=({c}9-Facts!$B$8)/{c}11', f'=IF({c}12<=Facts!$B$9,"Pass","Fail")', None, f'={c}11-SUM(Quarters!C{r-3}:D{r})', f'=SUM({rng})+{prev}*Facts!$B$7+4*Facts!$B$5', f'={c}15/{c}16', f'=IF({c}17>=Facts!$B$10,"Pass","Fail")', f'=MAX(0,Facts!$B$10*{c}16-{c}15)']
    for i, v in enumerate(col):
        if v: w.put(5 + i, [v], X2 if 5 + i in (12, 17) else N, c=2 + j)
for r, n in {6: 'Opening loan', 7: 'Interest', 8: 'Repayment', 9: 'Closing loan', 11: 'EBITDA, last four quarters', 12: 'Leverage', 13: 'Leverage test', 15: 'EBITDA less tax and equipment, last four quarters', 16: 'Interest and repayments, last four quarters', 17: 'Debt service cover', 18: 'Cover test', 19: 'EBITDA missing'}.items(): w.put(r, [n])
w.head(25, ['Summary', 'Result']); w.put(26, ['Highest leverage', '=MAX(B12:I12)'], X2); w.put(27, ['First quarter that fails on cover', '=INDEX(B4:I4,MATCH("Fail",B18:I18,0))']); w.put(28, ['Cover in that quarter', '=INDEX(B17:I17,MATCH("Fail",B18:I18,0))'], X2); w.put(29, ['Cover tests failed', '=COUNTIF(B18:I18,"Fail")'], '0'); w.put(30, ['Most EBITDA missing in one test', '=MAX(B19:I19)']); w.put(31, ['Lowest cover', '=MIN(B17:I17)'], X2)
bal, intr = 3600000, [77000] * 4
for _ in range(8): intr.append(bal * .019); bal -= 225000
cov = [(sum(q14[k][1] - q14[k][2] - q14[k][3] for k in range(i - 3, i + 1))) / (sum(intr[i - 3:i + 1]) + 900000) for i in range(4, 12)]; lev = [(3600000 - 225000 * (i - 3) - 400000) / sum(q14[k][1] for k in range(i - 3, i + 1)) for i in range(4, 12)]
p.expect(B31=min(cov), B29=sum(c < 1 for c in cov), B26=max(lev), I9=1800000)

# ------------------------------------------------ 15
p = Project('early-discount', name='Take the discount or keep the cash?', cat='Working capital', level='Beginner', co='Bluebell Furnishings', pic=['tag', 'Pay Early or Wait?'], learn='cash.html',
  brief='Eight suppliers offer a small discount for paying early. The overdraft costs 11% a year. Someone has to decide, one supplier at a time.',
  skills='Trade credit, annual rates, working capital',
  make=['The yearly rate hidden in each discount', 'A yes or no for each supplier', 'What the right choices are worth in a year'],
  steps=['Work out how many days earlier you would pay.', 'The discount, divided by what is left to pay, is the return for those days.', 'Multiply by 365 and divide by the days. Now you can compare it with the overdraft.', 'Say yes if the yearly rate is above the overdraft rate.', 'Yearly gain: the discount on all purchases, less overdraft interest on the money you pay early.', 'Add the gains of the suppliers you said yes to.'],
  traps=['Comparing 2% with 11%. The 2% is for a few days and the 11% is for a year.', 'Taking every discount. Two of these cost more than they give.'],
  check=['The best offer, from {B17|s}, is worth {B18|P} a year', '{B19} of the eight offers are worth taking', 'The right choices gain {B20} a year', 'Taking all eight would gain {B21}, which is less'],
  ask=['How much do the right choices gain in a year?', 'B20', 5])
sp = [('Oakline Timber', 620000, .02, 10, 30), ('Foamtech', 340000, .015, 10, 45), ('Loom Fabrics', 410000, .005, 10, 60), ('Steelform', 280000, .01, 7, 30), ('Swift Freight', 150000, .0025, 7, 30), ('Packright', 90000, .03, 10, 60), ('Varnish & Co', 75000, .01, 14, 45), ('Castor Supply', 120000, .025, 15, 30)]
p.given('Suppliers', 'Discounts on offer', 'Pay by the early day to take the discount, or pay in full by the normal day.', ['Supplier', 'Purchases a year', 'Discount', 'Early day', 'Normal day'], sp, None, ['General', N, '0.00%', '0', '0'])
p.facts([('Overdraft rate, a year', .11, ''), ('Days in a year', 365, '')])
w = p.work('Which discounts are worth it?', 'One row for each supplier.', [30, 13, 15, 13, 17, 19, 15], freeze='B5'); w.head(4, ['Supplier', 'Days earlier', 'Yearly rate', 'Take it?', 'Discount a year', 'Overdraft cost a year', 'Gain a year'])
for i, x in enumerate(sp): r = 5 + i; w.put(r, [x[0], f'=Suppliers!E{r}-Suppliers!D{r}', f'=Suppliers!C{r}/(1-Suppliers!C{r})*Facts!$B$5/B{r}', f'=IF(C{r}>Facts!$B$4,"Yes","No")', f'=Suppliers!B{r}*Suppliers!C{r}', f'=Suppliers!B{r}*(1-Suppliers!C{r})*Facts!$B$4*B{r}/Facts!$B$5', f'=E{r}-F{r}'], ['General', '0', P, 'General', N, N, N])
w.head(16, ['Summary', 'Result']); w.put(17, ['Best offer', '=INDEX(A5:A12,MATCH(MAX(C5:C12),C5:C12,0))']); w.put(18, ['Its yearly rate', '=MAX(C5:C12)'], P); w.put(19, ['Offers worth taking', '=COUNTIF(D5:D12,"Yes")'], '0'); w.put(20, ['Gain from the right choices', '=SUMIF(D5:D12,"Yes",G5:G12)'], bold=True); w.put(21, ['Gain from taking all eight', '=SUM(G5:G12)'])
gn = [b * d - b * (1 - d) * .11 * (n - e) / 365 for _, b, d, e, n in sp]; p.expect(B20=sum(x for x in gn if x > 0), B21=sum(gn), B19=sum(x > 0 for x in gn))

# ------------------------------------------------ 16
p = Project('startup-runway', name='When must this startup raise money?', cat='Cash flow', level='Intermediate', co='Tidepool Health', pic=['runway', 'When to|Raise|Money'], learn='fundraise.html',
  brief='A startup divides cash by last month’s burn and sees a comfortable runway. Three hires are about to start. The founders want one date.',
  skills='Gross burn, net burn, runway, fundraising timing',
  make=['A 24-month cash forecast', 'The simple runway beside the forecast runway', 'The latest month to start raising'],
  steps=['Net burn for December: costs less gross profit from subscriptions. Simple runway is cash divided by that.', 'Grow monthly recurring revenue by the growth rate, month after month.', 'Gross profit is revenue times gross margin.', 'Costs: today’s level, plus each hire from the month they start.', 'Carry cash forward for 24 months and find the first month below the safety level.', 'Count back the months that a funding round takes.'],
  traps=['Using gross burn for runway. Revenue pays part of the costs.', 'Forgetting that the simple runway counts down to zero and ignores the safety level.', 'Starting to raise when cash runs out. By then the company takes whatever it is offered.'],
  check=['The simple runway is {B7|1} months', 'With the three hires, cash falls below the safety level in month {B9}', 'Fundraising must start by month {B10}', 'At 3% growth and not 5%, the answer is month {B11}, so the hires set the date and growth hardly moves it. Did you tell the founders that?'],
  ask=['In which month does cash first fall below the safety level?', 'B9', 0])
p.facts([('Cash at 31 December 2026', 1850000, ''), ('Monthly recurring revenue, December', 92000, ''), ('Growth each month', .05, ''), ('Gross margin', .78, ''), ('Running costs each month, today', 178000, 'people, tools, rent and marketing'), ('Hire 1: head of sales, from month', 2, ''), ('Hire 1: cost each month', 19000, 'with taxes'), ('Hire 2: two engineers, from month', 3, ''), ('Hire 2: cost each month', 38000, 'with taxes'), ('Hire 3: medical adviser, from month', 6, ''), ('Hire 3: cost each month', 9000, 'with taxes'), ('Safety level', 500000, 'the least cash the founders accept'), ('Months a funding round takes', 6, ''), ('Slow growth case', .03, 'each month')])
w = p.work('24 months of cash', 'Month 1 is January 2027.', [46, 15, 15, 15, 15, 3, 17, 17], freeze=None)
w.head(5, ['Summary', 'Result']); w.put(6, ['Net burn in December', '=Facts!B8-Facts!B5*Facts!B7']); w.put(7, ['Simple runway, months', '=Facts!B4/B6'], '0.0'); w.put(9, ['First month below the safety level', '=_xlfn.MINIFS(A15:A38,E15:E38,"<"&Facts!B15)'], '0', bold=True); w.put(10, ['Start raising by month', '=B9-Facts!B16'], '0'); w.put(11, ['First month below, slow growth', '=_xlfn.MINIFS(A15:A38,H15:H38,"<"&Facts!B15)'], '0')
w.head(14, ['Month', 'Recurring revenue', 'Gross profit', 'Costs', 'Closing cash', '', 'Revenue, slow growth', 'Cash, slow growth'])
for m in range(1, 25):
    r = 14 + m; o = lambda col, base: base if m == 1 else f'{col}{r-1}'
    w.put(r, [m, f"={o('B', 'Facts!$B$5')}*(1+Facts!$B$6)", f'=B{r}*Facts!$B$7', f'=Facts!$B$8+IF(A{r}>=Facts!$B$9,Facts!$B$10,0)+IF(A{r}>=Facts!$B$11,Facts!$B$12,0)+IF(A{r}>=Facts!$B$13,Facts!$B$14,0)', f"={o('E', 'Facts!$B$4')}+C{r}-D{r}", None, f"={o('G', 'Facts!$B$5')}*(1+Facts!$B$17)", f"={o('H', 'Facts!$B$4')}+G{r}*Facts!$B$7-D{r}"], ['0'] + [N] * 7)
w.chart('line', 'Closing cash', 'A15:A38', ['E14:E38', 'H14:H38'], 'J5')
def run(gr):
    c, r_, out = 1850000, 92000, []
    for m in range(1, 25): r_ *= 1 + gr; c += r_ * .78 - 178000 - 19000 * (m >= 2) - 38000 * (m >= 3) - 9000 * (m >= 6); out.append(c)
    return out
below = lambda x: next((i + 1 for i, c in enumerate(x) if c < 500000), 99); p.expect(B9=below(run(.05)), B11=below(run(.03)), E38=run(.05)[-1])

# ------------------------------------------------ 17
p = Project('currency-risk', name='What does a 10% currency move cost?', cat='Risk', level='Intermediate', co='Lantern Imports', pic=['umbrella', 'Currency|Risk, in|Numbers'], learn='cash.html',
  brief='An importer in Singapore buys in dollars, euros and pounds and also sells in euros. The board asks how much it loses if the Singapore dollar weakens by 10%.',
  skills='Net exposure, forward cover, sensitivity',
  make=['Net exposure in each currency for six months', 'The cost of a 10% move, before and after forward cover', 'A short note on where to buy more cover'],
  steps=['Add receipts and payments for each currency with SUMIFS. Payments are minus.', 'Net them. Euro receipts already cover part of the euro payments.', 'Turn each net figure into Singapore dollars at today’s rate.', 'A 10% weaker Singapore dollar makes each net payment 10% dearer.', 'Take the part covered by forward contracts out of the exposure and test again.', 'See which currency still carries most of the risk.'],
  traps=['Adding up payments and ignoring receipts in the same currency. You would pay for cover you do not need.', 'Looking at foreign amounts side by side. Convert them first.'],
  check=['Payments alone come to {B14|a} Singapore dollars. After receipts, the exposure is {D9|a}', 'A 10% move costs {E9|a} without cover', 'Today’s forward contracts cut that to {G9|a}', '{B15|s} carries most of the risk that is left'],
  ask=['What does a 10% move cost after the forward contracts?', 'B16', 50])
rn = random.Random(17); fl = []
for m in range(1, 7):
    fl += [(D(2027, m, 12), 'USD', 'Supplier payment', -rn.randrange(170, 240) * 1000), (D(2027, m, 20), 'EUR', 'Supplier payment', -rn.randrange(110, 150) * 1000), (D(2027, m, 26), 'EUR', 'Customer receipt', rn.randrange(90, 125) * 1000)]
    if m % 2 == 0: fl.append((D(2027, m, 15), 'GBP', 'Supplier payment', -rn.randrange(60, 85) * 1000))
p.given('Flows', 'Expected payments and receipts, January to June 2027', 'In foreign currency. Payments are minus.', ['Date', 'Currency', 'What', 'Amount'], fl, [14, 12, 22, 14])
p.given('Rates', 'Rates and cover', 'Singapore dollars for one unit. Illustrative rates for this exercise, not market rates.', ['Currency', 'Rate', 'Bought forward'], [('USD', 1.32, 600000), ('EUR', 1.45, 0), ('GBP', 1.70, 120000)], [14, 12, 18], ['General', D2, N])
w = p.work('Exposure and a 10% move', 'All results in Singapore dollars.', [36, 17, 17, 18, 18, 20, 20]); w.head(5, ['Currency', 'Payments', 'Receipts', 'Net, in SGD', 'Cost of a 10% move', 'Net after cover, in SGD', 'Cost after cover']); n = 4 + len(fl)
for i, c in enumerate(['USD', 'EUR', 'GBP']): r = 6 + i; w.put(r, [c] + [f'=SUMIFS(Flows!D$5:D${n},Flows!B$5:B${n},A{r},Flows!D$5:D${n},"{s}0")' for s in '<>'] + [f'=(B{r}+C{r})*Rates!B{5+i}', f'=D{r}*0.1', f'=(B{r}+C{r}+Rates!C{5+i})*Rates!B{5+i}', f'=F{r}*0.1'])
w.put(9, ['Total', None, None] + [f'=SUM({c}6:{c}8)' for c in 'DEFG'], bold=True)
w.head(13, ['Summary', 'Result']); w.put(14, ['Payments before receipts, in SGD', '=SUMPRODUCT(B6:B8,Rates!B5:B7)']); w.put(15, ['Most risk left in', '=INDEX(A6:A8,MATCH(MIN(F6:F8),F6:F8,0))']); w.put(16, ['Cost of a 10% move after cover', '=-G9'])
rr = {'USD': 1.32, 'EUR': 1.45, 'GBP': 1.7}; nx = sum(a * rr[c] for _, c, _, a in fl); p.expect(D9=nx, B16=-(nx + 600000 * 1.32 + 120000 * 1.7) * .1, B14=sum(a * rr[c] for _, c, _, a in fl if a < 0))

# ------------------------------------------------ 18
p = Project('cafe-breakeven', name='How many customers does this café need?', cat='Pricing', level='Beginner', co='Corner Lane Café', pic=['target', 'How Many Customers?'], learn='pricing-margin',
  brief='A café sells six things at six prices. The owner asks a simple question: how many people must walk in each day before the café makes money?',
  skills='Contribution, sales mix, break-even',
  make=['What an average item sold leaves after its own costs', 'Items and customers needed each day', 'The effect of selling more food with each coffee'],
  steps=['For each item, take ingredients, packaging and the card fee from the price.', 'Weight each result by the item’s share of sales. That gives the contribution of an average item.', 'Fixed costs divided by that figure gives the items to sell each month.', 'Divide by open days, then by items for each customer.', 'Compare with today’s customers. The distance is your margin of safety.', 'Change items per customer from 1.4 to 1.6 and see how far the target drops.'],
  traps=['Using a plain average of the six items. Coffee sells far more than sandwiches.', 'Counting staff as a cost of each cup. Two people stand there whether ten or a hundred customers come.'],
  check=['An average item leaves {B14|2}', 'Break-even is {B17|1} customers a day', 'The café has 165 a day, so it has a margin of safety of {B18|p}', 'With 1.6 items for each customer, break-even falls to {B19|1}'],
  ask=['How many customers a day does the café need to break even?', 'B17', .6])
mn = [('Coffee', 3.6, .55, .12, .46), ('Tea', 3.0, .25, .12, .14), ('Cake slice', 4.2, 1.45, .08, .15), ('Sandwich', 7.5, 3.1, .18, .12), ('Juice', 4.8, 1.9, .14, .06), ('Croissant', 3.1, 1.15, .06, .07)]
p.given('Menu', 'Prices, costs and share of sales', 'Costs are for one item.', ['Item', 'Price', 'Ingredients', 'Packaging', 'Share of items sold'], mn, [18, 12, 14, 14, 20], ['General', D2, D2, D2, '0%'])
p.facts([('Card fee, share of the price', .018, ''), ('Fixed costs each month', 13900, 'rent, two people on every shift, energy and insurance'), ('Open days each month', 26, ''), ('Items for each customer', 1.4, '', '0.0'), ('Customers a day now', 165, '')])
w = p.work('Break-even', 'From one item to one day.', [50, 16, 20]); w.head(5, ['Item', 'Contribution', 'Weighted by share'])
for i, x in enumerate(mn): w.put(6 + i, [x[0], f'=Menu!B{5+i}*(1-Facts!$B$4)-Menu!C{5+i}-Menu!D{5+i}', f'=B{6+i}*Menu!E{5+i}'], '0.000')
w.head(13, ['Result', '']); w.put(14, ['Contribution of an average item', '=SUM(C6:C11)'], D2, bold=True); w.put(15, ['Items to sell each month', '=Facts!B5/B14']); w.put(16, ['Items to sell each day', '=B15/Facts!B6'], '0.0'); w.put(17, ['Customers needed each day', '=B16/Facts!B7'], '0.0', bold=True); w.put(18, ['Margin of safety', '=1-B17/Facts!B8'], P); w.put(19, ['Customers needed at 1.6 items each', '=B16/1.6'], '0.0')
av = sum((a * .982 - b - c) * s for _, a, b, c, s in mn); p.expect(B14=av, B17=13900 / av / 26 / 1.4, B18=1 - 13900 / av / 26 / 1.4 / 165)

# ------------------------------------------------ 19
p = Project('activity-costing', name='The best seller that loses money', cat='Costing', level='Advanced', co='Redfern Lighting', pic=['factory', 'Which Lamp Really Pays?'], learn='costs.html',
  brief='A lamp maker spreads factory overhead by labour hours. On that basis every lamp makes money. The factory manager doubts it, because the small batches cause most of the work.',
  skills='Activity-based costing, overhead drivers',
  make=['Unit cost of three lamps by the old method', 'Unit cost by activity', 'What you would change first: price, batch size or product'],
  steps=['Old method: total overhead divided by total labour hours, then charged by the hours in each lamp.', 'Activity method: divide each cost pool by its own driver to get a rate.', 'Charge each lamp for the driver units it uses.', 'Divide by units made and add material and labour.', 'Compare profit per unit under both methods.', 'Check that both methods charge the same total overhead.'],
  traps=['Expecting the total to change. Activity costing moves cost between products and does not create or remove any.', 'Raising the price at once. A larger batch may solve the problem without touching the customer.'],
  check=['Both methods share out the same {B12}', 'The old method shows the Designer lamp earning {D20|2} a unit. By activity it loses {D31|2a}', 'The Classic lamp earns {B31|2} and not {B20|2}, so it paid for the other lamps', 'Setups cost {B24} each. Doubling the Designer batch size would save {B33|2} a unit'],
  ask=['What does the Designer lamp earn per unit by activity? Use a minus sign for a loss', 'D31', .02])
p.given('Lamps', 'Three lamps, one year', 'Costs and prices are per unit.', ['Line', 'Classic', 'Studio', 'Designer'], [('Units made', 24000, 9000, 1800), ('Price', 46.0, 78.0, 139.0), ('Material', 14.5, 26.0, 48.0), ('Labour cost', 8.0, 12.0, 20.0), ('Labour hours for each unit', .4, .6, 1.0), ('Setups in the year', 60, 90, 180), ('Purchase orders', 120, 160, 220), ('Machine hours', 7200, 3600, 1200), ('Quality checks', 240, 270, 450)], [30, 13, 13, 13], ['General', D2, D2, D2])
p.given('Overhead', 'Factory overhead, one year', 'Each pool has a driver.', ['Pool', 'Cost', 'Driver'], [('Machine setups', 165000, 'Setups in the year'), ('Buying', 90000, 'Purchase orders'), ('Machines', 144000, 'Machine hours'), ('Quality', 72000, 'Quality checks')], [22, 14, 26])
w = p.work('Two ways to share the same overhead', 'Old method first, then by activity.', [42, 14, 14, 14]); w.head(10, ['Old method', 'Classic', 'Studio', 'Designer'])
w.put(12, ['Total overhead', '=SUM(Overhead!B5:B8)']); w.put(13, ['Total labour hours', '=SUMPRODUCT(Lamps!B5:D5,Lamps!B9:D9)']); w.put(14, ['Overhead rate for each hour', '=B12/B13'], D2)
def r19(r, n, f, fm=D2, **k): w.put(r, [n] + [f.replace('#', c) for c in 'BCD'], fm, **k)
r19(17, 'Material and labour', '=Lamps!#7+Lamps!#8'); r19(18, 'Overhead', '=Lamps!#9*$B$14'); r19(20, 'Profit per unit, old method', '=Lamps!#6-#17-#18', bold=True)
w.head(22, ['By activity', 'Classic', 'Studio', 'Designer']); w.head(23, ['Rates', 'Rate', '', ''])
for i, (n, r) in enumerate([('One setup', 10), ('One purchase order', 11), ('One machine hour', 12), ('One quality check', 13)]): w.put(24 + i, [n, f'=Overhead!B{5+i}/SUM(Lamps!B{r}:D{r})'], D2)
r19(29, 'Overhead for the product', '=Lamps!#10*$B$24+Lamps!#11*$B$25+Lamps!#12*$B$26+Lamps!#13*$B$27', N); r19(30, 'Overhead per unit', '=#29/Lamps!#5'); r19(31, 'Profit per unit, by activity', '=Lamps!#6-#17-#30', bold=True)
w.put(33, ['Designer: saving per unit if batches double', '=Lamps!D10/2*B24/Lamps!D5'], D2); w.put(34, ['Overhead shared out by activity', '=SUM(B29:D29)'])
rt19 = 471000 / (24000 * .4 + 9000 * .6 + 1800); de = 180 * 500 + 220 * 180 + 1200 * 12 + 450 * 75; p.expect(D20=139 - 68 - rt19, D31=139 - 68 - de / 1800, B34=471000, B24=500)

# ------------------------------------------------ 20
p = Project('job-profit', name='Which jobs made money?', cat='Costing', level='Intermediate', co='Kestrel Joinery', pic=['toolbox', 'Which Jobs Made Money?'], learn='costs.html',
  brief='A joinery firm quoted 12 kitchens and won them all. The year was busy, but the bank account does not show it. The timesheets know why.',
  skills='Job costing, SUMIFS, quoting',
  make=['Quoted and actual hours for each job, from 144 timesheet lines', 'Profit for each job', 'The hours to add to the next quote'],
  steps=['Add the hours for each job from the timesheets with SUMIFS.', 'Cost the hours at the workshop rate. Add material and fitting.', 'Take the cost from the quoted price to get profit.', 'Compare actual hours with quoted hours. Work out the overrun.', 'Group the jobs by type and look for a pattern.', 'Suggest a rule for the next quote.'],
  traps=['Looking only at the total. Good jobs hide the bad ones.', 'Adding the same allowance to every quote. Only one type of job overruns.'],
  check=['The 12 jobs earned {G17}, against {B21} in the quotes', '{B22} jobs lost money', 'Curved kitchens took {B24|P} more hours than quoted, and straight ones {B25|P}', 'So the fix is in the quotes for curved kitchens. Did you find that, or only the total?'],
  ask=['How much did the 12 jobs earn in total?', 'G17', 5])
rn = random.Random(20); jb = [('J01', 'Straight', 14800, 118, 5200), ('J02', 'Curved', 21900, 176, 7400), ('J03', 'Straight', 12600, 98, 4300), ('J04', 'Curved', 19800, 158, 6900), ('J05', 'Straight', 16900, 132, 6100), ('J06', 'Straight', 13900, 110, 4800), ('J07', 'Curved', 24600, 194, 8600), ('J08', 'Straight', 15700, 122, 5600), ('J09', 'Curved', 18900, 150, 6500), ('J10', 'Straight', 17300, 136, 6200), ('J11', 'Curved', 22700, 180, 7900), ('J12', 'Straight', 14200, 112, 4900)]
ex = [1.02, 1.55, .97, 1.52, 1.06, 1.01, 1.60, 1.04, 1.45, .98, 1.66, 1.05]; ts = []; act20 = {}
for (j, t, q, h, m), e_ in zip(jb, ex):
    left = round(h * e_ * 2); parts = [rn.uniform(.6, 1.4) for _ in range(12)]; hs = [round(left * x / sum(parts)) / 2 for x in parts]; hs[-1] = left / 2 - sum(hs[:-1]); act20[j] = left / 2
    st = D(2026, 1, 5) + dt.timedelta(days=28 * int(j[1:]) - 28); ts += [(st + dt.timedelta(days=2 * k), rn.choice(['Ana', 'Ben', 'Chidi', 'Dewi']), j, x) for k, x in enumerate(hs)]
ts.sort(key=lambda x: (x[0], x[2]))
p.given('Quotes', 'The 12 jobs', 'Price and quoted hours are from the signed quotes. Material is what was really bought.', ['Job', 'Type', 'Price', 'Quoted hours', 'Material'], jb, [10, 14, 13, 14, 13]); p.given('Timesheets', 'Hours worked', '144 lines from the workshop.', ['Date', 'Who', 'Job', 'Hours'], ts, [14, 12, 10, 10], ['General', 'General', 'General', '0.0'])
p.facts([('Workshop cost of one hour', 52, 'wages, taxes, machines and space'), ('Fitting, for each job', 900, 'paid to a fitter')])
w = p.work('Profit by job', 'One row for each job.', [44, 13, 13, 13, 13, 13, 13, 13], freeze='B5'); w.head(4, ['Job', 'Type', 'Actual hours', 'Overrun', 'Cost', 'Quoted profit', 'Actual profit', 'Lost money?']); n = 4 + len(ts)
for i, x in enumerate(jb): r = 5 + i; w.put(r, [x[0], K(f'=Quotes!B{r}'), f'=SUMIFS(Timesheets!D$5:D${n},Timesheets!C$5:C${n},A{r})', f'=C{r}/Quotes!D{r}-1', f'=C{r}*Facts!$B$4+Quotes!E{r}+Facts!$B$5', f'=Quotes!C{r}-Quotes!D{r}*Facts!$B$4-Quotes!E{r}-Facts!$B$5', f'=Quotes!C{r}-E{r}', f'=IF(G{r}<0,1,0)'], ['General', 'General', '0.0', P, N, N, N, '0'])
w.put(17, ['Total', None, '=SUM(C5:C16)', '=C17/SUM(Quotes!D5:D16)-1', '=SUM(E5:E16)', '=SUM(F5:F16)', '=SUM(G5:G16)', '=SUM(H5:H16)'], ['General', 'General', '0.0', P, N, N, N, '0'], bold=True)
w.head(20, ['Summary', 'Result']); w.put(21, ['Profit in the quotes', '=F17']); w.put(22, ['Jobs that lost money', '=H17'], '0'); w.put(24, ['Extra hours, curved kitchens', '=SUMIF(B5:B16,"Curved",C5:C16)/SUMIF(Quotes!B5:B16,"Curved",Quotes!D5:D16)-1'], P); w.put(25, ['Extra hours, straight kitchens', '=SUMIF(B5:B16,"Straight",C5:C16)/SUMIF(Quotes!B5:B16,"Straight",Quotes!D5:D16)-1'], P)
p.expect(G17=sum(x[2] - act20[x[0]] * 52 - x[4] - 900 for x in jb), C17=sum(act20.values()), B22=sum(x[2] - act20[x[0]] * 52 - x[4] - 900 < 0 for x in jb))

# ------------------------------------------------ 21
p = Project('price-rise', name='Can we raise the price by 6%?', cat='Pricing', level='Beginner', co='Alder Soap Company', pic=['tag', 'Raise the Price by 6%?'], learn='pricing-margin',
  brief='Costs are up and the owner wants to raise five prices by 6%. The sales manager says customers will leave. How many can leave before it hurts?',
  skills='Break-even volume change, contribution',
  make=['The share of units each product can lose', 'Profit if the sales manager is right', 'The products where you would raise the price'],
  steps=['Contribution per unit today: price less variable cost.', 'Contribution after the rise: new price less the same cost.', 'Break-even loss: the price rise divided by the new contribution.', 'Compare it with the loss that the sales manager expects.', 'Work out the change in yearly profit for each product.', 'Raise the price only where the expected loss is smaller than the break-even loss.'],
  traps=['Judging by revenue. Revenue can fall while profit rises.', 'Using one answer for all products. Thin margins and thick margins behave in opposite ways.'],
  check=['{A5|s} can lose {E5|p} of its units before profit falls. {A8|s} can lose only {E8|p}', 'Raising all five prices changes profit by {G10}', 'Raising only the right ones adds {B14}', 'We would leave {B15|s} alone. Is that your answer too?'],
  ask=['How much profit do the right price rises add in a year?', 'B14', 5])
so = [('Dish soap refill', 42000, 5.0, 3.9, .08), ('Hand soap', 65000, 4.2, 2.1, .06), ('Laundry liquid', 38000, 9.5, 6.4, .10), ('Gift set', 9000, 24.0, 9.6, .22), ('Hotel mini bars', 210000, .60, .41, .15)]
p.given('Products', 'Prices, costs and the sales manager’s view', 'Expected loss is the share of units the sales manager thinks you would lose after a 6% rise.', ['Product', 'Units a year', 'Price', 'Variable cost', 'Expected loss'], so, [22, 15, 12, 15, 15], ['General', N, D2, D2, P]); p.facts([('Price rise to test', .06, 'on every product')])
w = p.work('How much volume can each product lose?', 'One row for each product.', [36, 17, 17, 17, 17, 14, 18], freeze='B5'); w.head(4, ['Product', 'Contribution now', 'New price', 'Contribution after', 'Break-even loss', 'Raise it?', 'Change in profit'])
for i, x in enumerate(so): r = 5 + i; w.put(r, [x[0], f'=Products!C{r}-Products!D{r}', f'=Products!C{r}*(1+Facts!$B$4)', f'=C{r}-Products!D{r}', f'=(C{r}-Products!C{r})/D{r}', f'=IF(E{r}>Products!E{r},"Yes","No")', f'=Products!B{r}*((1-Products!E{r})*D{r}-B{r})'], ['General', '0.000', '0.000', '0.000', P, 'General', N])
w.put(10, ['All five', None, None, None, None, None, '=SUM(G5:G9)'], bold=True); w.head(13, ['Summary', 'Result']); w.put(14, ['Raise only where it pays', '=SUMIF(F5:F9,"Yes",G5:G9)']); w.put(15, ['Product to leave alone', '=INDEX(A5:A9,MATCH("No",F5:F9,0))']); w.put(16, ['Number of products to leave alone', '=COUNTIF(F5:F9,"No")'], '0')
cg = [u * ((1 - l) * (q * 1.06 - c) - (q - c)) for _, u, q, c, l in so]; p.expect(G10=sum(cg), B14=sum(x for x in cg if x > 0))

# ------------------------------------------------ 22
p = Project('customer-cost', name='Which customers cost more than they pay?', cat='Profit', level='Intermediate', co='Bramley Office Supplies', pic=['magnet', 'Which|Customers|Pay?'], learn='costs.html',
  brief='The largest customer gets the best price, daily deliveries and most of the support team’s time. The owner calls it the best customer in the book.',
  skills='Cost to serve, ranking, cumulative profit',
  make=['Profit for each of 14 customers after the cost to serve them', 'A ranked table with a running total', 'One action for each customer that loses money'],
  steps=['Gross profit: revenue times the customer’s margin.', 'Cost to serve: orders, deliveries, support hours and returns, each times its rate.', 'Take one from the other.', 'Rank the customers with LARGE and bring the names with INDEX and MATCH.', 'Add a running total. Its highest point is what you would earn without the loss-makers.', 'For each customer below zero, choose: fewer deliveries, a minimum order, a fee or a new price.'],
  traps=['Ending the relationship first. Change the way you serve the customer, then the price, and only then think about leaving.', 'Judging a customer by gross margin. The cost to serve is where they differ.'],
  check=['All 14 customers together earn {G19}', '{B41} customers lose money, {B42|a} in total', 'The largest customer, {B43|s}, brings {B44|P} of revenue and loses {B45|a}', 'Half as many deliveries to that customer would save {B46}. Is that enough to make it profitable?'],
  ask=['How much profit do all 14 customers bring together?', 'G19', 5])
cu = [('Aster Council', 612000, .11, 980, 1460, 640, 140), ('Beacon Schools', 284000, .25, 310, 240, 96, 22), ('Copper Law', 96000, .34, 88, 70, 20, 4), ('Dover Clinics', 178000, .28, 260, 220, 85, 15), ('Elm Design', 41000, .36, 190, 185, 44, 21), ('Flint Hotels', 233000, .24, 280, 262, 70, 30), ('Grove College', 325000, .23, 290, 205, 80, 18), ('Hazel Bank', 148000, .31, 120, 96, 28, 5), ('Iris Media', 38000, .33, 210, 240, 61, 26), ('Jasper Build', 87000, .29, 150, 140, 35, 12), ('Kite Travel', 52000, .32, 75, 60, 18, 6), ('Laurel Homes', 119000, .27, 170, 150, 42, 9), ('Maple Labs', 204000, .30, 140, 110, 33, 6), ('Nova Gyms', 73000, .21, 240, 300, 74, 25)]
p.given('Customers', '14 customers, 2026', 'From the order system and the support desk.', ['Customer', 'Revenue', 'Gross margin', 'Orders', 'Deliveries', 'Support hours', 'Returns'], cu, None, ['General', N, P, N, N, N, N]); p.facts([('Handling one order', 9, ''), ('One delivery', 38, ''), ('One support hour', 31, ''), ('One return', 45, '')])
w = p.work('Profit after cost to serve', 'The table first, then the ranking.', [44, 14, 14, 14, 14, 14, 14], freeze=None); w.head(4, ['Customer', 'Gross profit', 'Orders', 'Deliveries', 'Support', 'Returns', 'Profit'])
for i, x in enumerate(cu): r = 5 + i; w.put(r, [x[0], f'=Customers!B{r}*Customers!C{r}', f'=-Customers!D{r}*Facts!$B$4', f'=-Customers!E{r}*Facts!$B$5', f'=-Customers!F{r}*Facts!$B$6', f'=-Customers!G{r}*Facts!$B$7', f'=SUM(B{r}:F{r})'])
w.put(19, ['Total'] + [f'=SUM({c}5:{c}18)' for c in 'BCDEFG'], bold=True); w.head(22, ['Ranked: customer', 'Profit', 'Running total'])
for i in range(14): r = 23 + i; w.put(r, [f'=INDEX($A$5:$A$18,MATCH(B{r},$G$5:$G$18,0))', f'=LARGE($G$5:$G$18,{i+1})', f'=B{r}' if i == 0 else f'=C{r-1}+B{r}'])
w.head(40, ['Summary', 'Result']); w.put(41, ['Customers that lose money', '=COUNTIF(G5:G18,"<0")'], '0'); w.put(42, ['Their losses together', '=SUMIF(G5:G18,"<0")']); w.put(43, ['Largest customer', '=INDEX(A5:A18,MATCH(MAX(Customers!B5:B18),Customers!B5:B18,0))']); w.put(44, ['Its share of revenue', '=MAX(Customers!B5:B18)/SUM(Customers!B5:B18)'], P); w.put(45, ['Its profit', '=INDEX(G5:G18,MATCH(B43,A5:A18,0))']); w.put(46, ['Saving from half as many deliveries to it', '=-INDEX(D5:D18,MATCH(B43,A5:A18,0))/2']); w.chart('line', 'Running total of profit, best customer first', 'A23:A36', ['C22:C36'], 'E22')
pf = [r * m - o * 9 - d * 38 - h * 31 - t * 45 for _, r, m, o, d, h, t in cu]; p.expect(G19=sum(pf), B42=sum(x for x in pf if x < 0), B45=pf[0], C36=sum(pf))

# ------------------------------------------------ 23
p = Project('scarce-hours', name='One machine, five products', cat='Costing', level='Intermediate', co='Foxglove Ceramics', pic=['gears', 'One Machine, Five|Products'], learn='costs.html',
  brief='Demand is higher than the kiln can handle. The sales team pushes the product with the highest margin. That is the wrong product to push.',
  skills='Limiting factor, contribution per hour',
  make=['The five products ranked by what they earn in one kiln hour', 'A production plan that uses every hour', 'The most you would pay for one extra hour'],
  steps=['Work out the hours needed to meet all demand and compare with the hours you have.', 'Contribution per unit: price less variable cost.', 'Divide by kiln hours per unit. That is what one hour earns.', 'Rank by that figure. Fill the plan from the top until the hours run out.', 'Work out total contribution. Then make a second plan in order of contribution per unit.', 'The last product in the plan shows what one more hour is worth.'],
  traps=['Ranking by margin per unit. The big vase earns the most each and blocks the kiln the longest.', 'Forgetting fixed costs do not change the ranking. They are the same in every plan.'],
  check=['Meeting all demand needs {B6} hours, and there are only {B7}', '{B12|s} earns the most in one hour, {B13|2}', 'The best plan earns {H26}. Ranking by unit margin earns {H36}, so the wrong order costs {B39}', 'One more hour is worth {B40|2}. Would you pay overtime for it?'],
  ask=['What contribution does the best plan earn?', 'H26', 5])
kl = [('Mug', 14.0, 5.6, .05, 14000), ('Plate', 18.0, 8.4, .08, 9000), ('Large vase', 95.0, 38.0, .75, 1200), ('Serving bowl', 42.0, 17.0, .20, 3500), ('Tile set', 60.0, 27.0, .30, 2600)]
p.given('Products', 'Prices, costs, kiln time and demand', 'Kiln time is in hours for each unit.', ['Product', 'Price', 'Variable cost', 'Kiln hours', 'Demand'], kl, [18, 12, 14, 13, 12], ['General', D2, D2, D2, N]); p.facts([('Kiln hours in the year', 2600, '')])
w = p.work('The best use of the kiln', 'Rank first, then fill the hours.', [40, 16, 16, 16, 14, 14, 14, 16]); w.head(5, ['Hours', 'Result']); w.put(6, ['Hours needed for all demand', '=SUMPRODUCT(Products!D5:D9,Products!E5:E9)']); w.put(7, ['Hours available', '=Facts!B4']); w.put(12, ['Best product for one hour', '=INDEX(A15:A19,MATCH(1,D15:D19,0))']); w.put(13, ['What it earns in one hour', '=MAX(C15:C19)'], D2)
w.head(14, ['Product', 'Contribution each', 'Contribution an hour', 'Rank by hour', 'Rank by unit'])
for i, x in enumerate(kl): r = 15 + i; s = 5 + i; w.put(r, [x[0], f'=Products!B{s}-Products!C{s}', f'=B{r}/Products!D{s}', f'=RANK(C{r},C$15:C$19)', f'=RANK(B{r},B$15:B$19)'], ['General', D2, D2, '0', '0'])
def plan(top, rank, name):
    w.head(top, [name, 'Demand', 'Hours each', 'Hours left before', 'Units made', 'Hours used', 'Contribution each', 'Contribution'])
    for i in range(5): r = top + 1 + i; ix = lambda rng: f'INDEX({rng},MATCH({i+1},${rank}$15:${rank}$19,0))'; w.put(r, ['=' + ix('$A$15:$A$19'), '=' + ix('Products!$E$5:$E$9'), '=' + ix('Products!$D$5:$D$9'), '=$B$7' if i == 0 else f'=D{r-1}-F{r-1}', f'=MIN(B{r},D{r}/C{r})', f'=E{r}*C{r}', '=' + ix('$B$15:$B$19'), f'=E{r}*G{r}'], ['General', N, D2, N, N, N, D2, N])
    w.put(top + 6, ['Total', None, None, None, None, f'=SUM(F{top+1}:F{top+5})', None, f'=SUM(H{top+1}:H{top+5})'], bold=True)
plan(20, 'D', 'Plan 1: by contribution an hour'); plan(30, 'E', 'Plan 2: by contribution each'); w.put(39, ['Cost of the wrong order', '=H26-H36']); w.put(40, ['Worth of one more hour', '=INDEX(C15:C19,MATCH(COUNTIF(E21:E25,">0"),D15:D19,0))'], D2)
def fillp(key):
    h, t = 2600, 0
    for _, a, b, k_, d in sorted(kl, key=key): u = min(d, h / k_); h -= u * k_; t += u * (a - b)
    return t
p.expect(H26=fillp(lambda x: -(x[1] - x[2]) / x[3]), H36=fillp(lambda x: -(x[1] - x[2])), F26=2600)

# ------------------------------------------------ 24
p = Project('price-waterfall', name='Where does the list price go?', cat='Pricing', level='Advanced', co='Northbeam Lighting Supply', pic=['funnel', 'Where the|List|Price Goes'], learn='revenue.html',
  brief='The price list says one thing and the bank account says another. Between them sit discounts, bonuses, free freight and slow payment, and nobody has added them up.',
  skills='Price waterfall, pocket price, discount control',
  make=['A waterfall from list price to pocket price', 'Pocket price as a share of list for ten customers', 'The gain from one rule: nobody below 70%'],
  steps=['For each customer, take each reduction from list sales, one at a time.', 'Slow payment has a cost too: invoiced sales times the interest rate times days to pay, divided by 365.', 'What is left is pocket sales. Divide it by list sales.', 'Add up the customers to draw the waterfall.', 'Compare size with pocket price. Do the big customers really get the big discounts?', 'Work out the gain if every customer below 70% moves up to 70%.'],
  traps=['Stopping at the invoice. The year-end bonus and the freight never appear on it.', 'Assuming that volume explains the discounts. Check it customer by customer.'],
  check=['Only {I16|p} of list sales reaches the pocket', 'Reductions that never appear on the invoice take {B22|p} of list sales', '{B23|s} has the lowest pocket price, {B24|p}, and it is one of the smallest customers', 'Lifting everyone to 70% adds {B25} a year'],
  ask=['What would the 70% rule add in a year?', 'B25', 5])
wf = [('Alder Electric', 1240000, .18, .02, .03, 31000, 45), ('Birch Hotels', 860000, .20, .03, .02, 28000, 60), ('Cedar Shops', 645000, .15, .05, .02, 19000, 50), ('Dune Build', 520000, .16, .00, .03, 24000, 75), ('Ember Stores', 410000, .22, .04, .03, 17500, 60), ('Fjord Homes', 335000, .14, .02, .00, 11000, 30), ('Gale Offices', 240000, .24, .05, .04, 14500, 90), ('Heath Schools', 185000, .12, .00, .00, 8200, 30), ('Isle Cafés', 128000, .28, .06, .03, 12400, 95), ('Juno Studio', 92000, .10, .02, .00, 4100, 35)]
p.given('Customers', 'Ten customers, 2026', 'Discount and promotion are on the invoice. The bonus is paid at the end of the year, on list sales.', ['Customer', 'Sales at list price', 'Discount', 'Promotion', 'Year-end bonus', 'Freight we paid', 'Days to pay'], wf, None, ['General', N, P, P, P, N, '0']); p.facts([('Interest rate, a year', .10, ''), ('Lowest pocket price allowed', .70, 'of the list price', '0%')])
w = p.work('From list price to pocket price', 'One row for each customer.', [42, 15, 13, 13, 14, 13, 13, 15, 13], freeze='B5'); w.head(4, ['Customer', 'List sales', 'Discount', 'Promotion', 'Bonus', 'Freight', 'Slow payment', 'Pocket sales', 'Pocket / list'])
for i, x in enumerate(wf): r = 5 + i; q = 'Customers!'; w.put(r, [x[0], f'={q}B{r}', f'=-B{r}*{q}C{r}', f'=-B{r}*{q}D{r}', f'=-B{r}*{q}E{r}', f'=-{q}F{r}', f'=-SUM(B{r}:D{r})*Facts!$B$4*{q}G{r}/365', f'=SUM(B{r}:G{r})', f'=H{r}/B{r}'], ['General'] + [N] * 7 + [P])
w.put(16, ['Total'] + [f'=SUM({c}5:{c}14)' for c in 'BCDEFGH'] + ['=H16/B16'], ['General'] + [N] * 7 + [P], bold=True)
w.head(21, ['Summary', 'Result']); w.put(22, ['Taken after the invoice, share of list', '=-SUM(E16:G16)/B16'], P); w.put(23, ['Lowest pocket price', '=INDEX(A5:A14,MATCH(MIN(I5:I14),I5:I14,0))']); w.put(24, ['Its pocket price', '=MIN(I5:I14)'], P); w.put(25, ['Gain from the 70% rule', '=SUMPRODUCT((I5:I14<Facts!B5)*(Facts!B5*B5:B14-H5:H14))'])
pk = [(b, b * (1 - d - q_ - e_) - f_ - b * (1 - d - q_) * .1 * g_ / 365) for _, b, d, q_, e_, f_, g_ in wf]; p.expect(H16=sum(x for _, x in pk), B25=sum(max(0, .7 * b - x) for b, x in pk))

# ------------------------------------------------ 25
p = Project('standard-cost', name='The table that cost too much', cat='Costing', level='Advanced', co='Rowan Tables', pic=['blocks', 'The Table That Cost Too Much'], learn='costs.html',
  brief='The factory made 2,150 tables in November for more than the standard cost. The buyer blames the workshop and the workshop blames the buyer. Both have a point.',
  skills='Standard costing, price and usage variances',
  make=['Six variances, each with a plus or a minus', 'A bridge from standard cost to actual cost', 'Who should explain what, in three lines'],
  steps=['Work out standard cost for the tables really made, not for the plan.', 'Material price: the difference in price times the wood bought.', 'Material usage: the difference in quantity times the standard price.', 'Labour rate and labour hours work in the same way.', 'Do the same for energy and glue: spending and hours.', 'Add the six. They must equal the whole gap.', 'Look for a link. Cheap wood can cause extra waste and extra hours.'],
  traps=['Comparing with the budget for 2,000 tables. The factory made 2,150.', 'Congratulating the buyer before you read the usage and the hours.'],
  check=['Standard cost for 2,150 tables is {B8}. The actual cost is {C8}, so the overspend is {D8|a}', 'The cheaper wood saved {B12}', 'Extra wood cost {B13|a} and extra hours {B15|a}', 'If the cheap wood caused both, the “saving” really cost {B20|a}. Did you connect the three figures?'],
  ask=['What is the material usage variance? Use a minus sign if it adds cost', 'B13', 5])
p.given('Standard', 'Standard for one table', 'Set at the start of the year.', ['Cost', 'Quantity', 'Unit', 'Price'], [('Wood', 6.5, 'board metres', 7.8), ('Labour', 2.4, 'hours', 21.0), ('Energy and glue', 2.4, 'labour hours', 3.5)], [20, 12, 18, 12], ['General', D2, 'General', D2])
p.given('Actual', 'What November really used', 'All of the wood bought was used. The plan was 2,000 tables.', ['Cost', 'Quantity', 'Unit', 'Total paid'], [('Wood', 15480, 'board metres', 111456), ('Labour', 5720, 'hours', 121264), ('Energy and glue', 5720, 'labour hours', 20878)], [20, 12, 18, 14]); p.facts([('Tables made', 2150, '')])
w = p.work('Variances', 'Plus saves money, minus costs money.', [42, 16, 16, 16]); w.head(4, ['Cost', 'Standard cost', 'Actual cost', 'Difference'])
for i, n in enumerate(['Wood', 'Labour', 'Energy and glue']): r = 5 + i; w.put(r, [n, f'=Facts!$B$4*Standard!B{r}*Standard!D{r}', f'=Actual!D{r}', f'=B{r}-C{r}'])
w.put(8, ['Total', '=SUM(B5:B7)', '=SUM(C5:C7)', '=SUM(D5:D7)'], bold=True); w.head(11, ['Variance', 'Amount'])
for i, (n1, n2) in enumerate([('Wood: price', 'Wood: usage'), ('Labour: rate', 'Labour: hours'), ('Energy and glue: spending', 'Energy and glue: hours')]): s = 5 + i; w.put(12 + 2 * i, [n1, f'=Actual!B{s}*Standard!D{s}-Actual!D{s}']); w.put(13 + 2 * i, [n2, f'=(Facts!$B$4*Standard!B{s}-Actual!B{s})*Standard!D{s}'])
w.put(18, ['Total', '=SUM(B12:B17)'], bold=True); w.put(19, ['Does it tie?', K('=IF(B18="","",IF(ABS(B18-D8)<0.5,"Yes","No, look again"))')]); w.put(20, ['Cheap wood: price saving less usage and hours', '=B12+B13+B15+B17'])
p.expect(B12=15480 * 7.8 - 111456, B13=(2150 * 6.5 - 15480) * 7.8, B18=2150 * (50.7 + 50.4 + 8.4) - 253598, B14=5720 * 21 - 121264)
