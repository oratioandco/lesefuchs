"""Variant scoring like variants.py, but with the IPA phoneme CTC model (cached log-probs from phon_align.py --cache).
usage: setup/.venv-asr/bin/python -I variants_phon.py <dir> <n>   -> <dir>/rec<n>.variants_phon.json   Research harness."""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(__file__))
from variants import variants, clean
from phon_align import phonemize_words, map_phone, PHON_MODEL
PHON_MODEL = os.environ.get("PHON_MODEL_ALT", PHON_MODEL)  # e.g. pklumpp/Wav2Vec2_CommonPhone
SUF = os.environ.get("PHON_SUFFIX", "")  # "" -> phonlogp / variants_phon; "cp" -> cplogp / variants_cp
from transformers import AutoTokenizer

def main():
    d, n = sys.argv[1], sys.argv[2]
    logp = torch.from_numpy(np.load(f"{d}/rec{n}.{SUF or 'phon'}logp.npy")).float()
    import soundfile as sf
    dur = sf.info(f"{d}/rec{n}.wav").duration; fps = logp.shape[0] / dur
    if os.environ.get("PHON_VOCAB_JSON"):  # models without a tokenizer (CommonPhone): {phone: id}, blank "<pad>"
        vocab = json.load(open(os.environ["PHON_VOCAB_JSON"])); blank = vocab["<pad>"]
    else:
        tok = AutoTokenizer.from_pretrained(PHON_MODEL); vocab = tok.get_vocab(); blank = tok.pad_token_id
    words = json.load(open(f"{d}/rec{n}.phon.json"))["words"]
    jobs = []
    for k, w in enumerate(words):
        vs = variants(w["ref"])
        if vs: jobs.append((k, w, vs))
    # phonemize everything in one batch
    uniq = sorted({clean(w["ref"]) for _, w, _ in jobs} | {v for _, _, vs in jobs for v, _ in vs} |
                  {clean(words[k - 1]["ref"]) for k, _, _ in jobs if k} | {clean(words[k + 1]["ref"]) for k, _, _ in jobs if k + 1 < len(words)})
    ph = dict(zip(uniq, phonemize_words(uniq))); unm = {}
    def ids(ws):
        out = []
        for x in ws:
            for p in ph.get(x, []):
                out += [vocab[t] for t in map_phone(p, vocab, unm) if t in vocab]
        return out
    def loss(seq, f0, f1):
        seg = logp[f0:f1]; tgt = torch.tensor(seq)
        if len(seq) == 0 or seg.shape[0] < len(seq): return float("inf")
        return F.ctc_loss(seg.unsqueeze(1), tgt.unsqueeze(0), torch.tensor([seg.shape[0]]), torch.tensor([len(seq)]),
                          blank=blank, reduction="sum", zero_infinity=True).item()
    out = []
    for k, w, vs in jobs:
        prev = [clean(words[k - 1]["ref"])] if k else []; nxt = [clean(words[k + 1]["ref"])] if k + 1 < len(words) else []
        t0 = words[k - 1]["start"] if k else w["start"]; t1 = words[k + 1]["end"] if k + 1 < len(words) else w["end"]
        f0, f1 = max(0, int((t0 - 0.1) * fps)), min(logp.shape[0], int((t1 + 0.1) * fps))
        base = loss(ids(prev + [clean(w["ref"])] + nxt), f0, f1)
        # identical phoneme strings (e.g. final devoicing) can't be told apart: skip those variants
        bseq = ids([clean(w["ref"])])
        cands = [(loss(ids(prev + [v] + nxt), f0, f1), v, t) for v, t in vs if ids([v]) != bseq]
        if not cands: continue
        best = min(cands)
        out.append({"i": w["i"], "ref": w["ref"], "base": round(base, 2), "best": best[1], "type": best[2], "gain": round(base - best[0], 2)})
    json.dump(out, open(f"{d}/rec{n}.variants_{SUF or 'phon'}.json", "w"), ensure_ascii=False, indent=1)
    print(f"rec{n}: {len(out)} words scored")

if __name__ == "__main__":
    main()
