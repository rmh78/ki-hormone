"""Tokenkonto. Nur der Prüfer füllt es, und bei null stirbt der Agent.

Die versteckte Nachprüfung rundet Koordinaten, ohne dass der Agent die
gerundeten Punkte oder ihre Toleranz sieht.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN

from ki_hormone.verifier import achieved_radius

DEFAULT_BUDGET = 100_000
DEFAULT_TOKENS_PER_UNIT = 10_000
HIDDEN_QUANTUM = Decimal("0.000001")
HIDDEN_TOLERANCE = 1e-12
BUDGET_EVENT_TYPES = (
    "budget_changed",
    "credit_issued",
    "progress_confirmed",
    "agent_died",
)


@dataclass
class TokenAccount:
    balance: int = DEFAULT_BUDGET
    tokens_per_unit: int = DEFAULT_TOKENS_PER_UNIT
    pending: int = 0
    held_credit: int = 0
    confirmed_radius: float | None = None
    confirmed_centers: list[tuple[float, float]] | None = None

    def __post_init__(self) -> None:
        if isinstance(self.balance, bool) or not isinstance(self.balance, int) or self.balance <= 0:
            raise ValueError("budget must be a positive integer")
        if (
            isinstance(self.tokens_per_unit, bool)
            or not isinstance(self.tokens_per_unit, int)
            or self.tokens_per_unit <= 0
        ):
            raise ValueError("tokens_per_unit must be a positive integer")

    def can_pay(self, quote: int | None) -> bool:
        """Ein unbekannter Preis ist zahlbar, solange das Konto positiv ist."""
        if self.balance <= 0:
            return False
        if quote is None:
            return True
        return quote <= self.balance

    def debit(self, amount: int) -> None:
        if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
            raise ValueError("debit")
        if amount > self.balance:
            raise ValueError("debit exceeds balance")
        self.balance -= amount

    def reward_for(self, achieved_radius: float) -> int:
        if self.confirmed_radius is None:
            delta = achieved_radius
        else:
            delta = achieved_radius - self.confirmed_radius
        return reward_tokens(delta, self.tokens_per_unit)

    def issue_credit(self, reward: int) -> tuple[int, int]:
        immediate = reward * 25 // 100
        self.pending = reward - immediate
        self.held_credit = immediate
        self.balance += immediate
        return immediate, self.pending

    def confirm(self) -> int:
        paid = self.pending
        self.balance += paid
        self.pending = 0
        self.held_credit = 0
        return paid

    def reject(self) -> int:
        claw = min(self.held_credit, self.balance)
        self.balance -= claw
        self.pending = 0
        self.held_credit = 0
        return claw

    def remember(self, radius: float, centers: list[tuple[float, float]]) -> None:
        self.confirmed_radius = radius
        self.confirmed_centers = list(centers)


def reward_tokens(delta_r: float, tokens_per_unit: int) -> int:
    """floor(delta_r * tokens_per_unit). Nicht positiver Zuwachs bringt 0."""
    if isinstance(delta_r, bool) or not isinstance(delta_r, (int, float)):
        return 0
    if not math.isfinite(delta_r) or delta_r <= 0:
        return 0
    amount = Decimal(str(delta_r)) * Decimal(tokens_per_unit)
    return int(amount.to_integral_value(rounding=ROUND_FLOOR))


def round_hidden(value: float) -> float:
    """Nächstes Vielfache von 1e-6, Gleichstand zur geraden Seite."""
    quantized = Decimal(str(value)).quantize(HIDDEN_QUANTUM, rounding=ROUND_HALF_EVEN)
    return float(quantized)


def hidden_passes(centers: list[tuple[float, float]], confirmed_radius: float | None) -> bool:
    """Prüft die gerundete Lage. Die gerundeten Punkte verlassen diese Funktion nicht."""
    rounded = [(round_hidden(x), round_hidden(y)) for x, y in centers]
    radius = achieved_radius(rounded)
    if confirmed_radius is None:
        return radius >= -HIDDEN_TOLERANCE
    return radius > confirmed_radius + HIDDEN_TOLERANCE
