"""Reading analysis harness (research only, not product code).

Turns one reading (transcript vs known reference text) into a per-word error
taxonomy, a child-feedback preview from phrases.json and a German adult report,
and compares several transcription "mixes" against the cloud reference (Scribe).

usage:
  python3 analyse.py                      # all recordings in ~/LRS-recordings
  python3 analyse.py --rec 1 2            # only some
  python3 analyse.py --export-templates out.md   # German template sentences, for the writing check
  python3 analyse.py --aggregate          # print aggregate findings (counts only, no child words)

Inputs per recording n (in ~/LRS-recordings, never in the repo):
  rec{n}.json          local Whisper, no prompt (verbose_json, word timestamps, t_dtw)
  rec{n}.vprompt.json  local Whisper with the neutral disfluency prompt
  rec{n}.scribe.json   cloud reference transcript (ElevenLabs Scribe), used as comparison only
  rec{n}.phon.json     optional: phoneme/CTC per-word scores and flags
  rec{n}.wav           audio, for ffmpeg silence detection (pauses)
Outputs (also only in ~/LRS-recordings): rec{n}.analysis.json, report.html.

Stdlib only, plus ffmpeg on PATH for silence detection. No network calls.
"""
import argparse, gzip, html, json, os, re, subprocess, sys, tarfile
from difflib import SequenceMatcher

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
REC_DIR = os.path.expanduser("~/LRS-recordings")
TEXTS = os.path.join(REPO, "assets/content-pack/texts.json")
PHRASES = os.path.join(REPO, "assets/content-pack/phrases.json")
FREEDICT = os.path.join(REPO, "assets/vocabulary/freedict-eng-deu/freedict-eng-deu-1.9-fd1.dictd.tar.xz")
LEX_CACHE = os.path.expanduser("~/.cache/lesefuchs/de_lexicon.txt")
FONTS_CSS = os.path.join(REPO, "assets/ui/fonts/fonts.css")
TEXT_INDEX = {1: 1, 2: 0, 3: 2}  # recording -> texts.json index

HESITATION = 1.0  # s of silence before a word, mid-sentence (tested 2026-12-10)
PAUSE_SLACK = 0.15

DETERMINERS = set("der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner "
                  "mein meine meinen meinem meiner dein deine deinen deinem deiner sein seine seinen seinem "
                  "seiner ihr ihre ihren ihrem ihrer unser unsere unseren unserem euer eure jeder jede jeden "
                  "jedem dieser diese diesen diesem dieses".split())
ARTICLE_STEMS = ("d", "ein", "kein", "mein", "dein", "sein", "ihr", "unser", "eu", "jed", "dies")

ERROR_TYPES = ["omitted", "non_word", "real_word_substitution", "article_gender", "ending_change"]
EFFORT_TYPES = ["multiple_attempts", "self_correction", "repetition", "hesitation"]
ALL_TYPES = ERROR_TYPES + EFFORT_TYPES + ["inserted", "stretched", "acoustic_low"]
PRIORITY = ERROR_TYPES + EFFORT_TYPES + ["stretched", "acoustic_low"]

MIXES = {
    "a": {"label": "Whisper, no prompt", "de": "Whisper lokal, ohne Prompt", "src": "json", "phon": False},
    "b": {"label": "Whisper + disfluency prompt", "de": "Whisper lokal, mit Disfluenz-Prompt", "src": "vprompt.json", "phon": False},
    "c": {"label": "b + phoneme flags", "de": "wie b, plus Phonemprüfung", "src": "vprompt.json", "phon": True},
    "d": {"label": "Scribe (cloud reference)", "de": "Scribe (Cloud-Referenz)", "src": "scribe.json", "phon": False},
    "e": {"label": "c + variant scoring (articles, endings)", "de": "wie c, plus Variantenprüfung (Artikel, Endungen)", "src": "vprompt.json", "phon": True, "variants": True},
}
FRIDAY_MIX = "e"  # best local mix; degrades to c/b when variant or phon files are missing
VARIANT_MARGIN = 3.0  # char-CTC variants: loss gain needed over the reference word
VARIANT_MARGIN_PHON = float(os.environ.get("VARIANT_MARGIN_PHON", 1.0))  # phoneme-CTC variants (preferred): tuned on the same 3 readings, expect overfit


# ---------------------------------------------------------------- text helpers
def norm(w):
    return re.sub(r"[^\wäöüß]", "", w.lower())


def vowel_syllables(w):
    return max(1, len(re.findall(r"(?:au|eu|äu|ei|ai|ie|[aeiouäöüy])", w.lower())))


def load_texts():
    return json.load(open(TEXTS, encoding="utf-8"))["texts"]


def load_reference(idx):
    texts = load_texts()
    t = texts[idx]
    syl_lookup = {}
    for tx in texts:
        for s in tx["sentences"]:
            for w in s["words"]:
                syl_lookup.setdefault(norm(w["w"]), w["syl"])
    ref = []
    title_words = t["title"].split()
    for k, w in enumerate(title_words):
        syl = syl_lookup.get(norm(w)) or [w]
        ref.append({"w": w + ("." if k == len(title_words) - 1 else ""), "n": norm(w),
                    "syl": syl if syl != [w] or vowel_syllables(w) == 1 else None,
                    "nsyl": len(syl) if norm(w) in syl_lookup else vowel_syllables(w),
                    "sent_start": k == 0, "title": True, "sent": 0})
    sent_no = 0
    for s in t["sentences"]:
        sent_no += 1
        for k, w in enumerate(s["words"]):
            ref.append({"w": w.get("pre", "") + w["w"] + w.get("p", ""), "n": norm(w["w"]), "syl": w["syl"],
                        "nsyl": len(w["syl"]), "sent_start": k == 0, "title": False, "sent": sent_no})
    for r in ref:
        if r["syl"] is None:
            r["syl"] = [r["w"].strip(".")]
    return t, ref


# ---------------------------------------------------------------- lexicon
_LEX = None


