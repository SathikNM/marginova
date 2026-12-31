"""Builds the two Excel files of every practice project in p1.py to p6.py, checks them and writes made.json for the web pages.
Run: python3 _build/projects/make.py [id ...]   (needs openpyxl and LibreOffice). Then run node _build/build.mjs.
Each key figure is worked out twice: by the formulas in the file and by separate Python in expect(). The run stops if they differ."""
import json, tempfile, shutil, subprocess, warnings
from concurrent.futures import ThreadPoolExecutor
from openpyxl import load_workbook
from lib import *
import p1, p2, p3, p4, p5, p6
OUT = HERE.parent.parent / 'downloads/projects'; only = sys.argv[1:]
warnings.filterwarnings('ignore')
def calc(books, to):  # LibreOffice works out and stores the values
    def one(part):
        t = tempfile.mkdtemp(); fs = []
        for n, b in part: b.save(f'{t}/{n}'); fs.append(f'{t}/{n}')
        if fs: subprocess.run(['soffice', f'-env:UserInstallation=file://{t}/u', '--headless', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', str(to), *fs], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(t)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, [books[i::4] for i in range(4)]))
todo_ = [p for p in ALL if not only or p.id in only]; assert len({p.id for p in ALL}) == len(ALL)
tmp = Path(tempfile.mkdtemp()); calc([(p.id + '.xlsx', build(p, True)) for p in todo_], tmp)
bad, books = [], []
for p in todo_:
    wb = load_workbook(tmp / f'{p.id}.xlsx', data_only=True); get = lambda t, c: wb[t][c].value
    for w in wb:
        for row in w.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith(('#', 'Err:')): bad.append(f'{p.id} {w.title}!{c.coordinate} shows {c.value}')
    if any(b.startswith(p.id + ' ') for b in bad): continue
    if len(p.want) < 2: bad.append(f'{p.id} needs two or more expected figures')
    for (t, c), v in p.want.items():
        g = get(t, c)
        if g is None or isinstance(g, str) != isinstance(v, str) or isinstance(v, str) and g != v or not isinstance(v, str) and abs(g - v) > max(1e-6 * abs(v), 5e-4): bad.append(f'{p.id} {t}!{c}: file {g}, Python {v}')
    try: p.found = texts(p, get)
    except Exception as e: bad.append(f'{p.id} text: {e!r}'); continue
    q, cell, tol = p.k['ask']; t, c = cell.split('!') if '!' in cell else ('Working', cell); v = get(t, c); p.ask = [q, round(v * 100, 2) if tol == '%' else round(v, 2), .11 if tol == '%' else tol]
    p.names = [n for i in (0, 1) for n in [f"{p.id}-{'completed' if i else 'working'}.xlsx"]]
    books += [(p.names[0], build(p, False)), (p.names[1], build(p, True, p.found))]
    if only: print('\n' + p.id, *p.found, p.ask, sep='\n  ')
if bad: sys.exit('\n'.join(bad))
calc(books, OUT)
f = HERE / 'made.json'; made = json.loads(f.read_text()) if only and f.exists() else {}
for p in todo_: made[p.id] = dict(check=p.found, ask=p.ask, files=p.names, **{k: p.k[k] for k in ('name', 'cat', 'level', 'co', 'brief', 'make', 'steps', 'traps', 'skills', 'learn', 'pic')})
f.write_text(json.dumps({p.id: made[p.id] for p in ALL if p.id in made}, ensure_ascii=False, indent=1) + '\n'); shutil.rmtree(tmp)
print(f'{len(todo_)} projects, {len(books)} files, {sum(len(p.want) for p in todo_)} figures checked twice')
