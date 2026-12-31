=== npv-irr-payback
pic: plant | NPV, IRR & Payback
cat: Investment decisions
svc: financial-modelling
title: NPV, IRR and payback: when they disagree, which one wins?
line: Project B pays back first. Project A is worth three times as much.
seo: NPV vs IRR vs Payback: Worked Example | Marginova || NPV, IRR and payback compared on two projects with the same cost. See why the ranking changes, how to calculate each in Excel, and which one to trust.
sum: 40/1.1=36.4; 45/1.21=37.2; 50/1.331=37.6; 40/1.1+45/1.21+50/1.331-100=11.1; 70/1.1=63.6; 30/1.21=24.8; 20/1.331=15.0; 70/1.1+30/1.21+20/1.331-100=3.5; 40/1.1597+45/1.1597**2+50/1.1597**3-100~0.0; 70/1.1247+30/1.1247**2+20/1.1247**3-100~-0.0; (100-85)/50~.3; 40+45=85; 40+45+50-100=35; 70+30+20-100=20

All three measures judge whether an investment is worth making. **Payback** asks how soon you get your money back. **NPV** asks how much richer you will be in today's money. **IRR** asks what yearly return the project earns. When they disagree, NPV should usually decide.

## Two projects, one budget

Each costs 100 today. You expect a return of at least 10%.

|= Cash coming in. Illustrative figures.
||Project A|Project B
|Year 1|40|70
|Year 2|45|30
|Year 3|50|20
|Total less cost|+35|+20
|*Payback|2.3 years|2.0 years
|*NPV at 10%|+11.1|+3.5
|*IRR|about 16.0%|about 12.5%

By payback, B is better. By NPV and IRR, A is.

## How each one works

**Payback.** After two years, A has returned 85. The missing 15 is 0.3 of the third year, so 2.3 years. Payback ignores everything that comes later and treats money in year three like money today.

**NPV.** Discount each year at 10%, then take off the cost. For A: 36.4 + 37.2 + 37.6 − 100 = 11.1. For B: 63.6 + 24.8 + 15.0 − 100, which is 3.5 before rounding. A positive result means the project earns more than the 10% you ask for.

**IRR.** The rate at which NPV is zero. If it is higher than your required return, the project adds value.

## In Excel

The NPV function has a trap. It assumes that the first amount arrives at the end of year one. So keep today's cost outside:

=NPV(10%, C2:E2) + B2

where B2 holds −100. If you put B2 inside the brackets, everything is discounted by one year too many. For cash on uneven dates, use XNPV and XIRR.

## Where each one misleads

- **Payback** prefers quick, small wins. It is useful when cash is tight or the future is very uncertain, as a second opinion.
- **IRR** is a percentage, so it ignores size. A return of 40% on 10 is worth less than 20% on 200. It can also give two answers when cash turns negative again later, for example with a clean-up cost at the end.
- **NPV** depends on the discount rate and on forecasts that may be hopeful. Test it at a rate two points higher.

## A rule for real life

1. Reject anything with a negative NPV, unless the law or safety requires it.
2. If money is limited, choose the **combination** of projects with the highest total NPV.
3. Look at payback to see whether you can live with the wait.
4. Mention the IRR, because people will ask.

Then spend your remaining time on the cash flows. A wrong discount rate moves the answer a little. A wrong sales forecast makes it worthless.

> Enter your own project in the [NPV, IRR and payback calculator](agent-project-appraiser.html), or take the free [capital budgeting course](capex.html).

=== wacc
pic: scale | Finding Your WACC
cat: Valuation
svc: financial-modelling
title: WACC without the mystery: where each number comes from
line: One point on the discount rate takes 10.4% off this company's value.
seo: WACC Explained: Formula and Worked Example | Marginova || WACC explained with a worked example: cost of equity, cost of debt after tax, the weights, and how one percentage point changes a valuation.
sum: 4+1.2*5.5+3.4=14.0; 1.2*5.5=6.6; 8*(1-.25)=6.0; 14*.7=9.8; 6*.3=1.8; 9.8+1.8=11.6; 100/(.116-.03)=1,163; 100/(.126-.03)=1,042; (1-1041.67/1162.79)*100=10.4; 100/(.106-.03)=1,316

