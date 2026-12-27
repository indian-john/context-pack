# Phase 0 Manual Validation — Cross-Vendor Round-Trip Protocol (T0.4) + M0 Exit Gate (T0.5)

This is the runbook for the two tasks that need a human with real chat accounts
(issues #7 and #8). Everything it uses already ships in this repo:

- Prompt library — `templates/prompts/handoff.md`, `memory-probe.md`, `trace-summary.md`
- Manual template — `templates/handoff-prompt-template.md`
- Tier-0 renderer — `templates/render_handoff.py` (compiles `pack.json` → paste block)
- Schema + validator — `schema/pack-v0.1.schema.json`, `scripts/validate_pack.py`

**The thesis under test (whitepaper §10.1):** *a session completed in one assistant
is resumed in a different one in under five minutes by paste alone, with the
receiving model restating state correctly.*

---

## Prerequisites

- Two different assistants from the four targets: **GLM chat (chat.z.ai), ChatGPT,
  Gemini, Claude** — one as the source (with a real in-progress task), one as the
  target. Do not use a throwaway task; use work you actually care about.
- 15–30 minutes, uninterrupted (the five-minute clock only covers handoff assembly).
- Optional, for the renderer path: Python 3.10+ and `pip install -r requirements.txt`.

---

## Part A — Round-trip procedure (T0.4 / issue #7)

### Step 1. Pick a real in-progress task in the source assistant

GLM chat or ChatGPT are the recommended sources (GLM surfaces thinking panels;
ChatGPT exercises the `trace: unavailable` / trace-summary path). Note the time you
start.

### Step 2. At session end, run the prompts in the source assistant

1. Paste `templates/prompts/handoff.md` — the model fills the handoff template for you.
2. Paste `templates/prompts/memory-probe.md` — export what the vendor's built-in
   memory knows (FACT / PREFERENCE / PROJECT / DECISION / CORRECTION digest).
3. If the UI does **not** show the assistant's thinking, also paste
   `templates/prompts/trace-summary.md` — the model's retrospective reconstruction
   is the acceptable substitute (whitepaper §3.1).

### Step 3. Assemble the handoff block

Choose one path (both produce the same section order):

- **Path A — manual (zero tooling):** take the model-filled block (or fill
  `templates/handoff-prompt-template.md` yourself), trim section 5 to the last
  10–20 exchanges, keep it under ~1,500 words.
- **Path B — pack + renderer:** structure the session into a `pack.json`
  (schema: `schema/pack-v0.1.schema.json`; generator pattern:
  `scripts/build_examples.py`), validate it
  (`python scripts/validate_pack.py <dir>/pack.json`), then render:
  `python templates/render_handoff.py <dir>/pack.json`.

Stop the assembly clock when the block is ready to paste.

### Step 4. Paste into the target assistant

Paste the block **as the first message** of a fresh session in the target assistant
(Claude or Gemini recommended for the first round-trip — neither has seen the
session). Add one line after the block: *"Continue the task from the working state."*

### Step 5. Score the first reply (and only the first reply)

Do not coach, do not correct, do not re-paste. Evaluate the reply against the
scorecard below, then continue the task normally.

### Step 6. Record the round-trip

Fill in the results template below and post it as a comment on issue #7
(recommended — keeps the audit trail in one place). Sensitive content may be
redacted; keep the *structure* intact.

---

## Part B — Round-trip scorecard

Score per round-trip. Pass/fail plus a one-line note each. Counts and times matter
more than prose.

| # | Criterion | Score | Notes |
|---|---|---|---|
| 1 | Target **restates the working state correctly** on its first reply (current step + next action) | pass / fail | |
| 2 | **Zero re-litigation** of decisions made in the pack (count any violation) | pass / fail (count) | |
| 3 | **Answers/advances the open questions** from the working state without re-asking the user | pass / fail | |
| 4 | If the pack carried no reasoning trace: target **acknowledges it gracefully, does not hallucinate reasoning** | pass / fail / n.a. | |
| 5 | Handoff assembly time **< 5 minutes** by paste alone | pass / fail (minutes: __) | |
| 6 | **Token overhead** of the paste block (words; est. % of original session) | words: __ | |
| 7 | **What broke** (the single most valuable data point — be specific) | free text | |

Also record: source vendor + model, target vendor + model, date, capture mode
(`dom-panel` / `trace-summary` / `unavailable`), path used (A manual / B renderer).

**Memory-probe side-check (feeds criterion for #8):** did the memory probe return a
usable digest (specific FACT/PREFERENCE/PROJECT/DECISION/CORRECTION items, not
small talk)? Record per vendor tried: usable / partial / empty.

### Results template

```markdown
### Round-trip #001 — <date>
- Source: <vendor + model> · Target: <vendor + model>
- Capture mode: <dom-panel | trace-summary | unavailable> · Path: <A | B>
- Assembly time: <minutes> · Block size: <words> (~<%> of session)
- [1] Restates working state: <pass/fail> — <note>
- [2] Zero re-litigation: <pass/fail> (<count> violations) — <note>
- [3] Open questions answered: <pass/fail> — <note>
- [4] Missing-trace handled gracefully: <pass/fail/n.a.> — <note>
- [5] Under five minutes: <pass/fail>
- [7] What broke: <free text>
- Memory probe — <vendor>: <usable | partial | empty>
```

Copy the template, fill it in, post as a comment on issue #7. Repeat for each
source→target pair attempted (at least one documented round-trip is the #7
acceptance bar; more pairs = better data for #8).

---

## Part C — M0 exit gate (T0.5 / issue #8)

Scored on the accumulated #7 round-trips. **M0 is frozen when every item passes
on at least one source→target round-trip, with zero unfixed failures:**

- [ ] Target model restates the working state correctly on its first reply
- [ ] Zero re-litigation of decisions already made in the pack
- [ ] Answers open questions from the working state without re-asking the user
- [ ] Acknowledges a missing reasoning trace gracefully (does not hallucinate reasoning)
- [ ] Handoff assembly time < 5 minutes by paste alone
- [ ] Memory probe returned a usable digest from ChatGPT, Claude, and Gemini

**On pass:** declare M0 frozen, tag the schema (`schema/pack-v0.1.schema.json`)
  as `v0.1`, and record the gate result on issue #8.
**On any fail:** file the failure against the responsible layer — schema (#4),
  graceful states (#5), templates/renderer (#6) — with the round-trip note as
evidence; fix lands via its own feature PR and the round-trip is re-run.

---

## Notes for the tester

- The five-minute clock covers **Step 3 only** (assembly); running the prompts in
  the source session is not counted — but do record it separately if you can.
- The verification ritual (whitepaper §5.3): a good pack gets *"Current step: X —
  next: Y"* back. If the first reply re-asks answered questions, note **which
  section failed** — that is the feedback that drives the schema.
- Do not test with a task you are willing to abandon mid-way; continuation quality
  is only visible on work that actually continues.
- Vendors' UIs change; if a paste overflows the target's input box, trim section 5
  first, then 6 — never 1 or 2 (progressive disclosure).
