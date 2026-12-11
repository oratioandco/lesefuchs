import { normWord, type Sentence } from "../lib/content";
import { Word } from "./Word";

type ReadingCardProps = {
  title: string;
  lines: Sentence[];
  /** Words (any spelling) that glow gold after the check. */
  tricky?: string[];
  /** "Leicht lesen": Andika, wider letter and word spacing, taller lines (text only, layout unchanged). */
  easy?: boolean;
  /** Shows the "Aa" toggle when given. */
  onToggleEasy?: () => void;
};

export function ReadingCard({ title, lines, tricky = [], easy = false, onToggleEasy }: ReadingCardProps) {
  const gold = new Set(tricky.map(normWord));
  return (
    <section className={easy ? "reading-card read-easy" : "reading-card"} aria-labelledby="reading-title">
      {onToggleEasy && (
        <button
          type="button"
          className="type-toggle"
          aria-pressed={easy}
          aria-label="Leicht lesen"
          title={easy ? "Leicht lesen: an" : "Leicht lesen: aus"}
          onClick={onToggleEasy}
        >
          Aa
        </button>
      )}
      <h1 className="reading-card__title" id="reading-title">
        {title}
      </h1>
      <div className="read reading-card__text" lang="de">
        {lines.map((line, lineIndex) => (
          <p className="reading-card__line" key={lineIndex}>
            {line.words.map((word, wordIndex) => (
              <span key={`${word.w}-${wordIndex}`}>
                <Word word={word} tricky={gold.has(normWord(word.w))} />
                {wordIndex < line.words.length - 1 ? " " : null}
              </span>
            ))}
          </p>
        ))}
      </div>
    </section>
  );
}
