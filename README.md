# Context Pack

[![CI](https://github.com/indian-john/context-pack/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/indian-john/context-pack/actions/workflows/ci.yml)

**Portable session context for web chat assistants — GLM chat, ChatGPT, Gemini, Claude.**

Web chat assistants are walled gardens: switch from one to another and you lose
everything — the conversation, the decisions, and above all *the thinking*. Context
Pack makes that context a **portable asset you own**. A pack captures six layers of a
session — including the **reasoning trace** (the model's visible thinking), the layer
no vendor exports — so the next assistant, from any vendor, continues exactly where
the last one left off.

> Core thesis: **nobody exports the thinking process.** For web chat users, the
> reasoning trace is the most portable, most neglected asset — capture it, package
> it, hand it to the next model, and the next model continues right where the last
> one left off.

## Status — live task board

Phase 0 (spec + manual validation) is in flight. The board below mirrors the full task
list in [plan.md](plan.md) and is updated as work lands on `dev`; milestones and the
risk register stay in the plan.

Legend: **[x]** merged to `dev` · **🔄** in progress / next up · **[ ]** open. Every
item links its tracking issue — to contribute, pick an open one, claim it in a
comment, and follow [docs/BRANCHING.md](docs/BRANCHING.md).

### Infrastructure

- [x] **INFRA-1** Repository scaffolding + industrial branching convention (#3)
- [x] **INFRA-2** CI pipeline: schema validation, tests, example-regeneration check on every PR (#9)

### Phase 0 — Spec + Manual Validation (Weeks 1–2) · epic #1

- [x] **T0.1** Context Pack v0.1 JSON schema — six layers: `transcript` · `reasoning_trace` · `memory` · `working_state` · `artifacts` · `policies` (#4)
- [x] **T0.2** Graceful trace states — `capture: unavailable | trace-summary` in schema + renderer (#5)
- [x] **T0.3** Manual handoff template + Phase 0 prompt library + Tier-0 renderer (#6)
- [ ] **T0.4** Manual validation: cross-vendor paste round-trip (GLM/ChatGPT → Claude/Gemini) — 🔄 **in progress** (#7): runs #001 (raw trace) + #002 (trace-less) + #003 (trace-summary) all passed — 3× GLM-4-plus fresh-session continuations, criteria 1–5 green, zero re-litigation, zero hallucination; evidence in [docs/runs/round-trip-001.md](docs/runs/round-trip-001.md) · [002](docs/runs/round-trip-002.md) · [003](docs/runs/round-trip-003.md); cross-vendor cells + memory probes still need a human (~5 min each, paste kits in the run docs)
- [ ] **T0.5** Exit gate M0: target model continues without re-explanation — 🔄 **in progress** (#8): criteria 1–4+5 all have passing evidence (runs #001–#003); remaining for freeze: criterion 6 memory probes (ChatGPT/Claude/Gemini) + one true cross-vendor run — both human-only, checklists in [docs/PHASE0-VALIDATION.md](docs/PHASE0-VALIDATION.md)

> Layer names are as shipped in schema v0.1 — plan.md's earlier `distilled_memory` and
> `artifact_index` shipped as `memory` and `artifacts`.

### Phase 1 — Capture: Browser Extension (Months 1–3) · epic #2

- [ ] **T1.1** Chrome/Edge extension skeleton (Manifest V3, read-only, loads on all 4 sites) — 🔄 **in progress** (#10): MV3 skeleton in [extension/](extension/README.md) — zero-network read-only posture, popup/options stubs, adapter registry ready for #11
- [ ] **T1.2** Per-site adapters, versioned against UI churn: GLM chat, ChatGPT, Gemini, Claude — 🔄 **in progress** (#11): 4 versioned adapters + normalized event stream, GLM virtual-list enumeration, exporter version pins; live-UI verification checklist in [extension/README.md](extension/README.md)
- [ ] **T1.3** Capture the user's own messages + visible thinking/reasoning blocks (#12)
- [ ] **T1.4** Emit signed `.pack` (JSON) + human-readable Markdown fallback (#13)
- [ ] **T1.5** Adapter regression suite against DOM changes (#14)

### Phase 2 — Import: Paste-Pack Flow (Months 2–4, parallel) · epic #15

- [ ] **T2.1** Render pack as a compact structured prompt block injected into the target chat
- [ ] **T2.2** Per-model prompt templates tuned to each target's context handling
- [ ] **T2.3** Measure continuation success rate + token overhead
- [ ] **T2.4** 4×4 round-trip test matrix (each capture source → each import target)

### Phase 3 — Distillation + Local Memory (Months 4–6) · epic #16

- [ ] **T3.1** Compress long sessions + reasoning traces into distilled memory
- [ ] **T3.2** Auto-extract working state (decisions, open questions, artifacts)
- [ ] **T3.3** Local-first encrypted storage — "Memory Hub lite" on device, optional browser sync

### Phase 4 — Memory Hub Launch (Month 6+) · epic #17

- [ ] **T4.1** Hosted vault: cross-device sync, share links, multi-model switching
- [ ] **T4.2** Freemium — free manual export; paid auto-sync + encryption
- [ ] **T4.3** Security pipeline: redaction → signing → verification → ABAC + audit

### Phase 5 — Standardization (Month 12+) · epic #18

- [ ] **T5.1** Open-source the Context Pack spec
- [ ] **T5.2** Align with A2A / MCP community
- [ ] **T5.3** Push vendors toward native "export thinking" support

### Milestones

| # | Milestone | Target | Exit criteria |
|---|-----------|--------|---------------|
| M0 | Spec frozen | Week 2 | Manual paste round-trip works (1 source → 1 target) |
| M1 | Capture MVP | Month 3 | Extension exports valid packs from all 4 sites |
| M2 | Import MVP | Month 4 | Continuation success ≥ 80% on the 4×4 matrix |
| M3 | Local memory | Month 6 | Distillation + local encrypted storage shipped |
| M4 | Hub GA | Month 9 | Hosted sync live, freemium billing |
| M5 | Spec v1.0 | Month 12+ | Public spec, first external adopter |

## The six layers

| # | Layer | Holds | Why it matters |
|---|---|---|---|
| 1 | `transcript` | Verbatim messages + tool calls | Ground truth for audit and re-distillation |
| 2 | `reasoning_trace` | The model's working thoughts / trace summary | The gap no vendor fills |
| 3 | `memory` | Decisions, facts, preferences — discrete, evidenced records | Compact carry-over context |
| 4 | `working_state` | Tasks, current step, open questions, next actions | Continuation without re-explanation |
| 5 | `artifacts` | References + content hashes of produced artifacts | Integrity + retrieval |
| 6 | `policies` | Rules the next agent must honor | Trust and control |

## Repository layout

```
schema/      Context Pack v0.1 JSON Schema + field docs
examples/    Generated example packs (validator-checked by CI)
scripts/     cp_common (canonical JSON + hashing) · build_examples · validate_pack
templates/   Manual handoff template · Phase 0 prompt library · Tier-0 renderer
extension/   Chrome/Edge MV3 extension — read-only adapters for all 4 sites, zero network
tests/       pytest suite (validator + renderer + extension posture)
docs/        Architecture overview · branching convention · Phase 0 validation protocol
.github/     CI workflow
```

## Quickstart

```bash
pip install -r requirements.txt

# Validate the example packs against the v0.1 schema (schema + section hashes)
python scripts/validate_pack.py examples/*/pack.json

# Compile an example pack into a paste-ready Tier-0 handoff block
python templates/render_handoff.py examples/glm-pricing-session/pack.json

# Regenerate examples deterministically (CI checks they match)
python scripts/build_examples.py

# Run the test suite
pytest tests/ -q
```

### Load the extension (T1.1/T1.2)

No build step: in Chrome (`chrome://extensions`) or Edge (`edge://extensions`),
enable **Developer mode** → **Load unpacked** → select `extension/`. The popup
detects the four target sites and previews adapter extraction; export buttons
stay disabled until capture (#12) and signed export (#13) land. Permission
posture and verification checklists: [extension/README.md](extension/README.md).

## Workflow

Adapted GitFlow: everything lands on `dev` via short-lived `feature/<issue>-<slug>`
pull requests (squash-merged); `main` carries tagged releases only. One PR = one
issue; Conventional Commits; CI must be green before merge.

- [docs/BRANCHING.md](docs/BRANCHING.md) — the full convention
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture, condensed from the whitepaper
- [schema/README.md](schema/README.md) — pack format field docs

## License

TBD — decided as part of the Phase 5 open-sourcing of the spec (T5.1).