def lexicon():
    """German word forms from FreeDict eng-deu (target side) + all reading texts. Cached locally."""
    global _LEX
    if _LEX is not None:
        return _LEX
    lex = set()
    if os.path.exists(LEX_CACHE):
        lex = set(open(LEX_CACHE, encoding="utf-8").read().split())
    elif os.path.exists(FREEDICT):
        tf = tarfile.open(FREEDICT)
        raw = gzip.decompress(tf.extractfile("eng-deu/eng-deu.dict.dz").read()).decode("utf-8", "ignore")
        for line in raw.split("\n"):
            s = line.strip()
            if not s or re.search(r"/[^/]*/\s*$", s) or s.startswith(("Note:", "see:", "Synonym:", "Syn:")):
                continue
            if s.startswith('"'):
                if '" - ' not in s:
                    continue
                s = s.split('" - ', 1)[1]
            s = re.sub(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}", "", s)
            lex.update(w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", s))
        os.makedirs(os.path.dirname(LEX_CACHE), exist_ok=True)
        open(LEX_CACHE, "w", encoding="utf-8").write("\n".join(sorted(lex)))
    for t in load_texts():
        lex.update(norm(w) for w in (t["title"] + " " + t["plain"]).split())
    _LEX = lex
    return lex


def is_word(n):
    if not n:
        return False
    lex = lexicon()
    if n in lex:
        return True
    for suf in ("en", "em", "er", "es", "e", "n", "s", "t", "st"):
        if n.endswith(suf) and len(n) - len(suf) >= 3 and n[: -len(suf)] in lex:
            return True
    return False


# ---------------------------------------------------------------- transcripts
def load_whisper(path):
    words = []
    d = json.load(open(path, encoding="utf-8"))
    for s in d["segments"]:
        for t in s.get("words", []):
            txt = t["word"]
            dtw = t.get("t_dtw", -1)
            onset = dtw / 100 if dtw is not None and dtw >= 0 else t["start"]
            if norm(txt) == "":
                if words and "-" in txt:
                    words[-1]["w"] += "-"
                continue
            if txt.startswith(" ") or not words or words[-1]["w"].endswith("-"):
                if words and words[-1]["w"].endswith("-") and not txt.startswith(" "):
                    # "Schnee-Schneemann": hyphen joins two spoken words; keep them apart
                    words[-1]["w"] = words[-1]["w"].rstrip("-")
                words.append({"w": txt.strip(), "t0": onset, "t1": t["end"]})
            else:
                words[-1]["w"] += txt
                words[-1]["t1"] = t["end"]
    return split_hyphens(words)


def load_scribe(path):
    d = json.load(open(path, encoding="utf-8"))
    words = [{"w": x["text"].strip(), "t0": x["start"], "t1": x["end"]} for x in d["words"]
             if x.get("type") == "word" and norm(x["text"])]
    return split_hyphens(words)


def split_hyphens(words):
    out = []
    for w in words:
        parts = [p for p in re.split(r"[-–]", w["w"]) if norm(p)]
        for p in parts or [w["w"]]:
            out.append({"w": p, "t0": w["t0"], "t1": w["t1"], "n": norm(p)})
    return [w for w in out if w["n"]]


FILLERS = {"äh", "ah", "ähm", "äähm", "ähh", "hm", "hmm", "mhm", "öh", "öhm", "oh", "eh"}


def merge_split_tokens(hyp, refset, ref_seq=()):
    """Join pieces like 'Schul tasche' or 'freund lichen' that Whisper splits with a space,
    split tokens that glue two reference words ('Undann' for 'Und dann'), and drop fillers ('äh')."""
    pairs = list(zip(ref_seq, ref_seq[1:]))
    out = []
    for h in hyp:
        if h["n"] in FILLERS:
            continue
        if out:
            a, b = out[-1], h
            cat = a["n"] + b["n"]
            if (cat in refset and a["n"] not in refset) or (not is_word(b["n"]) and is_word(cat) and len(b["n"]) <= 6):
                a.update({"w": a["w"] + b["w"], "n": cat, "t1": b["t1"], "merged": True})
                continue
        if h["n"] not in refset:
            split = next(((r1, h["n"][len(r1):]) for r1, r2 in pairs
                          if len(r1) >= 2 and h["n"].startswith(r1) and len(h["n"]) > len(r1)
                          and sim(h["n"][len(r1):], r2) >= 0.75), None)
            if split:
                cut = len(split[0])
                out.append(dict(h, w=h["w"][:cut], n=split[0], split=True))
                out.append(dict(h, w=h["w"][cut:], n=split[1], split=True))
                continue
        out.append(dict(h))
    return out


def silences(wav):
    if not os.path.exists(wav):
        return []
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.25",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(st, en))


# ---------------------------------------------------------------- alignment
def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()


def align(ref, hyp):
    """Levenshtein over normalised words. Backtrace prefers the diagonal, so in a restart
    ('geh mein, gehe meinem') the LAST attempt is aligned and earlier ones become insertions."""
    n, m = len(ref), len(hyp)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    def sub(a, b):
        return 0 if a == b else 1 - 0.5 * sim(a, b)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + sub(ref[i - 1], hyp[j - 1]))
    ops, i, j = [], n, m
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + sub(ref[i - 1], hyp[j - 1]))) < 1e-9:
            ops.append(("ok" if ref[i - 1] == hyp[j - 1] else "sub", i - 1, j - 1)); i, j = i - 1, j - 1
        elif i and abs(D[i][j] - (D[i - 1][j] + 1)) < 1e-9:
            ops.append(("del", i - 1, None)); i -= 1
        else:
            ops.append(("ins", None, j - 1)); j -= 1
    return ops[::-1]


def is_determiner(n):
    return n in DETERMINERS


INFL_TAILS = {"", "e", "en", "n", "er", "es", "em", "s", "st", "t", "te", "ten", "et", "ern", "ere", "est"}


def same_stem_ending(a, b):
    p = 0
    while p < min(len(a), len(b)) and a[p] == b[p]:
        p += 1
    short = min(len(a), len(b))
    return p >= 3 and p >= short - 1 and a[p:] in INFL_TAILS and b[p:] in INFL_TAILS


def classify_sub(r, h):
    if is_determiner(r) and is_determiner(h):
        return "article_gender"
    if same_stem_ending(r, h):
        return "ending_change"
    if is_word(h):
        return "real_word_substitution"
    return "non_word"


# ---------------------------------------------------------------- analysis
def merge_variants(words, path):
    """Competing-hypothesis evidence from variants_phon.py (preferred) or variants.py: article/ending swaps Whisper smoothed away."""
    if not path:
        return
    margin = VARIANT_MARGIN
    phon_path = path.replace(".variants.json", ".variants_" + os.environ.get("PHON_SUFFIX", "phon") + ".json")
    if os.path.exists(phon_path):
        path, margin = phon_path, VARIANT_MARGIN_PHON
    if not os.path.exists(path):
        return
    for v in json.load(open(path, encoding="utf-8")):
        i = v.get("i")
        if i is None or i >= len(words) or norm(v.get("ref", "")) != words[i]["n"]:
            continue
        w = words[i]
        if v.get("gain", 0) > margin and not any(c in ERROR_TYPES for c in w["cats"]):
            w["cats"].append(v["type"]); w["heard"] = w.get("heard") or v["best"]
            w["evidence"]["variant"] = {"best": v["best"], "gain": v["gain"]}


