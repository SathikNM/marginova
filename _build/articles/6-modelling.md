=== three-statements-link
pic: puzzle | How the Statements Link
cat: Financial modelling
svc: financial-modelling
title: How the three financial statements link, using one change of 10
line: Raise depreciation by 10 and cash goes up by 2.5. If you can explain why, you understand the links.
seo: How the Three Financial Statements Link: Example | Marginova || How the three financial statements link, explained by following one change of 10 in depreciation through profit, cash flow and the balance sheet.
sum: 10*.25=2.5; 10-2.5=7.5; -7.5+10=2.5; 2.5-10=-7.5; 100*.75~75; 100-40=60; 60*.25=15; 60-15=45

Profit and loss, cash flow and balance sheet are three views of the same events. The best way to see how they connect is to change one number and follow it. Interviewers ask this question all the time, for the same reason.

## Follow 10 of extra depreciation

The tax rate is 25%, and tax is paid in the same period.

**Profit and loss.** Costs rise by 10. Profit before tax falls by 10, tax falls by 2.5, and net profit falls by **7.5**.

**Cash flow.** It starts from net profit: −7.5. Depreciation is not a payment, so add back the 10. Cash rises by **2.5**, which is the tax you did not pay.

**Balance sheet.**

|= The balance sheet after the change
|Item|Change
|Cash|+2.5
|Equipment|−10.0
|*Total assets|−7.5
|Retained earnings|−7.5
|*Total equity and debts|−7.5

Both sides move by 7.5, so it balances.

## The five links to remember

1. **Net profit** goes to the top of the cash flow statement, and into retained earnings.
2. **Depreciation** lowers profit, is added back in cash flow, and reduces equipment.
3. **Changes in receivables, stock and payables** come from two balance sheets and explain why cash differs from profit.
4. **Capital spending and loans** go through cash flow and change the balance sheet, without touching profit on the day.
5. **Closing cash** in the cash flow statement is the cash on the balance sheet.

The last one is your test. If it holds without any correcting entry, the model is linked.

## Try a second one

You sell goods for 100 on credit. They cost 40, and you had already paid for them. Tax is 25%, still unpaid.

- Profit before tax rises by 60, tax is 15, and net profit is +45.
- In cash flow: +45, less 100 of receivables, plus 40 of stock, plus 15 of tax owed. Cash changes by **zero**.
- On the balance sheet: receivables +100 and stock −40 make assets +60. Tax owed +15 and retained earnings +45 make +60.

You have made a profit of 45 and not received anything. This is the difference between profit and cash in one line.

## Build it in this order

1. Profit and loss down to operating profit.
2. Fixed assets, working capital and debt, each on its own small schedule.
3. Interest and tax.
4. Balance sheet, with every line except cash.
5. Cash flow, made from the changes.
6. Cash, linked from the cash flow into the balance sheet.

Then add the check: assets less equity and debts, for every period, showing zero.

## When it does not balance

Look at the size of the difference. If it equals a line in the model, that line is missing from the cash flow. If it is exactly double, a sign is wrong. If it grows each period, the mistake is in a running total, such as retained earnings.

> See the links move in the [statement linker](agent-statement-linker.html), or build a full model in the free [Three Statement Modelling course](threestatement.html).

=== model-structure
pic: blocks | Structure Your Model
cat: Financial modelling
svc: financial-modelling
title: How to structure a financial model so other people can use it
line: Inputs, calculations and results, on separate sheets, in that order.
seo: Financial Model Structure: Best Practice Layout | Marginova || Financial model best practice: a clear layout with inputs, calculations and outputs, ten rules for formulas, and a five-minute test before you share it.
sum: 12*5=60

A model succeeds when a colleague can open it, change an assumption and trust the answer without calling you. That depends on structure far more than on clever formulas.

## The layout

|~ Six sheets that suit most companies
|Sheet|What it holds|Who changes it
|Cover|Purpose, version, date, owner, how to use it|Owner
|Inputs|Every assumption, with its source|Users
|Calculations|Revenue, costs, people, assets, debt|Nobody, without a review
|Statements|Profit, balance sheet, cash flow|Nobody
|Outputs|One page of results and charts|Nobody
|Checks|All tests, with one overall result|Nobody

