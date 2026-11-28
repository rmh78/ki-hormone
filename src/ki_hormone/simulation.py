"""Simulationsschleife. Die Bestmarke setzt nur der Prüfer."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from random import Random

from ki_hormone.budget import DEFAULT_BUDGET, DEFAULT_TOKENS_PER_UNIT, TokenAccount, hidden_passes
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
    budget_tokens: int | None = None
    tokens_per_unit: int | None = None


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


def _token_count(action: dict | None) -> int | None:
    if not isinstance(action, dict):
        return None
    value = action.get("totalTokenCount")
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return None
    return value


def _open_account(config: RunConfig, generator: CandidateGenerator) -> TokenAccount | None:
    """Schritt 1 bleibt ohne Konto. Ein Modellerzeuger bekommt das Standardkonto."""
    if not callable(getattr(generator, "quote_tokens", None)):
        return None
    balance = DEFAULT_BUDGET if config.budget_tokens is None else config.budget_tokens
    per_unit = DEFAULT_TOKENS_PER_UNIT if config.tokens_per_unit is None else config.tokens_per_unit
    return TokenAccount(balance=balance, tokens_per_unit=per_unit)


def _die(log: EventLog) -> None:
    log.emit("agent_died", {"balance": 0})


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
    account = _open_account(config, generator)
    state = SearchState(
        n=config.n,
        step=0,
        best_centers=None,
        best_radius=None,
        rng=rng,
    )
    started = {
        "n": config.n,
        "seed": config.seed,
        "generator": generator.name,
        "steps_planned": config.steps,
        "tolerance": TOLERANCE,
    }
    if account is not None:
        started["budget"] = account.balance
        started["tokens_per_unit"] = account.tokens_per_unit
    log.emit("run_started", started)
    if account is not None:
        log.emit("budget_changed", {"balance": account.balance, "delta": 0, "reason": "open"})
    reason = "completed"
    for step in range(1, config.steps + 1):
        if control is not None and not control.wait_until_running():
            reason = "stopped"
            break
        if account is not None and account.balance == 0:
            _die(log)
            reason = "agent_died"
            break
        if account is not None:
            quote = generator.quote_tokens()
            if not account.can_pay(quote):
                reason = "unaffordable"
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
        if account is not None:
            cost = _token_count(action)
            if cost is None or cost > account.balance:
                if action:
                    log.emit("agent_action", action)
                reason = "unaffordable" if cost is not None else "missing_usage"
                break
            account.debit(cost)
            if action:
                log.emit("agent_action", action)
            log.emit(
                "budget_changed",
                {"balance": account.balance, "delta": -cost, "reason": "debit"},
            )
        elif action:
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
        kept = adopted
        reward = 0
        immediate = 0
        pending = 0
        paid = 0
        claw = 0
        if account is not None and adopted:
            reward = account.reward_for(verdict.achieved_radius)
            if reward:
                immediate, pending = account.issue_credit(reward)
            if hidden_passes(centers, account.confirmed_radius):
                paid = account.confirm()
                account.remember(verdict.achieved_radius, centers)
                kept = True
            else:
                claw = account.reject()
                kept = False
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
                "is_best": kept,
            },
        )
        if account is not None and reward:
            credit_balance = account.balance - paid if kept else account.balance + claw
            log.emit(
                "credit_issued",
                {
                    "balance": credit_balance,
                    "reward": reward,
                    "immediate": immediate,
                    "pending": pending,
                },
            )
        if account is not None and adopted and not kept:
            log.emit(
                "budget_changed",
                {"balance": account.balance, "delta": -claw, "reason": "clawback"},
            )
        if kept:
            previous = best_radius
            best_centers = centers
            best_radius = verdict.achieved_radius
            state.best_centers = centers
            state.best_radius = best_radius
            if account is not None:
                log.emit(
                    "progress_confirmed",
                    {"balance": account.balance, "paid": paid, "radius": best_radius},
                )
            log.emit(
                "improvement",
                {
                    "step": step,
                    "achieved_radius": best_radius,
                    "previous_radius": previous,
                    "centers": _centers_json(centers),
                },
            )
        if account is not None and account.balance == 0:
            _die(log)
            reason = "agent_died"
            break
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
