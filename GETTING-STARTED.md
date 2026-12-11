# Getting started: Lesefuchs at Local Hack (Fri 11 Dec 2026)

Read this first (10 min). Frontend: then `DESIGN.md` (one page). Then the team brief (`docs/team-brief.md`) for flow, roles and the API contract.

## 1. What we build in one sentence
A child reads a page aloud to a felt fox in a sleeping forest, fully offline. The fox reads first, then listens. After the page, at most two tricky words glow gold and become a **Silbenzauber** (syllable practice with live feedback until the word is right). Every reread wakes the forest a bit more. Parents and teachers get a separate view.

## Hackathon rules in one box
Allowed in advance: boilerplate, templates, libraries, assets, research, designs. **Not allowed:** a ready-made project. **The main features are built during the five hours.**
- Our main features (reading page, recording, the reading check, Silbenzauber, wake logic, adult view, backend, orchestrator) are written on the day, in `src/` and `server/`.
- `assets/` and `docs/` are prepared material. `prep/` and `docs/reference/` are reference only: read them, don't import or copy code from them (see `prep/README.md`).
- `HACKATHON.md` already lists every file of the kickoff commit as prepared. Fill in "Built during the hackathon" as you go.

## 2. Channels
| What | Where |
|---|---|
| Chat, quick questions | WhatsApp group "Lesefuchs Hack" (Tobias adds everyone) |
| Code, assets, decisions | This repo. Decisions go in `docs/DECISIONS.md`, one line each |
| Task board | GitHub Issues, one per milestone, labels `speech` `backend` `frontend` `pitch` |

**Never** post or commit children's recordings, names or transcripts, in WhatsApp or anywhere else. Test with your own voice.

## 3. Setup (do it before 12:00)
```bash
git clone git@github.com:oratioandco/lesefuchs.git && cd lesefuchs
# Lemonade (https://lemonade-server.ai), then:
lemonade pull Whisper-Large-v3-Turbo
lemonade pull Qwen3-VL-4B-Instruct-GGUF
lemonade config set "whispercpp.args=-nfa -dtw large.v3.turbo"
# Node 20+, Python 3.11+
# Speech role: pre-download the two phoneme models at home (venue Wi-Fi is shared):
# hf download facebook/wav2vec2-xlsr-53-espeak-cv-ft && hf download pklumpp/Wav2Vec2_CommonPhone && hf download facebook/wav2vec2-large-xlsr-53 config.json
```

## 4. Where everything is (after the 12:00 kickoff commit)
| Path | What | How to use |
|---|---|---|
| `assets/ui/tokens.css` | Design tokens: colors, type, spacing, motion | Import first. Use the variables, never raw hex |
| `assets/ui/fonts/` | Atkinson Hyperlegible Next (reading), Nunito (display), bundled | `tokens.css` imports `fonts.css`. Works offline |
| `assets/ui/sounds/` | Earcons (`tap`, `rec-start`, `rec-stop`, `syl-a/b`, `spell-done`, `glow-up`, `freed`) + ambience (`ambient-asleep`, `ambient-awake`, `wake-swell`) | `.ogg` for Chrome, `.m4a` for Safari |
| `assets/scene/` | Forest: stills `forest-0/1/2.jpg` (posters), loops `forest-N-loop.mp4`, wake transitions `forest-wake-1/2.mp4`, `intro.mp4` | See §5 |
| `assets/characters/` | Transparent loops (`.webm` VP9 alpha for Chrome, `.mov` HEVC alpha for Safari) + PNG stills: fox `listen` `read` `handover` `cheer` `freed`; `hedgehog-sleep`, `hedgehog-awake`, `squirrel` | See §5 |
| `assets/content/` | `texts.json` (11 texts in 4 reading levels, syllables), `phrases.json` (everything the fox says), `syllable-exceptions.json` | Fox lines come only from `phrases.json`, never free model text |
| `docs/design/` | Screen designs (Main, Reading, Spell, Freed, Parents) as HTML | Open in a browser; match layout and copy |
| `docs/motion-spec.md` | Every moment: what moves, how long, which sound, fox state machine | The frontend's source of truth |
| `docs/child-experience.md` | Tone, wording rules, feedback rules | Read before writing any copy |
| `docs/feedback-timing-evidence.md` | Why no live marking during page reading, why live feedback in Silbenzauber | For pitch questions |
| `docs/reference/` | Scene previews: `multiplane-preview.html` (primary), `scene-preview.html` (video version) | Visual target with positions, depths and timings. Build the scene component yourself |
| `package.json`, `vite.config.ts`, `src/`, `server/main.py` | Starter template: empty Vite + React + TS app (tokens and fonts imported, `/api` proxied to :8000) and an empty FastAPI app with `/api/health` | `npm install && npm run dev` (5173) and `npm run server` (8000). Build every feature on top; folders `src/components`, `src/screens`, `src/lib` are empty |
| `prep/reading-bench/` | Benchmark scripts from before the event (Whisper alignment, variant scoring) | Reference only: numbers and pitfalls. The app's reading check is written on the day |

