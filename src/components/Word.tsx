import type { Word as WordData } from "../lib/content";

type WordProps = {
  word: WordData;
};

/** A single word of the reading text. The text itself never moves or animates. */
export function Word({ word }: WordProps) {
  return (
    <span className="word">
      {word.pre}
      {word.w}
      {word.p}
    </span>
  );
}
