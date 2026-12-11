import { useEffect, useRef, useState } from "react";

type ForestBackdropProps = {
  /** True while the child is reading (mic on). */
  reading: boolean;
};

const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Forest still, with the wake clip (forest-wake-2) fading in over it while the child reads.
 * The clip is muted (nothing may play while the mic records), plays once from the start and
 * holds its last frame. Reduced motion: the still only.
 */
export function ForestBackdrop({ reading }: ForestBackdropProps) {
  const video = useRef<HTMLVideoElement>(null);
  const [shown, setShown] = useState(false);

  useEffect(() => {
    if (!reading || reducedMotion()) return;
    const el = video.current;
    if (!el) return;
    el.currentTime = 0;
    setShown(true);
    void el.play().catch(() => undefined);
  }, [reading]);

  return (
    <>
      <img
        className="stage__forest"
        src="/assets/scene/forest-0.jpg"
        alt=""
        aria-hidden="true"
        draggable={false}
      />
      <video
        ref={video}
        className={`stage__forest stage__forest--video${shown ? " stage__forest--on" : ""}`}
        muted
        playsInline
        preload="auto"
        aria-hidden="true"
        tabIndex={-1}
      >
        <source src="/assets/scene/forest-wake-2.webm" type="video/webm" />
        <source src="/assets/scene/forest-wake-2.mp4" type="video/mp4" />
      </video>
    </>
  );
}