WACC is the average return that the people who fund a company expect, weighted by how much each of them provides. You use it as the discount rate when you value the whole business.

## The example

A company is funded 70% by its owners and 30% by lenders.

|= Building the rate. Illustrative figures.
|Source|Share|Cost|Contribution
|Equity|70%|14.0%|9.8%
|Debt, after tax|30%|6.0%|1.8%
|*WACC|100%||11.6%

## Where the numbers come from

**Cost of debt.** Take the rate the company would pay on a new loan today, not the rate on an old one. Here it is 8%. Interest lowers tax, so at a tax rate of 25% the real cost is 8% × 75% = 6.0%.

**Cost of equity.** No one sends you an invoice for this, so it has to be estimated. The usual method adds a reward for risk to a safe rate:

- Safe rate, from long government bonds: 4.0%
- Market reward of 5.5%, times a beta of 1.2: 6.6%
- Extra for a small or hard-to-sell company: 3.4%

Together: 14.0%. Beta measures how strongly similar listed companies move with the market. For the small company extra there is no agreed answer, so say how you chose yours.

**Weights.** Use market values, or the mix the company aims for in the long run. Do not take equity from the balance sheet. It is a historical number, and often far too low.

## How much it matters

Take a business that produces 100 a year, growing 3% for ever.

|= Value at different rates
|WACC|Value
|10.6%|1,316
|11.6%|1,163
|12.6%|1,042

One point more takes away 10.4%. Therefore nobody should present a single value. Show a range, and the rate behind each end.

## Five common mistakes

- **Mixing currencies.** Cash flows in a currency with high inflation need a rate in the same currency.
- **Counting risk twice.** If you have already lowered the forecast for a possible lost customer, do not raise the rate for it too.
- **One rate for everything.** A new business in a new country is riskier than replacing a machine.
- **Using WACC for cash that belongs to the owners only.** After interest and repayments, discount at the cost of equity.
- **Decimals.** 11.63% suggests a precision that does not exist. Round to half a point.

## If you run a small company

You may not need any of this. For internal decisions, choose a hurdle rate: what your bank charges, plus a margin for the risk, perhaps 12% to 15% in total. Write it down, and use the same rate for every project in the year. Consistency will do more for your decisions than a better beta.

> Put your rate to work in the free [DCF and Valuation course](dcf.html), and see the [five mistakes in a DCF](article-dcf-mistakes.html).

=== dcf-mistakes
pic: tower | Six DCF Mistakes
cat: Valuation
svc: financial-modelling
title: Six DCF mistakes that change the value more than the discount rate
line: Forgetting working capital alone adds 30% to the value in this example.
seo: DCF Valuation Mistakes and How to Catch Them | Marginova || Six common DCF valuation mistakes with figures: missing working capital, capex below depreciation, hopeful margins, wrong net debt, and a ten-minute check.
sum: 200-50-60+40-30=100; 100+30=130; 100/(.12-.03)=1,111; 130/(.12-.03)=1,444; (1444/1111-1)*100=30; 1111-250=861; 1111-250-90=771; 90/861*100=10.5; 200*.25=50; 130*1.03/.09~1488; 1111*1.12**.5=1,176

A discounted cash flow valuation adds up the cash a business will produce and brings it back to today's money. People argue for hours about the discount rate. The bigger errors tend to be in the cash flows, where nobody is looking.

## The base case

|= One year of free cash flow. Illustrative figures.
|Line|Amount
|Operating profit|200
|Tax at 25%|−50
|Capital spending|−60
|Depreciation added back|+40
|Growth in working capital|−30
|*Free cash flow|100

With a rate of 12% and growth of 3%, and 100 as next year's cash, the business is worth 100 ÷ 9% = 1,111.

## 1. Forgetting working capital

A growing company needs more stock and receivables each year. Leave out the 30, and cash flow becomes 130 and the value 1,444. That is 30% too high, from one missing line.

## 2. Spending less than you wear out

