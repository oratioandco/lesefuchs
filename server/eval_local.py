"""Accuracy check of the /analyse pipeline against an adult's ear review. Runs fully local.

usage: .venv/bin/python eval_local.py <review-dir> <review-export.json>
The review dir holds review.html (page texts) and rec<n>.wav. Recordings and results never enter this repo:
the script only prints counts.
"""
import json, re, subprocess, sys
from pathlib import Path

import align, lemonade

D, EXPORT = Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser()
html = (D / "review.html").read_text()
DATA = {str(d["n"]): d for d in json.loads(re.search(r"const DATA\s*=\s*(\[.*?\]);\s*\n", html, re.S).group(1))}
review = {str(t["n"]): t for t in json.loads(EXPORT.read_text())["texts"]}

def wav16(p: Path) -> bytes:
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "wav", "pipe:1"],
                          capture_output=True, check=True).stdout

tot = {"truth": 0, "found": 0, "flag": 0, "fa": 0, "tricky": 0, "tricky_ok": 0}
for n, t in review.items():
    marks = {c["i"]: c.get("mark") for c in t["candidates"]}
    if any(m in (None, "—", "") for m in marks.values()):
        print(f"{n}: skipped, not fully reviewed"); continue
    ref = DATA[n]["page"].split(" ")
    truth = {i for i, m in marks.items() if m == "err"}
    wav = wav16(D / f"rec{n}.wav")
    hyp = align.drop_trailing_hallucination(align.merge_tokens(lemonade.transcribe(wav)), ref)
    r = align.analyse(ref, hyp, wav)
    flagged = {w["i"] for w in r["words"] if w["op"] in ("sub", "del")}
    tricky_idx = {w["i"] for w in r["words"] if re.sub(r"[^\wäöüßÄÖÜ-]", "", w["ref"]) in r["tricky"]}
    found, fa = len(truth & flagged), len(flagged - truth)
    tk_ok = len(tricky_idx & truth)
    print(f"{n}: errors {len(truth)}, found {found}, false alarms {fa} (of {len(ref)} words) | tricky {len(r['tricky'])}, real errors among them {tk_ok} | wpm {r['wpm']}")
    for k, v in (("truth", len(truth)), ("found", found), ("flag", len(flagged)), ("fa", fa), ("tricky", len(r["tricky"])), ("tricky_ok", min(tk_ok, len(r["tricky"])))):
        tot[k] += v
print(f"\nTOTAL errors found {tot['found']}/{tot['truth']}, false alarms {tot['fa']}; tricky words shown {tot['tricky']}, of which real errors {tot['tricky_ok']}")
print("note: errors the reviewer noted only as free text ('missed') are not counted in the truth set")
