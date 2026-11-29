"""Regeln der Gegner und das festgeschriebene Kriterium."""

from pathlib import Path

from ki_hormone.policy import OneFifth, UCB1, policy_view
from ki_hormone.hormones import HormoneState
from ki_hormone.compare import favorable

ROOT = Path(__file__).parents[1]


def test_one_fifth_expands_on_success_and_shrinks_otherwise():
    rule = OneFifth()
    assert rule.value() == 0.5
    rule.observe(True, 0.01)
    assert rule.temperature == 0.75
    rule.observe(False, 0.0)
    assert rule.temperature == 0.75 * (1.5 ** -0.25)


def test_ucb_pulls_each_arm_once_before_it_compares():
    bandit = UCB1()
    assert [bandit.value() for _ in range(3)] == [0.2, 0.5, 0.9]


def test_placebo_and_the_new_groups_read_one_half():
    state = HormoneState()
    state.n = 0.9
    for group in ("P", "A1", "A2", "K01", "K10"):
        assert policy_view(state, group).n == 0.5


def test_a_favorable_win_needs_the_interval_on_the_useful_side():
    assert favorable("Radius", 0.01, 0.02)
    assert not favorable("Radius", -0.01, 0.02)
    assert not favorable("Radius", -0.03, -0.01)
    assert favorable("Todesanteil", -0.2, -0.01)
    assert not favorable("Todesanteil", 0.01, 0.2)
    assert not favorable("Erholung", -0.2, 0.1)


def test_the_criterion_was_written_before_the_blocks():
    text = (ROOT / "docs/results/criterion.md").read_text(encoding="utf-8")
    assert "4000 bis 4199" in text
    assert "5000 bis 5199" in text
    assert "mindestens drei der sechs Maße" in text
    assert "nicht gestützt" in text
    assert "Basis 0.45" in text
