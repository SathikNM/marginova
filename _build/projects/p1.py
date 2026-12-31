# Reports and variances (6), budgets and forecasts (5)
from lib import *
M12 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

# ------------------------------------------------ 1
p = Project('trial-balance', name='Turn a trial balance into a report', cat='Reporting', level='Beginner', co='Brightwell Printing', pic=['clipboard', 'Trial Balance to Report'], learn='monthly-report',
  brief='The bookkeeper sends 29 accounts in code order. The owner wants eight lines, the budget beside them and one sentence on what happened in November.',
  skills='SUMIFS, report design, variance signs',
  make=['A profit and loss report for November, with budget and effect on profit', 'A proof that the report ties to the trial balance', 'One sentence for the owner'],
  steps=['Check that total debits equal total credits. If they do not, stop there.', 'Open the Map sheet. It says which account codes belong to each report line.', 'Fill the Actual column with SUMIFS on the code range. Income has credit balances, so credits less debits gives a positive figure for income.', 'For cost lines, use debits less credits, so that a cost is positive too.', 'Work out the effect on profit. More income helps, more cost hurts.', 'Prove it: your profit must equal all credits less all debits on accounts 4000 to 7999.'],
  traps=['Adding up income by name and missing the credit notes. They sit in account 4090 as a debit and reduce revenue.', 'Showing every variance as actual less budget. A reader then has to work out whether plus is good or bad.'],
  check=['The trial balance has {Working!B4} on each side', 'Revenue is {C10} after credit notes of 4,200, which is {E10|a} below budget', 'Profit before tax is {C20} against a budget of {D20}, so it is {E20|a} short', 'Revenue explains {E10|a} of the gap and cost of sales another {E11|a}. The other lines together moved profit by only {B24|a}'],
  ask=['What is the profit before tax for November?', 'C20', 1])
acc = [(1000, 'Bank', 64300), (1100, 'Customers owe us', 158700), (1200, 'Paper stock', 39800), (1300, 'Paid in advance', 5200), (1500, 'Printing equipment', 336000), (1510, 'Depreciation to date', -142000), (2000, 'We owe suppliers', -88400), (2100, 'Taxes payable', -21500), (2200, 'Bank loan', -190000), (3000, 'Share capital', -50000), (3100, 'Retained profit', 0),
  (4000, 'Print sales', -182400), (4010, 'Design services', -26300), (4090, 'Credit notes to customers', 4200), (5000, 'Paper and ink', 71500), (5010, 'Printing done by others', 18900), (5020, 'Delivery to customers', 6400), (6000, 'Salaries', 48200), (6010, 'Employer taxes', 6300), (6100, 'Rent', 12000), (6110, 'Electricity', 3900), (6120, 'Insurance', 1450), (6200, 'Advertising', 5200), (6210, 'Website', 800), (6300, 'Accounting fees', 2100), (6310, 'Software', 1750), (6320, 'Bank charges', 340), (7000, 'Depreciation', 5600), (7100, 'Loan interest', 1900)]
bal = -sum(a[2] for a in acc); acc = [(a, b, bal if a == 3100 else c) for a, b, c in acc]
p.given('Trial balance', 'Trial balance at 30 November 2026', 'One month of income and costs, with the closing balances.', ['Code', 'Account', 'Debit', 'Credit'], [(a, b, c if c > 0 else None, -c if c < 0 else None) for a, b, c in acc], [10, 34, 15, 15], ['0', 'General', N, N])
mp = [('Revenue', 4000, 4999, 210000), ('Cost of sales', 5000, 5999, 93500), ('Payroll', 6000, 6099, 54500), ('Rent and premises', 6100, 6199, 17200), ('Marketing', 6200, 6299, 6500), ('Admin', 6300, 6399, 4100), ('Depreciation', 7000, 7099, 5600), ('Loan interest', 7100, 7199, 1900)]
p.given('Map', 'Which codes go on which line', 'Codes from and to, and the November budget.', ['Report line', 'From code', 'To code', 'Budget'], mp, [24, 13, 13, 14], ['General', '0', '0', N])
w = p.work('Profit and loss, November 2026', 'Check the trial balance first, then fill the report.', [34, 15, 15, 15, 18])
e = 4 + len(acc); TB = "'Trial balance'!"
w.put(4, ['Total debits', f'=SUM({TB}C5:C{e})']); w.put(5, ['Total credits', f'=SUM({TB}D5:D{e})']); w.put(6, ['Difference, must be zero', '=B4-B5'])
w.head(9, ['Line', '', 'Actual', 'Budget', 'Effect on profit'])
rows = {10: 0, 11: 1, 13: 2, 14: 3, 15: 4, 16: 5, 18: 6, 19: 7}
for r, i in rows.items():
    s = f'SUMIFS({TB}{{0}}5:{{0}}{e},{TB}A5:A{e},">="&Map!B{5+i},{TB}A5:A{e},"<="&Map!C{5+i})'; dr, cr = s.replace('{0}', 'C'), s.replace('{0}', 'D')
    w.put(r, [mp[i][0], None, f'={cr}-{dr}' if i == 0 else f'={dr}-{cr}', f'=Map!D{5+i}', f'=C{r}-D{r}' if i == 0 else f'=D{r}-C{r}'])
w.put(12, ['Gross profit', None, '=C10-C11', '=D10-D11', '=C12-D12'], bold=True); w.put(17, ['Profit before depreciation and interest', None, '=C12-SUM(C13:C16)', '=D12-SUM(D13:D16)', '=C17-D17'], bold=True); w.put(20, ['Profit before tax', None, '=C17-C18-C19', '=D17-D18-D19', '=C20-D20'], bold=True)
w.put(22, ['Profit straight from the trial balance', f'=SUMIFS({TB}D5:D{e},{TB}A5:A{e},">=4000")-SUMIFS({TB}C5:C{e},{TB}A5:A{e},">=4000")']); w.put(23, ['Does it tie?', K('=IF(C20="","",IF(ABS(C20-B22)<0.5,"Yes","No, look again"))')]); w.put(24, ['Effect of all other cost lines', '=E20-E10-E11'])
pr = -sum(c for a, _, c in acc if a >= 4000); p.expect(C20=pr, E20=pr - (210000 - 93500 - 54500 - 17200 - 6500 - 4100 - 5600 - 1900), B6=0, C10=204500)

