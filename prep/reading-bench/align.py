"""Compare a Whisper verbose_json transcript (with word timestamps, ideally t_dtw)
against the known reference text. Classifies each reference word and finds pauses.

usage: python3 align.py transcript.json "reference text" [audio.wav]
Stdlib only (plus ffmpeg on PATH for the optional silence check).
"""
import json, re, subprocess, sys
from difflib import SequenceMatcher

PAUSE = 0.5  # seconds of silence before a word that counts as hesitation (reported)
TRAIN_PAUSE = 1.0  # only longer hesitations put a word on the practice list (tested on real child readings 2026-12-10)


def norm(w):
    return re.sub(r"[^\wäöüß]", "", w.lower())


def merge_tokens(d):
    """Whisper 'words' are BPE tokens; merge on leading space. Use t_dtw (centiseconds) if present."""
    words = []
    for s in d["segments"]:
        for t in s.get("words", []):
            txt = t["word"]
            dtw = t.get("t_dtw", -1)
            onset = dtw / 100 if dtw is not None and dtw >= 0 else t["start"]
            if txt.startswith(" ") or not words:
                if norm(txt) == "":
                    continue
                words.append({"w": txt.strip(), "t0": onset, "t1": t["end"], "p": t["probability"]})
            else:
                if norm(txt) == "":
                    continue
                words[-1]["w"] += txt
                words[-1]["p"] = min(words[-1]["p"], t["probability"])
    for w in words:
        w["n"] = norm(w["w"])
    return words


def silences(wav):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.25",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(st, en))


def levenshtein_align(ref, hyp):
    """Classic DP alignment; returns list of (op, ref_idx, hyp_idx). Substitution cost
    is lowered for orthographically similar words so 'Bär'~'Där' aligns as a substitution."""
    n, m = len(ref), len(hyp)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    def sub(a, b):
        return 0 if a == b else 1 - 0.5 * SequenceMatcher(None, a, b).ratio()
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + sub(ref[i-1], hyp[j-1]))
    ops, i, j = [], n, m
    while i or j:
        if i and j and abs(D[i][j] - (D[i-1][j-1] + sub(ref[i-1], hyp[j-1]))) < 1e-9:
            ops.append(("ok" if ref[i-1] == hyp[j-1] else "sub", i-1, j-1)); i, j = i-1, j-1
        elif i and abs(D[i][j] - (D[i-1][j] + 1)) < 1e-9:
            ops.append(("del", i-1, None)); i -= 1
        else:
            ops.append(("ins", None, j-1)); j -= 1
    return ops[::-1]


def main():
    d = json.load(open(sys.argv[1]))
    ref_words = sys.argv[2].split()
    ref = [norm(w) for w in ref_words]
    hyp = merge_tokens(d)
    sil = silences(sys.argv[3]) if len(sys.argv) > 3 else []
    ops = levenshtein_align(ref, [h["n"] for h in hyp])
    prev_hyp = None
    report = []
    for op, ri, hi in ops:
        h = hyp[hi] if hi is not None else None
        # pause before this word: gap between previous word onset/end and this onset, cross-checked with real silence
        pause = 0.0
        if h is not None:
            for s0, s1 in sil:
                # silence must end between the previous word's onset and this word's onset (+DTW slack)
                lo = prev_hyp["t0"] + 0.15 if prev_hyp else -1
                if lo < s1 <= h["t0"] + 0.15 and (s1 - s0) >= PAUSE:
                    pause = round(s1 - s0, 2)
        nxt = hyp[hi + 1] if hi is not None and hi + 1 < len(hyp) else None
        if op == "ins" and ((prev_hyp is not None and h["n"] == prev_hyp["n"]) or (nxt and h["n"] == nxt["n"])):
            op = "repeat"
        elif op == "ins" and ri is None and hi is not None and hi + 1 < len(hyp) and hyp[hi+1]["n"].startswith(h["n"][:2]) and len(h["n"]) < len(hyp[hi+1]["n"]):
            op = "false-start"
        flags = []
        if pause >= PAUSE:
            flags.append(f"pause {pause}s before")
        if h is not None and h["p"] < 0.6:
            flags.append(f"low conf {h['p']:.2f}")
        report.append({"op": op, "ref": ref_words[ri] if ri is not None else "", "heard": h["w"] if h else "",
                       "t": round(h["t0"], 2) if h else None, "flags": flags})
        if h is not None:
            prev_hyp = h
    for r in report:
        print(f"{r['op']:12s} ref={r['ref']:12s} heard={r['heard']:12s} t={r['t']}  {'; '.join(r['flags'])}")
    # practice list: misread or skipped words, plus words after a long hesitation.
    # Low Whisper confidence alone is NOT enough: on child readings it flagged many correctly read words.
    # a pause before the first word of a sentence is a normal breath, not a hesitation
    sent_start = set()
    prev_ref = None
    for k, r in enumerate(report):
        if r["ref"]:
            if prev_ref is None or prev_ref.rstrip("“\"").endswith((".", "!", "?", ":")):
                sent_start.add(k)
            prev_ref = r["ref"]

    def long_pause(r):
        if report.index(r) in sent_start:
            return False
        return any(f.startswith("pause") and float(f.split()[1].rstrip("s")) >= TRAIN_PAUSE for f in r["flags"])
    train = sorted({norm(r["ref"]) for r in report if r["ref"] and (r["op"] in ("sub", "del") or long_pause(r))})
    nref = len(ref); nerr = sum(1 for r in report if r["op"] in ("sub", "del"))
    print(f"\nwords to train: {train}\nreference words: {nref}, sub+del: {nerr}, word accuracy: {1 - nerr / nref:.2f}")


if __name__ == "__main__":
    main()
