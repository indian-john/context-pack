// Shared read-only DOM helpers for site adapters (T1.2, #11).
// Only reads: querySelector(All), textContent, getAttribute, matches.
// No page mutation, no page-world listeners, no network.

function cleanText(value) {
  return (value ?? "")
    .replace(/\u00a0/g, " ")
    .replace(/[ \t]+/g, " ")
    .replace(/\s*\n\s*/g, "\n")
    .trim();
}

// First selector in the fallback chain that matches, or null.
function queryFirst(root, selectors) {
  for (const selector of selectors) {
    const el = root.querySelector(selector);
    if (el) return el;
  }
  return null;
}

function textOf(el) {
  return cleanText(el ? el.textContent : "");
}

// Text of an element excluding matching subtrees (e.g. thinking panels inside
// an assistant message). Recursive read — never touches the live tree.
function textExcluding(el, excludeSelector) {
  let out = "";
  for (const child of el.childNodes) {
    if (child.nodeType === 3) {
      out += child.textContent;
    } else if (child.nodeType === 1 && !child.matches(excludeSelector)) {
      out += textExcluding(child, excludeSelector) + "\n";
    }
  }
  return out;
}

// Generic turn walker: document-order turn elements -> raw turns for
// CP_normalize. Wrappers that contain other turn candidates are skipped so
// heuristic adapters (GLM) keep the innermost message blocks.
function walkTurns({ turnSelector, roleOf, textOfTurn, thinkingOfTurn }) {
  const turns = [];
  for (const el of document.querySelectorAll(turnSelector)) {
    if (el.querySelector(turnSelector)) continue;
    const role = roleOf(el);
    if (role !== "user" && role !== "assistant") continue;
    const text = cleanText(textOfTurn(el));
    if (!text) continue;
    const thinking =
      role === "assistant" && thinkingOfTurn
        ? thinkingOfTurn(el).map(cleanText).filter(Boolean)
        : [];
    turns.push({ role, text, thinking });
  }
  return turns;
}

globalThis.CP_dom = Object.freeze({ cleanText, queryFirst, textOf, textExcluding, walkTurns });
