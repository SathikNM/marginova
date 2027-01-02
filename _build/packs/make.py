"""Makes the sample report packs: Excel file, PDF and page pictures.
  python3 make.py [slug ...]        needs openpyxl, LibreOffice, Pillow and Playwright (NODE_PATH=$(npm root -g))"""
import html, re, glob, importlib, json, os, subprocess, sys, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from openpyxl import load_workbook
import lib
from lib import *
here = Path(__file__).parent; root = here.parent.parent; A = f'{root}/assets/'
for f in sorted(here.glob('packs_*.py')): importlib.import_module(f.stem)
out = Path(os.environ.get('OUT', '/tmp/packs')); [(out / d).mkdir(parents=True, exist_ok=True) for d in ('x', 'pdf', 'html', 'calc', 'png')]
def excel(b, path):
    b.finish(path); prof = tempfile.mkdtemp(); raw = out / 'calc' / path.name
    subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{prof}', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', str(raw.parent), str(path)], check=True, capture_output=True, timeout=120); shutil.rmtree(prof, ignore_errors=True)
    wb = load_workbook(raw, data_only=True); err = [f'{s.title}!{c.coordinate} {c.value}' for s in wb for r in s.iter_rows() for c in r if isinstance(c.value, str) and (c.value.startswith('#') or c.value.startswith('Err:') or c.value == 'CHECK')]
    nof = [f'{s.title}!{c.coordinate}' for s in load_workbook(path) for r in s.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith('=') and wb[s.title][c.coordinate].value is None]
    return wb, err + nof
def cover(m, b):
    kind, k = m['art'][0], m['art'][1]; v = b[k]; v = [q for q in v if isinstance(q, (int, float))]; w, h = 600, 560; lo, hi = min(v + [0]), max(v); o = ''
    if kind == 'line':
        lo = min(v) - (max(v) - min(v)) * .35; X = lambda i: 20 + i * (w - 20) / (len(v) - 1); Y = lambda q: h - 60 - (q - lo) / (hi - lo) * 330; pt = ' L'.join(f'{X(i):.0f} {Y(q):.0f}' for i, q in enumerate(v)); j = m['art'][2] if len(m['art']) > 2 else v.index(min(v))
        o = f'<path d="M{pt} L{w} {h} L20 {h}Z" fill="#fff" opacity=".1"/>' + ''.join(f'<path d="M{X(i):.0f} {Y(q):.0f}V{h}" stroke="#A9BDEB" stroke-opacity=".3"/>' for i, q in enumerate(v)) + f'<path d="M{pt}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/><circle cx="{X(j):.0f}" cy="{Y(v[j]):.0f}" r="19" fill="#F0AE1B" stroke="#12398F" stroke-width="7"/>'
    else:
        v = v[:14]; st_ = (w - 20) / len(v); j = m['art'][2] if len(m['art']) > 2 else v.index(max(v)); z = h if lo >= 0 else h - 60 - (0 - lo) / (hi - lo) * 300
        for i, q in enumerate(v): H = max(abs(q) / (hi - lo if lo < 0 else hi) * (300 if lo < 0 else 430), 6); o += f'<rect x="{20 + i * st_:.0f}" y="{z - H if q >= 0 else z:.0f}" width="{st_ * .74:.0f}" height="{H + (0 if lo < 0 else 9):.0f}" rx="6" fill="{"#F0AE1B" if i == j else "#fff" if i % 2 == 0 else "#A9BDEB"}"/>'
    return f'''<section class="cover"><img src="{A}img/logo-slogan-on-blue.svg" alt="Marginova. Light up your margins."><div class="tx"><p class="smp">Sample report</p><h1>{m['name']}</h1><p class="qn">{m['question']}</p><p class="co">{m['company']}</p><p style="font-size:16px">{m['sector']}. {m['period']}</p></div><svg class="ca" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">{o}</svg><p class="lic">The company and every figure are made up. {m['unit']}.</p></section>'''
def page_html(m, b):
    parts = list(dict.fromkeys(q[0] for q in b.pages)); o = cover(m, b); short = m['company']
    for i, (pt, ti, body, note, c) in enumerate(b.pages):
        k = parts.index(pt); nav = ''.join(f'<a class="{"on" if j == k else "was" if j < k else ""}"><i>{j + 1}</i>{q}</a>' for j, q in enumerate(parts)); last = i == len(b.pages) - 1
        o += f'''<section id="p{i + 2}" class="{c}"><header><img src="{A}img/logo-name.svg" alt="Marginova"><nav>{nav}</nav></header><p class="q">{m['name']}</p><h2>{ti}</h2><main>{body}{f'<p class="note">{note}</p>' if note else ''}</main><footer><span>{'<b class="cta">Want this with your numbers? hello@marginovaai.com</b>' if last else ''}</span><span>{short}. Sample with made-up figures, {m['unit']}.</span><b>{i + 2}</b></footer></section>'''
    css = ((here.parent / 'boardpack/pack.css').read_text() + (here / 'pack.css').read_text()).replace('FONTS', A + 'fonts')
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{esc(m["name"])} sample | Marginova</title><style>{css}</style></head><body>{o}</body></html>'
def peek(b):
    r = lambda v: v if isinstance(v, str) else round(v, 3 if abs(v) < 10 else 0) if abs(v) < 10 else int(round(v))
    print('--', b.meta['slug']); print('; '.join(f'{k}={[r(q) for q in v] if isinstance(v, list) else r(v)}' for k in b.reg for v in [b[k]] if k != 'allok').replace(', ', ','))
def one(m):
    b = Book(m); g = m['fn'](b); next(g); f = out / 'x' / f'{m["slug"]}.xlsx'; wb, err = excel(b, f); b.load(wb)
    if os.environ.get('PEEK'): peek(b)
    if err: return m, b, ['EXCEL ' + e for e in err[:12]]
    try: next(g)
    except StopIteration: pass
    (out / 'html' / f'{m["slug"]}.html').write_text(page_html(m, b)); (out / 'html' / f'{m["slug"]}.json').write_text(json.dumps([m['name'] + ', cover'] + [html.unescape(re.sub('<[^>]+>', '', q[1])) for q in b.pages])); return m, b, []
if __name__ == '__main__':
    pick = [m for m in PACKS if not sys.argv[1:] or m['slug'] in sys.argv[1:]]
    import traceback
    def safe(m):
        try: return one(m)
        except Exception: return m, None, [traceback.format_exc(limit=-3)]
    with ThreadPoolExecutor(4) as ex: done = list(ex.map(safe, pick))
    jobs = []
    for m, b, err in done:
        if err: print('\n'.join(f'{m["slug"]}: {e}' for e in err))
        else: s = m['slug']; jobs.append(dict(slug=s, html=f'{out}/html/{s}.html', pdf=f'{out}/pdf/{s}.pdf', shots=f'{out}/png/{s}'))
    for j in jobs: shutil.rmtree(j['shots'], ignore_errors=True)
    Path(out / 'job.json').write_text(json.dumps(jobs)); r = subprocess.run(['node', str(here / 'print.cjs'), str(out / 'job.json')], env={**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()})
    print(len(jobs), 'packs made of', len(pick), 'pages', sum(len(b.pages) + 1 for _, b, e in done if not e)); sys.exit(r.returncode or any(e for *_, e in done))
