import type { Sentence } from "../lib/content";
import { Word } from "./Word";

type ReadingCardProps = {
  title: string;
  lines: Sentence[];
};

export function ReadingCard({ title, lines }: ReadingCardProps) {
  return (
    <section className="reading-card" aria-labelledby="reading-title">
      <h1 className="reading-card__title" id="reading-title">
        {title}
      </h1>
      <div className="read reading-card__text" lang="de">
        {lines.map((line, lineIndex) => (
          <p className="reading-card__line" key={lineIndex}>
            {line.words.map((word, wordIndex) => (
              <span key={`${word.w}-${wordIndex}`}>
                <Word word={word} />
                {wordIndex < line.words.length - 1 ? " " : null}
              </span>
            ))}
          </p>
        ))}
      </div>
    </section>
  );
}
