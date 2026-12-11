# How Lesefuchs works

Everything runs on one laptop. No audio, text or result leaves the device.

## System

```mermaid
flowchart LR
  subgraph Browser["Browser (Vite + React, :5173)"]
    UI["Forest scene, fox, reading card,<br/>Silbenzauber, adult view"]
    MIC["Mic recorder<br/>(raw audio, not stored)"]
  end

  subgraph Backend["Backend (FastAPI, :8000)"]
    AN["/api/analyse<br/>convert to 16 kHz WAV (ffmpeg)"]
    AL["Align to page text<br/>+ pause detector (energy)"]
    TR["Tricky words<br/>(two signals or none)"]
    NS["/api/next-step<br/>orchestrator + rule guard"]
    TTS["/api/tts<br/>Piper voice"]
    CP[("Content pack<br/>texts + syllables,<br/>fox phrases")]
    SS[("Session<br/>in memory only")]
  end

  subgraph Lemonade["Lemonade (:13305, local models)"]
    W["Whisper-Large-v3-Turbo<br/>speech to words + timings"]
    Q["Qwen3-VL-4B<br/>chooses the next step (JSON)"]
  end

  MIC -- "audio of one reading" --> AN
  AN --> W
  W -- "words, timestamps, confidence" --> AL
  CP --> AL
  AL --> TR
  TR -- "words, tricky, wpm, accuracy" --> UI
  UI -- "result + session" --> NS
  NS -- "summary" --> Q
  Q -- "spell / reread / freed" --> NS
  CP -- "phrase + syllables" --> NS
  NS --> SS
  NS -- "phrase key, syllables" --> UI
  UI -- "sentence" --> TTS
  TTS -- "WAV" --> UI
```

## One page, step by step

```mermaid
sequenceDiagram
  autonumber
  actor Child
  participant App as App (browser)
  participant API as Backend
  participant W as Whisper (Lemonade)
  participant Q as Qwen3-VL-4B (Lemonade)

  App->>API: GET /api/tts (fox reads the page first)
  API-->>App: Piper audio
  Child->>App: reads the page aloud
  App->>API: POST /api/analyse (audio, text_id, reading_no)
  API->>W: transcribe, word timestamps, disfluency prompt (never the page text)
  W-->>API: words + timings + confidence
  API->>API: align to page, detect pauses, pick tricky words (two signals)
  API-->>App: words, tricky, wpm, accuracy, quality
  App->>API: POST /api/next-step
  API->>Q: reading summary (JSON schema, word must come from the tricky list)
  Q-->>API: spell "Laterne" / reread / freed
  API->>API: guard: max 2 words per page, practice is followed by rereading, bad audio means "read again"
  API-->>App: phrase from phrases.json + syllables
  alt spell
    App->>Child: Silbenzauber: La · ter · ne, spoken slowly, child repeats
  else reread
    App->>Child: "Read the page once more", the forest wakes further
  else freed
    App->>Child: the forest is fully awake
  end
```

## Rules built into the loop

| Rule | Why |
|---|---|
| A word becomes tricky only with two signals: an error plus a pause, a very unsure transcript on a long word, or a hesitation of at least 1 s mid-sentence before a long word | Whisper alone produces false alarms on children's speech. Checked against an adult's ear review: tricky words 4 of 4 real (before: 4 of 10) |
| Whisper never gets the page text as prompt | It would copy the text and hide the child's errors |
| The model chooses only among spell / reread / freed, and only words from the tricky list | A 4B model garbles free text; the JSON schema plus guard keeps it reliable. If the model fails, rules take over |
| The child only sees and hears sentences from `phrases.json` | No free model text reaches the child |
| Bad audio: no words are marked, the fox asks to read again | Never blame the child for a noisy room |
| Nothing is stored | Sessions live in memory; audio is discarded after analysis |

## Ports

| Service | Port | Start |
|---|---|---|
| App | 5173 | `npm run dev` |
| Backend | 8000 | `npm run server` |
| Lemonade | 13305 | Lemonade app / `lemonade serve` |
