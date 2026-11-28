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
        "group": None,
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
        "opening_budget": None,
        "holdout_radii": None,
        "holdout_candidate": None,
        "holdout_confirmed": None,
        "hormones": None,
        "hormone_series": [],
        "sat": None,
        "patience": None,
        "dead": False,
        "switches": [],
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
        fresh["group"] = payload.get("group")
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
    elif event_type == "regime_changed":
        radius = payload.get("radius")
        view["switches"].append(
            {"step": payload.get("step"), "seq": event.get("seq"), "radius": radius}
        )
        if isinstance(radius, (int, float)) and not isinstance(radius, bool):
            view["highlight"] = False
            view["best_radius"] = radius
            view["radius_series"].append(
                {"step": payload.get("step"), "radius": radius, "seq": event.get("seq")}
            )
    elif event_type in {
        "budget_changed",
        "credit_issued",
        "progress_confirmed",
        "holdout_checked",
        "agent_died",
    }:
        balance = payload.get("balance")
        if isinstance(balance, (int, float)) and not isinstance(balance, bool):
            view["budget"] = balance
            view["budget_series"].append({"seq": event.get("seq"), "balance": balance})
            if event_type == "budget_changed" and payload.get("reason") == "open":
                view["opening_budget"] = balance
        if event_type == "holdout_checked":
            view["holdout_radii"] = payload.get("radii")
            view["holdout_candidate"] = payload.get("candidate_radius")
            view["holdout_confirmed"] = payload.get("confirmed")
        if event_type == "agent_died":
            view["dead"] = True
    elif event_type == "hormone_state":
        point = {
            "seq": event.get("seq"),
            "d": payload.get("d"),
            "n": payload.get("n"),
            "s": payload.get("s"),
            "a": payload.get("a"),
            "c": payload.get("c"),
        }
        view["hormones"] = point
        view["hormone_series"].append(point)
        view["sat"] = payload.get("sat")
        view["patience"] = payload.get("patience")
    return view


def budget_frame(series: list[dict[str, Any]], opening: Any) -> dict[str, Any]:
    """Achse über die sichtbaren Kontostände. Null und Start nur, wenn sie darin liegen."""
    values = [
        point["balance"]
        for point in series
        if isinstance(point.get("balance"), (int, float)) and not isinstance(point.get("balance"), bool)
    ]
    if not values:
        return {"yMin": 0.0, "yMax": 1.0, "showDeath": True, "showStart": False}
    y_min = float(min(values))
    y_max = float(max(values))
    if y_max == y_min:
        y_min -= 1.0
        y_max += 1.0
    pad = (y_max - y_min) * 0.12
    y_min -= pad
    y_max += pad

    def inside(value: float) -> bool:
        return y_min <= value <= y_max

    show_start = isinstance(opening, (int, float)) and not isinstance(opening, bool) and inside(float(opening))
    return {"yMin": y_min, "yMax": y_max, "showDeath": inside(0.0), "showStart": show_start}


def fold(events: list[dict[str, Any]]) -> dict[str, Any]:
    view = new_view()
    for event in events:
        apply_event(view, event)
    return view
