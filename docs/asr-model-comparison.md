# Offline ASR for a child reading German aloud: model comparison (2026-12-10)

Question: which local speech recognizer keeps a child's misreadings (wrong articles, swallowed endings, restarts) instead of "correcting" them to the text? Method and gold labels: `research/reading-assessment-validation.md`. Script: `setup/bench/reading/asr_compare.py` (aggregate counts only). Raw transcripts stay in `~/LRS-recordings/rec{n}.<model>.json`, off-repo. **n = 1 child, 3 readings, 231 words**: a first signal, not a benchmark.

## Bottom line

- **Friday:** keep Whisper-Large-v3-Turbo in Lemonade (the only multilingual ASR Lemonade ships, and the one with an AMD NPU path). If there is time on the Mac, run **Parakeet-TDT-0.6B-v3** (parakeet-mlx) as a second transcript and flag a word when *either* transcript disagrees with the text. On our readings, plain Whisper + Parakeet found **32/43 errors with 10/170 false flags**, as good as our full Whisper + phoneme-variant mix (31/43, 11/170) and simpler.
- **Parakeet alone beats Whisper** on this child: 27/43 vs 22–23/43, mainly because it keeps wrong articles (10/13 vs 4–7/13). It is CC-BY-4.0, 0.6B, and ran at RTF ≈ 0.04–0.07 on the loaded M1.
- **Later / AMD story:** Lemonade has no Parakeet backend today (only whisper.cpp and English-only Moonshine). The AMD route for Parakeet is ONNX (CPU/Vulkan, possibly the Ryzen AI NPU via Vitis) [unverified]. Pitch line: "Whisper on the Ryzen AI NPU through Lemonade today; a second, more literal recognizer (Parakeet) is the next step."
- **Most literal model tested: Voxtral Mini 4B Realtime** (30/43 alone, Apache-2.0), but at RTF ≈ 2 on the loaded M1 (4-bit MLX, run offline over the whole file) it is too slow for Friday on this Mac. Worth re-timing on an unloaded Apple Silicon or AMD GPU machine; it is the only open German model that streams natively.
- **Not for this job:** Kyutai STT and Moonshine (no German), Voxtral Small / Granite 8B / Phi-4-MM (too big for 16 GB alongside everything else, no word timestamps), MMS (non-commercial license [unverified]).

## Local results on the three readings

Scoring identical to the validation doc §3 (`heard_by_ref` + `norm`, 43 errors and 170 correct words, hesitations and disputed words excluded). Machine: M1 16 GB, heavily loaded by other processes (`uptime` load average 7–13 during these runs, ~30 over the previous 15 min). Wall time = transcription only, model already loaded.

| Model (local unless noted) | Runtime | Errors found /43 | False flags /170 | Wall time per page (75–103 s audio) | RTF |
|---|---|---|---|---|---|
| Whisper-Large-v3-Turbo, no prompt (baseline) | Lemonade whisper.cpp | 22 | 4 | 17–28 s (earlier run, load ~1000) | ~0.2–0.3 |
| Whisper-Large-v3-Turbo + disfluency prompt (baseline) | Lemonade whisper.cpp | 23 | 8 | as above | |
| ElevenLabs Scribe (cloud, baseline) | cloud | 21 | 7 | – | – |
| **Parakeet-TDT-0.6B-v3** | parakeet-mlx (bf16, 2.3 GB) | **27** | 9 | 3.1–7.0 s | 0.04–0.07 |
| Canary-1B-v2 (8-bit) | mlx-audio (1.1 GB) | 26 | 8 | 3.3–5.6 s | 0.04–0.06 |
| Qwen3-ASR-1.7B (8-bit) | mlx-audio (2.3 GB) | 23 | 5 | 9.6–12.4 s | 0.12–0.13 |
| Voxtral Mini 4B Realtime (4-bit), offline mode | mlx-audio (2.9 GB) | **30** | 12 | 151–225 s | 2.0–2.2 (too slow on this M1) |

By error type (found / in gold):

| Type | Whisper | Whisper + prompt | Parakeet | Canary | Qwen3-ASR | Voxtral RT | Scribe (cloud) |
|---|---|---|---|---|---|---|---|
| Article/gender | 4/13 | 7/13 | 10/13 | 8/13 | 7/13 | **11/13** | 7/13 |
| Ending changed | 8/11 | 7/11 | 8/11 | 9/11 | 8/11 | **10/11** | 9/11 |
| Real-word substitution | 5/5 | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 | 4/5 |
| Self-correction | **5/12** | 4/12 | 3/12 | 3/12 | 3/12 | 3/12 | 1/12 |
| Non-word | 0/1 | 0/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 |
| Repetition | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |

Combinations (word flagged if any transcript disagrees with the text):

