import asyncio
import json
import subprocess
from pathlib import Path

from aiohttp.test_utils import TestClient, TestServer

from ki_hormone.events import read_jsonl
from ki_hormone.server import STATIC_DIR, create_app

ROOT = Path(__file__).resolve().parents[1]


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
    assert 'id="role"' in html
    assert 'id="link"' in html
    assert "verbunden" in script
    assert "verbinde neu" in html
    assert 'id="group"' in html
    assert "du hast gestartet" in script
    assert "zuschauen" in script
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


def test_pages_are_not_stored_in_the_cache(tmp_path):
    asyncio.run(_pages_are_not_cached(tmp_path))


def test_a_new_connection_backfills_the_current_run(tmp_path):
    asyncio.run(_reconnect_backfills(tmp_path))


def test_a_later_run_replaces_the_view():
    from ki_hormone.replay import fold

    events = [
        {"type": "run_started", "seq": 1, "payload": {"n": 5, "seed": 1, "generator": "local", "group": "H"}},
        {"type": "run_finished", "seq": 2, "payload": {"reason": "completed", "steps_completed": 1, "best_radius": 0.05}},
        {"type": "run_started", "seq": 1, "payload": {"n": 9, "seed": 4, "generator": "local", "group": "P"}},
        {
            "type": "candidate_evaluated",
            "seq": 2,
            "payload": {
                "step": 1,
                "achieved_radius": 0.11,
                "valid": True,
                "centers": [],
                "overlaps": [],
                "boundary_violations": [],
            },
        },
    ]
    view = fold(events)
    assert view["n"] == 9
    assert view["seed"] == 4
    assert view["group"] == "P"
    assert view["generator"] == "local"
    assert view["current_radius"] == 0.11
    assert view["status"] == "running"
    completed = subprocess.run(
        ["node", str(ROOT / "tests" / "connection_cli.mjs")],
        check=True,
        capture_output=True,
        text=True,
    )
    assert completed.stdout == ""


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
                    assert data.get("ok") is True
                    if data.get("role") is not None:
                        assert data.get("role") == "starter"
                    continue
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
            data = {}
            while data.get("ok") is not False:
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


def test_second_client_catches_up_and_sees_the_same_run(tmp_path):
    asyncio.run(_second_client_catches_up(tmp_path))


def test_closing_the_starter_does_not_stop_the_run(tmp_path):
    asyncio.run(_starter_can_leave(tmp_path))


def test_spectator_pause_holds_the_central_run(tmp_path):
    asyncio.run(_spectator_pauses(tmp_path))


async def _read_until(socket, predicate, timeout: float = 8):
    collected = []
    while True:
        message = await asyncio.wait_for(socket.receive(), timeout=timeout)
        data = json.loads(message.data)
        collected.append(data)
        if predicate(data):
            return collected


def _events(messages):
    return [item for item in messages if item.get("channel") != "control"]


async def _second_client_catches_up(tmp_path: Path):
    client = await _client(tmp_path)
    socket_a = await client.ws_connect("/ws")
    try:
        await socket_a.send_json(
            {"action": "start", "n": 5, "seed": 3, "steps": 16, "generator": "fake", "interval_ms": 40}
        )
        starter_role = None
        while True:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            if data.get("role") == "starter":
                starter_role = data["role"]
            if data.get("type") == "candidate_evaluated":
                break
        assert starter_role == "starter"
        socket_b = await client.ws_connect("/ws")
        try:
            messages = await _read_until(socket_b, lambda item: item.get("type") == "run_finished")
        finally:
            await socket_b.close()
        roles = [item.get("role") for item in messages if item.get("channel") == "control"]
        assert "spectator" in roles
        assert "starter" not in roles
        events = _events(messages)
        assert events[0]["type"] == "run_started"
        assert events[0]["seq"] == 1
        assert [item["seq"] for item in events] == list(range(1, len(events) + 1))
        assert events[-1]["payload"]["reason"] == "completed"
        assert events[-1]["payload"]["steps_completed"] == 16
        text = (tmp_path / f"{events[0]['run_id']}.jsonl").read_text(encoding="utf-8")
        assert '"channel"' not in text
    finally:
        await socket_a.close()
        await client.close()


