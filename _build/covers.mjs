// Draws the light cover picture for each recorded lesson. Run after changing a lesson name: CHROME=/path/to/chrome node _build/covers.mjs
import { chromium } from 'playwright-core';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { lessons } from './course-claude.mjs';
const at = f => fileURLToPath(new URL(f, import.meta.url));
const font = readFileSync(at('../assets/fonts/outfit.woff2')).toString('base64'), logo = readFileSync(at('../assets/img/symbol.svg')).toString('base64');
const b = await chromium.launch({ executablePath: process.env.CHROME }), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
for (const l of lessons) {
  await p.setContent(`<style>@font-face{font-family:Outfit;src:url(data:font/woff2;base64,${font});font-weight:100 900}body{margin:0;width:1280px;height:720px;background:#E9EFFD;color:#0E1B3D;font-family:Outfit;display:grid;grid-template-columns:1fr 330px;gap:50px;align-items:center;padding:0 90px;box-sizing:border-box}b{font-size:30px;font-weight:600;color:#2158D9}h1{font-size:76px;line-height:1.08;font-weight:600;letter-spacing:-.02em;margin:16px 0 22px;text-wrap:balance}p{font-size:32px;margin:0;color:#46527A}img{width:330px}</style><div><b>Lesson ${l.id}</b><h1>${l.name}</h1><p>Claude for FP&amp;A</p></div><img src="data:image/svg+xml;base64,${logo}">`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(80);
  await p.screenshot({ path: at(`../videos/claude-fpa/cover-${l.id}.jpg`), type: 'jpeg', quality: 88 });
}
await b.close();
