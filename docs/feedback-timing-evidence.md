# Feedback timing in Lesefuchs: what the evidence says

Researched 2026-12-10. Question: is our design right? While the child reads a page, Lesefuchs shows no word-level right/wrong marks, only a "listening" glow plus tap-a-word help. Feedback comes after the page.

Labels used below: **[SR]** = study on struggling, LD or dyslexic readers. **[Gen]** = general population. **[EN]** = English (opaque spelling). **[NL]/[DE]** = Dutch or German (transparent spelling, close to our case).

## Bottom line

1. **Verdict: keep "no live right/wrong marking during page reading". The evidence supports it, with one condition: correction must still happen, right after the sentence or page.** Correcting errors beats not correcting them for struggling readers (Pany & McCoy 1988 [SR]; Heubusch & Lloyd 1998 review). In connected text, *delayed* correction (end of sentence) produced more accuracy and more self-corrections than immediate correction (McNaughton & Glynn 1981 [Gen]; Singh et al. 1985 [SR, intellectual disability]). Self-correction predicts later reading progress in struggling beginners (D'Agostino et al. 2019 [SR]). Live marking would pre-empt exactly that behavior.
2. **Counter-evidence, stated honestly.** Heubusch & Lloyd (1998) recommend correcting "immediately". The largest ASR-tutor study (Bai et al. 2022/2025 [NL, Gen, Grade 1, n=525]) found that *explicit* on-screen marking of errors gave larger accuracy gains on misread words than no marking. In both conditions the children practiced the misread items before rereading. Their children were typical first graders, and self-correction and motivation were not measured. So live marking is not proven harmful in general. Our case for omitting it rests on three things: self-correction, our ASR false alarms (about 5.5% of correct words flagged), and the anxiety of LRS children.
3. **Our ASR error rate makes live marking a bad trade.** About 11 false flags per 200 correct words is in the same range as Project LISTEN's detector (7% false alarms at 37% detection; Banerjee et al. 2003) and an ETS deployment (precision 0.66, so 1 in 3 "errors" were false; Beigman Klebanov et al. 2024). Children aged 4–7 lose trust in technology that errs, and older children lose it faster (Flanagan et al. 2024). Lalilo deals with ASR uncertainty by giving *neutral* feedback when unsure (Hembise et al. 2021). We should do the same.
4. **The fox reading first is the best-supported part of the design.** A model reading or "listening passage preview" before repeated reading is the most effective combination for students with reading disabilities (Lee & Yoon 2017 meta-analysis [SR]; Stevens et al. 2017 [SR]; Wexler et al. 2008 [SR, secondary]). Repeated reading to an adult, with feedback after each reading, is what makes repeated reading work (Therrien 2004).
5. **Change 1: make post-page feedback a correction loop, not just a report.** The "Silbenzauber" child must *say* the word correctly after the model (active response beats listening only: Barbetta, Heron & Heward 1993 [SR]). Then the child rereads the sentence or page that contained it (sentence repeat beats word supply alone: Singh 1990; the German Lautlesetandem does the same).
6. **Change 2: add "stuck help" during reading, not just tap help.** After a long silence on one word (we suggest about 4–5 s), the fox quietly offers that word. This is the one live intervention every evaluated tutor uses (Project LISTEN: help when the child "clicks for help, makes a mistake, or gets stuck", Mostow et al. 2013; Spaai et al. 1991 supplied the word after a time limit; Singh et al. 1985 used end of sentence or 10–15 s of silence). The timeout value is a design choice, not a number taken from the research.
7. **Change 3: real-time feedback belongs in single-word and syllable drill**, where immediate correction is clearly superior (Barbetta et al. 1994 [SR]). See the dedicated section below.
8. **Praise: specific, process-focused, never inflated or person-focused** ("You went back and fixed *that* word yourself"). Person praise and inflated praise backfire most in children with low self-esteem (Brummelman et al. 2013, 2014), and children with reading disorders have higher rates of anxiety (Visser et al. 2020 [DE, n=3,014]).

## Evidence by question

### 1. Corrective feedback timing in oral reading

| Study | Population | Finding | Note |
|---|---|---|---|
| McNaughton & Glynn 1981, *Educ Psychol* 1(1) | 6 average 2nd-year readers [Gen, EN/NZ] | Accuracy **and** self-correction were *lower* under immediate attention (within 5 s) than under delay to the phrase or sentence boundary; the effect carried over to unfamiliar texts | Small n, alternating phases. The classic study behind "pause" in Pause-Prompt-Praise |
| McNaughton 1981, *J Read Behav* 13(4) | same data | Further analysis: immediate correction interferes with self-regulated reading through fewer self-corrections | same dataset |
| Singh, Winton & Singh 1985, *Appl Res Ment Retard* 6 | 4 children with moderate intellectual disability [SR-ish] | Immediate and delayed (end of sentence, or 10–15 s pause) both beat no correction; **delayed was better** for uncorrected errors and self-corrections | single-case design |
| Pany & McCoy 1988, *J Learn Disabil* 21(9) | LD readers [SR, EN] | Correcting **every** error improved word accuracy *and* comprehension compared with no feedback or meaning-change-only feedback | does not test timing; evidence that correction itself matters |
| Heubusch & Lloyd 1998, *J Behav Educ* 8 | review, 24 studies | Corrective feedback improves word accuracy in lists and passages; recommends (a) correct immediately, (b) have the student repeat the correct response, (c) match the procedure to the learner | most included studies compare correction vs none, not timing; we could not see how "immediately" was operationalised |
| D'Agostino, Kelly & Rodgers 2019, *Read Psychol* 40 | 140 struggling 1st graders, 3,184 running records [SR, EN] | Self-correction rate **positively predicted** reading progress, more so at the earliest stage | correlational |
| Grønli et al. 2025, *Rev Educ Res* 96 | systematic review, 52 studies, K–5 | Struggling readers and L2 learners tend to get explicit decoding correction that does **not** support agency; implicit, meaning-oriented feedback was more often agency-supporting | descriptive review, not an effect-size meta-analysis |
| Bai et al. 2022 (Interspeech) / 2025 (*Technol Knowl Learn*) | 525 Dutch 1st graders [NL, Gen] | Explicit visual marking of errors vs none ("implicit and delayed"). Both groups practiced misread words/sentences between two attempts. Explicit gave bigger accuracy gains on misread items, especially sentences; **after an error, children slowed down in both conditions** | typical readers; motivation and self-correction not measured |

**Error-correction procedure** (what to do once you correct):
- Word drill (repeat the error word several times) beat word supply for LD readers, for word recognition and comprehension of sentences containing the error (Jenkins & Larson 1979; Jenkins, Larson & Fleisher 1983; Rosenberg 1986) [SR, EN].
- Word supply beat phonic analysis for oral reading rate in one study (Rose, McEntire & Dowdy 1982) [SR]. In intellectual disability, word analysis beat word supply (Singh & Singh 1985). **Results by procedure are mixed.**
- Sentence repeat (supply the word, child repeats it, then rereads the whole sentence) beat word supply alone (Singh 1990) [ID].
- Phrase drill (rereading the phrase around the error) improved fluency as much as repeated reading for one 8-year-old (Begeny, Daly & Valleley 2006) [SR, n=1].
- ETS data: difficulties cluster in runs of 3–4 words, so corrective models may need whole phrases (Beigman Klebanov et al. 2024).

**Pause, Prompt, Praise** (Glynn, McNaughton, Wheldall): the tutor *pauses* to allow self-correction, then *prompts*, then *praises*. Trained-tutor PPP gave gains for low-progress readers (Wheldall & Mettem 1985; O'Connor, Glynn & Tuck 1987; Houghton & Glynn 1993). The praise component contributed significantly (Merrett & Thorpe 1996). One study found results depended on the analysis used (Goyen & McClelland 1994). **The evidence is consistent but comes from small, older studies.**

**Synthesis:** for *connected text*, delay to the sentence or page boundary, but do correct and make the child repeat. For *isolated words*, see below.

### 2. Repeated reading, model reading and the components that matter

- **Therrien 2004** (*Remedial Spec Educ* 25(4), meta-analysis): repeated reading improves fluency and comprehension for students with and without LD. The mean effect sizes reported in secondary summaries are .75 (fluency) and .73 (comprehension). The essential components summarised by Therrien & Kubina (2006) are reading to a competent tutor or adult, feedback after each reading, and reading until a performance criterion is reached. Components differ for same-passage vs transfer outcomes. *We read only the abstract and a secondary summary.*
- **Stevens, Walker & Vaughn 2017** (*J Learn Disabil* 50(5), 19 studies, K–5 LD) [SR]: repeated reading, multicomponent and audiobook-assisted reading improved fluency and comprehension. **A model of fluent reading, performance feedback, easier text, a performance criterion** and peer repeated reading all contributed.
- **Lee & Yoon 2017** (*J Learn Disabil* 50(2), 34 studies, RD) [SR]: positive effect, largest in elementary school; **repeated reading plus listening passage preview** was the most effective combination.
- **Chard, Vaughn & Tyler 2002** (*J Learn Disabil* 35(5)) [SR]: synthesised repeated reading with/without a model, number of repetitions and text difficulty. **Chard et al. 2009** (*Exceptional Children* 75(3)): by strict quality indicators, repeated reading was *not* yet an evidence-based practice for LD. **The evidence is positive but methodologically mixed.**
- O'Connor, White & Swanson 2007 [SR, Grades 2/4]: repeated reading and continuous reading (same time with an adult listener) both beat control, with no difference between them. Reading aloud to a listener is the active ingredient.
- **German practice:** the *Lautlesetandem* (Rosebrock & Nix) has a trainer who marks errors and gives feedback at the end; after an error the sentence is reread together (described in Berger & Hauck-Thum 2026). Studies of its effectiveness are cited there (Rosebrock et al. 2010; Lauer-Schmaltz et al. 2014). We did not read them directly.
- **National Reading Panel 2000** (ch. 3): guided repeated oral reading *with feedback* from teachers, peers or parents improved word recognition, fluency and comprehension [EN, mixed populations].

### 3. Automated reading tutors with speech recognition

- **Project LISTEN Reading Tutor** (Mostow, CMU). It displayed one sentence at a time and gave spoken and graphical help when the child clicked, misread or got stuck. It interrupted on uncorrected misreads by underlining the word and sometimes "coughing" (Mostow & Aist 1999, as described by Beigman Klebanov et al. 2024). Its design papers explicitly frame ASR as "never being able to say you're certain" (Mostow & Aist 1999).
  - Evaluations: in Grades 2–3 over a year, it was comparable to certified human tutors except on Word Attack, where humans were better (ES .55). Third graders beat controls on Word Comprehension (ES .56) (Mostow et al. 2003).
  - Observations from that study: children waited for the tutor, requested help more often and picked easier stories. Human tutors got children to sound out words themselves; the tutor sounded them out for the children.
  - Grades 1–4: it beat sustained silent reading, especially on word-level skills (Mostow, Nelson-Taylor & Beck 2013).
  - Detector accuracy: 37% of miscues detected at a 7% false-alarm rate (Banerjee, Beck & Mostow 2003, as summarised in later work).
- **Dutch ASR Reading Tutor** (Bai, Hubers, Cucchiarini, van Hout, Strik; Radboud) [NL]. Word lists and stories read twice. Between attempts, misread words were shown, modelled and reread; misread sentences were reread one by one. Explicit marking beat no marking on accuracy for misread items. Error correction slowed reading speed. The authors also note that children seem less embarrassed when a computer shows their errors. Their related work reaches about 9.8% WER (Whisper) on Dutch child speech for miscue detection (Gao et al. 2024).
- **Flemish tutor** (Duchateau et al. 2009, *Speech Commun* 51) [NL]: dedicated ASR, oral feedback at phoneme, syllable or word level, and tracking of where the child is reading.
- **BesserLesen** (LMU, BMBF) [DE, Grade 3, qualitative]: each page is one unit in four phases: listen, whisper along, read aloud along with the model, read alone. Color-coded word feedback comes **after** the reading phases, and tapping a word gives a green/yellow/red view per letter. Children said they liked that the app "tells you only afterwards". They found a human partner who stops them and makes them restart the sentence after one wrong word annoying (Berger & Hauck-Thum 2026). **This is the design closest to Lesefuchs, and it is qualitative only.**
- **Lalilo** [FR/EN, K–2]: the child's recording is played back, then a fluent model. The app says "Perfect" or "Try again" only when confident; when uncertain, the child judges the match themselves and gets neutral encouragement (Hembise, Gelin & Daniel 2021).
- **ASR and children's trust:** older children (around 6–7) trust technology less after errors than adults do. An apology from a robot preserved trust longer (Flanagan et al. 2024, *Cognition*; general task, not reading). **We found no study measuring how ASR false rejections in a reading tutor affect children's motivation. This is a gap in the research.**

### 4. When real-time feedback *is* helpful

- **Isolated words and sight-word drill:** immediate whole-word correction beat correction delayed to the end of the session on all four measures (Barbetta et al. 1994 [developmental disabilities]).
- **Stuck words in text:** supplying the word after a time limit helps beginning readers (Spaai et al. 1991 [NL, Grade 1]). Project LISTEN's "stuck" help is the same idea.
- **Position tracking (karaoke):** used by Marni (Cole et al. 2007, per Beigman Klebanov 2024), the Flemish tutor and Google Play Books reading practice. Evidence that highlighting *adds* to TTS is weak. TTS improved comprehension for 8–12-year-olds with reading/language difficulties, but **highlighting gave no additional benefit** over TTS without highlighting (Keelor et al. 2023 [SR]). A pilot with 7 dyslexic children studied highlight color and length (Ikeshita et al. 2018). Tracking is a navigation aid, not a correction, so it carries no ASR false-alarm risk.
- **Beginning readers and explicit feedback:** Bai et al. (2025) suggest that explicit feedback may help most at the very start of reading.

### 5. Praise and feedback wording

- Hattie & Timperley 2007: feedback works at the task, process and self-regulation levels; feedback about the self ("good girl") is least effective. Shute 2008: formative feedback should be non-evaluative, supportive, timely and specific.
- Mueller & Dweck 1998 [Gen, Grade 5]: praise for intelligence led to less persistence and enjoyment and worse performance after failure than praise for effort. Kamins & Dweck 1999 [age 5–6]: person praise or criticism led to more helpless responses than process feedback.
- Brummelman et al. 2013: person praise made children with low self-esteem more ashamed after failure. Brummelman et al. 2014: inflated praise ("incredibly beautiful") reduced challenge seeking in children with low self-esteem.
- Henderlong & Lepper 2002: praise helps when it is sincere, points to controllable causes, supports autonomy and avoids social comparison.
- Visser et al. 2020 [DE, Grades 3–4, n=3,014]: children with reading/spelling disorders have higher rates of anxiety and other problems. Blicher et al. 2016: child trait anxiety mediated the link between mothers' preoccupation with the reading disability and comprehension. **Implication for the parent view: keep it factual and hopeful, never a deficit list.**

## Single-word practice: feedback until the word is right

Context: for a child with severe LRS who is learning to read from scratch in syllables (therapist's view). Syllable visualisation and gender learning are covered elsewhere. This section covers feedback only.

**Verdict: yes, real-time feedback belongs here.** In isolated-word and syllable drills, immediate correction followed by the child repeating the item is the best-supported procedure. The arguments against live feedback in text do not apply: there is no flow to break, and the child has already finished their attempt at that word.

| Evidence | Finding |
|---|---|
| Barbetta, Heward, Bradley & Miller 1994 [SR] | Immediate correction > correction delayed to end of session for sight words (acquisition, maintenance) |
| Barbetta, Heron & Heward 1993 [SR] | Model plus the **child repeating it** (active student response) > model the child only listens to |
| Barbetta, Heward & Bradley 1993 [SR] | Whole-word model > phonetic prompts for sight-word acquisition |
| Spaai, Ellermann & Reitsma 1991 [NL, Grade 1] | Whole-word sound feedback after an error or a time limit > phoneme-by-phoneme feedback > no feedback |
| van Daal & Reitsma 1990 [NL, disabled readers] | Speech feedback on demand (whole or segmented) during independent word practice tested for remediation |
| Perkins 1988 [SR, Grades 1–4, LD, nonwords] | Any corrective feedback > general > none; modelling > "sound it out" on the immediate task |
| Jenkins & Larson 1979; Rosenberg 1986 [SR] | Isolated **word drill** (repeat several times) gave the largest recognition gains |
| Mostow et al. 2003 | Human tutors got children to sound out words themselves; the tutor sounded them out for the children. Humans beat the tutor only on Word Attack (decoding) |
| Galuschka et al. 2014 (*PLoS ONE*, RCT meta-analysis) | For reading disabilities, **phonics instruction** is the only approach with statistically confirmed efficacy. So for an LRS child, the drill should build decoding, not just supply words |
| Warmington, Hitch & Gathercole 2012 [Gen, 7–9 y] | Errorless learning beat errorful learning for new object names (vocabulary, not decoding) |

**Errorless learning vs trial and error for decoding:** we found no direct study in reading-disabled children learning to decode. The errorless advantage is shown for name learning and in clinical populations. Our recommendation is pragmatic: allow one or two attempts, then model. That avoids rehearsing errors while keeping the decoding effort that builds skill. **The evidence on this point is thin.**

**Whole word vs segmented (syllable) model:** for beginning and typical readers, the whole-word model worked better (Spaai 1991; Barbetta 1993). For a child being taught syllable decoding, the therapist's method should decide. A good compromise: the *prompt* is syllable-level ("look at this syllable"), and the *model* is syllables first, then blended into the whole word.

**ASR tools for word practice:**
- Microsoft Reading Coach builds practice from mispronounced words after reading: hear it, "stretch" it into syllables, see a picture, then say it.
- Google Read Along: tap a word for Diya to read it or break it down.
- Amira: real-time "micro-interventions" (vendor description). Evidence for ESSA lists a moderate rating, average ES +0.15 across 2 studies; there is no study of the interruption mechanism itself.
- Dutch tutor: misread words are modelled and reread between attempts.

**Recommended Silbenzauber loop (per word, maximum 2 child attempts before the model):**
1. **Attempt 1.** The child reads the word, with syllables shown. Wait until they stop speaking. If nothing comes within about 5 s, go to step 3.
2. **If wrong: syllable prompt.** The syllable the ASR thinks went wrong glows, and the fox says "Schau mal hier" (look here). There is no "wrong" sound. Then attempt 2.
3. **If wrong again (or stuck): model.** The fox reads the syllables, then the whole word (TTS, syllables lit in sync).
4. **The child repeats.** This is the active response, and it counts as "with help".
5. **Done.** Process praise, and the word joins the end-of-session review. It reappears once later in the session; maintenance is what Barbetta measured.
6. **When ASR confidence is low, treat the attempt as accepted, with neutral praise** (Lalilo approach). Never put a third "wrong" on the child. Log it for the parent view.

## How best-in-class tutors do it

| Tool | Live vs after | What is highlighted | Evidence |
|---|---|---|---|
| Project LISTEN Reading Tutor | Live: help on click, misread or stuck; underline plus "cough" on uncorrected misread | Current sentence; misread word underlined | Grades 2–3 year-long study comparable to human tutors except Word Attack (Mostow 2003); beat silent reading Grades 1–4 (Mostow 2013) |
| Amira Learning | Live "micro-interventions" (vendor) | Not documented publicly | Evidence for ESSA: moderate, ES +0.15 (2 studies) |
| Microsoft Reading Coach / Reading Progress | **After**: report when the child stops; practice of the hardest words (example shows 5) | Practice words; teacher view highlights errors with audio | No independent effect study found |
| Google Read Along (Diya) | Live: "real-time feedback and encouragement"; tap for help. One beta review mentions red marking on the web | Tapped word/line; reports for teachers | EFL study (Ngo & Chen 2025); no L1-struggling-reader study found |
| Ello | Live: phonics cue when the child freezes; tap a word for help (vendor) | Not documented | Vendor claims only |
| Lalilo | After each item: playback plus model; Perfect / Try again / neutral if unsure | Word/phrase/sentence item | Demo paper only |
| Dutch ASR tutor (Radboud) | Explicit condition: marks during reading; both conditions: practice of misread items between attempts | Misread words/sentences | n=525 Grade 1, explicit > implicit on accuracy of misread items (Bai 2022, 2025) |
| BesserLesen (LMU) [DE] | **After** the page; tap a word for per-letter green/yellow/red | Words with pronunciation deviations | Qualitative Grade 3: children liked feedback "afterwards" (Berger & Hauck-Thum 2026) |
| Charlesbridge Reading Fluency | Live: models the struggled word, child repeats, continues; report of problem words | Problem words | per Beigman Klebanov 2024 (Adams 2013); no effect data seen |

**Pattern:** the evaluated systems with live help intervene on *stuck* and *uncorrected* errors, never mid-word, and always add after-reading practice. The newer school tools (Microsoft, BesserLesen) put correction after the reading.

## Design implications for Lesefuchs

**During page reading**
- Keep: the listening glow, tap-a-word help, no right/wrong marks.
- Add: **stuck help**. After a long silence on one word, the fox whispers it, and the word counts as "with help". Optional position tracking (karaoke) during the fox's model reading only. Highlighting adds little to TTS by itself (Keelor 2023), but it links voice to print.
- Avoid: correction sounds, red marks, interrupting before the end of the sentence.

**After each page**
- At most 2 gold words, chosen from misreads the child did not self-correct and where ASR is confident. Then the Silbenzauber loop above. Then **reread the sentence** containing the word, and finally the page (sentence repeat, Lautlesetandem practice).
- **Name self-corrections specifically** ("Du hast *zwei* Wörter selbst verbessert" — you fixed two words yourself). This rewards the behavior that predicts progress.
- Neutral wording whenever ASR is unsure.

**After the session**
- A short review of gold words. A rereading comparison ("today you read this page faster than the first time") as an attainable, self-referenced standard, never compared with others (Henderlong & Lepper 2002).

**Parent view**
- Error types (article/gender, endings, substitutions, self-corrections, hesitations) shown as patterns, with a confidence note ("the app can mishear").
- Show "alone" vs "with help". No scores framed as deficits.

**Later live features (after the hackathon), only if:** a streaming ASR reaches a low false-alarm rate on German child speech, and an A/B test with LRS children measures self-correction and willingness to continue. The order to try them: (1) karaoke position tracking during the child's reading; (2) a gentle underline only on *uncorrected* errors, shown at the sentence end (LISTEN style); (3) never a mid-word interruption.

## Open questions

- No study directly compares live vs after-page ASR feedback for **dyslexic German** children, and none measures the effect of ASR false alarms on children's motivation in reading.
- What the best stuck-timeout is for LRS children, who are slow decoders. A 5 s timeout may interrupt real decoding effort; it could be adapted per child.
- Errorless vs trial-and-error for syllable decoding in LRS: no direct evidence found.
- Whether gender/article errors in German benefit from immediate correction: no reading-specific evidence found.
- Therrien 2004, Heubusch & Lloyd 1998 and Chard 2002 were read from abstracts or secondary summaries only. Check the full texts before quoting effect sizes in the pitch.

## Sources

- Bai, Y., Hubers, F., Cucchiarini, C., van Hout, R., & Strik, H. (2022). The effects of implicit and explicit feedback in an ASR-based reading tutor for Dutch first-graders. *Interspeech 2022*, 4476–4480. https://doi.org/10.21437/Interspeech.2022-10810
- Bai, Y., Hubers, F., Cucchiarini, C., van Hout, R., & Strik, H. (2025). Learning to read in first grade through a reading tutor that employs automatic speech recognition. *Technology, Knowledge and Learning*, 31, 1741–1761. https://doi.org/10.1007/s10758-025-09860-8
- Banerjee, S., Beck, J., & Mostow, J. (2003). Evaluating the effect of predicting oral reading miscues. *Eurospeech 2003*. https://www.isca-archive.org/eurospeech_2003/banerjee03_eurospeech.html
- Barbetta, P. M., Heron, T. E., & Heward, W. L. (1993). Effects of active student response during error correction on the acquisition, maintenance, and generalization of sight words. *JABA*, 26. https://doi.org/10.1901/jaba.1993.26-111
- Barbetta, P. M., Heward, W. L., & Bradley, D. M. (1993). Relative effects of whole-word and phonetic-prompt error correction on sight words. *JABA*, 26. https://doi.org/10.1901/jaba.1993.26-99
- Barbetta, P. M., Heward, W. L., Bradley, D. M., & Miller, A. D. (1994). Effects of immediate and delayed error correction on the acquisition and maintenance of sight words. *JABA*, 27. https://doi.org/10.1901/jaba.1994.27-177
- Begeny, J. C., Daly, E. J., & Valleley, R. J. (2006). Improving oral reading fluency through response opportunities: Phrase drill vs repeated readings. *J Behav Educ*, 15. https://doi.org/10.1007/s10864-006-9028-4
- Beigman Klebanov, B., Suhan, M., Wang, Z., & O'Reilly, T. (2024). From miscue to evidence of difficulty: Analysis of automatically detected miscues in oral reading for feedback potential. *BEA Workshop 2024*. https://aclanthology.org/2024.bea-1.38.pdf
- Berger, L., & Hauck-Thum, U. (2026). „Die KI hat halt ein Gehirn, wo ein Computer drin ist" – Perspektiven von Grundschulkindern zu einer Lautlese-App mit KI-gestützter Spracherkennung. *MiDU*, 8(1). https://doi.org/10.18716/OJS/MIDU/2026.1.15
- Blicher, S., Feingold, L., & Shany, M. (2016). Trait anxiety and preoccupation with reading disabilities in children and mothers. *J Learn Disabil*. https://doi.org/10.1177/0022219415624101
- Brummelman, E., Thomaes, S., Overbeek, G., Orobio de Castro, B., van den Hout, M., & Bushman, B. (2013). On feeding those hungry for praise: Person praise backfires in children with low self-esteem. *J Exp Psychol Gen*. https://doi.org/10.1037/a0031917
- Brummelman, E., Thomaes, S., Orobio de Castro, B., Overbeek, G., & Bushman, B. (2014). "That's not just beautiful—that's incredibly beautiful!" *Psychol Sci*. https://doi.org/10.1177/0956797613514251
- Chard, D. J., Vaughn, S., & Tyler, B.-J. (2002). A synthesis of research on effective interventions for building reading fluency with elementary students with LD. *J Learn Disabil*, 35(5). https://doi.org/10.1177/00222194020350050101
- Chard, D. J., Ketterlin-Geller, L. R., Baker, S. K., Doabler, C., & Apichatabutra, C. (2009). Repeated reading interventions for students with LD: Status of the evidence. *Exceptional Children*, 75(3). https://doi.org/10.1177/001440290907500301
- D'Agostino, J. V., Kelly, R. H., & Rodgers, E. M. (2019). Self-corrections and the reading progress of struggling beginning readers. *Reading Psychology*, 40, 525–550. https://doi.org/10.1080/02702711.2019.1629518
- Duchateau, J., et al. (2009). Developing a reading tutor: Design and evaluation of dedicated speech recognition and synthesis modules. *Speech Communication*. https://doi.org/10.1016/j.specom.2009.04.010
- Evidence for ESSA: Amira Learning. https://www.evidenceforessa.org/?p=665
- Flanagan, T., Georgiou, N. C., Scassellati, B., & Kushnir, T. (2024). School-age children are more skeptical of inaccurate robots than adults. *Cognition*, 249, 105814. https://doi.org/10.1016/j.cognition.2024.105814
- Galuschka, K., von Wirth, E., Krick, K., & Schulte-Körne, G. (2014). Effectiveness of treatment approaches for children and adolescents with reading disabilities: A meta-analysis of RCTs. *PLoS ONE*, 9, e89900. https://doi.org/10.1371/journal.pone.0089900
- Gao, L., Tejedor-García, C., Strik, H., & Cucchiarini, C. (2024). Reading miscue detection in primary school through automatic speech recognition. *Interspeech 2024*. https://doi.org/10.21437/Interspeech.2024-1180
- Google. Learn about Read Along. https://support.google.com/readalong/answer/12279465 ; Read Along in Google Classroom. https://support.google.com/edu/classroom/answer/14174515
- Goyen, J. D., & McClelland, D. J. (1994). Pause, Prompt and Praise: The need for more research. *J Res Read*. https://doi.org/10.1111/j.1467-9817.1994.tb00058.x
- Grønli, K. M., Walgermo, B. R., McTigue, E. M., & Uppstad, P. H. (2025). Feedback practices on young students' oral reading: A systematic review. *Rev Educ Res*, 96, 391–434. https://doi.org/10.3102/00346543241306070
- Hattie, J., & Timperley, H. (2007). The power of feedback. *Rev Educ Res*, 77, 81–112. https://doi.org/10.3102/003465430298487
- Hembise, C., Gelin, L., & Daniel, M. (2021). Lalilo: A reading assistant for children featuring speech recognition-based reading mistake detection. *Interspeech 2021 (Show & Tell)*, 4860–4861. https://www.semanticscholar.org/paper/33e24538132d3c4e5ab62ec31c991869b3133454
- Henderlong, J., & Lepper, M. R. (2002). The effects of praise on children's intrinsic motivation. *Psychol Bull*, 128(5). https://doi.org/10.1037/0033-2909.128.5.774
- Heubusch, J. D., & Lloyd, J. W. (1998). Corrective feedback in oral reading. *J Behav Educ*, 8. https://doi.org/10.1023/A:1022864707734
- Houghton, S., & Glynn, T. (1993). Peer tutoring of below average secondary readers using Pause, Prompt and Praise. *Behaviour Change*. https://doi.org/10.1017/S0813483900005568
- Ikeshita, H., Yamaguchi, S., Morioka, T., & Yamazoe, T. (2018). Effects of highlighting text on the reading ability of children with developmental dyslexia: A pilot study. *iJET*, 13(9). https://doi.org/10.3991/ijet.v13i09.8736
- Jenkins, J. R., & Larson, K. (1979). Evaluating error-correction procedures for oral reading. *J Spec Educ*, 13. https://doi.org/10.1177/002246697901300206
- Jenkins, J. R., Larson, K., & Fleisher, L. (1983). Effects of error correction on word recognition and reading comprehension. *LDQ*, 6. https://doi.org/10.2307/1510791
- Kamins, M. L., & Dweck, C. S. (1999). Person versus process praise and criticism. *Dev Psychol*, 35(3). https://doi.org/10.1037/0012-1649.35.3.835
- Keelor, J., Creaghead, N., Silbert, N., Breit-Smith, A., & Horowitz-Kraus, T. (2023). Impact of text-to-speech features on the reading comprehension of children with reading and language difficulties. *Annals of Dyslexia*, 73, 469–486. https://doi.org/10.1007/s11881-023-00281-9
- Lee, J., & Yoon, S. Y. (2017). The effects of repeated reading on reading fluency for students with reading disabilities: A meta-analysis. *J Learn Disabil*, 50(2). https://doi.org/10.1177/0022219415605194
- McNaughton, S. (1981). The influence of immediate teacher correction on self-corrections and proficient oral reading. *J Read Behav*, 13. https://doi.org/10.1080/10862968109547425
- McNaughton, S., & Glynn, T. (1981). Delayed versus immediate attention to oral reading errors: Effects on accuracy and self-correction. *Educ Psychol*, 1. https://doi.org/10.1080/0144341810010106
- Merrett, F., & Thorpe, S. (1996). How important is the praise element in Pause, Prompt and Praise? *Educ Psychol*. https://doi.org/10.1080/0144341960160208
- Microsoft. Use Reading Coach in Immersive Reader. https://support.microsoft.com/en-us/education/use-reading-coach-in-immersive-reader
- Mostow, J., & Aist, G. (1999). Giving help and praise in a reading tutor with imperfect listening. *CALICO Journal*, 16, 407–424. https://doi.org/10.1558/cj.v16i3.407-424
- Mostow, J., et al. (2003). Evaluation of an automated Reading Tutor that listens: Comparison to human tutoring and classroom instruction. *J Educ Comput Res*, 29, 61–117. https://doi.org/10.2190/06AX-QW99-EQ5G-RDCF
- Mostow, J., Nelson-Taylor, J., & Beck, J. E. (2013). Computer-guided oral reading versus independent practice. *J Educ Comput Res*, 49. https://doi.org/10.2190/EC.49.2.g
- Mueller, C. M., & Dweck, C. S. (1998). Praise for intelligence can undermine children's motivation and performance. *J Pers Soc Psychol*, 75(1). https://doi.org/10.1037/0022-3514.75.1.33
- National Reading Panel (2000). Report, ch. 3: Fluency. NICHD. https://www.nichd.nih.gov/sites/default/files/publications/pubs/nrp/Documents/ch3.pdf
- Ngo, T. T.-N., & Chen, H. H.-J. (2025). The impact of ASR-based reading tutor on young EFL learners' oral skills: Google Read Along. *CALL*. https://doi.org/10.1080/09588221.2025.2528784
- O'Connor, G., Glynn, T., & Tuck, B. (1987). Contexts for remedial reading: Practice reading and Pause, Prompt and Praise tutoring. *Educ Psychol*. https://doi.org/10.1080/0144341870070304
- O'Connor, R. E., White, A., & Swanson, H. L. (2007). Repeated reading versus continuous reading. *Exceptional Children*, 74. https://doi.org/10.1177/001440290707400102
- Pany, D., & McCoy, K. M. (1988). Effects of corrective feedback on word accuracy and reading comprehension of readers with learning disabilities. *J Learn Disabil*, 21. https://doi.org/10.1177/002221948802100905
- Perkins, V. L. (1988). Feedback effects on oral reading errors of children with learning disabilities. *J Learn Disabil*, 21. https://doi.org/10.1177/002221948802100412
- Rose, T. L., McEntire, E., & Dowdy, C. (1982). Effects of two error-correction procedures on oral reading. *LDQ*, 5. https://doi.org/10.2307/1510570
- Rosenberg, M. S. (1986). Error-correction during oral reading: A comparison of three techniques. *LDQ*, 9. https://doi.org/10.2307/1510463
- Shute, V. J. (2008). Focus on formative feedback. *Rev Educ Res*, 78, 153–189. https://doi.org/10.3102/0034654307313795
- Singh, N. N. (1990). Effects of two error-correction procedures on oral reading errors. *Behavior Modification*, 14. https://doi.org/10.1177/01454455900142005
- Singh, J., & Singh, N. N. (1985). Comparison of word-supply and word-analysis error-correction procedures. PubMed-indexed (journal not verified).
- Singh, N. N., Winton, A. S. W., & Singh, J. (1985). Effects of delayed versus immediate attention to oral reading errors. *Appl Res Ment Retard*, 6, 283–293. https://doi.org/10.1016/0270-3092(85)90002-5
- Spaai, G. W. G., Ellermann, H. H., & Reitsma, P. (1991). Effects of segmented and whole-word sound feedback on learning to read single words. *J Educ Res*, 84, 204–214. https://doi.org/10.1080/00220671.1991.10886017
- Stevens, E. A., Walker, M. A., & Vaughn, S. (2017). The effects of reading fluency interventions on reading fluency and comprehension of elementary students with LD: 2001–2014. *J Learn Disabil*, 50(5), 576–590. https://doi.org/10.1177/0022219416638028
- Therrien, W. J. (2004). Fluency and comprehension gains as a result of repeated reading: A meta-analysis. *Remedial Spec Educ*, 25(4), 252–261. https://doi.org/10.1177/07419325040250040801 (components per Therrien & Kubina 2006 summary: https://centralreach.com/wp-content/uploads/2019/04/2007-Therrien-and-Kubina.pdf)
- van Daal, V. H. P., & Reitsma, P. (1990). Effects of independent word practice with segmented and whole-word sound feedback in disabled readers. *J Res Read*, 13. https://doi.org/10.1111/j.1467-9817.1990.tb00330.x
- Visser, L., et al. (2020). Comorbidities between specific learning disorders and psychopathology in elementary school children in Germany. *Front Psychiatry*, 11, 292. https://doi.org/10.3389/fpsyt.2020.00292
- Warmington, M., Hitch, G. J., & Gathercole, S. E. (2012, online). Improving word learning in children using an errorless technique. *J Exp Child Psychol*. https://doi.org/10.1016/j.jecp.2012.10.007
- Wexler, J., Vaughn, S., Edmonds, M., & Reutebuch, C. K. (2008). A synthesis of fluency interventions for secondary struggling readers. *Reading and Writing*. https://doi.org/10.1007/s11145-007-9085-7
- Wheldall, K., & Mettem, P. (1985). Behavioural peer tutoring: Pause, prompt and praise. *Educ Psychol*, 5. https://doi.org/10.1080/0144341850050104
