// Building blocks for lesson slides. Each block returns HTML.
//   data-b="2"    appears when sentence group 2 starts (2.5 = halfway through it)
//   data-on="2-3" is highlighted during groups 2 to 3
//   data-type="1" is typed out during group 1
//   data-off="3"  disappears when group 3 starts
import { readFileSync } from 'node:fs';
const at = b => b == null || b === 0 ? '' : ` data-b="${b}"`;
const num = v => /^[+\-−(]?[$]?[\d.,]+(–[\d.,]+)?[)%x]?( ?(months|pts|points|m))?$/.test(String(v).replace(/<[^>]+>/g, '').trim()) || /^[+\-−]\$?[\d,]+/.test(String(v).replace(/<[^>]+>/g, ''));
export const S = (html, beats, cls = '') => ({ html, beats, cls });
export const title = (n, t, sub, beats) => S(`<div class="cover"><div><p class="kick">Lesson ${n}</p><h1>${t}</h1><p class="sub">${sub}</p></div><svg viewBox="30 18 540 522"><path d="M30 108H144V540H30Z" fill="#fff"/><path d="M162 108 291 264V438L162 282Z" fill="#A9C2FA"/><path d="M309 264 438 18V246L309 438Z" fill="#F0AE1B"/><path d="M456 18H570V540H456Z" fill="#fff"/></svg></div>`, beats, 'blue');
export const page = (h, body, beats, cls = '') => S(`<h2>${h}</h2><div class="body">${body}</div>`, beats, cls);
export const list = (items, from = 0, o = {}) => `<ul class="list ${o.cls || ''}">${items.map((t, i) => { const [a, b] = Array.isArray(t) ? t : [t]; const k = o.at ? o.at[i] : from + i; return `<li${at(k)}${o.on ? ` data-on="${k}"` : ''}><b>${a}</b>${b ? `<span>${b}</span>` : ''}</li>`; }).join('')}</ul>`;
export const cols = (l, r, w = '1fr 1fr') => `<div class="cols" style="grid-template-columns:${w}"><div class="col">${l}</div><div class="col">${r}</div></div>`;
export const card = (h, body, b, cls = '') => `<div class="card ${cls}"${at(b)}>${h ? `<h3>${h}</h3>` : ''}${body}</div>`;
export const prompt = (text, b = 0, file = 'lumora-month-end.xlsx') => `<div class="you"><p class="who">You${file ? `<i>${file}</i>` : ''}</p><div class="fit"><pre data-type="${b}">${text.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</pre></div></div>`;
export const answer = (blocks, note = 'Real answer, shortened to fit') => `<div class="claude"><p class="who">Claude<i>${note}</i></p><div class="fit">${blocks.map(([b, h]) => `<div class="blk"${at(b)}>${h}</div>`).join('')}</div></div>`;
export const chat = (p, blocks, o = {}) => `<div class="cols" style="grid-template-columns:${o.w || '1fr 1.35fr'}">${prompt(p, o.type || 0, o.file)}${answer(blocks, o.note)}</div>`;
// rows: arrays of cells. o.b = first beat for each row or a list; o.on = {'row,col': '2-3'} (col * = whole row)
export const table = (head, rows, o = {}) => `<table class="${o.cls || ''}">${head ? `<thead><tr>${head.map((h, i) => `<th${i && num(rows[0][i]) ? ' class="n"' : ''}>${h}</th>`).join('')}</tr></thead>` : ''}<tbody>${rows.map((r, i) => `<tr class="${(o.sum || []).includes(i) ? 'sum' : ''}"${at(Array.isArray(o.b) ? o.b[i] : o.b)}${o.on && o.on[i + ',*'] != null ? ` data-on="${o.on[i + ',*']}"` : ''}>${r.map((c, j) => `<td class="${j && num(c) ? 'n' : ''}${/^[−-]\$?\d/.test(c) ? ' neg' : ''}"${o.on && o.on[`${i},${j}`] != null ? ` data-on="${o.on[`${i},${j}`]}"` : ''}>${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
// a spreadsheet picture. rows: [rowNumber, ...cells]
export const sheet = (tab, rows, o = {}) => `<div class="xl"${at(o.at)}><p class="bar"><b>${o.cell || ''}</b><span>${o.fx ? o.fx.map(([b, t, off]) => `<em${at(b)}${off ? ` data-off="${off}"` : ''}>${t}</em>`).join('') : ''}</span></p><table><thead><tr><th></th>${rows[0].slice(1).map((_, i) => `<th>${'ABCDEFGHIJKLMN'[i + (o.from || 0)]}</th>`).join('')}</tr></thead><tbody>${rows.map((r, i) => `<tr class="${(o.sum || []).includes(r[0]) ? 'sum' : i === 0 && o.head !== false ? 'hd' : ''}">${r.map((c, j) => j ? `<td class="${num(c) ? 'n' : ''}"${o.on && o.on[`${'ABCDEFGHIJKLMN'[j - 1 + (o.from || 0)]}${r[0]}`] != null ? ` data-on="${o.on[`${'ABCDEFGHIJKLMN'[j - 1 + (o.from || 0)]}${r[0]}`]}"` : ''}>${c}</td>` : `<th>${c}</th>`).join('')}</tr>`).join('')}</tbody></table><p class="tab">${tab}</p></div>`;
export const tiles = items => `<div class="tiles" style="grid-template-columns:repeat(${items.length > 4 ? 3 : items.length},1fr)">${items.map(([n, l, b, c]) => `<div class="tile ${c || ''}"${at(b)}><b>${n}</b><span>${l}</span></div>`).join('')}</div>`;
export const sums = lines => `<div class="sums">${lines.map(([t, b, c]) => `<p class="${c || ''}"${at(b)}>${t}</p>`).join('')}</div>`;
const nf = v => Math.round(Math.abs(v)).toLocaleString('en-US');
// waterfall: [label, value, beat, isTotal]
export const bridge = (items, o = {}) => {
  const W = 1700, H = 700, lo = o.lo || 0, hi = o.hi, y = v => 620 - (v - lo) / (hi - lo) * 540, w = W / items.length; let run = 0, s = '';
  items.forEach(([l, v, b, t], i) => { const a = t ? lo : run, z = t ? v : run + v; run = z; const top = Math.min(y(a), y(z)), h = Math.abs(y(a) - y(z)), x = i * w + 30, bw = w - 60;
    s += `<g${at(b)} class="bar"><rect x="${x}" y="${top}" width="${bw}" height="${Math.max(4, h)}" fill="${t ? '#12398F' : v > 0 ? '#F0AE1B' : '#4F7DE0'}"/><text x="${x + bw / 2}" y="${top - 18}" class="v">${t ? '' : v > 0 ? '+' : '−'}${nf(v)}</text><text x="${x + bw / 2}" y="672" class="l">${l}</text></g>`;
    if (i < items.length - 1) s += `<line${at(items[i + 1][2])} x1="${x + bw}" x2="${x + w}" y1="${y(z)}" y2="${y(z)}" stroke="#8FA0CC" stroke-width="3"/>`; });
  return `<svg class="chart" viewBox="0 0 ${W} ${H}">${s}<line x1="0" x2="${W}" y1="620" y2="620" stroke="#8FA0CC" stroke-width="3"/></svg>`;
};
// columns or lines over time. series: [{name, v, color, b, type}]
export const plot = (labels, series, o) => {
  const W = 1700, H = 700, L = 110, y = v => 600 - (v - o.lo) / (o.hi - o.lo) * 520, step = (W - L - (o.right || 190)) / labels.length, x = i => L + step * (i + .5);
  const grid = o.ticks.map(t => `<line x1="${L}" x2="${W - (o.right || 190)}" y1="${y(t)}" y2="${y(t)}" stroke="${t === 0 ? '#46527A' : '#D5DEF4'}" stroke-width="${t === 0 ? 3 : 2}"/><text x="${L - 16}" y="${y(t) + 9}" class="tick" text-anchor="end">${t < 0 ? '−' : ''}${nf(t / 1000)}k</text>`).join('');
  const body = series.map(s => s.type === 'bar' ? `<g${at(s.b)}>${s.v.map((v, i) => `<rect x="${x(i) - step * .32}" y="${y(v)}" width="${step * .64}" height="${y(o.lo) - y(v)}" fill="${(s.mark || []).includes(i) ? '#F0AE1B' : s.color}"${s.markOn && s.mark.includes(i) ? ` data-on="${s.markOn}"` : ''}/>${s.show && s.show.includes(i) ? `<text x="${x(i)}" y="${y(v) - 14}" class="v s">${(v / 1000).toFixed(1)}k</text>` : ''}`).join('')}</g>`
    : `<g${at(s.b)}><path d="${s.v.map((v, i) => `${i ? 'L' : 'M'}${x(i)} ${y(v)}`).join('')}" fill="none" stroke="${s.color}" stroke-width="${s.w || 7}" stroke-linejoin="round"/>${(s.dots || []).map(i => `<circle cx="${x(i)}" cy="${y(s.v[i])}" r="13" fill="#fff" stroke="${s.color}" stroke-width="7"/>`).join('')}<text x="${s.lab ? x(s.lab[0]) : x(labels.length - 1) + 22}" y="${y(s.v[s.lab ? s.lab[0] : s.v.length - 1]) + 10 + (s.dy || 0)}" class="nm" style="fill:${s.color}">${s.name}</text></g>`).join('');
  const floor = o.floor ? `<g${at(o.floor.b)}><line x1="${L}" x2="${W - (o.right || 190)}" y1="${y(o.floor.v)}" y2="${y(o.floor.v)}" stroke="#B3261E" stroke-width="5" stroke-dasharray="18 12"/><text x="${o.floor.x || L + 10}" y="${y(o.floor.v) + (o.floor.dy || -16)}" class="nm" style="fill:#B3261E">${o.floor.t}</text></g>` : '';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}">${grid}${body}${floor}${labels.map((l, i) => `<text x="${x(i)}" y="645" class="tick" text-anchor="middle">${l}</text>`).join('')}</svg>`;
};
// The answers Claude really gave, one file per prompt, in answers/
const inline = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/`([^`]+)`/g, (_, c) => `<code>${c.replace(/\*/g, '&#42;')}</code>`).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/(^|[^*])\*([^*]+)\*/g, '$1<em>$2</em>').replace(/(^|[ (>])-(?=\$?\d)/g, '$1−');
const markdown = src => {
  const out = [], close = d => { while (lists.length > d) out.push(`</${lists.pop()}>`); }, lists = []; let table = 0, right = [];
  const rows = src.split('\n'); let code = null;
  for (const [i, raw] of rows.entries()) {
    if (raw.startsWith('```')) { if (code) out.push(`<pre class="code">${code.join('\n').replace(/&/g, '&amp;').replace(/</g, '&lt;')}</pre>`); code = code ? null : []; continue; } if (code) { code.push(raw); continue; }
    const l = raw.trimEnd(), row = l.startsWith('|'), item = l.match(/^(\s*)(-|\d+\.) (.*)/);
    if (!row && table) { out.push('</tbody></table>'); table = 0; }
    if (row) { close(0); const c = l.slice(1, -1).split('|').map(x => x.trim()); if (/^[-: |]+$/.test(l) && /-/.test(l)) continue; const tag = table ? 'td' : 'th'; if (!table) out.push('<table><tbody>'); if (!table) right = rows[i + 1].slice(1, -1).split('|').map(x => /-:$/.test(x)); table = 1;
      out.push(`<tr>${c.map((x, j) => `<${tag}${right[j] ? ' class="n"' : ''}>${inline(x)}</${tag}>`).join('')}</tr>`); }
    else if (item) { const d = item[1].length ? 2 : 1; close(d); if (lists.length < d) { const t = item[2] === '-' ? 'ul' : 'ol'; lists.push(t); out.push(`<${t}${t === 'ol' ? ` start="${parseInt(item[2])}"` : ''}>`); } out.push(`<li>${inline(item[3])}</li>`); }
    else if (!l.trim()) continue;
    else if (/^\s+/.test(l) && lists.length) out.push(`<p class="in">${inline(l.trim())}</p>`);
    else { close(0); const h = l.match(/^(#+) (.*)/); out.push(h ? `<h4>${inline(h[2])}</h4>` : l === '---' ? '<hr>' : l.startsWith('>') ? (l.length > 2 ? `<blockquote><p>${inline(l.slice(2))}</p></blockquote>` : '') : `<p>${inline(l)}</p>`); }
  }
  close(0); if (table) out.push('</tbody></table>'); return out.join('');
};
const win = (name, note, body) => `<div class="win"><p class="top"><i></i><i></i><i></i><b>${name}</b><span>${note}</span></p>${body}</div>`;
// A replay of one Claude run: the prompt that was sent and the full answer that came back.
// acts: [beat, 'attach' | 'paste' | 'send'], [beat, 'mark', words in the prompt], [from, 'stream', to], [beat, 'see', words in the answer]
export const live = (key, text, file, acts, beats, o = {}) => ({ ...S(win(o.app || 'Claude', o.badge || 'Replay of a real Claude answer', `<div class="app"><div class="side">${o.side || `<b>Projects</b><p class="here">${o.project || 'Lumora Software'}</p><b>Instructions</b><p>${o.instr || 'Set for this client'}</p><b>Files</b><p>${file}</p>`}</div><div class="talk"><div class="view"><div class="flow"><div class="mine"><i class="chip">${file}</i><pre></pre></div><p class="work">${o.work || `Reading ${file}`}<u>.</u><u>.</u><u>.</u></p><div class="ans">${markdown(readFileSync(new URL(`answers/${key}.md`, import.meta.url), 'utf8'))}</div></div></div><div class="box"><i class="chip">${file}</i><pre>${text.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</pre><em>${o.box || 'Message Claude'}</em><div><span class="plus">+</span><span class="send">↑</span></div></div></div></div>`), beats, 'scr'), live: { acts, done: !!o.done } });
// The Copilot pane, drawn. Its look changes often, so the badge says that it is drawn. mode: Chat only | Plan | Allow editing
export const pane = (key, text, file, mode, acts, beats) => live(key, text, file, acts, beats, { app: 'Copilot in Excel', badge: 'Drawn pane, answer from Claude', side: `<b>What Copilot may do</b><p class="here">${mode}</p><b>Workbook</b><p>${file}</p><b>Model</b><p>Claude</p>`, box: 'Message Copilot', work: mode === 'Allow editing' ? 'Working in the workbook' : `Reading ${file}` });
// A screen recording of the spreadsheet, made by course-screens.py. start: [sheet, cell, zoom]
// acts: [beat, 'tab', sheet], [beat, 'go' | 'range', cells], [beat, 'type', text], [beat, 'fill' | 'down', cells] copies right or down. A beat below 0 is done before the scene starts
export const calc = (file, start, acts, beats) => ({ ...S(win(file.replace(/-(finished|version-1)/, ''), 'Screen recording', '<div class="shots"></div>'), beats, 'scr'), calc: { file, start, acts } });
// The same for DB Browser for SQLite (sql-screens.py). start: [tab, height of the query box]
export const sql = (file, start, acts, beats) => ({ ...S(win(file, 'Screen recording', '<div class="shots"></div>'), beats, 'scr'), calc: { file, start, acts, tool: 'sql' } });
// The same for a Python notebook in JupyterLab (py-screens.mjs). before: the cells that have already run
export const py = (file, before, acts, beats) => ({ ...S(win(file, 'Screen recording', '<div class="shots"></div>'), beats, 'scr'), calc: { file, start: ['', ''], before, acts, tool: 'py' } });
export const recap = (h, items, task, beats) => page(h, cols(list(items, 0, { cls: 'tickd' }), card('Your turn', `<p>${task}</p>`, items.length, 'gold'), '1.25fr 1fr'), beats);

// four steps or ideas side by side: [title, text]
export const four = (items, from = 0) => `<div class="flow4"${items.length < 4 ? ` style="grid-template-columns:repeat(${items.length},1fr)"` : ''}>${items.map(([a, b], i) => `<div${at(from + i)}><b>${a}</b><span>${b}</span></div>`).join('')}</div>`;
// The same for a small web app (app-screens.mjs)
export const app = (file, acts, beats, name) => ({ ...S(win(name || file, 'Screen recording', '<div class="shots"></div>'), beats, 'scr'), calc: { file, start: ['', ''], acts, tool: 'app' } });
