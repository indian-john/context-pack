#!/usr/bin/env python3
"""Context Pack validator — schema + integrity checks.

Checks performed per pack:

  1. pack.json validates against schema/pack-v0.1.schema.json
     (draft 2020-12, format checking enabled).
  2. Archive sections (transcript, reasoning_trace) with included=true:
     - the events archive must exist next to pack.json
     - every event validates against the event definitions in the schema
     - sha256 over the section's canonical-JSON event lines matches
       section.sha256
     - transcript.events count matches the classified message events
  3. Inline sections (memory, working_state, artifacts, policies) with
     included=true: sha256 over canonical JSON of the section content
     (envelope keys removed) matches section.sha256.

Usage:
    python scripts/validate_pack.py examples/*/pack.json
    python scripts/validate_pack.py --schema path/to/schema.json pack.json

Exit codes: 0 = all valid, 1 = at least one invalid pack or usage error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import jsonschema

from cp_common import classify_event, events_hash, inline_hash

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = REPO_ROOT / "schema" / "pack-v0.1.schema.json"

ARCHIVE_SECTIONS = ("transcript", "reasoning_trace")
INLINE_SECTIONS = ("memory", "working_state", "artifacts", "policies")


def load_json(path: Path):
    with Path(path).open(encoding="utf-8") as fh:
        return json.load(fh)


class PackValidator:
    """Validates one pack.json against the schema plus the v0.1 integrity rules."""

    def __init__(self, schema: dict):
        self.schema = schema
        self.manifest_validator = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        self.event_validator = jsonschema.Draft202012Validator(
            {
                "$schema": schema["$schema"],
                "definitions": schema.get("definitions", {}),
                "$ref": "#/definitions/event",
            },
            format_checker=jsonschema.FormatChecker(),
        )

    # -- step 1: manifest ---------------------------------------------------

    def check_manifest(self, pack: dict) -> list:
        errors = []
        for err in sorted(
            self.manifest_validator.iter_errors(pack),
            key=lambda e: list(e.absolute_path),
        ):
            loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
            errors.append(f"schema: at {loc}: {err.message}")
        return errors

    # -- steps 2-3: integrity ------------------------------------------------

    def check_integrity(self, pack: dict, pack_path: Path) -> list:
        errors: list = []
        sections = pack.get("sections", {})

        # Archive sections: one shared events.ndjson (schema pins media).
        archive_names = [
            n for n in ARCHIVE_SECTIONS if sections.get(n, {}).get("included")
        ]
        if archive_names:
            events_file = pack_path.parent / "events.ndjson"
            if not events_file.exists():
                for n in archive_names:
                    errors.append(
                        f"{n}: included but archive file missing: {events_file.name}"
                    )
            else:
                events, parse_errors = self._read_events(events_file)
                errors.extend(parse_errors)
                classified = self._classify_and_validate(events, events_file.name, errors)
                for name in archive_names:
                    errors.extend(self._check_archive_section(sections[name], name, classified))
        else:
            events_file = pack_path.parent / "events.ndjson"
            if events_file.exists():
                errors.append(
                    "events.ndjson present but no archive section is included"
                )

        for name in INLINE_SECTIONS:
            errors.extend(self._check_inline_section(sections.get(name, {}), name))
        return errors

    def _read_events(self, events_file: Path):
        events, errors = [], []
        with events_file.open(encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    errors.append(
                        f"{events_file.name}:{lineno}: invalid JSON: {exc.msg}"
                    )
        return events, errors

    def _classify_and_validate(self, events, filename: str, errors: list):
        classified = {"transcript": [], "reasoning": []}
        for ev in events:
            for err in self.event_validator.iter_errors(ev):
                eid = ev.get("id", "?")
                errors.append(f"{filename}: event {eid}: {err.message}")
            try:
                classified[classify_event(ev)].append(ev)
            except ValueError as exc:
                errors.append(f"{filename}: {exc}")
        return classified

    def _check_archive_section(self, sec: dict, name: str, classified: dict) -> list:
        errors: list = []
        key = "reasoning" if name == "reasoning_trace" else "transcript"
        events = classified[key]

        expected = sec.get("sha256")
        if expected is None:
            errors.append(f"{name}: included but missing sha256")
        else:
            computed = events_hash(events)
            if computed != expected:
                errors.append(
                    f"{name}: sha256 mismatch (declared {expected[:12]}..., "
                    f"computed {computed[:12]}...)"
                )

        if name == "transcript" and "events" in sec:
            if sec["events"] != len(events):
                errors.append(
                    f"transcript: events count mismatch (declared "
                    f"{sec['events']}, found {len(events)})"
                )
        return errors

    def _check_inline_section(self, sec: dict, name: str) -> list:
        if not sec.get("included"):
            return []
        expected = sec.get("sha256")
        if expected is None:
            return [f"{name}: included but missing sha256"]
        computed = inline_hash(sec)
        if computed != expected:
            return [
                f"{name}: sha256 mismatch (declared {expected[:12]}..., "
                f"computed {computed[:12]}...)"
            ]
        return []

    # -- entry ----------------------------------------------------------------

    def validate(self, pack_path: Path) -> list:
        try:
            pack = load_json(pack_path)
        except (OSError, json.JSONDecodeError) as exc:
            return [f"cannot read pack: {exc}"]
        errors = self.check_manifest(pack)
        errors.extend(self.check_integrity(pack, pack_path))
        return errors


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("packs", nargs="+", type=Path, help="pack.json files to validate")
    ap.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA,
                    help="schema to validate against (default: schema/pack-v0.1.schema.json)")
    args = ap.parse_args(argv)

    try:
        schema = load_json(args.schema)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot load schema {args.schema}: {exc}", file=sys.stderr)
        return 1

    validator = PackValidator(schema)
    failures = 0
    for pack_path in args.packs:
        errors = validator.validate(pack_path)
        if errors:
            failures += 1
            print(f"FAIL {pack_path}")
            for e in errors:
                print(f"  - {e}")
        else:
            print(f"PASS {pack_path}")
    total = len(args.packs)
    print(f"\n{total - failures}/{total} pack(s) valid.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
