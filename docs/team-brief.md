# Team brief: read this in 10 minutes, start building

**Local Hack, Copernicus Berlin × AMD, Friday 11 December 2026.** Hacking 12:00–17:00, presentations from 17:15 (platform schedule, checked 11 Dec 06:45). 2-minute demo, team of 4. We submit by 16:45.

## The problem in 30 seconds
More than one in four Berlin fourth graders miss the reading minimum (IQB 2021). Berlin's answer is the right method: the **Berliner Leseband**, at least 4 × 20 minutes of reading aloud a week in Grades 1–4 (first at Startchancen schools since 2024/25), because reading aloud with a model and rereading builds fluency and silent reading time barely helps weak readers. But children read in pairs: the class is ranked by speed and split in half, so **the weakest reader's coach is a classmate from the middle of the class**. Feedback comes every 4–6 weeks, as a count the children note themselves. Nobody records which words were hard, so nobody turns them into syllable practice, the method with the best evidence for German children. **Lesefuchs is the coach every weak reader needs:** it reads first, hears every word, turns that child's hard words into syllable practice, and gives the teacher the numbers after every session, in the same 20 minutes. (Source: SenBJF/ZeS, Handreichung Berliner Leseband, Sept 2024.)

## What we build
**Lesefuchs: a child reads aloud to a felt fox, offline, and wakes its sleeping forest.** The fox reads the page first, then listens. The laptop hears which words were tricky and turns them into two-color syllable spells, and every sentence read lights a lantern. The teacher (or a parent) gets the real numbers in a separate view. No recording leaves the device. Positioning: schools first, on school computers or one state-run server (our proposal; none exists yet).

One flow, working end to end, nothing else (screens and fox states: `DESIGN.md` §2):

1. **Start.** The forest is dark and asleep. One tap on „Fuchs liest vor“.
2. **Fox reads.** TTS reads the page, a karaoke underline follows the word timings. Then the fox says „Jetzt du.“
3. **Child reads.** One lantern per sentence, lit on progress (pauses, timing), not on accuracy. No marks while reading. Send each finished sentence to `/analyse` right away, so the result is ready about 2 s after the last word.
4. **Fox thinks (2–3 s).** The `listen` loop, no spinner. Whisper + alignment + the two phoneme judges → tricky words. A word is gold only when two signals agree.
5. **Feedback.** One measured fact as praise (phrases.json), then at most 2 words **glow gold**. Pauses go to the adult view only.
6. **Auto-advance.** About 2 s later `POST /next-step` returns `spell` and the **Silbenzauber** opens by itself, no tap: Ge·heim·nis in blue and amber, spoken, the child says it back, „Richtig!“, into the **Zauberbuch**. No gold word → straight to step 7.
7. **Reread.** `next-step` returns `reread` with the phrase-bank line. Smoother reading → the remaining lanterns → `freed`: the clearing blooms, „Geschafft! Der Wald ist wach.“
8. **Adult view** via the small „Für Erwachsene“ link: practice words per child, words per minute, accuracy, trend („Beispieldaten“), „0 Byte gesendet“, „Lernverlaufsmessung, keine Diagnose“.

The auto-advance is the orchestrator's decision made visible: on stage Tobias says "nobody tapped, the model chose the next step". It must never need a tap; if it hangs for 3 s, the demo driver taps the gold word.

**Stretch, only if 1–6 work:** photo of a real school text → Qwen3-VL turns it into a reading page; practice sentences with the trouble words.

**Out of scope:** accounts, diagnosis, pronunciation scores, fine-tuning, cloud anything. (Phoneme models only decide whether a word turns gold.)

## Child-facing rules (non-negotiable)
- No red, no score, no „falsch“ on the child's screen. Gold marks a tricky word. Speed is only mentioned when it improved.
- **Praise is never free model text.** Code computes the fact (word X now read correctly, wpm up), the phrase bank says it: `assets/content/phrases.json`.
- Syllable colors: blue `#2F5F9E`, amber `#A0620B`. Terms: "Silbenzauber", "Zauberbuch".
- Tone rules: `docs/child-experience.md`.

## Stack (prepared, all models on the laptop)