def analyse(ref, hyp, sil, phon=None, variants_path=None):
    refset = {r["n"] for r in ref}
    hyp = merge_split_tokens(hyp, refset, [r["n"] for r in ref])
    ops = align([r["n"] for r in ref], [h["n"] for h in hyp])
    # drop speech after the last reference word ("Danke") and keep a record of it
    last = max((k for k, o in enumerate(ops) if o[0] in ("ok", "sub")), default=-1)
    after = [hyp[o[2]]["w"] for o in ops[last + 1:] if o[0] == "ins"]
    ops = ops[: last + 1] + [o for o in ops[last + 1:] if o[0] == "del"]

    words = [{"i": k, "ref": r["w"], "n": r["n"], "nsyl": r["nsyl"], "syl": r["syl"], "sent": r["sent"],
              "sent_start": r["sent_start"], "title": r["title"], "heard": None, "op": None, "tokens": [],
              "attempts": [], "cats": [], "pause": 0.0, "t0": None, "t1": None, "evidence": {}} for k, r in enumerate(ref)]
    inserted = []
    pending = []
    for op, ri, hi in ops:
        if op == "ins":
            pending.append(hyp[hi]); continue
        w = words[ri]
        w["op"] = op
        if op in ("ok", "sub"):
            h = hyp[hi]
            w.update({"heard": h["w"], "hn": h["n"], "t0": h["t0"], "t1": h["t1"]})
        # attribute pending insertions to this word or one of the next two (restarts), else "inserted"
        for tok in pending:
            target = None
            best = 0.0
            for k in range(max(ri - 1, 0), min(ri + 3, len(words))):
                rn = words[k]["n"]
                s = 1.0 if tok["n"] == rn else sim(tok["n"], rn)
                if not is_determiner(tok["n"]) and tok["n"][:1] == rn[:1] and len(tok["n"]) <= len(rn) and len(tok["n"]) >= 2:
                    s = max(s, 0.45)
                if is_determiner(tok["n"]) and tok["n"] != rn:
                    s = 0.0
                if s > best + 1e-9:
                    best, target = s, k
            if target is not None and best >= 0.45:
                words[target]["attempts"].append(tok)
            else:
                inserted.append({"before": ri, "w": tok["w"], "n": tok["n"], "t0": tok["t0"]})
        pending = []
    for tok in pending:  # cannot happen after trimming, kept for safety
        inserted.append({"before": len(words), "w": tok["w"], "n": tok["n"], "t0": tok["t0"]})
    # the child's LAST attempt counts: if a later try was attributed as an attempt, it becomes the final reading
    for w in words:
        toks = list(w["attempts"])
        if w["op"] in ("ok", "sub"):
            toks.append({"w": w["heard"], "n": w["hn"], "t0": w["t0"], "t1": w["t1"]})
        if not toks:
            continue
        toks.sort(key=lambda x: x["t0"])
        fin = toks[-1]
        w["attempts"] = toks[:-1]
        w.update({"heard": fin["w"], "hn": fin["n"], "t0": fin["t0"], "t1": fin.get("t1", fin["t0"])})
        w["op"] = "ok" if fin["n"] == w["n"] else "sub"

    # categories
    prev_onset = None
    for w in words:
        if w["op"] == "del":
            w["cats"].append("omitted")
        elif w["op"] == "sub":
            w["cats"].append(classify_sub(w["n"], w["hn"]))
        final_ok = w["op"] == "ok"
        for a in w["attempts"]:
            if a["n"] == w.get("hn") or (a["n"] == w["n"] and final_ok):
                c = "repetition"
            elif final_ok:
                c = "self_correction"
            else:
                c = "multiple_attempts"
            if c not in w["cats"]:
                w["cats"].append(c)
        # pause before the first sound of this word (first attempt or the word itself)
        first = w["attempts"][0]["t0"] if w["attempts"] else w["t0"]
        if first is not None:
            lo = prev_onset + PAUSE_SLACK if prev_onset is not None else -1
            p = max([s1 - s0 for s0, s1 in sil if lo < s1 <= first + PAUSE_SLACK] or [0.0])
            w["pause"] = round(p, 2)
            if p >= HESITATION and not w["sent_start"]:
                w["cats"].append("hesitation")
            prev_onset = w["t0"] if w["t0"] is not None else first

    if phon:
        merge_phon(words, phon)
    merge_variants(words, variants_path)
    for w in words:
        w["primary"] = next((c for c in PRIORITY if c in w["cats"]), "correct")
    return words, inserted, after, hyp


def load_phon(path, ref):
    if not os.path.exists(path):
        return None
    d = json.load(open(path, encoding="utf-8"))
    by_i = {}
    for pw in d.get("words", []):
        i = pw.get("i")
        if i is not None and 0 <= i < len(ref) and norm(pw.get("ref", "")) == ref[i]["n"]:
            by_i[i] = pw
    if len(by_i) < len(d.get("words", [])) * 0.8:  # index mismatch: fall back to sequential matching by word
        by_i, k = {}, 0
        for pw in d.get("words", []):
            while k < len(ref) and ref[k]["n"] != norm(pw.get("ref", "")):
                k += 1
            if k < len(ref):
                by_i[k] = pw; k += 1
    return {"words": by_i, "rate": d.get("rate", {})}


def merge_phon(words, phon):
    """Acoustic flags as supporting evidence; record where acoustic and transcript evidence disagree."""
    for w in words:
        pw = phon["words"].get(w["i"])
        if not pw:
            continue
        flags = pw.get("flags") or []
        tx_err = any(c in ERROR_TYPES for c in w["cats"])
        ev = {"flags": flags, "gop": pw.get("gop"), "heard_ipa": pw.get("heard_ipa")}
        if tx_err and flags:
            ev["agree"] = "both"
        elif tx_err and not flags:
            ev["agree"] = "transcript_only"
        elif flags and not tx_err:
            ev["agree"] = "acoustic_only"
            # rec2 vs gold (2026-12-10): 'stretched' hit 6 of 8 words (mostly restarts Whisper dropped);
            # 'weak_ending' alone was right on 4 of 8, so it stays evidence only and never adds an error.
            if "stretched" in flags and not any(c in w["cats"] for c in EFFORT_TYPES):
                w["cats"].append("stretched"); ev["added"] = "stretched"
            elif "low_word" in flags:
                w["cats"].append("acoustic_low"); ev["added"] = "acoustic_low"
        w["evidence"] = ev


def metrics(words, inserted, ref, phon=None):
    n = len(words)
    errs = sum(1 for w in words if any(c in ERROR_TYPES for c in w["cats"]))
    starts = [w["attempts"][0]["t0"] if w["attempts"] else w["t0"] for w in words if w["t0"] is not None]
    ends = [w["t1"] for w in words if w["t1"] is not None]
    dur = (max(ends) - min(starts)) if starts and ends else 0
    nsyl = sum(w["nsyl"] for w in words)
    m = {"ref_words": n, "errors": errs, "correct": n - errs, "accuracy": round((n - errs) / n, 3) if n else 0,
         "reading_time_s": round(dur, 1), "wpm": round(n / dur * 60, 1) if dur else None,
         "wcpm": round((n - errs) / dur * 60, 1) if dur else None, "syllables": nsyl,
         "syl_per_s": round(nsyl / dur, 2) if dur else None,
         "counts": {t: sum(1 for w in words if t in w["cats"]) for t in ALL_TYPES if t != "inserted"}}
    m["counts"]["inserted"] = len(inserted)
    sents = {}
    for w in words:
        if not w["title"]:
            sents.setdefault(w["sent"], []).append(w)
    m["sentences"] = len(sents)
    m["sentences_clean"] = sum(1 for s in sents.values() if all(not w["cats"] for w in s))
    long_words = [w for w in words if w["nsyl"] >= 3]
    m["long_words"] = len(long_words)
    m["long_words_ok"] = sum(1 for w in long_words if not any(c in ERROR_TYPES + ["multiple_attempts"] for c in w["cats"]))
    if phon and phon.get("rate"):
        m["phon_rate"] = phon["rate"]
    return m


