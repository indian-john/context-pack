// Bridge message-flow tests: cp.ping / cp.inspect over jsdom (T1.2, #11).
import test from "node:test";
import assert from "node:assert/strict";
import { loadFixture, loadSite, plain } from "./helpers.mjs";

function send(window, message) {
  let reply;
  window.__listeners[0](message, {}, (r) => {
    reply = r;
  });
  return reply === undefined ? undefined : plain(reply);
}

test("cp.ping reports adapter version and detection on a target site", () => {
  const w = loadFixture("chatgpt.html", "chatgpt.com");
  const reply = send(w, { type: "cp.ping" });
  assert.equal(reply.ok, true);
  assert.equal(reply.site.id, "chatgpt");
  assert.equal(reply.adapter_ready, true);
  assert.equal(reply.adapter_version, "0.1.0");
  assert.equal(reply.adapter_detects, true);
  assert.equal(reply.capture, false);
});

test("cp.inspect returns extraction counts and the exporter version pin", () => {
  const w = loadFixture("chatgpt.html", "chatgpt.com");
  const reply = send(w, { type: "cp.inspect" });
  assert.equal(reply.ok, true);
  assert.equal(reply.detects, true);
  assert.equal(reply.transcript_count, 3);
  assert.equal(reply.reasoning_count, 1);
  assert.equal(reply.trace_capture, "dom-panel");
  assert.equal(reply.exporter, "contextpack-extension/0.2.0+chatgpt.0.1.0");
});

test("cp.inspect on drift reports zero counts and unavailable trace", () => {
  const w = loadSite({ host: "claude.ai" });
  const reply = send(w, { type: "cp.inspect" });
  assert.equal(reply.ok, true);
  assert.equal(reply.detects, false);
  assert.equal(reply.transcript_count, 0);
  assert.equal(reply.reasoning_count, 0);
  assert.equal(reply.trace_capture, "unavailable");
});

test("unknown messages get no reply; non-target site has no adapter", () => {
  const w = loadSite({ host: "chatgpt.com" });
  assert.equal(send(w, { type: "other" }), undefined);
  const other = loadSite({ host: "example.com" });
  const reply = send(other, { type: "cp.inspect" });
  assert.deepEqual(reply, { ok: false, reason: "no-adapter" });
});
