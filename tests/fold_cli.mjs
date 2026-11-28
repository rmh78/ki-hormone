import { readFileSync } from "node:fs";
import { fold } from "../src/ki_hormone/static/reducer.mjs";

const text = readFileSync(process.argv[2], "utf8");
const lines = text.split(/\r?\n/);
const events = [];
for (let index = 0; index < lines.length; index += 1) {
  const line = lines[index];
  if (line.trim() === "") continue;
  try {
    events.push(JSON.parse(line));
  } catch (error) {
    if (index === lines.length - 1) continue;
    throw error;
  }
}
process.stdout.write(JSON.stringify(fold(events)));