# ---------------------------------------------------------------- comparison vs Scribe
def compare(mix_words, mix_ins, ref_words, ref_ins):
    rows = {}
    for t in ALL_TYPES:
        if t == "inserted":
            a = {(x["before"], x["n"]) for x in mix_ins}
            b = {(x["before"], x["n"]) for x in ref_ins}
            rows[t] = {"found": len(mix_ins), "scribe": len(ref_ins), "match": len(a & b), "false_alarm": len(a - b)}
            continue
        found = [w["i"] for w in mix_words if t in w["cats"]]
        sc = {w["i"] for w in ref_words if t in w["cats"]}
        clean = {w["i"] for w in ref_words if not w["cats"]}
        rows[t] = {"found": len(found), "scribe": len(sc), "match": len(set(found) & sc),
                   "false_alarm": len(set(found) & clean)}
    # word-level: is the word flagged as a reading error at all (any error type)?
    f = {w["i"] for w in mix_words if any(c in ERROR_TYPES for c in w["cats"])}
    s = {w["i"] for w in ref_words if any(c in ERROR_TYPES for c in w["cats"])}
    rows["any_error"] = {"found": len(f), "scribe": len(s), "match": len(f & s), "false_alarm": len(f - s)}
    # flagged as tricky at all (error or effort)
    f = {w["i"] for w in mix_words if w["cats"]}
    s = {w["i"] for w in ref_words if w["cats"]}
    rows["any_flag"] = {"found": len(f), "scribe": len(s), "match": len(f & s), "false_alarm": len(f - s)}
    # same exact category on words both flag as errors
    both = [(a, b) for a, b in zip(mix_words, ref_words) if a["primary"] in ERROR_TYPES and b["primary"] in ERROR_TYPES]
    rows["same_primary"] = {"found": len(both), "match": sum(1 for a, b in both if a["primary"] == b["primary"])}
    return rows


# ---------------------------------------------------------------- comparison vs consensus gold
GOLD_TYPES = ["omitted", "non_word", "real_word_substitution", "article_gender", "ending_change",
              "self_correction", "repetition", "hesitation", "other"]


def load_gold(path, ref):
    if not os.path.exists(path):
        return None
    d = json.load(open(path, encoding="utf-8"))
    g = {}
    for w in d["words"]:
        i = w["i"]
        if 0 <= i < len(ref) and norm(w["ref"]) == ref[i]["n"]:
            g[i] = {"label": w["label"], "level": w["level"]}
    return g


def compare_gold(mix_words, gold, unanimous_only=False):
    sel = {i for i, g in gold.items() if not unanimous_only or g["level"] == "unanimous"}
    words = [w for w in mix_words if w["i"] in sel]
    clean = {w["i"] for w in words if gold[w["i"]]["label"] == "correct"}
    rows = {}
    for t in GOLD_TYPES:
        gs = {w["i"] for w in words if gold[w["i"]]["label"] == t}
        found = {w["i"] for w in words if t in w["cats"]}
        rows[t] = {"gold": len(gs), "found": len(found), "match": len(found & gs), "false_alarm": len(found & clean)}
    gerr = {w["i"] for w in words if gold[w["i"]]["label"] in ERROR_TYPES + ["other"]}
    ferr = {w["i"] for w in words if any(c in ERROR_TYPES for c in w["cats"])}
    rows["any_error"] = {"gold": len(gerr), "found": len(ferr), "match": len(ferr & gerr), "false_alarm": len(ferr & clean)}
    gflag = {w["i"] for w in words if gold[w["i"]]["label"] not in ("correct", "hesitation")}
    fflag = {w["i"] for w in words if [c for c in w["cats"] if c not in ("hesitation", "acoustic_low")]}
    rows["stretched"] = {"gold": 0, "found": sum(1 for w in words if "stretched" in w["cats"]),
                         "match": sum(1 for w in words if "stretched" in w["cats"] and gold[w["i"]]["label"] in ("self_correction", "repetition", "hesitation")),
                         "false_alarm": sum(1 for w in words if "stretched" in w["cats"] and w["i"] in clean)}
    rows["any_flag"] = {"gold": len(gflag), "found": len(fflag), "match": len(fflag & gflag), "false_alarm": len(fflag & clean)}
    both = [w for w in words if w["primary"] in ERROR_TYPES and gold[w["i"]]["label"] in ERROR_TYPES]
    rows["same_primary"] = {"found": len(both), "match": sum(1 for w in both if w["primary"] == gold[w["i"]]["label"])}
    rows["n_words"] = {"found": len(words)}
    return rows


# ---------------------------------------------------------------- child feedback
SEVERITY = {"non_word": 5, "multiple_attempts": 5, "real_word_substitution": 4, "omitted": 3,
            "self_correction": 1, "ending_change": 2, "hesitation": 2, "repetition": 1, "stretched": 1}


# Proposed new child line (coordinator, 2026-12-10): a self-correction with a correct final attempt is
# self-monitoring and deserves concrete praise. Not yet in phrases.json; add it there and run check.py.
SELF_CORR_PROPOSAL = "Bei „{word}“ hast du dich selbst verbessert. Gut aufgepasst!"


def pick_spell_words(words, k=2):
    cands = {}
    for w in words:
        if w["nsyl"] < 2 or is_determiner(w["n"]) or w["title"]:
            continue
        sev = max([SEVERITY.get(c, 0) for c in w["cats"]] or [0])
        if sev == 0:
            continue
        score = sev + 0.5 * w["nsyl"] + 0.5 * (len(w["cats"]) - 1)
        if w["n"] not in cands or cands[w["n"]][0] < score:
            cands[w["n"]] = (score, w)
    ranked = sorted(cands.values(), key=lambda x: (-x[0], x[1]["i"]))
    return [w for _, w in ranked[: min(k, 3)]]


def child_feedback(words, phrases, seed):
    ch = phrases["child"]
    def line(key, k, **kw):
        v = ch[key][(seed + k) % len(ch[key])]
        return {"event": key, "text": v.replace("{word}", kw.get("word", ""))}
    spells = pick_spell_words(words)
    seq = []
    if not spells and not any(c in ERROR_TYPES for w in words for c in w["cats"]):
        seq.append(line("all_smooth", 0))
    for k, w in enumerate(spells):
        word = w["ref"].strip(".,!?:;„“\"")
        seq.append(line("tricky_word_offer", k, word=word))
        seq.append(line("spell_repeat_prompt", k))
        seq.append(dict(line("spell_done", k, word=word), condition="nur wenn das Kind das Wort nachgesprochen hat und es erkannt wurde"))
    sc = [w for w in words if "self_correction" in w["cats"] and w["op"] == "ok" and w["nsyl"] >= 2]
    if sc:
        word = sc[0]["ref"].strip(".,!?:;„“\"")
        seq.insert(0, {"event": "self_corrected (PROPOSED, not yet in phrases.json)",
                       "text": SELF_CORR_PROPOSAL.replace("{word}", word)})
    seq.append(line("reread_invite", 0))
    return {
        "silbenzauber": [{"word": w["ref"].strip(".,!?:;„“\""), "syllables": w["syl"], "why": w["cats"]} for w in spells],
        "lines": seq,
        "reread_logic": {
            "reread_faster": "wpm(reread) > wpm(previous reading of the same text), e.g. +5 % or more; never mention speed otherwise",
            "reread_word_better": "a Silbenzauber word from the previous reading is now 'correct' with no attempts and no hesitation",
            "all_smooth": "no error and no attempt on any word in this reading",
            "freed": "after the last planned reread of the page",
            "not_simulated": "only one reading per text exists, so no reread comparison is possible with this data",
        },
    }


# ---------------------------------------------------------------- German adult report (templates, no LLM)
LABEL_DE = {
    "correct": "Richtig",
    "omitted": "Ausgelassen",
    "inserted": "Wort eingefügt",
    "repetition": "Wiederholt",
    "self_correction": "Selbst korrigiert",
    "multiple_attempts": "Mehrere Anläufe, nicht erlesen",
    "ending_change": "Endung verändert",
    "article_gender": "Begleiter ersetzt",
    "real_word_substitution": "Durch anderes Wort ersetzt",
    "non_word": "Lautähnliches Nichtwort",
    "hesitation": "Zögern im Satz (ab 1 s)",
    "acoustic_low": "Akustisch auffällig (Phonemprüfung)",
    "stretched": "Gedehnt oder neu angesetzt (Phonemprüfung)",
}

