"""Tokenbudget. Kein Netz. Der Prüfer bleibt die einzige Einnahmequelle."""

import json
import subprocess
from pathlib import Path

import pytest

from ki_hormone.budget import (
    BUDGET_EVENT_TYPES,
    DEFAULT_BUDGET,
    TokenAccount,
    hidden_passes,
    reward_tokens,
    round_hidden,
)
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import RandomGenerator
from ki_hormone.limits import ManualClock, ProviderLimits
from ki_hormone.llm import HttpResult, LlmGenerator, ScriptedTransport, gemini_response
from ki_hormone.replay import fold
from ki_hormone.simulation import RunConfig, run_simulation
from ki_hormone.verifier import TOLERANCE, achieved_radius

ROOT = Path(__file__).resolve().parents[1]
SECRET = "super-secret-value-not-for-logs"

BASE = [
    (0.15, 0.50),
    (0.50, 0.20),
    (0.50, 0.80),
    (0.82, 0.35),
    (0.82, 0.70),
]
NUDGED = [(BASE[0][0] + 2e-7, BASE[0][1]), *BASE[1:]]


def test_default_budget_and_integer_rewards():
    account = TokenAccount()
    assert account.balance == DEFAULT_BUDGET == 100_000
    assert reward_tokens(0.01, 10_000) == 100
    assert reward_tokens(0.0, 10_000) == 0
    assert reward_tokens(-0.02, 10_000) == 0
    account.debit(120)
    assert account.balance == 99_880
    with pytest.raises(ValueError):
        account.debit(account.balance + 1)
    assert account.balance == 99_880


def test_credit_split_including_a_reward_under_four():
    account = TokenAccount(balance=1_000, tokens_per_unit=10_000)
    immediate, pending = account.issue_credit(100)
    assert (immediate, pending) == (25, 75)
    assert account.balance == 1_025
    paid = account.confirm()
    assert paid == 75
    assert account.balance == 1_100

    small = TokenAccount(balance=50, tokens_per_unit=10_000)
    immediate, pending = small.issue_credit(3)
    assert (immediate, pending) == (0, 3)
    assert small.balance == 50
    assert small.confirm() == 3
    assert small.balance == 53


def test_clawback_never_goes_negative_and_hidden_rounding_rejects_a_nudge():
    assert round_hidden(0.0000015) == pytest.approx(0.000002)
    assert round_hidden(0.0000005) == pytest.approx(0.0)
    assert round_hidden(0.0000025) == pytest.approx(0.000002)
    assert hidden_passes(BASE, None)
    confirmed = achieved_radius(BASE)
    assert achieved_radius(NUDGED) > confirmed + TOLERANCE
    assert hidden_passes(NUDGED, confirmed) is False
    assert reward_tokens(achieved_radius(NUDGED) - confirmed, 100_000_000) == 20

    account = TokenAccount(balance=4, tokens_per_unit=10_000)
    account.held_credit = 10
    assert account.reject() == 4
    assert account.balance == 0
    assert account.pending == 0


def _response(centers: list[tuple[float, float]], tokens: int) -> HttpResult:
    result = gemini_response(5, 1, tokens)
    result.body["candidates"][0]["content"]["parts"][0]["text"] = json.dumps(
        {"centers": [[x, y] for x, y in centers]}
    )
    return result


def _gemini(transport: ScriptedTransport, **kwargs) -> LlmGenerator:
    clock = kwargs.pop("clock", None) or ManualClock()
    limits = kwargs.pop("limits", None) or ProviderLimits(100, 100, 100_000, False)
    return LlmGenerator(
        "gemini",
        api_key=SECRET,
        transport=transport,
        clock=clock,
        limits=limits,
        **kwargs,
    )


def _run(tmp_path: Path, generator, **config):
    log = EventLog(tmp_path / "run.jsonl", "run")
    result = run_simulation(RunConfig(n=5, seed=1, **config), log, generator)
    log.close()
    return result, read_jsonl(log.path), log.path


def test_step1_stays_without_a_budget(tmp_path: Path):
    _, events, _path = _run(tmp_path, RandomGenerator(), steps=3, budget_tokens=20, tokens_per_unit=10)
    assert {event["type"] for event in events}.isdisjoint(BUDGET_EVENT_TYPES)
    assert "budget" not in events[0]["payload"]


