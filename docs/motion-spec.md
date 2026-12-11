# Lesefuchs motion, highlights and character behavior (prepared 2026-12-09)

This is the spec Giovanni builds from on Friday. It is design only, with no app code. Colors and type: `research/design-system-brief.md`. Screens: https://claude.ai/artifact/567wSYzXjVoZr4emji3wfY. Assets: `assets/lesefuchs/` (fox, forest), `assets/ui/` (fonts, sounds), `assets/content-pack/` (texts, phrases).

## Principles
This replaces the older rule in `design-system-brief.md` ("no character animation on reading screens"): the characters are the point of Lesefuchs, so they may move beside the text, but the text itself stays still.

**Story (decided 2026-12-10):** the felt fox is the child's friendly reading companion from the start: warm orange, holding a felt book. The spell lies on the forest, which starts dark and asleep. The fox reads the page aloud first, then hands over and listens while the child reads. Each reread wakes the forest one glow level brighter. After the last reading the forest is fully awake and the fox celebrates. Nobody is freed. There is no owl.

1. **The text stays calm.** No motion inside the line the child is reading. Characters move beside the text, never over it.
2. **Motion only rewards or guides.** Nothing pulses, blinks or waits for attention.
3. **One thing moves at a time.** A new animation waits until the last one has finished.
4. **Sound never overlaps a voice or the microphone.** Earcons play only when TTS and recording are off.
5. **`prefers-reduced-motion`:** every movement becomes a 150 ms crossfade, and the character loops show their still frames.

## Tokens
```css
--ease-out: cubic-bezier(.2,.8,.2,1);      /* things arriving */
--ease-in-out: cubic-bezier(.4,0,.2,1);    /* state changes */
--ease-spring: cubic-bezier(.34,1.56,.64,1); /* only for spell success and the forest-awake moment */
--t-fast: 150ms; --t-base: 300ms; --t-slow: 600ms; --t-scene: 1200ms;
--gold: #E8B44A;            /* tricky-word glow */
--syl-a: #2F5F9E; --syl-b: #A0620B;
```

## The flow, screen by screen

| Moment | Text | Characters | Sound |
|---|---|---|---|
| **Start** | Title fades in (300 ms) | The forest is at level 0 (dark, asleep). Fox on the stump greets the child: `cheer` once, then `listen` loop | none |
| **Fox reads first** | Karaoke highlight: the current word gets a soft underline (gold at 40%, 150 ms transition). No color change on the letters | Fox crossfades to `read` (600 ms) and loops while the TTS reads | TTS voice only |
| **„Jetzt du“** | The underline fades out. The record button scales 0.9 → 1 (300 ms, ease-out) | Fox crossfades from `read` to `listen` (600 ms) as it hands over | `tap` when the button is pressed |
| **Child reads** | Static. **No live highlight**: we analyse after the reading, not while it happens | Fox `listen` keeps looping. A level meter in the button shows the microphone works (a ring that grows with volume), so the child knows it is listening | `rec-start` / `rec-stop` |
| **Analysis (4–7 s)** | Static | Fox `listen` keeps looping, so the wait feels like listening, not loading. No spinner | none |
| **Tricky words** | Each tricky word gets a gold glow, one after the other with 120 ms between them: background `--gold` at 25%, a 2 px gold underline, fade-in 300 ms. No red, no strikethrough, no shaking | Fox `cheer` once (the child read the whole page), then `listen` | none |
| **Silbenzauber** | The word lifts out of the line into a card (shared-element move, 600 ms, ease-in-out). It splits into syllables: the gaps open 0 → 0.3 em, the syllables color blue/amber in turn, 200 ms apart, timed to TTS reading the syllables | Fox `read` while the syllables are spoken, then `listen` | `syl-a`, `syl-b` with each syllable, but only if TTS reads them as a whole word afterwards (never under the voice) |
| **Child repeats** | The card waits. Record ring as above | Fox `listen` | rec ticks |
| **„Richtig!“** | The card stamps 1 → 1.08 → 1 (ease-spring, 300 ms), then flies into the Zauberbuch icon (600 ms) and the icon bounces once | Fox `cheer` | `spell-done` |
| **Reread → forest brighter** | The gold glows fade (300 ms) for a fresh reading | Forest crossfades to the next level (1200 ms). Fox briefly `cheer` | `glow-up` after the crossfade |
| **Forest awake** (event `freed`) | The text fades out | Forest at level 2, fully awake. Fox celebrates: `freed` loop, centred, scale 1 → 1.15 (1200 ms, ease-spring). A few gold sparkles (CSS particles, 1.5 s, then stop) | `freed` |
| **Adult view** | A separate screen behind the „Für Erwachsene“ link (teacher or parent). Plain cards, numbers count up once (600 ms). No characters | none | none |

## Character state machine

**Fox**

| From | Event | To |
|---|---|---|
| (start) | greeting | `cheer` (one loop, ~2 s) → `listen` |
| `listen` | TTS starts (the page or a word's syllables) | `read` |
| `read` | TTS done („Jetzt du“) | `listen` |
| `listen` | analysis done / spell correct / forest level up | `cheer` (one loop, ~2 s) → back to `listen` |
| any | last reading done (forest fully awake) | `freed` (stays) |

`fox-read` is the fox reading aloud from its felt book (loop and still in `assets/characters/`), with transitions `fox-read-to-handover`, `fox-handover-to-listen`, `fox-listen-to-cheer`, `fox-cheer-to-listen`, `fox-listen-to-read`. The filename `fox-freed` stays, but it now means the fox celebrating the awake forest. `fox-enchanted` and the owl loops are not used.

**Switching loops:** keep two `<video>` elements stacked and crossfade between them in 300–600 ms. Never swap the `src` of a playing video (it flashes). Preload every loop at start: they are small (12 fps, 512 px). Use `.webm` (VP9 alpha) in Chrome and `.mov` (HEVC alpha) in Safari: `<source>` order mov first, then webm.

## Highlight rules
- **Gold = tricky word.** It is the only marking color on the child's screen.
- Pauses and speed: never marked for the child. They appear only in the adult view.
- **Read-aloud karaoke timing:** Piper gives no word timings. Estimate each word's time from its syllable count (`texts.json`) scaled to the audio length. That is good enough for an underline.
- Words that are fixed by a reread lose their glow with a 300 ms fade, and the Silbenzauber card stays in the Zauberbuch.

## What not to build on Friday
Lip sync, any 3D, physics, a live highlight while the child reads, confetti on every action, background music.
