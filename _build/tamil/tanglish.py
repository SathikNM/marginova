# Turns a Tamil script with English words in it ("revenue-ஐ பாருங்க", "127") into Tamil letters the voice can read.
# words.json holds how each English word is said. A missing word stops the run and is listed, so nothing is guessed.
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(f'{HERE}/words.json', encoding='utf-8'))
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '- - twenty thirty forty fifty sixty seventy eighty ninety'.split()
SIGN = dict(zip('ஆஇஈஉஊஎஏஐஒஓ', 'ாிீுூெேைொோ')); PULLI = '்'
def num(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: h, r = divmod(n, 100); return [ONES[h]] + (['hundred'] if r < 10 else []) + (num(r) if r else [])
    for size, name in ((10**9, 'billion'), (10**6, 'million'), (1000, 'thousand')):
        if n >= size: h, r = divmod(n, size); return num(h) + [name] + (num(r) if r else [])
def join(w, s):
    if s[0] in SIGN or s[0] == 'அ':
        if w.endswith(PULLI):
            c = w[-2]; w = w[:-1]
            if c in 'டபக' and s[0] != 'அ': w += PULLI + c
            return w + SIGN.get(s[0], '') + s[1:]
        g = 'ய' if w[-1] in 'ிீெேைஇஈஎஏஐ' else 'வ'
        return w + g + SIGN.get(s[0], '') + s[1:]
    if s.startswith('க்கு') and w.endswith(PULLI): return w[:-1] + 'ுக்கு' + s[4:]
    return w + s
def tamil(t, missing=None):
    def one(m):
        w, s = m.group(1), m.group(2)
        if re.match(r'\d', w):
            a, _, b = w.replace(',', '').partition('.'); ws = num(int(a)) + (['point'] + [ONES[int(x)] for x in b] if b else [])
        else: ws = [w.lower()]
        o = []
        for x in ws:
            if x not in W:
                if missing is None: raise KeyError(x)
                missing.add(x); o.append('?')
            else: o.append(W[x])
        if s: o[-1] = join(o[-1], s[1:])
        return ' '.join(o)
    return re.sub(r"(\d[\d,]*\.?\d+|\d|[A-Za-z][A-Za-z'&]*)(-[\u0b80-\u0bff]+)?", one, t.replace('’', "'"))
def script(key):
    L = {}; cur = None
    for x in open(f'{HERE}/{key}.txt', encoding='utf-8').read().split('\n'):
        x = x.strip()
        if x.startswith('## '): cur = L.setdefault(int(x[3:]), [])
        elif x.startswith('#'): cur.append([])
        elif x.startswith('- '): cur[-1].append(x[2:].strip())
        elif x: raise SystemExit(f'{key}: bad line {x!r}')
    return L
if __name__ == '__main__':   # python3 tanglish.py KEY script.json : checks the script against the English one
    import sys
    key, en = sys.argv[1], json.load(open(sys.argv[2])); L = script(key); miss = set()
    for l in en:
        if l['id'] not in L: print('no lesson', l['id']); continue
        a, b = [len(s) for s in l['slides']], [len(s) for s in L[l['id']]]
        if a != b: print('lesson', l['id'], 'groups differ: English', a, 'Tamil', b)
        for s in L[l['id']]:
            for t in s: tamil(t, miss)
    print('words to add:', ' '.join(sorted(miss)))
