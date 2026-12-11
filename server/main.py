"""Lesefuchs backend (built during the hackathon).

Run: npm run server   (or: cd server && .venv/bin/uvicorn main:app --reload --port 8000)
Models run locally on Lemonade (http://localhost:13305/api/v1): Whisper-Large-v3-Turbo for speech,
Qwen3-VL-4B for the next-step decision. TTS: Piper (de_DE-thorsten-medium), fully offline.
"""
from __future__ import annotations

import json
import subprocess
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

import align
import lemonade
import orchestrator
import tts

ROOT = Path(__file__).resolve().parent.parent
TEXTS = {t["id"]: t for t in json.loads((ROOT / "assets/content/texts.json").read_text())["texts"]}
PHRASES = json.loads((ROOT / "assets/content/phrases.json").read_text())

app = FastAPI(title="Lesefuchs")
SESSIONS: dict[str, dict] = {}  # in memory only: nothing about the child is written to disk
LAST: dict = {}  # last analyse result, for the developer view only


def page_words(text_id: str, first_sentence: int = 0, n_sentences: int = 0) -> list[str]:
    """Reference words of a text; optionally only the n sentences shown on screen (0 = all)."""
    t = TEXTS.get(text_id)
    if not t:
        raise HTTPException(404, f"unknown text {text_id}")
    sents = t["sentences"][first_sentence:first_sentence + n_sentences] if n_sentences > 0 else t["sentences"]
    return [w["w"] + w.get("p", "") for s in sents for w in s["words"]]


def to_wav16k(data: bytes) -> bytes:
    """Browser audio (webm/ogg/mp4/wav) -> 16 kHz mono WAV, via local ffmpeg."""
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0", "-ac", "1", "-ar", "16000", "-f", "wav", "pipe:1"],
        input=data, capture_output=True, check=False,
    )
    if p.returncode != 0 or len(p.stdout) < 1000:
        raise HTTPException(400, "could not decode audio")
    return p.stdout


def syllables(text_id: str, word: str) -> list[str]:
    """Syllables for the Silbenzauber, from the prepared content pack (never from the model)."""
    import re
    key = re.sub(r"[^\wäöüß]", "", word.lower())
    texts = [TEXTS[text_id]] if text_id in TEXTS else list(TEXTS.values())
    for t in texts:
        for s in t["sentences"]:
            for w in s["words"]:
                if re.sub(r"[^\wäöüß]", "", w["w"].lower()) == key:
                    return w["syl"]
    return [word]


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "lemonade": lemonade.alive()}


@app.get("/api/texts")
def texts() -> list[dict]:
    return [{"id": t["id"], "title": t["title"], "level": t["level"], "grade": t["grade"]} for t in TEXTS.values()]


@app.get("/api/texts/{text_id}")
def text(text_id: str) -> dict:
    if text_id not in TEXTS:
        raise HTTPException(404)
    return TEXTS[text_id]


@app.post("/api/session")
def new_session(body: dict) -> dict:
    sid = uuid.uuid4().hex[:12]
    SESSIONS[sid] = {"text_id": body.get("text_id", ""), "readings": [], "practiced": []}
    return {"session": sid}


@app.post("/api/analyse")
async def analyse(
    audio: UploadFile = File(...),
    text_id: str = Form(...),
    reading_no: int = Form(1),
    session: str = Form(""),
    first_sentence: int = Form(0),
    n_sentences: int = Form(0),
) -> dict:
    ref = page_words(text_id, first_sentence, n_sentences)
    wav = to_wav16k(await audio.read())
    t0 = time.time()
    tr = lemonade.transcribe(wav)
    hyp = align.drop_trailing_hallucination(align.merge_tokens(tr), ref)
    result = align.analyse(ref, hyp, wav)
    result["asr_s"] = round(time.time() - t0, 1)
    result["transcript"] = " ".join(h["w"] for h in hyp)
    LAST.clear(); LAST.update(result)
    if session:
        s = SESSIONS.setdefault(session, {"text_id": text_id, "readings": [], "practiced": []})
        s["spelled_since_read"] = False
        s["readings"].append({"reading_no": reading_no, **{k: result[k] for k in ("wpm", "accuracy", "tricky", "pauses")}})
    return result


@app.post("/api/next-step")
def next_step(body: dict) -> dict:
    sess = SESSIONS.get(body.get("session", ""))
    practiced = body.get("history") or (sess or {}).get("practiced", [])
    res = body.get("analyse_result") or {}
    todo_left = [w for w in res.get("tricky", []) if w not in practiced]
    # after practice: one more word if any is left (max 2 per page), else read the page again
    must_reread = bool(sess and sess.get("spelled_since_read") and (not todo_left or len(practiced) >= 2))
    step = orchestrator.decide(res, int(body.get("reading_no", 1)), practiced, PHRASES["child"], must_reread)
    if step.get("_type") == "spell" and step.get("word"):
        step["syllables"] = syllables(sess["text_id"] if sess else body.get("text_id", ""), step["word"])
    if sess is not None and step.get("_type") == "spell" and step.get("word"):
        sess["practiced"].append(step["word"])
        sess["spelled_since_read"] = True
    return step


@app.get("/api/tts")
def speak(text: str, rate: float = 1.0) -> Response:
    return Response(tts.synth(text, rate), media_type="audio/wav")


@app.get("/api/adult/{session}")
def adult(session: str) -> dict:
    s = SESSIONS.get(session)
    if not s:
        raise HTTPException(404)
    r = s["readings"]
    return {
        "wpm_by_reading": [x["wpm"] for x in r],
        "accuracy": r[-1]["accuracy"] if r else None,
        "practice_words": s["practiced"],
        "pauses": r[-1]["pauses"] if r else 0,
    }


@app.get("/api/debug/last")
def debug_last() -> dict:
    """Ranked view of the last reading: every word with an error, pause or repeat, most suspicious first."""
    ws = [w for w in LAST.get("words", []) if w["op"] != "ok" or w["pause_before"]]
    rank = lambda w: ({"sub": 2, "del": 1.6, "repeat": 1}.get(w["op"], 0) + (1.5 if w["pause_before"] else 0) + (0.5 if w["conf"] < 0.6 else 0))
    return {"tricky": LAST.get("tricky", []), "transcript": LAST.get("transcript", ""),
            "ranked": sorted(({**w, "score": round(rank(w), 2)} for w in ws), key=lambda w: -w["score"])}
