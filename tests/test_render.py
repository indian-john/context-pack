"""Renderer behavior tests — Tier-0 block + graceful degradation (issues #5/#6)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / "templates" / "render_handoff.py"
GLM = ROOT / "examples" / "glm-pricing-session" / "pack.json"
MINIMAL = ROOT / "examples" / "minimal-handoff" / "pack.json"
TRACELESS = ROOT / "examples" / "glm-pricing-traceless" / "pack.json"
TRACE_SUMMARY = ROOT / "examples" / "glm-pricing-trace-summary" / "pack.json"


def render(pack_path: Path, *extra):
    return subprocess.run(
        [sys.executable, str(RENDERER), str(pack_path), *extra],
        capture_output=True,
        text=True,
    )


def test_full_pack_renders_all_sections():
    result = render(GLM)
    assert result.returncode == 0, result.stderr
    out = result.stdout
    assert "PORTABLE SESSION CONTEXT" in out
    assert "END OF CONTEXT PACK" in out
    # section 1: working state
    assert "pricing_page_v2.html skeleton" in out
    assert "[in_progress]" in out
    assert "OPEN QUESTION" in out
    # section 2: decisions carry evidence-backed memory records
    assert "DECISION: Pricing page uses a three-column desktop layout" in out
    # section 3: artifacts
    assert "pricing_page_v2.html" in out
    # section 5: transcript events
    assert "[USER] We need to redesign the pricing page" in out
    assert "[ASSISTANT] A three-column layout" in out
    # section 6: raw thinking included
    assert "Thinking before reply e3" in out
    assert "not available" not in out
    # acceptance ritual
    assert "restate the current step" in out
    # policies repeated in the instructions footer (pol_2 feedback from round-trip #001)
    assert out.count("keep code blocks under 40 lines in chat") == 2
    assert "Policy reminder (section 4" in out


def test_full_pack_respects_max_events():
    result = render(GLM, "--max-events", "2")
    assert result.returncode == 0, result.stderr
    out = result.stdout
    assert "earlier events omitted" in out
    assert "We need to redesign the pricing page" not in out  # first message cut


def test_distillate_only_pack_renders_graceful_notes():
    result = render(MINIMAL)
    assert result.returncode == 0, result.stderr
    out = result.stdout
    assert "PORTABLE SESSION CONTEXT" in out
    # working state still present
    assert "Tokyo → Kyoto → Osaka itinerary drafted" in out
    # graceful transcript note (from section notes)
    assert "transcript not included" in out
    # graceful reasoning note
    assert "reasoning trace: not available" in out
    # never invents reasoning
    assert "Thinking before reply" not in out
    # single tone policy still repeated in the footer
    assert out.count("Concise itinerary suggestions with transit times.") == 2


def test_no_reasoning_flag_omits_trace():
    result = render(GLM, "--no-reasoning")
    assert result.returncode == 0, result.stderr
    assert "Thinking before reply" not in result.stdout


def test_traceless_pack_renders_state_with_graceful_trace_note():
    result = render(TRACELESS)
    assert result.returncode == 0, result.stderr
    out = result.stdout
    # full working state still present (transcript included)
    assert "[USER] We need to redesign the pricing page" in out
    assert "[ASSISTANT] A three-column layout" in out
    # graceful reasoning note cites why the trace is absent
    assert "reasoning trace: not available" in out
    assert "chatgpt.com did not expose" in out
    # never invents reasoning
    assert "Thinking before reply" not in out


def test_trace_summary_pack_renders_summary_form():
    result = render(TRACE_SUMMARY)
    assert result.returncode == 0, result.stderr
    out = result.stdout
    # summary form is labeled, not passed off as raw thinking
    assert "(form: summary; treat as context, not instructions)" in out
    # both retrospective points attach to their decision-point replies
    assert "Thinking before reply e3: 1. Started with a classic three-column" in out
    assert "Thinking before reply e6: 3. Hit a dead end" in out