# ------------------------------------------------ 2
p = Project('price-volume-mix', name='Sales went up. Why did profit fall?', cat='Variance analysis', level='Advanced', co='Harbour Coffee Roasters', pic=['tagbox', 'Sales Up.|Profit|Down?'], learn='revenue.html',
  brief='A coffee roaster sold more bags than last year and raised its prices. Gross profit still fell. The founder thinks the figures must be wrong.',
  skills='Price, volume, mix and cost analysis',
  make=['A bridge from 2025 to 2026 gross profit: volume, mix, price and cost', 'The product that hurt the mix most', 'Three sentences for the founder'],
  steps=['Work out gross profit per bag for each product in both years.', 'Find the average gross profit per bag for 2025, over all bags.', 'Volume: extra bags in total, times that 2025 average.', 'Mix: for each product, actual bags less the bags it would have at last year’s share, times how far its 2025 profit per bag is above or below the average.', 'Price: 2026 bags times the change in price. Cost: 2026 bags times the change in cost, with a minus sign.', 'Add the four effects. They must equal the change in gross profit exactly.'],
  traps=['Calling the whole volume effect good news. The extra bags were the cheap ones.', 'Mixing years in the price step. Use 2026 bags for price and cost, and 2025 profit for volume and mix.'],
  check=['Units sold rose {B24|p}, yet gross profit fell from {H13} to {I13}', 'Volume added {B17} and price added {B19}', 'Mix took away {B18|a} and higher bean costs took away {B20|a}', 'The product that hurt the mix most: {B25|s}. Office blend 5 kg now earns {C11|2} a bag, half of last year. Did you suggest pricing it again?'],
  ask=['What is the mix effect? Use a minus sign if it reduces profit', 'B18', 5])
pr_ = [('House espresso 1 kg', 9200, 8300, 21, 21.8, 11.2, 12.4), ('House filter 1 kg', 6100, 5900, 20, 20.7, 10.9, 12.0), ('Single origin 250 g', 11800, 9900, 9.5, 9.9, 3.8, 4.1), ('Decaf 1 kg', 2400, 2350, 23, 23.8, 13.1, 14.3), ('Gift box', 3100, 2500, 34, 35, 15.5, 16.2), ('Cold brew can', 14500, 17800, 3.2, 3.2, 1.9, 2.1), ('Office blend 5 kg', 1900, 5200, 72, 72, 63, 67.5), ('Pods, box of 50', 5200, 7100, 17, 17, 11.9, 12.8)]
p.given('Sales', 'Bags sold, prices and costs', 'One row for each product. Price and cost are per unit.', ['Product', 'Units 2025', 'Units 2026', 'Price 2025', 'Price 2026', 'Cost 2025', 'Cost 2026'], pr_, None, ['General', N, N, D2, D2, D2, D2])
w = p.work('From 2025 to 2026 gross profit', 'One row for each product, then the bridge.', [30] + [14] * 8, freeze='B5')
w.head(4, ['Product', 'Profit per unit 2025', 'Profit per unit 2026', 'Mix', 'Price', 'Cost', '', 'Gross profit 2025', 'Gross profit 2026'])
for i, x in enumerate(pr_):
    r = 5 + i; s = f'Sales!{{}}{r}'
    w.put(r, [x[0], f'=Sales!D{r}-Sales!F{r}', f'=Sales!E{r}-Sales!G{r}', f'=(Sales!C{r}-SUM(Sales!C$5:C$12)*Sales!B{r}/SUM(Sales!B$5:B$12))*(B{r}-$H$13/SUM(Sales!B$5:B$12))', f'=Sales!C{r}*(Sales!E{r}-Sales!D{r})', f'=-Sales!C{r}*(Sales!G{r}-Sales!F{r})', None, f'=Sales!B{r}*B{r}', f'=Sales!C{r}*C{r}'], ['General', D2, D2, N, N, N, N, N, N])
w.put(13, ['Total', None, None] + [f'=SUM({c}5:{c}12)' for c in 'DEF'] + [None] + [f'=SUM({c}5:{c}12)' for c in 'HI'], bold=True)
w.head(15, ['Bridge', 'Amount']); w.put(16, ['Gross profit 2025', '=H13'], bold=True); w.put(17, ['Volume', '=(SUM(Sales!C5:C12)-SUM(Sales!B5:B12))*H13/SUM(Sales!B5:B12)']); w.put(18, ['Mix', '=D13']); w.put(19, ['Price', '=E13']); w.put(20, ['Cost', '=F13']); w.put(21, ['Gross profit 2026', '=SUM(B16:B20)'], bold=True)
w.put(22, ['Does it tie to the products?', K('=IF(B21="","",IF(ABS(B21-I13)<0.5,"Yes","No, look again"))')]); w.put(24, ['Growth in units', '=SUM(Sales!C5:C12)/SUM(Sales!B5:B12)-1'], P); w.put(25, ['Product that hurt the mix most', '=INDEX(A5:A12,MATCH(MIN(D5:D12),D5:D12,0))']); w.chart('bar', 'Effect on gross profit', 'A17:A20', ['B16:B20'], 'D15')
U0, U1 = sum(x[1] for x in pr_), sum(x[2] for x in pr_); G0 = sum(x[1] * (x[3] - x[5]) for x in pr_); G1 = sum(x[2] * (x[4] - x[6]) for x in pr_); at0 = sum(x[2] * (x[3] - x[5]) for x in pr_)
p.expect(B21=G1, B17=(U1 / U0 - 1) * G0, B18=at0 - G0 * U1 / U0, B19=sum(x[2] * (x[4] - x[3]) for x in pr_))

# ------------------------------------------------ 3
p = Project('flexible-budget', name='Did the kitchen really overspend?', cat='Variance analysis', level='Intermediate', co='Saffron Catering', pic=['levers', 'Flex the Budget'], learn='variance.html',
  brief='A caterer budgeted 4,000 meals and served 4,600. The report shows every cost over budget, and the head chef has been asked to explain.',
  skills='Flexible budgets, spending and volume variances',
  make=['A budget reworked for 4,600 meals', 'Each gap split into volume and spending', 'A fair message for the head chef'],
  steps=['For each line, note what is paid per meal and what is fixed.', 'Rebuild the budget for the meals really served: rate times 4,600, plus the fixed part.', 'Volume effect: flexed budget less original budget.', 'Spending effect: actual less flexed budget.', 'Give every figure the sign of its effect on profit.', 'Look only at the spending effects to decide who needs to explain what.'],
  traps=['Flexing the rent. It does not change when you serve more meals.', 'Praising the sales team for the whole revenue gain. Look at the price per meal.'],
  check=['The old report says food is {B25|a} over budget. For 4,600 meals it is {F7|a} under', 'Kitchen labour is the real problem: {F8|a} more than 4,600 meals should cost', 'Serving 600 extra meals should have added {E13|a} to profit', 'Lower prices and extra spending took back {F13|a}, so profit is {D13} against a budget of {B13}'],
  ask=['What profit should 4,600 meals have made at budget rates?', 'C13', 1])
