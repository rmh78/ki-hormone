"""Feste Schrittkosten und der festgelegte Gruppenvergleich."""

from pathlib import Path

import pytest

from ki_hormone.budget import reward_tokens
from ki_hormone.calibrate import CALIBRATED_TOKENS_PER_UNIT, choose_tokens
from ki_hormone.compare import (
    BOOTSTRAP_HIGH,
    BOOTSTRAP_LOW,
    BOOTSTRAP_SEED,
    CONTRASTS,
    METRICS,
    SeedOutcome,
    _contrasts,
    alive_fraction,
    paired_interval,
    scarcity,
    summarize,
    survival_svg,
)
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator, RandomGenerator
from ki_hormone.hormones import HormoneState
from ki_hormone.policy import PolicyView, energy_stress, model_temperature, policy_view
from ki_hormone.simulation import RunConfig, run_simulation

ROOT = Path(__file__).parents[1]
DRY = (0.5, 0.5)
PACKING = [(0.2, 0.2), (0.2, 0.8), (0.8, 0.2), (0.8, 0.8), (0.5, 0.5)]


def _run(tmp_path: Path, generator, **config):
    tmp_path.mkdir(parents=True, exist_ok=True)
    log = EventLog(tmp_path / "run.jsonl", "run")
    run_simulation(RunConfig(n=5, seed=1, **config), log, generator)
    log.close()
    return read_jsonl(log.path)


def _dry_generator():
    generator = LocalImprovementGenerator()

    def propose(state):
        return [DRY for _ in range(state.n)]

    generator.propose = propose
    return generator


def _temperatures(events):
    return [event["payload"]["temperature"] for event in events if event["type"] == "hormone_state"]


def test_local_step_debits_97_before_food_and_updates_mu(tmp_path: Path):
    generator = LocalImprovementGenerator()
    generator.propose = lambda state: list(PACKING)
    events = _run(tmp_path, generator, steps=1, budget_tokens=5000, local_step_cost=97, group="H")
    debited = [
        event
        for event in events
        if event["type"] == "budget_changed" and event["payload"].get("reason") == "local_step"
    ]
    credit = next(event for event in events if event["type"] == "credit_issued")
    radius = next(
        event["payload"]["achieved_radius"]
        for event in events
        if event["type"] == "candidate_evaluated"
    )
    reward = reward_tokens(radius, 10_000)
    assert debited[0]["payload"]["delta"] == -97
    assert debited[0]["payload"]["balance"] == 5000 - 97
    assert events.index(debited[0]) < events.index(credit)
    assert credit["payload"]["reward"] == reward
    assert credit["payload"]["immediate"] == reward * 75 // 100
    assert credit["payload"]["balance"] == 5000 - 97 + credit["payload"]["immediate"]
    assert next(event["payload"]["mu"] for event in events if event["type"] == "hormone_state") == 97


def test_unpaid_local_step_dies_without_a_proposal(tmp_path: Path):
    events = _run(
        tmp_path,
        _dry_generator(),
        steps=3,
        budget_tokens=50,
        local_step_cost=97,
        group="H",
    )
    assert not any(event["type"] == "candidate_proposed" for event in events)
    died = next(event for event in events if event["type"] == "agent_died")
    assert died["payload"]["balance"] == 50
    assert events[-1]["payload"]["reason"] == "agent_died"
    assert events[-1]["payload"]["steps_completed"] == 0


def test_zero_cost_does_not_spend_on_a_dry_step(tmp_path: Path):
    events = _run(tmp_path, _dry_generator(), steps=1, budget_tokens=5000, group="H")
    assert not any(
        event["type"] == "budget_changed" and event["payload"].get("reason") == "local_step"
        for event in events
    )
    assert events[-1]["payload"]["reason"] == "completed"
    balances = [
        event["payload"]["balance"]
        for event in events
        if event["type"] == "budget_changed"
    ]
    assert balances == [5000]


def test_random_generator_ignores_the_local_cost(tmp_path: Path):
    events = _run(
        tmp_path,
        RandomGenerator(),
        steps=1,
        budget_tokens=5000,
        local_step_cost=97,
        group="P",
    )
    assert not any(
        event["type"] == "budget_changed" and event["payload"].get("reason") == "local_step"
        for event in events
    )


