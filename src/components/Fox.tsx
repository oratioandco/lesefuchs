import { useEffect, useRef, useState } from "react";

export type FoxState = "read" | "handover" | "listen" | "cheer" | "freed";

const still = (s: FoxState) => `/assets/characters/fox-${s}.png`;
const clip = (s: FoxState) => `/assets/characters/fox-${s}.webm`;
const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Preload the stills so a crossfade never waits.
(["read", "handover", "listen", "cheer", "freed"] as FoxState[]).forEach((s) => {
  const image = new Image();
  image.src = still(s);
});

type FoxProps = { state: FoxState };

/**
 * Animated felt fox: two stacked alpha-video loops, crossfaded when the state changes
 * (never swap src on the visible video, it flashes). Reduced motion: the stills only.
 */
export function Fox({ state }: FoxProps) {
  const [layers, setLayers] = useState<{ a: FoxState; b: FoxState }>({ a: state, b: state });
  const [active, setActive] = useState<"a" | "b">("a");
  const shown = useRef(state);
  const refs = { a: useRef<HTMLVideoElement>(null), b: useRef<HTMLVideoElement>(null) };
  const motion = !reducedMotion();

  useEffect(() => {
    if (shown.current === state) return;
    shown.current = state;
    const next = active === "a" ? "b" : "a";
    setLayers((cur) => ({ ...cur, [next]: state }));
    const el = refs[next].current;
    if (!el || !motion) { setActive(next); return; }
    const show = () => { void el.play().catch(() => undefined); setActive(next); el.removeEventListener("canplay", show); };
    el.addEventListener("canplay", show);
    el.load();
  }, [state]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <figure className="fox" aria-label="Der Fuchs">
      {(["a", "b"] as const).map((k) =>
        motion ? (
          <video
            key={k}
            ref={refs[k]}
            className={`fox__layer${active === k ? " fox__layer--active" : ""}`}
            src={clip(layers[k])}
            poster={still(layers[k])}
            muted
            loop
            playsInline
            autoPlay
            aria-hidden={active !== k}
          />
        ) : (
          <img key={k} className={`fox__layer${active === k ? " fox__layer--active" : ""}`} src={still(layers[k])} alt="" draggable={false} />
        ),
      )}
    </figure>
  );
}
