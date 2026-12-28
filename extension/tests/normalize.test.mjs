// Normalizer unit tests — pure, schema v0.1 event shapes (T1.2, #11).
import test from "node:test";
import assert from "node:assert/strict";
import { loadSite, plain } from "./helpers.mjs";

const AT = "2026-12-28T10:00:00.000Z";
const w = loadSite({ host: "chatgpt.com" });
const normalize = (...args) => plain(w.CP_normalize(...args));
const traceResult = (...args) => plain(w.CP_traceResult(...args));

test("user + assistant turns become schema-shaped transcript events", () => {
  const { transcript, reasoning } = normalize(
    [
      { role: "user", text: "Hello" },
      { role: "assistant", text: "Hi there" },
    ],
    { at: AT },
  );
  assert.deepEqual(transcript, [
    { id: "e1", type: "user_message", at: AT, text: "Hello" },
    { id: "e2", type: "assistant_message", at: AT, text: "Hi there" },
  ]);
  assert.deepEqual(reasoning, []);
});

test("thinking precedes its assistant message with a forward ref (example-pack convention)", () => {
  const { transcript, reasoning } = normalize(
    [
      { role: "user", text: "Q" },
      { role: "assistant", text: "A", thinking: ["reasoning step"] },
    ],
    { at: AT, model: "glm-4.6" },
  );
  assert.deepEqual(reasoning, [
    { id: "e2", type: "thinking", at: AT, text: "reasoning step", ref: "e3" },
  ]);
  assert.equal(transcript[1].id, "e3");
  assert.equal(transcript[1].model, "glm-4.6");
  assert.equal(transcript[0].model, undefined);
});

test("multiple thinking blocks keep ids sequential and refs correct", () => {
  const { transcript, reasoning } = normalize(
    [{ role: "assistant", text: "A", thinking: ["one", "two"] }],
    { at: AT },
  );
  assert.deepEqual(reasoning.map((e) => e.id), ["e1", "e2"]);
  assert.deepEqual(reasoning.map((e) => e.ref), ["e3", "e3"]);
  assert.equal(transcript[0].id, "e3");
});

test("empty text and unknown roles are skipped; per-turn timestamps win", () => {
  const { transcript } = normalize(
    [
      { role: "user", text: "   " },
      { role: "system", text: "ignored" },
      { role: "user", text: "kept", at: "2026-12-28T09:00:00.000Z" },
    ],
    { at: AT },
  );
  assert.equal(transcript.length, 1);
  assert.equal(transcript[0].at, "2026-12-28T09:00:00.000Z");
});

test("traceResult: dom-panel/raw with events, else unavailable with notes", () => {
  const events = [{ id: "e1", type: "thinking", at: AT, text: "t", ref: "e2" }];
  assert.deepEqual(traceResult(events, "n"), { capture: "dom-panel", form: "raw", events });
  assert.deepEqual(traceResult([], "why"), { capture: "unavailable", notes: "why" });
});
