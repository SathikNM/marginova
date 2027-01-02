#!/bin/bash
# recheck.sh: makes the Python pages again without pictures, then compares them with the JavaScript
cd "$(dirname "$0")" && python3 - "$@" <<'P' && python3 web.py && node test_sample.cjs
import sys, json, traceback; pick = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '.')
from concurrent.futures import ThreadPoolExecutor
import make; from lib import PACKS; from openpyxl import load_workbook
def f(m):
    try:
        e = make.one(m)[2]; s = m['slug']; a = load_workbook(make.out / 'x' / f'{s}.xlsx'); b = load_workbook(make.out / 'calc' / f'{s}.xlsx', data_only=True)
        return s, e, {w.title: {c.coordinate: [c.value, b[w.title][c.coordinate].value] for r in w.iter_rows() for c in r if c.value is not None} for w in a}
    except Exception: return m['slug'], [traceback.format_exc(limit=-3)], {}
with ThreadPoolExecutor(4) as x: res = list(x.map(f, [m for m in PACKS if not pick or m['slug'] in pick]))
p = make.out / 'cells.json'; old = json.loads(p.read_text()) if p.exists() else {}
for s, e, c in res:
    if e: print(s, e)
    old[s] = c
p.write_text(json.dumps(old, default=str))
P
