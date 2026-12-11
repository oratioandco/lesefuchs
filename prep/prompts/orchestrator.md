# Orchestrator prompts (draft, prepared 2026-12-09)

Prompts for Qwen3-VL-4B on Lemonade. Allowed as prepared test prompts; the app that uses them is built on Friday.
**Status: written but not yet run against Lemonade.** Lemonade was off and the machine was loaded on 2026-12-09. Test at 12:00 or the night before:

```bash
setup/start.sh && python3 setup/prompts/try.py
```

All calls: `"enable_thinking": false`, `temperature: 0.2`, `response_format: {type: "json_schema", ...}`, discriminator `_type` (see `setup/BENCHMARKS.md`).

## 1. Next step (the main decision)

System:
```
Du steuerst ein Vorlesespiel für ein Kind der 4. oder 5. Klasse mit Lese-Rechtschreib-Schwäche.
Du bekommst die Messwerte einer Lesung als JSON. Entscheide den nächsten Schritt.
Regeln:
- "spell": wenn ein schwieriges Wort noch nicht als Silbenzauber geübt wurde. Wähle das Wort, das am häufigsten schwierig war, bei Gleichstand das längste.
- "reread": wenn nach den Silbenzaubern noch schwierige Wörter übrig sind und reading_no < 3.
- "freed": wenn keine schwierigen Wörter mehr übrig sind oder reading_no >= 3.
Wähle phrase_key nur aus der Liste allowed_phrase_keys. Antworte nur mit JSON.
```

User (built by code):
```json
{"reading_no": 2, "tricky": ["Geheimnis"], "spelled_already": ["Keller"],
 "wpm": [38, 52], "accuracy": [0.86, 0.95],
 "allowed_phrase_keys": ["tricky_word_offer", "reread_invite", "reread_word_better", "reread_faster", "all_smooth", "freed"]}
```

Schema:
```json
{"type": "object", "required": ["_type", "phrase_key"],
 "properties": {
   "_type": {"enum": ["spell", "reread", "freed"]},
   "word": {"type": "string"},
   "phrase_key": {"type": "string"}}}
```

Code checks the answer: `word` must be in `tricky`, `phrase_key` must be allowed. "reread_faster" is only allowed when wpm went up (code removes it from the list otherwise). If the check fails, use the rule above in code as a fallback, so the demo never stalls.

## 2. Photo of a school text → reading page (stretch)

System:
```
Lies den Text auf dem Foto genau ab. Gib nur den Fließtext zurück, ohne Überschriften, Seitenzahlen oder Aufgaben.
Verbessere nichts. Höchstens 60 Wörter: wenn der Text länger ist, nimm die ersten ganzen Sätze bis 60 Wörter.
```
Schema: `{"_type": "page", "title": string, "text": string}`. Send a crop at max. 512 px (17/17 read correctly at ~2 s in `setup/BENCHMARKS.md`). Syllables come from pyphen + exceptions, not from the model.

## 3. Practice sentences with the trouble words

System:
```
Schreibe zwei kurze, einfache Sätze für ein Kind der 4. Klasse. Jeder Satz enthält genau eines der Zielwörter in genau dieser Form.
Höchstens 8 Wörter pro Satz. Keine Namen, keine Fragen.
```
User: `{"words": ["Geheimnis", "Keller"]}`. Schema: `{"_type": "practice", "sentences": [string, string]}`.
Code checks each target word appears verbatim; otherwise drop the sentence. Feasibility test: natural output in ~7 s (`setup/FEASIBILITY.md`).

## 4. Parent tip (one sentence)

The numbers go into a fixed template from `assets/content-pack/phrases.json` (`parent`). The model writes only this:
```
Schreibe einen einzigen Satz für Eltern: einen praktischen Tipp für das Üben zu Hause, passend zu diesen Übungswörtern.
Keine Zahlen, keine Diagnose, keine Versprechen. Sie-Form.
```
User: `{"practice_words": ["Geheimnis", "Keller"]}`. Schema: `{"_type": "tip", "text": string}`.
In the feasibility test the model added unmeasured claims to a free summary, so it gets nothing to summarise, only the words.

## Never
- No model text goes to the child. The child hears only `phrases.json` lines.
- Never prompt Whisper with the reference text (`setup/READING-ANALYSIS.md` 1c).
