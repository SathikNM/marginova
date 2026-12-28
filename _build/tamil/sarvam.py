# Reads KEY.txt with a Sarvam voice: python sarvam.py KEY SCRIPT.json OUT SPEAKER [lesson numbers]. Writes N.wav and N.json (timings and English captions).
# The key is added to each request outside this program (header api-subscription-key), so it is never written here.
import base64, hashlib, io, json, os, re, sys, time, urllib.error, urllib.request, numpy as np, soundfile as sf
from tanglish import script
SR = 24000; MODEL = os.environ.get('MODEL', 'bulbul:v3'); PACE = float(os.environ.get('PACE', 1))
sent = lambda t: [s.strip() for s in re.findall(r'.+?[.?!…]+[”"’]?(?=\s|$)|.+$', t)]
def pieces(t, wide=76):
    o = ['']
    for w in t.split():
        if o[-1] and len(o[-1]) + len(w) > wide: o.append(w)
        else: o[-1] = (o[-1] + ' ' + w).strip()
    return [p for p in o if p]
def say(text, who, box):   # each reading is kept, so a second run costs nothing
    body = json.dumps(dict(text=text, language_code='ta-IN', target_language_code='ta-IN', speaker=who, model=MODEL, pace=PACE, speech_sample_rate=SR, output_audio_codec='wav')).encode()
    f = f'{box}/{hashlib.md5(body).hexdigest()}.wav'
    for n in range(6):
        if os.path.exists(f): break
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://api.sarvam.ai/text-to-speech', body, {'Content-Type': 'application/json', 'api-subscription-key': 'set-by-network-secret'}), timeout=120)
            open(f, 'wb').write(base64.b64decode(json.load(r)['audios'][0]))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503): raise SystemExit(f'{e.code} {e.read().decode()[:300]}')
            time.sleep(5 * (n + 1))
    x, sr = sf.read(f, dtype='float32'); assert sr == SR; x = x if x.ndim == 1 else x.mean(1)
    i = np.flatnonzero(np.abs(x) > .006); return x[max(0, i[0] - 700):i[-1] + 1800]
def starts(x, n):   # where the n sentences of one reading begin: after its longest pauses
    h = SR // 100; r = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = r < np.percentile(r, 90) * .05; runs = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j > i and i and j < len(q): runs.append((j - i, j / 100))
        i = max(j, i + 1)
    return [0] + sorted(t for _, t in sorted(runs)[::-1][:n - 1]) if len(runs) >= n - 1 else None
if __name__ == '__main__':
    key, en, out, who = sys.argv[1:5]; L = script(key); box = f'{out}/said'; os.makedirs(box, exist_ok=True)
    for l in json.load(open(en)):
        if l['id'] not in L or (sys.argv[5:] and str(l['id']) not in sys.argv[5:]): continue
        parts = [np.zeros(SR // 2, 'float32')]; t = .5; times = []; caps = []; used = 0
        for si, (slide, eng) in enumerate(zip(L[l['id']], l['slides'], strict=True)):
            row = []
            for bi, (b, e) in enumerate(zip(slide, eng, strict=True)):
                if si == bi == 0: b = 'Welcome to Marginova. ' + b; e = 'Welcome to Marginova. ' + e
                x = say(b, who, box); used += len(b); d = len(x) / SR; es = sent(e); at = starts(x, len(es)) if len(es) == len(sent(b)) else None
                if not at: es, at = [e], [0]
                for c, a, z in zip(es, at, at[1:] + [d]):
                    ps = pieces(c); n = sum(map(len, ps)); p = 0
                    for q in ps: caps.append([round(t + a + (z - a) * p / n, 2), q]); p += len(q)
                g = np.zeros(int(SR * (.35 if bi < len(slide) - 1 else .6)), 'float32'); parts += [x, g]; row.append([round(t, 3), round(d, 3)]); t += (len(x) + len(g)) / SR
            times.append(row)
        x = np.concatenate(parts + [np.zeros(int(.6 * SR), 'float32')]); x *= .89 / np.abs(x).max(); sf.write(f'{out}/{l["id"]}.wav', x, SR)
        json.dump({'total': len(x) / SR, 'times': times, 'caps': caps, 'lang': 'ta'}, open(f'{out}/{l["id"]}.json', 'w')); print(key, l['id'], who, round(len(x) / SR), 's', used, 'characters', flush=True)
