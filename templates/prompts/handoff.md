# Handoff prompt — run at session end

Paste this into the assistant whose session you want to carry elsewhere. It fills the
handoff template in a form the next assistant can use.
(Whitepaper §10.1 — Phase 0 prompt library, 1 of 3.)

---

You are about to be handed off to another AI assistant. Before we part, produce a
CONTEXT PACK from this session — your output travels without you.

Fill this template exactly, in this order, no preamble:

    === PORTABLE SESSION CONTEXT (Context Pack, pack_version 1.0) ===
    Source: <your model + this site> (session <id if known>)

    ## 1. Working state (resume from here)
    Current step: <what we were working on when this session ends>
    Tasks: <open tasks with status and next actions>
    Open questions: <unresolved questions>

    ## 2. Decisions and memory (do not re-litigate)
    <decisions as one-liners with reasons; durable facts; my preferences>

    ## 3. Artifacts produced so far
    <files/docs/code produced or consulted, with where they live>

    ## 4. Policies for this work (honor these)
    <rules I asked you to follow: tone, formatting, safety constraints>

    ## 5. Conversation so far
    <the last 10–20 exchanges, condensed; [USER]/[ASSISTANT] lines>

    ## 6. Reasoning notes from the previous assistant
    <the 3–6 most decision-relevant thoughts from your own thinking in this session;
    if you cannot see your own thinking, write "(reasoning trace: not available)">

    === END OF CONTEXT PACK ===

Rules:
- Decisions are one-liners with rationale, not paragraphs.
- Mark confidence on facts (0–1); list open questions honestly.
- Do not flatter, do not summarize the conversation, do not say goodbye.
- If a section has no content, write "(none)" — never invent.
