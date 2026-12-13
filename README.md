<h1 align="center">Lesefuchs: the reading fox that listens</h1>

<p align="center"><b>Primary-school children read aloud to a felt fox. The laptop hears which words were hard and turns them into syllable magic. Nothing leaves the device.</b></p>

<p align="center">
  <img src="docs/images/readme/app-start.jpg" width="820" alt="Lesefuchs start screen: the felt fox sits on a stump in the forest next to the reading card „Der Uhu“ and a „Los geht's“ button">
</p>

<p align="center">
  <b>Runs offline</b> · Lemonade · Whisper · Qwen3-VL-4B · Piper
</p>

<p align="center">
  Built in one day at <b>Local Hack for Local AI, Copernicus Berlin × AMD</b>, 11 December 2026.
</p>

---

## The problem

In Berlin, **more than one in four fourth graders misses the minimum reading standard** (27.2%, IQB-Bildungstrend 2021).

Berlin knows what helps. The **Berliner Leseband** has children in Grades 1–4 read aloud for at least 4 × 20 minutes a week. But they read in tandems: the class is ranked by reading speed and split in half, so **the weakest reader is coached by a classmate from the middle of the class**. Feedback comes only every 4–6 weeks (Handreichung Berliner Leseband, SenBJF 2024). Nobody writes down which words were hard, so nobody turns them into practice.

Dyslexia (LRS) affects about **4–8% of children in Germany** (LMU Klinikum). These children need someone who hears every word, every day, and never loses patience.

An app could listen. But a child's voice and reading errors are sensitive data. **So the listening has to happen on the device.**

## The solution

Lesefuchs is the reading coach every weak reader needs: a felt fox who reads first, listens closely and is never disappointed. Every page follows the same small ritual.

<p align="center">
  <img src="docs/images/readme/fox-read.png" width="200" alt="The felt fox reading from a book">
</p>

| | What happens |
|---|---|
| **1. The fox reads first** | The fox reads the page aloud, so the child hears how it sounds. Then: „Jetzt du.“ |
| **2. The child reads** | The child reads the page aloud. A live waveform shows the fox is listening. No marks while reading. |
| **3. Hard words glow gold** | The laptop finds the words that were really hard. They glow **gold, never red**. No score, no „falsch“. |
| **4. Silbenzauber** | A hard word becomes a syllable spell: the page text is hidden, the word appears alone in two-color syllables (La · ter · ne), spoken slowly, and the child says it back. |
| **5. Reread, and the forest wakes** | The child reads the page again. With every reread the sleeping forest wakes a level further. |
| **6. Page done** | The forest is fully awake. „Geschafft!“ |

<table>
  <tr>
    <td align="center"><img src="docs/images/readme/forest-0.jpg" width="400" alt="The forest asleep: dark and still"><br><sub><b>Asleep</b>: before the first reading</sub></td>
    <td align="center"><img src="docs/images/readme/forest-2.jpg" width="400" alt="The forest awake: glowing and alive"><br><sub><b>Awake</b>: after the rereads</sub></td>
  </tr>
</table>

<p align="center">
  <img src="docs/images/readme/demo-forest.jpg" width="820" alt="Forest scene with the reading card during the demo">
</p>

> **Status at submission:** the full page loop runs in the app: the fox reads first, the child reads (live waveform), hard words glow gold, the Silbenzauber card replaces the page and speaks the syllables, then the page is read again and the forest wakes. The adult and teacher views are concepts (mockups with sample data, below).

## How it works

Three local models, each with one narrow job, all served on the laptop.

| Job | Model | How it is used |
|---|---|---|
| **Listen** | `Whisper-Large-v3-Turbo` on Lemonade | Speech to words with word timings (DTW). Never gets the page text as a prompt, so it cannot copy the text and hide the child's errors. |
| **Decide** | `Qwen3-VL-4B` (Q4) on Lemonade | Picks the next step (`spell`, `reread` or `freed`) under a JSON schema. Rule guardrails check its choice and take over if the model fails. |
| **Speak** | Piper, voice `de_DE-thorsten-medium` | The fox's voice. It only says lines from our phrase bank, never free model text. |
| **Syllables** | Content pack | Syllable splits come from `assets/content/texts.json`, **never from the model**. |

