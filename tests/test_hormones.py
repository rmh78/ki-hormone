"""Hormone als Beobachtung. Dieselbe Historie, keine Wirkung auf Vorschläge."""

import json
import subprocess
from pathlib import Path

import pytest

from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import RandomGenerator
from ki_hormone.hormones import HormoneState
from ki_hormone.limits import ManualClock, ProviderLimits
from ki_hormone.llm import (
    HttpResult,
    LlmGenerator,
    ScriptedTransport,
    gemini_response,
    reservation_for,
)
from ki_hormone.replay import fold
from ki_hormone.simulation import RunConfig, run_simulation
from ki_hormone.verifier import achieved_radius

ROOT = Path(__file__).resolve().parents[1]
SECRET = "super-secret-value-not-for-logs"

BASE = [
    (0.15, 0.50),
    (0.50, 0.20),
    (0.50, 0.80),
    (0.82, 0.35),
    (0.82, 0.70),
]
TINY = [
    (0.50, 0.50),
    (0.501, 0.50),
    (0.50, 0.501),
    (0.499, 0.50),
    (0.50, 0.499),
]


def _step(state: HormoneState, **kwargs) -> None:
    values = {
        "gain": 0.0,
        "improved": False,
        "holdout_confirmed": None,
        "budget": 80_000,
        "previous_budget": 80_000,
        "start_budget": 100_000,
    }
    values.update(kwargs)
    state.update(**values)


def test_states_start_at_one_half_and_stay_inside_the_step_cap():
    state = HormoneState()
    assert (state.d, state.n, state.s, state.a, state.c) == (0.5, 0.5, 0.5, 0.5, 0.5)
    before = (state.d, state.n, state.s, state.a, state.c)
    _step(state, gain=1.0, improved=True, holdout_confirmed=True, budget=10_000, previous_budget=90_000)
    after = (state.d, state.n, state.s, state.a, state.c)
    assert all(0.0 <= value <= 1.0 for value in after)
    assert all(abs(new - old) <= 0.05 + 1e-12 for old, new in zip(before, after))


def test_dopamine_rises_on_a_positive_surprise_and_falls_on_a_disappointment():
    pleased = HormoneState()
    _step(pleased, gain=0.01, improved=True)
    assert pleased.d > 0.5
    assert pleased.prediction == pytest.approx(0.2 * 0.01)

    disappointed = HormoneState()
    disappointed.prediction = 0.04
    _step(disappointed, gain=0.0, improved=False)
    assert disappointed.d < 0.5


def test_noradrenaline_rises_on_a_surprise_and_falls_when_the_error_is_zero():
    surprised = HormoneState()
    _step(surprised, gain=0.2, improved=True)
    assert surprised.n == pytest.approx(0.53)
    assert surprised.error_ema == pytest.approx(0.02)

    quiet = HormoneState()
    _step(quiet, gain=0.0, improved=False)
    assert quiet.n == pytest.approx(0.5)

    fading = HormoneState()
    _step(fading, gain=0.2, improved=False)
    level = fading.n
    _step(fading, gain=fading.prediction, improved=True)
    assert fading.n < level


def test_serotonin_tracks_holdout_confirmation_slowly():
    missed = HormoneState()
    before = missed.s
    _step(missed, improved=True, holdout_confirmed=False)
    assert missed.sat < 0.5
    assert missed.sat == pytest.approx(0.5 + 0.05 * (0.0 - 0.5))
    assert before - 0.01 - 1e-12 <= missed.s <= before
    assert abs(missed.s - before) <= 0.01 + 1e-12
    assert missed.patience == 5 + round(20 * missed.s)

    confirmed = HormoneState()
    _step(confirmed, improved=True, holdout_confirmed=True)
    assert confirmed.sat > 0.5
    assert confirmed.s > 0.5
    assert confirmed.s - 0.5 <= 0.01 + 1e-12

    unevaluated = HormoneState()
    _step(unevaluated, holdout_confirmed=None)
    assert unevaluated.sat == pytest.approx(0.5)
    assert unevaluated.s == pytest.approx(0.5)


