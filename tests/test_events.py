import json

import pytest

from ki_hormone.events import RESERVED_TYPES, EventLog, read_jsonl


def test_envelope_sequence_and_extra_field(tmp_path):
    log = EventLog(tmp_path / "run.jsonl", "run-1")
    first = log.emit("run_started", {"n": 5}, note="keep-me")
    second = log.emit("hormone_state", {"D": 0.5, "archive_cell": 3})
    log.close()
    assert first["seq"] == 1
    assert second["seq"] == 2
    assert first["run_id"] == second["run_id"] == "run-1"
    assert first["ts"].endswith("Z")
    events = read_jsonl(tmp_path / "run.jsonl")
    assert events[0]["note"] == "keep-me"
    assert events[1]["type"] == "hormone_state"
    assert events[1]["payload"]["archive_cell"] == 3
    raw = (tmp_path / "run.jsonl").read_text(encoding="utf-8").splitlines()
    assert json.loads(raw[0]) == events[0]


def test_reserved_types_roundtrip(tmp_path):
    log = EventLog(tmp_path / "run.jsonl", "run-2")
    for name in RESERVED_TYPES:
        log.emit(name, {"name": name})
    log.close()
    loaded = read_jsonl(tmp_path / "run.jsonl")
    assert [event["type"] for event in loaded] == list(RESERVED_TYPES)


def test_truncated_last_line_is_ignored(tmp_path):
    path = tmp_path / "run.jsonl"
    log = EventLog(path, "run-3")
    log.emit("run_started", {"n": 5})
    log.close()
    with path.open("a", encoding="utf-8") as handle:
        handle.write('{"ts": "cut"')
    events = read_jsonl(path)
    assert len(events) == 1
    assert events[0]["type"] == "run_started"


def test_broken_middle_line_raises(tmp_path):
    path = tmp_path / "run.jsonl"
    path.write_text('{"type": "run_started", "seq": 1}\nnot-json\n{"type": "run_finished"}\n', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        read_jsonl(path)
