"""Competing-hypothesis scoring: for each reference word, is a likely misreading a better fit to the audio than the word itself?
Targets the errors Whisper smooths away: article/gender swaps (ein/eine/einen) and changed endings (wohnte/wohnt, Laterne/Laternen).
For each word: build variants, then compare CTC losses of "prev + variant + next" vs "prev + word + next" over that audio window
with a German char CTC model. A variant that wins by a margin -> flag with its type.
usage: setup/.venv-asr/bin/python -I variants.py <dir> <n> [--margin M]   (needs <dir>/rec<n>.wav, rec<n>.phon.json, refs.json)
Research harness, local only. Model: facebook/wav2vec2-base-10k-voxpopuli-ft-de (CC BY-NC 4.0, research only)."""
import json, re, sys
import numpy as np, soundfile as sf, torch
import torch.nn.functional as F
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
torch.set_num_threads(4)
MODEL = "facebook/wav2vec2-base-10k-voxpopuli-ft-de"
GROUPS = [["der", "die", "das", "den", "dem", "des"], ["ein", "eine", "einen", "einem", "einer", "eines"],
          ["kein", "keine", "keinen", "keinem", "keiner"], ["mein", "meine", "meinen", "meinem", "meiner"],
          ["dein", "deine", "deinen", "deinem", "deiner"], ["sein", "seine", "seinen", "seinem", "seiner"],
          ["ihr", "ihre", "ihren", "ihrem", "ihrer"], ["unser", "unsere", "unseren", "unserem"]]
ART = {w: g for g in GROUPS for w in g}

def clean(w): return re.sub(r"[^\wäöüß]", "", w.lower())

def variants(w):
    w = clean(w)
    if w in ART: return [(v, "article_gender") for v in ART[w] if v != w]
    out = set()
    if len(w) >= 4:
        for suf in ("e", "n", "en", "t", "te", "s", "er"):
            if w.endswith(suf) and len(w) - len(suf) >= 3: out.add(w[: -len(suf)])
            out.add(w + suf)
        if w.endswith("te"): out.add(w[:-2] + "t"); out.add(w[:-1])          # wohnte -> wohnt / wohnt? (past -> present)
        if w.endswith("t") and not w.endswith("te"): out.add(w + "e")
        if w.endswith("en"): out.add(w[:-1])                                   # drinnen -> drinne
    out.discard(w)
    return [(v, "ending_change") for v in sorted(out)]

def main():
    d, n = sys.argv[1], sys.argv[2]
    margin = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 1.0
    proc = Wav2Vec2Processor.from_pretrained(MODEL); model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
    vocab = proc.tokenizer.get_vocab(); blank = proc.tokenizer.pad_token_id; sep = vocab.get("|")
    wav, sr = sf.read(f"{d}/rec{n}.wav", dtype="float32")
    with torch.inference_mode():
        lp = []
        step = 30 * sr
        for s0 in range(0, len(wav), step):  # 30 s chunks keep memory low
            x = proc(wav[s0: s0 + step], sampling_rate=sr, return_tensors="pt").input_values
            lp.append(torch.log_softmax(model(x).logits[0], -1))
        logp = torch.cat(lp)
    fps = logp.shape[0] / (len(wav) / sr)
    words = json.load(open(f"{d}/rec{n}.phon.json"))["words"]
    def enc(text):
        ids = []
        for ch in text:
            if ch == " ": ids.append(sep)
            elif ch in vocab: ids.append(vocab[ch])
        return ids
    def loss(text, f0, f1):
        tgt = torch.tensor(enc(text)); seg = logp[f0:f1]
        if len(tgt) == 0 or seg.shape[0] < len(tgt): return float("inf")
        return F.ctc_loss(seg.unsqueeze(1), tgt.unsqueeze(0), torch.tensor([seg.shape[0]]), torch.tensor([len(tgt)]),
                          blank=blank, reduction="sum", zero_infinity=True).item()
    out = []
    for k, w in enumerate(words):
        vs = variants(w["ref"])
        if not vs: continue
        prev = clean(words[k - 1]["ref"]) if k else ""; nxt = clean(words[k + 1]["ref"]) if k + 1 < len(words) else ""
        t0 = words[k - 1]["start"] if k else w["start"]; t1 = words[k + 1]["end"] if k + 1 < len(words) else w["end"]
        f0, f1 = max(0, int((t0 - 0.1) * fps)), min(logp.shape[0], int((t1 + 0.1) * fps))
        ctx = lambda v: " ".join(x for x in (prev, v, nxt) if x)
        base = loss(ctx(clean(w["ref"])), f0, f1)
        scored = sorted(((loss(ctx(v), f0, f1), v, typ) for v, typ in vs), key=lambda x: x[0])
        best = scored[0]
        out.append({"i": w["i"], "ref": w["ref"], "base": round(base, 2), "best": best[1], "type": best[2],
                    "gain": round(base - best[0], 2), "flag": (base - best[0]) > margin})
    json.dump(out, open(f"{d}/rec{n}.variants.json", "w"), ensure_ascii=False, indent=1)
    print(f"rec{n}: {len(out)} words scored, {sum(o['flag'] for o in out)} flagged (margin {margin})")

if __name__ == "__main__":
    main()