def test_acetylcholine_rises_only_when_the_error_exceeds_its_mean():
    state = HormoneState()
    assert state.error_ema == 0.0
    _step(state, gain=0.2, improved=True)
    assert state.a > 0.5
    mean_after_large = state.error_ema
    level = state.a
    _step(state, gain=state.prediction, improved=True)
    assert state.a < level
    assert state.error_ema != mean_after_large


def test_cortisol_counts_two_triggers_once_and_adds_need_and_relief():
    both = HormoneState()
    _step(both, improved=False, budget=70_000, previous_budget=80_000, start_budget=100_000)
    assert both.c == pytest.approx(0.53)

    relief = HormoneState()
    _step(relief, improved=True, holdout_confirmed=True, budget=80_000, previous_budget=80_000, start_budget=100_000)
    assert relief.c == pytest.approx(0.47)

    needy = HormoneState()
    _step(needy, improved=True, budget=39_000, previous_budget=39_000, start_budget=100_000)
    assert needy.c == pytest.approx(0.52)

    capped = HormoneState()
    _step(capped, improved=False, budget=10_000, previous_budget=80_000, start_budget=100_000)
    assert capped.c == pytest.approx(0.55)
    assert capped.c - 0.5 <= 0.05 + 1e-12


def test_the_same_history_yields_the_same_states():
    left = HormoneState()
    right = HormoneState()
    script = [
        {"gain": 0.02, "improved": True, "holdout_confirmed": True, "budget": 90_000, "previous_budget": 100_000},
        {"gain": 0.0, "improved": False, "holdout_confirmed": None, "budget": 20_000, "previous_budget": 90_000},
        {"gain": 0.0, "improved": True, "holdout_confirmed": False, "budget": 20_000, "previous_budget": 20_000},
    ]
    for item in script:
        _step(left, **item)
        _step(right, **item)
    assert left.payload() == right.payload()


def _response(centers: list[tuple[float, float]], tokens: int) -> HttpResult:
    result = gemini_response(5, 1, tokens)
    result.body["candidates"][0]["content"]["parts"][0]["text"] = json.dumps(
        {"centers": [[x, y] for x, y in centers]}
    )
    return result


def _run(tmp_path: Path, generator, **config):
    log = EventLog(tmp_path / "run.jsonl", "run")
    result = run_simulation(RunConfig(n=5, seed=1, **config), log, generator)
    log.close()
    return result, read_jsonl(log.path), log.path


def _gemini(transport: ScriptedTransport) -> LlmGenerator:
    return LlmGenerator(
        "gemini",
        api_key=SECRET,
        transport=transport,
        clock=ManualClock(),
        limits=ProviderLimits(100, 100, 100_000, False),
        temperature=0.7,
    )


def test_step1_has_no_hormone_state_and_a_model_run_does_not_change_proposals(tmp_path: Path):
    _, plain, _path = _run(tmp_path, RandomGenerator(), steps=2)
    assert not any(event["type"] == "hormone_state" for event in plain)

    transport = ScriptedTransport([_response(BASE, 40)])
    _result, events, path = _run(tmp_path / "model", _gemini(transport), steps=1)
    proposed = next(event for event in events if event["type"] == "candidate_proposed")
    assert proposed["payload"]["centers"] == [[x, y] for x, y in BASE]
    assert transport.calls[0]["payload"]["generationConfig"]["temperature"] == 0.7
    prompt = transport.calls[0]["payload"]["contents"][0]["parts"][0]["text"]
    for word in ("Dopamin", "Noradrenalin", "Serotonin", "Acetylcholin", "Cortisol"):
        assert word not in prompt
    hormone = next(event for event in events if event["type"] == "hormone_state")
    assert hormone["payload"]["temperature"] == 0.7
    assert hormone["payload"]["d"] > 0.5
    assert hormone["payload"]["s"] > 0.5
    assert hormone["payload"]["c"] < 0.5
    assert hormone["payload"]["patience"] == 5 + round(20 * hormone["payload"]["s"])
    assert SECRET not in path.read_text(encoding="utf-8")


