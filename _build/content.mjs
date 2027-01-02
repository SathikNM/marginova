// All page copy that repeats: services and articles.
export const services = [
  { id: 'management-reporting', name: 'Management reporting', vis: 'report', tone: '',
    line: 'A monthly report that opens with the result, explains it, and ends with what to decide.',
    lead: 'Your accounts say what happened. A management report says why, and what to do about it. We build yours around the way your business makes money, then produce it every month.',
    gets: ['Profit and loss, balance sheet and cash flow, each against budget and last year', 'Results by branch, project, product or customer group, where your data allows it', 'A one-page summary with the headline, the drivers and the open decisions', 'Written commentary in plain language, with no finance shorthand', 'A list of data problems found along the way, with a fix for each'],
    needs: ['Trial balance or ledger export for the last 12 to 24 months', 'Your current report, if you have one', 'One person who can answer questions about unusual entries'],
    asks: ['Did we make money this month, and where?', 'Which branch, product or customer pulls the margin down?', 'What changed since last month?'],
    faq: [['Our books close late. Can you still report on time?', 'We start with what is slowing the close. Often a few accruals and one bank reconciliation hold up everything else. Until that is fixed, we can issue a flash result with estimates clearly marked.'], ['Do you replace our accountant?', 'No. Your accountant keeps the books and files the statutory accounts. We turn those books into information that managers can act on.'], ['IFRS or GAAP?', 'Either. We follow the framework your statutory accounts use, and show any management adjustments separately so the two always reconcile.']],
    post: 'board-pack' },
  { id: 'budgeting-forecasting', name: 'Budgeting and forecasting', vis: 'forecast', tone: 'b',
    line: 'An annual budget built from real drivers, then a rolling forecast that keeps it honest.',
    lead: 'A budget is a set of decisions with numbers attached. We build it from volumes, prices, people and contracts, so when one of those changes you can see what it does to profit and cash.',
    gets: ['A driver-based budget by month and by department', 'A clear list of assumptions, each with an owner', 'Budget profit, balance sheet and cash that agree with each other', 'A rolling forecast that replaces budget months with actual results', 'Budget meetings run for you, from first draft to sign-off'],
    needs: ['Two years of monthly results', 'Headcount and pay details, contracts and price lists', 'Time with each budget owner'],
    asks: ['What will this year look like if nothing changes?', 'Can we afford the next five hires?', 'Where will we land against budget?'],
    faq: [['When should we start?', 'About three months before the year begins is comfortable. If the year has already started, we build a forecast for the remaining months and use that as the baseline.'], ['How often should the forecast change?', 'Monthly for most companies. Quarterly works where revenue is contracted and costs are steady.'], ['Can we keep working in Excel?', 'Yes. We build in Excel or Google Sheets unless you already use a planning tool.']],
    post: 'driver-budget' },
  { id: 'financial-modelling', name: 'Financial modelling', vis: 'model', tone: '',
    line: 'Three-statement models and scenarios for funding, pricing, expansion and investment.',
    lead: 'A good model lets you test a decision before you pay for it. We build models that link profit, balance sheet and cash, and that someone other than the builder can follow.',
    gets: ['A linked three-statement model with inputs, workings and results kept apart', 'High, base and low cases you can switch between', 'Sensitivity tables for the assumptions that matter most', 'Built-in checks that flag an error as soon as it appears', 'A handover session and a short written guide'],
    needs: ['The decision the model has to support', 'Historical results and any existing model', 'Your view of prices, volumes and timing'],
    asks: ['How much funding do we need, and when?', 'Does the new branch pay back?', 'What happens to cash if sales arrive three months late?'],
    faq: [['Will we own the model?', 'Yes. You receive the full working file with nothing locked or hidden.'], ['Can you review a model we already have?', 'Yes. We test the logic, list each problem by how much it changes the answer, and repair it if you want us to.'], ['Do you value companies?', 'We build the forecasts and cash flows a valuation rests on. Where you need a formal valuation opinion, a licensed valuer should issue it.']],
    post: 'model-checks' },
  { id: 'cash-flow-planning', name: 'Cash flow planning', vis: 'cash', tone: 'i',
    line: 'A 13-week view of cash that shows the tight week early enough to act on it.',
    lead: 'Profitable companies still run out of cash. We map what comes in and goes out each week, find the low point, and show which actions move it.',
    gets: ['A 13-week cash forecast by week, built from real receipts and payments', 'A longer monthly view tied to your budget', 'Runway and burn rate for companies that are still investing', 'Receivable, payable and stock days, with the cash each day is worth', 'A weekly comparison of forecast against actual cash'],
    needs: ['Bank balances and recent statements', 'Receivable and payable ageing', 'Payroll, tax, rent and loan dates'],
    asks: ['Can we cover payroll and suppliers next month?', 'How many months of runway do we have?', 'How much cash is sitting in unpaid invoices?'],
    faq: [['Why 13 weeks?', 'It covers a full quarter, so it catches payroll, tax and rent cycles, and it is short enough to forecast from real invoices.'], ['Who updates it?', 'You choose. We can run it for you each week, or set it up and train your team to do it.'], ['Can a bank use it?', 'Yes. We can shape the output to match what a lender asks for, including covenant tests.']],
    post: '13-week-cash' },
  { id: 'variance-analysis', name: 'Variance and KPI analysis', vis: 'variance', tone: 'g',
    line: 'Profit bridges and a short set of measures that explain why results moved.',
    lead: 'Saying that costs were higher than budget explains nothing. We split each gap into price, volume, mix and cost, so every variance leads to a cause and a person who can change it.',
    gets: ['Profit bridges against budget, last month and last year', 'Price, volume, mix and cost effects shown separately', 'A KPI set chosen for your business, with written definitions', 'A dashboard with targets and trends', 'A follow-up list of causes, owners and dates'],
    needs: ['Budget and actual results at the same level of detail', 'Sales data by product or customer, with quantities', 'Any targets you already use'],
    asks: ['Sales went up, so why did profit not?', 'Is the overspend timing or a real problem?', 'Which five numbers should we watch every week?'],
    faq: [['How many KPIs should we have?', 'Between five and ten on the main page. More than that and nobody can say which one matters.'], ['We only have total sales, not quantities. Is that enough?', 'Enough to start. We can show margin and cost effects now, and add price and volume once quantities are available.'], ['Which measures suit a subscription business?', 'Usually recurring revenue, net revenue retention, gross margin, acquisition cost against lifetime value, and burn.']],
    post: 'sales-up-profit-flat' },
  { id: 'board-investor-reporting', name: 'Board and investor reporting', vis: 'board', tone: '',
    line: 'Packs that a board, a bank or an investor can read in ten minutes and trust.',
    lead: 'Boards and investors want the same things: the result, the outlook, the risks and what you need from them. We prepare the pack and make sure every number in it agrees with the next.',
    gets: ['A board pack with results, forecast, cash, risks and decisions', 'Monthly or quarterly investor updates', 'Lender reports, including covenant calculations', 'Financial schedules for a data room', 'A list of likely questions with prepared answers'],
    needs: ['Your meeting calendar and reporting deadlines', 'Shareholder, loan or investment agreements that set reporting terms', 'The last pack you sent'],
    asks: ['What does the board need to decide?', 'Are we inside our loan covenants?', 'What will an investor ask first?'],
    faq: [['Do you join the board meeting?', 'We can join to present the finance section, or brief you beforehand so you can present it yourself.'], ['Can you use our own template?', 'Yes. If your board or fund has a set format, we work in it.'], ['How do you keep the numbers confidential?', 'We agree who can see what before any data moves, and we are happy to sign a non-disclosure agreement.']],
    post: 'board-pack' },
  { id: 'ai-finance', name: 'AI agents for finance', vis: 'agent', tone: 'b', more: ['ai-check.html', 'Check if you are ready'],
    line: 'Agents that draft, match and flag, with a person who approves every result.',
    lead: 'AI is good at first drafts and at looking through thousands of lines. It is bad at knowing when it is wrong. We set up agents around that fact, so you save the hours and keep the control.',
    gets: ['A ranked list of your tasks, by hours saved and by risk', 'One agent at a time, tested on months you have already closed', 'A source for every number an agent writes', 'Approval steps and a log of who accepted what', 'A one-page AI policy and training for your team'],
    needs: ['A list of the tasks your finance team repeats', 'Read-only exports from the systems involved', 'One person who will own the agent after we leave'],
    asks: ['Which finance task should we automate first?', 'How do we know the AI is right?', 'What must AI never be allowed to do?'],
    faq: [['Will AI see our confidential data?', 'Only in tools you approve in writing. We agree which data goes where before we start, and we test with names removed.'], ['Will it replace our finance team?', 'No. It takes over drafting and matching. Someone still has to judge, decide and sign.'], ['What if our data is messy?', 'Then we fix that first. An agent on bad data gives you wrong answers faster.']],
    post: 'ai-first-draft' },
  { id: 'pricing-profitability', name: 'Pricing and profitability', vis: 'price', tone: '', file: 'price-volume-mix',
    line: 'Which products, customers and discounts make money, and what to change first.',
    lead: 'Most companies know their total margin and guess the rest. We show profit by product, customer and channel after the costs people forget, then test what a new price would do.',
    gets: ['Margin by product, customer and channel', 'The cost of discounts, delivery and small orders', 'A price test showing how much volume you can afford to lose', 'A list of customers and products to reprice, fix or stop', 'A price and discount policy your sales team can use'],
    needs: ['Sales by product and customer, with quantities', 'Product costs and discount records', 'A view of what competitors charge, if you have one'],
    asks: ['Which customers cost us money?', 'What happens to profit if we raise prices by 3%?', 'Who may give a discount, and how much?'],
    faq: [['Will customers leave if we raise prices?', 'Some may. We work out how many you could lose before you are worse off, so you decide with a number in front of you.'], ['Our product costs are rough. Does that matter?', 'Rough costs still show the extremes. We start there and only refine the ones that could change a decision.'], ['Do you set the prices?', 'You do. We show what each choice is likely to do to profit and cash.']],
    post: 'markup-vs-margin' },
  { id: 'strategic-planning', name: 'Strategy and growth planning', vis: 'plan', tone: 'i', file: 'three-statement-model',
    line: 'Turn a goal into a plan with numbers, milestones and a price for each choice.',
    lead: 'A strategy that never meets the numbers is a wish. We take your main choices, such as a new market, a second branch or a big hire, and show what each one costs, earns and risks.',
    gets: ['A three-year plan on one page, with the model behind it', 'Side-by-side options with profit, cash and payback', 'Milestones that tell you to continue, change or stop', 'Funding need, timing and the case for a lender or investor', 'A quarterly review that compares the plan with what happened'],
    needs: ['The two or three choices you are weighing', 'Your last two years of results', 'Half a day with the people who will carry it out'],
    asks: ['Which growth option pays back first?', 'What can we afford to try?', 'At what point should we stop?'],
    faq: [['We are small. Do we need a strategy?', 'You need to choose what not to do. For a small company, that can fit on one page.'], ['How is this different from a budget?', 'A budget covers one year in detail. The plan covers three years and the few choices that shape them.'], ['Do you help us raise money?', 'We prepare the plan, the model and your answers. We do not sell shares or arrange loans.']],
    post: 'strategy-one-page' }
];

