// Records the Python lessons, by driving JupyterLab in a browser. course-screens.py calls it for scenes with tool 'py'.
// Needs: jupyterlab, pandas, matplotlib and openpyxl in JUPYTER (a Python folder), and Playwright. Run: node py-screens.mjs OUTDIR FILEDIR [scene keys]
// A scene starts from a notebook where the cells in `before` have run. Acts: new (type a cell), put (show a cell at once), run, edit ([old, new] in the last cell, then run), at (words to point at)
import { readFileSync, writeFileSync, mkdirSync, rmSync, readdirSync } from 'node:fs';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');
const [out, files, ...only] = process.argv.slice(2), J = process.env.JUPYTER || '/home/user/jl', port = 8800 + +(process.env.SCREEN || 7), box = `/tmp/lumora-py${port}`, W = 1800, H = 884, Z = 1.55, wait = ms => new Promise(r => setTimeout(r, ms));
rmSync(box, { recursive: true, force: true }); mkdirSync(`${box}/work`, { recursive: true }); mkdirSync(`${out}/screens`, { recursive: true });
const cell = t => ({ cell_type: 'code', id: Math.random().toString(36).slice(2, 10), metadata: {}, execution_count: null, outputs: [], source: t });
const scenes = JSON.parse(readFileSync(`${out}/screens.json`)).filter(d => d.tool === 'py' && (!only.length || only.includes(d.key)));
for (const f of readdirSync(files)) if (f.endsWith('.zip')) execFileSync('unzip', ['-qo', `${files}/${f}`, '-d', `${box}/work`]);
const srv = spawn(`${J}/bin/jupyter`, ['lab', '--no-browser', '--allow-root', `--port=${port}`, `--ServerApp.root_dir=${box}/work`, '--IdentityProvider.token=', '--ServerApp.password='], { env: { ...process.env, HOME: box, JUPYTER_CONFIG_DIR: `${box}/conf`, no_proxy: 'localhost,127.0.0.1' }, stdio: 'ignore' });
let br; try {
  for (let i = 0; i < 60; i++) { try { if ((await fetch(`http://127.0.0.1:${port}/api`)).ok) break; } catch {} await wait(500); }
  br = await chromium.launch();
  for (const d of scenes) {
    const [, title] = d.start, name = d.file; writeFileSync(`${box}/work/${name}`, JSON.stringify({ cells: [...(d.before || []).map(cell), cell('')], metadata: { kernelspec: { display_name: 'Python 3', language: 'python', name: 'python3' } }, nbformat: 4, nbformat_minor: 5 }));
    const pg = await br.newPage({ viewport: { width: Math.round(W / Z), height: Math.round(H / Z) }, deviceScaleFactor: Z }), frames = [], points = []; let n = 0, mute = true;
    await pg.goto(`http://127.0.0.1:${port}/doc/tree/${name}?reset`); await pg.waitForSelector('.jp-Notebook .jp-CodeCell .cm-content'); await pg.waitForFunction(() => /Idle/.test(document.querySelector('.jp-Notebook-ExecutionIndicator')?.dataset.status || document.body.innerHTML.match(/data-status="idle"/) && 'Idle'), null, { timeout: 40000 }).catch(() => {});
    await pg.addStyleTag({ content: ':root{--jp-code-font-size:18px!important;--jp-ui-font-size1:14px}.cm-editor{font-size:18px!important}.jp-Notebook-footer,.jp-cell-toolbar{display:none!important}.jp-RenderedHTMLCommon table{font-size:14.5px!important}.jp-OutputArea-output pre{font-size:16px!important}.jp-Notebook{scroll-behavior:auto!important}' });
    const last = () => pg.locator('.jp-Notebook .jp-CodeCell').last(), idle = async () => { await wait(250); await pg.waitForFunction(() => ![...document.querySelectorAll('.jp-InputPrompt')].some(e => e.textContent.includes('*')), null, { timeout: 30000 }); await wait(450); };
    const down = () => pg.evaluate(() => { const v = document.querySelector('.jp-WindowedPanel-outer') || document.querySelector('.jp-Notebook'); const c = [...document.querySelectorAll('.jp-Notebook .jp-CodeCell')].pop().getBoundingClientRect(), b = v.getBoundingClientRect().bottom; v.scrollTop += c.bottom - b + 24; });
    const shot = async (b, s) => { if (mute) return; const img = `${d.key}-${String(++n).padStart(3, '0')}.jpg`; await pg.screenshot({ path: `${out}/screens/${img}`, type: 'jpeg', quality: 90 }); frames.push({ b, s: +s.toFixed(3), img }); };
    const point = async (b, l, x = .5) => { const r = await l.boundingBox(); if (r) points.push([b, Math.round((r.x + Math.min(r.width * x, 420)) * Z), Math.round((r.y + r.height / 2) * Z)]); };
    const go = async () => { await pg.keyboard.press('Shift+Enter'); await idle(); await down(); await wait(150); };
    for (const _ of d.before || []) { await pg.locator('.jp-CodeCell').nth((d.before || []).indexOf(_)).locator('.cm-content').click(); await pg.keyboard.press('Shift+Enter'); await idle(); }
    const acts = { async new(b, t) { await last().locator('.cm-content').click(); await down(); await point(b, last(), .3); let s = .1; const step = t.length < 60 ? .075 : t.length < 200 ? .05 : .035; for (const ch of t) { await pg.keyboard.press(ch === '\n' ? 'Enter' : ch === ' ' ? 'Space' : ch).catch(() => pg.keyboard.insertText(ch)); if (ch === '\n') { await pg.keyboard.press('Shift+Home'); await pg.keyboard.press('Delete'); await down(); } await shot(b, s); s += step; } },
      async put(b, t) { await last().locator('.cm-content').click(); await pg.keyboard.insertText(t); await wait(200); await down(); await shot(b, .3); },
      async run(b) { await go(); await shot(b, .5); }, 
      async edit(b, [t]) { const c = pg.locator('.jp-Notebook .jp-CodeCell').nth(-2); await c.locator('.cm-content').click(); await point(b, c, .3); await pg.keyboard.press('Control+a'); await pg.keyboard.insertText(t); await wait(200); await shot(b, .4); await go(); await shot(b, 1.6); },
      async at(b, w) { await point(b, pg.getByText(w).last()); }, async up(b, y) { await pg.evaluate(y => { (document.querySelector('.jp-WindowedPanel-outer') || document.querySelector('.jp-Notebook')).scrollTop -= y; }, y); await wait(150); await shot(b, .5); } };
    await last().locator('.cm-content').click(); await down();
    for (const [b, op, a] of d.acts.filter(a => a[0] < 0)) await acts[op](b, a);
    points.length = 0; mute = false; await shot(0, 0); for (const [b, op, a] of d.acts.filter(a => a[0] >= 0)) await acts[op](b, a);
    writeFileSync(`${out}/screens/${d.key}.json`, JSON.stringify({ frames, points })); console.log(d.key); await pg.close();
  }
} finally { await br?.close(); srv.kill('SIGTERM'); await wait(500); }
