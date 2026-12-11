import type { Word as WordData } from "../lib/content";

type WordProps = {
  word: WordData;
  /** Gold marking (the only marking colour for the child), set after a line was checked. */
  tricky?: boolean;
};

/** A single word of the reading text. The text itself never moves or animates. */
export function Word({ word, tricky = false }: WordProps) {
  return (
    <span className={tricky ? "word tricky" : "word"}>
      {word.pre}
      {word.w}
      {word.p}
    </span>
  );
}