def test_a_dry_step_after_confirmation_leaves_sat_unchanged(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40), _response(BASE, 40)])
    _result, events, _path = _run(tmp_path, _gemini(transport), steps=2)
    hormones = [event["payload"] for event in events if event["type"] == "hormone_state"]
    assert hormones[0]["sat"] > 0.5
    assert hormones[1]["sat"] == pytest.approx(hormones[0]["sat"])
    assert hormones[1]["s"] >= hormones[0]["s"] - 1e-12
    assert sum(event["type"] == "holdout_checked" for event in events) == 1


def test_holdout_failure_does_not_relieve_cortisol_or_raise_serotonin(tmp_path: Path):
    transport = ScriptedTransport([_response(TINY, 30)])
    _result, events, _path = _run(
        tmp_path,
        _gemini(transport),
        steps=1,
        budget_tokens=reservation_for(5) + 5_000,
        tokens_per_unit=1_000_000,
    )
    hormone = next(event for event in events if event["type"] == "hormone_state")
    assert hormone["payload"]["s"] < 0.5
    assert hormone["payload"]["c"] == pytest.approx(0.5)
    holdout = next(event for event in events if event["type"] == "holdout_checked")
    assert holdout["payload"]["confirmed"] is False


def test_confirmed_holdouts_between_dry_steps_do_not_lower_serotonin():
    state = HormoneState()
    seen = [state.s]
    for _ in range(30):
        _step(state, holdout_confirmed=None)
        seen.append(state.s)
    _step(state, gain=0.02, improved=True, holdout_confirmed=True)
    seen.append(state.s)
    sat_after_first = state.sat
    for _ in range(30):
        _step(state, holdout_confirmed=None)
        seen.append(state.s)
        assert state.sat == pytest.approx(sat_after_first)
    _step(state, gain=0.01, improved=True, holdout_confirmed=True)
    seen.append(state.s)
    assert all(later >= earlier - 1e-12 for earlier, later in zip(seen, seen[1:]))
    assert state.s > 0.5
    assert state.sat > sat_after_first


def test_a_death_before_holdout_does_not_count_as_confirmation(tmp_path: Path):
    reserved = reservation_for(5)
    radius = achieved_radius(BASE)
    per_unit = 1
    while True:
        from ki_hormone.budget import reward_tokens

        if reward_tokens(radius, per_unit) == 1:
            break
        per_unit += 1
        if per_unit > 20:
            raise AssertionError("no unit price yields a one-token reward")
    transport = ScriptedTransport([_response(BASE, reserved)])
    _result, events, _path = _run(
        tmp_path,
        _gemini(transport),
        steps=1,
        budget_tokens=reserved,
        tokens_per_unit=per_unit,
    )
    assert any(event["type"] == "agent_died" for event in events)
    assert not any(event["type"] == "holdout_checked" for event in events)
    hormone = next(event for event in events if event["type"] == "hormone_state")
    assert hormone["payload"]["sat"] == pytest.approx(0.5)
    assert hormone["payload"]["s"] == pytest.approx(0.5)
    assert hormone["payload"]["c"] > 0.5


def test_hormone_curves_match_the_events_in_python_and_javascript(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40), _response(TINY, 20)])
    _result, events, path = _run(tmp_path, _gemini(transport), steps=2, budget_tokens=reservation_for(5) * 3)
    view = fold(events)
    hormones = [event for event in events if event["type"] == "hormone_state"]
    assert [point["d"] for point in view["hormone_series"]] == [event["payload"]["d"] for event in hormones]
    assert view["hormones"]["c"] == hormones[-1]["payload"]["c"]
    assert view["patience"] == hormones[-1]["payload"]["patience"]
    completed = subprocess.run(
        ["node", str(ROOT / "tests" / "fold_cli.mjs"), str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(completed.stdout) == view
