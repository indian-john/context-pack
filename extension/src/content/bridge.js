// Content-script bridge (T1.1 skeleton): identifies the target site and
// answers status pings from the popup. No capture logic yet (T1.3, #12),
// no DOM reads beyond location.hostname, no DOM mutation, no network.
(() => {
  "use strict";

  const host = globalThis.location.hostname;
  const site = globalThis.CP_SITES[host] ?? null;
  const adapter = site ? globalThis.CP_ADAPTERS[site.id] ?? null : null;

  chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (message?.type === "cp.ping") {
      sendResponse({
        ok: true,
        bridge_version: chrome.runtime.getManifest().version,
        host,
        site,
        adapter_ready: adapter !== null,
        capture: false,
      });
    }
    return false;
  });
})();
