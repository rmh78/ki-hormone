"""Auswahlregel und der festgeschriebene Kalibrierwert."""

from ki_hormone.calibrate import (
    CALIBRATED_TOKENS_PER_UNIT,
    CALIBRATION_SEEDS,
    choose_tokens,
    search,
)


def test_ties_pick_the_smaller_value_and_an_exact_half_wins():
    assert choose_tokens({10: 40, 11: 60}) == 10
    assert choose_tokens({10: 49, 11: 52}) == 10
    assert choose_tokens({10: 40, 11: 55}) == 11
    assert choose_tokens({20: 50, 21: 50}) == 20
    assert set(CALIBRATION_SEEDS).isdisjoint(range(100))
    assert CALIBRATION_SEEDS == tuple(range(1000, 1100))


def test_search_on_the_calibration_seeds_locks_70835():
    counts = search()
    assert choose_tokens(counts) == CALIBRATED_TOKENS_PER_UNIT == 70835
    assert counts[70835] == 50