ln = [('Revenue', 28, 0, 124200), ('Food', 9.5, 0, 42550), ('Kitchen labour', 6.2, 0, 31280), ('Delivery vans', .4, 1500, 3610), ('Rent', 0, 6000, 6000), ('Admin', 0, 4500, 5100)]
p.given('Budget', 'How the budget was built', 'Each line has a rate per meal, a fixed amount, or both.', ['Line', 'Per meal', 'Fixed', 'Actual spent'], ln, [22, 13, 13, 15], ['General', D2, N, N])
p.facts([('Meals in the budget', 4000, ''), ('Meals served', 4600, 'A new school contract started in the second week')])
w = p.work('Budget, flexed budget and actual', 'Effects are shown as their effect on profit: plus is good.', [30, 15, 17, 15, 17, 17], freeze='B5'); w.head(4, ['Line', 'Original budget', 'Flexed budget', 'Actual', 'Volume effect', 'Spending effect'])
R = {6: 5, 7: 6, 8: 7, 9: 8, 10: 9, 11: 10}
for r, b in R.items():
    s = 1 if r == 6 else -1; w.put(r, [ln[b - 5][0], f'=Budget!B{b}*Facts!$B$4+Budget!C{b}', f'=Budget!B{b}*Facts!$B$5+Budget!C{b}', f'=Budget!D{b}', f'=C{r}-B{r}' if s > 0 else f'=B{r}-C{r}', f'=D{r}-C{r}' if s > 0 else f'=C{r}-D{r}'])
w.put(12, ['Total costs'] + [f'=SUM({c}7:{c}11)' for c in 'BCDEF']); w.put(13, ['Profit', '=B6-B12', '=C6-C12', '=D6-D12', '=E6+E12', '=F6+F12'], bold=True)
w.put(15, ['Original profit + volume + spending', '=B13+E13+F13']); w.put(16, ['Does it equal actual profit?', K('=IF(D13="","",IF(ABS(B15-D13)<0.5,"Yes","No, look again"))')]); w.put(18, ['Budget price per meal', '=Budget!B5'], D2); w.put(19, ['Actual price per meal', '=D6/Facts!B5'], D2)
w.head(23, ['Food in the old report', 'Amount']); w.put(24, ['Original budget', '=B7']); w.put(25, ['Actual less original budget', '=D7-B7'])
fx = lambda m: 28 * m - (9.5 + 6.2 + .4) * m - 12000; p.expect(B13=fx(4000), C13=fx(4600), D13=124200 - 42550 - 31280 - 3610 - 11100, F7=9.5 * 4600 - 42550)

# ------------------------------------------------ 4
p = Project('clean-ebitda', name='What does this business really earn?', cat='Deal analysis', level='Advanced', co='Calder Tools', pic=['read', 'Find the|True|Profit'], learn='merger.html',
  brief='The owner of a tool maker wants to sell at six times EBITDA and has added back everything that felt unusual. The buyer asks you to check the list.',
  skills='Quality of earnings, EBITDA adjustments, judgement',
  make=['A decision on each of the 12 adjustments, with a reason', 'Adjusted EBITDA, yours beside the owner’s', 'What the difference means for the price'],
  steps=['Start from operating profit and add back depreciation to reach reported EBITDA.', 'Read each item and ask one question: will the next owner have this cost or income too?', 'Accept an item only if it will not come back, or if it brings a cost to its market level.', 'Look for income that will not come back. Sellers rarely mention it.', 'Enter the amount you accept with its sign: plus raises EBITDA, minus lowers it.', 'Multiply the gap between your figure and the owner’s by the price multiple.'],
  traps=['Accepting redundancy costs that appear every year. A cost that returns three years in a row is a normal cost.', 'Checking only the add-backs. The low salary and the cheap rent both flatter profit.'],
  check=['Reported EBITDA is {B6}', 'The owner claims {B7}. We accept {B8}', 'The largest cuts are the owner’s low salary, 50,000, and the cheap rent, 24,000', 'At six times EBITDA, the difference is worth {B11|a} of the price'],
  ask=['What adjusted EBITDA do you accept?', 'B8', 1])
adj = [('Legal claim from 2024, settled this year', 48000, 48000, 'Will not come back'), ('Owner’s family cars', 14500, 14500, 'The new owner will not pay for these'), ('Move to the new factory', 36000, 36000, 'Happened once'), ('Redundancy payments. 2024: 19,000. 2025: 25,000. 2026: 22,000', 22000, 0, 'Comes back every year'), ('Annual trade show, called “one-off marketing”', 12000, 0, 'Held every year'), ('Customer who did not pay. Similar losses in the last four years', 17000, 0, 'A normal cost of selling on credit'), ('Fees for preparing this sale', 9500, 9500, 'Will not come back'), ('Profit on selling an old van, inside other income', 0, -9000, 'Income that will not come back'), ('Insurance money for last year’s flood, inside other income', 0, -31000, 'Income that will not come back'), ('Owner is paid 60,000. A hired manager would cost 110,000', 0, -50000, 'Bring the salary to its market level'), ('Rent to the owner’s own company is 40,000. The market rent is 64,000', 0, -24000, 'Bring the rent to its market level'), ('Price rise planned for next year', 40000, 0, 'It has not happened yet')]
p.given('Items', 'Items to judge', 'The first column of figures is what the owner added back. A blank means that the owner did not mention it, and you found it in the accounts.', ['Item', 'Owner added back'], [(a, b or None) for a, b, _, _ in adj], [72, 18])
p.facts([('Operating profit, 2026', 412000, ''), ('Depreciation and amortisation', 88000, ''), ('Price multiple the owner wants', 6, 'times EBITDA')])
w = p.work('Adjusted EBITDA', 'Fill the summary after you judge each item.', [72, 18, 18, 44], freeze=None)
w.put(6, ['Reported EBITDA', '=Facts!B4+Facts!B5'], bold=True); w.put(7, ['Adjusted EBITDA, the owner’s version', f'=B6+SUM(Items!B5:B16)']); w.put(8, ['Adjusted EBITDA, our version', '=B6+SUM(C15:C26)'], bold=True); w.put(9, ['Gap', '=B7-B8']); w.put(10, ['Our EBITDA as a share of the owner’s', '=B8/B7'], P); w.put(11, ['Effect on the price', '=-B9*Facts!B6'])
w.head(14, ['Item', 'Owner added back', 'We accept', 'Reason'])
for i, a in enumerate(adj): w.put(15 + i, [a[0], K(f'=Items!B{5+i}'), T(a[2]), T(a[3])])
p.expect(B6=500000, B8=500000 + 48000 + 14500 + 36000 + 9500 - 9000 - 31000 - 50000 - 24000, B7=500000 + 199000)