## 5. The living forest: how to put the scene together
**Primary: the multiplane scene** (`docs/reference/multiplane-preview.html`, like Nighty Night or old Disney multiplane). Planes in `assets/scene/layers/`, each in an `asleep-` and `awake-` version with identical masks:
1. `*-back.webp` (distant forest), moves least (depth 0.4)
2. mist (CSS gradients, drifts, fades as the forest wakes)
3. `*-mid.webp` (ground, stump, trees), depth 1. **The fox and the hedgehog live inside this plane** with a soft contact shadow, so they move with the ground
4. fireflies (canvas, count grows with wake)
5. `*-near.webp` (nearest trunks, ferns, mushrooms), depth 2.2; it hides parts of the hedgehog, which makes the scene feel built, not stickered
6. a blue multiply grade that fades out

One number drives everything: `--w` from 0 (asleep) to 1 (awake). **Each sentence read lights one lantern, individually** (no global fade): it flickers on like a catching wick (300 ms), throws a few sparks, releases five fireflies and a warm pool of the awake art spreads around it (CSS mask, 1.8 s). Mushroom clusters glow up last. Only when every light is on does the whole clearing bloom (2.6 s) with the full firefly swarm: that is the reward for the finished page. Mist clears gradually with `--w`; the hedgehog wakes at the 3rd light, the squirrel appears at the 7th. Characters are graded from blue night to warm evening (an SVG color matrix). Planes follow the pointer slightly and drift slowly; `prefers-reduced-motion` stops the movement. Lantern positions and all numbers are in the preview; build the component on the day.

**Fox states blend:** transition clips `fox-read-to-handover`, `fox-handover-to-listen`, `fox-listen-to-cheer`, `fox-cheer-to-listen`, `fox-listen-to-read` start on one loop's pose and end on the next one's. Play the transition once (about 1.8× speed), then the target loop, on two stacked `<video>`s with a 200 ms crossfade. Without a transition clip, crossfade directly.

**Video version (fallback and pitch video):** the Kling loops below. Layers, bottom to top (all `position:absolute`, 16:9 stage, `object-fit:cover`):

1. **Forest loop** `forest-{level}-loop.mp4`, `muted loop playsinline autoplay`, poster `forest-{level}.jpg`. Level 0 = asleep, 1 = waking, 2 = awake.
2. **Level up:** play `forest-wake-1.mp4` (0→1) or `forest-wake-2.mp4` (1→2) once on a second `<video>` above the loop, then swap the loop underneath and fade the transition out (300 ms). Play `wake-swell` with it. Never change `src` on a visible video (it flashes): keep two stacked `<video>`s and crossfade.
3. **Creatures** (small, at the forest edge, never near the text): level 0 `hedgehog-sleep`; level ≥1 `hedgehog-awake`; level 2 adds `squirrel`. They are rewards, so they appear with a 600 ms fade only on level up.
4. **Fox** (alpha loop), state machine in `docs/motion-spec.md`: greeting `cheer` → `read` while the TTS reads → `handover` at „Jetzt du“ → `listen` while the child reads → `cheer` after a spell → `freed` at the end. Crossfade two stacked videos, 300–600 ms.
5. **Reading card** (`--paper`, `--shadow-card`) with a `--scrim` over the forest. While the child reads, the scene stays calm: creatures pause, and the forest loop keeps running behind the scrim.
6. **UI chrome:** record button (`--amber`, 64 px), parent switch, "offline" chip (`--overlay`).

**Intro** (`intro.mp4`, 5 s): the fox walks in and sits on the stump. Play it once on the start screen, tap to skip, then crossfade to the level-0 loop with the fox loop on top. It also works as the opener of the pitch video.

