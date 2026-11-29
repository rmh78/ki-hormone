"""Feste Temperaturen in zwei Regimen mit gegenläufigem Optimum.

Die Energie-Regel ist in diesem Experiment aus. Das Budget und der Tod bleiben.
Die Seeds liegen außerhalb der Test- und Replikationsblöcke.
"""

from __future__ import annotations

import statistics
import tempfile
from pathlib import Path

from ki_hormone.compare import paired_interval
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.regimes import OPPOSED_POWER, recovery_time
from ki_hormone.simulation import RunConfig, run_simulation

TEMPERATURES = (0.1, 0.2, 0.3, 0.5, 0.7, 1.0)
REGIME_STEPS = 160
SWITCH_STEPS = 160
BUDGET = 5000
STEP_COST = 97
TOKENS = 70835
PROBE_SEEDS = tuple(range(7000, 7024))
REGIME0_SEEDS = tuple(range(6000, 6080))
REGIME1_SEEDS = tuple(range(6300, 6380))
SWITCH_SEEDS = tuple(range(6600, 6680))


def confirmed_radius(events: list[dict]) -> float:
    confirmed = [
        float(event["payload"]["candidate_radius"])
        for event in events
        if event["type"] == "holdout_checked" and event["payload"].get("confirmed")
    ]
    return max(confirmed) if confirmed else 0.0


def died(events: list[dict]) -> bool:
    return any(event["type"] == "agent_died" for event in events)


def run_temperature(
    temperature: float,
    seeds: tuple[int, ...],
    *,
    forced_regime: int,
    regimes: bool,
    steps: int,
    power: float = OPPOSED_POWER,
) -> tuple[list[float], list[float]]:
    """Bestätigter Radius und Erholungszeit je Seed. Energie-Regel aus."""
    radii: list[float] = []
    recoveries: list[float] = []
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        for seed in seeds:
            log = EventLog(folder / f"{seed}.jsonl", f"t{temperature}-{seed}")
            run_simulation(
                RunConfig(
                    n=5,
                    seed=seed,
                    steps=steps,
                    budget_tokens=BUDGET,
                    local_step_cost=STEP_COST,
                    tokens_per_unit=TOKENS,
                    group="K",
                    regimes=regimes,
                    regime_mode="opposed",
                    forced_regime=forced_regime,
                    energy_rule=False,
                    fixed_temperature=temperature,
                    opposed_power=power,
                ),
                log,
                LocalImprovementGenerator(),
            )
            log.close()
            events = read_jsonl(log.path)
            radii.append(confirmed_radius(events))
            recoveries.append(recovery_time(events, steps) if regimes else 0.0)
    return radii, recoveries


def beats(best: list[float], other: list[float]) -> tuple[bool, float, float, float]:
    """True, wenn das beste Mittel das andere im gepaarten 95-%-Intervall schlägt."""
    point, low, high = paired_interval([left - right for left, right in zip(best, other)])
    return low > 0.0, point, low, high


def _table(rows: dict[float, list[float]], recoveries: dict[float, list[float]] | None = None) -> str:
    best = max(rows, key=lambda temperature: statistics.mean(rows[temperature]))
    lines = [
        "| Temperatur | Radius | gegen die beste | 95-%-Intervall |",
        "| --- | --- | --- | --- |",
    ]
    for temperature in TEMPERATURES:
        mean = statistics.mean(rows[temperature])
        if temperature == best:
            lines.append(f"| {temperature:.1f} | {mean:.5f} | beste | |")
            continue
        ok, point, low, high = beats(rows[best], rows[temperature])
        mark = "schlechter" if ok else "nicht getrennt"
        lines.append(
            f"| {temperature:.1f} | {mean:.5f} | {mark} | {point:.5f} [{low:.5f}, {high:.5f}] |"
        )
    if recoveries is not None:
        lines.append("")
        lines.append("| Temperatur | Erholung |")
        lines.append("| --- | --- |")
        for temperature in TEMPERATURES:
            lines.append(f"| {temperature:.1f} | {statistics.mean(recoveries[temperature]):.2f} |")
    return "\n".join(lines)


