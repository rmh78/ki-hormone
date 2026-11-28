"""Lokale Deckel für RPM, RPD und Tokens pro Tag.

Die Gemini-Platzhalter sind keine Google-Quoten. Die echten Free-Tier-Zahlen
stehen nur in AI Studio.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderLimits:
    rpm: int
    rpd: int
    tokens_per_day: int
    limits_are_placeholders: bool
    tpm: int | None = None

    def as_dict(self) -> dict:
        payload = {
            "rpm": self.rpm,
            "rpd": self.rpd,
            "tokens_per_day": self.tokens_per_day,
            "limits_are_placeholders": self.limits_are_placeholders,
        }
        if self.tpm is not None:
            payload["tpm"] = self.tpm
        return payload


# Vorsichtige lokale Deckel, ausdrücklich keine Messung von Google.
GEMINI_PLACEHOLDERS = ProviderLimits(
    rpm=2,
    rpd=10,
    tokens_per_day=20_000,
    limits_are_placeholders=True,
)

# Groq-Tabelle für openai/gpt-oss-20b, gelesen am 28. November 2026.
GROQ_TABLE = ProviderLimits(
    rpm=30,
    rpd=1000,
    tokens_per_day=200_000,
    limits_are_placeholders=False,
    tpm=8000,
)


class Clock:
    def now(self) -> float:
        raise NotImplementedError

    def sleep(self, seconds: float) -> None:
        raise NotImplementedError


class SystemClock(Clock):
    def now(self) -> float:
        import time

        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        import time

        if seconds > 0:
            time.sleep(seconds)


class ManualClock(Clock):
    """Für Tests: sleep springt die Uhr vor, ohne zu warten."""

    def __init__(self) -> None:
        self.current = 0.0
        self.slept: list[float] = []

    def now(self) -> float:
        return self.current

    def sleep(self, seconds: float) -> None:
        delay = max(0.0, float(seconds))
        self.slept.append(delay)
        self.current += delay


class UsageLedger:
    def __init__(self, limits: ProviderLimits, clock: Clock) -> None:
        self.limits = limits
        self.clock = clock
        self.requests = 0
        self.tokens = 0
        self._sent_at: list[float] = []
        self._minute_tokens: list[tuple[float, int]] = []

    @property
    def remaining_requests(self) -> int:
        return max(0, self.limits.rpd - self.requests)

    @property
    def remaining_tokens(self) -> int:
        return max(0, self.limits.tokens_per_day - self.tokens)

    def day_exhausted(self) -> bool:
        return self.requests >= self.limits.rpd or self.tokens >= self.limits.tokens_per_day

    def pace(self) -> None:
        """Wartet lokal, bis wieder eine Anfrage in die Minutenfenster passt."""
        while True:
            now = self.clock.now()
            self._sent_at = [stamp for stamp in self._sent_at if now - stamp < 60.0]
            self._minute_tokens = [(stamp, count) for stamp, count in self._minute_tokens if now - stamp < 60.0]
            wait_for = 0.0
            if len(self._sent_at) >= self.limits.rpm:
                wait_for = max(wait_for, 60.0 - (now - self._sent_at[0]))
            if self.limits.tpm is not None:
                used = sum(count for _, count in self._minute_tokens)
                if used >= self.limits.tpm and self._minute_tokens:
                    wait_for = max(wait_for, 60.0 - (now - self._minute_tokens[0][0]))
            if wait_for <= 0:
                return
            self.clock.sleep(wait_for)

    def mark_sent(self) -> None:
        self.requests += 1
        self._sent_at.append(self.clock.now())

    def add_tokens(self, count: int) -> None:
        self.tokens += count
        self._minute_tokens.append((self.clock.now(), count))
