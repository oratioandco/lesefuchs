// Typed client for the Lesefuchs backend (server/main.py). Vite proxies /api to :8000.

export type Op = "ok" | "sub" | "del" | "repeat";
export interface WordResult { i: number; ref: string; heard: string; op: Op; t: number | null; pause_before: number; conf: number }
export interface AnalyseResult {
  words: WordResult[]; tricky: string[]; quality: "ok" | "low"; wpm: number; accuracy: number;
  duration_s: number; pauses: number; asr_s: number; transcript: string;
}
export interface NextStep {
  _type: "spell" | "reread" | "freed"; word?: string; syllables?: string[];
  phrase_key: string; phrase_vars: Record<string, string>; phrase: string;
  source: "model" | "rules"; reason: string;
}
export interface Syllabled { w: string; syl: string[]; p?: string }
export interface Text { id: string; title: string; level: number; grade: string; sentences: { words: Syllabled[] }[] }

async function json<T>(r: Response): Promise<T> {
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json() as Promise<T>;
}

export const getText = (id: string) => fetch(`/api/texts/${id}`).then(json<Text>);

export const newSession = (text_id: string) =>
  fetch("/api/session", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ text_id }) })
    .then(json<{ session: string }>).then((r) => r.session);

/** Send a finished reading (any browser audio format; the server converts to 16 kHz WAV). */
export function analyse(
  audio: Blob, text_id: string, reading_no: number, session = "",
  lines?: { first: number; count: number },
) {
  const f = new FormData();
  f.append("audio", audio, "reading.webm");
  f.append("text_id", text_id);
  f.append("reading_no", String(reading_no));
  f.append("session", session);
  if (lines) {
    f.append("first_sentence", String(lines.first));
    f.append("n_sentences", String(lines.count));
  }
  return fetch("/api/analyse", { method: "POST", body: f }).then(json<AnalyseResult>);
}

export const nextStep = (session: string, reading_no: number, analyse_result: AnalyseResult) =>
  fetch("/api/next-step", {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ session, reading_no, analyse_result }),
  }).then(json<NextStep>);

/** Piper voice. Returns an <audio>-ready URL; rate < 1 = slower (e.g. 0.8 for syllables). */
export const ttsUrl = (text: string, rate = 1) => `/api/tts?text=${encodeURIComponent(text)}&rate=${rate}`;

export function speak(text: string, rate = 1): Promise<void> {
  if (!text.trim()) return Promise.resolve();
  return new Promise((resolve) => {
    const a = new Audio(ttsUrl(text, rate));
    a.onended = () => resolve();
    a.onerror = () => resolve();
    void a.play();
  });
}

export const adult = (session: string) =>
  fetch(`/api/adult/${session}`).then(json<{ wpm_by_reading: number[]; accuracy: number | null; practice_words: string[]; pauses: number }>);
