import json
import subprocess
from pathlib import Path

from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.replay import fold
from ki_hormone.simulation import RunConfig, run_simulation

ROOT = Path(__file__).resolve().parents[1]


def _simulate(tmp_path):
    log = EventLog(tmp_path / "live.jsonl", "live")
    result = run_simulation(
        RunConfig(n=8, seed=4, steps=20),
        log,
        LocalImprovementGenerator(),
    )
    log.close()
    return result, read_jsonl(log.path), log.path


def test_fold_matches_the_finished_run_and_a_prefix(tmp_path):
    result, events, _path = _simulate(tmp_path)
    view = fold(events)
    assert view["status"] == "finished"
    assert view["best_radius"] == result.best_radius
    assert view["best_centers"] == [[x, y] for x, y in result.best_centers]
    assert view["event_count"] == len(events)
    midpoint = fold(events[: len(events) // 2])
    assert midpoint["event_count"] == len(events) // 2
    assert midpoint["last_seq"] == events[len(events) // 2 - 1]["seq"]


def test_javascript_fold_matches_python(tmp_path):
    _result, events, path = _simulate(tmp_path)
    # Eine kaputte letzte Zeile darf beide Faltungen gleich lassen.
    with path.open("a", encoding="utf-8") as handle:
        handle.write('{"truncated":')
    python_view = fold(read_jsonl(path))
    completed = subprocess.run(
        ["node", str(ROOT / "tests" / "fold_cli.mjs"), str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    javascript_view = json.loads(completed.stdout)
    assert javascript_view == python_view
    assert python_view["event_count"] == len(events)


def test_error_detail_folds_the_same_in_python_and_javascript(tmp_path):
    path = tmp_path / "detail.jsonl"
    rows = [
        {
            "seq": 1,
            "run_id": "detail",
            "type": "agent_action",
            "payload": {
                "provider": "gemini",
                "model": "gemini-3.1-flash-lite",
                "outcome": "error",
                "detail": "503 UNAVAILABLE: This model is currently experiencing high demand",
            },
        },
        {
            "seq": 2,
            "run_id": "detail",
            "type": "agent_action",
            "payload": {
                "provider": "gemini",
                "model": "gemini-custom-test",
                "outcome": "ok",
                "totalTokenCount": 12,
            },
        },
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    error_view = fold(read_jsonl(path)[:1])
    assert error_view["detail"] == "503 UNAVAILABLE: This model is currently experiencing high demand"
    assert error_view["model"] == "gemini-3.1-flash-lite"
    python_view = fold(read_jsonl(path))
    completed = subprocess.run(
        ["node", str(ROOT / "tests" / "fold_cli.mjs"), str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(completed.stdout) == python_view
    assert python_view["detail"] is None
    assert python_view["model"] == "gemini-custom-test"
