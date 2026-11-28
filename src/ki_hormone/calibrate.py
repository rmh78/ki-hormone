"""Sucht tokens_per_unit so, dass Gruppe K auf den Kalibrier-Seeds etwa zur Hälfte überlebt.

Die Vergleichs-Seeds 0 bis 99 bleiben unberührt. Die Suche ist festgelegt, bevor
der Vergleich läuft: Abstand zu 50 Überlebenden von 100, bei Gleichstand der kleinere Wert.
"""

from __future__ import annotations

from pathlib import Path

from ki_hormone.events import EventLog
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.simulation import RunConfig, run_simulation

CALIBRATION_SEEDS = tuple(range(1000, 1100))
TARGET_SURVIVORS = 50
SEARCH_START = 10_000
SEARCH_CAP = 2_000_000
BUDGET = 5000
STEP_COST = 97
STEPS = 150
N = 5

# Der Vergleich liest diese Konstante. Sie ist das Ergebnis der Suche auf den Kalibrier-Seeds.
CALIBRATED_TOKENS_PER_UNIT = 70835


def survivors(
    tokens_per_unit: int,
    seeds: tuple[int, ...] = CALIBRATION_SEEDS,
    *,
    steps: int = STEPS,
    regimes: bool = False,
) -> int:
    """Wie viele Seeds den Lauf abschließen, statt am Konto zu sterben."""
    if isinstance(tokens_per_unit, bool) or not isinstance(tokens_per_unit, int) or tokens_per_unit <= 0:
        raise ValueError("tokens_per_unit must be a positive integer")
    alive = 0
    directory = Path("/tmp")
    for seed in seeds:
        path = directory / f"ki-hormone-cal-{seed}.jsonl"
        log = EventLog(path, f"cal-{seed}")
        finished: dict[str, str] = {}

        def remember(event: dict, box: dict[str, str] = finished) -> None:
            if event["type"] == "run_finished":
                box["reason"] = event["payload"]["reason"]

        log.listen(remember)
        run_simulation(
            RunConfig(
                n=N,
                seed=seed,
                steps=steps,
                budget_tokens=BUDGET,
                tokens_per_unit=tokens_per_unit,
                group="K",
                local_step_cost=STEP_COST,
                regimes=regimes,
            ),
            log,
            LocalImprovementGenerator(),
        )
        log.close()
        path.unlink(missing_ok=True)
        if finished.get("reason") == "completed":
            alive += 1
    return alive


def choose_tokens(counts: dict[int, int], target: int = TARGET_SURVIVORS) -> int:
    """Kleinster Abstand zur Zielzahl. Bei Gleichstand der kleinere tokens_per_unit."""
    if not counts:
        raise ValueError("no candidates")
    return min(counts, key=lambda value: (abs(counts[value] - target), value))


def search(
    seeds: tuple[int, ...] = CALIBRATION_SEEDS,
    *,
    verbose: bool = False,
    steps: int = STEPS,
    regimes: bool = False,
) -> dict[int, int]:
    """Verdoppeln bis zur Hälfte, dann binär bis auf benachbarte ganze Zahlen."""
    counts: dict[int, int] = {}

    def count(value: int) -> int:
        if value not in counts:
            counts[value] = survivors(value, seeds, steps=steps, regimes=regimes)
            if verbose:
                print(f"{value} {counts[value]}", flush=True)
        return counts[value]

    if count(SEARCH_START) >= TARGET_SURVIVORS:
        hi = SEARCH_START
        lo = SEARCH_START
        while True:
            nxt = lo // 2
            if nxt < 1 or nxt == lo:
                break
            if count(nxt) >= TARGET_SURVIVORS:
                hi = nxt
                lo = nxt
            else:
                lo = nxt
                break
        if count(lo) >= TARGET_SURVIVORS:
            return counts
    else:
        lo = SEARCH_START
        hi = SEARCH_START
        while count(hi) < TARGET_SURVIVORS:
            if hi >= SEARCH_CAP:
                raise RuntimeError("calibration stayed below the target")
            nxt = min(SEARCH_CAP, hi * 2)
            if nxt == hi:
                raise RuntimeError("calibration stayed below the target")
            hi = nxt
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if count(mid) < TARGET_SURVIVORS:
            lo = mid
        else:
            hi = mid
    return counts


def _bracket(counts: dict[int, int]) -> tuple[int, int]:
    chosen = choose_tokens(counts)
    below = [value for value, alive in counts.items() if alive < TARGET_SURVIVORS]
    above = [value for value, alive in counts.items() if alive >= TARGET_SURVIVORS]
    other_pool = below if chosen in above else above
    if not other_pool:
        return chosen, chosen
    other = min(other_pool, key=lambda value: (abs(value - chosen), value))
    return chosen, other


def render_calibration(counts: dict[int, int]) -> str:
    chosen, other = _bracket(counts)
    lines = [
        "# Kalibrierung",
        "",
        (
            f"Gruppe K, Seeds {CALIBRATION_SEEDS[0]} bis {CALIBRATION_SEEDS[-1]}, "
            f"Startbudget {BUDGET}, Schrittkosten {STEP_COST}, Obergrenze {STEPS}, n={N}."
        ),
        "",
        (
            "Gewählt ist der positive ganzzahlige `tokens_per_unit` mit dem kleinsten Abstand "
            f"zu {TARGET_SURVIVORS} überlebenden Seeds. Bei gleichem Abstand gilt der kleinere Wert."
        ),
        "",
        f"Gewählt: tokens_per_unit = {chosen}, überlebt {counts[chosen]} von {len(CALIBRATION_SEEDS)}.",
        "",
        f"Nachbar: tokens_per_unit = {other}, überlebt {counts[other]} von {len(CALIBRATION_SEEDS)}.",
        "",
    ]
    return "\n".join(lines)


def render_regime_calibration(counts: dict[int, int]) -> str:
    chosen, other = _bracket(counts)
    lines = [
        "# Kalibrierung der wechselnden Welt",
        "",
        (
            "Gruppe K, Seeds 1000 bis 1099, Startbudget 5000, Schrittkosten 97, "
            "Obergrenze 200, n=5. Regime 0 ist das Einheitsquadrat. Regime 1 streckt "
            "die Mittelpunkte mit Faktor 2. Der erste Wechsel liegt bei Schritt 40 "
            "plus einem Versatz von −10 bis 10, danach alle 40 Schritte."
        ),
        "",
        (
            "Gewählt ist der positive ganzzahlige `tokens_per_unit` mit dem kleinsten Abstand "
            f"zu {TARGET_SURVIVORS} überlebenden Seeds. Bei gleichem Abstand gilt der kleinere Wert."
        ),
        "",
        f"Gewählt: tokens_per_unit = {chosen}, überlebt {counts[chosen]} von {len(CALIBRATION_SEEDS)}.",
        "",
        f"Nachbar: tokens_per_unit = {other}, überlebt {counts[other]} von {len(CALIBRATION_SEEDS)}.",
        "",
    ]
    return "\n".join(lines)


def write_calibration(path: Path, counts: dict[int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_calibration(counts), encoding="utf-8")


def main() -> None:
    counts = search(verbose=True)
    chosen, _other = _bracket(counts)
    write_calibration(Path("docs/results/calibration.md"), counts)
    print(f"tokens_per_unit={chosen} survived={counts[chosen]}")


if __name__ == "__main__":
    main()
