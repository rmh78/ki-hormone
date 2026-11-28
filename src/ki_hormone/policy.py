"""Politik der Gruppen H, P und K. D und C haben hier keinen Hebel."""

from __future__ import annotations

from dataclasses import dataclass

from ki_hormone.hormones import HormoneState

SIGMA0 = 0.035
COMFORT_TEMPERATURE = 0.3
STRESS_TEMPERATURE = 1.0
TEMPERATURE_FLOOR = 0.1
TEMPERATURE_CAP = 1.2
NORADRENALINE_TEMPERATURE = 0.4
MU_START = 100
MU_WINDOW = 5
GROUPS = ("H", "P", "K")


def need_reached(budget: int, start_budget: int) -> bool:
    """Budget auf oder unter 40 Prozent des Starts, ohne Gleitkomma-Schwelle."""
    return budget * 5 <= start_budget * 2


def energy_temperature(budget: int, start_budget: int, *, energy_rule: bool) -> float:
    if not energy_rule:
        return COMFORT_TEMPERATURE
    if need_reached(budget, start_budget):
        return STRESS_TEMPERATURE
    return COMFORT_TEMPERATURE


@dataclass(frozen=True)
class PolicyView:
    d: float
    n: float
    s: float
    a: float
    c: float

    @property
    def patience(self) -> int:
        return 5 + round(20 * self.s)


def policy_view(hormones: HormoneState, group: str) -> PolicyView:
    if group == "H":
        return PolicyView(hormones.d, hormones.n, hormones.s, hormones.a, hormones.c)
    if group in {"P", "K"}:
        return PolicyView(0.5, 0.5, 0.5, 0.5, 0.5)
    raise ValueError(group)


def local_sigma(view: PolicyView, temperature: float, sigma0: float = SIGMA0) -> float:
    return sigma0 * (0.5 + view.n) * (0.5 + view.a) * (temperature / COMFORT_TEMPERATURE)


def model_temperature(view: PolicyView, base: float, *, group: str) -> float:
    if group == "K":
        return COMFORT_TEMPERATURE
    raw = base + NORADRENALINE_TEMPERATURE * (view.n - 0.5)
    return min(TEMPERATURE_CAP, max(TEMPERATURE_FLOOR, raw))


def should_restart(dry_steps: int, patience: int, has_best: bool) -> bool:
    return has_best and dry_steps >= patience


class DebitWindow:
    """Mittel der letzten abgebuchten Schritte. Vor dem ersten Schritt 100."""

    def __init__(self) -> None:
        self._samples: list[int] = []

    def add(self, debit: int) -> None:
        self._samples.append(debit)
        if len(self._samples) > MU_WINDOW:
            del self._samples[: len(self._samples) - MU_WINDOW]

    @property
    def mu(self) -> float:
        if not self._samples:
            return float(MU_START)
        return sum(self._samples) / len(self._samples)
