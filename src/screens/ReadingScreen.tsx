import { Fox } from "../components/Fox";
import { ReadingCard } from "../components/ReadingCard";
import { RecordButton } from "../components/RecordButton";
import { getDemoLines, getDemoText, phrase } from "../lib/content";
import { useMic, type MicState } from "../lib/useMic";

const STATUS: Record<MicState, string> = {
  idle: "Tippe auf das Mikrofon und lies die zwei Zeilen laut vor.",
  requesting: "Das Mikrofon wird eingeschaltet …",
  recording: "Ich höre zu … Tippe noch einmal, wenn du fertig bist.",
  denied: "Bitte erlaube das Mikrofon in den Einstellungen und tippe noch einmal.",
  error: "Das Mikrofon ist gerade nicht verfügbar. Versuch es gleich noch einmal.",
};

export function ReadingScreen() {
  const text = getDemoText();
  const lines = getDemoLines();
  const { state, level, start, stop } = useMic();

  const recording = state === "recording";
  const busy = state === "requesting";

  return (
    <main className="stage">
      <img
        className="stage__forest"
        src="/assets/scene/forest-0.jpg"
        alt=""
        aria-hidden="true"
        draggable={false}
      />
      <div className="stage__wash" aria-hidden="true" />

      <header className="topbar">
        <span className="wordmark">Lesefuchs</span>
        <span className="offline-chip">
          <span className="offline-chip__dot" aria-hidden="true" />
          Offline · nichts verlässt das Gerät
        </span>
      </header>

      <div className="reading">
        <ReadingCard title={text.title} lines={lines} />

        <aside className="reading__friend">
          <p className="fox-line">{phrase("your_turn")}</p>
          <Fox state="listen" />
        </aside>
      </div>

      <footer className="actions">
        <RecordButton
          recording={recording}
          busy={busy}
          level={level}
          onToggle={recording ? stop : start}
        />
        <p className={`status${recording ? " status--recording" : ""}`} role="status" aria-live="polite">
          <span className="status__dot" aria-hidden="true" />
          {STATUS[state]}
        </p>
      </footer>
    </main>
  );
}