If capital spending is lower than depreciation for ever, the company is running on machines that no longer exist. In the last year of the forecast, capital spending should be at least equal to depreciation, and slightly higher if the business grows.

## 3. Margins that only go up

Look at the forecast margin in year five and compare it with the best year in the past. If it is higher, ask what makes it possible, and why competitors would allow it.

## 4. Growing faster than the economy, for ever

A company that grows 6% a year in an economy that grows 3% would eventually be larger than the economy. Keep long-term growth at or below expected growth of the whole market, in the same currency. More on this in [terminal value](article-terminal-value.html).

## 5. The wrong bridge to equity

The DCF gives the value of the whole business. To find what the owners' shares are worth, take off net debt. With 250 of net debt, equity is 861.

Then look for things that behave like debt: unpaid tax, pensions, leases, loans from owners, a payment still due for a company you bought. If they come to 90, equity is 771, which is 10.5% less. Buyers always find these.

## 6. Timing

Cash arrives throughout the year, not on 31 December. If you discount every year as if it came on the last day, you undervalue the business by about half a year of return. At 12%, 1,111 becomes 1,176 with mid-year timing. It is a choice, and you should make it knowingly and say so.

## A ten-minute check before you share it

1. Divide the value by EBITDA. Is the multiple close to what similar companies sell for?
2. How much of the value comes after the forecast period?
3. Set growth to zero. Does the value still make sense?
4. Does the first forecast year join up with the last actual year, or is there a jump?
5. Could you explain the three largest assumptions to a buyer in one minute?

If two valuation methods give very different answers, do not average them. Find out which assumption causes the gap. That is where the real discussion is.

> Get a quick range with the [business valuation calculator](agent-valuation-range.html), or build it properly in the free [DCF course](dcf.html).

=== terminal-value
pic: threeroads | The Value After Year Five
cat: Valuation
svc: financial-modelling
title: Terminal value: 70% of the answer comes from one line
line: Two ways to calculate it, and how each one checks the other.
seo: Terminal Value: Formulas, Example and Checks | Marginova || Terminal value in a DCF explained: the growth formula, the exit multiple, a full five-year example, and how to use one method to check the other.
sum: 80/1.11+90/1.11**2+100/1.11**3+110/1.11**4+120/1.11**5=362; 120*1.025=123; 123/(.11-.025)=1,447; 1447.06/1.11**5=859; 362+859=1,221; 859/1221*100=70; 120*1.035~124.2; 124.2/.075=1,656; 1656/1.11**5=983; 362+983=1,345; (1345/1221-1)*100=10; 200*7=1,400; 1400/1.11**5=831; 1447/200=7.2; 1400*.11~154; (1400*.11-120)/(1400+120)*100=2.2

A DCF forecasts five or ten years in detail. The business lives on after that, and the terminal value stands for all the years you did not forecast. It is often more than half of the total, so it deserves more than one line in your notes.

## The example

Free cash flow is 80, 90, 100, 110 and 120 over five years. The discount rate is 11%. In today's money, those five years are worth **362**.

## Method 1: growth for ever

**Terminal value = next year's cash flow ÷ (discount rate − growth)**

With growth of 2.5%, cash flow in year six is 123. Then 123 ÷ 8.5% = 1,447. That is a value at the end of year five, so discount it by five years: **859** today.

|= Total value. Illustrative figures.
|Part|Value today|Share
|Years 1 to 5|362|30%
|Terminal value|859|70%
|*Total|1,221|100%

Now raise growth by a single point to 3.5%. The terminal value becomes 1,656, or 983 today, and the total rises to 1,345. One small word, “growth”, has added 10% to the company.

## Method 2: a multiple

Assume that you sell the business in year five at the multiple that similar companies get. EBITDA is then 200, and the multiple is 7. That gives 1,400, or 831 today.

This method is easy to explain. It also imports today's market mood into a sale five years from now.

## Use each one to check the other

**The multiple hidden in method 1:** 1,447 ÷ 200 = 7.2 times EBITDA. If similar companies sell for 5, your growth or your cash flow is too hopeful.

