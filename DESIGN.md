# DESIGN.md: Lesefuchs UI in one page

The frontend's quick reference. Built on the day from these specs and the prepared assets; nothing here is app code. Deeper detail: `docs/motion-spec.md` (every moment, fox state machine), `docs/child-experience.md` (tone, feedback), `docs/design/*.dc.html` (the five screens, open in a browser), `docs/reference/multiplane-preview.html` (the scene).

## 1. The stage
One 16:9 stage, full-bleed forest. Everything for the child sits on top of it.

```
┌──────────────────────────────────────────────────────────────┐
│ [Lesefuchs]                                  [offline chip]  │  chrome: --overlay chips, --cream text
│  ┌───────────────────────────┐                               │
│  │ reading card (--paper)    │          fox on the stump     │  card: left, max 46ch, --shadow-card,
│  │ title                     │          (scene, never        │  --r-lg, --s6 padding; --scrim over forest
│  │ page text  .read          │           covered)            │
│  │                           │                               │
│  └───────────────────────────┘                               │
│                       ( ● record 64 px, --amber )            │  one main action, bottom center
└──────────────────────────────────────────────────────────────┘
```
- The text never moves, scales or animates. Characters move beside it.
- One animation at a time. While the mic records or TTS speaks: no sound, creatures pause.
- The adult view (teacher or parent) is a separate plain screen (`--bg`, `--ink`), reached by a small „Für Erwachsene“ link (teacher or parent), never from a child flow.

## 2. Screens and flow (designs in `docs/design/`)
| Step | Screen | Fox state | Scene | Child sees |
|---|---|---|---|---|
| Start | `Main` | intro clip, then `cheer` | asleep | story title, „Fuchs liest vor“ / „Ich lese selbst“ |
| Fox reads | `Reading` | `read` | asleep | karaoke underline (`.karaoke`) follows the TTS word timings |
| Handover | `Reading` | `read→handover`, then `handover` | | fox line „Jetzt du.“ (phrases.json) |
| Child reads | `Reading` | `handover→listen`, `listen` | **one lantern per sentence read** | plain text, mic ring shows volume. No marks |
| Thinking (2–5 s) | `Reading` | `listen` (ears up, small nod) | lanterns already lit stay on | no spinner; the fox „überlegt“. Start Whisper on finished sentences while the child still reads, so the wait after the last word stays short |
| After the page | `Reading` | `listen→cheer→listen` | | praise first (one measured fact), then max 2 words turn gold (`.tricky`, stagger 120 ms) |
| → auto-advance | | | | after ~2 s the orchestrator's next step (JSON) opens Silbenzauber for the first gold word by itself. No tap. No gold word → straight to reread |
| Silbenzauber | `Spell` | `listen` | | word in syllables (`.syl`, `--syl-a/b`), „Anhören“ / „Selbst sagen“, live feedback per syllable, max 2 tries, then the fox reads it |
| Reread | `Reading` | `handover`, `listen` | more lanterns per smoother sentence | reread line from phrases.json („Lies die Seite noch einmal. Dann wacht der Wald noch mehr auf.“). The orchestrator picks reread or freed |
| Done | `Freed` | `freed` | all lights on → clearing blooms | „Geschafft! Der Wald ist wach.“, words in the Zauberbuch |
| Adult view | `Parents` (design file) | – | – | wcpm, accuracy, practice words, „0 Byte gesendet“, „Lernverlaufsmessung, keine Diagnose“ |

## 3. Components (build these, in this order)
| Component | States | Tokens and classes |
|---|---|---|
| `ForestStage` | `wake(nLit)`, `bloom()` | layers in `assets/scene/layers/`, lantern positions and timings from the multiplane preview |
| `Fox` | `read` `handover` `listen` `cheer` `freed` | two stacked `<video>`s, transition clip `fox-A-to-B` at 1.8×, 200 ms crossfade; `.webm` Chrome, `.mov` Safari |
| `ReadingCard` | fox-reading, child-reading, review | `--paper`, `--shadow-card`, `--r-lg`, `.read` (28 px, `--measure` 46ch) |
| `Word` | plain, karaoke, tricky, syllables | `.karaoke`, `.tricky` (gold is the only marking color), `.syl` |
| `RecordButton` | idle, recording (ring = mic level), thinking | `--amber`, `--tap-main` 64 px, focus ring `--focus` |
| `FoxLine` | one line under or beside the fox | `--font-display`, text **only** from `assets/content/phrases.json` |
| `SpellCard` | syllables, listening, success, fox reads | `--syl-a/b`, `--ease-spring` only on success |
| `ParentPanel` | numbers, trend, words | `--bg`, `--ink`; sample data marked „Beispieldaten“ |
| `OfflineChip` | always visible | `--overlay`, „Offline · nichts verlässt das Gerät“ |

## 4. Sound
`assets/ui/sounds/`: earcons `tap`, `rec-start`, `rec-stop`, `syl-a/b`, `spell-done`, `glow-up` (one lantern), `freed`; ambience `ambient-asleep`, `ambient-awake`, `wake-swell` (bloom). Ambience at about 15 %. Nothing plays while the mic records or TTS speaks.

## 5. Rules that make it look designed
- Only token variables, never raw hex. Atkinson Hyperlegible Next for reading, Nunito for headings, buttons and the fox. Optional „Leicht lesen“ mode („Aa“ button on the reading card, `.read-easy`): Andika with wider letter and word spacing, see `docs/research/reading-fonts.md`.
- No red, no scores, no „falsch“, no streaks or points. Gold means „knifflig“, never „wrong“.
- The forest is the reward: progress shows as light, not numbers.
- `prefers-reduced-motion`: posters and PNG stills instead of loops, no flicker or sparks, crossfades 150 ms.
- Tap targets ≥ 48 px, focus always visible, everything reachable by keyboard.
