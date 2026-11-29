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
from ki_hormone.policy import FIXED_TEMPERATURE, HORMONE_BASE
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
    regime_mode: str = "stretch"
    energy_rule: bool | None = None
    fixed_temperature: float | None = None
    per_group: bool = False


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
    radius_lags: tuple[tuple[int, float], ...] = ()
    hormones: tuple[tuple[float, float, float, float, float], ...] = ()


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


def _radius_lags(events: list[dict]) -> tuple[tuple[int, float], ...]:
    by_step: dict[int, float] = {}
    for event in events:
        if event.get("type") != "hormone_state":
            continue
        payload = event.get("payload", {})
        step = payload.get("step")
        radius = payload.get("best_radius")
        if isinstance(step, bool) or not isinstance(step, int):
            continue
        if isinstance(radius, bool) or not isinstance(radius, (int, float)):
            continue
        by_step[step] = float(radius)
    rows: list[tuple[int, float]] = []
    for event in events:
        if event.get("type") != "regime_changed":
            continue
        start = event.get("payload", {}).get("step")
        if isinstance(start, bool) or not isinstance(start, int):
            continue
        for lag in range(-10, 31):
            value = by_step.get(start + lag)
            if value is not None:
                rows.append((lag, value))
    return tuple(rows)


def _hormone_series(events: list[dict]) -> tuple[tuple[float, float, float, float, float], ...]:
    rows = []
    for event in events:
        if event.get("type") != "hormone_state":
            continue
        payload = event["payload"]
        rows.append(
            (float(payload["d"]), float(payload["n"]), float(payload["s"]), float(payload["a"]), float(payload["c"]))
        )
    return tuple(rows)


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
    energy_rule = setup.energy_rule
    fixed_temperature = setup.fixed_temperature
    if setup.per_group:
        if group in FIXED_TEMPERATURE:
            energy_rule, fixed_temperature = False, FIXED_TEMPERATURE[group]
        elif group in {"H", "HN", "HA", "HS"}:
            energy_rule, fixed_temperature = False, HORMONE_BASE
        elif group in {"P", "A1", "A2"}:
            energy_rule, fixed_temperature = False, None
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
            regime_mode=setup.regime_mode,
            energy_rule=energy_rule,
            fixed_temperature=fixed_temperature,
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
        radius_lags=_radius_lags(events) if setup.regimes else (),
        hormones=_hormone_series(events) if group == "H" else (),
    )


def _job(payload: tuple) -> tuple[str, SeedOutcome]:
    group, seed, setup, directory = payload
    return group, _one(
        group,
        seed,
        setup.steps,
        setup.n,
        setup.budget,
        setup.local_step_cost,
        Path(directory),
        setup.tokens_per_unit,
        setup,
    )


def _collect(setup: Setup, directory: Path, groups: tuple[str, ...]) -> dict[str, list[SeedOutcome]]:
    jobs = [(group, seed, setup, str(directory)) for group in groups for seed in setup.seeds]
    if len(jobs) < 40:
        found = [_job(job) for job in jobs]
    else:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor() as pool:
            found = list(pool.map(_job, jobs))
    by_group: dict[str, list[SeedOutcome]] = {group: [] for group in groups}
    for group, outcome in found:
        by_group[group].append(outcome)
    for group in groups:
        by_group[group].sort(key=lambda item: item.seed)
    return by_group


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


DECISIVE_GROUPS = (
    "H",
    "P",
    "K01",
    "K02",
    "K03",
    "K05",
    "K07",
    "K10",
    "A1",
    "A2",
    "HN",
    "HA",
    "HS",
)
DECISIVE_LABEL = {
    "H": "H",
    "P": "P",
    "K01": "0.1",
    "K02": "0.2",
    "K03": "0.3",
    "K05": "0.5",
    "K07": "0.7",
    "K10": "1.0",
    "A1": "A1",
    "A2": "A2",
    "HN": "H−N",
    "HA": "H−A",
    "HS": "H−S",
}
FIXED_GROUPS = ("K01", "K02", "K03", "K05", "K07", "K10")
ADAPTIVE_GROUPS = ("A1", "A2")
DECISIVE_METRICS = ("Radius", "Schritte", "Todesanteil", "Endbudget", "Regime", "Erholung")
HIGHER_IS_BETTER = {"Radius", "Schritte", "Endbudget", "Regime"}
LINE_COLOR = {
    "H": "#1b4f72",
    "P": "#b9770e",
    "K01": "#7f8c8d",
    "K02": "#1a5276",
    "K03": "#196f3d",
    "K05": "#0e6655",
    "K07": "#6c3483",
    "K10": "#922b21",
    "A1": "#d35400",
    "A2": "#117a65",
    "HN": "#5d6d7e",
    "HA": "#148f77",
    "HS": "#7b241c",
    "D": "#1a5276",
    "N": "#7b241c",
    "S": "#196f3d",
    "A": "#6c3483",
    "C": "#b9770e",
}


