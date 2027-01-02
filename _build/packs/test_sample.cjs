// node test_sample.cjs: every pack in JavaScript against the Python pages, the formulas and the values of LibreOffice (/tmp/packs, made by make.py)
const fs = require('fs'), path = require('path'), A = path.resolve(__dirname, '../..') + '/assets/', vm = require('vm');
const g = globalThis; const run = f => vm.runInThisContext(fs.readFileSync(f, 'utf8'), { filename: f }); run(A + 'js/packs/lib.js'); for (const f of fs.readdirSync(A + 'js/packs')) if (f !== 'lib.js' && f.endsWith('.js')) run(A + 'js/packs/' + f);
const only = process.argv.slice(2), cells = JSON.parse(fs.readFileSync('/tmp/packs/cells.json')); let bad = 0, nf = 0, same = 0;
for (const slug of Object.keys(PackDefs)) { if (only.length && !only.includes(slug)) continue;
  try { const b = Packs.build(slug, {}, A), py = fs.readFileSync(`/tmp/packs/html/${slug}.html`, 'utf8'), want = py.slice(py.indexOf('<body>') + 6, py.lastIndexOf('</body>')).replace(/(\d)\.0(?=[H"V ])/g, '$1'); const e = [];
    for (const s in b.cells) for (const a in b.cells[s]) { const c = b.cells[s][a], x = (cells[slug][s] || {})[a]; if (c.lab && !x) { continue; } if (!x) { if (c.v !== '' && c.v != null) e.push(`${s}!${a} not in Excel: ${c.f || c.v}`); continue; } if (c.f !== undefined) { nf++; if (c.f !== x[0]) e.push(`${s}!${a} formula ${c.f} / ${x[0]}`); } else if (c.v != null && c.v !== '' && c.v !== x[0] && Math.abs(c.v - x[0]) > 1e-9) e.push(`${s}!${a} ${c.v} / ${x[0]}`);
      const v = b.get(s, a); if (typeof v === 'number' ? Math.abs(v - (x[1] || 0)) > 1e-7 * Math.max(1, Math.abs(v)) : (v instanceof Packs.Err ? v.t : v === true ? 'true' : v || '') !== (x[1] === true ? 'true' : x[1] || '')) e.push(`${s}!${a} value ${v instanceof Packs.Err ? v.t : v} / ${x[1]}  ${c.f}`); }
    for (const s in cells[slug]) for (const a in cells[slug][s]) if (String(cells[slug][s][a][0])[0] === '=' && !['Checks', 'Read me'].includes(s) && !(b.cells[s] || {})[a]) e.push(`${s}!${a} missing here`);
    for (const [t, ok] of b.result) if (!ok) e.push('check fails: ' + t);
    if ((b.html = b.html.replace(/(\d)\.0(?=[H"V ])/g, '$1')) === want) same++; else { let i = 0; while (b.html[i] === want[i]) i++; e.push(`page differs at ${i}:\n   js ${b.html.slice(i - 60, i + 90)}\n   py ${want.slice(i - 60, i + 90)}`); }
    if (b.changed) e.push('counts as changed'); if (e.length) { bad++; console.log(slug, e.length, e.slice(0, 4).join('\n  ')); }
  } catch (e) { bad++; console.log(slug, 'STOPS', (e.stack || e).split('\n').slice(0, 4).join(' | ').slice(0, 420)); } }
console.log(`${same} packs have the same pages, ${nf} formulas compared, ${bad} packs with a difference`); process.exitCode = bad ? 1 : 0;
