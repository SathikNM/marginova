# Subscriptions and sales (4), data (3)
from lib import *

# ------------------------------------------------ 35
p = Project('arr-bridge', name='Build the ARR bridge an investor trusts', cat='SaaS metrics', level='Intermediate', co='Cobalt Desk', pic=['stairs', 'The|ARR|Bridge'], learn='saas.html',
  brief='The sales team reports net revenue retention of 128%. The investor has the customer list and gets a lower number. Find out who is right.',
  skills='ARR movements, NRR, GRR, concentration',
  make=['An ARR bridge from 60 customers: new, expansion, contraction and churn', 'Net and gross revenue retention', 'One line on why the sales team’s figure is too high'],
  steps=['Compare opening and closing ARR for each customer.', 'New: nothing before, something now. Churn: something before, nothing now.', 'Expansion and contraction are changes in customers who were there on both dates.', 'Net retention: opening ARR plus expansion, less contraction and churn, divided by opening ARR.', 'Gross retention leaves expansion out, so it can never be above 100%.', 'Rebuild the sales team’s figure. Try adding new customers.'],
  traps=['Putting new customers into net retention. They were not there to be retained.', 'Reporting net retention alone. One large expansion can hide many losses.'],
  check=['ARR grew from {B70} to {B75}', 'Net revenue retention is {B78|p} and gross is {B79|p}', 'The sales team counted new customers: {B80|p}', 'The largest expansion is {B81|P} of all expansion. Without it, net retention is {B82|p}'],
  ask=['What is net revenue retention, in percent?', 'B78', '%'])
rn = random.Random(35); cs = []
for i in range(60):
    o_ = rn.choice([6000, 9000, 12000, 18000, 24000, 36000, 48000]); k_ = 'n' if i in range(3, 60, 5) else 'x' if i in (5, 16, 24, 37, 46, 57) else 'd' if i in (2, 21, 31, 50) else 'e' if i % 4 == 0 else 's'
    a, b = {'n': (0, o_), 'x': (o_, 0), 'd': (o_, round(o_ * rn.choice([.5, .7, .8]) / 100) * 100), 'e': (o_, round(o_ * rn.choice([1.1, 1.15, 1.25, 1.3]) / 100) * 100), 's': (o_, o_)}[k_]
    if i == 12: a, b = 48000, 108000
    cs.append((f'C{i+1:03d}', a, b))
p.given('Customers', 'Yearly recurring revenue by customer', 'On 31 December 2025 and 31 December 2026.', ['Customer', 'ARR 2025', 'ARR 2026'], cs, [14, 14, 14])
w = p.work('ARR bridge', 'Movements by customer, then the bridge.', [48, 14, 14, 14, 14], freeze='B5'); w.head(4, ['Customer', 'New', 'Expansion', 'Contraction', 'Churn'])
for i, x in enumerate(cs): r = 5 + i; a, b = f'Customers!B{r}', f'Customers!C{r}'; w.put(r, [x[0], f'=IF({a}=0,{b},0)', f'=IF(AND({a}>0,{b}>{a}),{b}-{a},0)', f'=IF(AND({b}>0,{b}<{a}),{b}-{a},0)', f'=IF({b}=0,-{a},0)'])
w.put(65, ['Total'] + [f'=SUM({c}5:{c}64)' for c in 'BCDE'], bold=True); w.head(69, ['Bridge', 'ARR']); w.put(70, ['Opening ARR', '=SUM(Customers!B5:B64)']); w.put(71, ['New', '=B65']); w.put(72, ['Expansion', '=C65']); w.put(73, ['Contraction', '=D65']); w.put(74, ['Churn', '=E65']); w.put(75, ['Closing ARR', '=SUM(B70:B74)'], bold=True); w.put(76, ['Ties to the list?', K('=IF(B75="","",IF(ABS(B75-SUM(Customers!C5:C64))<0.5,"Yes","No, look again"))')])
w.put(78, ['Net revenue retention', '=(B70+B72+B73+B74)/B70'], P, bold=True); w.put(79, ['Gross revenue retention', '=(B70+B73+B74)/B70'], P); w.put(80, ['The sales team’s version', '=B75/B70'], P); w.put(81, ['Largest expansion, share of all expansion', '=MAX(C5:C64)/B72'], P); w.put(82, ['Net retention without the largest expansion', '=(B70+B72+B73+B74-MAX(C5:C64))/B70'], P); w.chart('bar', 'What moved ARR', 'A71:A74', ['B70:B74'], 'D69') if 0 else None
op = sum(a for _, a, _b in cs); kept = sum(b for _, a, b in cs if a); p.expect(B78=kept / op, B79=sum(min(a, b) for _, a, b in cs) / op, B75=sum(b for *_, b in cs), B80=sum(b for *_, b in cs) / op)

