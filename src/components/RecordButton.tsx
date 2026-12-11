import type { CSSProperties } from "react";

type RecordButtonProps = {
  recording: boolean;
  busy: boolean;
  level: number;
  onToggle: () => void;
};

function MicIcon() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <rect x="9" y="3" width="6" height="11" rx="3" fill="currentColor" />
      <path
        d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  );
}

function StopIcon() {
  return (
    <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
      <rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor" />
    </svg>
  );
}

export function RecordButton({ recording, busy, level, onToggle }: RecordButtonProps) {
  return (
    <button
      type="button"
      className={`record${recording ? " record--recording" : ""}`}
      onClick={onToggle}
      aria-pressed={recording}
      aria-label={recording ? "Mikrofon ausschalten" : "Mikrofon einschalten"}
      disabled={busy}
      style={{ "--level": level.toFixed(3) } as CSSProperties}
    >
      <span className="record__ring" aria-hidden="true" />
      <span className="record__core" aria-hidden="true">
        {recording ? <StopIcon /> : <MicIcon />}
      </span>
    </button>
  );
}
