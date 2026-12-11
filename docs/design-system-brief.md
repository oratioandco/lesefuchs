# Design-system brief: playful, calm, readable (Klasse 5–7, LRS, bilingual)

Checked 2026-12-04. Builds on `winning-proposition.md`, `product-questions.md` §2 (no points, streaks, leaderboards; informational feedback), `angle-lrs.md` §3 (layout evidence, dyslexia-font myth) and §5 (Berlin Nachteilsausgleich), and doesn't repeat them. Labels: **[evidence]** = peer-reviewed study or meta-analysis; **[guideline]** = published standard or official guidance; **[expert]** = practitioner guidance or expert opinion without direct trial evidence; **[judgement]** = our design call; **[not verified]** = we couldn't check the primary source.

## TL;DR: the brief in 10 bullets
1. **"Game-like" = game *feel*, not game *economy*.** Rounded shapes, warm color, one character, satisfying micro-feedback and a visible path. No currency of any kind. Emotional design (pleasant color plus faces on shapes) gives small learning gains (d ≈ 0.3) in two meta-analyses, while irrelevant "seductive" extras cost about as much. So every playful element has to *carry information* (a hint state, progress, the word being read).
2. **Design for 10–13, not for "kids".** Children reject anything that looks "for babies", and teens resent condescension (NN/g). Aim for Duolingo or Nintendo, not preschool TV: flat illustration, confident type, no baby talk.
3. **Warm off-white canvas, dark-grey text, one reading column.** `#FBF6EC` background, `#1F2430` text (14.4:1). Warm backgrounds read faster than cool ones (Rello & Bigham 2017, n = 341) [evidence]. Avoiding pure black on pure white is BDA guidance [expert].
4. **Type: one plain sans-serif, self-hosted, large and airy.** Atkinson Hyperlegible Next for everything you read, plus an optional rounded display face for headings only. Task text 24 px (≈ 18 pt, Rello et al. 2013), UI text at least 18 px, line height 1.6, letter spacing +0.05 em with matching word spacing, at most 60 characters per line. A "more spacing" switch goes to WCAG 1.4.12 values and beyond. No dyslexia font. Fonts must be bundled, because the demo runs offline.
5. **Color has jobs, never decoration.** Indigo = act, violet = hint, green = done alone, amber-brown = "not yet" (no red errors), yellow = read-aloud highlight and celebration. der/die/das use **blue/red/green by DaF convention, but darkened and always printed as the word itself**, so color is never the only cue (WCAG 1.4.1). All text colors reach at least 4.9:1 on the canvas (we computed this).
6. **Big, forgiving targets.** At least 48 × 48 px for every control, 56 px for the main actions (mic, photo, hint), 8 px gaps. That's above WCAG 2.2 AA (24 px) and at Apple/Google size. Children often touch outside targets (Anthony et al. 2012). Every action can be undone, and "not yet" never punishes.
7. **One character, small, with a job.** It appears only when it says something: giving a hint, the "solved alone" moment, an empty state. It is silent and out of the way during reading. Pedagogical agents help a little, more in K-12 and more with on-screen text than narration (Schroeder et al. 2013), but the *method* does the work, not the character (Choi & Clark 2006).
8. **Motion is feedback, 150–400 ms, and switchable.** Micro-interactions confirm taps. The hint ladder fills, the fraction bar animates the actual operation, and one celebration of at most 1.2 s marks *mastery* ("solved alone"), never volume. `prefers-reduced-motion` gets fades only. Nothing loops and nothing flashes.
9. **Sound is opt-in and never competes with speech.** No background music. Short earcons (≤ 300 ms) only on tap, hint and "solved alone", and never while text-to-speech or the microphone is active. Mute is one tap away and remembered.
10. **Copy: Einfache Sprache, "du", one instruction per line, praise the strategy.** At most about 12 words per instruction, verbs first, icons always with a label, DE and EN written natively. Praise names what the child *did* ("Your trick: simplify first"), never who they *are* ("So clever!") (Mueller & Dweck 1998). Plain effort praise ("you worked hard") can backfire in early adolescence (Amemiya & Wang 2018).

---

## 1. Children's UX for ages 10–13

