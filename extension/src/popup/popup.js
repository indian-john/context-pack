// Popup (T1.1 skeleton + T1.2 adapters): shows the active tab's site, the
// registered adapter version, and a read-only extraction preview (cp.inspect).
// Export/Inject stay disabled until capture (#12/#13) and import (Phase 2).
// No network, no capture.

const statusEl = document.getElementById("status");
const versionEl = document.getElementById("version");

versionEl.textContent = `v${chrome.runtime.getManifest().version}`;

document.getElementById("open-options").addEventListener("click", (event) => {
  event.preventDefault();
  chrome.runtime.openOptionsPage();
});

function renderTargetSite(reply) {
  const siteName = reply.site?.name ?? reply.host;
  if (!reply.adapter_ready) {
    statusEl.textContent = `${siteName} — target site detected; no adapter registered.`;
    return;
  }
  if (!reply.adapter_detects) {
    statusEl.textContent =
      `${siteName} — adapter v${reply.adapter_version} did not match the page DOM (possible UI drift, see #14).`;
    return;
  }
  statusEl.textContent = `${siteName} — adapter v${reply.adapter_version} active. Read-only preview:`;
  inspectCounts();
}

async function inspectCounts() {
  const detailEl = document.getElementById("detail");
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const reply = await chrome.tabs.sendMessage(tab.id, { type: "cp.inspect" });
    if (!reply?.ok) return;
    detailEl.hidden = false;
    detailEl.textContent =
      `${reply.transcript_count} messages · ${reply.reasoning_count} thinking blocks` +
      ` · trace: ${reply.trace_capture} · exporter: ${reply.exporter}`;
  } catch {
    // Inspection is best-effort; the ping status above remains.
  }
}

function renderNoBridge() {
  const names = Object.values(globalThis.CP_SITES).map((s) => s.name).join(", ");
  statusEl.textContent = `Not a target site. Open ${names} to use Context Pack.`;
}

async function main() {
  // Only the tab id is needed — no "tabs" permission, no URL access.
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) {
    renderNoBridge();
    return;
  }
  try {
    const reply = await chrome.tabs.sendMessage(tab.id, { type: "cp.ping" });
    if (reply?.ok) {
      renderTargetSite(reply);
    } else {
      renderNoBridge();
    }
  } catch {
    // No content script on this page (non-target site or restricted page).
    renderNoBridge();
  }
}

main();
