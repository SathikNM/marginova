=== arr-and-mrr
pic: magnet | Count ARR Properly
cat: SaaS metrics
svc: board-investor-reporting
title: ARR and MRR: what to include, what to leave out
line: This company billed 65,600 in the month. Its MRR is 24,800.
seo: ARR vs MRR: How to Calculate Them, Examples | Marginova || ARR and MRR explained: what counts as recurring revenue, what does not, a worked calculation, and the monthly movement table investors expect to see.
sum: 40*500=20,000; 6*9600/12=4,800; 20000+4800=24,800; 24800*12=297,600; 24800+2400+900-300-700=27,100; 27100-24800~2,300; 4*9600=38,400; 20000+38400+3000+4200=65,600

MRR is the revenue you can expect every month from active subscriptions. ARR is the same thing for a year: MRR × 12. Investors value subscription companies on it, so they check carefully what you put in.

## In or out?

|~ What belongs in MRR
|Item|Count it?|Why
|Monthly plans|Yes|
|Yearly plans|Yes, divided by 12|Paid once, earned every month
|Setup and training fees|No|Paid once
|Usage above the plan|Usually no|Changes every month. Show it separately
|Free trials|No|Nobody has agreed to pay
|Signed, not started|No|Show it as “contracted ARR”
|Discounted customers|At the discounted price|The full price is a hope

## A worked month

The company has 40 customers on a monthly plan of 500, and 6 on yearly plans of 9,600.

- Monthly plans: 40 × 500 = 20,000
- Yearly plans: 6 × 9,600 ÷ 12 = 4,800
- **MRR: 24,800. ARR: 297,600**

In the same month it sent invoices for 65,600: the monthly plans, four yearly renewals worth 38,400, setup fees of 3,000 and extra usage of 4,200. If someone multiplies that by 12, the result has nothing to do with the business.

## The movement table

One total hides everything. Show how you got from last month to this one.

|= MRR this month. Illustrative figures.
|Movement|Amount
|*Opening MRR|24,800
|New customers|+2,400
|Upgrades|+900
|Downgrades|−300
|Customers lost|−700
|*Closing MRR|27,100

Net new MRR is 2,300. Two companies can both report that number while one wins 10,000 and loses 7,700. The table shows which one you are.

## MRR is not revenue

Revenue follows accounting rules and appears in your profit and loss account. MRR is a management measure with no official definition. They will be close, and they will not be equal, because of start dates, credits and usage. Explain the gap once a quarter in two or three lines. If it keeps growing, one of them is wrong.

## Rules to write down

- When does a customer count: on signature, on start or on payment? Choose the start date.
- When does a customer stop: on the notice, or at the end of the paid period? Choose the end, and report notices separately.
- What happens to a customer who has not paid for 60 days? Many companies take them out.
- Which exchange rate do you use? Fix one for the year, or growth will move with the currency.

Put these on one page and give it to investors before they ask. Clear definitions make every other number more believable.

> Calculate yours with the [SaaS metrics tool](agent-saas-metrics.html), or take the free [SaaS Metrics course](saas.html).

=== nrr-and-grr
pic: leak | NRR and GRR
cat: SaaS metrics
svc: board-investor-reporting
title: NRR and GRR: read them together or be misled
line: NRR of 102% looks healthy. GRR of 87% says the bucket is leaking.
seo: NRR vs GRR: Formulas, Example and Benchmarks | Marginova || Net revenue retention and gross revenue retention explained with one example, 2026 medians from SaaS Capital, and four ways the numbers get distorted.
sum: 1000+150-40-90=1,020; 1000-40-90~870; 1020/1000*100=102; 870/1000*100=87; 1000-870=130

Both measures follow the customers you had a year ago and ask what they pay you today. **GRR** counts only losses. **NRR** adds upgrades as well. New customers count in neither.

## The example

A year ago, 100 customers paid ARR of 1,000 in total.

