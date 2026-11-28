import pytest

from ki_hormone.events import RESERVED_TYPES, STEP1_TYPES, EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator, RandomGenerator, SearchState
from ki_hormone.simulation import RunConfig, run_simulation
from random import Random


class Scripted:
    name = "scripted"

    def __init__(self, batches: list[list[tuple[float, float]]]) -> None:
        self.batches = batches
        self.calls = 0

    def propose(self, state: SearchState):
        batch = self.batches[min(self.calls, len(self.batches) - 1)]
        self.calls += 1
        assert state.n == len(batch)
        return batch


def _run(tmp_path, generator, n=5, seed=1, steps=8):
    log = EventLog(tmp_path / f"{generator.name}-{seed}.jsonl", "run")
    result = run_simulation(RunConfig(n=n, seed=seed, steps=steps), log, generator)
    log.close()
    events = read_jsonl(log.path)
    return result, events


def test_same_seed_repeats_verdicts(tmp_path):
    left, left_events = _run(tmp_path, LocalImprovementGenerator(), seed=7, steps=12)
    right, right_events = _run(tmp_path, LocalImprovementGenerator(), seed=7, steps=12)
    assert left.best_radius == right.best_radius
    assert left.best_centers == right.best_centers
    for a, b in zip(left_events, right_events):
        assert a["type"] == b["type"]
        assert a["payload"] == b["payload"]


def test_only_verifier_adopts_an_improvement(tmp_path):
    good = [(0.2, 0.2), (0.2, 0.8), (0.8, 0.2), (0.8, 0.8), (0.5, 0.5)]
    bad = [(0.5, 0.5), (0.5, 0.5), (0.5, 0.52), (0.52, 0.5), (1.2, -0.1)]
    result, events = _run(tmp_path, Scripted([good, bad]), steps=2, seed=0)
    evaluated = [event for event in events if event["type"] == "candidate_evaluated"]
    assert evaluated[0]["payload"]["is_best"] is True
    assert evaluated[1]["payload"]["is_best"] is False
    assert evaluated[1]["payload"]["valid"] is False
    assert evaluated[1]["payload"]["overlaps"] or evaluated[1]["payload"]["boundary_violations"]
    assert result.best_centers == good
    assert result.best_radius == pytest.approx(evaluated[0]["payload"]["achieved_radius"])


def test_random_stays_inside_and_local_may_leave(tmp_path):
    _, events = _run(tmp_path, RandomGenerator(), n=6, steps=5, seed=3)
    for event in events:
        if event["type"] != "candidate_proposed":
            continue
        for x, y in event["payload"]["centers"]:
            assert 0.0 <= x < 1.0
            assert 0.0 <= y < 1.0

    generator = LocalImprovementGenerator(sigma=0.5, restart_probability=0.0)
    state = SearchState(n=5, step=2, best_centers=[(0.0, 0.5)] * 5, best_radius=0.0, rng=Random(1))
    left = False
    for seed in range(40):
        state.rng = Random(seed)
        centers = generator.propose(state)
        if any(x < 0.0 or x > 1.0 or y < 0.0 or y > 1.0 for x, y in centers):
            left = True
            break
    assert left


def test_step1_does_not_emit_reserved_types(tmp_path):
    _, events = _run(tmp_path, RandomGenerator(), steps=4)
    assert events[0]["seq"] == 1
    assert [event["seq"] for event in events] == list(range(1, len(events) + 1))
    kinds = {event["type"] for event in events}
    assert kinds <= set(STEP1_TYPES)
    assert kinds.isdisjoint(RESERVED_TYPES)


def test_run_rejects_n_outside_the_experiment(tmp_path):
    log = EventLog(tmp_path / "nope.jsonl", "run")
    with pytest.raises(ValueError):
        run_simulation(RunConfig(n=4, seed=1, steps=1), log, RandomGenerator())
    log.close()
