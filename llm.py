"""Thin LLM wrapper with two providers: Cohere (preferred for the demo) and OpenAI.

Provider selection: LLM_PROVIDER=cohere|openai, else COHERE_API_KEY → cohere, else OPENAI_API_KEY → openai.
With no key (or MATCHING_AGENT_OFFLINE=1) every caller falls back to the deterministic offline path.
"""
from __future__ import annotations

import json
import os
import re


def _provider() -> str | None:
    if os.getenv("MATCHING_AGENT_OFFLINE", "") in ("1", "true"):
        return None
    want = os.getenv("LLM_PROVIDER", "").lower()
    if want == "cohere" and os.getenv("COHERE_API_KEY"):
        return "cohere"
    if want == "openai" and os.getenv("OPENAI_API_KEY"):
        return "openai"
    if not want:
        if os.getenv("COHERE_API_KEY"):
            return "cohere"
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
    return None


def cohere_client():
    import cohere

    return cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])


class LLM:
    def __init__(self) -> None:
        self._client = None
        self._client_for = None

    @property
    def provider(self) -> str | None:
        return _provider()

    @property
    def available(self) -> bool:
        return self.provider is not None

    @property
    def model(self) -> str:
        return os.getenv("COHERE_MODEL", "command-a-03-2025") if self.provider == "cohere" else os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    @property
    def label(self) -> str:
        return f"LLM-assisted ({self.provider}: {self.model})" if self.available else "offline / deterministic"

    def _cli(self):
        if self._client is None or self._client_for != self.provider:
            if self.provider == "cohere":
                self._client = cohere_client()
            else:
                from openai import OpenAI

                self._client = OpenAI()
            self._client_for = self.provider
        return self._client

    def _chat(self, system: str, user: str, temperature: float, json_mode: bool) -> str:
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        if self.provider == "cohere":
            kw = {"response_format": {"type": "json_object"}} if json_mode else {}
            r = self._cli().chat(model=self.model, messages=msgs, temperature=temperature, **kw)
            return "".join(getattr(b, "text", "") or "" for b in r.message.content)
        kw = {"response_format": {"type": "json_object"}} if json_mode else {}
        r = self._cli().chat.completions.create(model=self.model, messages=msgs, temperature=temperature, **kw)
        return r.choices[0].message.content

    def json(self, system: str, user: str, temperature: float = 0.0) -> dict | None:
        """Parsed JSON object, or None (caller must fall back) on any failure."""
        if not self.available:
            return None
        try:
            raw = self._chat(system + "\nRespond with a single JSON object only, no prose.", user, temperature, True)
            raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
            return json.loads(raw)
        except Exception:
            return None

    def text(self, system: str, user: str, temperature: float = 0.2) -> str | None:
        if not self.available:
            return None
        try:
            return self._chat(system, user, temperature, False)
        except Exception:
            return None


llm = LLM()