TPL = {
    "heading": "Leseprobe: {title}",
    "info": "Lesezeit: {seconds} s · {n} Wörter · Auswertung: {mix}",
    "kpi_wpm": "Lesetempo: {wpm} Wörter pro Minute (davon {wcpm} richtig gelesen).",
    "kpi_sps": "Das entspricht {sps} Silben pro Sekunde.",
    "kpi_acc": "Lesegenauigkeit: {acc} % ({correct} von {n} Wörtern richtig gelesen).",
    "kpi_note": "Selbstkorrekturen, Wiederholungen und Zögern zählen nicht als Lesefehler.",
    "profile_title": "Abweichungen nach Fehlerart",
    "pattern_title": "Was auffällt",
    "pat_endings": "Wortendungen: {kmal} wurde eine Endung verändert oder weggelassen. Das spricht dafür, dass das Kind das Wort erkennt, die Endung aber nicht genau mitliest. Hilfreich kann sein, Wörter in Wortstamm und Endung zu gliedern und die Endung bewusst mitzulesen.",
    "pat_articles": "Begleiter: {kmal} wurde ein Begleiter (z. B. ein Artikel) durch einen anderen ersetzt. Diese kurzen Wörter übt man am besten in Wortgruppen aus Begleiter und Nomen (z. B. „die Katze“).",
    "pat_nonwords": "Lange Wörter: {kmal} las das Kind ein lautähnliches Nichtwort ({lmal} bei Wörtern mit drei oder mehr Silben). Es lohnt sich daher, lange Wörter erst in Silben zu gliedern und dann als Ganzes zu lesen.",
    "pat_nonwords_short": "Nichtwörter: {kmal} las das Kind statt des Zielworts ein lautähnliches Nichtwort. Auch hier kann es helfen, das Wort in Silben zu gliedern.",
    "pat_attempts": "Mehrere Anläufe: Bei {k} Wörtern setzte das Kind mehrmals an. Das deutet darauf hin, dass das Erlesen dieser Wörter noch Mühe kostet und noch nicht automatisiert ist.",
    "pat_selfcorr": "Selbstkorrekturen: {kmal} korrigierte sich das Kind selbst. Das ist ein gutes Zeichen: Das Kind überprüft beim Lesen, ob das Gelesene Sinn ergibt.",
    "pat_realword": "Ersetzte Wörter: {kmal} las das Kind statt des Zielworts ein anderes, existierendes Wort. Einige davon können auch auf die Spracherkennung zurückgehen. Diese Stellen sollten Sie nachhören.",
    "pat_hesitation": "Zögern: {kmal} hielt das Kind mitten im Satz mindestens eine Sekunde inne.",
    "pat_hesitation_long": "Zögern: {kmal} hielt das Kind mitten im Satz mindestens eine Sekunde inne, meist vor mehrsilbigen Wörtern.",
    "strength_title": "Was gut gelingt",
    "str_long": "{k} von {m} Wörtern mit drei oder mehr Silben las das Kind fehlerfrei.",
    "str_sentences": "{k} von {m} Sätzen las das Kind ohne jede Abweichung.",
    "str_accuracy": "Die Lesegenauigkeit liegt bei {acc} %. Die meisten Wörter liest das Kind also schon richtig.",
    "practice_title": "Übungsvorschläge",
    "prac_syllables": "Silbentraining mit den eigenen Stolperwörtern ({words}): erst jede Silbe lesen, dann das ganze Wort, mehrmals pro Woche ein paar Minuten lang. Silbenbasiertes Worttraining verbesserte in einer deutschen Studie die Worterkennung deutlich (Müller u. a. 2017: Effektstärke 0,82 in Klasse 4).",
    "prac_morph": "Endungen bewusst lesen: Wörter in Wortstamm und Endung gliedern und die Endung beim Lesen deutlich sprechen. Die S3-Leitlinie empfiehlt mit dem höchsten Empfehlungsgrad, Wörter in Laute, Silben und Morpheme zu gliedern.",
    "prac_repeated": "Wiederholtes Lautlesen mit Vorbild: Ein Erwachsener liest einen kurzen Abschnitt vor, danach liest das Kind ihn drei- bis viermal selbst. Das vorherige Vorlesen war in der Metaanalyse von Lee und Yoon (2017) der stärkste Einflussfaktor.",
    "prac_adult": "Gemeinsam üben: Computerprogramme zeigten nur dann einen gesicherten Effekt, wenn eine Person das Kind dabei begleitete (S3-Leitlinie). Schon ein kurzer gemeinsamer Blick auf die Übungswörter einmal pro Woche kann helfen.",
    "measure": "Um den Lernverlauf zu verfolgen, eignet sich die Zahl der richtig gelesenen Wörter pro Minute in einem unbekannten Text. Standardisierte Tests wie der SLRT-II gehören in die Hand von Fachleuten.",
    "method_note": "Automatisch ausgewertet mit einer lokalen Spracherkennung, nicht von einem Menschen nachgehört.",
}


MAL = ["keinmal", "einmal", "zweimal", "dreimal", "viermal", "fünfmal", "sechsmal", "siebenmal", "achtmal",
       "neunmal", "zehnmal", "elfmal", "zwölfmal"]


def mal(k):
    return MAL[k] if k < len(MAL) else f"{k}-mal"


