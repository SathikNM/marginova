// node print.cjs pack.html out.pdf [folder for page pictures]. Needs Playwright.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
(async () => {
  const [, , src, pdf, shots] = process.argv, b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.25 });
  await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready);
  // anything that leaves its page, runs into the footer or is wider than its box stops the build
  const bad = await p.evaluate(() => [...document.querySelectorAll('section:not(.cover)')].flatMap(s => {
    const r = s.getBoundingClientRect(), f = s.querySelector('footer').getBoundingClientRect().top, m = s.querySelector('main').getBoundingClientRect().bottom, o = [];
    if (m > f - 6) o.push(`${s.id}: content ends ${Math.round(m - f)}px past the footer`);
    for (const e of s.querySelectorAll('main *:not(text)')) { if (!e.getClientRects().length) continue; const q = e.getBoundingClientRect(); if (q.right > r.right - 50 || q.left < r.left + 50) o.push(`${s.id}: ${e.tagName} leaves the margin`); if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth) o.push(`${s.id}: ${e.tagName}.${e.className} overflows`); }
    for (const x of s.querySelectorAll('.dec .box')) if (x.scrollHeight > x.clientHeight + 1) o.push(`${s.id}: decision box is too full`);
    return o; }));
  if (bad.length) console.log([...new Set(bad)].join('\n')); process.exitCode = bad.length ? 1 : 0;
  const free = await p.evaluate(() => [...document.querySelectorAll('section:not(.cover)')].map(s => s.id + ':' + Math.round(s.querySelector('footer').getBoundingClientRect().top - s.querySelector('main').getBoundingClientRect().bottom)).join(' ')); console.log('space above footer', free);
  if (shots) for (const s of await p.$$('section')) await s.screenshot({ path: `${shots}/${await s.getAttribute('id')}.png` });
  await p.pdf({ path: pdf, width: '1280px', height: '720px', printBackground: true, preferCSSPageSize: true, tagged: true, outline: true });
  await b.close();
})();