### What the research and guidance say
| Topic | Finding | Type | Design consequence |
|---|---|---|---|
| Age cues | Children are "acutely aware" of age cues. Content one grade off was rejected, and a 6-year-old called a site "for babies" because of its cartoons. Recommendation: target narrow age bands (Sherwin & Nielsen 2019, NN/g) | [expert, user research] | One visual register for 10–13. No preschool palette, no bouncy baby characters |
| Reading at 9–12 | Older children scan like adults and scroll. Text should match grade level. Children like animation and sound, while adults usually don't. Font size about 14 pt for young children, 12 pt for older (Sherwin & Nielsen 2019) | [expert] | Assume scanning. For LRS readers we go well above 12 pt (bullet 4) |
| Teens (13–17, n = 100) | Weaker reading skills, much lower patience, give up quickly and blame the site. Short sentences and white space, reading level about 6th grade or lower, no small text, no condescension, interactive beats "pointless multimedia" (Kendrick & Nielsen 2019, NN/g) | [expert, user research] | The oldest users in our band are early teens. Interactivity has to do something |
| Cognition | 7–11 year-olds are in Piaget's concrete-operational stage. Executive function is still developing. Give clear, specific instructions that state the goal, use familiar metaphors, prevent errors and make feedback explicit (Liu 2018, NN/g) | [expert] | One goal per screen ("Find the denominator"). Explicit, not subtle, feedback states |
| Touch | Children produce more intentional and unintentional touches *outside* onscreen targets than adults (Anthony et al. 2012, ITS) | [evidence] | Generous hit areas, padding counted as target, no tiny icons |
| Target size | WCAG 2.2 SC 2.5.8 (AA): at least 24 × 24 CSS px. SC 2.5.5 (AAA): 44 × 44. Apple: at least 44 × 44 pt. Android/Material: at least 48 × 48 dp with 8 dp gaps | [guideline] | Minimum 48 px, primary actions 56 px |
| Cognitive accessibility | W3C COGA "Making Content Usable" (Working Group Note, 2021), 8 objectives: help users understand, find, use clear content, avoid and correct mistakes, **focus**, not rely on memory, get help, personalise. Relevant patterns: clear words, keep text succinct, separate each instruction, white space, icons that help, let users control moving content, easy undo, no timeouts | [guideline, non-normative] | Our checklist for every screen (section 5) |
| Motivation | SDT: perceived autonomy and competence predict game enjoyment and continued play, and relatedness adds to it (Ryan, Rigby & Przybylski 2006). In a game-learning setting, manipulated competence and relatedness support raised need satisfaction, mood and performance (Sheldon & Filak 2007) | [evidence] | Autonomy: the child picks the task, the language and when to take a hint. Competence: visible ladder and path, and "solved alone" names the skill. Relatedness: the character's warm tone, plus the opt-in parent moment from `product-questions.md` §2 |
| Praise | Fifth graders praised for intelligence persisted less, enjoyed tasks less and performed worse after failure than those praised for effort (Mueller & Dweck 1998). Praise helps when it is sincere, attributes success to controllable causes, supports autonomy and avoids social comparison (Henderlong & Lepper 2002). Effort-only praise often stops working or backfires by adolescence, because it can imply low ability (Amemiya & Wang 2018) | [evidence / review] | Praise the **strategy** and the **result**, specifically. Never "smart", and not bare "you tried hard" |

### Dark patterns and children's codes (benchmarks, not necessarily binding on us)
- **UK Age Appropriate Design Code, Standard 13 (nudge techniques)** [guideline]: no nudges toward less privacy, such as a big bright "yes" next to a faint "no", positive/negative framing, or one-click low privacy against many-click high privacy. Pro-privacy and **wellbeing nudges (breaks, pause and save) are encouraged**. For 10–12: high privacy by default, and explain risk when a child tries to change it. The page doesn't mention streaks.
- **EU Commission guidelines on Art. 28 DSA (14 July 2025)** [guideline, non-binding]: switch off by default features that drive excessive use (streaks, autoplay, push notifications), and remove persuasive design aimed mainly at engagement, such as infinite scroll, artificially timed notifications and **virtual rewards**. Applies to online platforms accessible to minors. **A local app without user-to-user hosting is probably not an "online platform"** [our reading], but the list is the best current definition of what *not* to build.
- **What this means for us** [judgement]: no notifications, no "come back" nudges, no session timer pressure, no unlock gates, no variable rewards. A "pause" that saves state, and an end-of-session screen that suggests stopping ("Enough for today?") rather than one more task.

---

## 2. Dyslexia-friendly UI: evidence vs guidance
`angle-lrs.md` §3 covers the studies on size, spacing, sans-serif/roman, line spacing and the font and overlay myths. This adds the guidance layer and what's missing.

| Item | Status | Source | Our setting |
|---|---|---|---|
| Larger text | **[evidence]** | Rello et al. 2013 (18 pt recommended); Rello & Baeza-Yates 2015 (larger text read faster, with and without dyslexia) | Task text 24 px, UI at least 18 px |
| Extra letter spacing **with** word spacing | **[evidence, modest]** | Zorzi et al. 2012; Galliussi et al. 2020 (letter spacing without word spacing slowed reading); in `angle-lrs.md` | +0.05 em letters, +0.16 em words by default. The "more spacing" switch gives 0.12 / 0.32 em |
| Sans-serif, roman, no italics | **[evidence]** | Rello & Baeza-Yates 2016 (italic slower) | No italics anywhere. Emphasis = bold or color background |
| Warm, non-white background | **[evidence, one large study]** | Rello & Bigham 2017, ASSETS, n = 341 (89 with dyslexia): peach, orange and yellow backgrounds read faster than blue, blue-grey and green, for readers with and without dyslexia | Warm off-white canvas. This is **not** the coloured-overlay myth: it helped everyone, and we don't claim a dyslexia effect |
| Avoid pure black on pure white | **[expert]** | BDA style guide (2018, quoted by Smashing Magazine 2021) | `#1F2430` on `#FBF6EC` |
| Letter spacing ≈ 35% of average letter width; word spacing ≥ 3.5 × letter spacing; line spacing 1.5 | **[expert]** | BDA style guide 2018, as quoted in Smashing Magazine 2021; Dyslexia Scotland gives 30–35% of font size and 1.5 line spacing | Basis for the "more spacing" switch, not the default (very wide spacing breaks words up, per Dyslexia Scotland) |
| Line length about 50–75 characters, shorter can help | **[expert]** | Dyslexia Scotland | `max-width: 60ch` for reading, 45ch on narrow screens |
| Left-aligned, no justification | **[expert]** | Dyslexia Scotland; WCAG 1.4.8 (AAA) | `text-align: left` everywhere |
| Avoid underline, ALL CAPS | **[expert]** | Commonly attributed to the BDA guide **[not verified against the 2023 PDF]** | Buttons look like buttons, emphasis is bold, and the active read-aloud word gets a background highlight, not an underline |
| Chunking, short paragraphs, clear headings | **[expert]**; also a Berlin Nachteilsausgleich measure ("Markierung von Textabschnitten") | Dyslexia Scotland (sentences ≤ 25 words, paragraphs ≤ 5 lines); COGA 4.4.9 / 4.4.10 | One step per card, at most 3 short lines per hint |
| Text spacing must not break | **[guideline]** | WCAG 2.2 SC 1.4.12 (AA): line height 1.5, paragraph spacing 2×, letter 0.12 em, word 0.16 em without loss of content | Test the "more spacing" mode against this |
| Read-aloud word highlight | **[evidence, indirect]** | Signalling meta-analyses: retention g = 0.53, transfer g = 0.33, lower cognitive load (Schneider et al. 2018, 103 studies). TTS with or without highlighting beats silent reading (Keelor et al. 2023, in `angle-lrs.md`) | Yellow background on the spoken word, text color unchanged |
| User choice of settings | **[guideline]** | COGA objective 8 (adaptation and personalisation) | Settings sheet: text size, spacing, sound, motion, language |