### Two signals or none

Whisper alone produces false alarms on children's speech, and a child who hears that a correct word was wrong loses trust fast. So a word only turns gold with **two signals**: a reading error plus a pause before it, a very unsure transcript on a long word, or a hesitation of at least one second before a long word. If the recording is unclear, nothing is marked and the fox simply asks to hear the page again.

**Measured result:** on 5 children's readings checked by ear, every word the fox chose to practice had really been misread: **4 of 4**. Before the rule it was 4 of 10. Children's recordings never enter this repo.

```mermaid
flowchart LR
  MIC["Child reads aloud<br/>(audio not stored)"] --> W["Whisper<br/>words + timings"]
  W --> AL["Align to page text<br/>+ pause detector"]
  AL --> TR["Tricky words<br/>two signals or none"]
  TR --> Q["Qwen3-VL-4B<br/>spell / reread / freed<br/>(JSON + rule guard)"]
  Q --> UI["Fox speaks a phrase<br/>(Piper) + Silbenzauber"]
  CP[("Content pack<br/>texts, syllables, phrases")] --> AL
  CP --> UI
```

Full system diagram, page sequence and the rules built into the loop: [`docs/architecture.md`](docs/architecture.md).

## Privacy by design

- **Nothing leaves the laptop.** All models run locally; the demo runs in airplane mode.
- **No audio is stored.** Each reading is analyzed and discarded.
- **Sessions live in memory** and are gone when the backend stops.
- **No free model text reaches the child.** Everything the child sees or hears comes from `assets/content/phrases.json`.
- **No diagnosis.** Lesefuchs measures reading progress; it does not label children.

## For teachers (concept, sample data)

The Leseband gives teachers feedback every 4–6 weeks. Lesefuchs could give it after every session. These screens are a concept with sample data, not part of the hackathon build.

<p align="center">
  <img src="docs/images/readme/teacher-class.jpg" width="820" alt="Teacher view of a class (concept, sample data)">
</p>

**Class view:** the whole class at a glance, so the teacher sees who needs attention this week.

<p align="center">
  <img src="docs/images/readme/teacher-student.jpg" width="820" alt="Teacher view of one student (concept, sample data)">
</p>

**Student view:** one child's practice words, words per minute and accuracy over time. A progress measure, not a diagnosis.

## What's next

- **A phoneme model as an acoustic second opinion.** In offline prep, Whisper plus two phoneme models that had to agree found 26 of 31 reading errors ([`docs/asr-model-comparison.md`](docs/asr-model-comparison.md)).
- **The AMD Ryzen AI NPU path via Lemonade.** Same code, NPU model variants.
- **Photo of a worksheet to text.** Qwen3-VL turns a real school text into a reading page.
- **A classroom version for the Leseband**, on school computers.

## Team

| Who | Role |
|---|---|
| Tobias Treppmann | Product, design, pitch, model loop |
| Giovanni | Model loop with Lemonade |
| Nikkhil | Frontend |
| Timm | Market research |

Built at **Local Hack for Local AI, Copernicus Berlin × AMD**, 11 December 2026.

<p align="center">
  <img src="docs/images/readme/fox-cheer.png" width="180" alt="The felt fox cheering">
</p>

---

## Run it locally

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

**Run.** Make sure Lemonade is running (`lemonade status`; if not, start it with `lemond`). Then, in two terminals:

```bash
npm run server   # backend on http://localhost:8000
npm run dev      # frontend on http://localhost:5173
```

Check the connection: `curl localhost:5173/api/health` should return `{"ok":true,"lemonade":true}`.

### Try the full loop

Open **http://localhost:5173/test-loop.html**, allow the microphone and test with an adult voice (never a child's recording).

