// The library of 50 sample report packs (report-packs.html) and one page for each pack (pack-NAME.html).
// The packs, their Excel files and their pictures are made by publish.sh, which also writes packs.json.
import { readFileSync } from 'node:fs';
export const packs = JSON.parse(readFileSync(new URL('packs.json', import.meta.url)));
export const packFile = p => `pack-${p.slug}.html`;
const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const groups = {
  'Cash and funding': ['cash', 'Know how much money you have, when it gets tight and who owes you.', 'cash-flow-planning'],
  'Results and reporting': ['results', 'Show what happened in a week, a month, a quarter or a year, and why.', 'management-reporting'],
  'Budgets and plans': ['plans', 'Decide what you want to earn, spend and hire, and test it before you agree.', 'budgeting-forecasting'],
  'Profit and cost': ['profit', 'Find the products, customers, prices and costs that make or lose money.', 'pricing-profitability'],
  'Growth and investors': ['growth', 'Measure whether customers stay, what it costs to win them and what investors ask.', 'board-investor-reporting'],
  'Investment and deals': ['deals', 'Put a large decision on paper: a machine, a loan, a new investor or a company to buy.', 'financial-modelling'],
  'Industries and control': ['industries', 'Use the numbers that matter in one industry, and check that money is safe.', 'management-reporting']
};
const names = Object.keys(groups);
for (const p of packs) if (!groups[p.group]) throw new Error(`${p.slug}: no such group, ${p.group}`);
export const libraryPage = cta => { const all = packs.reduce((a, p) => a + p.pages.length, 0); return ['report-packs.html', `${packs.length} sample report packs | Marginova`, `${packs.length} sample finance report packs to read online, each with a PDF and an Excel file.`, `
<section class="band on-blue"><div class="in"><h1>${packs.length} report packs, each for a different question</h1><p class="lead" style="margin-top:20px">Cash, budgets, margins, investors, hotels, factories and more. Read all ${all} pages online. Each pack comes as a PDF, with the Excel file behind its numbers.</p><nav class="jump" aria-label="Groups of packs">${names.map(g => `<a href="#${groups[g][0]}">${g}</a>`).join('')}</nav></div></section>
${names.map((g, i) => `<section class="band${i % 2 ? ' pale' : ''}" id="${groups[g][0]}"><div class="in"><div class="headrow"><h2>${g}</h2><p class="lead">${groups[g][1]}</p></div><ul class="rpacks">${packs.filter(p => p.group === g).map(p => `<li><a href="${packFile(p)}"><img src="assets/img/packs/${p.slug}/small.webp" alt="" width="720" height="405" loading="lazy" decoding="async"><b>${p.name}</b><span>${esc(p.question)}</span><small>${p.sector}. ${p.pages.length} pages</small></a></li>`).join('')}</ul></div></section>`).join('\n')}
${cta('Want one of these with your own numbers?', 'Tell us which pack you like, and we will explain what we would need from your accounting system.', false)}`, 'reports.html']; };
export const packPage = (p, { cta, gate, getBtns }) => { const more = packs.filter(q => q.group === p.group && q !== p), at = packs.filter(q => q.group === p.group).indexOf(p), next = [0, 1, 2].map(i => more[(at + i) % more.length]), made = { name: p.name, files: [['PDF', `packs/marginova-${p.slug}.pdf`], ['Excel', `packs/marginova-${p.slug}.xlsx`]] };
  return [packFile(p), `${p.name}: sample | Marginova`, `${p.question} ${p.line}`, `
<section class="band on-blue"><div class="in"><p><a href="report-packs.html#${groups[p.group][0]}">${p.group}</a></p><h1 style="margin-top:10px">${p.name}</h1><p class="lead" style="margin-top:20px">${esc(p.question)}</p><p style="margin-top:14px;max-width:74ch">${esc(p.line)}</p><div class="btns">${getBtns(made)}</div><p style="margin-top:20px">${p.company} (${p.sector.charAt(0).toLowerCase() + p.sector.slice(1)}) and all its figures are made up. Money is in ${p.unit}.</p></div></section>
<section class="band pale"><div class="in"><ol class="pack">${p.pages.map((t, i) => `<li id="page-${i + 1}"><a href="assets/img/packs/${p.slug}/${i + 1}.webp" aria-label="Open page ${i + 1} larger"><img src="assets/img/packs/${p.slug}/${i + 1}.webp" alt="Page ${i + 1}: ${esc(t)}" width="1600" height="900"${i > 1 ? ' loading="lazy"' : ''} decoding="async"></a></li>`).join('')}</ol></div></section>
<section class="band"><div class="in"><div class="headrow"><h2>More packs about ${p.group.charAt(0).toLowerCase() + p.group.slice(1)}</h2><p class="lead"><a href="report-packs.html">See all ${packs.length} packs</a></p></div><ul class="rpacks">${next.map(q => `<li><a href="${packFile(q)}"><img src="assets/img/packs/${q.slug}/small.webp" alt="" width="720" height="405" loading="lazy" decoding="async"><b>${q.name}</b><span>${esc(q.question)}</span></a></li>`).join('')}</ul></div></section>
${gate}
${cta('Want this pack with your own numbers?', `We prepare it from your accounting system, every month or once. Send us a message, or read about our <a href="service-${groups[p.group][2]}.html">service for this</a>.`, false)}`, 'reports.html']; };
// what search engines and assistants read
export const packHead = { 'report-packs.html': ['50 Sample Finance Report Packs, PDF and Excel | Marginova', 'Finance report examples to read online: cash forecast, budget, variance, KPI dashboard, SaaS metrics, valuation, board risk report and more. PDF and Excel.'], ...Object.fromEntries(packs.map(p => { const t = `${p.name} Example`, full = `${t}, Excel and PDF | Marginova`; return [packFile(p), [full.length <= 62 ? full : `${t} | Marginova`, `${p.question} ${p.line}`.length <= 160 ? `${p.question} ${p.line}` : p.line.length <= 160 ? p.line : p.question + ' A sample report with the Excel file behind it.']]; })) };
