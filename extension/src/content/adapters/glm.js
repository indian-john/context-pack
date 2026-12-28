// GLM chat adapter (chat.z.ai) — T1.2, #11.
// Selector strategy: heuristic. GLM chat is a Vue app without stable
// data-testid contracts, so selectors are class-pattern heuristics with
// fallback chains; detect() gates extraction and drift is reported instead of
// guessing. Known hard case (whitepaper §10.2): the sidebar conversation list
// is a recycled virtual list — enumerateSidebar() scrolls, collects, dedupes
// by stable key and restores the scroll position (never edits content).
(() => {
  "use strict";

  const SEL = Object.freeze({
    container: '[class*="message-list"], [class*="chat-container"], [class*="conversation"], main',
    turn: '[class*="message-item"], [class*="chat-message"], [data-testid*="message"]',
    thinking: '[class*="thinking"], [class*="reasoning"]',
    sidebar: '[class*="sidebar"], aside',
    sidebar_item: '[class*="conversation-item"], [class*="chat-item"], [class*="session-item"]',
    model: '[class*="model-select"], [class*="model-name"]',
  });

  function roleOf(el) {
    const cls = typeof el.className === "string" ? el.className : "";
    if (/user/i.test(cls)) return "user";
    if (/assistant|bot|answer/i.test(cls)) return "assistant";
    return null; // unknown role: skip rather than guess
  }

  function thinkingOfTurn(el) {
    const inner = [...el.querySelectorAll(SEL.thinking)].map((n) => n.textContent);
    if (inner.length > 0) return inner;
    const preceding = [];
    let sibling = el.previousElementSibling;
    for (let i = 0; i < 2 && sibling; i++) {
      if (sibling.matches(SEL.thinking)) preceding.push(sibling.textContent);
      sibling = sibling.previousElementSibling;
    }
    return preceding;
  }

  function readTurns() {
    return globalThis.CP_dom.walkTurns({
      turnSelector: SEL.turn,
      roleOf,
      textOfTurn: (el) => globalThis.CP_dom.textExcluding(el, SEL.thinking),
      thinkingOfTurn,
    });
  }

  function readModel() {
    return globalThis.CP_dom.textOf(document.querySelector(SEL.model)) || null;
  }

  globalThis.CP_ADAPTER_DEFS = globalThis.CP_ADAPTER_DEFS ?? {};
  globalThis.CP_ADAPTER_DEFS.glm = Object.freeze({
    siteId: "glm",
    version: "0.1.0",
    selectors_pinned: "2026-12-28",
    selector_strategy: "heuristic",
    selectors: SEL,

    detect() {
      return (
        globalThis.CP_dom.queryFirst(document, [SEL.container]) !== null &&
        document.querySelector(SEL.turn) !== null
      );
    },

    readTranscript() {
      return globalThis.CP_normalize(readTurns(), { model: readModel() }).transcript;
    },

    readReasoningTrace() {
      const { reasoning } = globalThis.CP_normalize(readTurns());
      return globalThis.CP_traceResult(
        reasoning,
        "no thinking panel rendered — GLM exposes thinking for reasoning models with the panel expanded",
      );
    },

    // Optional capability: recycled virtual-list sidebar (whitepaper §10.2).
    // Returns [{ id, title }] for every conversation item, not just the
    // rendered window. Transient scroll only; position restored afterwards.
    async enumerateSidebar() {
      const dom = globalThis.CP_dom;
      const sidebar = dom.queryFirst(document, [SEL.sidebar]);
      if (!sidebar || !sidebar.querySelector(SEL.sidebar_item)) return [];
      return globalThis.CP_enumerateVirtualList(sidebar, {
        itemSelector: SEL.sidebar_item,
        keyOf: (el) => el.getAttribute("data-id") ?? dom.textOf(el),
        readItem: (el) => ({ id: el.getAttribute("data-id"), title: dom.textOf(el) }),
      });
    },
  });
})();
