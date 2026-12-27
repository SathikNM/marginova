// Building blocks for lesson slides. Each block returns HTML.
//   data-b="2"    appears when sentence group 2 starts (2.5 = halfway through it)
//   data-on="2-3" is highlighted during groups 2 to 3
//   data-type="1" is typed out during group 1
//   data-off="3"  disappears when group 3 starts
const at = b => b == null || b === 0 ? '' : ` data-b="${b}"`;
const num = v => /^[+\-−(]?[$]?[\d.,]+[)%x]?( ?(months|pts|points|m))?$/.test(String(v).replace(/<[^>]+>/g, '').trim()) || /^[+\-−]\$?[\d,]+/.test(String(v).replace(/<[^>]+>/g, ''));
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
export const recap = (h, items, task, beats) => page(h, cols(list(items, 0, { cls: 'tickd' }), card('Your turn', `<p>${task}</p>`, items.length, 'gold'), '1.25fr 1fr'), beats);
