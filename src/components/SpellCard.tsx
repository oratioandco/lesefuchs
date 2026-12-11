import { useEffect, useState } from "react";
import { speak } from "../lib/api";

type SpellCardProps = {
  word: string;
  syllables: string[];
  onDone: () => void;
};

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Silbenzauber: the page text is hidden, only the word in syllables. The fox speaks each syllable, the child repeats. */
export function SpellCard({ word, syllables, onDone }: SpellCardProps) {
  const [lit, setLit] = useState(-1);
  const [ready, setReady] = useState(false);

  async function play() {
    setReady(false);
    for (let i = 0; i < syllables.length; i += 1) {
      setLit(i);
      await speak(syllables[i], 0.7);
      await wait(900); // time for the child to say it back
    }
    setLit(syllables.length);
    await speak(syllables.join(""), 0.85);
    setLit(-1);
    setReady(true);
  }

  useEffect(() => { void play(); }, [word]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <section className="spell-card" aria-label={`Silbenzauber: ${word}`}>
      <p className="spell-card__label">Silbenzauber</p>
      <div className="spell-card__syllables" lang="de">
        {syllables.map((s, i) => (
          <span key={i} className={`syl${lit === i || lit === syllables.length ? " syl--on" : ""}`}>{s}</span>
        ))}
      </div>
      <div className="spell-card__actions">
        <button className="btn btn--ghost" onClick={() => void play()} disabled={!ready}>Noch mal hören</button>
        <button className="btn btn--primary" onClick={onDone} disabled={!ready}>Nachgesprochen ✓</button>
      </div>
    </section>
  );
}
