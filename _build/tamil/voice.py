# Reads KEY.txt with the Tamil voice: python voice.py KEY SCRIPT.json OUT [lesson numbers]. Writes N.wav and N.json (timings and English captions).
# The voice is the Tamil checkpoint of AI4Bharat Indic-TTS (MIT), from its GitHub release. VOICE = the folder that holds fastpitch/ and hifigan/.
import json, os, re, random, sys, numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
from TTS.utils.synthesizer import Synthesizer
from tanglish import script, tamil
torch.set_num_threads(int(os.environ.get('THREADS', 1))); d = os.environ.get('VOICE', '/home/user/ta/m/ta') + '/'; SR = 24000
S = Synthesizer(tts_checkpoint=d + 'fastpitch/best_model.pth', tts_config_path=d + 'fastpitch/config.json', tts_speakers_file=d + 'fastpitch/speakers.pth', vocoder_checkpoint=d + 'hifigan/best_model.pth', vocoder_config=d + 'hifigan/config.json', use_cuda=False)
m = S.tts_model; tok = m.tokenizer; CH = []; f0 = m.format_durations
def durations(lg, mask):   # the voice likes to stop between English and Tamil words, so spaces and long letters are capped
    o = f0(lg, mask); v = o.flatten().clone(); sp = 6 if 'எஃப்பி' in ''.join(CH) else 4
    for i, c in enumerate(CH[:len(v)]):
        x = v[i].item()
        if c == ' ': x = 1 if i and CH[i - 1] == ',' else min(x, sp)
        elif c == ',': x = min(x, 11)
        elif c in '.?!': x = min(x, 6)
        else: x = min(max(1, round(x * .96)), 15)
        v[i] = x
    return v.view_as(o)
m.format_durations = durations
def gaps(x, mn):
    h = SR // 100; r = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = r < np.percentile(r, 90) * .06; o = []; on = np.flatnonzero(~q); i, b = on[0], on[-1]
    while i < b:
        j = i
        while q[j]: j += 1
        if j - i >= mn * 100: o.append((i / 100, (j - i) / 100))
        i = max(j, i + 1)
    return o
def say(t):
    global CH
    CH = [tok.characters.id_to_char(i) for i in tok.text_to_ids(t)]
    x = resample_poly(np.array(S.tts(t, speaker_name='male', split_sentences=False), dtype=np.float32), 160, 147); i = np.flatnonzero(np.abs(x) > .004); x = x[max(0, i[0] - 700):i[-1] + 1200].astype('float32')
    for a, g in reversed(gaps(x, .095)):   # anything still longer than a normal consonant is shortened with a crossfade
        cut = int((g - .075) * SR); s = int((a + g / 2) * SR) - cut // 2; r = np.linspace(0, 1, 240, dtype='float32'); x = np.concatenate([x[:s - 240], x[s - 240:s] * (1 - r) + x[s + cut - 240:s + cut] * r, x[s + cut:]])
    a = np.abs(x); return x * (.08 / np.sqrt((x[a > .02 * a.max()] ** 2).mean()))
def pieces(t, wide=76):
    o = ['']
    for w in t.split():
        if o[-1] and len(o[-1]) + len(w) > wide: o.append(w)
        else: o[-1] = (o[-1] + ' ' + w).strip()
    if len(o) > 1 and len(o[-1]) < 22: a = t.split(); n = len(a) * (len(o) - 1) // len(o); o = o[:-2] + ([' '.join(a[len(' '.join(o[:-2]).split()):n]), ' '.join(a[n:])])
    return [p for p in o if p]
sent = lambda t: [s.strip() for s in re.findall(r'.+?[.?!…]+[”"’]?(?=\s|$)|.+$', t)]
if __name__ == '__main__':
    key, en, out = sys.argv[1:4]; L = script(key)
    for l in json.load(open(en)):
        if l['id'] not in L or (sys.argv[4:] and str(l['id']) not in sys.argv[4:]): continue
        rnd = random.Random(l['id']); parts = [np.zeros(SR // 2, 'float32')]; t = .5; times = []; caps = []
        for si, (slide, eng) in enumerate(zip(L[l['id']], l['slides'], strict=True)):
            row = []
            for bi, (b, e) in enumerate(zip(slide, eng, strict=True)):
                if si == bi == 0: b = 'Welcome to Marginova. ' + b; e = 'Welcome to Marginova. ' + e
                t0 = t; at = []; ss = sent(b)
                for k, s in enumerate(ss):
                    x = say(tamil(s)); at.append((t, len(x) / SR)); g = np.zeros(int(SR * (rnd.uniform(.2, .32) if k < len(ss) - 1 else rnd.uniform(.3, .4) if bi < len(slide) - 1 else rnd.uniform(.5, .6))), 'float32'); parts += [x, g]; t += (len(x) + len(g)) / SR
                row.append([round(t0, 3), round(t - t0 - len(g) / SR, 3)]); es = sent(e)
                if len(es) != len(ss): es = [e]; at = [(t0, t - t0 - len(g) / SR)]   # caption times follow the sentences when both languages have the same number
                for c, (a, d_) in zip(es, at):
                    ps = pieces(c); n = sum(map(len, ps)); p = 0
                    for q in ps: caps.append([round(a + d_ * p / n, 2), q]); p += len(q)
            times.append(row)
        x = np.concatenate(parts + [np.zeros(int(.6 * SR), 'float32')]); x *= .89 / np.abs(x).max(); sf.write(f'{out}/{l["id"]}.wav', x.astype('float32'), SR)
        json.dump({'total': len(x) / SR, 'times': times, 'caps': caps, 'lang': 'ta'}, open(f'{out}/{l["id"]}.json', 'w')); print(key, l['id'], round(len(x) / SR), 's', flush=True)
