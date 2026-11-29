"""Gruppen H, P und K. Hormone wirken nur dort, wo die Politik sie liest."""

import json
from pathlib import Path

import pytest

from ki_hormone.compare import summarize
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.hormones import HormoneState
from ki_hormone.limits import ManualClock, ProviderLimits
from ki_hormone.llm import (
    HttpResult,
    LlmGenerator,
    ScriptedTransport,
    count_prompt_tokens,
    gemini_response,
    reservation_tokens,
)
from ki_hormone.policy import (
    SIGMA0,
    DebitWindow,
    PolicyView,
    energy_temperature,
    local_sigma,
    model_temperature,
    policy_view,
)
from ki_hormone.replay import fold
from ki_hormone.simulation import RunConfig, run_simulation

SECRET = "super-secret-value-not-for-logs"
BASE = [
    (0.15, 0.50),
    (0.50, 0.20),
    (0.50, 0.80),
    (0.82, 0.35),
    (0.82, 0.70),
]


def _response(centers, tokens: int) -> HttpResult:
    result = gemini_response(5, 1, tokens)
    result.body["candidates"][0]["content"]["parts"][0]["text"] = json.dumps(
        {"centers": [[x, y] for x, y in centers]}
    )
    return result


def _gemini(transport: ScriptedTransport) -> LlmGenerator:
    return LlmGenerator(
        "gemini",
        api_key=SECRET,
        transport=transport,
        clock=ManualClock(),
        limits=ProviderLimits(100, 100, 100_000, False),
        temperature=0.7,
    )


def _run(tmp_path: Path, generator, **config):
    log = EventLog(tmp_path / "run.jsonl", "run")
    run_simulation(RunConfig(n=5, seed=1, **config), log, generator)
    log.close()
    return read_jsonl(log.path)


def _centers(events):
    return [event["payload"]["centers"] for event in events if event["type"] == "candidate_proposed"]


def _hormones(events):
    return [event["payload"] for event in events if event["type"] == "hormone_state"]


def test_acetylcholine_scales_step_size_and_dopamine_does_not():
    neutral = PolicyView(0.5, 0.5, 0.5, 0.5, 0.5)
    low = PolicyView(0.5, 0.5, 0.5, 0.0, 0.5)
    high = PolicyView(0.5, 0.5, 0.5, 1.0, 0.5)
    assert local_sigma(neutral, 0.3) == pytest.approx(SIGMA0)
    assert local_sigma(low, 0.3) == pytest.approx(SIGMA0 * 0.5)
    assert local_sigma(high, 0.3) == pytest.approx(SIGMA0 * 1.5)

    calm = HormoneState()
    stressed = HormoneState()
    stressed.d = 0.1
    stressed.c = 0.9
    assert local_sigma(policy_view(calm, "H"), 0.3) == local_sigma(policy_view(stressed, "H"), 0.3)
    assert policy_view(calm, "H").patience == policy_view(stressed, "H").patience
    assert model_temperature(policy_view(calm, "H"), 0.3, group="H") == model_temperature(
        policy_view(stressed, "H"), 0.3, group="H"
    )


def test_noradrenaline_moves_model_temperature_only_and_stays_inside_the_clamp():
    high = PolicyView(0.5, 1.0, 0.5, 0.5, 0.5)
    low = PolicyView(0.5, 0.0, 0.5, 0.5, 0.5)
    assert model_temperature(high, 0.3, group="H") == pytest.approx(0.5)
    assert model_temperature(high, 1.0, group="H") == pytest.approx(1.2)
    assert model_temperature(low, 0.3, group="H") == pytest.approx(0.1)
    assert model_temperature(high, 0.3, group="K") == pytest.approx(0.3)
    assert energy_temperature(401, 1000, energy_rule=True) == 0.3
    assert energy_temperature(400, 1000, energy_rule=True) == 1.0
    assert energy_temperature(100, 1000, energy_rule=False) == 0.3


def test_mu_starts_at_100_and_then_averages_debits():
    window = DebitWindow()
    assert window.mu == 100
    window.add(80)
    window.add(120)
    assert window.mu == pytest.approx(100)
    for value in (10, 20, 30, 40):
        window.add(value)
    assert window.mu == pytest.approx((120 + 10 + 20 + 30 + 40) / 5)


