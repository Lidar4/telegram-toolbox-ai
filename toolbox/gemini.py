from __future__ import annotations

import httpx
from .config import settings


async def ask_gemini(prompt: str) -> str:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt[:12000]}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200},
    }
    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.post(url, headers={"x-goog-api-key": settings.gemini_api_key}, json=payload)
        response.raise_for_status()
        data = response.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    answer = "\n".join(part.get("text", "") for part in parts if part.get("text"))
    return answer.strip() or "Gemini returned no text."
