"""Zwei Regime. Der Prüfer bewertet im zweiten die um den Mittelpunkt gestreckte Lage.

Regime 0 ist das Einheitsquadrat. Regime 1 streckt jeden Mittelpunkt mit Faktor 2
vom Punkt (0.5, 0.5) weg. Der lokale Erzeuger sieht die Streckung nicht und
bekommt keinen Wechselhinweis. Der Versatz der Wechsel verbraucht den Zufallsstrom
des Laufs nicht.
"""

from __future__ import annotations

import math
import statistics
from random import Random

from ki_hormone.verifier import achieved_radius

STRETCH = 2.0
PERIOD = 40
PHASE_SPAN = 10
PHASE_SALT = 50_003
RECOVERY_LEVEL = 0.8
TRACE_BEFORE = 10
TRACE_AFTER = 30
# Ergebnis der Suche auf den Kalibrier-Seeds 1000 bis 1099, Obergrenze 200, Gruppe K.
REGIME_TOKENS_PER_UNIT = 110042
Point = tuple[float, float]


def stretch(centers: list[Point], regime: int) -> list[Point]:
    """Regime 0 lässt die Punkte stehen. Regime 1 streckt sie mit Faktor 2."""
    if regime == 0:
        return [(float(x), float(y)) for x, y in centers]
    if regime != 1:
        raise ValueError("regime must be 0 or 1")
    return [
        (0.5 + (float(x) - 0.5) * STRETCH, 0.5 + (float(y) - 0.5) * STRETCH) for x, y in centers
    ]


def regime_radius(centers: list[Point], regime: int) -> float:
    """Radius, den der Prüfer für dieses Regime feststellt."""
    if regime == 0:
        return achieved_radius([(float(x), float(y)) for x, y in centers])
    return achieved_radius(stretch(centers, regime))


# Festgelegt nach den Iterationen in docs/results/opposed-calibration.md.
# Regime 0: logistische Breite 0.2, beste Gittertemperatur 0.3.
# Regime 1: Raster 0.28, beste Gittertemperatur 1.0.
OPPOSED_WIDTH = 0.2
OPPOSED_CELL = 0.28
# Die Potenz bleibt nur als Name für ältere Aufrufe. Regime 1 nutzt das Raster.
OPPOSED_POWER = OPPOSED_CELL


def opposed_axis(value: float, power: float) -> float:
    """Potenz mit Vorzeichen. Negative Koordinaten bleiben außerhalb des Quadrats."""
    magnitude = abs(value) ** power
    return -magnitude if value < 0.0 else magnitude


def opposed_low(value: float, width: float = OPPOSED_WIDTH) -> float:
    """Logistische Stauchung um 0.5. Die Steigung dort ist 1 / (4 * width)."""
    z = (value - 0.5) / width
    if z > 40.0:
        return 1.0
    if z < -40.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def opposed_high(value: float, cell: float = OPPOSED_CELL) -> float:
    """Nächstes Vielfache des Rasters, danach auf das Quadrat beschnitten."""
    snapped = round(float(value) / cell) * cell
    if snapped < 0.0:
        return 0.0
    if snapped > 1.0:
        return 1.0
    return snapped


def opposed_centers(
    centers: list[Point],
    regime: int,
    power: float = OPPOSED_POWER,
    width: float = OPPOSED_WIDTH,
) -> list[Point]:
    """Regime 0 staucht um die Mitte. Regime 1 legt die Punkte auf ein Raster."""
    if regime == 0:
        return [(opposed_low(float(x), width), opposed_low(float(y), width)) for x, y in centers]
    if regime != 1:
        raise ValueError("regime must be 0 or 1")
    return [(opposed_high(float(x), power), opposed_high(float(y), power)) for x, y in centers]


def opposed_radius(
    centers: list[Point],
    regime: int,
    power: float = OPPOSED_POWER,
    width: float = OPPOSED_WIDTH,
) -> float:
    return achieved_radius(opposed_centers(centers, regime, power, width))


def phase_offset(seed: int) -> int:
    """Ganze Zahl von −10 bis 10. Der Strom gehört nur dem Zeitplan."""
    return Random(seed + PHASE_SALT).randint(-PHASE_SPAN, PHASE_SPAN)


def switch_steps(seed: int, horizon: int) -> tuple[int, ...]:
    """Erster Wechsel bei 40 plus Versatz, danach alle 40 Schritte."""
    if horizon < 1:
        return ()
    step = PERIOD + phase_offset(seed)
    found: list[int] = []
    while step <= horizon:
        if step >= 1:
            found.append(step)
        step += PERIOD
    return tuple(found)


def mean_regime_score(events: list[dict]) -> float:
    """Mittel des Bestwerts am Ende jedes ausgeführten Schritts."""
    values = []
    for event in events:
        if event.get("type") != "hormone_state":
            continue
        radius = event.get("payload", {}).get("best_radius")
        if isinstance(radius, bool) or not isinstance(radius, (int, float)):
            continue
        values.append(float(radius))
    if not values:
        return 0.0
    return statistics.mean(values)


