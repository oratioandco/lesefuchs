import { useState } from "react";
import { ForestBackdrop } from "../components/ForestBackdrop";
import { Fox, type FoxState } from "../components/Fox";
import { ReadingCard } from "../components/ReadingCard";
import { RecordButton } from "../components/RecordButton";
import { analyse, type AnalyseResult } from "../lib/api";
import { DEMO_LINE_COUNT, getDemoLines, getDemoText, phrase } from "../lib/content";
import { useMic, type MicState } from "../lib/useMic";

type Phase = "ready" | "checking" | "done" | "retry";

const STATUS: Record<MicState, string> = {
  idle: "Tippe auf das Mikrofon und lies die zwei Zeilen laut vor.",
  requesting: "Das Mikrofon wird eingeschaltet …",
  recording: "Ich höre zu … Tippe noch einmal, wenn du fertig bist.",
  denied: "Bitte erlaube das Mikrofon in den Einstellungen und tippe noch einmal.",
  error: "Das Mikrofon ist gerade nicht verfügbar. Versuch es gleich noch einmal.",
};

// Smallest recording worth sending (about a second of speech); below that the mic heard nothing.
const MIN_AUDIO_BYTES = 2000;

export function ReadingScreen() {
  const text = getDemoText();
  const lines = getDemoLines();
  const { state, level, start, stop } = useMic();

  const [phase, setPhase] = useState<Phase>("ready");
  const [result, setResult] = useState<AnalyseResult | null>(null);
  const [readingNo, setReadingNo] = useState(0);

  const recording = state === "recording";
  const busy = state === "requesting" || phase === "checking";

  async function begin() {
    setResult(null);
    setPhase("ready");
    await start();
  }

  /** Child is done: check the recording against the two lines on screen, entirely on this laptop. */
  async function finish() {
    const audio = await stop();
    if (audio.size < MIN_AUDIO_BYTES) {
      setPhase("retry");
      return;
    }
    const no = readingNo + 1;
    setReadingNo(no);
    setPhase("checking");
    try {
      const res = await analyse(audio, text.id, no, "", { first: 0, count: DEMO_LINE_COUNT });
      const heardNothing = res.words.every((w) => w.op === "del");
      if (heardNothing || res.quality === "low") {
        // bad audio: never blame the child, never mark words
        setPhase("retry");
        return;
      }
      setResult(res);
      setPhase("done");
    } catch {
      setPhase("retry");
    }
  }

  const tricky = phase === "done" && result ? result.tricky : [];

  // Everything the fox says comes from phrases.json.
  let foxLine = phrase("your_turn");
  let foxState: FoxState = "listen";
  if (phase === "checking") {
    foxLine = "";
  } else if (phase === "retry") {
    foxLine = phrase("no_audio_heard");
  } else if (phase === "done") {
    if (tricky.length === 0) {
      foxLine = phrase("all_smooth");
      foxState = "cheer";
    } else {
      foxLine = phrase("reread_invite");
    }
  }

  const status =
    phase === "checking"
      ? "Ich höre mir gerade alles noch einmal an …"
      : phase === "done" && !recording && state === "idle"
        ? tricky.length > 0
          ? "Die goldenen Wörter waren knifflig. Tippe aufs Mikrofon, um die Zeilen noch einmal zu lesen."
          : "Tippe aufs Mikrofon, wenn du die Zeilen noch einmal lesen möchtest."
        : STATUS[state];

  return (
    <main className="stage">
      <ForestBackdrop reading={recording} />
      <div className="stage__wash" aria-hidden="true" />

      <header className="topbar">
        <span className="wordmark">Lesefuchs</span>
        <span className="offline-chip">
          <span className="offline-chip__dot" aria-hidden="true" />
          Offline · nichts verlässt das Gerät
        </span>
      </header>

      <div className="reading">
        <ReadingCard title={text.title} lines={lines} tricky={tricky} />

        <aside className="reading__friend">
          {foxLine && <p className="fox-line">{foxLine}</p>}
          <Fox state={foxState} />
        </aside>
      </div>

      <footer className="actions">
        <RecordButton
          recording={recording}
          busy={busy}
          level={level}
          onToggle={recording ? finish : begin}
        />
        <p className={`status${recording ? " status--recording" : ""}`} role="status" aria-live="polite">
          <span className="status__dot" aria-hidden="true" />
          {status}
        </p>
      </footer>
    </main>
  );
}
