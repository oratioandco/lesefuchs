"""Sound-level evidence per word for a child's reading aloud (research harness, not product code).

usage: setup/.venv-asr/bin/python -I setup/bench/reading/phon_align.py REC.wav --text-index N [--out REC.phon.json]
           [--device cpu|mps] [--no-char] [--cache]
       setup/.venv-asr/bin/python -I setup/bench/reading/phon_align.py --eval 1:rec1.phon.json:rec1.scribe.json [...]

- Phoneme model: facebook/wav2vec2-xlsr-53-espeak-cv-ft (Apache-2.0, IPA phoneme CTC).
- Reference = title + ". " + plain from assets/content-pack/texts.json, phonemized word by word with espeak-ng (de).
- CTC Viterbi forced alignment of the reference phonemes -> per word start/end, per-phone GOP-style scores, flags.
- Second opinion: German char CTC (facebook/wav2vec2-base-10k-voxpopuli-ft-de, CC BY-NC 4.0, research only).
- --eval: compare flags with a verbatim transcript (word Levenshtein); prints COUNTS ONLY (no words).
PRIVACY: audio and the JSON written here contain a child's reading. Keep both outside the repo.
"""
import argparse, json, os, re, sys, time, unicodedata
from pathlib import Path

import numpy as np, soundfile as sf, torch

torch.set_num_threads(4)
os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", "/opt/homebrew/lib/libespeak-ng.dylib")

PHON_MODEL = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"
CHAR_MODEL = "facebook/wav2vec2-base-10k-voxpopuli-ft-de"
REPO = Path(__file__).resolve().parents[3]
TEXTS = REPO / "assets/content-pack/texts.json"

# thresholds (chosen on the three test readings, see READING-ANALYSIS.md 1h; small sample, likely overfit)
# phone score = best frame of log P(phone or free variant) - log P(best non-blank phone); 0 = phone was the top guess
LOW_WORD = -1.6        # word GOP (mean phone score) below this -> low_word
LOW_PHONE = -6.0       # a single phone below this -> weak_ending (last 1-2 phones) or low_phone (elsewhere)
STRETCH_X = 3.0        # word duration per phone > STRETCH_X * recording median -> stretched (restarts, sounding out)
STRETCH_MIN_S = 0.6    # ...and the word lasts at least this long
PAUSE_S = 0.3          # pauses >= this are excluded from articulation rate
NEAREST = {"ʏ": "y"}  # espeak-de phones missing from the model vocab -> nearest vocab phone
# Free variants that should not count as errors (voicing at word end, r/schwa realisations, vowel length).
# b/d, ie/ei, dropped or swapped consonants stay distinct.
_GROUPS = [("t", "d"), ("k", "ɡ"), ("p", "b"), ("s", "z"), ("ɾ", "r", "ʁ", "ɐ", "ɜ", "ɹ", "ɚ", "ʀ", "χ"),
           ("ə", "ɛ", "ɜ", "ɐ", "e"), ("ɪ", "i", "iː", "e"), ("a", "aː", "ɑ", "ɑː", "ɐ"), ("ɔ", "o", "oː"),
           ("ʊ", "u", "uː"), ("ɛ", "ɛː", "e", "eː"), ("y", "yː", "ʏ"), ("ø", "øː", "œ"), ("ç", "ʃ", "x")]
EQUIV = {}
for _g in _GROUPS:
    for _p in _g: EQUIV[_p] = tuple(dict.fromkeys(EQUIV.get(_p, ()) + _g))
VOWELS = set("aeiouyæøœɐɑɒɔəɛɜɪʊʏɨʉɯɤ")


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def ctc_logprobs(model, proc, wav, device, chunk_s=20.0, ctx_s=1.5):
    """Run a wav2vec2 CTC model over long audio in chunks with context; return (T, V) log-probs."""
    sr, hop = 16000, 320
    n = len(wav)
    chunk, ctx = int(chunk_s * sr), int(ctx_s * sr)
    chunk -= chunk % hop; ctx -= ctx % hop
    out = []
    for c0 in range(0, n, chunk):
        a, b = max(0, c0 - ctx), min(n, c0 + chunk + ctx)
        x = proc(wav[a:b], sampling_rate=sr, return_tensors="pt").input_values.to(device)
        with torch.inference_mode():
            lp = torch.log_softmax(model(x).logits[0].float(), -1).cpu().numpy()
        f0 = (c0 - a) // hop
        f1 = f0 + (min(n, c0 + chunk) - c0) // hop
        out.append(lp[f0:min(f1, lp.shape[0])])
    return np.concatenate(out, 0)


