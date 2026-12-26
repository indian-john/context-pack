# Context Pack — Solution Plan & Task List

**Project:** Portable Session Context for Web Chat Assistants
**Target platforms:** GLM chat, ChatGPT, Gemini, Claude (web UIs)
**Core thesis:** Nobody exports the thinking process. For web chat users, the reasoning trace is the most portable, most neglected asset — capture it, package it, hand it to the next model, and the next model continues right where the last one left off.

---

## Phase 0 — Spec + Manual Validation (Weeks 1–2)

- [ ] **T0.1** Freeze Context Pack v0.1 JSON schema — six layers: `transcript`, `reasoning_trace`, `distilled_memory`, `working_state`, `artifact_index`, `policies`
- [ ] **T0.2** Define graceful `trace: unavailable` state (reasoning visibility differs per UI)
- [ ] **T0.3** Write the manual handoff prompt template (structured, paste-ready)
- [ ] **T0.4** Manual validation: copy a GLM/ChatGPT session into the template, paste into Claude/Gemini
- [ ] **T0.5** Exit gate: target model continues the task without re-explanation

## Phase 1 — Capture: Browser Extension (Months 1–3)

- [ ] **T1.1** Chrome/Edge extension skeleton (Manifest V3, read-only)
- [ ] **T1.2** Per-site adapters, versioned against UI churn: GLM chat, ChatGPT, Gemini, Claude
- [ ] **T1.3** Capture the user's own messages + visible thinking/reasoning blocks
- [ ] **T1.4** Emit signed `.pack` file (JSON) + human-readable Markdown fallback
- [ ] **T1.5** Adapter regression suite against DOM changes

## Phase 2 — Import: Paste-Pack Flow (Months 2–4, parallel)

- [ ] **T2.1** Render pack as a compact structured prompt block injected into the target chat
- [ ] **T2.2** Per-model prompt templates tuned to each target's context handling
- [ ] **T2.3** Measure continuation success rate + token overhead
- [ ] **T2.4** 4×4 round-trip test matrix (each capture source → each import target)

## Phase 3 — Distillation + Local Memory (Months 4–6)

- [ ] **T3.1** Compress long sessions + reasoning traces into distilled memory
- [ ] **T3.2** Auto-extract working state (decisions, open questions, artifacts)
- [ ] **T3.3** Local-first encrypted storage — "Memory Hub lite" on device, optional browser sync

## Phase 4 — Memory Hub Launch (Month 6+)

- [ ] **T4.1** Hosted vault: cross-device sync, share links, multi-model switching
- [ ] **T4.2** Freemium — free manual export; paid auto-sync + encryption
- [ ] **T4.3** Security pipeline: redaction → signing → verification → ABAC + audit

## Phase 5 — Standardization (Month 12+)

- [ ] **T5.1** Open-source the Context Pack spec
- [ ] **T5.2** Align with A2A / MCP community
- [ ] **T5.3** Push vendors toward native "export thinking" support

---

## Milestones

| # | Milestone | Target | Exit criteria |
|---|-----------|--------|---------------|
| M0 | Spec frozen | Week 2 | Manual paste round-trip works (1 source → 1 target) |
| M1 | Capture MVP | Month 3 | Extension exports valid packs from all 4 sites |
| M2 | Import MVP | Month 4 | Continuation success ≥ 80% on the 4×4 matrix |
| M3 | Local memory | Month 6 | Distillation + local encrypted storage shipped |
| M4 | Hub GA | Month 9 | Hosted sync live, freemium billing |
| M5 | Spec v1.0 | Month 12+ | Public spec, first external adopter |

## Risks & Watch-outs

- **UI churn:** site adapters must be versioned and regression-tested; chat DOMs change often.
- **ToS / privacy:** read-only capture of the user's own conversations; local-first by default.
- **Reasoning visibility:** GLM and Claude surface thinking; others only partially — the schema must tolerate `trace: unavailable`.
- **Token overhead:** packs must stay compact; distillation quality is the moat.
