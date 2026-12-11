import { useEffect, useRef, useState } from "react";

type ForestBackdropProps = {
  /** 0 asleep, 1 waking, 2 awake. Each step plays the wake clip once, then the loop of the new level. */
  level: 0 | 1 | 2;
};

const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Forest loop per level, with the wake transition on a second video above it (crossfade, no src swap on screen). */
export function ForestBackdrop({ level }: ForestBackdropProps) {
  const loop = useRef<HTMLVideoElement>(null);
  const wake = useRef<HTMLVideoElement>(null);
  const [loopLevel, setLoopLevel] = useState(level);
  const [waking, setWaking] = useState(false);

  useEffect(() => {
    if (level === loopLevel) return;
    const el = wake.current;
    if (!el || reducedMotion()) { setLoopLevel(level); return; }
    el.src = `/assets/scene/forest-wake-${level}.webm`;
    el.currentTime = 0;
    setWaking(true);
    void el.play().catch(() => undefined);
    el.onended = () => { setLoopLevel(level); setTimeout(() => setWaking(false), 200); };
  }, [level]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <img className="stage__forest" src={`/assets/scene/forest-${loopLevel}.jpg`} alt="" aria-hidden="true" draggable={false} />
      {!reducedMotion() && (
        <video ref={loop} key={loopLevel} className="stage__forest" src={`/assets/scene/forest-${loopLevel}-loop.webm`}
          poster={`/assets/scene/forest-${loopLevel}.jpg`} muted loop playsInline autoPlay aria-hidden="true" tabIndex={-1} />
      )}
      <video ref={wake} className={`stage__forest stage__forest--video${waking ? " stage__forest--on" : ""}`}
        muted playsInline preload="auto" aria-hidden="true" tabIndex={-1} />
    </>
  );
}
