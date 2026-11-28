"""Sprachmodell-Erzeuger. Alle Anbieter nutzen propose().

Tests übergeben einen Transport. Die echten Netzanbieter werden nur benutzt,
wenn kein Transport gesetzt ist, und der Smoke-Test ist der einzige dafür
vorgesehene Einstieg.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from ki_hormone.generators import Point, SearchState
from ki_hormone.limits import (
    GEMINI_PLACEHOLDERS,
    GROQ_TABLE,
    Clock,
    ProviderLimits,
    SystemClock,
    UsageLedger,
)

GEMINI_MODEL = "gemini-3.1-flash-lite"
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
GROQ_MODEL = "openai/gpt-oss-20b"
GROQ_BASE = "https://api.groq.com/openai/v1"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_BASE = "http://127.0.0.1:11434"
DEFAULT_TEMPERATURE = 0.7
MAX_OUTPUT_TOKENS = 256
TRANSIENT_STATUSES = frozenset({500, 502, 503, 504})
MAX_TRANSIENT_RETRIES = 3
HORMONE_WORDS = ("Dopamin", "Noradrenalin", "Serotonin", "Acetylcholin", "Cortisol")


class MissingApiKey(RuntimeError):
    def __init__(self, variable: str) -> None:
        self.variable = variable
        super().__init__(f"{variable} is not set")


class LlmFailure(RuntimeError):
    """Ein Schritt ohne Kandidat. fatal beendet den Lauf."""

    def __init__(self, action: dict[str, Any], fatal: str | None = None) -> None:
        self.action = action
        self.fatal = fatal
        super().__init__(fatal or action.get("outcome", "error"))


@dataclass
class HttpResult:
    status: int
    headers: dict[str, str]
    body: Any


class Transport:
    def post(self, url: str, headers: dict[str, str], payload: dict[str, Any]) -> HttpResult:
        raise NotImplementedError


class UrllibTransport(Transport):
    """Echter HTTP-Transport. Tests verwenden ihn nicht."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    def post(self, url: str, headers: dict[str, str], payload: dict[str, Any]) -> HttpResult:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
                parsed = json.loads(raw.decode("utf-8")) if raw else {}
                return HttpResult(response.status, dict(response.headers), parsed)
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                parsed = json.loads(raw.decode("utf-8")) if raw else {}
            except json.JSONDecodeError:
                parsed = {"error": "unreadable"}
            return HttpResult(exc.code, dict(exc.headers), parsed)
        except urllib.error.URLError as exc:
            raise ConnectionError("provider unreachable") from exc


@dataclass
class ScriptedTransport(Transport):
    results: list[HttpResult | Exception]
    calls: list[dict[str, Any]] = field(default_factory=list)

    def post(self, url: str, headers: dict[str, str], payload: dict[str, Any]) -> HttpResult:
        self.calls.append({"url": url, "headers": dict(headers), "payload": payload})
        if not self.results:
            raise ConnectionError("provider unreachable")
        item = self.results.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def _header(headers: dict[str, str], name: str) -> str | None:
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


def _retry_after(headers: dict[str, str]) -> float | None:
    raw = _header(headers, "retry-after")
    if raw is None:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def _resolved_model(provider: str, explicit: str | None) -> str:
    if explicit:
        return explicit
    if provider == "groq":
        return _env_model("GROQ_MODEL", GROQ_MODEL)
    if provider == "ollama":
        return OLLAMA_MODEL
    return _env_model("GEMINI_MODEL", GEMINI_MODEL)


def _env_model(name: str, default: str) -> str:
    chosen = os.environ.get(name, "").strip()
    return chosen or default


def http_error_detail(status: int, body: Any, secret: str) -> str:
    """HTTP-Status plus error.status und error.message. Nie Header, nie den Schlüssel."""
    code = ""
    message = ""
    if isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, dict):
            raw_status = error.get("status")
            raw_message = error.get("message")
            if isinstance(raw_status, str):
                code = raw_status.strip()
            if isinstance(raw_message, str):
                message = raw_message.strip()
        elif isinstance(error, str):
            message = error.strip()
    if code and message:
        text = f"{status} {code}: {message}"
    elif message:
        text = f"{status}: {message}"
    elif code:
        text = f"{status} {code}"
    else:
        text = str(status)
    if secret:
        text = text.replace(secret, "")
    return " ".join(text.split())[:500]


def count_prompt_tokens(text: str) -> int:
    """Wörter, getrennt an Leerzeichen. Das ist kein Anbieter-Tokenizer."""
    return len(text.split())


def reservation_tokens(prompt: str) -> int:
    return count_prompt_tokens(prompt) + MAX_OUTPUT_TOKENS


def reservation_for(n: int) -> int:
    return reservation_tokens(_prompt(n))


