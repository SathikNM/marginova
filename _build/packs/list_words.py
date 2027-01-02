"""Lists the words of each page with their Python source, to decide what stays true for other numbers.  python3 list_words.py packs_01_cash.py"""
import ast, sys
for f in sys.argv[1:]:
    src = open(f).read(); t = ast.parse(src)
    for fn in t.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.decorator_list): continue
        print('\n###', fn.decorator_list[0].args[0].value); seen = False
        for st in fn.body:
            if isinstance(st, ast.Expr) and isinstance(st.value, ast.Yield): seen = True; continue
            if not seen: continue
            if not (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and getattr(st.value.func, 'attr', '') == 'page'): print('  ', ast.get_source_segment(src, st)[:700]); continue
            c = st.value; print('P', c.args[0].value, '|', ast.get_source_segment(src, c.args[1]))
            if len(c.args) > 3: print('  NOTE', ast.get_source_segment(src, c.args[3]))
            def walk(n):
                if isinstance(n, ast.Call):
                    k = getattr(n.func, 'id', getattr(n.func, 'attr', ''))
                    if k in ('tiles', 'box', 'ask', 'decisions', 'words', 'steps', 'rowsof', 'line', 'cols', 'bars', 'waterfall', 'gantt', 'scatter', 'seg', 'funnel', 'dumb', 'meter', 'tornado', 'riskmap', 'sub', 'table', 'st'): print('  ', ast.get_source_segment(src, n)[:1500]); return
                for q in ast.iter_child_nodes(n): walk(q)
            walk(c.args[2])
