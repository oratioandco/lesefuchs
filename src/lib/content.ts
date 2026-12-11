import textsFile from "../../assets/content/texts.json";
import phrasesFile from "../../assets/content/phrases.json";

export type Word = {
  w: string;
  syl: string[];
  p?: string;
  pre?: string;
};

export type Sentence = {
  words: Word[];
};

export type ReadingText = {
  id: string;
  title: string;
  level: number;
  grade: string;
  word_count: number;
  plain: string;
  sentences: Sentence[];
};

type TextsData = { texts: ReadingText[] };
type PhrasesData = { child: Record<string, string[]> };

const texts = textsFile as unknown as TextsData;
const phrases = phrasesFile as unknown as PhrasesData;

/** Demo text: the whole Uhu page (choose another with ?text=<id>). 0 = all sentences. */
export const DEMO_TEXT_ID = new URLSearchParams(window.location.search).get("text") || "uhu-im-nebel";
export const DEMO_LINE_COUNT = 0;

export function getText(id: string): ReadingText {
  const text = texts.texts.find((candidate) => candidate.id === id);
  if (!text) throw new Error(`Unknown reading text: ${id}`);
  return text;
}

export function getDemoText(): ReadingText {
  return getText(DEMO_TEXT_ID);
}

export function getDemoLines(): Sentence[] {
  const all = getDemoText().sentences;
  return DEMO_LINE_COUNT > 0 ? all.slice(0, DEMO_LINE_COUNT) : all;
}

/** Fill {word} placeholders in a child phrase from phrases.json. */
export function phrase(key: string, vars: Record<string, string> = {}): string {
  const variants = phrases.child[key];
  if (!variants || variants.length === 0) return "";
  const v = variants[Math.floor(Math.random() * variants.length)];
  return v.replace(/\{(\w+)\}/g, (_, name: string) => vars[name] ?? "");
}

/** Same normalisation as the backend (server/align.py norm): lower case, letters only. */
export function normWord(w: string): string {
  return w.toLowerCase().replace(/[^\wäöüß]/g, "");
}
