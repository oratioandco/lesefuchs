"""Run the next-step and practice prompts from orchestrator.md against Lemonade once each.
usage: python3 setup/prompts/try.py   (Lemonade on :13305 with Qwen3-VL-4B-Instruct-GGUF loaded)"""
import json, time, urllib.request

URL = "http://localhost:13305/api/v1/chat/completions"
MODEL = "Qwen3-VL-4B-Instruct-GGUF"

NEXT_SYS = """Du steuerst ein Vorlesespiel für ein Kind der 4. oder 5. Klasse mit Lese-Rechtschreib-Schwäche.
Du bekommst die Messwerte einer Lesung als JSON. Entscheide den nächsten Schritt.
Regeln:
- "spell": wenn ein schwieriges Wort noch nicht als Silbenzauber geübt wurde. Wähle das Wort, das am häufigsten schwierig war, bei Gleichstand das längste.
- "reread": wenn nach den Silbenzaubern noch schwierige Wörter übrig sind und reading_no < 3.
- "freed": wenn keine schwierigen Wörter mehr übrig sind oder reading_no >= 3.
Wähle phrase_key nur aus der Liste allowed_phrase_keys. Antworte nur mit JSON."""
NEXT_SCHEMA = {"type": "object", "required": ["_type", "phrase_key"], "properties": {
    "_type": {"enum": ["spell", "reread", "freed"]}, "word": {"type": "string"}, "phrase_key": {"type": "string"}}}
KEYS = ["tricky_word_offer", "reread_invite", "reread_word_better", "reread_faster", "all_smooth", "freed"]
CASES = [  # (input, expected _type)
    ({"reading_no": 1, "tricky": ["Geheimnis", "Keller"], "spelled_already": [], "wpm": [38], "accuracy": [0.86]}, "spell"),
    ({"reading_no": 2, "tricky": ["Keller"], "spelled_already": ["Geheimnis", "Keller"], "wpm": [38, 52], "accuracy": [0.86, 0.95]}, "reread"),
    ({"reading_no": 3, "tricky": [], "spelled_already": ["Geheimnis", "Keller"], "wpm": [38, 52, 61], "accuracy": [0.86, 0.95, 1.0]}, "freed"),
]

PRAC_SYS = """Schreibe zwei kurze, einfache Sätze für ein Kind der 4. Klasse. Jeder Satz enthält genau eines der Zielwörter in genau dieser Form.
Höchstens 8 Wörter pro Satz. Keine Namen, keine Fragen."""
PRAC_SCHEMA = {"type": "object", "required": ["_type", "sentences"], "properties": {
    "_type": {"const": "practice"}, "sentences": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2}}}


def call(system, user, schema):
    body = {"model": MODEL, "temperature": 0.2, "enable_thinking": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": json.dumps(user, ensure_ascii=False)}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "out", "schema": schema}}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    out = json.load(urllib.request.urlopen(req, timeout=120))["choices"][0]["message"]["content"]
    return json.loads(out), time.time() - t


ok = 0
for inp, want in CASES:
    inp = dict(inp, allowed_phrase_keys=KEYS)
    got, dt = call(NEXT_SYS, inp, NEXT_SCHEMA)
    good = got.get("_type") == want and got.get("phrase_key") in KEYS and (want != "spell" or got.get("word") in inp["tricky"])
    ok += good
    print(f"{'OK ' if good else 'BAD'} {dt:4.1f}s want={want} got={got}")
got, dt = call(PRAC_SYS, {"words": ["Geheimnis", "Keller"]}, PRAC_SCHEMA)
print(f"practice {dt:4.1f}s {got}")
print(f"next-step: {ok}/{len(CASES)}")
