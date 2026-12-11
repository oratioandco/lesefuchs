# The child's side: inviting, encouraging, never scolding (draft, 2026-12-09)

Tobias's brief: most children with LRS are insecure about reading aloud. The coach has to feel friendly and exciting for Grade 4–5 (about 9–11), take cues from Waldläufer, give honest feedback without punishing, and never feel babyish.

Built on Waldläufer's own invariants (its `CLAUDE.md`): mistakes never cost points or progress; syllables in two alternating colors (Reuter-Liehr); audio first; German children's-fantasy vocabulary, no gamer anglicisms; enchanted animals are freed, not defeated; success words are unambiguous.

## The core idea: the child reads *to* someone, not *for a test*

The felt fox is the child's friendly reading companion from the start: warm orange, holding a felt book. The spell lies on the forest, which starts dark and asleep, and a story read aloud wakes it. The child is the helper whose voice wakes the forest. Nobody else is listening: no classmates, no teacher, no score. (Decided 2026-12-10: no owl, and the fox is no longer under a spell.)

| Step | What the child experiences | What the system does |
|---|---|---|
| 1. Story page | The fox reads the page aloud first, a soft underline following each word, then says "Jetzt du." | TTS reads the text (repeated reading with a model reader) |
| 2. Reading to the fox | The child reads to the fox, which listens. No right/wrong marks while reading. Stuck for about 4–5 s: the fox whispers the word | Voice-activity ring; Whisper + aligner find tricky words and long pauses after the page |
| 3. Syllable spells | First the fox praises one concrete thing (e.g. a self-correction). Then at most 2 tricky words turn into spell cards in two colors (Ge · heim · nis). Live loop: the child tries → the syllable that went wrong glows, try again → after 2 tries the fox reads it syllable by syllable, then whole → the child repeats it → then rereads the sentence | pyphen splits syllables; words go into the Leitner practice list ("with help" vs "alone"); recognizer unsure → neutral praise, never "not yet" |
| 4. Once more | "Lies die Seite noch einmal. Dann wacht der Wald noch mehr auf." Each reread wakes the forest one glow level brighter. Progress shows without numbers | Compare reread 1 vs 3: fewer tricky words, faster |
| 5. Forest awake | After the last read the forest is fully awake and the fox celebrates: „Geschafft! Der Wald ist wach.“ | Session saved locally |

Rewards only add: spells collected, the forest wakes and grows brighter. Spells lose their syllable support as they are mastered (Waldläufer's fading prompt), so it gets harder by removing help, never by harder words.

The adult view (weekly check, words per minute, practice list, summary) is separate and behind a parent switch. The child never sees words-per-minute, accuracy or red marks.

**Evidence (2026-12-10):** delayed correction on connected text, immediate feedback on single-word drill, model reading before repeated reading: `research/feedback-timing-evidence.md`. Syllable colors on the whole page are only a temporary per-child aid that fades; coloring every page for everyone is unsupported: `research/lrs-landscape.md` (Severe LRS section). So the reading page is plain by default, with an adult switch "Silbenfarben" for children who need it.

## Screen rules (from the screen designs, 2026-12-09)

- Tricky words glow gold on the child's screen. Pauses are logged for the adult view only, never marked for the child.
- Syllable colors: blue #2F5F9E and amber #A0620B. No red anywhere on child screens.
- One term each: "Silbenzauber" for a word, "Zauberbuch" for the collection.
- Screen designs: https://claude.ai/artifact/567wSYzXjVoZr4emji3wfY (source in `pitch/design/project/`).

## Voice and tone rules (child-facing German)

- Address the child as "du". At most two short sentences.
- Name one concrete thing that went better. Praise effort and strategy, not talent.
- Never use "falsch", "Fehler", "leider", "aber" or "schlecht". Never repeat back what the child misread.
- Don't mention pauses or speed to the child as a problem. Only mention speed when it improved.
- Success is unambiguous: "Geschafft!" or "Richtig!".
- Every line is spoken (audio first). No baby talk, no exclamation-mark chains.

**Draft phrase bank** (code fills the word; the checked lines are in `assets/content-pack/phrases.json`):
- Start: „Ich lese dir die Seite zuerst vor. Dann bist du dran."
- Tricky word: „‚Geheimnis' war knifflig. Wollen wir es zusammen in Silben zaubern?"
- Better on the reread: „Beim zweiten Mal ging ‚Geheimnis' schon viel leichter."
- Faster: „Diesmal warst du deutlich schneller. Der Wald leuchtet heller."
- All smooth: „Alles flüssig gelesen. Geschafft!"
- End: „Geschafft! Der Wald ist wach."

Why a phrase bank and not the model: in our test (`setup/FEASIBILITY.md`), Qwen3-VL-4B wrote vague or wrong praise and missed a big speed-up. The code computes the fact; the bank says it in a voice we control. The model's jobs are photo → text, practice sentences and the adult tip.

## Name

"Lauschwald" is out. Tobias's shortlist (2026-12-09). A quick web search found no reading app with these names, but that is not a trademark check (DPMA, EUIPO).

| Option | For | Against |
|---|---|---|
| **Lesefuchs** | Fits the felt fox we already have; a fox is clever, a good companion for a child who feels slow | Common word in reading promotion (school contests, library clubs), hard to own |
| **Leselotte** | Warm, playful, sounds like a character's name; rhymes, easy to say for a child | Needs its own creature (Lotte the owl? the fox?) |
| **Leseratte** | Everyone knows the word | Means "bookworm": for a child with LRS it can sound like pressure or irony. Not recommended |
| **Antonia** | A real name, friendly | Too close to the Anton learning app. Out |

Recommendation: let the son choose between **Lesefuchs** and **Leselotte** when he records tonight or tomorrow. "Named by a 5th grader with LRS" is a pitch line in itself. The Waldläufer world stays the frame either way.

## Bilingual angle

Out of the pitch. Reading training here is German reading. German as a second language stays a later market (`angle-daz.md`), not part of the 2-minute story.
