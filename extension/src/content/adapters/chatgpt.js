// ChatGPT adapter (chatgpt.com) — T1.2, #11.
// Selector strategy: testid-pinned. ChatGPT marks turns and author roles with
// stable data-testid / data-message-author-role attributes. Reasoning is only
// partially exposed: o-series "Thought for …" panels render reasoning content
// when expanded; collapsed panels are reported as unavailable (read-only —
// the adapter never clicks to expand).
(() => {
  "use strict";

  const SEL = Object.freeze({
    turn: 'article[data-testid^="conversation-turn-"]',
    role: "[data-message-author-role]",
    text: ".markdown, .whitespace-pre-wrap",
    thinking: '[data-testid="reasoning-content"], [data-testid="thinking-content"], [class*="reasoning-content"]',
    model: '[data-testid="model-switcher-dropdown-button"]',
  });

  function readTurns() {
    return globalThis.CP_dom.walkTurns({
      turnSelector: SEL.turn,
      roleOf: (el) => el.querySelector(SEL.role)?.getAttribute("data-message-author-role") ?? null,
      textOfTurn: (el) => {
        const roleEl = el.querySelector(SEL.role) ?? el;
        return (roleEl.querySelector(SEL.text) ?? roleEl).textContent;
      },
      thinkingOfTurn: (el) => [...el.querySelectorAll(SEL.thinking)].map((n) => n.textContent),
    });
  }

  function readModel() {
    return globalThis.CP_dom.textOf(document.querySelector(SEL.model)) || null;
  }

  globalThis.CP_ADAPTER_DEFS = globalThis.CP_ADAPTER_DEFS ?? {};
  globalThis.CP_ADAPTER_DEFS.chatgpt = Object.freeze({
    siteId: "chatgpt",
    version: "0.1.0",
    selectors_pinned: "2026-12-28",
    selector_strategy: "testid-pinned",
    selectors: SEL,

    detect() {
      return document.querySelector(SEL.turn) !== null;
    },

    readTranscript() {
      return globalThis.CP_normalize(readTurns(), { model: readModel() }).transcript;
    },

    readReasoningTrace() {
      const { reasoning } = globalThis.CP_normalize(readTurns());
      const collapsed = /Thought for/i.test(document.body ? document.body.textContent : "");
      return globalThis.CP_traceResult(
        reasoning,
        collapsed
          ? "reasoning panel collapsed ('Thought for …'); expand it manually to capture — the adapter never clicks"
          : "no visible reasoning panel; this ChatGPT model may not expose thinking",
      );
    },
  });
})();