def adult_report(words, inserted, m, mix_label, title, phrases):
    c = m["counts"]
    out = {"heading": TPL["heading"].format(title=title),
           "info": TPL["info"].format(seconds=fmt_num(m["reading_time_s"], 0), n=m["ref_words"], mix=mix_label),
           "kpis": [TPL["kpi_wpm"].format(wpm=fmt_num(m["wpm"], 0), wcpm=fmt_num(m["wcpm"], 0))],
           "patterns": [], "strengths": [], "practice": []}
    if m.get("phon_rate") or m["syl_per_s"]:
        out["kpis"].append(TPL["kpi_sps"].format(sps=fmt_num(m["syl_per_s"], 1)))
    out["kpis"].append(TPL["kpi_acc"].format(acc=fmt_num(m["accuracy"] * 100, 0), correct=m["correct"], n=m["ref_words"]))
    out["kpis"].append(TPL["kpi_note"])
    # profile with up to 3 examples each (local report only)
    prof = []
    for t in PRIORITY + ["inserted"]:
        k = c.get(t, 0)
        if not k:
            continue
        if t == "inserted":
            ex = ["+ „{}“".format(x["w"].strip(".,!?")) for x in inserted[:3]]
        else:
            ex = [example(w, t) for w in words if t in w["cats"]][:3]
        prof.append({"type": t, "label": LABEL_DE[t], "count": k, "examples": ex})
    out["profile"] = prof
    endings = c["ending_change"]
    if endings >= 2:
        out["patterns"].append(TPL["pat_endings"].format(kmal=mal(endings)))
    if c["article_gender"] >= 2:
        out["patterns"].append(TPL["pat_articles"].format(kmal=mal(c["article_gender"])))
    if c["non_word"] >= 1:
        l = sum(1 for w in words if "non_word" in w["cats"] and w["nsyl"] >= 3)
        if l:
            out["patterns"].append(TPL["pat_nonwords"].format(kmal=mal(c["non_word"]), lmal=mal(l)))
        else:
            out["patterns"].append(TPL["pat_nonwords_short"].format(kmal=mal(c["non_word"])))
    if c["multiple_attempts"] + c["repetition"] >= 2 and k_att(words) >= 2:
        k = sum(1 for w in words if "multiple_attempts" in w["cats"] or "repetition" in w["cats"])
        out["patterns"].append(TPL["pat_attempts"].format(k=k))
    if c["real_word_substitution"] >= 2:
        out["patterns"].append(TPL["pat_realword"].format(kmal=mal(c["real_word_substitution"])))
    if c["hesitation"] >= 1:
        hw = [w for w in words if "hesitation" in w["cats"]]
        mean_h = sum(w["nsyl"] for w in hw) / len(hw)
        mean_all = sum(w["nsyl"] for w in words) / len(words)
        key = "pat_hesitation_long" if mean_h >= mean_all + 0.5 else "pat_hesitation"
        out["patterns"].append(TPL[key].format(kmal=mal(c["hesitation"])))
    if c["self_correction"] >= 1:
        out["strengths"].append(TPL["pat_selfcorr"].format(kmal=mal(c["self_correction"])))
    if m["long_words"]:
        out["strengths"].append(TPL["str_long"].format(k=m["long_words_ok"], m=m["long_words"]))
    if m["sentences_clean"]:
        out["strengths"].append(TPL["str_sentences"].format(k=m["sentences_clean"], m=m["sentences"]))
    if m["accuracy"] > 0.5:
        out["strengths"].append(TPL["str_accuracy"].format(acc=fmt_num(m["accuracy"] * 100, 0)))
    spells = [w for w in words if w["nsyl"] >= 2 and not is_determiner(w["n"]) and any(c2 in ERROR_TYPES + ["multiple_attempts", "hesitation"] for c2 in w["cats"])]
    if spells:
        names = ", ".join("„{}“".format("·".join(w["syl"])) for w in sorted(spells, key=lambda w: -w["nsyl"])[:4])
        out["practice"].append(TPL["prac_syllables"].format(words=names))
    if endings + c["article_gender"] >= 3:
        out["practice"].append(TPL["prac_morph"])
    out["practice"].append(TPL["prac_repeated"])
    if len(out["practice"]) < 3:
        out["practice"].append(TPL["prac_adult"])
    out["practice"] = out["practice"][:3]
    out["measure"] = TPL["measure"]
    out["method_note"] = TPL["method_note"]
    out["disclaimer"] = phrases["parent"]["disclaimer"]
    return out


def k_att(words):
    return sum(1 for w in words if "multiple_attempts" in w["cats"] or "repetition" in w["cats"])


def example(w, t):
    r = w["ref"].strip(".,!?:;„“\"")
    if t == "omitted":
        return "„{}“ ausgelassen".format(r)
    if t in ("repetition", "self_correction", "multiple_attempts"):
        tries = [a["w"].strip(".,!?") for a in w["attempts"]] + [w["heard"].strip(".,!?") if w["heard"] else "–"]
        return "„{}“: {}".format(r, " … ".join(tries))
    if t == "hesitation":
        return "vor „{}“ ({} s)".format(r, fmt_num(w["pause"], 1))
    if t == "acoustic_low":
        return "„{}“".format(r)
    return "„{}“ → „{}“".format(r, (w["heard"] or "").strip(".,!?"))


def fmt_num(x, d):
    if x is None:
        return "–"
    s = f"{x:.{d}f}"
    return s.replace(".", ",")


# ---------------------------------------------------------------- HTML
CAT_STYLE = {
    "non_word": "background:rgba(232,180,74,.55);border-bottom:3px solid #C8922A",
    "real_word_substitution": "background:rgba(232,180,74,.28);border-bottom:3px solid #E8B44A",
    "multiple_attempts": "background:rgba(232,180,74,.18);outline:2px solid #E8B44A;outline-offset:1px",
    "omitted": "color:#7c8a80;border:2px dashed #A0620B;border-radius:6px",
    "ending_change": "border-bottom:3px solid #A0620B",
    "article_gender": "border-bottom:3px solid #2F5F9E",
    "self_correction": "background:rgba(141,184,214,.45)",
    "repetition": "border-bottom:3px dotted #2F5F9E",
    "hesitation": "",
    "acoustic_low": "border-bottom:3px dotted #8DB8D6",
    "stretched": "background:rgba(141,184,214,.25);border-bottom:3px dotted #2F5F9E",
}


def render_text(words, inserted):
    ins_by = {}
    for x in inserted:
        ins_by.setdefault(x["before"], []).append(x)
    parts = []
    for w in words:
        for x in ins_by.get(w["i"], []):
            parts.append(f'<span class="ins" title="zusätzlich gesprochen">+{html.escape(x["w"].strip(".,!?"))}</span>')
        if "hesitation" in w["cats"]:
            parts.append(f'<span class="pause" title="Pause {fmt_num(w["pause"], 1)} s">‖</span>')
        style = CAT_STYLE.get(w["primary"], "")
        tip = [LABEL_DE.get(c, c) for c in w["cats"]]
        heard = " … ".join([a["w"] for a in w["attempts"]] + ([w["heard"]] if w["heard"] else []))
        if heard and norm(heard) != w["n"]:
            tip.append("gehört: " + heard)
        if w["evidence"].get("agree"):
            tip.append("Akustik: " + {"both": "bestätigt", "transcript_only": "unauffällig",
                                      "acoustic_only": "auffällig, Transkript nicht"}[w["evidence"]["agree"]])
        t = html.escape("; ".join(tip)) if tip else ""
        parts.append(f'<span class="w" style="{style}" title="{t}">{html.escape(w["ref"])}</span>')
        if w["title"] and w["ref"].endswith("."):
            parts.append("<br>")
    return " ".join(parts)


def legend():
    items = [t for t in PRIORITY if t != "hesitation"]
    out = [f'<span class="lg"><span class="w" style="{CAT_STYLE[t]}">Wort</span> {LABEL_DE[t]}</span>' for t in items]
    out.append('<span class="lg"><span class="pause">‖</span> Zögern im Satz (ab 1 s)</span>')
    out.append('<span class="lg"><span class="ins">+Wort</span> zusätzlich gesprochen</span>')
    return " ".join(out)


