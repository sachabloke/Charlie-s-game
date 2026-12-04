"""Turn Wiktionary word histories (from kaikki.org) into the map's word list.
Usage: python3 build.py en.jsonl overrides.json out_dir [count]"""
import sys, json, re, math, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from languages import L, FAM, PROTO_OF, lineage

src, over_path, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
COUNT = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
CHAIN = {'inh': 'inh', 'inh+': 'inh', 'inh-lite': 'inh', 'bor': 'bor', 'bor+': 'bor', 'lbor': 'bor', 'slbor': 'bor',
         'ubor': 'bor', 'der': 'der', 'der+': 'der'}

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (L[a][1], L[a][2], L[b][1], L[b][2]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

def clean(f):
    if not f or f in ('-', '—'): return ''
    f = f.split('//')[0].split(',')[0].strip()
    return f[:40]

def attested(et):
    m = re.search(r'(?:attested|first (?:recorded|used|appeared)|recorded|coined)[^.;]{0,60}?\b(1[1-9]\d\d|20[0-2]\d)\b', et)
    if m: return int(m.group(1))
    m = re.search(r'\b(1[2-9]|20)(?:st|nd|rd|th) century', et)
    if m: return int(m.group(1)) * 100 - 50
    return None

def related(a, b):
    la, lb = lineage(a), lineage(b)
    return la[0] in lb or lb[0] in la

def build(word, tpls, et):
    chain = [{'l': 'en', 'f': word}]
    root = None
    for t in tpls:
        n, a = t['n'], t['a']
        if n == 'root' and a.get('2') == 'ine-pro' and not root:
            root = {'l': 'ine-pro', 'f': clean(a.get('3')), 'k': 'inh'}
            continue
        if n not in CHAIN or a.get('1') != 'en': continue
        lang = a.get('2')
        if lang not in L or any(c['l'] == lang for c in chain): continue
        prev = chain[-1]['l']
        if L[lang][3] > L[prev][3] + 300: continue  # a later language can't be an ancestor: it's a side note
        kind = CHAIN[n]
        if kind == 'der': kind = 'inh' if related(lang, prev) else 'bor'
        chain.append({'l': lang, 'f': clean(a.get('3')), 't': clean(a.get('tr')), 'k': kind})
    if root and not any(c['l'] == 'ine-pro' for c in chain) and lineage(chain[-1]['l'])[-1] == 'ine':
        chain.append(root)
    return chain

def dates(chain, et):
    first = chain[1]['l'] if len(chain) > 1 else None
    y = attested(et)
    if y is None: y = {'enm': 1450, 'ang': 1150, 'xno': 1350, 'fro': 1350}.get(first, 1650)
    chain[0]['y'] = max(1100, min(y, 2000))
    for i in range(1, len(chain)):
        chain[i]['y'] = min(L[chain[i]['l']][3], chain[i - 1]['y'] - 40)
    return chain

def cousins(cogs, chain):
    have = {c['l'] for c in chain}; out = []
    for c in cogs:
        lang, f = c.get('1'), clean(c.get('2'))
        if lang not in L or lang in have or not f or ' ' in f: continue
        lc = lineage(lang); at = None
        for i, n in enumerate(chain):
            fam = PROTO_OF.get(n['l'])
            if fam and fam in lc and fam != lineage(n['l'])[0] or (fam and fam in lc and n['l'].endswith('pro')):
                at = i; break
        if at is None: continue
        have.add(lang); out.append([lang, f, at])
        if len(out) >= 8: break
    return out

GROUPS = [('Americas', {'azc', 'qwe', 'jqr', 'awd', 'car', 'tup', 'arn', 'alg', 'iu'}),
          ('Africa', {'bnt', 'nic', 'egx', 'ber', 'khi'}),
          ('Asia & Pacific', {'inc', 'dra', 'mun', 'zhx', 'sit', 'jpx', 'kor', 'aav', 'tai', 'poz', 'trk', 'xgn', 'aus'}),
          ('Middle East', {'sem', 'ira', 'sux', 'hur'}),
          ('Greek', {'grk'}),
          ('Latin & French', {'itc', 'roa'}),
          ('Germanic', {'gmw', 'gmq', 'gem', 'gme'})]
def group(chain):
    fams = {lineage(n['l'])[0] for n in chain[1:]}
    for name, s in GROUPS:
        if fams & s: return name
    return 'Other'

# pick the best entry for each word
best = {}
for line in open(src):
    e = json.loads(line)
    w = e['w']
    tp = [t for t in e['t'] if t['n'] in CHAIN or t['n'] == 'root']
    key = (sum(1 for t in tp if t['a'].get('2') in L), e['tr'])
    b = best.get(w)
    tr = max(e['tr'], b['tr'] if b else 0)
    if not b or key > b['key']:
        best[w] = {'key': key, 't': e['t'], 'et': e['et'], 'tr': tr}
    else:
        b['tr'] = tr

cands = []
for w, b in best.items():
    if b['tr'] < 10 or len(w) < 3: continue
    ch = build(w, b['t'], b['et'])
    if len(ch) < 3: continue
    dates(ch, b['et'])
    dist = sum(km(ch[i]['l'], ch[i + 1]['l']) for i in range(len(ch) - 1))
    if dist < 150: continue
    cogs = [t['a'] for t in b['t'] if t['n'] == 'cog']
    cands.append({'w': w, 'tr': b['tr'], 'dist': dist, 'ch': ch, 'co': cousins(cogs, ch)})

over = json.load(open(over_path))
picked = {w: None for w in over}
by_tr = sorted(cands, key=lambda c: -c['tr'])
by_dist = sorted([c for c in cands if c['tr'] >= 25], key=lambda c: -c['dist'])
common_n = int(COUNT * 0.6)
for c in by_tr:
    if len(picked) >= common_n: break
    picked.setdefault(c['w'], c)
for c in by_dist:
    if len(picked) >= COUNT: break
    picked.setdefault(c['w'], c)

words = []
for w, c in picked.items():
    if w in over:
        o = over[w]
        ch = [{'l': 'en', 'f': w, 'y': o['y']}] + [{'l': n[0], 'f': n[1], 't': n[2] if len(n) > 2 else '', 'k': n[3] if len(n) > 3 else 'inh'} for n in o['n']]
        for i in range(1, len(ch)): ch[i]['y'] = min(o.get('dates', {}).get(ch[i]['l'], L[ch[i]['l']][3]), ch[i - 1]['y'] - 40)
        co, note, star = o.get('c', []), o.get('note', ''), 1
    else:
        ch, co, note, star = c['ch'], c['co'], '', 0
    for n in ch: assert n['l'] in L, (w, n['l'])
    rec = {'w': w, 'g': group(ch), 'n': [[n['l'], n['f'], n.get('t', ''), n['y'], n.get('k', '')] for n in ch], 'c': co}
    if note: rec['note'] = note
    if star: rec['s'] = 1
    words.append(rec)

words.sort(key=lambda r: r['w'])
used = {n[0] for r in words for n in r['n']} | {c[0] for r in words for c in r['c']}
langs = {k: [v[0], v[1], v[2], v[5], v[3]] for k, v in L.items() if k in used}
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, 'words.json'), 'w') as f:
    f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in words) + '\n]\n')
with open(os.path.join(out_dir, 'languages.json'), 'w') as f:
    json.dump(langs, f, ensure_ascii=False, separators=(',', ':'))
print(len(cands), 'candidates;', len(words), 'words;', collections.Counter(r['g'] for r in words))