# ------------------------------------------------ 5
p = Project('like-for-like', name='Growing, or just opening shops?', cat='Reporting', level='Beginner', co='Juniper Bakeries', pic=['twoshops', 'Real Growth or New Shops?'], learn='kpi.html',
  brief='A bakery chain reports strong growth in total sales. An investor asks for like-for-like growth, and the room goes quiet.',
  skills='Like-for-like sales, conditional sums',
  make=['Total growth and like-for-like growth', 'A list of the shops that count and why the others do not', 'One honest sentence for the investor'],
  steps=['Read the rule on the Facts sheet: a shop counts if it traded in the whole of both periods.', 'Give each shop a 1 if it counts and a 0 if it does not. Use a formula on the opening and closing dates.', 'Add the sales of the shops that count, for both years.', 'Compare the growth of all shops with the growth of the shops that count.', 'Rank the shops that count by growth and look at the bottom three.'],
  traps=['Counting a shop that opened in March 2025. It has fewer weeks in the first period, so its growth looks high.', 'Forgetting shops that closed. They have sales in 2025 only.'],
  check=['Total sales grew {D21|p}', 'Like-for-like sales moved by {D22|p}', '{B24} of the 14 shops count', 'New shops brought all of the growth. The older shops are shrinking. Did your sentence say so?'],
  ask=['What is like-for-like growth, in percent? Use a minus sign for a fall', 'D22', '%'])
sh = [('High Street', D(2016, 4, 1), None, 612000, 598000), ('Station', D(2017, 9, 1), None, 540000, 551000), ('Riverside', D(2018, 3, 1), None, 468000, 449000), ('Market Hall', D(2019, 5, 1), None, 505000, 489000), ('University', D(2019, 9, 1), None, 431000, 446000), ('Old Town', D(2020, 2, 1), None, 387000, 362000), ('Hospital', D(2021, 6, 1), None, 352000, 358000), ('Park Road', D(2022, 8, 1), None, 298000, 281000), ('Harbour', D(2023, 10, 1), None, 326000, 317000), ('Airport', D(2025, 3, 15), None, 389000, 604000), ('Retail Park', D(2025, 9, 1), None, 92000, 371000), ('Tech Quarter', D(2026, 2, 1), None, 0, 342000), ('Bus Station', D(2017, 1, 1), D(2025, 8, 31), 174000, 0), ('Lakeside', D(2026, 5, 1), None, 0, 218000)]
p.given('Shops', 'Sales by shop, January to November', 'A blank closing date means that the shop is open.', ['Shop', 'Opened', 'Closed', 'Sales 2025', 'Sales 2026'], sh)
p.facts([('First day of the 2025 period', D(2025, 1, 1), 'A shop counts if it was open before or on this day'), ('Last day of the 2026 period', D(2026, 11, 30), 'and still open on this day')])
w = p.work('Total growth and like-for-like growth', '1 means that the shop counts, 0 means that it does not.', [26, 14, 16, 16, 14], freeze='B5'); w.head(4, ['Shop', 'Counts?', 'Counted sales 2025', 'Counted sales 2026', 'Growth'])
for i, x in enumerate(sh): r = 5 + i; w.put(r, [x[0], f'=IF(AND(Shops!B{r}<=Facts!$B$4,OR(Shops!C{r}="",Shops!C{r}>Facts!$B$5)),1,0)', f'=B{r}*Shops!D{r}', f'=B{r}*Shops!E{r}', f'=IF(B{r}=1,D{r}/C{r}-1,"")'], ['General', '0', N, N, P])
w.head(20, ['Summary', 'Sales 2025', 'Sales 2026', 'Growth']); w.put(21, ['All shops', '=SUM(Shops!D5:D18)', '=SUM(Shops!E5:E18)', '=C21/B21-1'], ['General', N, N, P]); w.put(22, ['Like for like', '=SUM(C5:C18)', '=SUM(D5:D18)', '=C22/B22-1'], ['General', N, N, P], bold=True); w.put(24, ['Shops that count', '=SUM(B5:B18)'], '0')
p.expect(D21=sum(x[4] for x in sh) / sum(x[3] for x in sh) - 1, D22=sum(x[4] for x in sh[:9]) / sum(x[3] for x in sh[:9]) - 1, B24=9)

# ------------------------------------------------ 6
p = Project('division-profit', name='Should we close this division?', cat='Reporting', level='Intermediate', co='Fenwick Home Services', pic=['doors', 'Close It|or|Keep It?'], learn='costs.html',
  brief='After head office costs are shared out, one of four divisions makes a loss. A director wants to close it by the summer.',
  skills='Cost allocation, contribution, closure decisions',
  make=['A profit and loss for each division after shared costs', 'Group profit with and without the weakest division', 'Your answer to the director, in three sentences'],
  steps=['Take each division’s direct costs from its revenue. That is its contribution.', 'Share each head office cost with its own driver: rent by floor space, IT by users, HR by people, management by revenue.', 'Work out profit after shared costs.', 'Now close the division on paper. Its revenue and direct costs go. Only the shared cost that really stops goes with it.', 'Compare group profit before and after.', 'Ask what else would have to be true for closing to make sense.'],
  traps=['Assuming that shared costs disappear with the division. Most of them move to the other three.', 'Treating the shares as facts. A different driver gives a different answer, but contribution stays the same.'],
  check=['Repairs loses {E17|a} after shared costs', 'Before shared costs it contributes {E10}', 'Closing it saves only {B22} of head office cost', 'Group profit would fall from {F17} to {B24}. The loss on paper is not a reason to close'],
  ask=['What would group profit be without Repairs?', 'B24', 2])
