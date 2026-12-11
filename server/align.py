"""Align the Whisper transcript to the known page text and derive reading signals."""
from __future__ import annotations

import io
import re
import wave

import numpy as np

PAUSE_S = 0.6  # silence before a word that counts as a hesitation


def norm(w: str) -> str:
    return re.sub(r"[^\wäöüß]", "", w.lower())


def merge_tokens(tr: dict) -> list[dict]:
    """Whisper words are sub-word tokens; merge on leading space. Onset from t_dtw (centiseconds) if present."""
    out: list[dict] = []
    for seg in tr.get("segments", []):
        for t in seg.get("words", []):
            txt = t.get("word", "")
            onset = t["t_dtw"] / 100 if t.get("t_dtw", -1) >= 0 else t.get("start", 0.0)
            if txt.startswith(" ") or not out:
                out.append({"w": txt.strip(), "t0": onset, "t1": t.get("end", onset), "p": t.get("probability", 1.0)})
            else:
                out[-1]["w"] += txt
                out[-1]["t1"] = t.get("end", out[-1]["t1"])
                out[-1]["p"] = min(out[-1]["p"], t.get("probability", 1.0))
    # split hyphenated restarts like "Karazen-Kratzen" into separate attempts
    res: list[dict] = []
    for h in out:
        parts = [p for p in h["w"].split("-") if p]
        if len(parts) > 1 and all(len(p) > 2 for p in parts):
            res += [{**h, "w": p} for p in parts]
        elif norm(h["w"]):
            res.append(h)
    return res


def drop_trailing_hallucination(hyp: list[dict], ref: list[str]) -> list[dict]:
    """Whisper sometimes invents a sentence in trailing silence: drop words after the last one matching the page's end."""
    tail = {norm(w) for w in ref[-4:]}
    for k in range(len(hyp) - 1, -1, -1):
        if norm(hyp[k]["w"]) in tail:
            return hyp[: k + 1]
    return hyp


def _sim(a: str, b: str) -> float:
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    # character overlap (cheap Dice on bigrams)
    A = {a[i:i + 2] for i in range(len(a) - 1)} or {a}
    B = {b[i:i + 2] for i in range(len(b) - 1)} or {b}
    return 2 * len(A & B) / (len(A) + len(B))


def levenshtein(ref: list[str], hyp: list[str]) -> list[tuple[str, int | None, int | None]]:
    n, m = len(ref), len(hyp)
    D = np.zeros((n + 1, m + 1))
    D[:, 0] = np.arange(n + 1)
    D[0, :] = 0  # free leading insertions: talk before the page starts ("check, check") is ignored
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = 0.0 if ref[i - 1] == hyp[j - 1] else (0.6 if _sim(ref[i - 1], hyp[j - 1]) > 0.4 else 1.0)
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + s)
    i, j, ops = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            s = 0.0 if ref[i - 1] == hyp[j - 1] else (0.6 if _sim(ref[i - 1], hyp[j - 1]) > 0.4 else 1.0)
            if D[i, j] == D[i - 1, j - 1] + s:
                ops.append(("ok" if s == 0 else "sub", i - 1, j - 1)); i -= 1; j -= 1; continue
        if i > 0 and D[i, j] == D[i - 1, j] + 1:
            ops.append(("del", i - 1, None)); i -= 1; continue
        if i == 0:
            ops.append(("ins", None, j - 1)); j -= 1; continue
        ops.append(("ins", None, j - 1)); j -= 1
    return ops[::-1]


def rms_silences(wav: bytes, frame_s: float = 0.02) -> list[tuple[float, float]]:
    """Energy-based silence spans (start, end) in seconds; threshold from the recording's own noise floor."""
    with wave.open(io.BytesIO(wav)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    hop = int(sr * frame_s)
    if len(x) < hop * 5:
        return []
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-6)
    thr = np.percentile(db, 10) + 6
    quiet = db < thr
    spans, start = [], None
    for k, q in enumerate(quiet):
        if q and start is None:
            start = k
        if not q and start is not None:
            if (k - start) * frame_s >= PAUSE_S:
                spans.append((start * frame_s, k * frame_s))
            start = None
    return spans