def favorable(metric: str, low: float, high: float) -> bool:
    """H minus Gegner liegt auf der günstigen Seite und das Intervall enthält 0 nicht."""
    if metric in HIGHER_IS_BETTER:
        return low > 0.0
    return high < 0.0


def _best_by_regime(outcomes: dict[str, tuple[SeedOutcome, ...]], groups: tuple[str, ...]) -> str:
    return max(groups, key=lambda group: statistics.mean(item.regime_score for item in outcomes[group]))


def decisive_setup(seeds: tuple[int, ...], title: str) -> Setup:
    return Setup(
        title,
        seeds,
        200,
        5,
        5000,
        97,
        70835,
        DECISIVE_GROUPS,
        (("H", "P", "H−P"),),
        True,
        DECISIVE_METRICS,
        "opposed",
        False,
        None,
        True,
    )


def _mean_lags(outcomes: tuple[SeedOutcome, ...]) -> dict[int, float]:
    buckets: dict[int, list[float]] = {}
    for item in outcomes:
        for lag, value in item.radius_lags:
            buckets.setdefault(lag, []).append(value)
    return {lag: statistics.mean(values) for lag, values in buckets.items()}


def _mean_hormones(outcomes: tuple[SeedOutcome, ...]) -> list[tuple[float, float, float, float, float]]:
    if not outcomes or not outcomes[0].hormones:
        return []
    length = min(len(item.hormones) for item in outcomes)
    means = []
    for index in range(length):
        columns = [[] for _ in range(5)]
        for item in outcomes:
            for place, value in enumerate(item.hormones[index]):
                columns[place].append(value)
        means.append(tuple(statistics.mean(column) for column in columns))
    return means


def _polyline_svg(
    xlabel: str,
    ylabel: str,
    xs: list[float],
    series: list[tuple[str, list[float], str]],
) -> str:
    width = 1100
    height = 560
    left, top, right, bottom = 72, 36, 24, 110
    plot_w = width - left - right
    plot_h = height - top - bottom
    x0, x1 = xs[0], xs[-1]
    span = x1 - x0 if x1 != x0 else 1.0
    values = [value for _name, row, _color in series for value in row]
    low = min(0.0, min(values))
    high = max(1.0, max(values))
    if high == low:
        high = low + 1.0

    def point(x: float, value: float) -> tuple[float, float]:
        px = left + plot_w * (x - x0) / span
        py = top + plot_h * (1.0 - (value - low) / (high - low))
        return px, py

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f4ee"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#1c1a17"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#1c1a17"/>',
    ]
    for tick in (low, (low + high) / 2.0, high):
        _x, y = point(x0, tick)
        parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="13" fill="#1c1a17">{tick:.2f}</text>')
    for x in xs[:: max(1, len(xs) // 6)]:
        px, py = point(x, low)
        parts.append(
            f'<text x="{px:.1f}" y="{py + 18:.1f}" text-anchor="middle" font-size="13" fill="#1c1a17">{int(x) if float(x).is_integer() else x}</text>'
        )
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 72}" text-anchor="middle" font-size="15" fill="#1c1a17">{xlabel}</text>'
    )
    parts.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="15" fill="#1c1a17" transform="rotate(-90 18 {top + plot_h / 2:.1f})">{ylabel}</text>'
    )
    for name, row, color in series:
        coords = " ".join(
            f"{point(x, value)[0]:.1f},{point(x, value)[1]:.1f}" for x, value in zip(xs, row)
        )
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{coords}"/>')
    for index, (name, _row, color) in enumerate(series):
        column = index % 7
        row_index = index // 7
        x = left + column * 145
        y = height - 48 + row_index * 22
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x + 28}" y2="{y}" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{x + 34}" y="{y + 4}" font-size="14" fill="#1c1a17">{name}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def trajectory_svg(outcomes: dict[str, tuple[SeedOutcome, ...]]) -> str:
    lags = list(range(-10, 31))
    series = []
    for group in DECISIVE_GROUPS:
        means = _mean_lags(outcomes[group])
        series.append((DECISIVE_LABEL[group], [means.get(lag, 0.0) for lag in lags], LINE_COLOR[group]))
    return _polyline_svg("Schritt relativ zum Wechsel", "Radius", [float(lag) for lag in lags], series)