**Sound rules:** ambience at about 15% volume. **Ambience and earcons stop completely while the microphone records and while TTS speaks.** That's a design rule, and it also keeps the recording clean. Earcons play only in silence.

**Reduced motion** (`prefers-reduced-motion`): show posters and PNG stills instead of loops, crossfades 150 ms.

## 6. Feedback rules (evidence in `docs/feedback-timing-evidence.md`)
- **While the child reads a page:** no right/wrong marks. The fox listens and the mic ring shows volume. If the child is stuck for about 4–5 s of silence, the fox whispers the word.
- **After the page:** praise a specific action first (especially self-corrections), then at most 2 gold words. When the recognizer is unsure, say nothing negative.
- **Silbenzauber (single word):** live feedback is right here. Child tries → the syllable that went wrong glows and the child tries again → after 2 tries the fox reads it syllable by syllable, then whole → the child repeats it (counts as "with help") → the word returns once later.
- Gold is the only marking color. No red, no scores, no „falsch“.

## 6a. Speech: what to build (numbers in `docs/asr-model-comparison.md`)
1. **Whisper-Large-v3-Turbo** via Lemonade, word timestamps, `language=de`. Prompt: `Ähm, also, der, die, das Kind liest... liest langsam vor, mit Fehlern und Wiederholungen, wie gesprochen.` **Never** pass the page text as prompt: Whisper then copies it and hides errors (18 instead of 25 of 43 found in our tests).
2. Align the transcript to the known page text. Differences are candidates; pauses ≥ 1 s before a word come from the timestamps.
   Whisper sometimes invents a whole sentence in silence at the end (in a test reading it appended a religious slogan after the last word). Trim trailing silence before transcribing and drop transcript words after the last word that aligns to the page.
3. **Two signals or no gold:** a word turns gold only if at least two independent checks agree: Whisper and a second transcript disagree with the text the same way, or a transcript plus the phoneme judge. One signal alone is noise. **Gold only when sure:** for articles and endings, score the word against its likely misreadings with two phoneme models (`facebook/wav2vec2-xlsr-53-espeak-cv-ft`, `pklumpp/Wav2Vec2_CommonPhone`); a word turns gold only if both pick the same misreading. Our test: 26 of 31 errors, 8 false alarms on 200 correct words; strict: 23 and 5.
4. Self-corrections are not detected reliably (3–4 of 12, depending on the transcript). Never claim them in the demo; praise one only when the transcript clearly shows it.
5. Demo text: rehearse a page with 2–3 typical slips (der/die swap, swallowed ending) that the pipeline catches every time.
6. **Stretch (about 1 hour, only after the flow works end to end): pause detector from the raw signal.** Compute short-time energy (RMS over 20 ms frames, e.g. numpy on the 16 kHz mono WAV), mark frames below a threshold set from the recording's own noise floor (e.g. 10th percentile + 6 dB) as silence, and map silences ≥ 0.6 s onto the Whisper word timestamps. A long pause or a stretched first sound before a word = "the fox noticed you got stuck here": that word becomes a candidate (it still needs a second signal for gold, rule 3). Also gives words per minute and pause count for the adult view (the same figures Leseband asks children to note). Why not a full frequency analysis instead of the models: hand-made spectral rules break on children's voices (higher pitch, shifted formants), and the phoneme models already work on the sound itself without Whisper's language bias. Simple signal features help with timing (pauses, sound length), not with telling sounds apart.

## 7. Timeline (platform schedule: hacking 12:00–17:00, presentations from 17:15)
| Clock | Milestone |
|---|---|
| 12:00 | Kickoff commit (assets, docs, tools) lands; agree the API contract |
| 12:45 | Each role has its first endpoint or screen running |
| 13:45 | End-to-end once |
| 14:45 | Feature freeze |
| 15:15 | Record the fallback video |
| 15:30 | Rehearse the demo twice in airplane mode |
| 16:15 | Repo public, under 50 MB, final code is the latest commit on `main` |
| 16:45 | Submit: repo + `HACKATHON.md` + PDF (+ video) |

## 8. Using an AI coding assistant
`CLAUDE.md` in this repo holds the rules (no child data, offline, tokens, phrase bank, feedback rules). Claude Code, Cursor and others read it automatically. Point your assistant at this file and `docs/motion-spec.md` before asking it for UI.
