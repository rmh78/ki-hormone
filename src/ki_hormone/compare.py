"""Vergleich von H, P und K mit dem lokalen Erzeuger.

Die Maße stehen fest: bester bestätigter Held-out-Radius, überlebte Schritte,
Todesanteil und Endbudget. H−P und P−K bekommen ein Bootstrap-Intervall.
"""

from __future__ import annotations

import random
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
BOOTSTRAP_SEED = 20261128
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_LOW = 250
BOOTSTRAP_HIGH = 9749
METRICS = ("Radius", "Schritte", "Todesanteil", "Endbudget")
DIGITS = {"Radius": 6, "Schritte": 2, "Todesanteil": 4, "Endbudget": 2}
CONTRASTS = (("H", "P", "H−P"), ("P", "K", "P−K"))


@dataclass(frozen=True)
class Setup:
    title: str
    seeds: tuple[int, ...]
    steps: int
    n: int
    budget: int
    local_step_cost: int


SCARCITY = Setup("Knappheit", tuple(range(100)), 150, 5, 5000, 97)
REFERENCE = Setup("Referenz", tuple(range(100)), 80, 5, DEFAULT_BUDGET, 0)


@dataclass(frozen=True)
class SeedOutcome:
    seed: int
    radius: float
    steps: int
    died: bool
    end_budget: int


@dataclass(frozen=True)
class GroupSummary:
    group: str
    radius_mean: float
    radius_stdev: float
    steps_mean: float
    steps_stdev: float
    death_rate: float
    death_stdev: float
    budget_mean: float
    budget_stdev: float

    def row(self) -> str:
        return (
            f"{self.group}  Radius {self.radius_mean:.6f} ± {self.radius_stdev:.6f}  "
            f"Schritte {self.steps_mean:.2f} ± {self.steps_stdev:.2f}  "
            f"Tode {self.death_rate:.4f} ± {self.death_stdev:.4f}  "
            f"Endbudget {self.budget_mean:.2f} ± {self.budget_stdev:.2f}"
        )


@dataclass(frozen=True)
class Contrast:
    name: str
    metric: str
    mean: float
    low: float
    high: float


@dataclass(frozen=True)
class SetupResult:
    setup: Setup
    summaries: list[GroupSummary]
    contrasts: list[Contrast]


def _end_budget(events: list[dict]) -> int:
    for event in reversed(events):
        if event["type"] == "run_finished":
            continue
        balance = event["payload"].get("balance")
        if isinstance(balance, int) and not isinstance(balance, bool):
            return balance
    return 0