Information flows one way, from left to right. When a result on the Outputs sheet feeds back into Calculations, trouble starts.

## Ten rules for the cells

1. **Each input appears once.** If the tax rate is typed in three places, two of them will be wrong next year.
2. **No typed numbers in formulas.** Write =B5*Tax, never =B5*0.25.
3. **One formula for each row,** copied across all periods. An exception in month seven will never be found.
4. **The same column is the same month** on every sheet.
5. **Colour the inputs.** Blue text for typed values and black for formulas is a common custom.
6. **Write the unit** beside every row: thousands, %, days, people.
7. **Keep formulas short.** If you cannot read one aloud, split it over two rows.
8. **Use positive numbers** for costs or negative ones, and stick to your choice.
9. **Avoid hidden sheets** and links to other files.
10. **Leave notes** where you made a judgement, saying why.

## Decide the size before you start

Use months if you need to manage cash, and years if you want to value a business. Five years of months is 60 columns, which is as many as most people can handle. Model in detail what moves the result, and use one line for the rest. A model with 40 kinds of office cost and one line for revenue has its effort in the wrong place.

## Put the checks where people see them

Typical tests are: the balance sheet balances, cash matches, totals agree, no stock is negative, and the loan never goes below zero. Combine them into a single cell that says OK or ERROR, and show that cell at the top of every sheet.

## The five-minute test

Give the file to someone who has never seen it, and ask three things:

- Where do I change the price?
- What happens to cash if customers pay 15 days later?
- Which number should I look at first?

If they can answer without help, share it. If not, write down where they got lost and fix that place. It is almost always a missing label.

## Templates are a start

A ready-made model saves days, but it also brings somebody else's logic. Before you use one, change each important input and see whether the result moves in the direction you expect.

