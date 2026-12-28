// Claude adapter (claude.ai) — T1.2, #11.
// Selector strategy: testid-pinned. Claude marks user/assistant messages with
// data-testid. Extended thinking renders as a thinking block that precedes the
// assistant message (sibling or nested); it is attached to the assistant turn
// that follows it, and excluded from that turn's transcript text.
(() => {
  "use strict";

  const SEL = Object.freeze({
    user: '[data-testid="user-message"]',
    assistant: '[data-testid="assistant-message"]',
    thinking: '[data-testid="thinking-content"], [data-testid="thinking-block"], [class*="thinking"]',
    model: '[data-testid="model-selector-dropdown"]',
  });

  function readTurns() {
    const dom = globalThis.CP_dom;
    const union = `${SEL.user}, ${SEL.assistant}, ${SEL.thinking}`;
    const turns = [];
    let pending = [];

    for (const el of document.querySelectorAll(union)) {
      if (el.matches(SEL.thinking)) {
        // Nested thinking is collected with its assistant turn below.
        if (el.closest(SEL.assistant)) continue;
        const text = dom.cleanText(el.textContent);
        if (text) pending.push(text);
        continue;
      }
      const role = el.matches(SEL.user) ? "user" : "assistant";
      const text =
        role === "assistant"
          ? dom.cleanText(dom.textExcluding(el, SEL.thinking))
          : dom.textOf(el);
      if (!text) continue;
      const inner =
        role === "assistant"
          ? [...el.querySelectorAll(SEL.thinking)].map((n) => dom.cleanText(n.textContent)).filter(Boolean)
          : [];
      turns.push({ role, text, thinking: role === "assistant" ? [...pending, ...inner] : [] });
      pending = [];
    }
    return turns;
  }

  function readModel() {
    return globalThis.CP_dom.textOf(document.querySelector(SEL.model)) || null;
  }

  globalThis.CP_ADAPTER_DEFS = globalThis.CP_ADAPTER_DEFS ?? {};
  globalThis.CP_ADAPTER_DEFS.claude = Object.freeze({
    siteId: "claude",
    version: "0.1.0",
    selectors_pinned: "2026-12-28",
    selector_strategy: "testid-pinned",
    selectors: SEL,

    detect() {
      return document.querySelector(SEL.user) !== null || document.querySelector(SEL.assistant) !== null;
    },

    readTranscript() {
      return globalThis.CP_normalize(readTurns(), { model: readModel() }).transcript;
    },

    readReasoningTrace() {
      const { reasoning } = globalThis.CP_normalize(readTurns());
      return globalThis.CP_traceResult(
        reasoning,
        "no thinking blocks rendered — extended thinking may be off for this session",
      );
    },
  });
})();
