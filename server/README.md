# Backend

```
cd server
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt piper-tts
# Piper voice (not in git, 63 MB): de_DE-thorsten-medium.onnx + .onnx.json into server/voices/
#   https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE/thorsten/medium
cd .. && npm run server        # http://localhost:8000/api/health
```

Needs Lemonade on :13305 with Whisper-Large-v3-Turbo and Qwen3-VL-4B-Instruct-GGUF, and `ffmpeg` on PATH (browser audio is converted to 16 kHz WAV).

Quick test: `curl -F audio=@test.wav -F text_id=uhu-im-nebel localhost:8000/api/analyse`
Use adult test audio only, never a child's recording.