def _prompt(
    n: int,
    best: list[Point] | None = None,
    best_radius: float | None = None,
    restart_centers: list[list[float]] | None = None,
) -> str:
    text = (
        f"Return JSON only, with exactly {n} centers in the unit square. "
        'Shape: {"centers": [[x, y], ...]}. '
        "Every coordinate is a finite number from 0 to 1. No prose."
    )
    if restart_centers is not None:
        encoded = json.dumps(restart_centers, separators=(",", ":"))
        return text + f" Ignore any previous packing. Start from this random layout and propose a fresh packing: {encoded}."
    if best is not None:
        encoded = json.dumps([[x, y] for x, y in best], separators=(",", ":"))
        radius = "unknown" if best_radius is None else f"{best_radius:.6f}"
        return text + f" Current best radius {radius}. Current centers: {encoded}. Propose a new packing."
    return text


def _extract_centers(text: str, n: int) -> list[Point]:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no json")
    payload = json.loads(text[start : end + 1])
    raw = payload["centers"] if isinstance(payload, dict) else payload
    if len(raw) != n:
        raise ValueError("count")
    centers: list[Point] = []
    for point in raw:
        x, y = float(point[0]), float(point[1])
        if x != x or y != y:  # NaN
            raise ValueError("nan")
        centers.append((x, y))
    return centers


def _gemini_text(body: dict[str, Any]) -> str:
    candidates = body.get("candidates") or []
    if not candidates:
        raise ValueError("no candidates")
    parts = ((candidates[0].get("content") or {}).get("parts")) or []
    texts = [part.get("text", "") for part in parts if isinstance(part, dict)]
    if not any(texts):
        raise ValueError("no text")
    return "\n".join(texts)


def _usage_gemini(body: dict[str, Any]) -> dict[str, int]:
    usage = body.get("usageMetadata")
    if not isinstance(usage, dict) or "totalTokenCount" not in usage:
        raise ValueError("missing usage")
    counted = {
        "totalTokenCount": int(usage["totalTokenCount"]),
        "promptTokenCount": int(usage.get("promptTokenCount", 0)),
        "candidatesTokenCount": int(usage.get("candidatesTokenCount", 0)),
    }
    if "thoughtsTokenCount" in usage:
        counted["thoughtsTokenCount"] = int(usage["thoughtsTokenCount"])
    return counted


def _public_action(action: dict[str, Any]) -> dict[str, Any]:
    hidden = {"api_key", "authorization", "x-goog-api-key"}
    cleaned = {key: value for key, value in action.items() if key.lower() not in hidden}
    for word in HORMONE_WORDS:
        if word in cleaned:
            del cleaned[word]
    return cleaned


