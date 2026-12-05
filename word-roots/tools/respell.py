"""Ask Gemini for a Latin-letter spelling, IPA and an easy 'say it' spelling for every word form.
Usage: python3 respell.py forms.json out.json   (the API key is added by the network proxy)"""
import json, sys, time, urllib.request, concurrent.futures as cf, os
src, dst = sys.argv[1], sys.argv[2]
URL = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'
MODEL = os.environ.get('MODEL', 'gemini-3.5-flash')
PROMPT = """You are a historical linguist. For each word form below, give how it was pronounced in that language at that time.
Return JSON: {"items":[{"id":<id>,"roman":"...","ipa":"...","say":"..."}]} with one entry per input id.
- roman: the form in Latin letters. If it is already in Latin letters, copy it without a leading asterisk. Otherwise use the standard scholarly transliteration (use the given translit if there is one).
- ipa: your best estimate in IPA, without slashes. For reconstructed proto-languages use the mainstream reconstruction (PIE h1 ≈ ʔ, h2 ≈ χ, h3 ≈ χʷ, ḱ ≈ c, ǵ ≈ ɟ, syllabic resonants as r̩ l̩ m̩ n̩). Old English, Latin, Ancient Greek, Sanskrit etc: reconstructed classical pronunciation.
- say: an easy spelling an English speaker can read aloud, syllables split by hyphens, the stressed syllable in CAPITALS. Use: ah, ay, ee, oh, oo, uh, ow, eye; kh for the rough throat sound (Scottish loch); zh for the s in measure; nasal vowels with n, e.g. "mahn". Example: Latin māter -> "MAH-tair"; Sanskrit śarkarā -> "SHAR-kuh-rah"; PIE *méh₂tēr -> "MEKH-tair".
If the form is empty or a placeholder, use the translit or return empty strings.
Items:
"""
items = json.load(open(src))
done = json.load(open(dst)) if os.path.exists(dst) else {}
todo = [i for i in items if str(i['id']) not in done]
batches = [todo[i:i + 80] for i in range(0, len(todo), 80)]
def ask(batch):
    body = {'model': MODEL, 'response_format': {'type': 'json_object'}, 'temperature': 0.2,
            'messages': [{'role': 'user', 'content': PROMPT + json.dumps([{k: b[k] for k in ('id', 'lang', 'form', 'translit')} for b in batch], ensure_ascii=False)}]}
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=240))
            txt = d['choices'][0]['message']['content']
            txt = txt[txt.find('{'):txt.rfind('}') + 1]
            return json.loads(txt)['items']
        except Exception as e:
            print('retry', attempt, str(e)[:120], flush=True); time.sleep(5 * (attempt + 1))
    return []
with cf.ThreadPoolExecutor(8) as ex:
    for n, res in enumerate(ex.map(ask, batches)):
        for r in res:
            if 'id' in r: done[str(r['id'])] = [r.get('roman', ''), r.get('ipa', ''), r.get('say', '')]
        json.dump(done, open(dst, 'w'), ensure_ascii=False)
        print(f'{n + 1}/{len(batches)} batches, {len(done)} forms', flush=True)
