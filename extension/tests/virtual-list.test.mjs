// Virtual-list enumeration tests (whitepaper §10.2, GLM recycled sidebar).
// Fake scroll container: renders only a window of items based on scrollTop,
// exactly like a recycled virtual list. No real timers (wait injected).
import test from "node:test";
import assert from "node:assert/strict";
import { loadSite, plain } from "./helpers.mjs";

const w = loadSite({ host: "chat.z.ai" });
const enumerate = async (...args) => plain(await w.CP_enumerateVirtualList(...args));

function fakeContainer(items, { totalHeight = 600, viewport = 200, windowSize = 2, initialTop = 0 } = {}) {
  const itemHeight = totalHeight / items.length;
  const state = { scrollTop: initialTop };
  return {
    get scrollTop() {
      return state.scrollTop;
    },
    set scrollTop(value) {
      state.scrollTop = Math.max(0, Math.min(value, totalHeight - viewport));
    },
    scrollHeight: totalHeight,
    clientHeight: viewport,
    querySelectorAll() {
      const start = Math.floor(state.scrollTop / itemHeight);
      return items.slice(start, start + windowSize).map((item) => ({
        getAttribute: (name) => (name === "data-id" ? item.key : null),
        textContent: item.title,
      }));
    },
  };
}

const OPTS = {
  itemSelector: ".conversation-item",
  keyOf: (el) => el.getAttribute("data-id"),
  readItem: (el) => ({ id: el.getAttribute("data-id"), title: el.textContent }),
  stepPx: 100,
  wait: async () => {},
};

test("enumerates beyond the rendered window and dedupes recycled nodes", async () => {
  const items = Array.from({ length: 6 }, (_, i) => ({ key: `c${i + 1}`, title: `Conversation ${i + 1}` }));
  const container = fakeContainer(items);
  const result = await enumerate(container, OPTS);
  assert.deepEqual(result.map((r) => r.id), ["c1", "c2", "c3", "c4", "c5", "c6"]);
});

test("restores the original scroll position", async () => {
  const items = Array.from({ length: 6 }, (_, i) => ({ key: `c${i + 1}`, title: `t${i + 1}` }));
  const container = fakeContainer(items, { initialTop: 250 });
  await enumerate(container, OPTS);
  assert.equal(container.scrollTop, 250);
});

test("non-scrolling list collects the single rendered window", async () => {
  const items = [{ key: "a", title: "A" }, { key: "b", title: "B" }];
  const container = fakeContainer(items, { totalHeight: 200, viewport: 200 });
  const result = await enumerate(container, OPTS);
  assert.deepEqual(result.map((r) => r.id), ["a", "b"]);
});

test("empty list returns [] and still restores position", async () => {
  const container = fakeContainer([], { totalHeight: 200, viewport: 200, initialTop: 0 });
  const result = await enumerate(container, OPTS);
  assert.deepEqual(result, []);
  assert.equal(container.scrollTop, 0);
});

test("items without a stable key are skipped", async () => {
  const container = fakeContainer([{ key: null, title: "no id" }], { totalHeight: 200, viewport: 200 });
  const result = await enumerate(container, OPTS);
  assert.deepEqual(result, []);
});
