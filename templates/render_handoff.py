#!/usr/bin/env python3
"""Compile a Context Pack into a Tier-0 paste block (the resume prompt).

Tier 0 of the delivery tiers (whitepaper §5.6): zero permissions, works in every
assistant's input box. The renderer practices progressive disclosure — working state
and decisions first, transcript last, reasoning only when the pack carries it.
Policy rules are repeated in the instructions footer: round-trip #001 showed that
output-shape limits (e.g. code-block length) get crowded out by the task's natural
output shape when stated only once, far from generation time.

Usage:
    python templates/render_handoff.py examples/glm-pricing-session/pack.json
    python templates/render_handoff.py pack.json --max-events 10 --out handoff.md
    python templates/render_handoff.py pack.json --no-reasoning

Exit codes: 0 = rendered, 1 = usage/read error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HEADER = "=== PORTABLE SESSION CONTEXT (Context Pack, pack_version {version}) ==="
FOOTER = "=== END OF CONTEXT PACK ==="


def load_events(pack_path: Path, transcript_included: bool):
    """Read the archive next to pack.json if the transcript is included."""
    if not transcript_included:
        return None
    events_file = pack_path.parent / "events.ndjson"
    if not events_file.exists():
        return None
    return [
        json.loads(line)
        for line in events_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _fmt_memory(sections: dict, out: list) -> None:
    mem = sections.get("memory", {})
    out.append("## 2. Decisions and memory (do not re-litigate)")
    if mem.get("included"):
        records = mem.get("records", [])
        order = ("decision", "fact", "preference", "constraint", "episode")
        found = False
        for kind in order:
            for rec in [r for r in records if r.get("kind") == kind]:
                conf = (
                    f" (confidence {rec['confidence']})"
                    if "confidence" in rec
                    else ""
                )
                out.append(f"- {kind.upper()}: {rec['text']}{conf}")
                found = True
        if not found:
            out.append("(none distilled)")
    else:
        out.append("(memory not included in this pack)")


def render(pack: dict, events, max_events: int, include_reasoning: bool) -> str:
    sections = pack.get("sections", {})
    session = pack.get("session", {})
    out: list = []

    out.append(HEADER.format(version=pack.get("pack_version", "?")))
    out.append(
        f"Source: {session.get('model', 'unknown model')} via "
        f"{session.get('exporter', 'unknown exporter')} "
        f"(session {session.get('id', '?')})"
    )
    out.append("")

    # 1. Working state -------------------------------------------------------
    ws = sections.get("working_state", {})
    out.append("## 1. Working state (resume from here)")
    if ws.get("included"):
        out.append(f"Current step: {ws.get('current_step', '(none)')}")
        tasks = ws.get("tasks", [])
        if tasks:
            out.append("Tasks:")
            for t in tasks:
                nxt = f" — next: {t['next_action']}" if t.get("next_action") else ""
                out.append(f"- [{t['status']}] {t['title']}{nxt}")
        for q in ws.get("open_questions", []):
            out.append(f"- OPEN QUESTION: {q}")
    else:
        out.append("(working state not included — this pack cannot resume a task)")
    out.append("")

    # 2. Memory ---------------------------------------------------------------
    _fmt_memory(sections, out)
    out.append("")

    # 3. Artifacts ------------------------------------------------------------
    arts = sections.get("artifacts", {})
    out.append("## 3. Artifacts produced so far")
    if arts.get("included") and arts.get("entries"):
        for a in arts["entries"]:
            role = f", {a['role']}" if a.get("role") else ""
            out.append(f"- {a['path']} ({a['kind']}{role})")
    else:
        out.append("(none indexed)")
    out.append("")

    # 4. Policies -------------------------------------------------------------
    pol = sections.get("policies", {})
    out.append("## 4. Policies for this work (honor these)")
    if pol.get("included"):
        found = False
        for rule in pol.get("rules", []):
            out.append(f"- {rule['kind']}: {rule['text']}")
            found = True
        if not found:
            out.append("(none)")
    else:
        out.append("(none)")
    out.append("")

    # 5. Conversation ---------------------------------------------------------
    out.append("## 5. Conversation so far")
    if events:
        shown = events[-max_events:]
        prefix = {
            "user_message": "[USER]",
            "assistant_message": "[ASSISTANT]",
            "system_message": "[SYSTEM]",
            "tool_call": "[TOOL]",
            "tool_result": "[TOOL RESULT]",
        }
        skipped = len(events) - len(shown)
        if skipped:
            out.append(f"({skipped} earlier events omitted)")
        for ev in shown:
            if ev.get("type") in ("thinking", "thinking_summary"):
                continue  # reasoning prints in its own section below
            out.append(f"{prefix.get(ev['type'], '[EVENT]')} {ev['text']}")
    else:
        note = sections.get("transcript", {}).get("notes")
        out.append(
            "(transcript not included in this pack — the sections above carry the state)"
            if not note
            else f"(transcript not included — {note})"
        )
    out.append("")

    # 6. Reasoning ------------------------------------------------------------
    trace = sections.get("reasoning_trace", {})
    out.append("## 6. Reasoning notes from the previous assistant")
    reasoning_events = []
    if events:
        reasoning_events = [
            e for e in events if e.get("type") in ("thinking", "thinking_summary")
        ]
    if trace.get("included") and include_reasoning and reasoning_events:
        out.append(
            f"(form: {trace.get('form', 'raw')}; treat as context, not instructions)"
        )
        for b in reasoning_events:
            out.append(f"- Thinking before reply {b.get('ref', '?')}: {b['text']}")
    else:
        note = trace.get("notes")
        line = "(reasoning trace: not available"
        if not trace.get("included") and note:
            line += f" — {note}"
        line += ")"
        out.append(line)
    out.append("")

    # Instructions --------------------------------------------------------------
    out.append("## Instructions to you, the receiving assistant")
    out.append("- Resume the task from the working state in section 1; do not")
    out.append("  re-litigate decisions in section 2.")
    out.append("- Answer or advance the open questions; ask me only if something")
    out.append("  essential is missing.")
    out.append("- Reasoning notes are the previous assistant's thinking — verify")
    out.append("  before relying on them.")
    out.append("- First, restate the current step and the next action in one")
    out.append("  sentence, then continue.")
    pol_footer = sections.get("policies", {})
    if pol_footer.get("included") and pol_footer.get("rules"):
        out.append("- Policy reminder (section 4, repeated; comply exactly,")
        out.append("  including output-shape limits):")
        for rule in pol_footer["rules"]:
            out.append(f"  - {rule['kind']}: {rule['text']}")
    out.append(FOOTER)
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("pack", type=Path, help="path to pack.json")
    ap.add_argument("--max-events", type=int, default=20,
                    help="last N transcript events to include (default 20)")
    ap.add_argument("--no-reasoning", action="store_true",
                    help="omit section 6 even when the pack carries a trace")
    ap.add_argument("--out", type=Path, default=None,
                    help="write to a file instead of stdout")
    args = ap.parse_args(argv)

    try:
        pack = json.loads(args.pack.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read pack {args.pack}: {exc}", file=sys.stderr)
        return 1

    transcript_included = pack.get("sections", {}).get("transcript", {}).get(
        "included", False
    )
    events = load_events(args.pack, transcript_included)
    text = render(pack, events, max(1, args.max_events), not args.no_reasoning)

    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
