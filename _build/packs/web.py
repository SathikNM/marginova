"""Writes the packs as JavaScript into assets/js/packs: lib.js for all packs and one file for each pack.
  python3 web.py"""
import ast, glob, json, re
from pathlib import Path
from tojs import JS
here = Path(__file__).parent; out = here.parent.parent / 'assets/js/packs'; out.mkdir(exist_ok=True)
SKIP = {'pack', '_i', 'tw', 'title', 'live', 'note_'}
tree = ast.parse((here / 'lib.py').read_text()); sigs, funcs, body = {}, [], []
for b in tree.body:
    if isinstance(b, ast.FunctionDef): sigs[b.name] = [a.arg for a in b.args.args]
    if isinstance(b, ast.ClassDef):
        for f in b.body:
            if isinstance(f, ast.FunctionDef): sigs[f.name] = [a.arg for a in f.args.args][1:]
SAME = {'page', 'dt', 'ts'}
js = JS(sigs, lits=False); names = []
for b in tree.body:
    if isinstance(b, ast.Assign) and isinstance(b.targets[0], (ast.Name, ast.Tuple)):
        t = js.target(b.targets[0]); first = t.strip('[').split(',')[0]
        if first in ('BLUE', 'TEAL', 'CAT', 'MON', 'ICON', 'gap'): body.append(f'var {t}={js.expr(b.value)};'); names += t.strip('[]').split(',')
    if isinstance(b, ast.FunctionDef) and b.name not in SKIP:
        x = js.func(b, js.name(b.name)); body.append(x.replace('function ' + js.name(b.name), f'var {js.name(b.name)}=function', 1) + ';'); names.append(js.name(b.name))
kit = [n for n in names if n != 'MON'] + 'title live note_ $own own $tp $l $d $get $set $items $b $or $and $a $m $mod $in $i $s $min $max $min_ $max_ $sorted $sorted_ $sort $sum $next $any $all $len $abs $list $tuple $zip $enumerate $reversed $range $isn $int $float $round $f $t $str $join $index $count $replace $lstrip $starts $lower $split $push'.split()
rt = (here / 'runtime.js').read_text().replace('/*LIB*/', '\n'.join(body)).replace('/*KIT*/', ', '.join(kit) + ', get MON() { return MON; }')
(out / 'lib.js').write_text(rt)
n = 0
for f in sorted(here.glob('packs_*.py')):
    t = ast.parse(f.read_text()); env = []
    for b in t.body:
        if isinstance(b, ast.Assign): env.append(f'{js.target(b.targets[0])}={js.expr(b.value)}')
        if isinstance(b, ast.FunctionDef) and b.decorator_list:
            k = [ast.literal_eval(a) if not isinstance(a, ast.Name) else None for a in b.decorator_list[0].args]; m = dict(zip('slug name group company sector period unit question line art'.split(), k)); m['group'] = ast.literal_eval(next(z.value for z in t.body if isinstance(z, ast.Assign) and z.targets[0].id == 'G'))
            local = {z.name: [a.arg for a in z.args.args] for z in ast.walk(b) if isinstance(z, ast.FunctionDef)}
            code = JS({**sigs, **local}).func(b, 'pack'); used = [w for w in kit if re.search(r'(?<![\w$.])' + re.escape(w) + r'(?![\w$])', code)]
            env2 = ''.join('var ' + e + ';' for e in env if re.search(r'(?<![\w$.])' + re.escape(e.split('=')[0]) + r'(?![\w$])', code))
            (out / (m['slug'] + '.js')).write_text('// Made by _build/packs/web.py. Do not edit.\n(function(){"use strict";const $K=PackKit(),{' + ','.join(used) + '}=$K;' + env2 + re.sub(r'(?<![\w$.])MON(?![\w$])', '$K.MON', code) + '\nPackDefs[' + json.dumps(m['slug']) + ']={meta:' + json.dumps(m, ensure_ascii=False) + ',fn:pack};})();\n'); n += 1
print(n, 'packs as JavaScript')
# the styles of the pages, for the report on the website
css = (here.parent / 'boardpack/pack.css').read_text() + (here / 'pack.css').read_text()
css = re.sub(r'@font-face\{[^}]*\}|@page\{[^}]*\}|(?m:^html\{[^}]*\})', '', css); css = re.sub(r'(?m)^body\{', '.doc{', css)
(out / 'pages.css').write_text('/* Made by _build/packs/web.py. Do not edit. */\n' + css.strip() + '\n')