const T = (cap, head, rows, sums = []) => `<div class="scroll"><table><caption>${cap}</caption><thead><tr>${head.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map((q, i) => `<tr${sums.includes(i) ? ' class="sum"' : ''}><th scope="row">${q[0]}</th>${q.slice(1).map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;

export const posts = [
  { id: 'sales-up-profit-flat', vis: 'variance', cat: 'Variance analysis', bg: 'var(--cream)', svc: 'variance-analysis',
    title: 'Sales beat budget. Why did profit stay flat?', line: 'Split one month into volume, discounts and supplier costs, and the answer appears.',
    body: `<p>A trading company sells 1,240 against a budget of 1,180. The sales team celebrates. Then the profit line arrives, and gross profit is exactly where the budget said it would be.</p>
<p>Nothing is wrong with the accounts. One thing went right and two went wrong, and the totals hid all three.</p>
<h2>Start with the gap, then break it up</h2>
<p>Revenue came in 60 above budget. That 60 is the net of two effects: extra volume worth 70, and discounts that gave 10 away.</p>
<p>The extra volume had to be bought as well. At a budgeted margin of 40%, sales of 70 bring 28 of gross profit. Then supplier prices rose, which took 18 more.</p>
${T('Gross profit, budget to actual. Illustrative figures.', ['Effect', 'Gross profit'], [['Budget', '472'], ['More units sold', '+28'], ['Discounts given', '−10'], ['Supplier prices', '−18'], ['Actual', '472']], [0, 4])}
<h2>Each bar has a different owner</h2>
<ul><li><strong>Volume</strong> belongs to sales. It worked, so find out what drove it.</li><li><strong>Discounts</strong> belong to whoever approves them. Ask whether the discount won the volume or was simply given away.</li><li><strong>Supplier prices</strong> belong to purchasing. Ask whether the rise is permanent, and whether you can pass it on.</li></ul>
<p>The net variance was zero. A report that only shows totals would have marked this month green and moved on.</p>
<h2>What it means for next month</h2>
<p>Gross margin fell from 40.0% to 38.1%. If volume returns to budget while the discounts and supplier prices stay, the company loses the 28 and keeps the 28 of damage.</p>
<p class="note">Try your own numbers in the <a href="tools.html#bridge">profit bridge calculator</a>, or see this month laid out in full in the <a href="sample-report.html">sample report</a>.</p>` },
  { id: 'markup-vs-margin', vis: 'price', cat: 'Pricing', bg: 'var(--pale)', svc: 'variance-analysis',
    title: 'Markup is not margin, and mixing them up is expensive', line: 'The same 25% gives two different prices. On 10,000 units the gap is 66,667.',
    body: `<p>An owner wants a 25% margin. The product costs 80, so the team adds 25% and sells at 100. Everyone believes the target is met. The real margin is 20%.</p>
<h2>One divides by cost, the other by price</h2>
<ul><li><strong>Markup</strong> is profit divided by cost. 20 ÷ 80 = 25%.</li><li><strong>Margin</strong> is profit divided by price. 20 ÷ 100 = 20%.</li></ul>
<p>To earn a 25% margin on a cost of 80, divide the cost by one minus the margin: 80 ÷ 0.75 = 106.67. The shortfall is 6.67 a unit. Sell 10,000 units and the slip costs 66,667.</p>
${T('Markup needed to reach a target margin', ['Target margin', 'Markup on cost', 'Price if cost is 80'], [['20%', '25.0%', '100.00'], ['25%', '33.3%', '106.67'], ['30%', '42.9%', '114.29'], ['40%', '66.7%', '133.33'], ['50%', '100.0%', '160.00']])}
<h2>Discounts hurt more than they look</h2>
<p>Take the item sold at 100 that costs 80. A 10% discount cuts the price to 90 and the profit from 20 to 10. You now need to sell twice as many units to earn the same gross profit.</p>
<p>At a 40% margin, the same discount cuts profit from 40 to 30, and you need a third more units. The thinner the margin, the more dangerous the discount.</p>
<h2>Three habits that prevent it</h2>
<ul><li>Write “margin on price” or “markup on cost” in full on every price list.</li><li>Put the formula in the quoting sheet, so nobody does it from memory.</li><li>Show the extra volume needed beside every discount request.</li></ul>
<p class="note">The <a href="tools.html#price">price calculator</a> does all three sums at once.</p>` },
  { id: '13-week-cash', vis: 'cash', cat: 'Cash flow', bg: 'var(--pale)', svc: 'cash-flow-planning',
    title: 'How to build a 13-week cash forecast people keep using', line: 'Work from invoices and payment dates, not from the profit and loss account.',
    body: `<p>Most cash forecasts are abandoned within a month, usually because they were built from the budget. A budget says when you earn money. A cash forecast has to say when it reaches the bank.</p>
<h2>1. Begin with the bank balance</h2>
<p>Use the actual balance today, less any payments that have been released but not cleared. If you start from the ledger, reconcile it first.</p>
<h2>2. Place receipts by customer behaviour</h2>
<p>List the open invoices and move each one to the week that customer really pays. If your largest customer takes 55 days on 30-day terms, use 55. For sales you have not invoiced yet, apply the average delay.</p>
<h2>3. Put fixed dates in first</h2>
<p>Payroll, rent, tax and loan payments do not move, so enter them before anything else. Then add suppliers in the week you plan to pay them.</p>
<h2>4. Mark the lowest week</h2>
<p>The closing balance in week 13 matters less than the lowest balance on the way there. Agree a minimum with whoever runs the company, and draw it on the chart.</p>
${T('A tight fortnight, simplified. Illustrative figures.', ['', 'Week 8', 'Week 9'], [['Opening cash', '530', '476'], ['Receipts', '236', '214'], ['Payroll and rent', '0', '−182'], ['Suppliers and tax', '−290', '−120'], ['Closing cash', '476', '388']], [4])}
<h2>5. Compare every week</h2>
<p>On the same day each week, replace the forecast with the actual figure and write one line on every large miss. After six weeks you will know which customers and which cost lines you always get wrong. That is the point at which people start to trust it.</p>
<h2>When the low point is too low</h2>
<p>You have more choices eight weeks out than you do on payroll day: collect earlier, agree supplier dates, delay a purchase, or speak to the bank while the forecast still looks calm.</p>` },
  { id: 'driver-budget', vis: 'forecast', cat: 'Budgeting', bg: 'var(--pale)', svc: 'budgeting-forecasting',
    title: 'Build a driver-based budget in five steps', line: 'Replace “last year plus 8%” with the handful of things that really move the result.',
    body: `<p>“Last year plus 8%” is quick, and it teaches you nothing. When the year goes off course, nobody can say which part of the 8% was wrong. A driver-based budget can.</p>
<h2>1. Find the few drivers that matter</h2>
<p>For most companies, five to eight inputs explain most of the result: units, price, cost per unit, headcount, average pay, rent, and days to collect cash. Give the detail to those and keep everything else simple.</p>
<h2>2. Build revenue from quantity and price</h2>
<p>A services firm might use people × working days × share of days billed × day rate. Ten people, 20 days, 70% billed and a rate of 600 gives 84,000 a month. If the share billed drops to 65%, revenue falls to 78,000. Now the conversation is about something you can manage.</p>
<h2>3. Tie each cost to a cause</h2>
<ul><li>Costs that move with sales follow units.</li><li>People costs follow a hiring plan with names or roles and start months.</li><li>Fixed costs follow contracts and their renewal dates.</li></ul>
<h2>4. Carry it through to cash</h2>
<p>Growth often costs cash before it earns any. Add collection days, supplier days, stock and capital spending, and check that the low point in cash is one you can fund.</p>
<h2>5. Give each assumption an owner</h2>
<p>Next to each driver, write its value, where it came from and who owns it. When a variance appears in month three, you know who to ask and what they expected.</p>
<h2>Then keep it moving</h2>
<p>Leave the budget fixed as the target. Beside it, run a forecast that swaps in actual results each month and updates the drivers. The budget tells you what you promised, and the forecast tells you where you will land.</p>` },
  { id: 'board-pack', vis: 'board', cat: 'Board reporting', bg: 'var(--cream)', svc: 'board-investor-reporting',
    title: 'What belongs in a board pack, and what to cut', line: 'Seven sections, one page of summary, and a test for every page after that.',
    body: `<p>A long pack feels thorough. In practice, directors read the first pages closely and skim the rest, so a risk on page 34 has been disclosed and still missed.</p>
<h2>The seven sections that earn their place</h2>
<ol><li><strong>Summary.</strong> The result, the reason, the outlook and the decisions needed, on one page.</li><li><strong>Results.</strong> Profit and loss against budget and last year, with gross margin.</li><li><strong>What moved.</strong> A profit bridge with three to six bars.</li><li><strong>Outlook.</strong> The full-year forecast against budget, and what changed since the last meeting.</li><li><strong>Cash.</strong> Balance, low point, runway where relevant, and covenant headroom.</li><li><strong>Measures.</strong> Five to ten KPIs with target and trend.</li><li><strong>Risks and decisions.</strong> What could go wrong, who is handling it, and what you want approved.</li></ol>
<h2>What to cut</h2>
<ul><li>Account-level detail. Offer it on request.</li><li>Charts that nobody comments on.</li><li>Tables with variances and no explanation.</li><li>Good news that changes no decision.</li></ul>
<h2>The test for every page</h2>
<p>Ask what a director would do differently after reading it. If the answer is nothing, move the page to an appendix or drop it.</p>
<h2>Check the numbers against each other</h2>
<p>Trust goes quickly when cash on page 2 differs from cash on page 9. Before you send the pack, check that profit, cash and headcount match everywhere they appear, and that the forecast begins from the actual figures you are reporting.</p>
<p class="note">See all of this in our <a href="sample-board-pack.html">sample board pack</a>, which you can read online.</p>` },
  { id: 'model-checks', vis: 'checks', cat: 'Financial modelling', bg: 'var(--pale)', svc: 'financial-modelling',
    title: 'Seven checks before you trust a financial model', line: 'Most serious model errors show up in under an hour if you know where to look.',
    body: `<p>You have been handed a model, and a real decision depends on it. You do not need to read every formula. Run these seven checks first.</p>
<h2>1. Does the balance sheet balance?</h2>
<p>In every period and in every scenario. Then make sure nobody forced it with a balancing figure.</p>
<h2>2. Does closing cash match the cash flow?</h2>
<p>Closing cash on the balance sheet should equal opening cash plus the movements in the cash flow statement, month by month.</p>
<h2>3. Do past months agree with the accounts?</h2>
<p>Compare the last closed year with the ledger. If history is wrong, the forecast began from the wrong place.</p>
<h2>4. Are there typed numbers inside formulas?</h2>
<p>A growth rate typed into one cell of a row will ignore every scenario you run. Inputs should sit in one place, clearly marked.</p>
<h2>5. What happens at the extremes?</h2>
<p>Set sales to zero. Revenue and variable costs should vanish while fixed costs stay. Double the price and see whether tax and receivables respond.</p>
<h2>6. Do the ratios stay believable?</h2>
<p>Look at gross margin, revenue per employee and collection days across the forecast. A margin that climbs from 38% to 61% needs a reason that someone can say out loud.</p>
<h2>7. Does the low case still fund itself?</h2>
<p>Run lower sales, slower collections and a delayed launch together. If cash goes negative, the model has told you how much funding you need. That may be its most useful answer.</p>
<p class="note">Two failed checks are usually enough to stop and repair the model before anyone uses its results.</p>` },
  { id: 'ai-first-draft', vis: 'agent', cat: 'AI in finance', bg: 'var(--pale)', svc: 'ai-finance',
    title: 'Let AI write the first draft, never the last number', line: 'What to hand over first, what to keep, and four rules that catch most mistakes.',
    body: `<p>Finance leaders use AI and do not fully trust it. Both are reasonable. In <a href="https://www.itpro.com/business/business-strategy/finance-teams-are-wasting-a-quarter-of-their-week-checking-ai-slop">a 2026 Datarails survey of 270 CFOs</a>, teams spent about 26% of their week checking AI output, and only 5% would send an AI report to the board without a human review.</p>
<p>The lesson is to choose work where checking is quick. If checking takes as long as doing, you have saved nothing.</p>
<h2>Good first jobs</h2>
<ul><li><strong>Matching.</strong> Bank lines, supplier statements and duplicate invoices. A wrong match is easy to see.</li><li><strong>First drafts.</strong> Variance commentary, payment reminders and meeting notes. You edit instead of starting from nothing.</li><li><strong>Looking for the odd one out.</strong> A payment twice the usual size, or a margin that jumped.</li><li><strong>Asking hard questions.</strong> Give it your board summary and ask what a director would challenge.</li></ul>
<h2>Jobs to keep</h2>
<ul><li>Approving payments and posting journals.</li><li>Choosing an assumption, such as next year’s price.</li><li>Any message to a customer, bank or tax office.</li><li>The final number in a report.</li></ul>
<h2>Four rules that catch most mistakes</h2>
<ol><li><strong>No source, no number.</strong> Each figure points to the row it came from.</li><li><strong>Let the spreadsheet do the sums.</strong> Use AI for words and checks, and formulas for arithmetic.</li><li><strong>Make “I do not know” an allowed answer.</strong> Ask for “cause not in the data” instead of a guess.</li><li><strong>Test on a month you know.</strong> Run it on three closed months and compare it with what you reported.</li></ol>
<h2>A small example</h2>
<p>An AI draft says: “Sales beat budget by 60, a strong month for profit.” The first half is right. Gross profit was 472 against a budget of 472, so the second half is wrong. A rule that every claim needs a source would have stopped it.</p>
<p class="note">Watch that exact mistake get caught in the <a href="ai.html#demo">agent demonstration</a>, or copy a <a href="ai-prompts.html">prompt</a> that asks for sources.</p>` },
  { id: 'strategy-one-page', vis: 'plan', cat: 'Strategy', bg: 'var(--pale)', svc: 'strategic-planning',
    title: 'Put your strategy on one page, with numbers', line: 'Compare each choice by cost, payback and the point where you would stop.',
    body: `<p>Ask five managers what the strategy is and you may hear five answers. Ask what it costs and you may hear none. One page can fix both.</p>
<h2>1. Write the goal as a number and a date</h2>
<p>“Grow the business” cannot fail, so it cannot guide anyone. “Operating profit of 600 by the end of year three” can.</p>
<h2>2. List the choices, including doing nothing</h2>
<p>Most companies have three or four real options. Put them side by side and use the same measures for each.</p>
${T('Three ways to grow. Illustrative figures.', ['Choice', 'Cash needed', 'Extra cash a year', 'Payback'], [['Raise prices by 3%', '10', '120', '1 month'], ['Second sales team', '150', '100', '18 months'], ['New branch', '400', '160', '30 months']])}
<h2>3. Look at what the ranking hides</h2>
<p>The price rise pays back first, but you can only do it once in a while. The branch is slowest and may matter most in year five. The table does not decide for you. It shows what you are choosing between.</p>
<h2>4. Set the stopping point before you start</h2>
<p>For each choice, write the number that would make you stop, and the date you will look at it. For the branch it could be: “If monthly sales are below 45 by month nine, we close it.” That is much easier to agree today than in month nine.</p>
<h2>5. Say what you will not do</h2>
<p>Every yes uses cash and attention. Write down the two good ideas you are turning away this year, so nobody restarts them quietly.</p>
<h2>Then check it every quarter</h2>
<p>Put the plan beside the actual results for four quarters a year. Change the plan when the facts change, and write down why.</p>
<p class="note">The <a href="reports.html#three-statement-model">three-statement model</a> lets you test each choice in a base, high and low case.</p>` }
];

// Report library. To add one: put the file in /downloads and add an entry here.
export const reports = [
  { id: 'management-report', vis: 'report', svc: 'management-reporting', name: 'Monthly management report', line: 'A one-page result with measures, profit against budget and an EBITDA bridge.',
    inside: ['Month and year to date, against budget', 'Bridge that checks itself against the accounts', 'PDF version with commentary, forecast and cash'], files: [['Excel', 'marginova-management-report.xlsx'], ['PDF', 'marginova-management-report.pdf']], view: 'sample-report.html' },
  { id: 'budget-and-forecast', vis: 'forecast', svc: 'budgeting-forecasting', name: 'Budget and rolling forecast', line: 'Twelve months built from units, prices, people and costs. Type in actual results as the year goes on.',
    inside: ['Separate drivers for budget and forecast', 'Actual months replace forecast months with one switch', 'Full-year landing against budget'], files: [['Excel', 'marginova-budget-and-forecast.xlsx']] },
  { id: '13-week-cash', vis: 'cash', svc: 'cash-flow-planning', name: '13-week cash forecast', line: 'Weekly receipts and payments, the lowest week, and a test for customers who pay late.',
    inside: ['Receipts by customer, payments by type', 'Warning when cash falls below your minimum', 'Late payment test in one cell'], files: [['Excel', 'marginova-13-week-cash-forecast.xlsx']] },
  { id: 'three-statement-model', vis: 'model', svc: 'financial-modelling', name: 'Three-statement model', line: 'Profit and loss, balance sheet and cash flow for five years, with base, high and low cases.',
    inside: ['Scenario switch that drives the whole model', 'Every assumption on one sheet', 'Five checks that must pass'], files: [['Excel', 'marginova-three-statement-model.xlsx']] },
  { id: 'price-volume-mix', vis: 'variance', svc: 'variance-analysis', name: 'Price, volume, mix and cost analysis', line: 'Shows how much of a gross profit change came from each cause, product by product.',
    inside: ['Five sample products', 'Four effects that add up to the full change', 'Bridge chart ready to paste into a report'], files: [['Excel', 'marginova-price-volume-mix.xlsx']] },
  { id: 'board-pack', vis: 'board', svc: 'board-investor-reporting', name: 'Board pack', line: 'A 26-page pack for a made-up medical supplies company. Five questions lead from the result to the decisions.',
    inside: ['Budget, variance, 14 KPIs, cash, bank limits, forecast and next year’s budget', 'Every heading states its conclusion, and every page says what comes next', 'The Excel file works out profit, variance and KPIs for any period you choose'], files: [['PDF', 'marginova-board-pack.pdf'], ['Excel', 'marginova-board-pack.xlsx']], view: 'sample-board-pack.html' }
];

// Practice topics on the Courses page. "answer" is a number; "why" appears after the student checks.
export const topics = [
  { name: 'Reading a monthly report', skill: 'Find the headline in a set of accounts and explain it in two sentences.', q: 'Revenue is 900, cost of sales is 540 and overheads are 270. What is the gross margin, in %?', answer: 40, why: 'Gross profit is 900 − 540 = 360, and 360 ÷ 900 = 40%. Overheads come later, so they do not affect gross margin.', post: 'board-pack', report: 'management-report' },
  { name: 'Pricing and margin', skill: 'Set a price from a target margin and judge what a discount costs.', q: 'An item costs 60 and you want a 40% margin. What price do you charge?', answer: 100, why: 'Divide the cost by one minus the margin: 60 ÷ 0.60 = 100. Adding 40% to cost gives 84, which is only a 28.6% margin.', post: 'markup-vs-margin', tool: 'tools.html#price' },
  { name: 'Variance analysis', skill: 'Split a gap into volume, mix, price and cost, and name who can act on it.', q: 'You budgeted 1,000 units at a price of 50. You sold 1,100 at 48. What is the price effect on revenue? Use a minus sign if it is negative.', answer: -2200, why: 'The price fell by 2 on each of the 1,100 units sold, so the effect is −2 × 1,100 = −2,200.', post: 'sales-up-profit-flat', report: 'price-volume-mix' },
  { name: 'Cash forecasting', skill: 'Turn invoices and payment dates into a weekly cash forecast.', q: 'Opening cash is 300. You collect 420, then pay 260 of salaries and 310 to suppliers. What is closing cash?', answer: 150, why: '300 + 420 − 260 − 310 = 150. The invoices you issue this week do not count until customers pay them.', post: '13-week-cash', report: '13-week-cash' },
  { name: 'Budgeting from drivers', skill: 'Build a budget from people, volumes and prices, with an owner for each assumption.', q: 'A firm has 12 people, 21 working days, 75% of days billed and a day rate of 500. What is monthly revenue?', answer: 94500, why: '12 × 21 = 252 days. 75% of that is 189 billed days, and 189 × 500 = 94,500.', post: 'driver-budget', report: 'budget-and-forecast' },
  { name: 'Financial modelling', skill: 'Link profit, balance sheet and cash, then test the model until it fails.', q: 'Receivables open at 200 and close at 260. Sales on credit are 1,500. How much cash did you collect?', answer: 1440, why: '200 + 1,500 − 260 = 1,440. Receivables rose by 60, so 60 of the sales is still waiting to be paid.', post: 'model-checks', report: 'three-statement-model' },
  { name: 'Checking AI output', skill: 'Read an AI draft, trace its numbers and catch the claim that is not true.', q: 'An AI draft says sales of 1,240 beat a budget of 1,180 “by 6%”. What is the correct figure, in %, to one decimal?', answer: 5.1, why: '1,240 − 1,180 = 60, and 60 ÷ 1,180 = 5.1%. The draft rounded 5.1 up to 6. Small slips like this are why every AI number needs a source.', post: 'ai-first-draft', tool: 'ai-prompts.html' },
  { name: 'Strategy and payback', skill: 'Compare choices by cash needed, payback and the point where you would stop.', q: 'A project costs 150 and brings in 100 of extra cash a year. How many months does it take to pay back?', answer: 18, why: '150 ÷ 100 = 1.5 years, and 1.5 × 12 = 18 months. Payback ignores what happens afterwards, so use it beside a longer forecast.', post: 'strategy-one-page', report: 'three-statement-model' }
];

// Scheduled courses. Leave empty until dates are fixed. Example entry:
// { name: 'Budgeting in Excel', when: '10 February 2027, 18:00', where: 'Online', price: '100', text: 'Four evening sessions.' }
export const classes = [];
