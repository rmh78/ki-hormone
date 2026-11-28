"""Replikation auf frischen Seeds und Ablationen von N, A und S.

Die Maße und Kontraste stehen fest, bevor die Tabelle entsteht.
D und C bleiben ohne Hebel.
"""

from __future__ import annotations

from pathlib import Path

from ki_hormone.compare import (
    BOOTSTRAP_HIGH,
    BOOTSTRAP_LOW,
    BOOTSTRAP_SEED,
    DIGITS,
    Setup,
    SetupResult,
    _num,
    alive_fraction,
    evaluate,
    survival_svg,
)

REPLICATION_GROUPS = ("H", "P", "K", "HN", "HA", "HS")
REPLICATION_CONTRASTS = (
    ("H", "P", "H−P"),
    ("H", "HN", "H−(H−N)"),
    ("H", "HA", "H−(H−A)"),
    ("H", "HS", "H−(H−S)"),
)
REPLICATION_SEEDS = tuple(range(2000, 2200))
LABELS = {"H": "H", "P": "P", "K": "K", "HN": "H−N", "HA": "H−A", "HS": "H−S"}


def replication() -> Setup:
    return Setup(
        "Replikation",
        REPLICATION_SEEDS,
        150,
        5,
        5000,
        97,
        70835,
        REPLICATION_GROUPS,
        REPLICATION_CONTRASTS,
    )


def render_replication(result: SetupResult) -> str:
    lines = [
        "# Replikation und Ablationen",
        "",
        (
            "Seeds 2000 bis 2199. Startbudget 5000, Schrittkosten 97, "
            "tokens_per_unit 70835, Obergrenze 150, n=5. "
            "H−N liest N als 0.5, H−A liest A als 0.5, H−S liest S als 0.5. "
            "Sonst lesen sie wie H. D und C bekommen keinen Hebel. "
            "Die Maße sind bester bestätigter Held-out-Radius, überlebte Schritte, "
            "Todesanteil und Endbudget. Dazu je Gruppe die mittlere Anzahl der "
            "Geduld-Neustarts und die mittlere Streuung. Die Streuung ist die "
            "Stichprobenstreuung. Kontraste sind H minus P, H minus H−N, "
            "H minus H−A und H minus H−S. Das 95-%-Intervall kommt aus 10000 "
            f"Bootstrap-Ziehungen mit Seed {BOOTSTRAP_SEED}, Grenzen an den sortierten "
            f"Indizes {BOOTSTRAP_LOW} und {BOOTSTRAP_HIGH}. "
            "Die Überlebenskurve steht in `survival-replication.svg`. "
            "Weitere Maße und Kontraste sind nicht enthalten."
        ),
        "",
        "| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Neustarts | Streuung |",
        "| --- | --- | --- | --- | --- | --- | --- |",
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
        shown.append(f"{row.restart_mean:.2f} ± {row.restart_stdev:.2f}")
        shown.append(f"{row.sigma_mean:.5f} ± {row.sigma_stdev:.5f}")
        lines.append(f"| {LABELS[row.group]} | " + " | ".join(shown) + " |")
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
    result = evaluate(replication())
    curves = {
        LABELS[group]: alive_fraction(result.outcomes[group], result.setup.steps)
        for group in REPLICATION_GROUPS
    }
    return render_replication(result), survival_svg(curves)


def write_report(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    markdown, graphic = render_reports()
    (directory / "replication.md").write_text(markdown, encoding="utf-8")
    (directory / "survival-replication.svg").write_text(graphic, encoding="utf-8")


def main() -> None:
    write_report(Path("docs/results"))


if __name__ == "__main__":
    main()
