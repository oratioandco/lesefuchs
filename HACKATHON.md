<!-- Copy into the product repo as HACKATHON.md on Friday and fill in. Required by the rules: setup instructions, what was built during the hackathon, which libraries/templates were used. -->

# Lesefuchs: Local Hack, Copernicus Berlin × AMD (11 December 2026)

**Team:** Tobias Treppmann, Giovanni, Nikkhil, Timm

## The problem
More than one in four Berlin fourth graders miss the minimum reading standard (IQB-Bildungstrend 2021). Berlin's Leseband has primary children read aloud at least 4 × 20 minutes a week, in pairs: the weakest reader is coached by a classmate, and progress is noted every 4–6 weeks (SenBJF, Handreichung Berliner Leseband 2024). Children with dyslexia (LRS) improve with syllable training and repeated reading aloud, but that needs someone who hears exactly which words were hard. Apps that could listen send a child's voice and reading errors to servers, which Berlin schools can't use (§64e SchulG: AI only as a closed system). Lesefuchs listens on the school's own computer. Sources: the prep repo's research notes (`reading-training-evidence.md`, `privacy-legal.md`).

## What the app does
1. A felt fox reads a short text aloud first. Then the child reads it aloud to the fox.
2. Whisper (local) with word timings hears it; the app aligns it with the known text and finds the tricky words. They glow gold. No red, no score.
3. A tricky word becomes a two-color syllable spell (Ge·heim·nis), spoken and repeated.
4. On each reread the sleeping forest glows brighter. After the last one it is fully awake.
5. A separate adult view (teacher or parent) shows words per minute, accuracy and practice words. A progress measure, not a diagnosis.

## Which model runs locally, and its role
| Model | Runs on | Role |
|---|---|---|
| `Qwen3-VL-4B-Instruct-GGUF` via Lemonade | the laptop (Metal on Mac / Vulkan, ROCm or NPU on AMD) | **Main model and orchestrator:** decides the next step (reread, syllable spell, done: forest awake) as structured JSON, turns a photo of a school text into a reading page, writes practice sentences and the adult tip |
| `Whisper-Large-v3-Turbo` via Lemonade (DTW word timings) | the laptop | hears the reading |
| Two phoneme models: `facebook/wav2vec2-xlsr-53-espeak-cv-ft`, `pklumpp/Wav2Vec2_CommonPhone` (transformers) | the laptop | catch article and ending slips that Whisper smooths over; a word turns gold only when two signals agree |
| Piper `de_DE-thorsten-medium` | the laptop | reads aloud |

Child-facing praise comes from facts the code measured, said in a phrase bank we wrote, never from free model text. Nothing leaves the device. The demo runs in airplane mode.

## Setup
```bash
# 1. Lemonade server (https://lemonade-server.ai): install, then
lemonade pull Qwen3-VL-4B-Instruct-GGUF
lemonade pull Whisper-Large-v3-Turbo
lemonade config set "whispercpp.args=-nfa -dtw large.v3.turbo"
lemond   # serves http://localhost:13305
# 2. Backend
python3 -m venv .venv && .venv/bin/pip install fastapi "uvicorn[standard]" python-multipart openai pyphen piper-tts
.venv/bin/pip install -r server/requirements.txt && npm run server   # :8000
# 3. Frontend
npm install && npm run dev   # http://localhost:5173
```
[Adjust to the final repo.]

## Built during the hackathon
- First screen (`src/screens/ReadingScreen.tsx`): forest stage, offline chip, reading card with the first two level-1 sentences from `texts.json`, fox line from `phrases.json`
- Local microphone listening (`src/lib/useMic.ts`): permission-safe getUserMedia, live volume ring on the 64 px record button, no audio leaves the device
- Word renderer, reading card, crossfading fox stills, token-only layout and responsive styles
- `server/` backend (FastAPI): `/api/analyse` (Whisper-Large-v3-Turbo on Lemonade with word timestamps, alignment to the page text, energy-based pause detection, tricky words only with two signals), `/api/next-step` (Qwen3-VL-4B on Lemonade picks spell / reread / freed under a JSON schema, rule guard and fallback), `/api/tts` (Piper, offline), `/api/texts`, `/api/session`, `/api/adult/:session`.
- Read-aloud check on the reading screen: the mic records raw audio (`useMic.ts`), the child taps stop, `/api/analyse` (now scoped to the lines on screen via `first_sentence`/`n_sentences`) checks the words locally, tricky words glow gold (`Word.tsx`), the fox answers from `phrases.json`; bad or silent audio gets a neutral "try again"
- Forest backdrop (`ForestBackdrop.tsx`): the prepared `forest-wake-2` clip plays muted once while the child reads, still image for reduced motion
- [app screens, reading view, record flow, Silbenzauber, adult view, backend endpoints, orchestrator prompts and schema, wiring …]

