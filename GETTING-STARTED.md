# Getting started: Lesefuchs at Local Hack (Fri 11 Dec 2026)

Read this first (10 min). Then the team brief (`docs/team-brief.md`) for flow, roles and the API contract.

## 1. What we build in one sentence
A child reads a page aloud to a felt fox in a sleeping forest, fully offline. The fox reads first, then listens. After the page, at most two tricky words glow gold and become a **Silbenzauber** (syllable practice with live feedback until the word is right). Every reread wakes the forest a bit more. Parents and teachers get a separate view.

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
```

## 4. Where everything is (after the 12:00 kickoff commit)
| Path | What | How to use |
|---|---|---|
| `assets/ui/tokens.css` | Design tokens: colours, type, spacing, motion | Import first. Use the variables, never raw hex |
| `assets/ui/fonts/` | Atkinson Hyperlegible Next (reading), Nunito (display), bundled | `tokens.css` imports `fonts.css`. Works offline |
| `assets/ui/sounds/` | Earcons (`tap`, `rec-start`, `rec-stop`, `syl-a/b`, `spell-done`, `glow-up`, `freed`) + ambience (`ambient-asleep`, `ambient-awake`, `wake-swell`) | `.ogg` for Chrome, `.m4a` for Safari |
| `assets/scene/` | Forest: stills `forest-0/1/2.jpg` (posters), loops `forest-N-loop.mp4`, wake transitions `forest-wake-1/2.mp4`, `intro.mp4` | See §5 |
| `assets/characters/` | Transparent loops (`.webm` VP9 alpha for Chrome, `.mov` HEVC alpha for Safari) + PNG stills: fox `listen` `read` `handover` `cheer` `freed`; `hedgehog-sleep`, `hedgehog-awake`, `squirrel` | See §5 |
| `assets/content/` | `texts.json` (11 texts in 4 reading levels, syllables), `phrases.json` (everything the fox says), `syllable-exceptions.json` | Fox lines come only from `phrases.json`, never free model text |
| `docs/design/` | Screen designs (Main, Reading, Spell, Freed, Parents) as HTML | Open in a browser; match layout and copy |
| `docs/motion-spec.md` | Every moment: what moves, how long, which sound, fox state machine | The frontend's source of truth |
| `docs/child-experience.md` | Tone, wording rules, feedback rules | Read before writing any copy |
| `docs/feedback-timing-evidence.md` | Why no live marking during page reading, why live feedback in Silbenzauber | For pitch questions |
| `tools/reading/` | Prepared analysis scripts (alignment, variant scoring) | Speech role starts here. List reused files in `HACKATHON.md` |

## 5. The living forest: how to put the scene together
**Primary: the multiplane scene** (`docs/multiplane-preview.html`, like Nighty Night or old Disney multiplane). Planes in `assets/scene/layers/`, each in an `asleep-` and `awake-` version with identical masks:
1. `*-back.webp` (distant forest), moves least (depth 0.4)
2. mist (CSS gradients, drifts, fades as the forest wakes)
3. `*-mid.webp` (ground, stump, trees), depth 1. **The fox and the hedgehog live inside this plane** with a soft contact shadow, so they move with the ground
4. fireflies (canvas, count grows with wake)
5. `*-near.webp` (nearest trunks, ferns, mushrooms), depth 2.2; it hides parts of the hedgehog, which makes the scene feel built, not stickered
6. a blue multiply grade that fades out

One number drives everything: `--w` from 0 (asleep) to 1 (awake). Each sentence read raises it a little (eased), so the forest wakes gradually while the child reads: awake layers fade in, mist clears, fireflies appear, characters warm up (CSS filter). Planes follow the pointer slightly and drift slowly; `prefers-reduced-motion` stops the movement. Copy the logic from the preview; it is about 40 lines.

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
- **After the page:** praise a specific action first (especially self-corrections), then at most 2 gold words. When the recogniser is unsure, say nothing negative.
- **Silbenzauber (single word):** live feedback is right here. Child tries → the syllable that went wrong glows and the child tries again → after 2 tries the fox reads it syllable by syllable, then whole → the child repeats it (counts as "with help") → the word returns once later.
- Gold is the only marking colour. No red, no scores, no „falsch“.

## 7. Timeline
| Clock | Milestone |
|---|---|
| 12:00 | Kickoff commit (assets, docs, tools) lands; agree the API contract |
| 13:00 | Each role has its first endpoint or screen running |
| 14:30 | End-to-end once |
| 15:30 | Feature freeze |
| 16:30 | Rehearse the demo twice in airplane mode |
| 17:00 | Submit: repo + `HACKATHON.md` + PDF + video |

## 8. Using an AI coding assistant
`CLAUDE.md` in this repo holds the rules (no child data, offline, tokens, phrase bank, feedback rules). Claude Code, Cursor and others read it automatically. Point your assistant at this file and `docs/motion-spec.md` before asking it for UI.