class LlmGenerator:
    """Ein propose() für Gemini, Groq, Ollama und die aufgezeichnete Fake-Antwort."""

    def __init__(
        self,
        provider: str,
        *,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
        limits: ProviderLimits | None = None,
        temperature: float = DEFAULT_TEMPERATURE,
        transport: Transport | None = None,
        clock: Clock | None = None,
    ) -> None:
        if provider not in {"gemini", "groq", "ollama", "fake"}:
            raise KeyError(provider)
        self.provider = provider
        self.name = provider
        self.temperature = temperature
        self.transport = transport if transport is not None else UrllibTransport()
        self.clock = clock if clock is not None else SystemClock()
        self.last_action: dict[str, Any] | None = None
        self.payer = None
        self._configure(model, base_url, api_key, limits)
        self.ledger = UsageLedger(self.limits, self.clock)

    def _configure(
        self,
        model: str | None,
        base_url: str | None,
        api_key: str | None,
        limits: ProviderLimits | None,
    ) -> None:
        if self.provider == "gemini":
            self.model = _resolved_model(self.provider, model)
            self.base_url = (base_url or GEMINI_BASE).rstrip("/")
            self.api_key = api_key if api_key is not None else os.environ.get("GEMINI_API_KEY", "")
            self.limits = limits or GEMINI_PLACEHOLDERS
            if not self.api_key:
                raise MissingApiKey("GEMINI_API_KEY")
        elif self.provider == "groq":
            self.model = _resolved_model(self.provider, model)
            self.base_url = (base_url or GROQ_BASE).rstrip("/")
            self.api_key = api_key if api_key is not None else os.environ.get("GROQ_API_KEY", "")
            self.limits = limits or GROQ_TABLE
            if not self.api_key:
                raise MissingApiKey("GROQ_API_KEY")
        elif self.provider == "ollama":
            self.model = _resolved_model(self.provider, model)
            if self.model != OLLAMA_MODEL:
                raise ValueError("ollama model must be llama3.2:3b")
            self.base_url = (base_url or OLLAMA_BASE).rstrip("/")
            self.api_key = ""
            self.limits = limits or ProviderLimits(60, 10_000, 10_000_000, False)
        else:
            self.model = _resolved_model("gemini", model)
            self.base_url = "http://fake.invalid"
            self.api_key = ""
            self.limits = limits or ProviderLimits(120, 100, 20_000, True)

    def propose(self, state: SearchState) -> list[Point]:
        restart_centers = None
        best = None
        best_radius = None
        if state.restart:
            restart_centers = [[state.rng.random(), state.rng.random()] for _ in range(state.n)]
        elif state.include_history and state.best_centers is not None:
            best = state.best_centers
            best_radius = state.best_radius
        prompt = _prompt(state.n, best, best_radius, restart_centers)
        for word in HORMONE_WORDS:
            if word in prompt:
                raise RuntimeError("prompt contains a hormone name")
        last_error = "unreadable"
        for attempt in range(2):
            reserved = reservation_tokens(prompt)
            if self.payer is not None and not self.payer.begin(reserved):
                self.last_action = self._action("error", detail="reservation")
                raise LlmFailure(self.last_action, fatal="agent_died")
            try:
                _body, usage = self._complete(prompt)
            except LlmFailure:
                if self.payer is not None:
                    self.payer.release(reserved)
                raise
            except Exception:
                self._settle(reserved, None)
                last_error = "unreadable"
                if attempt == 0:
                    continue
                self.last_action = self._action("error", detail="unreadable")
                raise LlmFailure(self.last_action) from None
            actual = usage.get("totalTokenCount")
            if isinstance(actual, bool) or not isinstance(actual, int):
                actual = None
            self._settle(reserved, actual)
            try:
                centers = _extract_centers(_body, state.n)
            except Exception:
                last_error = "unreadable"
                if attempt == 0:
                    continue
                self.last_action = self._action("error", detail="unreadable")
                raise LlmFailure(self.last_action) from None
            self.last_action = self._action("ok", usage)
            return centers
        self.last_action = self._action("error", detail=last_error)
        raise LlmFailure(self.last_action)

    def _settle(self, reserved: int, actual: int | None) -> None:
        if self.payer is not None:
            self.payer.settle(reserved, actual)

    def _complete(self, prompt: str) -> tuple[str, dict[str, int]]:
        if self.ledger.day_exhausted():
            action = self._action("error", detail="provider_daily_limit")
            self.last_action = action
            raise LlmFailure(action, fatal="provider_daily_limit")
        self.ledger.pace()
        short_retries = 0
        transient_retries = 0
        while True:
            self.ledger.mark_sent()
            try:
                result = self.transport.post(self._url(), self._headers(), self._payload(prompt))
            except ConnectionError:
                action = self._action("error", detail="unreachable")
                self.last_action = action
                raise LlmFailure(action, fatal="unreachable") from None
            if result.status == 429:
                wait = _retry_after(result.headers)
                if wait is not None and wait > 60:
                    action = self._action("error", detail="provider_daily_limit")
                    self.last_action = action
                    raise LlmFailure(action, fatal="provider_daily_limit")
                if short_retries >= 3:
                    action = self._action("error", detail="rate_limit")
                    self.last_action = action
                    raise LlmFailure(action, fatal="provider_daily_limit")
                delay = wait if wait is not None else min(60.0, float(2**short_retries))
                self.clock.sleep(delay + 0.01)
                short_retries += 1
                if self.ledger.day_exhausted():
                    action = self._action("error", detail="provider_daily_limit")
                    self.last_action = action
                    raise LlmFailure(action, fatal="provider_daily_limit")
                self.ledger.pace()
                continue
            if result.status in TRANSIENT_STATUSES:
                if transient_retries >= MAX_TRANSIENT_RETRIES:
                    self._raise_http(result)
                delay = min(60.0, float(2**transient_retries))
                self.clock.sleep(delay + 0.01)
                transient_retries += 1
                if self.ledger.day_exhausted():
                    action = self._action("error", detail="provider_daily_limit")
                    self.last_action = action
                    raise LlmFailure(action, fatal="provider_daily_limit")
                self.ledger.pace()
                continue
            if result.status >= 400:
                self._raise_http(result)
            text, usage = self._parse(result.body)
            self.ledger.add_tokens(usage["totalTokenCount"])
            return text, usage

    def _parse(self, body: Any) -> tuple[str, dict[str, int]]:
        if not isinstance(body, dict):
            raise ValueError("body")
        if self.provider in {"gemini", "fake"}:
            return _gemini_text(body), _usage_gemini(body)
        if self.provider == "groq":
            text = body["choices"][0]["message"]["content"]
            usage = body.get("usage") or {}
            if "prompt_tokens" not in usage or "completion_tokens" not in usage:
                raise ValueError("missing usage")
            prompt_tokens = int(usage["prompt_tokens"])
            completion_tokens = int(usage["completion_tokens"])
            return text, {
                "totalTokenCount": prompt_tokens + completion_tokens,
                "promptTokenCount": prompt_tokens,
                "candidatesTokenCount": completion_tokens,
            }
        text = body["message"]["content"]
        if "prompt_eval_count" not in body or "eval_count" not in body:
            raise ValueError("missing usage")
        prompt_tokens = int(body["prompt_eval_count"])
        completion = int(body["eval_count"])
        return text, {"totalTokenCount": prompt_tokens + completion, "promptTokenCount": prompt_tokens, "candidatesTokenCount": completion}

    def _raise_http(self, result: HttpResult) -> None:
        detail = http_error_detail(result.status, result.body, self.api_key)
        action = self._action("error", detail=detail)
        self.last_action = action
        raise LlmFailure(action, fatal="provider_error")

    def _action(self, outcome: str, usage: dict[str, int] | None = None, detail: str | None = None) -> dict[str, Any]:
        action: dict[str, Any] = {
            "provider": self.provider,
            "model": self.model,
            "outcome": outcome,
            "limits_are_placeholders": self.limits.limits_are_placeholders,
            "remaining_requests": self.ledger.remaining_requests,
            "remaining_tokens": self.ledger.remaining_tokens,
            "temperature": self.temperature,
        }
        action.update(self.limits.as_dict())
        if usage is not None:
            action.update(usage)
        if detail:
            if self.api_key:
                detail = detail.replace(self.api_key, "")
            action["detail"] = detail
        return _public_action(action)

    def _url(self) -> str:
        if self.provider in {"gemini", "fake"}:
            return f"{self.base_url}/models/{self.model}:generateContent"
        if self.provider == "groq":
            return f"{self.base_url}/chat/completions"
        return f"{self.base_url}/api/chat"

    def _headers(self) -> dict[str, str]:
        headers = {"content-type": "application/json"}
        if self.provider in {"gemini", "fake"} and self.api_key:
            headers["x-goog-api-key"] = self.api_key
        elif self.provider == "groq" and self.api_key:
            headers["authorization"] = f"Bearer {self.api_key}"
        return headers

    def _payload(self, prompt: str) -> dict[str, Any]:
        if self.provider in {"gemini", "fake"}:
            return {
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": self.temperature,
                    "maxOutputTokens": MAX_OUTPUT_TOKENS,
                },
            }
        if self.provider == "groq":
            return {
                "model": self.model,
                "temperature": self.temperature,
                "max_tokens": MAX_OUTPUT_TOKENS,
                "messages": [{"role": "user", "content": prompt}],
            }
        return {
            "model": self.model,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": self.temperature, "num_predict": MAX_OUTPUT_TOKENS},
        }

    def quote_tokens(self) -> int | None:
        """Reservierung des Standardprompts. Der Lauf bucht sie in propose ab."""
        return reservation_tokens(_prompt(5))