**The growth hidden in method 2:** (1,400 × 11% − 120) ÷ (1,400 + 120) = 2.2%. That is reasonable. If the answer were 6%, the multiple would be too high for a mature business.

Show both hidden figures under your valuation. Few people do, and it answers the first question a careful reader will ask.

## Prepare the last year

The terminal value repeats the final year for ever, so that year must be normal.

- The company grows at the same speed as in the formula. If growth in year five is still 12%, add more years until it slows down.
- Capital spending is slightly above depreciation.
- Margins are at a level you could defend for a decade.
- Working capital grows with sales, and no faster.

## Three limits

- Growth must stay below the discount rate, or the formula breaks.
- In the long term it should not exceed growth in the economy. Between 2% and 3% is common for stable currencies.
- For a business with an end date, such as a mine or a licence of 12 years, do not use a terminal value. Forecast to the end.

If more than about 80% of the value lies in this one line, you are valuing a hope. Either extend the forecast, or say openly that the price depends on what happens after year five.

> See more traps in [six DCF mistakes](article-dcf-mistakes.html), and find the discount rate in [WACC without the mystery](article-wacc.html).

=== lease-or-buy
pic: scale | Lease It|or Buy It?
cat: Investment decisions
svc: financial-modelling
title: Lease or buy: compare them in today's money
line: Leasing wins by 703 here, until the van sells for about 1,000 more than expected.
seo: Lease vs Buy: How to Compare, with an Example | Marginova || Lease vs buy compared step by step: list every payment, discount both sides, and test the resale value. A worked van example, plus the questions beyond price.
sum: 1500/1.08+1500/1.08**2+1500/1.08**3+1500/1.08**4=4,968; 12000/1.08**4=8,820; 60000+4968-8820=56,148; 15500+15500/1.08+15500/1.08**2+15500/1.08**3=55,445; 56148-55445=703; 15500*4=62,000; 60000+1500*4-12000=54,000; 62000-54000=8,000; 703*1.08**4=956; 15000/1.08**4~11,025; 60000+4968-11025=53,943

Leasing spreads the payments. Buying costs a lot today and leaves you with something to sell. To compare them, list every payment on both sides, put them in today's money and look at the difference.

## A van for four years

**Buy:** 60,000 now, 1,500 a year for maintenance, and you expect to sell it for 12,000 after four years.

**Lease:** 15,500 at the start of each year, maintenance included.

Your cost of money is 8%.

|= Both choices in today's money. Illustrative figures.
|Buy|Amount|Lease|Amount
|Price|60,000|Four payments, the first one today|55,445
|Maintenance|4,968||
|Resale|−8,820||
|*Total|56,148|Total|55,445

Leasing is cheaper by 703. That is about 1%, so on price alone it is a draw.

## Why you need to discount

Add up the payments without discounting, and leasing costs 62,000 while buying costs 54,000 after the sale. Buying seems better by 8,000. This ignores that you hand over 60,000 on the first day. That money could repay a loan or earn a return. With a very low cost of money, buying gets better. If money is expensive for you, leasing does.

## Find the number that decides

Here it is the resale value. If the van sells for about 956 more than you expected, the two are equal. If it brings 15,000, buying costs 53,943 and wins clearly. So the real question is not “lease or buy?”. It is “how sure are we about 12,000?”. Look at what four-year-old vans sell for this week.

A lease passes that risk to the leasing company. If you have no idea what the asset will be worth, that alone can be worth 703.

## Questions beyond the price

- **How long will you need it?** Ending a lease early is expensive. Selling is easy.
- **How hard will you use it?** Limits on distance and charges for damage add up.
- **What does cash do for you?** If 60,000 in the bank keeps you above your minimum, that matters more than 1%.
- **Does it lose its usefulness quickly?** Lease what is out of date in three years, and buy what lasts for fifteen.
- **What does tax do?** Rules differ between countries, for income tax and for VAT or sales tax. Add the real tax payments to both sides.

## In the accounts

Under IFRS, a lease of more than 12 months normally goes on the balance sheet, just as a loan would. So “it keeps debt off the books” is no longer a good reason. See [the three-year example](article-ifrs-16-leases.html).

