// Background service worker (T1.1 skeleton).
// Responsibilities today: seed default settings on install, answer status
// queries. Deliberately no network calls, no alarms, no capture — adapters
// (#11), capture (#12) and signed export (#13) plug in here later.

const DEFAULT_SETTINGS = Object.freeze({ redaction_level: "standard" });

chrome.runtime.onInstalled.addListener(async ({ reason }) => {
  if (reason !== "install") return;
  const stored = await chrome.storage.local.get("cp.settings");
  if (!stored["cp.settings"]) {
    await chrome.storage.local.set({ "cp.settings": { ...DEFAULT_SETTINGS } });
  }
});

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type === "cp.status") {
    sendResponse({
      ok: true,
      extension_version: chrome.runtime.getManifest().version,
      capture: false,
      adapters_ready: false,
    });
  }
  return false;
});
