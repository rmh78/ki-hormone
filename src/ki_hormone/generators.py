"""Austauschbare Kandidatenerzeuger für Schritt 1."""

from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Protocol

Point = tuple[float, float]


@dataclass
class SearchState:
    n: int
    step: int
    best_centers: list[Point] | None
    best_radius: float | None
    rng: Random
    restart: bool = False
    include_history: bool = False


class CandidateGenerator(Protocol):
    name: str

    def propose(self, state: SearchState) -> list[Point]:
        """Nächste Mittelpunkte. Darf den Zufallsstrom des Laufs verbrauchen."""


class RandomGenerator:
    name = "random"

    def propose(self, state: SearchState) -> list[Point]:
        return [(state.rng.random(), state.rng.random()) for _ in range(state.n)]


class LocalImprovementGenerator:
    """Verschiebt die Bestpackung. Gelegentlich kommt ein kompletter Neustart."""

    name = "local"

    def __init__(self, sigma: float = 0.035, restart_probability: float = 0.12) -> None:
        self.sigma0 = sigma
        self.sigma = sigma
        self.restart_probability = restart_probability
        self.force_restart = False

    def propose(self, state: SearchState) -> list[Point]:
        restart = state.best_centers is None or self.force_restart
        if not restart and self.restart_probability > 0 and state.rng.random() < self.restart_probability:
            restart = True
        if restart:
            return [(state.rng.random(), state.rng.random()) for _ in range(state.n)]
        proposed: list[Point] = []
        for x, y in state.best_centers:
            proposed.append((x + state.rng.gauss(0.0, self.sigma), y + state.rng.gauss(0.0, self.sigma)))
        return proposed


GENERATORS: dict[str, type[RandomGenerator] | type[LocalImprovementGenerator]] = {
    "random": RandomGenerator,
    "local": LocalImprovementGenerator,
}


def make_generator(name: str) -> CandidateGenerator:
    try:
        factory = GENERATORS[name]
    except KeyError as exc:
        raise KeyError(name) from exc
    return factory()
