import assert from "node:assert/strict";
import { switchIndexes } from "../src/ki_hormone/static/reducer.mjs";

const series = [{ seq: 2 }, { seq: 8 }, { seq: 14 }];
assert.deepEqual(switchIndexes([{ seq: 8, step: 40 }, { seq: 20, step: 80 }], series), [1, 2]);
assert.deepEqual(switchIndexes([], series), []);
assert.deepEqual(switchIndexes([{ seq: 3, step: 30 }], []), [0]);
