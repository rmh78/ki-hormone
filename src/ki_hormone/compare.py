"""Vergleich von H, P und K mit dem lokalen Erzeuger. Kostet keine Modelltokens."""

from __future__ import annotations

import statistics
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ki_hormone.budget import DEFAULT_BUDGET
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.simulation import RunConfig, run_simulation

GROUPS = ("H", "P", "K")
DEFAULT_SEEDS = tuple(range(20))
DEFAULT_STEPS = 80
DEFAULT_N = 5


@dataclass(frozen=True)
class GroupSummary:
    group: str
    radius_mean: float
    radius_stdev: float
    steps_mean: float
    steps_stdev: float
    death_rate: float

    def row(self) -> str:
        return (
            f"{self.group}  Radius {self.radius_mean:.6f} ± {self.radius_stdev:.6f}  "
            f"Schritte {self.steps_mean:.2f} ± {self.steps_stdev:.2f}  "
            f"Tode {self.death_rate:.2f}"
        )


def _one(group: str, seed: int, steps: int, n: int, budget: int, directory: Path) -> tuple[float, int, bool]:
    path = directory / f"{group}-{seed}.jsonl"
    log = EventLog(path, f"{group}-{seed}")
    run_simulation(
        RunConfig(n=n, seed=seed, steps=steps, budget_tokens=budget, group=group),
        log,
        LocalImprovementGenerator(),
    )
    log.close()
    events = read_jsonl(path)
    confirmed = [
        event["payload"]["candidate_radius"]
        for event in events
        if event["type"] == "holdout_checked" and event["payload"].get("confirmed")
    ]
    finished = events[-1]["payload"]
    radius = max(confirmed) if confirmed else 0.0
    return radius, int(finished["steps_completed"]), finished["reason"] == "agent_died"


def summarize(
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    steps: int = DEFAULT_STEPS,
    n: int = DEFAULT_N,
    budget: int = DEFAULT_BUDGET,
) -> list[GroupSummary]:
    """Mittelwert und Stichprobenstreuung je Gruppe. Anteil Tode ist der Mittelwert von 0 und 1."""
    if len(seeds) < 2:
        raise ValueError("need at least two seeds")
    rows: list[GroupSummary] = []
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        for group in GROUPS:
            outcomes = [_one(group, seed, steps, n, budget, directory) for seed in seeds]
            radii = [item[0] for item in outcomes]
            lived = [item[1] for item in outcomes]
            deaths = [1.0 if item[2] else 0.0 for item in outcomes]
            rows.append(
                GroupSummary(
                    group=group,
                    radius_mean=statistics.mean(radii),
                    radius_stdev=statistics.stdev(radii),
                    steps_mean=statistics.mean(lived),
                    steps_stdev=statistics.stdev(lived),
                    death_rate=statistics.mean(deaths),
                )
            )
    return rows


def table(
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    steps: int = DEFAULT_STEPS,
    n: int = DEFAULT_N,
    budget: int = DEFAULT_BUDGET,
) -> str:
    lines = [f"n={n}  Schritte={steps}  Seeds={len(seeds)}  Startbudget={budget}"]
    lines.extend(row.row() for row in summarize(seeds, steps, n, budget))
    return "\n".join(lines)
