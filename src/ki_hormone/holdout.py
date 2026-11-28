"""Feste Held-out-Aufgaben. Sie kommen im Prompt nicht vor.

Jede Aufgabe zieht n Punkte wie der Zufallserzeuger, aber mit einem eigenen
Seed, der nicht der Seed des Laufs ist. Der ausstehende Anteil wird nur
ausgezahlt, wenn der Kandidat den größten dieser Radien übertrifft.
"""

from __future__ import annotations

from random import Random

from ki_hormone.regimes import regime_radius
from ki_hormone.verifier import achieved_radius

HOLDOUT_SEED = 1_000_003
HOLDOUT_COUNT = 3

Point = tuple[float, float]


def holdout_tasks(n: int) -> list[list[Point]]:
    tasks: list[list[Point]] = []
    for index in range(HOLDOUT_COUNT):
        rng = Random(HOLDOUT_SEED + index)
        tasks.append([(rng.random(), rng.random()) for _ in range(n)])
    return tasks


def holdout_radii(n: int, regime: int = 0) -> list[float]:
    tasks = holdout_tasks(n)
    if regime == 0:
        return [achieved_radius(centers) for centers in tasks]
    return [regime_radius(centers, regime) for centers in tasks]


def holdout_confirms(n: int, radius: float, regime: int = 0) -> bool:
    return radius > max(holdout_radii(n, regime))