## Read the contract

Before you sign, find five things: the total of all payments, what happens at the end, who pays for repairs, the price of leaving early, and whether the payment rises each year. Ask for the cash price too. Knowing it lets you calculate the interest hidden in the lease.

> Compare your own offer in the [lease or buy calculator](agent-lease-or-buy.html).

=== financial-ratios
pic: clipboard | Eight Ratios,|One|Company
cat: Financial analysis
svc: management-reporting
title: Eight financial ratios on one company, and what they say together
line: Each ratio asks a question. The answers only make sense as a group.
seo: Financial Ratios Explained on One Company | Marginova || Eight key financial ratios calculated for one company and read together: margins, liquidity, debt, collection and return, with a five-step way to analyse.
sum: 5450-3434=2,016; 2016-1640=376; 2016/5450*100=37.0; 376/5450*100=6.9; 780+470+310=1,560; 1560/620=2.5; (780+310)/620=1.8; 780/5450*365=52; 470/3434*365=50; 376/60=6.3; 900-310=590; 376/(800+590)*100=27; 2016*.05=101; 590/800~0.7

A single ratio is a hint. Eight of them on the same company tell a story. This page calculates them for one distributor, then reads them the way an analyst would.

## The company

|= Key figures. Illustrative figures.
|From profit and loss|Amount|From the balance sheet|Amount
|Revenue|5,450|Receivables|780
|Cost of sales|3,434|Stock|470
|Overheads|1,640|Cash|310
|Operating profit|376|Debts due within a year|620
|Interest|60|Loans|900
|||Equity|800

## The eight ratios

|= Sum and result
|Question|Sum|Result
|What do we keep of each sale? (gross margin)|2,016 ÷ 5,450|37.0%
|What is left after overheads? (operating margin)|376 ÷ 5,450|6.9%
|Can we pay what is due soon? (current ratio)|1,560 ÷ 620|2.5
|And without selling stock? (quick ratio)|1,090 ÷ 620|1.8
|How long do customers take?|780 ÷ 5,450 × 365|52 days
|How long does stock wait?|470 ÷ 3,434 × 365|50 days
|Can we carry the interest?|376 ÷ 60|6.3 times
|What do we earn on long-term money? (ROCE)|376 ÷ (800 + 590)|27%

In the last line, 590 is loans less cash.

## Read them together

**Overheads are the issue, not price.** 37.0% is kept after cost of sales, and only 6.9% remains at the end. Most of the gross profit goes on running the company. If overheads fell by 5% of gross profit, about 101, operating profit would rise by more than a quarter.

**It is safe, and perhaps a little lazy.** A current ratio of 2.5 is comfortable. Yet much of it is unpaid invoices and stock. Faster collection would turn safety into cash.

**Debt is no problem.** Profit covers interest more than six times.

**The return is good.** 27% is well above what most companies pay for money, so growth would add value if it can be done at the same margin.

Notice that the story needed four ratios together. The operating margin alone would have said “weak company”. ROCE alone would have said “excellent”.

## How to analyse any company in five steps

1. Calculate the same ratios for three years. Direction matters more than level.
2. Compare with two or three companies in the same industry, using the same formulas.
3. Find the ratio that changed most, and look for the reason in the notes or by asking.
4. Check with the cash flow statement. Good margins with weak cash need an explanation.
5. Write three sentences: what is strong, what is weak, and what you would ask management.

## Traps

- **There is no ideal current ratio.** Supermarkets do well below 1, and a builder at 1.5 may be in trouble.
- **Year-end figures are a photograph.** A seasonal business looks completely different in another month.
- **Definitions differ.** Always say what you put in, above all for debt and for capital.

> Calculate yours with the [ratio calculator](agent-ratio-explainer.html), or take the free [Financial Ratios course](ratios.html).