async def _starter_can_leave(tmp_path: Path):
    client = await _client(tmp_path)
    socket_a = await client.ws_connect("/ws")
    socket_b = await client.ws_connect("/ws")
    try:
        reader = asyncio.create_task(
            _read_until(socket_b, lambda item: item.get("type") == "run_finished")
        )
        await socket_a.send_json(
            {"action": "start", "n": 5, "seed": 4, "steps": 12, "generator": "fake", "interval_ms": 30}
        )
        while True:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            if data.get("type") == "candidate_evaluated":
                break
        await socket_a.close()
        messages = await reader
        finished = _events(messages)[-1]
        assert finished["type"] == "run_finished"
        assert finished["payload"]["reason"] == "completed"
        assert finished["payload"]["steps_completed"] == 12
    finally:
        await socket_b.close()
        await client.close()


async def _spectator_pauses(tmp_path: Path):
    client = await _client(tmp_path)
    socket_a = await client.ws_connect("/ws")
    socket_b = await client.ws_connect("/ws")
    try:
        await socket_a.send_json(
            {"action": "start", "n": 5, "seed": 5, "steps": 30, "generator": "local", "interval_ms": 80}
        )
        while True:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            if data.get("type") == "candidate_evaluated":
                break
        await socket_b.send_json({"action": "pause"})
        paused = False
        while not paused:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            paused = data.get("type") == "run_paused"
        try:
            await asyncio.wait_for(socket_a.receive(), timeout=0.4)
            quiet = False
        except asyncio.TimeoutError:
            quiet = True
        assert quiet
        await socket_b.send_json({"action": "resume"})
        resumed = False
        while not resumed:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            resumed = data.get("type") in ("run_resumed", "candidate_proposed")
        assert resumed
        await socket_b.send_json({"action": "stop"})
        stopped = False
        while not stopped:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            stopped = data.get("type") == "run_finished"
        assert data["payload"]["reason"] == "stopped"
    finally:
        await socket_a.close()
        await socket_b.close()
        await client.close()


async def _pages_are_not_cached(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        for path in ("/", "/static/style.css", "/static/app.mjs", "/static/reducer.mjs", "/static/connection.mjs"):
            response = await client.get(path)
            assert response.status == 200
            assert response.headers["Cache-Control"] == "no-store"
    finally:
        await client.close()


async def _reconnect_backfills(tmp_path: Path):
    client = await _client(tmp_path)
    socket_a = await client.ws_connect("/ws")
    try:
        await socket_a.send_json(
            {"action": "start", "n": 5, "seed": 2, "steps": 30, "generator": "local", "interval_ms": 40}
        )
        while True:
            data = json.loads((await asyncio.wait_for(socket_a.receive(), timeout=5)).data)
            if data.get("type") == "candidate_evaluated":
                break
        await socket_a.close()
        socket_b = await client.ws_connect("/ws")
        try:
            messages = []
            while True:
                data = json.loads((await asyncio.wait_for(socket_b.receive(), timeout=5)).data)
                if data.get("channel") == "control":
                    continue
                messages.append(data)
                if messages[0]["type"] == "run_started" and any(
                    item.get("type") == "candidate_evaluated" for item in messages
                ):
                    break
            assert messages[0]["type"] == "run_started"
            assert any(item.get("type") == "candidate_evaluated" for item in messages)
            await socket_b.send_json({"action": "stop"})
        finally:
            await socket_b.close()
    finally:
        await client.close()


async def _gemini_without_key(tmp_path: Path):
    client = await _client(tmp_path)
    try:
        async with client.ws_connect("/ws") as socket:
            await socket.send_json(
                {"action": "start", "n": 5, "seed": 1, "steps": 1, "generator": "gemini", "interval_ms": 0}
            )
            data = {}
            while "error" not in data:
                data = json.loads((await asyncio.wait_for(socket.receive(), timeout=5)).data)
            assert data["channel"] == "control"
            assert "GEMINI_API_KEY" in data["error"]
        assert list(tmp_path.glob("*.jsonl")) == []
    finally:
        await client.close()
