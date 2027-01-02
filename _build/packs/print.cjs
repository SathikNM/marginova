// node print.cjs job.json: [{html, pdf, shots}]. Stops if a page overflows or chart words collide.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2])), b = await chromium.launch(); let bad = 0;
  const run = async () => { for (let j; (j = jobs.shift());) {
    const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); await p.goto('file://' + j.html); await p.evaluate(() => document.fonts.ready);
    // tables use the free space on their page
    await p.evaluate(() => { for (const s of document.querySelectorAll('section:not(.cover)')) { const f = s.querySelector('footer').getBoundingClientRect().top, main = s.querySelector('main'), c = [...main.querySelectorAll('table:not(.fix) th, table:not(.fix) td')], pad = c.map(e => parseFloat(getComputedStyle(e).paddingTop));
      for (let k = 1; k <= 11 && c.length; k++) { c.forEach((e, i) => { e.style.paddingTop = e.style.paddingBottom = pad[i] + k + 'px'; }); if (f - main.getBoundingClientRect().bottom < 22) { c.forEach((e, i) => { e.style.paddingTop = e.style.paddingBottom = pad[i] + k - 1 + 'px'; }); break; } } } });
    const out = await p.evaluate(() => [...document.querySelectorAll('section:not(.cover)')].flatMap(s => {
      const r = s.getBoundingClientRect(), f = s.querySelector('footer').getBoundingClientRect().top, m = s.querySelector('main').getBoundingClientRect().bottom, o = [];
      if (m > f - 6) o.push(`${s.id}: content ends ${Math.round(m - f)}px past the footer`);
      if (f - m > 190) o.push(`${s.id}: note: ${Math.round(f - m)}px empty`);
      if (s.querySelector('h2').getBoundingClientRect().height > 70) o.push(`${s.id}: title too long`);
      for (const e of s.querySelectorAll('main *:not(text)')) { if (!e.getClientRects().length || e.closest('svg') && e.tagName != 'svg') continue; const q = e.getBoundingClientRect(); if (q.right > r.right - 50 || q.left < r.left + 50) o.push(`${s.id}: ${e.tagName} leaves the margin`); if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth) o.push(`${s.id}: ${e.tagName}.${e.className} overflows`); }
      for (const g of s.querySelectorAll('main svg')) { const G = g.getBoundingClientRect(), T = [...g.querySelectorAll('text')].map(e => [e.textContent, e.getBoundingClientRect()]).filter(x => x[0]);
        T.forEach(([w, q], i) => { if (q.left < G.left - 1.5 || q.right > G.right + 1.5 || q.top < G.top - 3 || q.bottom > G.bottom + 3) o.push(`${s.id}: "${w}" is cut off`);
          for (const [w2, z] of T.slice(i + 1)) if (Math.min(q.right, z.right) - Math.max(q.left, z.left) > 2 && Math.min(q.bottom, z.bottom) - Math.max(q.top, z.top) > 5) o.push(`${s.id}: "${w}" meets "${w2}"`); }); }
      return o; }));
    for (const x of new Set(out)) { console.log(j.slug, x); if (!x.includes('note:')) bad++; }
    if (j.shots) { fs.mkdirSync(j.shots, { recursive: true }); let i = 0; for (const s of await p.$$('section')) await s.screenshot({ path: `${j.shots}/${String(++i).padStart(2, '0')}.png` }); }
    await p.pdf({ path: j.pdf, width: '1280px', height: '720px', printBackground: true, preferCSSPageSize: true, tagged: true, outline: true }); await p.close(); } };
  await Promise.all([run(), run(), run(), run()]); await b.close(); process.exitCode = bad ? 1 : 0;
})();