def viterbi(logp, tokens, blank):
    """CTC forced alignment, vectorised over states. Returns per-frame state index (odd = token, even = blank)."""
    S = np.full(2 * len(tokens) + 1, blank, dtype=np.int64)
    S[1::2] = tokens
    T, L = logp.shape[0], len(S)
    NEG = -1e30
    em = logp[:, S]                                   # (T, L)
    skip_ok = np.zeros(L, bool)
    skip_ok[2:] = (S[2:] != blank) & (S[2:] != S[:-2])
    dp = np.full(L, NEG); dp[0] = em[0, 0]; dp[1] = em[0, 1]
    bp = np.zeros((T, L), dtype=np.int8)              # 0 stay, 1 from s-1, 2 from s-2
    for t in range(1, T):
        c0 = dp
        c1 = np.concatenate(([NEG], dp[:-1]))
        c2 = np.where(skip_ok, np.concatenate(([NEG, NEG], dp[:-2])), NEG)
        stack = np.stack([c0, c1, c2])
        arg = stack.argmax(0)
        dp = stack[arg, np.arange(L)] + em[t]
        bp[t] = arg
    s = L - 1 if dp[L - 1] > dp[L - 2] else L - 2
    path = np.zeros(T, dtype=np.int64)
    for t in range(T - 1, -1, -1):
        path[t] = s
        s = int(s) - int(bp[t, s])
    return path, S


def norm_word(w):
    return re.sub(r"[^a-zäöüß]", "", w.lower())


# ---------- phonemes ----------
def phonemize_words(words):
    from phonemizer.backend import EspeakBackend
    from phonemizer.separator import Separator
    be = EspeakBackend("de", with_stress=False, preserve_punctuation=False, language_switch="remove-flags")
    clean = [re.sub(r"[^\wäöüßÄÖÜ-]", "", w) or "_" for w in words]
    res = be.phonemize(clean, separator=Separator(phone=" ", word=" | ", syllable=""), strip=True)
    return [[p for p in r.replace("|", " ").split() if p] for r in res]


def map_phone(p, vocab, unmapped):
    """Map one espeak IPA phone to model vocab tokens."""
    if p in vocab: return [p]
    if p in NEAREST:
        unmapped[f"{p}->{NEAREST[p]}"] = unmapped.get(f"{p}->{NEAREST[p]}", 0) + 1
        return [NEAREST[p]]
    q = unicodedata.normalize("NFC", p).replace("ˈ", "").replace("ˌ", "")
    if q in vocab: return [q]
    q2 = q.replace("͡", "").replace("̯", "").replace("̩", "")
    if q2 in vocab: return [q2]
    q3 = q2.replace("ː", "")
    if q3 in vocab: return [q3]
    # split into chars that exist (e.g. diphthongs, affricates)
    parts, i = [], 0
    while i < len(q2):
        for k in (3, 2, 1):
            seg = q2[i:i + k]
            if seg in vocab: parts.append(seg); i += k; break
            if seg.replace("ː", "") in vocab and k > 1: parts.append(seg.replace("ː", "")); i += k; break
        else:
            unmapped[q2[i]] = unmapped.get(q2[i], 0) + 1; i += 1
    if parts and q2 != "".join(parts): unmapped.setdefault(f"{p}->{'+'.join(parts)}", 0)
    return parts


def greedy(logp_seg, inv, blank):
    ids = logp_seg.argmax(-1); out = []; prev = -1
    for i in ids:
        if i != prev and i != blank: out.append(inv[int(i)])
        prev = i
    return out


def n_syll(phones):
    """Vowel nuclei: a run of vowel phones counts once only if within a single token (diphthong); separate tokens count each."""
    return max(1, sum(1 for p in phones if any(ch in VOWELS for ch in p))) if phones else 0