def test_placebo_matches_fixed_half_while_logged_hormones_move(tmp_path: Path):
    placebo = _run(tmp_path / "p", LocalImprovementGenerator(), steps=6, group="P")
    again = _run(tmp_path / "p2", LocalImprovementGenerator(), steps=6, group="P")
    active = _run(tmp_path / "h", LocalImprovementGenerator(), steps=6, group="H")
    assert _centers(placebo) == _centers(again)
    assert _centers(placebo)[0] == _centers(active)[0]
    assert _centers(placebo) != _centers(active)
    logged = _hormones(placebo)
    assert logged[-1]["n"] != pytest.approx(0.5)
    assert all(point["sigma"] == pytest.approx(SIGMA0) for point in logged)
    assert all(point["temperature"] == pytest.approx(0.3) for point in logged)
    assert any(point["sigma"] != pytest.approx(SIGMA0) for point in _hormones(active))
    assert placebo[0]["payload"]["group"] == "P"
    assert fold(placebo)["group"] == "P"


def test_stateless_stays_at_comfort_when_the_budget_reaches_need_and_placebo_does_not(tmp_path: Path):
    def events(group: str):
        transport = ScriptedTransport([_response(BASE, 1300), _response(BASE, 40)])
        return _run(
            tmp_path / group,
            _gemini(transport),
            steps=2,
            group=group,
            budget_tokens=2000,
            tokens_per_unit=1,
        ), transport

    placebo, placebo_transport = events("P")
    stateless, stateless_transport = events("K")
    assert _hormones(placebo)[1]["temperature"] == pytest.approx(1.0)
    assert _hormones(stateless)[1]["temperature"] == pytest.approx(0.3)
    assert placebo_transport.calls[1]["payload"]["generationConfig"]["temperature"] == pytest.approx(1.0)
    assert stateless_transport.calls[1]["payload"]["generationConfig"]["temperature"] == pytest.approx(0.3)


def test_model_restart_drops_history_and_a_repeated_proposal_does_not_heat_noradrenaline(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40) for _ in range(17)])
    events = _run(tmp_path, _gemini(transport), steps=17, group="H")
    prompts = [call["payload"]["contents"][0]["parts"][0]["text"] for call in transport.calls]
    assert "Current best radius" not in prompts[0]
    assert "Current best radius" in prompts[1]
    assert "Current best radius" not in prompts[16]
    assert "fresh packing" in prompts[16]
    assert "Ignore any previous packing" in prompts[16]
    hormones = _hormones(events)
    temperatures = [point["temperature"] for point in hormones]
    assert temperatures[0] == pytest.approx(0.3)
    assert all(0.1 <= value <= 1.2 for value in temperatures)
    # Dieselbe Lage ist keine neue Überraschung. N heizt das Modell deshalb nicht auf.
    assert hormones[-1]["n"] < 0.5
    assert temperatures[-1] < temperatures[0]
    reserves = [
        event["payload"]["reserved"]
        for event in events
        if event["type"] == "budget_changed" and event["payload"].get("reason") == "reserve"
    ]
    assert reserves[1] == count_prompt_tokens(prompts[1]) + 256
    assert reserves[1] == reservation_tokens(prompts[1])
    assert _hormones(events)[0]["mu"] == pytest.approx(40)


def test_local_restart_is_not_a_small_shift(tmp_path: Path):
    generator = LocalImprovementGenerator(sigma=0.0, restart_probability=0.0)
    flags: list[bool] = []
    packing = [(0.2, 0.2), (0.2, 0.8), (0.8, 0.2), (0.8, 0.8), (0.5, 0.5)]

    def propose(state):
        flags.append(generator.force_restart)
        if generator.force_restart:
            return [(state.rng.random(), state.rng.random()) for _ in range(state.n)]
        return list(packing)

    generator.propose = propose
    events = _run(tmp_path, generator, steps=17, group="P")
    assert flags[15] is False
    assert flags[16] is True
    proposed = _centers(events)
    assert proposed[15] == [list(point) for point in packing]
    assert proposed[16] != proposed[15]


def test_group_comparison_reports_mean_and_spread():
    rows = summarize(steps=4)
    assert [row.group for row in rows] == ["H", "P", "K", "H2", "P2"]
    assert len(rows) == 5
    for row in rows:
        assert row.steps_mean == pytest.approx(4)
        assert row.death_rate == pytest.approx(0)
        assert row.radius_mean >= 0
    assert rows[1].radius_mean == pytest.approx(rows[2].radius_mean)
    assert rows[1].radius_stdev == pytest.approx(rows[2].radius_stdev)
