// Records lessons with a small web app, in a browser. course-screens.py calls it for scenes with tool 'app'.
// Run: node app-screens.mjs OUTDIR FILEDIR [scene keys]. Acts: type ([id, text]), click (id), at (id, only points), scroll (id), open (another file)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');
const [out, files, ...only] = process.argv.slice(2), W = 1800, H = 884, Z = 1.5, wait = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(`${out}/screens`, { recursive: true });
const scenes = JSON.parse(readFileSync(`${out}/screens.json`)).filter(d => d.tool === 'app' && (!only.length || only.includes(d.key))), br = await chromium.launch();
try {
  for (const d of scenes) {
    const pg = await br.newPage({ viewport: { width: W / Z, height: Math.round(H / Z) }, deviceScaleFactor: Z }), frames = [], points = []; let n = 0, mute = true;
    pg.on('pageerror', e => console.log(d.key, 'ERROR', e.message)); const open = f => pg.goto('file://' + resolve(files, f)); await open(d.file); await pg.evaluate(() => document.fonts.ready);
    const shot = async (b, s) => { if (mute) return; const img = `${d.key}-${String(++n).padStart(3, '0')}.jpg`; await pg.screenshot({ path: `${out}/screens/${img}`, type: 'jpeg', quality: 90 }); frames.push({ b, s: +s.toFixed(3), img }); };
    const point = async (b, id) => { const r = await pg.locator('#' + id).boundingBox(); points.push([b, Math.round((r.x + Math.min(r.width * .6, 260)) * Z), Math.round((r.y + r.height * .6) * Z)]); };
    const acts = { async type(b, [id, t]) { await point(b, id); await pg.locator('#' + id).click(); await pg.keyboard.press('Control+a'); let s = .5; await shot(b, s); for (const c of String(t)) { await pg.keyboard.type(c); s += .11; await wait(40); await shot(b, s); } },
      async click(b, id) { await point(b, id); await pg.locator('#' + id).click(); await wait(250); await shot(b, .6); }, async at(b, id) { await point(b, id); await pg.locator('#' + id).hover(); await shot(b, .4); },
      async scroll(b, id) { await pg.locator('#' + id).evaluate(e => e.scrollIntoView({ block: 'end' })); await wait(100); await shot(b, .3); }, async open(b, f) { await open(f); await shot(b, .3); } };
    for (const [b, op, a] of d.acts.filter(a => a[0] < 0)) await acts[op](b, a);
    points.length = 0; mute = false; await shot(0, 0); for (const [b, op, a] of d.acts.filter(a => a[0] >= 0)) await acts[op](b, a);
    writeFileSync(`${out}/screens/${d.key}.json`, JSON.stringify({ frames, points })); console.log(d.key); await pg.close();
  }
} finally { await br.close(); }
