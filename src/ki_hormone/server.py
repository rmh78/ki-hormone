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
HUB: web.AppKey["RunHub"] = web.AppKey("hub", "RunHub")
mimetypes.add_type("text/javascript", ".mjs")


@web.middleware
async def no_store(request: web.Request, handler):
    response = await handler(request)
    if request.path == "/" or request.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def create_app(runs_dir: Path | None = None) -> web.Application:
    root = runs_dir or Path.cwd() / "runs"
    app = web.Application(middlewares=[no_store])
    app[RUNS_DIR] = root
    app[HUB] = RunHub(root)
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
        group = data.get("group", "H")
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
    if group not in {"H", "P", "K"}:
        return "group must be H, P, or K"
    if isinstance(interval_ms, bool) or not isinstance(interval_ms, (int, float)):
        return "interval_ms must be a number"
    if not 0 <= float(interval_ms) <= 5000:
        return "interval_ms must be from 0 to 5000"
    return RunConfig(
        n=n,
        seed=seed,
        steps=steps,
        interval_s=float(interval_ms) / 1000.0,
        group=group,
        regimes=True,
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


class RunHub:
    """Ein Lauf für alle Browser. Schließen einer Verbindung beendet ihn nicht."""

    def __init__(self, runs_dir: Path) -> None:
        self.runs_dir = runs_dir
        self._lock = threading.Lock()
        self._listeners: dict[str, tuple[asyncio.AbstractEventLoop, asyncio.Queue]] = {}
        self._encoded: list[str] = []
        self._generation = 0
        self._starter: str | None = None
        self._control: RunControl | None = None
        self._thread: threading.Thread | None = None
        self._log: EventLog | None = None

    def subscribe(self, conn_id: str, loop: asyncio.AbstractEventLoop, queue: asyncio.Queue) -> tuple[list[str], str | None]:
        with self._lock:
            self._listeners[conn_id] = (loop, queue)
            backlog = list(self._encoded)
            if not backlog and self._starter is None:
                return backlog, None
            role = "starter" if conn_id == self._starter else "spectator"
            return backlog, role

    def unsubscribe(self, conn_id: str) -> None:
        with self._lock:
            self._listeners.pop(conn_id, None)

    def deliver(self, event: dict, generation: int) -> None:
        encoded = encode_event(event)
        with self._lock:
            if generation != self._generation:
                return
            self._encoded.append(encoded)
            listeners = list(self._listeners.values())
        for loop, queue in listeners:
            loop.call_soon_threadsafe(queue.put_nowait, encoded)

    def notify_roles(self) -> None:
        with self._lock:
            starter = self._starter
            items = list(self._listeners.items())
            visible = bool(self._encoded) or starter is not None
        if not visible:
            return
        for conn_id, (loop, queue) in items:
            role = "starter" if conn_id == starter else "spectator"
            encoded = encode_event({"channel": "control", "ok": True, "role": role})
            loop.call_soon_threadsafe(queue.put_nowait, encoded)

    def pause(self) -> None:
        with self._lock:
            control = self._control
        if control is not None:
            control.pause()

    def resume(self) -> None:
        with self._lock:
            control = self._control
        if control is not None:
            control.resume()

    def stop(self) -> None:
        self._halt()

    def start(self, conn_id: str, data: dict) -> str | None:
        parsed = _parse_start(data)
        if isinstance(parsed, str):
            return parsed
        try:
            generator = build_generator(data["generator"])
        except MissingApiKey as exc:
            return str(exc)
        except (KeyError, ValueError) as exc:
            return _redact(str(exc))
        self._halt()
        with self._lock:
            self._generation += 1
            generation = self._generation
            self._encoded.clear()
            self._starter = conn_id
            run_id = str(uuid.uuid4())
            log = EventLog(self.runs_dir / f"{run_id}.jsonl", run_id)
            control = RunControl()
            self._log = log
            self._control = control
        control.on_pause = lambda: log.emit("run_paused", {})
        control.on_resume = lambda: log.emit("run_resumed", {})
        log.listen(lambda event, gen=generation: self.deliver(event, gen))

        def worker() -> None:
            try:
                run_simulation(parsed, log, generator, control)
            except Exception as exc:
                if not log.closed:
                    log.emit(
                        "run_finished",
                        {
                            "steps_completed": 0,
                            "best_radius": None,
                            "reason": "error",
                            "message": _redact(str(exc)),
                        },
                    )
            finally:
                log.close()

        thread = threading.Thread(target=worker, daemon=True)
        with self._lock:
            self._thread = thread
        thread.start()
        self.notify_roles()
        return None

    def _halt(self) -> None:
        with self._lock:
            control = self._control
            thread = self._thread
            log = self._log
        if control is not None:
            control.stop()
        if thread is not None and thread.is_alive():
            thread.join(timeout=2)
        with self._lock:
            if thread is None or not thread.is_alive():
                if log is not None and not log.closed:
                    log.close()
            self._control = None
            self._thread = None


async def websocket_handler(request: web.Request) -> web.WebSocketResponse:
    socket = web.WebSocketResponse()
    await socket.prepare(request)
    hub: RunHub = request.app[HUB]
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue()
    conn_id = str(uuid.uuid4())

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
    backlog, role = hub.subscribe(conn_id, loop, queue)
    for item in backlog:
        queue.put_nowait(item)
    queue.put_nowait(
        encode_event(
            {
                "channel": "control",
                "ok": True,
                "role": role,
                "live": bool(backlog) or role is not None,
            }
        )
    )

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
                error = hub.start(conn_id, data)
                if error:
                    await socket.send_str(_control_message(error))
            elif action == "pause":
                hub.pause()
            elif action == "resume":
                hub.resume()
            elif action == "stop":
                hub.stop()
            else:
                await socket.send_str(_control_message("unknown action"))
    finally:
        hub.unsubscribe(conn_id)
        await queue.put(None)
        sender.cancel()
        try:
            await sender
        except asyncio.CancelledError:
            pass
    return socket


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
