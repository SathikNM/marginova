# Records the narration. Needs: pip install kokoro-onnx soundfile numpy, and the two Kokoro model files
# from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0).
# Run: python course-voice.py script.json OUTDIR MODELDIR [lesson numbers]     VOICE=bm_george by default
import sys, json, re, os, random
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
src, out, mdl = sys.argv[1:4]; only = [int(x) for x in sys.argv[4:]]
VOICE = os.environ.get('VOICE', 'bm_george'); LANG = 'en-gb' if VOICE[0] == 'b' else 'en-us'
SAY = [(r'FP&A', 'F P and A'), (r'P&L', 'P and L'), (r'\bEBITDA\b', 'eebitdah'), (r'\bCFO\b', 'C F O'), (r'\bCTO\b', 'C T O'), (r'\bARR\b', 'A R R'), (r'\bNRR\b', 'N R R'), (r'\bMRR\b', 'M R R'), (r'\bGRR\b', 'G R R'), (r'\bDSO\b', 'D S O'), (r'\bDIO\b', 'D I O'), (r'\bDPO\b', 'D P O'), (r'\bCAC\b', 'C A C'), (r'\bLTV\b', 'L T V'), (r'\bKPIs\b', 'K P eyes'), (r'\bSaaS\b', 'sass'), (r'\bIGST\b', 'I G S T'), (r'\bifrs\.org', 'I F R S dot org'), (r'\bIFRS\b', 'I F R S'), (r'\bGAAP\b', 'gap'), (r'\bFASB\b', 'fazz bee'), (r'\bIAS\b', 'I A S'), (r'\bASU\b', 'A S U'), (r'\bASC\b', 'A S C'), (r'\bEDATE\b', 'E date'), (r'\bXLOOKUP\b', 'X lookup'), (r'\bVLOOKUP\b', 'V lookup'), (r'\bSUMIFS\b', 'sum ifs'), (r'\bIFERROR\b', 'if error'), (r'\bROCE\b', 'R O C E'), (r'\bCOUNTIFS?\b', 'count ifs'), (r'\bCOUNTA\b', 'count A'), (r'\bCORREL\b', 'correl'), (r'\bSTDEV\b', 'S T dev'), (r'\bNPV\b', 'N P V'), (r'\bIRR\b', 'I R R'), (r'\bDCF\b', 'D C F'), (r'\bWACC\b', 'whack'), (r'\bSQL\b', 'S Q L'), (r'\bGMV\b', 'G M V'), (r'\bSKUs\b', 'skews'), (r'\bSKU\b', 'skew'), (r'\bCPM\b', 'C P M'), (r'\bCSV\b', 'C S V'), (r'\bSUMPRODUCT\b', 'sum product'), (r'\bAVERAGEIFS\b', 'average ifs'), (r'\bEV\b', 'E V'), (r'\bMOIC\b', 'mowick'), (r'\bNA\b', 'N A'), (r'\bhas to read\b', 'has to reed'), (r'\b(assumptions|company) live\b', r'\1 liv'), (r'\bgrowth lives\b', 'growth livs'), (r'\bPVM\b', 'P V M'), (r'\bHR\b', 'H R'), (r'\bIT\b', 'I T'), (r'\bROAS\b', 'R O A S'), (r'M&A', 'M and A'), (r'\b(TRIM|LEFT|MID|VALUE|FILTER|INDEX|MATCH|UNIQUE|SORT|SUM|ROUND|MAX|MIN|REFRESH)\b', lambda m: m[0].lower()), (r'[“”]', '"'), (r'’', "'")]
def say(t):
    for a, b in SAY: t = re.sub(a, b, t)
    return t
# Sounds the reader gets wrong: a single letter A read as "uh" in A R R and C A C, and "use" (do) read like "use" (noun).
SOUND = [('mˈiːnakʃi', 'miːnˈɑːkʃi'), ('kˈavəɹi', 'kˈɑːvəɹi'), ('mˈadjʊəɹˌaɪ', 'mˈadʊɹˌaɪ'), ('vˈeɪɡaɪ', 'vˈaɪɡaɪ'), ('kˈɑːɹɜː', 'kəɹˈʊə'), ('ɐ ˈɑːɹ ˈɑː', 'ˌeɪ ˌɑːɹ ˈɑː'), ('sˈiː ɐ sˈiː', 'sˌiː ˌeɪ sˈiː'), ('ˈəʊ ɐ ˈɛs', 'ˈəʊ ˌeɪ ˈɛs'), (r'\bjˈuːs\b', 'jˈuːz')]
def sound(tok, t, lang):
    p = tok.phonemize(say(t), lang)
    for a, b in SOUND: p = re.sub(a, b, p)
    return p
def trim(x, th=.006):
    i = np.flatnonzero(np.abs(x) > th); return x[max(0, i[0] - 700):i[-1] + 1900] if len(i) else x
k = Kokoro(f'{mdl}/kokoro-v1.0.onnx', f'{mdl}/voices-v1.0.bin'); SR = 24000; rnd = random.Random(7)
for L in json.load(open(src)):
    if only and L['id'] not in only: continue
    parts, t, times = [np.zeros(int(.5 * SR), np.float32)], .5, []
    for si, beats in enumerate(L['slides']):
        row = []
        for bi, text in enumerate(beats):
            a = trim(k.create(sound(k.tokenizer, text, LANG), is_phonemes=True, voice=VOICE, speed=rnd.uniform(.9, .95), lang=LANG)[0].astype(np.float32))
            gap = rnd.uniform(.32, .5) if bi < len(beats) - 1 else rnd.uniform(.8, 1.0)
            row.append([round(t, 3), round(len(a) / SR, 3)]); parts += [a, np.zeros(int(gap * SR), np.float32)]; t += (len(a) + int(gap * SR)) / SR
        times.append(row)
    x = np.concatenate(parts + [np.zeros(int(1.2 * SR), np.float32)]); sf.write(f"{out}/{L['id']}.wav", x, SR)
    json.dump({'total': len(x) / SR, 'times': times}, open(f"{out}/{L['id']}.json", 'w')); print(L['id'], round(len(x) / SR), 's', flush=True)
