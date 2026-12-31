# Fits one long reading of a lesson to its slides: python match.py KEY LESSON SCRIPT.json AUDIO.wav OUT, LESSON being 1 or 1,2,3. Writes N.wav and N.json (timings and English captions).
# The reading is made on Sarvam's page from the text that "python match.py KEY LESSON" prints. Every group of lines is found by its pauses and its length.
import json, os, re, sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from tanglish import script, tamil, num, ONES
from sarvam import pieces, sent
SR = 24000; size = lambda t: len(''.join(c for c in tamil(t) if c not in ' .,?!்')) + 3 * t.count(',') + 6
def pauses(x):
    h = SR // 100; r = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = r < np.percentile(r, 90) * .04; o = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= 8 and i and j < len(q): o.append((i / 100, j / 100))
        i = max(j, i + 1)
    return o
def cut(t0, t1, P, sizes, like):   # the cheapest way to split t0..t1 into parts as long as sizes say, at pauses, long pauses first
    P = [p for p in P if t0 < p[0] and p[1] < t1]; S = [(t0, t0)] + P + [(t1, t1)]; n = len(sizes); rate = (t1 - t0 - sum(sorted((b - a for a, b in P))[-(n - 1):] if n > 1 else [0])) / sum(sizes); best = {0: (0, [])}
    for k, z in enumerate(sizes):
        new = {}
        for i, (c, w) in best.items():
            for j in range(i + 1, len(S)):
                if S[j][0] - S[i][1] > 3 * z * rate + 4 and j < len(S) - 1: break
                if (j == len(S) - 1) != (k == n - 1): continue
                d = S[j][0] - S[i][1]; e = z * rate; v = c + ((d - e) / (.12 * e + .25)) ** 2 - ((like[k] if isinstance(like, list) else like) * min(S[j][1] - S[j][0], .9) if k < n - 1 else 0)
                if j not in new or v < new[j][0]: new[j] = (v, w + [(S[i][1], S[j][0])])
        best = new
    return best[len(S) - 1][1]
# Words Sarvam's voice spells out letter by letter or misreads when they are in English letters, written the way they sound.
SOUND = [(r'\bCOUNTIFS\b', 'கவுண்ட் இஃப்ஸ்'), (r'\bBudgeting That Works\b', 'பட்ஜெட்டிங் தட் வொர்க்ஸ்'), (r'\bEBITDA-ஐ', 'எபிட்டாவை'), (r'\bEBITDA-ஆ\b', 'எபிட்டாவா'), (r'\bEBITDA\b', 'எபிட்டா'), (r'\bEBIT\b', 'எபிட்'), (r'\bWORKDAY\b', 'வொர்க்டே'), (r'\bEDATE\b', 'ஈடேட்'), (r'\bTRIM\b', 'ட்ரிம்'), (r'\bSUMIFS\b', 'சம் இஃப்ஸ்'), (r'\bWACC\b', 'வாக்'), (r'\byear-க்கான', 'இயருக்கான'), (r'\byear-ஐ', 'இயரை'), (r'\byear-உம்', 'இயரும்'), (r'\byear-க்கு', 'இயருக்கு'), (r'\byear-ஓட', 'இயரோட'), (r'\byear-ல', 'இயர்ல'), (r'\bLive\b', 'லைவ்'), (r'\bSUMPRODUCT\b', 'சம் ப்ராடக்ட்'), (r'\b(LEFT|VALUE|FILTER|INDEX|MATCH|IF|MAX|MIN|RANK|ABS|SUMPRODUCT|CORREL)\b', lambda m: m[0].lower())]
def words(t):   # numbers as English words, so the voice never says them in Tamil
    for a, b in SOUND: t = re.sub(a, b, t)
    def one(m):
        a, _, b = m.group().replace(',', '').partition('.'); return ' '.join(num(int(a)) + (['point'] + [ONES[int(c)] for c in b] if b else []))
    t = re.sub(r'\b([A-Z])(\d)', r'\1 \2', t)
    return re.sub(r'\bhundred (one|two|three|four|five|six|seven|eight|nine)\b', r'hundred and \1', re.sub(r'\d[\d,]*\.?\d+|\d', one, t))
def fit(x, B, E, L, P, T, out, n):   # writes one lesson: T holds the start and end of each group in x
    ends = np.cumsum([len(s) for s in L]) - 1; parts = [np.zeros(SR // 2, 'float32')]; t = .5; flat = []; caps = []
    for k, ((a, z), b, e) in enumerate(zip(T, B, E, strict=True)):
        lo = max(0, a - .05); y = x[int(lo * SR):int((z + .08) * SR)].copy(); f = SR // 100; y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); d = len(y) / SR
        es, ss = sent(e), sent(b); at = [s - lo for s, _ in cut(a, z, P, [size(s) for s in ss], 3)] if len(es) == len(ss) and len([p for p in P if a < p[0] and p[1] < z]) >= len(ss) - 1 else None
        if not at: es, at = [e], [0]
        for c, s, u in zip(es, at, at[1:] + [d]):
            ps = pieces(c); m = sum(map(len, ps)); p = 0
            for q in ps: caps.append([round(t + s + (u - s) * p / m, 2), q]); p += len(q)
        gap = np.zeros(int(SR * (.6 if k in ends else .35)), 'float32'); parts += [y, gap]; flat.append([round(t, 3), round(d, 3)]); t += (len(y) + len(gap)) / SR
    y = np.concatenate(parts + [np.zeros(int(.4 * SR), 'float32')]); y *= .89 / np.abs(y).max(); sf.write(f'{out}/{n}.wav', y, SR); it = iter(flat)
    json.dump({'total': len(y) / SR, 'times': [[next(it) for _ in s] for s in L], 'caps': caps, 'lang': 'ta'}, open(f'{out}/{n}.json', 'w')); print(n, round(len(y) / SR), 's')
if __name__ == '__main__':
    key, ns = sys.argv[1], [int(n) for n in sys.argv[2].split(',')]; S = script(key)
    for n in ns: S[n][0][0] = 'Welcome to Marginova. ' + S[n][0][0]
    if len(sys.argv) < 4: print('\n\n'.join(words(b) for n in ns for s in S[n] for b in s)); sys.exit()
    en = {l['id']: l['slides'] for l in json.load(open(sys.argv[3]))}
    for n in ns: en[n][0][0] = 'Welcome to Marginova. ' + en[n][0][0]
    x, sr = sf.read(sys.argv[4], dtype='float32'); g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g).astype('float32'); i = np.flatnonzero(np.abs(x) > .01); x = x[max(0, i[0] - 500):i[-1] + 1500]
    P = pauses(x); B = [[b for s in S[n] for b in s] for n in ns]; i = 0
    G = [sent(b) for l in B for b in l]; U = [u for g in G for u in g]; W = [w for g in G for w in [5] * (len(g) - 1) + [8]]   # cut into sentences first, a paragraph end prefers a longer pause
    C = cut(0, len(x) / SR, P, [size(u) for u in U], W); T = []
    for g in G: T.append((C[i][0], C[i + len(g) - 1][1])); i += len(g)
    i = 0
    for n, b in zip(ns, B): fit(x, b, [e for s in en[n] for e in s], S[n], P, T[i:i + len(b)], sys.argv[5], n); i += len(b)
