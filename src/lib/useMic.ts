import { useCallback, useEffect, useRef, useState } from "react";

export type MicState = "idle" | "requesting" | "recording" | "denied" | "error";

/** Last chunk of the recording is flushed on stop; the blob is only ever sent to the local backend. */
function stopRecorder(rec: MediaRecorder | null, chunks: Blob[]): Promise<Blob> {
  return new Promise((resolve) => {
    if (!rec || rec.state === "inactive") return resolve(new Blob(chunks));
    rec.onstop = () => resolve(new Blob(chunks, { type: rec.mimeType || "audio/webm" }));
    rec.stop();
  });
}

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
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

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

  /** Stops listening and resolves with the recording (empty blob if nothing was recorded). */
  const stop = useCallback(async (): Promise<Blob> => {
    const blob = await stopRecorder(recorderRef.current, chunksRef.current);
    recorderRef.current = null;
    chunksRef.current = [];
    release();
    setLevel(0);
    setState("idle");
    return blob;
  }, [release]);

  const start = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setState("error");
      return;
    }

    setState("requesting");

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        // raw audio: browser noise suppression smears consonants and hurts Whisper on children's speech
        audio: { channelCount: 1, echoCancellation: false, noiseSuppression: false, autoGainControl: false },
      });
      streamRef.current = stream;

      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data.size) chunksRef.current.push(e.data);
      };
      recorder.start();
      recorderRef.current = recorder;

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