> Practise repair work on the [broken model project](projects.html#broken-model), and use the [seven checks](article-model-checks.html) on whatever you inherit.

=== excel-formulas-fpa
pic: grid | 12 Excel Formulas for FP&A
cat: Excel
svc: financial-modelling
title: The 12 Excel formulas that do most FP&A work
line: What each one is for, a line to copy, and the mistake that catches people.
seo: 12 Excel Formulas for FP&A, with Examples | Marginova || The 12 Excel formulas FP&A analysts use most: SUMIFS, XLOOKUP, EOMONTH, IFERROR, SUMPRODUCT and more, each with an example to copy and a common mistake.
sum: 500*40+300*25=27,500; 27500/800=34.4; 500+300=800

You can do nearly all planning and reporting with a dozen formulas. Learn these well before you look at anything exotic.

|~ The list, with an example for each
|Formula|Use it to|Example
|SUMIFS|Add up ledger lines by account and month|=SUMIFS(Amount, Account, $A5, Month, C$1)
|XLOOKUP|Fetch a value from a list|=XLOOKUP(A5, Codes, Names, "Missing")
|INDEX and MATCH|The same, in older versions|=INDEX(Names, MATCH(A5, Codes, 0))
|IF|Choose between two results|=IF(B5>B6, "Over", "OK")
|MIN and MAX|Set limits|=MAX(0, Floor-Cash)
|EOMONTH|Move through month ends|=EOMONTH(B1, 1)
|SUMPRODUCT|Weighted averages|=SUMPRODUCT(Units, Price)/SUM(Units)
|IFERROR|Handle an expected error|=IFERROR(B5/B6, 0)
|ROUND|Control decimals in reports|=ROUND(B5, 0)
|COUNTIFS|Count, and find duplicates|=COUNTIFS(Invoice, A5)
|TEXT|Put numbers into sentences|="Sales were "&TEXT(B5, "#,##0")
|LET|Name the parts of a long formula|=LET(gap, B5-C5, gap/C5)

## The three to master first

**SUMIFS** builds a report from raw data. Put account names down the side and months across the top, write one formula with the right dollar signs, and copy it everywhere. The sign before the letter fixes the column, and the sign before the number fixes the row. That is why the example has $A5 and C$1.

**XLOOKUP** replaces most lookups. Always fill in the fourth part, so that a missing code says “Missing” instead of breaking the sheet.

**SUMPRODUCT** gives a true average. You sell 500 units at 40 and 300 at 25. The simple average price is 32.5. The real one is 27,500 ÷ 800 = 34.4.

## Mistakes that catch people

- **IFERROR hides real errors.** Use it when you know why an error can occur, such as dividing by a zero budget. Wrapped around everything, it turns a broken link into a silent zero.
- **Numbers stored as text.** SUMIFS ignores them. If a total is too low, check that the cells are aligned to the right.
- **Spaces at the end of names.** “Travel ” and “Travel” do not match. TRIM removes the extra space.
- **ROUND inside the calculation.** Round only for display. Otherwise your totals will be out by one or two.
- **Dates that only look like dates.** Test one with =ISNUMBER(B1).

## Good company for formulas

A PivotTable answers a quick question faster than any formula. Power Query is better if you clean the same export every month. And turning your data into a Table with Ctrl+T means that new rows are included automatically.

## How to practise

Take a ledger export with a few hundred lines. Build a profit and loss account by month with SUMIFS, add names with XLOOKUP, and check that the total matches the export. If you can do that in 20 minutes, you are ready for most junior analyst tests.

> The free [Excel for FP&A course](excel.html) has a file for each lesson. Then try the [duplicate finder](agent-duplicate-finder.html) on your own payments.

=== circular-interest
pic: bug | Fix Circular Interest
cat: Financial modelling
svc: financial-modelling
title: Circular interest in a model: why it happens and three ways to fix it
line: Interest depends on debt, debt depends on cash, and cash depends on interest.
seo: Circular Reference in Interest: How to Fix It | Marginova || Why interest causes a circular reference in a financial model, three ways to fix it, and a worked example that shows how small the difference usually is.
sum: 1000*.08=80; (1000+800)/2*.08=72; 80-72=8; 200*.08/2=8; 1000-280~720; 280-80~200

A circular reference appears when a formula depends on its own result. In financial models, the usual culprit is interest on an average loan balance. Excel shows a warning, and many people switch on iterative calculation to make it go away. There are better answers.

## How the circle forms

1. Interest is calculated on the average of the opening and closing loan.
2. The closing loan depends on how much cash is left to repay it.
3. The cash left depends on the interest.

Everything is logical, and nothing can be calculated first.

## Why iteration is risky

Iterative calculation tells Excel to go round the circle until the answer settles. It works until one cell shows an error. Then the error travels round the circle and stays, even after you correct the cause. The setting also depends on which file you open first, so a colleague may see different numbers from yours. And real mistakes elsewhere no longer cause a warning.

## Fix 1: use the opening balance

The loan starts the year at 1,000 and ends at 800. The rate is 8%.

|= Interest by method. Illustrative figures.
|Method|Sum|Interest
|Average balance|900 × 8%|72
|Opening balance|1,000 × 8%|80

The difference is 8 on a loan of 1,000. For most decisions it does not matter, and the model becomes simple and stable. Use this one unless you have a reason not to.

## Fix 2: use shorter periods

Model by month and charge interest on the opening balance of each month. The error shrinks, because the balance moves little within a month. This is also how most banks work out interest, so the result is closer to the real bill.

## Fix 3: solve the circle

When a lender needs the average method, you can work out the answer with algebra. If all spare cash goes to repayment:

**Interest = rate × (opening loan − cash before interest ÷ 2) ÷ (1 − rate ÷ 2)**

Put cash available before interest in the formula, and you get the same result as the iteration, without a circle. Add a check beside it: rate × average loan should equal interest. Remember to limit the repayment, so that the loan never falls below zero.

Some models use a macro that copies the interest and pastes it as a value until it stops changing. It works, but the file then depends on someone pressing a button.

## Circles you should not solve

Not every circle is about interest. If Excel warns you after a small edit, you have probably added a total to its own range, or linked a cell to itself through another sheet. Use Formulas, Error Checking, Circular References to find the cell. Fix the mistake. Never switch on iteration to silence it.

## If you inherit a circular model

Look for a switch, usually on the Inputs sheet, that turns the circle off. Turn it off, write down the results, turn it on and compare. If there is no switch, add one, so that you can clear an error without rebuilding the loan section.

> Test your repayments with the [loan agent](agent-loan-agent.html), and see how a full [debt schedule](article-debt-schedule.html) is built.

=== sensitivity-analysis
pic: levers | What Moves the Result?
cat: Financial modelling
svc: financial-modelling
title: Sensitivity analysis: find the two inputs that matter
line: A 5% change in price moves this profit by half. A 5% change in rent barely shows.
seo: Sensitivity Analysis in Excel, with Example | Marginova || Sensitivity analysis step by step: change one input at a time, rank the effects, then build a two-way Excel data table for price and volume. With figures.
sum: 100-60~40; 40*10000~400,000; 400000-300000=100,000; 5*10000=50,000; 3*10000=30,000; 40*500=20,000; 300000*.05=15,000; 60000*.05=3,000; 35*9000-300000=15,000; 35*10000-300000=50,000; 35*11000-300000~85,000; 40*9000-300000=60,000; 40*11000-300000~140,000; 45*9000-300000~105,000; 45*10000-300000~150,000; 45*11000-300000~195,000

Every plan has 30 assumptions, and two or three of them decide the outcome. Sensitivity analysis finds them. Then you can spend your time on those and stop arguing about the rest.

## Step 1: change one thing at a time

A product sells at 100 and costs 60. The plan is 10,000 units, with fixed costs of 300,000, of which 60,000 is rent. Profit is 100,000.

Make each input 5% worse and write down what happens.

|= Effect on profit of a 5% change. Illustrative figures.
|Input|Change in profit
|Price|−50,000
|Unit cost|−30,000
|Units sold|−20,000
|All fixed costs|−15,000
|Rent only|−3,000

Sorted from largest to smallest and drawn as bars, this becomes a **tornado chart**. The message is plain. Price deserves the most care, and the rent negotiation can wait.

## Step 2: use realistic ranges

A flat 5% is fair, but life is not. Your price may be fixed by contract, while volume could easily be 20% lower. Run the list again with the range you really expect for each input. The order may change, and this second list is the one to act on.

## Step 3: combine the top two

|= Profit by price and units, in thousands
|Price|9,000 units|10,000 units|11,000 units
|95|15|50|85
|100|60|100|140
|105|105|150|195

Now you can answer useful questions. If a price of 105 costs you 10% of your volume, you still earn 105, which is more than today's 100. If a price of 95 brings 10% more units, you earn 85, which is less.

## Build the table in Excel

1. In the top left corner of an empty grid, link to the profit cell.
2. Type prices down the side and units across the top.
3. Select the whole grid, then choose Data, What-If Analysis, Data Table.
4. For the row input, choose the units cell. For the column input, choose the price cell.

Both input cells must be on the same sheet as the table. If all results are identical, calculation is probably set to “automatic except for data tables”.

## Sensitivity or scenario?

A sensitivity changes one or two inputs, and shows which matter. A [scenario](article-scenario-planning.html) changes many inputs together, and describes a possible year. Start with the first to know what belongs in the second.

## Use it to decide

- **Find the break point.** At what price does profit reach zero? Here it is 90. Ask how likely that is.
- **Check the top assumption hardest.** Look for contracts, past data or a small test. One afternoon spent on price is worth more than a week spent on rent.
- **Show it to the board.** One tornado chart tells directors what they are betting on.

If the most important input is also the one you know least about, say so in the first paragraph of your paper. This is the most honest sentence in any business case.

> Rank your inputs with the [sensitivity ranker](agent-sensitivity-ranker.html).

=== debt-schedule
pic: tower | Build a Debt Schedule
cat: Financial modelling
svc: financial-modelling
title: How to build a debt schedule, with the first two months worked out
line: Every payment is part interest, part loan. Only one of them is a cost.
seo: Debt Schedule in Excel: Loan Example with PMT | Marginova || Build a debt schedule or loan amortisation table in Excel: the PMT formula, two months worked out, equal payment vs equal principal, and covenant checks.
sum: 100000*.12/12=1,000; 100000*.01/(1-1.01**-12)=8,884.88; 8884.88-1000=7,884.88; 100000-7884.88=92,115.12; 92115.12*.01=921.15; 8884.88-921.15=7,963.73; 92115.12-7963.73=84,151.39; 8884.88*12-100000=6,618.56; 100000/12~8,333.33; 8333.33+1000=9,333.33; 1000*(12+1)/2=6,500; 8333.33+83.33~8416.66

A debt schedule lists every loan payment and splits it into interest and principal. You need it for three things: interest in the profit and loss account, repayments in the cash flow, and the balance you still owe.

## The example

A company borrows 100,000 for 12 months at 12% a year, with equal monthly payments. The monthly rate is 1%. In Excel:

=PMT(1%, 12, -100000) gives **8,884.88**

|= The first two months. Illustrative figures.
|Month|Opening balance|Interest|Principal|Payment|Closing balance
|1|100,000.00|1,000.00|7,884.88|8,884.88|92,115.12
|2|92,115.12|921.15|7,963.73|8,884.88|84,151.39

Each month follows the same four steps: interest is the opening balance × 1%, principal is the payment less interest, closing is opening less principal, and next month starts from there. After 12 months the balance is zero, and the total interest is about 6,618.56.

## Where each number goes

- **Interest** is a cost in the profit and loss account.
- **Principal** is not a cost. It appears only in the cash flow and on the balance sheet.
- **Closing balance** is a liability. Show the part due within 12 months separately.

People often put the whole payment in the profit and loss account. Doing that here would understate profit by 7,884.88 in the first month.

## Two ways to repay

|= Equal payments or equal principal
||Equal payments|Equal principal
|First payment|8,884.88|9,333.33
|Total interest|6,618.56|6,500.00
|Pattern|Same every month|Starts high, then falls

Equal principal costs slightly less because you repay faster. It also asks for more cash at the start, when a new project usually has the least. Some loans add a **grace period**, in which you pay only interest, or a **balloon**, a large final payment. Read the agreement and copy its calendar exactly.

## Details that cause differences with the bank

- **Days.** Many banks count real days and divide by 360 or 365. A month of 31 days costs more than one of 28.
- **Fees.** An arrangement fee of 1% makes the loan more expensive than its rate. Under IFRS and US GAAP, such fees are generally spread over the life of the loan.
- **Variable rates.** Keep the rate in its own row for each period, so you can test a rise of two points.
- **Payment dates.** A payment on the 5th belongs to that week in a 13-week forecast.

## Several loans

Use one block for each loan, all with the same layout, and a summary that adds them up. Then connect the summary to the statements. Do not merge loans with different rates into an average.

## Add the lender's tests

Under the schedule, calculate the ratios in your loan agreement for every future quarter. If one comes close to the limit in nine months, you have time to talk. Lenders appreciate a call in advance far more than an explanation afterwards.

> Get a full table from the [loan calculator](agent-loan-agent.html), then test your limits with the [covenant checker](agent-covenant-checker.html).

=== revenue-model
pic: magnet | Build a Revenue Model
cat: Financial modelling
svc: financial-modelling
title: How to build a revenue model for five kinds of business
line: Replace “sales grow by 10%” with the things that really produce a sale.
seo: How to Build a Revenue Model: 5 Examples | Marginova || Build a revenue forecast from drivers. Five worked formulas for an online shop, subscriptions, services, a clinic and a factory, plus four plan checks.
sum: 40000*.025=1,000; 1000*60=60,000; 200+20-6=214; 214*50=10,700; 8*20*.75=120; 120*700=84,000; 3*22*14=924; 924*.85=785; 785*90=70,650; 2*160*.8*12=3,072; 3072*25=76,800; 40000*1.5*.025*60=90,000

A growth percentage is a result, not a plan. A revenue model describes how a sale happens in your business, so you can see which step needs to improve.

## Online shop: visitors × conversion × basket

40,000 visitors a month × 2.5% who buy = 1,000 orders. At an average basket of 60, revenue is **60,000**.

Take off returns and discounts before you call it revenue. If you plan for 90,000, you need 60,000 visitors, or a better conversion rate, or a bigger basket. Each has a different cost.

## Subscriptions: opening + new − lost

200 customers at the start, plus 20 new, less 6 lost = 214. At 50 a month, revenue is **10,700**.

Model customers first and money second. Losses apply to the opening number, so they grow as you do. After two years, replacing lost customers may take most of your sales effort.

## Services: people × days × share billed × rate

8 consultants × 20 days × 75% billed = 120 days. At 700 a day, revenue is **84,000**.

The limit here is people. If sales grow by 30%, hiring must begin months earlier. New staff bill less in their first quarter.

## Clinic: rooms × days × slots × attendance

3 rooms × 22 days × 14 appointments = 924 slots. If 85% are used, that is 785 visits. At 90 each, revenue is **70,650**.

The cheapest growth is often a reminder message that raises attendance, not a fourth room.

## Factory: hours × efficiency × output

2 machines × 160 hours × 80% running time × 12 units = 3,072 units. At 25 each, revenue is **76,800**, if there are orders for all of it.

A factory needs two calculations, one for demand and one for capacity. Revenue is the smaller of the two.

## Four checks that expose a weak plan

1. **Convert it into daily work.** “20 new customers a month” is one every working day. Who will find them?
2. **Compare with your best month ever.** If every month in the plan beats it, ask why.
3. **Look at the share of the market.** A plan that needs 60% of all clinics in the city is not a plan.
4. **Check the start date.** New products, stores and salespeople always begin later than planned. Move them two months, and see if you still like the result.

## Keep price and quantity apart

Give each its own row, always. When actual results arrive, you will know at once whether you sold less or charged less. If they are combined, all you will know is that revenue was lower.

## How much detail?

Split revenue when the parts behave differently, for example retail and wholesale. Do not split it when they move together. Three to six streams suit most companies. For a long list of products, model the top ten and group the rest.

> Turn your sales pipeline into numbers with the [pipeline forecast tool](agent-pipeline-forecast.html), or your drivers into a plan with the [driver budget tool](agent-driver-budget.html).

=== lookup-formulas
pic: gridbot | XLOOKUP, VLOOKUP or INDEX?
cat: Excel
svc: financial-modelling
title: XLOOKUP, VLOOKUP or INDEX MATCH: which one to use
line: XLOOKUP if everyone has it, INDEX MATCH if they do not, and VLOOKUP only with care.
seo: XLOOKUP vs VLOOKUP vs INDEX MATCH: Which to Use | Marginova || XLOOKUP vs VLOOKUP vs INDEX MATCH compared in plain words: what each one does, which Excel versions have it, and the VLOOKUP mistake that breaks reports.
sum: 12000*.05=600; 12000*.08=960

All three find a value in a list and bring back something from the same row. They differ in how easily they break. If your whole team has a recent version of Excel, use XLOOKUP. If you share files with people on Excel 2019 or older, use INDEX and MATCH.

## The same job, three ways

You have an account code in A5 and want its name. Codes are in column D and names in column F.

|~ Three formulas, one answer
|Formula|Written out
|VLOOKUP|=VLOOKUP(A5, D:F, 3, FALSE)
|INDEX MATCH|=INDEX(F:F, MATCH(A5, D:D, 0))
|XLOOKUP|=XLOOKUP(A5, D:D, F:F, "Missing")

## How VLOOKUP breaks

**The column number is typed.** The 3 means “third column”. Insert a column in the middle, and the formula quietly brings back the wrong thing. No error appears.

**It only looks to the right.** If names are to the left of codes, it cannot find them.

**The last word matters.** Leave out FALSE and Excel uses an approximate match. In an unsorted list, that gives you wrong answers that look right. This one mistake has probably damaged more reports than any other formula.

## What the other two do better

INDEX MATCH points at the actual columns, so inserting a new one does no harm. It looks in any direction, and works in every version still in use.

XLOOKUP adds three comforts: an exact match by default, your own message when nothing is found, and the option to search from the bottom, which finds the latest price or the last payment:

=XLOOKUP(A5, Customers, Dates, "None", 0, -1)

It arrived with Microsoft 365 and Excel 2021. In older versions the cell shows #NAME?.

## When you do want an approximate match

Bands are the one good case: commission, tax, freight by weight. Sales of 12,000 fall between 10,000 and 20,000.

|= Commission bands. Illustrative figures.
|Sales from|Rate
|0|3%
|10,000|5%
|20,000|8%

=XLOOKUP(12000, From, Rate, , -1) returns 5%, so the commission is 600. The -1 means “if there is no exact match, take the next smaller one”. With an error in the setting, it could take 8% and pay 960.

## When the answer is #N/A

Go through these in order:

1. The code really is missing. Add it to the list. Do not hide the error.
2. One side is text and the other is a number. 4010 and “4010” do not match.
3. There is a space at the end. Use TRIM.
4. The range stops too early. Use a Table, so that it grows with the data.

## Two values to match

To find a price by product **and** month, SUMIFS is often simplest, if each combination appears once and the result is a number. For text, join the two keys in a helper column, for example A5&"|"&B5, and look that up.

## A habit worth having

After each lookup, count the failures: =COUNTIF(range, "Missing"). Put it in your checks. A report with 3 unmatched accounts will not add up, and it is better that you find them first.

> Learn the rest in [12 Excel formulas for FP&A](article-excel-formulas-fpa.html), and practise in the free [Excel course](excel.html).

=== hand-over-a-model
pic: toolbox | Hand Over a Model
cat: Financial modelling
svc: financial-modelling
title: How to hand over a spreadsheet so it survives without you
line: A cover sheet, a change log and one recorded walk-through.
seo: How to Document and Hand Over a Financial Model | Marginova || How to document and hand over a spreadsheet or financial model: a cover sheet, version names, a change log, a test for the new owner and a monthly routine.
sum: 30+45+30=105

Many companies run on a file that only one person understands. When that person goes on holiday, reporting stops. When they leave, the file is rebuilt from nothing. An organised handover takes about half a day, and you will benefit from it yourself in six months.

## The cover sheet

Write answers to seven questions on the first sheet:

1. What is this file for, and which decision uses it?
2. Who owns it, and who may change it?
3. Where does the data come from, and how is it loaded?
4. What do you do each month, step by step?
5. Which assumptions need judgement, and who decides them?
6. What are the known weaknesses?
7. Which cell tells me whether everything is right?

The sixth is the most valuable. “Freight is estimated at 4% because the system does not split it” saves the next person two days.

## Names and versions

Use one pattern, such as **Forecast_2027-03_v2**. Put the date in year-month order, so that files sort properly. Never use “final”. There will be a “final2”.

Keep one current version in one shared place, and move old ones to an archive folder. If two people need to edit the file, use a shared workbook online, or agree on who has it this week.

## The change log

|~ Enough detail to find a problem later
|Date|Who|What changed|Why|Effect on profit
|4 March|Priya|Pay rise moved to April|HR confirmed the date|+12
|11 March|Omar|New branch added|Board decision|−35

When the result surprises someone, the log is the first place to look. It takes a minute to fill in, and it replaces an hour of comparing files.

## Clean before you pass it on

- Delete sheets that nobody uses, after saving a copy.
- Replace links to other files with values or a proper import.
- Remove typed numbers from formulas, or colour them so they can be seen.
- Unhide everything. If something is hidden for a reason, write the reason.
- Remove salaries and personal data if the new owner should not see them.

## The handover meeting

Plan three parts: 30 minutes to explain the purpose and the flow, 45 minutes in which the **new owner** runs the month while you watch, and 30 minutes for questions. That is under two hours, 105 minutes in total. Record it.

The middle part is what makes it work. People follow a demonstration easily, and then get stuck on the first step alone. While they work, write down every question. Each one is a missing line on the cover sheet.

## Then test it

For the next month end, the new owner does the work and the old one only checks the result. If both get the same number, the handover is complete. If you are leaving the company, plan this at least four weeks before your last day.

## If nobody handed it over to you

Start from the output, and trace it backwards. Pick the most important result, use Trace Precedents to see where it comes from, and draw the flow on paper. Run the [seven checks](article-model-checks.html). Then write the cover sheet, so that nobody has to do this again.

> For numbers that must be explained to others, see [how to structure a model](article-model-structure.html).
