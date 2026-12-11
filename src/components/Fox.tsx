import { useEffect, useRef, useState } from "react";

export type FoxState = "read" | "handover" | "listen" | "cheer" | "freed";

const FOX_SRC: Record<FoxState, string> = {
  read: "/assets/characters/fox-read.png",
  handover: "/assets/characters/fox-handover.png",
  listen: "/assets/characters/fox-listen.png",
  cheer: "/assets/characters/fox-cheer.png",
  freed: "/assets/characters/fox-freed.png",
};

// Preload all states so a crossfade never waits on a network request.
Object.values(FOX_SRC).forEach((src) => {
  const image = new Image();
  image.src = src;
});

type FoxProps = {
  state: FoxState;
};

/** Two stacked stills, crossfaded in 200 ms when the fox changes state. */
export function Fox({ state }: FoxProps) {
  const src = FOX_SRC[state];
  const [layers, setLayers] = useState<{ a: string; b: string }>({ a: src, b: src });
  const [active, setActive] = useState<"a" | "b">("a");
  const shown = useRef(src);

  useEffect(() => {
    if (shown.current === src) return;
    shown.current = src;
    if (active === "a") {
      setLayers((current) => ({ ...current, b: src }));
      setActive("b");
    } else {
      setLayers((current) => ({ ...current, a: src }));
      setActive("a");
    }
  }, [src, active]);

  return (
    <figure className="fox" aria-label="Der Fuchs hört zu">
      <img
        className={`fox__layer${active === "a" ? " fox__layer--active" : ""}`}
        src={layers.a}
        alt={active === "a" ? "Der Fuchs" : ""}
        draggable={false}
      />
      <img
        className={`fox__layer${active === "b" ? " fox__layer--active" : ""}`}
        src={layers.b}
        alt={active === "b" ? "Der Fuchs" : ""}
        draggable={false}
      />
    </figure>
  );
}