def recovery_times(events: list[dict], horizon: int) -> list[float]:
    """Schritte nach einem Wechsel bis 80 Prozent des Vor-Wechsel-Werts.

    Ein Wechsel ohne positiven Vorwert zählt nicht. Ist der neu bewertete
    Wert schon auf dem Ziel, ist die Zeit 0. Sonst läuft die Uhr bis zum
    Ziel, höchstens bis zum nächsten Wechsel oder bis zur Obergrenze.
    Schritte nach dem Tod zählen bis zu dieser Grenze mit, damit ein früher
    Tod nicht wie eine schnelle Erholung aussieht.
    """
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
    switches = [event for event in events if event.get("type") == "regime_changed"]
    times: list[float] = []
    for index, event in enumerate(switches):
        payload = event.get("payload", {})
        previous = payload.get("previous_radius")
        if isinstance(previous, bool) or not isinstance(previous, (int, float)) or previous <= 0:
            continue
        start = payload.get("step")
        if isinstance(start, bool) or not isinstance(start, int):
            continue
        target = RECOVERY_LEVEL * float(previous)
        revalued = payload.get("radius")
        if isinstance(revalued, (int, float)) and not isinstance(revalued, bool) and float(revalued) + 1e-12 >= target:
            times.append(0.0)
            continue
        if index + 1 < len(switches):
            nxt = int(switches[index + 1]["payload"]["step"])
        else:
            nxt = horizon + 1
        window = float(nxt - start)
        found: float | None = None
        for offset, step in enumerate(range(start, nxt), start=1):
            if step not in by_step:
                found = window
                break
            if by_step[step] + 1e-12 >= target:
                found = float(offset)
                break
        times.append(window if found is None else found)
    return times


def recovery_time(events: list[dict], horizon: int) -> float:
    """Mittel je Seed. Ohne auswertbaren Wechsel gilt die Obergrenze."""
    times = recovery_times(events, horizon)
    if not times:
        return float(horizon)
    return statistics.mean(times)


def hormone_trace(events: list[dict]) -> tuple[tuple[int, float, float], ...]:
    """N und A von 10 Schritten vor bis 30 Schritte nach jedem Wechsel."""
    by_step: dict[int, tuple[float, float]] = {}
    for event in events:
        if event.get("type") != "hormone_state":
            continue
        payload = event.get("payload", {})
        step = payload.get("step")
        n_value = payload.get("n")
        a_value = payload.get("a")
        if isinstance(step, bool) or not isinstance(step, int):
            continue
        if isinstance(n_value, bool) or not isinstance(n_value, (int, float)):
            continue
        if isinstance(a_value, bool) or not isinstance(a_value, (int, float)):
            continue
        by_step[step] = (float(n_value), float(a_value))
    rows: list[tuple[int, float, float]] = []
    for event in events:
        if event.get("type") != "regime_changed":
            continue
        start = event.get("payload", {}).get("step")
        if isinstance(start, bool) or not isinstance(start, int):
            continue
        for lag in range(-TRACE_BEFORE, TRACE_AFTER + 1):
            sample = by_step.get(start + lag)
            if sample is None:
                continue
            rows.append((lag, sample[0], sample[1]))
    return tuple(rows)


def hormone_svg(by_lag: dict[int, tuple[float, float]]) -> str:
    """Mittleres N und A um den Wechsel. Achsen von −10 bis 30 und von 0 bis 1."""
    width = 800
    height = 480
    left, top, right, bottom = 64, 36, 24, 72
    plot_w = width - left - right
    plot_h = height - top - bottom
    x0, x1 = -TRACE_BEFORE, TRACE_AFTER
    span = x1 - x0

    def point(lag: int, value: float) -> tuple[float, float]:
        x = left + plot_w * (lag - x0) / span
        y = top + plot_h * (1.0 - value)
        return x, y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f4ee"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#1c1a17"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#1c1a17"/>',
    ]
    for value, label in ((0.0, "0"), (0.5, "0.5"), (1.0, "1")):
        _x, y = point(x0, value)
        parts.append(f'<line x1="{left - 4}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="13" fill="#1c1a17">{label}</text>'
        )
    zero_x, axis_y = point(0, 0.0)
    parts.append(
        f'<line x1="{zero_x:.1f}" y1="{top}" x2="{zero_x:.1f}" y2="{top + plot_h}" stroke="#7b241c" stroke-dasharray="4 3"/>'
    )
    for lag in (-10, 0, 10, 20, 30):
        x, y = point(lag, 0.0)
        parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 4:.1f}" stroke="#1c1a17"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y + 20:.1f}" text-anchor="middle" font-size="13" fill="#1c1a17">{lag}</text>'
        )
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 28}" text-anchor="middle" font-size="15" fill="#1c1a17">Schritt relativ zum Wechsel</text>'
    )
    parts.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="15" fill="#1c1a17" transform="rotate(-90 18 {top + plot_h / 2:.1f})">Zustand</text>'
    )
    colors = {"N": "#1a5276", "A": "#6c3483"}
    for index, name in enumerate(("N", "A")):
        lags = [lag for lag in range(x0, x1 + 1) if lag in by_lag]
        coords = " ".join(
            f"{point(lag, by_lag[lag][index])[0]:.1f},{point(lag, by_lag[lag][index])[1]:.1f}" for lag in lags
        )
        if coords:
            parts.append(
                f'<polyline fill="none" stroke="{colors[name]}" stroke-width="2" points="{coords}"/>'
            )
        legend_x = left + index * 120
        legend_y = height - 8
        parts.append(
            f'<line x1="{legend_x}" y1="{legend_y - 4}" x2="{legend_x + 28}" y2="{legend_y - 4}" stroke="{colors[name]}" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{legend_x + 34}" y="{legend_y}" font-size="14" fill="#1c1a17">{name}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