def test_debit_credit_and_confirmation_follow_the_verifier(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 120), _response(BASE, 10)])
    generator = _gemini(transport)
    result, events, path = _run(tmp_path, generator, steps=2)
    assert result.best_centers == BASE
    debits = [event for event in events if event["payload"].get("reason") == "debit"]
    assert debits[0]["payload"]["balance"] == DEFAULT_BUDGET - 120
    credit = next(event for event in events if event["type"] == "credit_issued")
    assert credit["payload"]["reward"] == reward_tokens(achieved_radius(BASE), 10_000)
    assert credit["payload"]["immediate"] == credit["payload"]["reward"] * 25 // 100
    assert credit["payload"]["pending"] == credit["payload"]["reward"] - credit["payload"]["immediate"]
    confirmed = next(event for event in events if event["type"] == "progress_confirmed")
    assert confirmed["payload"]["paid"] == credit["payload"]["pending"]
    assert confirmed["payload"]["balance"] == credit["payload"]["balance"] + credit["payload"]["pending"]
    assert "1e-12" not in path.read_text(encoding="utf-8")
    assert SECRET not in path.read_text(encoding="utf-8")


def test_failed_hidden_check_claws_back_and_restores_the_best(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 10), _response(NUDGED, 10)])
    generator = _gemini(transport)
    result, events, path = _run(
        tmp_path,
        generator,
        steps=2,
        budget_tokens=1_000,
        tokens_per_unit=100_000_000,
    )
    assert result.best_centers == BASE
    evaluated = [event for event in events if event["type"] == "candidate_evaluated"]
    assert evaluated[1]["payload"]["is_best"] is False
    clawbacks = [event for event in events if event["payload"].get("reason") == "clawback"]
    assert clawbacks[-1]["payload"]["delta"] == -5
    assert clawbacks[-1]["payload"]["balance"] == 1_000 - 20 + reward_tokens(achieved_radius(BASE), 100_000_000)
    credits = [event for event in events if event["type"] == "credit_issued"]
    assert credits[-1]["payload"]["immediate"] == 5
    assert credits[-1]["payload"]["pending"] == 15
    text = path.read_text(encoding="utf-8")
    assert "1e-12" not in text
    assert SECRET not in text
    proposed = [event for event in events if event["type"] == "candidate_proposed"]
    logged_x = proposed[1]["payload"]["centers"][0][0]
    assert logged_x == pytest.approx(NUDGED[0][0])
    assert abs(logged_x - round_hidden(NUDGED[0][0])) > 1e-7


def test_unaffordable_call_is_not_sent_and_exact_spend_dies(tmp_path: Path):
    expensive = ScriptedTransport([_response(BASE, 120)])
    generator = _gemini(expensive)
    result, events, _path = _run(tmp_path, generator, steps=2, budget_tokens=50, tokens_per_unit=1)
    assert expensive.calls == []
    assert result.best_centers is None
    assert events[-1]["payload"]["reason"] == "unaffordable"
    assert not any(event["type"] == "agent_died" for event in events)
    assert events[1]["payload"]["balance"] == 50

    mortal = ScriptedTransport([_response(BASE, 40), _response(BASE, 40), _response(BASE, 40)])
    dying = _gemini(mortal)
    dead, dead_events, _path = _run(
        tmp_path / "dead",
        dying,
        steps=3,
        budget_tokens=80,
        tokens_per_unit=1,
    )
    assert len(mortal.calls) == 2
    assert dead_events[-2]["type"] == "agent_died"
    assert dead_events[-2]["payload"]["balance"] == 0
    assert dead_events[-1]["payload"]["reason"] == "agent_died"
    assert dead.best_radius == pytest.approx(achieved_radius(BASE))
    assert all(event["payload"]["balance"] >= 0 for event in dead_events if "balance" in event["payload"])


