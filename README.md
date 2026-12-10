# Lesefuchs

**A friendly felt fox reads with a child, offline.** The fox reads the page first, then listens while the child reads. Tricky words become two-colour syllable spells, and every reread wakes the sleeping forest a little more. Parents get the real numbers in a separate view. No recording leaves the device.

Team project for **Local Hack for Local AI, Copernicus Berlin × AMD**, Friday 11 December 2026.

## Ground rules
- **The app is built on the day.** This repo stays empty until 12:00 on Friday. The first commit then adds the prepared assets (texts, phrase bank, art, fonts, sounds, test scripts), and `HACKATHON.md` lists what was prepared and what was built.
- **No children's data in this repo.** No recordings, no names, no transcripts of real children. Test recordings stay on the laptop of the person who received them.
- **Everything runs locally:** Lemonade (Qwen3-VL-4B as orchestrator, Whisper-Large-v3-Turbo), Piper for the voice. The demo runs in airplane mode.

## Before Friday
**Start with [GETTING-STARTED.md](GETTING-STARTED.md)** (setup, channels, where everything will be, how the forest scene works).

1. Install Lemonade (https://lemonade-server.ai) and pull the models:
   ```bash
   lemonade pull Qwen3-VL-4B-Instruct-GGUF
   lemonade pull Whisper-Large-v3-Turbo
   lemonade config set "whispercpp.args=-nfa -dtw large.v3.turbo"
   ```
2. Have Node 20+ and Python 3.11+ installed.
3. Read the team brief Tobias sends (flow, roles, API contract, timeline).

## Friday
| Clock | Milestone |
|---|---|
| 12:00 | Clone, prepared assets in, agree the API contract |
| 14:30 | End-to-end once |
| 15:30 | Feature freeze |
| 16:30 | Rehearse the demo twice in airplane mode |
| 17:00 | Submit: repo + PDF + video |