# ------------------------------------------------ 36
p = Project('cohort-triangle', name='How long do subscribers stay?', cat='SaaS metrics', level='Advanced', co='Fern Fitness App', pic=['stack', 'How Long Do They Stay?'], learn='saas.html',
  brief='Total subscribers grow every month, so the team is happy. A list of 420 people with start and end dates shows what total growth hides.',
  skills='Cohorts, retention, COUNTIFS, lifetime value',
  make=['A retention table by starting month', 'Average retention after one, three and six months', 'Lifetime value, and whether newer groups behave better'],
  steps=['A cohort is everyone who started in the same month. Count each one with COUNTIFS.', 'For month 1, count the people still active one month after their starting month. A person who ended in month 3 is counted up to month 2.', 'Divide by the size of the cohort.', 'Leave cells empty when the month has not happened yet.', 'Average each column, weighted by cohort size.', 'Compare the first three cohorts with the last three at the same age.'],
  traps=['Averaging cells that have not happened yet as zero.', 'Averaging percentages of small and large cohorts as if they were the same size.'],
  check=['After one month {C33|p} stay, after three {E33|p} and after six {H33|p}', 'One month after starting, {B37|p} of the January to March groups were still there, and {B38|p} of the May to July groups', 'So the newer groups leave {B39|s}. Something changed in the spring, and the total never showed it', 'One subscriber brings about {B43|2} of gross profit over the first seven months. Is the cost to win one below that?'],
  ask=['What share of subscribers is still active three months after the starting month, in percent?', 'E33', '%'])
rn = random.Random(36); su = []; size = [38, 41, 44, 49, 53, 58, 66, 71]; ch0 = [.32, .30, .29, .22, .16, .13, .11, .10]
for m_ in range(8):
    for _ in range(size[m_]):
        e_ = None
        for k_ in range(1, 9 - m_):
            if rn.random() < (ch0[m_] if k_ == 1 else ch0[m_] * .55): e_ = m_ + 1 + k_; break
        su.append((m_ + 1, e_ if e_ and e_ <= 8 else None))
rn.shuffle(su); su = [(f'S{i+1:03d}', a, b) for i, (a, b) in enumerate(su)]
p.given('Subscribers', '420 subscribers', 'Months of 2026: 1 is January and 8 is August. The end month is the first month without a subscription. A blank means still active.', ['Subscriber', 'Start month', 'End month'], su, [14, 14, 14], ['General', '0', '0'])
p.facts([('Last month in the data', 8, 'August'), ('Price each month', 12.0, ''), ('Gross margin', .80, '')])
w = p.work('Cohort table', 'People first, then percent. Leave a cell empty if the month has not happened.', [48] + [12] * 8, freeze='B5'); w.head(4, ['People still active. Starting month', 0, 1, 2, 3, 4, 5, 6, 7]); S_ = 'Subscribers!'
for m_ in range(8):
    r = 5 + m_; w.put(r, [m_ + 1] + [f'=IF($A{r}+{c}$4>Facts!$B$4,"",COUNTIFS({S_}$B$5:$B$424,$A{r})-COUNTIFS({S_}$B$5:$B$424,$A{r},{S_}$C$5:$C$424,"<="&($A{r}+{c}$4)))' for c in 'BCDEFGHI'], '0')