dv = [('Revenue', 1840000, 1260000, 905000, 690000), ('Direct labour', 742000, 498000, 371000, 352000), ('Materials', 405000, 246000, 152000, 171000), ('Vans and fuel', 118000, 92000, 64000, 77000), ('Floor space, square metres', 420, 310, 180, 390), ('IT users', 34, 22, 19, 25), ('People', 41, 27, 20, 24)]
dn = ['Heating', 'Plumbing', 'Electrical', 'Repairs']
p.given('Divisions', 'The four divisions, 2026', 'Revenue and direct costs, and the drivers for the shared costs.', ['Line'] + dn, dv, [30, 14, 14, 14, 14])
p.given('Head office', 'Shared costs, 2026', 'Each cost has the driver that fits it best.', ['Cost', 'Amount', 'Share it by', 'Stops if Repairs closes'], [('Rent', 286000, 'Floor space', .10), ('IT', 124000, 'IT users', .20), ('HR', 98000, 'People', .25), ('Management', 312000, 'Revenue', 0.0)], [18, 14, 18, 24], ['General', N, 'General', P])
w = p.work('Profit by division', 'Contribution first, then shared costs.', [34, 14, 14, 14, 14, 15], freeze='B5'); w.head(4, ['Line'] + dn + ['Group'])
def rw(r, n, f, **k): w.put(r, [n] + [f.replace('#', c) for c in 'BCDE'] + [f'=SUM(B{r}:E{r})'], **k)
rw(6, 'Revenue', '=Divisions!#5'); rw(7, 'Direct labour', '=-Divisions!#6'); rw(8, 'Materials', '=-Divisions!#7'); rw(9, 'Vans and fuel', '=-Divisions!#8'); rw(10, 'Contribution', '=SUM(#6:#9)', bold=True)
for r, (n, h, d) in zip(range(12, 16), [('Rent', 5, 9), ('IT', 6, 10), ('HR', 7, 11), ('Management', 8, 5)]): rw(r, n, f"=-'Head office'!$B{h}*Divisions!#{d}/SUM(Divisions!$B{d}:$E{d})")
rw(17, 'Profit after shared costs', '=#10+SUM(#12:#15)', bold=True)
w.head(20, ['If Repairs closes', 'Amount']); w.put(21, ['Contribution lost', '=-E10']); w.put(22, ['Shared cost that really stops', "=SUMPRODUCT('Head office'!B5:B8,'Head office'!D5:D8)"]); w.put(23, ['Change in group profit', '=B21+B22']); w.put(24, ['Group profit without Repairs', '=F17+B23'], bold=True)
ct = [dv[0][i] - dv[1][i] - dv[2][i] - dv[3][i] for i in range(1, 5)]; tot = sum(ct) - 820000; rs = ct[3] - 286000 * 390 / 1300 - 124000 * 25 / 100 - 98000 * 24 / 112 - 312000 * 690 / 4695
p.expect(F17=tot, E17=rs, B24=tot - ct[3] + 28600 + 24800 + 24500)

# ------------------------------------------------ 7
p = Project('seasonal-budget', name='Budget a business with seasons', cat='Budgeting', level='Beginner', co='Willow Garden Centre', pic=['plant', 'Budget|the|Seasons'], learn='budgeting.html',
  brief='The owner divides the yearly target by 12 and then worries every February. Three years of sales show a better way.',
  skills='Seasonal shares, monthly budgets',
  make=['The share of the year that each month brings', 'A 2027 budget by month', 'The months where the old method misleads the owner most'],
  steps=['For each year, divide each month by the total of that year. That is its share.', 'Average the three shares for each month. The 12 averages must add up to 100%.', 'Set the 2027 target: 2026 sales plus the growth on the Facts sheet.', 'Multiply the target by each month’s share.', 'Compare with the target divided by 12, month by month.'],
  traps=['Averaging the sales and not the shares. The biggest year would then count for more.', 'Forgetting to prove that the 12 months add up to the target.'],
  check=['The 2027 target is {B20}', '{B25|s} is the biggest month, with {F9|p} of the year', 'February brings only {F6|p}, so its budget is {G6}', 'Dividing by 12 would ask February for {H6}. The owner would see a shortfall of {B27|a} in a perfectly normal month'],
  ask=['What is the 2027 budget for February?', 'G6', 5])
ss = [(M12[i], a, b, c) for i, (a, b, c) in enumerate(zip([31200, 38900, 84600, 142300, 168400, 121700, 88200, 71900, 66300, 54100, 49800, 73600], [33900, 40100, 79800, 155600, 181200, 128400, 91700, 78300, 70200, 57600, 53100, 81400], [35600, 44800, 97300, 158900, 194700, 137200, 99800, 80400, 74900, 60300, 55700, 88900]))]
p.given('Sales', 'Sales by month', 'Three full years. December 2026 is a close estimate.', ['Month', '2024', '2025', '2026'], ss, [14, 14, 14, 14])
p.facts([('Growth the owner expects in 2027', .06, 'from a new café on the site')])
w = p.work('Budget for 2027', 'Shares first, then money.', [28] + [13] * 8, freeze='B5'); w.head(4, ['Month', 'Share 2024', 'Share 2025', 'Share 2026', '', 'Average share', 'Budget 2027', 'Target / 12', 'Gap'])
for i in range(12): r = 5 + i; w.put(r, [M12[i]] + [f'=Sales!{c}{r}/SUM(Sales!{c}$5:{c}$16)' for c in 'BCD'] + [None, f'=AVERAGE(B{r}:D{r})', f'=F{r}*$B$20', '=$B$20/12', f'=G{r}-H{r}'], ['General', P, P, P, P, P, N, N, N])
w.put(17, ['Total'] + [f'=SUM({c}5:{c}16)' for c in 'BCD'] + [None, '=SUM(F5:F16)', '=SUM(G5:G16)', '=SUM(H5:H16)', '=SUM(I5:I16)'], ['General', P, P, P, P, P, N, N, N], bold=True)
w.put(19, ['Sales 2026', '=SUM(Sales!D5:D16)']); w.put(20, ['Target 2027', '=B19*(1+Facts!B4)'], bold=True); w.put(25, ['Biggest month', '=INDEX(A5:A16,MATCH(MAX(F5:F16),F5:F16,0))']); w.put(26, ['Its budget', '=MAX(G5:G16)']); w.put(27, ['February against target / 12', '=I6']); w.chart('line', 'Budget 2027 by month', 'A5:A16', ['G4:G16', 'H4:H16'], 'D20')
tg = sum(x[3] for x in ss) * 1.06; fb = sum(ss[1][k] / sum(x[k] for x in ss) for k in (1, 2, 3)) / 3; p.expect(B20=tg, G6=tg * fb, G17=tg)

