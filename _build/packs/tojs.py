"""Turns the Python of the packs into JavaScript, so a pack works in the visitor's browser exactly as it does here.
It knows only the Python that lib.py and packs_*.py use, and it stops when it meets something else.
The words of a pack: title(sample, other) has a second title for other numbers. live(words) stays true for any numbers.
Words in boxes, lists and decisions without live() belong to the sample. They turn grey when the numbers change."""
import ast, json
OPS = {ast.Sub: '-', ast.Div: '/', ast.Mod: '%'}
CMP = {ast.Lt: '<', ast.Gt: '>', ast.LtE: '<=', ast.GtE: '>=', ast.Eq: '===', ast.NotEq: '!=='}
RES = set('var let const new in of function class this default delete do else enum export extends case catch break with void typeof try throw switch super static null true false yield await'.split())
q = lambda s: json.dumps(s, ensure_ascii=False)
class JS:
    def __init__(s, sigs, lits=True): s.sigs, s.lits = sigs, lits; s.scopes = []
    def name(s, n): return n + '_' if n in RES else n
    def expr(s, e):
        f = getattr(s, 'e_' + type(e).__name__, None)
        if not f: raise SyntaxError(f'line {e.lineno}: no JavaScript for {type(e).__name__}: {ast.unparse(e)[:90]}')
        return f(e)
    def many(s, a): return ','.join(('...$l(' + s.expr(z.value) + ')') if isinstance(z, ast.Starred) else s.expr(z) for z in a)
    def e_Constant(s, e): return 'null' if e.value is None else str(e.value).lower() if isinstance(e.value, bool) else q(e.value) if isinstance(e.value, str) else repr(e.value)
    def e_Name(s, e): return s.name(e.id)
    def e_List(s, e): return '[' + s.many(e.elts) + ']'
    e_Set = e_List
    def e_Tuple(s, e):
        z = e.elts[1] if len(e.elts) == 2 else None; z = z.values[0] if isinstance(z, ast.JoinedStr) and z.values else z
        return ('$tp' if isinstance(z, ast.Constant) and isinstance(z.value, str) and z.value[:1] == '=' else '') + ('([' if isinstance(z, ast.Constant) and isinstance(z.value, str) and z.value[:1] == '=' else '[') + s.many(e.elts) + ('])' if isinstance(z, ast.Constant) and isinstance(z.value, str) and z.value[:1] == '=' else ']')
    def e_Dict(s, e): return '$d([' + ','.join(f'[{s.expr(k)},{s.expr(v)}]' for k, v in zip(e.keys, e.values)) + '])'
    def e_BinOp(s, e):
        a, b, o = s.expr(e.left), s.expr(e.right), type(e.op)
        if o is ast.Add: return f'({a}+{b})' if any(isinstance(z, (ast.JoinedStr,)) or isinstance(z, ast.Constant) and isinstance(z.value, (str, int, float)) for z in (e.left, e.right)) else f'$a({a},{b})'
        if o is ast.Mult: return f'$m({a},{b})'
        if o is ast.Pow: return f'(({a})**({b}))'
        if o is ast.FloorDiv: return f'Math.floor({a}/({b}))'
        if o is ast.Mod: return f'$mod({a},{b})'
        return f'({a}{OPS[o]}({b}))'
    def e_UnaryOp(s, e): return f'(-{s.expr(e.operand)})' if isinstance(e.op, ast.USub) else f'!{s.test(e.operand)}'
    def test(s, e):
        if isinstance(e, ast.Compare): return s.expr(e)
        if isinstance(e, ast.BoolOp): return '(' + ('&&' if isinstance(e.op, ast.And) else '||').join(s.test(z) for z in e.values) + ')'
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not): return '!' + s.test(e.operand)
        return f'$b({s.expr(e)})'
    def e_BoolOp(s, e):
        o = s.expr(e.values[-1])
        for z in reversed(e.values[:-1]): o = f'${"and" if isinstance(e.op, ast.And) else "or"}({s.expr(z)},()=>{o})'
        return o
    def e_Compare(s, e):
        o, l = [], e.left
        for op, r in zip(e.ops, e.comparators):
            a, b = s.expr(l), s.expr(r)
            o.append(f'({a}=={b})' if isinstance(op, ast.Is) else f'({a}!={b})' if isinstance(op, ast.IsNot) else f'$in({a},{b})' if isinstance(op, ast.In) else f'!$in({a},{b})' if isinstance(op, ast.NotIn) else f'({a}{CMP[type(op)]}{b})'); l = r
        return o[0] if len(o) == 1 else '(' + '&&'.join(o) + ')'
    def e_IfExp(s, e): return f'({s.test(e.test)}?{s.expr(e.body)}:{s.expr(e.orelse)})'
    def e_Attribute(s, e): return f'{s.expr(e.value)}.{s.name(e.attr)}'
    def e_Subscript(s, e):
        o = s.expr(e.value)
        if isinstance(e.slice, ast.Slice): z = e.slice; return f'$s({o},{s.expr(z.lower) if z.lower else "null"},{s.expr(z.upper) if z.upper else "null"}{"," + s.expr(z.step) if z.step else ""})'
        return f'$i({o},{s.expr(e.slice)})'
    def e_Starred(s, e): return '...$l(' + s.expr(e.value) + ')'
    def e_JoinedStr(s, e):
        o = []
        for v in e.values:
            if isinstance(v, ast.Constant): o.append(q(v.value))
            elif v.format_spec: o.append(f'$f({s.expr(v.value)},{s.expr(v.format_spec)})')
            else: o.append(f'$t({s.expr(v.value)})')
        if not o: return '""'
        return '(' + '+'.join((['""'] if o[0][0] == '$' else []) + o) + ')'
    def args(s, a):
        ds = [s.expr(z) for z in a.defaults]; n0 = len(a.args) - len(ds); o = [s.name(z.arg) + (f'={ds[i - n0]}' if i >= n0 else '') for i, z in enumerate(a.args)]
        if a.vararg: o.append('...' + s.name(a.vararg.arg))
        return ','.join(o)
    def e_Lambda(s, e): return f'(({s.args(e.args)})=>{s.wrap(s.expr(e.body))})'
    def wrap(s, x): return f'({x})' if x[:1] == '{' else x
    def target(s, t):
        if isinstance(t, ast.Name): return s.name(t.id)
        if isinstance(t, ast.Starred): return '...' + s.target(t.value)
        return '[' + ','.join(s.target(z) for z in t.elts) + ']'
    def comp(s, gens, body, flat=False):
        g = gens[0]; t = s.target(g.target); src = f'$l({s.expr(g.iter)})'
        for c in g.ifs: src += f'.filter(({t})=>{s.test(c)})'
        return f'{src}.map(({t})=>{s.wrap(body)})' if len(gens) == 1 else f'{src}.flatMap(({t})=>{s.comp(gens[1:], body)})'
    def e_ListComp(s, e): return s.comp(e.generators, s.expr(e.elt))
    e_GeneratorExp = e_ListComp
    def e_DictComp(s, e): return '$d(' + s.comp(e.generators, f'[{s.expr(e.key)},{s.expr(e.value)}]') + ')'
    def e_Call(s, e):
        kw = {k.arg: k.value for k in e.keywords}
        if isinstance(e.func, ast.Name) and e.func.id == 'dict' and e.args: return f'$d({s.expr(e.args[0])})'
        if isinstance(e.func, ast.Name) and e.func.id == 'dict': return '$d([' + ','.join(f'[{q(k)},{s.expr(v)}]' for k, v in kw.items()) + '])'
        if isinstance(e.func, ast.Name) and e.func.id in ('min', 'max', 'sorted', 'sum', 'next', 'round', 'int', 'str', 'len', 'abs', 'any', 'all', 'list', 'zip', 'enumerate', 'range', 'isinstance', 'reversed', 'tuple', 'float'):
            f = e.func.id
            if f == 'isinstance': return f'$isn({s.expr(e.args[0])})' if 'str' not in ast.unparse(e.args[1]) else f'(typeof {s.expr(e.args[0])}==="string")'
            x = s.many(e.args)
            if kw: x = '{' + ','.join(f'{k}:{s.expr(v)}' for k, v in kw.items()) + '}' + (',' + x if x else ''); f += '_'
            return f'${f}({x})'
        a = [s.expr(z) if not isinstance(z, ast.Starred) else s.e_Starred(z) for z in e.args]; fn = e.func.attr if isinstance(e.func, ast.Attribute) else e.func.id if isinstance(e.func, ast.Name) else ''
        if s.lits: a = s.tag(fn, e, a)
        if kw:
            sig = s.sigs.get(fn)
            if not sig: raise SyntaxError(f'line {e.lineno}: names of arguments unknown: {ast.unparse(e)[:80]}')
            pos = {k: i for i, k in enumerate(sig)}
            for k, v in kw.items():
                while len(a) <= pos[k]: a.append('undefined')
                a[pos[k]] = s.fixed(k, s.expr(v), v) if s.lits else s.expr(v)
        if isinstance(e.func, ast.Attribute):
            o = s.expr(e.func.value)
            if isinstance(e.func.value, ast.Name) and e.func.value.id == 'math': return f'Math.{e.func.attr}({a[0]})'
            m = {'join': '$join', 'index': '$index', 'count': '$count', 'replace': '$replace', 'lstrip': '$lstrip', 'startswith': '$starts', 'lower': '$lower', 'split': '$split', 'append': '$push', 'get': '$get', 'sort': '$sort', 'items': '$items'}.get(fn)
            return f'{m}({",".join([o] + a)})' if m else f'{o}.{s.name(fn)}({",".join(a)})'
        return f'{s.expr(e.func)}({",".join(a)})'
    # ---------- words that belong to the sample ----------
    def fixed(s, k, x, v):
        """chart limits and marked points that were chosen for the sample numbers"""
        if k in ('hi', 'xr', 'yr', 'hl') or k == 'lo' and not (isinstance(v, ast.Constant) and v.value == 0): return f'$own({x})'
        return x
    def tag(s, fn, e, a):
        lit = lambda z: isinstance(z, ast.Constant)
        if fn == 'tiles':
            for i, z in enumerate(e.args):
                if isinstance(z, ast.Tuple) and len(z.elts) > 3:
                    c = [s.expr(w) for w in z.elts]
                    if lit(z.elts[3]) and z.elts[3].value: c[3] = f'$own({c[3]},"")'
                    a[i] = '[' + ','.join(c) + ']'
        if fn == 'page' and len(e.args) > 1 and not (isinstance(e.args[1], ast.Call) and getattr(e.args[1].func, 'id', '') in ('title', 'live')): a[1] = f'title({a[1]})'   # other numbers: the name of the page
        if fn == 'rowsof' and len(e.args) > 1 and isinstance(e.args[1], ast.List):
            cellof = lambda w, j: f'note_({s.expr(w)})' if j and lit(w) and w.value and w.value[:1] != '<' else s.expr(w)
            a[1] = '[' + ','.join('[' + ','.join(cellof(w, j) for j, w in enumerate(r.elts)) + ']' if isinstance(r, (ast.List, ast.Tuple)) else s.expr(r) for r in e.args[1].elts) + ']'
        if fn == 'words' and len(e.args) > 1:
            sure = lambda w: isinstance(w, ast.Call) and getattr(w.func, 'id', '') in ('n', 'sg', 'p', 'sp', 'str') or isinstance(w, ast.Subscript) and not isinstance(w.value, ast.Dict)
            row = lambda r: '[' + ','.join(f'live({s.expr(w)})' if sure(w) else s.expr(w) for w in r.elts) + ']' if isinstance(r, (ast.List, ast.Tuple)) else s.expr(r)
            z = e.args[1]
            if isinstance(z, ast.List): a[1] = '[' + ','.join(row(r) for r in z.elts) + ']'
            elif isinstance(z, ast.ListComp): a[1] = s.comp(z.generators, row(z.elt))
        return a
    # ---------- statements ----------
    def names(s, body):
        o = []
        def walk(n):
            if isinstance(n, (ast.Lambda, ast.ListComp, ast.GeneratorExp, ast.DictComp)): return
            if isinstance(n, ast.FunctionDef): return
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id not in o: o.append(n.id)
            for c in ast.iter_child_nodes(n): walk(c)
        for b in body: walk(b)
        return o
    def block(s, body): return ''.join(s.stmt(b) for b in body)
    def func(s, d, name=None):
        ps = [z.arg for z in d.args.args] + ([d.args.vararg.arg] if d.args.vararg else []); v = [s.name(z) for z in s.names(d.body) if z not in ps]; gen = any(isinstance(z, ast.Yield) for z in ast.walk(d))
        return f'function{"*" if gen else ""} {name or s.name(d.name)}({s.args(d.args)}){{{"let " + ",".join(v) + ";" if v else ""}{s.block(d.body)}}}'
    def stmt(s, b):
        t = type(b).__name__
        if t == 'FunctionDef': return s.func(b) + ';'
        if t == 'Return': return f'return {s.expr(b.value)};'
        if t == 'Assign':
            g = b.targets[0]; v = s.expr(b.value)
            if isinstance(g, ast.Subscript): return f'$set({s.expr(g.value)},{s.expr(g.slice)},{v});'
            if isinstance(g, ast.Attribute): return f'{s.expr(g)}={v};'
            return f'{s.target(g)}={v};' if len(b.targets) == 1 else ''.join(f'{s.target(z)}={v};' for z in b.targets)
        if t == 'AugAssign': x = s.expr(b.target); v = s.expr(b.value); return f'{x}=$a({x},{v});' if isinstance(b.op, ast.Add) else f'{x}=$m({x},{v});' if isinstance(b.op, ast.Mult) else f'{x}={x}{OPS[type(b.op)]}({v});'
        if t == 'Expr':
            if isinstance(b.value, ast.Yield): return 'yield;'
            if isinstance(b.value, ast.Constant): return ''
            return s.expr(b.value) + ';'
        if t == 'If': return f'if({s.test(b.test)}){{{s.block(b.body)}}}' + (f'else{{{s.block(b.orelse)}}}' if b.orelse else '')
        if t == 'For': return f'for({s.target(b.target)} of $l({s.expr(b.iter)})){{{s.block(b.body)}}}'
        if t == 'While': return f'while({s.test(b.test)}){{{s.block(b.body)}}}'
        if t in ('Pass', 'Import', 'ImportFrom', 'Assert'): return ''
        raise SyntaxError(f'line {b.lineno}: no JavaScript for {t}')
