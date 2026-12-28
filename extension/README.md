# Context Pack — Chrome/Edge extension (T1.1 skeleton #10 · T1.2 adapters #11)

Manifest V3 extension for the Phase 1 capture flow. It **loads on all four
target sites** — GLM chat (`chat.z.ai`), ChatGPT (`chatgpt.com`), Gemini
(`gemini.google.com`), Claude (`claude.ai`) — with **one versioned adapter per
site** exposing a normalized, schema-shaped event stream. The capture pipeline
(#12) and signed `.pack` export (#13) plug into this structure; Export/Inject
buttons stay disabled until they land.

## Posture (whitepaper §7)

- **Read-only.** Content scripts never mutate page content and never attach
  page-world listeners. Adapters read the rendered conversation DOM; the only
  navigation is transient scrolling for GLM's virtual-list sidebar, which is
  always restored afterwards. Capture is limited to the user's own session.
  Collapsed thinking panels are reported `unavailable` — the adapter never
  clicks to expand them.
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
4. Open each target site and click the toolbar icon: the popup reports the
   adapter version and a read-only extraction preview (message / thinking
   counts, trace capture state, exporter pin).

### Smoke checklist (acceptance for #10)

- [ ] Loads unpacked without manifest errors in Chrome and Edge.
- [ ] Popup detects `chat.z.ai`, `chatgpt.com`, `gemini.google.com`, `claude.ai`.
- [ ] Popup reports "Not a target site" anywhere else; no errors on `chrome://` pages.
- [ ] **Export session** / **Inject handoff** render disabled with tooltips.
- [ ] Options: redaction default persists across restarts; keypair generates,
      shows a `sha256:…` fingerprint, and can be removed.
- [ ] DevTools → Network on the service worker and pages: zero extension-initiated requests.

### Live adapter verification (acceptance for #11)

Selector tables are pinned to the UIs as known at 2026-12-28 and verified
against synthetic DOM fixtures in CI; **live verification needs a logged-in
browser** and is part of accepting #11:

- [ ] On each of the 4 sites, open a session with ≥ 2 user messages and click
      the popup: counts match the visible conversation; `trace: dom-panel`
      where thinking is expanded (GLM reasoning model, Claude extended
      thinking), `unavailable` with a note where collapsed/absent.
- [ ] ChatGPT/Gemini: expand a "Thought for …" / "Show thinking" panel, reopen
      the popup — thinking count increases without any page click by the code.
- [ ] GLM: sidebar with more conversations than fit on screen —
      `CP_ADAPTERS.glm.enumerateSidebar()` in the content-script console
      returns every item and leaves the scroll position unchanged.
- [ ] Any selector miss shows "did not match the page DOM (possible UI drift)"
      instead of silently exporting nothing — bump that adapter's version and
      selectors, and add the snapshot to the #14 regression corpus.

## Layout

```
extension/
  manifest.json                  MV3 manifest — the whole permission surface
  package.json                   dev-only test tooling (jsdom, exact-pinned); not shipped code
  src/
    common/sites.js              single site table (shared by bridge, popup, options)
    common/exporter.js           session.exporter version pin (tool + adapter version)
    common/ui.css                shared popup/options styles
    background/service-worker.js install-time defaults + status router (no network)
    content/normalize.js         pure normalizer: raw turns -> schema v0.1 events
    content/dom-utils.js         shared read-only DOM helpers (fallback chains, walkers)
    content/virtual-list.js      recycled virtual-list enumeration (scroll, dedupe, restore)
    content/adapters/{chatgpt,claude,gemini,glm}.js   one versioned adapter per site
    content/adapters.js          frozen registry keyed by site id + contract docs
    content/bridge.js            site detection, cp.ping + cp.inspect (read-only)
    popup/popup.html|js          site status + extraction preview; Export/Inject disabled
    options/options.html|js      redaction defaults + local ed25519 keypair
  tests/                         Node test suite (node --test) + synthetic DOM fixtures
```

The extension itself has **no build step and no runtime dependencies**: plain
ES2022 + Web APIs, loads unpacked as-is. `package.json` exists only for the
dev-time jsdom test harness (`npm install && npm test` in `extension/`; CI runs
it on Node 22). jsdom is exact-pinned; commit a `package-lock.json` once git
push access is available for fully reproducible installs. Toolbar icons are
intentionally omitted (Chrome/Edge show the default glyph); branding lands with
the capture MVP.

## Message protocol

| Message | Direction | Reply |
|---|---|---|
| `cp.ping` | popup → content bridge | `{ ok, bridge_version, host, site, adapter_ready, adapter_version, adapter_detects, capture: false }` |
| `cp.inspect` | popup → content bridge | `{ ok, adapter_version, detects, transcript_count, reasoning_count, trace_capture, notes, exporter }` — read-only dev-mode preview, no capture |
| `cp.status` | any → service worker | `{ ok, extension_version, capture: false }` |

## Storage keys

| Key | Shape | Written by |
|---|---|---|
| `cp.settings` | `{ redaction_level: "none" \| "standard" \| "strict" }` (default `standard`) | service worker on install, options page |
| `cp.signing_key` | `{ algorithm: "Ed25519", created_at, fingerprint: "sha256:<64 hex>", public_jwk, private_jwk }` | options page only |

The fingerprint format matches `owner.key_fingerprint` in schema v0.1; the
redaction levels match the pack's `redaction.level` enum. Keypair generation
uses WebCrypto Ed25519 (Chrome/Edge 137+), feature-detected at runtime.

## Site adapters (T1.2, #11)

One adapter per site in `src/content/adapters/`, registered on the frozen
`CP_ADAPTERS` registry keyed by site id. UI churn only ever breaks one adapter.

| Site | Strategy | Thinking visibility | Version |
|---|---|---|---|
| ChatGPT (`chatgpt.com`) | `testid-pinned` — `conversation-turn-*` articles, `data-message-author-role` | partial: reasoning content when "Thought for …" is expanded; collapsed → `unavailable` | 0.1.0 |
| Claude (`claude.ai`) | `testid-pinned` — `user-message` / `assistant-message` | exposed: thinking blocks (sibling or nested) attach to the next assistant turn | 0.1.0 |
| Gemini (`gemini.google.com`) | `custom-element-pinned` — `<user-query>` / `<model-response>` | partial: thought content when "Show thinking" is expanded; collapsed → `unavailable` | 0.1.0 |
| GLM chat (`chat.z.ai`) | `heuristic` — class-pattern chains, `detect()` gates extraction | exposed for reasoning models with the panel expanded; recycled virtual-list sidebar via `enumerateSidebar()` | 0.1.0 |

**Contract** (documented in `src/content/adapters.js`): `siteId`, semver
`version`, `selectors_pinned` date, `selector_strategy`, frozen `selectors`
table, `detect()`, `readTranscript()` → normalized `transcript_event[]`,
`readReasoningTrace()` → `{ capture: "dom-panel", form: "raw", events }` or
`{ capture: "unavailable", notes }` (schema v0.1 graceful trace states).

**Normalization** (`content/normalize.js`, pure): events get `e1..eN` ids in
DOM order; a `thinking` event is emitted before the `assistant_message` it
preceded, with a forward `ref` — the same convention as
`examples/glm-pricing-session/events.ndjson`. DOMs rarely expose per-message
timestamps, so events carry the capture time until the capture pipeline (#12)
refines this.

**Versioning against UI churn:** any selector change bumps that adapter's
semver and re-dates `selectors_pinned`. The pin travels into every exported
pack via `session.exporter`:
`contextpack-extension/<extensionVersion>+<siteId>.<adapterVersion>`
(e.g. `contextpack-extension/0.2.0+glm.0.1.0`) — schema-pattern-checked in
tests. When `detect()` fails, the popup reports possible UI drift instead of
silently extracting nothing; the failing UI snapshot belongs in the #14
regression corpus.

**Tests:** `extension/tests/` (Node 20+, `node --test`) covers the normalizer,
exporter pin, registry contract, virtual-list enumeration (fake recycled
container), bridge message flow, and per-site extraction against synthetic DOM
fixtures (`tests/fixtures/`, clearly labeled approximations — real snapshots
land with #14). `tests/test_extension.py` additionally pins the manifest,
permission surface, zero-network/read-only posture and script order in CI.
