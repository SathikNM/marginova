// Turns course-claude.mjs, or COURSE=name for recorded/name.mjs, and the recorded narration into the lesson videos and captions.
// Steps: node render-course.mjs script OUT   then course-voice.py and course-screens.py   then node render-course.mjs stills|video OUT [lesson numbers]
// To use your own voice, record one wav per sentence group and write the same timing file as course-voice.py does.
// Needs ffmpeg and playwright-core. CHROME=/path/to/chrome
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
const { lessons, course } = await import(process.env.COURSE ? `./recorded/${process.env.COURSE}.mjs` : './course-claude.mjs'), key = process.env.COURSE || 'claude-fpa';
const [mode, dest, ...ids] = process.argv.slice(2), out = resolve(dest), FPS = 25, at = f => fileURLToPath(new URL(f, import.meta.url));
if (mode === 'script') { writeFileSync(`${out}/script.json`, JSON.stringify(lessons.map(l => ({ id: l.id, slides: l.slides.map(s => s.beats) }))));
  writeFileSync(`${out}/screens.json`, JSON.stringify(lessons.flatMap(l => l.slides.flatMap((s, i) => s.calc ? [{ key: `${l.id}-${i + 1}`, ...s.calc }] : [])))); process.exit(); }
const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright-core');
const browser = await chromium.launch({ executablePath: process.env.CHROME });
const font = f => readFileSync(at(`../assets/fonts/${f}.woff2`)).toString('base64');
const css = ['outfit', 'figtree'].map(f => `@font-face{font-family:${f[0].toUpperCase() + f.slice(1)};src:url(data:font/woff2;base64,${font(f)});font-weight:100 900}`).join('') + readFileSync(at('slides.css'), 'utf8') + (process.env.COURSE ? readFileSync(at('slides-light.css'), 'utf8') : '');
const shots = key => { const d = JSON.parse(readFileSync(`${out}/screens/${key}.json`)); return { points: d.points, frames: d.frames.map(f => ({ ...f, src: 'data:image/jpeg;base64,' + readFileSync(`${out}/screens/${f.img}`).toString('base64') })) }; };
// Long recordings are bigger than one message to the browser may be, so the pictures go over in parts.
const put = async (pg, s, sc) => {
  if (!sc?.frames) return pg.evaluate(a => show(...a), [s.html, s.cls, sc]);
  await pg.evaluate(() => { window.pics = []; });
  for (let i = 0; i < sc.frames.length; i += 60) await pg.evaluate(c => { window.pics.push(...c); }, sc.frames.slice(i, i + 60).map(f => f.src));
  return pg.evaluate(([h, c, d]) => { d.frames.forEach((f, i) => { f.src = window.pics[i]; }); return show(h, c, d); }, [s.html, s.cls, { ...sc, frames: sc.frames.map(({ src, ...f }) => f) }]);
};
const vt = s => new Date(s * 1000).toISOString().slice(11, 23);
const captions = (l, T) => 'WEBVTT\n\n' + l.slides.flatMap((s, i) => s.beats.flatMap((b, j) => {
  const [t0, d] = T.times[i][j], lines = [''];
  for (const w of b.split(' ')) { const c = lines[lines.length - 1]; if (c && (c.length + w.length > 78 || (/[.?!”]$/.test(c) && c.length > 34))) lines.push(w); else lines[lines.length - 1] = (c + ' ' + w).trim(); }
  let p = 0; return lines.map(x => { const a = t0 + d * p / b.length; p += x.length + 1; return `${vt(a)} --> ${vt(Math.min(t0 + d + .25, t0 + d * p / b.length))}\n${x}\n`; });
})).join('\n');
for (const l of lessons.filter(l => !ids.length || ids.includes(String(l.id)))) {
  const T = JSON.parse(readFileSync(`${out}/${l.id}.json`)), pg = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.setContent(`<style>${css}</style><div id="s"></div><div class="foot"><span>${course.name.replace('&', '&amp;')}, lesson ${l.id}: ${l.name}</span><span>marginova</span></div><div id="prog"></div>${T.caps ? '<div id="cap"></div>' : ''}<svg id="ptr" viewBox="0 0 40 48"><circle cx="6" cy="6" r="22" fill="#F0AE1B"/><path d="M4 3v32l8-7 5 13 6-2.600-5-12.500h11z" fill="#fff" stroke="#0E1B3D" stroke-width="2.500" stroke-linejoin="round"/></svg>`);
  await pg.evaluate(async () => { await Promise.all(['400', '600', '700'].flatMap(w => ['Outfit', 'Figtree'].map(f => document.fonts.load(`${w} 40px ${f}`)))); 
    window.show = async (html, cls, scene) => { const s = document.querySelector('#s'); s.className = cls; s.innerHTML = html; const bad = [];
      const typed = s.querySelectorAll('[data-type]'); typed.forEach(e => { e.full = e.textContent; });
      s.querySelectorAll('.fit').forEach(f => { let z = 46; f.style.fontSize = z + 'px'; while (f.scrollHeight > f.clientHeight + 1 && z > 21) f.style.fontSize = (z -= .5) + 'px'; if (f.scrollHeight > f.clientHeight + 1 || z < 25) bad.push('text ' + z + 'px' + (f.scrollHeight > f.clientHeight + 1 ? ' OVERFLOW' : '')); });
      const box = s.querySelector('.body'); if (box && (box.scrollHeight > box.clientHeight + 2 || box.scrollWidth > box.clientWidth + 2)) bad.push(`body overflow ${box.scrollHeight - box.clientHeight}`);
      s.querySelectorAll('.col').forEach(c => { if (c.scrollHeight > c.clientHeight + 2) bad.push('column overflow'); });
      window.scene = scene || {}; document.querySelector('#ptr').style.opacity = 0;
      if (scene?.frames) { const h = s.querySelector('.shots'); scene.imgs = scene.frames.map(f => Object.assign(new Image(), { src: f.src, decoding: 'sync' })); h.replaceChildren(scene.imgs[0]); await scene.imgs[0].decode(); }
      if (scene?.live) { const q = x => s.querySelector(x), L = scene.live, text = q('.box pre'), full = text.textContent; q('.mine pre').textContent = full;
        for (const a of L.acts) if (a[1] === 'mark') { const i = text.innerHTML.indexOf(a[2]); if (i < 0) bad.push('no such prompt text: ' + a[2]); else text.innerHTML = text.innerHTML.replace(a[2], `<mark data-on="${a[0]}-${a[3] ?? Math.floor(a[0])}">${a[2]}</mark>`); }
        if (q('.box').offsetHeight > 850) bad.push('prompt too tall'); L.H = q('.view').clientHeight; const ans = q('.ans'), parts = [...ans.querySelectorAll('h4,p,li,tr,pre')], top = e => e.getBoundingClientRect().top - q('.flow').getBoundingClientRect().top;
        L.max = Math.max(0, q('.flow').scrollHeight - L.H); L.home = Math.min(L.max, top(ans) - 110); L.wait = Math.max(0, Math.min(L.home, top(q('.work')) - L.H * .7)); let cur = L.home;
        L.see = L.acts.filter(a => a[1] === 'see').map(a => { const e = parts.filter(x => x.textContent.includes(a[2])).sort((x, y) => x.textContent.length - y.textContent.length)[0]; if (!e) { bad.push('no such answer text: ' + a[2]); return null; }
          const y = top(e), h = e.offsetHeight; if (y < cur + 60 || y + h > cur + L.H - 60) cur = Math.max(0, Math.min(L.max, y - (h > L.H * .5 ? 60 : L.H * .3))); return { b: a[0], e, y: cur }; }).filter(Boolean);
        const walk = document.createTreeWalker(ans, 4), nodes = []; while (walk.nextNode()) nodes.push(walk.currentNode);
        for (const n of nodes) { const f = document.createDocumentFragment(); for (const w of n.textContent.split(/(?<= )/)) { const x = document.createElement('span'); x.className = 'w'; x.textContent = w; f.append(x); } n.replaceWith(f); }
        L.words = [...ans.querySelectorAll('.w')]; L.frames = [...ans.querySelectorAll('tr,li,blockquote')].map(e => [e, L.words.indexOf(e.querySelector('.w'))]); }
      return bad; };
    const point = (x, y, o, hit) => { const e = document.querySelector('#ptr'); e.style.opacity = o; e.style.transform = `translate(${x}px,${y}px)`; e.querySelector('circle').style.opacity = hit; };
    const path = (stops, since) => { let P = null; for (const [b, x, y] of stops) { const t = since(b); if (t < 0) break; const q = Math.min(1, t / .55), z = q * q * (3 - 2 * q), f = P || [x + 160, y + 120]; P = [f[0] + (x - f[0]) * z, f[1] + (y - f[1]) * z, t]; } if (P) point(P[0], P[1], 1, P[2] > .5 && P[2] < .8 ? .6 : 0); else point(0, 0, 0, 0); };
    window.drawScene = since => { const s = document.querySelector('#s'), q = x => s.querySelector(x);
      if (scene.frames) { let n = 0; scene.frames.forEach((f, i) => { if (since(f.b) >= f.s) n = i; }); if (q('.shots').firstChild !== scene.imgs[n]) q('.shots').replaceChildren(scene.imgs[n]); path(scene.points.map(p => [p[0], p[1] + 74, p[2] + 96]), since); }
      if (scene.live) { const L = scene.live, a = n => { const x = L.acts.find(y => y[1] === n); return x ? since(x[0]) : L.done ? 99 : -1; }, on = (e, v) => { e.style.display = v ? '' : 'none'; }, sent = a('send') >= .6, st = L.acts.find(x => x[1] === 'stream');
        on(q('.box .chip'), !sent && a('attach') >= .6); on(q('.box pre'), !sent && a('paste') >= .6); on(q('.box em'), sent || a('paste') < .6); on(q('.mine'), sent);
        const share = st ? L.share(st) : 1, n = Math.ceil(L.words.length * share);
        on(q('.work'), sent && share <= 0); q('.work').querySelectorAll('u').forEach((u, i) => { u.style.opacity = Math.floor(a('send') * 3) % 4 > i ? 1 : 0; });
        L.words.forEach((w, i) => { w.style.opacity = i < n ? 1 : 0; }); L.frames.forEach(([e, i]) => { e.style.visibility = i < n ? 'visible' : 'hidden'; e.classList.toggle('off', i >= n); }); q('.ans').style.visibility = share > 0 ? 'visible' : 'hidden';
        let y = 0, last = null; if (L.done) y = L.home; else if (sent) { const g = Math.max(0, Math.min(1, st ? since(st[0]) / .7 : 1)); y = L.wait + (L.home - L.wait) * g * g * (3 - 2 * g); }
        for (const v of L.see) { const t = since(v.b); if (t >= 0) { const z = Math.min(1, t / .8), k = z * z * (3 - 2 * z); y += (v.y - y) * k; if (t > .35) last = v.b; } } L.see.forEach(v => v.e.classList.toggle('mk', v.b === last));
        q('.flow').style.transform = `translateY(${-y}px)`; const r = x => { const b = q(x).getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; };
        const stops = L.acts.filter(x => ['attach', 'paste', 'send'].includes(x[1])).map(x => [x[0], ...(x[1] === 'attach' ? r('.plus') : x[1] === 'send' ? r('.send') : [1756, r('.plus')[1] - 70])]); if (stops.length && a('send') < 1.4) path(stops, since); else point(0, 0, 0, 0); } };
    window.draw = (B, k, p, prog) => { const ez = x => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3); // k = current group, p = share of it that has passed, B = seconds in it
      const since = b => { const i = Math.floor(b), f = b - i; return i < k ? 9 : i > k ? -1 : (p - f) * B; };
      document.querySelectorAll('[data-b]').forEach(e => { const q = ez(since(+e.dataset.b) / .45); e.style.opacity = q; if (e.namespaceURI.includes('svg') ? e.classList.contains('bar') : e.tagName !== 'TR') e.style.transform = `translateY(${(1 - q) * 22}px)`; });
      document.querySelectorAll('[data-off]').forEach(e => { if (since(+e.dataset.off) >= 0) e.style.opacity = 0; });
      document.querySelectorAll('[data-on]').forEach(e => { const [a, z] = e.dataset.on.split('-').map(Number); const st = since(a); e.classList.toggle('on', st > .15 && k <= Math.floor(z ?? a)); });
      document.querySelectorAll('[data-type]').forEach(e => { const b = +e.dataset.type, x = b < k ? 1 : b > k ? 0 : Math.min(1, p / .72), n = Math.round(e.full.length * x); if (e.n !== n) { e.n = n; e.innerHTML = ''; e.append(e.full.slice(0, n)); const r = document.createElement('span'); r.style.opacity = 0; r.textContent = e.full.slice(n); e.append(r); } });
      if (scene.live) scene.live.share = ([a, , z]) => Math.max(0, Math.min(1, (k + p - a) / (z - a))); if (scene.live || scene.frames) drawScene(since);
      document.querySelector('#prog').style.width = prog * 100 + '%'; };
  });
  const dir = `${out}/f${l.id}`; if (mode === 'video') { rmSync(dir, { recursive: true, force: true }); mkdirSync(dir); }
  const flat = []; l.slides.forEach((s, i) => s.beats.forEach((_, j) => flat.push([i, j, ...T.times[i][j]])));
  const items = []; let n = 0, cur = -1, sc = null;
  const shot = async (dur, q = 88) => { const f = `${dir}/${String(n++).padStart(5, '0')}.jpg`; await pg.screenshot({ path: f, type: 'jpeg', quality: q }); items.push([f, dur]); };
  for (let x = 0; x < flat.length; x++) {
    const [i, j, t0, d] = flat[x], s = l.slides[i], start = x ? Math.round(t0 * FPS) : 0, stop = Math.round((x + 1 < flat.length ? flat[x + 1][2] : T.total) * FPS), len = (stop - start) / FPS;
    if (i !== cur) { cur = i; sc = s.live ? { live: s.live } : s.calc ? shots(`${l.id}-${i + 1}`) : null; const bad = await put(pg, s, sc); if (bad.length) console.log(`lesson ${l.id} slide ${i + 1}:`, bad.join(', ')); }
    const ds = [...s.html.matchAll(/data-(b|on|off|type)="([\d.\-]+)"/g)].map(m => [m[1], ...m[2].split('-').map(Number)]);
    const busy = new Set([0]); const add = (a, b, st = 1) => { for (let q = Math.floor(a * FPS); q <= b * FPS && q < stop - start; q += st) if (q >= 0) busy.add(q); };
    if (j === 0) add(0, .3);
    if (T.caps) for (const [a] of T.caps) { const q = Math.round(a * FPS) - start; if (q > 0 && q < stop - start) busy.add(q); }
    if (s.live) for (const [b, k, z] of s.live.acts) if (k === 'stream') { if (j >= Math.floor(b) && j <= Math.floor(z)) add(j > b ? 0 : (b - j) * len, j < Math.floor(z) ? len : (z - j) * len + .1, 2); } else if (Math.floor(b) === j) { add((b - j) * len, (b - j) * len + 1); if (k === 'send') add((b - j) * len + 1, len, 8); }
    if (s.calc) { for (const [b] of sc.points) if (Math.floor(b) === j) add((b - j) * len, (b - j) * len + .9); for (const f of sc.frames) if (Math.floor(f.b) === j) busy.add(Math.min(stop - start - 1, Math.ceil(((f.b - j) * len + f.s) * FPS + .01))); }
    for (const [k, b] of ds) if (Math.floor(b) === j) k === 'type' ? add(0, len * .73, 2) : add((b - j) * len, (b - j) * len + .5);
    const said = q => T.caps?.findLast(([a]) => Math.round(a * FPS) <= start + q)?.[1] || '', draw = q => pg.evaluate(([c, ...a]) => { const e = document.querySelector('#cap'); if (e) { e.textContent = c; e.style.opacity = c ? 1 : 0; } draw(...a); }, [said(q), len, j, q / (stop - start), (start + q) / FPS / T.total]);
    const fade = q => pg.evaluate(o => { document.querySelector('#s').style.opacity = o; }, j === 0 && mode === 'video' ? Math.min(1, .25 + q / 6) : 1);
    if (mode === 'stills') { if (sc || j === s.beats.length - 1) { await draw(stop - start - 1); await pg.screenshot({ path: `${out}/still-${String(l.id).padStart(2, '0')}-${i + 1}${sc ? '-' + (j + 1) : ''}.jpg`, type: 'jpeg', quality: 80 }); } continue; }
    const ks = [...busy].sort((a, b) => a - b);
    for (let a = 0; a < ks.length; a++) { const q = ks[a]; await fade(q); await draw(q); await shot(((a + 1 < ks.length ? ks[a + 1] : stop - start) - q) / FPS); }
  }
  if (mode === 'video') {
    writeFileSync(`${dir}/list.txt`, items.map(([f, d]) => `file '${f}'\nduration ${d}`).join('\n') + `\nfile '${items[items.length - 1][0]}'\n`);
    const name = `${key}-${String(l.id).padStart(2, '0')}${T.lang ? '-' + T.lang : ''}`; // the Tamil voice comes with its own timings and captions in the picture
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', `${dir}/list.txt`, '-i', `${out}/${l.id}.wav`, '-vf', `fps=${FPS},scale=in_range=pc:out_range=tv,format=yuv420p`, '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-crf', T.lang ? '30' : process.env.COURSE ? '26' : '23', '-g', '250', '-af', 'highpass=f=65,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160,loudnorm=I=-16:TP=-1.5:LRA=9', '-ar', '48000', '-ac', '1', '-c:a', 'aac', '-b:a', T.lang ? '48k' : '80k', '-t', String(T.total), '-movflags', '+faststart', `${out}/${name}.mp4`], { stdio: 'inherit' });
    if (r.status) throw new Error('ffmpeg failed on lesson ' + l.id);
    if (!T.lang) writeFileSync(`${out}/${name}.vtt`, captions(l, T));
    if (!T.lang) await pg.evaluate(async ([h, c]) => { await show(h, c); draw(9, 99, 1, 0); document.querySelector('#s').style.opacity = 1; }, [l.slides[0].html, l.slides[0].cls]); await pg.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 84 });
    rmSync(dir, { recursive: true }); console.log(name, Math.round(T.total) + ' s,', n, 'frames drawn');
  }
  await pg.close();
}
await browser.close();