|= The same customers, one year later. Illustrative figures.
|Movement|ARR
|*A year ago|1,000
|Upgrades|+150
|Downgrades|−40
|Customers who left|−90
|*Today|1,020

- **NRR** = 1,020 ÷ 1,000 = **102%**
- **GRR** = (1,000 − 40 − 90) ÷ 1,000 = **87%**

GRR can never be more than 100%. NRR can.

## Why you need both

NRR of 102% says that the company would grow slightly without winning a single new customer. That sounds good. GRR of 87% says it loses 130 of every 1,000 each year, and depends on a few customers who keep buying more. If those stop, the leak shows.

Two companies with an NRR of 102% can be very different. One loses 3 and gains 5. The other loses 25 and gains 27. The second has a problem with its product, and a very good account team.

## What is normal?

SaaS Capital surveys private software companies every year. For companies funded by their founders, with ARR of 3 to 20 million US dollars, its [2026 medians](https://www.saas-capital.com/benchmarking/) are **103% for NRR and 91% for GRR**. Use these to see roughly where you stand. Companies that sell to very small businesses usually sit lower, because small customers close or switch more often. Those with large customers usually sit higher.

## Four ways the numbers get distorted

- **Leaving out customers who joined and left within the year.** They were never in the starting group, so they never appear. Report them separately.
- **Yearly contracts.** A customer on a two-year deal cannot leave yet. Also show the rate for customers who were up for renewal.
- **Price rises.** A 7% price rise lifts NRR and says nothing about how customers feel. Show it on its own line.
- **One giant upgrade.** Calculate again without your largest customer. If NRR drops by ten points, tell the board.

## Which to work on first

Start with GRR. Upgrades from customers who are unhappy do not last. Ask everyone who left one question: what were you hoping for that you did not get? Sort the answers into price, missing features, poor start and customer closed down. A poor start is the most common one that you can fix quickly.

Then look for upgrades that follow success, such as more users or more branches. They arrive without a sales campaign.

> See retention month by month in the [cohort tool](agent-cohort-reader.html), and learn [how to read a cohort table](article-cohort-analysis.html).

=== ltv-to-cac
pic: scale | LTV to CAC, Honestly
cat: SaaS metrics
svc: board-investor-reporting
title: LTV to CAC: why 3 to 1 can be wrong
line: Move churn from 3% to 4% and a ratio of 2.7 becomes 2.0.
seo: LTV to CAC Ratio: Formula, Example and Limits | Marginova || LTV to CAC explained with a worked example. The formula, how one point of churn changes everything, what belongs in CAC, and safer ways to use the ratio.
sum: 150*.8=120; 120/.03=4,000; 4000/1500=2.7; 120/.04=3,000; 3000/1500=2.0; 90000/60=1,500; 150/.03=5,000; 5000/1500=3.3; 90000/45=2,000; 4000/2000=2; 1/.03=33

LTV is the gross profit you expect from a customer before they leave. CAC is what you spend to win one. The ratio tells you whether growth pays. It is also built on a guess, so treat it with respect and some suspicion.

## The sum

- A customer pays 150 a month, and your gross margin is 80%. Gross profit is **120** a month.
- 3% of customers leave each month. The average stay is 1 ÷ 3%, about 33 months.
- **LTV** = 120 ÷ 3% = **4,000**
- You spent 90,000 on sales and marketing and won 60 customers. **CAC** = **1,500**
- **LTV to CAC** = 4,000 ÷ 1,500 = **2.7**

A common target is 3 or more. It is a rule of thumb, and nobody has proved it.

## How fragile it is

|= The same business with small changes. Illustrative figures.
|Change|LTV|CAC|Ratio
|As above|4,000|1,500|2.7
|Churn is 4% instead of 3%|3,000|1,500|2.0
|Revenue used in place of gross profit|5,000|1,500|3.3
|15 of the 60 customers came without marketing|4,000|2,000|2.0

One point of churn removes a quarter of the value. The third line shows the most frequent mistake: using revenue. It turns 2.7 into 3.3, and the company suddenly passes the test without any change in the business.

## What belongs in CAC

Everything you spend to win new customers: adverts, salaries of sales and marketing, commission, tools, agencies and events. Leave out the cost of looking after existing customers.

Show two versions. **Blended** CAC divides by all new customers. **Paid** CAC divides by those that marketing brought in. If 15 of the 60 found you by themselves, the next customer you buy costs 2,000 and not 1,500. That is the figure to use when someone asks for a larger advertising budget.

## Limits to keep in mind

- **Young companies do not know their churn.** With ten months of history, a stay of 33 months is hope. Limit the lifetime to three years, or even two.
- **Averages mix good and bad.** Calculate by channel and by plan. A ratio of 2.7 may be 6 from referrals and 0.9 from one advert.
- **A ratio ignores time.** Money that comes back over 33 months must be funded until then. Look at [CAC payback](article-cac-payback.html) as well.
- **Very high is not always good.** A ratio of 8 can mean that you are spending too little and leaving customers to a competitor.

## How to use it

Do not present it as a single grade. Use it to compare: this channel with that one, this quarter with the last. The errors in the method are then the same on both sides, and the direction is usually right.

If you want one action from this page, calculate the ratio by channel, and move a tenth of the budget from the worst to the best. Look again in three months.

> Test your figures with the [LTV to CAC calculator](agent-unit-economics.html).

=== cac-payback
pic: hourglass | How Fast Does It Pay Back?
cat: SaaS metrics
svc: board-investor-reporting
title: CAC payback: the metric that tells you how much cash growth needs
line: At 12.5 months, winning 200 customers ties up 300,000.
seo: CAC Payback Period: Formula and Example | Marginova || CAC payback period explained: the formula, a worked example, how yearly prepayment changes it, and why it matters more than LTV to CAC when cash is short.
sum: 150*.8=120; 1500/120=12.5; 1500/150=10; 200*1500=300,000; 200*120=24,000; 300000/24000=12.5; 1500*12/15=1,200; 1200/120=10; 150*12*.9=1,620

CAC payback is the number of months a customer needs to stay before they have repaid the cost of winning them. It relies on facts you already have, not on a guess about how long they will stay. If your cash is limited, watch this one first.

**CAC payback = CAC ÷ monthly gross profit from a new customer**

A customer costs 1,500 to win, pays 150 a month and brings a gross margin of 80%. That is 120 of gross profit, so 1,500 ÷ 120 = **12.5 months**.

If you use revenue, you get 10 months. It looks better, but you cannot pay for adverts with money that has already gone on hosting and support.

## Turn it into cash

Suppose you win 200 of these customers this quarter. You spend 300,000, and they bring in 24,000 of gross profit a month. For more than a year, that growth costs you money. The faster you grow, the deeper the hole, and that is why healthy companies still run out of cash.

Now you can answer the board's question: “How much do we need if we double sales?” It depends on payback and on the number of customers, and hardly at all on LTV.

## Three ways to shorten it

|= From 12.5 months. Illustrative figures.
|Action|Result
|Lower CAC to 1,200|10 months
|Raise the price or the margin, so gross profit is 150|10 months
|Sell yearly plans, paid in advance, at 10% off|Cash back on day one

The third deserves attention. A yearly plan at 10% off brings 1,620 at the start, more than the 1,500 you spent. Your profit is a little lower, and your need for funding almost disappears. If your problem is cash, offer this before you look for investors.

## What is a good number?

It depends on how long customers stay and how you sell. When you sell to small businesses that leave easily, aim for less than 12 months. When you sell to large companies on contracts of several years, 18 to 24 can be fine. The real test is simple: payback must be well below the time after which many customers leave. If a quarter of them are gone by month 12, a payback of 12.5 months is a problem.

## Measure it properly

- Use the CAC of the quarter in which you spent the money. If a sale takes three months, compare this quarter's customers with last quarter's spending.
- Use **new** customers' prices, not the average of all customers. Old ones may pay more.
- Include salaries. A sales team without its cost makes any payback look short.
- Report it by channel.

## Read it together with one other number

Payback says how fast the money returns. It does not say how much you earn afterwards. A customer who pays back in 6 months and leaves in month 8 is worse than one who takes 14 and stays for five years. Keep payback and [gross revenue retention](article-nrr-and-grr.html) side by side.

> The [unit economics tool](agent-unit-economics.html) shows payback and LTV together. For a new salesperson, use the [sales hire calculator](agent-sales-hire.html).

=== rule-of-40
pic: gauges | The Rule|of 40
cat: SaaS metrics
svc: board-investor-reporting
title: The Rule of 40: what it tells you and when to ignore it
line: Growth of 30% and a margin of 12% score 42. So do 60% and −18%.
seo: Rule of 40 for SaaS: Formula and Examples | Marginova || The Rule of 40 explained: growth plus profit margin, three example companies, which margin to use, and why small or slow companies should read it differently.
sum: 30+12=42; 60-18=42; 10+22=32; 32-8=24; 1300/1000*100-100=30; 156/1300*100=12; 15+10=25

The Rule of 40 says that a software company's growth rate and profit margin should add up to at least 40. It is a quick way to judge whether a company that loses money is growing fast enough to justify it.

**Score = revenue growth % + profit margin %**

Revenue grew from 1,000 to 1,300, which is 30%. Profit is 156, a margin of 12%. The score is **42**.

## Three companies

|= Same rule, different stories. Illustrative figures.
|Company|Growth|Margin|Score
|Balanced|30%|12%|42
|Fast|60%|−18%|42
|Steady|10%|22%|32

Balanced and Fast have the same score, and very different needs. Fast loses 18 on every 100 of sales, and must find the cash for it. If its growth slows to 40% before costs come down, the score falls to 22 within a year.

Steady fails the test. It also pays its own way, and its owners may be very content. The rule was made by investors who look for growth. If you do not want investors, it is not your exam.

## Which margin?

This is where people pick what suits them. EBITDA margin and free cash flow margin are both common. They can differ by a lot. If Steady buys a good deal of equipment or records development costs as an asset, its free cash flow margin might be 14% where its EBITDA margin is 22%, and its score drops from 32 to 24.

Choose free cash flow if you can, because it is harder to dress up. Whatever you choose, name it on the page and do not change it.

The same goes for growth. Use revenue for a full year against the year before. Growth in ARR moves earlier, so it is useful as a second line.

## When it misleads

- **Very small companies.** Going from 100 to 300 is 200% growth. The score is huge and says little. Below a million or so of revenue, look at retention and payback instead.
- **One unusual year.** A large contract or a purchased company lifts growth once.
- **It treats both halves as equal.** Many investors pay more for growth than for margin, as long as customers stay.

SaaS Capital reports [median growth of 15% in 2026](https://www.saas-capital.com/benchmarking/) for founder-funded software companies with ARR of 3 to 20 million US dollars. A company growing at that pace would need a margin of 25% to reach 40. That gives an idea of how demanding the rule is.

## A better way to use it

Follow your own score over eight quarters, and split it into its two parts. Then ask one question: when growth slowed by a point, did margin improve by a point? In a well-run company, it does, because spending on growth is a choice. If growth falls and margin stays the same, the company is paying for growth that no longer comes.

> The [growth efficiency calculator](agent-growth-efficiency.html) gives your score and your burn multiple together.

=== burn-multiple
pic: rocket | The Burn Multiple
cat: SaaS metrics
svc: board-investor-reporting
title: Burn multiple: how much you spend to add one of ARR
line: Burning 240 to add 160 gives 1.5. Five quarters of it tell a better story than one.
seo: Burn Multiple: Formula, Benchmarks and Example | Marginova || Burn multiple explained: net burn divided by net new ARR, common benchmark bands, a five-quarter example, and what to fix when the number rises.
sum: 240/160=1.5; 210/150=1.4; 260/130=2.0; 270/100=2.7; 200/125=1.6; 270-210=60; 150-100=50; 210+240+260+270+200=1,180; 150+160+130+100+125=665; 1180/665=1.8

The burn multiple shows how much cash you use to add one unit of yearly recurring revenue. It covers everything, from weak sales to high churn to an expensive office, so it is hard to hide from.

**Burn multiple = net burn ÷ net new ARR**, for the same period

If you burned 240 in a quarter and ARR grew by 160, the multiple is **1.5**.

## What counts as good

Common bands, as [listed by ChartMogul](https://chartmogul.com/saas-metrics/burn-multiple/), are:

|~ How investors often read it
|Burn multiple|Reading
|Under 1|Exceptional
|1 to 1.5|Great
|1.5 to 2|Good
|2 to 3|Worth a closer look
|Over 3|Warning sign

These are habits, not laws. A company in its first year, still building the product, will be high. What matters is the direction.

## Five quarters

|= One company over time. Illustrative figures.
|Quarter|Net burn|Net new ARR|Multiple
|1|210|150|1.4
|2|240|160|1.5
|3|260|130|2.0
|4|270|100|2.7
|5|200|125|1.6

Quarter 2 looked fine on its own. By quarter 4, burn had grown by 60 since the start while new ARR fell by 50. In quarter 5 the company cut spending and closed fewer but better deals. Over all five, it burned 1,180 to add 665, a multiple of 1.8. Show both the quarters and the total, because single quarters jump around.

## Find the cause

When the number rises, look at the lower half first. Net new ARR is new plus upgrades less losses.

- **New ARR is down.** Fewer leads, a lower win rate, or salespeople who have just started?
- **Losses are up.** Then more spending on sales will not help. Fix the product or the first weeks of use.
- **Both are fine and burn is up.** Look at hiring. New staff cost money at once and bring results months later. That is acceptable for two quarters, not for five.

## Use net burn, honestly

Net burn is the fall in cash, without new investment and new loans. Watch for things that flatter it:

- A large yearly payment from a customer that arrives in this quarter.
- Supplier bills held back until next month.
- A tax refund or a grant.

Take these out, or name them. Investors compare your multiple with your bank statements during due diligence, and a surprise at that stage is expensive.

## How it fits with the others

[CAC payback](article-cac-payback.html) looks at sales and marketing only. The burn multiple looks at the whole company. If payback is good and the burn multiple is poor, the problem is somewhere other than sales. Often it is a team that was built for a size the company has not reached yet.

If your company makes a profit, you have no burn multiple. Enjoy that, and look at the [Rule of 40](article-rule-of-40.html).

> Work it out with the [growth efficiency calculator](agent-growth-efficiency.html), and check your [runway](article-runway-and-burn.html) at the same time.

=== cohort-analysis
pic: stack | Read a Cohort Table
cat: SaaS metrics
svc: variance-analysis
title: How to read a cohort table, and build one in Excel
line: Average churn stayed flat. The cohorts show that new customers got better.
seo: Cohort Analysis: How to Read and Build a Table | Marginova || Cohort analysis explained with a retention table: what rows, columns and diagonals mean, how to build one in Excel with COUNTIFS, and what to do next.
sum: 82/100*100=82; 74/100*100=74; 70/100*100=70; 102/120*100=85; 96/120*100=80; 135/150*100=90; 82-74=8; 74-70=4; 90-82=8; 100-82=18

A cohort is a group of customers who started at the same time. A cohort table follows each group month by month. It answers a question that averages cannot: are the customers we win today better than those we won a year ago?

## The table

|= Share of customers still active. Illustrative figures.
|Started in|Customers|Month 1|Month 2|Month 3
|January|100|82%|74%|70%
|February|120|85%|80%|
|March|150|90%||

In numbers, January's 100 customers became 82, then 74, then 70. February's 120 became 102, then 96. March's 150 became 135.

## Three ways to read it

**Across a row: how do customers leave?** January lost 18 in the first month, 8 in the second and 4 in the third. The curve is getting flatter, which is what you want. Those who stay have found a reason to. If the line never flattens, the product does not solve a lasting problem.

**Down a column: are we improving?** Month 1 went from 82% to 85% to 90%. Something in January or February helped, perhaps a better welcome email. Find out what it was, and do more of it.

**Along a diagonal: did something happen to everybody?** The cells on one diagonal belong to the same calendar month. If they all fall together, look for an event, such as a price rise, a breakdown or a holiday.

## Build it in Excel

You need two lists: customers with their start month, and activity with customer and month.

1. In the activity list, bring in each customer's start month with a lookup.
2. Work out the age in months: =DATEDIF(Start, Month, "m")
3. Remove duplicates, so that each customer counts once a month.
4. Build the table with =COUNTIFS(StartMonth, $A5, Age, C$1), then divide by the number who started.
5. Add conditional formatting with a colour scale. The pattern will appear at once.

Leave future cells empty. A zero there looks like a disaster, and pulls down every average.

## Do it again with money

Repeat the table with revenue in place of customers. Values over 100% mean that those who stay buy more than the leavers took away. A company can lose a third of its customers and still see its cohorts grow. It is good to know that, and also to know how few customers it depends on.

## Not only for software

- **Shops:** what share of first-time buyers come back within 90 days?
- **Clinics:** how many new patients return after the first visit?
- **Schools:** how many students continue after the first term?
- **Lenders:** what share of the loans from each month are late after six months?

## Do not read too much into small groups

If eleven customers started in April, one of them is nine points. Combine months into quarters until each group has at least 50 or so. And give a cohort time. March looks best so far, and it is only one month old.

> Paste your list into the [cohort reader](agent-cohort-reader.html), which draws the table for you.

=== founder-dilution
pic: puzzle | How Dilution Works
cat: Fundraising
svc: financial-modelling
title: Founder dilution: what two rounds and an option pool really cost
line: You sell 20% and end up with 70%, because the option pool came first.
seo: Startup Dilution Explained: Pre-Money and Pool | Marginova || Startup dilution explained with figures: pre-money and post-money, how the option pool lowers your real valuation, and founder ownership after two rounds.
sum: 4000000+1000000=5,000,000; 1000000/5000000*100=20; 5000000*.1=500,000; 4000000-500000=3,500,000; 100-20-10=70; 70*.8=56; 10*.8=8; 20*.8=16; 56+8+16+20~100; 15000000*.56~8400000; 3000000/15000000*100=20

Dilution means that your share of the company gets smaller when new shares are issued. It is not a loss in itself. Owning 56% of something large can be worth more than owning all of something small. But you should know the numbers before you sign, and founders are often surprised by one of them.

## Two words first

- **Pre-money:** what the company is worth before the investment.
- **Post-money:** pre-money plus the new money.

An investor puts in 1,000,000 at a pre-money value of 4,000,000. Post-money is 5,000,000, so the investor owns 20%.

## The surprise: the option pool

Investors usually ask for shares to be set aside for future employees, often around 10% after the round. If the agreement says the pool is part of the pre-money value, it comes out of the founders' share only.

|= Ownership after the first round. Illustrative figures.
|Holder|No pool|10% pool before the money
|Founders|80%|70%
|Option pool|0%|10%
|Investor|20%|20%

The pool is worth 500,000. So the founders' part of the pre-money value is not 4,000,000 but 3,500,000. That is your **effective** valuation. When you compare two offers, compare this figure. An offer of 4,200,000 with a 15% pool can be worse than one of 4,000,000 with 5%.

You can negotiate it. Make a hiring plan for the next 18 months, add up the options you need, and ask for a pool of that size. A pool that follows a plan is easier to defend than a percentage.

## After a second round

Eighteen months later, a new investor puts in 3,000,000 at a post-money value of 15,000,000, and gets 20%. Everyone else keeps four fifths of what they had.

|= Ownership after the second round
|Holder|Before|After
|Founders|70%|56%
|Option pool|10%|8%
|First investor|20%|16%
|Second investor||20%

On paper, 56% of 15,000,000 is 8.4 million. After the first round, 70% was worth 3.5 million. The share fell and the value rose. If the pool must be filled up again, the founders' share will be lower still.

## Things that dilute quietly

- **Convertible notes and SAFEs.** They turn into shares later, often at a discount or with a cap. Three small ones signed in a hurry can cost more than a full round. Put them in the table from the first day.
- **Rights to buy more** that earlier investors hold.
- **A round at a lower price,** if older investors have protection against it.

## Ownership is not the only term

A **liquidation preference** decides who is paid first when the company is sold. With a normal one, the investor gets back their money or their share, whichever is higher. With a multiple, a sale at a modest price can leave the founders with little, whatever their percentage says. Ask your lawyer to show you what everyone receives at three different sale prices.

> Model a round with the [dilution calculator](agent-funding-round.html), or take the free [Startup Fundraising course](fundraise.html).

=== loan-covenants
pic: flag | Watch Your Covenants
cat: Funding
svc: cash-flow-planning
title: Loan covenants: how to forecast your headroom before the bank asks
line: Profit can fall by 21.5% before this company breaks its promise to the bank.
seo: Loan Covenants Explained: Ratios and Headroom | Marginova || Loan covenants explained with worked ratios: net debt to EBITDA, interest cover and debt service cover, how to measure headroom, and what to do before a breach.
sum: 900-310=590; 590/376=1.57; 590/2=295; 376-295=81; 81/376*100=21.5; 376/60=6.3; 60*3=180; 376*2-590=162; 240/(100+60)=1.5; 160*1.2=192; 240-192=48; 48/240*100=20

A covenant is a promise in your loan agreement. Many of them are ratios, tested every quarter. If you miss one, the bank may raise the price, ask for security or demand the money back, even though you have paid every instalment on time.

## Three common tests

A company has loans of 900, cash of 310 and EBITDA of 376. Interest is 60 a year and repayments are 100. Cash available to pay lenders is 240.

|= Three ratios and their limits. Illustrative figures.
|Test|Sum|Result|Limit
|Net debt to EBITDA|590 ÷ 376|1.57|At most 2.0
|Interest cover|376 ÷ 60|6.3|At least 3.0
|Debt service cover|240 ÷ 160|1.5|At least 1.2

All three pass. The useful question is by how much.

## Measure the headroom

**Net debt to EBITDA.** At a limit of 2.0, net debt of 590 needs EBITDA of at least 295. You have 376, so EBITDA can fall by 81, or 21.5%. Or, at today's EBITDA, net debt can rise by 162.

**Interest cover.** EBITDA can fall to 180. Plenty of room.

**Debt service cover.** Cash must be at least 192. It can fall by 48, which is 20%. This is the tightest of the three, although 1.5 against 1.2 looks comfortable.

Report headroom as a percentage of profit or cash, and not as a ratio. “We can lose a fifth of our cash flow” is something a board understands.

## Forecast it, every month

Add the tests to your forecast for the next four quarters, in the base case and in the low case. Many tests use the last twelve months, so one bad quarter stays in the calculation for a year. A breach in September usually becomes visible in the forecast by April.

## Read the definitions

The words in the agreement matter more than the textbook. Check:

- What counts as EBITDA? Which one-off costs can you add back, and up to what amount?
- Does debt include leases, or loans from owners?
- Is cash deducted in full?
- Which accounting rules apply? Some agreements stay with the rules on the day you signed. This matters now that [IFRS 18](article-ifrs-18.html) defines operating profit.
- When must you send the report? Sending it late is also a breach.

## If a breach is coming

1. **Tell the bank early,** with the reason, the size and your plan. Weeks before the test is far better than a day after.
2. **Ask for something specific:** a waiver for one quarter, or a new limit for a year.
3. **Use what you control.** Collect faster, delay a purchase, sell something you do not need, or ask the owners to put in funds.
4. **Do not move costs or income between periods** to pass. It breaks the agreement and probably the law, and it always comes out.

A lender who hears bad news early from a finance team that knows its numbers will usually look for a solution. Expect a fee. It is cheaper than the alternative.

> Check your ratios with the [covenant calculator](agent-covenant-checker.html).

=== how-much-to-raise
pic: runway | How Much Should You Raise?
cat: Fundraising
svc: strategic-planning
title: How much money should a startup raise? Work back from the milestone
line: 18 months of burn, a delay and a safety margin come to 1,382, not 1,000.
seo: How Much Should a Startup Raise? Worked Example | Marginova || How much should a startup raise? Work back from the next milestone: a month-by-month burn plan, a delay allowance and a safety margin.
sum: 6*50=300; 6*70=420; 6*90=540; 300+420+540=1,260; 3*90=270; 1260+270~1,530; 1530-200~1,330; 1330+52=1,382; 1000+200~1,200; (1200-300-420)/90~5.3; 6+6+5.3=17.3; 18+3~21; 1382/6000~0.23

Founders often pick a round number, and investors ask where it comes from. A better answer starts at the other end: what must be true for the next investor to say yes, and how much will it cost to get there?

## Step 1: name the milestone

It should be a fact that changes how people see the company. “ARR of 1,000 with customers who stay” is one. “Launch version 2” is not, because it is something you do, and nobody pays for it yet.

Give it a date. In this example, the team needs 18 months.

## Step 2: plan the burn

Build it from people, because salaries will be most of the cost. Burn rises as you hire.

|= The amount, step by step, in thousands. Illustrative figures.
|Item|Sum|Amount
|Months 1 to 6|6 × 50|300
|Months 7 to 12|6 × 70|420
|Months 13 to 18|6 × 90|540
|*Burn to the milestone||1,260
|Three months of delay|3 × 90|270
|Cash you already have||−200
|Cost of the round: lawyers, checks||52
|*Amount to raise||1,382

You would round this to 1,400.

## Step 3: why the extra three months matter

Milestones slip, and the next round takes time. If you reach your goal in the same month that the money ends, you have to accept whatever you are offered. The margin is what allows you to say no.

A round of 1,000 looks similar on paper. Together with the 200 in the bank, it lasts 17.3 months. That is just short of the milestone, with nothing left for a delay. This is the most dangerous amount of all: enough to spend, and not enough to arrive.

## Step 4: test it from the other side

- **Dilution.** If the company is worth 6,000 after the round, 1,400 costs about 23%. Investors in early rounds often want something like 15% to 25%. If your need gives away far more than that, choose a smaller milestone.
- **Two plans.** Show what you would do with 1,000 and with 1,800. It proves that you understand your own costs, and helps an investor who cannot do the full amount.
- **Revenue.** Do not count sales you have not made, unless you show the plan without them as well.

## Raise less or raise more?

Raising more gives you time, and it also brings a higher expectation next time. Raising less keeps more of the company, and leaves no room for mistakes. If you can reach the milestone in two steps, with a clear result after nine months, the first step can be small.

## Could you avoid it?

Before you send the first email, check the cheaper sources: customers who pay in advance, a grant, supplier credit, a loan against signed contracts. Every 100 from a customer is 100 for which you give up nothing.

## One slide

Put it on a single page: the milestone, the date, the table above and three things the money will buy. When investors can follow the arithmetic, the conversation moves from “why this much?” to “do we believe the milestone?”. That is the one you want.

> Build your monthly burn with the [runway calculator](agent-runway-agent.html), and look at [what dilution costs](article-founder-dilution.html).
