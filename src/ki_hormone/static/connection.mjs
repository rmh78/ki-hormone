/**Wartezeit und Umschalten. Die Ansicht importiert dasselbe Modul. */

export function reconnectDelay(attempt) {
  const step = Number.isInteger(attempt) && attempt > 0 ? attempt : 0;
  return Math.min(500 * 2 ** step, 5000);
}

export function followLiveRun(mode, event) {
  if (event && event.type === "run_started") return "live";
  return mode;
}
