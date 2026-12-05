# Word Roots — hand-off brief

Read this first, then `CLAUDE.md` at the repo root (usage-saving rules and how to talk to the owner: plain words, short bullets, advice, remind them of unfinished numbered steps).

## What it is
A free educational web page for adults: a world map showing where English words came from and how they travelled through space and time.
- **Words mode:** pick a word, press play, its route grows across the map (e.g. sugar: Sanskrit → Persian → Arabic → Italian → French → English).
- **Roots mode:** one Proto-Indo-European root spreads from the steppe into many languages; every branch ends back in England with the English words it gave (blue dashed "borrowed into English" lines). The surviving sound is highlighted in red.
- Easy sound-spellings ("SHAR-kuh-rah") and IPA for every form; speaker buttons use the device's voices (Gemini recordings not done yet).

## Where things are
- Branch: `claude/gifted-ramanujan-0pfzsn` in `sachabloke/charlie-s-game`, folder `word-roots/`.
- `index.html`: the whole page (CSS + script, d3 + topojson from cdnjs).
- `data/words.json`: 1,000 words (40 hand-checked "star" words have `"s":1` and a note). Built by `tools/build.py` from Wiktionary (kaikki.org English dump) + `tools/featured.json`.
- `data/roots.json`: 20 hand-checked roots. Node = `[lang, form, translit, parentLang, highlight, kind, yearIntoEnglish]` (last two only on English end-words).
- `data/languages.json`: `code: [name, lat, lon, radiusKm, year]`, from `tools/languages.py`.
- `data/sounds.json`: `"lang|form|translit": [roman, ipa, say]` for all 7,813 forms, made with Gemini by `tools/respell.py`.
- `tools/voices.py`: records Gemini speech clips and packs them into `audio/<scene>.json` + `audio/index.json` (the page already loads these if present).
- The repo's `.gitignore` ignores `data/`; `word-roots/data/` is re-included on purpose.

## Published page
- Artifact "Word Roots", slug `227e1d58-09e3-4496-a882-efc645864c07`, https://claude.ai/artifact/5G3H5q8tt4Fsz1Z3tYxsmY (private to the owner).
- Republish with `publish_files` (patch mode), using `get_artifact` for the current `base_version`. List the changed files only.

## Gemini (owner's key, saved as a network secret for generativelanguage.googleapis.com)
- Works now via the OpenAI-compatible endpoint (`/v1beta/openai/chat/completions`, Bearer) for text, e.g. `gemini-3.5-flash`.
- **Voice does NOT work yet:** the native endpoint (`/v1beta/models/gemini-3.8-flash-tts:generateContent`) needs the key in header `x-goog-api-key`, and the compat endpoint drops audio. The owner has been asked to change the secret's header to `x-goog-api-key` (no "Bearer") in the environment settings. Test with one call before running `tools/voices.py data audio`.

## In progress elsewhere
- A Fable session ("Word Roots: polish graphics (Fable)", `session_01XGuXJzBbm8z4A9BgrpNgzR`) is improving graphics and animation in `index.html` only, pushing to this same branch. **Pull before editing `index.html`, and don't edit it while that session is working.**

## To do, in the owner's order of interest
1. **Movements atlas data (Opus):** write `data/movements.json` with the first 5 chapters: out of the steppe; centum/satem (east softened k→s; Tocharian is a centum exception); Grimm's law; 1066 Normans; Great Vowel Shift (start: London/South-East/East Midlands, not certain; North and Scotland only partly shifted, e.g. "hoose"). Per chapter: title, dates, start area, spread path/wave keyframes, boundary lines (isoglosses) as lat/lon, example words before→after with IPA, captions. Full list of 20 movements discussed: steppe spread, centum/satem, Indo-Aryan into India, Grimm's law, Greek s→h, Iranian s→h, P/Q-Celtic, Latin→Romance palatalisation, Anglo-Saxons, Slavic spread, High German shift (Benrath line), Arabic in Spain/Sicily, Vikings/Danelaw, 1066, Great Vowel Shift, foot–strut split, non-rhotic r from London, trap–bath split, TH-fronting today, English worldwide.
2. **Movements atlas drawing (Fable, short focused session):** one generic renderer for any chapter in `movements.json`: zoom to region, spreading wave, isogloss lines, morphing example words, mouth/vowel diagram for vowel shifts.
3. **Rivers of words:** all words flowing at once as particles; thick routes where many words travelled; floods at 1066, Vikings, Renaissance, British India, Americas; high arcs for long jumps (ketchup, tattoo); live "where English comes from" counter.
4. **Gemini voices** once the header is fixed (`tools/voices.py`), check a sample, publish `audio/`.
5. **Step 3:** search any word beyond the 1,000 (needs its own website; live Wiktionary lookups are blocked inside the artifact).
6. **Step 4:** saving new words, "suggest a correction", going live free on the owner's Netlify (api.netlify.com is connected).