def recorded_centers(n: int, step: int) -> list[list[float]]:
    centers: list[list[float]] = []
    for index in range(n):
        column = index % 5
        row = index // 5
        x = min(0.9, 0.12 + 0.16 * column + 0.004 * (step % 5))
        y = min(0.88, 0.14 + 0.16 * row)
        centers.append([round(x, 4), round(y, 4)])
    return centers


def gemini_response(n: int, step: int, total_tokens: int = 120) -> HttpResult:
    text = json.dumps({"centers": recorded_centers(n, step)})
    return HttpResult(
        200,
        {},
        {
            "candidates": [{"content": {"parts": [{"text": text}]}}],
            "usageMetadata": {
                "promptTokenCount": total_tokens - 40,
                "candidatesTokenCount": 40,
                "totalTokenCount": total_tokens,
            },
        },
    )


class FakeGeminiTransport(Transport):
    """Aufgezeichnete Gemini-Antworten. Es gibt keinen Netzabruf."""

    def __init__(self) -> None:
        self.calls = 0

    def post(self, url: str, headers: dict[str, str], payload: dict[str, Any]) -> HttpResult:
        self.calls += 1
        text = payload["contents"][0]["parts"][0]["text"]
        n = int(text.split("exactly ", 1)[1].split(" ", 1)[0])
        return gemini_response(n, self.calls, total_tokens=80 + 10 * self.calls)


def build_generator(name: str, **options: Any):
    from ki_hormone.generators import make_generator

    if name in {"random", "local"}:
        return make_generator(name)
    if name == "fake":
        return LlmGenerator("fake", transport=options.get("transport") or FakeGeminiTransport(), clock=options.get("clock"))
    return LlmGenerator(
        name,
        model=options.get("model"),
        base_url=options.get("base_url"),
        api_key=options.get("api_key"),
        limits=options.get("limits"),
        temperature=options.get("temperature", DEFAULT_TEMPERATURE),
        transport=options.get("transport"),
        clock=options.get("clock"),
    )