w.head(18, ['Share still active. Starting month', 0, 1, 2, 3, 4, 5, 6, 7])
for m_ in range(8): r = 19 + m_; w.put(r, [m_ + 1] + [f'=IF({c}{5+m_}="","",{c}{5+m_}/$B{5+m_})' for c in 'BCDEFGHI'], ['0'] + [P] * 8)
w.put(33, ['Average, weighted by size'] + [f'=SUM({c}5:{c}12)/SUMIF({c}5:{c}12,"<>",$B5:$B12)' if 0 else f'=SUM({c}5:{c}{12-j})/SUM($B5:$B{12-j})' for j, c in enumerate('BCDEFGHI')], P, bold=True)
w.head(36, ['After one month', 'Still active']); w.put(37, ['January to March groups', '=SUM(C5:C7)/SUM(B5:B7)'], P); w.put(38, ['May to July groups', '=SUM(C9:C11)/SUM(B9:B11)'], P); w.put(39, ['Newer groups leave', '=IF(B38>B37,"more slowly","faster")'])
w.head(42, ['Value of one subscriber', 'Amount']); w.put(43, ['Gross profit over the first seven months', '=SUM(B33:H33)*Facts!B5*Facts!B6'], D2); w.chart('line', 'Share still active, by month since start', 'B18:I18', [], 'K4') if 0 else None
def act(ms, k_): q = [x for x in su if x[1] in ms and x[1] + k_ <= 8]; return sum(1 for x in q if x[2] is None or x[2] > x[1] + k_) / len(q)
al = range(1, 9); p.expect(E33=act(al, 3), H33=act(al, 6), B37=act([1, 2, 3], 1), B38=act([5, 6, 7], 1), B43=sum(act(al, k_) for k_ in range(7)) * 9.6)

# ------------------------------------------------ 37
p = Project('channel-payback', name='Which marketing channel pays back?', cat='SaaS metrics', level='Intermediate', co='Maple Invoice', pic=['funnel', 'Which|Channel|Pays?'], learn='saas.html',
  brief='The average cost to win a customer looks healthy. The average hides one channel that needs almost two years to earn its money back.',
  skills='CAC, LTV, payback, marketing budget',
  make=['CAC, payback and LTV to CAC for each channel', 'The figures with and without free sign-ups', 'A new split of the same budget'],
  steps=['Add the ad spend and the sales cost of each channel, then divide by new customers.', 'Gross profit a month: average revenue times gross margin.', 'Payback: CAC divided by gross profit a month.', 'Lifetime: one divided by monthly churn. LTV is gross profit a month times lifetime.', 'Work out the average with and without the free channel.', 'Move budget from the weakest channel to the strongest, and say what could go wrong.'],
  traps=['Leaving sales salaries out of CAC. The partner channel looks cheap only because of that.', 'Expecting the next customer to cost the same as the average one. Channels get dearer as you spend more.'],
  check=['The average CAC is {B14}, but {B15} without the free sign-ups', 'Trade fairs take {D9|1} months to pay back and earn {F9|1} for each 1 spent', '{B16|s} has the best LTV to CAC among the paid channels, {B17|1}', 'Customers from social ads leave fastest, so a low CAC there tells only half of the story'],
  ask=['How many months do trade fairs take to pay back?', 'D9', .11])
chn = [('Free search', 0, 6000, 140, 62, .024), ('Search ads', 48000, 12000, 120, 71, .022), ('Social ads', 36000, 4000, 160, 44, .062), ('Partners', 9000, 27000, 60, 96, .015), ('Trade fairs', 58000, 32000, 45, 104, .021)]
p.given('Channels', 'One quarter by channel', 'Revenue is the monthly average for each customer.', ['Channel', 'Ad spend', 'Sales cost', 'New customers', 'Revenue a month', 'Churn a month'], chn, None, ['General', N, N, N, D2, P]); p.facts([('Gross margin', .81, '')])
w = p.work('Payback by channel', 'One row for each channel.', [36, 16, 18, 18, 14, 14], freeze='B5'); w.head(4, ['Channel', 'CAC', 'Gross profit a month', 'Payback, months', 'LTV', 'LTV / CAC'])
for i, x in enumerate(chn): r = 5 + i; c = 'Channels!'; w.put(r, [x[0], f'=({c}B{r}+{c}C{r})/{c}D{r}', f'={c}E{r}*Facts!$B$4', f'=B{r}/C{r}', f'=C{r}/{c}F{r}', f'=E{r}/B{r}'], ['General', N, D2, '0.0', N, '0.0'])
w.head(13, ['Summary', 'Result']); w.put(14, ['Average CAC, all channels', '=SUM(Channels!B5:C9)/SUM(Channels!D5:D9)']); w.put(15, ['Average CAC, paid channels only', '=SUM(Channels!B6:C9)/SUM(Channels!D6:D9)']); w.put(16, ['Best paid channel', '=INDEX(A6:A9,MATCH(MAX(F6:F9),F6:F9,0))']); w.put(17, ['Its LTV / CAC', '=MAX(F6:F9)'], '0.0'); w.put(18, ['Fastest churn', '=INDEX(Channels!A5:A9,MATCH(MAX(Channels!F5:F9),Channels!F5:F9,0))'])
p.expect(D9=2000 / (104 * .81), F9=104 * .81 / .021 / 2000, B14=232000 / 525, B15=226000 / 385, B18='Social ads')

