"""Ablationen und die Replikation auf frischen Seeds."""

from pathlib import Path

import pytest

from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.hormones import HormoneState
from ki_hormone.policy import PolicyView, energy_stress, local_sigma, policy_view
from ki_hormone.replicate import (
    REPLICATION_CONTRASTS,
    REPLICATION_GROUPS,
    REPLICATION_SEEDS,
    replication,
)
from ki_hormone.simulation import RunConfig, run_simulation

ROOT = Path(__file__).parents[1]
PACKING = [(0.2, 0.2), (0.2, 0.8), (0.8, 0.2), (0.8, 0.8), (0.5, 0.5)]


def _run(tmp_path: Path, generator, **config):
    tmp_path.mkdir(parents=True, exist_ok=True)
    log = EventLog(tmp_path / "run.jsonl", "run")
    run_simulation(RunConfig(n=5, seed=1, **config), log, generator)
    log.close()
    return read_jsonl(log.path)


def test_ablations_fix_one_policy_value_and_keep_the_energy_rule():
    shifted = HormoneState()
    shifted.d = 0.2
    shifted.n = 0.9
    shifted.s = 0.8
    shifted.a = 0.1
    shifted.c = 0.7
    hold_n = policy_view(shifted, "HN")
    hold_a = policy_view(shifted, "HA")
    hold_s = policy_view(shifted, "HS")
    assert hold_n.n == pytest.approx(0.5)
    assert hold_n.a == pytest.approx(0.1)
    assert hold_n.s == pytest.approx(0.8)
    assert hold_a.a == pytest.approx(0.5)
    assert hold_a.n == pytest.approx(0.9)
    assert hold_s.s == pytest.approx(0.5)
    assert hold_s.patience == 15
    assert hold_s.n == pytest.approx(0.9)
    for group in ("HN", "HA", "HS"):
        assert energy_stress(group) == pytest.approx(1.0)
        assert policy_view(shifted, group).d == pytest.approx(0.2)
        assert policy_view(shifted, group).c == pytest.approx(0.7)
    same = PolicyView(0.2, 0.5, 0.8, 0.1, 0.7)
    other = PolicyView(0.9, 0.5, 0.8, 0.1, 0.2)
    assert local_sigma(same, 0.3) == pytest.approx(local_sigma(other, 0.3))


def test_logged_state_moves_while_the_policy_holds_n(tmp_path: Path):
    events = _run(
        tmp_path,
        LocalImprovementGenerator(),
        steps=40,
        budget_tokens=5000,
        local_step_cost=97,
        tokens_per_unit=70835,
        group="HN",
    )
    states = [event["payload"] for event in events if event["type"] == "hormone_state"]
    assert states
    assert any(state["n"] != pytest.approx(0.5) for state in states)
    previous = PolicyView(0.5, 0.5, 0.5, 0.5, 0.5)
    for state in states:
        view = PolicyView(previous.d, 0.5, previous.s, previous.a, previous.c)
        assert state["sigma"] == pytest.approx(local_sigma(view, state["temperature"]))
        assert isinstance(state["restart"], bool)
        previous = PolicyView(state["d"], state["n"], state["s"], state["a"], state["c"])


def test_serotonin_ablation_logs_the_patience_restart(tmp_path: Path):
    generator = LocalImprovementGenerator(sigma=0.0, restart_probability=0.0)
    flags: list[bool] = []

    def propose(state):
        flags.append(generator.force_restart)
        if generator.force_restart:
            return [(state.rng.random(), state.rng.random()) for _ in range(state.n)]
        return list(PACKING)

    generator.propose = propose
    events = _run(tmp_path, generator, steps=17, budget_tokens=100_000, group="HS")
    assert flags[15] is False
    assert flags[16] is True
    logged = [event["payload"]["restart"] for event in events if event["type"] == "hormone_state"]
    assert logged[15] is False
    assert logged[16] is True
    assert sum(logged) == sum(flags)


def test_replication_is_locked_before_the_run():
    setup = replication()
    assert setup.seeds == REPLICATION_SEEDS == tuple(range(2000, 2200))
    assert set(setup.seeds).isdisjoint(range(100))
    assert set(setup.seeds).isdisjoint(range(1000, 1100))
    assert (setup.budget, setup.local_step_cost, setup.tokens_per_unit, setup.steps, setup.n) == (
        5000,
        97,
        70835,
        150,
        5,
    )
    assert setup.groups == REPLICATION_GROUPS
    assert setup.contrasts == REPLICATION_CONTRASTS
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "python -m ki_hormone.replicate" in readme
    assert "docs/results/replication.md" in readme


def test_committed_replication_matches_the_script():
    # Archiv des Modells vor dem Abbau. Ein frischer Lauf von H würde andere Zahlen schreiben.
    markdown = (ROOT / "docs/results/replication.md").read_text(encoding="utf-8")
    graphic = (ROOT / "docs/results/survival-replication.svg").read_text(encoding="utf-8")
    assert "| H | 0.142779 ± 0.025457 |" in markdown
    assert "Anteil lebend" in graphic
    assert ">Schritt</text>" in graphic
    for name in ("H", "P", "K", "H−N", "H−A", "H−S"):
        assert f">{name}</text>" in graphic
