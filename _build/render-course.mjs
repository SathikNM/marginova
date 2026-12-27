// Turns course-claude.mjs and the recorded narration into the lesson videos and captions.
// Steps: node render-course.mjs script OUT   then course-voice.py   then node render-course.mjs stills|video OUT [lesson numbers]
// To use your own voice, record one wav per sentence group and write the same timing file as course-voice.py does.
// Needs ffmpeg and playwright-core. CHROME=/path/to/chrome
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { lessons, course } from './course-claude.mjs';
const [mode, dest, ...ids] = process.argv.slice(2), out = resolve(dest), FPS = 25, at = f => fileURLToPath(new URL(f, import.meta.url));
if (mode === 'script') { writeFileSync(`${out}/script.json`, JSON.stringify(lessons.map(l => ({ id: l.id, slides: l.slides.map(s => s.beats) })))); process.exit(); }
const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright-core');
const browser = await chromium.launch({ executablePath: process.env.CHROME });
const font = f => readFileSync(at(`../assets/fonts/${f}.woff2`)).toString('base64');
const css = ['outfit', 'figtree'].map(f => `@font-face{font-family:${f[0].toUpperCase() + f.slice(1)};src:url(data:font/woff2;base64,${font(f)});font-weight:100 900}`).join('') + readFileSync(at('slides.css'), 'utf8');
const vt = s => new Date(s * 1000).toISOString().slice(11, 23);
const captions = (l, T) => 'WEBVTT\n\n' + l.slides.flatMap((s, i) => s.beats.flatMap((b, j) => {
  const [t0, d] = T.times[i][j], lines = [''];
  for (const w of b.split(' ')) { const c = lines[lines.length - 1]; if (c && (c.length + w.length > 78 || (/[.?!”]$/.test(c) && c.length > 34))) lines.push(w); else lines[lines.length - 1] = (c + ' ' + w).trim(); }
  let p = 0; return lines.map(x => { const a = t0 + d * p / b.length; p += x.length + 1; return `${vt(a)} --> ${vt(Math.min(t0 + d + .25, t0 + d * p / b.length))}\n${x}\n`; });
})).join('\n');
for (const l of lessons.filter(l => !ids.length || ids.includes(String(l.id)))) {
  const T = JSON.parse(readFileSync(`${out}/${l.id}.json`)), pg = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.setContent(`<style>${css}</style><div id="s"></div><div class="foot"><span>${course.name.replace('&', '&amp;')}, lesson ${l.id}: ${l.name}</span><span>marginova</span></div><div id="prog"></div>`);
  await pg.evaluate(async () => { await Promise.all(['400', '600', '700'].flatMap(w => ['Outfit', 'Figtree'].map(f => document.fonts.load(`${w} 40px ${f}`)))); 
    window.show = (html, cls) => { const s = document.querySelector('#s'); s.className = cls; s.innerHTML = html; const bad = [];
      const typed = s.querySelectorAll('[data-type]'); typed.forEach(e => { e.full = e.textContent; });
      s.querySelectorAll('.fit').forEach(f => { let z = 46; f.style.fontSize = z + 'px'; while (f.scrollHeight > f.clientHeight + 1 && z > 21) f.style.fontSize = (z -= .5) + 'px'; if (f.scrollHeight > f.clientHeight + 1 || z < 25) bad.push('text ' + z + 'px' + (f.scrollHeight > f.clientHeight + 1 ? ' OVERFLOW' : '')); });
      const box = s.querySelector('.body'); if (box && (box.scrollHeight > box.clientHeight + 2 || box.scrollWidth > box.clientWidth + 2)) bad.push(`body overflow ${box.scrollHeight - box.clientHeight}`);
      s.querySelectorAll('.col').forEach(c => { if (c.scrollHeight > c.clientHeight + 2) bad.push('column overflow'); });
      return bad; };
    window.draw = (B, k, p, prog) => { const ez = x => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3); // k = current group, p = share of it that has passed, B = seconds in it
      const since = b => { const i = Math.floor(b), f = b - i; return i < k ? 9 : i > k ? -1 : (p - f) * B; };
      document.querySelectorAll('[data-b]').forEach(e => { const q = ez(since(+e.dataset.b) / .45); e.style.opacity = q; if (e.namespaceURI.includes('svg') ? e.classList.contains('bar') : e.tagName !== 'TR') e.style.transform = `translateY(${(1 - q) * 22}px)`; });
      document.querySelectorAll('[data-off]').forEach(e => { if (since(+e.dataset.off) >= 0) e.style.opacity = 0; });
      document.querySelectorAll('[data-on]').forEach(e => { const [a, z] = e.dataset.on.split('-').map(Number); const st = since(a); e.classList.toggle('on', st > .15 && k <= Math.floor(z ?? a)); });
      document.querySelectorAll('[data-type]').forEach(e => { const b = +e.dataset.type, x = b < k ? 1 : b > k ? 0 : Math.min(1, p / .72), n = Math.round(e.full.length * x); if (e.n !== n) { e.n = n; e.innerHTML = ''; e.append(e.full.slice(0, n)); const r = document.createElement('span'); r.style.opacity = 0; r.textContent = e.full.slice(n); e.append(r); } });
      document.querySelector('#prog').style.width = prog * 100 + '%'; };
  });
  const dir = `${out}/f${l.id}`; if (mode === 'video') { rmSync(dir, { recursive: true, force: true }); mkdirSync(dir); }
  const flat = []; l.slides.forEach((s, i) => s.beats.forEach((_, j) => flat.push([i, j, ...T.times[i][j]])));
  const items = []; let n = 0, cur = -1;
  const shot = async (dur, q = 88) => { const f = `${dir}/${String(n++).padStart(5, '0')}.jpg`; await pg.screenshot({ path: f, type: 'jpeg', quality: q }); items.push([f, dur]); };
  for (let x = 0; x < flat.length; x++) {
    const [i, j, t0, d] = flat[x], s = l.slides[i], start = x ? Math.round(t0 * FPS) : 0, stop = Math.round((x + 1 < flat.length ? flat[x + 1][2] : T.total) * FPS), len = (stop - start) / FPS;
    if (i !== cur) { cur = i; const bad = await pg.evaluate(([h, c]) => show(h, c), [s.html, s.cls]); if (bad.length) console.log(`lesson ${l.id} slide ${i + 1}:`, bad.join(', ')); }
    const ds = [...s.html.matchAll(/data-(b|on|off|type)="([\d.\-]+)"/g)].map(m => [m[1], ...m[2].split('-').map(Number)]);
    const busy = new Set([0]); const add = (a, b, st = 1) => { for (let q = Math.floor(a * FPS); q <= b * FPS && q < stop - start; q += st) if (q >= 0) busy.add(q); };
    if (j === 0) add(0, .3);
    for (const [k, b] of ds) if (Math.floor(b) === j) k === 'type' ? add(0, len * .73, 2) : add((b - j) * len, (b - j) * len + .5);
    const draw = q => pg.evaluate(a => draw(...a), [len, j, q / (stop - start), (start + q) / FPS / T.total]);
    const fade = q => pg.evaluate(o => { document.querySelector('#s').style.opacity = o; }, j === 0 && mode === 'video' ? Math.min(1, .25 + q / 6) : 1);
    if (mode === 'stills') { if (j === s.beats.length - 1) { await draw(stop - start - 1); await pg.screenshot({ path: `${out}/still-${String(l.id).padStart(2, '0')}-${i + 1}.jpg`, type: 'jpeg', quality: 80 }); } continue; }
    const ks = [...busy].sort((a, b) => a - b);
    for (let a = 0; a < ks.length; a++) { const q = ks[a]; await fade(q); await draw(q); await shot(((a + 1 < ks.length ? ks[a + 1] : stop - start) - q) / FPS); }
  }
  if (mode === 'video') {
    writeFileSync(`${dir}/list.txt`, items.map(([f, d]) => `file '${f}'\nduration ${d}`).join('\n') + `\nfile '${items[items.length - 1][0]}'\n`);
    const name = `claude-fpa-${String(l.id).padStart(2, '0')}`;
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', `${dir}/list.txt`, '-i', `${out}/${l.id}.wav`, '-vf', `fps=${FPS},scale=in_range=pc:out_range=tv,format=yuv420p`, '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-crf', '23', '-g', '250', '-af', 'highpass=f=65,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160,loudnorm=I=-16:TP=-1.5:LRA=9', '-ar', '48000', '-ac', '1', '-c:a', 'aac', '-b:a', '112k', '-t', String(T.total), '-movflags', '+faststart', `${out}/${name}.mp4`], { stdio: 'inherit' });
    if (r.status) throw new Error('ffmpeg failed on lesson ' + l.id);
    writeFileSync(`${out}/${name}.vtt`, captions(l, T));
    await pg.evaluate(([h, c]) => { show(h, c); draw(9, 99, 1, 0); document.querySelector('#s').style.opacity = 1; }, [l.slides[0].html, l.slides[0].cls]); await pg.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 84 });
    rmSync(dir, { recursive: true }); console.log(name, Math.round(T.total) + ' s,', n, 'frames drawn');
  }
  await pg.close();
}
await browser.close();