**BDA 2023 Style Guide:** the PDF (`cdn.bdadyslexia.org.uk/.../BDA-Style-Guide-2023.pdf`) returned 403, and the web page returned 404. Every BDA figure above comes from the 2018 edition via secondary sources. **The 2023 wording is not verified.**

---

## 3. "Game-like" without gamification mechanics

### What helps, what hurts (evidence)
| Element | Evidence | Verdict for us |
|---|---|---|
| **Emotional design** (pleasant colors, anthropomorphic faces on graphics) | Brom, Stárková & D'Mello 2018 (33 samples, N = 2,924): retention d = 0.39, comprehension d = 0.32, transfer d = 0.33, intrinsic motivation d = 0.26, liking only d = 0.11. Replication by Wong & Adesope 2020: retention g = 0.35, transfer g = 0.27, comprehension g = 0.29, intrinsic motivation g = 0.15, perceived difficulty g = −0.21. Plass et al. 2013: round, face-like shapes and warm color induced positive emotion | **Use it.** Warm palette, rounded shapes, a friendly face on the *instructional* graphic (for example, a small face on the fraction bar's end cap) [judgement on the specific application] |
| **Seductive details** (interesting but irrelevant extras) | Rey 2012 (39 effects): small-to-medium harm to retention, medium harm to transfer. Sundararajan & Adesope 2020: confirms the harm, moderated by image type, pacing, language and subject. Eitel et al. 2018: harm mediated by extraneous load, and smaller when learners know the detail is irrelevant | **Don't add** fun facts, background animations near the task, or decorative scenes beside the text |
| **Decorative pictures** (7th–8th graders) | Lenzner, Schnotz & Müller 2013: barely looked at after initial orientation, improved mood, alertness and calmness, reduced perceived difficulty, neither helped nor harmed learning overall. But they **weakened the benefit of instructional pictures**, especially with low prior knowledge | Decoration only on non-task screens (start, end, empty states). Task screens show only task, hint and instructional visual |
| **Contextual animation in a learning game** (Grade 3–4, N = 134) | Javora et al. 2021: children strongly preferred it and rated it more attractive (d = 1.11). No difference in enjoyment or learning, small borderline attention difference | Ambient animation buys attractiveness, not learning. Spend it on the start screen and celebration, not the task |
| **Pedagogical agent / mascot** | Lester et al. 1997: "persona effect" (an animated agent raised perceived helpfulness). Schroeder, Adesope & Gilbert 2013 (43 studies, n = 3,088): small but significant effect, larger for K-12, and on-screen text beat narration. Davis, Park & Vincent 2022: embodied agents increase learning, with limits depending on design and content. Choi & Clark 2006: an agent was no better than an arrow plus voice, so the instructional method matters, not the medium | **One character, used as a messenger.** Hint text appears in its speech bubble (text, not extra narration). It doesn't move while the child reads |
| **Rewards in educational games** | Ronimus et al. 2013 (GraphoGame, Grade 1–2, N = 138): a reward system lengthened sessions only at first, and the effect "vanished after a few sessions". Filsecker & Hickey 2014 (Grade 5): rewards in a feedback-rich game didn't undermine motivation, and conceptual gains were larger. So the evidence is mixed. Combined with Deci et al. 1999 and the hint-gaming argument in `product-questions.md` §2, we stay with no rewards | Novelty fades. Rely on feedback and visible progress instead |
| **Sound / music** | Background music: adults, null overall, but it disturbs reading (Kämpfe et al. 2010). Learners overall: small positive d = 0.31, age may moderate, music **before** the test helped most (de la Mora Velasco et al. 2023). Children like sound (NN/g 2019) | No music during tasks (it competes with TTS and reading). Short earcons only |

### What makes software *feel* like a game, without an economy [expert / judgement]
The literature on "juice" and game feel is mostly practitioner writing, and we found no controlled study of micro-interactions with children (see Not verified). We treat these as design craft:
- **Responsiveness:** every tap answers within 100 ms (press-down scale 0.96, color shift). A pending model call shows a living state (pulsing dots or the character "thinking"), never a frozen screen.
- **Physicality:** cards slide in from where they're triggered, the hint ladder fills like a gauge, and the fraction bar's parts *split* and *recombine* to show the actual operation (instructional animation, not decoration).
- **A world, not a list:** the skill path (practiced → alone → secure) drawn as a short trail with three stones per topic. It's a map of *your* record, with nothing to unlock and nothing to buy.
- **A moment:** one celebration on "solved alone": the character reacts, a short confetti burst in brand colors, and a sentence naming the strategy. Not for "solved with help", which gets a calm, factual acknowledgment. Not for volume.
- **Craft signals:** consistent rounded geometry (Duolingo-style "everything has rounded corners"), a limited palette, thick strokes, one illustration style.

