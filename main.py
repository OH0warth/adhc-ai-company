from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any
import hashlib, json, os
from .config import settings

@dataclass
class LLMResult:
    text: str
    raw: Dict[str, Any]

def _simulated_response(prompt: str) -> LLMResult:
    # Deterministic pseudo-output (stable for same prompt)
    h = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:10]
    text = (
        f"[SIMULATION MODE]\n"
        f"hash={h}\n"
        f"summary: Generated a structured plan based on the prompt.\n"
        f"recommendation: proceed with small MVP + validate demand.\n"
    )
    return LLMResult(text=text, raw={"mode": "simulation", "hash": h})

def complete(prompt: str, system: Optional[str] = None) -> LLMResult:
    provider = (settings.llm_provider or "simulation").lower().strip()
    if provider == "openai":
        # Avoid adding an OpenAI SDK dependency; use HTTP call if key is set.
        # If key missing, fall back to simulation.
        if not settings.openai_api_key:
            return _simulated_response(prompt)

        import httpx
        headers = {"Authorization": f"Bearer {settings.openai_api_key}", "Content-Type": "application/json"}
        # NOTE: This uses the Chat Completions compatible endpoint style via /v1/chat/completions.
        # You may need to adjust for your provider / gateway.
        payload = {
            "model": settings.openai_model,
            "messages": ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}],
            "temperature": 0.4,
        }
        try:
            r = httpx.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60)
            r.raise_for_status()
            data = r.json()
            text = data["choices"][0]["message"]["content"]
            return LLMResult(text=text, raw=data)
        except Exception as e:
            return LLMResult(text=f"[OPENAI ERROR] {e}", raw={"error": str(e)})
    else:
        return _simulated_response(prompt)
