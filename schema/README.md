# Context Pack v0.1 Schema

`pack-v0.1.schema.json` — JSON Schema (draft 2020-12) for `pack.json`, the manifest +
compact core of the **two-file Context Pack bundle**. Target: web chat assistants
(GLM chat, ChatGPT, Gemini, Claude). Field names follow whitepaper Appendix A.

## The two-file bundle

| File | Required | Contents |
|---|---|---|
| `pack.json` | yes | This manifest + the compact sections (memory, working_state, artifacts, policies). 2K–20K tokens. |
| `events.ndjson` | optional | Raw archive: transcript + reasoning trace, **one JSON object per event**. Event shapes: schema `definitions`. |

## Top-level structure

| Field | Required | Contents |
|---|---|---|
| `$schema` | yes | Const: `https://contextpack.dev/schema/v0.1.json` |
| `pack_version` | yes | Envelope version, semver (`"1.0"`) — versioned independently of the schema URI |
| `pack_id` | yes | `pk_` + 8–32 hex chars |
| `session` | yes | `{ id, model, exporter, started_at, ended_at }` — `exporter` records tool + adapter version, e.g. `manual-copy/0.1`, `contextpack-extension/0.1.0` |
| `owner` | no | `{ id, key_fingerprint }` — fingerprint binds to the signing key |
| `share` | no | `{ scope: none\|link\|team\|public, expires_at }` |
| `redaction` | no | `{ level: none\|standard\|strict, removed[], report }` — redaction runs at packaging time |
| `sections` | yes | The six layers — see below |
| `history` | no | `{ derived_from: [pack_id], lineage: original\|branch\|merge }` |
| `signature` | no | `ed25519:<base64>` — optional in v0.1 (manual packs), mandatory for extension exports (T1.4) |

## The six sections

Every section requires `included: boolean`. When `included: true`, `media` +
`sha256` (+ section content) are required.

| Section | Media | Content |
|---|---|---|
| `transcript` | `events.ndjson` | `events` count, `tokens_est`, section hash |
| `reasoning_trace` | `events.ndjson` | `form: raw\|summary`, `capture: dom-panel\|api\|trace-summary\|unavailable`, `notes` |
| `memory` | `pack.json` | `records[]`: `{ id, kind: decision\|fact\|preference\|constraint\|episode, text, confidence, evidence[] }` — evidence points into the archive (`events.ndjson#e3`): provenance by default |
| `working_state` | `pack.json` | `tasks[]` (`{ id, title, status: open\|in_progress\|blocked\|done, next_action }`), `open_questions[]`, `current_step` |
| `artifacts` | `pack.json` | `entries[]`: `{ path, kind: file\|repo\|link, content_sha256, role: produced\|consulted }` — references only; artifacts stay where they live |
| `policies` | `pack.json` | `rules[]`: `{ id, kind: persona\|tone\|tool-access\|safety\|formatting\|retention\|other, text }` — the AGENTS.md layer |

## Canonical-JSON hashing rules (v0.1)

```
canonical(obj) = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
```

- **Inline sections** (memory, working_state, artifacts, policies):
  `sha256 = SHA-256(canonical(section content))` where *content* = the section object
  with its envelope keys (`included`, `media`, `sha256`) removed.
- **Archive sections** (transcript, reasoning_trace):
  `sha256 = SHA-256(concat over the section's events of canonical(event) + "\n")`.
- The validator recomputes every present hash and also cross-checks `transcript.events`.

## Graceful trace states (T0.2)

- `included: false` + `capture: "unavailable"` + `notes` — the distillate-only pack;
  consumers must degrade gracefully (renderer prints the note, never guesses).
- `form: "summary"` + `capture: "trace-summary"` — the model's own retrospective
  reconstruction (Phase 0 prompt), an acceptable and often superior substitute for
  raw traces (whitepaper §3.1).

## Forward compatibility

Unknown top-level fields and unknown sections are **preserved verbatim and ignored**
by readers. Known sub-objects are closed (`additionalProperties: false`) to catch
typos while the spec is young.

## Versioning

- `pack_version` (the envelope): semver; additive → minor, breaking → major; exporters
  keep writing the previous major for at least two release cycles.
- `$schema` URI: `v0.1` today; additive changes bump minor, breaking changes bump major.

## Validate

```bash
python scripts/validate_pack.py examples/glm-pricing-session/pack.json examples/minimal-handoff/pack.json
```