| Mix | Errors /43 | False /170 |
|---|---|---|
| Whisper + Whisper-prompt | 25 | 9 |
| **Whisper (no prompt) + Parakeet** | **32** | **10** |
| Whisper-prompt + Parakeet | 31 | 13 |
| Whisper + Whisper-prompt + Parakeet | 33 | 14 |
| Whisper + Canary | 30 | 10 |
| Whisper + Parakeet + Canary | 34 | 16 |
| Whisper + Parakeet + Qwen3-ASR | 32 | 11 |
| Whisper + Voxtral RT | 34 | 14 |
| Whisper + Parakeet + Voxtral RT | 35 | 17 |
| Whisper-prompt + phoneme variants (current Friday mix) | 31 | 11 |
| Parakeet + phoneme variants | 30 | 12 |
| Whisper + Parakeet + phoneme variants | 32 | 13 |

Reading: Parakeet catches most of what the phoneme-variant scoring was added for (articles), so variants add nothing on top of Whisper + Parakeet here. Self-corrections stay hard for every transcript model (≤ 5/12). Caveat: same three readings, one child; the differences are a few words each.

## Round 2 (evening of 2026-12-10): specialised models and prompts

Prompted by `research/specialised-speech-models.md` and `research/oral-reading-assessment-papers.md`. Same 3 readings, same gold, same caveats (one child; thresholds tuned on these readings). Scripts: `wprompt.py`, `crisper.py`, `cp_logp.py`, `variants_phon.py` (now model-agnostic), `analyse.py`.

**Whisper prompts** (whisper-cli, large-v3-turbo; §3 scoring, 43 errors / 170 correct words):

| Prompt | Errors found | False flags |
|---|---|---|
| none | 21 | 7 |
| clean reference text | **18** | 6 |
| reference with ~12% seeded errors | 21 | 6 |
| unrelated sentence full of restarts and slips (`umm`) | **25** | 6 |
| our earlier neutral disfluency prompt | 23 | 8 |

The clean reference hides errors, as Smith 2025 found. A restart-style prompt is the best Whisper-only setting (Gao 2025 reports the same direction). Unions with Parakeet stay at 31–32/43, so more transcripts add little.

**Phoneme judge for article and ending variants** (analyser scoring, 31 reading errors / 200 correct words):

| Variant judge | Errors found | False alarms |
|---|---|---|
| espeak phoneme model (current, margin 1) | 27 | 11 |
| CommonPhone (`pklumpp/Wav2Vec2_CommonPhone`, CC0) alone, margin 1 | 27 | 21 |
| **both models must pick the same variant** | **26** | **8** |
| both, strict (margin 1.5) | 23 | 5 |

CommonPhone transcribes German phones cleanly but is a noisier judge alone; as a second opinion it cuts false alarms by a quarter to a half.

**CrisperWhisper 2.0 turbo (verbatim):** 24/43, 13 false flags on the word scoring. It is the only model that writes restarts at all (26 fragments over 3 readings, every other model 0). Matched to the gold, it marks 5 of 13 self-corrections and repetitions, plus 11 marks on words the gold calls correct (some may be real stammers the gold does not label; not checked by ear). RTF 1.8 on the loaded M1 in that run, because the package's `device="auto"` picks CUDA or CPU and never the Apple GPU. With `device="mps"`, float16: RTF 0.69 on a 20 s clip on the same M1 (load ~24), against 3.05 on CPU, so 4.4× faster. On an unloaded M4 Pro expect clearly less [not measured]. Non-commercial license: optional on Friday (second transcript for restarts), not the gold path.

**Verdict:** no model leap exists for German child reading (no public child model). The gain tonight is precision: restart-style Whisper prompt, and two phoneme models that must agree before a word turns gold.

## Candidate table

German WER: Open ASR Leaderboard paper, Table 4 (one German average over FLEURS, CoVoST-2, MLS) [L], unless noted. "Child evidence" = published results on children's speech.