def _one(
    group: str,
    seed: int,
    steps: int,
    n: int,
    budget: int,
    local_step_cost: int,
    directory: Path,
) -> SeedOutcome:
    path = directory / f"{group}-{seed}.jsonl"
    log = EventLog(path, f"{group}-{seed}")
    run_simulation(
        RunConfig(
            n=n,
            seed=seed,
            steps=steps,
            budget_tokens=budget,
            group=group,
            local_step_cost=local_step_cost,
        ),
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
    return SeedOutcome(
        seed=seed,
        radius=radius,
        steps=int(finished["steps_completed"]),
        died=finished["reason"] == "agent_died",
        end_budget=_end_budget(events),
    )


def _collect(setup: Setup, directory: Path) -> dict[str, list[SeedOutcome]]:
    return {
        group: [
            _one(group, seed, setup.steps, setup.n, setup.budget, setup.local_step_cost, directory)
            for seed in setup.seeds
        ]
        for group in GROUPS
    }


def _summary(group: str, outcomes: list[SeedOutcome]) -> GroupSummary:
    radii = [item.radius for item in outcomes]
    lived = [float(item.steps) for item in outcomes]
    deaths = [1.0 if item.died else 0.0 for item in outcomes]
    budgets = [float(item.end_budget) for item in outcomes]
    return GroupSummary(
        group=group,
        radius_mean=statistics.mean(radii),
        radius_stdev=statistics.stdev(radii),
        steps_mean=statistics.mean(lived),
        steps_stdev=statistics.stdev(lived),
        death_rate=statistics.mean(deaths),
        death_stdev=statistics.stdev(deaths),
        budget_mean=statistics.mean(budgets),
        budget_stdev=statistics.stdev(budgets),
    )


def paired_interval(diffs: list[float], seed: int = BOOTSTRAP_SEED) -> tuple[float, float, float]:
    """Mittel und 95-%-Perzentil. Die Grenzen sind die sortierten Indizes 250 und 9749."""
    if len(diffs) < 2:
        raise ValueError("need at least two paired differences")
    rng = random.Random(seed)
    means: list[float] = []
    width = len(diffs)
    for _ in range(BOOTSTRAP_DRAWS):
        total = 0.0
        for _ in range(width):
            total += diffs[rng.randrange(width)]
        means.append(total / width)
    means.sort()
    point = statistics.mean(diffs)
    return point, means[BOOTSTRAP_LOW], means[BOOTSTRAP_HIGH]


def _metric(outcome: SeedOutcome, name: str) -> float:
    if name == "Radius":
        return outcome.radius
    if name == "Schritte":
        return float(outcome.steps)
    if name == "Todesanteil":
        return 1.0 if outcome.died else 0.0
    if name == "Endbudget":
        return float(outcome.end_budget)
    raise ValueError(name)


def _contrasts(by_group: dict[str, list[SeedOutcome]]) -> list[Contrast]:
    rows: list[Contrast] = []
    for left, right, name in CONTRASTS:
        for metric in METRICS:
            diffs = [
                _metric(a, metric) - _metric(b, metric)
                for a, b in zip(by_group[left], by_group[right], strict=True)
            ]
            mean, low, high = paired_interval(diffs)
            rows.append(Contrast(name=name, metric=metric, mean=mean, low=low, high=high))
    return rows


def evaluate(setup: Setup) -> SetupResult:
    if len(setup.seeds) < 2:
        raise ValueError("need at least two seeds")
    with tempfile.TemporaryDirectory() as tmp:
        by_group = _collect(setup, Path(tmp))
    summaries = [_summary(group, by_group[group]) for group in GROUPS]
    return SetupResult(setup=setup, summaries=summaries, contrasts=_contrasts(by_group))


def summarize(
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    steps: int = DEFAULT_STEPS,
    n: int = DEFAULT_N,
    budget: int = DEFAULT_BUDGET,
    local_step_cost: int = 0,
) -> list[GroupSummary]:
    """Mittelwert und Stichprobenstreuung je Gruppe. Anteil Tode ist der Mittelwert von 0 und 1."""
    setup = Setup("Vergleich", seeds, steps, n, budget, local_step_cost)
    return evaluate(setup).summaries


def _num(value: float, digits: int) -> str:
    return f"{value:.{digits}f}"


def _section(result: SetupResult) -> str:
    setup = result.setup
    lines = [
        f"## {setup.title}",
        "",
        (
            f"Startbudget {setup.budget}, Schrittkosten {setup.local_step_cost}, "
            f"Obergrenze {setup.steps}, n={setup.n}, Seeds {setup.seeds[0]} bis {setup.seeds[-1]}."
        ),
        "",
        "| Gruppe | Radius | Schritte | Todesanteil | Endbudget |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in result.summaries:
        cells = {
            "Radius": (row.radius_mean, row.radius_stdev),
            "Schritte": (row.steps_mean, row.steps_stdev),
            "Todesanteil": (row.death_rate, row.death_stdev),
            "Endbudget": (row.budget_mean, row.budget_stdev),
        }
        shown = [
            f"{_num(mean, DIGITS[name])} ± {_num(spread, DIGITS[name])}"
            for name, (mean, spread) in cells.items()
        ]
        lines.append(f"| {row.group} | " + " | ".join(shown) + " |")
    lines.extend(
        [
            "",
            "| Kontrast | Maß | Mittlere gepaarte Differenz | 95-%-Intervall |",
            "| --- | --- | --- | --- |",
        ]
    )
    for item in result.contrasts:
        digits = DIGITS[item.metric]
        lines.append(
            f"| {item.name} | {item.metric} | {_num(item.mean, digits)} | "
            f"[{_num(item.low, digits)}, {_num(item.high, digits)}] |"
        )
    return "\n".join(lines)


def render(results: list[SetupResult]) -> str:
    intro = "\n".join(
        [
            "# Gruppenvergleich",
            "",
            (
                "Lokaler Erzeuger, dieselben Seeds in H, P und K. "
                "Die Maße sind bester bestätigter Held-out-Radius, überlebte Schritte, "
                "Todesanteil und Endbudget. Die Streuung ist die Stichprobenstreuung. "
                "Die gepaarte Differenz ist der Mittelwert von H minus P beziehungsweise "
                "P minus K über die Seeds. Das 95-%-Intervall kommt aus 10000 "
                f"Bootstrap-Ziehungen mit Seed {BOOTSTRAP_SEED}, Grenzen an den sortierten "
                f"Indizes {BOOTSTRAP_LOW} und {BOOTSTRAP_HIGH}. Weitere Maße sind nicht enthalten."
            ),
            "",
        ]
    )
    body = "\n\n".join(_section(result) for result in results)
    return intro + "\n" + body + "\n"


def render_reports() -> str:
    return render([evaluate(SCARCITY), evaluate(REFERENCE)])


def write_report(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_reports(), encoding="utf-8")


def table(
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    steps: int = DEFAULT_STEPS,
    n: int = DEFAULT_N,
    budget: int = DEFAULT_BUDGET,
    local_step_cost: int = 0,
) -> str:
    lines = [
        f"n={n}  Schritte={steps}  Seeds={len(seeds)}  "
        f"Startbudget={budget}  Kosten={local_step_cost}"
    ]
    lines.extend(row.row() for row in summarize(seeds, steps, n, budget, local_step_cost))
    return "\n".join(lines)


def main() -> None:
    write_report(Path("docs/results/group-comparison.md"))


if __name__ == "__main__":
    main()
