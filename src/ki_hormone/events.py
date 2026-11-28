"""Ereignishülle, JSONL und Lesen eines Protokolls."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ENVELOPE_KEYS = ("ts", "seq", "run_id", "type", "payload")

# Schritt 1 erzeugt diese Typen. Die reservierten Namen bleiben offen.
STEP1_TYPES = (
    "run_started",
    "candidate_proposed",
    "candidate_evaluated",
    "improvement",
    "run_paused",
    "run_resumed",
    "run_finished",
)

RESERVED_TYPES = (
    "agent_action",
    "budget_changed",
    "credit_issued",
    "progress_confirmed",
    "holdout_checked",
    "agent_died",
    "hormone_state",
    "birth",
    "death",
    "migration",
    "family_update",
    "tribe_update",
    "archive_cell_updated",
)


def now_ts() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def encode_event(event: dict[str, Any]) -> str:
    return json.dumps(event, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


class EventLog:
    """Schreibt jedes Ereignis als JSONL-Zeile und reicht es an Zuhörer weiter."""

    def __init__(self, path: Path, run_id: str) -> None:
        self.path = path
        self.run_id = run_id
        self.seq = 0
        self._listeners: list[Callable[[dict[str, Any]], None]] = []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.path.open("a", encoding="utf-8")

    def listen(self, callback: Callable[[dict[str, Any]], None]) -> None:
        self._listeners.append(callback)

    def emit(self, event_type: str, payload: dict[str, Any], **extra: Any) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise TypeError("payload must be an object")
        self.seq += 1
        event: dict[str, Any] = {
            "ts": now_ts(),
            "seq": self.seq,
            "run_id": self.run_id,
            "type": event_type,
            "payload": payload,
        }
        for key, value in extra.items():
            if key in event:
                raise ValueError(f"reserved envelope key: {key}")
            event[key] = value
        line = encode_event(event)
        self._handle.write(line + "\n")
        self._handle.flush()
        for callback in self._listeners:
            callback(event)
        return event

    @property
    def closed(self) -> bool:
        return self._handle.closed

    def close(self) -> None:
        if not self._handle.closed:
            self._handle.close()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """Lies ein Protokoll. Eine unvollständige letzte Zeile wird verworfen."""
    text = path.read_text(encoding="utf-8")
    if text == "":
        return []
    lines = text.splitlines()
    events: list[dict[str, Any]] = []
    for index, line in enumerate(lines):
        if line.strip() == "":
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            if index == len(lines) - 1:
                continue
            raise
        if not isinstance(value, dict):
            if index == len(lines) - 1:
                continue
            raise ValueError(f"event at line {index + 1} is not an object")
        events.append(value)
    return events
