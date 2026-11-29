"""Fünf Zustände mit Abbau zum Grundwert. Die Ereignisse kommen danach."""

from __future__ import annotations

from dataclasses import dataclass

STEP_CAP = 0.05
S_CAP = 0.01
SAT_WEIGHT = 0.05
ERROR_WEIGHT = 0.1
PREDICTION_WEIGHT = 0.2
N_STEP = 0.03
A_STEP = 0.02
C_ACUTE = 0.03
C_CHRONIC = 0.02
BASELINE = 0.5


def decay_rate(half_life: float) -> float:
    """Anteil des Abstands zu 0.5, der in einem Schritt verschwindet.

    Nach `half_life` Schritten ist der Abstand halbiert, weil
    (1 - rate) ** half_life = 1/2.
    """
    return 1.0 - 2.0 ** (-1.0 / half_life)


@dataclass(frozen=True)
class Homeostasis:
    """Halbwertszeiten in Schritten. Keine der fünf Zeiten steht nur als Literal im Update."""

    d: float = 10.0
    n: float = 8.0
    s: float = 30.0
    a: float = 8.0
    c: float = 20.0

    def rate(self, name: str) -> float:
        return decay_rate(getattr(self, name))


def surprise_clip(absolute: float, ema: float) -> float:
    """clip(z - 1, -1, 1) mit z = |delta| / EMA.

    Ist das EMA noch 0 und der Fehler 0, ist z = 1 und die Verschiebung 0.
    Ist das EMA noch 0 und der Fehler positiv, gilt das als volle Überraschung.
    """
    if ema <= 0.0:
        return 0.0 if absolute <= 0.0 else 1.0
    return _clip(absolute / ema - 1.0, -1.0, 1.0)


def _clip(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


def _toward(value: float, target: float, cap: float) -> float:
    if value < target:
        return min(value + cap, target)
    if value > target:
        return max(value - cap, target)
    return value


def below_need(budget: int, start_budget: int) -> bool:
    """Strikt unter 40 Prozent des Startbudgets, ohne Gleitkomma-Schwelle."""
    return budget * 5 < start_budget * 2


@dataclass
class HormoneState:
    d: float = 0.5
    n: float = 0.5
    s: float = 0.5
    a: float = 0.5
    c: float = 0.5
    prediction: float = 0.0
    error_ema: float = 0.0
    sat: float = 0.5
    homeostasis: Homeostasis = Homeostasis()

    @property
    def patience(self) -> int:
        return 5 + round(20 * self.s)

    def decay(self) -> None:
        for name in ("d", "n", "s", "a", "c"):
            value = getattr(self, name)
            rate = self.homeostasis.rate(name)
            setattr(self, name, value + (BASELINE - value) * rate)

    def update(
        self,
        *,
        gain: float,
        improved: bool,
        holdout_confirmed: bool | None,
        budget: int,
        previous_budget: int,
        start_budget: int,
    ) -> None:
        self.decay()
        delta = gain - self.prediction
        self.d = _clip(self.d + _clip(delta, -STEP_CAP, STEP_CAP), 0.0, 1.0)
        self.prediction = max(0.0, self.prediction + PREDICTION_WEIGHT * delta)

        absolute = abs(delta)
        self.n = _clip(self.n + N_STEP * surprise_clip(absolute, self.error_ema), 0.0, 1.0)
        if absolute > self.error_ema:
            self.a = _clip(self.a + A_STEP, 0.0, 1.0)
        else:
            self.a = _clip(self.a - A_STEP, 0.0, 1.0)
        self.error_ema = self.error_ema + ERROR_WEIGHT * (absolute - self.error_ema)

        if holdout_confirmed is not None:
            indicator = 1.0 if holdout_confirmed else 0.0
            self.sat = self.sat + SAT_WEIGHT * (indicator - self.sat)
        self.s = _clip(_toward(self.s, self.sat, S_CAP), 0.0, 1.0)

        change = 0.0
        if budget < previous_budget or not improved:
            change += C_ACUTE
        if holdout_confirmed:
            change -= C_ACUTE
        if below_need(budget, start_budget):
            change += C_CHRONIC
        self.c = _clip(self.c + _clip(change, -STEP_CAP, STEP_CAP), 0.0, 1.0)

    def payload(self) -> dict[str, float | int]:
        return {
            "d": self.d,
            "n": self.n,
            "s": self.s,
            "a": self.a,
            "c": self.c,
            "sat": self.sat,
            "patience": self.patience,
            "prediction": self.prediction,
        }
