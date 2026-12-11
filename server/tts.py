"""Offline German TTS with Piper (de_DE-thorsten-medium, CC0). Cached in memory."""
from __future__ import annotations

import io
import wave
from functools import lru_cache
from pathlib import Path

VOICE = Path(__file__).resolve().parent / "voices" / "de_DE-thorsten-medium.onnx"
_voice = None


def _load():
    global _voice
    if _voice is None:
        from piper import PiperVoice
        _voice = PiperVoice.load(str(VOICE))
    return _voice


@lru_cache(maxsize=256)
def synth(text: str, rate: float = 1.0) -> bytes:
    from piper import SynthesisConfig
    v = _load()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=1.0 / max(0.5, rate)))
    return buf.getvalue()