## Prepared before the event (allowed by the rules)
- Research on dyslexia, reading training and privacy; model benchmarks; feasibility tests (separate prep repo)
- Benchmark scripts for Whisper alignment and variant scoring (`prep/reading-bench/`), reference only; the app's reading check was written on the day
- Content pack: 11 original reading texts in four levels with syllable splits, child phrase bank, syllable exceptions
- Felt fox, forest and creature artwork, depth-sliced scene layers, character loops and transition clips (generated with fal.ai, see asset sources); earcons and ambience
- Starter template: empty Vite + React + TypeScript app (imports the tokens, proxies `/api`) and an empty FastAPI app with only `/api/health`. No features
- Design tokens, screen designs, scene previews as visual reference (`docs/reference/`), pitch slides

## Libraries, templates and assets used
| What | License |
|---|---|
| Vite + React + TypeScript template | MIT |
| FastAPI, uvicorn | MIT / BSD |
| `openai` SDK | Apache-2.0 |
| Lemonade | Apache-2.0 |
| Qwen3-VL-4B-Instruct | Apache-2.0 [confirm on the model card] |
| Whisper | MIT |
| wav2vec2 XLSR-53 espeak (facebook) | Apache-2.0 |
| Wav2Vec2 CommonPhone (pklumpp) | CC0 |
| transformers, PyTorch | Apache-2.0 / BSD |
| pyphen | LGPL/GPL/MPL |
| Piper (`piper-tts`), voice `de_DE-thorsten-medium` | [check package license] / CC0 |
| Fonts | [as used] |
| [more] | |

## Prepared files in the 12:00 kickoff commit (all made before the event)

