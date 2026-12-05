"""Record each hand-checked word form with Gemini's speech model and pack the clips per word or root.
Usage: python3 voices.py data_dir out_audio_dir [limit]
Needs the Gemini key sent as x-goog-api-key (added by the network proxy)."""
import json, sys, os, base64, subprocess, tempfile, time, urllib.request, concurrent.futures as cf
data, out = sys.argv[1], sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0
MODEL = os.environ.get('TTS_MODEL', 'gemini-3.8-flash-tts')
URL = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent'
L = json.load(open(f'{data}/languages.json')); S = json.load(open(f'{data}/sounds.json'))
W = json.load(open(f'{data}/words.json')); R = json.load(open(f'{data}/roots.json'))
key = lambda l, f, t: f'{l}|{f or ""}|{t or ""}'
scenes = {}
for w in W:
    if w.get('s'): scenes['w-' + w['w']] = [key(n[0], n[1], n[2]) for n in w['n']] + [key(c[0], c[1], '') for c in w['c']]
for r in R:
    scenes['r-' + r['id']] = [key('ine-pro', r['root'], '')] + [key(n[0], n[1], n[2]) for n in r['n']]
os.makedirs(out, exist_ok=True)
cache_dir = os.path.join(out, '.clips'); os.makedirs(cache_dir, exist_ok=True)
fname = lambda k: os.path.join(cache_dir, base64.urlsafe_b64encode(k.encode()).decode()[:120] + '.mp3')

def prompt(k):
    l = k.split('|')[0]; roman, ipa, say = S.get(k, ['', '', ''])
    lang = L[l][0]
    return (f'Say this single {lang} word slowly and clearly, once, pronouncing it exactly as the IPA [{ipa}] '
            f'(an English speaker would write it {say}). Say only the word: {roman.lstrip("*")}')

def record(k):
    path = fname(k)
    if os.path.exists(path) or not S.get(k, [''])[1]: return k, os.path.exists(path)
    body = {'contents': [{'parts': [{'text': prompt(k)}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
            'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Kore'}}}}}
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=120))
            pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            with tempfile.NamedTemporaryFile(suffix='.pcm') as tf:
                tf.write(pcm); tf.flush()
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', tf.name,
                                '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                                '-b:a', '40k', path], check=True)
            return k, True
        except Exception as e:
            print('retry', k, attempt, str(e)[:150], flush=True); time.sleep(4 * (attempt + 1))
    return k, False

todo = sorted({k for ks in scenes.values() for k in ks})
if LIMIT: todo = todo[:LIMIT]
ok = 0
with cf.ThreadPoolExecutor(6) as ex:
    for i, (k, good) in enumerate(ex.map(record, todo)):
        ok += good
        if i % 25 == 0: print(f'{i + 1}/{len(todo)} done, {ok} recorded', flush=True)
index = {}
for sc, ks in scenes.items():
    pack = {k: base64.b64encode(open(fname(k), 'rb').read()).decode() for k in ks if os.path.exists(fname(k))}
    if pack:
        index[sc] = sc + '.json'
        json.dump(pack, open(os.path.join(out, sc + '.json'), 'w'), ensure_ascii=False)
json.dump(index, open(os.path.join(out, 'index.json'), 'w'), ensure_ascii=False)
print('packs', len(index), 'clips', ok)
