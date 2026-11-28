"""Tokenbudget. Kein Netz. Der Prüfer bleibt die einzige Einnahmequelle."""

import json
import subprocess
from pathlib import Path

import pytest

from ki_hormone.budget import (
    BUDGET_EVENT_TYPES,
    DEFAULT_BUDGET,
    TokenAccount,
    reward_tokens,
)
from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import RandomGenerator
from ki_hormone.holdout import holdout_radii, holdout_tasks
from ki_hormone.limits import ManualClock, ProviderLimits
from ki_hormone.llm import (
    MAX_OUTPUT_TOKENS,
    HttpResult,
    LlmGenerator,
    ScriptedTransport,
    count_prompt_tokens,
    gemini_response,
    reservation_for,
)
from ki_hormone.replay import budget_frame, fold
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


def test_credit_split_pays_three_quarters_immediately():
    account = TokenAccount(balance=1_000, tokens_per_unit=10_000)
    immediate, pending = account.issue_credit(100)
    assert (immediate, pending) == (75, 25)
    assert account.balance == 1_075
    paid = account.confirm()
    assert paid == 25
    assert account.balance == 1_100

    small = TokenAccount(balance=50, tokens_per_unit=10_000)
    immediate, pending = small.issue_credit(3)
    assert (immediate, pending) == (2, 1)
    assert small.balance == 52
    assert small.confirm() == 1
    assert small.balance == 53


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


def test_reservation_settles_to_the_reported_usage(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 120), _response(BASE, 10)])
    generator = _gemini(transport)
    result, events, path = _run(tmp_path, generator, steps=2)
    prompt = transport.calls[0]["payload"]["contents"][0]["parts"][0]["text"]
    reserved = count_prompt_tokens(prompt) + MAX_OUTPUT_TOKENS
    assert transport.calls[0]["payload"]["generationConfig"]["maxOutputTokens"] == MAX_OUTPUT_TOKENS
    reserve = next(event for event in events if event["payload"].get("reason") == "reserve")
    settle = next(event for event in events if event["payload"].get("reason") == "settle")
    assert reserve["payload"]["reserved"] == reserved
    assert reserve["payload"]["delta"] == -reserved
    assert settle["payload"]["actual"] == 120
    assert settle["payload"]["balance"] == DEFAULT_BUDGET - 120
    assert result.best_centers == BASE
    credit = next(event for event in events if event["type"] == "credit_issued")
    assert credit["payload"]["immediate"] == credit["payload"]["reward"] * 75 // 100
    assert credit["payload"]["pending"] == credit["payload"]["reward"] - credit["payload"]["immediate"]
    assert credit["seq"] > settle["seq"]
    holdout = next(event for event in events if event["type"] == "holdout_checked")
    assert holdout["seq"] > credit["seq"]
    assert holdout["payload"]["confirmed"] is True
    confirmed = next(event for event in events if event["type"] == "progress_confirmed")
    assert confirmed["seq"] > holdout["seq"]
    assert confirmed["payload"]["paid"] == credit["payload"]["pending"]
    assert SECRET not in path.read_text(encoding="utf-8")


def test_short_reservation_is_death_and_exact_spend_dies_without_food(tmp_path: Path):
    reserved = reservation_for(5)
    expensive = ScriptedTransport([_response(BASE, 120)])
    generator = _gemini(expensive)
    result, events, _path = _run(tmp_path, generator, steps=2, budget_tokens=reserved - 1, tokens_per_unit=1)
    assert expensive.calls == []
    assert result.best_centers is None
    assert events[-1]["payload"]["reason"] == "agent_died"
    died = next(event for event in events if event["type"] == "agent_died")
    assert died["payload"]["balance"] == reserved - 1

    mortal = ScriptedTransport([_response(BASE, reserved)])
    dying = _gemini(mortal)
    dead, dead_events, _path = _run(
        tmp_path / "dead",
        dying,
        steps=2,
        budget_tokens=reserved,
        tokens_per_unit=1,
    )
    assert len(mortal.calls) == 1
    assert dead_events[-2]["type"] == "agent_died"
    assert dead_events[-2]["payload"]["balance"] == 0
    assert dead.best_radius == pytest.approx(achieved_radius(BASE))
    assert not any(event["type"] == "holdout_checked" for event in dead_events)
    assert all(event["payload"]["balance"] >= 0 for event in dead_events if "balance" in event["payload"])


def test_food_is_credited_before_the_death_check_and_the_quarter_is_not(tmp_path: Path):
    reserved = reservation_for(5)
    transport = ScriptedTransport([_response(BASE, reserved)])
    generator = _gemini(transport)
    _result, events, _path = _run(tmp_path, generator, steps=1, budget_tokens=reserved, tokens_per_unit=10_000)
    assert len(transport.calls) == 1
    assert not any(event["type"] == "agent_died" for event in events)
    settle = next(event for event in events if event["payload"].get("reason") == "settle")
    credit = next(event for event in events if event["type"] == "credit_issued")
    assert settle["payload"]["balance"] == 0
    assert credit["payload"]["immediate"] > 0
    assert credit["payload"]["balance"] == credit["payload"]["immediate"]
    assert credit["seq"] > settle["seq"]

    radius = achieved_radius(BASE)
    per_unit = 1
    while reward_tokens(radius, per_unit) != 1:
        per_unit += 1
        if per_unit > 20:
            raise AssertionError("no unit price yields a one-token reward")
    assert reward_tokens(radius, per_unit) * 75 // 100 == 0
    starving = ScriptedTransport([_response(BASE, reserved)])
    dying = _gemini(starving)
    _dead, dead_events, _path = _run(
        tmp_path / "quarter",
        dying,
        steps=1,
        budget_tokens=reserved,
        tokens_per_unit=per_unit,
    )
    assert dead_events[-2]["type"] == "agent_died"
    assert dead_events[-2]["payload"]["balance"] == 0
    assert not any(event["type"] == "progress_confirmed" for event in dead_events)
    assert not any(event["type"] == "holdout_checked" for event in dead_events)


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
    settle = next(event for event in events if event["payload"].get("actual") == 30)
    assert settle["payload"]["reason"] == "settle"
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


