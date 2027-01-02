"""Changes numbers and names of every pack, works the workbook out with LibreOffice and compares each cell with the browser's engine.
  python3 test_changed.py [rounds]"""
import json, subprocess, sys, shutil, random
from pathlib import Path
from openpyxl import load_workbook
here = Path(__file__).parent; o = Path('/tmp/packs/chg'); shutil.rmtree(o, ignore_errors=True); (o / 'calc').mkdir(parents=True)
subprocess.run(['node', here / 'test_changed.cjs', 'make'], check=True)
U = json.loads((o / 'users.json').read_text())
for k, u in U.items():
    w = load_workbook(f'/tmp/packs/x/{k.split("~")[0]}.xlsx')
    for part in 'vn':
        for a, v in u[part].items(): s, c = a.split('!'); w[s][c] = v
    w.save(o / f'{k}.xlsx')
fs = sorted(o.glob('*.xlsx')); n = 4
ps = [subprocess.Popen(['soffice', f'-env:UserInstallation=file:///tmp/lo{i}', '--headless', '--convert-to', 'xlsx', '--outdir', str(o / 'calc')] + [str(f) for f in fs[i::n]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(n)]
[p.wait() for p in ps]; R = {}
for f in fs:
    b = load_workbook(o / 'calc' / f.name, data_only=True); R[f.stem] = {w.title: {c.coordinate: c.value for r in w.iter_rows() for c in r if c.value is not None} for w in b}
(o / 'calc.json').write_text(json.dumps(R, default=str)); sys.exit(subprocess.run(['node', here / 'test_changed.cjs', 'compare']).returncode)