1. **Pick a text.** There are 11 in four levels (*Stufe 1–4*).
2. **Click „Fuchs liest vor“** and wait until the fox has finished.
3. **Click „● Aufnehmen“**, read the page aloud, then click **„■ Fertig“**.
4. **Wait while the fox listens back** („Fuchs hört nach…“). The first reading takes longer while the models load.
5. **See the result:** gold words are worth practicing; dotted underlines are uncertain differences for developers only; the line below shows words per minute, accuracy and pauses; the fox says what comes next (`spell`, `reread` or `freed`).
6. **Read again** with „● Aufnehmen“. Known issue: with Qwen running, a smooth reading often leads to another `reread` instead of `freed`.

To get a gold word on purpose, read a long word wrongly after a clear pause.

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

Interactive API docs: http://localhost:8000/docs (this page loads its scripts from the internet). Typed client: `src/lib/api.ts`. Quick backend test: `curl -F audio=@test.wav -F text_id=uhu-im-nebel localhost:8000/api/analyse`.

### Configuration

| Variable | Default |
|---|---|
| `LEMONADE_URL` | `http://localhost:13305/api/v1` |
| `ASR_MODEL` | `Whisper-Large-v3-Turbo` |
| `LLM_MODEL` | `Qwen3-VL-4B-Instruct-GGUF` |

### Troubleshooting

| Problem | Fix |
|---|---|
| `pip` reports conflicts around `piper-tts` / `onnxruntime` | Your Python is too new. Recreate `server/.venv` with Python 3.12 |
| `.venv/bin/uvicorn: No such file or directory` | The virtual environment is missing or not in `server/.venv` (step 3) |
| `"lemonade": false` in the health check | Lemonade is not running, or it uses another port: set `LEMONADE_URL` |
| The fox is silent, `/api/tts` returns 500 | The voice file is missing from `server/voices/` (step 4) |
| `could not decode audio` | The recording was empty or too short; check the microphone |
| `/api/analyse` returns 500 | Check that `ffmpeg` is installed and Whisper is downloaded (`lemonade list --downloaded`) |
| The text menu is empty | The backend is not running |

## Repo layout

| Path | What |
|---|---|
| `server/` | FastAPI backend: `main.py` (endpoints), `align.py` (reading analysis), `orchestrator.py` (next step), `lemonade.py`, `tts.py` |
| `src/` | React + TypeScript app: reading screen, fox, forest, record button; `src/lib/` has the API client and recorder |
| `test-loop.html` | Developer page for the whole loop |
| `assets/` | Texts, phrases, fox and forest art, sounds, fonts, design tokens |
| `docs/` | Architecture, team brief, screen designs, motion spec, research, pitch |
| `prep/` | Benchmarks from before the event; reference only |

Other commands: `npm run typecheck`, `npm run build`.

## Contributing

Read [GETTING-STARTED.md](GETTING-STARTED.md), then [DESIGN.md](DESIGN.md) for frontend work; [CLAUDE.md](CLAUDE.md) has the full rules. The most important ones:

- **No children's data in this repo:** no recordings, names or transcripts of real children.
- **Offline only:** no cloud APIs, CDNs or web fonts.
- **Kind to the child:** gold is the only marking color. No red, no scores, no „falsch“.

## Licenses and credits

- **Reading texts:** written for this project, free to use (`source` and `licence` fields in `assets/content/texts.json`).
- **Fox voice:** Piper `de_DE-thorsten-medium`, CC0.
- **Fonts:** Atkinson Hyperlegible Next, Nunito and Andika („Leicht lesen“ mode), SIL Open Font License (`assets/ui/fonts/`). Why these: [docs/research/reading-fonts.md](docs/research/reading-fonts.md).
- **Models and libraries:** Lemonade, Whisper, Qwen3-VL-4B, FastAPI, Vite, React and others; see the table in [HACKATHON.md](HACKATHON.md).

**Prepared before the event vs. built during the hackathon:** see [HACKATHON.md](HACKATHON.md).