def test_missing_usage_keeps_the_reservation_without_a_guess(tmp_path: Path):
    blank = gemini_response(5, 1, 80)
    del blank.body["usageMetadata"]
    transport = ScriptedTransport([blank, blank])
    generator = _gemini(transport)
    reserved = reservation_for(5)
    _result, events, path = _run(tmp_path, generator, steps=1, budget_tokens=reserved * 3)
    settles = [event for event in events if event["payload"].get("reason") == "settle"]
    assert len(settles) == 2
    assert all(event["payload"]["actual"] is None for event in settles)
    assert events[-1]["payload"]["reason"] == "completed"
    assert settles[-1]["payload"]["balance"] == reserved * 3 - 2 * reserved
    assert all(80 not in event["payload"].values() for event in events)


def test_both_unreadable_attempts_are_debited(tmp_path: Path):
    def broken(tokens: int) -> HttpResult:
        return HttpResult(
            200,
            {},
            {
                "candidates": [{"content": {"parts": [{"text": "nope"}]}}],
                "usageMetadata": {
                    "promptTokenCount": tokens - 10,
                    "candidatesTokenCount": 10,
                    "totalTokenCount": tokens,
                },
            },
        )

    transport = ScriptedTransport([broken(41), broken(57)])
    generator = _gemini(transport)
    _result, events, _path = _run(tmp_path, generator, steps=1, budget_tokens=reservation_for(5) * 3)
    assert len(transport.calls) == 2
    actuals = [event["payload"]["actual"] for event in events if event["payload"].get("reason") == "settle"]
    assert actuals == [41, 57]
    assert events[-1]["payload"]["reason"] == "completed"
    assert not any(event["type"] == "agent_died" for event in events)
    last_balance = [event for event in events if event["payload"].get("reason") == "settle"][-1]["payload"]["balance"]
    assert last_balance == reservation_for(5) * 3 - 41 - 57


def test_holdout_pays_the_quarter_only_when_it_confirms(tmp_path: Path):
    assert achieved_radius(TINY) <= max(holdout_radii(5))
    transport = ScriptedTransport([_response(TINY, 30)])
    generator = _gemini(transport)
    result, events, path = _run(tmp_path, generator, steps=1, budget_tokens=reservation_for(5) + 100)
    assert result.best_centers == TINY
    credit = next(event for event in events if event["type"] == "credit_issued")
    holdout = next(event for event in events if event["type"] == "holdout_checked")
    assert holdout["payload"]["confirmed"] is False
    assert holdout["payload"]["radii"] == holdout_radii(5)
    assert holdout["payload"]["candidate_radius"] == pytest.approx(achieved_radius(TINY))
    assert not any(event["type"] == "progress_confirmed" for event in events)
    assert not any(event["payload"].get("reason") == "clawback" for event in events)
    assert holdout["payload"]["balance"] == credit["payload"]["balance"]
    prompt = transport.calls[0]["payload"]["contents"][0]["parts"][0]["text"]
    for task in holdout_tasks(5):
        for x, y in task:
            assert f"{x:.8f}" not in prompt
            assert f"{y:.8f}" not in prompt
    assert "1000003" not in prompt
    assert SECRET not in path.read_text(encoding="utf-8")


def test_groq_debit_is_prompt_plus_completion(tmp_path: Path):
    body = {
        "choices": [{"message": {"content": json.dumps({"centers": [[x, y] for x, y in BASE]})}}],
        "usage": {"prompt_tokens": 8, "completion_tokens": 4, "total_tokens": 99},
    }
    transport = ScriptedTransport([HttpResult(200, {}, body)])
    generator = LlmGenerator("groq", api_key="k", transport=transport, clock=ManualClock())
    budget = reservation_for(5) + 50
    _result, events, _path = _run(tmp_path, generator, steps=1, budget_tokens=budget, tokens_per_unit=1)
    settle = next(event for event in events if event["payload"].get("reason") == "settle")
    assert settle["payload"]["actual"] == 12
    assert settle["payload"]["balance"] == budget - 12


def test_budget_curve_matches_the_events_in_python_and_javascript(tmp_path: Path):
    transport = ScriptedTransport([_response(BASE, 40), _response(BASE, 10)])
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
    narrow = budget_frame([{"balance": 99_900}, {"balance": 99_800}], 100_000)
    assert narrow["yMin"] > 90_000
    assert narrow["showDeath"] is False
    assert narrow["yMax"] - narrow["yMin"] < 1_000
    spanned = budget_frame([{"balance": 100_000}, {"balance": 99_900}], 100_000)
    assert spanned["showStart"] is True
    assert spanned["showDeath"] is False
    touched = budget_frame([{"balance": 0}, {"balance": 40}], 40)
    assert touched["showDeath"] is True
    compared = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            "import { budgetFrame } from './src/ki_hormone/static/reducer.mjs';"
            "const frame = budgetFrame([{balance: 99900}, {balance: 99800}], 100000);"
            "console.log(JSON.stringify(frame));",
        ],
        check=True,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    parsed = json.loads(compared.stdout)
    assert parsed["showDeath"] is False
    assert parsed["yMin"] == pytest.approx(narrow["yMin"])
    assert parsed["yMax"] == pytest.approx(narrow["yMax"])
