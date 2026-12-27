# Context Pack — Chrome/Edge extension skeleton (T1.1, #10)

Manifest V3 skeleton for the Phase 1 capture extension. It **loads on all four
target sites** — GLM chat (`chat.z.ai`), ChatGPT (`chatgpt.com`), Gemini
(`gemini.google.com`), Claude (`claude.ai`) — with **no capture logic yet**.
Adapters (#11), capture (#12) and signed `.pack` export (#13) plug into this
structure.

## Posture (whitepaper §7)

- **Read-only.** Content scripts never mutate the page, never attach page-world
  listeners, and read nothing beyond `location.hostname` in this skeleton.
  Capture, when it lands (#12), is limited to the user's own session.
- **Zero network.** No `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`,
  `sendBeacon` or remote code anywhere; the extension CSP is
  `script-src 'self'; object-src 'self'`. Nothing leaves the device.
- **Local-first.** Settings and the signing keypair live in
  `chrome.storage.local` only — no sync, no accounts, no telemetry.
- **ToS-respecting.** No automation of the sites, no requests to their APIs;
  the extension only observes what the user's own browser already rendered.

## Permissions — minimized and documented

| Manifest entry | Value | Why it is needed |
|---|---|---|
| `permissions` | `["storage"]` | Persist redaction defaults + the local signing keypair (options page). |
| `content_scripts.matches` | the 4 target sites, `https` only | Inject the read-only bridge on exactly the four supported UIs. |
| `host_permissions` | **absent** | No broad host access; no API calls against the sites. |
| `optional_permissions` | **absent** | Nothing is requested at runtime. |
| CSP `extension_pages` | `script-src 'self'; object-src 'self'` | Blocks remote/eval'd code (MV3 default, pinned explicitly). |

`chrome.tabs.query` in the popup needs no `tabs` permission: it reads only the
active tab's **id** to ping the content script, never the URL or title.

## Load unpacked (dev mode)

1. Open `chrome://extensions` (Chrome) or `edge://extensions` (Edge).
2. Enable **Developer mode**.
3. **Load unpacked** → select this `extension/` directory.
4. Open each target site and click the toolbar icon: the popup should report
   the detected site with "adapter pending (#11)".

### Smoke checklist (acceptance for #10)

- [ ] Loads unpacked without manifest errors in Chrome and Edge.
- [ ] Popup detects `chat.z.ai`, `chatgpt.com`, `gemini.google.com`, `claude.ai`.
- [ ] Popup reports "Not a target site" anywhere else; no errors on `chrome://` pages.
- [ ] **Export session** / **Inject handoff** render disabled with tooltips.
- [ ] Options: redaction default persists across restarts; keypair generates,
      shows a `sha256:…` fingerprint, and can be removed.
- [ ] DevTools → Network on the service worker and pages: zero extension-initiated requests.

## Layout

```
extension/
  manifest.json                  MV3 manifest — the whole permission surface
  src/
    common/sites.js              single site table (shared by bridge, popup, options)
    common/ui.css                shared popup/options styles
    background/service-worker.js install-time defaults + status router (no network)
    content/adapters.js          adapter registry — empty until #11, contract documented
    content/bridge.js            read-only site detection + cp.ping responder
    popup/popup.html|js          site status; Export/Inject disabled until adapters land
    options/options.html|js      redaction defaults + local ed25519 keypair
```

No build step, no dependencies: plain ES2022 + Web APIs, loads unpacked as-is.
Toolbar icons are intentionally omitted in the skeleton (Chrome/Edge show the
default glyph); branding lands with the capture MVP.

## Message protocol (skeleton)

| Message | Direction | Reply |
|---|---|---|
| `cp.ping` | popup → content bridge | `{ ok, bridge_version, host, site, adapter_ready, capture: false }` |
| `cp.status` | any → service worker | `{ ok, extension_version, capture: false, adapters_ready: false }` |

## Storage keys

| Key | Shape | Written by |
|---|---|---|
| `cp.settings` | `{ redaction_level: "none" \| "standard" \| "strict" }` (default `standard`) | service worker on install, options page |
| `cp.signing_key` | `{ algorithm: "Ed25519", created_at, fingerprint: "sha256:<64 hex>", public_jwk, private_jwk }` | options page only |

The fingerprint format matches `owner.key_fingerprint` in schema v0.1; the
redaction levels match the pack's `redaction.level` enum. Keypair generation
uses WebCrypto Ed25519 (Chrome/Edge 137+), feature-detected at runtime.

## Adapter contract (for #11)

`src/content/adapters.js` documents the interface each per-site adapter must
implement (`detect`, `readTranscript`, `readReasoningTrace`) and the read-only
rules it must keep. `tests/test_extension.py` pins the manifest, the permission
posture and the zero-network/read-only invariants so adapter work cannot
silently widen them.