def test_dry_steps_reach_the_energy_threshold_and_can_die(tmp_path: Path):
    paid = 5000 // 97
    rest = 5000 % 97
    first_need = 1
    balance = 5000
    while balance * 5 > 5000 * 2:
        balance -= 97
        first_need += 1

    stressed = _run(
        tmp_path / "h",
        _dry_generator(),
        steps=first_need,
        budget_tokens=5000,
        local_step_cost=97,
        group="H",
    )
    placebo = _run(
        tmp_path / "p",
        _dry_generator(),
        steps=first_need,
        budget_tokens=5000,
        local_step_cost=97,
        group="P",
    )
    control = _run(
        tmp_path / "k",
        _dry_generator(),
        steps=first_need,
        budget_tokens=5000,
        local_step_cost=97,
        group="K",
    )
    assert _temperatures(stressed)[first_need - 2] == pytest.approx(0.3)
    assert _temperatures(stressed)[first_need - 1] == pytest.approx(1.0)
    assert _temperatures(placebo)[first_need - 1] == pytest.approx(1.0)
    assert _temperatures(control) == [pytest.approx(0.3)] * first_need

    died = _run(
        tmp_path / "dead",
        _dry_generator(),
        steps=paid + 5,
        budget_tokens=5000,
        local_step_cost=97,
        group="K",
    )
    proposals = [event for event in died if event["type"] == "candidate_proposed"]
    assert len(proposals) == paid
    assert died[-1]["payload"] == {
        "steps_completed": paid,
        "best_radius": 0.0,
        "reason": "agent_died",
    }
    assert next(event["payload"]["balance"] for event in died if event["type"] == "agent_died") == rest


def test_local_step_cost_must_be_a_non_negative_integer(tmp_path: Path):
    log = EventLog(tmp_path / "run.jsonl", "run")
    with pytest.raises(ValueError):
        run_simulation(
            RunConfig(n=5, seed=1, steps=1, local_step_cost=-1),
            log,
            LocalImprovementGenerator(),
        )
    with pytest.raises(ValueError):
        run_simulation(
            RunConfig(n=5, seed=1, steps=1, local_step_cost=True),
            log,
            LocalImprovementGenerator(),
        )


def test_bootstrap_interval_is_stable_and_collapses_when_flat():
    point, low, high = paired_interval([1.25, 1.25, 1.25, 1.25])
    assert (point, low, high) == (1.25, 1.25, 1.25)
    series = [0.0, 2.0, -1.0, 4.0, 0.5]
    assert paired_interval(series) == paired_interval(series)
    assert BOOTSTRAP_SEED == 20261128
    assert (BOOTSTRAP_LOW, BOOTSTRAP_HIGH) == (250, 9749)


def test_contrasts_are_paired_on_the_declared_metrics_only():
    assert METRICS == ("Radius", "Schritte", "Todesanteil", "Endbudget")
    assert CONTRASTS == (
        ("H", "P", "H−P"),
        ("P", "K", "P−K"),
        ("H2", "P2", "H2−P2"),
        ("P2", "K", "P2−K"),
    )
    left = [
        SeedOutcome(0, 1.0, 10, False, 100),
        SeedOutcome(1, 3.0, 10, True, 50),
    ]
    right = [
        SeedOutcome(0, 0.0, 8, False, 80),
        SeedOutcome(1, 1.0, 8, False, 40),
    ]
    rows = _contrasts({"H": left, "P": right, "K": right, "H2": left, "P2": right})
    found = {(item.name, item.metric): item for item in rows}
    assert set(found) == {(name, metric) for _left, _right, name in CONTRASTS for metric in METRICS}
    assert found[("H−P", "Radius")].mean == pytest.approx(1.5)
    assert found[("H−P", "Todesanteil")].mean == pytest.approx(0.5)
    assert found[("H2−P2", "Radius")].mean == pytest.approx(1.5)
    assert found[("P2−K", "Endbudget")].mean == pytest.approx(0.0)
    assert found[("P−K", "Endbudget")].low == pytest.approx(0.0)
    assert found[("P−K", "Endbudget")].high == pytest.approx(0.0)


