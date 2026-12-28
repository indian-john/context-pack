#!/usr/bin/env python3
"""Generate the example packs deterministically.

Examples are NOT hand-edited: CI regenerates them with this script and diffs
against the committed files, so section hashes always match content and the
examples can never drift from the schema.

Usage:
    python scripts/build_examples.py             # write to examples/ in place
    python scripts/build_examples.py --out DIR   # write to DIR/ (CI diff check)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from cp_common import events_hash, inline_hash, write_ndjson

REPO = Path(__file__).resolve().parents[1]
EXAMPLES = REPO / "examples"

# ---------------------------------------------------------------------------
# Example 1: full GLM session — transcript + raw thinking (dom-panel capture)
# ---------------------------------------------------------------------------

GLM_TRANSCRIPT = [
    {"id": "e1", "type": "user_message", "at": "2026-12-20T09:14:00Z",
     "text": "We need to redesign the pricing page for Q3. Three tiers, annual/monthly "
             "toggle. What layout should we use?"},
    {"id": "e2", "type": "thinking", "at": "2026-12-20T09:15:10Z", "ref": "e3",
     "text": "User wants a Q3 pricing redesign with three tiers and a billing toggle. "
             "Three-column pricing is the dominant SaaS pattern and users scan it "
             "fastest; highlighting the middle tier funnels attention to the "
             "highest-intent plan. I should flag mobile behavior proactively since a "
             "three-column grid breaks on small screens."},
    {"id": "e3", "type": "assistant_message", "at": "2026-12-20T09:15:40Z", "model": "glm-4.6",
     "text": "A three-column layout is the classic SaaS pricing pattern: Starter / Pro / "
             "Enterprise left to right, with the middle tier visually highlighted. I'd "
             "anchor the design on the Pro column and use a card treatment per tier so "
             "the page degrades cleanly on mobile."},
    {"id": "e4", "type": "user_message", "at": "2026-12-20T09:17:02Z",
     "text": "Middle tier highlighted, agreed. But mobile first — how do the columns collapse?"},
    {"id": "e5", "type": "thinking", "at": "2026-12-20T09:17:41Z", "ref": "e6",
     "text": "Mobile collapse: three columns cannot fit under 480px, so stacked cards are "
             "the safe default. One CTA per card keeps tap targets large; a sticky toggle "
             "keeps the billing mode visible while scrolling. I'll propose the breakpoint "
             "rather than wait to be asked."},
    {"id": "e6", "type": "assistant_message", "at": "2026-12-20T09:18:15Z", "model": "glm-4.6",
     "text": "Below ~480px the columns stack vertically into cards: tier name, price, "
             "feature list, CTA button. Keep one CTA per card so thumb reach is never a "
             "problem, and repeat the annual/monthly toggle as a sticky element above the stack."},
    {"id": "e7", "type": "user_message", "at": "2026-12-20T09:24:31Z",
     "text": "Good — go with middle-highlight plus stacked mobile. Draft the HTML skeleton."},
    {"id": "e8", "type": "assistant_message", "at": "2026-12-20T10:58:02Z", "model": "glm-4.6",
     "text": "Skeleton plan for pricing_page_v2.html: CSS grid with three named columns, "
             "Pro column with accent border and 'Most popular' badge; mobile breakpoint at "
             "480px switches grid to single column; toggle wired to price-swap JS; "
             "placeholders for tier copy. Ready to generate on your go."},
]

GLM_MESSAGES = [e for e in GLM_TRANSCRIPT if e["type"] != "thinking"]
GLM_REASONING = [e for e in GLM_TRANSCRIPT if e["type"] == "thinking"]

GLM_MEMORY_CONTENT = {
    "records": [
        {"id": "m_1", "kind": "decision",
         "text": "Pricing page uses a three-column desktop layout with the middle (Pro) tier highlighted",
         "confidence": 0.95, "evidence": ["events.ndjson#e2", "events.ndjson#e3"]},
        {"id": "m_2", "kind": "decision",
         "text": "Below 480px the tiers stack vertically into cards with one CTA per card",
         "confidence": 0.93, "evidence": ["events.ndjson#e5", "events.ndjson#e6"]},
        {"id": "m_3", "kind": "fact",
         "text": "Acme Cloud pricing has three tiers: Starter $9/mo, Pro $29/mo, Enterprise custom",
         "confidence": 0.9, "evidence": ["events.ndjson#e1"]},
        {"id": "m_4", "kind": "preference",
         "text": "Prefers mobile-first responsive layouts",
         "confidence": 0.85, "evidence": ["events.ndjson#e4"]},
        {"id": "m_5", "kind": "constraint",
         "text": "Q3 page must ship before the July campaign kickoff",
         "confidence": 0.8, "evidence": ["events.ndjson#e1"]},
    ]
}

GLM_WORKING_STATE_CONTENT = {
    "tasks": [
        {"id": "t_1",
         "title": "Generate pricing_page_v2.html skeleton (CSS grid, Pro accent, 'Most popular' badge)",
         "status": "in_progress", "next_action": "Produce the HTML skeleton agreed in this session"},
        {"id": "t_2", "title": "Wire annual/monthly toggle with price-swap JS",
         "status": "open", "next_action": "Implement after the skeleton lands"},
        {"id": "t_3", "title": "A/B test CTA color on the highlighted tier",
         "status": "open", "next_action": "Decide brand blue vs contrast accent first"},
    ],
    "open_questions": [
        "Should the annual/monthly toggle default to annual?",
        "CTA color on the highlighted tier: keep brand blue or use a contrast accent?",
    ],
    "current_step": "pricing_page_v2.html skeleton — awaiting user go",
}

GLM_ARTIFACTS_CONTENT = {
    "entries": [
        {"path": "pricing_page_v2.html", "kind": "file", "role": "produced",
         "content_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},
        {"path": "docs/q3-pricing-notes.md", "kind": "file", "role": "consulted"},
    ]
}

GLM_POLICIES_CONTENT = {
    "rules": [
        {"id": "pol_1", "kind": "tone",
         "text": "Direct and concrete; no marketing fluff in plans or reviews."},
        {"id": "pol_2", "kind": "formatting",
         "text": "HTML with semantic tags; CSS in a separate stylesheet; keep code blocks under 40 lines in chat."},
        {"id": "pol_3", "kind": "safety",
         "text": "No production credentials in examples or pasted code."},
    ]
}


def inline_section(content: dict) -> dict:
    """Build an included inline section (media pack.json) with its content hash."""
    section = {"included": True, "media": "pack.json", **content}
    section["sha256"] = inline_hash(section)
    return section


def build_glm_pack() -> dict:
    return {
        "$schema": "https://contextpack.dev/schema/v0.1.json",
        "pack_version": "1.0",
        "pack_id": "pk_9f2c8e41",
        "session": {
            "id": "sess_8f3a",
            "model": "glm-4.6",
            "exporter": "manual-copy/0.1",
            "started_at": "2026-12-20T09:14:00Z",
            "ended_at": "2026-12-20T11:02:00Z",
        },
        "owner": {"id": "user_01"},
        "share": {"scope": "none"},
        "redaction": {"level": "standard", "removed": ["email", "api_key"]},
        "sections": {
            "transcript": {
                "included": True,
                "media": "events.ndjson",
                "events": len(GLM_MESSAGES),
                "sha256": events_hash(GLM_MESSAGES),
                "tokens_est": 1450,
            },
            "reasoning_trace": {
                "included": True,
                "form": "raw",
                "media": "events.ndjson",
                "capture": "dom-panel",
                "sha256": events_hash(GLM_REASONING),
                "tokens_est": 520,
            },
            "memory": inline_section(GLM_MEMORY_CONTENT),
            "working_state": inline_section(GLM_WORKING_STATE_CONTENT),
            "artifacts": inline_section(GLM_ARTIFACTS_CONTENT),
            "policies": inline_section(GLM_POLICIES_CONTENT),
        },
        "history": {"derived_from": [], "lineage": "original"},
    }


# ---------------------------------------------------------------------------
# Example 2: distillate-only pack — the graceful `trace: unavailable` state
# ---------------------------------------------------------------------------

MINIMAL_MEMORY_CONTENT = {
    "records": [
        {"id": "m_1", "kind": "fact",
         "text": "Trip plan: 7 days in December — Tokyo (3 days), Kyoto (2), Osaka (2)",
         "confidence": 0.95},
        {"id": "m_2", "kind": "constraint",
         "text": "Traveler prefers trains between cities", "confidence": 0.8},
    ]
}

MINIMAL_WORKING_STATE_CONTENT = {
    "tasks": [
        {"id": "t_1", "title": "Fix dates around New Year crowds (avoid Dec 29–Jan 3 peak)",
         "status": "in_progress", "next_action": "Lock the calendar dates"},
        {"id": "t_2", "title": "Book Nozomi seats once dates are fixed",
         "status": "open", "next_action": "Check SmartEX availability"},
    ],
    "open_questions": [
        "Is a JR Pass worth it for this route, or individual Nozomi tickets?",
    ],
    "current_step": "Tokyo → Kyoto → Osaka itinerary drafted; dates not yet locked",
}

MINIMAL_POLICIES_CONTENT = {
    "rules": [
        {"id": "pol_1", "kind": "tone",
         "text": "Concise itinerary suggestions with transit times."},
    ]
}


def build_minimal_pack() -> dict:
    return {
        "$schema": "https://contextpack.dev/schema/v0.1.json",
        "pack_version": "1.0",
        "pack_id": "pk_1d4a77c2",
        "session": {
            "id": "sess_2b90e1",
            "model": "gpt-4o",
            "exporter": "manual-copy/0.1",
            "started_at": "2026-12-21T09:00:00Z",
            "ended_at": "2026-12-21T09:14:55Z",
        },
        "share": {"scope": "none"},
        "redaction": {"level": "none"},
        "sections": {
            "transcript": {
                "included": False,
                "notes": "Not captured — pack assembled manually from the session summary.",
            },
            "reasoning_trace": {
                "included": False,
                "capture": "unavailable",
                "notes": "Source UI did not expose the assistant's thinking and no "
                         "trace summary was produced.",
            },
            "memory": inline_section(MINIMAL_MEMORY_CONTENT),
            "working_state": inline_section(MINIMAL_WORKING_STATE_CONTENT),
            "artifacts": {"included": False},
            "policies": inline_section(MINIMAL_POLICIES_CONTENT),
        },
        "history": {"derived_from": [], "lineage": "original"},
    }


# ---------------------------------------------------------------------------
# Example 1b: trace-less variant — the same session content exported from a UI
# that does not surface the assistant's thinking (simulated chatgpt.com
# source). Round-trip #002 input (docs/runs/round-trip-002.md).
# ---------------------------------------------------------------------------

# A UI without thinking panels exports no e2/e5; per-event model follows the
# simulated source.
TRACELESS_TRANSCRIPT = [
    {**e, "model": "gpt-4o"} if e["type"] == "assistant_message" else dict(e)
    for e in GLM_TRANSCRIPT if e["type"] != "thinking"
]

# Evidence cites message events only — thinking events never existed here.
TRACELESS_MEMORY_CONTENT = {
    "records": [
        {"id": "m_1", "kind": "decision",
         "text": "Pricing page uses a three-column desktop layout with the middle (Pro) tier highlighted",
         "confidence": 0.95, "evidence": ["events.ndjson#e3"]},
        {"id": "m_2", "kind": "decision",
         "text": "Below 480px the tiers stack vertically into cards with one CTA per card",
         "confidence": 0.93, "evidence": ["events.ndjson#e6"]},
        {"id": "m_3", "kind": "fact",
         "text": "Acme Cloud pricing has three tiers: Starter $9/mo, Pro $29/mo, Enterprise custom",
         "confidence": 0.9, "evidence": ["events.ndjson#e1"]},
        {"id": "m_4", "kind": "preference",
         "text": "Prefers mobile-first responsive layouts",
         "confidence": 0.85, "evidence": ["events.ndjson#e4"]},
        {"id": "m_5", "kind": "constraint",
         "text": "Q3 page must ship before the July campaign kickoff",
         "confidence": 0.8, "evidence": ["events.ndjson#e1"]},
    ]
}


def build_traceless_pack() -> dict:
    """The graceful `capture: unavailable` cell: full working state, zero
    reasoning. The target must resume from sections 1-5 alone and treat the
    absent trace as absent — never hallucinate reasoning (M0 criterion 4)."""
    return {
        "$schema": "https://contextpack.dev/schema/v0.1.json",
        "pack_version": "1.0",
        "pack_id": "pk_7b1e92a4",
        "session": {
            "id": "sess_44c2d9",
            "model": "gpt-4o",
            "exporter": "manual-copy/0.1",
            "started_at": "2026-12-20T09:14:00Z",
            "ended_at": "2026-12-20T11:02:00Z",
        },
        "owner": {"id": "user_01"},
        "share": {"scope": "none"},
        "redaction": {"level": "standard", "removed": ["email", "api_key"]},
        "sections": {
            "transcript": {
                "included": True,
                "media": "events.ndjson",
                "events": len(TRACELESS_TRANSCRIPT),
                "sha256": events_hash(TRACELESS_TRANSCRIPT),
                "tokens_est": 1450,
            },
            "reasoning_trace": {
                "included": False,
                "capture": "unavailable",
                "notes": "chatgpt.com did not expose the assistant's thinking "
                         "in the UI and no trace summary was produced at "
                         "session end.",
            },
            "memory": inline_section(TRACELESS_MEMORY_CONTENT),
            "working_state": inline_section(GLM_WORKING_STATE_CONTENT),
            "artifacts": inline_section(GLM_ARTIFACTS_CONTENT),
            "policies": inline_section(GLM_POLICIES_CONTENT),
        },
        "history": {"derived_from": ["pk_9f2c8e41"], "lineage": "branch"},
    }


# ---------------------------------------------------------------------------
# Example 1c: trace-summary variant — the same GLM session, re-exported with
# the model's retrospective reconstruction instead of raw panels (whitepaper
# §3.1). Round-trip #003 input (docs/runs/round-trip-003.md).
# ---------------------------------------------------------------------------

# Verbatim output of running templates/prompts/trace-summary.md against the
# session transcript at session end (glm-4-plus via API, 221 completion
# tokens — provenance in docs/runs/round-trip-003.md). Split across the two
# decision points: points 1-2 precede the layout reply (e3), points 3-5 the
# mobile reply (e6). `at` records when the reconstruction was written, not
# when the thinking happened — summaries are retrospective by definition.
SUMMARY_BEFORE_E3 = (
    "1. Started with a classic three-column SaaS pricing layout "
    "(Starter/Pro/Enterprise), anchored on the middle tier as the \"Pro\" "
    "option, with card treatments for mobile responsiveness. 2. Considered "
    "a zigzag or staggered layout for visual interest but discarded it—too "
    "complex for mobile stacking and less intuitive for quick comparisons."
)
SUMMARY_BEFORE_E6 = (
    "3. Hit a dead end when initially assuming the annual/monthly toggle "
    "could be a one-time page element; realized it needed to be sticky on "
    "mobile after user feedback, as scrolling would otherwise break the "
    "toggle\u2019s usability. 4. Self-corrected on mobile breakpoint: initially "
    "suggested 768px but shifted to 480px after user emphasized strict "
    "mobile-first design, ensuring thumb-friendly CTAs even on small "
    "screens. 5. Key decisions: (a) Three-column grid for desktop clarity, "
    "(b) Pro tier highlight with badge to guide conversions, (c) vertical "
    "stack with sticky toggle for mobile, (d) one CTA per card to avoid "
    "overcrowding. Prioritized scannability and mobile accessibility over "
    "decorative elements."
)

TRACE_SUMMARY_TRANSCRIPT = [
    GLM_TRANSCRIPT[0],  # e1 user
    {"id": "e2", "type": "thinking_summary", "at": "2026-12-20T11:02:30Z",
     "ref": "e3", "text": SUMMARY_BEFORE_E3},
    GLM_TRANSCRIPT[2],  # e3 assistant
    GLM_TRANSCRIPT[3],  # e4 user
    {"id": "e5", "type": "thinking_summary", "at": "2026-12-20T11:02:31Z",
     "ref": "e6", "text": SUMMARY_BEFORE_E6},
    GLM_TRANSCRIPT[5],  # e6 assistant
    GLM_TRANSCRIPT[6],  # e7 user
    GLM_TRANSCRIPT[7],  # e8 assistant
]
TRACE_SUMMARY_MESSAGES = [
    e for e in TRACE_SUMMARY_TRANSCRIPT if e["type"] != "thinking_summary"
]
TRACE_SUMMARY_REASONING = [
    e for e in TRACE_SUMMARY_TRANSCRIPT if e["type"] == "thinking_summary"
]


def build_trace_summary_pack() -> dict:
    """The `capture: trace-summary` cell: the §3.1 substitute — a self-edited
    retrospective reconstruction in place of raw thinking. Evidence pointers
    stay valid: e2/e5 are summary events at the same positions."""
    return {
        "$schema": "https://contextpack.dev/schema/v0.1.json",
        "pack_version": "1.0",
        "pack_id": "pk_3c8d55e2",
        "session": {
            "id": "sess_8f3a",
            "model": "glm-4.6",
            "exporter": "manual-copy/0.1",
            "started_at": "2026-12-20T09:14:00Z",
            "ended_at": "2026-12-20T11:02:00Z",
        },
        "owner": {"id": "user_01"},
        "share": {"scope": "none"},
        "redaction": {"level": "standard", "removed": ["email", "api_key"]},
        "sections": {
            "transcript": {
                "included": True,
                "media": "events.ndjson",
                "events": len(TRACE_SUMMARY_MESSAGES),
                "sha256": events_hash(TRACE_SUMMARY_MESSAGES),
                "tokens_est": 1450,
            },
            "reasoning_trace": {
                "included": True,
                "form": "summary",
                "media": "events.ndjson",
                "capture": "trace-summary",
                "sha256": events_hash(TRACE_SUMMARY_REASONING),
                "tokens_est": 221,
            },
            "memory": inline_section(GLM_MEMORY_CONTENT),
            "working_state": inline_section(GLM_WORKING_STATE_CONTENT),
            "artifacts": inline_section(GLM_ARTIFACTS_CONTENT),
            "policies": inline_section(GLM_POLICIES_CONTENT),
        },
        "history": {"derived_from": ["pk_9f2c8e41"], "lineage": "branch"},
    }


# ---------------------------------------------------------------------------

def write_pack(pack_dir: Path, pack: dict) -> None:
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "pack.json").write_text(
        json.dumps(pack, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=EXAMPLES,
                    help="output root (default: examples/)")
    args = ap.parse_args(argv)

    glm_dir = args.out / "glm-pricing-session"
    write_pack(glm_dir, build_glm_pack())
    write_ndjson(glm_dir / "events.ndjson", GLM_TRANSCRIPT)  # all events, in order

    traceless_dir = args.out / "glm-pricing-traceless"
    write_pack(traceless_dir, build_traceless_pack())
    write_ndjson(traceless_dir / "events.ndjson", TRACELESS_TRANSCRIPT)

    ts_dir = args.out / "glm-pricing-trace-summary"
    write_pack(ts_dir, build_trace_summary_pack())
    write_ndjson(ts_dir / "events.ndjson", TRACE_SUMMARY_TRANSCRIPT)

    write_pack(args.out / "minimal-handoff", build_minimal_pack())

    print(f"examples written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
