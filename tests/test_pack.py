"""Validator behavior tests — schema + integrity (issues #4/#5 acceptance)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cp_common import canonical  # noqa: E402

VALIDATOR = ROOT / "scripts" / "validate_pack.py"
GENERATOR = ROOT / "scripts" / "build_examples.py"
EXAMPLES = ROOT / "examples"
GLM = EXAMPLES / "glm-pricing-session" / "pack.json"
MINIMAL = EXAMPLES / "minimal-handoff" / "pack.json"
FIXTURE_MISSING_WS = ROOT / "tests" / "fixtures" / "missing_working_state.pack.json"


def run_validator(*paths):
    return subprocess.run(
        [sys.executable, str(VALIDATOR), *map(str, paths)],
        capture_output=True,
        text=True,
    )


def test_examples_pass():
    packs = sorted(EXAMPLES.glob("*/pack.json"))
    assert len(packs) >= 2  # every generated example must stay valid
    result = run_validator(*packs)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "FAIL" not in result.stdout


def test_missing_working_state_fails():
    result = run_validator(FIXTURE_MISSING_WS)
    assert result.returncode == 1
    assert "working_state" in result.stdout


def test_tampered_memory_record_fails(tmp_path):
    work = tmp_path / "glm"
    shutil.copytree(EXAMPLES / "glm-pricing-session", work)
    pack_path = work / "pack.json"
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    pack["sections"]["memory"]["records"][0]["text"] += " TAMPERED"
    pack_path.write_text(json.dumps(pack, indent=2), encoding="utf-8")
    result = run_validator(pack_path)
    assert result.returncode == 1
    assert "sha256 mismatch" in result.stdout


def test_tampered_event_fails(tmp_path):
    work = tmp_path / "glm"
    shutil.copytree(EXAMPLES / "glm-pricing-session", work)
    events_path = work / "events.ndjson"
    lines = events_path.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    first["text"] += " TAMPERED"
    lines[0] = canonical(first)
    events_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = run_validator(work / "pack.json")
    assert result.returncode == 1
    assert "sha256 mismatch" in result.stdout


def test_generator_is_deterministic(tmp_path):
    result = subprocess.run(
        [sys.executable, str(GENERATOR), "--out", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    committed = sorted(
        p.relative_to(EXAMPLES).as_posix() for p in EXAMPLES.rglob("*") if p.is_file()
    )
    generated = sorted(
        p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()
    )
    assert committed == generated
    for rel in generated:
        assert (
            (EXAMPLES / rel).read_text(encoding="utf-8")
            == (tmp_path / rel).read_text(encoding="utf-8")
        ), f"committed example diverged from generator: {rel}"
