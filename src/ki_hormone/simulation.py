"""Simulationsschleife. Die Bestmarke setzt nur der Prüfer."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from random import Random

from ki_hormone.events import EventLog
from ki_hormone.generators import CandidateGenerator, SearchState
from ki_hormone.llm import LlmFailure
from ki_hormone.verifier import TOLERANCE, VerifierInputError, verify

Point = tuple[float, float]


@dataclass(frozen=True)
class RunConfig:
    n: int
    seed: int
    steps: int
    interval_s: float = 0.0


@dataclass
class RunResult:
    best_radius: float | None
    best_centers: list[Point] | None
    events: int


class RunControl:
    """Pause und Abbruch an der Schrittgrenze."""

    def __init__(self) -> None:
        self._running = threading.Event()
        self._running.set()
        self._stop = threading.Event()

    def pause(self) -> None:
        self._running.clear()

    def resume(self) -> None:
        self._running.set()

    def stop(self) -> None:
        self._stop.set()
        self._running.set()

    def wait_until_running(self) -> bool:
        """True, wenn der nächste Schritt laufen darf. False bei Abbruch."""
        paused_note = False
        while not self._running.is_set():
            if self._stop.is_set():
                return False
            if not paused_note:
                paused_note = True
                self.on_pause()
            self._running.wait(0.02)
        if self._stop.is_set():
            return False
        if paused_note:
            self.on_resume()
        return True

    def on_pause(self) -> None:
        return None

    def on_resume(self) -> None:
        return None


def _centers_json(centers: list[Point]) -> list[list[float]]:
    return [[x, y] for x, y in centers]


def run_simulation(
    config: RunConfig,
    log: EventLog,
    generator: CandidateGenerator,
    control: RunControl | None = None,
) -> RunResult:
    if config.n < 5 or config.n > 30:
        raise ValueError("n must be from 5 to 30")
    if config.steps < 1:
        raise ValueError("steps must be positive")

    rng = Random(config.seed)
    best_centers: list[Point] | None = None
    best_radius: float | None = None
    state = SearchState(
        n=config.n,
        step=0,
        best_centers=None,
        best_radius=None,
        rng=rng,
    )
    log.emit(
        "run_started",
        {
            "n": config.n,
            "seed": config.seed,
            "generator": generator.name,
            "steps_planned": config.steps,
            "tolerance": TOLERANCE,
        },
    )
    reason = "completed"
    for step in range(1, config.steps + 1):
        if control is not None and not control.wait_until_running():
            reason = "stopped"
            break
        state.step = step
        try:
            centers = [(float(x), float(y)) for x, y in generator.propose(state)]
        except LlmFailure as failure:
            log.emit("agent_action", failure.action)
            if failure.fatal:
                reason = failure.fatal
                break
            continue
        action = getattr(generator, "last_action", None)
        if action:
            log.emit("agent_action", action)
        log.emit(
            "candidate_proposed",
            {"step": step, "generator": generator.name, "centers": _centers_json(centers)},
        )
        reference = best_radius if best_radius is not None else None
        try:
            verdict = verify(config.n, centers, reference_radius=reference)
        except VerifierInputError:
            raise
        adopted = verdict.valid and (
            best_radius is None or verdict.achieved_radius > best_radius + TOLERANCE
        )
        log.emit(
            "candidate_evaluated",
            {
                "step": step,
                "centers": _centers_json(centers),
                "valid": verdict.valid,
                "achieved_radius": verdict.achieved_radius,
                "overlaps": [
                    {"i": item.i, "j": item.j, "error": item.error} for item in verdict.overlaps
                ],
                "boundary_violations": [
                    {"index": item.index, "edge": item.edge, "error": item.error}
                    for item in verdict.boundary_violations
                ],
                "reference_radius": verdict.reference_radius,
                "tolerance": verdict.tolerance,
                "is_best": adopted,
            },
        )
        if adopted:
            previous = best_radius
            best_centers = centers
            best_radius = verdict.achieved_radius
            state.best_centers = centers
            state.best_radius = best_radius
            log.emit(
                "improvement",
                {
                    "step": step,
                    "achieved_radius": best_radius,
                    "previous_radius": previous,
                    "centers": _centers_json(centers),
                },
            )
        if config.interval_s > 0:
            time.sleep(config.interval_s)
    log.emit(
        "run_finished",
        {
            "steps_completed": state.step,
            "best_radius": best_radius,
            "reason": reason,
        },
    )
    return RunResult(best_radius=best_radius, best_centers=best_centers, events=log.seq)
