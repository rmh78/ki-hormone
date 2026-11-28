import json
from pathlib import Path

import pytest

from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.limits import GROQ_TABLE, ManualClock, ProviderLimits
from ki_hormone.llm import (
    GEMINI_MODEL,
    GROQ_MODEL,
    HttpResult,
    LlmFailure,
    LlmGenerator,
    MissingApiKey,
    ScriptedTransport,
    build_generator,
    gemini_response,
)
from ki_hormone.simulation import RunConfig, run_simulation


SECRET = "super-secret-value-not-for-logs"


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


def test_usage_is_recorded_and_missing_usage_is_not_estimated():
    good = gemini_response(5, 1, total_tokens=120)
    missing = gemini_response(5, 1, total_tokens=120)
    del missing.body["usageMetadata"]
    transport = ScriptedTransport([missing, missing])
    generator = _gemini(transport)
    from ki_hormone.generators import SearchState
    from random import Random

    state = SearchState(5, 1, None, None, Random(0))
    with pytest.raises(Exception):
        generator.propose(state)
    assert generator.last_action["outcome"] == "error"
    assert generator.last_action["detail"] == "unreadable"
    assert "totalTokenCount" not in generator.last_action
    dumped = json.dumps(generator.last_action)
    assert "120" not in dumped


def test_valid_usage_and_no_hormone_prompt(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    transport = ScriptedTransport([gemini_response(5, 1, total_tokens=120)])
    generator = _gemini(transport)
    from ki_hormone.generators import SearchState
    from random import Random

    centers = generator.propose(SearchState(5, 1, None, None, Random(0)))
    assert len(centers) == 5
    assert generator.last_action["totalTokenCount"] == 120
    assert generator.last_action["provider"] == "gemini"
    assert generator.last_action["model"] == GEMINI_MODEL
    assert generator.last_action["limits_are_placeholders"] is False
    prompt = transport.calls[0]["payload"]["contents"][0]["parts"][0]["text"]
    for word in ("Dopamin", "Noradrenalin", "Serotonin", "Acetylcholin", "Cortisol"):
        assert word not in prompt
    assert transport.calls[0]["payload"]["generationConfig"]["temperature"] == 0.7
    assert transport.calls[0]["payload"]["generationConfig"]["maxOutputTokens"] == 256
    assert transport.calls[0]["headers"]["x-goog-api-key"] == SECRET
    assert SECRET not in transport.calls[0]["url"]


def test_retry_after_waits_and_daily_stop_ends_the_run(tmp_path: Path):
    clock = ManualClock()
    retry = gemini_response(5, 1, total_tokens=30)
    retry.status = 429
    retry.headers = {"Retry-After": "2"}
    success = gemini_response(5, 1, total_tokens=30)
    transport = ScriptedTransport([retry, success])
    generator = _gemini(transport, clock=clock, limits=ProviderLimits(100, 20, 50_000, False))
    log = EventLog(tmp_path / "run.jsonl", "run")
    result = run_simulation(RunConfig(n=5, seed=1, steps=1), log, generator)
    log.close()
    assert clock.slept[0] >= 2
    events = read_jsonl(log.path)
    action = next(event for event in events if event["type"] == "agent_action")
    assert action["payload"]["totalTokenCount"] == 30
    assert SECRET not in log.path.read_text(encoding="utf-8")
    assert result.best_centers is not None

    long_wait = gemini_response(5, 2, total_tokens=10)
    long_wait.status = 429
    long_wait.headers = {"Retry-After": "120"}
    blocked = ScriptedTransport([long_wait])
    stopper = _gemini(blocked, limits=ProviderLimits(100, 20, 50_000, False))
    log2 = EventLog(tmp_path / "stop.jsonl", "run2")
    run_simulation(RunConfig(n=5, seed=1, steps=3), log2, stopper)
    log2.close()
    finished = [event for event in read_jsonl(log2.path) if event["type"] == "run_finished"][-1]
    assert finished["payload"]["reason"] == "provider_daily_limit"
    assert len(blocked.calls) == 1


def test_daily_counter_blocks_the_next_call():
    transport = ScriptedTransport([gemini_response(5, 1, 20), gemini_response(5, 2, 20)])
    generator = _gemini(transport, limits=ProviderLimits(100, 1, 50_000, False))
    log_path_events = []
    from ki_hormone.generators import SearchState
    from random import Random

    state = SearchState(5, 1, None, None, Random(1))
    generator.propose(state)
    with pytest.raises(Exception) as caught:
        generator.propose(state)
    assert caught.value.fatal == "provider_daily_limit"
    assert len(transport.calls) == 1
    assert log_path_events == []


def test_placeholders_and_groq_stays_idle():
    transport = ScriptedTransport([gemini_response(5, 1, 15)])
    generator = LlmGenerator("gemini", api_key="k", transport=transport, clock=ManualClock())
    from ki_hormone.generators import SearchState
    from random import Random

    generator.propose(SearchState(5, 1, None, None, Random(0)))
    assert generator.last_action["rpm"] == 2
    assert generator.last_action["rpd"] == 10
    assert generator.last_action["tokens_per_day"] == 20_000
    assert generator.last_action["limits_are_placeholders"] is True
    assert "api.groq.com" not in transport.calls[0]["url"]
    assert GROQ_TABLE.tokens_per_day == 200_000


def test_missing_key_and_ollama_model(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(MissingApiKey):
        LlmGenerator("gemini", transport=ScriptedTransport([]))
    with pytest.raises(ValueError):
        LlmGenerator("ollama", model="gemma4:e4b", transport=ScriptedTransport([]))
    ollama = LlmGenerator("ollama", transport=ScriptedTransport([]))
    assert ollama.model == "llama3.2:3b"


def test_bad_json_is_retried_once_then_dropped(tmp_path: Path):
    bad = gemini_response(5, 1, 12)
    bad.body["candidates"][0]["content"]["parts"][0]["text"] = "nope"
    transport = ScriptedTransport([bad, bad])
    generator = _gemini(transport)
    log = EventLog(tmp_path / "bad.jsonl", "bad")
    run_simulation(RunConfig(n=5, seed=1, steps=1), log, generator)
    log.close()
    events = read_jsonl(log.path)
    action = [event for event in events if event["type"] == "agent_action"][0]
    assert action["payload"]["detail"] == "unreadable"
    assert not any(event["type"] == "candidate_proposed" for event in events)
    assert events[-1]["type"] == "run_finished"
    assert len(transport.calls) == 2


def test_unreachable_invents_no_centers(tmp_path: Path):
    transport = ScriptedTransport([ConnectionError("down")])
    generator = _gemini(transport)
    log = EventLog(tmp_path / "down.jsonl", "down")
    run_simulation(RunConfig(n=5, seed=1, steps=2), log, generator)
    log.close()
    events = read_jsonl(log.path)
    assert not any(event["type"] == "candidate_proposed" for event in events)
    assert events[-1]["payload"]["reason"] == "unreachable"


def test_fake_builder_does_not_need_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    generator = build_generator("fake")
    from ki_hormone.generators import SearchState
    from random import Random

    centers = generator.propose(SearchState(6, 1, None, None, Random(0)))
    assert len(centers) == 6
    assert generator.last_action["provider"] == "fake"
    assert generator.last_action["totalTokenCount"] > 0


def test_worse_model_packing_is_not_adopted(tmp_path: Path):
    first = gemini_response(5, 1, 40)
    second = gemini_response(5, 2, 40)
    second.body["candidates"][0]["content"]["parts"][0]["text"] = json.dumps(
        {"centers": [[0.5, 0.5]] * 5}
    )
    generator = _gemini(ScriptedTransport([first, second]))
    log = EventLog(tmp_path / "judge.jsonl", "judge")
    result = run_simulation(RunConfig(n=5, seed=1, steps=2), log, generator)
    log.close()
    events = read_jsonl(log.path)
    evaluated = [event for event in events if event["type"] == "candidate_evaluated"]
    assert evaluated[1]["payload"]["is_best"] is False
    assert result.best_centers == [tuple(point) for point in json.loads(
        first.body["candidates"][0]["content"]["parts"][0]["text"]
    )["centers"]]


def _state():
    from random import Random

    from ki_hormone.generators import SearchState

    return SearchState(5, 1, None, None, Random(0))


def _http_error(status: int, code: str, message: str, headers: dict | None = None) -> HttpResult:
    result = gemini_response(5, 1, total_tokens=20)
    result.status = status
    result.headers = dict(headers or {})
    result.body = {"error": {"code": status, "status": code, "message": message}}
    return result


def test_default_model_and_gemini_env_override(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    transport = ScriptedTransport([gemini_response(5, 1, total_tokens=20)])
    generator = _gemini(transport)
    generator.propose(_state())
    assert generator.model == GEMINI_MODEL == "gemini-3.1-flash-lite"
    assert generator.last_action["model"] == "gemini-3.1-flash-lite"
    assert "/models/gemini-3.1-flash-lite:generateContent" in transport.calls[0]["url"]

    monkeypatch.setenv("GEMINI_MODEL", "gemini-custom-test")
    override = ScriptedTransport([gemini_response(5, 1, total_tokens=20)])
    chosen = _gemini(override)
    chosen.propose(_state())
    assert chosen.last_action["model"] == "gemini-custom-test"
    assert "/models/gemini-custom-test:generateContent" in override.calls[0]["url"]

    pinned = _gemini(ScriptedTransport([gemini_response(5, 1, total_tokens=20)]), model="pinned-model")
    pinned.propose(_state())
    assert pinned.last_action["model"] == "pinned-model"


def test_groq_model_comes_from_the_env(monkeypatch):
    monkeypatch.delenv("GROQ_MODEL", raising=False)

    def groq_ok() -> HttpResult:
        return HttpResult(
            200,
            {},
            {
                "choices": [{"message": {"content": json.dumps({"centers": [[0.2, 0.2]] * 5})}}],
                "usage": {"prompt_tokens": 8, "completion_tokens": 4, "total_tokens": 12},
            },
        )

    plain = ScriptedTransport([groq_ok()])
    generator = LlmGenerator("groq", api_key="k", transport=plain, clock=ManualClock())
    generator.propose(_state())
    assert generator.last_action["model"] == GROQ_MODEL == "openai/gpt-oss-20b"
    assert plain.calls[0]["payload"]["model"] == "openai/gpt-oss-20b"

    monkeypatch.setenv("GROQ_MODEL", "openai/custom-test")
    custom = ScriptedTransport([groq_ok()])
    chosen = LlmGenerator("groq", api_key="k", transport=custom, clock=ManualClock())
    chosen.propose(_state())
    assert chosen.last_action["model"] == "openai/custom-test"
    assert custom.calls[0]["payload"]["model"] == "openai/custom-test"


@pytest.mark.parametrize("status", [500, 502, 503, 504])
def test_transient_status_retries_then_succeeds(status: int):
    clock = ManualClock()
    transport = ScriptedTransport([
        _http_error(status, "UNAVAILABLE", "busy"),
        gemini_response(5, 1, total_tokens=30),
    ])
    generator = _gemini(transport, clock=clock)
    centers = generator.propose(_state())
    assert len(centers) == 5
    assert clock.slept == [pytest.approx(1.01)]
    assert len(transport.calls) == 2
    assert generator.last_action["outcome"] == "ok"


def test_503_exhaustion_puts_google_detail_in_the_event(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    clock = ManualClock()
    message = "This model is currently experiencing high demand"
    headers = {"x-request-id": "header-only-token", "x-goog-api-key": SECRET}
    transport = ScriptedTransport([
        _http_error(503, "UNAVAILABLE", message, headers) for _ in range(4)
    ])
    generator = _gemini(transport, clock=clock)
    log = EventLog(tmp_path / "busy.jsonl", "busy")
    run_simulation(RunConfig(n=5, seed=1, steps=3), log, generator)
    log.close()
    text = log.path.read_text(encoding="utf-8")
    events = read_jsonl(log.path)
    action = next(event for event in events if event["type"] == "agent_action")
    detail = action["payload"]["detail"]
    assert detail == f"503 UNAVAILABLE: {message}"
    assert action["payload"]["model"] == GEMINI_MODEL
    assert SECRET not in detail
    assert SECRET not in text
    assert "header-only-token" not in detail
    assert "x-request-id" not in detail
    assert clock.slept == [pytest.approx(1.01), pytest.approx(2.01), pytest.approx(4.01)]
    assert len(transport.calls) == 4
    assert events[-1]["payload"]["reason"] == "provider_error"


@pytest.mark.parametrize(
    ("status", "code", "message"),
    [(400, "INVALID_ARGUMENT", "bad request"), (403, "PERMISSION_DENIED", "forbidden")],
)
def test_client_error_keeps_status_and_drops_the_key(status: int, code: str, message: str):
    clock = ManualClock()
    transport = ScriptedTransport([
        _http_error(
            status,
            code,
            f"{message} {SECRET}",
            {"x-request-id": "header-only-token", "x-goog-api-key": SECRET},
        ),
        gemini_response(5, 1, total_tokens=20),
    ])
    generator = _gemini(transport, clock=clock)
    with pytest.raises(LlmFailure) as caught:
        generator.propose(_state())
    detail = generator.last_action["detail"]
    assert detail == f"{status} {code}: {message}"
    assert SECRET not in detail
    assert SECRET not in json.dumps(generator.last_action)
    assert "header-only-token" not in detail
    assert clock.slept == []
    assert len(transport.calls) == 1
    assert caught.value.fatal == "provider_error"
