# Reading levels for Lesefuchs texts (2026-12-10)

Four levels, from a child with severe LRS who is learning to read from scratch (L1) to about Klasse 3–4 (L4). Every rule below is measured by `assets/content-pack/levels.py`, which `check.py` also runs. The texts are in `assets/content-pack/texts.json` (field `level`), with the source in `assets/reading-texts/texte-stufen-1-4.md`.

**What is sourced and what is ours:** the *order* of grapheme patterns follows Reuter-Liehr and the Kieler Leseaufbau (below). The *numbers* (words per page, sentence length, thresholds) are our design choices, picked to fit one app page and calibrated on the three original Grade 4–5 texts. No study validates these exact numbers.

## The four levels

| | L1 Erstlesen | L2 Aufbau | L3 Ausbau | L4 Klasse 3–4 |
|---|---|---|---|---|
| Who | Severe LRS, starts from syllables | Reads simple syllables securely | Reads short texts syllable by syllable | Close to grade level |
| Words per page | 20–35 | 30–50 | 45–70 | 55–90 |
| Max words per sentence | 5 | 7 | 10 | 14 |
| Max syllables per word | 2 | 3 | 3 | 5 |
| Lautgetreu words (min share) | 70% | 60% | 40% | no minimum |
| LIX (max) | 15 | 20 | 30 | 40 |
| Tense | Präsens | Präsens | Präteritum | Präteritum |
| Articles: tokens / distinct forms / dative or accusative forms (min) | 3 / 2 / 0 | 4 / 3 / 0 | 5 / 3 / 2 | 5 / 3 / 2 |

### Grapheme patterns per level

Each level allows everything from the levels below it.

| Level | Adds | Examples |
|---|---|---|
| **L1** | Single letters with one sound each: a e i o u, ä ö ü, m n l r s f w j, h at the start of a syllable, t p k d b g (not at the end of a syllable). Syllables (C)V(C): at most one consonant before and one after the vowel. Final -e. | Ro·se, mü·de, Lam·pe, Hut, Ru·he |
| **L2** | sch, ei, au, ie, z; consonant clusters at the start of a syllable (bl, dr, fr, pf, schl …) and at the end (lt, rt, ft, rmt …), so that Präsens verbs work | schläft, Blu·me, Pfo·te, friert, Pil·ze |
| **L3** | st/sp at the start of a syllable, ch, chs, ck, tz, doubled consonants, ng/nk, unstressed endings -en/-er/-el, Dehnungs-h, final devoicing (Wald, lag), eu/äu, ß, qu, aa/ee/oo, v in ver-/vor-/von/vom/viel/vier | Stern, Nuss, Glüh·würm·chen, ver·gra·ben, Freu·de |
| **L4** | Everything: other v, ph, th, x, y, c, words of 4–5 syllables, long compounds | Pilz·la·ter·nen, Baum·stumpf, I·gel·kin·der, ant·wor·te·te |

**Sight words (Lernwörter).** A few very frequent or story-core words are exempt from their level's pattern limits. Early readers learn them as whole words, like the character names in a primer. L1: der, die, ein, eine, und, ist, sie, Fuchs, Wald, Igel, wach. L2 adds: Lesefuchs, ich, nicht, auch, Buch, einen. They still count against the lautgetreu share. The list is our choice, not taken from a programme.

**How "lautgetreu" is measured.** A word counts as lautgetreu (spelled as spoken) unless it contains a marker that a child can't derive from the sounds alone: ie, Dehnungs-h, doubled consonants, ck, tz, ß, aa/ee/oo, final devoicing (b/d/g at the end of a syllable), st/sp at the start of a syllable, chs, qu, äu, v and foreign spellings. Regular multi-letter graphemes (sch, ch, ei, au, eu, ng) and clusters count as lautgetreu but are introduced by level. This follows the idea of Reuter-Liehr's alphabetic stages (words written as spoken) before the orthographic and morphemic stages; the marker list itself is our operationalisation [unverified against her full material].

**Unstressed endings.** In L1–L2, -en/-er/-el endings are avoided (Igel is a sight word). That is stricter than the Kieler Leseaufbau, which introduces -en, -er and -el early as one sound each (see sources). Reason: in our validation, endings are one of the most common error types, so we only bring them in when the text also trains them on purpose (L3).

### Target patterns in every text

In our validation readings (one child, 3 readings), the most common error types were **article/gender swaps** (13) and **changed or swallowed endings** (11) (`research/reading-assessment-validation.md`, error profile). So every text deliberately contains several article + noun pairs:
- L1–L2: der/die/das, ein/eine, in short nominal sentences ("Der Hut ist rot." "Ein Pilz wärmt die Nase.").
- L3–L4: also dative and accusative forms (dem, den, einem, einen, im, am) and adjective or possessive endings ("unter dem Laub und hinter einem Stein", "mit seiner Laterne", "auf einen Ast").