=== roce
pic: twoshops | Which Shop Earns More?
cat: Financial analysis
svc: strategic-planning
title: ROCE: why a shop with a 4% margin can beat one with 10%
line: Return depends on margin and on speed. Most managers watch only the first.
seo: ROCE: Formula, Example and How to Improve It | Marginova || ROCE explained with two shops: margin times capital turnover, why the lower-margin shop earns more, and four practical ways to raise return on capital.
sum: 1500*.1=150; 150/1000*100=15; 1500/1000=1.5; 5000*.04=200; 200/1000*100=20; 5000/1000=5.0; 1000-150=850; 150/850*100=17.6; 40/400*100=10; 150+40=190; 1000+400~1,400; 190/1400*100=13.6

ROCE, or return on capital employed, is operating profit divided by the long-term money used to earn it. It answers the owner's basic question: is my money working harder here than it would somewhere else?

**ROCE = operating profit ÷ (equity + net debt)**

## Two shops

Each uses 1,000 of capital, in stock, fittings and unpaid invoices.

|= The jeweller and the grocer. Illustrative figures.
||Jeweller|Grocer
|Sales|1,500|5,000
|Operating profit|150|200
|Margin|10%|4%
|Sales for each 1 of capital|1.5|5.0
|*ROCE|15%|20%

The jeweller earns more on each sale. The grocer uses the same money many times a year, and wins.

This is the useful way to write it: **ROCE = margin × speed**. 10% × 1.5 = 15%, and 4% × 5 = 20%.

## Four ways to raise it

**1. Improve the margin.** Price, mix, purchasing and overheads.

**2. Free idle capital.** If the jeweller clears 150 of old stock without losing sales, capital falls to 850 and ROCE rises to 17.6%. Profit has not changed at all.

**3. Sell more with what you have.** Longer opening hours, a second shift, an online channel from the same shelves.

**4. Leave what does not earn its place.** A branch with 400 of capital and 10 of profit pulls the average down.

Most teams are paid on margin and sales, so 1 and 3 get all the attention. The second is often the quickest.

## Use it to judge a new project

The jeweller can open a second branch with 400 of capital and expects 40 of profit, a return of 10%. Company profit would grow from 150 to 190. ROCE would drop from 15% to 13.6%.

Is that bad? It depends on what the money costs. At 8%, the branch creates value, even though the average falls. At 12%, the company gets bigger and poorer. Compare a new project with the **cost** of capital, not with today's average. Otherwise a very profitable company would reject good ideas, and a weak one would accept bad ones.

## When the number flatters

- **Old assets.** Equipment that is fully written off makes capital look small and the return high. The day you replace it, ROCE falls sharply.
- **Rented assets.** Two companies differ if one owns and the other rents. Leases on the balance sheet have reduced this problem under IFRS.
- **Year-end cleaning.** Use average capital over the year.
- **Knowledge businesses.** A consultancy has hardly any capital, so ROCE can be 200% and mean nothing. Look at profit for each person.

## Explain it to a branch manager

Do not start with the formula. Say: “You have 1,000 of the company's money in your shop. Last year it earned 150. Where is it standing still?” They will walk you straight to a shelf.

> Compare growth ideas by return with the [growth option ranker](agent-option-ranker.html).

=== sunk-costs
pic: doors | Stop It or Finish It?
cat: Investment decisions
svc: strategic-planning
title: Sunk costs: how to decide whether to stop a project
line: You have spent 180. That number should not appear in the decision.
seo: Sunk Cost Fallacy in Business: How to Decide | Marginova || The sunk cost fallacy with a business example: compare only future costs and benefits, set stopping points in advance, and close a project without blame.
sum: 100-70=30; 60-70=-10; 180+70=250; 100-250~-150; 120-70=50; 60+15~75; 75-70~5; 180+60~240

A sunk cost is money you have spent and cannot get back, whatever you do next. It feels important, because somebody approved it. For the decision in front of you, it is worth nothing.

## The project that is late

A company has spent 180 on a new system. Finishing it needs another 70. It will bring benefits worth 100 in today's money.

Two arguments fill the meeting:

- “We have spent 180. We cannot stop now.”
- “It will cost 250 in total and bring 100. We must stop now.”

Both are wrong, because both include the 180.

|= Only the future counts. Illustrative figures.
||Finish|Stop
|Still to pay|−70|0
|Benefits|+100|0
|*Result from today|+30|0