def html_page(results, gtot, phon_present):
    fonts = FONTS_CSS
    css = f"""
@import url("file://{fonts}");
body{{margin:0;background:#F7F0E2;color:#1F3A2C;font-family:"Atkinson Hyperlegible Next",system-ui,sans-serif;font-size:17px;line-height:1.5}}
main{{max-width:1080px;margin:0 auto;padding:32px 40px 64px}}
h1,h2,h3{{font-family:Nunito,"Atkinson Hyperlegible Next",sans-serif;font-weight:800;margin:0 0 8px}}
h1{{font-size:30px;color:#4F6B2F}} h2{{font-size:24px;margin-top:8px}} h3{{font-size:18px;margin-top:18px;color:#3d5446}}
.card{{background:#FFFBF2;border-radius:22px;padding:22px 26px;margin:18px 0}}
.muted{{color:#5a6b5f;font-size:15px}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:12px 0}}
.kpi{{background:#F7F0E2;border-radius:14px;padding:12px 16px}} .kpi b{{font-family:Nunito,sans-serif;font-size:32px;display:block}}
.text{{font-size:21px;line-height:2.1;margin:10px 0}}
.w{{padding:1px 3px;border-radius:4px}}
.ins{{font-size:13px;color:#5a6b5f;vertical-align:super;background:#EFE7D6;border-radius:6px;padding:0 4px}}
.pause{{color:#A0620B;font-weight:700}}
.lg{{display:inline-block;margin:4px 14px 4px 0;font-size:14px}}
table{{border-collapse:collapse;width:100%;font-size:15px;margin:8px 0}}
th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid #E4DCCB;vertical-align:top}}
th{{color:#5a6b5f;font-weight:700}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
ul{{margin:6px 0 6px 20px;padding:0}} li{{margin:4px 0}}
.fox{{background:#F7F0E2;border-radius:14px;padding:10px 14px;margin:6px 0}}
.syl-a{{color:#2F5F9E}} .syl-b{{color:#A0620B}}
.spell{{display:inline-block;background:#F7F0E2;border-radius:12px;padding:6px 12px;margin:4px 8px 4px 0;font-size:22px;font-weight:700}}
.disc{{font-size:15px;color:#3d5446;border-top:1px solid #E4DCCB;padding-top:10px;margin-top:14px}}
details summary{{cursor:pointer;color:#2F5F9E}}
"""
    h = [f"<!doctype html><html lang='de'><head><meta charset='utf-8'><title>Lesefuchs: Leseauswertung (lokal)</title><style>{css}</style></head><body><main>"]
    h.append("<h1>Leseauswertung: drei Leseproben</h1>")
    h.append("<p class='muted'>Nur lokal. Enthält die gelesenen Wörter des Kindes und gehört nicht ins Repo. "
             f"Phonemprüfung vorhanden für Aufnahme: {', '.join(map(str, phon_present)) or 'keine'}. Ohne sie entspricht Mix c dem Mix b.</p>")
    h.append(comparison_html(gtot['all'], gtot['unanimous']))
    for r in results:
        rep = r["report"]
        m = r["metrics"]
        h.append("<section class='card'>")
        h.append(f"<h2>{html.escape(rep['heading'])}</h2><div class='muted'>Aufnahme {r['rec']} · {html.escape(rep['info'])}</div>")
        h.append("<div class='kpis'>"
                 f"<div class='kpi'><span class='muted'>Wörter pro Minute</span><b>{fmt_num(m['wpm'], 0)}</b><span class='muted'>davon richtig: {fmt_num(m['wcpm'], 0)}</span></div>"
                 f"<div class='kpi'><span class='muted'>Lesegenauigkeit</span><b>{fmt_num(m['accuracy'] * 100, 0)} %</b><span class='muted'>{m['correct']} von {m['ref_words']} Wörtern</span></div>"
                 f"<div class='kpi'><span class='muted'>Silben pro Sekunde</span><b>{fmt_num(m['syl_per_s'], 1)}</b><span class='muted'>{m['syllables']} Silben, {fmt_num(m['reading_time_s'], 0)} s</span></div></div>")
        h.append(f"<div class='text'>{render_text(r['words'], r['inserted'])}</div>")
        h.append(f"<div>{legend()}</div>")
        h.append(f"<details><summary>Zum Vergleich: dieselbe Lesung nach Cloud-Referenz (Scribe)</summary><div class='text'>{render_text(r['scribe_words'], r['scribe_inserted'])}</div></details>")
        h.append(f"<h3>{TPL['profile_title']}</h3><table><tr><th>Art</th><th>Anzahl</th><th>Beispiele (Text → gelesen)</th></tr>")
        for p in rep["profile"]:
            h.append(f"<tr><td>{html.escape(p['label'])}</td><td class='n'>{p['count']}</td><td>{html.escape('; '.join(p['examples']))}</td></tr>")
        h.append("</table>")
        for key, title in (("patterns", TPL["pattern_title"]), ("strengths", TPL["strength_title"]), ("practice", TPL["practice_title"])):
            if rep[key]:
                h.append(f"<h3>{title}</h3><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in rep[key]) + "</ul>")
        h.append(f"<p class='muted'>{html.escape(rep['measure'])} {html.escape(rep['method_note'])}</p>")
        h.append(f"<div class='disc'>{html.escape(rep['disclaimer'])}</div>")
        fb = r["feedback"]
        h.append("<h3>Vorschau: was das Kind nach dem ersten Lesen hört</h3>")
        for s in fb["silbenzauber"]:
            syl = "·".join(f"<span class='{'syl-a' if k % 2 == 0 else 'syl-b'}'>{html.escape(x)}</span>" for k, x in enumerate(s["syllables"]))
            h.append(f"<span class='spell'>{syl}</span>")
        for ln in fb["lines"]:
            cond = f" <span class='muted'>({html.escape(ln['condition'])})</span>" if ln.get("condition") else ""
            h.append(f"<div class='fox'><span class='muted'>{ln['event']}</span><br>{html.escape(ln['text'])}{cond}</div>")
        sc = ", ".join(s["word"] for s in r["scribe_feedback"]["silbenzauber"]) or "keine"
        h.append(f"<p class='muted'>Mit der Cloud-Referenz wären es: {html.escape(sc)}. Beim zweiten Lesen derselben Seite würde der Code vergleichen: schneller (Wörter pro Minute gestiegen) → reread_faster; ein Silbenzauber-Wort jetzt ohne Anlauf richtig → reread_word_better; keine Abweichung → all_smooth. Da es je Text nur eine Aufnahme gibt, lässt sich das hier nicht simulieren.</p>")
        h.append("</section>")
    h.append("</main></body></html>")
    return "\n".join(h)


ROW_DE = dict(LABEL_DE, other="Sonstiges", any_error="Wort mit Lesefehler (beliebige Art)",
              any_flag="Wort markiert (Fehler, Anlauf, Wiederholung; ohne Zögern)")


def gold_table(comp, title, note):
    h = [f"<h3>{title}</h3><p class='muted'>{note}</p><table><tr><th>Art</th><th>Referenz</th>"]
    for k in MIXES:
        h.append(f"<th>{k}: {html.escape(MIXES[k]['de'])}</th>")
    h.append("</tr>")
    for t in GOLD_TYPES + ["stretched", "any_error", "any_flag"]:
        g = comp["a"][t]["gold"]
        if not g and not any(comp[k][t]["found"] for k in MIXES):
            continue
        lab = ROW_DE[t] + (" *" if t == "hesitation" else "")
        h.append(f"<tr><td>{html.escape(lab)}</td><td class='n'>{g}</td>")
        for k in MIXES:
            r = comp[k][t]
            h.append(f"<td class='n'>{r['match']} von {g} · {r['false_alarm']} Fehlalarm{'e' if r['false_alarm'] != 1 else ''}</td>")
        h.append("</tr>")
    sp = " · ".join(f"{k}: {comp[k]['same_primary']['match']} von {comp[k]['same_primary']['found']}" for k in MIXES)
    h.append(f"</table><p class='muted'>Bei gemeinsam erkannten Lesefehlern dieselbe Fehlerart: {sp}.</p>")
    return "".join(h)


def comparison_html(gold_all, gold_un):
    n_all, n_un = gold_all["a"]["n_words"]["found"], gold_un["a"]["n_words"]["found"]
    return ("<section class='card'><h2>Vergleich der Auswertungswege</h2>"
            "<p class='muted'>Referenz: Konsens von vier Cloud-Audiomodellen je Wort (Mehrheit). Summe über alle drei Aufnahmen. "
            "Je Kombination: gefundene Referenzfälle und Fehlalarme (Wort laut Referenz richtig gelesen). Noch nicht von Hand nachgehört. "
            "* Zögern bewerten die Modelle uneinheitlich. Diese Zeile dient nur der groben Orientierung.</p>"
            + gold_table(gold_un, f"Nur einstimmige Wörter ({n_un} Wörter, am verlässlichsten)", "Alle vier Modelle vergeben dieselbe Fehlerart.")
            + gold_table(gold_all, f"Alle Wörter ({n_all})", "Mehrheitsentscheid, auch knappe Fälle.")
            + "</section>")


# ---------------------------------------------------------------- driver
def run_mix(n, mix, ref, sil, refset):
    src = os.path.join(REC_DIR, f"rec{n}.{MIXES[mix]['src']}")
    if not os.path.exists(src):
        return None
    hyp = load_scribe(src) if mix == "d" else load_whisper(src)
    phon = load_phon(os.path.join(REC_DIR, f"rec{n}.phon.json"), ref) if MIXES[mix]["phon"] else None
    vpath = os.path.join(REC_DIR, f"rec{n}.variants.json") if MIXES[mix].get("variants") else None
    words, ins, after, hyp2 = analyse(ref, hyp, sil, phon, vpath)
    return {"words": words, "inserted": ins, "after_text": after, "phon": phon, "metrics": metrics(words, ins, ref, phon)}


def strip_words(words):
    keep = ("i", "ref", "nsyl", "syl", "sent", "sent_start", "title", "heard", "op", "cats", "primary", "pause", "t0", "t1", "evidence")
    out = []
    for w in words:
        d = {k: w[k] for k in keep}
        d["attempts"] = [a["w"] for a in w["attempts"]]
        out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", type=int, nargs="*", default=[1, 2, 3])
    ap.add_argument("--export-templates")
    ap.add_argument("--aggregate", action="store_true")
    a = ap.parse_args()
    if a.export_templates:
        with open(a.export_templates, "w", encoding="utf-8") as f:
            f.write("# Vorlagen für den Elternbericht\n\n")
            for k, v in TPL.items():
                f.write(re.sub(r"\{\w+\}", "X", v) + "\n\n")
            f.write("## Bezeichnungen\n\n" + "\n\n".join(LABEL_DE.values()) + "\n")
        print("wrote", a.export_templates)
        return
    phrases = json.load(open(PHRASES, encoding="utf-8"))
    results, totals = [], {k: {} for k in MIXES}
    gtot = {"all": {k: {} for k in MIXES}, "unanimous": {k: {} for k in MIXES}}
    phon_present = []
    for n in a.rec:
        txt, ref = load_reference(TEXT_INDEX[n])
        sil = silences(os.path.join(REC_DIR, f"rec{n}.wav"))
        refset = {r["n"] for r in ref}
        mixes = {k: run_mix(n, k, ref, sil, refset) for k in MIXES}
        if mixes["c"] and mixes["c"]["phon"]:
            phon_present.append(n)
        d = mixes["d"]
        comp = {k: compare(v["words"], v["inserted"], d["words"], d["inserted"]) for k, v in mixes.items() if v}
        for k, rows in comp.items():
            for t, r in rows.items():
                acc = totals[k].setdefault(t, {})
                for kk, vv in r.items():
                    acc[kk] = acc.get(kk, 0) + vv
        gold = load_gold(os.path.join(REC_DIR, f"rec{n}.gold.json"), ref)
        gcomp = {}
        if gold:
            for sub in ("all", "unanimous"):
                gcomp[sub] = {k: compare_gold(v["words"], gold, sub == "unanimous") for k, v in mixes.items() if v}
                for k, rows in gcomp[sub].items():
                    for t, r in rows.items():
                        acc = gtot[sub][k].setdefault(t, {})
                        for kk, vv in r.items():
                            acc[kk] = acc.get(kk, 0) + vv
        fri = mixes[FRIDAY_MIX]
        mix_label = MIXES[FRIDAY_MIX]["de"] if fri["phon"] else MIXES["b"]["de"]
        rep = adult_report(fri["words"], fri["inserted"], fri["metrics"], mix_label, txt["title"], phrases)
        fb = {k: child_feedback(v["words"], phrases, seed=n) for k, v in mixes.items() if v}
        out = {"recording": n, "text_id": txt["id"], "title": txt["title"],
               "note": "Local research output. Contains the child's words: never copy into the repo.",
               "friday_mix": FRIDAY_MIX, "phon_present": bool(fri["phon"]),
               "mixes": {k: {"label": MIXES[k]["label"], "metrics": v["metrics"], "words": strip_words(v["words"]),
                             "inserted": [{"before": x["before"], "w": x["w"]} for x in v["inserted"]],
                             "after_text": v["after_text"], "feedback": fb[k],
                             "vs_gold_all": gcomp.get("all", {}).get(k), "vs_gold_unanimous": gcomp.get("unanimous", {}).get(k),
                             "vs_scribe": comp.get(k)} for k, v in mixes.items() if v},
               "gold_labels": {i: g for i, g in (gold or {}).items()},
               "adult_report_de": rep}
        json.dump(out, open(os.path.join(REC_DIR, f"rec{n}.analysis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        results.append({"rec": n, "words": fri["words"], "inserted": fri["inserted"], "metrics": fri["metrics"],
                        "report": rep, "feedback": fb[FRIDAY_MIX], "scribe_words": d["words"],
                        "scribe_inserted": d["inserted"], "scribe_feedback": fb["d"],
                        "all_metrics": {k: v["metrics"] for k, v in mixes.items() if v}})
    open(os.path.join(REC_DIR, "report.html"), "w", encoding="utf-8").write(html_page(results, gtot, phon_present))
    # console: aggregates only (no child words)
    print("(secondary) mix comparison vs Scribe, summed over recordings (found/match/false alarm):")
    print(f"{'type':26s} {'scribe':>6s}  " + "  ".join(f"{k:>11s}" for k in "abc"))
    for t in ALL_TYPES + ["any_error", "any_flag"]:
        print(f"{t:26s} {totals['d'][t]['found']:6d}  " + "  ".join(
            f"{totals[k][t]['found']:3d}/{totals[k][t]['match']:3d}/{totals[k][t]['false_alarm']:3d}" for k in "abc"))
    print("same primary type on shared error words: " + "  ".join(
        f"{k}: {totals[k]['same_primary']['match']}/{totals[k]['same_primary']['found']}" for k in MIXES))
    for r in results:
        print(f"rec{r['rec']}: " + "  ".join(
            f"{k}: wpm {m['wpm']} wcpm {m['wcpm']} acc {m['accuracy']}" for k, m in r["all_metrics"].items()))
    for sub in ("unanimous", "all"):
        G = gtot[sub]
        print(f"\nvs GOLD ({sub}, {G['a']['n_words']['found']} words): gold count | per mix match/false alarm")
        for t in GOLD_TYPES + ["stretched", "any_error", "any_flag"]:
            print(f"{t:24s} {G['a'][t]['gold']:4d} | " + "  ".join(f"{k}: {G[k][t]['match']:2d}/{G[k][t]['false_alarm']:2d}" for k in MIXES))
        print("same primary: " + "  ".join(f"{k}: {G[k]['same_primary']['match']}/{G[k]['same_primary']['found']}" for k in MIXES))
    print("phon present:", phon_present)
    print("wrote", os.path.join(REC_DIR, "report.html"), "and rec{n}.analysis.json")


if __name__ == "__main__":
    main()
