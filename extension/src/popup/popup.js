// Popup (T1.1 skeleton): shows whether the active tab is a target site and
// whether an adapter is registered. Export/Inject stay disabled until
// adapters (#11) and the import flow (Phase 2) land. No network, no capture.

const statusEl = document.getElementById("status");
const versionEl = document.getElementById("version");

versionEl.textContent = `v${chrome.runtime.getManifest().version}`;

document.getElementById("open-options").addEventListener("click", (event) => {
  event.preventDefault();
  chrome.runtime.openOptionsPage();
});

function renderTargetSite(reply) {
  const siteName = reply.site?.name ?? reply.host;
  statusEl.textContent = reply.adapter_ready
    ? `${siteName} — adapter ready.`
    : `${siteName} — target site detected; adapter pending (#11). Nothing is captured yet.`;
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
