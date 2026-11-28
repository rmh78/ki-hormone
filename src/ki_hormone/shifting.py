"""Vergleich der wechselnden Welt auf den Seeds 3000 bis 3199.

Maße und Kontraste stehen fest, bevor die Tabelle entsteht.
D und C bleiben ohne Hebel.
"""

from __future__ import annotations

import statistics
from pathlib import Path

from ki_hormone.compare import (
    BOOTSTRAP_HIGH,
    BOOTSTRAP_LOW,
    BOOTSTRAP_SEED,
    DIGITS,
    Setup,
    SetupResult,
    _num,
    evaluate,
)
from ki_hormone.regimes import TRACE_AFTER, TRACE_BEFORE, hormone_svg
from ki_hormone.regimes import REGIME_TOKENS_PER_UNIT

SHIFT_GROUPS = ("H", "P", "K", "HN", "HA")
SHIFT_CONTRASTS = (
    ("H", "P", "H−P"),
    ("H", "K", "H−K"),
    ("P", "K", "P−K"),
    ("H", "HA", "H−(H−A)"),
    ("H", "HN", "H−(H−N)"),
)
SHIFT_METRICS = ("Radius", "Schritte", "Todesanteil", "Endbudget", "Regime", "Erholung")
SHIFT_SEEDS = tuple(range(3000, 3200))
LABELS = {"H": "H", "P": "P", "K": "K", "HN": "H−N", "HA": "H−A"}


def shifting() -> Setup:
    return Setup(
        "Wechsel",
        SHIFT_SEEDS,
        200,
        5,
        5000,
        97,
        REGIME_TOKENS_PER_UNIT,
        SHIFT_GROUPS,
        SHIFT_CONTRASTS,
        True,
        SHIFT_METRICS,
    )


def _means(result: SetupResult) -> dict[int, tuple[float, float]]:
    buckets: dict[int, list[tuple[float, float]]] = {
        lag: [] for lag in range(-TRACE_BEFORE, TRACE_AFTER + 1)
    }
    for outcome in result.outcomes["H"]:
        for lag, n_value, a_value in outcome.trace:
            buckets[lag].append((n_value, a_value))
    return {
        lag: (statistics.mean(item[0] for item in rows), statistics.mean(item[1] for item in rows))
        for lag, rows in buckets.items()
        if rows
    }


def render_shifting(result: SetupResult) -> str:
    lines = [
        "# Wechselnde Welt",
        "",
        (
            "Seeds 3000 bis 3199. Startbudget 5000, Schrittkosten 97, "
            f"tokens_per_unit {REGIME_TOKENS_PER_UNIT}, Obergrenze 200, n=5. "
            "Regime 0 ist das Einheitsquadrat. Regime 1 streckt die Mittelpunkte "
            "mit Faktor 2 um (0.5, 0.5); der Prüfer bewertet diese Lage. "
            "Der erste Wechsel liegt bei Schritt 40 plus einem Versatz von −10 bis 10, "
            "danach alle 40 Schritte. Der Versatz kommt aus Random(seed + 50003) "
            "und steht nicht im Prompt. Nahrung und Held-out nutzen das aktuelle Regime. "
            "Der Bestwert wird beim Wechsel neu bewertet. "
            "Der Regime-Score ist der Mittelwert des Bestwerts am Ende jedes ausgeführten Schritts. "
            "Die Erholung ist die Zahl der Schritte nach einem Wechsel, bis 80 Prozent "
            "des Vor-Wechsel-Werts wieder erreicht sind, höchstens bis zum nächsten Wechsel "
            "oder bis zur Obergrenze. Ohne auswertbaren Wechsel gilt die Obergrenze. "
            "Kontraste sind H minus P, H minus K, P minus K, H minus H−A und H minus H−N. "
            "Das 95-%-Intervall kommt aus 10000 "
            f"Bootstrap-Ziehungen mit Seed {BOOTSTRAP_SEED}, Grenzen an den sortierten "
            f"Indizes {BOOTSTRAP_LOW} und {BOOTSTRAP_HIGH}. "
            "D und C haben keinen Hebel. N und A um die Wechsel stehen in `regime-hormones.svg`. "
            "Weitere Maße und Kontraste sind nicht enthalten."
        ),
        "",
        "| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Regime | Erholung |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for group in SHIFT_GROUPS:
        rows = result.outcomes[group]
        cells = {
            "Radius": [item.radius for item in rows],
            "Schritte": [float(item.steps) for item in rows],
            "Todesanteil": [1.0 if item.died else 0.0 for item in rows],
            "Endbudget": [float(item.end_budget) for item in rows],
            "Regime": [item.regime_score for item in rows],
            "Erholung": [item.recovery for item in rows],
        }
        shown = [
            f"{_num(statistics.mean(values), DIGITS[name])} ± {_num(statistics.stdev(values), DIGITS[name])}"
            for name, values in cells.items()
        ]
        lines.append(f"| {LABELS[group]} | " + " | ".join(shown) + " |")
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
    return "\n".join(lines) + "\n"


def render_reports() -> tuple[str, str]:
    result = evaluate(shifting())
    return render_shifting(result), hormone_svg(_means(result))


def write_report(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    markdown, graphic = render_reports()
    (directory / "regime-comparison.md").write_text(markdown, encoding="utf-8")
    (directory / "regime-hormones.svg").write_text(graphic, encoding="utf-8")


def main() -> None:
    write_report(Path("docs/results"))


if __name__ == "__main__":
    main()
