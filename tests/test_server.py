import asyncio
import json
from pathlib import Path

from aiohttp.test_utils import TestClient, TestServer

from ki_hormone.events import read_jsonl
from ki_hormone.server import STATIC_DIR, create_app


async def _client(runs: Path):
    client = TestClient(TestServer(create_app(runs)))
    await client.start_server()
    return client


def test_index_has_empty_reference_and_names_the_source():
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    reference = html.split('id="reference"', 1)[1].split(">", 1)[0]
    assert "value=" not in reference
    assert "https://www.packomania.com/csq/" in html
    script = (STATIC_DIR / "app.mjs").read_text(encoding="utf-8")
    assert "referenceRadius = null" in script
    assert 'id="llm-detail"' in html
    assert "PACKOMANIA" not in script


def test_page_and_live_log_match(tmp_path):
    asyncio.run(_page_and_live_log(tmp_path))


def test_invalid_start_is_a_control_message(tmp_path):
    asyncio.run(_invalid_start(tmp_path))


def test_pause_stops_candidates_until_resume(tmp_path):
    asyncio.run(_pause(tmp_path))


def test_fake_provider_reports_tokens_without_a_key(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    asyncio.run(_fake_provider(tmp_path))


def test_gemini_without_key_does_not_start(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    asyncio.run(_gemini_without_key(tmp_path))


async def _page_and_live_log(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        page = await client.get("/")
        assert page.status == 200
        body = await page.text()
        assert "Kreispackung" in body
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {"action": "start", "n": 6, "seed": 2, "steps": 6, "generator": "random", "interval_ms": 0}
            )
            received = []
            while True:
                message = await asyncio.wait_for(socket.receive(), timeout=5)
                data = json.loads(message.data)
                if data.get("channel") == "control":
                    raise AssertionError(data)
                received.append(data)
                if data.get("type") == "run_finished":
                    break
        run_id = received[0]["run_id"]
        stored = read_jsonl(tmp_path / f"{run_id}.jsonl")
        assert stored == received
        fetched = await client.get(f"/api/runs/{run_id}")
        assert fetched.status == 200
        assert (await fetched.text()).splitlines()[0] == json.dumps(stored[0], ensure_ascii=False, separators=(",", ":"))
    finally:
        await client.close()


async def _invalid_start(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {"action": "start", "n": 3, "seed": 1, "steps": 4, "generator": "random", "interval_ms": 0}
            )
            message = await asyncio.wait_for(socket.receive(), timeout=5)
            data = json.loads(message.data)
            assert data["channel"] == "control"
            assert data["ok"] is False
        assert list(tmp_path.glob("*.jsonl")) == []
    finally:
        await client.close()


async def _pause(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {
                    "action": "start",
                    "n": 5,
                    "seed": 1,
                    "steps": 30,
                    "generator": "local",
                    "interval_ms": 200,
                }
            )
            saw_candidate = False
            while not saw_candidate:
                data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
                saw_candidate = data.get("type") == "candidate_evaluated"
            await socket.send_json({"action": "pause"})
            paused = False
            while not paused:
                data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
                paused = data.get("type") == "run_paused"
            with_timeout = False
            try:
                await asyncio.wait_for(socket.receive(), timeout=0.45)
            except asyncio.TimeoutError:
                with_timeout = True
            assert with_timeout
            await socket.send_json({"action": "resume"})
            resumed = False
            while not resumed:
                data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
                resumed = data.get("type") in ("run_resumed", "candidate_proposed")
            assert resumed
    finally:
        await client.close()


async def _fake_provider(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {"action": "start", "n": 6, "seed": 1, "steps": 2, "generator": "fake", "interval_ms": 0}
            )
            actions = []
            while True:
                data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
                if data.get("type") == "agent_action":
                    actions.append(data["payload"])
                if data.get("type") == "run_finished":
                    break
        assert actions[0]["provider"] == "fake"
        assert actions[0]["model"] == "gemini-3.1-flash-lite"
        assert actions[0]["totalTokenCount"] > 0
        assert actions[0]["limits_are_placeholders"] is True
        assert "remaining_requests" in actions[0]
        log = next(tmp_path.glob("*.jsonl")).read_text(encoding="utf-8")
        assert "GEMINI_API_KEY" not in log
    finally:
        await client.close()


async def _gemini_without_key(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {"action": "start", "n": 5, "seed": 1, "steps": 1, "generator": "gemini", "interval_ms": 0}
            )
            data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
            assert data["channel"] == "control"
            assert "GEMINI_API_KEY" in data["error"]
        assert list(tmp_path.glob("*.jsonl")) == []
    finally:
        await client.close()