# ------------------------------------------------ 38
p = Project('sales-pipeline', name='How much of the pipeline is real?', cat='Forecasting', level='Intermediate', co='Aspen Cloud Services', pic=['desk', 'Is the Pipeline Real?'], learn='airevenue.html',
  brief='The sales director promises 1.2 million next quarter from 45 open deals. Some have not moved for months. Finance needs a number it can plan with.',
  skills='Weighted pipeline, data rules, forecasting',
  make=['A weighted forecast for the first quarter of 2027', 'The deals you removed and the rule you used', 'A question for the sales director on three large deals'],
  steps=['Use the win rates from last year’s closed deals, by stage. Do not use the rates the salespeople typed.', 'Mark a deal as stale if nobody touched it for more than 45 days.', 'Mark a deal as out if its closing date has passed or falls after the quarter.', 'Weight each remaining deal: amount times the win rate of its stage.', 'Add up by stage. Compare with the promise and with the quarter’s target.', 'Look at how much depends on the three largest deals.'],
  traps=['Adding up all open deals. That is a wish list.', 'Trusting a closing date that lies in the past. The deal is not closed and the date was not updated.'],
  check=['The 45 deals add up to {B56}', '{B58} deals are stale and {B59} have a closing date outside the quarter', 'The weighted forecast is {B57}', 'The three largest deals that count make up {B60|P} of it. What happens if one slips by a month?'],
  ask=['What is your weighted forecast?', 'B57', 5])
rn = random.Random(38); sg = ['First call', 'Demo', 'Proposal', 'Contract']; dl = []; TD = D(2026, 12, 31)
for i in range(45):
    st = rn.choices(sg, [12, 14, 12, 7])[0]; am = rn.choice([8, 12, 15, 18, 22, 28, 35, 48, 62, 85]) * 1000
    cl = D(2027, 1, 5) + dt.timedelta(days=rn.randrange(82)) if rn.random() < .76 else rn.choice([TD - dt.timedelta(days=rn.randrange(5, 50)), D(2027, 4, 5) + dt.timedelta(days=rn.randrange(60))])
    dl.append((f'D{i+1:02d}', st, am, cl, TD - dt.timedelta(days=rn.randrange(2, 40) if rn.random() < .72 else rn.randrange(48, 140)), rn.choice([.3, .5, .6, .75, .9])))
