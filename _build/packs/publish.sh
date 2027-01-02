#!/bin/bash
# Makes the 50 sample report packs and puts their files on the site. Then run: node _build/build.mjs
# Needs python3 with openpyxl and Pillow, LibreOffice and Playwright. Add pack names to make only those.
set -euo pipefail
cd "$(dirname "$0")"; root=$(cd ../.. && pwd)
python3 make.py "$@" || { echo "Stopped: correct the packs named above first"; exit 1; }
mkdir -p "$root/downloads/packs" "$root/assets/img/packs"
python3 - "$root" "$@" <<'P'
import json, shutil, sys, glob, importlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image
sys.path.insert(0, '.'); root = Path(sys.argv[1]); only = sys.argv[2:]; src = Path('/tmp/packs')
for f in sorted(glob.glob('packs_*.py')): importlib.import_module(f[:-3])
from lib import PACKS
def pictures(s):
    d = root / 'assets/img/packs' / s; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); fs = sorted((src / 'png' / s).glob('*.png'))
    for i, f in enumerate(fs):
        im = Image.open(f).convert('RGB'); im.resize((1600, 900), Image.LANCZOS).save(d / f'{i + 1}.webp', quality=84, method=5)
        if i == 1: im.resize((720, 405), Image.LANCZOS).save(d / 'small.webp', quality=82, method=5)
    return s, len(fs)
todo = [m for m in PACKS if not only or m['slug'] in only]
with ProcessPoolExecutor(4) as ex: made = dict(ex.map(pictures, [m['slug'] for m in todo]))
old = {p['slug']: p for p in json.loads(Path('packs.json').read_text())} if Path('packs.json').exists() else {}
for m in todo:
    s = m['slug']; t = json.loads((src / 'html' / f'{s}.json').read_text()); assert len(t) == made[s], s
    for k in ('pdf', 'xlsx'): shutil.copy(src / ('pdf' if k == 'pdf' else 'x') / f'{s}.{k}', root / 'downloads/packs' / f'marginova-{s}.{k}')
    old[s] = {**{k: m[k] for k in ('slug', 'name', 'group', 'company', 'sector', 'period', 'unit', 'question', 'line')}, 'pages': t}
Path('packs.json').write_text(json.dumps([old[m['slug']] for m in PACKS], ensure_ascii=False, indent=1) + '\n')
print(len(todo), 'packs on the site,', sum(made.values()), 'pages')
P
python3 web.py
