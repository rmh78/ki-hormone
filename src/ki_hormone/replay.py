"""Faltet Ereignisse zu dem Zustand, den auch die Browseransicht zeigt.

Dieselbe Regel steht in static/reducer.mjs. Ein Test vergleicht beide.
"""

from __future__ import annotations

from typing import Any

TICKER_LIMIT = 12


def new_view() -> dict[str, Any]:
    return {
        "n": None,
        "seed": None,
        "generator": None,
        "status": "idle",
        "best_radius": None,
        "best_centers": None,
        "best_step": None,
        "current_step": None,
        "current_centers": None,
        "current_radius": None,
        "current_valid": None,
        "overlaps": [],
        "boundary_violations": [],
        "reference_radius": None,
        "radius_series": [],
        "highlight": False,
        "event_count": 0,
        "last_seq": 0,
        "ticker": [],
        "provider": None,
        "model": None,
        "tokens_used": 0,
        "last_tokens": None,
        "remaining_requests": None,
        "remaining_tokens": None,
        "limits_are_placeholders": None,
        "finish_reason": None,
        "detail": None,
        "budget": None,
        "budget_series": [],
        "dead": False,
    }


def apply_event(view: dict[str, Any], event: dict[str, Any]) -> dict[str, Any]:
    view["event_count"] += 1
    view["last_seq"] = event.get("seq", view["last_seq"])
    ticker = view["ticker"]
    ticker.append({"seq": event.get("seq"), "type": event.get("type")})
    if len(ticker) > TICKER_LIMIT:
        del ticker[: len(ticker) - TICKER_LIMIT]
    payload = event.get("payload") or {}
    event_type = event.get("type")
    if event_type == "run_started":
        fresh = new_view()
        fresh["n"] = payload.get("n")
        fresh["seed"] = payload.get("seed")
        fresh["generator"] = payload.get("generator")
        fresh["status"] = "running"
        fresh["event_count"] = 1
        fresh["last_seq"] = event.get("seq", 1)
        fresh["ticker"] = [{"seq": event.get("seq"), "type": event_type}]
        view.clear()
        view.update(fresh)
        return view
    if event_type == "run_paused":
        view["status"] = "paused"
    elif event_type == "run_resumed":
        view["status"] = "running"
    elif event_type == "run_finished":
        view["status"] = "finished"
        view["finish_reason"] = payload.get("reason")
    elif event_type == "agent_action":
        view["provider"] = payload.get("provider")
        view["model"] = payload.get("model")
        view["limits_are_placeholders"] = payload.get("limits_are_placeholders")
        view["remaining_requests"] = payload.get("remaining_requests")
        view["remaining_tokens"] = payload.get("remaining_tokens")
        if isinstance(payload.get("totalTokenCount"), (int, float)) and not isinstance(payload.get("totalTokenCount"), bool):
            view["last_tokens"] = payload["totalTokenCount"]
            view["tokens_used"] += payload["totalTokenCount"]
        view["detail"] = payload.get("detail") if payload.get("outcome") == "error" else None
    elif event_type == "candidate_evaluated":
        view["highlight"] = False
        view["current_step"] = payload.get("step")
        view["current_centers"] = payload.get("centers")
        view["current_radius"] = payload.get("achieved_radius")
        view["current_valid"] = payload.get("valid")
        view["overlaps"] = payload.get("overlaps") or []
        view["boundary_violations"] = payload.get("boundary_violations") or []
        view["reference_radius"] = payload.get("reference_radius")
    elif event_type == "improvement":
        view["highlight"] = True
        view["best_radius"] = payload.get("achieved_radius")
        view["best_centers"] = payload.get("centers")
        view["best_step"] = payload.get("step")
        view["radius_series"].append(
            {"step": payload.get("step"), "radius": payload.get("achieved_radius")}
        )
    elif event_type in {"budget_changed", "credit_issued", "progress_confirmed", "agent_died"}:
        balance = payload.get("balance")
        if isinstance(balance, (int, float)) and not isinstance(balance, bool):
            view["budget"] = balance
            view["budget_series"].append({"seq": event.get("seq"), "balance": balance})
        if event_type == "agent_died":
            view["dead"] = True
    return view


def fold(events: list[dict[str, Any]]) -> dict[str, Any]:
    view = new_view()
    for event in events:
        apply_event(view, event)
    return view
