import { followLiveRun, reconnectDelay } from "./connection.mjs";
import { applyEvent, budgetFrame, fold, newView, switchIndexes } from "./reducer.mjs";

const TYPE_LABEL = {
  run_started: "Lauf gestartet",
  candidate_proposed: "Kandidat",
  candidate_evaluated: "geprüft",
  improvement: "Verbesserung",
  run_paused: "Pause",
  run_resumed: "weiter",
  run_finished: "Lauf beendet",
  agent_action: "Modell",
  budget_changed: "Budget",
  credit_issued: "Kredit",
  progress_confirmed: "bestätigt",
  holdout_checked: "Held-out",
  hormone_state: "Hormone",
  agent_died: "Tod",
  regime_changed: "Wechsel",
};

const square = document.querySelector("#square");
const chart = document.querySelector("#chart");
const stage = document.querySelector("#stage");
const statusEl = document.querySelector("#status");
const roleEl = document.querySelector("#role");
const linkEl = document.querySelector("#link");
const bestEl = document.querySelector("#best-radius");
const currentEl = document.querySelector("#current-radius");
const verdictEl = document.querySelector("#verdict");
const violationsEl = document.querySelector("#violations");
const tickerEl = document.querySelector("#ticker");
const referenceInput = document.querySelector("#reference");

let view = newView();
let referenceRadius = null;
let socket = null;
let reconnectTimer = null;
let reconnectAttempt = 0;
let mode = "idle";
let replayEvents = [];
let replayIndex = 0;
let replayTimer = null;
let replayPaused = false;

function formatRadius(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number(value).toFixed(6);
}

function involved(viewState) {
  const ids = new Set();
  for (const pair of viewState.overlaps || []) {
    ids.add(pair.i);
    ids.add(pair.j);
  }
  for (const hit of viewState.boundary_violations || []) ids.add(hit.index);
  return ids;
}

function drawRadius(viewState) {
  const hasHit = (viewState.overlaps || []).length > 0 || (viewState.boundary_violations || []).length > 0;
  if (hasHit && viewState.reference_radius > 0) return viewState.reference_radius;
  return Math.max(viewState.current_radius || 0, 0);
}

function fitCanvas(canvas) {
  const rect = canvas.getBoundingClientRect();
  const width = Math.max(1, Math.round(rect.width));
  const height = Math.max(1, Math.round(rect.height));
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const bitmapW = Math.round(width * dpr);
  const bitmapH = Math.round(height * dpr);
  if (canvas.width !== bitmapW || canvas.height !== bitmapH) {
    canvas.width = bitmapW;
    canvas.height = bitmapH;
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, width, height };
}

function drawSquare() {
  const fitted = fitCanvas(square);
  const ctx = fitted.ctx;
  const size = Math.min(fitted.width, fitted.height);
  const pad = Math.max(16, Math.round(size * 0.07));
  ctx.clearRect(0, 0, fitted.width, fitted.height);
  ctx.fillStyle = "#f3ead7";
  ctx.fillRect(0, 0, fitted.width, fitted.height);
  const side = size - pad * 2;
  ctx.fillStyle = "#e7dcc4";
  ctx.fillRect(pad, pad, side, side);
  ctx.strokeStyle = "#1a1712";
  ctx.lineWidth = 2;
  ctx.strokeRect(pad + 0.5, pad + 0.5, side - 1, side - 1);

  const mapX = (x) => pad + x * side;
  const mapY = (y) => pad + (1 - y) * side;
  const radiusPx = (r) => r * side;

  const red = involved(view);
  const currentR = drawRadius(view);
  fillPack(ctx, view.current_centers, currentR, mapX, mapY, radiusPx, red);
  strokePack(ctx, view.best_centers, view.best_radius, mapX, mapY, radiusPx);
  markEdges(ctx, view, mapX, mapY, pad, side);
  markOverlaps(ctx, view, mapX, mapY);
}

