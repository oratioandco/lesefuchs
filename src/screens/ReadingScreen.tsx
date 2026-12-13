import { useRef, useState } from "react";
import { ForestBackdrop } from "../components/ForestBackdrop";
import { Fox, type FoxState } from "../components/Fox";
import { ReadingCard } from "../components/ReadingCard";
import { RecordButton } from "../components/RecordButton";
import { SpellCard } from "../components/SpellCard";
import { Waveform } from "../components/Waveform";
import { analyse, newSession, nextStep, speak, type AnalyseResult, type NextStep } from "../lib/api";
import { getDemoLines, getDemoText, phrase } from "../lib/content";
import { useMic } from "../lib/useMic";
import { useReadingType } from "../lib/readingType";

type Phase = "start" | "foxReads" | "yourTurn" | "checking" | "spell" | "retry" | "freed";

const MIN_AUDIO_BYTES = 2000;

export function ReadingScreen() {
  const text = getDemoText();
  const lines = getDemoLines();
  const { state, level, start, stop } = useMic();
  const [readingType, toggleReadingType] = useReadingType();

  const [phase, setPhase] = useState<Phase>("start");
  const [fox, setFox] = useState<FoxState>("listen"); // waiting calmly; cheer is kept for real successes
  const [foxLine, setFoxLine] = useState(phrase("fox_greeting"));
  const [forest, setForest] = useState<0 | 1 | 2>(0);
  const [result, setResult] = useState<AnalyseResult | null>(null);
  const [spell, setSpell] = useState<NextStep | null>(null);
  const session = useRef("");
  const readingNo = useRef(0);

  const recording = state === "recording";

  /** The fox says a line from phrases.json: bubble + Piper voice. Nothing plays while the mic records. */
  async function say(line: string, foxState?: FoxState) {
    if (foxState) setFox(foxState);
    setFoxLine(line);
    await speak(line);
  }

  async function begin() {
    session.current = await newSession(text.id);
    setPhase("foxReads");
    await say(foxLine || phrase("fox_greeting"), "listen"); // the greeting is spoken on the first tap (browsers block audio before)
    await say(phrase("session_start"), "read");
    setFox("read");
    setFoxLine("");
    for (const s of lines) await speak(s.words.map((w) => (w.pre ?? "") + w.w + (w.p ?? "")).join(" "), 0.9);
    setFox("handover");
    await say(phrase("your_turn"));
    setFox("listen");
    setPhase("yourTurn");
  }

  async function finish() {
    const audio = await stop();
    if (audio.size < MIN_AUDIO_BYTES) { setPhase("retry"); await say(phrase("no_audio_heard")); setPhase("yourTurn"); return; }
    readingNo.current += 1;
    setPhase("checking");
    setFoxLine("");
    try {
      const res = await analyse(audio, text.id, readingNo.current, session.current);
      setResult(res);
      if (res.quality !== "low") setForest((f) => (Math.max(f, Math.min(2, readingNo.current)) as 0 | 1 | 2));
      await decide(res);
    } catch {
      readingNo.current -= 1;
      await say(phrase("no_audio_heard"));
      setPhase("yourTurn");
    }
  }

  /** The orchestrator (Qwen3-VL-4B with guardrails) picks spell, reread or freed. */
  async function decide(res: AnalyseResult) {
    const step = await nextStep(session.current, readingNo.current, res);
    if (step._type === "spell" && step.word) {
      await say(step.phrase, "cheer");
      setFox("listen");
      setSpell(step);
      setPhase("spell");
      await speak(phrase("spell_repeat_prompt"));
    } else if (step._type === "reread") {
      setPhase("yourTurn");
      await say(step.phrase, "listen");
    } else {
      setForest(2);
      setPhase("freed");
      await say(step.phrase, "freed");
    }
  }

  async function spellDone() {
    const word = spell?.word ?? "";
    setSpell(null);
    setPhase("checking");
    await say(phrase("spell_done", { word }), "cheer");
    if (result) await decide(result);
  }

  const tricky = result && phase !== "foxReads" ? result.tricky : [];
  const status: Record<Phase, string> = {
    start: "Tippe auf „Los geht's“.",
    foxReads: "Der Fuchs liest vor. Lies mit den Augen mit.",
    yourTurn: recording ? "Ich höre zu … Tippe noch einmal, wenn du fertig bist." : "Tippe aufs Mikrofon und lies die Seite vor.",
    checking: "Der Fuchs hört nach …",
    spell: "Sprich jede Silbe nach.",
    retry: "Noch einmal, bitte.",
    freed: "Der Wald ist wach!",
  };

  return (
    <main className="stage">
      <ForestBackdrop level={forest} />
      <div className="stage__wash" aria-hidden="true" />

      <header className="topbar">
        <span className="wordmark">Lesefuchs</span>
        <span className="offline-chip">
          <span className="offline-chip__dot" aria-hidden="true" />
          Offline · nichts verlässt das Gerät
        </span>
      </header>

      <div className="reading">
        {phase === "spell" && spell ? (
          <SpellCard word={spell.word ?? ""} syllables={spell.syllables ?? [spell.word ?? ""]} onDone={() => void spellDone()} />
        ) : (
          <div className="reading__page">
            <ReadingCard title={text.title} lines={lines} tricky={tricky} easy={readingType === "easy"} onToggleEasy={toggleReadingType} />
            <Waveform level={level} active={recording} />
          </div>
        )}
        <aside className="reading__friend">
          {foxLine && <p className="fox-line">{foxLine}</p>}
          <Fox state={fox} />
        </aside>
      </div>

      <footer className="actions">
        {phase === "start" ? (
          <button className="btn btn--primary btn--start" onClick={() => void begin()}>Los geht's</button>
        ) : phase === "yourTurn" ? (
          <RecordButton recording={recording} busy={state === "requesting"} level={level} onToggle={recording ? () => void finish() : () => void start()} />
        ) : null}
        <p className={`status${recording ? " status--recording" : ""}`} role="status" aria-live="polite">
          <span className="status__dot" aria-hidden="true" />
          {status[phase]}
        </p>
      </footer>
    </main>
  );
}
