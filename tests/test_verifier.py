import math

import pytest

from ki_hormone.verifier import TOLERANCE, VerifierInputError, verify


def grid(k: int) -> tuple[list[tuple[float, float]], float]:
    radius = 1.0 / (2.0 * k)
    centers = []
    for row in range(k):
        for col in range(k):
            centers.append((radius + col * 2.0 * radius, radius + row * 2.0 * radius))
    return centers, radius


def test_tolerance_is_fixed():
    assert TOLERANCE == 1e-9


def test_square_grids_are_valid_with_exact_radius():
    for k, expected in ((1, 0.5), (2, 0.25), (4, 0.125)):
        centers, radius = grid(k)
        verdict = verify(k * k, centers)
        assert verdict.valid
        assert verdict.achieved_radius == expected
        assert verdict.overlaps == ()
        assert verdict.boundary_violations == ()
        assert radius == expected


def test_three_by_three_grid():
    centers, radius = grid(3)
    verdict = verify(9, centers)
    assert verdict.valid
    assert verdict.achieved_radius == pytest.approx(1.0 / 6.0)
    assert verdict.overlaps == ()
    assert verdict.boundary_violations == ()
    assert radius == pytest.approx(verdict.achieved_radius)


def test_center_outside_is_invalid_and_reports_the_edge():
    centers = [(-0.2, 0.5), (0.5, 0.5), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]
    verdict = verify(5, centers, reference_radius=0.0)
    assert verdict.achieved_radius == pytest.approx(-0.2)
    assert verdict.valid is False
    assert verdict.boundary_violations[0].index == 0
    assert verdict.boundary_violations[0].edge == "left"
    assert verdict.boundary_violations[0].error == pytest.approx(0.2)


def test_overlap_error_and_exact_contact():
    touching = verify(2, [(0.3, 0.5), (0.7, 0.5)], reference_radius=0.2)
    assert touching.overlaps == ()
    gap = 3e-9
    overlapping = verify(2, [(0.3, 0.5), (0.7 - gap, 0.5)], reference_radius=0.2)
    assert len(overlapping.overlaps) == 1
    assert overlapping.overlaps[0].i == 0
    assert overlapping.overlaps[0].j == 1
    assert overlapping.overlaps[0].error == pytest.approx(gap)


def test_tolerance_boundary_for_an_edge():
    reference = 0.2
    inside = verify(1, [(reference - TOLERANCE, 0.5)], reference_radius=reference)
    assert inside.boundary_violations == ()
    outside = verify(1, [(reference - 2 * TOLERANCE, 0.5)], reference_radius=reference)
    assert len(outside.boundary_violations) == 1
    assert outside.boundary_violations[0].edge == "left"
    assert outside.boundary_violations[0].error == pytest.approx(2 * TOLERANCE)


def test_corner_and_pair_order_is_stable():
    centers = [(-0.1, -0.2), (1.3, 1.15), (0.2, 0.2)]
    verdict = verify(3, centers, reference_radius=0.05)
    edges = [(item.index, item.edge) for item in verdict.boundary_violations]
    assert edges == [
        (0, "left"),
        (0, "bottom"),
        (1, "right"),
        (1, "top"),
    ]
    pairs = [(item.i, item.j) for item in verdict.overlaps]
    assert pairs == sorted(pairs)


def test_same_input_is_identical():
    centers = [(0.2, 0.3), (0.7, 0.4), (0.4, 0.8), (0.15, 0.7), (0.85, 0.2)]
    assert verify(5, centers, reference_radius=0.1) == verify(5, centers, reference_radius=0.1)


def test_default_reference_uses_achieved_radius():
    centers, radius = grid(2)
    verdict = verify(4, centers)
    assert verdict.reference_radius == radius
    assert verdict.overlaps == ()


def test_rejects_bad_inputs():
    with pytest.raises(VerifierInputError) as count:
        verify(2, [(0.5, 0.5)])
    assert count.value.code == "count_mismatch"
    with pytest.raises(VerifierInputError) as infinite:
        verify(1, [(math.nan, 0.5)])
    assert infinite.value.code == "non_finite"
    with pytest.raises(VerifierInputError) as zero:
        verify(0, [])
    assert zero.value.code == "n_invalid"
    with pytest.raises(VerifierInputError):
        verify(True, [(0.5, 0.5)])  # type: ignore[arg-type]


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_accepts_n_from_1_to_30(n: int):
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    centers = []
    for index in range(n):
        col = index % cols
        row = index // cols
        x = 0.2 + (0.6 * col / max(cols - 1, 1))
        y = 0.2 + (0.6 * row / max(rows - 1, 1))
        centers.append((x, y))
    first = verify(n, centers)
    second = verify(n, centers)
    assert first.n == n
    assert first == second
    assert math.isfinite(first.achieved_radius)