def test_food_in_the_same_step_can_keep_the_agent_alive(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40)])
    generator = _gemini(transport)
    _result, events, _path = _run(tmp_path, generator, steps=1, budget_tokens=40, tokens_per_unit=10_000)
    assert len(transport.calls) == 1
    assert not any(event["type"] == "agent_died" for event in events)
    assert events[-1]["payload"]["reason"] == "completed"
    assert events[-1]["payload"]["best_radius"] == pytest.approx(achieved_radius(BASE))


def test_daily_limit_does_not_zero_the_budget_or_kill(tmp_path: Path):
    clock = ManualClock()
    transport = ScriptedTransport([_response(BASE, 30), _response(BASE, 30)])
    generator = _gemini(
        transport,
        clock=clock,
        limits=ProviderLimits(rpm=1, rpd=1, tokens_per_day=20_000, limits_are_placeholders=True),
    )
    _result, events, _path = _run(tmp_path, generator, steps=2)
    assert len(transport.calls) == 1
    assert events[-1]["payload"]["reason"] == "provider_daily_limit"
    assert not any(event["type"] == "agent_died" for event in events)
    balances = [event["payload"]["balance"] for event in events if "balance" in event["payload"]]
    debit = next(event for event in events if event["payload"].get("reason") == "debit")
    assert debit["payload"]["delta"] == -30
    assert all(balance > 0 for balance in balances)


def test_minute_limit_waits_and_then_calls_again(tmp_path: Path):
    clock = ManualClock()
    transport = ScriptedTransport([_response(BASE, 15), _response(BASE, 15)])
    generator = _gemini(
        transport,
        clock=clock,
        limits=ProviderLimits(rpm=1, rpd=10, tokens_per_day=20_000, limits_are_placeholders=True),
    )
    _result, events, _path = _run(tmp_path, generator, steps=2)
    assert len(transport.calls) == 2
    assert clock.slept and clock.slept[0] > 0
    assert events[-1]["payload"]["reason"] == "completed"
    assert not any(event["type"] == "agent_died" for event in events)
    assert any(event["payload"].get("balance", 0) > 0 for event in events)


def test_missing_usage_is_not_estimated(tmp_path: Path):
    blank = gemini_response(5, 1, 80)
    del blank.body["usageMetadata"]
    transport = ScriptedTransport([blank, blank])
    generator = _gemini(transport)
    _result, events, path = _run(tmp_path, generator, steps=1, budget_tokens=500)
    debits = [event for event in events if event["payload"].get("reason") == "debit"]
    assert debits == []
    assert events[-1]["payload"]["reason"] == "completed"
    balances = [event["payload"]["balance"] for event in events if event["type"] in BUDGET_EVENT_TYPES]
    assert balances == [500]
    assert "80" not in path.read_text(encoding="utf-8")


def test_groq_debit_is_prompt_plus_completion(tmp_path: Path):
    body = {
        "choices": [{"message": {"content": json.dumps({"centers": [[x, y] for x, y in BASE]})}}],
        "usage": {"prompt_tokens": 8, "completion_tokens": 4, "total_tokens": 99},
    }
    transport = ScriptedTransport([HttpResult(200, {}, body)])
    generator = LlmGenerator("groq", api_key="k", transport=transport, clock=ManualClock())
    _result, events, _path = _run(tmp_path, generator, steps=1, budget_tokens=100, tokens_per_unit=1)
    debit = next(event for event in events if event["payload"].get("reason") == "debit")
    assert debit["payload"]["delta"] == -12
    assert debit["payload"]["balance"] == 88


def test_budget_curve_matches_the_events_in_python_and_javascript(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40), _response(NUDGED, 10)])
    generator = _gemini(transport)
    _result, events, path = _run(
        tmp_path,
        generator,
        steps=2,
        budget_tokens=2_000,
        tokens_per_unit=100_000_000,
    )
    view = fold(events)
    budget_events = [event for event in events if event["type"] in BUDGET_EVENT_TYPES]
    assert [point["balance"] for point in view["budget_series"]] == [
        event["payload"]["balance"] for event in budget_events
    ]
    assert view["budget"] == budget_events[-1]["payload"]["balance"]
    completed = subprocess.run(
        ["node", str(ROOT / "tests" / "fold_cli.mjs"), str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(completed.stdout) == view
