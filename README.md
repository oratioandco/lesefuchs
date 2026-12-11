# Lesefuchs

**A friendly felt fox reads with a child, offline.** The fox reads the page first, then listens while the child reads it aloud. Tricky words become two-colour syllable spells (*Silbenzauber*), and every reread wakes the sleeping forest a little more. Parents and teachers get the real numbers in a separate view. No recording leaves the device.

Team project for **Local Hack for Local AI, Copernicus Berlin × AMD**, 11 December 2026.

## Status

| Part | State |
|---|---|
| Backend: speech analysis, next step, voice, sessions, adult numbers | Working (`server/`) |
| Browser API client and microphone recorder | Working (`src/lib/`) |
| Developer test page for the whole loop | Working (`/test-loop.html`) |
| Child-facing app: forest, reading page, Silbenzauber, adult view | Not built yet: `src/App.tsx` is an empty stage. Designs are in `docs/design/` |

So for now, **use the test page** to try Lesefuchs. `http://localhost:5173/` shows an empty page.

## Setup

You need an internet connection for the setup only.

**Requirements**
- [Lemonade](https://lemonade-server.ai), the local model server
- Node 20.19+ or 22.12+
- Python 3.12 (3.15 does not work: `onnxruntime`, which Piper needs, has no build for it)
- `ffmpeg` on your PATH (macOS: `brew install ffmpeg`)

**1. Get the code**
```bash
git clone git@github.com:oratioandco/lesefuchs.git && cd lesefuchs
```

**2. Download the models**
```bash
lemonade pull Whisper-Large-v3-Turbo
lemonade pull Qwen3-VL-4B-Instruct-GGUF
lemonade config set "whispercpp.args=-nfa -dtw large.v3.turbo"   # precise word timings
```

**3. Install the backend.** The virtual environment must be in `server/.venv`; `npm run server` looks for it there.
```bash
python3.12 -m venv server/.venv
server/.venv/bin/pip install -r server/requirements.txt
```

**4. Download the fox's voice** (63 MB, not in git)
```bash
curl -L --fail -o server/voices/de_DE-thorsten-medium.onnx \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/medium/de_DE-thorsten-medium.onnx
```

**5. Install the frontend**
```bash
npm install
```

## Run

Make sure Lemonade is running (`lemonade status`; if it isn't, start it with `lemond`). Then use two terminals:

```bash
npm run server   # backend on http://localhost:8000
npm run dev      # frontend on http://localhost:5173
```

Check that everything is connected:

```bash
curl localhost:5173/api/health   # {"ok":true,"lemonade":true}
```

## How to use it

Open **http://localhost:5173/test-loop.html** and allow the microphone when asked. Test with an adult voice.

1. **Pick a text** from the menu. There are 11 in four levels (*Stufe 1–4*).
2. **Click „Fuchs liest vor“** to hear the page. Wait until the fox has finished before you record.
3. **Click „● Aufnehmen“** and read the page aloud. Click **„■ Fertig“** when you are done.
4. **Wait while the fox listens back** („Fuchs hört nach…“). The first reading takes longer because the models have to load.
5. **See the result:**
   - Gold words are the tricky ones, worth practising.
   - Dotted underlines are differences that the app is not sure about. They are for developers; a child would never see them.
   - The line below the page shows words per minute, accuracy and pauses.
   - The fox says what comes next: practise a word (`spell`), read again (`reread`) or finished (`freed`).
6. **Read the page again** by clicking „● Aufnehmen“. Known issue: with Qwen running, a smooth reading often leads to another `reread` instead of `freed`, even after the third reading. To start over, pick another text or reload the page.

The test page names the word to practise, but has no syllable practice yet. To get a gold word on purpose, read a long word wrongly after a clear pause.

## How it works

```
microphone → /api/analyse → /api/next-step → fox speaks (/api/tts)
              Whisper +       Qwen3-VL-4B       Piper
              alignment       + fixed rules
```

- **Listening:** Whisper transcribes the reading with word timings, and the backend aligns it with the known page text. A wrong word turns gold only with a second signal: a pause before it, or a long word that Whisper was very unsure about. A long hesitation before a long word also counts. If the recording is too unclear, no words are marked and the fox asks to hear the page again.
- **Deciding:** Qwen3-VL-4B picks the next step as JSON. Rules check its choice, and take over if the model is unavailable.
- **Speaking:** the fox only says lines from `assets/content/phrases.json`, never free model text.
- **Privacy:** audio is processed on the laptop and not saved. Sessions live in memory and are gone when the backend stops.

### API

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Is the backend up, and can it reach Lemonade? |
| `GET /api/texts`, `GET /api/texts/{id}` | List the texts; one text with its syllables |
| `POST /api/session` | Start a session for a text |
| `POST /api/analyse` | Audio in; words, tricky words, pace and accuracy out |
| `POST /api/next-step` | `spell`, `reread` or `freed`, plus the fox's line |
| `GET /api/tts?text=…&rate=…` | Speech as WAV; a rate below 1 is slower |
| `GET /api/adult/{session}` | Numbers for parents and teachers |
| `GET /api/debug/last` | Developers: suspicious words of the last reading |

Interactive API docs: http://localhost:8000/docs (this page loads its scripts from the internet). Typed client: `src/lib/api.ts`.

### Configuration

Optional environment variables for the backend:

| Variable | Default |
|---|---|
| `LEMONADE_URL` | `http://localhost:13305/api/v1` |
| `ASR_MODEL` | `Whisper-Large-v3-Turbo` |
| `LLM_MODEL` | `Qwen3-VL-4B-Instruct-GGUF` |

## Troubleshooting

| Problem | Fix |
|---|---|
| `pip` reports conflicts around `piper-tts` / `onnxruntime` | Your Python is too new. Recreate `server/.venv` with Python 3.12 |
| `.venv/bin/uvicorn: No such file or directory` | The virtual environment is missing or not in `server/.venv` (step 3) |
| `"lemonade": false` in the health check | Lemonade is not running, or it uses another port: set `LEMONADE_URL` |
| The fox is silent, `/api/tts` returns 500 | The voice file is missing from `server/voices/` (step 4) |
| `could not decode audio` | The recording was empty or too short; check the microphone |
| `/api/analyse` returns 500 | Check that `ffmpeg` is installed and that Whisper is downloaded (`lemonade list --downloaded`) |
| The text menu is empty | The backend is not running |

## Project layout

| Path | What |
|---|---|
| `server/` | FastAPI backend: `main.py` (endpoints), `align.py` (reading analysis), `orchestrator.py` (next step), `lemonade.py`, `tts.py` |
| `src/` | React + TypeScript frontend; `src/lib/` has the API client and the recorder |
| `test-loop.html` | Developer test page |
| `assets/` | Texts, phrases, fox and forest art, sounds, fonts, design tokens |
| `docs/` | Team brief, screen designs, motion spec, research, pitch |
| `prep/` | Benchmarks from before the event; reference only, never import from here |

Other commands: `npm run typecheck`, and `npm run build` (bundles the empty app only, without the test page).

## Contributing

Read [GETTING-STARTED.md](GETTING-STARTED.md) first, then [DESIGN.md](DESIGN.md) for frontend work. [CLAUDE.md](CLAUDE.md) has the full rules. The most important ones:

- **No children's data in this repo:** no recordings, names or transcripts of real children.
- **Offline only:** no cloud APIs, CDNs or web fonts.
- **Kind to the child:** gold is the only marking colour. No red, no scores, no „falsch“.

[HACKATHON.md](HACKATHON.md) lists what was prepared, what was built on the day, and the libraries and licences.
