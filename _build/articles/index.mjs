// Reads the articles in this folder. Each .md file is one topic; each "=== id" starts an article (article-ID.html).
//   pic:   scene | Words on|the picture   (scenes are in _build/scenes)
//   svc:   the service the page links to
//   seo:   search title || search description
//   sum:   every calculation in the article, as "sum = result" (the result must be printed in the text)
//          or "sum ~ result" (checked, not printed). The build stops if a figure is wrong.
// Body: ## heading, - list, 1. numbered list, **bold**, [link](page.html), > closing note,
// and tables: |= caption (or |~ caption for a table of words), then the heading row, then rows. |* marks a total.
import { readFileSync, readdirSync } from 'node:fs';

const inline = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>').replace(/'/g, '’');
const table = l => {
  const words = l[0].startsWith('|~'), cells = r => r.replace(/^\|\*?/, '').split('|').map(c => inline(c.trim()));
  const head = cells(l[1]);
  return `<div class="scroll"><table${words ? ' class="txt"' : ''}><caption>${inline(l[0].slice(2).trim())}</caption><thead><tr>${head.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${l.slice(2).map(r => {
    const c = cells(r); if (c.length !== head.length) throw new Error(`Table row has ${c.length} cells, not ${head.length}: ${r}`);
    return `<tr${r.startsWith('|*') ? ' class="sum"' : ''}><th scope="row">${c[0]}</th>${c.slice(1).map(x => `<td>${x}</td>`).join('')}</tr>`;
  }).join('')}</tbody></table></div>`;
};
const block = b => {
  const l = b.split('\n');
  if (b.startsWith('## ')) return `<h2>${inline(b.slice(3))}</h2>`;
  if (b.startsWith('|')) return table(l);
  if (b.startsWith('> ')) return `<p class="note">${inline(b.slice(2))}</p>`;
  if (b.startsWith('- ')) return `<ul>${l.map(x => `<li>${inline(x.slice(2))}</li>`).join('')}</ul>`;
  if (/^1\. /.test(b)) return `<ol>${l.map(x => `<li>${inline(x.replace(/^\d+\. /, ''))}</li>`).join('')}</ol>`;
  return `<p>${inline(l.join(' '))}</p>`;
};
const wrong = [];
const check = (id, sums, text) => {
  const bad = [], flat = text.replace(/−/g, '-').replace(/(\d),(?=\d{3})/g, '$1');
  for (const s of sums.split(';').map(x => x.trim()).filter(Boolean)) {
    const [, expr, how, want] = s.match(/^(.+?)([=~])([^=~]+)$/) || []; if (!expr || !/^[\d.+\-*/() ]+$/.test(expr)) { bad.push(`cannot read "${s}"`); continue; }
    const shown = want.trim().replace(/,/g, ''), got = Function(`return ${expr}`)(), step = 10 ** -((shown.split('.')[1] || '').length);
    if (Math.abs(got - Number(shown)) > step * .5001) bad.push(`${s} gives ${got}`);
    else if (how === '=' && !new RegExp(`(^|[^\\d.])${shown.replace('-', '').replace('.', '\\.')}(\\.0+)?(?!\\d|\\.\\d)`).test(flat)) bad.push(`${want.trim()} is not in the text (${expr})`);
  }
  if (bad.length) wrong.push(`${id}: ${bad.join('; ')}`);
};

export const topicsOf = [
  ['variance', 'Variance and profit', 'Why the result moved, and how to explain it.'],
  ['pricing', 'Pricing and profitability', 'What to charge, and which products and customers pay.'],
  ['cash', 'Cash and working capital', 'Where the money is, and how to get it sooner.'],
  ['planning', 'Budgets and forecasts', 'Plans built from real drivers, and kept up to date.'],
  ['reporting', 'Reports, KPIs and boards', 'Pages that people read and act on.'],
  ['modelling', 'Models and Excel', 'Spreadsheets that other people can trust.'],
  ['accounting', 'Accounting and month-end', 'The rules and routines behind reliable numbers.'],
  ['growth', 'Growth and funding', 'Subscriptions, investors and lenders.'],
  ['decisions', 'Valuation and big decisions', 'What a business, a project or a branch is worth.'],
  ['ai', 'AI, controls and careers', 'Safe use of AI, fewer mistakes, and your own next step.']
];
// the first eight articles live in content.mjs
const firstEight = { 'sales-up-profit-flat': 'variance', 'markup-vs-margin': 'pricing', '13-week-cash': 'cash', 'driver-budget': 'planning', 'board-pack': 'reporting', 'strategy-one-page': 'reporting', 'model-checks': 'modelling', 'ai-first-draft': 'ai' };
export const topicOf = p => p.topic || firstEight[p.id];

const files = readdirSync(new URL('.', import.meta.url)).filter(f => f.endsWith('.md')).sort((a, b) => parseInt(a) - parseInt(b));
export const articles = files.flatMap(file => readFileSync(new URL(file, import.meta.url), 'utf8').split(/^=== /m).slice(1).map(raw => {
  const [top, ...rest] = raw.trim().split('\n\n'), lines = top.split('\n'), id = lines[0].trim(), a = { id, topic: topicsOf[parseInt(file) - 1][0], date: '2026-12-31' };
  for (const l of lines.slice(1)) { const k = l.indexOf(': '); a[l.slice(0, k)] = l.slice(k + 2).trim(); }
  for (const k of ['pic', 'cat', 'svc', 'title', 'line', 'seo']) if (!a[k]) throw new Error(`Article ${id} has no ${k}`);
  check(id, a.sum || '', [a.title, a.line, a.seo, ...rest].join('\n'));
  const cut = a.pic.indexOf(' | '); a.pic = [a.pic.slice(0, cut), a.pic.slice(cut + 3)]; a.seo = a.seo.split(' || ');
  a.title = inline(a.title); a.line = inline(a.line);
  try { a.body = rest.map(b => block(b.trim())).join('\n'); } catch (e) { throw new Error(`Article ${id}: ${e.message}`); }
  return a;
}));
if (new Set(articles.map(a => a.id)).size !== articles.length) throw new Error('Two articles share an id');
if (wrong.length) throw new Error('Article figures do not tie.\n' + wrong.join('\n'));