| Model | Size | License | German WER | Streaming | Word timestamps | Mac runtime | AMD / Lemonade | Child / verbatim evidence |
|---|---|---|---|---|---|---|---|---|
| Whisper large-v3 | 1.55B | MIT | 4.26 [L] | no (VAD segments in Lemonade Realtime) | yes (DTW in whisper.cpp) | whisper.cpp Metal (Lemonade) | **Lemonade whisper.cpp: CPU, Vulkan, ROCm, NPU (Windows)** | English kids zero-shot WER 12.6 MyST / 19.9 OGI [F]; trained to drop disfluencies [S]; hallucinations ~1% of clips, worse with long pauses [K] |
| Whisper large-v3-turbo | 809M | MIT | not in Table 4 [unverified] | as above | yes | as above (our current model) | as above, NPU encoder `amd/whisper-large-turbo-onnx-npu` | locally 22–23/43 |
| **Parakeet-TDT-0.6B-v3** | 0.6B | CC-BY-4.0 | 4.20 [L]; FLEURS 5.04, CoVoST 4.84 [P] | chunked (NeMo script), not cache-aware | yes (word/char) | parakeet-mlx, CoreML (FluidAudio) | no Lemonade backend; ONNX [unverified] | Parakeet-RNNT-1.1B (sibling) beat Whisper zero-shot on OGI kids, 16.7 vs 19.9 [F]; **locally 27/43** |
| Canary-1B-v2 | 978M | CC-BY-4.0 | 4.10 [L] | no (chunked, 1 s overlap) | yes | mlx-audio | none | Canary (1B) 9.5 MyST vs Whisper 12.6 [F]; card: "not recommended for incomplete sentences" [C]; locally 26/43 |
| Qwen3-ASR-1.7B / 0.6B | 1.7B / 0.6B | Apache-2.0 | 4.12 (1.7B) [L] | vLLM only, no timestamps | via Qwen3-ForcedAligner | mlx-audio, mlx-qwen3-asr | none (GGUF audio experimental) | locally 23/43 with fewest false flags (5) |
| Voxtral Mini 4B Realtime 2602 | ~4B | Apache-2.0 | FLEURS 6.19 @480 ms delay, 4.87 @960 ms [V] | **yes, native** (80 ms steps) | no | mlx-audio (community) | none (vLLM) | locally **30/43** (best single model; 11/13 articles, 10/11 endings) but RTF ≈ 2 on the loaded M1 |
| Voxtral Small 24B | 24B | Apache-2.0 | 3.01 [L] (best) | no | no | too big for 16 GB | none | per-word annotation via cloud: 5/43 (validation doc) |
| Phi-4-multimodal | 5.6B | MIT | 3.96 [L] | no | no | MLX community [unverified] | none | – |
| IBM Granite Speech 3.3 8B | ~9B | Apache-2.0 | card chart only [unverified] | no | no | mlx-audio has a port | none | – |
| Kyutai STT | 1B / 2.6B | CC-BY-4.0 | **no German** [Ky] | yes | yes | MLX | none | out |
| Moonshine | small [unverified] | [unverified] | **no official German**; community tiny-de 36.7% MLS [M] | yes | – | ONNX | **Lemonade (English only, CPU)** | out for German |
| omniASR CTC/LLM (Meta 2025) | 0.3–7B | Apache-2.0 | none on card | no | no | PyTorch | none | CTC, no LM: could stay literal [inference] |
| MMS-1b-all | 1B | CC-BY-NC [unverified] | – | no | CTC frames | PyTorch | none | non-commercial |
| wav2vec2-xlsr-53-espeak-cv-ft (phoneme CTC) | ~300M (XLSR large) | Apache-2.0 | n/a (phonemes) | frame-level | frame-level | PyTorch CPU (in use) | ONNX possible | our variant scorer: 18/24 article/ending errors |

## Real-time feedback: who can stream word by word?

- **Native streaming with German:** only **Voxtral Mini 4B Realtime** (open weights). Mistral reports German FLEURS WER 9.50 at 160 ms delay, 6.19 at 480 ms, 4.87 at 960 ms [V]. 4-bit on MLX ran on the loaded M1 at RTF ≈ 2 (offline pass, not the streaming API; not measured as streaming), has no word timestamps, and it is marked deprecated in favour of a newer Realtime model [V2]. Qwen3-ASR streams only under vLLM (GPU) [Q].
- **Pseudo-streaming (what is realistic on Friday):** cut the audio per sentence or on 0.5–1 s pauses (VAD) and transcribe each chunk. Parakeet at RTF ≈ 0.05 on a loaded M1 turns an 8 s sentence into a result in well under a second; Whisper-Turbo via Lemonade took ~6.5 s per sentence on the overloaded M1 (validation doc). Lemonade's Realtime WebSocket does exactly this for Whisper (buffered VAD segments) [LD].
- **Word-level "follow the finger" highlighting** does not need full ASR: CTC forced alignment of the known text (phoneme or char model) on a sliding window gives word positions every 20 ms frame. That is the better path for live highlighting; the ASR transcript then judges each finished sentence.
- **On AMD:** a third-party test of Lemonade Whisper on a Strix Halo NPU transcribed a 7.6 s clip in ~0.73 s (Vulkan 0.93 s, CPU 19 s) [SR]: sentence-level feedback in about a second is plausible on Ryzen AI.

## Evidence on children, reading and verbatim output