### Safe for LRS and attention difficulties [judgement based on the evidence above]
- **Reading screens are calm zones:** no motion except the read-aloud highlight, no character animation, no sound except the voice.
- **Motion only in response to the child,** with nothing autoplaying for more than 5 s (WCAG 2.2.2) and nothing flashing more than 3 times a second (WCAG 2.3.1).
- **One focal point per screen,** with the task always visible (no modal hiding the task while a hint is open: the hint docks *below* the task).
- **Reduced-motion mode** for those who choose it or have the OS setting.
- **No time limits, no timers, no countdowns** (COGA 4.5.9).
- Children with ADHD vary in how distraction affects them (van Mourik et al. 2007 found distraction is not always distracting). We don't design for ADHD specifically and don't claim to.

---

## 4. Reference products (learn from, don't copy)
| Product | What works visually for this age | Avoid | Source |
|---|---|---|---|
| **Duolingo** (visual language only) | Flat, rounded, few shapes, few colors, characters built from one or two basic shapes, expressive asymmetric mouths. Fast to produce, legible at small size | Streaks, hearts, leagues, notification pressure: exactly what the DSA guidelines list | design.duolingo.com/illustration; blog "Shape language" |
| **ANTON** (Berlin, Klasse 1–10) | Known to German children and schools, free and ad-free core. Plain task layout | Avatar and game unlocks behind the paid Plus plan (avatar features and more games). Reward-system details not verified | App Store; appgefahren |
| **Khan Academy Kids** (2–8) | No ads, no in-app purchases, no child data collected. A narrator character (Kodi Bear) encourages a retry after errors. Developed with Stanford learning experts | Too young in look for 10–13 (age cues) | khanacademy.org/kids; Khan blog |
| **Endless Reader** (Originator) | Words animate their *meaning* (the "dog" wags its tail): animation that carries content. "No high scores, failures, limits or stress" | Preschool register | App Store listing |
| **Toca Boca** | Toys, not games: open-ended, no in-app purchases or ads, playtested with children throughout | Open-endedness doesn't fit a homework task | Toca Boca magazine; Kidscreen 2014 |
| **Prodigy** | Fantasy-world framing kept children engaged | The 2021 complaint to the FTC (22 groups led by CCFC/Fairplay): 16 membership ads and 4 maths problems in 19 minutes of play, visible membership status creating social pressure. Outcome not found | Fairplay complaint; EdWeek 2021 |
| **GraphoGame** | Simple, single-skill screens | The effect came from adult involvement, not the game (`product-questions.md` §2). Rewards' engagement effect faded (Ronimus et al. 2013) | — |
| **Lexplore** | Screening via eye tracking, a reminder of where *not* to go (`product-questions.md` §3) | Diagnostic claims | — |

---

## 5. Design-system brief (implementable in 6 hours)

### 5.1 Tokens (CSS variables)
All contrast ratios computed by us (WCAG 2 formula) against `--bg`.

```css
:root {
  /* canvas */
  --bg: #FBF6EC;          /* warm off-white (Rello & Bigham 2017) */
  --surface: #FFFDF8;     /* cards */
  --line: #E7DECD;        /* borders, dividers (decorative, not text) */
  /* text */
  --ink: #1F2430;         /* 14.4:1 */
  --ink-muted: #4A5163;   /* 7.4:1, secondary text only */
  /* roles */
  --act: #3346D3;         /* primary actions; white text on it 7.1:1 */
  --hint: #6B3FD4;        /* hint ladder, character bubble border; 5.9:1 */
  --alone: #17734A;       /* "solved alone", skill secure; 5.4:1 */
  --notyet: #A4501A;      /* "not yet" (no red error state); 5.2:1 */
  --sun: #FFC23D;         /* celebration, fills: decorative only (1.5:1, never text) */
  --highlight: #FFE08A;   /* read-aloud word background; ink on it 12.0:1 */
  --focus: #1F2430;       /* 3 px focus ring + 2 px offset */
  /* articles (DaF convention: der blue, die red, das green), darkened for text */
  --der: #0B5FB0;         /* 6.0:1 */
  --die: #B8361E;         /* 5.4:1 */
  --das: #0E7A55;         /* 5.0:1 */
  /* type */
  --font-read: "Atkinson Hyperlegible Next", system-ui, sans-serif;
  --font-display: "Nunito", var(--font-read);   /* headings only, optional */
  --fs-task: 1.5rem;      /* 24 px: task text being read */
  --fs-body: 1.125rem;    /* 18 px: UI text minimum */
  --fs-h1: 2rem; --fs-h2: 1.5rem; --fs-small: 1rem; /* 16 px floor, labels only */
  --lh: 1.6;
  --ls: 0.05em; --ws: 0.16em;           /* default */
  --ls-wide: 0.12em; --ws-wide: 0.32em; /* "more spacing" switch */
  --measure: 60ch;
  /* space (4-px base) */
  --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px; --s5: 24px; --s6: 32px; --s7: 48px; --s8: 64px;
  /* radii */
  --r-sm: 8px; --r-md: 16px; --r-lg: 24px; --r-pill: 999px;
  /* targets */
  --tap: 48px; --tap-main: 56px;
  /* elevation: soft, warm */
  --shadow-1: 0 1px 2px rgb(60 40 10 / .08), 0 2px 6px rgb(60 40 10 / .06);
  --shadow-press: 0 0 0 rgb(0 0 0 / 0);
  /* motion */
  --t-fast: 150ms; --t-mid: 250ms; --t-slow: 400ms; --t-celebrate: 1200ms;
  --ease-out: cubic-bezier(.2,.8,.2,1);
  --ease-spring: cubic-bezier(.34,1.56,.64,1); /* small overshoot, taps and card entry */
}
.spacing-wide { --ls: var(--ls-wide); --ws: var(--ws-wide); --lh: 1.8; }
@media (prefers-reduced-motion: reduce) {
  :root { --t-fast: 1ms; --t-mid: 120ms; --t-slow: 120ms; --t-celebrate: 0ms; }
  * { animation: none !important; } /* keep opacity transitions via --t-mid */
}
.read { font: var(--fs-task)/var(--lh) var(--font-read); letter-spacing: var(--ls);
        word-spacing: var(--ws); max-width: var(--measure); text-align: left; }
```

