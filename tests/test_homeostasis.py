"""Abbau zum Grundwert und Noradrenalin aus der Überraschung."""

from pathlib import Path

import pytest

from ki_hormone.homeostasis_report import (
    DEMO_SEED,
    NAMES,
    demo_series,
    longest_edge_run,
    trajectory_svg,
)
from ki_hormone.hormones import Homeostasis, HormoneState, decay_rate

ROOT = Path(__file__).parents[1]


def test_half_life_halves_the_distance_to_one_half():
    assert decay_rate(8) == pytest.approx(1.0 - 2.0 ** (-1.0 / 8))
    state = HormoneState()
    state.n = 1.0
    for _ in range(8):
        state.decay()
    assert state.n == pytest.approx(0.75)


def test_custom_half_life_is_used():
    state = HormoneState(homeostasis=Homeostasis(n=2.0))
    state.n = 0.0
    state.decay()
    state.decay()
    assert state.n == pytest.approx(0.25)
    untouched = HormoneState(homeostasis=Homeostasis(n=2.0))
    untouched.d = 0.0
    untouched.decay()
    assert untouched.d == pytest.approx(0.0 + 0.5 * decay_rate(10))


def test_without_events_every_hormone_returns_to_one_half():
    low = HormoneState()
    high = HormoneState()
    low.d = low.n = low.s = low.a = low.c = 0.0
    high.d = high.n = high.s = high.a = high.c = 1.0
    for _ in range(2000):
        low.decay()
        high.decay()
    for name in ("d", "n", "s", "a", "c"):
        assert getattr(low, name) == pytest.approx(0.5, abs=1e-6)
        assert getattr(high, name) == pytest.approx(0.5, abs=1e-6)


def test_a_zero_ema_is_neutral_only_when_the_error_is_zero():
    neutral = HormoneState()
    neutral.update(
        gain=0.0,
        improved=False,
        holdout_confirmed=None,
        budget=80_000,
        previous_budget=80_000,
        start_budget=100_000,
    )
    assert neutral.n == pytest.approx(0.5)
    surprised = HormoneState()
    surprised.update(
        gain=0.2,
        improved=True,
        holdout_confirmed=None,
        budget=80_000,
        previous_budget=80_000,
        start_budget=100_000,
    )
    assert surprised.n == pytest.approx(0.53)


def test_the_demo_run_does_not_pin_d_n_s_or_a_and_shows_c_at_the_ceiling():
    series = demo_series()
    assert all(len(series[name]) == 120 for name in NAMES)
    for name in ("d", "n", "s", "a"):
        assert longest_edge_run(series[name]) == 0
    # Fallendes Budget gibt C jeden Schritt +0.03. Der Abbau bei 1 zieht nur etwa 0.017.
    assert longest_edge_run(series["c"]) > 24
    assert max(series["c"]) == pytest.approx(1.0)
    graphic = trajectory_svg(series)
    assert graphic == (ROOT / "docs/results/homeostasis.svg").read_text(encoding="utf-8")
    assert ">Schritt</text>" in graphic
    assert ">Zustand</text>" in graphic
    for label in ("D", "N", "S", "A", "C"):
        assert f">{label}</text>" in graphic
    assert DEMO_SEED == 42