- No German benchmark of children reading aloud exists that we could find; kidsTALC is German child speech but spontaneous, not read [KT].
- Zero-shot on English child speech, NVIDIA's Canary and Parakeet beat Whisper-large-v3 (MyST 9.5 / 11.1 vs 12.6; OGI 18.2 / 16.7 vs 19.9) [F]. Our local result points the same way.
- Dutch children reading aloud: Whisper is best at word level, HuBERT/wav2vec2 at phoneme level; both recommended for miscue detection [G24]. Prompting Whisper with the reading text plus generated mistakes improves miscue detection [G25]; Apple got verbatim WER 9.7 → 4.0 with prompting plus fine-tuning on 124k child utterances, and notes that "ASR is typically trained to ignore dysfluencies" [S]. Plain reference prompting "corrected" misreadings in our own test (READING-ANALYSIS §1c).
- Kaldi vs Whisper on Dutch reading accuracy: best human agreement came from a decoder whose language model knew the prompt and likely reading errors [Mo]: the same idea as our variant scoring.
- Whisper hallucinates in ~1% of clips, more with long pauses [K]; CrisperWhisper is a verbatim Whisper fine-tune (fillers kept, better timestamps) [CW], English/German, worth a later look.

## Sources

- [L] Srivastav et al. 2025, Open ASR Leaderboard, Table 4: https://arxiv.org/html/2510.06961
- [P] Parakeet-TDT-0.6B-v3 card: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3 ; parakeet-mlx: https://github.com/senstella/parakeet-mlx ; CoreML: https://huggingface.co/FluidInference/parakeet-tdt-0.6b-v3-coreml
- [C] Canary-1B-v2 card: https://huggingface.co/nvidia/canary-1b-v2 ; MLX weights used: https://huggingface.co/Mediform/canary-1b-v2-mlx-q8
- [Q] Qwen3-ASR card: https://huggingface.co/Qwen/Qwen3-ASR-1.7B ; MLX weights used: https://huggingface.co/mlx-community/Qwen3-ASR-1.7B-8bit
- [V] Voxtral Mini 4B Realtime card: https://huggingface.co/mistralai/Voxtral-Mini-4B-Realtime-2602 ; [V2] https://docs.mistral.ai/models/voxtral-mini-transcribe-realtime-26-02 ; MLX weights used: https://huggingface.co/mlx-community/Voxtral-Mini-4B-Realtime-2602-4bit
- Whisper large-v3-turbo card: https://huggingface.co/openai/whisper-large-v3-turbo ; Voxtral Mini 3B: https://huggingface.co/mistralai/Voxtral-Mini-3B-2507 ; Phi-4-MM: https://huggingface.co/microsoft/Phi-4-multimodal-instruct ; Granite Speech: https://huggingface.co/ibm-granite/granite-speech-3.3-8b ; omniASR: https://huggingface.co/facebook/omniASR-LLM-7B ; phoneme CTC: https://huggingface.co/facebook/wav2vec2-xlsr-53-espeak-cv-ft
- [Ky] Kyutai STT: https://huggingface.co/kyutai/stt-1b-en_fr ; [M] Moonshine German: https://huggingface.co/moonshine-ai/moonshine-streaming-medium/discussions/1
- [LD] Lemonade models and backends: https://github.com/lemonade-sdk/lemonade/blob/main/src/cpp/resources/server_models.json ; Moonshine in Lemonade: https://lemonade-server.ai/docs/guide/configuration/moonshine/
- [SR] Lemonade NPU on Strix Halo (third-party): https://sleepingrobots.com/dreams/lemonade-server-npu-strix-halo/
- [F] Fan, Balaji Shankar, Alwan 2024, Benchmarking children's ASR: https://doi.org/10.21437/interspeech.2024-1353 (https://arxiv.org/abs/2406.10507)
- Jain et al. 2023: https://doi.org/10.21437/interspeech.2023-935 ; Jain et al. 2024: https://doi.org/10.1109/access.2024.3378738
- [G24] Gao, Tejedor-García, Strik, Cucchiarini 2024: https://doi.org/10.21437/interspeech.2024-1180 ; [G25] Gao et al. 2025: https://doi.org/10.21437/interspeech.2025-658
- [S] Smith, Yee, Chen, Findlater 2025 (Apple): https://doi.org/10.21437/interspeech.2025-1031
- [Mo] Molenaar et al. 2023: https://doi.org/10.21437/interspeech.2023-1681
- Gelin et al. 2023 (French children, phoneme recognizers): https://doi.org/10.21437/slate.2023-2
- [K] Koenecke et al. 2024, Careless Whisper: https://doi.org/10.1145/3630106.3658996
- [CW] Zusag et al. 2024, CrisperWhisper: https://doi.org/10.21437/interspeech.2024-731
- [KT] kidsTALC corpus: https://doi.org/10.21437/interspeech.2022-330
