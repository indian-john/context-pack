# Manual Handoff Prompt Template — Context Pack v0.1

**What this is.** A paste-ready block that carries a session from one assistant to
another — working state, decisions, open questions, artifacts, policies, and (where
you have it) the previous assistant's reasoning. Fill it in at session end (by hand,
or paste the **handoff prompt** from `prompts/handoff.md` and let the model fill it
for you), then paste the whole block below the markers as your first message in the
next assistant.

**Token budget.** Keep the whole thing under ~1,500 words. Sections 1–4 are cheap
and high-value; the transcript (5) is the expensive one — trim small talk, keep
decisions and the last exchange.

---

=== PORTABLE SESSION CONTEXT (Context Pack, pack_version 1.0) ===
Source: <assistant + site, e.g. "GLM-4.6 via chat.z.ai"> (session <id>)

## 1. Working state (resume from here)
Current step: <one sentence: what was being worked on when the session ended>

Tasks:
- [status] <task title> — next: <next action>

Open questions:
- <question the previous session left unresolved>

## 2. Decisions and memory (do not re-litigate)
- DECISION: <decision 1, one line, with the reason if it matters>
- DECISION: <decision 2>
- FACT: <durable fact — stack, constraints, numbers>
- PREFERENCE: <how I like to work>

## 3. Artifacts produced so far
- <path/name> (<file|repo|link>, produced|consulted) — <where it lives / "pasted below">

(or "(none indexed)")

## 4. Policies for this work (honor these)
- <kind, e.g. tone/formatting/safety>: <rule>

## 5. Conversation so far
<Copy the last 10–20 messages, or the whole conversation if short. Format each line:
[USER] … / [ASSISTANT] … Strip images and long code; re-paste key code below the block.>

## 6. Reasoning notes from the previous assistant
<If the source UI showed the assistant's thinking (GLM and Claude do), copy the 3–6
most decision-relevant thoughts, one bullet each. Otherwise write: "(reasoning
trace: not available — the source UI did not expose the previous assistant's
thinking)" — and say nothing else; never guess the reasoning.>

## Instructions to you, the receiving assistant
- Resume the task from the working state in section 1; do not re-litigate decisions
  in section 2.
- Answer or advance the open questions; ask me only if something essential is missing.
- Reasoning notes are the previous assistant's thinking — verify before relying on them.
- First, restate the current step and the next action in one sentence, then continue.

=== END OF CONTEXT PACK ===

---

## Filling tips

- **Reasoning trace is the differentiator.** Every vendor exports the transcript
  layer eventually; none export thinking. If your UI shows thinking panels, capture
  them — it is the difference between "continue my work" and "explain your work again".
- **If thinking is not visible**, run the **trace-summary prompt**
  (`prompts/trace-summary.md`) at session end: the model's own retrospective
  reconstruction is an acceptable, often superior substitute.
- **Progressive disclosure.** If the target model's context is tight, drop section 5
  first, then 6 — never 1 or 2.
- **Verification ritual.** After pasting, check the receiving assistant's first reply:
  it should restate the current step and next action (whitepaper §5.3). If it re-asks
  answered questions or re-litigates decisions, the pack was missing or wrong — note
  which section failed; that feedback drives the schema (issues #4/#5).