The checker counts article tokens, distinct forms and dative/accusative forms. It doesn't parse adjective endings; those were placed by hand.

### Syllable coloring

Whole-page syllable coloring (blue #2F5F9E / amber #A0620B) is an optional per-child aid set by an adult, not a property of the level. It fades as the child gets more secure: off, long words only, all words. The evidence supports syllable marking only as a temporary aid for individual weak decoders (Brügelmann; Häikiö et al.), not permanent coloring for everyone (`research/lrs-landscape.md`, section "Severe LRS"). The stored syllables in `texts.json` serve Silbenzauber, karaoke timing and this optional coloring.

## The texts

| Level | id | Title | Words | LIX |
|---|---|---|---|---|
| 1 | igel-im-hut | Wo ist der Igel? | 34 | 4.2 |
| 1 | die-rote-rose | Die Rose | 30 | 4.3 |
| 2 | der-fuchs-liest | Der Fuchs liest | 37 | 10.0 |
| 2 | drei-pilze | Drei Pilze | 38 | 4.8 |
| 3 | nuss-im-dunkeln | Die Nuss im Dunkeln | 60 | 21.0 |
| 3 | alte-laterne | Die alte Laterne | 66 | 25.5 |
| 4 | laternenfest | Das Laternenfest | 84 | 33.8 |
| 4 | eichhoernchen-schlaflos | Das Eichhörnchen kann nicht schlafen | 90 | 32.6 |
| 4 | uhu-im-nebel, geheimnis-im-keller, igel-im-winter | the three originals (Grade 4–5), indices 0–2 unchanged for `setup/bench/reading` | 74, 77, 67 | 18.2, 26.5, 30.5 |

The three originals pass L4. The owl in "Der Uhu im Nebel" is a story animal, not a narrator.

Syllables: pyphen 0.19.0 `de_DE` (`left=1, right=2`) with the merge rule and `syllable-exceptions.json`, then reviewed by hand. No manual fixes were needed for these 8 texts.

## Sources

- **Reuter-Liehr, C.** *Lautgetreue Lese-Rechtschreibförderung* (Verlag Dr. Dieter Winkler, Bochum; Band 4, 5th ed. 2022). The table of contents lists "Phonemstufe 3 / Cluster mit Dauerkonsonanten": https://www.lehmanns.ch/media/612474/1. Overall structure: 16 stages, alphabetic (1–6), orthographic (7–11), morphemic (12–16). Stages 1–6: lautgetreue Wörter mit Dauerkonsonanten, mit Stoppkonsonanten, mit Konsonantenhäufungen, then st/sp, ß after long vowels and after ei/au/eu, qu. Taken from a Bremen LIS teacher handout "Die Rechtschreibleiter" (2008), seen only as a search snippet; the PDF now returns 404: https://www.lis.bremen.de/sixcms/media.php/13/Bremen-29-9-08-Die+Rechtschreibleiter.pdf **[partly unverified]**. No peer-reviewed controlled evaluation of the programme found (`research/lrs-landscape.md`).
- **Dummer-Smoch, L. & Hackethal, R.** *Kieler Leseaufbau* (Veris). Letters introduced in three difficulty steps: long vowels and continuant consonants first, then stops, then the rest. The first stages use simple structures (KV-KVK, e.g. RO-SEN); vowels mostly long up to Stufe 11; -en/-er/-el introduced as one sound; consonant clusters at the start of a word in Stufe 11 (FRA-GEN), in the middle in Stufe 12 (WOL-KEN). From secondary descriptions found by web search, not from the handbook itself **[unverified against the handbook]**. Publisher listing: https://www.buecher-stube.de/kieler-leseaufbau-handbuch. No controlled LRS evidence (`research/reading-training-evidence.md`).
- **Silbenmethode / syllable-based training:** S3 guideline AWMF 028-044, grade A for segmentation into phonemes, syllables and morphemes; German RCTs of syllable-based word training (Müller, Richter & Karageorgos), all cited with links in `research/lrs-landscape.md`.
- **LIX:** Björnsson, C. H. (1968). *Läsbarhet*. Stockholm: Liber. LIX = average sentence length + percentage of words longer than six letters; below 40 = children's and youth literature. Calculator and scale: Lenhard, W. & Lenhard, A. (2014–2022), https://www.psychometrica.de/lix.html, DOI 10.13140/RG.2.1.1512.3447. The L1–L3 limits are our own steps below 40.
- **Syllable coloring:** Brügelmann https://doi.org/10.25656/01:33973 and https://doi.org/10.25656/01:34472; Häikiö, Hyönä & Bertram 2015 https://doi.org/10.1080/20445911.2014.982126 (via `research/lrs-landscape.md`).