Finish it. You will regret having started, and you will still be 30 better off than if you walk away.

Now suppose new information cuts the benefits to 60. Finishing gives −10. Stop, even if only 70 of 250 is missing and it feels “nearly done”.

## Include what you can recover, and what else you could do

If you can sell the unfinished system for 15, stopping is worth 15. If the same 70 could go into another project that brings 120, that project earns 50, and it beats finishing for 30. The best alternative belongs in the comparison every time.

## Why sensible people get it wrong

- Stopping turns a hope into a loss with a name on it.
- The team has worked hard, and nobody wants to say it was for nothing.
- “Almost finished” is a feeling. The estimate of what is left has often been wrong three times already.
- The person who decides is the person who started it.

You cannot remove these feelings. You can arrange things so that they matter less.

## Four habits that help

1. **Set the stopping point at the beginning.** “If we have fewer than 50 paying users by June, we stop.” It is easy to agree when nobody has lost anything yet.
2. **Ask for a new estimate from scratch.** Do not subtract what was spent from the old budget. Ask what is still needed, starting today, from someone outside the project.
3. **Use the clean sheet question.** “If someone offered us this project today, for 70, with these benefits, would we buy it?”
4. **Let someone else decide.** Move the decision to a person who did not approve the start.

## Stop it well

When you do stop, write one page: what we expected, what happened, what we learned, and what we keep. Thank the team in public. If people are punished for stopping, the next failing project will stay alive for two more years, and that will cost far more than 180.

The past is still useful for learning. Look at the 180 when you plan the next project, and ask why the first estimate was so low. Just keep it out of the decision about this one.

> Run the numbers with the [stop or continue agent](agent-stop-or-continue.html).

=== new-branch
pic: twoshops | Open a|Second Branch?
cat: Investment decisions
svc: strategic-planning
title: Should you open a second branch? The two costs most plans miss
line: Payback is 6.4 years. Count the sales it takes from your first shop, and it is 16.
seo: Should You Open a Second Location? Worked Plan | Marginova || Opening a second location? A worked plan with start-up losses, break-even sales and the sales it takes from your first branch, plus a list to check first.
sum: 18/.4=45; 20*.4-18=-10; 28*.4-18=-6.8; 36*.4-18=-3.6; 45*.4-18=0; 3*(10+6.8+3.6)=61.2; 400+61.2=461.2; 60*.4-18=6; 6*12=72; 461.2/72=6.4; 400/72=5.6; 60*.15=9; 9*.4=3.6; 6-3.6=2.4; 2.4*12=28.8; 461.2/28.8=16

A second branch looks like a copy of the first, so owners copy the first one's profit into the plan. Two costs are usually missing: the losses while the new branch grows, and the customers it takes from the old one.

## The plan, in thousands

Fitting out and stock cost 400. Fixed costs are 18 a month. Of every sale, 40% is left after direct costs.

**Break-even sales:** 18 ÷ 40% = 45 a month.

**When mature,** the owner expects sales of 60 a month. Profit is then 60 × 40% − 18 = 6 a month, or 72 a year. Dividing 400 by 72 gives a payback of 5.6 years. This is where most plans stop.

## Missing cost 1: the first months

|= Sales grow, and losses come first. Illustrative figures.
|Months|Sales a month|Result a month|Total
|1 to 3|20|−10.0|−30.0
|4 to 6|28|−6.8|−20.4
|7 to 9|36|−3.6|−10.8
|10 to 12|45|0.0|0.0
|*First year|||−61.2

The money you need is not 400. It is 461.2, and payback becomes 6.4 years. If you have only 400, it is all spent by opening day, and nothing is left for the first month’s loss, however good the location is.

## Missing cost 2: your own customers

If the new branch is close to the old one, some of its sales are not new. Say 15% come from the first shop. That is 9 a month, and it carried 3.6 of profit. The company gains only 2.4 a month, or 28.8 a year.

461.2 ÷ 28.8 = **16 years**.

The branch still reports a profit of 6 a month. It looks fine in every report, while the company has made a very slow investment. Always judge a new branch by what the **whole company** gains.

## How to find your own 15%

