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
> it, hand it to the next model, and the next model continues right where the last one
> left off.

## Status

Phase 0 (spec + manual validation) in progress. The full task list, milestones and
risk register live in [plan.md](plan.md).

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
tests/       pytest suite (validator + renderer behavior)
docs/        Architecture overview · branching convention
.github/     CI workflow
```

## Quickstart

```bash
pip install -r requirements.txt

# Validate the example packs against the v0.1 schema (schema + section hashes)
python scripts/validate_pack.py examples/glm-pricing-session/pack.json examples/minimal-handoff/pack.json

# Compile an example pack into a paste-ready Tier-0 handoff block
python templates/render_handoff.py examples/glm-pricing-session/pack.json

# Regenerate examples deterministically (CI checks they match)
python scripts/build_examples.py

# Run the test suite
pytest tests/ -q
```

## Workflow

Adapted GitFlow: everything lands on `dev` via short-lived `feature/<issue>-<slug>`
pull requests (squash-merged); `main` carries tagged releases only. One PR = one
issue; Conventional Commits; CI must be green before merge.

- [docs/BRANCHING.md](docs/BRANCHING.md) — the full convention
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture, condensed from the whitepaper
- [schema/README.md](schema/README.md) — pack format field docs

## License

TBD — decided as part of the Phase 5 open-sourcing of the spec (T5.1).
