// Gemini adapter (gemini.google.com) — T1.2, #11.
// Selector strategy: custom-element pinned. Gemini renders turns as
// <user-query> / <model-response> custom elements. Thinking is only partially
// exposed: "Show thinking" panels render thought content when expanded;
// collapsed panels are reported as unavailable (read-only — never clicks).
(() => {
  "use strict";

  const SEL = Object.freeze({
    turn: "user-query, model-response",
    user_text: ".query-text, .query-text-line",
    assistant_text: ".markdown, message-content",
    thinking: "thinking-block, model-thoughts, .thoughts-container, [data-testid='thoughts']",
    model: ".mode-switcher, [data-testid='mode-switcher']",
  });

  function roleOf(el) {
    const tag = el.tagName.toLowerCase();
    return tag === "user-query" ? "user" : tag === "model-response" ? "assistant" : null;
  }

  function readTurns() {
    const dom = globalThis.CP_dom;
    return dom.walkTurns({
      turnSelector: SEL.turn,
      roleOf,
      textOfTurn: (el) => {
        const inner =
          roleOf(el) === "user"
            ? el.querySelector(SEL.user_text)
            : el.querySelector(SEL.assistant_text);
        return (inner ?? el).textContent;
      },
      thinkingOfTurn: (el) => [...el.querySelectorAll(SEL.thinking)].map((n) => n.textContent),
    });
  }

  function readModel() {
    return globalThis.CP_dom.textOf(document.querySelector(SEL.model)) || null;
  }

  globalThis.CP_ADAPTER_DEFS = globalThis.CP_ADAPTER_DEFS ?? {};
  globalThis.CP_ADAPTER_DEFS.gemini = Object.freeze({
    siteId: "gemini",
    version: "0.1.0",
    selectors_pinned: "2026-12-28",
    selector_strategy: "custom-element-pinned",
    selectors: SEL,

    detect() {
      return document.querySelector(SEL.turn) !== null;
    },

    readTranscript() {
      return globalThis.CP_normalize(readTurns(), { model: readModel() }).transcript;
    },

    readReasoningTrace() {
      const { reasoning } = globalThis.CP_normalize(readTurns());
      const collapsed = /Show thinking/i.test(document.body ? document.body.textContent : "");
      return globalThis.CP_traceResult(
        reasoning,
        collapsed
          ? "thinking panel collapsed ('Show thinking'); expand it manually to capture — the adapter never clicks"
          : "no visible thinking panel; Gemini exposes thinking only for some models",
      );
    },
  });
})();
