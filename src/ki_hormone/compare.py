"""Vergleich von H, P, K, H2 und P2 mit dem lokalen Erzeuger.

Die Maße stehen fest: bester bestätigter Held-out-Radius, überlebte Schritte,
Todesanteil und Endbudget. Die Kontraste sind H−P, P−K, H2−P2 und P2−K.
"""

from __future__ import annotations

import random
import statistics
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ki_hormone.budget import DEFAULT_BUDGET
from ki_hormone.calibrate import BUDGET, CALIBRATED_TOKENS_PER_UNIT, N, STEP_COST, STEPS
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.regimes import hormone_trace, mean_regime_score, recovery_time
from ki_hormone.simulation import RunConfig, run_simulation

COMPARISON_GROUPS = ("H", "P", "K", "H2", "P2")

DEFAULT_SEEDS = tuple(range(20))
DEFAULT_STEPS = 80
DEFAULT_N = 5
BOOTSTRAP_SEED = 20261128
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_LOW = 250
BOOTSTRAP_HIGH = 9749
METRICS = ("Radius", "Schritte", "Todesanteil", "Endbudget")
DIGITS = {
    "Radius": 6,
    "Schritte": 2,
    "Todesanteil": 4,
    "Endbudget": 2,
    "Regime": 6,
    "Erholung": 2,
}
CONTRASTS = (
    ("H", "P", "H−P"),
    ("P", "K", "P−K"),
    ("H2", "P2", "H2−P2"),
    ("P2", "K", "P2−K"),
)
CURVE_COLOR = {
    "H": "#1b4f72",
    "P": "#b9770e",
    "K": "#196f3d",
    "H2": "#6c3483",
    "P2": "#922b21",
    "H−N": "#5d6d7e",
    "H−A": "#148f77",
    "H−S": "#7b241c",
}


@dataclass(frozen=True)
class Setup:
    title: str
    seeds: tuple[int, ...]
    steps: int
    n: int
    budget: int
    local_step_cost: int
    tokens_per_unit: int | None = None
    groups: tuple[str, ...] = ()
    contrasts: tuple[tuple[str, str, str], ...] = ()
    regimes: bool = False
    metrics: tuple[str, ...] = ()


def scarcity() -> Setup:
    return Setup(
        "Knappheit",
        tuple(range(100)),
        STEPS,
        N,
        BUDGET,
        STEP_COST,
        CALIBRATED_TOKENS_PER_UNIT,
    )


