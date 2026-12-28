// Virtual-list enumeration (T1.2, #11; whitepaper §10.2 — GLM chat's recycled
// sidebar). Recycled virtual lists only keep the visible window in the DOM,
// so a single querySelectorAll misses items. Strategy: scroll the container
// step by step, collect rendered items, dedupe by stable key, restore the
// original scroll position.
//
// Posture: transient scroll navigation only — never edits page content, and
// the container's scrollTop is always restored (finally). `wait` is injectable
// so Node tests run without real timers.
globalThis.CP_enumerateVirtualList = async function enumerateVirtualList(
  container,
  {
    itemSelector,
    keyOf,
    readItem,
    stepPx = 240,
    settleMs = 120,
    maxSteps = 200,
    wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms)),
  },
) {
  const originalTop = container.scrollTop;
  const seen = new Map();

  const collect = () => {
    for (const el of container.querySelectorAll(itemSelector)) {
      const key = keyOf(el);
      if (key !== null && key !== undefined && key !== "" && !seen.has(key)) {
        seen.set(key, readItem(el));
      }
    }
  };

  try {
    container.scrollTop = 0;
    await wait(settleMs);
    collect();

    for (let step = 0; step < maxSteps; step++) {
      const before = container.scrollTop;
      container.scrollTop = before + stepPx;
      await wait(settleMs);
      collect();
      if (container.scrollTop <= before) break; // bottom reached
      if (container.scrollTop + container.clientHeight >= container.scrollHeight - 1) break;
    }
    return [...seen.values()];
  } finally {
    container.scrollTop = originalTop;
  }
};
