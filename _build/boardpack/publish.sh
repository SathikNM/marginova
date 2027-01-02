#!/bin/bash
# Makes the PDF, the Excel file and the page pictures of the sample board pack.
set -euo pipefail
cd "$(dirname "$0")"; root=$(cd ../.. && pwd); tmp=$(mktemp -d)
python3 workbook.py
python3 pack.py "$root/assets/" > "$tmp/pack.html" 2>/dev/null
mkdir "$tmp/s"; node print.cjs "$tmp/pack.html" "$root/downloads/marginova-board-pack.pdf" "$tmp/s"
mkdir -p "$root/assets/img/board-pack"
python3 - "$tmp" "$root/assets/img/board-pack" <<'P'
import html, json, re, sys
from pathlib import Path
from PIL import Image
t, out = Path(sys.argv[1]), Path(sys.argv[2]); n = 0
for f in sorted((t / 's').glob('p*.png'), key=lambda f: int(f.stem[1:])): Image.open(f).convert('RGB').resize((1600, 900), Image.LANCZOS).save(out / f'{f.stem[1:]}.webp', quality=86, method=6); n += 1
h = [html.unescape(re.sub('<[^>]+>', '', x)) for x in re.findall('<h2>(.*?)</h2>', (t / 'pack.html').read_text())]
pages = ['Cover, Tarnwick Medical Supplies'] + h + ['How to get a pack like this']; assert len(pages) == n
Path('pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=0) + '\n')
P
