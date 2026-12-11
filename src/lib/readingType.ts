import { useEffect, useState } from "react";

/** Reading typography: the default (Atkinson Hyperlegible Next) or "Leicht lesen" (Andika, wider spacing).
 *  See docs/research/reading-fonts.md. Stored per device in localStorage, nothing leaves the device. */
export type ReadingType = "standard" | "easy";

const KEY = "lesefuchs.readingType";

function load(): ReadingType {
  try {
    return localStorage.getItem(KEY) === "easy" ? "easy" : "standard";
  } catch {
    return "standard"; // storage blocked: fall back to the default
  }
}

export function useReadingType(): [ReadingType, () => void] {
  const [type, setType] = useState<ReadingType>(load);
  useEffect(() => {
    try {
      localStorage.setItem(KEY, type);
    } catch {
      /* storage blocked: the choice lasts for this session only */
    }
  }, [type]);
  const toggle = () => setType((t) => (t === "easy" ? "standard" : "easy"));
  return [type, toggle];
}
