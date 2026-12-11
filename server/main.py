"""Starter template (prepared before the event, no features): an empty FastAPI app.

Run: npm run server   (or: cd server && uvicorn main:app --reload --port 8000)
The Vite dev server proxies /api/* here. Lemonade: http://localhost:13305/api/v1
"""
from fastapi import FastAPI

app = FastAPI(title="Lesefuchs")


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}
