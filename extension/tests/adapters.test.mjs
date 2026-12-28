// Adapter extraction tests against synthetic DOM fixtures (T1.2, #11).
// Fixtures approximate each UI as of 2026-12; real DOM snapshots land with the
// #14 regression corpus. Acceptance against live UIs: see extension/README.md.
import test from "node:test";
import assert from "node:assert/strict";
import { loadFixture, loadSite, plain } from "./helpers.mjs";

const transcriptOf = (adapter) => plain(adapter.readTranscript());
const eventsOf = (trace) => plain(trace.events ?? []);

test("chatgpt: turns, roles, thinking ref, model pin", () => {
  const w = loadFixture("chatgpt.html", "chatgpt.com");
  const a = w.CP_ADAPTERS.chatgpt;
  assert.equal(a.detect(), true);
  const transcript = transcriptOf(a);
  assert.deepEqual(transcript.map((e) => [e.id, e.type, e.text]), [
    ["e1", "user_message", "How do I center a div?"],
    ["e3", "assistant_message", "Use display:flex with place-items:center on the parent."],
    ["e4", "user_message", "Thanks!"],
  ]);
  assert.equal(transcript[1].model, "ChatGPT 5.2");
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "dom-panel");
  assert.equal(trace.form, "raw");
  assert.deepEqual(eventsOf(trace).map((e) => [e.id, e.ref, e.text]), [
    ["e2", "e3", "Flexbox is the modern default for centering."],
  ]);
});

test("chatgpt: collapsed 'Thought for' panel -> unavailable, never clicks", () => {
  const w = loadFixture("chatgpt-collapsed.html", "chatgpt.com");
  const a = w.CP_ADAPTERS.chatgpt;
  assert.equal(a.detect(), true);
  assert.equal(a.readTranscript().length, 2);
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "unavailable");
  assert.match(trace.notes, /collapsed/i);
});

test("claude: sibling thinking attaches to the next assistant turn", () => {
  const w = loadFixture("claude.html", "claude.ai");
  const a = w.CP_ADAPTERS.claude;
  assert.equal(a.detect(), true);
  const transcript = transcriptOf(a);
  assert.deepEqual(transcript.map((e) => [e.id, e.type]), [
    ["e1", "user_message"],
    ["e3", "assistant_message"],
    ["e4", "user_message"],
    ["e5", "assistant_message"],
  ]);
  assert.equal(transcript[1].text, "The contract caps liability at fees paid and requires 30-day notice.");
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "dom-panel");
  assert.deepEqual(eventsOf(trace).map((e) => [e.id, e.ref]), [["e2", "e3"]]);
});

test("claude: nested thinking is excluded from transcript text, attached once", () => {
  const w = loadFixture("claude-nested.html", "claude.ai");
  const a = w.CP_ADAPTERS.claude;
  const transcript = transcriptOf(a);
  assert.equal(transcript.length, 2);
  assert.equal(transcript[1].text, "Visible answer.");
  const trace = a.readReasoningTrace();
  assert.equal(eventsOf(trace).length, 1);
  assert.equal(trace.events[0].text, "Internal reasoning.");
  assert.equal(trace.events[0].ref, transcript[1].id);
});

test("gemini: custom-element turns with expanded thinking block", () => {
  const w = loadFixture("gemini.html", "gemini.google.com");
  const a = w.CP_ADAPTERS.gemini;
  assert.equal(a.detect(), true);
  const transcript = transcriptOf(a);
  assert.deepEqual(transcript.map((e) => [e.id, e.type, e.text]), [
    ["e1", "user_message", "Explain quantum tunneling."],
    ["e3", "assistant_message", "Tunneling lets particles cross energy barriers they classically could not."],
  ]);
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "dom-panel");
  assert.deepEqual(eventsOf(trace).map((e) => [e.id, e.ref]), [["e2", "e3"]]);
});

test("gemini: collapsed 'Show thinking' -> unavailable", () => {
  const w = loadFixture("gemini-collapsed.html", "gemini.google.com");
  const a = w.CP_ADAPTERS.gemini;
  assert.equal(a.detect(), true);
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "unavailable");
  assert.match(trace.notes, /collapsed/i);
});

test("glm: heuristic turns, thinking panel excluded from text", () => {
  const w = loadFixture("glm.html", "chat.z.ai");
  const a = w.CP_ADAPTERS.glm;
  assert.equal(a.detect(), true);
  const transcript = transcriptOf(a);
  assert.deepEqual(transcript.map((e) => [e.id, e.type, e.text]), [
    ["e1", "user_message", "Plan a 3-day Tokyo itinerary."],
    ["e3", "assistant_message", "Day 1: Asakusa and Ueno. Day 2: Shibuya and Harajuku. Day 3: Kamakura."],
  ]);
  const trace = a.readReasoningTrace();
  assert.equal(trace.capture, "dom-panel");
  assert.deepEqual(eventsOf(trace).map((e) => [e.id, e.ref]), [["e2", "e3"]]);
});

test("glm: sidebar enumeration collects rendered conversation items", async () => {
  const w = loadFixture("glm.html", "chat.z.ai");
  const items = plain(await w.CP_ADAPTERS.glm.enumerateSidebar());
  assert.deepEqual(items, [
    { id: "c1", title: "Tokyo itinerary" },
    { id: "c2", title: "Pricing redesign" },
  ]);
});

test("drift: empty page -> detect false, empty transcript, unavailable trace", () => {
  for (const host of ["chatgpt.com", "claude.ai", "gemini.google.com", "chat.z.ai"]) {
    const w = loadSite({ host });
    const a = w.CP_ADAPTERS[w.CP_SITES[host].id];
    assert.equal(a.detect(), false, host);
    assert.deepEqual(transcriptOf(a), [], host);
    assert.equal(a.readReasoningTrace().capture, "unavailable", host);
  }
});
