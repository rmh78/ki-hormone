// Faltet Ereignisse zum Ansichtszustand. Dieselbe Regel steht in replay.py.

export const TICKER_LIMIT = 12;

export function newView() {
  return {
    n: null,
    seed: null,
    generator: null,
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
  }
  return view;
}

export function fold(events) {
  const view = newView();
  for (const event of events) applyEvent(view, event);
  return view;
}