def hormone_svg(outcomes: tuple[SeedOutcome, ...]) -> str:
    means = _mean_hormones(outcomes)
    xs = [float(index + 1) for index in range(len(means))]
    names = ("D", "N", "S", "A", "C")
    series = [
        (name, [row[index] for row in means], LINE_COLOR[name]) for index, name in enumerate(names)
    ]
    return _polyline_svg("Schritt", "Zustand", xs, series)


def _block_lines(result: SetupResult, fixed: str, adaptive: str) -> tuple[list[str], int, int]:
    lines = [
        f"## {result.setup.title}",
        "",
        f"Beste feste Temperatur nach dem Regime-Score: {DECISIVE_LABEL[fixed]}. "
        f"Beste adaptive Regel: {DECISIVE_LABEL[adaptive]}.",
        "",
        "| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Regime | Erholung |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for group in DECISIVE_GROUPS:
        summary = next(item for item in result.summaries if item.group == group)
        lines.append(
            "| {name} | {radius:.6f} | {steps:.2f} | {death:.4f} | {budget:.2f} | {regime:.6f} | {recovery:.2f} |".format(
                name=DECISIVE_LABEL[group],
                radius=summary.radius_mean,
                steps=summary.steps_mean,
                death=summary.death_rate,
                budget=summary.budget_mean,
                regime=statistics.mean(item.regime_score for item in result.outcomes[group]),
                recovery=statistics.mean(item.recovery for item in result.outcomes[group]),
            )
        )
    lines.extend(["", "| Kontrast | Maß | Differenz | 95-%-Intervall | Schlag |", "| --- | --- | --- | --- | --- |"])
    wins = {fixed: 0, adaptive: 0}
    opponents = (
        (fixed, f"H−{DECISIVE_LABEL[fixed]}", True),
        (adaptive, f"H−{DECISIVE_LABEL[adaptive]}", True),
        ("HN", "H−(H−N)", False),
        ("HA", "H−(H−A)", False),
        ("HS", "H−(H−S)", False),
    )
    left = result.outcomes["H"]
    for opponent, name, counts in opponents:
        right = result.outcomes[opponent]
        for metric in DECISIVE_METRICS:
            diffs = [_metric(a, metric) - _metric(b, metric) for a, b in zip(left, right)]
            point, low, high = paired_interval(diffs)
            hit = favorable(metric, low, high)
            if counts and hit:
                wins[opponent] += 1
            mark = "ja" if hit else "nein"
            digits = DIGITS[metric]
            lines.append(
                f"| {name} | {metric} | {point:.{digits}f} | [{low:.{digits}f}, {high:.{digits}f}] | {mark} |"
            )
    lines.append("")
    return lines, wins[fixed], wins[adaptive]


def render_decisive(blocks: list[SetupResult]) -> tuple[str, str, str]:
    parts = [
        "# Entscheidender Vergleich",
        "",
        "Das Vorab-Kriterium steht in `criterion.md` und ist danach nicht geändert worden. "
        "Energie-Regel aus, Modus opposed, Obergrenze 200, n=5, Startbudget 5000, Kosten 97, tokens_per_unit 70835. "
        "H und die Ablationen nutzen die Basis 0.45. P nutzt 0.3.",
        "",
    ]
    supported = True
    for result in blocks:
        fixed = _best_by_regime(result.outcomes, FIXED_GROUPS)
        adaptive = _best_by_regime(result.outcomes, ADAPTIVE_GROUPS)
        lines, fixed_wins, adaptive_wins = _block_lines(result, fixed, adaptive)
        parts.extend(lines)
        parts.append(
            f"Schläge gegen die beste feste Temperatur: {fixed_wins} von 6. "
            f"Schläge gegen die beste adaptive Regel: {adaptive_wins} von 6."
        )
        parts.append("")
        if fixed_wins < 3 or adaptive_wins < 3:
            supported = False
    parts.append("Urteil: gestützt." if supported else "Urteil: nicht gestützt.")
    parts.append("")
    test = blocks[0]
    return "\n".join(parts), trajectory_svg(test.outcomes), hormone_svg(test.outcomes["H"])


def write_decisive(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    blocks = []
    for title, seeds in (
        ("Test, Seeds 4000 bis 4199", tuple(range(4000, 4200))),
        ("Replikation, Seeds 5000 bis 5199", tuple(range(5000, 5200))),
    ):
        blocks.append(evaluate(decisive_setup(seeds, title)))
    markdown, trajectories, hormones = render_decisive(blocks)
    (directory / "group-comparison.md").write_text(markdown, encoding="utf-8")
    (directory / "group-trajectories.svg").write_text(trajectories, encoding="utf-8")
    (directory / "hormone-decay.svg").write_text(hormones, encoding="utf-8")


def main() -> None:
    write_decisive(Path("docs/results"))


if __name__ == "__main__":
    main()
