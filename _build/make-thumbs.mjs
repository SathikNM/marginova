// Puts the short title on each scene and saves the card pictures. See thumbs.mjs.
import { readFileSync, mkdirSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { titled, cinematic } from './thumbs.mjs';
let chromium; try { ({ chromium } = await import('playwright-core')); } catch { ({ chromium } = await import('playwright')); }
const at = p => fileURLToPath(new URL(p, import.meta.url)), b64 = p => readFileSync(at(p)).toString('base64');
const wordsOnly = process.argv.includes('--words'), only = process.argv.slice(2).filter(x => x !== '--words'), esc = s => s.replace(/&/g, '&amp;');
mkdirSync(at('../assets/thumbs/scene'), { recursive: true });
const br = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
const p = await br.newPage({ viewport: { width: 1120, height: 630 }, deviceScaleFactor: wordsOnly ? 2 : 1 });
const mark = readFileSync(at('../assets/img/symbol.svg'), 'utf8').replace(/<\?xml[^>]*>/, '');
const css = `@font-face{font-family:O;src:url(data:font/woff2;base64,${b64('../assets/fonts/outfit.woff2')});font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1120px;height:630px;overflow:hidden;position:relative;font-family:O}img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 60%}
.by{position:absolute;left:54px;top:48px;display:flex;align-items:center;gap:12px;font:600 27px O;color:#16264F}.by svg{width:36px;height:36px}
h1{position:absolute;left:54px;top:334px;transform:translateY(-50%);width:max-content;font-weight:800;line-height:.98;letter-spacing:-.025em;color:#10204D}h1 span{display:block}h1 span:last-child{color:#2158D9}.warm h1 span:last-child{color:#1A47B3}`;
// where the words may go on each scene: [widest line, tallest block, middle of the block], in pixels
const room = { trophy: [400, 400], podium: [390, 400], labbench: [375, 400], livecall: [420, 400], starwall: [420, 400], factory: [430, 400], clinic: [425, 400], phonebill: [410, 400], twoshops: [420, 300, 260], analyst: [425, 400], runner: [440, 400], student: [430, 400], thirteen: [375, 400], robotdesk: [435, 400], table: [370, 400], bug: [385, 400], storm: [425, 400], leak: [440, 300, 420], gauges: [425, 400], gridbot: [350, 400], toolbox: [415, 400], threeroads: [440, 270, 285],
  people: [435, 400], puzzle: [380, 400], desk: [430, 400], scale: [345, 400], tagbox: [440, 400], doors: [380, 400], gears: [365, 400], variance: [350, 400], magnet: [380, 400], grid: [370, 400], stack: [405, 400], stairs: [430, 400],
  claude: [405, 400], robotcheck: [430, 400], calendar: [455, 400], tower: [440, 400], flag: [455, 300, 300], clipboard: [455, 400], rocket: [440, 400], bubbles: [410, 400], onepage: [440, 400], chess: [420, 400], target: [430, 400], tag: [435, 400] };
// every sensible way to break the title; the one that allows the largest letters wins
const splits = t => { if (t.includes('|')) return [t.split('|')]; const w = t.split(' '), all = []; for (let m = 0; m < 1 << (w.length - 1); m++) { const out = [w[0]]; w.slice(1).forEach((x, i) => m >> i & 1 ? out.push(x) : out[out.length - 1] += ' ' + x); if (!out.some(l => /^(a|A|or|Is|of|on|No|It|to|for|from|with|the|&)$/.test(l) || / (a|A|the|on|of)$/.test(l))) all.push(out); } return all; };
const shoot = async (scene, title, file, clip) => {
  const [w, h, y = 334] = room[scene] || [460, 400];
  await p.setContent(`<style>${css}</style><body class="${/^(calendar|target|snake|tag|doors|toolbox)$/.test(scene) ? 'warm' : ''}"><img src="data:image/jpeg;base64,${b64(`scenes/${scene}.jpg`)}">${title ? `<div class="by">${mark}Marginova</div><h1 style="top:${y}px"></h1>` : ''}`);
  await p.evaluate(async ([list, w, h]) => {
    await document.fonts.load('800 80px O'); await document.fonts.ready; await document.images[0].decode();
    const el = document.querySelector('h1'); if (!el) return; let best = [0];
    const put = lines => el.replaceChildren(...lines.map(l => Object.assign(document.createElement('span'), { textContent: l })));
    for (const lines of list) { put(lines); let s = 106; do el.style.fontSize = --s + 'px'; while (el.offsetWidth > w || el.offsetHeight > h); if (s - lines.length * 3 > best[0]) best = [s - lines.length * 3, s, lines]; }
    put(best[2]); el.style.fontSize = best[1] + 'px';
  }, [title ? splits(title) : [], w, h]);
  if (wordsOnly) { await p.evaluate(() => { document.images[0].remove(); }); return p.screenshot({ path: at(`films/${file}.png`), omitBackground: true }); }
  await p.screenshot({ path: at(`../assets/thumbs/${file}.jpg`), type: 'jpeg', quality: 84, ...(clip ? { clip } : {}) });
};
for (const [id, [scene, title]] of Object.entries(titled)) if (!cinematic.has(id) && (!only.length || only.includes(id))) await shoot(scene, title, id);
if (!only.length) for (const f of readdirSync(at('scenes'))) await shoot(f.replace('.jpg', ''), '', 'scene/' + f.replace('.jpg', ''), { x: 380, y: 0, width: 740, height: 630 });
await br.close();