def analyse(ref_words: list[str], hyp: list[dict], wav: bytes) -> dict:
    ref = [norm(w) for w in ref_words]
    hn = [norm(h["w"]) for h in hyp]
    ops = levenshtein(ref, hn)
    silences = rms_silences(wav)
    words, prev_end = [], 0.0
    for op, ri, hi in ops:
        h = hyp[hi] if hi is not None else None
        if op == "ins":
            # an inserted word equal to the next/previous ref word is a repetition (restart), not an error
            nxt = next((r for o, r, _ in ops if r is not None and o != "ins" and words and r > words[-1]["i"]), None)
            if words and (hn[hi] == ref[words[-1]["i"]] or (nxt is not None and _sim(hn[hi], ref[nxt]) > 0.5)):
                words[-1]["repeat"] = True
            prev_end = h["t1"]
            continue
        t = h["t0"] if h else None
        gap = (t - prev_end) if (t is not None and words) else 0.0
        quiet = any(s <= t <= e + 0.15 and e - s >= PAUSE_S for s, e in silences) if t is not None else False
        pause = round(gap, 2) if gap >= PAUSE_S and (quiet or not silences) else 0.0
        words.append({"i": ri, "ref": ref_words[ri], "heard": h["w"] if h else "", "op": op, "t": t,
                      "pause_before": pause, "conf": round(h["p"], 2) if h else 0.0})
        if h:
            prev_end = h["t1"]
    # pauses from the audio itself: Whisper often stretches the previous word over a pause, so word gaps hide hesitations.
    # A silence counts for the word whose onset is nearest to the end of the silence.
    timed = [w for w in words if w["t"] is not None]
    for s0, e0 in silences:
        if not timed or e0 <= timed[0]["t"] - 0.3:
            continue  # silence before the first word
        w = min(timed, key=lambda x: abs(x["t"] - e0))
        if abs(w["t"] - e0) <= 0.8 and w is not timed[0]:
            w["pause_before"] = max(w["pause_before"], round(e0 - s0, 2))
    # onset-to-onset: in a noisy room the audio never gets quiet, but a hesitation still shows as a late onset.
    # expected duration of the previous word ~ 0.08 s per letter + 0.15 s
    for a, b in zip(timed, timed[1:]):
        est = (b["t"] - a["t"]) - (0.08 * len(norm(a["ref"])) + 0.15)
        if est >= 1.2 and b["i"] == a["i"] + 1:  # stricter than silence-based: onsets are noisier
            b["pause_before"] = max(b["pause_before"], round(est, 2))
    for w in words:
        if w.pop("repeat", False) and w["op"] == "ok":
            w["op"] = "repeat"
    n_err = sum(w["op"] in ("sub", "del") for w in words)
    dur = (hyp[-1]["t1"] - hyp[0]["t0"]) if hyp else 0.0
    n_read = sum(w["op"] != "del" for w in words)

    def score(w: dict) -> float:  # how sure we are this word was hard
        s = {"sub": 1.0, "del": 0.8, "repeat": 0.5, "ok": 0.0}[w["op"]]
        s += 0.5 if w["pause_before"] >= 1.0 else (0.25 if w["pause_before"] else 0)
        s += 0.3 if w["conf"] < 0.6 and w["op"] != "del" else 0
        return s

    # two signals or nothing (checked against an adult's ear review of 5 readings: errors with a pause before them
    # were all real; Whisper errors alone were mostly false alarms). Long words with a very unsure transcript also count.
    sentence_start = {w["i"] for w in words if w["i"] == 0 or re.search(r"[.!?:“\"]$", ref_words[w["i"] - 1])}

    def sure(w: dict) -> bool:
        # a long hesitation inside a sentence before a long word: the child got stuck there, even if it then came out right
        if w["op"] in ("ok", "repeat") and w["pause_before"] >= PAUSE_S and len(norm(w["ref"])) >= 6 and w["i"] not in sentence_start:
            return True
        if w["op"] not in ("sub", "del"):
            return False
        return w["pause_before"] >= PAUSE_S or (w["op"] == "sub" and w["conf"] < 0.6 and len(norm(w["ref"])) >= 8)
    cands = [w for w in words if sure(w)]
    tricky, seen = [], set()
    for w in sorted(cands, key=score, reverse=True):
        k = norm(w["ref"])
        if k not in seen:
            seen.add(k); tricky.append(re.sub(r"[^\wäöüßÄÖÜ-]", "", w["ref"]))
    # bad audio (noisy room, mic far away): Whisper invents a different text. Then never blame the child.
    confs = [w["conf"] for w in words if w["op"] != "del"]
    low_quality = (1 - n_err / max(1, len(ref))) < 0.6 or (bool(confs) and float(np.median(confs)) < 0.5)
    return {
        "words": words,
        "tricky": [] if low_quality else tricky[:3],
        "quality": "low" if low_quality else "ok",
        "wpm": round(n_read / dur * 60) if dur > 1 else 0,
        "accuracy": round(1 - n_err / max(1, len(ref)), 3),
        "duration_s": round(dur, 1),
        "pauses": sum(1 for w in words if w["pause_before"]),
    }
