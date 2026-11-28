import assert from "node:assert/strict";
import { followLiveRun, reconnectDelay } from "../src/ki_hormone/static/connection.mjs";

assert.equal(reconnectDelay(0), 500);
assert.equal(reconnectDelay(1), 1000);
assert.equal(reconnectDelay(2), 2000);
assert.equal(reconnectDelay(3), 4000);
assert.equal(reconnectDelay(4), 5000);
assert.equal(reconnectDelay(8), 5000);
assert.equal(reconnectDelay(-1), 500);
assert.equal(followLiveRun("replay", { type: "run_started" }), "live");
assert.equal(followLiveRun("replay", { type: "candidate_evaluated" }), "replay");
assert.equal(followLiveRun("live", { type: "hormone_state" }), "live");