function strokePack(ctx, centers, radius, mapX, mapY, radiusPx) {
  if (!centers || !radius || radius <= 0) return;
  ctx.save();
  ctx.strokeStyle = "#2a6278";
  ctx.lineWidth = 2;
  for (const [x, y] of centers) {
    ctx.beginPath();
    ctx.arc(mapX(x), mapY(y), radiusPx(radius), 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.restore();
}

function fillPack(ctx, centers, radius, mapX, mapY, radiusPx, red) {
  if (!centers) return;
  centers.forEach(([x, y], index) => {
    const bad = red.has(index);
    ctx.beginPath();
    if (radius > 0) {
      ctx.arc(mapX(x), mapY(y), radiusPx(radius), 0, Math.PI * 2);
      ctx.fillStyle = bad ? "rgba(180, 51, 42, 0.45)" : "rgba(42, 36, 28, 0.18)";
      ctx.fill();
      ctx.lineWidth = bad ? 2.5 : 1;
      ctx.strokeStyle = bad ? "#b4332a" : "#2a241c";
      ctx.stroke();
    } else {
      ctx.arc(mapX(x), mapY(y), bad ? 6 : 3.5, 0, Math.PI * 2);
      ctx.fillStyle = bad ? "#b4332a" : "#2a241c";
      ctx.fill();
    }
  });
}

function markEdges(ctx, viewState, mapX, mapY, pad, side) {
  ctx.save();
  ctx.strokeStyle = "#b4332a";
  ctx.lineWidth = 4;
  for (const hit of viewState.boundary_violations || []) {
    const center = viewState.current_centers?.[hit.index];
    if (!center) continue;
    const [x, y] = center;
    ctx.beginPath();
    if (hit.edge === "left") {
      ctx.moveTo(pad, mapY(y) - 8);
      ctx.lineTo(pad, mapY(y) + 8);
    } else if (hit.edge === "right") {
      ctx.moveTo(pad + side, mapY(y) - 8);
      ctx.lineTo(pad + side, mapY(y) + 8);
    } else if (hit.edge === "bottom") {
      ctx.moveTo(mapX(x) - 8, pad + side);
      ctx.lineTo(mapX(x) + 8, pad + side);
    } else if (hit.edge === "top") {
      ctx.moveTo(mapX(x) - 8, pad);
      ctx.lineTo(mapX(x) + 8, pad);
    }
    ctx.stroke();
  }
  ctx.restore();
}

function markOverlaps(ctx, viewState, mapX, mapY) {
  const centers = viewState.current_centers;
  if (!centers) return;
  ctx.save();
  ctx.strokeStyle = "#b4332a";
  ctx.lineWidth = 1.5;
  for (const pair of viewState.overlaps || []) {
    const a = centers[pair.i];
    const b = centers[pair.j];
    if (!a || !b) continue;
    ctx.beginPath();
    ctx.moveTo(mapX(a[0]), mapY(a[1]));
    ctx.lineTo(mapX(b[0]), mapY(b[1]));
    ctx.stroke();
  }
  ctx.restore();
}

function drawSwitchLines(ctx, xs, top, bottom) {
  ctx.save();
  ctx.strokeStyle = "rgba(243,234,215,0.75)";
  ctx.lineWidth = 1;
  for (const x of xs) {
    ctx.beginPath();
    ctx.moveTo(x, top);
    ctx.lineTo(x, bottom);
    ctx.stroke();
  }
  ctx.restore();
}

function drawChart() {
  const fitted = fitCanvas(chart);
  const ctx = fitted.ctx;
  const width = fitted.width;
  const height = fitted.height;
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#221e18";
  ctx.fillRect(0, 0, width, height);
  const pad = { left: 48, right: 12, top: 16, bottom: 28 };
  const series = view.radius_series || [];
  const values = series.map((point) => point.radius).filter((value) => typeof value === "number");
  const finite = values.filter((value) => Number.isFinite(value));
  let yMin = Math.min(0, ...finite);
  let yMax = Math.max(0.05, ...finite, referenceRadius || 0);
  if (yMin === 0) {
    yMax *= 1.15;
  } else {
    const band = (yMax - yMin) * 0.08;
    yMin -= band;
    yMax += band;
  }
  const switchSteps = (view.switches || [])
    .map((mark) => mark.step)
    .filter((step) => typeof step === "number");
  const xMax = Math.max(1, ...series.map((point) => point.step || 0), ...switchSteps);
  const xOf = (step) => pad.left + ((width - pad.left - pad.right) * step) / xMax;
  const yOf = (radius) => {
    const span = yMax - yMin || 1;
    return pad.top + (height - pad.top - pad.bottom) * (1 - (radius - yMin) / span);
  };

  ctx.strokeStyle = "rgba(243,234,215,0.25)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, height - pad.bottom);
  ctx.lineTo(width - pad.right, height - pad.bottom);
  ctx.stroke();

  ctx.fillStyle = "#b3a894";
  ctx.font = "12px ui-monospace, Menlo, Consolas, monospace";
  ctx.fillText(yMin === 0 ? "0" : yMin.toFixed(3), 8, height - pad.bottom + 4);
  ctx.fillText(yMax.toFixed(3), 4, pad.top + 8);

  if (referenceRadius !== null && Number.isFinite(referenceRadius)) {
    ctx.save();
    ctx.strokeStyle = "#a56b2b";
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    const y = yOf(referenceRadius);
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();
    ctx.restore();
  }

  drawSwitchLines(
    ctx,
    switchSteps.map((step) => xOf(step)),
    pad.top,
    height - pad.bottom,
  );

  if (series.length === 0) {
    ctx.fillStyle = "#b3a894";
    ctx.fillText("noch keine Verbesserung", pad.left + 8, height / 2);
    return;
  }
  ctx.strokeStyle = "#f3ead7";
  ctx.lineWidth = 2;
  ctx.beginPath();
  series.forEach((point, index) => {
    const x = xOf(point.step);
    const y = yOf(point.radius);
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
  const last = series[series.length - 1];
  ctx.fillStyle = view.highlight ? "#a56b2b" : "#f3ead7";
  ctx.beginPath();
  ctx.arc(xOf(last.step), yOf(last.radius), 4, 0, Math.PI * 2);
  ctx.fill();
}

function drawBudget() {
  const canvas = document.querySelector("#budget-chart");
  if (!canvas) return;
  const fitted = fitCanvas(canvas);
  const ctx = fitted.ctx;
  const width = fitted.width;
  const height = fitted.height;
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#221e18";
  ctx.fillRect(0, 0, width, height);
  const pad = { left: 64, right: 12, top: 16, bottom: 28 };
  const series = view.budget_series || [];
  const frame = budgetFrame(series, view.opening_budget);
  const xMax = Math.max(1, series.length - 1);
  const xOf = (index) => pad.left + ((width - pad.left - pad.right) * index) / xMax;
  const yOf = (balance) => {
    const span = frame.yMax - frame.yMin || 1;
    return pad.top + (height - pad.top - pad.bottom) * (1 - (balance - frame.yMin) / span);
  };
  ctx.strokeStyle = "rgba(243,234,215,0.25)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, height - pad.bottom);
  ctx.lineTo(width - pad.right, height - pad.bottom);
  ctx.stroke();
  ctx.fillStyle = "#b3a894";
  ctx.font = "11px ui-monospace, Menlo, Consolas, monospace";
  ctx.fillText(String(Math.round(frame.yMin)), 4, height - pad.bottom);
  ctx.fillText(String(Math.round(frame.yMax)), 4, pad.top + 8);
  const startLabel = typeof view.opening_budget === "number" ? `Start ${view.opening_budget}` : "Start";
  ctx.fillText(`Tod 0 · ${startLabel}`, pad.left + 4, 12);
  if (series.length === 0) {
    ctx.fillStyle = "#b3a894";
    ctx.fillText("noch kein Konto", pad.left + 8, height / 2);
    return;
  }
  const guide = (value, color, label) => {
    if (value < frame.yMin || value > frame.yMax) return;
    const y = yOf(value);
    ctx.save();
    ctx.strokeStyle = color;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = color;
    ctx.fillText(label, pad.left + 4, Math.max(pad.top + 12, y - 3));
    ctx.restore();
  };
  if (frame.showDeath) guide(0, "#b4332a", "Tod 0");
  if (frame.showStart) guide(view.opening_budget, "#d7c4a3", "Start");
  ctx.strokeStyle = "#a56b2b";
  ctx.lineWidth = 2;
  ctx.beginPath();
  series.forEach((point, index) => {
    const x = xOf(index);
    const y = yOf(point.balance);
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
  const last = series[series.length - 1];
  ctx.fillStyle = view.dead ? "#b4332a" : "#f3ead7";
  ctx.beginPath();
  ctx.arc(xOf(series.length - 1), yOf(last.balance), 4, 0, Math.PI * 2);
  ctx.fill();
  drawSwitchLines(
    ctx,
    switchIndexes(view.switches, series).map((index) => xOf(index)),
    pad.top,
    height - pad.bottom,
  );
}

const HORMONE_COLORS = {
  d: "#e0b15a",
  n: "#7eb6d9",
  s: "#8fbf7f",
  a: "#c4a3d4",
  c: "#d47a6a",
};

function drawHormones() {
  const canvas = document.querySelector("#hormone-chart");
  if (!canvas) return;
  const fitted = fitCanvas(canvas);
  const ctx = fitted.ctx;
  const width = fitted.width;
  const height = fitted.height;
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#221e18";
  ctx.fillRect(0, 0, width, height);
  const pad = { left: 36, right: 8, top: 6, bottom: 12 };
  const series = view.hormone_series || [];
  const samples = [];
  for (const point of series) {
    for (const key of ["d", "n", "s", "a", "c"]) {
      if (typeof point[key] === "number") samples.push(point[key]);
    }
  }
  let yMin = samples.length ? Math.min(...samples) : 0;
  let yMax = samples.length ? Math.max(...samples) : 1;
  if (yMax - yMin < 0.04) {
    const mid = (yMin + yMax) / 2;
    yMin = mid - 0.02;
    yMax = mid + 0.02;
  }
  const band = (yMax - yMin) * 0.15;
  yMin -= band;
  yMax += band;
  const xMax = Math.max(1, series.length - 1);
  const xOf = (index) => pad.left + ((width - pad.left - pad.right) * index) / xMax;
  const yOf = (value) => {
    const span = yMax - yMin || 1;
    return pad.top + (height - pad.top - pad.bottom) * (1 - (value - yMin) / span);
  };
  ctx.strokeStyle = "rgba(243,234,215,0.25)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, height - pad.bottom);
  ctx.lineTo(width - pad.right, height - pad.bottom);
  ctx.stroke();
  ctx.fillStyle = "#b3a894";
  ctx.font = "10px ui-monospace, Menlo, Consolas, monospace";
  ctx.fillText(yMax.toFixed(2), 2, pad.top + 8);
  ctx.fillText(yMin.toFixed(2), 2, height - pad.bottom);
  if (series.length === 0) {
    ctx.fillText("noch keine Hormone", pad.left + 8, height / 2);
    return;
  }
  for (const key of ["d", "n", "s", "a", "c"]) {
    ctx.strokeStyle = HORMONE_COLORS[key];
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    series.forEach((point, index) => {
      const value = typeof point[key] === "number" ? point[key] : 0;
      const x = xOf(index);
      const y = yOf(value);
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }
  drawSwitchLines(
    ctx,
    switchIndexes(view.switches, series).map((index) => xOf(index)),
    pad.top,
    height - pad.bottom,
  );
}

function renderTicker() {
  tickerEl.replaceChildren();
  const labels = [...view.ticker].reverse();
  for (const item of labels) {
    const row = document.createElement("li");
    const seq = document.createElement("span");
    seq.className = "seq";
    seq.textContent = item.seq === null || item.seq === undefined ? "·" : `#${item.seq}`;
    const type = document.createElement("span");
    type.textContent = TYPE_LABEL[item.type] || item.type || "unbekannt";
    row.append(type, seq);
    tickerEl.append(row);
  }
}

function render() {
  drawSquare();
  drawChart();
  drawBudget();
  drawHormones();
  renderTicker();
  bestEl.textContent = formatRadius(view.best_radius);
  currentEl.textContent = formatRadius(view.current_radius);
  const overlapCount = (view.overlaps || []).length;
  const edgeCount = (view.boundary_violations || []).length;
  const pairWord = overlapCount === 1 ? "Paar" : "Paare";
  const edgeWord = edgeCount === 1 ? "Kante" : "Kanten";
  violationsEl.textContent = view.current_step === null ? "—" : `${overlapCount} ${pairWord}, ${edgeCount} ${edgeWord}`;
  verdictEl.className = "";
  if (view.current_valid === false) {
    verdictEl.textContent = "ungültig";
    verdictEl.classList.add("bad");
  } else if (view.current_valid === true) {
    verdictEl.textContent = view.highlight ? "Verbesserung" : "gültig";
    if (view.highlight) verdictEl.classList.add("good");
  } else {
    verdictEl.textContent = "—";
  }
  const providerEl = document.querySelector("#provider");
  const modelEl = document.querySelector("#model-name");
  const tokensEl = document.querySelector("#tokens");
  const remainingEl = document.querySelector("#remaining");
  providerEl.textContent = view.provider
    ? `${view.provider}${view.limits_are_placeholders ? " · Platzhalter" : ""}`
    : "—";
  modelEl.textContent = view.model || "—";
  tokensEl.textContent = view.provider ? String(view.tokens_used) : "—";
  const budgetEl = document.querySelector("#budget");
  budgetEl.textContent = view.budget === null || view.budget === undefined ? "—" : String(view.budget);
  const hormoneLegend = document.querySelector("#hormone-legend");
  if (hormoneLegend) {
    const current = view.hormones;
    const num = (value) => (typeof value === "number" ? value.toFixed(2) : "—");
    hormoneLegend.replaceChildren();
    for (const [key, label] of [["d", "D"], ["n", "N"], ["s", "S"], ["a", "A"], ["c", "C"]]) {
      const item = document.createElement("span");
      const swatch = document.createElement("i");
      swatch.style.background = HORMONE_COLORS[key];
      item.append(swatch, document.createTextNode(`${label} ${current ? num(current[key]) : "—"}`));
      hormoneLegend.append(item);
    }
    const patience = document.createElement("span");
    patience.textContent = `Geduld ${view.patience ?? "—"}`;
    hormoneLegend.append(patience);
  }
  const holdoutEl = document.querySelector("#holdout");
  if (holdoutEl) {
    if (Array.isArray(view.holdout_radii) && view.holdout_radii.length) {
      const radii = view.holdout_radii.map((radius) => Number(radius).toFixed(3)).join(" ");
      const decision = view.holdout_confirmed ? "bestätigt" : "verfallen";
      holdoutEl.textContent = `Held-out ${radii} · ${decision}`;
    } else {
      holdoutEl.textContent = "Held-out —";
    }
  }
  remainingEl.textContent = view.remaining_requests === null || view.remaining_requests === undefined
    ? "—"
    : `${view.remaining_requests} Anfragen, ${view.remaining_tokens} Tokens`;
  const llmDetailEl = document.querySelector("#llm-detail");
  llmDetailEl.textContent = view.detail || "—";
  llmDetailEl.classList.toggle("bad", Boolean(view.detail));
  stage.classList.toggle("improved", Boolean(view.highlight));
  const statusText = {
    idle: "bereit",
    running: mode === "replay" ? "Wiedergabe" : "läuft",
    paused: "Pause",
    finished: mode === "replay"
      ? "Wiedergabe beendet"
      : ({
          provider_daily_limit: "Tageslimit",
          agent_died: "tot",
          unaffordable: "zu teuer",
          missing_usage: "ohne Tokenzahl",
        }[view.finish_reason] || "beendet"),
  }[view.status] || view.status;
  const detail = view.n ? ` · n=${view.n} · ${view.generator || ""}` : "";
  const group = view.group ? ` · ${view.group}` : "";
  statusEl.textContent = statusText + detail + group;
}

function showRole(role) {
  if (role === "starter") roleEl.textContent = "du hast gestartet";
  else if (role === "spectator") roleEl.textContent = "zuschauen";
  else roleEl.textContent = "—";
}

function showLink(open) {
  if (!linkEl) return;
  linkEl.dataset.state = open ? "open" : "retry";
  linkEl.textContent = open ? "verbunden" : "verbinde neu";
}

function connect() {
  if (reconnectTimer) {
    clearTimeout(reconnectTimer);
    reconnectTimer = null;
  }
  if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) return;
  showLink(false);
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  const current = new WebSocket(`${protocol}://${location.host}/ws`);
  socket = current;
  current.addEventListener("open", () => {
    if (socket !== current) return;
    reconnectAttempt = 0;
    showLink(true);
  });
  current.addEventListener("message", (message) => {
    if (socket !== current) return;
    const data = JSON.parse(message.data);
    if (data.channel === "control") {
      if (data.role === "starter" || data.role === "spectator" || data.live === false) showRole(data.role);
      if (data.live === false && mode === "live") {
        view = newView();
        render();
      }
      if (data.ok === false) statusEl.textContent = data.error || "Hinweis";
      return;
    }
    mode = followLiveRun(mode, data);
    if (data.type === "run_started") stopReplay();
    if (mode === "replay") return;
    mode = "live";
    applyEvent(view, data);
    render();
    if (data.type === "run_finished") refreshSaved().catch(() => {});
  });
  current.addEventListener("close", () => {
    if (socket !== current) return;
    showLink(false);
    const delay = reconnectDelay(reconnectAttempt);
    reconnectAttempt += 1;
    reconnectTimer = setTimeout(connect, delay);
  });
}

function stopReplay() {
  if (replayTimer) clearTimeout(replayTimer);
  replayTimer = null;
  replayPaused = false;
}

function startLive() {
  stopReplay();
  mode = "live";
  view = newView();
  render();
  const payload = {
    action: "start",
    n: Number(document.querySelector("#n").value),
    seed: Number(document.querySelector("#seed").value),
    steps: Number(document.querySelector("#steps").value),
    interval_ms: Number(document.querySelector("#interval").value),
    generator: document.querySelector("#generator").value,
    group: document.querySelector("#group").value,
  };
  if (!socket || socket.readyState === WebSocket.CLOSING || socket.readyState === WebSocket.CLOSED) {
    connect();
  }
  const send = () => socket.send(JSON.stringify(payload));
  if (socket.readyState === WebSocket.OPEN) send();
  else socket.addEventListener("open", send, { once: true });
}

function parseJsonl(text) {
  const lines = text.split(/\r?\n/);
  const events = [];
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    if (line.trim() === "") continue;
    try {
      const value = JSON.parse(line);
      if (value && typeof value === "object") events.push(value);
    } catch (error) {
      if (index === lines.length - 1) continue;
      throw error;
    }
  }
  return events;
}

function loadReplay(text) {
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ action: "stop" }));
  }
  stopReplay();
  replayEvents = parseJsonl(text);
  replayIndex = 0;
  mode = "replay";
  view = newView();
  render();
  statusEl.textContent = `${replayEvents.length} Ereignisse geladen`;
}

function stepReplay() {
  if (replayPaused || mode !== "replay") return;
  if (replayIndex >= replayEvents.length) {
    statusEl.textContent = "Wiedergabe beendet";
    return;
  }
  applyEvent(view, replayEvents[replayIndex]);
  replayIndex += 1;
  render();
  if (replayIndex < replayEvents.length) {
    replayTimer = setTimeout(stepReplay, Number(document.querySelector("#speed").value));
  }
}

async function refreshSaved() {
  const response = await fetch("/api/runs");
  const data = await response.json();
  const select = document.querySelector("#saved");
  select.replaceChildren();
  const empty = document.createElement("option");
  empty.value = "";
  empty.textContent = "—";
  select.append(empty);
  for (const run of data.runs || []) {
    const option = document.createElement("option");
    option.value = run.run_id;
    option.textContent = run.run_id.slice(0, 8);
    select.append(option);
  }
}

document.querySelector("#start").addEventListener("click", startLive);
document.querySelector("#pause").addEventListener("click", () => {
  if (mode === "replay") {
    replayPaused = !replayPaused;
    if (!replayPaused) stepReplay();
    return;
  }
  if (!socket || socket.readyState !== WebSocket.OPEN) return;
  socket.send(JSON.stringify({ action: view.status === "paused" ? "resume" : "pause" }));
});
document.querySelector("#stop").addEventListener("click", () => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ action: "stop" }));
  }
});
document.querySelector("#play").addEventListener("click", () => {
  if (replayEvents.length === 0) return;
  mode = "replay";
  replayPaused = false;
  if (replayIndex >= replayEvents.length) {
    replayIndex = 0;
    view = newView();
  }
  stepReplay();
});
document.querySelector("#replay-pause").addEventListener("click", () => {
  replayPaused = true;
  if (replayTimer) clearTimeout(replayTimer);
});
document.querySelector("#jump").addEventListener("click", () => {
  if (replayEvents.length === 0) return;
  stopReplay();
  mode = "replay";
  view = fold(replayEvents);
  replayIndex = replayEvents.length;
  render();
});
document.querySelector("#logfile").addEventListener("change", async (event) => {
  const file = event.target.files && event.target.files[0];
  if (!file) return;
  loadReplay(await file.text());
});
document.querySelector("#saved").addEventListener("change", async (event) => {
  const runId = event.target.value;
  if (!runId) return;
  const response = await fetch(`/api/runs/${runId}`);
  loadReplay(await response.text());
});
referenceInput.addEventListener("input", () => {
  const text = referenceInput.value.trim();
  if (text === "") referenceRadius = null;
  else {
    const value = Number(text);
    referenceRadius = Number.isFinite(value) ? value : null;
  }
  render();
});

connect();
refreshSaved().catch(() => {});
render();
window.addEventListener("resize", () => render());
