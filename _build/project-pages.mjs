// The practice projects: projects.html (all of them, by topic) and one project-ID.html for each.
// Newer projects come from _build/projects (Python, see make.py there), which writes made.json. The first ones are in learn.mjs.
import { readFileSync } from 'node:fs';
import { firstCases } from './learn.mjs';
import { withRobot } from './robots.mjs';

const made = JSON.parse(readFileSync(new URL('projects/made.json', import.meta.url), 'utf8'));
// guidance for the first projects that keep their own files
const older = {
  'broken-model': { co: 'Lumora Software', skills: 'Model audit, formula checks, error logs', learn: 'aiaudit.html',
    steps: ['Read the Read me sheet and find out what feeds what: inputs, workings, results.', 'Go along each row and look for a formula that changes in the middle, or a typed number where a formula should be.', 'Check that every input is used. Change one and see if the result moves.', 'Check signs, units and time: months against years, and the first month against the opening balance.', 'Write each mistake in a log: the cell, what is wrong, the right formula and the effect on cash.', 'Fix them one at a time and note EBITDA and cash after each fix. Then you know which one mattered most.'],
    traps: ['Trusting the built-in check. It says OK while six mistakes are in the model.', 'Fixing everything at once. You then cannot say what each mistake was worth.'], ask: ['After all six fixes, what is closing cash after 12 months?', 60546, 5] },
  'three-futures': { co: 'Lumora Software', skills: 'Driver forecast, scenarios, runway', learn: 'forecasting.html',
    steps: ['Start from the customers, prices and churn in the month-end file.', 'Put every assumption on one sheet, with a column for each case and one cell that picks the case.', 'Build 12 months of revenue from customers and prices, then costs.', 'Turn profit into cash. Add the known payments that are not in profit.', 'Read the month in which each case falls below 250,000.', 'Change one assumption at a time and see which one moves that month most.'],
    traps: ['Making three copies of the model. A fix in one copy will not reach the others.', 'A downside that is only a little worse. Use what really happened in your worst quarter.'] },
  'shop-products': { co: 'Pebble & Pine', skills: 'Contribution, unit costs, ranking', learn: 'course-pricing-margin.html',
    steps: ['Gross profit: units times price less unit cost.', 'Take off delivery for each unit sold and the card fee on each sale.', 'Returns: the shop gives back the price, gets the item back and pays the return cost.', 'Take off advertising. What is left is the contribution of the product.', 'Rank the products and mark those below zero.', 'For each loss-maker, test the result without its adverts before you suggest dropping it.'],
    traps: ['Stopping at gross margin. Every product looks healthy there.', 'Forgetting that the card fee is lost when a customer returns the item.'], ask: ['What do the 14 products earn together after all these costs?', 28408, 5] },
  'make-or-buy': { co: 'Northfold Fittings', skills: 'Relevant costs, opportunity cost', learn: 'costs.html',
    steps: ['List the costs of making the bracket and mark the ones that stop if the workshop stops making it.', 'Leave out fixed cost that stays either way.', 'Add freight to the supplier’s price.', 'Compare the yearly cost of both choices.', 'Add the profit from the hinge order, which only fits if the bracket work stops.', 'Work backwards to the supplier price at which both choices are equal, with and without the hinge order.'],
    traps: ['Comparing 5.50 with 4.60. Part of the 5.50 stays when the bracket goes.', 'Ignoring what the free machine time can earn.'], ask: ['What is the highest supplier price worth paying without the hinge order?', 4.35, .006] },
  'clinic-budget': { co: 'Larkfield Clinic', skills: 'People budget, start dates, employer cost', learn: 'headcount.html',
    steps: ['Set up one row for each person and one column for each month.', 'Write one formula: zero before the start month, then salary divided by 12.', 'Add the pay rise from its month and employer costs on top.', 'Copy the formula over the whole table. Do not change it in any cell.', 'Add the agency nurse as a separate line, only for the months before the second nurse starts.', 'Test the two savings by changing one input each time.'],
    traps: ['Adding employer costs to the agency nurse. The agency already includes them.', 'Typing the pay rise over the formulas from July. The next change then takes an hour.'], ask: ['What does the year cost in total, with the agency nurse?', 618679, 5] },
  'late-payers': { co: 'Copperline Supplies', skills: 'Ageing, DSO, collections', learn: 'cash.html',
    steps: ['Work out the days late for each invoice at the report date.', 'Put each one in an age group and add up the groups.', 'Days sales outstanding: what customers owe divided by sales, times the days in the period.', 'Add up the late amount for each customer.', 'Rank by late amount, then look at the age. A smaller and much older debt can come first.', 'Write five names with a reason and one question for each call.'],
    traps: ['Calling in the order of the invoice list.', 'Counting invoices that are not due yet as late.'], ask: ['How much of what customers owe is late?', 216519, 5] },
  'two-sites': { co: 'Tidewater Coffee', skills: 'NPV, IRR, payback, sensitivity', learn: 'capex.html',
    steps: ['List the cash flows of each site by year, starting with the money spent today.', 'Discount them at the required return and add them up for NPV.', 'Use IRR for the yearly return and a running total for payback.', 'See where the three measures disagree. NPV says how much value, IRR says how fast.', 'Lower the yearly cash of the larger site until both have the same NPV.', 'Write one page: your choice, the reason and what would change your mind.'],
    traps: ['Choosing the higher IRR without looking at size.', 'Showing three measures and no answer.'], ask: ['What is the NPV of Market Square?', 67493, 5] }
};
const byId = Object.fromEntries(firstCases.map(c => [c.id, c]));
const files = m => [['Working file', 'projects/' + m.files[0]], ['Completed file', 'projects/' + m.files[1]]];
export const cases = [
  ...firstCases.map(c => {
    const m = made[c.id]; if (m) return { ...c, ...m, files: files(m) };
    if (!older[c.id]) throw new Error('No guidance for the project ' + c.id);
    return { ...c, ...older[c.id], files: [['Working file', c.files[0][1]], ['Completed file', c.files[1][1]]] };
  }),
  ...Object.entries(made).filter(([id]) => !byId[id]).map(([id, m]) => ({ id, ...m, files: files(m) }))
];
export const shelves = [
  ['p-reports', 'Reports and variances', 'Turn raw figures into a page someone can act on.', ['Reporting', 'Variance analysis', 'Board reporting']],
  ['p-planning', 'Budgets and forecasts', 'Build next year from drivers, then keep it honest.', ['Budgeting', 'Forecasting']],
  ['p-cash', 'Cash and working capital', 'See the tight week before it arrives.', ['Cash flow', 'Working capital', 'Risk']],
  ['p-profit', 'Costs, prices and profit', 'Find out what each product, job and customer really earns.', ['Costing', 'Pricing', 'Profit']],
  ['p-models', 'Models and valuation', 'Link the statements, test the model and value a company.', ['Modelling', 'Model review', 'Valuation']],
  ['p-deals', 'Investments and deals', 'Decide on machines, buildings, rounds and buyouts.', ['Investment', 'Deal analysis', 'Fundraising']],
  ['p-saas', 'Subscriptions and customers', 'Measure growth the way an investor does.', ['SaaS metrics']],
  ['p-close', 'Month end and accounting', 'Close the books and defend the numbers.', ['Month end', 'Accounting']],
  ['p-data', 'Data work', 'Clean the file before you trust it.', ['Data']]
];
export const shelfOf = c => shelves.find(s => s[3].includes(c.cat)) || (() => { throw new Error('No topic for ' + c.cat); })();
const levels = ['Beginner', 'Intermediate', 'Advanced'];
export const projectFile = id => `project-${id}.html`;
// old links to projects.html#ID lead to the page of that project
export const relink = html => html.replace(/projects\.html#([a-z0-9-]+)/g, (m, id) => cases.some(c => c.id === id) ? projectFile(id) : m);

export function projectPages({ page, view, shot, sceneOf, chips, ticks, cta, exercise, need, cfile, root, exists, nameOf }) {
  const q = s => s.replace(/<[^>]+>/g, '').replace(/"/g, '&quot;');
  const url = f => f.includes('/') ? `downloads/${need(f)}` : cfile(f), on = id => cases.filter(c => shelfOf(c)[0] === id).sort((a, b) => levels.indexOf(a.level) - levels.indexOf(b.level));
  const card = k => `<a class="post" href="${projectFile(k.id)}" data-level="${k.level}" data-text="${q([k.name, k.brief, k.cat, k.level, k.co, k.skills].join(' '))}"><div class="cover">${shot(k.id)}</div><h3>${k.name}</h3><p>${k.brief}</p><span class="tag">${k.cat}, ${k.level.toLowerCase()}</span></a>`;
  page('projects.html', 'Practice projects | Marginova', `${cases.length} finance practice projects, each with guidance, a working file and a completed file.`, `
<section class="band on-blue arthead"><div class="in">${withRobot('auditor', `<h1>Practice projects</h1><p class="lead" style="margin-top:16px">${cases.length} finance problems at made-up companies. Each one has step-by-step guidance, a working file for you to fill in and a completed file to compare with.</p><div class="pick"><label for="pro-find" class="find">Find a project<input id="pro-find" type="search" autocomplete="off" placeholder="For example: cash, SUMIFS, hotel"></label><div class="seg" role="group" aria-label="Level">${['All', ...levels].map((l, i) => `<button type="button" value="${i ? l : ''}" aria-pressed="${!i}">${l}</button>`).join('')}</div></div><p class="tag" id="pro-say" role="status"></p><div class="btns"><a class="btn line" href="sample-entry.html">See a finished one, marked</a></div>`)}</div></section>
<section class="band pale" id="board-pack" style="padding-block:clamp(36px,4.5vw,64px)"><div class="in split even"><a class="packshot" href="sample-board-pack.html"><img src="assets/img/board-pack/3.webp" alt="The summary page of the sample board pack" width="1600" height="900" decoding="async"></a><div>${chips(['Finished sample', '26 pages', 'Free'])}<h2>See a finished board pack</h2><p class="lead" style="margin-top:16px">Budget, variance, KPIs, cash, forecast and board decisions for one made-up company. Read it before you start, and see how the single projects below fit together.</p><div class="btns"><a class="btn" href="sample-board-pack.html">Read the sample pack</a><a class="btn line" href="reports.html#board-pack">Get the PDF and Excel</a></div></div></div></section>
<section class="band"><div class="in withside"><nav class="side" aria-label="Project topics"><h2>Topics</h2>${shelves.map(s => `<a href="#${s[0]}">${s[1]}<i>${on(s[0]).length}</i></a>`).join('')}</nav><div>${shelves.map(s => `<section class="arts" id="${s[0]}"><h2>${s[1]}</h2><p class="lead">${s[2]}</p><div class="posts two">${on(s[0]).map(card).join('')}</div></section>`).join('')}<p class="lead" id="pro-none" hidden>No project matches that. Try one word, choose another level, or <a href="contact.html">send us the idea</a>.</p></div></div></section>
<section class="band goldband"><div class="in split even"><div><h2>Add it to your portfolio</h2><p class="lead" style="margin-top:16px">Show the file and the page you wrote, and say plainly that the company is made up. An employer can see how you think, and nobody’s real data is at risk.</p></div><div class="btns" style="margin:0"><a class="btn" href="agent.html#cv-bullet">Turn it into a CV line</a><a class="btn line" href="agent.html#interview-coach">Practise the interview</a></div></div></section>
${cta('Want a project from your own industry?', 'Tell us which one, and what the numbers usually hide.', false)}`, 'courses.html', ['projects.js']);
  for (const k of cases) {
    const s = shelfOf(k), mates = on(s[0]), at = mates.indexOf(k), pool = mates.length > 3 ? mates : [...mates, ...cases.filter(c => c.level === k.level && !mates.includes(c))], from = pool.indexOf(k), next = [1, 2, 3].map(i => pool[(from + i) % pool.length]).filter(c => c !== k);
    const [w, d] = k.files, course = k.learn && (k.learn.endsWith('.html') ? k.learn : `course-${k.learn}.html`);
    if (course && !nameOf(course)) throw new Error(`The project ${k.id} links to ${course}, which is not a course`);
    page(projectFile(k.id), `${k.name} | Marginova`, k.brief, `
<header class="band on-blue"><div class="in split even"><div><p class="crumb"><a href="projects.html">Practice projects</a> / <a href="projects.html#${s[0]}">${s[1]}</a></p>${chips([k.cat, k.level, 'Free'])}<h1 style="font-size:clamp(2.2rem,4.4vw,3.6rem)">${k.name}</h1><p class="lead" style="margin-top:20px">${k.brief}</p><div class="btns"><a class="btn" href="${url(w[1])}" download>Download the working file</a><a class="btn line" href="#guide">Read the guidance</a></div><p class="tag" style="margin-top:18px">${k.co.replace(/&(?!amp;)/g, '&amp;')} ${/ and /.test(k.co) ? 'are' : 'is'} made up. The files open in Excel, Google Sheets and LibreOffice.</p></div><figure class="shot">${view(sceneOf(k.id), 1)}</figure></div></header>
<section class="band"><div class="in split even top-al"><div><h2>What you hand in</h2>${ticks(k.make).replace('class="ticks"', 'class="ticks" style="margin-top:22px"')}</div><div><h2>What you practise</h2><p class="lead" style="margin-top:18px">${k.skills}.</p>${course ? `<p style="margin-top:18px">New to this? Start with the course <a href="${course}">${nameOf(course)}</a>.</p>` : ''}</div></div></section>
<section class="band pale" id="guide"><div class="in split even top-al"><div><h2>Guidance, step by step</h2><ol class="gsteps">${k.steps.map(x => `<li>${x}</li>`).join('')}</ol></div><div class="paper"><h3>Mistakes to avoid</h3><ul class="cmp" style="padding-bottom:0;margin-top:12px">${k.traps.map(x => `<li>${x}</li>`).join('')}</ul></div></div></section>
<section class="band" id="check"><div class="in split even top-al"><div><h2>Finished? Compare your work</h2><p class="lead" style="margin:18px 0 24px">${k.ask ? 'Check your main number first. ' : ''}Then open our points and the completed file.</p><div class="faq"><details><summary>Show me what to compare</summary><ul class="cmp">${k.check.map(x => `<li>${x}</li>`).join('')}</ul></details></div><div class="btns"><a class="btn line" href="${url(d[1])}" download>Download the completed file</a></div></div>${k.ask ? exercise({ name: 'Check your main number', skill: 'Type the number only. Commas and a minus sign are fine.', q: k.ask[0], answer: k.ask[1], tol: k.ask[2] || .5, why: 'Our working is in the completed file.' }, 'main') : ''}</div></section>
<section class="band pale"><div class="in"><h2 style="margin-bottom:32px">Try one of these next</h2><div class="posts">${next.map(card).join('')}</div></div></section>`, 'courses.html');
  }
}
