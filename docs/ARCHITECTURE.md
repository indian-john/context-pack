# Architecture — Context Pack

Condensed from the project whitepaper (*Portable Session Context for Web Chat Assistants*).
The full paper (DOCX/PDF) is the source of truth; this file is the engineering summary
that the repo's code is built against.

## 1. Problem

Web chat assistants are walled gardens. Each vendor's memory feature (ChatGPT Memory,
Claude's memory tool, Gemini) keeps context *inside* its own product; memory frameworks
(Mem0, Zep/Graphiti, Letta, MemOS, Cognee, LangGraph) target developer APIs, not
consumer web chats; open protocols (MCP, A2A, AGNTCY, AGENTS.md) move context between
agents but assume you already hold it. **Nobody exports the thinking process** — the
reasoning trace is visible on all four target UIs and exported by none, and it is the
layer that makes a handoff feel seamless instead of a re-explanation treadmill.

## 2. The six-layer asset taxonomy

A session produces six distinct asset classes, ordered by distillation (raw and verbose
at the top, compact and durable at the bottom):

| # | Layer | Holds | v0.1 home |
|---|---|---|---|
| 1 | Transcript | verbatim messages + tool calls | `events.ndjson` |
| 2 | Reasoning trace | the model's working thoughts / trace summary | `events.ndjson` |
| 3 | Distilled memory | decisions, facts, preferences — discrete records with evidence | `pack.json` |
| 4 | Working state | tasks, current step, open questions, next actions | `pack.json` |
| 5 | Artifact index | references + content hashes of produced artifacts | `pack.json` |
| 6 | Policies | rules the next agent must honor (persona, tone, tool access, safety, formatting) | `pack.json` |

## 3. The Context Pack (Concept A — open file standard)

A pack is a **two-file bundle**, complete and useful as a plain file on disk:

- **`pack.json`** — the compact core (2K–20K tokens): manifest (identity, provenance,
  per-section SHA-256, policy metadata) plus the distilled sections (working state,
  memory records, artifact index, policies). Small enough to inject directly.
- **`events.ndjson`** — the optional raw archive: transcript and reasoning trace, one
  JSON object per event, included when the owner opts into full fidelity.

Design principles: model-agnostic payload; file-first, service-second; provenance by
default (every section hashed); privacy as a pipeline stage (redaction runs at
packaging time); progressive disclosure (the importer decides how much to materialize —
policies and state always, memory on demand, transcript and trace only when needed).

## 4. Platform progression (whitepaper Ch. 4 verdict)

| Stage | Concept | What it is | Status |
|---|---|---|---|
| A | **Context Pack** | open file standard | **this repo — Phase 0/1** |
| B | Memory Hub | hosted vault: sync, search, share links, distillation | Phase 3/4 |
| C | Handoff Protocol | agent-to-agent negotiation, aligned with A2A | Phase 5 |
| D | Federated Mesh | local-first, E2E-encrypted multi-device sync | deployment mode of B |

Build A first (the contract everything speaks); B second (open, self-hostable); align
C pragmatically where A2A ecosystems exist; deliver D as a config choice, not a product.

## 5. Delivery tiers for web chat

| Tier | Channel | Tooling | Reach |
|---|---|---|---|
| 0 | **paste block** | none — every assistant accepts text | the wedge, day one |
| 1 | file channels | official archives (ChatGPT `conversations.json`, Claude export, Gemini Activity) | full fidelity where offered |
| 2 | browser extension | DOM capture incl. thinking panels | only tier reaching Layer 2 |
| 3 | standing slots | custom instructions / Gems / project instructions | persistent layers |

Tiers compose. Phase 0 ships the Tier 0 prompt kit; Phase 1 automates capture (Tier 2)
and rendering.

## 6. Handoff lifecycle

capture → **sanitize** (secret/PII redaction, retention filter, checksums, signing) →
transport (email, git, drive — agnostic) → verify → **resume** with an acceptance
ritual: the receiving model restates the working state and key decisions before
continuing (the human-visible check that the handoff carried meaning).

## 7. Security pipeline

redaction → signing (ed25519) → verification → attribute-based access control + audit
log. A pack is a sensitive object: it carries your thinking; privacy runs **before
anything leaves the source machine**, and the policies layer travels with the data.

## 8. Repo map

```
schema/      Context Pack v0.1 JSON Schema + field docs
examples/    Generated example packs (validator-checked by CI)
scripts/     cp_common (canonical JSON/hashing) · build_examples · validate_pack
templates/   Manual handoff template · Phase 0 prompt library · Tier-0 renderer
extension/   Chrome/Edge MV3 extension — read-only site adapters, zero network (Phase 1)
tests/       pytest suite (validator + renderer + extension posture)
docs/        this file + branching convention
.github/     CI workflow
```
