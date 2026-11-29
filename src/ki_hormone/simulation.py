"""Simulationsschleife. Die Bestmarke setzt nur der Prüfer."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from random import Random

from ki_hormone.budget import DEFAULT_BUDGET, DEFAULT_TOKENS_PER_UNIT, TokenAccount
from ki_hormone.events import EventLog
from ki_hormone.generators import CandidateGenerator, SearchState
from ki_hormone.holdout import holdout_confirms, holdout_radii
from ki_hormone.hormones import HormoneState
from ki_hormone.llm import LlmFailure
from ki_hormone.regimes import (
    OPPOSED_POWER,
    OPPOSED_WIDTH,
    STRETCH,
    opposed_centers,
    opposed_radius,
    regime_radius,
    stretch,
    switch_steps,
)
from ki_hormone.policy import (
    GROUPS,
    COMFORT_TEMPERATURE,
    DebitWindow,
    STRESS_TEMPERATURE,
    energy_stress,
    energy_temperature,
    local_sigma,
    model_temperature,
    need_reached,
    policy_view,
    should_restart,
    OneFifth,
    UCB1,
)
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
    group: str | None = None
    local_step_cost: int = 0
    regimes: bool = False
    regime_mode: str = "stretch"
    forced_regime: int = 0
    energy_rule: bool | None = None
    fixed_temperature: float | None = None
    opposed_power: float = OPPOSED_POWER
    opposed_width: float = OPPOSED_WIDTH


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


def _open_account(config: RunConfig, generator: CandidateGenerator) -> TokenAccount | None:
    """Schritt 1 bleibt ohne Konto. Ein Modellerzeuger oder eine Gruppe bekommt das Standardkonto."""
    metered = callable(getattr(generator, "quote_tokens", None))
    if config.group is None and not metered:
        return None
    balance = DEFAULT_BUDGET if config.budget_tokens is None else config.budget_tokens
    per_unit = DEFAULT_TOKENS_PER_UNIT if config.tokens_per_unit is None else config.tokens_per_unit
    return TokenAccount(balance=balance, tokens_per_unit=per_unit)


class _Reservation:
    """Zieht die Reservierung vor dem Call ab und bucht den Rest danach zurück."""

    def __init__(self, account: TokenAccount, log: EventLog) -> None:
        self.account = account
        self.log = log

    def begin(self, amount: int) -> bool:
        if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
            return False
        if amount > self.account.balance:
            return False
        self.account.debit(amount)
        self.log.emit(
            "budget_changed",
            {"balance": self.account.balance, "delta": -amount, "reason": "reserve", "reserved": amount},
        )
        return True

    def settle(self, reserved: int, actual: int | None) -> None:
        before = self.account.balance
        reported: int | None = None
        if isinstance(actual, int) and not isinstance(actual, bool) and actual >= 0:
            reported = actual
            refund = reserved - actual
            if refund > 0:
                self.account.balance += refund
            elif refund < 0:
                self.account.balance -= min(-refund, self.account.balance)
        self.log.emit(
            "budget_changed",
            {
                "balance": self.account.balance,
                "delta": self.account.balance - before,
                "reason": "settle",
                "reserved": reserved,
                "actual": reported,
            },
        )

    def release(self, reserved: int) -> None:
        self.account.balance += reserved
        self.log.emit(
            "budget_changed",
            {"balance": self.account.balance, "delta": reserved, "reason": "release", "reserved": reserved},
        )


def _die(log: EventLog, balance: int) -> None:
    log.emit("agent_died", {"balance": balance})


def _local_step_cost(
    config: RunConfig,
    generator: CandidateGenerator,
    account: TokenAccount | None,
) -> int:
    """Feste Kosten nur für den lokalen Erzeuger. 0 lässt das Konto unberührt."""
    if account is None or config.local_step_cost <= 0:
        return 0
    if not hasattr(generator, "sigma0"):
        return 0
    return config.local_step_cost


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
    if config.group not in (None, *GROUPS):
        raise ValueError("group must be H, P, or K")
    if config.regime_mode not in {"stretch", "opposed"}:
        raise ValueError("regime_mode must be stretch or opposed")
    if config.forced_regime not in (0, 1):
        raise ValueError("forced_regime must be 0 or 1")
    if (
        isinstance(config.opposed_power, bool)
        or not isinstance(config.opposed_power, (int, float))
        or config.opposed_power <= 0
    ):
        raise ValueError("opposed_power must be positive")
    if (
        isinstance(config.opposed_width, bool)
        or not isinstance(config.opposed_width, (int, float))
        or config.opposed_width <= 0
    ):
        raise ValueError("opposed_width must be positive")
    if config.fixed_temperature is not None and (
        isinstance(config.fixed_temperature, bool)
        or not isinstance(config.fixed_temperature, (int, float))
        or config.fixed_temperature <= 0
    ):
        raise ValueError("fixed_temperature must be positive")
    if (
        isinstance(config.local_step_cost, bool)
        or not isinstance(config.local_step_cost, int)
        or config.local_step_cost < 0
    ):
        raise ValueError("local_step_cost must be a non-negative integer")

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
        "group": config.group,
        "regimes": config.regimes,
    }
    if account is not None:
        started["budget"] = account.balance
        started["tokens_per_unit"] = account.tokens_per_unit
    log.emit("run_started", started)
    hormones = HormoneState() if account is not None else None
    start_budget = account.balance if account is not None else 0
    previous_budget = start_budget
    window = DebitWindow()
    dry_steps = 0
    temperature = getattr(generator, "temperature", None)
    sigma: float | None = None
    if account is not None:
        log.emit("budget_changed", {"balance": account.balance, "delta": 0, "reason": "open"})
        if hasattr(generator, "payer"):
            generator.payer = _Reservation(account, log)

    def note_debit(before: int) -> None:
        if account is None:
            return
        window.add(max(0, before - account.balance))

    controller = OneFifth() if config.group == "A1" else UCB1() if config.group == "A2" else None

    def mark_outcome(adopted_now: bool, gain_now: float = 0.0) -> None:
        nonlocal dry_steps
        if controller is not None:
            controller.observe(adopted_now, gain_now)
        if config.group is None:
            return
        dry_steps = 0 if adopted_now else dry_steps + 1

    step_restart = False

    def prepare() -> None:
        nonlocal temperature, sigma, dry_steps, step_restart
        state.restart = False
        state.include_history = False
        step_restart = False
        if hasattr(generator, "force_restart"):
            generator.force_restart = False
        if hormones is None or config.group is None or account is None:
            temperature = getattr(generator, "temperature", None)
            sigma = None
            return
        view = policy_view(hormones, config.group)
        stress = energy_stress(config.group)
        if config.energy_rule is None and config.fixed_temperature is None:
            base = energy_temperature(
                account.balance,
                start_budget,
                energy_rule=stress is not None,
                stress=STRESS_TEMPERATURE if stress is None else stress,
            )
        else:
            rule = stress is not None if config.energy_rule is None else config.energy_rule
            comfort = (
                COMFORT_TEMPERATURE if config.fixed_temperature is None else config.fixed_temperature
            )
            stress_temperature = STRESS_TEMPERATURE if stress is None else stress
            if rule and need_reached(account.balance, start_budget):
                base = stress_temperature
            else:
                base = comfort
        if controller is not None:
            base = controller.value()
        restart = should_restart(dry_steps, view.patience, best_centers is not None)
        step_restart = restart
        if restart:
            dry_steps = 0
        if hasattr(generator, "sigma0"):
            generator.restart_probability = 0.0
            generator.force_restart = restart
            sigma = local_sigma(view, base, generator.sigma0)
            generator.sigma = sigma
            temperature = base
        elif hasattr(generator, "temperature"):
            temperature = model_temperature(view, base, group=config.group)
            generator.temperature = temperature
            sigma = None
        else:
            temperature = base
            sigma = None
        if hasattr(generator, "temperature"):
            state.restart = restart
            state.include_history = best_centers is not None and not restart

    def observe(gain: float, improved: bool, holdout_confirmed: bool | None) -> None:
        nonlocal previous_budget
        if hormones is None or account is None:
            return
        hormones.update(
            gain=gain,
            improved=improved,
            holdout_confirmed=holdout_confirmed,
            budget=account.balance,
            previous_budget=previous_budget,
            start_budget=start_budget,
        )
        previous_budget = account.balance
        payload = hormones.payload()
        payload["temperature"] = temperature
        payload["sigma"] = sigma
        payload["mu"] = window.mu
        payload["restart"] = step_restart
        payload["step"] = state.step
        payload["best_radius"] = 0.0 if best_radius is None else best_radius
        log.emit("hormone_state", payload)

    reason = "completed"
    regime = 0 if config.regimes else config.forced_regime
    switch_at = set(switch_steps(config.seed, config.steps)) if config.regimes else set()

    def score(centers: list[Point], which: int) -> float:
        if config.regime_mode == "opposed":
            return opposed_radius(centers, which, config.opposed_power, config.opposed_width)
        return regime_radius(centers, which)

    def revalue(step: int, new_regime: int) -> None:
        nonlocal best_radius
        previous = best_radius
        updated = previous
        if best_centers is not None:
            updated = score(best_centers, new_regime)
            best_radius = updated
            state.best_radius = updated
        if account is not None and account.confirmed_centers is not None:
            account.confirmed_radius = score(account.confirmed_centers, new_regime)
            account.expire_pending()
        payload = {
            "step": step,
            "regime": new_regime,
            "previous_radius": previous,
            "radius": None if best_centers is None else updated,
        }
        if config.regime_mode == "opposed":
            payload["power"] = config.opposed_power
            payload["width"] = config.opposed_width
        else:
            payload["stretch"] = STRETCH if new_regime else 1
        log.emit("regime_changed", payload)

    for step in range(1, config.steps + 1):
        if control is not None and not control.wait_until_running():
            reason = "stopped"
            break
        if account is not None and account.balance <= 0:
            _die(log, account.balance)
            reason = "agent_died"
            break
        step_cost = _local_step_cost(config, generator, account)
        if account is not None and step_cost > account.balance:
            _die(log, account.balance)
            reason = "agent_died"
            break
        state.step = step
        if step in switch_at:
            regime = 1 - regime
            revalue(step, regime)
        prepare()
        before_call = account.balance if account is not None else 0
        if account is not None and step_cost:
            account.debit(step_cost)
            log.emit(
                "budget_changed",
                {"balance": account.balance, "delta": -step_cost, "reason": "local_step"},
            )
        try:
            centers = [(float(x), float(y)) for x, y in generator.propose(state)]
        except LlmFailure as failure:
            log.emit("agent_action", failure.action)
            note_debit(before_call)
            observe(0.0, False, None)
            mark_outcome(False, 0.0)
            if failure.fatal == "agent_died" and account is not None:
                _die(log, account.balance)
                reason = "agent_died"
                break
            if failure.fatal:
                reason = failure.fatal
                break
            continue
        note_debit(before_call)
        action = getattr(generator, "last_action", None)
        if action:
            log.emit("agent_action", action)
        log.emit(
            "candidate_proposed",
            {"step": step, "generator": generator.name, "centers": _centers_json(centers)},
        )
        reference = None if best_radius is None or best_radius < 0 else best_radius
        if config.regime_mode == "opposed":
            judged = opposed_centers(centers, regime, config.opposed_power, config.opposed_width)
        else:
            judged = centers if regime == 0 else stretch(centers, regime)
        try:
            verdict = verify(config.n, judged, reference_radius=reference)
        except VerifierInputError:
            raise
        adopted = verdict.valid and (
            best_radius is None or verdict.achieved_radius > best_radius + TOLERANCE
        )
        gain = 0.0
        if adopted:
            baseline = 0.0 if best_radius is None else best_radius
            gain = max(0.0, verdict.achieved_radius - baseline)
        reward = 0
        immediate = 0
        pending = 0
        if account is not None and adopted:
            reward = account.reward_for(verdict.achieved_radius)
            if reward:
                immediate, pending = account.issue_credit(reward)
            account.remember(verdict.achieved_radius, centers)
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
        if account is not None and reward:
            log.emit(
                "credit_issued",
                {
                    "balance": account.balance,
                    "reward": reward,
                    "immediate": immediate,
                    "pending": pending,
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
        died_now = account is not None and account.balance <= 0
        holdout_confirmed: bool | None = None
        if account is not None and adopted and not died_now:
            radii = holdout_radii(
                config.n, regime, config.regime_mode, config.opposed_power, config.opposed_width
            )
            confirmed = holdout_confirms(
                config.n,
                verdict.achieved_radius,
                regime,
                config.regime_mode,
                config.opposed_power,
                config.opposed_width,
            )
            holdout_confirmed = confirmed
            log.emit(
                "holdout_checked",
                {
                    "balance": account.balance,
                    "radii": radii,
                    "candidate_radius": verdict.achieved_radius,
                    "confirmed": confirmed,
                },
            )
            if confirmed:
                paid = account.confirm()
                log.emit(
                    "progress_confirmed",
                    {"balance": account.balance, "paid": paid, "radius": best_radius},
                )
            else:
                account.expire_pending()
        observe(gain, adopted, holdout_confirmed)
        mark_outcome(adopted, gain)
        if died_now and account is not None:
            _die(log, account.balance)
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
