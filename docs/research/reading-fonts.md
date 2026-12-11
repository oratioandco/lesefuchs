# Reading fonts and typography for Lesefuchs

Researched 2026-12-11. Question: which typeface and text settings help (a) children with dyslexia (LRS), (b) readers in general, and (c) beginning readers in German primary school (Grades 1–4), and what should Lesefuchs ship? Builds on `docs/design-system-brief.md` (bullet 4, §5.1) and doesn't repeat it.

Labels: **[evidence]** = peer-reviewed study. **[guideline]** = published guidance from a dyslexia or education body. **[designer claim]** = what the font's makers say, no independent trial found. **[judgement]** = our design call.

## Bottom line

1. **No typeface is proven to help children with dyslexia.** The special dyslexia fonts were tested in controlled studies with children and did not beat Arial or Times New Roman: OpenDyslexic (Wery & Diliberto 2017), Dyslexie (Marinus et al. 2016; Kuster et al. 2018; Duranović et al. 2018; Powell & Trice 2019), and letterform "dyslexia features" in general (Galliussi et al. 2020). When Dyslexie did help, the effect disappeared once Arial got the same spacing (Marinus et al. 2016). One large Italian study found a benefit for EasyReading (Bachmann & Mengheri 2018), so the picture is not completely one-sided, but no font has replicated results.
2. **Spacing, size and line length matter more than the typeface, but even these effects are modest and partly contradictory.** Extra letter spacing helped dyslexic children read faster and more accurately in Zorzi et al. (2012, PNAS), and a small increase helped Grade 2 and 4 readers (Perea et al. 2012). Other well-run studies found no effect (van den Boer & Hakvoort 2015; Łuniewska et al. 2021). Letter spacing without matching word spacing can slow reading down (Galliussi et al. 2020). Larger text helps the youngest readers (Hughes & Wilkins 2000; Wilkins et al. 2009; Katzir et al. 2013). Shorter lines helped dyslexic readers (Schneps et al. 2013).
3. **What reliably helps is individual fit.** Children read fastest in different fonts and spacings, and no setting was best for everyone (Day et al. 2024; Wallace et al. 2022 for adults). That argues for a **switch the child or teacher can flip**, not for one "dyslexia font" for everyone.
4. **Recommendation for Lesefuchs:**
   - **Default stays Atkinson Hyperlegible Next** with the current settings (sans serif, 28 px task text, line height 1.6, +0.05 em letter spacing, left-aligned, ragged right, ≤ 46 ch). Nothing in the evidence argues for changing it.
   - **Add an optional "Leicht lesen" mode:** Andika (SIL's literacy font for beginning readers) plus wider letter *and* word spacing and taller lines. Andika's single-storey *a* and *g* match the print letters German first graders learn to write (the Grundschrift and Druckschrift start from simple print forms), and it keeps *I*, *l* and *1* apart. That is a design argument, not trial evidence: we found no study testing Andika itself.
   - **Don't ship** OpenDyslexic, Dyslexie or Lexend as a "dyslexia fix", and don't use the Grundschrift font files (non-commercial licence).

![Default typography: Atkinson Hyperlegible Next](../images/readme/reading-font-standard.jpg)

*Default: Atkinson Hyperlegible Next, letter spacing 0.05 em, word spacing 0.16 em, line height 1.65.*

![Leicht lesen: Andika with wider spacing](../images/readme/reading-font-easy.jpg)

*"Leicht lesen" (the "Aa" button, top right of the card): Andika, letter spacing 0.1 em, word spacing 0.24 em, line height 1.75. Single-storey a and g, as in school print. The whole page still fits the card at 1440 × 900.*

## Evidence table

| Claim | Finding | Strength | Source |
|---|---|---|---|
| A special dyslexia font (OpenDyslexic) helps | No gain in reading rate or accuracy for elementary students with dyslexia vs Arial and Times New Roman (letter naming, words, nonwords) | [evidence] weak design (single-subject, small n), but consistent with others | Wery & Diliberto 2017, *Annals of Dyslexia* 67, [10.1007/s11881-016-0127-1](https://doi.org/10.1007/s11881-016-0127-1) |
| Dyslexie font helps children with dyslexia | Exp. 1: 170 children with dyslexia did not read text faster or more accurately in Dyslexie than in Arial; most preferred Arial. Exp. 2 (102 dyslexic, 45 typical): same for word lists | [evidence] strong (large n, two experiments) | Kuster et al. 2018, *Annals of Dyslexia* 68:25–42, [10.1007/s11881-017-0154-6](https://doi.org/10.1007/s11881-017-0154-6) |
| If Dyslexie helps, it's the letter shapes | 39 low-progress readers read 7% more words per minute in Dyslexie than in standard Arial, but the difference was no longer significant once Arial got Dyslexie's letter and word spacing | [evidence] moderate | Marinus et al. 2016, *Dyslexia* 22:233–244, [10.1002/dys.1527](https://doi.org/10.1002/dys.1527) |
| Dyslexie vs spaced fonts | No advantage of Dyslexie over Times New Roman with increased spacing; only spacing improved dyslexic children's reading | [evidence] moderate | Duranović et al. 2018, *Annals of Dyslexia*, [10.1007/s11881-018-0164-z](https://doi.org/10.1007/s11881-018-0164-z) |
| Dyslexie with size and spacing controlled | 36 Grade 4–5 students with reading disability: no effect on accuracy, fluency or comprehension | [evidence] moderate | Powell & Trice 2019, *Contemporary School Psychology*, [10.1007/s40688-019-00225-4](https://doi.org/10.1007/s40688-019-00225-4) |
| "Dyslexia-friendly" letterforms help | 64 dyslexic + 64 typical children: no effect of letterform. Increasing letter spacing *without* enough extra word spacing slowed reading | [evidence] moderate | Galliussi et al. 2020, *Annals of Dyslexia* 70:141–152, [10.1007/s11881-020-00194-x](https://doi.org/10.1007/s11881-020-00194-x) |
| A dyslexia font can help (counter-evidence) | 533 Grade 4 students: EasyReading gave better results than Times New Roman for dyslexic readers | [evidence] large n, but compared against a serif font only; not replicated | Bachmann & Mengheri 2018, *Brain Sciences* 8(5):89, [10.3390/brainsci8050089](https://doi.org/10.3390/brainsci8050089) |
| Extra-large letter spacing helps dyslexic children | Italian and French dyslexic children read text faster and more accurately with extra-large letter spacing, without training; explained by crowding | [evidence] strong venue, large sample; later replications mixed | Zorzi et al. 2012, *PNAS* 109:11455–11459, [10.1073/pnas.1205566109](https://doi.org/10.1073/pnas.1205566109) |
| Small spacing increase helps young readers | Slightly wider letter spacing shortened word identification in Grade 2 and 4 children, more so in dyslexic readers | [evidence] moderate | Perea et al. 2012, *Learning and Instruction* 22:420–430, [10.1016/j.learninstruc.2012.04.001](https://doi.org/10.1016/j.learninstruc.2012.04.001) |
| More spacing helps beginners (counter-evidence) | Grade 2 and 4 Dutch readers (and poor readers) did not benefit from more letter spacing; *tighter* than default hurt | [evidence] moderate; word naming, not text | van den Boer & Hakvoort 2015, *Q J Exp Psychol* 68:697–709, [10.1080/17470218.2014.964272](https://doi.org/10.1080/17470218.2014.964272) |
| More spacing helps dyslexic children (counter-evidence) | 38 dyslexic + 32 typical children (10–14): +2.5 pt spacing did not change accuracy, comprehension or speed; fixations got shorter | [evidence] moderate, eye-tracking | Łuniewska et al. 2021, *Learning and Instruction*, [10.1016/j.learninstruc.2021.101576](https://doi.org/10.1016/j.learninstruc.2021.101576) |
| Spacing helps first graders' accuracy | 132 Hebrew Grade 1 and 3 children: 150% spacing improved accuracy, not speed; all first graders benefited | [evidence] moderate; Hebrew script | Dotan & Katzir 2018, *J Exp Child Psychol*, [10.1016/j.jecp.2018.04.010](https://doi.org/10.1016/j.jecp.2018.04.010) |
| Looser word/letter spacing helps 6-year-olds | 24 six-year-olds per test: no significant benefit from much looser or tighter spacing than the default | [evidence] weak (small n, print) | Reynolds & Walker 2004, *J Research in Reading*, [10.1111/j.1467-9817.2004.00216.x](https://doi.org/10.1111/j.1467-9817.2004.00216.x) |
| Bigger text helps young children | Children aged 5–7 read faster as text got bigger; all ages made more errors on smaller text | [evidence] moderate | Hughes & Wilkins 2000, *J Research in Reading*, [10.1111/1467-9817.00126](https://doi.org/10.1111/1467-9817.00126) |
| Bigger text helps 7–9-year-olds; child fonts don't | Sentences verified 9% faster at 5.0 mm vs 4.2 mm x-height (Arial). Verdana was read and searched faster than Sassoon Primary, a font made for children | [evidence] moderate | Wilkins et al. 2009, *J Research in Reading* 32:402–412, [10.1111/j.1467-9817.2009.01402.x](https://doi.org/10.1111/j.1467-9817.2009.01402.x) |
| Size and line length matter for Grade 2 | 2nd graders: smaller font and longer lines lowered comprehension; line spacing had no effect. For 5th graders, smaller font did *not* hurt | [evidence] moderate | Katzir et al. 2013, *PLoS ONE*, [10.1371/journal.pone.0074061](https://doi.org/10.1371/journal.pone.0074061) |
| Short lines help struggling readers | High-school students with dyslexia read faster with fewer regressions on a small device with short lines, no cost to comprehension | [evidence] moderate, eye-tracking; teenagers | Schneps et al. 2013, *PLoS ONE*, [10.1371/journal.pone.0071161](https://doi.org/10.1371/journal.pone.0071161) |
| Sans serif and roman beat serif and italic | 97 adults (48 with dyslexia), eye-tracking: sans serif, monospaced and roman styles read better than serif, proportional and italic | [evidence] moderate; adults, Spanish | Rello & Baeza-Yates 2016, *ACM TACCESS* 8, [10.1145/2897736](https://doi.org/10.1145/2897736) |
| One font fits all children | 51 students in Grades 3–5: Roboto and Arial fastest on average, but each child had a best and worst font and spacing, with no single winner; no speed–comprehension trade-off | [evidence] moderate | Day et al. 2024, *Education Sciences* 14:854, [10.3390/educsci14080854](https://doi.org/10.3390/educsci14080854) |
| One font fits all adults | Hundreds of adults: reading speed differed by 35% between their fastest and slowest font, with high individual variation | [evidence] moderate; adults | Wallace et al. 2022, *ACM TOCHI*, [10.1145/3502222](https://doi.org/10.1145/3502222) |
| Color-coded syllables help German beginners | Review of own and others' studies argues *against* marking syllables by color all the time; use it selectively, for some children, in the transition phase, for words of three or more syllables | [evidence] review, German | Brügelmann 2025, peDOCS, [10.25656/01:34472](https://doi.org/10.25656/01:34472) |
| Color-coded syllables speed up beginners | Finnish Grade 1–2: alternating syllable colors did not change reading speed; hyphens slowed reading | [evidence] moderate, eye-tracking | Häikiö et al. 2015, *J Cognitive Psychology*, [10.1080/20445911.2014.982126](https://doi.org/10.1080/20445911.2014.982126) |
| Syllable *training* helps German poor readers | 24-session syllable-based intervention improved word reading and comprehension in Grade 2 poor readers (and Grade 4 in the 2017 study) | [evidence] strong (RCT); this is training, not typography | Müller et al. 2020, *Learning and Instruction*, [10.1016/j.learninstruc.2020.101304](https://doi.org/10.1016/j.learninstruc.2020.101304); Müller et al. 2017, *Front Psychol*, [10.3389/fpsyg.2017.01635](https://doi.org/10.3389/fpsyg.2017.01635) |
| Lexend improves reading fluency | Claims come from its creator's own work (Shaver-Troup); we found no independent peer-reviewed replication | [designer claim] | [lexend.com](https://www.lexend.com), [Google Fonts description](https://github.com/google/fonts/blob/main/ofl/lexend/DESCRIPTION.en_us.html) |
| Atkinson Hyperlegible improves legibility | Designed by the Braille Institute for low-vision readers, with distinct shapes for confusable characters; Next (Feb 2025) adds 7 weights and 150+ languages. No peer-reviewed study found | [designer claim] | [Braille Institute / Applied Design announcement](https://lbbonline.com/news/applied-design-launches-atkinson-hyperlegible-next-typeface), [googlefonts/atkinson-hyperlegible-next](https://github.com/googlefonts/atkinson-hyperlegible-next) |
| Andika suits beginning readers | SIL designed it "especially for literacy use": single-storey a and g, I/l/1 distinct, mirror letters given distinct features | [designer claim] | [software.sil.org/andika/design](https://software.sil.org/andika/design/) |

## Published guidance

- **British Dyslexia Association, Dyslexia Style Guide** [guideline]. A 2023 edition exists ([PDF on the BDA site](https://cdn.bdadyslexia.org.uk/uploads/documents/Advice/style-guide/BDA-Style-Guide-2023.pdf)), but the download was refused (access denied), so we could not check its wording. What we could verify, from an older edition republished by [Wigan Council](https://www.wigan.gov.uk/Docs/PDF/Business/Professionals/SEN/HEFA/Dyslexia-Style-Guide.pdf): plain, evenly spaced sans serif; 12–14 pt or larger; dark text on a light, not white, background; no underlining, italics or block capitals; left-aligned, ragged right; lines of 60–70 characters; line spacing 1.5. The 2018 edition is quoted as recommending letter spacing of about 35% of the average letter width and word spacing at least 3.5 × the letter spacing ([Smashing Magazine 2021](https://www.smashingmagazine.com/2021/11/dyslexia-friendly-mode-website/)) [not verified against the PDF].
- **Grundschulverband, Grundschrift** [guideline]. The Grundschrift is a handwriting model, not a reading font. It starts from simple print letter forms and "corresponds with the printed reading script" ([Grundschrift brochure 2019](https://grundschulverband.de/wp-content/uploads/2024/09/191108_Grundschrift-Broschuere-2019.pdf)). Its font files are free for teachers' own materials, "not for commercial purposes" (same brochure), so Lesefuchs can't bundle them.

## What matters more than the typeface

In rough order of how well it is supported, for Lesefuchs's age group:

1. **Size.** Large text for Grades 1–2; the benefit fades by about age 8–10 (Hughes & Wilkins 2000; Katzir et al. 2013). Our 28 px target (clamped down on small screens) is fine.
2. **Short lines, left-aligned, ragged right, no justification.** Justified text creates uneven word gaps; short lines cut regressions (Schneps et al. 2013; BDA). We cap the measure at 46 ch.
3. **Never tighter than default spacing** (van den Boer & Hakvoort 2015; Montani et al. 2015, *Psychonomic Bulletin & Review*, [10.3758/s13423-014-0728-9](https://doi.org/10.3758/s13423-014-0728-9)). Slightly wider is safe and may help; very wide helps some dyslexic children and does nothing for others.
4. **If letter spacing goes up, word spacing goes up too** (Galliussi et al. 2020; BDA). Otherwise words start to run together.
5. **Generous line height** (about 1.5–1.8). Evidence for line spacing in children is weak (Katzir et al. 2013 found no effect), but it costs little.
6. **Plain sans serif in roman, no italics, no all caps** (Rello & Baeza-Yates 2016; BDA).
7. **Let the child or teacher choose.** Individual differences are bigger than group differences (Day et al. 2024).
8. **Syllable coloring only as an optional, temporary aid**, for longer words and children in the transition from sounding out to fluent reading (Brügelmann 2025). Lesefuchs already keeps syllables to the "Silbenzauber" drill instead of coloring every text.

## What Lesefuchs ships (branch `reading-fonts`)

- **Default (unchanged):** Atkinson Hyperlegible Next, `--ls: .05em`, `--ws: .16em`, line height 1.65 on the page, ≤ 46 ch, left-aligned.
- **"Leicht lesen" (new, optional):** the "Aa" button in the top-right corner of the reading card toggles it. The choice is saved on the device in `localStorage` (`lesefuchs.readingType`) and never leaves it.
  - Font: **Andika** Regular (`--font-easy`).
  - Letter spacing **0.1 em** (twice the default), word spacing **0.24 em** (word gaps grow along with letter gaps), line height **1.75**.
  - Font size unchanged. Andika's larger x-height already makes the text look bigger. With 0.12 em letter spacing, 0.32 em word spacing and 10% larger text, the page overflowed the card at 1440 × 900 and the child would have had to scroll, so we stepped back.
  - Text only: the card, fox, buttons and layout don't move.
- **Not done (possible next steps):** a teacher setting that preselects the mode per child, and a test with real children comparing both modes (reading speed and errors from the existing ASR pipeline).

## Licences

| Font | Licence | Use in Lesefuchs |
|---|---|---|
| Atkinson Hyperlegible Next | SIL OFL 1.1 ([repo](https://github.com/googlefonts/atkinson-hyperlegible-next)) | bundled (default) |
| Nunito | SIL OFL 1.1 | bundled (headings) |
| **Andika** 7.000 (SIL Global, June 2025) | SIL OFL 1.1, Reserved Font Names "Andika" and "SIL" ([software.sil.org/andika](https://software.sil.org/andika/)) | **bundled**: `assets/ui/fonts/andika/Andika-Regular.woff2`, the unmodified woff2 from the official release zip (`Andika-7.000.zip`, `web/` folder), with `OFL.txt`. Not subset, because a modified font may not keep the reserved name |
| Lexend | SIL OFL 1.1 ([googlefonts/lexend](https://github.com/googlefonts/lexend)) | not bundled (no independent evidence; Andika fits beginners better) |
| ABeeZee (Carrois) | SIL OFL 1.1 ([Google Fonts](https://github.com/google/fonts/tree/main/ofl/abeezee)), "a children's learning font" | not bundled; a possible alternative |
| Playwrite DE Grund (TypeTogether) | SIL OFL 1.1 | not bundled: a handwriting font based on the Grundschrift, meant for learning to write, not for reading text |
| Grundschrift (Grundschulverband) | free for teachers' own materials, non-commercial only | not usable |
| OpenDyslexic | SIL OFL 1.1 | not bundled (no benefit in trials) |
| Dyslexie, Sassoon Primary, EasyReading | commercial | not usable |
| Fibel Nord | freeware listing (attributed to Peter Wiegel); licence text not found [not verified] | not usable until the licence is clear |

Andika adds about 296 KB to the offline bundle (one file, full Latin set).