def test_mild_stress_is_0_6_and_the_original_rule_stays_at_1(tmp_path: Path):
    assert energy_stress("H2") == pytest.approx(0.6)
    assert energy_stress("P2") == pytest.approx(0.6)
    assert energy_stress("H") == pytest.approx(1.0)
    assert energy_stress("P") == pytest.approx(1.0)
    assert energy_stress("K") is None
    shifted = HormoneState()
    shifted.n = 0.9
    assert policy_view(shifted, "H2").n == pytest.approx(0.9)
    assert policy_view(shifted, "P2").n == pytest.approx(0.5)
    assert model_temperature(PolicyView(0.5, 0.8, 0.5, 0.5, 0.5), 0.6, group="H2") == pytest.approx(0.72)
    assert model_temperature(PolicyView(0.5, 0.8, 0.5, 0.5, 0.5), 0.6, group="K") == pytest.approx(0.3)
    first_need = 1
    balance = 5000
    while balance * 5 > 5000 * 2:
        balance -= 97
        first_need += 1
    for group, expected in (("H", 1.0), ("P", 1.0), ("H2", 0.6), ("P2", 0.6), ("K", 0.3)):
        events = _run(
            tmp_path / group,
            _dry_generator(),
            steps=first_need,
            budget_tokens=5000,
            local_step_cost=97,
            group=group,
        )
        temperatures = _temperatures(events)
        assert temperatures[0] == pytest.approx(0.3)
        assert temperatures[first_need - 1] == pytest.approx(expected)


def test_group_comparison_without_cost_still_matches_placebo_and_control():
    rows = summarize(steps=4)
    assert rows[1].radius_mean == pytest.approx(rows[2].radius_mean)
    assert rows[1].steps_mean == pytest.approx(4)
    assert rows[1].death_rate == pytest.approx(0)


def test_survival_curve_counts_completed_steps_and_labels_the_axes():
    outcomes = [
        SeedOutcome(0, 0.0, 62, True, 40),
        SeedOutcome(1, 0.1, 150, False, 100),
    ]
    curve = alive_fraction(outcomes, 150)
    assert curve[0] == pytest.approx(1)
    assert curve[62] == pytest.approx(1)
    assert curve[63] == pytest.approx(0.5)
    assert curve[150] == pytest.approx(0.5)
    graphic = survival_svg({name: curve for name in ("H", "P", "K", "H2", "P2")})
    assert "Anteil lebend" in graphic
    assert ">Schritt</text>" in graphic
    for name in ("H", "P", "K", "H2", "P2"):
        assert f">{name}</text>" in graphic


def test_declared_setup_uses_the_locked_food_and_separate_seeds():
    setup = scarcity()
    assert (setup.budget, setup.local_step_cost, setup.steps, setup.n) == (5000, 97, 150, 5)
    assert setup.seeds == tuple(range(100))
    assert setup.tokens_per_unit == CALIBRATED_TOKENS_PER_UNIT == 70835
    assert choose_tokens({70834: 49, 70835: 50, 70836: 50}) == 70835
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "python -m ki_hormone.compare" in readme
    assert "python -m ki_hormone.calibrate" in readme
    rows = summarize(seeds=(0, 1), steps=2, budget=5000, local_step_cost=97)
    assert [row.group for row in rows] == ["H", "P", "K", "H2", "P2"]
    assert all(row.steps_mean == pytest.approx(2) for row in rows)


def test_committed_table_matches_the_script():
    markdown = (ROOT / "docs/results/group-comparison.md").read_text(encoding="utf-8")
    trajectories = (ROOT / "docs/results/group-trajectories.svg").read_text(encoding="utf-8")
    hormones = (ROOT / "docs/results/hormone-decay.svg").read_text(encoding="utf-8")
    assert "Urteil: nicht gestützt." in markdown
    assert "Schläge gegen die beste feste Temperatur: 0 von 6." in markdown
    assert "Schritt relativ zum Wechsel" in trajectories
    assert ">Radius</text>" in trajectories
    for name in ("H", "A1", "A2", "0.5"):
        assert f">{name}</text>" in trajectories
    assert ">Zustand</text>" in hormones
    for name in ("D", "N", "S", "A", "C"):
        assert f">{name}</text>" in hormones
