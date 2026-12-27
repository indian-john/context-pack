// Options page (T1.1 skeleton): redaction defaults + local ed25519 keypair.
// Everything stays in chrome.storage.local on this device — no network, no
// sync, no capture. Signing itself lands with T1.4 (#13).

const REDACTION_LEVELS = ["none", "standard", "strict"];
const DEFAULT_SETTINGS = { redaction_level: "standard" };

const levelEl = document.getElementById("redaction-level");
const redactionStatusEl = document.getElementById("redaction-status");
const generateEl = document.getElementById("generate-key");
const removeEl = document.getElementById("remove-key");
const keyStatusEl = document.getElementById("key-status");
const fingerprintEl = document.getElementById("key-fingerprint");

document.getElementById("version").textContent =
  `v${chrome.runtime.getManifest().version}`;

function toHex(buffer) {
  return [...new Uint8Array(buffer)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function loadSettings() {
  const stored = await chrome.storage.local.get("cp.settings");
  const settings = { ...DEFAULT_SETTINGS, ...stored["cp.settings"] };
  levelEl.value = settings.redaction_level;
}

levelEl.addEventListener("change", async () => {
  const level = levelEl.value;
  if (!REDACTION_LEVELS.includes(level)) return;
  await chrome.storage.local.set({ "cp.settings": { redaction_level: level } });
  redactionStatusEl.textContent = `Saved — new packs will default to "${level}".`;
});

function renderKey(record) {
  if (record) {
    keyStatusEl.textContent =
      `Keypair stored locally since ${new Date(record.created_at).toLocaleString()}.`;
    fingerprintEl.textContent = record.fingerprint;
    generateEl.textContent = "Replace keypair";
    removeEl.disabled = false;
  } else {
    keyStatusEl.textContent = "No keypair yet.";
    fingerprintEl.textContent = "";
    generateEl.textContent = "Generate keypair";
    removeEl.disabled = true;
  }
}

async function loadKey() {
  const stored = await chrome.storage.local.get("cp.signing_key");
  renderKey(stored["cp.signing_key"] ?? null);
}

generateEl.addEventListener("click", async () => {
  generateEl.disabled = true;
  try {
    // Ed25519 in WebCrypto requires Chrome/Edge 137+; feature-detect instead
    // of pinning minimum_chrome_version so the skeleton loads everywhere.
    const pair = await crypto.subtle.generateKey({ name: "Ed25519" }, true, ["sign", "verify"]);
    const rawPublic = await crypto.subtle.exportKey("raw", pair.publicKey);
    const digest = await crypto.subtle.digest("SHA-256", rawPublic);
    const record = {
      algorithm: "Ed25519",
      created_at: new Date().toISOString(),
      fingerprint: `sha256:${toHex(digest)}`,
      public_jwk: await crypto.subtle.exportKey("jwk", pair.publicKey),
      private_jwk: await crypto.subtle.exportKey("jwk", pair.privateKey),
    };
    await chrome.storage.local.set({ "cp.signing_key": record });
    renderKey(record);
  } catch {
    keyStatusEl.textContent =
      "Ed25519 is not available in this browser's WebCrypto — update Chrome/Edge to 137+.";
  } finally {
    generateEl.disabled = false;
  }
});

removeEl.addEventListener("click", async () => {
  await chrome.storage.local.remove("cp.signing_key");
  renderKey(null);
});

loadSettings();
loadKey();
