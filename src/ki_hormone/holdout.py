"""Feste Held-out-Aufgaben. Sie kommen im Prompt nicht vor.

Jede Aufgabe zieht n Punkte wie der Zufallserzeuger, aber mit einem eigenen
Seed, der nicht der Seed des Laufs ist. Der ausstehende Anteil wird nur
ausgezahlt, wenn der Kandidat den größten dieser Radien übertrifft.
"""

from __future__ import annotations

from random import Random

from ki_hormone.regimes import OPPOSED_POWER, OPPOSED_WIDTH, opposed_radius, regime_radius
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


def holdout_radii(
    n: int,
    regime: int = 0,
    mode: str = "stretch",
    power: float = OPPOSED_POWER,
    width: float = OPPOSED_WIDTH,
) -> list[float]:
    tasks = holdout_tasks(n)
    if regime == 0 and mode != "opposed":
        return [achieved_radius(centers) for centers in tasks]
    if mode == "opposed":
        return [opposed_radius(centers, regime, power, width) for centers in tasks]
    if mode != "stretch":
        raise ValueError("mode must be stretch or opposed")
    return [regime_radius(centers, regime) for centers in tasks]


def holdout_confirms(
    n: int,
    radius: float,
    regime: int = 0,
    mode: str = "stretch",
    power: float = OPPOSED_POWER,
    width: float = OPPOSED_WIDTH,
) -> bool:
    return radius > max(holdout_radii(n, regime, mode, power, width))
