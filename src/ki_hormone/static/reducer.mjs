// Faltet Ereignisse zum Ansichtszustand. Dieselbe Regel steht in replay.py.

export const TICKER_LIMIT = 12;

export function newView() {
  return {
    n: null,
    seed: null,
    generator: null,
    group: null,
    status: "idle",
    best_radius: null,
    best_centers: null,
    best_step: null,
    current_step: null,
    current_centers: null,
    current_radius: null,
    current_valid: null,
    overlaps: [],
    boundary_violations: [],
    reference_radius: null,
    radius_series: [],
    highlight: false,
    event_count: 0,
    last_seq: 0,
    ticker: [],
    provider: null,
    model: null,
    tokens_used: 0,
    last_tokens: null,
    remaining_requests: null,
    remaining_tokens: null,
    limits_are_placeholders: null,
    finish_reason: null,
    detail: null,
    budget: null,
    budget_series: [],
    opening_budget: null,
    holdout_radii: null,
    holdout_candidate: null,
    holdout_confirmed: null,
    hormones: null,
    hormone_series: [],
    sat: null,
    patience: null,
    dead: false,
    switches: [],
  };
}

export function budgetFrame(series, opening) {
  const values = (series || [])
    .map((point) => point.balance)
    .filter((value) => typeof value === "number");
  if (values.length === 0) {
    return { yMin: 0, yMax: 1, showDeath: true, showStart: false };
  }
  let yMin = Math.min(...values);
  let yMax = Math.max(...values);
  if (yMax === yMin) {
    yMin -= 1;
    yMax += 1;
  }
  const pad = (yMax - yMin) * 0.12;
  yMin -= pad;
  yMax += pad;
  const inside = (value) => value >= yMin && value <= yMax;
  return {
    yMin,
    yMax,
    showDeath: inside(0),
    showStart: typeof opening === "number" && inside(opening),
  };
}

function defined(value, fallback) {
  return value === undefined ? fallback : value;
}

export function applyEvent(view, event) {
  view.event_count += 1;
  view.last_seq = defined(event.seq, view.last_seq);
  view.ticker.push({ seq: defined(event.seq, null), type: defined(event.type, null) });
  if (view.ticker.length > TICKER_LIMIT) {
    view.ticker.splice(0, view.ticker.length - TICKER_LIMIT);
  }
  const payload = event.payload || {};
  const eventType = event.type;
  if (eventType === "run_started") {
    const fresh = newView();
    fresh.n = defined(payload.n, null);
    fresh.seed = defined(payload.seed, null);
    fresh.generator = defined(payload.generator, null);
    fresh.group = defined(payload.group, null);
    fresh.status = "running";
    fresh.event_count = 1;
    fresh.last_seq = defined(event.seq, 1);
    fresh.ticker = [{ seq: defined(event.seq, null), type: eventType }];
    for (const key of Object.keys(view)) delete view[key];
    Object.assign(view, fresh);
    return view;
  }
  if (eventType === "run_paused") {
    view.status = "paused";
  } else if (eventType === "run_resumed") {
    view.status = "running";
  } else if (eventType === "run_finished") {
    view.status = "finished";
    view.finish_reason = defined(payload.reason, null);
  } else if (eventType === "agent_action") {
    view.provider = defined(payload.provider, null);
    view.model = defined(payload.model, null);
    view.limits_are_placeholders = defined(payload.limits_are_placeholders, null);
    view.remaining_requests = defined(payload.remaining_requests, null);
    view.remaining_tokens = defined(payload.remaining_tokens, null);
    if (typeof payload.totalTokenCount === "number") {
      view.last_tokens = payload.totalTokenCount;
      view.tokens_used += payload.totalTokenCount;
    }
    view.detail = payload.outcome === "error" ? defined(payload.detail, null) : null;
  } else if (eventType === "candidate_evaluated") {
    view.highlight = false;
    view.current_step = defined(payload.step, null);
    view.current_centers = defined(payload.centers, null);
    view.current_radius = defined(payload.achieved_radius, null);
    view.current_valid = defined(payload.valid, null);
    view.overlaps = payload.overlaps || [];
    view.boundary_violations = payload.boundary_violations || [];
    view.reference_radius = defined(payload.reference_radius, null);
  } else if (eventType === "improvement") {
    view.highlight = true;
    view.best_radius = defined(payload.achieved_radius, null);
    view.best_centers = defined(payload.centers, null);
    view.best_step = defined(payload.step, null);
    view.radius_series.push({
      step: defined(payload.step, null),
      radius: defined(payload.achieved_radius, null),
    });
  } else if (eventType === "regime_changed") {
    const radius = defined(payload.radius, null);
    view.switches.push({
      step: defined(payload.step, null),
      seq: defined(event.seq, null),
      radius,
    });
    if (typeof radius === "number") {
      view.highlight = false;
      view.best_radius = radius;
      view.radius_series.push({
        step: defined(payload.step, null),
        radius,
        seq: defined(event.seq, null),
      });
    }
  } else if (
    eventType === "budget_changed"
    || eventType === "credit_issued"
    || eventType === "progress_confirmed"
    || eventType === "holdout_checked"
    || eventType === "agent_died"
  ) {
    if (typeof payload.balance === "number") {
      view.budget = payload.balance;
      view.budget_series.push({ seq: defined(event.seq, null), balance: payload.balance });
      if (eventType === "budget_changed" && payload.reason === "open") {
        view.opening_budget = payload.balance;
      }
    }
    if (eventType === "holdout_checked") {
      view.holdout_radii = defined(payload.radii, null);
      view.holdout_candidate = defined(payload.candidate_radius, null);
      view.holdout_confirmed = defined(payload.confirmed, null);
    }
    if (eventType === "agent_died") view.dead = true;
  } else if (eventType === "hormone_state") {
    const point = {
      seq: defined(event.seq, null),
      d: defined(payload.d, null),
      n: defined(payload.n, null),
      s: defined(payload.s, null),
      a: defined(payload.a, null),
      c: defined(payload.c, null),
    };
    view.hormones = point;
    view.hormone_series.push(point);
    view.sat = defined(payload.sat, null);
    view.patience = defined(payload.patience, null);
  }
  return view;
}

export function fold(events) {
  const view = newView();
  for (const event of events) applyEvent(view, event);
  return view;
}

export function switchIndexes(switches, series) {
  if (!Array.isArray(switches) || switches.length === 0) return [];
  return switches.map((mark) => {
    if (!Array.isArray(series) || series.length === 0) return 0;
    const seq = mark.seq;
    let index = series.findIndex((point) => typeof point.seq === "number" && point.seq >= seq);
    if (index < 0) index = series.length - 1;
    return index;
  });
}
