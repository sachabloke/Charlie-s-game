# Word Roots

A free map of where English words came from. Pick a word, press play, and watch its roots grow across the world through time.

- `index.html` is the whole page (map, time slider, journey list).
- `data/words.json` holds 1,000 words with their routes. `data/languages.json` says where and when each language was spoken. `data/land.json` is the world outline.
- `data/roots.json` holds 20 hand-checked ancient roots and the words they grew into in each language (root mode).
- `tools/build.py` makes the word list from Wiktionary's free data (kaikki.org). `tools/featured.json` holds the hand-checked star words. `tools/languages.py` holds the language places and dates.

To rebuild: download `kaikki.org-dictionary-English.jsonl.gz`, trim it with a short extract step (word, translations count, etymology templates), then run
`python3 tools/build.py en.jsonl tools/featured.json data 1000`.