@dataclass(frozen=True)
class SeedOutcome:
    seed: int
    radius: float
    steps: int
    died: bool
    end_budget: int
    restarts: int = 0
    mean_sigma: float = 0.0
    regime_score: float = 0.0
    recovery: float = 0.0
    trace: tuple[tuple[int, float, float], ...] = ()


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
    restart_mean: float = 0.0
    restart_stdev: float = 0.0
    sigma_mean: float = 0.0
    sigma_stdev: float = 0.0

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
    outcomes: dict[str, tuple[SeedOutcome, ...]]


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
    tokens_per_unit: int | None,
    setup: Setup,
) -> SeedOutcome:
    path = directory / f"{group}-{seed}.jsonl"
    log = EventLog(path, f"{group}-{seed}")
    run_simulation(
        RunConfig(
            n=n,
            seed=seed,
            steps=steps,
            budget_tokens=budget,
            tokens_per_unit=tokens_per_unit,
            group=group,
            local_step_cost=local_step_cost,
            regimes=setup.regimes,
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
    states = [event["payload"] for event in events if event["type"] == "hormone_state"]
    sigmas = [
        float(payload["sigma"])
        for payload in states
        if isinstance(payload.get("sigma"), (int, float)) and not isinstance(payload.get("sigma"), bool)
    ]
    return SeedOutcome(
        seed=seed,
        radius=radius,
        steps=int(finished["steps_completed"]),
        died=finished["reason"] == "agent_died",
        end_budget=_end_budget(events),
        restarts=sum(1 for payload in states if payload.get("restart") is True),
        mean_sigma=statistics.mean(sigmas) if sigmas else 0.0,
        regime_score=mean_regime_score(events) if setup.regimes else 0.0,
        recovery=recovery_time(events, steps) if setup.regimes else 0.0,
        trace=hormone_trace(events) if setup.regimes else (),
    )


def _collect(setup: Setup, directory: Path, groups: tuple[str, ...]) -> dict[str, list[SeedOutcome]]:
    return {
        group: [
            _one(
                group,
                seed,
                setup.steps,
                setup.n,
                setup.budget,
                setup.local_step_cost,
                directory,
                setup.tokens_per_unit,
                setup,
            )
            for seed in setup.seeds
        ]
        for group in groups
    }


def _summary(group: str, outcomes: list[SeedOutcome]) -> GroupSummary:
    radii = [item.radius for item in outcomes]
    lived = [float(item.steps) for item in outcomes]
    deaths = [1.0 if item.died else 0.0 for item in outcomes]
    budgets = [float(item.end_budget) for item in outcomes]
    restarts = [float(item.restarts) for item in outcomes]
    sigmas = [item.mean_sigma for item in outcomes]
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
        restart_mean=statistics.mean(restarts),
        restart_stdev=statistics.stdev(restarts),
        sigma_mean=statistics.mean(sigmas),
        sigma_stdev=statistics.stdev(sigmas),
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
    if name == "Regime":
        return outcome.regime_score
    if name == "Erholung":
        return outcome.recovery
    raise ValueError(name)


def _contrasts(
    by_group: dict[str, list[SeedOutcome]],
    contrasts: tuple[tuple[str, str, str], ...] = CONTRASTS,
    metrics: tuple[str, ...] = METRICS,
) -> list[Contrast]:
    rows: list[Contrast] = []
    for left, right, name in contrasts:
        for metric in metrics:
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
    groups = setup.groups or COMPARISON_GROUPS
    contrasts = setup.contrasts or CONTRASTS
    metrics = setup.metrics or METRICS
    with tempfile.TemporaryDirectory() as tmp:
        by_group = _collect(setup, Path(tmp), groups)
    summaries = [_summary(group, by_group[group]) for group in groups]
    outcomes = {group: tuple(by_group[group]) for group in groups}
    return SetupResult(
        setup=setup,
        summaries=summaries,
        contrasts=_contrasts(by_group, contrasts, metrics),
        outcomes=outcomes,
    )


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
            f"tokens_per_unit {setup.tokens_per_unit}, "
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
                "Lokaler Erzeuger, dieselben Seeds in H, P, K, H2 und P2. "
                "Die Maße sind bester bestätigter Held-out-Radius, überlebte Schritte, "
                "Todesanteil und Endbudget. Die Streuung ist die Stichprobenstreuung. "
                "Die gepaarten Differenzen sind H minus P, P minus K, H2 minus P2 und "
                "P2 minus K. Das 95-%-Intervall kommt aus 10000 "
                f"Bootstrap-Ziehungen mit Seed {BOOTSTRAP_SEED}, Grenzen an den sortierten "
                f"Indizes {BOOTSTRAP_LOW} und {BOOTSTRAP_HIGH}. "
                "Die Überlebenskurve steht in `survival.svg`. Weitere Maße sind nicht enthalten."
            ),
            "",
        ]
    )
    body = "\n\n".join(_section(result) for result in results)
    return intro + "\n" + body + "\n"


def alive_fraction(outcomes: tuple[SeedOutcome, ...] | list[SeedOutcome], horizon: int) -> list[float]:
    """Anteil der Seeds, die Schritt s noch erreicht haben. s läuft von 0 bis zur Obergrenze."""
    total = len(outcomes)
    if total == 0 or horizon < 0:
        raise ValueError("need outcomes and a horizon")
    return [sum(item.steps >= step for item in outcomes) / total for step in range(horizon + 1)]