**Color-blind check (ours, Machado 2009 simulation, CIELAB ΔE):** der/die/das stay distinct under deuteranopia (ΔE 38–101) and protanopia (die–das ΔE 20, the weakest pair). Under tritanopia der–das drops to ΔE 14. Red-green deficiency affects about 8% of European men and 0.4% of women (Birch 2012). **Rule: the article is always printed as a word in the badge** ("der Nenner"), so color is redundant and not the only cue (WCAG 1.4.1). Color coding for German gender is a classroom convention with weak evidence: one study found a delayed-test advantage for color coding (Arzt & Kost 2016), and the largest one (n = 283) found **images coding meaning and gender together** worked best (Dias de Oliveira Santos 2015). Color is a cheap hint, not a method [judgement].

### 5.2 Type
- **Atkinson Hyperlegible Next** (Braille Institute, SIL Open Font License): designed to keep confusable letters (I/l/1, O/0) apart [designer claim, not dyslexia evidence]. Alternatives: Lexend or Andika. Lexend's reading-fluency claims are not independently replicated [not verified].
- **Bundle the font files** in the app (`/public/fonts`, `@font-face`). The airplane-mode demo can't load Google Fonts.
- **Weights:** 400 for reading, 700 for emphasis and buttons. No italics, no light weights, no ALL CAPS labels (sentence case everywhere).
- **Scale:** 16 / 18 / 24 / 32 px. Nothing below 16 px. Headings at most 2 steps up.

