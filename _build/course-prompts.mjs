// The prompts used in the course. The slides, the lesson pages and the prompt file all read from here.
export const p01 = `This is our month-end file for November. Before you analyse anything, tell me what you see: each sheet, the period, the units, and what ties to what. Check that the totals add up and that the sheets agree with each other. List anything I should clear up first. Keep it under 200 words.`;

export const p02a = `Analyse this P&L.`;

export const p02b = `Role: You are helping me, an FP&A analyst at a small software company. The reader is our CFO.
Context: November 2026 against budget, in US dollars. The CFO already knows we missed profit and wants to know why.
Data: Use the P&L Nov, Plans and Notes sheets in this file. Use nothing else.
Task: Find the three variances that matter most to EBITDA and explain what drove each one. Flag any manager's note that the numbers do not support.
Format: One headline sentence, then a table with line, variance, driver, and what is still unexplained. Under 180 words. Say "not in the file" when you do not know.`;

export const p03 = `Subscription revenue missed budget by 8,410 in November. Use the Plans sheet to split the miss into volume, mix and price.
- Volume: change in total customers, at the budget average price.
- Mix: change in the share of each plan, at budget prices.
- Price: change in price, on actual customers.
Show the working for each plan, and prove that the three effects add up to 8,410. Then test the Head of Sales' note against your result. Finish with commentary for the CFO in no more than four sentences: result first, then the cause, then what we should ask next.`;

export const p04 = `Build me a 12-month driver-based forecast in Excel, December 2026 to November 2027, from this month-end file.
Rules:
- One Drivers sheet holds every assumption. No typed numbers in the forecast sheet, only formulas.
- Revenue comes from customers by plan: opening, new, lost, times price. Start from 859 customers in total, split across plans in the same proportions as the November averages.
- Three scenarios with one switch cell: Base, Downside, Upside. The scenarios change new customers, churn and hosting cost only.
- Show monthly EBITDA and closing cash, and the first month that cash falls below the 250,000 minimum agreed with the bank.
- Leave EBITDA and cash movement equal for now. I will add working capital later.
Before you build, list the assumptions you had to make because the file does not give them. After you build, recalculate the file, run your own checks, and tell me the result of each scenario in a small table. Save it as lumora-driver-forecast.xlsx.`;

export const p05 = `Audit this forecast model before I send it to the CFO. Read the formulas, not only the values.
Look for: typed numbers where a formula should be, totals that miss a row, signs that flip, months that break the pattern of their row, unit mistakes such as annual against monthly, wrong driver references, and checks that cannot fail.
Give me an error log as a table: cell, what is wrong, the correct formula, and the effect on 12-month EBITDA of fixing that one error. Rank it by size. Then tell me the 12-month EBITDA before and after all the fixes. Do not change my file.`;

export const p06 = `Use the MRR, P&L Nov and Cash sheets to calculate our SaaS metrics at 30 November 2026: ARR, 12-month NRR and GRR, monthly customer churn, gross margin, monthly burn, runway, CAC, LTV and CAC payback.
For each one, show the formula with our numbers in it, the result, and the one way this number could mislead the board. Put it in a table.
Then tell me which definition choices change an answer the most, and show me the other answer.`;

export const p07 = `Build a 13-week cash forecast from the Cash sheet. Week 1 starts on Monday 30 November 2026.
- Place each open invoice in the week we should expect the money: due date plus the usual days late.
- Put the regular items in the weeks shown.
- Show opening cash, receipts, payments and closing cash for every week.
- Compare the lowest week with the 250,000 minimum.
Then stress it: every open invoice arrives two weeks later than expected. Tell me the lowest week in both cases, and the first action that would protect the minimum. Give me the weekly closing balances in one table.`;

export const p08 = `Write the one-page board summary for November 2026 from this file. The readers are two investors and two founders. None of them is an accountant.
Structure: a headline that states the conclusion, three things the board needs to know, one paragraph on cash, and the decisions we need from them.
Rules: no jargon without a plain explanation, no more than 220 words, every number must come from the file or be calculated from it.
After the page, list the five hardest questions a board member is likely to ask, with a two-line answer to each. If the file cannot answer a question, say who should.`;

export const p09 = `I do the same steps every month end for this client: check the file ties, calculate variances, split subscription revenue into volume, mix and price, test the managers' notes against the numbers, write CFO commentary, update the KPIs, and draft the board page.
Write this up as a set of standing instructions I can save and reuse every month. Include: the inputs I must provide, the steps in order, the materiality rule (5,000 or 5% of the budget line, whichever is larger), the commentary format, the points where you must stop and wait for my approval, and what you must never do. Write it for any month, not only November. Keep it under 350 words.`;

export const p10 = `Below is a draft commentary for the CFO. Check every claim in it against the file. Treat each sentence as wrong until you can prove it.
Give me a table: the claim, true or false or cannot be proved, the figure from the file with its sheet and cell, and the corrected wording. Then write the corrected draft.

Draft: "Revenue of 299,790 missed budget by 1,410, or 0.5%. Subscription revenue fell short by 8,410 because of heavier discounting. Gross margin fell from 70.7% to 65.0%, a drop of 5.7%. Operating costs were 16,100 over budget, mainly marketing programmes and professional fees. The marketing overspend is fully explained by the trade show. EBITDA was a loss of 64,770, more than double the budgeted loss. With 412,000 in the bank, we have more than eight months of runway. We ended the month with 859 customers, up 46% in twelve months."`;

export const setup = `Client: Lumora Software. Subscription software, three plans, plus paid onboarding.
Money: US dollars, whole dollars.
Signs: a negative variance reduces profit.
Readers: a CFO, two founders and two investors.

Always show your working and name the sheet a number came from.
Say "not in the file" when you do not know.
Never guess a cause. Never change my file.`;
