// Normalizer (T1.2, #11): raw adapter turns -> schema v0.1 event shapes.
// Pure: no DOM, no chrome — unit-tested in Node without a browser.
//
// Input turns (DOM order): [{ role: "user"|"assistant", text, thinking?: string[], at?: ISO }]
// Output: { transcript: transcript_event[], reasoning: reasoning_event[] }
// Convention (matches examples/glm-pricing-session/events.ndjson): a thinking
// event is emitted before the assistant_message it preceded, with a forward
// `ref` to that message's id. Ids are e1..eN in emission order.
//
// `at`: DOMs rarely expose per-message timestamps, so events carry the capture
// time unless a turn provides its own. The capture pipeline (#12) may refine.
globalThis.CP_normalize = function normalize(turns, { at, model } = {}) {
  const stamp = at ?? new Date().toISOString();
  const transcript = [];
  const reasoning = [];
  let n = 0;

  for (const turn of turns ?? []) {
    const text = (turn.text ?? "").trim();
    if (!text) continue;
    const turnAt = turn.at ?? stamp;

    if (turn.role === "user") {
      transcript.push({ id: `e${++n}`, type: "user_message", at: turnAt, text });
    } else if (turn.role === "assistant") {
      const blocks = (turn.thinking ?? []).map((t) => (t ?? "").trim()).filter(Boolean);
      const assistantId = `e${n + blocks.length + 1}`;
      for (const block of blocks) {
        reasoning.push({ id: `e${++n}`, type: "thinking", at: turnAt, text: block, ref: assistantId });
      }
      const event = { id: `e${++n}`, type: "assistant_message", at: turnAt, text };
      if (model) event.model = model;
      transcript.push(event);
    }
  }

  return { transcript, reasoning };
};

// TraceResult per schema v0.1 reasoning_trace: visible blocks -> dom-panel/raw;
// nothing rendered -> unavailable + a site-specific note (graceful trace state).
globalThis.CP_traceResult = function traceResult(reasoning, unavailableNotes) {
  return reasoning.length > 0
    ? { capture: "dom-panel", form: "raw", events: reasoning }
    : { capture: "unavailable", notes: unavailableNotes };
};