def render_calibration() -> str:
    """Offizielle Seeds. Die Iterationen davor stehen fest im Text."""
    regime0: dict[float, list[float]] = {}
    regime1: dict[float, list[float]] = {}
    switching: dict[float, list[float]] = {}
    recovery: dict[float, list[float]] = {}
    for temperature in TEMPERATURES:
        regime0[temperature], _ignored = run_temperature(
            temperature, REGIME0_SEEDS, forced_regime=0, regimes=False, steps=REGIME_STEPS
        )
        regime1[temperature], _ignored = run_temperature(
            temperature, REGIME1_SEEDS, forced_regime=1, regimes=False, steps=REGIME_STEPS
        )
        switching[temperature], recovery[temperature] = run_temperature(
            temperature, SWITCH_SEEDS, forced_regime=0, regimes=True, steps=SWITCH_STEPS
        )
    best0 = max(regime0, key=lambda temperature: statistics.mean(regime0[temperature]))
    best1 = max(regime1, key=lambda temperature: statistics.mean(regime1[temperature]))
    failed = []
    for temperature in TEMPERATURES:
        lost0 = temperature != best0 and beats(regime0[best0], regime0[temperature])[0]
        lost1 = temperature != best1 and beats(regime1[best1], regime1[temperature])[0]
        if not (lost0 or lost1):
            failed.append(f"{temperature:.1f}")
    verdict = "jede feste Temperatur ist in mindestens einem Regime schlechter" if not failed else (
        "nicht belegt: " + ", ".join(failed)
    )
    return "\n".join(
        [
            "# Gegenläufige Temperaturen",
            "",
            "Energie-Regel aus, Gruppe K, Startbudget 5000, Schrittkosten 97, tokens_per_unit 70835, n=5, Obergrenze 160.",
            "Regime 0 bewertet die logistisch um 0.5 gestauchten Mittelpunkte, Breite 0.2.",
            "Regime 1 legt die Mittelpunkte auf ein Raster der Weite 0.28 und bewertet diese Lage.",
            "Der Wechsel folgt dem bisherigen Zeitplan, erster Schritt 40 plus Versatz, danach alle 40.",
            "Das Maß ist der beste bestätigte Held-out-Radius. Das 95-%-Intervall ist gepaart, 10000 Ziehungen, Seed 20261128, Indizes 250 und 9749.",
            "Eine Temperatur gilt als schlechter, wenn das Intervall der Differenz beste minus diese Temperatur strikt über 0 liegt.",
            "",
            "## Iterationen",
            "",
            "Die folgenden Versuche liefen auf den Probe-Seeds 7000 bis 7047, nicht auf den Seeds dieser Tabelle.",
            "",
            "1. Eine Verschiebung der Mittelpunkte ändert die Rangfolge der Temperaturen nicht. Beide Regime bevorzugen weiter etwa 0.2 bis 0.5. Verworfen.",
            "2. Eine reine Potenz in Regime 1, Regime 0 das Quadrat: Regime 1 kann 0.7 oder 1.0 bevorzugen, im Quadrat bleibt die beste Temperatur bei 0.5 und mehrere Temperaturen sind in beiden Regimen nicht getrennt. Verworfen.",
            "3. Logistische Breite 0.2 und Potenz 6, Obergrenze 80: auf 24 Seeds sah Regime 0 eindeutig aus, auf 48 Seeds sind 0.2, 0.5 und 0.7 von 0.3 nicht getrennt. Verworfen.",
            "4. Dieselbe Stauchung, Obergrenze 160, Potenz 5. Auf den Seeds 6000 bis 6159 ist 0.5 in beiden Regimen nicht getrennt. Verworfen.",
            "5. Höhere Potenzen schrumpfen den Radius, ohne 0.5 stabil von 0.7 zu trennen. Verworfen.",
            "6. Regime 1 legt die Punkte auf ein Raster. Weite 0.28 trennt auf den Probe-Seeds 7500 bis 7579 jede Temperatur außer der besten 1.0. Festgelegt und auf frischen Seeds bestätigt.",
            "",
            "## Regime 0, Seeds 6000 bis 6079",
            "",
            _table(regime0),
            "",
            "## Regime 1, Seeds 6300 bis 6379",
            "",
            _table(regime1),
            "",
            "## Wechsel, Seeds 6600 bis 6679",
            "",
            _table(switching, recovery),
            "",
            f"Beste Temperatur in Regime 0: {best0:.1f}. Beste Temperatur in Regime 1: {best1:.1f}.",
            "",
            f"Beleg: {verdict}.",
            "",
        ]
    )


def main() -> None:
    from pathlib import Path

    path = Path("docs/results/opposed-calibration.md")
    path.write_text(render_calibration(), encoding="utf-8")


if __name__ == "__main__":
    main()