p.given('Deals', '45 open deals on 31 December 2026', 'The last column is what the salesperson typed.', ['Deal', 'Stage', 'Amount', 'Closing date', 'Last contact', 'Salesperson’s chance'], dl, [10, 14, 13, 15, 15, 18], ['General', 'General', N, DT, DT, '0%'])
p.given('History', 'What happened to last year’s deals', 'Deals that reached each stage, and how many were won in the end.', ['Stage', 'Reached it', 'Won'], [('First call', 310, 31), ('Demo', 180, 30), ('Proposal', 96, 29), ('Contract', 41, 27)], [16, 14, 12]); p.facts([('Today', TD, ''), ('Last day of the quarter', D(2027, 3, 31), ''), ('Stale after, days without contact', 45, ''), ('Target for the quarter', 210000, '')])
w = p.work('Weighted forecast', 'One row for each deal, then the summary.', [44, 14, 16, 14, 16], freeze='B5'); w.head(4, ['Deal', 'Stale?', 'Outside the quarter?', 'Win rate', 'Weighted amount'])
for i, x in enumerate(dl): r = 5 + i; w.put(r, [x[0], f'=IF(Facts!$B$4-Deals!E{r}>Facts!$B$6,1,0)', f'=IF(OR(Deals!D{r}<Facts!$B$4,Deals!D{r}>Facts!$B$5),1,0)', f'=INDEX(History!C$5:C$8,MATCH(Deals!B{r},History!A$5:A$8,0))/INDEX(History!B$5:B$8,MATCH(Deals!B{r},History!A$5:A$8,0))', f'=IF(B{r}+C{r}=0,Deals!C{r}*D{r},0)'], ['General', '0', '0', P, N])
w.head(55, ['Summary', 'Result']); w.put(56, ['All open deals', '=SUM(Deals!C5:C49)']); w.put(57, ['Weighted forecast', '=SUM(E5:E49)'], bold=True); w.put(58, ['Stale deals', '=SUM(B5:B49)'], '0'); w.put(59, ['Deals outside the quarter', '=SUM(C5:C49)'], '0'); w.put(60, ['Share of the three largest', '=(LARGE(E5:E49,1)+LARGE(E5:E49,2)+LARGE(E5:E49,3))/B57'], P); w.put(61, ['Forecast less target', '=B57-Facts!B7']); w.head(64, ['By stage', 'Weighted'])
for i, s_ in enumerate(sg): w.put(65 + i, [s_, f'=SUMIF(Deals!B$5:B$49,A{65+i},E$5:E$49)'])
rt38 = dict(zip(sg, [.1, 30 / 180, 29 / 96, 27 / 41])); ok = [a * rt38[s_] for _, s_, a, c, l_, _p in dl if (TD - l_).days <= 45 and TD <= c <= D(2027, 3, 31)]; p.expect(B57=sum(ok), B56=sum(x[2] for x in dl), B60=sum(sorted(ok)[-3:]) / sum(ok), B58=sum((TD - x[4]).days > 45 for x in dl))

# ------------------------------------------------ 48
p = Project('messy-sales', name='Clean a messy sales export', cat='Data', level='Beginner', co='Sundial Stationery', pic=['database', 'Clean the Messy|File'], learn='aipq.html',
  brief='The export has 160 lines, nine ways to write four regions, amounts stored as text and orders that appear twice. The sales meeting is in an hour.',
  skills='Text functions, duplicates, data checks',
  make=['A clean table with region, amount and a duplicate mark', 'Sales by region from the clean data', 'The size of the mistake if nobody had cleaned it'],
  steps=['Keep the export as it is. Do your work on a separate sheet, so you can always go back.', 'Clean the region: TRIM takes out extra spaces. Then look it up in the Names sheet.', 'Turn the amount into a number: take out the comma with SUBSTITUTE, then use VALUE.', 'Mark a line as a duplicate if the same order number appeared above it.', 'Add sales by region and leave the duplicates out.', 'Prove it: the regions must add up to the clean total.'],
  traps=['Deleting duplicate lines from the export. Mark them, so that someone can check your work.', 'Removing negative amounts. They are returns and belong in the total.'],
  check=['{B173} lines are duplicates, worth {B174}', 'Clean sales are {B175}', '{B177|s} is the largest region, with {B178}', 'A plain SUM on the export adds only the amounts stored as numbers and gives {B176}. Did you notice before you cleaned it?'],
  ask=['What are clean sales in total?', 'B175', .6])
