"""Deterministischer Prüfer für gleich große Kreise im Einheitsquadrat.

Der erreichte gemeinsame Radius ist das Minimum aus den Randabständen
und den halben Paarabständen. Verstöße werden gegen einen Referenzradius
gezählt. Die Toleranz ist fest.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

TOLERANCE = 1e-9
EDGES = ("left", "right", "bottom", "top")


class VerifierInputError(ValueError):
    """Die Eingabe ist keine Lage, die der Prüfer bewerten darf."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class Overlap:
    i: int
    j: int
    error: float


@dataclass(frozen=True)
class BoundaryViolation:
    index: int
    edge: str
    error: float


@dataclass(frozen=True)
class Verdict:
    n: int
    valid: bool
    achieved_radius: float
    overlaps: tuple[Overlap, ...]
    boundary_violations: tuple[BoundaryViolation, ...]
    tolerance: float
    reference_radius: float


def _edge_clearance(x: float, y: float, edge: str) -> float:
    if edge == "left":
        return x
    if edge == "right":
        return 1.0 - x
    if edge == "bottom":
        return y
    if edge == "top":
        return 1.0 - y
    raise VerifierInputError("bad_edge")


def achieved_radius(centers: list[tuple[float, float]]) -> float:
    """Größter gemeinsamer Radius. Negativ, wenn ein Punkt außerhalb liegt."""
    radius = math.inf
    for x, y in centers:
        radius = min(radius, x, y, 1.0 - x, 1.0 - y)
    for i in range(len(centers)):
        xi, yi = centers[i]
        for j in range(i + 1, len(centers)):
            xj, yj = centers[j]
            distance = math.hypot(xi - xj, yi - yj)
            radius = min(radius, distance / 2.0)
    return radius


def verify(
    n: int,
    centers: list[tuple[float, float]],
    *,
    reference_radius: float | None = None,
    tolerance: float = TOLERANCE,
) -> Verdict:
    """Prüfe n Mittelpunkte. Wirft VerifierInputError statt eines Radius."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise VerifierInputError("n_invalid")
    if len(centers) != n:
        raise VerifierInputError("count_mismatch")
    parsed: list[tuple[float, float]] = []
    for point in centers:
        if len(point) != 2:
            raise VerifierInputError("bad_point")
        x, y = point
        if isinstance(x, bool) or isinstance(y, bool):
            raise VerifierInputError("non_finite")
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            raise VerifierInputError("non_finite")
        xf, yf = float(x), float(y)
        if not math.isfinite(xf) or not math.isfinite(yf):
            raise VerifierInputError("non_finite")
        parsed.append((xf, yf))

    radius = achieved_radius(parsed)
    valid = radius >= -tolerance
    if reference_radius is None:
        ref = radius if radius > 0.0 else 0.0
    else:
        if not isinstance(reference_radius, (int, float)) or isinstance(reference_radius, bool):
            raise VerifierInputError("bad_reference")
        if not math.isfinite(reference_radius) or reference_radius < 0.0:
            raise VerifierInputError("bad_reference")
        ref = float(reference_radius)

    overlaps: list[Overlap] = []
    limit = 2.0 * ref - tolerance
    for i in range(n):
        xi, yi = parsed[i]
        for j in range(i + 1, n):
            xj, yj = parsed[j]
            distance = math.hypot(xi - xj, yi - yj)
            if distance < limit:
                overlaps.append(Overlap(i, j, 2.0 * ref - distance))

    boundary: list[BoundaryViolation] = []
    edge_limit = ref - tolerance
    for index, (x, y) in enumerate(parsed):
        for edge in EDGES:
            clearance = _edge_clearance(x, y, edge)
            if clearance < edge_limit:
                boundary.append(BoundaryViolation(index, edge, ref - clearance))

    return Verdict(
        n=n,
        valid=valid,
        achieved_radius=radius,
        overlaps=tuple(overlaps),
        boundary_violations=tuple(boundary),
        tolerance=tolerance,
        reference_radius=ref,
    )