def _wide_survival_svg(curves: dict[str, list[float]]) -> str:
    """Zwei Legendenzeilen, damit sechs Gruppen die Achsen nicht verdecken."""
    horizon = len(next(iter(curves.values()))) - 1
    width = 800
    height = 560
    left, top, right, bottom = 72, 28, 24, 128
    plot_w = width - left - right
    plot_h = height - top - bottom

    def point(step: int, fraction: float) -> tuple[float, float]:
        x = left + (0 if horizon == 0 else plot_w * step / horizon)
        y = top + plot_h * (1 - fraction)
        return x, y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f4ee"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#1c1a17"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#1c1a17"/>',
    ]
    for fraction, label in ((0, "0"), (0.5, "0.5"), (1, "1")):
        _x, y = point(0, fraction)
        parts.append(f'<line x1="{left - 4}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="13" fill="#1c1a17">{label}</text>'
        )
    for step in (0, horizon // 2, horizon):
        x, y = point(step, 0)
        parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 4:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y + 20:.1f}" text-anchor="middle" font-size="13" fill="#1c1a17">{step}</text>'
        )
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 86}" text-anchor="middle" font-size="15" fill="#1c1a17">Schritt</text>'
    )
    parts.append(
        f'<text x="22" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="15" fill="#1c1a17" transform="rotate(-90 22 {top + plot_h / 2:.1f})">Anteil lebend</text>'
    )
    for name, curve in curves.items():
        coords = " ".join(
            f"{point(step, fraction)[0]:.1f},{point(step, fraction)[1]:.1f}"
            for step, fraction in enumerate(curve)
        )
        parts.append(
            f'<polyline fill="none" stroke="{CURVE_COLOR[name]}" stroke-width="2" points="{coords}"/>'
        )
    names = list(curves)
    for index, name in enumerate(names):
        row, column = divmod(index, 3)
        x = left + column * 220
        legend_y = height - 52 + row * 24
        color = CURVE_COLOR[name]
        parts.append(
            f'<line x1="{x}" y1="{legend_y}" x2="{x + 28}" y2="{legend_y}" stroke="{color}" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{x + 34}" y="{legend_y + 4}" font-size="14" fill="#1c1a17">{name}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def survival_svg(curves: dict[str, list[float]]) -> str:
    """Eine Linie je Gruppe, mit Achsenbeschriftung und Legende."""
    if len(curves) > 5:
        return _wide_survival_svg(curves)
    if not curves:
        raise ValueError("no curves")
    horizon = len(next(iter(curves.values()))) - 1
    width = 800
    height = 520
    left, top, right, bottom = 72, 28, 24, 96
    plot_w = width - left - right
    plot_h = height - top - bottom

    def point(step: int, fraction: float) -> tuple[float, float]:
        x = left + (0 if horizon == 0 else plot_w * step / horizon)
        y = top + plot_h * (1 - fraction)
        return x, y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f4ee"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#1c1a17"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#1c1a17"/>',
    ]
    for fraction, label in ((0, "0"), (0.5, "0.5"), (1, "1")):
        _x, y = point(0, fraction)
        parts.append(f'<line x1="{left - 4}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="13" fill="#1c1a17">{label}</text>'
        )
    for step in (0, horizon // 2, horizon):
        x, y = point(step, 0)
        parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 4:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y + 20:.1f}" text-anchor="middle" font-size="13" fill="#1c1a17">{step}</text>'
        )
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 58}" text-anchor="middle" font-size="15" fill="#1c1a17">Schritt</text>'
    )
    parts.append(
        f'<text x="22" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="15" fill="#1c1a17" transform="rotate(-90 22 {top + plot_h / 2:.1f})">Anteil lebend</text>'
    )
    for name, curve in curves.items():
        coords = " ".join(f"{point(step, fraction)[0]:.1f},{point(step, fraction)[1]:.1f}" for step, fraction in enumerate(curve))
        color = CURVE_COLOR[name]
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{coords}"/>')
    legend_y = height - 28
    for index, name in enumerate(curves):
        x = left + index * 110
        color = CURVE_COLOR[name]
        parts.append(f'<line x1="{x}" y1="{legend_y}" x2="{x + 28}" y2="{legend_y}" stroke="{color}" stroke-width="3"/>')
        parts.append(
            f'<text x="{x + 34}" y="{legend_y + 4}" font-size="14" fill="#1c1a17">{name}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render_reports() -> tuple[str, str]:
    result = evaluate(scarcity())
    curves = {
        group: alive_fraction(result.outcomes[group], result.setup.steps) for group in COMPARISON_GROUPS
    }
    return render([result]), survival_svg(curves)


def write_report(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    markdown, graphic = render_reports()
    (directory / "group-comparison.md").write_text(markdown, encoding="utf-8")
    (directory / "survival.svg").write_text(graphic, encoding="utf-8")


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
    write_report(Path("docs/results"))


if __name__ == "__main__":
    main()
