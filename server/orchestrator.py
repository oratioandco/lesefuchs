"""Next step after a reading. The local model picks among allowed moves; rules guard it and take over on failure.
The child only ever sees phrases.json text filled with phrase_vars, never model prose."""
from __future__ import annotations

import json
import random

import lemonade

SCHEMA = {
    "type": "object",
    "properties": {
        "_type": {"type": "string", "enum": ["spell", "reread", "freed"]},
        "word": {"type": "string"},
        "reason": {"type": "string"},
    },
    "required": ["_type"],
}

SYSTEM = """Du bist der Lernplaner einer Lese-App für Kinder mit Leseschwierigkeiten (LRS).
Nach jedem Vorlesen entscheidest du den nächsten Schritt. Erlaubt:
- "spell": ein kniffliges Wort in Silben üben (nur ein Wort aus der Liste "tricky", das noch nicht geübt wurde)
- "reread": die Seite noch einmal lesen (wiederholtes Lesen stärkt die Flüssigkeit)
- "freed": fertig, der Wald ist ganz wach (nach höchstens 3 Lesedurchgängen, oder wenn alles flüssig war)
Regeln: Höchstens 2 Wörter pro Seite üben. Nach dem Üben die Seite noch einmal lesen lassen.
Antworte nur mit JSON: {"_type": ..., "word": ..., "reason": "kurz"}"""


def rules(res: dict, reading_no: int, practiced: list[str], must_reread: bool = False) -> dict:
    if must_reread and reading_no < 3:
        return {"_type": "reread"}  # practice is followed by reading the page again (repeated reading)
    todo = [w for w in res.get("tricky", []) if w not in practiced]
    if reading_no >= 3 or (res.get("accuracy", 0) >= 0.97 and not todo):
        return {"_type": "freed"}
    if todo and len(practiced) < 2 * reading_no:
        return {"_type": "spell", "word": todo[0]}
    return {"_type": "reread"}


def phrase(step: dict, res: dict, phrases: dict, prev: dict | None = None) -> dict:
    t = step["_type"]
    if t == "spell":
        key, vars_ = "tricky_word_offer", {"word": step["word"]}
    elif t == "reread":
        key, vars_ = "reread_invite", {}
    else:
        key, vars_ = ("all_smooth" if res.get("accuracy", 0) >= 0.97 else "freed"), {}
    options = phrases.get(key, [""])
    text = random.choice(options) if isinstance(options, list) else options
    return {**step, "phrase_key": key, "phrase_vars": vars_, "phrase": text.format(**vars_)}


def decide(res: dict, reading_no: int, practiced: list[str], phrases: dict, must_reread: bool = False) -> dict:
    if res.get("quality") == "low":  # we did not hear the child well: ask again, never mark words
        opts = phrases.get("no_audio_heard", ["Ich habe dich nicht gut gehört. Liest du es mir noch einmal vor?"])
        return {"_type": "reread", "phrase_key": "no_audio_heard", "phrase_vars": {},
                "phrase": random.choice(opts) if isinstance(opts, list) else opts, "source": "rules", "reason": "audio quality too low"}
    fallback = rules(res, reading_no, practiced, must_reread)
    if must_reread and reading_no < 3:
        return {**phrase(fallback, res, phrases), "source": "rules", "reason": "practice done, read the page again"}
    summary = {
        "reading_no": reading_no,
        "accuracy": res.get("accuracy"),
        "wpm": res.get("wpm"),
        "pauses": res.get("pauses"),
        "tricky": res.get("tricky", []),
        "already_practiced": practiced,
    }
    source = "model"
    try:
        todo = [w for w in summary["tricky"] if w not in practiced]
        schema = json.loads(json.dumps(SCHEMA))
        if todo:  # constrain the word to the candidates so a 4B model cannot invent or garble one
            schema["properties"]["word"] = {"type": "string", "enum": todo}
        else:
            schema["properties"]["_type"]["enum"] = ["reread", "freed"]
            schema["properties"].pop("word")
        out = lemonade.chat_json(SYSTEM, json.dumps(summary, ensure_ascii=False), schema)
        t = out.get("_type")
        if isinstance(out.get("word"), str):
            out["word"] = out["word"].strip(" '\",.")
        ok = t in ("spell", "reread", "freed")
        if t == "spell":
            ok = out.get("word") in summary["tricky"] and out.get("word") not in practiced
        if t == "freed" and reading_no < 2 and summary["tricky"]:
            ok = False  # never end before the child had a chance to practise
        step = {"_type": t, **({"word": out["word"]} if t == "spell" else {})} if ok else fallback
        if not ok:
            source = "rules"
        reason = out.get("reason", "") if ok else "model choice rejected by guard"
    except Exception as e:  # model down or invalid JSON: the rules keep the demo going
        step, source, reason = fallback, "rules", f"model unavailable: {type(e).__name__}"
    return {**phrase(step, res, phrases), "source": source, "reason": reason}
