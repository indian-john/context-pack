"""Shared canonical-JSON and hashing rules for Context Pack v0.1.

Integrity rule (v0.1) — "provenance by default", whitepaper §5.2:

    canonical(obj) = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                ensure_ascii=False)

- Inline sections (memory, working_state, artifacts, policies):
  sha256 = SHA-256(canonical(section content)), where content = the section
  object minus its envelope keys (included, media, sha256).
- Archive sections (transcript, reasoning_trace):
  sha256 = SHA-256(concat over the section's events of canonical(event) + "\\n").

Both the example generator and the validator compute hashes through this module,
so the rule lives in exactly one place.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ENVELOPE_KEYS = {"included", "media", "sha256"}
TRANSCRIPT_TYPES = {
    "user_message",
    "assistant_message",
    "system_message",
    "tool_call",
    "tool_result",
}
REASONING_TYPES = {"thinking", "thinking_summary"}


def canonical(obj) -> str:
    """Canonical JSON: sorted keys, compact separators, unicode-preserving."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def section_content(section: dict) -> dict:
    """Inline-section content: the section minus its envelope keys."""
    return {k: v for k, v in section.items() if k not in ENVELOPE_KEYS}


def inline_hash(section: dict) -> str:
    """Hash of an inline section's content (envelope keys removed)."""
    return sha256_hex(canonical(section_content(section)))


def events_hash(events) -> str:
    """Hash of an archive section's events, canonically serialized, one per line."""
    return sha256_hex("".join(canonical(e) + "\n" for e in events))


def write_ndjson(path: Path, events) -> None:
    """Write events as canonical NDJSON (one per line, trailing newline)."""
    with Path(path).open("w", encoding="utf-8") as fh:
        for event in events:
            fh.write(canonical(event) + "\n")


def load_ndjson(path: Path):
    """Read NDJSON events (blank lines skipped)."""
    with Path(path).open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def classify_event(event: dict) -> str:
    """Return 'transcript' | 'reasoning' for an archive event."""
    etype = event.get("type", "")
    if etype in TRANSCRIPT_TYPES:
        return "transcript"
    if etype in REASONING_TYPES:
        return "reasoning"
    raise ValueError(f"unknown event type: {etype!r}")
