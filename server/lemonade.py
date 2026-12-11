"""Thin client for the local Lemonade server (OpenAI-compatible)."""
from __future__ import annotations

import json
import os

import httpx

BASE = os.environ.get("LEMONADE_URL", "http://localhost:13305/api/v1")
ASR_MODEL = os.environ.get("ASR_MODEL", "Whisper-Large-v3-Turbo")
LLM_MODEL = os.environ.get("LLM_MODEL", "Qwen3-VL-4B-Instruct-GGUF")
# Never pass the page text as prompt: Whisper then copies it and hides the child's errors.
ASR_PROMPT = "Ähm, also, der, die, das Kind liest... liest langsam vor, mit Fehlern und Wiederholungen, wie gesprochen."


def alive() -> bool:
    try:
        return httpx.get(f"{BASE}/health", timeout=2).status_code == 200
    except httpx.HTTPError:
        return False


def transcribe(wav: bytes) -> dict:
    r = httpx.post(
        f"{BASE}/audio/transcriptions",
        files={"file": ("reading.wav", wav, "audio/wav")},
        data={"model": ASR_MODEL, "language": "de", "response_format": "verbose_json",
              "timestamp_granularities[]": "word", "prompt": ASR_PROMPT},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()


def chat_json(system: str, user: str, schema: dict, timeout: float = 20) -> dict:
    r = httpx.post(
        f"{BASE}/chat/completions",
        json={
            "model": LLM_MODEL,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.2,
            "max_tokens": 200,
            "response_format": {"type": "json_schema", "json_schema": {"name": "step", "schema": schema}},
        },
        timeout=timeout,
    )
    r.raise_for_status()
    txt = r.json()["choices"][0]["message"]["content"].strip()
    if txt.startswith("```"):
        txt = txt.strip("`").removeprefix("json").strip()
    return json.loads(txt)
