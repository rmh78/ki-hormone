"""Lokaler Server: statische Ansicht und ein WebSocket."""

from __future__ import annotations

import asyncio
import mimetypes
import os
import re
import threading
import uuid
from pathlib import Path

from aiohttp import web

from ki_hormone.events import EventLog, encode_event
from ki_hormone.llm import MissingApiKey, build_generator
from ki_hormone.simulation import RunConfig, RunControl, run_simulation

STATIC_DIR = Path(__file__).resolve().parent / "static"
RUN_ID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
RUNS_DIR: web.AppKey[Path] = web.AppKey("runs_dir", Path)
mimetypes.add_type("text/javascript", ".mjs")


def create_app(runs_dir: Path | None = None) -> web.Application:
    root = runs_dir or Path.cwd() / "runs"
    app = web.Application()
    app[RUNS_DIR] = root
    app.router.add_get("/", index)
    app.router.add_get("/ws", websocket_handler)
    app.router.add_get("/api/runs", list_runs)
    app.router.add_get("/api/runs/{run_id}", get_run)
    app.router.add_static("/static", STATIC_DIR, show_index=False)
    return app


async def index(_request: web.Request) -> web.Response:
    return web.FileResponse(STATIC_DIR / "index.html")


def _control_message(error: str) -> str:
    return encode_event({"channel": "control", "ok": False, "error": error})


def _parse_start(data: dict) -> RunConfig | str:
    try:
        n = data["n"]
        seed = data["seed"]
        steps = data["steps"]
        generator_name = data["generator"]
        interval_ms = data.get("interval_ms", 40)
    except KeyError as exc:
        return f"missing field {exc.args[0]}"
    if isinstance(n, bool) or not isinstance(n, int) or not 5 <= n <= 30:
        return "n must be an integer from 5 to 30"
    if isinstance(seed, bool) or not isinstance(seed, int):
        return "seed must be an integer"
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= 10000:
        return "steps must be an integer from 1 to 10000"
    if generator_name not in {"random", "local", "fake", "gemini", "groq", "ollama"}:
        return "generator must be random, local, fake, gemini, groq, or ollama"
    if isinstance(interval_ms, bool) or not isinstance(interval_ms, (int, float)):
        return "interval_ms must be a number"
    if not 0 <= float(interval_ms) <= 5000:
        return "interval_ms must be from 0 to 5000"
    return RunConfig(
        n=n,
        seed=seed,
        steps=steps,
        interval_s=float(interval_ms) / 1000.0,
    )


async def list_runs(request: web.Request) -> web.Response:
    root: Path = request.app[RUNS_DIR]
    root.mkdir(parents=True, exist_ok=True)
    runs = []
    for path in sorted(root.glob("*.jsonl"), key=lambda item: item.stat().st_mtime, reverse=True):
        run_id = path.stem
        if RUN_ID_RE.match(run_id):
            runs.append({"run_id": run_id, "bytes": path.stat().st_size})
    return web.json_response({"runs": runs[:50]})


async def get_run(request: web.Request) -> web.Response:
    run_id = request.match_info["run_id"]
    if not RUN_ID_RE.match(run_id):
        raise web.HTTPNotFound()
    path: Path = request.app[RUNS_DIR] / f"{run_id}.jsonl"
    if not path.is_file():
        raise web.HTTPNotFound()
    return web.Response(text=path.read_text(encoding="utf-8"), content_type="text/plain")


async def websocket_handler(request: web.Request) -> web.WebSocketResponse:
    socket = web.WebSocketResponse()
    await socket.prepare(request)
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue()
    holder: dict = {"thread": None, "control": None, "log": None}

    async def pump() -> None:
        while True:
            item = await queue.get()
            if item is None:
                return
            if socket.closed:
                continue
            try:
                await socket.send_str(item)
            except ConnectionError:
                return

    sender = asyncio.create_task(pump())

    def publish(event: dict) -> None:
        loop.call_soon_threadsafe(queue.put_nowait, encode_event(event))

    try:
        async for message in socket:
            if message.type in (web.WSMsgType.CLOSE, web.WSMsgType.CLOSING, web.WSMsgType.ERROR):
                break
            if message.type != web.WSMsgType.TEXT:
                continue
            try:
                data = message.json()
            except Exception:
                await socket.send_str(_control_message("invalid json"))
                continue
            action = data.get("action")
            if action == "start":
                _stop_holder(holder)
                parsed = _parse_start(data)
                if isinstance(parsed, str):
                    await socket.send_str(_control_message(parsed))
                    continue
                generator_name = data["generator"]
                try:
                    generator = build_generator(generator_name)
                except MissingApiKey as exc:
                    await socket.send_str(_control_message(str(exc)))
                    continue
                except (KeyError, ValueError) as exc:
                    await socket.send_str(_control_message(_redact(str(exc))))
                    continue
                run_id = str(uuid.uuid4())
                log = EventLog(request.app[RUNS_DIR] / f"{run_id}.jsonl", run_id)
                log.listen(publish)
                control = RunControl()
                control.on_pause = lambda: log.emit("run_paused", {})
                control.on_resume = lambda: log.emit("run_resumed", {})
                holder["control"] = control
                holder["log"] = log

                def worker(config: RunConfig = parsed, bound_log: EventLog = log, bound_control: RunControl = control, bound_generator=generator) -> None:
                    try:
                        run_simulation(config, bound_log, bound_generator, bound_control)
                    except Exception as exc:
                        if not bound_log.closed:
                            bound_log.emit(
                                "run_finished",
                                {
                                    "steps_completed": 0,
                                    "best_radius": None,
                                    "reason": "error",
                                    "message": _redact(str(exc)),
                                },
                            )
                    finally:
                        bound_log.close()

                thread = threading.Thread(target=worker, daemon=True)
                holder["thread"] = thread
                thread.start()
            elif action == "pause":
                control = holder.get("control")
                if control is not None:
                    control.pause()
            elif action == "resume":
                control = holder.get("control")
                if control is not None:
                    control.resume()
            elif action == "stop":
                _stop_holder(holder)
            else:
                await socket.send_str(_control_message("unknown action"))
    finally:
        _stop_holder(holder)
        await queue.put(None)
        sender.cancel()
        try:
            await sender
        except asyncio.CancelledError:
            pass
    return socket


def _stop_holder(holder: dict) -> None:
    control = holder.get("control")
    if control is not None:
        control.stop()
    thread = holder.get("thread")
    if thread is not None and thread.is_alive():
        thread.join(timeout=2)
    log = holder.get("log")
    if log is not None:
        log.close()
    holder["control"] = None
    holder["thread"] = None
    holder["log"] = None


def _redact(text: str) -> str:
    for name in ("GEMINI_API_KEY", "GROQ_API_KEY"):
        value = os.environ.get(name) or ""
        if value:
            text = text.replace(value, "[redacted]")
    return text


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    web.run_app(create_app(), host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
