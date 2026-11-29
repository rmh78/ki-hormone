"""Geometrie, Zeitplan und Nahrung der wechselnden Welt."""

import math
import subprocess
from pathlib import Path

import pytest

from ki_hormone.budget import reward_tokens
from ki_hormone.calibrate import choose_tokens, render_regime_calibration, search
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.holdout import holdout_radii, holdout_tasks
from ki_hormone.llm import _prompt
from ki_hormone.regimes import (
    PHASE_SALT,
    REGIME_TOKENS_PER_UNIT,
    STRETCH,
    hormone_svg,
    phase_offset,
    recovery_time,
    regime_radius,
    switch_steps,
)
from ki_hormone.replay import fold
from ki_hormone.server import _parse_start
from ki_hormone.shifting import (
    SHIFT_CONTRASTS,
    SHIFT_GROUPS,
    SHIFT_METRICS,
    SHIFT_SEEDS,
    shifting,
)
from ki_hormone.simulation import RunConfig, run_simulation
from ki_hormone.verifier import achieved_radius

ROOT = Path(__file__).parents[1]
RADIUS = (math.sqrt(2) - 1) / 2
OPTIMUM = [
    (RADIUS, RADIUS),
    (RADIUS, 1 - RADIUS),
    (1 - RADIUS, RADIUS),
    (1 - RADIUS, 1 - RADIUS),
    (0.5, 0.5),
]
PREIMAGE = [(0.5 + (x - 0.5) / STRETCH, 0.5 + (y - 0.5) / STRETCH) for x, y in OPTIMUM]


def _events(tmp_path: Path, generator, **config):
    tmp_path.mkdir(parents=True, exist_ok=True)
    config.setdefault("seed", 1)
    log = EventLog(tmp_path / "run.jsonl", "run")
    run_simulation(RunConfig(n=5, **config), log, generator)
    log.close()
    return read_jsonl(log.path)


def test_stretch_devalues_each_optimum_by_at_least_30_percent():
    plain = regime_radius(OPTIMUM, 0)
    stretched = regime_radius(OPTIMUM, 1)
    assert stretched <= plain * 0.7
    there = regime_radius(PREIMAGE, 1)
    back = regime_radius(PREIMAGE, 0)
    assert back <= there * 0.7
    assert regime_radius(OPTIMUM, 0) == pytest.approx(achieved_radius(OPTIMUM))


def test_holdout_of_regime_zero_matches_the_square():
    assert holdout_radii(5, 0) == [achieved_radius(centers) for centers in holdout_tasks(5)]
    assert holdout_radii(5, 1) != holdout_radii(5, 0)


def test_switch_times_are_fixed_per_seed_and_start_at_step_30():
    from random import Random

    for seed in range(40):
        phase = Random(seed + PHASE_SALT).randint(-10, 10)
        assert phase_offset(seed) == phase
        assert switch_steps(seed, 200) == tuple(range(40 + phase, 201, 40))
        assert switch_steps(seed, 29) == ()
        assert min(switch_steps(seed, 200)) >= 30


def test_short_regime_run_matches_the_stationary_scores(tmp_path: Path):
    plain = _events(tmp_path / "plain", LocalImprovementGenerator(), steps=15, group="K")
    shifted = _events(
        tmp_path / "shift",
        LocalImprovementGenerator(),
        steps=15,
        group="K",
        regimes=True,
    )
    kind = "candidate_evaluated"

    def radii(events):
        return [event["payload"]["achieved_radius"] for event in events if event["type"] == kind]

    assert radii(plain) == radii(shifted)
    assert [event["type"] for event in shifted].count("regime_changed") == 0


def test_food_and_the_generator_follow_the_revalued_regime(tmp_path: Path):
    schedule = switch_steps(4, 80)
    first = schedule[0]

    class Probe:
        name = "local"
        sigma0 = 0.035

        def propose(self, state):
            assert not hasattr(state, "regime")
            if state.step >= first:
                return list(PREIMAGE)
            return list(OPTIMUM)

    events = _events(
        tmp_path,
        Probe(),
        seed=4,
        steps=first + 1,
        group="K",
        budget_tokens=100_000,
        tokens_per_unit=10_000,
        regimes=True,
    )
    changed = [event["payload"] for event in events if event["type"] == "regime_changed"]
    assert [item["step"] for item in changed] == [first]
    assert changed[0]["regime"] == 1
    assert changed[0]["previous_radius"] == pytest.approx(regime_radius(OPTIMUM, 0))
    assert changed[0]["radius"] == pytest.approx(regime_radius(OPTIMUM, 1))
    credits = [event for event in events if event["type"] == "credit_issued"]
    assert len(credits) >= 2
    delta = regime_radius(PREIMAGE, 1) - regime_radius(OPTIMUM, 1)
    assert credits[-1]["payload"]["reward"] == reward_tokens(delta, 10_000)
    text = _prompt(5, PREIMAGE, changed[0]["radius"])
    assert "regime" not in text.lower()
    assert "wechsel" not in text.lower()