- .gitignore
- assets/characters/fox-cheer-to-listen.mov
- assets/characters/fox-cheer-to-listen.png
- assets/characters/fox-cheer-to-listen.webm
- assets/characters/fox-cheer.mov
- assets/characters/fox-cheer.png
- assets/characters/fox-cheer.webm
- assets/characters/fox-freed.mov
- assets/characters/fox-freed.png
- assets/characters/fox-freed.webm
- assets/characters/fox-handover-to-listen.mov
- assets/characters/fox-handover-to-listen.png
- assets/characters/fox-handover-to-listen.webm
- assets/characters/fox-handover.mov
- assets/characters/fox-handover.png
- assets/characters/fox-handover.webm
- assets/characters/fox-listen-to-cheer.mov
- assets/characters/fox-listen-to-cheer.png
- assets/characters/fox-listen-to-cheer.webm
- assets/characters/fox-listen-to-read.mov
- assets/characters/fox-listen-to-read.png
- assets/characters/fox-listen-to-read.webm
- assets/characters/fox-listen.mov
- assets/characters/fox-listen.png
- assets/characters/fox-listen.webm
- assets/characters/fox-read-to-handover.mov
- assets/characters/fox-read-to-handover.png
- assets/characters/fox-read-to-handover.webm
- assets/characters/fox-read.mov
- assets/characters/fox-read.png
- assets/characters/fox-read.webm
- assets/characters/hedgehog-awake.mov
- assets/characters/hedgehog-awake.png
- assets/characters/hedgehog-awake.webm
- assets/characters/hedgehog-sleep.mov
- assets/characters/hedgehog-sleep.png
- assets/characters/hedgehog-sleep.webm
- assets/characters/squirrel.mov
- assets/characters/squirrel.png
- assets/characters/squirrel.webm
- assets/content/phrases.json
- assets/content/syllable-exceptions.json
- assets/content/texts.json
- assets/scene/forest-0-loop.mp4
- assets/scene/forest-0-loop.webm
- assets/scene/forest-0.jpg
- assets/scene/forest-1-loop.mp4
- assets/scene/forest-1-loop.webm
- assets/scene/forest-1.jpg
- assets/scene/forest-2-loop.mp4
- assets/scene/forest-2-loop.webm
- assets/scene/forest-2.jpg
- assets/scene/forest-wake-1.mp4
- assets/scene/forest-wake-1.webm
- assets/scene/forest-wake-2.mp4
- assets/scene/forest-wake-2.webm
- assets/scene/intro.mp4
- assets/scene/intro.webm
- assets/scene/layers/asleep-back.webp
- assets/scene/layers/asleep-mid.webp
- assets/scene/layers/asleep-near.webp
- assets/scene/layers/awake-back.webp
- assets/scene/layers/awake-mid.webp
- assets/scene/layers/awake-near.webp
- assets/ui/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-Italic-wght-latin-ext.woff2
- assets/ui/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-Italic-wght-latin.woff2
- assets/ui/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-wght-latin-ext.woff2
- assets/ui/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-wght-latin.woff2
- assets/ui/fonts/atkinson-hyperlegible-next/OFL.txt
- assets/ui/fonts/fonts.css
- assets/ui/fonts/nunito/Nunito-wght-latin-ext.woff2
- assets/ui/fonts/nunito/Nunito-wght-latin.woff2
- assets/ui/fonts/nunito/OFL.txt
- assets/ui/sounds/ambient-asleep.m4a
- assets/ui/sounds/ambient-asleep.ogg
- assets/ui/sounds/ambient-awake.m4a
- assets/ui/sounds/ambient-awake.ogg
- assets/ui/sounds/freed.m4a
- assets/ui/sounds/freed.ogg
- assets/ui/sounds/glow-up.m4a
- assets/ui/sounds/glow-up.ogg
- assets/ui/sounds/rec-start.m4a
- assets/ui/sounds/rec-start.ogg
- assets/ui/sounds/rec-stop.m4a
- assets/ui/sounds/rec-stop.ogg
- assets/ui/sounds/spell-done.m4a
- assets/ui/sounds/spell-done.ogg
- assets/ui/sounds/syl-a.m4a
- assets/ui/sounds/syl-a.ogg
- assets/ui/sounds/syl-b.m4a
- assets/ui/sounds/syl-b.ogg
- assets/ui/sounds/tap.m4a
- assets/ui/sounds/tap.ogg
- assets/ui/sounds/wake-swell.m4a
- assets/ui/sounds/wake-swell.ogg
- assets/ui/tokens.css
- CLAUDE.md
- DESIGN.md
- docs/asr-model-comparison.md
- docs/child-experience.md
- docs/design-system-brief.md
- docs/design/Freed.dc.html
- docs/design/Main.dc.html
- docs/design/Parents.dc.html
- docs/design/Reading.dc.html
- docs/design/Spell.dc.html
- docs/feedback-timing-evidence.md
- docs/motion-spec.md
- docs/reference/multiplane-preview.html
- docs/reference/scene-preview.html
- docs/pitch/deck.html (removed to keep the repo under 50 MB; deck online: https://claude.ai/artifact/7YmfP2eoKGvLnGxYS2TVaM)
- docs/team-brief.md
- docs/text-levels.md
- GETTING-STARTED.md
- index.html
- package-lock.json
- package.json
- prep/prompts/orchestrator.md
- prep/prompts/try.py
- prep/reading-bench/align.py
- prep/reading-bench/analyse.py
- prep/reading-bench/phon_align.py
- prep/reading-bench/variants_phon.py
- prep/reading-bench/variants.py
- prep/README.md
- server/main.py
- server/requirements.txt
- src/App.tsx
- src/components/.gitkeep
- src/lib/.gitkeep
- src/main.tsx
- src/screens/.gitkeep
- src/styles.css
- tsconfig.json
- vite.config.ts
