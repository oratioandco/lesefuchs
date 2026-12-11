import { useCallback, useEffect, useRef, useState } from "react";

export type MicState = "idle" | "requesting" | "recording" | "denied" | "error";

type AudioContextCtor = typeof AudioContext;

/**
 * Local microphone listening. Audio never leaves the browser: the stream is only
 * analysed for the volume ring and is released as soon as the mic is stopped.
 */
export function useMic() {
  const [state, setState] = useState<MicState>("idle");
  const [level, setLevel] = useState(0);

  const streamRef = useRef<MediaStream | null>(null);
  const contextRef = useRef<AudioContext | null>(null);
  const frameRef = useRef<number | null>(null);

  const release = useCallback(() => {
    if (frameRef.current !== null) {
      cancelAnimationFrame(frameRef.current);
      frameRef.current = null;
    }
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    const context = contextRef.current;
    contextRef.current = null;
    if (context && context.state !== "closed") {
      void context.close().catch(() => undefined);
    }
  }, []);

  const stop = useCallback(() => {
    release();
    setLevel(0);
    setState("idle");
  }, [release]);

  const start = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setState("error");
      return;
    }

    setState("requesting");

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true },
      });
      streamRef.current = stream;

      const AudioCtx: AudioContextCtor =
        window.AudioContext ??
        (window as unknown as { webkitAudioContext: AudioContextCtor }).webkitAudioContext;
      const context = new AudioCtx();
      contextRef.current = context;
      await context.resume().catch(() => undefined);

      const analyser = context.createAnalyser();
      analyser.fftSize = 1024;
      analyser.smoothingTimeConstant = 0.6;
      context.createMediaStreamSource(stream).connect(analyser);

      const buffer = new Uint8Array(analyser.fftSize);
      let smoothed = 0;

      const tick = () => {
        analyser.getByteTimeDomainData(buffer);
        let sum = 0;
        for (let i = 0; i < buffer.length; i += 1) {
          const value = (buffer[i] - 128) / 128;
          sum += value * value;
        }
        const rms = Math.sqrt(sum / buffer.length);
        const target = Math.min(1, rms * 6);
        smoothed = smoothed * 0.72 + target * 0.28;
        setLevel(smoothed);
        frameRef.current = requestAnimationFrame(tick);
      };

      setState("recording");
      tick();
    } catch (error) {
      release();
      setLevel(0);
      const name = error instanceof DOMException ? error.name : "";
      setState(name === "NotAllowedError" || name === "SecurityError" ? "denied" : "error");
    }
  }, [release]);

  useEffect(() => release, [release]);

  return { state, level, start, stop };
}
