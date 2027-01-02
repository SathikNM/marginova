// See test_changed.py. Rounds: a = numbers up to 30% away, b = zeros, empty, negative and very large numbers, c = new names
const fs = require('fs'), path = require('path'), A = path.resolve(__dirname, '../..') + '/assets/', vm = require('vm'), o = '/tmp/packs/chg/';
const run = f => vm.runInThisContext(fs.readFileSync(f, 'utf8'), { filename: f }); run(A + 'js/packs/lib.js'); for (const f of fs.readdirSync(A + 'js/packs')) if (f !== 'lib.js' && f.endsWith('.js')) run(A + 'js/packs/' + f);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
if (process.argv[2] === 'make') { const U = {};
  for (const slug in PackDefs) { const b = Packs.build(slug, {}, A); for (const r of 'abc') { const v = {}, n = {};
    for (const s in b.cells) for (const a in b.cells[s]) { const c = b.cells[s][a], id = s + '!' + a; if (c.nm === 2 && r === 'c') n[id] = 'N ' + a; if (!c.inp || typeof c.v !== 'number') continue;
      const whole = Number.isInteger(c.v); let w = c.v * (.7 + .6 * rnd()); if (whole && Math.abs(c.v) >= 5) w = Math.round(w); else if (whole) w = c.v; else w = Math.round(w * 1e4) / 1e4;
      if (r === 'b' && rnd() < .15) w = [0, -c.v, c.v * 1000, null][Math.floor(rnd() * 4)]; if (r !== 'c' || rnd() < .3) v[id] = w; }
    U[slug + '~' + r] = { v, n }; } } fs.writeFileSync(o + 'users.json', JSON.stringify(U)); }
else { const U = JSON.parse(fs.readFileSync(o + 'users.json')), C = JSON.parse(fs.readFileSync(o + 'calc.json')); let bad = 0, nf = 0, stop = 0;
  for (const k in U) { const e = []; let b; try { b = Packs.build(k.split('~')[0], U[k], A); } catch (x) { console.log(k, 'STOPS', x.stack.split('\n').slice(0, 3).join('|')); bad++; continue; }
    if (b.fail) { stop++; e.push('page stops: ' + b.fail.stack.split('\n').slice(0, 2).join('|').slice(0, 200)); }
    for (const s in b.cells) for (const a in b.cells[s]) { const c = b.cells[s][a]; if (c.f === undefined) continue; nf++; let v = b.get(s, a), x = C[k][s][a]; v = v instanceof Packs.Err ? v.t : v; if (typeof v === 'boolean') v = +v; if (typeof x === 'boolean') x = +x; if (typeof v === 'number' && (x == null || typeof x === 'number') ? Math.abs(v - (x || 0)) > 1e-6 * Math.max(1, Math.abs(v)) : typeof x === 'string' && x[0] === '#' ? String(v)[0] !== '#' : (v || '') !== (x || '')) e.push(`${s}!${a} ${v} / Excel ${x}  ${c.f}`); }
    const M = C[k].Checks || {}; const t = b.html.replace(/<style[\s\S]*?<\/style>|<[^>]+>/g, '|'); const m = /\|[^|]*(NaN|undefined|Infinity|null|\[object)[^|]*\|/.exec(t); if (m) e.push('page text: ' + m[0].slice(0, 200)); const g = /<(?:rect|path|circle|line|text)[^>]*(NaN|undefined|Infinity)[^>]*>/.exec(b.html); if (g) e.push('chart: ' + g[0].slice(0, 200));
    if (e.length) { bad++; console.log(k, e.length, e.slice(0, 3).join('\n  ')); } }
  console.log(`${Object.keys(U).length} changed workbooks, ${nf} formulas compared, ${stop} with a page that stops, ${bad} with a difference`); process.exitCode = bad ? 1 : 0; }
