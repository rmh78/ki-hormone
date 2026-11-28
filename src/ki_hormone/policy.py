"""Politik der Gruppen H, P, K, H2, P2 und der Ablationen HN, HA, HS. D und C haben keinen Hebel."""

from __future__ import annotations

from dataclasses import dataclass

from ki_hormone.hormones import HormoneState

SIGMA0 = 0.035
COMFORT_TEMPERATURE = 0.3
STRESS_TEMPERATURE = 1.0
MILD_STRESS_TEMPERATURE = 0.6
TEMPERATURE_FLOOR = 0.1
TEMPERATURE_CAP = 1.2
NORADRENALINE_TEMPERATURE = 0.4
MU_START = 100
MU_WINDOW = 5
GROUPS = ("H", "P", "K", "H2", "P2", "HN", "HA", "HS")


def need_reached(budget: int, start_budget: int) -> bool:
    """Budget auf oder unter 40 Prozent des Starts, ohne Gleitkomma-Schwelle."""
    return budget * 5 <= start_budget * 2


def energy_stress(group: str) -> float | None:
    """Temperatur auf oder unter R. None lässt die Energie-Regel aus."""
    if group == "K":
        return None
    if group in {"H2", "P2"}:
        return MILD_STRESS_TEMPERATURE
    if group in {"H", "P", "HN", "HA", "HS"}:
        return STRESS_TEMPERATURE
    raise ValueError(group)


def energy_temperature(
    budget: int,
    start_budget: int,
    *,
    energy_rule: bool,
    stress: float = STRESS_TEMPERATURE,
) -> float:
    if not energy_rule:
        return COMFORT_TEMPERATURE
    if need_reached(budget, start_budget):
        return stress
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
    if group in {"H", "H2", "HN", "HA", "HS"}:
        view = PolicyView(hormones.d, hormones.n, hormones.s, hormones.a, hormones.c)
        if group == "HN":
            return PolicyView(view.d, 0.5, view.s, view.a, view.c)
        if group == "HA":
            return PolicyView(view.d, view.n, view.s, 0.5, view.c)
        if group == "HS":
            return PolicyView(view.d, view.n, 0.5, view.a, view.c)
        return view
    if group in {"P", "K", "P2"}:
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