rn = random.Random(48); var = {'North': ['North', 'north ', 'NORTH'], 'South': ['South', ' South', 'Sth'], 'East': ['East', 'EAST '], 'West': ['West']}; od = []
for i in range(152): rg = rn.choices(list(var), [4, 3, 2.5, 2])[0]; am = round(rn.uniform(60, 2400), 2) * (-1 if rn.random() < .05 else 1); od.append([f'SO-{4001+i}', D(2026, 11, 1) + dt.timedelta(days=i * 30 // 152), rg, rn.choice(var[rg]), round(am, 2)])
rows = [x[:] for x in od]
for x in rn.sample(od, 8): rows.insert(rows.index(x) + rn.randrange(1, 5), x[:])
exp = [(a, d, v, f'{am:,.2f}' if rn.random() < .45 else am) for a, d, _, v, am in rows]
p.given('Export', 'The export, exactly as it arrived', '160 lines for November 2026. Do not change this sheet.', ['Order', 'Date', 'Region', 'Amount'], exp, [14, 14, 14, 14], ['General', DT, 'General', D2])
nm = sorted({v.strip().lower() for vs in var.values() for v in vs}); full = {v.strip().lower(): k_ for k_, vs in var.items() for v in vs}
p.given('Names', 'One name for each region', 'Capital letters do not matter in a lookup.', ['In the export', 'Correct name'], [(x, full[x]) for x in nm], [18, 18])
w = p.work('Clean table', 'One row for each line of the export.', [46, 14, 14, 14], freeze='B5'); w.head(4, ['Order', 'Region', 'Amount', 'Duplicate?'])
for i, x in enumerate(exp): r = 5 + i; w.put(r, [x[0], f'=VLOOKUP(TRIM(Export!C{r}),Names!$A$5:$B${4+len(nm)},2,FALSE)', f'=IF(ISNUMBER(Export!D{r}),Export!D{r},VALUE(SUBSTITUTE(Export!D{r},",","")))', f'=IF(COUNTIF(Export!A$5:A{r},Export!A{r})>1,1,0)'], ['General', 'General', D2, '0'])
w.head(172, ['Summary', 'Result']); w.put(173, ['Duplicate lines', '=SUM(D5:D164)'], '0'); w.put(174, ['Their amount', '=SUMIF(D5:D164,1,C5:C164)']); w.put(175, ['Clean sales', '=SUMIF(D5:D164,0,C5:C164)'], bold=True); w.put(176, ['Plain SUM on the export', '=SUM(Export!D5:D164)']); w.put(177, ['Largest region', '=INDEX(A181:A184,MATCH(MAX(B181:B184),B181:B184,0))']); w.put(178, ['Its sales', '=MAX(B181:B184)']); w.head(180, ['Region', 'Clean sales', 'Share'])
for i, s_ in enumerate(var): w.put(181 + i, [s_, f'=SUMIFS(C$5:C$164,B$5:B$164,A{181+i},D$5:D$164,0)', f'=B{181+i}/B$185'], ['General', N, P])
w.put(185, ['Total', '=SUM(B181:B184)', '=SUM(C181:C184)'], ['General', N, P], bold=True); w.put(186, ['Equals clean sales?', K('=IF(B185="","",IF(ABS(B185-B175)<0.01,"Yes","No, look again"))')])
p.expect(B175=sum(x[4] for x in od), B173=8, B181=sum(x[4] for x in od if x[2] == 'North'), B176=sum(x[3] for x in exp if not isinstance(x[3], str)))

# ------------------------------------------------ 49
p = Project('stock-abc', name='Which stock deserves your time?', cat='Working capital', level='Beginner', co='Cedar Point Hardware', pic=['blocks', 'Which|Stock|Matters?'], learn='costs.html',
  brief='A hardware shop counts all 40 items every month. A few of them matter a lot, and some will sit on the shelf for more than a year.',
  skills='ABC analysis, stock cover, slow stock',
  make=['An A, B or C for each item', 'Months of stock for each item', 'A list of slow items and the cash inside them'],
  steps=['Yearly use in money: units sold in a year times unit cost.', 'Share of the total for each item.', 'Running share: add the shares of all items that are at least as large. SUMIF does it without sorting.', 'A is the first 80%, B the next 15% and C the rest.', 'Months of stock: units on hand divided by units sold in a month.', 'Mark items with more than nine months of stock and add up what they cost.'],
  traps=['Sorting by unit cost. A cheap item that sells every hour can be an A.', 'Dropping every slow item. Ask first if customers buy it together with something else.'],
  check=['{B50} of the 40 items make up the first 80% of use. Count these every month', '{B52} items are C. Count them twice a year', '{B53} items have more than nine months of stock', 'They hold {B54} of cash, which is {B55|P} of all stock'],
  ask=['How much cash sits in items with more than nine months of stock?', 'B54', 5])
rn = random.Random(49); nmz = ['Wood screws', 'Paint, white 5 l', 'Garden hose', 'LED bulb', 'Drill bits', 'Hammer', 'Door hinge', 'Sandpaper', 'Work gloves', 'Tape measure', 'Wall plugs', 'Padlock', 'Extension lead', 'Silicone', 'Paint roller', 'Cordless drill', 'Ladder', 'Tool box', 'Saw', 'Pliers', 'Cable ties', 'Duct tape', 'Bucket', 'Spirit level', 'Wrench set', 'Batteries', 'Light switch', 'Socket', 'Pipe fitting', 'Tap', 'Shower head', 'Shelf bracket', 'Curtain rail', 'House number', 'Letter box', 'Door bell', 'Smoke alarm', 'Heater', 'Fan', 'Snow shovel']
it = []
for i, n_ in enumerate(nmz): c_ = round(rn.choice([1.2, 2.5, 4, 7, 12, 19, 34, 58]) * rn.uniform(.8, 1.2), 2); u_ = int(rn.choice([60, 120, 260, 700, 1500, 3200]) * rn.uniform(.7, 1.3)); mth = rn.uniform(1, 3.5) if rn.random() < .78 else rn.uniform(10, 26); it.append((n_, u_, c_, max(4, round(u_ / 12 * mth))))
p.given('Items', '40 items', 'Units sold in 2026 and units on hand today.', ['Item', 'Units sold', 'Unit cost', 'On hand'], it, [22, 14, 13, 13], ['General', N, D2, N]); p.facts([('A items reach', .80, 'of yearly use', '0%'), ('B items reach', .95, 'of yearly use', '0%'), ('Slow if more than, months', 9, '')])
w = p.work('ABC and stock cover', 'One row for each item.', [40, 15, 13, 13, 10, 15, 15, 13], freeze='B5'); w.head(4, ['Item', 'Yearly use', 'Share', 'Running share', 'Class', 'Months of stock', 'Stock at cost', 'Slow?'])
for i, x in enumerate(it): r = 5 + i; w.put(r, [x[0], f'=ROUND(Items!B{r}*Items!C{r},2)', f'=B{r}/SUM(B$5:B$44)', f'=SUMIF(B$5:B$44,">="&B{r})/SUM(B$5:B$44)', f'=IF(D{r}-C{r}<Facts!$B$4,"A",IF(D{r}-C{r}<Facts!$B$5,"B","C"))', f'=Items!D{r}/(Items!B{r}/12)', f'=Items!D{r}*Items!C{r}', f'=IF(F{r}>Facts!$B$6,1,0)'], ['General', N, P, P, 'General', '0.0', N, '0'])
w.put(45, ['Total', '=SUM(B5:B44)', '=SUM(C5:C44)', None, None, None, '=SUM(G5:G44)', '=SUM(H5:H44)'], ['General', N, P, P, 'General', '0.0', N, '0'], bold=True); w.head(49, ['Summary', 'Result'])
for i, c in enumerate('ABC'): w.put(50 + i, [f'Items in class {c}', f'=COUNTIF(E5:E44,"{c}")'], '0')
w.put(53, ['Slow items', '=H45'], '0'); w.put(54, ['Cash in slow items', '=SUMIF(H5:H44,1,G5:G44)'], bold=True); w.put(55, ['Share of all stock', '=B54/G45'], P)
us = sorted((u_ * c_ for _, u_, c_, _h in it), reverse=True); run_, na, nb = 0, 0, 0
for v in us: na += run_ / sum(us) < .8; nb += .8 <= run_ / sum(us) < .95; run_ += v
p.expect(B50=na, B51=nb, B54=sum(h * c_ for _, u_, c_, h in it if h / u_ * 12 > 9))

# ------------------------------------------------ 50
p = Project('power-bill', name='Is the power bill fixed or variable?', cat='Forecasting', level='Intermediate', co='Ironbark Foundry', pic=['scale', 'Fixed Cost or Variable?'], learn='forecasting.html',
  brief='The electricity bill moves every month. The budget holds it flat. Two years of bills and machine hours can split it into a fixed part and a part for each hour.',
  skills='High-low method, regression, R squared',
  make=['Fixed cost and cost per machine hour, by two methods', 'A budget for a month with 1,500 machine hours', 'One sentence on why the two methods differ'],
  steps=['High-low: take the months with the most and the fewest hours. The change in cost divided by the change in hours is the cost per hour.', 'Fixed cost is what remains in either month.', 'Regression uses all months: SLOPE gives the cost per hour and INTERCEPT the fixed part.', 'RSQ says how much of the change in cost follows machine hours.', 'Look at the largest gap between bill and line. Find out what happened in that month.', 'Leave out that month and run the regression again. Use the second result for the budget.'],
  traps=['Trusting high-low when one of its two months was unusual. It uses only two bills.', 'Using the line far outside the hours you have seen.'],
  check=['High-low gives {B8|2} an hour. It uses the month with the wrong bill', 'With all 24 months, regression gives {B12|2} an hour and an R squared of {B14|X}', 'Without month {B17}, it gives {B20|2} an hour, {B21} fixed and an R squared of {B22|X}', 'A month with 1,500 hours should cost {B23}. High-low would say {B24}'],
  ask=['What should a month with 1,500 machine hours cost, without the unusual month?', 'B23', 5])
rn = random.Random(50); hr = [1120, 1240, 1310, 1420, 1510, 1580, 1490, 1190, 1450, 1540, 1470, 1080, 1160, 1280, 1390, 1460, 1560, 1690, 1530, 1220, 1480, 1590, 1500, 1110]; co = [round((9200 + 11.4 * h + rn.gauss(0, 420)) / 10) * 10 for h in hr]; co[17] += 6400
p.given('Bills', '24 months', 'Month 18 was read from an estimated meter and corrected later.', ['Month', 'Machine hours', 'Electricity bill'], [(i + 1, h, c_) for i, (h, c_) in enumerate(zip(hr, co))], [12, 16, 18], ['0', N, N]); p.facts([('Machine hours to budget for', 1500, '')])
w = p.work('Fixed and variable', 'High-low, then regression.', [50, 16, 16, 16]); w.head(4, ['High-low', 'Hours', 'Bill']); q = 'Bills!'
w.put(5, ['Month with the most hours', f'=MAX({q}B5:B28)', f'=INDEX({q}C5:C28,MATCH(B5,{q}B5:B28,0))']); w.put(6, ['Month with the fewest hours', f'=MIN({q}B5:B28)', f'=INDEX({q}C5:C28,MATCH(B6,{q}B5:B28,0))']); w.put(8, ['Cost per hour', '=(C5-C6)/(B5-B6)'], D2); w.put(9, ['Fixed cost', '=C6-B8*B6'])
w.head(11, ['Regression, all 24 months', 'Result']); w.put(12, ['Cost per hour', f'=SLOPE({q}C5:C28,{q}B5:B28)'], D2); w.put(13, ['Fixed cost', f'=INTERCEPT({q}C5:C28,{q}B5:B28)']); w.put(14, ['R squared', f'=RSQ({q}C5:C28,{q}B5:B28)'], D2); w.put(16, ['Largest gap from the line', '=MAX(C30:C53)']); w.put(17, ['In month', '=INDEX(A30:A53,MATCH(B16,C30:C53,0))'], '0')
w.head(19, ['Regression without that month', 'Result']); w.put(20, ['Cost per hour', '=SLOPE(D30:D53,B30:B53)'], D2, bold=True); w.put(21, ['Fixed cost', '=INTERCEPT(D30:D53,B30:B53)']); w.put(22, ['R squared', '=RSQ(D30:D53,B30:B53)'], D2); w.put(23, ['Budget for the month', '=B21+B20*Facts!B4'], bold=True); w.put(24, ['The same month by high-low', '=B9+B8*Facts!B4'])
w.head(29, ['Month', 'Hours', 'Gap from the line', 'Bill, empty for the unusual month'])
for i in range(24): r = 30 + i; w.put(r, [i + 1, f'={q}B{5+i}', f'=ABS({q}C{5+i}-$B$13-$B$12*B{r})', f'=IF(A{r}=$B$17,"",{q}C{5+i})'], ['0', N, N, N])
def ols(x, y): mx, my = sum(x) / len(x), sum(y) / len(y); b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x); return b, my - b * mx
b1 = ols(hr, co); b2 = ols(hr[:17] + hr[18:], co[:17] + co[18:]); p.expect(B12=b1[0], B20=b2[0], B21=b2[1], B23=b2[1] + 1500 * b2[0], B17=18)