def compute_flags(out_words, med, th=None):
    th = th or {}
    lw, lp = th.get("low_word", LOW_WORD), th.get("low_phone", LOW_PHONE)
    sx, sm = th.get("stretch_x", STRETCH_X), th.get("stretch_min_s", STRETCH_MIN_S)
    for w in out_words:
        w["flags"] = []
        ph = [p["score"] for p in w["phones"]]
        if not ph: continue
        if w["gop"] < lw: w["flags"].append("low_word")
        ne = 2 if len(ph) >= 5 else 1
        if min(ph[-ne:]) < lp: w["flags"].append("weak_ending")
        if len(ph) > ne and min(ph[:-ne]) < lp: w["flags"].append("low_phone")
        d = w["end"] - w["start"]
        if d / len(ph) > sx * med and d >= sm: w["flags"].append("stretched")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav"); ap.add_argument("--text-index", type=int, required=True)
    ap.add_argument("--out"); ap.add_argument("--device", default="cpu")
    ap.add_argument("--no-char", action="store_true")
    ap.add_argument("--cache", action="store_true", help="reuse/save log-probs next to the audio")
    a = ap.parse_args()
    timing = {}
    t0 = time.time()
    wav, sr = sf.read(a.wav, dtype="float32"); assert sr == 16000, sr
    if wav.ndim > 1: wav = wav.mean(1)
    dur = len(wav) / sr
    tx = json.load(open(TEXTS))["texts"][a.text_index]
    ref = tx["title"] + ". " + tx["plain"]
    words = ref.split()

    # phonemize
    exp = phonemize_words(words)
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor, Wav2Vec2FeatureExtractor, AutoTokenizer
    t1 = time.time(); timing["phonemize"] = round(t1 - t0, 2)
    fe = Wav2Vec2FeatureExtractor.from_pretrained(PHON_MODEL)
    tok = AutoTokenizer.from_pretrained(PHON_MODEL)
    cache = Path(a.wav).with_suffix(".phonlogp.npy")  # stays next to the audio (off-repo)
    t2 = t1
    if a.cache and cache.exists(): logp = np.load(cache); timing["phon_logp_from_cache"] = True
    else:
        model = Wav2Vec2ForCTC.from_pretrained(PHON_MODEL).eval().to(a.device)
        t2 = time.time(); timing["load_phon"] = round(t2 - t1, 2)
        logp = ctc_logprobs(model, fe, wav, a.device)
        del model
        if a.cache: np.save(cache, logp)
    t3 = time.time(); timing["infer_phon"] = round(t3 - t2, 2)
    vocab = tok.get_vocab(); inv = {v: k for k, v in vocab.items()}
    blank = tok.pad_token_id
    spf = dur / logp.shape[0]

    unmapped = {}
    tokens, owner, word_tok = [], [], []
    for wi, ph in enumerate(exp):
        wt = []
        for p in ph:
            for m in map_phone(p, vocab, unmapped):
                tokens.append(vocab[m]); owner.append(wi); wt.append(m)
        word_tok.append(wt)
    path, S = viterbi(logp, np.array(tokens), blank)
    t4 = time.time(); timing["align_phon"] = round(t4 - t3, 2)

    # per token frames
    nb = logp.copy(); nb[:, blank] = -np.inf
    best_nb = nb.max(1)
    tok_frames = {}
    for t, s in enumerate(path):
        if s % 2 == 1: tok_frames.setdefault((s - 1) // 2, []).append(t)
    out_words = []
    ti = 0
    durs_per_phone = []
    for wi, w in enumerate(words):
        k = len(word_tok[wi])
        idx = list(range(ti, ti + k)); ti += k
        phones, frames_all = [], []
        for j, m in zip(idx, word_tok[wi]):
            fr = tok_frames.get(j, [])
            frames_all += fr
            # GOP-style: target log-posterior relative to best non-blank class, best frame of the segment
            # accept allophones / free variants (EQUIV) so dialect, final devoicing and r-vocalisation don't count
            cls = [vocab[q] for q in EQUIV.get(m, (m,)) if q in vocab] or [tokens[j]]
            sc = float(max(logp[f, cls].max() - best_nb[f] for f in fr)) if fr else -10.0
            phones.append({"p": m, "score": round(sc, 3)})
        if frames_all:
            st, en = min(frames_all) * spf, (max(frames_all) + 1) * spf
        else:
            st = en = out_words[-1]["end"] if out_words else 0.0
        gop = float(np.mean([p["score"] for p in phones])) if phones else 0.0
        seg = logp[int(st / spf):max(int(st / spf) + 1, int(en / spf))]
        heard = greedy(seg, inv, blank) if len(seg) else []
        if k: durs_per_phone.append((en - st) / k)
        out_words.append({"i": wi, "ref": w, "start": round(st, 3), "end": round(en, 3), "gop": round(gop, 3),
                          "char_score": None, "heard_ipa": " ".join(heard), "expected_ipa": " ".join(word_tok[wi]),
                          "phones": phones, "flags": []})
    med = float(np.median(durs_per_phone)) if durs_per_phone else 0.1
    compute_flags(out_words, med)

    # char model second opinion
    if not a.no_char:
        t5 = time.time()
        proc = Wav2Vec2Processor.from_pretrained(CHAR_MODEL)
        ccache = Path(a.wav).with_suffix(".charlogp.npy")
        if a.cache and ccache.exists(): clp = np.load(ccache)
        else:
            cm = Wav2Vec2ForCTC.from_pretrained(CHAR_MODEL).eval().to(a.device)
            clp = ctc_logprobs(cm, proc, wav, a.device)
            del cm
            if a.cache: np.save(ccache, clp)
        t6 = time.time(); timing["char_load_infer"] = round(t6 - t5, 2)
        cv = proc.tokenizer.get_vocab(); cblank = proc.tokenizer.pad_token_id
        delim = cv[proc.tokenizer.word_delimiter_token]
        ctoks, cown = [], []
        nws = [norm_word(w) for w in words]
        for wi, w in enumerate(nws):
            for ch in w:
                if ch in cv: ctoks.append(cv[ch]); cown.append(wi)
            if wi < len(nws) - 1: ctoks.append(delim); cown.append(-1)
        cpath, _ = viterbi(clp, np.array(ctoks), cblank)
        sc = {}
        for t, s in enumerate(cpath):
            if s % 2 == 1:
                wi = cown[(s - 1) // 2]
                if wi >= 0: sc.setdefault(wi, []).append(clp[t, ctoks[(s - 1) // 2]])
        for wi, v in sc.items(): out_words[wi]["char_score"] = round(float(np.mean(v)), 3)
        timing["align_char"] = round(time.time() - t6, 2)

    # rates
    sylls = [n_syll(t) for t in word_tok]
    sent_end = [bool(re.search(r"[.!?]$", w)) for w in words]
    sent_end[len(tx["title"].split()) - 1] = True  # title
    spoken = [w for w in out_words if w["end"] > w["start"]]
    total_syl = sum(sylls)
    span = spoken[-1]["end"] - spoken[0]["start"]
    speech = 0.0
    for j, w in enumerate(spoken):
        speech += w["end"] - w["start"]
        if j + 1 < len(spoken):
            gap = spoken[j + 1]["start"] - w["end"]
            if gap < PAUSE_S: speech += max(0.0, gap)
    sentences, cur = [], []
    for i, w in enumerate(out_words):
        cur.append(i)
        if sent_end[i] or i == len(out_words) - 1:
            s0, s1 = out_words[cur[0]]["start"], out_words[cur[-1]]["end"]
            sy = sum(sylls[k] for k in cur)
            sentences.append({"first_i": cur[0], "last_i": cur[-1], "syll": sy,
                              "syll_per_s": round(sy / (s1 - s0), 3) if s1 > s0 else None})
            cur = []
    try:
        import pyphen
        dic = pyphen.Pyphen(lang="de_DE")
        pyphen_syl = sum(len(dic.inserted(norm_word(w) or "x").split("-")) for w in words)
    except Exception:
        pyphen_syl = None
    rate = {"syll_per_s": round(total_syl / span, 3), "artic_rate": round(total_syl / speech, 3),
            "syllables_phoneme_nuclei": total_syl, "syllables_pyphen": pyphen_syl,
            "reading_span_s": round(span, 2), "speech_time_s": round(speech, 2), "pause_threshold_s": PAUSE_S,
            "sentences": sentences}
    timing["total"] = round(time.time() - t0, 2); timing["audio_s"] = round(dur, 2)
    res = {"words": out_words, "rate": rate,
           "model": {"phoneme": PHON_MODEL, "phoneme_licence": "Apache-2.0", "char": None if a.no_char else CHAR_MODEL,
                     "char_licence": "CC BY-NC 4.0 (research only)", "phonemizer": "espeak-ng de",
                     "device": a.device, "frame_s": round(spf, 4), "unmapped_phones": unmapped,
                     "thresholds": {"low_word": LOW_WORD, "low_phone": LOW_PHONE,
                                    "stretch_x": STRETCH_X, "stretch_min_s": STRETCH_MIN_S,
                                    "median_s_per_phone": round(med, 4)}},
           "timing_s": timing}
    outp = a.out or str(Path(a.wav).with_suffix(".phon.json"))
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    log(f"wrote {outp}; timing {timing}; unmapped {unmapped}")


# ---------- evaluation against a verbatim transcript (prints counts only) ----------
def label_ref_words(ref_words, scribe):
    """Word-level Levenshtein of reference vs verbatim transcript -> category per reference word."""
    R = [norm_word(w) for w in ref_words]
    H = [norm_word(w["text"]) for w in scribe["words"] if w.get("type") == "word"]
    H = [h for h in H if h]
    n, m = len(R), len(H)
    D = np.zeros((n + 1, m + 1)); D[:, 0] = np.arange(n + 1); D[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i-1, j-1] + (R[i-1] != H[j-1]), D[i-1, j] + 1, D[i, j-1] + 1)
    i, j, lab, ins_before = n, m, [None] * n, [0] * (n + 1)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i, j] == D[i-1, j-1] + (R[i-1] != H[j-1]):
            r, h = R[i-1], H[j-1]
            if r == h: lab[i-1] = "correct"
            elif r[:3] == h[:3] or r.startswith(h) or h.startswith(r): lab[i-1] = "ending"
            else: lab[i-1] = "sound_change"
            i, j = i - 1, j - 1
        elif i > 0 and D[i, j] == D[i-1, j] + 1:
            lab[i-1] = "omission"; i -= 1
        else:
            ins_before[i] += 1; j -= 1
    for k in range(n):  # insertions right before a word = repeat / self-correction attempts on it
        if lab[k] == "correct" and ins_before[k] > 0: lab[k] = "attempts"
    return lab


def evaluate(phon_paths, scribe_paths, text_indices, th=None, verbose=True):
    cats = ["ending", "sound_change", "omission", "attempts", "correct"]
    tot = {c: [0, 0] for c in cats}   # [n, flagged]
    perflag = {}
    for pp, sp, ti in zip(phon_paths, scribe_paths, text_indices):
        res = json.load(open(pp)); sc = json.load(open(sp))
        words = res["words"]
        compute_flags(words, res["model"]["thresholds"]["median_s_per_phone"], th)
        if th and "char_low" in th:
            for w in words:
                if w["char_score"] is not None and w["char_score"] < th["char_low"]: w["flags"].append("char_low")
        lab = label_ref_words([w["ref"] for w in words], sc)
        for w, c in zip(words, lab):
            tot[c][0] += 1; tot[c][1] += bool(w["flags"])
            for f in w["flags"]:
                perflag.setdefault(f, {k: 0 for k in cats}); perflag[f][c] += 1
    err = sum(tot[c][1] for c in cats[:3]); errn = sum(tot[c][0] for c in cats[:3])
    fl = sum(tot[c][1] for c in cats)
    summary = {"recall_errors": round(err / max(1, errn), 3), "false_flag_rate_correct": round(tot["correct"][1] / max(1, tot["correct"][0]), 3),
               "precision_errors_only": round(err / max(1, fl), 3),
               "precision_incl_attempts": round((err + tot["attempts"][1]) / max(1, fl), 3), "per_category": tot, "per_flag": perflag}
    if verbose: print(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--eval":
        # --eval idx:phon.json:scribe.json [...]   (counts only)
        trip = [x.split(":") for x in sys.argv[2:]]
        evaluate([t[1] for t in trip], [t[2] for t in trip], [int(t[0]) for t in trip])
    else:
        main()