def test_recovery_counts_until_eighty_percent_and_censors_at_the_window():
    events = [
        {"type": "regime_changed", "payload": {"step": 40, "previous_radius": 0.20, "radius": 0.05}},
        {"type": "hormone_state", "payload": {"step": 40, "best_radius": 0.05, "n": 0.5, "a": 0.5}},
        {"type": "hormone_state", "payload": {"step": 41, "best_radius": 0.10, "n": 0.53, "a": 0.5}},
        {"type": "hormone_state", "payload": {"step": 42, "best_radius": 0.16, "n": 0.50, "a": 0.48}},
    ]
    assert recovery_time(events, 200) == pytest.approx(3.0)
    stalled = [
        {"type": "regime_changed", "payload": {"step": 40, "previous_radius": 0.20, "radius": 0.05}},
        {"type": "hormone_state", "payload": {"step": 40, "best_radius": 0.05, "n": 0.5, "a": 0.5}},
    ]
    assert recovery_time(stalled, 79) == pytest.approx(40.0)
    assert recovery_time([], 200) == pytest.approx(200.0)
    already = [
        {"type": "regime_changed", "payload": {"step": 40, "previous_radius": 0.20, "radius": 0.17}},
    ]
    assert recovery_time(already, 200) == pytest.approx(0.0)


def test_the_view_drops_the_curve_and_records_the_switch():
    events = [
        {"seq": 1, "type": "run_started", "payload": {"n": 5, "seed": 1, "generator": "local", "group": "H"}},
        {"seq": 2, "type": "improvement", "payload": {"step": 4, "achieved_radius": 0.2, "centers": []}},
        {
            "seq": 3,
            "type": "regime_changed",
            "payload": {"step": 40, "regime": 1, "previous_radius": 0.2, "radius": 0.04},
        },
    ]
    view = fold(events)
    assert view["switches"] == [{"step": 40, "seq": 3, "radius": 0.04}]
    assert view["best_radius"] == 0.04
    assert view["radius_series"][-1] == {"step": 40, "radius": 0.04, "seq": 3}
    path = ROOT / "tests" / "switch_cli.mjs"
    subprocess.run(["node", str(path)], check=True)
    source = (ROOT / "src" / "ki_hormone" / "static" / "app.mjs").read_text(encoding="utf-8")
    assert source.count("drawSwitchLines(") >= 4
    page = (ROOT / "src" / "ki_hormone" / "static" / "index.html").read_text(encoding="utf-8")
    assert page.count("<canvas") == 4
    assert 'id="chart"' in page and 'id="budget-chart"' in page and 'id="hormone-chart"' in page
    graphic = hormone_svg({lag: (0.5, 0.4) for lag in range(-10, 31)})
    assert "Schritt relativ zum Wechsel" in graphic
    assert "Zustand" in graphic
    assert ">N</text>" in graphic
    assert ">A</text>" in graphic


def test_the_comparison_is_locked_and_the_live_run_uses_regimes():
    setup = shifting()
    assert setup.seeds == SHIFT_SEEDS == tuple(range(3000, 3200))
    assert set(setup.seeds).isdisjoint(range(100))
    assert set(setup.seeds).isdisjoint(range(1000, 1100))
    assert set(setup.seeds).isdisjoint(range(2000, 2200))
    assert setup.groups == SHIFT_GROUPS
    assert setup.contrasts == SHIFT_CONTRASTS
    assert setup.metrics == SHIFT_METRICS
    assert setup.regimes is True
    assert (setup.budget, setup.local_step_cost, setup.steps, setup.n) == (5000, 97, 200, 5)
    config = _parse_start({"n": 5, "seed": 1, "steps": 180, "generator": "local", "group": "H"})
    assert config.regimes is True
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "python -m ki_hormone.shifting" in readme
    assert "docs/results/regime-comparison.md" in readme


def test_regime_search_locks_110042():
    counts = search(steps=200, regimes=True)
    assert choose_tokens(counts) == REGIME_TOKENS_PER_UNIT == 110042
    assert counts[110042] == 50
    text = (ROOT / "docs/results/regime-calibration.md").read_text(encoding="utf-8")
    assert text == render_regime_calibration(counts)


def test_committed_shifting_matches_the_script():
    # Archiv des Modells vor dem Abbau. Ein frischer Lauf von H würde andere Zahlen schreiben.
    markdown = (ROOT / "docs/results/regime-comparison.md").read_text(encoding="utf-8")
    graphic = (ROOT / "docs/results/regime-hormones.svg").read_text(encoding="utf-8")
    assert "| H | 0.134328 ± 0.030478 |" in markdown
    assert "Schritt relativ zum Wechsel" in graphic
    assert ">N</text>" in graphic and ">A</text>" in graphic