Ask customers in the first shop for their postcode during two weeks. Mark on a map how many live closer to the new place. It costs almost nothing, and it is the most valuable research you can do before you sign a lease.

## Check before you sign

- **Can the first branch run without you?** If you leave it, its profit may fall. Spend a month away from it as a test.
- **Who will manage the new one?** Name the person before you name the street.
- **What does the lease say** about the length, a way out and fit-out support? A break clause after year two can be worth more than a lower rent.
- **What if sales reach 48 and not 60?** Then the branch earns 1.2 a month, and you have a second job without pay.
- **What else could 461 do?** Longer hours, delivery or a better website might bring the same sales without a lease.

## Set the stopping point now

Write down: “If sales are below 36 a month at the end of month nine, we use the break clause.” The table above tells you what to expect at that time, so the limit is not a guess.

> Put your figures into the [new branch agent](agent-new-branch.html), then try the [Which Site Should Open?](projects.html#two-sites) project.

=== quality-of-earnings
pic: read | Is the Profit Real?
cat: Due diligence
svc: financial-modelling
title: Quality of earnings: is the profit you are buying real?
line: Reported EBITDA of 520 becomes 430, and the price falls by 540.
seo: Quality of Earnings: Adjustments, with Example | Marginova || Quality of earnings explained for buyers and sellers: a worked EBITDA adjustment from 520 to 430, what it does to the price, and a list to prepare early.
sum: 520-60-45-20+35=430; 520*6=3,120; 430*6=2,580; 3120-2580=540; 100+45=145; 390-300=90; 540/90=6

When a business is sold at a multiple of EBITDA, every 1 of profit is worth 5, 6 or more in the price. So buyers check whether the profit is normal, repeatable and complete. That work is called a quality of earnings review.

## From reported to normal

|= Adjusting one year. Illustrative figures.
|Item|EBITDA|Why
|*Reported|520|
|Insurance payment received|−60|Will not happen again
|Owner's pay below market|−45|The owner takes 100. A manager costs 145
|Missing supplier bill|−20|Belongs to this year
|Legal case, finished|+35|Cost will not repeat
|*Normal EBITDA|430|

At a multiple of 6, the price drops from 3,120 to 2,580. Four lines are worth 540. Note that adjustments go both ways, and a careful seller finds the last one before the buyer asks.

## Where reviewers look

- **Revenue at the year end.** Were January's deliveries invoiced in December? They compare the last two weeks of the year with the first two of the next.
- **One-off items.** A cost that has been “one-off” for three years is normal.
- **The owner's costs.** Family salaries, private cars and rent paid below or above the market.
- **Margins by customer.** Is the growth from one contract that ends in June?
- **Costs that have been postponed.** Maintenance, hiring and marketing can be cut for a year to dress up profit. The buyer pays for it afterwards.
- **Cash.** Does EBITDA turn into money? Several years of a widening gap raise doubts about everything else.

## Working capital belongs in the price

A business is normally sold with a normal amount of stock, receivables and payables. Suppose the average over 12 months is 390, and the seller delivers 300, because they collected early and stopped buying. The buyer must put in 90 on day one, and will ask to take it off the price. Agree the normal level and the formula in writing before the final offer.

## If you are selling

Start 12 to 24 months early.

1. Run private costs outside the company.
2. Pay yourself a market salary, at least in a separate calculation.
3. Close each month properly, with reconciled balance sheets.
4. Collect the contract and the invoice for every adjustment you will claim.
5. Do your own review first. A surprise you find is a line in a table. A surprise the buyer finds is a reason to lower the price, and to doubt the rest.

## If you are buying

Ask for monthly figures for three years. Yearly accounts hide the season, the trend and most tricks. Talk to the five largest customers before you sign, if the seller allows it. And do not let an adjusted number replace the reported one in your mind. Read each adjustment, and ask what proof there is.

An audit does not do this job. It checks whether the accounts are fairly stated under the rules. It does not ask whether next year will look the same.

> Learn the full process in the free course [Due Diligence with AI](aidd.html), and test the price with the [valuation calculator](agent-valuation-range.html).