### 5.3 Layout
- One column. The task stays pinned at the top, and hints, word cards and visuals dock below it. No modal covers the task.
- Laptop first (family laptop, 13–16"): content max 720 px wide, centred. Touch and mouse both work.
- Generous white space: 24 px between cards, 16 px inside.

### 5.4 Motion rules
| Use | Duration | Easing | Reduced motion |
|---|---|---|---|
| Button press / tap feedback | 150 ms | spring (scale 0.96 → 1) | color change only |
| Card enter (hint, word card) | 250 ms | ease-out, 8 px slide + fade | fade 120 ms |
| Hint-ladder dot fill, path stone fill | 400 ms | ease-out | instant |
| Fraction-bar split / recombine (instructional) | 400–600 ms per step, child-triggered, replayable | ease-in-out | step-by-step static frames with a "next" button |
| Read-aloud highlight | follows the audio | none (instant jump) | unchanged (it carries information) |
| "Solved alone" celebration | ≤ 1,200 ms, once | spring | static badge plus sentence |
Rules: nothing loops, nothing autoplays > 5 s (WCAG 2.2.2), no flashes (2.3.1), motion from interactions can be turned off (2.3.3, AAA). Durations follow common platform motion guidance [expert], not trials.

### 5.5 Sound rules [judgement + evidence above]
- **On by default but quiet,** because children like sound (NN/g). Mute toggle in the header, remembered.
- Three earcons only: tap (soft click, ≤ 80 ms), hint opened (two-note rise), solved alone (short chord, ≤ 600 ms). Made from the same instrument family.
- **Never during TTS or while the microphone listens.** Duck or skip.
- No background music, no voice-over by the character (it speaks in text; the TTS voice reads only the task and hints on request).

### 5.6 Character and illustration
- **One companion, non-human, age-neutral** (for example, a round "Lern-Lampe" lamp or a fox built from 2–3 shapes): big readable expression, no babyish proportions. Flat, rounded, a few brand colors, thick strokes. Duolingo's shape rules are a good model for *how*, not *what*.
- **Four poses only** (feasible for 6 hours, can be SVG): neutral, thinking (model working), pointing (hint), happy (solved alone). Static SVG, pose swap with a 150 ms crossfade.
- Appears: start screen, hint bubble, loading, "solved alone", empty states. Hidden: reading mode, voice answer.
- **No emotion detection, no "sad" character** when the child is wrong. The AI Act angle on emotion inference is in `product-questions.md` §3.
- Decorative illustration only on start and end screens (Lenzner et al. 2013).

### 5.7 Components and states
| Component | States | Notes |
|---|---|---|
| `PhotoCapture` | idle · camera · captured · reading (spinner + character "thinking") · error (camera blocked) | 56 px shutter |
| `TaskPicker` | tasks outlined · hover/focus · selected · reading text | Tap one task. The outline uses `--act` with a 3 px stroke |
| `ReadAloudText` | idle · playing (word highlighted) · paused · ended | Play/pause 56 px. Tap a word = open the word card. Speed 0.8× / 1× |
| `WordCard` | closed · open · speaking | DE word with article badge (`--der/--die/--das` + the article as text), EN translation, example, 🔊 button. Article from a lookup table |
| `HintLadder` | 0–3 dots: unused · current · used. Steps: locked (not yet asked) · open | Dots fill *downward* as less help is needed. "Show solution" is the last step, visually quieter |
| `HintBubble` | entering · shown · read aloud | Character pointing + max 3 lines |
| `FractionBar` | static · splitting · recombined · labeled | Instructional animation, child-triggered |
| `MicButton` | idle · listening (ring pulse 1 s, the only loop, while active) · processing · heard (transcript shown) · error (no mic / not heard) | 56 px. Shows the transcript so the child sees they were understood |
| `AnswerFeedback` | not yet (`--notyet`, names *what* to look at) · solved with help (calm, factual) · solved alone (celebration) | No red, no ✗ |
| `SkillPath` | stone: empty · practiced · alone · secure | Three stones per topic. Nothing locked |
| `PrivacyOutbox` | empty ("nothing leaves your device") · pending query shown · blocked offline | Always visible in the header as a small badge |
| `ExamModeToggle` | off · on (hints hidden, word card only) | |
| `LangToggle` | DE · EN | Always visible, pill toggle |
| `SettingsSheet` | text size (3 steps) · spacing (normal / more) · sound on/off · motion on/off | |
| `Button` | default · hover · pressed · focus-visible · disabled · loading | Min 48 px, icon + label always |

### 5.8 Tone of voice
**Rules** [expert, from COGA, NN/g and the praise research]:
- **German: Einfache Sprache, not Leichte Sprache** (Leichte Sprache is for adults with intellectual disability and would read as babyish to this age) [judgement]. "Du", short main clauses, verbs early, one instruction per line, no nested clauses, no diminutives.
- **English: plain, warm, contractions, "you".** Written natively, not translated from German.
- **About 12 words maximum per instruction, 3 lines maximum per hint.**
- **Praise the strategy and the result, specifically.** No "genius" or "so smart", no bare "you tried hard".
- **"Not yet", never "wrong".** Say what to look at.
- **Never shame for hints.** Asking for help is a normal step.
- **Watch the German collision:** *Tipp* (hint) vs *tippen* (tap) look almost alike to LRS readers. "Tipp" is reserved for hints; for selecting, say "auswählen".

**Examples** (DE and EN written separately from the same intent; German checked with writing-studio (`--lang de`) and a cold native-speaker review on 2026-12-04, fixes applied):

| Moment | Deutsch | English |
|---|---|---|
| Start | Mach ein Foto von deiner Aufgabe. | Take a photo of your task. |
| Pick a task | Welche Aufgabe ist dran? Wähl sie aus. | Which task are you on? Pick it. |
| Read aloud | Vorlesen | Read it to me |
| Hint button | Tipp | Hint |
| Next hint | Noch ein Tipp | Another hint |
| Not yet | Noch nicht ganz. Schau dir den Nenner genau an. | Not quite. Take a closer look at the denominator. |
| Solved with help | Mit zwei Tipps gelöst. | Solved with two hints. |
| Solved alone | Das hast du allein gelöst. Dein Trick: erst kürzen, dann rechnen. | You solved that on your own. Your trick: simplify first, then work it out. |
| Listening | Ich höre zu … | Listening… |
| Didn't hear | Ich habe dich nicht verstanden. Noch mal? | I didn't catch that. Try again? |
| Privacy (empty) | Nichts verlässt dein Gerät. | Nothing leaves your device. |
| Privacy (query goes out) | Das geht ins Internet: „Bruchrechnung Erklärvideo“ | Going online: “fractions explainer video” |
| End of session | Genug für heute? | Done for today? |
| **Avoid** | „Super!!! Du bist so schlau!“, „Falsch!“, „Fleißig, fleißig!“ | "Awesome!!! You're so smart!", "Wrong!", "Great effort!" (as the only feedback) |

### 5.9 Six-hour build plan for the design layer [judgement]
1. **0:00–0:30** `tokens.css` (above) + bundled fonts + `Button`, `Card`.
2. **0:30–2:00** `ReadAloudText`, `WordCard`, `HintLadder`/`HintBubble`: the demo's core.
3. **2:00–3:00** `MicButton`, `AnswerFeedback`, `FractionBar` (CSS grid of segments + transforms).
4. **3:00–3:30** character: 4 SVG poses (draw before Friday).
5. **3:30–4:00** `PrivacyOutbox`, `LangToggle`, `SettingsSheet` (toggles `.spacing-wide`, mute, reduced motion).
6. Celebration: CSS-only confetti (12 absolutely positioned spans) or `canvas-confetti` bundled locally. Skip if late.
**Before Friday:** draw the character, cut the three earcons (CC0), pick the final font file, and test the palette on the M1 screen in daylight.

---

## Sources

### Studies
- Amemiya, J., Wang, M.-T. (2018). Why effort praise can backfire in adolescence. *Child Development Perspectives* 12. https://doi.org/10.1111/cdep.12284
- Anthony, L., Brown, Q., Nias, J., Tate, B., Mohan, S. (2012). Interaction and recognition challenges in interpreting children's touch and gesture input on mobile devices. *ACM ITS '12*, 225–234. https://doi.org/10.1145/2396636.2396671
- Arzt, J., Kost, C. R. (2016). Effect of different teaching techniques on the acquisition of grammatical gender by beginning German second language learners. *Die Unterrichtspraxis/Teaching German* 49. https://doi.org/10.1111/tger.10207
- Birch, J. (2012). Worldwide prevalence of red-green color deficiency. *JOSA A* 29, 313. https://doi.org/10.1364/JOSAA.29.000313
- Brom, C., Stárková, T., D'Mello, S. K. (2018). How effective is emotional design? A meta-analysis on facial anthropomorphisms and pleasant colors during multimedia learning. *Educational Research Review* 25, 100–119. https://doi.org/10.1016/j.edurev.2018.09.004
- Choi, S., Clark, R. E. (2006). Cognitive and affective benefits of an animated pedagogical agent for learning English as a second language. *Journal of Educational Computing Research* 34. https://doi.org/10.2190/A064-U776-4208-N145
- Davis, R. O., Park, T., Vincent, J. (2022). A meta-analytic review on embodied pedagogical agent design and testing formats. *Journal of Educational Computing Research* 61(1), 30–67. https://doi.org/10.1177/07356331221100556
- de la Mora Velasco, E., Chen, Y., Hirumi, A., Bai, H. (2023). The impact of background music on learners: A systematic review and meta-analysis. *Psychology of Music*. https://doi.org/10.1177/03057356231153070
- Dias de Oliveira Santos, V. (2015). Can colors, voices, and images help learners acquire the grammatical gender of German nouns? *Language Teaching Research* 19(4), 473–498. https://doi.org/10.1177/1362168814558838
- Eitel, A., Bender, L., Renkl, A. (2019). Are seductive details seductive only when you think they are relevant? *Applied Cognitive Psychology* 33(1). https://doi.org/10.1002/acp.3479
- Filsecker, M., Hickey, D. T. (2014). A multilevel analysis of the effects of external rewards on elementary students' motivation, engagement and learning in an educational game. *Computers & Education* 75, 136–148. https://doi.org/10.1016/j.compedu.2014.02.008
- Henderlong, J., Lepper, M. R. (2002). The effects of praise on children's intrinsic motivation: A review and synthesis. *Psychological Bulletin* 128(5), 774–795. https://doi.org/10.1037/0033-2909.128.5.774
- Javora, O., Hannemann, T., Volná, K., Děchtěrenko, F., Tetourová, T., Stárková, T., Brom, C. (2021). Is contextual animation needed in multimedia learning games for children? An eye tracker study. *Journal of Computer Assisted Learning* 37, 305–318. https://doi.org/10.1111/jcal.12489
- Kämpfe, J., Sedlmeier, P., Renkewitz, F. (2011). The impact of background music on adult listeners: A meta-analysis. *Psychology of Music* 39. https://doi.org/10.1177/0305735610376261
- Lenzner, A., Schnotz, W., Müller, A. (2013). The role of decorative pictures in learning. *Instructional Science* 41, 811–831. https://doi.org/10.1007/s11251-012-9256-z
- Lester, J. C., Converse, S. A., Kahler, S. E., Barlow, S. T., Stone, B. A., Bhogal, R. S. (1997). The persona effect: Affective impact of animated pedagogical agents. *CHI '97*. https://doi.org/10.1145/258549.258797
- Machado, G. M., Oliveira, M. M., Fernandes, L. A. F. (2009). A physiologically-based model for simulation of color vision deficiency. *IEEE TVCG* 15(6). (Matrices used for our check; paper not re-fetched.)
- Mueller, C. M., Dweck, C. S. (1998). Praise for intelligence can undermine children's motivation and performance. *Journal of Personality and Social Psychology* 75(1), 33–52. https://doi.org/10.1037/0022-3514.75.1.33
- Plass, J. L., Heidig, S., Hayward, E. O., Homer, B. D., Um, E. (2014). Emotional design in multimedia learning: Effects of shape and color on affect and learning. *Learning and Instruction* 29. https://doi.org/10.1016/j.learninstruc.2013.02.006
- Rello, L., Bigham, J. P. (2017). Good background colors for readers: A study of people with and without dyslexia. *ASSETS '17*. https://doi.org/10.1145/3132525.3132546
- Rello, L., Baeza-Yates, R. (2015). How to present more readable text for people with dyslexia. *Universal Access in the Information Society*. https://doi.org/10.1007/s10209-015-0438-8
- Rey, G. D. (2012). A review of research and a meta-analysis of the seductive detail effect. *Educational Research Review* 7(3), 216–237. https://doi.org/10.1016/j.edurev.2012.05.003
- Ronimus, M., Kujala, J., Tolvanen, A., Lyytinen, H. (2014). Children's engagement during digital game-based learning of reading: The effects of time, rewards, and challenge. *Computers & Education* 71, 237–246. https://doi.org/10.1016/j.compedu.2013.10.008
- Ryan, R. M., Rigby, C. S., Przybylski, A. (2006). The motivational pull of video games: A self-determination theory approach. *Motivation and Emotion* 30, 344–360. https://doi.org/10.1007/s11031-006-9051-8
- Schneider, S., Beege, M., Nebel, S., Rey, G. D. (2018). A meta-analysis of how signaling affects learning with media. *Educational Research Review* 23. https://doi.org/10.1016/j.edurev.2017.11.001
- Schroeder, N. L., Adesope, O. O., Gilbert, R. B. (2013). How effective are pedagogical agents for learning? A meta-analytic review. *Journal of Educational Computing Research* 49(1), 1–39. https://doi.org/10.2190/EC.49.1.a
- Sheldon, K. M., Filak, V. (2008). Manipulating autonomy, competence, and relatedness support in a game-learning context. *British Journal of Social Psychology* 47. https://doi.org/10.1348/014466607X238797
- Sundararajan, N., Adesope, O. (2020). Keep it coherent: A meta-analysis of the seductive details effect. *Educational Psychology Review* 32, 707–734. https://doi.org/10.1007/s10648-020-09522-4
- van Mourik, R., Oosterlaan, J., Heslenfeld, D. J., Konig, C. E., Sergeant, J. A. (2007). When distraction is not distracting: A behavioral and ERP study on distraction in ADHD. *Clinical Neurophysiology* 118. https://doi.org/10.1016/j.clinph.2007.05.007
- Wong, R. M., Adesope, O. O. (2021). Meta-analysis of emotional designs in multimedia learning: A replication and extension study. *Educational Psychology Review* 33, 357–385. https://doi.org/10.1007/s10648-020-09545-x
- Studies cited via `angle-lrs.md` and `product-questions.md` (Rello et al. 2013, Zorzi et al. 2012, Galliussi et al. 2020, Rello & Baeza-Yates 2016, Keelor et al. 2023, Deci et al. 1999) are referenced there.

### Guidelines and standards
- W3C, WCAG 2.2, SC 2.5.8 Target Size (Minimum): https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- W3C, WCAG 2.2, SC 1.4.12 Text Spacing: https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html
- W3C, Making Content Usable for People with Cognitive and Learning Disabilities (Working Group Note, 29 April 2021): https://www.w3.org/TR/coga-usable/
- ICO, Age Appropriate Design Code, Standard 13 Nudge techniques: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/13-nudge-techniques/
- European Commission, Guidelines on the protection of minors under the DSA (14 July 2025): https://digital-strategy.ec.europa.eu/en/library/commission-publishes-guidelines-protection-minors · summary: https://www.taylorwessing.com/en/insights-and-events/insights/2025/07/rd-european-commission-guidelines-on-protection-of-minors-under-the-digital-services-act
- Apple, design tips (44 × 44 pt hit targets): https://developer.apple.com/design/tips
- Google, Android accessibility, touch target size (48 × 48 dp): https://support.google.com/accessibility/android/answer/7101858
- Sherwin, K., Nielsen, J. (2019). Children's UX: Usability issues in designing for young people. NN/g: https://www.nngroup.com/articles/childrens-websites-usability-issues/
- Kendrick, A., Nielsen, J. (2019). Teenager's UX: Designing for teens. NN/g: https://www.nngroup.com/articles/usability-of-websites-for-teenagers/
- Liu, F. (2018). Designing for kids: Cognitive considerations. NN/g: https://www.nngroup.com/articles/kids-cognition/
- British Dyslexia Association, Dyslexia Style Guide 2023 (PDF, not accessible to us): https://cdn.bdadyslexia.org.uk/uploads/documents/Advice/style-guide/BDA-Style-Guide-2023.pdf · 2018 figures as quoted in: https://www.smashingmagazine.com/2021/11/dyslexia-friendly-mode-website/
- Dyslexia Scotland, Dyslexia-friendly typed formats: https://dyslexiascotland.org.uk/dyslexia-friendly-typed-formats

### Products
- Duolingo illustration guidelines: https://design.duolingo.com/illustration · characters: https://design.duolingo.com/illustration/characters · https://blog.duolingo.com/shape-language-duolingos-art-style/
- ANTON (App Store): https://apps.apple.com/DE/app/id1180554775 · Plus features: https://www.appgefahren.de/?p=325961
- Khan Academy Kids: https://www.khanacademy.org/kids · pricing/no ads: https://www.khanacademy.org/kids/pricing
- Endless Reader (App Store): https://apps.apple.com/app/id722910739
- Toca Boca: https://tocaboca.com/magazine/open-ended-play/ · Kidscreen interview: https://kidscreen.com/?p=49360
- Prodigy complaint (Fairplay, Feb 2021): https://fairplayforkids.org/wp-content/uploads/2021/02/Prodigy_Complaint_Feb21.pdf · https://www.edweek.org/technology/popular-interactive-math-game-prodigy-is-target-of-complaint-to-federal-trade-commission/2021/02

## Not verified
- **BDA Style Guide 2023 wording.** The PDF returned 403 and the page 404. BDA figures (35% letter spacing, 3.5× word spacing, avoid pure black on white) come from the 2018 edition via Smashing Magazine. "Avoid underline and ALL CAPS" is commonly attributed to the BDA but unchecked.
- **Effect sizes behind abstracts:** Schroeder et al. 2013's overall g and Rey 2012's d values are described in the abstracts only as "small but significant" and "small to medium / medium". We didn't read full texts, so no numbers are given.
- **No controlled study found on micro-interactions or "juice" with children.** That part of section 3 is practitioner craft.
- **No study on mascots specifically for children with dyslexia or ADHD.**
- **ANTON's reward system** (stars, trophies, avatar) beyond "avatar features and more games in Plus".
- **Outcome of the Prodigy FTC complaint.**
- **Atkinson Hyperlegible Next and Lexend:** legibility claims come from the designers, with no independent dyslexia trial found.
- **Platform motion durations** (150–400 ms) are common guidance, not tested here.
- **der/die/das color convention** (blue/red/green) is widespread in DaF classrooms; we found no authoritative standard, and the evidence for color coding is weak (section 5.1).
- **DSA Art. 28 applicability** to a local app is our reading, not legal advice.
