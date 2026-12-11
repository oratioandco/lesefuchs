import { useEffect, useRef } from "react";

/** Scrolling level bars of the live mic, so the reading is visible even without sound (video, muted screens). */
export function Waveform({ level, active }: { level: number; active: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const hist = useRef<number[]>([]);

  useEffect(() => { if (active) hist.current = []; }, [active]);

  useEffect(() => {
    if (!active) return;
    hist.current.push(level);
    if (hist.current.length > 200) hist.current.shift();
    const c = canvas.current; const g = c?.getContext("2d");
    if (!c || !g) return;
    g.clearRect(0, 0, c.width, c.height);
    const bw = c.width / 200, mid = c.height / 2;
    g.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--moss").trim() || "#5d7a4a";
    hist.current.forEach((v, i) => {
      const h = Math.max(3, Math.min(1, v * 1.6) * (c.height - 6));
      g.fillRect(i * bw, mid - h / 2, bw * 0.65, h);
    });
  }, [level, active]);

  return <canvas ref={canvas} className={`waveform${active ? " waveform--on" : ""}`} width={1000} height={110} aria-hidden="true" />;
}
