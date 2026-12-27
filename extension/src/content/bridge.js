// Content-script bridge (T1.1 skeleton, T1.2 adapters): identifies the target
// site, answers status pings, and exposes a read-only dev-mode inspection
// (cp.inspect) so adapter extraction can be verified live without capture.
// No capture pipeline yet (T1.3, #12), no DOM mutation, no network.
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
        adapter_version: adapter ? adapter.version : null,
        adapter_detects: adapter ? adapter.detect() : false,
        capture: false,
      });
    } else if (message?.type === "cp.inspect") {
      if (!adapter) {
        sendResponse({ ok: false, reason: "no-adapter" });
        return false;
      }
      const detects = adapter.detect();
      const transcript = detects ? adapter.readTranscript() : [];
      const trace = detects
        ? adapter.readReasoningTrace()
        : { capture: "unavailable", notes: "conversation DOM not detected — possible UI drift" };
      sendResponse({
        ok: true,
        adapter_version: adapter.version,
        detects,
        transcript_count: transcript.length,
        reasoning_count: trace.events ? trace.events.length : 0,
        trace_capture: trace.capture,
        notes: trace.notes ?? null,
        exporter: globalThis.CP_exporterString(
          chrome.runtime.getManifest().version,
          adapter.siteId,
          adapter.version,
        ),
      });
    }
    return false;
  });
})();