| Part | Choice |
|---|---|
| Model server | **Lemonade** `http://localhost:13305/api/v1` (OpenAI-compatible), runs on Tobias's MacBook (the demo machine); he starts it with `setup/start.sh` from the prep repo |
| Orchestrator | **`Qwen3-VL-4B-Instruct-GGUF`**: next-step decision (JSON), photo → text, practice sentences, adult tip |
| Ears | `Whisper-Large-v3-Turbo` via `/audio/transcriptions`, `verbose_json`, word timestamps, **DTW on**, prompt = neutral disfluency sample, **never the reading text** (`GETTING-STARTED.md` §6a) |
| Analysis | Checked on three real readings by one child: Whisper + alignment + two phoneme models that must agree found 26 of 31 reading errors offline (`docs/asr-model-comparison.md`). Prepared test scripts in `prep/reading-bench/` are reference only: read them, then write the service fresh in `server/` |
| Syllables | `pyphen` de_DE (`left=1, right=2`) + `assets/content/syllable-exceptions.json` |
| Voice | Piper `de_DE-thorsten-medium` (voice file on Tobias's MacBook); macOS `say -v Anna` as fallback |
| Backend | Python FastAPI, empty app in `server/` (`npm run server`) |
| Frontend | Vite + React + TypeScript, empty app in `src/` (`npm run dev`) |
| Art | Fox loops and transitions (transparent `.webm`/`.mov`, stills `.png`): `assets/characters/`. Forest layers and glow levels: `assets/scene/`. Preview: `docs/reference/multiplane-preview.html` |
| On AMD Ryzen AI | Same code; model name with `-NPU` suffix |

## Proven tips (from our benchmarks)
- Preload Whisper at start: first call ~26 s, then 4–7 s per reading.
- Whisper drops false starts ("Ge… Geheimnis"). Don't promise to catch them.
- Structured output: `response_format` with JSON schema, discriminator named `_type` (not `type`), `"enable_thinking": false`.
- Short outputs only (11–16 tokens/s). Pin German in the system prompt.
- Only one LLM in memory. Don't switch models during the demo.

## Roles

| Role | Owns | First hour |
|---|---|---|
| **Speech** (Giovanni + Tobias) | Record → Whisper → align → JSON of tricky words, pauses, wpm | `POST /analyse` working on a test WAV |
| **Backend + orchestrator** (Giovanni + Tobias) | FastAPI, Lemonade calls, next-step JSON, TTS endpoint, session store | `POST /next-step`, `GET /tts` |
| **Frontend + demo** (Nikkhil) | Forest scene, reading view, record button, Silbenzauber, adult view; drives the live demo | Vite app with the reading view and fox loops |
| **Product + pitch** (Tobias, with Timm) | Content pack, prompts, copy, design pass, deck slots, `HACKATHON.md`, PDF, presenting, scope calls | Content pack wired in, prompts tested |

Giovanni and Tobias split the model loop: one on speech (`/analyse`), one on orchestrator and TTS (`/next-step`, `/tts`).

**Market research + pitch facts** (Timm): sourced numbers (prevalence, outcomes, school demand), competitors, Q&A answers for the judges, every figure with a source. Deliverable: `docs/market-facts.md` by 15:00.

## API contract (agree at 12:00, then build in parallel)

```
POST /analyse            multipart: audio (wav 16 kHz mono), text_id, reading_no, sentence_no?
                         (send per finished sentence while the child reads; the last call returns the full result)
→ { words: [{ i, ref, heard, op: "ok|sub|del|ins|repeat", t, pause_before, conf }],
    tricky: ["Geheimnis", ...], wpm, accuracy, duration_s }

POST /next-step          { text_id, reading_no, analyse_result, history }
→ { _type: "spell" | "reread" | "freed", word?, phrase_key, phrase_vars }
  ("freed" keeps its name: it means the forest is fully awake)
  (the child sees phrases.json[phrase_key] filled with phrase_vars; never model prose)

GET  /tts?text=...       → audio/wav (Piper)
GET  /texts/:id          → texts.json entry (words with syllables)
GET  /adult/:session     → { wpm_by_reading, accuracy, practice_words, pauses, tip }
POST /photo-to-text      (stretch) multipart: image → { title, text }
```

The frontend can mock all of this from `assets/content/` until the backend is up.

## Timeline

| Clock | Milestone |
|---|---|
| 11:30 | Team intro (this sheet), fill in the seats |
| 12:00 | Tobias seeds https://github.com/oratioandco/lesefuchs (first commit: prepared files), everyone clones, `npm install && npm run dev`; agree the API contract |
| 12:45 | Each part works alone (analyse on a WAV, reading view with mock data, TTS) |
| 13:45 | **End-to-end once**, ugly is fine |
| 14:45 | Feature freeze. Polish and bugs only |
| 15:15 | Record the fallback video |
| 15:30 | Rehearse the demo twice in airplane mode; `HACKATHON.md`; slides to PDF |
| 16:15 | Repo public, under 50 MB, final code is the latest commit on `main` |
| 16:45 | Submit on the platform: title, description, repo, PDF (+ video) |
| 17:00 | Hacking ends. 17:00–17:15 presentation prep, 17:15 presentations |

## Rules that bind us
- The **app is built on the day** in a fresh repo. Prepared in advance (allowed): research, benchmarks, test scripts, texts, phrase bank, art, design, pitch, an empty starter template. Everything prepared is listed in `HACKATHON.md`; add what we build under "Built during the hackathon". Never copy code from `prep/` or `docs/reference/`.
- No children's data in any repo. Test recordings stay in `~/LRS-recordings/` and are deleted after the event. No real child's voice on stage: a teammate reads.
- Models are downloaded already. Don't rely on venue Wi-Fi.

## Where things are
| Need | Path |
|---|---|
| Setup, run, rules for each role | `GETTING-STARTED.md`, `CLAUDE.md` |
| Screens and fox states | `DESIGN.md`, `docs/design/`, `docs/motion-spec.md` |
| Speech findings | `docs/asr-model-comparison.md`, `prep/reading-bench/` (reference only) |
| Orchestrator prompt | `prep/prompts/` (reference only) |
| Texts, phrases, syllable exceptions | `assets/content/` |
| Fox and forest art | `assets/characters/`, `assets/scene/` |
| Child tone rules | `docs/child-experience.md` |
| Screen designs | https://claude.ai/artifact/567wSYzXjVoZr4emji3wfY |
| Deck | https://claude.ai/artifact/7YmfP2eoKGvLnGxYS2TVaM |