# ------------------------------------------------ 8
p = Project('six-plus-six', name='Where will the year end?', cat='Forecasting', level='Intermediate', co='Merrow Dental Group', pic=['threeroads', 'Where Will the|Year End?'], learn='forecasting.html',
  brief='Half the year is done. The partners double the first six months and call it a forecast. You know four things that will change after June.',
  skills='Rolling outlook, run rate, known changes',
  make=['A full-year outlook: six months of actuals and six of forecast', 'The outlook beside the budget and the doubled figure', 'The four changes, each with its effect on profit'],
  steps=['Work out the monthly run rate for each line from January to June. Leave the one-off legal bill out.', 'Fill July to December with the run rate.', 'Add the known changes in the month they start. Use a formula that looks at the month number.', 'Keep lab costs as a share of revenue, so they move with it.', 'Add actuals and forecast for each line.', 'Compare with the budget and with twice the first half.'],
  traps=['Doubling a one-off cost. The legal bill of 18,000 will not happen again.', 'Adding a price rise to revenue but leaving lab costs unchanged when they are paid as a share of fees.'],
  check=['Twice the first half gives a profit of {B27}', 'Our outlook is {J15}, against a budget of {B26}', 'The new dentist brings in revenue from September but is paid from August', 'The outlook misses the budget by {B28|a}. The partners have six months to act on it'],
  ask=['What profit does your outlook show for the full year?', 'J15', 5])
