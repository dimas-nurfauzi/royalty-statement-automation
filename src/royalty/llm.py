"""A small client for a local LLM (Ollama), returning JSON that fits a schema.

The model only ever answers in the shape we give it (Ollama's ``format``
takes a JSON schema), and the caller still checks the answer: a model that
returns something outside the allowed choices is ignored, never trusted.

Configured by environment:

- ``LLM_PROVIDER``: ``none`` (default: rules only, as before B4) or ``ollama``;
- ``OLLAMA_URL``: default ``http://localhost:11434``;
- ``OLLAMA_MODEL``: default ``qwen2.5:7b``.

Standard library only (``urllib``), so the service has no new dependency.
"""

import http.client
import json
import os
import time
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol


class LlmError(Exception):
    """The model couldn't be reached or didn't return the JSON we asked for."""


class Llm(Protocol):
    name: str

    def ask(self, system: str, user: str, schema: dict) -> dict: ...


@dataclass
class Stats:
    """How many calls and how long they took, for the evaluation."""

    calls: int = 0
    failures: int = 0
    seconds: list[float] = field(default_factory=list)


@dataclass
class Ollama:
    model: str = "qwen2.5:7b"
    url: str = "http://localhost:11434"
    timeout: float = 60.0
    stats: Stats = field(default_factory=Stats)

    @property
    def name(self) -> str:
        return f"ollama/{self.model}"

    def ask(self, system: str, user: str, schema: dict) -> dict:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "format": schema,
            "stream": False,
            # Same question, same answer: no sampling, fixed seed.
            "options": {"temperature": 0, "seed": 0, "num_ctx": 4096},
        }
        req = urllib.request.Request(
            self.url.rstrip("/") + "/api/chat",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.stats.calls += 1
        start = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                reply = json.load(resp)
            answer = json.loads(reply["message"]["content"])
        # OSError covers refused, reset and timed-out connections (URLError is one);
        # HTTPException a server that hangs up mid-answer.
        except (OSError, http.client.HTTPException, KeyError, ValueError) as e:
            self.stats.failures += 1
            raise LlmError(f"{self.name}: {e}") from e
        finally:
            self.stats.seconds.append(time.monotonic() - start)
        if not isinstance(answer, dict):
            self.stats.failures += 1
            raise LlmError(f"{self.name}: answer is not a JSON object")
        return answer


def from_env() -> Llm | None:
    """The configured LLM, or None for rules only."""
    provider = os.environ.get("LLM_PROVIDER", "none").strip().lower()
    if provider in ("", "none"):
        return None
    if provider == "ollama":
        return Ollama(
            model=os.environ.get("OLLAMA_MODEL", "qwen2.5:7b"),
            url=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
        )
    raise ValueError(f"unknown LLM_PROVIDER: {provider!r} (use 'none' or 'ollama')")
