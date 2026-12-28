// Registry tests — four versioned adapters, frozen contract (T1.2, #11).
import test from "node:test";
import assert from "node:assert/strict";
import { loadSite } from "./helpers.mjs";

const w = loadSite({ host: "chat.z.ai" });

test("registry registers exactly the four site adapters", () => {
  assert.deepEqual(Object.keys(w.CP_ADAPTERS).sort(), ["chatgpt", "claude", "gemini", "glm"]);
  assert.ok(Object.isFrozen(w.CP_ADAPTERS));
});

test("each adapter implements the versioned read-only contract", () => {
  for (const [siteId, adapter] of Object.entries(w.CP_ADAPTERS)) {
    assert.equal(adapter.siteId, siteId);
    assert.match(adapter.version, /^\d+\.\d+\.\d+$/, `${siteId} version`);
    assert.match(adapter.selectors_pinned, /^\d{4}-\d{2}-\d{2}$/, `${siteId} pin date`);
    assert.ok(["testid-pinned", "custom-element-pinned", "heuristic"].includes(adapter.selector_strategy));
    for (const fn of ["detect", "readTranscript", "readReasoningTrace"]) {
      assert.equal(typeof adapter[fn], "function", `${siteId}.${fn}`);
    }
    assert.ok(Object.isFrozen(adapter));
    assert.ok(Object.isFrozen(adapter.selectors));
  }
});

test("GLM exposes virtual-list sidebar enumeration; others need not", () => {
  assert.equal(typeof w.CP_ADAPTERS.glm.enumerateSidebar, "function");
});

test("site ids align with the CP_SITES table", () => {
  const siteIds = Object.values(w.CP_SITES).map((s) => s.id).sort();
  assert.deepEqual(Object.keys(w.CP_ADAPTERS).sort(), siteIds);
});
