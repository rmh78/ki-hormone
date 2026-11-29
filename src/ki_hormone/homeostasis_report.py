"""Ein lokaler Lauf und die Hormonverläufe mit Abbau.

Der Lauf ist Gruppe H, ohne Regime, mit genug Budget, dass der Tod den
Verlauf nicht abschneidet. Die Schrittkosten bleiben 97, damit Cortisol den
fallenden Kontostand sieht.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from ki_hormone.events import EventLog
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.simulation import RunConfig, run_simulation

DEMO_SEED = 42
DEMO_STEPS = 120
NAMES = ("d", "n", "s", "a", "c")
LABELS = {"d": "D", "n": "N", "s": "S", "a": "A", "c": "C"}
COLORS = {
    "d": "#1a5276",
    "n": "#7b241c",
    "s": "#196f3d",
    "a": "#6c3483",
    "c": "#b9770e",
}


def demo_series(seed: int = DEMO_SEED, steps: int = DEMO_STEPS) -> dict[str, list[float]]:
    collected: list[dict] = []
    with tempfile.TemporaryDirectory() as directory:
        log = EventLog(Path(directory) / "run.jsonl", "homeostasis")
        log.listen(collected.append)
        try:
            run_simulation(
                RunConfig(
                    n=5,
                    seed=seed,
                    steps=steps,
                    budget_tokens=20_000,
                    local_step_cost=97,
                    tokens_per_unit=70_835,
                    group="H",
                ),
                log,
                LocalImprovementGenerator(),
            )
        finally:
            log.close()
    series = {name: [] for name in NAMES}
    for event in collected:
        if event.get("type") != "hormone_state":
            continue
        payload = event["payload"]
        for name in NAMES:
            series[name].append(float(payload[name]))
    return series


def longest_edge_run(values: list[float], edge: float = 0.02) -> int:
    """Längste Folge von Werten, die höchstens `edge` von 0 oder von 1 entfernt sind."""
    best = current = 0
    for value in values:
        if value <= edge or value >= 1.0 - edge:
            current += 1
            best = max(best, current)
        else:
            current = 0
    return best


def trajectory_svg(series: dict[str, list[float]]) -> str:
    width = 800
    height = 480
    left, top, right, bottom = 64, 36, 24, 88
    plot_w = width - left - right
    plot_h = height - top - bottom
    length = max(len(series[name]) for name in NAMES)
    span = max(length - 1, 1)

    def point(step: int, value: float) -> tuple[float, float]:
        x = left + plot_w * step / span
        y = top + plot_h * (1.0 - value)
        return x, y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f4ee"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#1c1a17"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#1c1a17"/>',
    ]
    for value, label in ((0.0, "0"), (0.5, "0.5"), (1.0, "1")):
        _x, y = point(0, value)
        parts.append(f'<line x1="{left - 4}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="13" fill="#1c1a17">{label}</text>'
        )
    for step in (0, 40, 80, 120):
        if step > span:
            continue
        x, y = point(step, 0.0)
        parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 4:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y + 20:.1f}" text-anchor="middle" font-size="13" fill="#1c1a17">{step}</text>'
        )
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 52}" text-anchor="middle" font-size="15" fill="#1c1a17">Schritt</text>'
    )
    parts.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="15" fill="#1c1a17" transform="rotate(-90 18 {top + plot_h / 2:.1f})">Zustand</text>'
    )
    for name in NAMES:
        coords = " ".join(
            f"{point(step, value)[0]:.1f},{point(step, value)[1]:.1f}"
            for step, value in enumerate(series[name])
        )
        parts.append(
            f'<polyline fill="none" stroke="{COLORS[name]}" stroke-width="2" points="{coords}"/>'
        )
    legend_y = height - 24
    for index, name in enumerate(NAMES):
        x = left + index * 90
        parts.append(
            f'<line x1="{x}" y1="{legend_y}" x2="{x + 28}" y2="{legend_y}" stroke="{COLORS[name]}" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{x + 34}" y="{legend_y + 4}" font-size="14" fill="#1c1a17">{LABELS[name]}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