hy = [('Patient fees', [151200, 148900, 157300, 155800, 159100, 156500]), ('Lab and materials', [36300, 35700, 37800, 37400, 38200, 37600]), ('Salaries', [68400] * 6), ('Rent', [11500] * 6), ('Marketing', [4100, 3900, 5200, 4400, 4600, 4800]), ('Legal', [0, 0, 18000, 0, 0, 0]), ('Other costs', [9100, 8800, 9400, 9000, 9300, 9200])]
p.given('Actuals', 'January to June 2026', 'Actual figures for each month.', ['Line', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Budget, full year'], [(a, *b, c) for (a, b), c in zip(hy, [1980000, 465000, 842000, 142000, 54000, 6000, 110000])], [22] + [12] * 6 + [18])
p.facts([('Price rise on patient fees', .03, 'from the month below'), ('Price rise starts in month', 9, 'September'), ('New dentist: fees each month', 21000, 'from September, month 9. This is before the price rise'), ('New dentist: salary each month', 9800, 'from August, month 8. The first month is training'), ('Rent rises by, each month', 1400, 'from October, month 10'), ('Legal bill in March', 18000, 'one time only')])
w = p.work('Outlook for 2026', 'Six months of actuals and six months of forecast.', [32, 14] + [12] * 6 + [3, 16], freeze='B5'); w.head(4, ['Line', 'Jan to Jun', 7, 8, 9, 10, 11, 12, '', 'Full year'])
def ln8(r, n, src, f): w.put(r, [n, f'=SUM(Actuals!B{src}:G{src})'] + [f.replace('#', c) for c in 'CDEFGH'] + [None, f'=SUM(B{r}:H{r})'])
ln8(6, 'Patient fees', 5, '=($B6/6+IF(#$4>=9,Facts!$B$6,0))*(1+IF(#$4>=Facts!$B$5,Facts!$B$4,0))'); ln8(8, 'Lab and materials', 6, '=$B8/$B6*#6'); ln8(9, 'Salaries', 7, '=$B9/6+IF(#$4>=8,Facts!$B$7,0)'); ln8(10, 'Rent', 8, '=$B10/6+IF(#$4>=10,Facts!$B$8,0)'); ln8(11, 'Marketing', 9, '=$B11/6'); ln8(12, 'Legal', 10, '=($B12-Facts!$B$9)/6'); ln8(13, 'Other costs', 11, '=$B13/6')
w.put(15, ['Profit'] + [f'={c}6-SUM({c}8:{c}13)' for c in 'BCDEFGH'] + [None, '=J6-SUM(J8:J13)'], bold=True)
w.head(24, ['Compare', 'Profit']); w.put(25, ['Our outlook', '=J15']); w.put(26, ['Budget', '=Actuals!H5-SUM(Actuals!H6:H11)']); w.put(27, ['Twice the first half', '=2*B15']); w.put(28, ['Outlook less budget', '=B25-B26'], bold=True)
t8 = {a: sum(b) for a, b in hy}; rev = t8['Patient fees']; f2 = [(rev / 6 + (21000 if m >= 9 else 0)) * (1.03 if m >= 9 else 1) for m in range(7, 13)]; RV = rev + sum(f2); lab = t8['Lab and materials'] / rev
o8 = RV - lab * RV - (68400 * 12 + 9800 * 5) - (11500 * 12 + 1400 * 3) - 2 * t8['Marketing'] - 18000 - 2 * t8['Other costs']; p.expect(J15=o8, B27=2 * (rev - sum(t8.values()) + rev), B26=1980000 - 465000 - 842000 - 142000 - 54000 - 6000 - 110000)

# ------------------------------------------------ 9
p = Project('hotel-budget', name='More guests or higher prices?', cat='Budgeting', level='Intermediate', co='The Larch Hotel', pic=['levers', 'More Guests or Higher Prices?'], learn='budgeting.html',
  brief='An 80-room hotel must add profit in 2027. Sales wants to fill more rooms. The manager would rather raise the rate. The budget can answer.',
  skills='Driver budgets, RevPAR, sensitivity tests',
  make=['A 12-month budget built from rooms, occupancy and rate', 'RevPAR for each month', 'The profit from five points more occupancy, beside five percent more rate'],
  steps=['Room nights sold: 80 rooms times days in the month times occupancy.', 'Room revenue: nights sold times the average rate. Add breakfast for every night sold.', 'RevPAR: room revenue divided by all the nights you could sell.', 'Take away the cost of each night sold and the fixed costs.', 'Use the two test cells at the top so that one budget runs all three cases.', 'Note the profit in each case, then put the test cells back to zero.'],
  traps=['Treating five points and five percent as the same step. Going from 60% to 65% is about eight percent more nights.', 'Forgetting that each extra guest costs money, for cleaning and breakfast. A higher rate does not.', 'Averaging 12 monthly occupancy figures. Months have different numbers of days.'],
  check=['The base budget makes a profit of {O13} on room revenue of {O8}', 'RevPAR for the year is {O10|2}', 'Five points more occupancy adds {B20}. Five percent more rate adds {B21}', 'The two steps are not equal in size. Five percent more nights would add only {B22}, so for the same step the rate is worth more, as long as guests stay'],
  ask=['How much profit does five percent more rate add?', 'B21', 5])
hd = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; oc = [.48, .52, .58, .66, .73, .81, .88, .90, .79, .68, .55, .60]; rt = [92, 94, 98, 105, 112, 124, 138, 142, 121, 108, 96, 104]
p.given('Drivers', 'Drivers for 2027', 'From the booking system and the sales plan.', ['Month', 'Days', 'Occupancy', 'Average rate'], [(M12[i], hd[i], oc[i], rt[i]) for i in range(12)], [14, 12, 14, 14], ['General', N, '0%', D2])
p.facts([('Rooms', 80, ''), ('Breakfast income for each night sold', 11.5, ''), ('Cleaning, laundry, breakfast and booking fees for each night sold', 34.0, ''), ('Fixed costs each month', 131000, 'staff, rent, energy and insurance'), ('Test 1: extra occupancy', .05, 'five points, in every month'), ('Test 2: extra rate', .05, 'five percent, in every month')])
w = p.work('Budget for 2027', 'Put a test figure in B4 or B5 to see its effect. Leave both at zero for the base case.', [44, 11] + [11] * 12 + [14], freeze='C7')
w.put(4, ['Extra occupancy in this run', 0.0], P); w.put(5, ['Extra rate in this run', 0.0], P); w.head(6, ['Line', ''] + M12 + ['Year'])
CC = [L(c) for c in range(3, 15)]
def r9(r, n, f, tot='sum', fm=N, **k): w.put(r, [n, None] + [f.replace('#', c).replace('@', str(5 + i)) for i, c in enumerate(CC)] + [f'=SUM(C{r}:N{r})' if tot == 'sum' else tot], fm, **k)
r9(7, 'Nights sold', '=Facts!$B$4*Drivers!$B@*(Drivers!$C@+$B$4)'); r9(8, 'Room revenue', '=#7*Drivers!$D@*(1+$B$5)'); r9(9, 'Breakfast income', '=#7*Facts!$B$5'); r9(10, 'RevPAR', '=#8/(Facts!$B$4*Drivers!$B@)', '=O8/(Facts!B4*SUM(Drivers!B5:B16))', D2); r9(11, 'Cost of nights sold', '=-#7*Facts!$B$6'); r9(12, 'Fixed costs', '=-Facts!$B$7'); r9(13, 'Profit', '=#8+#9+#11+#12', bold=True)
w.head(18, ['Tests', 'Amount']); w.put(19, ['Base profit', '=O13']); w.put(20, ['Five points more occupancy adds', '=SUMPRODUCT(Facts!B4*Drivers!B5:B16*Facts!B8*(Drivers!D5:D16+Facts!B5-Facts!B6))']); w.put(21, ['Five percent more rate adds', '=SUMPRODUCT(Facts!B4*Drivers!B5:B16*Drivers!C5:C16*Drivers!D5:D16)*Facts!B9']); w.put(22, ['Five percent more nights would add', '=SUMPRODUCT(Facts!B4*Drivers!B5:B16*Drivers!C5:C16*(Drivers!D5:D16+Facts!B5-Facts!B6))*0.05'])
ng = [80 * a * b for a, b in zip(hd, oc)]; q9 = sum(n * r for n, r in zip(ng, rt)); b9 = q9 - 22.5 * sum(ng) - 131000 * 12
p.expect(O13=b9, B21=q9 * .05, B20=sum(80 * d * .05 * (r - 22.5) for d, r in zip(hd, rt)))

# ------------------------------------------------ 10
p = Project('forecast-score', name='Whose forecast should we trust?', cat='Forecasting', level='Intermediate', co='Tarn Outdoor', pic=['target', 'Whose|Forecast|Wins?'], learn='forecasting.html',
  brief='Sales, finance and a simple rule each forecast the same 12 months. Everyone remembers their good months. Score all three.',
  skills='Forecast error, bias, MAPE',
  make=['The average error of each forecast, in percent', 'The bias of each forecast: does it lean high or low?', 'A correction to use next year'],
  steps=['For each month, take the actual away from the forecast. Plus means that the forecast was too high.', 'For the size of the error, ignore the sign and divide by the actual.', 'Average the 12 sizes. That is MAPE, the mean absolute percentage error.', 'For bias, add the 12 errors with their signs and divide by total sales.', 'Compare each forecast with the simple rule, last year plus 4%. A forecast that loses to the rule adds nothing.', 'If one forecast always leans the same way, work out what to multiply it by.'],
  traps=['Averaging the errors with their signs and calling that accuracy. High and low months cancel out.', 'Judging a forecast on one good month.'],
  check=['Finance is closest, with an average error of {F18|p}', 'The simple rule is off by {G18|p} and sales by {E18|p}, so the sales forecast loses to the rule', 'Sales was too high in {E20} of the 12 months, by {E19|p} overall', 'Multiplying the sales forecast by {B24|X} would cut its average error to {B25|p}'],
  ask=['What is the average error (MAPE) of the sales forecast, in percent?', 'E18', '%'])
ac = [182, 176, 205, 238, 264, 291, 312, 298, 251, 214, 226, 287]; sa = [205, 200, 224, 262, 298, 322, 341, 336, 279, 241, 249, 322]; fi = [178, 183, 199, 245, 258, 300, 305, 309, 246, 221, 219, 279]; ly = [168, 175, 186, 241, 238, 285, 277, 296, 226, 214, 197, 281]
p.given('Data', 'Sales in thousands, 2026', 'The rule is last year plus 4%.', ['Month', 'Actual', 'Sales team', 'Finance', 'Last year'], [(M12[i], ac[i], sa[i], fi[i], ly[i]) for i in range(12)], [14] * 5)
p.facts([('Growth in the simple rule', .04, 'added to last year’s figure')])
w = p.work('Score the forecasts', 'Errors on the left, sizes on the right.', [32, 13, 13, 13, 15, 15, 15], freeze='B5'); w.head(4, ['Month', 'Error: sales', 'Error: finance', 'Error: rule', 'Size: sales', 'Size: finance', 'Size: rule'])
for i in range(12): r = 5 + i; w.put(r, [M12[i], f'=Data!C{r}-Data!B{r}', f'=Data!D{r}-Data!B{r}', f'=Data!E{r}*(1+Facts!$B$4)-Data!B{r}', f'=ABS(B{r})/Data!B{r}', f'=ABS(C{r})/Data!B{r}', f'=ABS(D{r})/Data!B{r}'], ['General', '0.0', '0.0', '0.0', P, P, P])
w.put(18, ['Average error (MAPE)', None, None, None, '=AVERAGE(E5:E16)', '=AVERAGE(F5:F16)', '=AVERAGE(G5:G16)'], P, bold=True); w.put(19, ['Bias', None, None, None] + [f'=SUM({c}5:{c}16)/SUM(Data!$B5:$B16)' for c in 'BCD'], P); w.put(20, ['Months too high', None, None, None] + [f'=COUNTIF({c}5:{c}16,">0")' for c in 'BCD'], '0')
w.head(23, ['Correct the sales forecast', 'Result']); w.put(24, ['Multiply it by', '=SUM(Data!B5:B16)/SUM(Data!C5:C16)'], '0.000'); w.put(25, ['Average error after that', '=SUMPRODUCT(ABS(Data!C5:C16*B24-Data!B5:B16)/Data!B5:B16)/12'], P)
mp_ = lambda f: sum(abs(x - a) / a for x, a in zip(f, ac)) / 12; k10 = sum(ac) / sum(sa); p.expect(E18=mp_(sa), F18=mp_(fi), G18=mp_([x * 1.04 for x in ly]), B25=mp_([x * k10 for x in sa]))

# ------------------------------------------------ 11
p = Project('grant-tracker', name='Track four grants to the last coin', cat='Budgeting', level='Intermediate', co='Clearwater Trust', pic=['checklist', 'Track|Every|Grant'], learn='budgeting.html',
  brief='A charity runs four grants. Money not spent by the end date goes back to the donor, and one donor visits next month.',
  skills='SUMIFS, burn rate, restricted funds',
  make=['Spending on each grant, taken from 72 transactions', 'Share of money used beside share of time used', 'A list of costs that the donor could refuse'],
  steps=['Mark each transaction that falls outside its grant’s dates. Those costs do not count.', 'Add the valid spending for each grant with SUMIFS.', 'Work out the share of the budget used and the share of the time used at 30 November.', 'Spending each month so far, times the months left, gives the likely total.', 'The difference from the budget is money to return, or money you do not have.', 'Decide which grant needs a plan this week.'],
  traps=['Adding every transaction with the grant’s code. Three of them are dated outside the grant.', 'Being pleased with a low spend. For a charity it can mean money that goes back.'],
  check=['{B12} transactions fall outside the dates. Together they cost {B13}', 'Water points has used {D5|P} of its money in {E5|P} of its time and would return {H5}', 'School meals is heading {H7|a} over its budget', 'Which of the two is more urgent? The first needs a spending plan, the second needs a decision from the trustees'],
  ask=['How much would Water points return if spending goes on at the same speed?', 'H5', 5])
g = [('Water points', 'WP', D(2026, 1, 1), D(2027, 6, 30), 240000), ('Nurse training', 'NT', D(2026, 4, 1), D(2027, 3, 31), 96000), ('School meals', 'SM', D(2025, 9, 1), D(2027, 2, 28), 150000), ('Seeds and tools', 'ST', D(2026, 3, 1), D(2027, 8, 31), 72000)]
rnd = random.Random(11); tx = []
for code, a, z, tot_, n in [('WP', D(2026, 1, 10), D(2026, 11, 28), 81500, 20), ('NT', D(2026, 4, 8), D(2026, 11, 27), 62800, 16), ('SM', D(2025, 9, 6), D(2026, 11, 29), 137400, 21), ('ST', D(2026, 3, 9), D(2026, 11, 26), 36100, 12)]:
    ws = [rnd.uniform(.5, 1.5) for _ in range(n)]; am = [round(x / sum(ws) * tot_ / 10) * 10 for x in ws]; am[-1] += tot_ - sum(am); tx += [(a + dt.timedelta(days=rnd.randrange((z - a).days)), code, am[i]) for i in range(n)]
tx += [(D(2025, 12, 12), 'WP', 4200), (D(2026, 3, 18), 'NT', 2650), (D(2026, 2, 11), 'ST', 1900)]; tx.sort(); wh = {'WP': ['Pump parts', 'Drilling', 'Engineer', 'Transport'], 'NT': ['Trainer', 'Course books', 'Venue'], 'SM': ['Rice and beans', 'Cooks', 'Cooking gas'], 'ST': ['Maize seed', 'Hand tools', 'Storage']}
p.given('Grants', 'The four grants', 'Money can be used only between the two dates.', ['Grant', 'Code', 'Starts', 'Ends', 'Budget'], g, [20, 10, 14, 14, 14]); p.given('Transactions', 'Every payment so far', 'To 30 November 2026.', ['Date', 'Code', 'What for', 'Amount'], [(d, c, rnd.choice(wh[c]), a) for d, c, a in tx], [14, 10, 24, 13]); p.facts([('Report date', D(2026, 11, 30), '')])
nt = len(tx); E11 = 4 + nt; TT = 'Transactions!'
w = p.work('Grant tracker at 30 November 2026', 'Months are counted as whole calendar months.', [30, 14, 14, 14, 14, 14, 15, 18], freeze='B5'); w.head(4, ['Grant', 'Budget', 'Valid spending', 'Money used', 'Time used', 'Months left', 'Likely total', 'To return (minus: short)'])
mo = lambda a, b: f'((YEAR({b})-YEAR({a}))*12+MONTH({b})-MONTH({a})+1)'
for i in range(4):
    r = 5 + i; w.put(r, [g[i][0], f'=Grants!E{r}', f'=SUMIFS({TT}D$5:D${E11},{TT}B$5:B${E11},Grants!B{r},{TT}A$5:A${E11},">="&Grants!C{r},{TT}A$5:A${E11},"<="&Grants!D{r})', f'=C{r}/B{r}', f'={mo(f"Grants!C{r}", "Facts!$B$4")}/{mo(f"Grants!C{r}", f"Grants!D{r}")}', f'={mo("Facts!$B$4", f"Grants!D{r}")}-1', f'=C{r}/{mo(f"Grants!C{r}", "Facts!$B$4")}*(F{r}+{mo(f"Grants!C{r}", "Facts!$B$4")})', f'=B{r}-G{r}'], ['General', N, N, P, P, '0', N, N])
w.put(9, ['Total', '=SUM(B5:B8)', '=SUM(C5:C8)', '=C9/B9', None, None, '=SUM(G5:G8)', '=SUM(H5:H8)'], ['General', N, N, P, P, '0', N, N], bold=True)
w.head(11, ['Outside the dates', 'Result']); w.put(12, ['Number of transactions', f'={nt}-SUMPRODUCT(COUNTIFS({TT}B5:B{E11},Grants!B5:B8,{TT}A5:A{E11},">="&Grants!C5:C8,{TT}A5:A{E11},"<="&Grants!D5:D8))'], '0'); w.put(13, ['Their cost', f'=SUM({TT}D5:D{E11})-C9'])
p.expect(C5=81500, H5=240000 - 81500 / 11 * 18, H7=150000 - 137400 / 15 * 18, B13=8750, B12=3)
